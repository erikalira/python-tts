#!/usr/bin/env bash
#
# Install the runtime configuration and deployment assets on a single-node
# Docker host, then set restrictive permissions on the secret-bearing file.
# Works for any supported target:
#
#   GCP e2-micro   --iap    SSH is admitted only through Identity-Aware Proxy
#                           (firewall python-tts-allow-ssh, 35.235.240.0/20).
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
  --ssh-key <path>    SSH private key, --host only (default: ssh agent / ~/.ssh)
  --app-dir <path>    Remote application directory (default: /opt/python-tts)
  -h, --help          Show this help

Environment overrides for --iap:
  GCP_INSTANCE (python-tts-bot), GCP_ZONE (us-central1-a), GCP_PROJECT

With --host, host key verification is never disabled. If the host is unknown,
add it to known_hosts first:
  ssh-keyscan -H <host> >> ~/.ssh/known_hosts
With --iap, gcloud pins the host key per instance.
USAGE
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

# APP_DIR is created and chowned with sudo on the host, so it must be a
# dedicated, absolute directory: at least two components, no ".." or "." and no
# blank component, and never a system directory (with or without trailing slash).
case "${APP_DIR}" in
  / | /opt | /home | /usr | /var | /etc | /root | /srv | /tmp \
    | /opt/ | /home/ | /usr/ | /var/ | /etc/ | /root/ | /srv/ | /tmp/)
    fail "--app-dir '${APP_DIR}' is a system directory; use a dedicated one such as /opt/python-tts."
    ;;
esac
[[ "${APP_DIR}" =~ ^/[^/]+(/[^/]+)+/?$ ]] \
  || fail "--app-dir must be an absolute path with at least two components, e.g. /opt/python-tts (got '${APP_DIR}')."
IFS=/ read -r -a app_dir_parts <<<"${APP_DIR}"
for part in "${app_dir_parts[@]}"; do
  case "${part}" in
    .. | .) fail "--app-dir must not contain '.' or '..' components (got '${APP_DIR}')." ;;
  esac
  if [ -n "${part}" ] && [ -z "${part//[[:space:]]/}" ]; then
    fail "--app-dir must not contain a blank component (got '${APP_DIR}')."
  fi
done
APP_DIR="${APP_DIR%/}"
[ "${SSH_HOST#-}" = "${SSH_HOST}" ] || fail "--host must not start with '-'."

if [ "${USE_IAP}" = true ]; then
  [ -z "${SSH_HOST}" ] || { usage >&2; fail "--iap and --host are mutually exclusive."; }
  [ -z "${SSH_KEY}" ] || { usage >&2; fail "--ssh-key does not apply to --iap; gcloud manages its own key."; }
  command -v gcloud >/dev/null 2>&1 \
    || fail "'gcloud' is required for --iap: install the Google Cloud CLI and run 'gcloud auth login'."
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

# StrictHostKeyChecking is deliberately left at its default. Disabling it would
# accept any key presented and allow a man-in-the-middle to capture the tokens
# this script uploads.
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
    fail "Cannot reach ${GCP_INSTANCE} through IAP. Check 'gcloud auth login', the IAP-tunnel IAM role (roles/iap.tunnelResourceAccessor) and the python-tts-allow-ssh firewall rule (35.235.240.0/20)."
  fi
  fail "Cannot reach ${SSH_HOST} over SSH. For the GCP host use --iap (its firewall only admits IAP); for a direct host check the address allowlist and known_hosts. Check 'gcloud auth login' and the IAP-tunnel IAM role if this is GCP."
fi

log "Verifying the host is a prepared Docker host..."
remote "command -v docker >/dev/null && docker compose version >/dev/null" </dev/null \
  || fail "Docker or the Compose plugin is not ready on ${target_label}. Wait for cloud-init to finish, then retry."

log "Ensuring ${APP_DIR} exists..."
# Ownership is limited to what this script manages: APP_DIR itself and logs/
# (not recursive) and the caddy/ and scripts/ trees. configs/ belongs to the
# bot's container user.
printf -v cmd 'sudo mkdir -p -- %q %q %q %q %q && sudo chown -- %q:%q %q %q && sudo chown -R -- %q:%q %q %q && sudo chown -R 1000:1000 -- %q' \
  "${APP_DIR}/configs" "${APP_DIR}/caddy/data" "${APP_DIR}/caddy/config" "${APP_DIR}/scripts" "${APP_DIR}/logs" \
  "${SSH_USER}" "${SSH_USER}" "${APP_DIR}" "${APP_DIR}/logs" \
  "${SSH_USER}" "${SSH_USER}" "${APP_DIR}/caddy" "${APP_DIR}/scripts" \
  "${APP_DIR}/configs"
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
