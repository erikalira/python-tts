# Design

## Context

- Every speech request, from Discord or HTTP, goes through `SpeakTextUseCase`
  and `TTSQueueOrchestrator`. The orchestrator resolves the effective engine and
  calls it.
- A queued item that is not processed at once has no reply channel back to the
  user.
- Storage is JSON or PostgreSQL, selected by `CONFIG_STORAGE_BACKEND`.
- On `/speak` over HTTP the `member_id` is supplied by the caller and protected
  only by the shared bot token.
- Stripe is called from the bot. Caddy publishes only `/speak`,
  `/voice-context`, `/voices` and `/health`.

## Goals / Non-Goals

**Goals:** one metering point for both transports; no new inbound surface; no
new dependency.

**Non-Goals:** see the proposal.

## Decisions

### Ask Stripe for the subscription state; no webhook
The bot stores `discord_user_id -> stripe_customer_id` when it first creates a
checkout. Entitlement is "this customer has an `active` subscription to the
configured price", cached for 10 minutes. A user who is over the free limit and
not known as premium is re-checked at most once per minute.
*Alternative:* webhooks. They need a public route, a signing secret, replay
protection and event ordering. Revisit if the number of Stripe reads becomes a
problem.

### Stripe over `aiohttp`, not the SDK
Four calls: create customer, create Checkout Session (`mode=subscription`), list
subscriptions, create Billing Portal Session. Same approach as the Fish engine.
Checkout creation and customer creation send an idempotency key.
*Alternative:* `stripe` package, a new dependency for four requests.

### Check at admission, debit at generation
- Admission (`SpeakTextUseCase`): if the effective engine is `fish-audio` and
  the text does not fit, return `quota_exceeded` immediately, so the user gets
  the message.
- Generation (orchestrator): debit atomically before calling the provider and
  give the bytes back if generation fails. This is the authoritative check.

*Alternative:* debit at admission. Items dropped or expired in the queue would
need a refund path of their own.

### Contracts inward
`application` defines the ports (usage store, subscription gateway) and the
quota service. Stripe and the JSON/PostgreSQL stores live in `infrastructure`
and are bound in `bot_runtime/container.py`. PostgreSQL debits with a single
conditional upsert; JSON uses a lock, valid for the single bot process.

### Configuration
`STRIPE_API_KEY` (restricted key: write Customers, Checkout and Portal; read
Subscriptions), `STRIPE_PRICE_ID`, `PREMIUM_FREE_BYTES=5000`,
`PREMIUM_PAID_BYTES=30000`, `FISH_AUDIO_COMMERCIAL_PERMISSION=false`. Premium is
on only when the key and price are both set; one without the other fails
startup. The price lives in Stripe, not in the code.

### HTTP result
`/speak` answers 402 with code `quota_exceeded`. The Desktop App shows the
message and points to `/premium` in Discord.

## Risks / Trade-offs

- [A holder of the bot token can spend another user's quota through `/speak`] →
  Accepted for this change: no money moves and the token is already trusted to
  speak as any member. Per-user tokens would be a separate change.
- [Many accounts to multiply the free quota] → Accepted; the cost is bounded by
  the Fish Audio account credit.
- [Stripe outage] → Last known status; new users count as free.
- [Status cache keeps premium up to 10 minutes after it ends] → Accepted.
- [More servers or processes later] → JSON storage is single-process; use
  PostgreSQL.
- [Selling in USD from a Brazilian Stripe account may not be allowed] → Checked
  in task 1.1 before anything depends on it; the currency is a property of the
  price.
- [Stored customer ids are personal data] → Only Discord id, Stripe customer id
  and byte counts are kept; email and card stay at Stripe.

## Migration Plan

1. Ship with Stripe unset: no behavior change.
2. Exercise with test keys.
3. Before live: written Fish Audio permission (or the paid model with credit),
   rotated Fish key, live Stripe product, price, portal and restricted key.
4. Rollback: unset `STRIPE_API_KEY` and `STRIPE_PRICE_ID` and restart. Active
   subscriptions keep billing, so cancel them in the Stripe dashboard if premium
   stays off.

## Open Questions

- Refund policy and the public terms page Stripe asks for: needed before live,
  does not change the code.
