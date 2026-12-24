# Design

## Context

- Every speech request, from Discord or HTTP, goes through `SpeakTextUseCase`
  and `TTSQueueOrchestrator`. The orchestrator resolves the effective engine and
  calls it. The use case has no config repository today and reports
  `configured_default` when the request carries no override.
- A queued item that is not processed at once has no reply channel back to the
  user.
- Storage is JSON or PostgreSQL, selected by `CONFIG_STORAGE_BACKEND`.
- On `/speak` over HTTP the `member_id` is supplied by the caller and protected
  only by the shared bot token. The Desktop client gives up after 10 seconds.
- Stripe is called from the bot. Caddy publishes only `/speak`,
  `/voice-context`, `/voices` and `/health`.

## Goals / Non-Goals

**Goals:** one metering point for both transports; no new inbound surface; no
new dependency.

**Non-Goals:** see the proposal.

## Decisions

### Ask Stripe for the subscription state; no webhook
Entitlement is "the customer the bot created for this user has an `active`
subscription". `STRIPE_PRICE_ID` is used only to create checkouts, so changing
the price does not remove premium from people still paying the old one. The
entitlement port answers only "premium or not", so another payment source can be
added later.

The free limit is checked first; Stripe is asked only when the text does not fit
in it (and for `/premium`). The lookup has a total timeout of 3 seconds and one
call in flight per user. A premium answer is cached for 10 minutes, a
not-premium answer for 60 seconds, and a failed lookup is not repeated within 60
seconds. A user with no stored customer never causes a Stripe call. When Stripe
cannot be reached, the last answer is used for at most 24 hours, in memory only;
after that, or with no answer, the user is free. A 401 or 403 (a rejected key)
is logged as an operator error, distinct from an outage, but counts as a failed
lookup, so the last answer still serves for up to 24 hours.

*Alternative:* webhooks. They need a public route, a signing secret, replay
protection and event ordering. Revisit if the number of Stripe reads becomes a
problem or immediate revocation is needed.

### Customer mapping
`(discord_user_id, livemode) -> stripe_customer_id`, so test-mode ids are never
used with a live key. The first writer wins and the customer id is unique. The
customer carries `metadata.discord_user_id`, and the mapping is persisted before
any link is returned. A store that cannot be read fails the command; it does not
create a new customer. If the data itself is lost, the operator rebuilds it from
the Stripe customer metadata (runbook). A `resource_missing` answer for a stored
customer is logged for the operator and treated as not premium; the mapping is
not replaced automatically.

### No second charge
`subscribe` reads the subscriptions fresh, bypassing the cache. Any subscription
that has not ended (`active`, `trialing`, `past_due`, `unpaid`, `incomplete`,
`paused`) gets the manage link instead. It reuses an open Checkout Session of
the customer when one exists. A Stripe error refuses the command. The operator
also enables Stripe's "limit customers to one subscription" setting.
Idempotency keys cover only retries of one attempt: the customer key is derived
from the Discord id and mode; the checkout key is new for each attempt.

### Stripe over `aiohttp`, not the SDK
Create customer, create and list Checkout Sessions, list subscriptions, create
Billing Portal Session. *Alternative:* `stripe` package, a new dependency for
five requests.

Transport rules: explicit client timeout; redirects disabled; fixed base URL,
not configurable; form data built from a mapping. Errors keep only the HTTP
status, Stripe's `type` and `code` and the request id, never the body, URL,
headers or `repr` of the underlying exception. Fields holding the key or a
session URL are excluded from `repr`. The client session is closed on shutdown.

### `/premium` commands
`status`, `subscribe` and `manage` act only on the invoking user (no user or
customer argument), defer and reply ephemerally, and share a fixed per-user
cooldown of 10 seconds, not per guild, that cannot be configured off. Checkout
success and cancel and the portal return go to
`https://discord.com/channels/@me`; the bot sends no confirmation. Nothing about checkout,
portal or status is exposed over HTTP.

### Check at admission, debit at generation
- One function, shared by the use case and the orchestrator, resolves the
  effective configuration (override over stored configuration) and says whether
  it is metered, comparing the engine name case-insensitively.
- Admission (`SpeakTextUseCase`, just before enqueue): text that does not fit
  returns `quota_exceeded` at once, so the user gets the message.
- Generation (orchestrator): debit atomically just before calling the provider.
  This is the authoritative check. `debit` returns a receipt (user, UTC month,
  bytes) and `refund(receipt)` credits that month, never below zero.
- Provider error, timeout or cancellation: refunded. Once audio is generated
  (user left, connection or playback failure) or on a hard crash: stays debited.
  A timed-out request may still be billed by Fish; the operator absorbs it.
- Debit and refund sit outside the generation timeout. A store error at debit
  means no provider call. A refund error is logged and does not replace the
  original result.
- Admission reserves nothing: several quick requests can all be accepted, and
  those that no longer fit are dropped at generation with `quota_exceeded`, with
  no reply. Simpler than reservations.

*Alternative:* debit at admission. Items dropped or expired in the queue would
need a refund path of their own.

### Contracts inward
`application` defines the ports (usage store, customer mapping, subscription
gateway) and the quota service. Stripe and the JSON/PostgreSQL stores live in
`infrastructure` and are bound in `bot_runtime/container.py`. Stores do not
block the event loop. PostgreSQL debits with a conditional upsert that checks
the limit on the insert path too; new SQL goes in `deploy/postgres/` and
`deploy/k8s/base/postgres-initdb/`, and existing databases need it applied by
hand before Stripe is enabled. JSON files live under `CONFIG_STORAGE_DIR`, are
written atomically and use a lock valid for one process only, so premium with
JSON storage and the Redis queue fails startup.

### Configuration
`STRIPE_API_KEY` (restricted key: write Customers, Checkout and Portal; read
Subscriptions), `STRIPE_PRICE_ID`, `PREMIUM_FREE_BYTES=5000`,
`PREMIUM_PAID_BYTES=30000`, `FISH_AUDIO_COMMERCIAL_PERMISSION=false`. Premium is
on only when the key and price are both set; one without the other fails
startup. The price lives in Stripe, not in the code. The variables are added to
`docker-compose.prod.yml` and the `.env*.example` files.

Key check: the value is stripped; `rk_test_` and `sk_test_` are test keys,
everything else is live. The only live key accepted is a restricted one
(`rk_live_`); any other (`sk_live_`, `sk_org_`, unknown) fails startup. With a
live key, a model ending in `-free` (any case) needs the permission flag to be
exactly `true`.

### HTTP result
`/speak` answers 402 with a plain-text message; there is no code field on the
wire, and 402 on `/speak` is reserved for `quota_exceeded`. Older Desktop
clients show the text, so it must make sense alone. The Desktop App keys on the
status and points to `/premium` in Discord. `SpeakTextResult` carries an
optional typed quota field (premium, remaining bytes, renewal date) so free and
premium users get different messages. With Desktop local voice as fallback, a
402 falls back to local speech without showing the message (existing behaviour).

## Risks / Trade-offs

- [A holder of the bot token can spend a paying user's quota through `/speak`
  by sending their `member_id`] → Accepted by the maintainer (2026-12-24): a
  paid benefit can be drained. Signal: usage or 402s with no matching Discord
  activity. Recorded in the threat model. Per-user tokens would be a separate
  change.
- [Discord's Developer Policy may require selling the same feature through
  Premium Apps] → Maintainer chose to build on Stripe only; confirming that the
  policy does not apply, or adding Premium Apps, is required before live.
- [Many accounts to multiply the free quota] → Accepted; the cost is bounded by
  the Fish Audio account credit.
- [Stripe outage] → Last known status for up to 24 hours; new users count as
  free.
- [Status cache keeps premium up to 10 minutes after it ends] → Accepted.
- [More servers or processes later] → JSON storage is single-process; use
  PostgreSQL.
- [Selling in USD from a Brazilian Stripe account may not be allowed] → Task
  1.1, before anything real depends on it; the currency is a property of the
  price.
- [Discord id, Stripe customer id and usage are personal data] → Nothing else is
  kept; email and card stay at Stripe. Retention, deletion procedure and privacy
  notice are required before live.
- [The restricted key can read customers' email] → Documented with the key
  rotation steps.

## Migration Plan

1. Ship with Stripe unset: no behavior change.
2. Apply the SQL (PostgreSQL only) and exercise with test keys.
3. Before live: written Fish Audio permission (or the paid model with credit),
   rotated Fish key, live Stripe product, price, portal (cancel at period end),
   one-subscription limit and restricted key, Discord policy confirmed, privacy
   notice and deletion procedure.
4. Rollback: unset `STRIPE_API_KEY` and `STRIPE_PRICE_ID` and restart. Active
   subscriptions keep billing, so cancel them in the Stripe dashboard if premium
   stays off.

## Open Questions

Needed before live, none changes the code: refund policy and the public terms
page Stripe asks for; how long usage rows and mappings are kept and who handles
deletion requests; whether Discord's Premium Apps rule applies to this account.
