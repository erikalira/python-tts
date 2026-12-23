# Tasks

## 0. Design review

- [ ] 0.1 architect and security-reviewer review `design.md` and the specs before coding; record the outcomes here

## 1. Bot voice search endpoint

- [ ] 1.1 Add the response DTOs, controller, presenter, route and container wiring for `GET /voices`; verify with unit tests for 200, 401, 429, 400, 503 and the check order
- [ ] 1.2 Extend the bot/desktop contract test with `/voices` and verify it passes
- [ ] 1.3 Document `GET /voices` in `docs/architecture/BOT_DESKTOP_HTTP_CONTRACT.md`; verify the examples match the contract test

## 2. Desktop bot token

- [ ] 2.1 Add `keyring` for Windows only to `pyproject.toml`, `requirements.txt` and `uv.lock`; verify `uv lock --check`
- [ ] 2.2 Add the credential store port and adapter and use it in the repository and environment updater; verify tests for save, clear, env fallback, store failure and no token in `config.json` or logs
- [ ] 2.3 Add the masked token field to the settings dialog and `getpass` prompt to the console dialog; verify dialog tests
- [ ] 2.4 Add the hidden imports to `scripts/build/build_clean_architecture.ps1`; verify in 5.3

## 3. Desktop voice selection

- [ ] 3.1 Add `use_discord_voice` to the configuration, both dialogs and `build_request`; verify tests with the option on and off and an old `config.json`
- [ ] 3.2 Offer `fish-audio` in both dialogs with `reference_id` validation; verify validation and dialog tests
- [ ] 3.3 Add the voice search client method and its error messages; verify tests for 200, 401, 404, 429, 503 and timeout
- [ ] 3.4 Add the search box and result list to the settings dialog, off the Tk thread; verify dialog tests and an e2e search against a local bot server

## 4. Documentation

- [ ] 4.1 Update `docs/desktop/DESKTOP_APP_GUIDE.md` and `docs/reference/FISH_AUDIO_TTS.md`, which says the engine is bot-only; verify no "bot-only" claim remains
- [ ] 4.2 Add the entries to the 1.6.0 section of `CHANGELOG.md`; verify no new version section

## 5. Integration checks

- [ ] 5.1 Run the full test suite and `tests/unit/test_architecture_boundaries.py`; verify both pass
- [ ] 5.2 Independent review after the last edit by security-reviewer, architect and qa-reviewer; record the outcomes here
- [ ] 5.3 On Windows, build the `.exe`: save a token, restart, search a Fish voice and speak in Discord
