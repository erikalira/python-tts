# Tasks

## 1. Preconditions

- [ ] 1.1 (operator) Create the Stripe test product and monthly price; confirm the account can charge in the chosen currency. Verify: a test price id exists.
- [ ] 1.2 Architect and security review of `design.md` before any code. Verify: verdicts recorded here.

## 2. Quota rules and storage

- [ ] 2.1 Define the usage and subscription ports and the quota service in `src/application/`. Verify: unit tests for limits, UTF-8 counting, month rollover and premium disabled.
- [ ] 2.2 Implement JSON and PostgreSQL stores with atomic debit and refund. Verify: tests for concurrent debits never passing the limit, on both backends.

## 3. Stripe

- [ ] 3.1 Implement the Stripe gateway with `aiohttp`, status cache and redaction. Verify: tests with a fake server for active, past due, canceled, outage, and no key or link in errors.
- [ ] 3.2 Add settings, validation and the live-billing gate, and wire them in the container. Verify: settings tests for partial configuration and live key with a free model; architecture boundary test passes.

## 4. Speech flow

- [ ] 4.1 Add the admission check and the debit/refund in the orchestrator, with `quota_exceeded`. Verify: tests for refusal without a provider call and refund on failure and timeout.
- [ ] 4.2 Map the result in Discord and HTTP presenters and the Desktop App; update `BOT_DESKTOP_HTTP_CONTRACT.md`. Verify: presenter, controller and desktop client tests.

## 5. Commands

- [ ] 5.1 Add `/premium status`, `subscribe` and `manage`, ephemeral, in both supported languages. Verify: command tests.

## 6. Documentation and integration

- [ ] 6.1 Document setup, secrets, going live and rollback, the threat model entry and the changelog. Verify: tech-writer drift check.
- [ ] 6.2 Run the full suite and start both runtimes with premium off. Verify: results recorded here.
- [ ] 6.3 (operator) In Stripe test mode: subscribe, speak past the free limit, cancel. Verify: result recorded here.

## 7. Reviews

- [ ] 7.1 Independent security and architecture review after the last edit. Verify: verdicts recorded here.
