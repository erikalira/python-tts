## 1. Implementation

- [x] 1.1 OpenTofu: WIF pool/provider (repository id + environment condition), service account, instance-scoped IAP and viewer roles, outputs
- [x] 1.2 `vm-ci-deploy-gate.sh` forced command and `setup-ci-deploy.sh` (install, rotate, revoke, GitHub environment)
- [x] 1.3 `Deploy Cloud VM` rewritten for keyless IAP, dispatch and reusable call
- [x] 1.4 `Cut Release` workflow; opt-in deploy job in `Release`
- [x] 1.5 ADR 0010, deploy guide, AGENTS.md, ADR index

## 2. Validation

- [x] 2.1 Gate tests (accepted requests, injection and malformed requests refused, audit)
- [x] 2.2 shellcheck, actionlint, `tofu fmt`
- [x] 2.3 `tofu validate` with the provider (Infrastructure workflow on the PR)
- [x] 2.4 Remove the third-party auth action (gcloud cred-config instead); drop the `job_workflow_ref` mapping
- [x] 2.5 Maintainer: `tofu apply` + `setup-ci-deploy.sh --enable-cd` on the PC
- [x] 2.5b Maintainer: `tofu apply` once more to update the provider mapping (2.4)
- [x] 2.5c First run stopped at host-key pinning (no `hostkeys/` guest attributes): add the `VM_CI_DEPLOY_KNOWN_HOSTS` fallback and `setup-ci-deploy.sh --pin-host-key`; set the project through `CLOUDSDK_CORE_PROJECT`
- [x] 2.5d Maintainer: `setup-ci-deploy.sh --pin-host-key` on the PC
- [x] 2.5e Second run reached the host and stopped in `docker compose` (`stat .: permission denied`, cwd = the `ci-deploy` home): the gate now runs from `/`
- [x] 2.5f Maintainer: `setup-ci-deploy.sh` on the PC to install the updated gate
- [ ] 2.6 First real run: dry run, deploy of the current version, rollback (deploy of v1.5.0 passed on 2026-12-21, run 50879320806, /health and /ready OK; rollback not exercised yet)

## 3. Review

- [ ] 3.1 Security review of the identity condition, IAM scope, gate and sudoers rule before enabling CD
