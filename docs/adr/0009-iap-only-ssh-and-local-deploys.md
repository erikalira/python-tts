# ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine

## Status

Accepted, 2026-11-28, by the maintainer. Decision 2 (local-only deploys) is
superseded by [ADR 0010](0010-approved-ci-deploys-through-iap.md); decision 1
stands. Records the access path verified
during the v1.4.0 deploy and the deploy-flow handoff
(`docs/plans/deploy-flow-handoff.md`).

Amends [ADR 0008](0008-oci-ampere-a1-deployment-target.md) for the deployment
path only. ADR 0008's decisions about the lightweight runtime, multi-arch image,
secret separation, and loopback-only bot port stand.

## Context

ADR 0008 described a manually dispatched `Deploy OCI` workflow that deploys over
SSH from a GitHub-hosted runner, with port 22 restricted to an administrative
CIDR. In practice:

- Production runs on a GCP e2-micro, not OCI (no Ampere capacity).
- The GCP firewall rule `python-tts-allow-ssh` admits only Google's IAP range
  `35.235.240.0/20` on port 22. Direct `ssh ubuntu@<external-ip>` times out from
  a home network and from Cloud Shell.
- A hosted runner's address is not in any allowlist, and GitHub's runner ranges
  are too large and volatile to allowlist without defeating least privilege.
- The public IP is ephemeral, and a personal IP changes: allowlisting either
  broke deploys silently.

## Decision

1. Administrative SSH to the production host goes through IAP
   (`gcloud compute ssh --tunnel-through-iap`). Access is authorized by Google
   identity and IAM, not by source address.
2. Deploys stay manual and run from the maintainer's machine:
   `scripts/deploy/release.sh <tag>` tags, pushes, and delegates to
   `scripts/deploy/deploy-gcp.sh --wait`. CI does not perform real deploys.

## Alternatives considered

- **Allowlist the maintainer's IP.** Rejected: it changes, and a stale value
  fails as a timeout that looks like an outage.
- **Allowlist GitHub-hosted runner ranges for CI deploys.** Rejected: thousands
  of volatile CIDRs; defeats the least-privilege rule.
- **Self-hosted runner on the instance, or a private network (Tailscale,
  WireGuard).** Not chosen: costs memory on a 1 GB host or adds infrastructure,
  and needs a workflow `runs-on` change. Not ruled out for the future.

## Consequences

- Deploying needs `gcloud` authenticated with an IAP tunnel role, and `gh` for
  `--wait`. A lost Google account or revoked role blocks deploys.
- Ephemeral IP changes and the maintainer's own IP no longer affect deploys.
- The `Deploy Cloud VM` workflow's real-deploy mode is unused; its `dry_run`
  mode remains useful.
- First-time setup uses `vm-bootstrap-env.sh --iap` on GCP; `--host` (direct
  SSH) remains for hosts whose firewall admits an allowlisted address, such as OCI.
- Operational procedure lives in
  [SMALL_CLOUD_VM_DEPLOY.md](../deploy/SMALL_CLOUD_VM_DEPLOY.md#access).

## Revisit when

A second maintainer or an automated deploy is needed, the host moves to OCI
(which has no IAP), or deploys stop being single-operator.
