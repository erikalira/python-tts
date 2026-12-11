# Tasks

Risk: MEDIUM. Work stays on the current branch, `fix/deploy-iap-followups-only`, by explicit user choice (this replaces the earlier plan to branch from `main`).

## 1. Typed voice errors

- [x] 1.1 Add `src/core/exceptions.py` with the three error types and document them on `IVoiceChannel`; verify with `tests/unit/test_architecture_boundaries.py`
- [x] 1.2 Raise the typed errors in `DiscordVoiceChannel` as described in design.md, keeping current messages; verify with new `tests/unit/infrastructure/test_discord_voice_channel.py` covering connect timeout, fatal close code, forbidden, failed verification, failed reconnection, disconnect during playback, playback error while connected, playback timeout
- [x] 1.3 Replace the message search in `TTSQueueOrchestrator` with type-based classification; verify with orchestrator tests for each spec scenario, including unrelated errors whose message mentions "connection" or "permission"

## 2. Split queue item processing

- [x] 2.1 Before refactoring, add tests that pin, for success and every failure exit, the item state, the result fields, both engine labels, the span attributes and the audio cleanup; verify they pass on the unrefactored method
- [x] 2.2 Split `_process_item` into stages with a single `_record_failure` path; verify the tests from 2.1 and the existing orchestrator tests pass without edits to their assertions

## 3. Integration

- [x] 3.1 Add an `Unreleased` entry to `CHANGELOG.md` (create it) describing the reclassified result codes; verify it lists each changed case
- [x] 3.2 Run the full test suite, `ruff check` and `pyright`; verify no new failures or errors
- [x] 3.3 Validate both runtimes: bot startup, command wiring and HTTP routes, plus the desktop tests and the bot/desktop contract test; record any gap, such as voice playback not exercised against real Discord
  - Validation gaps:
    - No run against real Discord: connection, permission and playback failures are exercised only through fakes built from the discord.py 2.7.1 source.
    - Bot and desktop were not launched; startup and wiring are covered by their tests and by importing both entrypoints (no display, so the tray was not available).
    - Skipped by their own opt-in flags: Redis, network TTS and Windows SAPI5 integration tests.
    - Most real mid-playback drops (kick, deleted channel, unrecovered close code) are still reported `ok`: disconnecting makes discord.py stop the player, which calls the playback callback with no error. Unchanged behaviour. `voice_connection_failed` is reached during playback only when the player reports an error.
- [x] 3.4 Independent quality review of the final diff against the spec; verify findings are resolved or recorded here
  - Quality review: approved, no veto. Split behaviour preserved. Two CHANGELOG inaccuracies fixed.
  - `voice_permission_denied` is probably unreachable in production: voice connect uses the gateway, so a missing Connect permission shows up as a timeout.
  - The "Connection drops during playback" scenario was narrowed, by user decision, to match the code. Detecting a silent drop is a follow-up; it must tell it apart from an intentional `/leave`.
