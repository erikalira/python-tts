# Premium Subscription

Operator guide for the paid Fish Audio quota and the `/premium` commands. The
decision behind it is in
[ADR 0011](../adr/0011-premium-subscription-with-stripe.md).

Premium is **off** unless both `STRIPE_API_KEY` and `STRIPE_PRICE_ID` are set.
While it is off nothing is metered and `/premium` answers that subscriptions are
unavailable. While it is on, only the `fish-audio` engine is metered, per Discord
user and UTC month, in UTF-8 bytes of text.

## Variables

| Variable | Default | Notes |
| --- | --- | --- |
| `STRIPE_API_KEY` | empty | Secret. A restricted key. `rk_test_` and `sk_test_` are accepted as test keys; the only live key accepted is `rk_live_`. Any other value fails startup. |
| `STRIPE_PRICE_ID` | empty | Monthly recurring price used to create checkouts. Changing it does not remove premium from people paying the old price. |
| `PREMIUM_FREE_BYTES` | `5000` | Monthly allowance without a subscription. |
| `PREMIUM_PAID_BYTES` | `30000` | Monthly allowance with a subscription. Not below the free one. |
| `FISH_AUDIO_COMMERCIAL_PERMISSION` | `false` | Set to `true` only with written permission from Fish Audio. Required to use a live key while `FISH_AUDIO_MODEL` ends in `-free`. |

Startup fails when only one of the two Stripe values is set, on the conditions
above, and when `CONFIG_STORAGE_BACKEND=json` is combined with
`TTS_QUEUE_BACKEND=redis`.

The VM deployment (`docker-compose.vm.yml`) reads these from
`/opt/python-tts/.env.runtime`. The production compose stack
(`docker-compose.prod.yml`) reads them from its env file.

## Applying a configuration change

A container restart does not reread the env file. Recreate the bot service:

- VM, in `/opt/python-tts`:

  ```bash
  docker compose --env-file .env.runtime -f compose.yaml up -d --force-recreate --no-deps bot
  ```

  Make the same change in your `.env.vm`; a later bootstrap would otherwise
  restore the old values.
- Production compose stack:

  ```bash
  docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --force-recreate --no-deps bot
  ```

## Enable

1. Finish [Stripe setup](#stripe-setup).
2. PostgreSQL only: apply the SQL from [Storage](#storage).
3. Set `STRIPE_API_KEY` and `STRIPE_PRICE_ID`.
4. [Recreate the bot](#applying-a-configuration-change).

## Verify

1. The startup log has `Premium subscription enabled (livemode=...)`, with the
   mode you expect.
2. `/premium status` shows the plan and usage.
3. `/premium subscribe` returns a link. Each user can run one `/premium`
   command every 10 seconds, across all servers; this is not configurable.

## Stripe setup

Do this in test mode first; live mode needs its own product, price, key and
portal configuration.

1. Create a product with one monthly recurring price. Put the price id in
   `STRIPE_PRICE_ID`. Confirm that the account can charge in the chosen
   currency.
2. Create a restricted key with **write** access to Customers, Checkout
   Sessions and the customer Billing Portal, and **read** access to
   Subscriptions. Grant nothing else.
3. Configure the customer portal and let customers cancel at the end of the
   billing period.
4. Enable the "limit customers to one subscription" setting. It works only while
   the customer portal login link is enabled.

Changing `STRIPE_PRICE_ID` does not affect a checkout link that is already open:
`/premium subscribe` hands it out again, at the old price, until it expires.

The bot sends the user back to `https://discord.com/channels/@me` after
checkout and from the portal. No webhook and no new public route are needed.

## Storage

- **JSON** (`CONFIG_STORAGE_BACKEND=json`, the VM default): data lives under
  `<CONFIG_STORAGE_DIR>/premium/`, with `customers.json` and
  `usage/<discord_user_id>.json`. No SQL step. Only one bot process may use the
  directory. Include it in whatever backs up `CONFIG_STORAGE_DIR`.
- **PostgreSQL**: tables `premium_usage` and `premium_customers`, from
  `deploy/postgres/004_premium_subscription.sql`. The compose files mount it
  into initdb, which runs **only on an empty volume**. On an existing database
  apply it by hand **before** setting the Stripe variables. It is idempotent:

```bash
psql -v ON_ERROR_STOP=1 "$DATABASE_URL" -f deploy/postgres/004_premium_subscription.sql
```

## Secrets and rotation

`STRIPE_API_KEY` goes in the runtime env file or secret store, never in a
ConfigMap, a command line or a committed file. The restricted key can read
customers' email addresses, so treat a leak as a personal-data exposure too.

To rotate:

1. Create a new restricted key with the same permissions.
2. Replace the value in the env file and
   [recreate the bot](#applying-a-configuration-change).
3. Run `/premium subscribe` (do not pay), wait 10 seconds, then
   `/premium manage`. Both must return a link. `/premium status` proves nothing
   here: it can answer without Stripe.
4. Only then revoke the old key in Stripe.

On a suspected leak, revoke first; while the key is refused the bot uses the
last known subscription answers for up to 24 hours.

## What the bot does when Stripe is unavailable

A cached answer is used for up to 24 hours, in memory only; after a restart or
past that limit, users count as free. `/premium subscribe` and `manage` refuse
with an error. A rejected key (401 or 403) is treated the same way.

In the logs:

- subscription lookups (speech over the free allowance, `/premium status`) log
  `[PREMIUM] Operator error` for a rejected key and
  `Subscription lookup failed` or `timed out` otherwise;
- a failed `/premium subscribe` or `manage` logs `[PREMIUM] Command failed` with
  the error class and, for a Stripe failure, the HTTP status, Stripe `type` and
  `code` and the request id. A rejected key shows there as
  `SubscriptionCredentialsError`.

A subscription that ends can keep premium for up to 10 minutes. A new one can
take up to 1 minute to be noticed.

## Recovering the customer mapping

The mapping is `(discord_user_id, live or test) -> Stripe customer id`. Every
customer the bot creates carries `metadata.discord_user_id`, so lost data can be
rebuilt from the Stripe dashboard or API.

Stop the bot before editing, and **finish rebuilding before you start it
again**: a paying user whose mapping is missing gets a new customer from
`/premium subscribe` and can be charged twice.

- JSON, `<CONFIG_STORAGE_DIR>/premium/customers.json` (on the VM,
  `/opt/python-tts/configs/premium/customers.json`). Add, correct or remove
  single entries and keep the rest of the file; keep its owner `1000:1000`:

```json
{
  "test": {},
  "live": { "123456789012345678": "cus_EXAMPLE" }
}
```

- PostgreSQL. `INSERT` adds a missing row only; it does not correct a wrong one:

```sql
-- missing row
INSERT INTO premium_customers (discord_user_id, livemode, stripe_customer_id)
VALUES (123456789012345678, TRUE, 'cus_EXAMPLE')
ON CONFLICT (discord_user_id, livemode) DO NOTHING;

-- wrong row
UPDATE premium_customers SET stripe_customer_id = 'cus_EXAMPLE'
WHERE discord_user_id = 123456789012345678 AND livemode = TRUE;

-- row to remove
DELETE FROM premium_customers
WHERE discord_user_id = 123456789012345678 AND livemode = TRUE;
```

The log line `[PREMIUM] Operator action needed: the stored payment customer of
user ... does not exist at the provider` means the stored id is gone or belongs
to the other mode. The user is treated as not premium and the bot never replaces
the mapping itself. Find the right customer in Stripe and correct the record, or
remove it so that the next `/premium subscribe` creates a new one.

Stripe keeps idempotency results for at least 24 hours, and the bot's customer
key is fixed per user and mode. If a customer is deleted within that time of its
creation, the next `/premium subscribe` can receive the deleted id again: wait,
or create the customer in Stripe (with `metadata.discord_user_id`) and map it by
hand.

An unreadable record makes the operation fail instead of counting as empty.
Repair or restore the named file.

## Before going live

Every item is required:

- written commercial permission from Fish Audio, or a paid `FISH_AUDIO_MODEL`
  with funded API credit;
- the Fish Audio key rotated (see
  [FISH_AUDIO_TTS.md](../reference/FISH_AUDIO_TTS.md));
- live product, price, restricted key, portal configuration (cancel at period
  end) and the one-subscription limit;
- confirmation that Discord's Developer Policy does not require selling the same
  feature through Premium Apps for this account, or Premium Apps added;
- a privacy notice, a procedure for deletion requests and a retention period for
  usage rows and customer mappings;
- a refund policy and the public terms page Stripe asks for;
- the currency confirmed for this Stripe account.

The bot stores the Discord user id, the Stripe customer id and monthly byte
counts. Email and payment data stay at Stripe.

## Rollback

1. Unset `STRIPE_API_KEY` and `STRIPE_PRICE_ID` and
   [recreate the bot](#applying-a-configuration-change).
2. **Active subscriptions keep billing.** If premium stays off, cancel them in
   the Stripe dashboard.

Stored data can stay; it is not read while premium is off.
