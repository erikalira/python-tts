## Why

A production release took several manual steps (tag, push, wait for the Release
workflow, SSH, run `vm-deploy.sh`, check `/health`), and the existing
`scripts/deploy/deploy-gcp.sh` connected with plain `ssh` to the instance's
public IP. Production SSH goes through Identity-Aware Proxy: the firewall rule
`python-tts-allow-ssh` admits only `35.235.240.0/20`, so the script timed out.
Deploys stay manual by decision; the manual path should be one local command.

## What Changes

- `deploy-gcp.sh` connects with `gcloud compute ssh --tunnel-through-iap`,
  addressing the instance by name. The `--host` option and `DEPLOY_HOST` are
  removed: the firewall rejects direct SSH, so the escape hatch had no use.
  Remote commands stay escaped locally with `printf %q`; host-key pinning moves
  from `HostKeyAlias=<instance name>` to gcloud's per-instance-ID entry in
  `~/.ssh/google_compute_known_hosts`.
- New `scripts/deploy/release.sh <tag>`: pre-flight (on `main`, clean tree,
  level with `origin/main`, tag new locally and on origin, tag equals
  `v` + `src/__version__.py`, `gh` authenticated, `gcloud` present), a
  confirmation prompt (`--yes` skips it), tag creation and push, then
  `deploy-gcp.sh --wait <tag>`.
- `.github/workflows/iac.yml` shellchecks `release.sh`.
- Deploy docs tightened around the one-command path; ADR 0009 records IAP-only
  SSH and local deploys; root `AGENTS.md` updated with the maintainer's consent.

Non-goals: Kubernetes, CI-driven real deploys, changing the IAP firewall rule or
IAM.

## Impact

- Operations only; neither runtime (bot, desktop app) changes.
- Rollback is unchanged: `deploy-gcp.sh --rollback` runs `vm-deploy.sh --rollback`.
- The maintainer's machine needs `gcloud` in the shell that runs the scripts.
