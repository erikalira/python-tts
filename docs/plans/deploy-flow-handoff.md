# Handoff: one-command production deploy

Status: not started. Decision taken: keep deploys **manual** and make the manual
path one local command. CI auto-deploy is out of scope.

## Goal

`./scripts/deploy/release.sh vX.Y.Z` run from the maintainer's machine does, in order:

1. Pre-flight: on `main`, clean tree, up to date with `origin/main`
   (`git pull --ff-only` state), tag does not exist yet, and the tag matches
   `src/__version__.py`.
2. Create and push the tag (`git tag vX.Y.Z && git push origin vX.Y.Z`).
3. Wait for the Release workflow for that tag to succeed (`gh`).
4. Deploy over IAP and run `vm-deploy.sh <tag>` on the host.
5. Print `/health`; on failure, print the rollback command.

## Verified facts (2026-11-28, v1.4.0 deploy)

- Production SSH goes through **IAP**, not a direct connection. The GCP firewall
  rule `python-tts-allow-ssh` allows `35.235.240.0/20` (Google IAP range) on
  port 22. `ssh_allowed_cidrs` in the maintainer's real `terraform.tfvars` holds
  that value; the repo has only `terraform.tfvars.example`.
- Direct `ssh ubuntu@<external-ip>` times out from home and from Cloud Shell.
- What works:
  ```
  gcloud compute ssh ubuntu@python-tts-bot --zone us-central1-a --tunnel-through-iap \
    --command "/opt/python-tts/scripts/vm-deploy.sh v1.4.0"
  ```
- `scripts/deploy/deploy-gcp.sh` already has `--wait` (Release workflow),
  `/health` check and `--rollback`, but it connects with plain `ssh` to an IP
  resolved by `gcloud`, so it fails today. Its remote command is built with
  `printf %q` (commit a3217ba) and pins the host key by instance name
  (`HostKeyAlias`); keep both properties or the equivalent under
  `gcloud compute ssh`.
- The maintainer works from Windows PowerShell and WSL. `gcloud` is used from
  PowerShell; check whether WSL has it before assuming one shell.
- Runtime secrets live in `/opt/python-tts/.env.runtime` (mode 0600) on the host.
  Editing it is a one-time step per new variable, not part of each release.

## Scope

- Switch `deploy-gcp.sh` to `gcloud compute ssh --tunnel-through-iap` (keep a
  `--host` direct-SSH escape hatch only if it still has a use).
- Add `release.sh` (or a `--release` mode) for the tag pre-flight and push,
  then delegate to `deploy-gcp.sh --wait`.
- Shellcheck must pass: `.github/workflows/iac.yml` lints every script in
  `scripts/deploy/` it lists; add the new script there.
- Docs drift to fix in the same change:
  - `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md` (SSH allowlist to maintainer IP,
    `ssh_allowed_cidrs` troubleshooting).
  - Root `AGENTS.md` "Production deployment" section says port 22 is restricted
    to the maintainer's address and shows direct `ssh` commands. Per repo rules,
    **propose** this AI-instructions update and apply it only after the user
    agrees.

## Documentation pass (Spencer)

Requested by the maintainer: the deploy docs are repetitive and long. After the
script change lands, dispatch **Spencer** to tighten them:

- Targets: `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md` first; then any deploy content
  repeated in `docs/README.md`, ADR 0008 and `AGENTS.md`.
- One canonical place per fact (IAP access, release tag form, rollback, runtime
  env file); other files link to it instead of restating it.
- Lead with the one-command release path; move first-time setup (bootstrap,
  OpenTofu, Twitch credentials) into its own section.
- Keep ADRs as historical records: add a superseding note or a new ADR, do not
  rewrite their decisions.
- `AGENTS.md` edits stay proposals until the user agrees.

## Non-goals

- Kubernetes / GKE (e2-micro has 1 GB RAM; cost; single service).
- CI-driven real deploys (the "manual by decision" stance stays).
- Changing the IAP firewall rule or IAM.

## Risk and routing

MEDIUM: changes the production deploy path; rollback is the existing
`vm-deploy.sh --rollback`. Operational readiness is Pipe's domain. Follow the
OpenSpec lifecycle for MEDIUM changes (`openspec/`).

## Validation

- `shellcheck` on all deploy scripts (Docker image `koalaman/shellcheck:stable`
  if not installed locally).
- `bash -n` and a `--help` run.
- A real `--rollback` or redeploy of the current tag by the maintainer, since no
  test exercises IAP.
