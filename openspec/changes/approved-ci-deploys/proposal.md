## Why

The maintainer needs to release and deploy without a computer. Today tagging
and deploying both require `release.sh` and `deploy-gcp.sh` on the maintainer's
machine (ADR 0009), and no workflow creates a tag or reaches the host.

## What Changes

- New `Cut Release` workflow: from main, checks the version file, tag absence
  and green tests, then tags and dispatches `Release`.
- `Deploy Cloud VM` rewritten: deploys a released tag or rolls back through IAP
  with a keyless Google identity (Workload Identity Federation), in the
  approval-protected `cloud-vm-production` environment. Also callable from
  `Release`, opt-in through `CD_DEPLOY_AFTER_RELEASE`. The old direct-SSH mode
  is removed.
- OpenTofu: identity pool and provider bound to this repository id and that
  environment; a service account with `iap.tunnelResourceAccessor` and
  `compute.viewer` on the bot instance only. Off unless
  `ci_deploy_github_repository_id` is set.
- Host: `ci-deploy` account whose only key is bound to
  `vm-ci-deploy-gate.sh` (deploy tag / rollback / health), installed and rotated
  by `setup-ci-deploy.sh`, which also configures the GitHub environment.
- ADR 0010 supersedes ADR 0009 decision 2; deploy guide and AGENTS.md updated.

Not breaking: local `release.sh` / `deploy-gcp.sh` are unchanged; the firewall
is unchanged; nothing deploys without approval.

## Non-goals

- No automatic deploy on push or tag without approval.
- No CI path for the OCI target (no IAP there).
- No version bump from CI: versions still change through pull requests.
