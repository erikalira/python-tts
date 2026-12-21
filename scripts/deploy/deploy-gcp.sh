#!/usr/bin/env bash
#
# Deploy a released bot image to the GCP e2-micro host.
#
# Runs on the maintainer's machine. The GitHub path is the Deploy Cloud VM
# workflow (ADR 0010); both run vm-deploy.sh on the host (see ADR 0009 and
# docs/deploy/SMALL_CLOUD_VM_DEPLOY.md). Production SSH goes through Identity-Aware Proxy: the firewall
# only admits Google's IAP range on port 22, so a direct `ssh <ip>` times out.
# This script removes the manual steps around vm-deploy.sh:
#
#   - optionally waits for the Release workflow of the tag to finish;
#   - checks that the instance is RUNNING;
#   - connects with `gcloud compute ssh --tunnel-through-iap`, which addresses
#     the instance by name (the ephemeral public IP is irrelevant), with the
#     maintainer's key (GCP_SSH_KEY_FILE) and strict host key checking: the key
#     is pinned per instance ID in ~/.ssh/google_compute_known_hosts, seeded
#     from the host keys the guest agent publishes (guest attributes);
#   - runs vm-deploy.sh on the host and prints the resulting /health.
#
#   ./deploy-gcp.sh v1.2.5            deploy a released tag
#   ./deploy-gcp.sh --wait v1.2.5     wait for its Release workflow first
#   ./deploy-gcp.sh --rollback        redeploy the recorded previous version
#   ./deploy-gcp.sh --check           only check the instance (no SSH, no deploy)
#
# Exit codes: 0 success, 1 usage or validation failure, 2 remote deploy
# failure, 3 SSH/IAP connection failure.
set -euo pipefail

GCP_INSTANCE="${GCP_INSTANCE:-python-tts-bot}"
GCP_ZONE="${GCP_ZONE:-us-central1-a}"
GCP_PROJECT="${GCP_PROJECT:-}"
DEPLOY_USER="${DEPLOY_USER:-ubuntu}"
APP_DIR="${APP_DIR:-/opt/python-tts}"
RELEASE_WORKFLOW="${RELEASE_WORKFLOW:-release.yml}"
# The maintainer's key (its .pub is var.ssh_public_key in OpenTofu). Passing it
# stops gcloud from generating a passphrase-less ~/.ssh/google_compute_engine
# and pushing it into metadata.
GCP_SSH_KEY_FILE="${GCP_SSH_KEY_FILE:-${HOME}/.ssh/python-tts-gcp}"
GCP_STRICT_HOST_KEY_CHECKING="${GCP_STRICT_HOST_KEY_CHECKING:-yes}"

log() {
  printf '[deploy-gcp] %s\n' "$*"
}

fail() {
  printf '[deploy-gcp] ERROR: %s\n' "$1" >&2
  exit "${2:-1}"
}

usage() {
  cat <<'USAGE'
Usage:
  deploy-gcp.sh [options] <release_tag>   Deploy a released tag, e.g. v1.2.5
  deploy-gcp.sh [options] --rollback      Redeploy the recorded previous version
  deploy-gcp.sh --check                   Only check that gcloud can describe the
                                          instance and that it is RUNNING

Options:
  --wait          Wait for the tag's Release workflow run to succeed (needs gh)
  -h, --help      Show this help

Connects through IAP with `gcloud compute ssh --tunnel-through-iap`, using your
own key (--ssh-key-file) and --strict-host-key-checking. The private key and its
.pub must exist (gcloud would otherwise generate a new key); a passphrase is
prompted on /dev/tty or served by ssh-agent.

Environment overrides:
  GCP_INSTANCE (python-tts-bot), GCP_ZONE (us-central1-a), GCP_PROJECT,
  DEPLOY_USER (ubuntu), APP_DIR (/opt/python-tts),
  RELEASE_WORKFLOW (release.yml),
  GCP_SSH_KEY_FILE (~/.ssh/python-tts-gcp),
  GCP_STRICT_HOST_KEY_CHECKING (yes; only yes or ask are accepted)
USAGE
}

require() {
  command -v "$1" >/dev/null 2>&1 || fail "'$1' is required: $2"
}

project_args=()

check_instance() {
  local status
  # No stdin: a prompt must fail, not hang. Only stdout is captured: gcloud
  # warnings and errors go to stderr and must not be read as part of the status.
  if ! status="$(gcloud compute instances describe "${GCP_INSTANCE}" \
    --zone "${GCP_ZONE}" ${project_args[@]+"${project_args[@]}"} --format='value(status)' </dev/null)"; then
    fail "Could not describe instance ${GCP_INSTANCE} in ${GCP_ZONE} (see the gcloud error above)."
  fi
  [ "${status}" = "RUNNING" ] || fail "Instance ${GCP_INSTANCE} is ${status}, not RUNNING."
}

# Runs one already-escaped command on the host through IAP. gcloud hands the
# string to the remote shell unchanged, so callers escape values with %q.
remote() {
  gcloud compute ssh "${DEPLOY_USER}@${GCP_INSTANCE}" \
    --zone "${GCP_ZONE}" ${project_args[@]+"${project_args[@]}"} \
    --tunnel-through-iap \
    --ssh-key-file "${GCP_SSH_KEY_FILE}" \
    --strict-host-key-checking="${GCP_STRICT_HOST_KEY_CHECKING}" \
    --quiet \
    --command "$1"
}

# Refuses to continue unless the private key and its .pub exist: gcloud
# generates (and publishes) a new passphrase-less key when either is missing.
# A key that opens without a passphrase is warned about, not blocked.
check_ssh_key() {
  local key="${GCP_SSH_KEY_FILE}"
  [ -f "${key}" ] || fail "SSH key not found: ${key}. Create it with 'ssh-keygen -t ed25519 -f ${key}' and use its .pub as ssh_public_key in OpenTofu (or set GCP_SSH_KEY_FILE)."
  [ -f "${key}.pub" ] || fail "Public key not found: ${key}.pub. Regenerate it with 'ssh-keygen -y -f ${key} > ${key}.pub'; gcloud would otherwise create a new key."
  if command -v ssh-keygen >/dev/null 2>&1 && ssh-keygen -y -P '' -f "${key}" >/dev/null 2>&1; then
    log "WARNING: ${key} has no passphrase. Protect it with: ssh-keygen -p -f ${key}"
  fi
  case "${GCP_STRICT_HOST_KEY_CHECKING}" in
    yes | ask) ;;
    *) fail "GCP_STRICT_HOST_KEY_CHECKING must be 'yes' or 'ask' (got '${GCP_STRICT_HOST_KEY_CHECKING}'); host key checking is never disabled." ;;
  esac
}

wait_for_release() {
  local tag="$1"
  require gh "install the GitHub CLI, or drop --wait."

  log "Looking for the ${RELEASE_WORKFLOW} run of ${tag}..."
  local run_id="" attempt
  # A freshly pushed tag can take a few seconds to register its run.
  for attempt in 1 2 3 4 5 6; do
    run_id="$(gh run list --workflow "${RELEASE_WORKFLOW}" --branch "${tag}" \
      --limit 1 --json databaseId --jq '.[0].databaseId // empty')"
    [ -n "${run_id}" ] && break
    [ "${attempt}" -lt 6 ] && sleep 10
  done
  [ -n "${run_id}" ] || fail "No ${RELEASE_WORKFLOW} run found for ${tag}. Was the tag pushed?"

  log "Waiting for run ${run_id}..."
  gh run watch "${run_id}" --exit-status --interval 15 >/dev/null \
    || fail "Release run ${run_id} for ${tag} did not succeed. Not deploying."
  log "Release ${tag} published."
}

main() {
  local wait_release=false check_only=false target=""

  while [ "$#" -gt 0 ]; do
    case "$1" in
      --wait) wait_release=true ;;
      --check) check_only=true ;;
      -h | --help)
        usage
        exit 0
        ;;
      --rollback | v*)
        [ -z "${target}" ] || fail "Pass exactly one release tag or --rollback."
        target="$1"
        ;;
      *)
        usage >&2
        fail "Unknown argument: $1"
        ;;
    esac
    shift
  done

  if [ "${check_only}" = true ]; then
    { [ -z "${target}" ] && [ "${wait_release}" = false ]; } \
      || fail "--check takes no release tag, --rollback or --wait."
  elif [ -z "${target}" ]; then
    usage >&2
    exit 1
  fi

  # Validated here as well as on the host: the value is interpolated into the
  # remote command, so only a strict semantic tag may reach it.
  if [ "${check_only}" = false ] && [ "${target}" != "--rollback" ] \
    && ! grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$' <<< "${target}"; then
    fail "Invalid release tag '${target}'. Expected a semantic tag such as v1.2.5."
  fi

  # Checked before waiting on the release, so a missing CLI fails in seconds,
  # not after the workflow finishes.
  require gcloud "install the Google Cloud CLI and run 'gcloud auth login'."
  [ -n "${GCP_PROJECT}" ] && project_args=(--project "${GCP_PROJECT}")
  # DEPLOY_USER prefixes the gcloud target: a leading '-' would be read as a flag.
  (LC_ALL=C && [[ "${DEPLOY_USER}" =~ ^[A-Za-z_][A-Za-z0-9._-]*$ ]]) \
    || fail "DEPLOY_USER '${DEPLOY_USER}' is not a plain account name (letters, digits, '.', '_', '-')."

  if [ "${check_only}" = true ]; then
    check_instance
    log "Instance ${GCP_INSTANCE} (${GCP_ZONE}) is RUNNING."
    return 0
  fi

  check_ssh_key

  if [ "${wait_release}" = true ]; then
    [ "${target}" != "--rollback" ] || fail "--wait applies to a release tag, not --rollback."
    wait_for_release "${target}"
  fi

  check_instance
  log "Target: ${DEPLOY_USER}@${GCP_INSTANCE} (${GCP_ZONE}, via IAP)"

  # Built and escaped locally on purpose: the remote shell receives literal
  # values, so an APP_DIR override cannot inject commands on the host.
  local remote_cmd
  printf -v remote_cmd '%q %q' "${APP_DIR}/scripts/vm-deploy.sh" "${target}"

  local rc=0
  remote "${remote_cmd}" || rc=$?

  # ssh reports connection failures as 255; gcloud passes that through.
  if [ "${rc}" -eq 255 ]; then
    fail "SSH through IAP to ${GCP_INSTANCE} failed. Check 'gcloud auth login', the IAP-tunnel IAM role and the python-tts-allow-ssh firewall rule (35.235.240.0/20), or the host key is not pinned yet (strict host key checking): see Access -> guest attributes in docs/deploy/SMALL_CLOUD_VM_DEPLOY.md." 3
  fi
  [ "${rc}" -eq 0 ] || fail "vm-deploy.sh (or gcloud) exited with ${rc}. Roll back with: $0 --rollback" 2

  local health
  health="$(remote "curl --fail --silent --max-time 10 http://127.0.0.1:10000/health")" \
    || fail "Deploy reported success but /health is not answering. Roll back with: $0 --rollback" 2
  log "Health: ${health}"
}

main "$@"
