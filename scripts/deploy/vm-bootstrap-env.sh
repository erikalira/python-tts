#!/usr/bin/env bash
#
# Install the runtime configuration and deployment assets on a single-node
# Docker host, then set restrictive permissions on the secret-bearing file.
# Works for any supported target:
#
#   GCP e2-micro   --iap    SSH is admitted only through Identity-Aware Proxy
#                           (firewall python-tts-allow-ssh, 35.235.240.0/20),
#                           with the maintainer's own key (--ssh-key-file) and
#                           strict host key checking.
#   OCI Ampere A1  --host   Direct SSH from an allowlisted address.
#
# Runs from a workstation. Every file, the env file included, is streamed over
# the SSH/IAP session's stdin into a private (umask 077) temporary file on the
# host and then renamed into place, so the secrets never appear in a process
# list, shell history, a local temp file or OpenTofu state, and never exist on
# the host with group/other permissions. No scp is used.
#
#   ./vm-bootstrap-env.sh --iap --env-file ./.env.vm
#   ./vm-bootstrap-env.sh --host 203.0.113.10 --env-file ./.env.vm
#
# Re-running is safe: it overwrites the runtime configuration and refreshes the
# compose file, Caddyfile, and deploy script.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

SSH_HOST=""
SSH_USER="ubuntu"
SSH_KEY=""
ENV_FILE=""
APP_DIR="/opt/python-tts"
USE_IAP=false
GCP_INSTANCE="${GCP_INSTANCE:-python-tts-bot}"
GCP_ZONE="${GCP_ZONE:-us-central1-a}"
GCP_PROJECT="${GCP_PROJECT:-}"
# --iap only: the maintainer's key (its .pub is var.ssh_public_key in OpenTofu).
# Without it gcloud would generate a passphrase-less key and push it into
# metadata. --ssh-key overrides this.
GCP_SSH_KEY_FILE="${GCP_SSH_KEY_FILE:-${HOME}/.ssh/python-tts-gcp}"
GCP_STRICT_HOST_KEY_CHECKING="${GCP_STRICT_HOST_KEY_CHECKING:-yes}"
# Both supported targets share the lightweight compose definition.
COMPOSE_SOURCE="docker-compose.vm.yml"

log() {
  printf '[vm-bootstrap] %s\n' "$*"
}

fail() {
  printf '[vm-bootstrap] ERROR: %s\n' "$*" >&2
  exit 1
}

usage() {
  cat <<'USAGE'
Usage:
  vm-bootstrap-env.sh --iap --env-file <path> [options]            (GCP)
  vm-bootstrap-env.sh --host <ip-or-hostname> --env-file <path> [options]

Required:
  --env-file <path>   Local runtime env file built from .env.vm.example
  --iap               Connect with `gcloud compute ssh --tunnel-through-iap`
                      (GCP; needs gcloud). Mutually exclusive with --host.
  --host <host>       Direct SSH to a public IP or hostname (OCI, or any host
                      whose firewall admits your address). Mutually exclusive
                      with --iap.

Options:
  --user <user>       SSH user (default: ubuntu)
  --ssh-key <path>    SSH private key. With --iap it is passed to gcloud as
                      --ssh-key-file (default: $GCP_SSH_KEY_FILE); with --host
                      it is passed as ssh -i (default: ssh agent / ~/.ssh)
  --app-dir <path>    Remote application directory (default: /opt/python-tts).
                      Accepted: /opt/<name>, /srv/<name> or /home/<user>/<name>
                      (<user> is --user), <name> being a single component of
                      letters, digits, '.', '_', '-' not starting with '.'
  -h, --help          Show this help

Environment overrides for --iap:
  GCP_INSTANCE (python-tts-bot), GCP_ZONE (us-central1-a), GCP_PROJECT,
  GCP_SSH_KEY_FILE (~/.ssh/python-tts-gcp),
  GCP_STRICT_HOST_KEY_CHECKING (yes; only yes or ask are accepted)

With --iap the private key and its .pub must already exist (gcloud would
otherwise generate a new key); the .pub is the OpenTofu ssh_public_key. A
passphrase is prompted on /dev/tty, or served by ssh-agent. gcloud pins the host
key from the guest attributes the instance publishes (enable-guest-attributes).

With --host, host key verification is never disabled. If the host is unknown,
add it to known_hosts first:
  ssh-keyscan -H <host> >> ~/.ssh/known_hosts
USAGE
}

# Refuses to continue unless the private key and its .pub exist: gcloud
# generates (and publishes) a new passphrase-less key when either is missing.
# A key that opens without a passphrase is warned about, not blocked.
require_iap_ssh_key() {
  local key="$1"
  [ -f "${key}" ] || fail "SSH key not found: ${key}. Create it with 'ssh-keygen -t ed25519 -f ${key}' and use its .pub as ssh_public_key in OpenTofu (or set GCP_SSH_KEY_FILE / --ssh-key)."
  [ -f "${key}.pub" ] || fail "Public key not found: ${key}.pub. Regenerate it with 'ssh-keygen -y -f ${key} > ${key}.pub'; gcloud would otherwise create a new key."
  if command -v ssh-keygen >/dev/null 2>&1 && ssh-keygen -y -P '' -f "${key}" >/dev/null 2>&1; then
    log "WARNING: ${key} has no passphrase. Protect it with: ssh-keygen -p -f ${key}"
  fi
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --iap)
      USE_IAP=true
      shift
      ;;
    --host)
      SSH_HOST="${2:-}"
      shift 2
      ;;
    --user)
      SSH_USER="${2:-}"
      shift 2
      ;;
    --ssh-key)
      SSH_KEY="${2:-}"
      shift 2
      ;;
    --env-file)
      ENV_FILE="${2:-}"
      shift 2
      ;;
    --app-dir)
      APP_DIR="${2:-}"
      shift 2
      ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      fail "Unknown argument: $1"
      ;;
  esac
done

# APP_DIR is created and chowned with sudo on the host, so it is matched against
# an allowlist, never a denylist: /opt/<name>, /srv/<name> or
# /home/<--user>/<name>, where <name> is exactly one component (no leading dot,
# no "..", no blanks, no deeper path). One trailing slash is tolerated. SSH_USER
# is untrusted input, so its prefix is compared as a literal string, not a regex.
validate_app_dir() {
  local LC_ALL=C # keep the [A-Za-z] ranges ASCII-only
  local dir="${APP_DIR%/}" prefix name
  local name_re='^[A-Za-z0-9_][A-Za-z0-9._-]*$'
  # A user containing "/" or ".." would let the /home/<user>/ prefix climb out.
  [[ "${SSH_USER}" =~ ^[A-Za-z_][A-Za-z0-9._-]*$ ]] \
    || fail "--user '${SSH_USER}' is not a plain account name (letters, digits, '.', '_', '-')."
  local accepted="/opt/<name>, /srv/<name> or /home/${SSH_USER}/<name> (<name>: one component of letters, digits, '.', '_', '-', not starting with '.' or '-')"
  for prefix in /opt/ /srv/ "/home/${SSH_USER}/"; do
    if [ "${dir:0:${#prefix}}" = "${prefix}" ]; then
      name="${dir:${#prefix}}"
      if [[ "${name}" =~ ${name_re} ]]; then
        APP_DIR="${dir}"
        return 0
      fi
    fi
  done
  fail "--app-dir '${APP_DIR}' is not allowed. Accepted: ${accepted}."
}

[ "${SSH_HOST#-}" = "${SSH_HOST}" ] || fail "--host must not start with '-'."
validate_app_dir

if [ "${USE_IAP}" = true ]; then
  [ -z "${SSH_HOST}" ] || { usage >&2; fail "--iap and --host are mutually exclusive."; }
  command -v gcloud >/dev/null 2>&1 \
    || fail "'gcloud' is required for --iap: install the Google Cloud CLI and run 'gcloud auth login'."
  SSH_KEY="${SSH_KEY:-${GCP_SSH_KEY_FILE}}"
  case "${GCP_STRICT_HOST_KEY_CHECKING}" in
    yes | ask) ;;
    *) fail "GCP_STRICT_HOST_KEY_CHECKING must be 'yes' or 'ask' (got '${GCP_STRICT_HOST_KEY_CHECKING}'); host key checking is never disabled." ;;
  esac
  require_iap_ssh_key "${SSH_KEY}"
else
  [ -n "${SSH_HOST}" ] || { usage >&2; fail "Pass --iap (GCP) or --host <host> (direct SSH)."; }
fi
[ -n "${ENV_FILE}" ] || { usage >&2; fail "--env-file is required."; }
[ -f "${ENV_FILE}" ] || fail "Env file not found: ${ENV_FILE}"

# A file with placeholders would deploy a bot that cannot log in to Discord.
for key in DISCORD_TOKEN BOT_SPEAK_TOKEN BOT_IMAGE; do
  value="$(sed -n "s/^[[:space:]]*${key}=//p" "${ENV_FILE}" | tail -n 1 | tr -d '\r')"
  [ -n "${value}" ] || fail "${key} is empty in ${ENV_FILE}. Fill it in before bootstrapping."
done

# Optional keys: never required here, so a deployment without live-stream
# notifications still bootstraps. The bot needs both Twitch values or neither;
# a lone one disables the feature, so say so now instead of after the deploy.
twitch_id="$(sed -n "s/^[[:space:]]*TWITCH_CLIENT_ID=//p" "${ENV_FILE}" | tail -n 1 | tr -d '\r')"
twitch_secret="$(sed -n "s/^[[:space:]]*TWITCH_CLIENT_SECRET=//p" "${ENV_FILE}" | tail -n 1 | tr -d '\r')"
if [ -n "${twitch_id}" ] && [ -z "${twitch_secret}" ]; then
  log "WARNING: TWITCH_CLIENT_ID is set but TWITCH_CLIENT_SECRET is empty; stream notifications will stay disabled."
elif [ -z "${twitch_id}" ] && [ -n "${twitch_secret}" ]; then
  log "WARNING: TWITCH_CLIENT_SECRET is set but TWITCH_CLIENT_ID is empty; stream notifications will stay disabled."
fi

if grep -Eq '^[[:space:]]*BOT_SPEAK_TOKEN=(change_me|changeme)$' "${ENV_FILE}"; then
  fail "BOT_SPEAK_TOKEN still holds a placeholder. Generate one with: openssl rand -hex 32"
fi

# Optional arrays are expanded as ${arr[@]+"${arr[@]}"} so an empty one does not
# abort under `set -u` on bash < 4.4.
project_args=()
[ -n "${GCP_PROJECT}" ] && project_args=(--project "${GCP_PROJECT}")

# Host key checking is never disabled (direct SSH keeps ssh's default; --iap
# passes --strict-host-key-checking yes|ask). Disabling it would accept any key
# presented and allow a man-in-the-middle to capture the tokens this script
# uploads.
ssh_opts=(-o ConnectTimeout=15)
if [ -n "${SSH_KEY}" ]; then
  [ -f "${SSH_KEY}" ] || fail "SSH key not found: ${SSH_KEY}"
  ssh_opts+=(-i "${SSH_KEY}")
fi

if [ "${USE_IAP}" = true ]; then
  target_label="${SSH_USER}@${GCP_INSTANCE} (${GCP_ZONE}, via IAP)"
else
  target_label="${SSH_USER}@${SSH_HOST}"
fi

# Runs one already-escaped command on the host. Callers escape every value
# interpolated into it with %q, so the remote shell receives literals. Callers
# that do not upload pass </dev/null so the transport cannot consume the
# terminal's stdin.
remote() {
  if [ "${USE_IAP}" = true ]; then
    gcloud compute ssh "${SSH_USER}@${GCP_INSTANCE}" \
      --zone "${GCP_ZONE}" ${project_args[@]+"${project_args[@]}"} \
      --tunnel-through-iap \
      --ssh-key-file "${SSH_KEY}" \
      --strict-host-key-checking="${GCP_STRICT_HOST_KEY_CHECKING}" \
      --quiet \
      --command "$1"
  else
    ssh ${ssh_opts[@]+"${ssh_opts[@]}"} -- "${SSH_USER}@${SSH_HOST}" "$1"
  fi
}

# put <src> <dest> <mode>: stream a local file over stdin to <dest> on the host.
# The remote shell sets umask 077 before creating <dest>.incoming, so the file
# is never readable by group/other, verifies the byte count, applies <mode>
# and renames into place. Nothing is passed as an argument but paths and mode.
put() {
  local src="$1" dest="$2" mode="$3" size cmd
  size="$(wc -c <"${src}" | tr -d '[:space:]')"
  # shellcheck disable=SC2016 # $(...) must reach the remote shell unexpanded.
  printf -v cmd 'umask 077; rm -f -- %q && cat > %q && [ "$(wc -c < %q)" -eq %q ] && chmod %q %q && mv -- %q %q' \
    "${dest}.incoming" "${dest}.incoming" "${dest}.incoming" "${size}" \
    "${mode}" "${dest}.incoming" "${dest}.incoming" "${dest}"
  remote "${cmd}" <"${src}" \
    || fail "Upload of $(basename "${src}") to ${dest} failed. A partial ${dest}.incoming may remain on the host; it is overwritten on the next run."
}

log "Checking connectivity to ${target_label}..."
if ! remote true </dev/null; then
  if [ "${USE_IAP}" = true ]; then
    fail "Cannot reach ${GCP_INSTANCE} through IAP. Check 'gcloud auth login', the IAP-tunnel IAM role (roles/iap.tunnelResourceAccessor) and the python-tts-allow-ssh firewall rule (35.235.240.0/20), or the host key is not pinned yet (strict host key checking): see Access -> guest attributes in docs/deploy/SMALL_CLOUD_VM_DEPLOY.md."
  fi
  fail "Cannot reach ${SSH_HOST} over SSH. For the GCP host use --iap (its firewall only admits IAP); for a direct host check the address allowlist and known_hosts. Check 'gcloud auth login' and the IAP-tunnel IAM role if this is GCP."
fi

log "Verifying the host is a prepared Docker host..."
remote "command -v docker >/dev/null && docker compose version >/dev/null" </dev/null \
  || fail "Docker or the Compose plugin is not ready on ${target_label}. Wait for cloud-init to finish, then retry."

log "Ensuring ${APP_DIR} exists..."
# Do the path walk and ownership changes with directory descriptors. A prior
# string allowlist does not prevent an existing path component from being a
# symlink; sudo mkdir/chown would follow it. Preflight every managed path before
# creating anything, then use O_NOFOLLOW and dir_fd operations for mutations.
read -r -d '' prepare_app_dir_python <<'PYTHON' || true
import os
import pwd
import stat
import sys

app_dir, ssh_user = sys.argv[1:]
directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW


def open_existing_path(path):
    fd = os.open("/", directory_flags)
    try:
        for component in path.strip("/").split("/"):
            try:
                next_fd = os.open(component, directory_flags, dir_fd=fd)
            except FileNotFoundError:
                os.close(fd)
                return None
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def open_or_create_path(path):
    fd = os.open("/", directory_flags)
    try:
        for component in path.strip("/").split("/"):
            try:
                next_fd = os.open(component, directory_flags, dir_fd=fd)
            except FileNotFoundError:
                os.mkdir(component, 0o755, dir_fd=fd)
                next_fd = os.open(component, directory_flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def chown_tree(fd, uid, gid):
    for name in os.listdir(fd):
        entry_stat = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if stat.S_ISLNK(entry_stat.st_mode):
            raise RuntimeError("symlink found inside a managed application directory")
        if stat.S_ISDIR(entry_stat.st_mode):
            child_fd = os.open(name, directory_flags, dir_fd=fd)
            try:
                chown_tree(child_fd, uid, gid)
                os.fchown(child_fd, uid, gid)
            finally:
                os.close(child_fd)
        else:
            os.chown(name, uid, gid, dir_fd=fd, follow_symlinks=False)


def reject_symlinks_tree(fd):
    for name in os.listdir(fd):
        entry_stat = os.stat(name, dir_fd=fd, follow_symlinks=False)
        if stat.S_ISLNK(entry_stat.st_mode):
            raise RuntimeError("symlink found inside a managed application directory")
        if stat.S_ISDIR(entry_stat.st_mode):
            child_fd = os.open(name, directory_flags, dir_fd=fd)
            try:
                reject_symlinks_tree(child_fd)
            finally:
                os.close(child_fd)


managed_paths = [
    app_dir,
    f"{app_dir}/configs",
    f"{app_dir}/caddy",
    f"{app_dir}/caddy/data",
    f"{app_dir}/caddy/config",
    f"{app_dir}/scripts",
    f"{app_dir}/logs",
]
# Reject symlinks in any existing component before the first privileged write.
for path in managed_paths:
    fd = open_existing_path(path)
    if fd is not None:
        if path in (f"{app_dir}/configs", f"{app_dir}/caddy", f"{app_dir}/scripts"):
            reject_symlinks_tree(fd)
        os.close(fd)

account = pwd.getpwnam(ssh_user)
app_fd = open_or_create_path(app_dir)
try:
    os.fchown(app_fd, account.pw_uid, account.pw_gid)
    try:
        caddy_fd = os.open("caddy", directory_flags, dir_fd=app_fd)
    except FileNotFoundError:
        os.mkdir("caddy", 0o755, dir_fd=app_fd)
        caddy_fd = os.open("caddy", directory_flags, dir_fd=app_fd)
    try:
        for component in ("data", "config"):
            try:
                child_fd = os.open(component, directory_flags, dir_fd=caddy_fd)
            except FileNotFoundError:
                os.mkdir(component, 0o755, dir_fd=caddy_fd)
                child_fd = os.open(component, directory_flags, dir_fd=caddy_fd)
            os.close(child_fd)
    finally:
        os.close(caddy_fd)

    owned_paths = [
        ("configs", 1000, 1000, True),
        ("caddy", account.pw_uid, account.pw_gid, True),
        ("scripts", account.pw_uid, account.pw_gid, True),
        ("logs", account.pw_uid, account.pw_gid, False),
    ]
    for relative_path, uid, gid, recursive in owned_paths:
        current_fd = os.dup(app_fd)
        try:
            for component in relative_path.split("/"):
                try:
                    child_fd = os.open(component, directory_flags, dir_fd=current_fd)
                except FileNotFoundError:
                    os.mkdir(component, 0o755, dir_fd=current_fd)
                    child_fd = os.open(component, directory_flags, dir_fd=current_fd)
                os.close(current_fd)
                current_fd = child_fd
            if recursive:
                chown_tree(current_fd, uid, gid)
            os.fchown(current_fd, uid, gid)
        finally:
            os.close(current_fd)
finally:
    os.close(app_fd)
PYTHON

printf -v cmd 'sudo python3 -c %q %q %q' \
  "${prepare_app_dir_python}" "${APP_DIR}" "${SSH_USER}"
remote "${cmd}" </dev/null || fail "Could not prepare ${APP_DIR} on ${target_label}."

log "Uploading deployment assets..."
put "${REPO_ROOT}/${COMPOSE_SOURCE}" "${APP_DIR}/compose.yaml" 0644
put "${REPO_ROOT}/deploy/vm/Caddyfile" "${APP_DIR}/caddy/Caddyfile" 0644
put "${REPO_ROOT}/scripts/deploy/vm-deploy.sh" "${APP_DIR}/scripts/vm-deploy.sh" 0755

# The secret goes through the same private-temp-then-rename path: it is created
# under umask 077, so it is never readable by group/other, even briefly.
log "Installing the runtime configuration..."
put "${ENV_FILE}" "${APP_DIR}/.env.runtime" 0600

log "Verifying installed permissions..."
printf -v cmd "stat -c '%%a %%U:%%G %%n' -- %q" "${APP_DIR}/.env.runtime"
remote "${cmd}" </dev/null

if [ "${USE_IAP}" = true ]; then
  next_step="./scripts/deploy/deploy-gcp.sh v1.2.3"
else
  printf -v cmd '%q %q' "${APP_DIR}/scripts/vm-deploy.sh" "v1.2.3"
  next_step="ssh ${SSH_USER}@${SSH_HOST} ${cmd}"
fi

cat <<EOF

[vm-bootstrap] Done. Deploy a released version with:

  ${next_step}

The runtime configuration is installed at ${APP_DIR}/.env.runtime with mode 0600.
It is not stored in OpenTofu state and is not part of any repository file.
EOF
