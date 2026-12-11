# Proposal

## Why

`src/` writes `typing.Any` about 140 times. Each one switches type checking off for
the value and hides from a reader what shape it has, mostly around stored data,
optional dependencies and Tkinter widgets. Pyright already runs in CI, so naming
those types makes it check them.

## What Changes

Remove every explicit `Any` from `src/` and `app.py`, replacing each with a type
that describes the value (`TypedDict`, `Protocol`, type variable, type alias, the
library's own type, or `object` with narrowing). Delivered in three stages, each
mergeable on its own:

1. **Data, persistence, telemetry, generics**: JSON payloads and state files,
   Twitch responses, desktop config loading, telemetry attributes, and the
   generic helpers in stream-notification storage.
2. **Discord, `Container`, optional dependencies**: voice client casts, container
   attributes, and Redis, Postgres and OpenTelemetry handles.
3. **GUI and tray**: Tkinter and system-tray attributes and parameters.

A unit test guards the result. It arrives in stage 1 with a per-file allowance
for what is not yet migrated, the allowance only shrinks, and it is gone when
stage 3 ends: from then on any new `Any` fails the test.

One behavior change, in stage 1: a queued audio request stored in Redis that is
unreadable or holds an unusable type is discarded and logged, instead of being
passed on unchecked or raising from the queue read. No other behavior changes.
No stored format, HTTP contract or command changes.

### Non-goals

- Reducing pyright's `Unknown` warnings that come from untyped libraries.
- Turning on `strict` mode.
- New validation beyond the queued audio requests. An unchecked value found
  elsewhere is brought to the maintainer before choosing what happens to it.
- Removing `getattr`/`hasattr` or broad `except`, or splitting long functions.
- Typing `tests/`.

## Capabilities

### New Capabilities

- `queued-audio-integrity`: what happens to a stored audio request that is
  malformed.

### Modified Capabilities

None.

## Impact

- Code: `src/application`, `src/infrastructure`, `src/bot_runtime`,
  `src/presentation`, `src/desktop`. Both runtimes are affected.
- Tests: one new unit test; existing fakes may need to match the new `Protocol`s.
- Docs: one line in `docs/PROJECT_RULES.md` under "Contracts".
- Dependencies: none added.
- Risk: MEDIUM (shared refactor across both runtimes; the bot's Redis queue can
  now drop a stored request).
