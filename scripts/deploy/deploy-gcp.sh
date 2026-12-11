#!/usr/bin/env bash
#
# Deploy a released bot image to the GCP e2-micro host.
#
# Runs on the maintainer's machine. Deploys stay manual (see ADR 0009 and
# docs/deploy/SMALL_CLOUD_VM_DEPLOY.md). Production SSH goes through Identity-Aware Proxy: the firewall
# only admits Google's IAP range on port 22, so a direct `ssh <ip>` times out.
# This script removes the manual steps around vm-deploy.sh:
#
#   - optionally waits for the Release workflow of the tag to finish;
#   - checks that the instance is RUNNING;
#   - connects with `gcloud compute ssh --tunnel-through-iap`, which addresses
#     the instance by name (the ephemeral public IP is irrelevant) and pins the
#     host key per instance ID in ~/.ssh/google_compute_known_hosts;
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

Connects through IAP with `gcloud compute ssh --tunnel-through-iap`.

Environment overrides:
  GCP_INSTANCE (python-tts-bot), GCP_ZONE (us-central1-a), GCP_PROJECT,
  DEPLOY_USER (ubuntu), APP_DIR (/opt/python-tts),
  RELEASE_WORKFLOW (release.yml)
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
    --quiet \
    --command "$1"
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
    && ! printf '%s' "${target}" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$'; then
    fail "Invalid release tag '${target}'. Expected a semantic tag such as v1.2.5."
  fi

  # Checked before waiting on the release, so a missing CLI fails in seconds,
  # not after the workflow finishes.
  require gcloud "install the Google Cloud CLI and run 'gcloud auth login'."
  [ -n "${GCP_PROJECT}" ] && project_args=(--project "${GCP_PROJECT}")

  if [ "${check_only}" = true ]; then
    check_instance
    log "Instance ${GCP_INSTANCE} (${GCP_ZONE}) is RUNNING."
    return 0
  fi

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
    fail "SSH through IAP to ${GCP_INSTANCE} failed. Check 'gcloud auth login', the IAP-tunnel IAM role and the python-tts-allow-ssh firewall rule (35.235.240.0/20)." 3
  fi
  [ "${rc}" -eq 0 ] || fail "vm-deploy.sh (or gcloud) exited with ${rc}. Roll back with: $0 --rollback" 2

  local health
  health="$(remote "curl --fail --silent --max-time 10 http://127.0.0.1:10000/health")" \
    || fail "Deploy reported success but /health is not answering. Roll back with: $0 --rollback" 2
  log "Health: ${health}"
}

main "$@"
