# Tasks

Every stage ends with: `pyright` at 0 errors and no more warnings than the
previous stage, `ruff check` clean, the full test suite passing, and no new
suppression or bare generic (design decision 4).

## 1. Data, persistence, telemetry, generics

- [x] 1.1 Add `tests/unit/test_no_explicit_any.py` with an exact per-file allowance (design decision 3); verify it passes on the current tree and fails when an `Any` is added to or removed from a file
- [x] 1.2 In `infrastructure/audio_queue.py`, type written payloads with `TypedDict`, and read payloads and `_decode` input as `object`, narrowed (design decision 2); first confirm every producer of a queue item writes the declared types; verify `test_audio_queue.py` passes, including a payload written by the current version, and the allowance drops to the Redis handles only
- [x] 1.2a Discard and log malformed items where they are loaded, and make dequeue and peek continue to the next item; verify a test in `test_audio_queue.py` for each scenario in `specs/queued-audio-integrity`, including that the log omits the request text
- [x] 1.3 Apply the same split to the JSON state and rows in `persistence/stream_notifications.py` and type its generic helpers; verify the repository tests pass, including that a malformed registration is still skipped, and only the connection factory remains
- [x] 1.4 Type parsed input in `persistence/config_storage.py` and `desktop/config/repository.py`; verify their tests pass and both leave the allowance
- [x] 1.5 Type Twitch responses and the clock in `infrastructure/twitch/helix.py`; verify `test_twitch_provider.py` passes and the file leaves the allowance
- [x] 1.6 Add the attribute-value alias and use it in `application/runtime_telemetry.py`, `infrastructure/opentelemetry_runtime.py` and `audio_queue.py`; verify telemetry and queue-worker tests and `test_architecture_boundaries.py` pass
- [x] 1.7 Run the stage-end checks and confirm no parsed value is `cast` (design decision 2)

Stage 1 evidence (2026-12-11): 869 tests passed, 11 skipped; pyright 0 errors,
2238 warnings (baseline 2287); ruff clean; Quinn approved. Not run: the
real-Redis integration tests.

Release note, to move into `CHANGELOG.md` once it is on `main`: "The bot now
discards and logs a malformed request stored in the Redis queue, and continues
with the next one."

Open, to decide before task 2.3: `postgres_storage.load_sync` passes row values
into `TTSConfig` unchecked.

## 2. Discord, Container, optional dependencies

- [ ] 2.1 Replace the voice-client `Any` and casts in `infrastructure/discord/voice_channel.py` with discord.py types; verify the voice channel tests pass
- [ ] 2.2 Type the `Container` attributes; verify `tests/unit/bot_runtime` and `test_bot.py` pass
- [ ] 2.3 Add `Protocol`s for the Redis client, Postgres connections (`stream_notifications.py`, `postgres_storage.py`, `interface_language_preferences.py`) and OpenTelemetry handles; verify their tests pass and the real objects are assigned to the `Protocol` types where they are built
- [ ] 2.4 Type the remaining uses in `presentation/discord_stream_announcer.py` and `presentation/discord_i18n.py`; verify `tests/unit/presentation` passes
- [ ] 2.5 Run the stage-end checks and a bot startup smoke (`tests/smoke`); verify only `src/desktop` GUI and tray files remain in the allowance

## 3. GUI and tray

- [ ] 3.1 Add Tkinter role `Protocol`s and apply them to `gui/main_window.py` and `gui/initial_setup_dialog.py`; verify their tests pass
- [ ] 3.2 Apply them to `gui/settings_gui_dialog.py`, leaving existing `hasattr` guards in place; verify `test_config_dialogs.py` passes
- [ ] 3.3 Type the icon and image in `adapters/system_tray.py`; verify the tray tests pass
- [ ] 3.4 Remove the allowance from the guard test; verify it passes with no `Any` in `src/` or `app.py`
- [ ] 3.5 Add one line to "Contracts" in `docs/PROJECT_RULES.md` forbidding explicit `Any` and naming the guard test; verify the named path exists
- [ ] 3.6 Run the stage-end checks, then on Windows start the desktop app and open the main window, initial setup, settings and tray menu; record the result, or the gap if not run
