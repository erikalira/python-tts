# Tasks

Risk: MEDIUM. Work on a branch created from an up-to-date local `main`, apart from the deploy work in progress.

## 1. Typed voice errors

- [ ] 1.1 Add `src/core/exceptions.py` with the three error types and document them on `IVoiceChannel`; verify with `tests/unit/test_architecture_boundaries.py`
- [ ] 1.2 Raise the typed errors in `DiscordVoiceChannel` as described in design.md, keeping current messages; verify with new `tests/unit/infrastructure/test_discord_voice_channel.py` covering connect timeout, fatal close code, forbidden, failed verification, failed reconnection, disconnect during playback, playback error while connected, playback timeout
- [ ] 1.3 Replace the message search in `TTSQueueOrchestrator` with type-based classification; verify with orchestrator tests for each spec scenario, including unrelated errors whose message mentions "connection" or "permission"

## 2. Split queue item processing

- [ ] 2.1 Before refactoring, add tests that pin, for success and every failure exit, the item state, the result fields, both engine labels, the span attributes and the audio cleanup; verify they pass on the unrefactored method
- [ ] 2.2 Split `_process_item` into stages with a single `_record_failure` path; verify the tests from 2.1 and the existing orchestrator tests pass without edits to their assertions

## 3. Integration

- [ ] 3.1 Add an `Unreleased` entry to `CHANGELOG.md` (create it) describing the reclassified result codes; verify it lists each changed case
- [ ] 3.2 Run the full test suite, `ruff check` and `pyright`; verify no new failures or errors
- [ ] 3.3 Validate both runtimes: bot startup, command wiring and HTTP routes, plus the desktop tests and the bot/desktop contract test; record any gap, such as voice playback not exercised against real Discord
- [ ] 3.4 Independent quality review of the final diff against the spec; verify findings are resolved or recorded here
