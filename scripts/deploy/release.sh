#!/usr/bin/env bash
#
# Cut a release and deploy it to production in one command.
#
# Runs on the maintainer's machine:
#
#   1. pre-flight: on main, clean tree, level with origin/main, push CI green,
#      the tag is new and matches src/__version__.py, gh/gcloud authenticated,
#      the instance RUNNING and the SSH key (GCP_SSH_KEY_FILE) ready;
#   2. creates and pushes the tag, which starts the Release workflow;
#   3. hands over to deploy-gcp.sh --wait, which waits for that workflow,
#      deploys over IAP and prints /health (or the rollback command).
#
#   ./release.sh v1.4.1          ask for confirmation, then release and deploy
#   ./release.sh --yes v1.4.1    no confirmation prompt
#
# Exit codes: 0 success, 1 pre-flight or usage failure; after the tag is
# pushed, deploy-gcp.sh's exit codes apply (2 deploy failure, 3 SSH/IAP).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
VERSION_FILE="${REPO_ROOT}/src/__version__.py"
REMOTE="${RELEASE_REMOTE:-origin}"
BRANCH="main"
# Set by preflight: the commit verified to be origin/main, and the one tagged.
RELEASE_SHA=""

# git fetch/ls-remote/push have no portable end-of-options marker for the
# remote, so a value that could be read as an option is rejected instead.
case "${REMOTE}" in
  "" | -*)
    printf '[release] ERROR: Invalid RELEASE_REMOTE "%s".\n' "${REMOTE}" >&2
    exit 1
    ;;
esac

log() {
  printf '[release] %s\n' "$*"
}

fail() {
  printf '[release] ERROR: %s\n' "$1" >&2
  exit 1
}

usage() {
  cat <<'USAGE'
Usage:
  release.sh [--yes] <release_tag>   Tag, publish and deploy, e.g. v1.4.1

Options:
  -y, --yes       Do not ask for confirmation before pushing the tag
  -h, --help      Show this help

The tag must equal "v" + __version__ in src/__version__.py; bump and commit
the version on main first. Every workflow run triggered by the push of that
commit must have completed with success, skipped or neutral; otherwise nothing
is tagged. The "Deploy Discord Bot to Windows Server" run is ignored (it is a
deploy, not a gate). Rollback: deploy-gcp.sh --rollback
USAGE
}

# Requires every push-triggered workflow run on <sha> to be finished and
# successful before tagging. It does not wait: a run still in progress fails
# with a "retry when done" message. The tag does not exist yet, so the Release
# workflow of this release cannot be among the runs counted. The one workflow
# named in NON_GATING_WORKFLOW is ignored; everything else stays fail-closed.
NON_GATING_WORKFLOW="Deploy Discord Bot to Windows Server"
check_ci_green() {
  local sha="$1" runs lines

  # "-" stands for a missing conclusion: read with a tab IFS would otherwise
  # collapse the empty field and shift the url into it.
  runs="$(gh run list --commit "${sha}" --event push --limit 100 \
    --json workflowName,status,conclusion,url \
    --jq '.[] | [.workflowName, .status, (.conclusion // "-"), .url] | @tsv')" \
    || fail "Could not list CI runs for ${sha} (gh run list failed)."
  [ -n "${runs}" ] \
    || fail "No CI runs found for ${sha}. Push it to ${REMOTE}/${BRANCH} and wait for CI before releasing."

  local running="" failed="" gated=0 name status conclusion url
  while IFS=$'\t' read -r name status conclusion url; do
    # A deploy on a self-hosted runner, not a gate: a queued run must not block.
    [ "${name}" != "${NON_GATING_WORKFLOW}" ] || continue
    gated=$((gated + 1))
    if [ "${status}" != "completed" ]; then
      running+="  - ${name}: ${status} (${url})"$'\n'
      continue
    fi
    case "${conclusion}" in
      success | skipped | neutral) ;;
      *) failed+="  - ${name}: ${conclusion} (${url})"$'\n' ;;
    esac
  done <<<"${runs}"

  lines="${gated}"
  [ "${gated}" -gt 0 ] \
    || fail "No gating CI runs found for ${sha} (only '${NON_GATING_WORKFLOW}', which is ignored)."
  if [ -n "${failed}" ]; then
    printf '[release] CI did not pass on %s:\n%s' "${sha}" "${failed}" >&2
    [ -z "${running}" ] || printf '[release] Still running:\n%s' "${running}" >&2
    fail "CI failed on ${sha}. Fix it on main before releasing."
  fi
  if [ -n "${running}" ]; then
    printf '[release] CI still running on %s:\n%s' "${sha}" "${running}" >&2
    fail "CI is not finished on ${sha}. Nothing was tagged; retry when it completes."
  fi
  log "CI is green on $(printf '%.7s' "${sha}") (${lines} workflow run(s))."
}

preflight() {
  local tag="$1"

  command -v gh >/dev/null 2>&1 || fail "'gh' is required to wait for the Release workflow."
  command -v gcloud >/dev/null 2>&1 || fail "'gcloud' is required to deploy through IAP."
  gh auth status >/dev/null 2>&1 || fail "gh is not authenticated. Run 'gh auth login'."
  # Same lookup the deploy makes, so a missing login, project or instance fails
  # before the tag exists. Its error text is left visible.
  "${SCRIPT_DIR}/deploy-gcp.sh" --check \
    || fail "The deploy target check failed (see above). Nothing was tagged."

  cd "${REPO_ROOT}"

  local current
  current="$(git rev-parse --abbrev-ref HEAD)"
  [ "${current}" = "${BRANCH}" ] || fail "On '${current}', not '${BRANCH}'."

  [ -z "$(git status --porcelain)" ] || fail "Working tree is not clean. Commit or stash first."

  git fetch --quiet "${REMOTE}" "${BRANCH}" || fail "Could not fetch ${REMOTE}/${BRANCH}."
  local head upstream
  head="$(git rev-parse HEAD)"
  upstream="$(git rev-parse "${REMOTE}/${BRANCH}")"
  [ "${head}" = "${upstream}" ] \
    || fail "HEAD is not ${REMOTE}/${BRANCH}. Push your commits or run 'git pull --ff-only'."

  RELEASE_SHA="${upstream}"

  check_ci_green "${RELEASE_SHA}"

  # deploy-gcp.sh needs this key after the tag is pushed; fail before tagging.
  local ssh_key="${GCP_SSH_KEY_FILE:-${HOME}/.ssh/python-tts-gcp}"
  { [ -f "${ssh_key}" ] && [ -f "${ssh_key}.pub" ]; } \
    || fail "SSH key pair not found: ${ssh_key}(.pub). deploy-gcp.sh needs it (see GCP_SSH_KEY_FILE); nothing was tagged."

  git rev-parse --quiet --verify "refs/tags/${tag}" >/dev/null \
    && fail "Tag ${tag} already exists locally."
  [ -z "$(git ls-remote --tags "${REMOTE}" "refs/tags/${tag}")" ] \
    || fail "Tag ${tag} already exists on ${REMOTE}."

  local version
  version="$(sed -nE 's/^__version__[[:space:]]*=[[:space:]]*"([^"]+)".*/\1/p' "${VERSION_FILE}")"
  [ -n "${version}" ] || fail "Could not read __version__ from ${VERSION_FILE}."
  [ "${tag}" = "v${version}" ] \
    || fail "Tag ${tag} does not match __version__ ${version} (expected v${version})."
}

main() {
  local assume_yes=false tag=""

  while [ "$#" -gt 0 ]; do
    case "$1" in
      -y | --yes) assume_yes=true ;;
      -h | --help)
        usage
        exit 0
        ;;
      v*)
        [ -z "${tag}" ] || fail "Pass exactly one release tag."
        tag="$1"
        ;;
      *)
        usage >&2
        fail "Unknown argument: $1"
        ;;
    esac
    shift
  done

  [ -n "${tag}" ] || {
    usage >&2
    exit 1
  }
  grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$' <<< "${tag}" \
    || fail "Invalid release tag '${tag}'. Expected a semantic tag such as v1.4.1."

  preflight "${tag}"
  log "Pre-flight passed: ${tag} at $(git rev-parse --short HEAD) on ${BRANCH}."

  if [ "${assume_yes}" != true ]; then
    local answer=""
    read -r -p "[release] Push ${tag} to ${REMOTE} and deploy it to production? [y/N] " answer
    case "${answer}" in
      y | Y | yes | YES) ;;
      *) fail "Aborted; nothing was tagged." ;;
    esac
  fi

  git tag "${tag}" "${RELEASE_SHA}"
  if ! git push "${REMOTE}" "refs/tags/${tag}"; then
    git tag -d "${tag}" >/dev/null
    fail "Could not push ${tag}; the local tag was removed."
  fi
  log "Pushed ${tag}. Handing over to deploy-gcp.sh."

  exec "${SCRIPT_DIR}/deploy-gcp.sh" --wait "${tag}"
}

main "$@"
