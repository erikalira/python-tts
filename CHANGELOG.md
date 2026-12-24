# Changelog

## Unreleased

## 1.6.0 - 2026-12-22

### Added

- Premium subscription through Stripe, **off unless `STRIPE_API_KEY` and
  `STRIPE_PRICE_ID` are both set**. With it on, `fish-audio` speech has a monthly
  quota per user in UTF-8 bytes (`PREMIUM_FREE_BYTES`, default 5000;
  `PREMIUM_PAID_BYTES`, default 30000), other engines are not metered, and
  `/speak` answers `402` when a text does not fit. New `/premium status`,
  `subscribe` and `manage` commands. The `/premium` commands appear even with
  Stripe unset and answer that subscriptions are unavailable. No new dependency.
  **Action required before enabling on PostgreSQL:** apply
  `deploy/postgres/004_premium_subscription.sql` to an existing database. See
  [docs/deploy/PREMIUM_SUBSCRIPTION.md](docs/deploy/PREMIUM_SUBSCRIPTION.md).
- Release and deploy from GitHub, phone included (ADR 0010): `Cut Release`
  tags the current version once the tests passed on `main` and starts
  `Release`; `Deploy Cloud VM` deploys a tag or rolls back after the
  maintainer's approval in the protected `cloud-vm-production` environment.
  It reaches the host through IAP with a keyless Google identity (Workload
  Identity Federation) and a deploy key bound to a forced command that only
  accepts `deploy vX.Y.Z`, `rollback` and `health`. One-time setup:
  `scripts/deploy/setup-ci-deploy.sh`.
- Desktop App: Fish Audio voices. Choose `fish-audio`, then search a voice by
  name or paste its 32-character `reference_id`. Synthesis and search happen in
  the bot; the Fish Audio key never reaches the app. Search needs the updated
  bot.
- `GET /voices` on the bot searches the Fish Audio public voice library, under
  the same token rule as `/speak`, with its own rate limit allowance.
- Desktop App: a bot token field in the settings, stored in Windows Credential
  Manager. `BOT_SPEAK_TOKEN` keeps working when nothing is stored. New
  Windows-only dependency: `keyring`.
- Desktop App: option to use the voice configured in Discord (off by default).

### Changed

- **The Windows build no longer packages `.env`.** A locally built executable no
  longer carries the checkout's secrets or defaults: configure the bot URL, user
  ID and token in the app. **Action required:** `.exe` files built locally by
  earlier versions contain the `.env` of the checkout that built them. Delete
  them, and if one was ever shared, rotate every secret that `.env` held.
- The Desktop App does not follow redirects on requests that carry the token.
- The Desktop App never writes `BOT_SPEAK_TOKEN` in its own environment.

- **Breaking for older Desktop App builds:** `GET /voice-context` now requires
  the same token as `/speak` when `BOT_SPEAK_TOKEN` is configured, and answers
  `401` without it. Older builds do not send the token there, so against an
  updated bot with a token they lose channel detection (HTTP 401) until they are
  updated. `/speak` is unaffected.
- `GET /voice-context` is rate limited with `BOT_RATE_LIMIT_MAX_REQUESTS` and
  `BOT_RATE_LIMIT_WINDOW_SECONDS`, separately from `/speak`, and answers `429`
  over the limit.

### Fixed

- Desktop App: saved settings now apply to hotkey speech immediately. Services
  were rebuilt with the previous configuration until a restart.
- `GET /voice-context` no longer discloses a member's server and voice channel
  to callers without the token.
- The Caddy proxy no longer writes `X-Bot-Token` in plain text to
  `/data/access.log` or to its container log. **Operator action required:** a
  release does not ship the Caddyfile, so copy it to the host, recreate (restart)
  Caddy, purge the old logs and rotate the token in the bot and the Desktop App,
  in the order given in `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md` ("Removing a
  logged X-Bot-Token"). The same copy also publishes `GET /voices`: without it,
  voice search over HTTPS answers `404`.
- A token header containing non-ASCII characters is rejected with `401` instead
  of failing with `500`.
- `Deploy Cloud VM` no longer stops when the instance publishes no SSH host
  keys in guest attributes: it also accepts the host keys pinned in
  `VM_CI_DEPLOY_KNOWN_HOSTS`, which `setup-ci-deploy.sh` (or
  `setup-ci-deploy.sh --pin-host-key` alone) reads over the maintainer's pinned
  admin connection. Host key checking stays strict. The job also sets the
  project through `CLOUDSDK_CORE_PROJECT`, removing the Cloud Resource Manager
  warning.
- The CI deploy forced command runs `vm-deploy.sh` from `/` instead of the
  `ci-deploy` home, which the application owner cannot read: `docker compose`
  failed there with `stat .: permission denied`. Install it with
  `setup-ci-deploy.sh` (this also rotates the deploy key).

## 1.5.0 - 2026-12-15

### Added

- Fish Audio community voices in the `voice` autocomplete of `/config`,
  `/server-config` and `/speak`. With `FISH_AUDIO` set, an empty field lists
  the most used fish.audio voices in the user's Discord language, and typed text
  searches the whole public library (title, description and tags). Suggestions
  are marked 🐟 with their languages and use count; picking one stores its
  reference_id, so pasting a 32-character id is no longer needed. Results come
  from `GET https://api.fish.audio/model` with a 2-second budget and a 10-minute
  in-memory cache; if the provider is slow or failing, only the curated voices
  are suggested.
- `/config` and `/server-config` replies explain how to search community voices
  and name the title and author of a voice picked from the suggestions.

### Changed

- `FISH_AUDIO_MODEL` now defaults to `s3-pro-free`, which replaced
  `s2.1-pro-free` as Fish Audio's free model on 2026-12-02. A deployment that
  still sets `s2.1-pro-free` keeps working (the provider routes it to
  `s3-pro-free`), but should switch to the new name.
- The `voice` option descriptions mention the community voice search.
- Release and GCP deploy scripts: stricter pre-flight checks for gcloud
  authentication and instance status, and IAP follow-ups isolated from the
  deploy itself.

Failed queued speech is now classified by error type instead of by words found
in the error message. No result code is added, renamed or removed, but these
cases report a different code. Discord replies, HTTP error messages and any
dashboard grouped by `result_code` shift accordingly (HTTP status codes do not).

| Case | Before | After |
| --- | --- | --- |
| Connecting to the voice channel times out | `unknown_error` | `voice_connection_failed` |
| Other connection or channel-move failures whose message had none of the searched words | `unknown_error` | `voice_connection_failed` |
| The lost connection cannot be restored before playback | `unknown_error` | `voice_connection_failed` |
| Discord refuses that restore for lack of permission | `unknown_error` | `voice_permission_denied` |
| Discord refuses the connection with wording that omits "permission" (for example "Missing Access") | `unknown_error` | `voice_permission_denied` |
| Playback fails because the bot is no longer connected, with wording that had none of the searched words | `unknown_error` | `voice_connection_failed` |
| Playback fails while the bot is still connected, with a message mentioning "connection", "not connected", "dave" or "4017" | `voice_connection_failed` | `unknown_error` |
| A connection failure that is not a Discord refusal, with a message mentioning "permission" (for example a socket permission error) | `voice_permission_denied` | `voice_connection_failed` |
| Unrelated failure (speech provider, queue or configuration storage) whose message mentions "connection", "not connected", "dave" or "4017" | `voice_connection_failed` | `unknown_error` |
| Unrelated failure whose message mentions "permission" (for example a local file permission error) | `voice_permission_denied` | `unknown_error` |
