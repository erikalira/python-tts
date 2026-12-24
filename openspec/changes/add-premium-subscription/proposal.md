# Proposal

## Why

Fish Audio speech is the one engine with a per-use cost for the operator (the
paid `s3-pro` model bills per UTF-8 byte). A monthly quota with an optional,
low-priced subscription lets heavy users cover that cost.

## What Changes

- Each Discord user gets a monthly quota of Fish Audio text, measured in UTF-8
  bytes: 5,000 free, 30,000 with premium. Both values are configurable.
- Premium is a recurring Stripe subscription at US$1 per month, renewed until
  the user cancels. It belongs to the user and applies in every server.
- New `/premium` commands: see usage and status, subscribe (Stripe Checkout),
  manage or cancel (Stripe Customer Portal).
- A Fish Audio request over quota is refused with a message that says how to
  subscribe. Other engines stay unlimited.
- The HTTP `/speak` path, used by the Desktop App, gets the same limit and a new
  `quota_exceeded` result.
- Premium is off unless Stripe is configured. With it off, nothing changes.
- Live (real money) billing does not start while the bot uses a free Fish model,
  unless the operator declares that Fish Audio granted commercial use in writing.

## Non-goals

- Server-wide plans, more than one tier, yearly plans, trials, coupons.
- Metering any engine other than `fish-audio`.
- Tax calculation or invoicing inside the bot. Tax obligations for Stripe sales
  stay with the operator.
- A premium purchase screen in the Desktop App.

## Capabilities

### New Capabilities

- `premium-subscription`: subscribing, managing and cancelling the paid plan,
  and how the bot decides who is premium.
- `fish-audio-usage-quota`: metering Fish Audio text per user and refusing
  requests over the monthly limit.

### Modified Capabilities

None. `voice-playback-failure-reporting` keeps its requirements; the new result
code is covered by `fish-audio-usage-quota`.

## Impact

- Code: `src/application/` (quota and premium rules, speak use case, queue
  orchestrator), `src/infrastructure/` (Stripe client, usage storage),
  `src/presentation/` (commands, i18n, HTTP presenter), `src/bot_runtime/`
  (settings, wiring), `src/desktop/services/` (message for the new result).
- External service: Stripe API, outbound only. No new public route and no new
  dependency.
- Configuration and secrets: a Stripe restricted key and a price id.
- Data: per-user monthly usage and the Discord-to-Stripe customer mapping.
- Contract: `docs/architecture/BOT_DESKTOP_HTTP_CONTRACT.md`.
- Operations: Stripe product, price and portal setup; before going live, the
  exposed Fish Audio key is rotated (see `docs/reference/FISH_AUDIO_TTS.md`).
