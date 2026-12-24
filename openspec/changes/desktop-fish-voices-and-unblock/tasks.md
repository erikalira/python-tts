# Tasks

## 0. Design review

- [x] 0.1 architect and security-reviewer review `design.md` and the specs before coding; record the outcomes here

- Review: architect · design (working tree on eccf2c6) · approve with changes, incorporated · 2026-12-23
- Review: security-reviewer · design (working tree on eccf2c6) · approve with changes, incorporated · 2026-12-23

## 1. Bot voice search endpoint

- [x] 1.1 Add the response DTOs, controller, presenter, route and container and `src/bot.py` wiring for `GET /voices`; verify with unit tests for 200, 401, 429, 400, 503 and the check order
- [x] 1.2 Extend the bot/desktop contract test with the exact payloads for 200, 400, 401, 429 and 503 and verify it passes
- [x] 1.3 Document `GET /voices` in `docs/architecture/BOT_DESKTOP_HTTP_CONTRACT.md`, including the ambiguous empty list; verify the examples match the contract test

## 2. Desktop bot token

- [ ] 2.1 Add `keyring` for Windows only to `pyproject.toml`, `requirements.txt` and `uv.lock`; verify `uv lock --check`
- [x] 2.2 Add the credential store port and adapter, token origin and edit intent, separate save outcomes, hygiene and no redirects; verify tests for save, clear, env fallback, store untouched by unrelated saves, missing or corrupt config, store failure, redirect, malformed token and no token in `config.json`, `repr` or logs
- [x] 2.3 Add the masked token field and remove box to the settings dialog and a `getpass` prompt to the console dialog; verify dialog tests
- [x] 2.4 In `scripts/build/build_clean_architecture.ps1`, add the hidden imports and remove the `.env` packaging; verify by test or inspection here and on the built file in 5.3

## 3. Desktop voice selection

- [x] 3.1 Add `use_discord_voice` to the configuration, both dialogs and `build_request`; verify tests with the option on and off and an old `config.json`
- [x] 3.2 Offer `fish-audio` in both dialogs with `reference_id` validation; verify validation and dialog tests
- [x] 3.3 Add the voice search client method and its error messages; verify tests for 200, empty, 401, 404, 429, 503 and timeout
- [x] 3.4 Add the search box and result list to the settings dialog, off the Tk thread; verify dialog tests and an e2e search against a local bot server

## 4. Documentation

- [x] 4.1 Update `docs/desktop/DESKTOP_APP_GUIDE.md` (token is sent to the bot URL, use HTTPS remotely, one shared operator token), `WINDOWS_BUILD_GUIDE.md` and `docs/reference/FISH_AUDIO_TTS.md`; verify no "bot-only" or bundled `.env` claim remains
- [x] 4.2 Add the entries to the 1.6.0 section of `CHANGELOG.md`; verify no new version section

## 5. Integration checks

- [x] 5.1 Run the full test suite and `tests/unit/test_architecture_boundaries.py`; verify both pass
- [x] 5.4 Review fixes: publish `/voices` in `deploy/vm/Caddyfile`, with a route test and the operator notes
- [x] 5.5 Review fixes: the tray flow resumes and notifies through the rebuilt hotkey manager and notifier
- [x] 5.6 Review fixes: tell users to delete earlier local `.exe` builds and rotate shared secrets
- [x] 5.7 Review fixes: store the token with local machine persistence
- [x] 5.8 Review fixes: tests for the save warning, the search wiring and the hidden imports
- [x] 5.9 Review fixes: list `/voices` with the token-protected endpoints in the deploy and security docs
- [x] 5.2 Independent review after the last edit by security-reviewer, architect and qa-reviewer; record the outcomes here

- Review: architect · eccf2c6..ab05eec · approve with conditions (`/voices` missing from the proxy), fixed in 5.4 · 2026-12-23
- Review: security-reviewer · ab05eec..working tree · approve, pending `uv.lock` (2.1) · 2026-12-23
- Review: qa-reviewer · ab05eec..working tree · approve · 2026-12-23
- Review: devops · ab05eec..working tree · approve with doc conditions, applied after the review (runbook check, `todo.md`); tag blocked until `uv.lock` · 2026-12-23

- [ ] 5.3 On Windows, build the `.exe`: check it holds no `.env`, save a token, confirm it is in Credential Manager, restart, search a Fish voice and speak in Discord
