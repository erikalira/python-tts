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
