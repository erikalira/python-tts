# Tasks

## 1. Preconditions

- [ ] 1.1 (operator) Create the Stripe test product and monthly price; confirm the account can charge in the chosen currency. Verify: a test price id exists.
- [x] 1.2 Architect and security review of `design.md` before any code. Verify: verdicts recorded here.
  - Review: architect · 83b552a · approve with required changes, no veto · 2026-12-24
  - Review: security-reviewer · 83b552a · approve with required changes, no veto · 2026-12-24
  - Required changes folded into `design.md`, specs and these tasks. Maintainer decided: Stripe only (Discord policy to be confirmed before live); `/speak` quota-spending risk accepted.

## 2. Quota rules and storage

- [x] 2.1 Define the usage and subscription ports and the quota service in `src/application/`. Verify: unit tests for limits, UTF-8 counting, month rollover and premium disabled.
- [ ] 2.2 Implement JSON and PostgreSQL stores (usage and customer mapping) with atomic debit and receipt-based refund, plus the SQL files and kustomization entry. Verify: tests for concurrent debits never passing the limit and month-boundary refunds, on both backends.
  - Implemented; open only for verification (2026-12-24): tests pass on JSON and on the PostgreSQL SQL emulated with SQLite. No PostgreSQL server was available, so the 5 `postgres` cases were skipped. To close: `PREMIUM_TEST_DATABASE_URL=<disposable database> pytest tests/unit/infrastructure/test_premium_storage.py` (the tables are truncated).

## 3. Stripe

- [x] 3.1 Implement the Stripe gateway with `aiohttp`, status cache and redaction. Verify: tests with a fake server for active, past due, canceled, outage, staleness limit, timeout, and no key or link in errors, `repr` or logs.
- [x] 3.2 Add settings, validation and the live-billing gate, wire them in the container, and add the variables to `docker-compose.prod.yml` and `.env*.example`. Verify: settings tests for partial configuration, key prefixes and quoting, `sk_live_`, live key with a free model and JSON with Redis; architecture boundary test passes.

## 4. Speech flow

- [x] 4.1 Add the shared effective-config function, the admission check and the debit/refund in the orchestrator, with `quota_exceeded`. Verify: tests for refusal without a provider call (including no override), refund on failure, timeout and cancellation, and fail-closed on store error.
- [x] 4.2 Map the result in Discord and HTTP presenters and the Desktop App; update `BOT_DESKTOP_HTTP_CONTRACT.md`. Verify: presenter, controller and desktop client tests.

## 5. Commands

- [x] 5.1 Add `/premium status`, `subscribe` and `manage`, ephemeral, with the per-user cooldown, in both supported languages. Verify: command tests, including past due, stale cache and two concurrent subscribes producing one customer and one session.

## 6. Documentation and integration

- [x] 6.1 Document setup, secrets and rotation, SQL apply, mapping recovery, going-live prerequisites and rollback, the threat model entry, a short ADR (Stripe, polling, debit at generation) and the changelog. Verify: tech-writer drift check.
  - tech-writer drift check passed, 2026-12-24.
- [x] 6.2 Run the full suite and start both runtimes with premium off. Verify: results recorded here.
  - 2026-12-24, Linux/WSL, rerun after the review fixes: `ruff format --check`, `ruff check` and `pyright` clean (0 errors); `pytest` 1245 passed, 18 skipped (Redis, real TTS engines, PostgreSQL), coverage 85.90%; architecture boundary tests and `openspec validate --strict` pass. The startup checks below ran before those fixes; the wired container is covered again by the suite.
  - Bot: the real entrypoint ran with a fake env file and Discord login replaced by probes: `premium_enabled=False`, no Stripe gateway, `/health` 200, `/speak` 400 (member not in a voice channel), no premium directory, clean shutdown. No Discord connection was made.
  - Desktop: only the entry module was imported (no display). The app was not launched on Windows.
- [ ] 6.3 (operator) In Stripe test mode: subscribe, speak past the free limit, cancel. Verify: result recorded here.

## 7. Reviews

- [x] 7.1 Independent security and architecture review after the last edit. Verify: verdicts recorded here.
  - Review: security-reviewer · working tree on b6ac7e2 · approve · 2026-12-24
  - Review: architect · working tree on b6ac7e2 · approve, no blockers · 2026-12-24
  - After the reviews only a rate limiter test was added (architect's LOW finding, test-only). Final gates: `ruff`, `pyright` (0 errors), `pytest` 1246 passed, 18 skipped, `openspec validate --strict` valid.
