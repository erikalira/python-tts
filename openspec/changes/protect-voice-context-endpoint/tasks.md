# Tasks

## 1. Shared token check

- [x] 1.1 Extract the token reading (`X-Bot-Token`, `Authorization: Bearer`) and constant-time compare from `SpeakController` into one helper in `src/presentation/`, and make `SpeakController` use it; verify every existing `/speak` auth test in `tests/unit/presentation/test_http_controllers.py` and `tests/contract/test_bot_desktop_http_contract.py` passes unchanged
- [x] 1.2 Run `tests/unit/test_architecture_boundaries.py` and verify the helper adds no import from `src/infrastructure/`

## 2. Protect GET /voice-context on the bot

- [x] 2.1 Give `VoiceContextController` the auth token, rate limiter, limit and window, and wire them in `src/bot_runtime/container.py` from the same config `/speak` uses; verify with a container test that the controller receives `config.speak_auth_token`
- [x] 2.2 Reject a missing or wrong token with `401` and JSON `{"success": false, "code": "unauthorized", "message": "unauthorized"}` before reading `member_id`; verify with unit tests for: no token, wrong token, `X-Bot-Token` ok, bearer ok, no member id still `401`, and identical bodies for a member in voice and one not in voice
- [x] 2.3 Keep the no-token behavior when `BOT_SPEAK_TOKEN` is not configured; verify with a unit test that a request without a token returns the voice context
- [x] 2.4 Rate limit after auth with scope `http:voice-context:token:<sha256[:12]>` (or `http:voice-context:anonymous`), without the member id, and answer `429` with JSON `code` `rate_limited`; verify with unit tests that 9 lookups of different member ids at limit 8 give `429` on the 9th, that a limit of `0` never gives `429`, and that hitting this limit leaves the `/speak` allowance untouched
- [x] 2.5 Add 401 and 429 cases for `/voice-context` to `tests/contract/test_bot_desktop_http_contract.py` and verify the Desktop parser reads `code` and `message` from both bodies

## 3. Desktop App sends the token

- [x] 3.1 Call `_build_headers(include_speak_token=True)` in `DiscordBotHttpTransport.get_voice_context`; verify with a desktop unit test that the request carries `X-Bot-Token` when a token is configured and none when it is not
- [x] 3.2 Map `401` and `429` from `/voice-context` to clear channel detection messages in `fetch_voice_context`; verify with unit tests for both statuses
- [x] 3.3 Extend `tests/e2e/test_desktop_to_bot_speak_flow.py` so a real local bot with a token configured answers the Desktop's voice context check; verify it passes

## 4. Documentation

- [x] 4.1 Update `docs/architecture/BOT_DESKTOP_HTTP_CONTRACT.md` with the `/voice-context` authentication, rate limit and the 401/429 payloads; verify the examples match the payloads asserted in the contract tests
- [x] 4.2 Add a release note entry that says older Desktop App builds lose channel detection against an updated bot until they are updated, and that `/speak` is unaffected; verify the entry is in `CHANGELOG.md` under the next version

## 5. Integration and review

- [x] 5.1 Run the full unit, contract and e2e suites for both runtimes (bot and Desktop App) and verify they pass
- [x] 5.2 Get an independent review from security-reviewer (auth) and architect (public contract) after the last edit, and record the outcome in this change
  - Review: architect · working tree against e2b739d (code, contract doc) · approve with notes, applied; no veto · 2026-12-22
  - Review: security-reviewer · working tree against e2b739d (code, then Caddyfile and docs) · approve with notes; no veto · 2026-12-22. Its last note (`ACME_EMAIL` in two runbook commands) was applied afterwards; the reviewer said that edit needs no further review
  - Deferred by the maintainer: two pre-existing Desktop App hardening items, for a follow-up change
- [ ] 5.3 After deploy and after 6.5, from the host, verify `curl -i https://<host>/voice-context?member_id=1` returns `401` and the same call with `X-Bot-Token` returns `200` or `404` (do not put the real token on the command line)

## 6. Keep the token out of the proxy logs

- [x] 6.1 Delete `request>headers>X-Bot-Token` from both Caddy loggers (default and site access log) in `deploy/vm/Caddyfile` and correct its comments
- [x] 6.2 Document the Caddyfile rollout, log purge and token rotation in `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md`, and add the `CHANGELOG.md` entry
- [ ] 6.3 Before merge, `caddy validate` passes on the new Caddyfile and the local dummy-token check in the runbook finds zero occurrences in both logs, with the `502` entries present
- [ ] 6.4 (maintainer, after merge) Copy the Caddyfile to the host, recreate Caddy, purge old access logs including rolled ones, and verify with a dummy token that new log lines contain zero occurrences of the header
- [ ] 6.5 (maintainer, only after 6.4) Rotate `BOT_SPEAK_TOKEN` in the bot and the Desktop App
