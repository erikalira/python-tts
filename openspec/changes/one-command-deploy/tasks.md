## 1. Scripts

- [x] 1.1 Switch `scripts/deploy/deploy-gcp.sh` to `gcloud compute ssh --tunnel-through-iap`, keeping `%q` escaping and host-key pinning; drop `--host`
- [x] 1.2 Add `scripts/deploy/release.sh` with pre-flight, confirmation, tag push and hand-off to `deploy-gcp.sh --wait`
- [x] 1.3 Add `release.sh` to the shellcheck step in `.github/workflows/iac.yml`

## 2. Documentation

- [x] 2.1 Tighten `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md` around the one-command path; first-time setup in its own section
- [x] 2.2 Link instead of restating in `docs/README.md`, `DEPLOYMENT_GUIDE.md`, `STAGING_AND_ROLLBACK.md`
- [x] 2.3 ADR 0009 (accepted) and amendment note on ADR 0008
- [x] 2.4 Update root `AGENTS.md` "Production deployment" (maintainer agreed)

## 3. Validation

- [x] 3.1 `bash -n` and `--help` on both scripts; pre-flight failure paths with stubbed `gh`/`gcloud`
- [ ] 3.2 `shellcheck` on all deploy scripts (CI `iac.yml`, or `koalaman/shellcheck:stable` locally)
- [ ] 3.3 Maintainer runs a real redeploy of the current tag (`deploy-gcp.sh v1.4.0`) or `--rollback` through IAP
- [ ] 3.4 First real `release.sh` run on the next version bump
- [ ] 3.5 Maintainer runs `vm-bootstrap-env.sh --iap` once against the real host with a dummy env file (confirms gcloud forwards stdin byte-for-byte)

## 4. Bootstrap over IAP (added after Pipe's review)

- [x] 4.1 `vm-bootstrap-env.sh --iap`; uploads streamed over stdin under `umask 077` (no scp); values escaped with `%q`
- [x] 4.2 Validate `--app-dir`, non-recursive `chown` on `APP_DIR`, reject `--host`/`RELEASE_REMOTE` starting with `-`
- [x] 4.3 `release.sh` tags the verified `origin/main` SHA explicitly
- [x] 4.4 `infra/environments/gcp/outputs.tf` `ssh_command` in IAP form; "Known gap" removed from the guide

## 5. Follow-ups from Gard's review

Pulled into this change (maintainer decision, 2026-11-28): 5.2 uses `--ssh-key-file` with the OpenTofu-managed key instead of gcloud's generated one; 5.3 requires every push-triggered run on the SHA to be green.

- [ ] 5.1 Host keys: enable `enable-guest-attributes` on the instance so gcloud pins the key from the first connection, and consider `--strict-host-key-checking=yes`
- [ ] 5.2 `--quiet` generates `~/.ssh/google_compute_engine` without a passphrase: generate the key beforehand, with a passphrase
- [ ] 5.3 `release.sh`: check that CI is green on the commit before tagging
- [x] 5.4 `variables.tf`: `ssh_allowed_cidrs` description mentions IAP; check whether a `validation` block rejects `0.0.0.0/0` (the `gcp_bot_host` module already rejects it and an empty list; no duplicate in the environment)
- [ ] 5.5 `vm-bootstrap-env.sh`: swap the `--app-dir` denylist for an allowlist of prefixes (`/opt/<name>`, `/srv/<name>`, `/home/<user>/<name>`); today two-level system paths such as `/usr/bin` or `/etc/ssh` still get through (P3, operator-only)
