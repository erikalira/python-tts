# ADR 0011: Premium Subscription With Stripe, Without A Webhook

## Status

Accepted, 2026-12-24, by the maintainer. Selling to real users still depends on
the prerequisites in
[PREMIUM_SUBSCRIPTION.md](../deploy/PREMIUM_SUBSCRIPTION.md#before-going-live).

## Context

The `fish-audio` engine costs the operator money on paid models. A monthly
subscription gives a user a larger allowance than the free one. The bot exposes
only `/speak`, `/voice-context`, `/voices` and `/health`, and runs as a single
small process.

## Decision

1. **Stripe only, over `aiohttp`.** Five REST requests do not justify the SDK as
   a new dependency. The entitlement port answers only "premium or not", so
   another payment source can be added.
2. **The bot asks Stripe; there is no webhook.** Entitlement is an `active`
   subscription of the customer the bot created for the user. Stripe is asked
   only when a text does not fit the free allowance, and for `/premium`, with a
   short in-memory cache and a 24-hour limit on stale answers.
3. **Check at admission, debit at generation.** Admission refuses early so the
   user gets a message. The atomic debit just before the provider call is
   authoritative, and a failed or cancelled generation is refunded.

## Consequences

- No new inbound route, signing secret or event ordering to handle.
- Revocation is not immediate: premium can last up to 10 minutes after a
  subscription ends.
- Several quick requests can be accepted and some later dropped at generation,
  with no reply.
- A provider timeout can be billed by Fish Audio although the user is refunded.
- Holders of the bot token can spend a paying user's allowance through `/speak`;
  accepted and recorded in the
  [threat model](../security/THREAT_MODEL.md).

## Alternatives

- **Discord Premium Apps:** Discord's Developer Policy may require offering paid
  features through it. The maintainer chose Stripe only on 2026-12-24; revisit
  before going live if the policy applies to this account.

- **Webhooks:** need a public route, a signing secret, replay protection and
  event ordering. Revisit if the number of Stripe reads becomes a problem or
  immediate revocation is needed.
- **Debit at admission:** items dropped or expired in the queue would need their
  own refund path.
