#!/usr/bin/env bash
#
# Forced command for the CI deploy key on the bot host.
#
# Installed by setup-ci-deploy.sh as /usr/local/sbin/python-tts-ci-deploy and
# bound to the ci-deploy user's only authorized key with
#   restrict,command="/usr/local/sbin/python-tts-ci-deploy" ssh-ed25519 ...
# so whatever the client asks for, sshd runs this script instead and passes the
# request in SSH_ORIGINAL_COMMAND. No shell, no forwarding, no pty.
#
# Accepted requests, nothing else:
#   deploy vX.Y.Z[-pre]   run vm-deploy.sh with that released tag
#   rollback              run vm-deploy.sh --rollback
#   health                print the bot's /health response
#
# vm-deploy.sh runs as the application owner through one sudoers rule, so the
# CI identity never holds the docker group or root.
#
# Exit codes: 0 success, 64 request refused, anything else from vm-deploy.sh.
set -euo pipefail

# Replaced at install time by setup-ci-deploy.sh; fixed afterwards because sshd
# does not let the client set environment variables (PermitUserEnvironment no).
APP_USER="__APP_USER__"
APP_DIR="__APP_DIR__"
HEALTH_URL="http://127.0.0.1:10000/health"

TAG_PATTERN='^v[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.-]+)?$'

audit() {
  # Best effort: an unavailable syslog must not block a deploy.
  logger -t python-tts-ci-deploy -- "$*" 2>/dev/null || true
}

refuse() {
  audit "refused request: ${1}"
  printf '[ci-deploy] refused: %s\n' "$2" >&2
  exit 64
}

request="${SSH_ORIGINAL_COMMAND:-}"

# Reject anything a shell could interpret before splitting: only the three
# request shapes above, single spaces, no control characters.
if ! [[ "${request}" =~ ^[a-z]+(\ [0-9A-Za-z.-]+)?$ ]]; then
  refuse "$(printf '%q' "${request}")" "malformed request"
fi

read -r action argument <<<"${request}"
argument="${argument:-}"

# sshd starts here in this account's home, which the application owner cannot
# read; docker compose stats the working directory and would fail with
# "stat .: permission denied". Run from / instead.
cd / || refuse "${request}" "cannot leave the home directory"

case "${action}" in
  deploy)
    [[ "${argument}" =~ ${TAG_PATTERN} ]] \
      || refuse "${request}" "deploy needs a semantic release tag such as v1.2.3"
    audit "deploy ${argument}"
    exec sudo -n -H -u "${APP_USER}" -- "${APP_DIR}/scripts/vm-deploy.sh" "${argument}"
    ;;
  rollback)
    [ -z "${argument}" ] || refuse "${request}" "rollback takes no argument"
    audit "rollback"
    exec sudo -n -H -u "${APP_USER}" -- "${APP_DIR}/scripts/vm-deploy.sh" --rollback
    ;;
  health)
    [ -z "${argument}" ] || refuse "${request}" "health takes no argument"
    exec curl --fail --silent --show-error --max-time 10 "${HEALTH_URL}"
    ;;
  *)
    refuse "${request}" "unknown action '${action}'"
    ;;
esac
