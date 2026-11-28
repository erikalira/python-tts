## ADDED Requirements

### Requirement: One-command release

The repository SHALL provide `scripts/deploy/release.sh <tag>` that, run from the
maintainer's machine, tags, publishes and deploys a release, and SHALL refuse to
create a tag unless every pre-flight check passes.

#### Scenario: Pre-flight passes
- **WHEN** the maintainer runs `release.sh v1.4.1` on a clean `main` level with `origin/main`, `src/__version__.py` is `1.4.1`, the tag does not exist locally or on origin, `gh` is authenticated and `gcloud` is installed
- **THEN** after confirmation the script SHALL create and push `v1.4.1`
- **AND** SHALL wait for that tag's Release workflow and deploy it through `deploy-gcp.sh`

#### Scenario: Pre-flight fails
- **WHEN** any check fails (other branch, dirty tree, behind or ahead of origin, existing tag, tag not equal to `v` + `__version__`, missing `gh` or `gcloud`)
- **THEN** the script SHALL exit 1 with a message naming the failed check
- **AND** no tag SHALL be created or pushed

#### Scenario: Tag push fails
- **WHEN** pushing the tag fails
- **THEN** the script SHALL delete the local tag and exit 1

### Requirement: Deploy over IAP

`scripts/deploy/deploy-gcp.sh` SHALL reach the production host only through
`gcloud compute ssh --tunnel-through-iap`, addressing the instance by name, and
SHALL escape every value it interpolates into the remote command.

#### Scenario: Successful deploy
- **WHEN** the instance is RUNNING and `vm-deploy.sh <tag>` succeeds on the host
- **THEN** the script SHALL print the host's `/health` response and exit 0

#### Scenario: IAP connection failure
- **WHEN** the SSH connection through IAP fails (exit 255)
- **THEN** the script SHALL exit 3 with a message pointing at gcloud auth, the IAP tunnel IAM role and the `python-tts-allow-ssh` firewall rule

#### Scenario: Remote deploy failure
- **WHEN** `vm-deploy.sh` fails or `/health` does not answer after a deploy
- **THEN** the script SHALL exit 2 and print the rollback command
