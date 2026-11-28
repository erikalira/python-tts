#!/usr/bin/env bash
#
# One-command deploy of a released bot image to the GCP e2-micro host.
#
# Runs on the maintainer's machine. Deploys stay manual and SSH stays
# allowlisted to the maintainer's address (see AGENTS.md and ADR 0008); this
# script only removes the manual steps around vm-deploy.sh:
#
#   - optionally waits for the Release workflow of the tag to finish;
#   - resolves the instance's current public IP through gcloud, because the
#     ephemeral IP changes whenever the instance is stopped or recreated;
#   - pins the SSH host key to the instance name instead of the IP, so an IP
#     change does not trigger a host key prompt while a substituted host still
#     fails verification;
#   - runs vm-deploy.sh on the host and prints the resulting /health.
#
#   ./deploy-gcp.sh v1.2.5            deploy a released tag
#   ./deploy-gcp.sh --wait v1.2.5     wait for its Release workflow first
#   ./deploy-gcp.sh --rollback        redeploy the recorded previous version
#
# Exit codes: 0 success, 1 usage or validation failure, 2 remote deploy
# failure, 3 SSH connection failure.
set -euo pipefail

GCP_INSTANCE="${GCP_INSTANCE:-python-tts-bot}"
GCP_ZONE="${GCP_ZONE:-us-central1-a}"
GCP_PROJECT="${GCP_PROJECT:-}"
DEPLOY_USER="${DEPLOY_USER:-ubuntu}"
DEPLOY_HOST="${DEPLOY_HOST:-}"
APP_DIR="${APP_DIR:-/opt/python-tts}"
RELEASE_WORKFLOW="${RELEASE_WORKFLOW:-release.yml}"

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

Options:
  --wait          Wait for the tag's Release workflow run to succeed (needs gh)
  --host <ip>     Skip gcloud lookup and connect to this address
  -h, --help      Show this help

Environment overrides:
  GCP_INSTANCE (python-tts-bot), GCP_ZONE (us-central1-a), GCP_PROJECT,
  DEPLOY_USER (ubuntu), DEPLOY_HOST, APP_DIR (/opt/python-tts),
  RELEASE_WORKFLOW (release.yml)
USAGE
}

require() {
  command -v "$1" >/dev/null 2>&1 || fail "'$1' is required: $2"
}

resolve_host() {
  if [ -n "${DEPLOY_HOST}" ]; then
    printf '%s' "${DEPLOY_HOST}"
    return
  fi

  require gcloud "install the Google Cloud CLI, or pass --host <ip>."

  local project_args=()
  [ -n "${GCP_PROJECT}" ] && project_args=(--project "${GCP_PROJECT}")

  local status ip
  if ! status="$(gcloud compute instances describe "${GCP_INSTANCE}" \
    --zone "${GCP_ZONE}" "${project_args[@]}" --format='value(status)' 2>&1)"; then
    fail "Could not describe instance ${GCP_INSTANCE} in ${GCP_ZONE}: ${status}"
  fi
  [ "${status}" = "RUNNING" ] || fail "Instance ${GCP_INSTANCE} is ${status}, not RUNNING."

  ip="$(gcloud compute instances describe "${GCP_INSTANCE}" \
    --zone "${GCP_ZONE}" "${project_args[@]}" \
    --format='value(networkInterfaces[0].accessConfigs[0].natIP)')"
  [ -n "${ip}" ] || fail "Instance ${GCP_INSTANCE} has no public IP."
  printf '%s' "${ip}"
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
  local wait_release=false target=""

  while [ "$#" -gt 0 ]; do
    case "$1" in
      --wait) wait_release=true ;;
      --host)
        [ "$#" -ge 2 ] || fail "--host needs an address."
        DEPLOY_HOST="$2"
        shift
        ;;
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

  [ -n "${target}" ] || {
    usage >&2
    exit 1
  }

  # Validated here as well as on the host: the value is interpolated into the
  # remote command, so only a strict semantic tag may reach it.
  if [ "${target}" != "--rollback" ] \
    && ! printf '%s' "${target}" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$'; then
    fail "Invalid release tag '${target}'. Expected a semantic tag such as v1.2.5."
  fi

  if [ "${wait_release}" = true ]; then
    [ "${target}" != "--rollback" ] || fail "--wait applies to a release tag, not --rollback."
    wait_for_release "${target}"
  fi

  local host
  host="$(resolve_host)"
  log "Target: ${DEPLOY_USER}@${host} (${GCP_INSTANCE})"

  # HostKeyAlias keys known_hosts by instance name, so the pinned key survives
  # an ephemeral IP change. StrictHostKeyChecking stays at its default: the
  # first connection asks to confirm the key, later ones verify it.
  local ssh_opts=(-o "HostKeyAlias=${GCP_INSTANCE}" -o ConnectTimeout=15)

  # Built and escaped locally on purpose: the remote shell receives literal
  # values, so an APP_DIR override cannot inject commands on the host.
  local remote_cmd
  printf -v remote_cmd '%q %q' "${APP_DIR}/scripts/vm-deploy.sh" "${target}"

  local rc=0
  # shellcheck disable=SC2029  # client-side expansion is intended; values escaped above
  ssh "${ssh_opts[@]}" "${DEPLOY_USER}@${host}" "${remote_cmd}" || rc=$?

  if [ "${rc}" -eq 255 ]; then
    fail "SSH to ${host} failed. If your public IP changed, update ssh_allowed_cidrs in infra/environments/gcp/terraform.tfvars and run 'tofu apply'." 3
  fi
  [ "${rc}" -eq 0 ] || fail "vm-deploy.sh exited with ${rc}. Roll back with: $0 --rollback" 2

  local health
  health="$(ssh "${ssh_opts[@]}" "${DEPLOY_USER}@${host}" \
    "curl --fail --silent --max-time 10 http://127.0.0.1:10000/health")" \
    || fail "Deploy reported success but /health is not answering." 2
  log "Health: ${health}"
}

main "$@"
