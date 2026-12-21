## Decisions

See ADR 0010 for the decision record and alternatives. Implementation notes:

- **Tag push from CI does not trigger workflows** (GITHUB_TOKEN events are
  suppressed), so `Cut Release` dispatches `Release` explicitly with
  `actions: write`; `workflow_dispatch` is the documented exception.
- **gcloud compute ssh is not used in CI**: with OS Login disabled it tries to
  add the key to metadata when it is missing, which needs `setMetadata` and
  would grant sudo through the guest agent. CI uses plain `ssh` with
  `ProxyCommand gcloud compute start-iap-tunnel ... --listen-on-stdin`.
- **Host key pinning** reads `hostkeys/` guest attributes through the Compute
  API (`compute.viewer` includes `getGuestAttributes`) and writes a
  `known_hosts` with `HostKeyAlias`, `StrictHostKeyChecking yes`. The
  production instance enabled guest attributes after its first boot and
  publishes no `hostkeys/` (404 on the first real run), so the job also
  accepts `VM_CI_DEPLOY_KNOWN_HOSTS`: the host's `/etc/ssh/ssh_host_*_key.pub`,
  read by `setup-ci-deploy.sh` over the maintainer's strictly pinned admin
  connection. With neither source the job stops before any SSH connection.
- **Gate parsing**: one regex over the whole request before splitting
  (`^[a-z]+( [0-9A-Za-z.-]+)?$`), so no shell metacharacter, newline or extra
  token reaches `case`; then a per-action check. Requests are logged with
  `logger -t python-tts-ci-deploy`.
- **sudo as the application owner** (`sudo -n -H -u ubuntu -- vm-deploy.sh`):
  the CI account never holds the docker group, which is root-equivalent.
- **Opt-in at every layer**: no Google resources without
  `ci_deploy_github_repository_id`; no post-release deploy job without
  `CD_DEPLOY_AFTER_RELEASE=true`; the deploy job fails with a setup pointer when
  variables or the secret are missing.

- **No third-party auth action**: `gcloud iam workload-identity-pools
  create-cred-config` builds a URL-sourced credential that fetches the job's
  OIDC token (audience `https://iam.googleapis.com/<provider>`) and
  impersonates the service account; `CLOUDSDK_CONFIG` is a temp dir removed at
  the end (Codacy flagged the unpinned action).

## Risks

- Attribute mappings must read only claims present in every GitHub token;
  `job_workflow_ref` exists only inside reusable workflows, so it was dropped
  (Codex review). The live provider needs one `tofu apply` for this.
- The provider schema could not be validated in the authoring session (the
  OpenTofu registry was unreachable); the Infrastructure workflow validates it.
- End-to-end behavior (IAP tunnel, guest attributes format, sudo on the host)
  is verified only by the first real run after setup.
