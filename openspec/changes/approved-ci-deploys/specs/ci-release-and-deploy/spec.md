## ADDED Requirements

### Requirement: Release tagging from CI

A manually dispatched workflow SHALL create a release tag only from `main`,
only when the requested version equals `src/__version__.py`, only when the tag
does not exist, and only when the Tests workflow succeeded on that commit. It
SHALL then start the Release workflow for that tag.

#### Scenario: Valid release
- **WHEN** the maintainer runs Cut Release on main with the version in the file
- **THEN** tag `v<version>` SHALL point to the run's commit
- **AND** the Release workflow SHALL start for that tag

#### Scenario: Mismatched or existing version
- **WHEN** the version differs from the file, or the tag already exists, or the run is not on main, or tests did not pass
- **THEN** no tag SHALL be created

### Requirement: Approved deploys from CI

A CI deploy SHALL run only in the `cloud-vm-production` environment, which
requires the maintainer's approval, and SHALL reach the host only through IAP
using short-lived Google credentials obtained without a stored Google key.

#### Scenario: Deploy after release
- **WHEN** a release finishes and `CD_DEPLOY_AFTER_RELEASE` is `true`
- **THEN** the deploy job SHALL wait for approval before touching the host

#### Scenario: Rejected approval
- **WHEN** the maintainer rejects the deployment
- **THEN** the host SHALL be unchanged and the release SHALL remain published

#### Scenario: Identity outside the environment
- **WHEN** a job of this repository outside `cloud-vm-production`, or of any other repository, requests a Google token
- **THEN** the exchange SHALL be refused

#### Scenario: Missing setup
- **WHEN** a non-dry-run deploy starts without the required variables or secret
- **THEN** it SHALL fail before contacting Google, naming what is missing

### Requirement: Restricted deploy key

The CI deploy key SHALL be usable only to deploy a released tag, roll back to
the recorded previous version, or read the health endpoint. Every other request
SHALL be refused and logged.

#### Scenario: Shell injection attempt
- **WHEN** the requested command contains shell metacharacters, newlines or extra arguments
- **THEN** the gate SHALL refuse it without running any command

#### Scenario: Host key substitution
- **WHEN** the host presents a key different from the one published in its guest attributes or pinned by the maintainer in the environment
- **THEN** the connection SHALL be refused

#### Scenario: No trusted host key
- **WHEN** the instance publishes no host key and none is pinned in the environment
- **THEN** the job SHALL stop before opening any SSH connection
