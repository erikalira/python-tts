# Tasks

## 1. Preconditions

- [ ] 1.1 (operator) Create the Stripe test product and monthly price; confirm the account can charge in the chosen currency. Verify: a test price id exists.
- [x] 1.2 Architect and security review of `design.md` before any code. Verify: verdicts recorded here.
  - Review: architect · 83b552a · approve with required changes, no veto · 2026-12-24
  - Review: security-reviewer · 83b552a · approve with required changes, no veto · 2026-12-24
  - Required changes folded into `design.md`, specs and these tasks. Maintainer decided: Stripe only (Discord policy to be confirmed before live); `/speak` quota-spending risk accepted.

## 2. Quota rules and storage

- [ ] 2.1 Define the usage and subscription ports and the quota service in `src/application/`. Verify: unit tests for limits, UTF-8 counting, month rollover and premium disabled.
- [ ] 2.2 Implement JSON and PostgreSQL stores (usage and customer mapping) with atomic debit and receipt-based refund, plus the SQL files and kustomization entry. Verify: tests for concurrent debits never passing the limit and month-boundary refunds, on both backends.

## 3. Stripe

- [ ] 3.1 Implement the Stripe gateway with `aiohttp`, status cache and redaction. Verify: tests with a fake server for active, past due, canceled, outage, staleness limit, timeout, and no key or link in errors, `repr` or logs.
- [ ] 3.2 Add settings, validation and the live-billing gate, wire them in the container, and add the variables to `docker-compose.prod.yml` and `.env*.example`. Verify: settings tests for partial configuration, key prefixes and quoting, `sk_live_`, live key with a free model and JSON with Redis; architecture boundary test passes.

## 4. Speech flow

- [ ] 4.1 Add the shared effective-config function, the admission check and the debit/refund in the orchestrator, with `quota_exceeded`. Verify: tests for refusal without a provider call (including no override), refund on failure, timeout and cancellation, and fail-closed on store error.
- [ ] 4.2 Map the result in Discord and HTTP presenters and the Desktop App; update `BOT_DESKTOP_HTTP_CONTRACT.md`. Verify: presenter, controller and desktop client tests.

## 5. Commands

- [ ] 5.1 Add `/premium status`, `subscribe` and `manage`, ephemeral, with the per-user cooldown, in both supported languages. Verify: command tests, including past due, stale cache and two concurrent subscribes producing one customer and one session.

## 6. Documentation and integration

- [ ] 6.1 Document setup, secrets and rotation, SQL apply, mapping recovery, going-live prerequisites and rollback, the threat model entry, a short ADR (Stripe, polling, debit at generation) and the changelog. Verify: tech-writer drift check.
- [ ] 6.2 Run the full suite and start both runtimes with premium off. Verify: results recorded here.
- [ ] 6.3 (operator) In Stripe test mode: subscribe, speak past the free limit, cancel. Verify: result recorded here.

## 7. Reviews

- [ ] 7.1 Independent security and architecture review after the last edit. Verify: verdicts recorded here.
