# ADR 0010: Approved Deploys From GitHub Actions Through IAP

## Status

Accepted, 2026-12-16, by the maintainer. Supersedes decision 2 of
[ADR 0009](0009-iap-only-ssh-and-local-deploys.md) ("CI does not perform real
deploys"). ADR 0009's decision 1 (SSH only through IAP) stands.

## Context

ADR 0009 kept deploys on the maintainer's machine and named "an automated
deploy is needed" as the trigger to revisit. The maintainer now needs to
release and deploy without a computer, from the GitHub mobile app.

ADR 0009 rejected CI deploys because a GitHub-hosted runner's address is in no
firewall allowlist. That objection is to source-address trust, which IAP does
not use: IAP authorizes a tunnel by Google identity and IAM. A runner that
holds a suitable identity can reach port 22 while the firewall keeps admitting
only `35.235.240.0/20`.

## Decision

1. **Releases can be cut from CI.** The `Cut Release` workflow
   (manual dispatch, main only) applies `release.sh`'s tagging rules: the
   version must equal `src/__version__.py`, the tag must be new, and the Tests
   workflow must have passed on that commit. It tags and starts `Release`.
2. **Deploys can run from CI, only after approval.** `Deploy Cloud VM` deploys
   a released tag or rolls back, in the `cloud-vm-production` environment,
   which requires the maintainer as reviewer and accepts only `main` and `v*`
   refs. `Release` calls it when the repository variable
   `CD_DEPLOY_AFTER_RELEASE` is `true`; it still waits for approval.
3. **Google access is keyless.** Workload Identity Federation exchanges the
   job's OIDC token for a short-lived token of a dedicated service account. The
   provider accepts only this repository (by numeric id) and only jobs in the
   protected environment, and maps only claims present in every token. The service account holds two roles on the one
   instance: `iap.tunnelResourceAccessor` and `compute.viewer`.
4. **The deploy key can only deploy.** A dedicated `ci-deploy` host account
   has no password, no docker group and no sudo beyond one rule (run
   `vm-deploy.sh` as the application owner). Its only key is bound to a forced
   command, `vm-ci-deploy-gate.sh`, that accepts `deploy vX.Y.Z`, `rollback`
   and `health` and refuses anything else. `authorized_keys` is root-owned.
5. **Host keys stay pinned.** CI reads the instance's host keys from guest
   attributes through the authenticated Compute API and, because an instance
   that enabled guest attributes after its first boot may never publish them,
   also from the environment variable `VM_CI_DEPLOY_KNOWN_HOSTS`, which
   `setup-ci-deploy.sh` fills with the host's public keys read over the
   maintainer's own pinned admin connection. CI connects with
   `StrictHostKeyChecking=yes` and never trusts a key first seen on the
   network.
6. Local deploys (`release.sh`, `deploy-gcp.sh`) remain supported and
   unchanged. The old direct-SSH mode of `Deploy Cloud VM` is removed.

## Alternatives considered

- **OS Login for the CI identity.** Would grant access by IAM alone, but
  enabling OS Login on the instance disables the metadata key the maintainer
  uses today, and `roles/compute.osLogin` does not restrict commands.
- **Deploy key in instance metadata.** The guest agent gives metadata users
  passwordless sudo, and the key could not carry a forced command reliably.
- **Self-hosted runner or private network.** Still rejected for the reasons in
  ADR 0009.
- **Host pulls new versions on a timer.** No approval point and no immediate
  feedback in GitHub.

## Consequences

- A compromise needs all of: write access to the repository, the maintainer's
  approval on the deploy job, and even then only reaches "deploy a published
  tag" or "roll back". A leaked deploy key alone is useless without the IAP
  identity, which exists only inside approved jobs.
- One-time setup runs on the maintainer's machine: `tofu apply` with
  `ci_deploy_github_repository_id`, then `scripts/deploy/setup-ci-deploy.sh`.
  Rerunning the script rotates the key; `--revoke` removes access.
- No third-party action handles Google credentials: the job uses the runner's
  own `gcloud` (`workload-identity-pools create-cred-config` and
  `auth login --cred-file`) with an isolated `CLOUDSDK_CONFIG` removed at the end.
- The OCI target (no IAP) has no CI deploy path.

## Revisit when

A second maintainer joins (reviewers and environment rules change), the host
moves to OCI, or the repository becomes private on a plan without required
reviewers.
