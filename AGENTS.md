<!-- agent-team-config:complements:start -->
# Project tools

This project uses the optional tools below. Each is a third-party program the
project installed; canonkit wrote only this block.

- **graphify** — Before structural report/query use, run `git status --porcelain --untracked-files=normal`; if dirty changes affect the question (or the graph is known stale for it), run `graphify update .` successfully first.
  If the check/refresh fails, is unavailable or freshness remains unknown, explicitly warn that the graph may be stale and verify against current files; clean status alone does not prove freshness.
  Read graphify-out/GRAPH_REPORT.md or use `graphify query "<question>"` before broad file scans; the graph is evidence, while module boundaries stay architect's call.
- **openspec** — OpenSpec holds durable change state (normally openspec/changes/ and openspec/specs/); CanonKit governs risk, owners and reviews; Graphify supplies code evidence.
  Keep scope, acceptance criteria, decisions and progress in the selected change's existing artifacts, not a parallel PRD, implementation plan or spec.
  Use the orchestrate skill's OpenSpec change lifecycle, which also asks before opening a change for qualifying MEDIUM/HIGH work: LOW stays inline; MEDIUM/HIGH require acceptance, applicable reviews and tech-writer's drift check before sync/archive.

Managed by canonkit: `npx canonkit tool add|remove <name>` changes this list.
<!-- agent-team-config:complements:end -->

# Project Overview

This repository contains two independent applications that must keep working
independently after changes:

- Discord bot (`src/bot.py`)
- Windows hotkey desktop app (`app.py`)

# Guidance

- `docs/PROJECT_RULES.md` — binding repository rules: architecture boundaries,
  where to start a change, contracts, validation, language and environment.
- `docs/architecture/ARCHITECTURE.md` — how the system is structured.
- `docs/README.md` — documentation index.

Change workflow runs through OpenSpec (`openspec/`).

# Precedence

General engineering practice comes from the installed agent definitions, not
from files in this repo. This repo owns project-specific rules: where the two
overlap, `docs/PROJECT_RULES.md` wins for anything specific to this codebase —
layers, runtimes, file paths, validation.

# Hard boundary

`src/application/` and `src/presentation/` must not import
`src/infrastructure/` directly. If shared logic needs infrastructure behavior,
define a contract inward and bind the concrete adapter in a composition root or
runtime layer.

This is enforced by `tests/unit/test_architecture_boundaries.py`, which also
guards the full inward dependency flow and keeps the desktop runtime
independent of the bot runtime. Run it before finishing a change that moves
imports between layers.

# Production deployment

The Discord bot runs in production on a **GCP e2-micro** (`us-central1`, amd64),
not on the OCI Ampere A1 host the deployment guide presents as preferred. The
OCI environment is provisioned except for the instance (every apply so far
returned `Out of host capacity`); a later `tofu apply` creates only the missing
instance.

**Deploys run either from the maintainer's machine or from GitHub Actions
after the maintainer's approval.** Locally: release and deploy with
`./scripts/deploy/release.sh vX.Y.Z`, roll back with
`./scripts/deploy/deploy-gcp.sh --rollback`. From GitHub (also the mobile app):
`Cut Release` tags and starts `Release`; `Deploy Cloud VM` deploys or rolls back
in the approval-protected `cloud-vm-production` environment, reaching the host
through IAP with a keyless Google identity and a forced-command deploy key
(ADR 0010). SSH to the host goes through IAP (`gcloud compute ssh
--tunnel-through-iap`), not a direct connection. Do not propose allowlisting
GitHub runner ranges, a personal IP, or any other direct-SSH path in the
firewall, and do not widen the CI identity, the forced command or the
environment protection without a new decision.

Release tags are `vX.Y.Z` in git and publish to GHCR without the `v`; the
tooling resolves it. Create a tag only after committing, and let `release.sh`
do it: it requires a clean `main` level with `origin/main` and a tag equal to
`src/__version__.py`.

Procedure, access troubleshooting and first-time setup:
`docs/deploy/SMALL_CLOUD_VM_DEPLOY.md`. Decisions:
`docs/adr/0008-oci-ampere-a1-deployment-target.md`,
`docs/adr/0009-iap-only-ssh-and-local-deploys.md` and
`docs/adr/0010-approved-ci-deploys-through-iap.md`.

# Validation

Validate both runtimes before finishing a change that touches shared behavior,
startup wiring, runtime flows or external adapters. Run the tests covering the
changed path. Call out any validation gap explicitly.

# Local agent assets

`.codex/` contains Codex skills and project-specific review playbooks. They are
tool-specific execution detail; where one restates repository policy,
`docs/PROJECT_RULES.md` is authoritative.

<!-- agent-team-config:specialists:start -->
# Project subagents

Besides the core team (see ~/AGENTS.md), this project installs the specialists below.
Use the Agent tool to delegate to them when the request clearly fits their role.

- **data-analyst** (veto) — data and experimentation: event taxonomy, telemetry schemas, metric definitions, funnels, A/B tests.
- **visual-designer** (veto) — UI visual design and cross-media art direction: typography, composition, colour, characters and VFX.

A specialist is in play when its domain is, not for completeness.
Installed by canonkit: `npx canonkit add|remove <name>` changes this list, and
the runtime-specific files in .claude/agents/, .codex/agents/, .opencode/agents/
and .github/agents/ are copies the next add overwrites.
<!-- agent-team-config:specialists:end -->
