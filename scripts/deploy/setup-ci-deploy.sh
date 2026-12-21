#!/usr/bin/env bash
#
# One-time setup (and key rotation) for deploys from GitHub Actions (ADR 0010).
#
# Runs on the maintainer's machine, after `tofu apply` has created the keyless
# Google identity (ci_deploy_github_repository_id set in terraform.tfvars).
# It:
#
#   1. generates a fresh ed25519 deploy key in a private temporary directory;
#   2. installs it on the host, through IAP with the maintainer's own access,
#      for a dedicated `ci-deploy` user that has no password and whose only
#      authorized key is bound to a forced command (vm-ci-deploy-gate.sh): it
#      can deploy a tag, roll back, or read /health, nothing else. The one
#      sudoers rule lets it run vm-deploy.sh as the application owner;
#   3. configures the GitHub `cloud-vm-production` environment: required
#      reviewer (you), deployments only from main and v* tags, the deploy key
#      as an environment secret and the non-secret GCP identifiers as
#      environment variables;
#   4. pins the host's SSH public keys, read over your own pinned admin
#      connection, in the VM_CI_DEPLOY_KNOWN_HOSTS environment variable, for
#      instances whose guest agent publishes none in guest attributes;
#   5. deletes the local copy of the private key.
#
# Running it again rotates the key: the host and the GitHub secret both get the
# new one and the old one stops working. --revoke removes the host access and
# the GitHub secret.
#
#   ./setup-ci-deploy.sh                 set up or rotate
#   ./setup-ci-deploy.sh --enable-cd     also deploy every release after approval
#   ./setup-ci-deploy.sh --pin-host-key  only refresh the pinned host keys
#   ./setup-ci-deploy.sh --revoke        remove CI deploy access
#
# Requires: gcloud (authenticated, IAP access), gh (authenticated, repo admin),
# ssh-keygen, tofu (to read the outputs) unless every GCP_* value is set.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
TOFU_DIR="${TOFU_DIR:-${REPO_ROOT}/infra/environments/gcp}"

GITHUB_ENVIRONMENT="${GITHUB_ENVIRONMENT:-cloud-vm-production}"
ADMIN_USER="${ADMIN_USER:-ubuntu}"
APP_USER="${APP_USER:-ubuntu}"
APP_DIR="${APP_DIR:-/opt/python-tts}"
CI_USER="${CI_USER:-ci-deploy}"
GATE_PATH="/usr/local/sbin/python-tts-ci-deploy"
SUDOERS_PATH="/etc/sudoers.d/python-tts-ci-deploy"
# The maintainer's own key, as for deploy-gcp.sh and vm-bootstrap-env.sh.
GCP_SSH_KEY_FILE="${GCP_SSH_KEY_FILE:-${HOME}/.ssh/python-tts-gcp}"

ENABLE_CD=false
REVOKE=false
PIN_ONLY=false

log() { printf '[setup-ci-deploy] %s\n' "$*"; }
fail() {
  printf '[setup-ci-deploy] ERROR: %s\n' "$1" >&2
  exit "${2:-1}"
}

usage() {
  sed -n '2,/^set -euo/p' "$0" | sed -e 's/^# \{0,1\}//' -e '/^set -euo/d'
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --enable-cd) ENABLE_CD=true ;;
    --revoke) REVOKE=true ;;
    --pin-host-key) PIN_ONLY=true ;;
    -h | --help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      fail "Unknown argument: $1"
      ;;
  esac
  shift
done

for tool in gcloud gh ssh-keygen; do
  command -v "${tool}" >/dev/null 2>&1 || fail "'${tool}' is required."
done
[ -f "${GCP_SSH_KEY_FILE}" ] && [ -f "${GCP_SSH_KEY_FILE}.pub" ] \
  || fail "Your admin key ${GCP_SSH_KEY_FILE} (and .pub) is required, as for deploy-gcp.sh."

for name in CI_USER APP_USER ADMIN_USER; do
  [[ "${!name}" =~ ^[a-z_][a-z0-9_-]*$ ]] || fail "${name} '${!name}' is not a valid user name."
done
[[ "${APP_DIR}" =~ ^/[A-Za-z0-9._/-]+$ ]] || fail "APP_DIR '${APP_DIR}' must be an absolute path without spaces."

# --- Settings from OpenTofu outputs -------------------------------------------
tofu_setting() {
  local key="$1"
  if [ -z "${TOFU_SETTINGS:-}" ]; then
    command -v tofu >/dev/null 2>&1 \
      || fail "Set GCP_PROJECT, GCP_ZONE, GCP_INSTANCE, GCP_WORKLOAD_IDENTITY_PROVIDER and GCP_DEPLOY_SERVICE_ACCOUNT, or install tofu to read them."
    TOFU_SETTINGS="$(tofu -chdir="${TOFU_DIR}" output -json ci_deploy_settings)" \
      || fail "Could not read 'ci_deploy_settings' from OpenTofu in ${TOFU_DIR}. Run 'tofu apply' first."
  fi
  python3 -c 'import json,sys; print(json.loads(sys.argv[1]).get(sys.argv[2], ""))' "${TOFU_SETTINGS}" "${key}"
}

for name in GCP_PROJECT GCP_ZONE GCP_INSTANCE GCP_WORKLOAD_IDENTITY_PROVIDER GCP_DEPLOY_SERVICE_ACCOUNT; do
  if [ -z "${!name:-}" ]; then
    printf -v "${name}" '%s' "$(tofu_setting "${name}")"
  fi
  [ -n "${!name}" ] || fail "${name} is empty. Set ci_deploy_github_repository_id in terraform.tfvars and run 'tofu apply'."
done

REPOSITORY="${GITHUB_REPOSITORY:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}"

# --- Remote execution through IAP with the maintainer's access ----------------
remote_root() {
  # stdin carries the script; arguments are passed escaped to `bash -s`.
  local args=() arg quoted
  for arg in "$@"; do
    printf -v quoted '%q' "${arg}"
    args+=("${quoted}")
  done
  gcloud compute ssh "${ADMIN_USER}@${GCP_INSTANCE}" \
    --zone "${GCP_ZONE}" --project "${GCP_PROJECT}" \
    --tunnel-through-iap \
    --ssh-key-file "${GCP_SSH_KEY_FILE}" \
    --strict-host-key-checking=yes \
    --quiet \
    --command "sudo bash -s -- ${args[*]}"
}

# The host's public keys, read as root over the admin connection, which
# --strict-host-key-checking=yes already pins: CI trusts what you trust.
pin_host_keys() {
  local keys
  log "Pinning the SSH host keys of ${GCP_INSTANCE} for GitHub Actions..."
  keys="$(remote_root <<'REMOTE'
set -euo pipefail
for key in /etc/ssh/ssh_host_*_key.pub; do
  [ -f "${key}" ] && awk '{ print $1, $2 }' "${key}"
done
REMOTE
)"
  keys="$(awk 'NF == 2 && $1 ~ /^(ssh-ed25519|ecdsa-sha2-nistp(256|384|521)|ssh-rsa)$/ && $2 ~ /^[A-Za-z0-9+\/]+=*$/' <<<"${keys}")"
  [ -n "${keys}" ] || fail "Read no SSH host key from ${GCP_INSTANCE}."
  gh variable set VM_CI_DEPLOY_KNOWN_HOSTS --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" --body "${keys}"
  while read -r type key; do
    log "  ${type} $(printf '%s %s\n' "${type}" "${key}" | ssh-keygen -lf - | awk '{ print $2 }')"
  done <<<"${keys}"
}

if [ "${PIN_ONLY}" = true ]; then
  pin_host_keys
  log "Done. Re-run the failed deploy from GitHub."
  exit 0
fi

if [ "${REVOKE}" = true ]; then
  log "Removing ${CI_USER}'s key, sudoers rule and forced command on ${GCP_INSTANCE}..."
  remote_root "${CI_USER}" "${GATE_PATH}" "${SUDOERS_PATH}" <<'REMOTE'
set -euo pipefail
ci_user="$1"; gate="$2"; sudoers="$3"
home="$(getent passwd "${ci_user}" | cut -d: -f6 || true)"
[ -z "${home}" ] || rm -f -- "${home}/.ssh/authorized_keys"
rm -f -- "${sudoers}" "${gate}"
echo "removed"
REMOTE
  gh secret delete VM_CI_DEPLOY_SSH_KEY --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" || true
  gh variable delete CD_DEPLOY_AFTER_RELEASE --repo "${REPOSITORY}" >/dev/null 2>&1 || true
  gh variable delete VM_CI_DEPLOY_KNOWN_HOSTS --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" >/dev/null 2>&1 || true
  log "CI deploy access revoked. To remove the Google identity as well, clear ci_deploy_github_repository_id and run 'tofu apply'."
  exit 0
fi

# --- 1. Fresh deploy key --------------------------------------------------------
umask 077
work_dir="$(mktemp -d)"
cleanup() {
  if [ -f "${work_dir}/key" ]; then
    # Overwrite before unlinking where shred exists; the key only ever needs to
    # exist long enough to reach the GitHub secret.
    if command -v shred >/dev/null 2>&1; then
      shred -u "${work_dir}/key" 2>/dev/null || rm -f "${work_dir}/key"
    else
      rm -f "${work_dir}/key"
    fi
  fi
  rm -rf "${work_dir}"
}
trap cleanup EXIT

ssh-keygen -q -t ed25519 -N '' -C "python-tts-ci-deploy@github-actions $(date -u +%Y-%m-%d)" -f "${work_dir}/key"
public_key="$(cat "${work_dir}/key.pub")"

# --- 2. Host side -----------------------------------------------------------------
gate_b64="$(base64 <"${SCRIPT_DIR}/vm-ci-deploy-gate.sh" | tr -d '\n')"

log "Installing the ${CI_USER} account and forced command on ${GCP_INSTANCE} (via IAP)..."
remote_root "${CI_USER}" "${APP_USER}" "${APP_DIR}" "${GATE_PATH}" "${SUDOERS_PATH}" "${public_key}" "${gate_b64}" <<'REMOTE'
set -euo pipefail
ci_user="$1"; app_user="$2"; app_dir="$3"; gate="$4"; sudoers="$5"; public_key="$6"; gate_b64="$7"

[ -x "${app_dir}/scripts/vm-deploy.sh" ] || { echo "missing ${app_dir}/scripts/vm-deploy.sh; run vm-bootstrap-env.sh first" >&2; exit 1; }
id "${app_user}" >/dev/null 2>&1 || { echo "missing application user ${app_user}" >&2; exit 1; }

# A system account with a real shell (sshd runs the forced command through it),
# a locked password, and no group that grants docker or sudo.
if ! id "${ci_user}" >/dev/null 2>&1; then
  useradd --system --create-home --home-dir "/var/lib/${ci_user}" --shell /bin/sh "${ci_user}"
fi
passwd -l "${ci_user}" >/dev/null
home="$(getent passwd "${ci_user}" | cut -d: -f6)"

# Forced command, root-owned so neither account can change it.
tmp="$(mktemp "${gate}.XXXXXX")"
printf '%s' "${gate_b64}" | base64 -d \
  | sed -e "s#__APP_USER__#${app_user}#" -e "s#__APP_DIR__#${app_dir}#" >"${tmp}"
bash -n "${tmp}"
chown root:root "${tmp}"
chmod 0755 "${tmp}"
mv -f -- "${tmp}" "${gate}"

# authorized_keys owned by root: the account cannot add keys or drop the
# restriction. `restrict` disables forwarding, pty, X11 and agent forwarding.
install -d -o root -g root -m 0755 "${home}/.ssh"
printf 'restrict,command="%s" %s\n' "${gate}" "${public_key}" >"${home}/.ssh/authorized_keys.new"
chown root:root "${home}/.ssh/authorized_keys.new"
chmod 0644 "${home}/.ssh/authorized_keys.new"
mv -f -- "${home}/.ssh/authorized_keys.new" "${home}/.ssh/authorized_keys"

# One rule: run vm-deploy.sh as the application owner. Validated before use so
# a malformed file can never break sudo on the host.
tmp="$(mktemp /etc/sudoers.d/.python-tts-ci-deploy.XXXXXX)"
printf '%s ALL=(%s) NOPASSWD: %s/scripts/vm-deploy.sh\n' "${ci_user}" "${app_user}" "${app_dir}" >"${tmp}"
chmod 0440 "${tmp}"
visudo -cf "${tmp}" >/dev/null
mv -f -- "${tmp}" "${sudoers}"

echo "host ready"
REMOTE

# --- 3. GitHub environment, secret and variables ----------------------------------
reviewer_id="$(gh api user --jq .id)"
log "Protecting the ${GITHUB_ENVIRONMENT} environment (required reviewer, main and v* only)..."
gh api -X PUT "repos/${REPOSITORY}/environments/${GITHUB_ENVIRONMENT}" --input - >/dev/null <<JSON
{
  "reviewers": [{"type": "User", "id": ${reviewer_id}}],
  "prevent_self_review": false,
  "deployment_branch_policy": {"protected_branches": false, "custom_branch_policies": true}
}
JSON
existing_policies="$(gh api "repos/${REPOSITORY}/environments/${GITHUB_ENVIRONMENT}/deployment-branch-policies" \
  --jq '.branch_policies[] | "\(.type):\(.name)"')"
for policy in branch:main tag:v*; do
  if ! grep -qxF "${policy}" <<<"${existing_policies}"; then
    gh api -X POST "repos/${REPOSITORY}/environments/${GITHUB_ENVIRONMENT}/deployment-branch-policies" \
      -f "name=${policy#*:}" -f "type=${policy%%:*}" >/dev/null
  fi
done

log "Storing the deploy key as an environment secret..."
gh secret set VM_CI_DEPLOY_SSH_KEY --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" <"${work_dir}/key"

for name in GCP_PROJECT GCP_ZONE GCP_INSTANCE GCP_WORKLOAD_IDENTITY_PROVIDER GCP_DEPLOY_SERVICE_ACCOUNT; do
  gh variable set "${name}" --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" --body "${!name}"
done
gh variable set VM_CI_DEPLOY_USER --env "${GITHUB_ENVIRONMENT}" --repo "${REPOSITORY}" --body "${CI_USER}"
pin_host_keys

if [ "${ENABLE_CD}" = true ]; then
  gh variable set CD_DEPLOY_AFTER_RELEASE --repo "${REPOSITORY}" --body true
  log "Every release will now ask for approval to deploy."
fi

log "Done. The local private key is deleted on exit; only GitHub holds it."
log "Check it end to end without changing production:"
log "  gh workflow run deploy-vm.yml --repo ${REPOSITORY} -f release_tag=v1.2.3 -f dry_run=true"
