# Design

## Context

See `proposal.md`. Constraints that shape the approach:

- `pyrightconfig.json`: `standard` mode, Python 3.11, covers `src`, `scripts/test`
  and `tests/unit`. It does **not** cover `app.py`.
- Baseline on 2026-12-11, local run on the stage 1 branch: 0 errors, 2287 warnings.
- Redis, psycopg and OpenTelemetry are imported optionally; tests replace them,
  and Tkinter, with hand-written fakes.
- `application` and `presentation` must not import `infrastructure`.

## Goals / Non-Goals

**Goals:** no explicit `Any` in `src/` or `app.py`; each stage leaves the tree
green and mergeable; no behavior change other than the one in
`specs/queued-audio-integrity`.

**Non-Goals:** see `proposal.md`.

## Decisions

### 1. Replacement by kind of value

| Value | Replacement |
| --- | --- |
| Dicts this code builds and writes | `TypedDict`, private to the owning module |
| Anything parsed or received (stored payloads, state files, rows, config files, HTTP bodies), even if this code wrote it | `object` or `Mapping[str, object]`, narrowed where read |
| Pass-through generics (`_mutate`, `_update_existing`) | `TypeVar` (PEP 695 syntax needs 3.12) |
| Telemetry attribute values | one alias in `src/application/runtime_telemetry.py`, covering what callers pass today |
| Optional-dependency handles and fakes | `Protocol` declaring only the members used |
| Library objects always installed (discord.py) | the library's type |
| Tkinter and tray objects | `Protocol` per role (variable, container, label) |

Alternatives rejected: swapping `Any` for `object` plus `cast` everywhere (same
blindness, more noise); concrete Tkinter or Redis types (the test fakes would
stop type-checking, and optional imports would become required for typing).

`Protocol`s live next to their single consumer. One shared by two layers goes
inward (`application` or `core`).

### 2. No type claims more than the code checks

A type on read data must be proven by the code that reads it. Never `cast` parsed
data.

- Values already coerced (`int()`, `float()`): narrow before coercing, accepting
  what the coercion accepts today and raising the same exception type for what it
  rejects (`TypeError` for `None`, lists and dicts).
- Queued audio requests: check every field against the type the entity declares.
  A failure is raised by the parser and handled in the single place that loads an
  item, which logs the item id and field, removes the item and reports it as
  absent. Dequeue and peek then move on to the next item. Chosen over raising a
  named error to the caller, which leaves the bad item in the queue's way.
- An unchecked value elsewhere: stop and ask what should happen to bad data.

For library objects, prefer a real check or an accurate declared type; a `cast`
is allowed only there, with a comment saying why it holds.

### 3. Guard test with a shrinking allowance, from stage 1

`tests/unit/test_no_explicit_any.py` parses `src/` and `app.py` with `ast` and
counts uses of `Any`: bare name, `typing.Any`, aliased import, and string
annotations. It holds a per-file allowance and requires an **exact** match, so a
rise fails and a drop forces the allowance down. Stage 3 removes the allowance.

Alternatives rejected: adding the test only at the end (new `Any` can slip in
during stages 1 and 2); ruff `ANN401` (parameters and returns only, not
attributes, aliases or `cast`).

### 4. No new suppressions

No new `# type: ignore` or `# pyright: ignore`, and no bare `dict`, `list` or
`Callable` replacing a typed one: both are `Any` under another name, and the
guard test does not see them. This is checked in review of each stage's diff.

## Risks / Trade-offs

- A producer writes a type other than the declared one, and valid requests start
  being discarded → check every producer before adding the checks; test with a
  payload written by the current version.
- A refactor changes behavior by accident (a new `isinstance`, a dropped
  coercion) → decision 2; existing tests for each touched module run per stage.
- `Protocol`s drift from the real library and pyright still passes → assign the
  real object to the `Protocol`-typed name at the composition point, so pyright
  compares them.
- Desktop GUI and tray cannot be exercised on WSL → stage 3 requires a manual
  smoke run on Windows; until then it is a stated validation gap.
- Typing reveals a real bug → record it and fix it in a separate change.

## Migration Plan

One pull request per stage, in order. Nothing to deploy or migrate; rollback is
reverting that stage's commits.
