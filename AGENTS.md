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

**Deploys are manual, by decision, and run from the maintainer's machine.**
Release and deploy with `./scripts/deploy/release.sh vX.Y.Z`; roll back with
`./scripts/deploy/deploy-gcp.sh --rollback`. SSH to the host goes through IAP
(`gcloud compute ssh --tunnel-through-iap`), not a direct connection. Do not
propose the `Deploy Cloud VM` workflow's real-deploy mode, or allowlisting
GitHub runner ranges, a personal IP, or any other direct-SSH path in the
firewall.

Release tags are `vX.Y.Z` in git and publish to GHCR without the `v`; the
tooling resolves it. Create a tag only after committing, and let `release.sh`
do it: it requires a clean `main` level with `origin/main` and a tag equal to
`src/__version__.py`.

Procedure, access troubleshooting and first-time setup:
`docs/deploy/SMALL_CLOUD_VM_DEPLOY.md`. Decisions:
`docs/adr/0008-oci-ampere-a1-deployment-target.md` and
`docs/adr/0009-iap-only-ssh-and-local-deploys.md`.

# Validation

Validate both runtimes before finishing a change that touches shared behavior,
startup wiring, runtime flows or external adapters. Run the tests covering the
changed path. Call out any validation gap explicitly.

# Local agent assets

`.codex/` contains Codex skills and project-specific review playbooks. They are
tool-specific execution detail; where one restates repository policy,
`docs/PROJECT_RULES.md` is authoritative.

## graphify

This project has a knowledge graph at `graphify-out/` with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, invoke the `skill` tool with `skill: "graphify"` before doing anything else.

Rules:
- For codebase questions where repository structure, dependencies, ownership, or cross-file context may matter, first run `graphify query "<question>"`. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than `GRAPH_REPORT.md` or raw grep output.
- Skip Graphify when the relevant file or symbol is already known and no cross-file reasoning is needed, when the task is about stale or incorrect graph output, or when the user explicitly says not to use it.
- Dirty `graphify-out/` files are expected after hooks or incremental updates; dirty graph files are not a reason to skip Graphify.
- If `graphify-out/wiki/index.md` exists, use it for broad navigation instead of raw source browsing.
- Read `graphify-out/GRAPH_REPORT.md` only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).

## Laya (local decision MCP)

Laya (`laya_*` MCP tools) is a cheap local decision layer for small typed decisions.

It sees only the `state` you pass — it never reads files or the repo — so a decision is only as good as the candidates and descriptions you put in `state`.

Which tool:
- `laya_decide` — default when the desired output shape is known. Schema of enums / booleans / bounded ints → typed values + per-field confidence. Pass `min_confidence` when abstention is preferable to a weak answer; `0.7` may be used as an initial heuristic, not a universal threshold.
- `laya_predict_batch` — evaluate many independent typed-decision requests together. Useful when applying the same decision schema to multiple candidate files, modules, or states.
- `laya_shortlist` — use for a choice with more than 20 options.
- `laya_predict` — use when explicit `choice`, `score`, or yes/no (`noul`) questions are more convenient than a schema-driven decision.

Good fits: filtering or ranking Graphify results before opening files; yes/no "do I need more context?" decisions; picking one of a few already-enumerated modules, files, tools, or actions.

Not for: writing or editing code, performing debugging or root-cause analysis, architectural reasoning,
open questions, or a candidate set you have not enumerated. It may assist with triage during these
tasks, but never replaces source inspection or main-model reasoning.

Skip it when the answer is already obvious from context — building `state` would cost more than the decision.

With Graphify:

`graphify (structure) → Laya (rank/filter, optional) → read only the strongest candidates → main model reasons and decides`

Laya is optional in this pipeline. Do not invoke it mechanically after every Graphify query.

Authority: Laya is advisory. It never decides HIGH-risk routing (Gard / Archie / Pipe), whether a hook or gate prompt can be dismissed, or whether a change is trivial enough to skip review.

On a `null` / low-confidence answer, ambiguous candidates, or a decision that could lead to a significant code change, read the source instead. If the server is unavailable, continue without it — never block on Laya.

<!-- agent-team-config:specialists:start -->
# Project subagents

Besides the core team (see ~/AGENTS.md), this project installs the specialists below.
Use the Agent tool to delegate to them when the request clearly fits their role.

- **dana** (veto) — data and experimentation: event taxonomy, telemetry schemas, metric definitions, funnels, A/B tests.
- **nova** (veto) — UI visual design and cross-media art direction: typography, composition, colour, characters and VFX.

A specialist is in play when its domain is, not for completeness.
Installed by canonkit: `npx canonkit add|remove <name>` changes this list, and
the runtime-specific files in .claude/agents/, .codex/agents/, .opencode/agents/
and .github/agents/ are copies the next add overwrites.
<!-- agent-team-config:specialists:end -->

<!-- agent-team-config:complements:start -->
# Project tools

This project uses the optional tools below. Each is a third-party program the
project installed; canonkit wrote only this block.

- **graphify** — Before structural report/query use, run `git status --porcelain --untracked-files=normal`; if dirty changes affect the question (or the graph is known stale for it), run `graphify update .` successfully first.
  If the check/refresh fails, is unavailable or freshness remains unknown, explicitly warn that the graph may be stale and verify against current files; clean status alone does not prove freshness.
  Read graphify-out/GRAPH_REPORT.md or use `graphify query "<question>"` before broad file scans; the graph is evidence, while module boundaries stay Archie's call.
- **openspec** — OpenSpec holds durable change state (normally openspec/changes/ and openspec/specs/); CanonKit governs risk, owners and reviews; Graphify supplies code evidence.
  Keep scope, acceptance criteria, decisions and progress in the selected change's existing artifacts, not a parallel PRD, implementation plan or spec.
  Use the orchestrate skill's OpenSpec change lifecycle: LOW stays inline; MEDIUM/HIGH require acceptance, applicable reviews and Spencer's drift check before sync/archive.

Managed by canonkit: `npx canonkit tool add|remove <name>` changes this list.
<!-- agent-team-config:complements:end -->
