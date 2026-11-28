## Why

Communities using the bot have no way to be told when one of their streamers goes
live, so they rely on each member following every streamer on Twitch. Server
admins want a single channel where the bot announces live streams, without the
channel filling up with stale "is live" messages after the stream ends.

Discord's bot API cannot see which members have Twitch connected to their
account (the Connections page is only readable with a per-user OAuth2
`connections` grant), so streamers are registered explicitly by server admins
instead of being discovered.

## What Changes

- Add a `/streams` slash-command group to the Discord bot, gated by the
  **Manage Server** permission (the same rule `/server-config` uses):
  - `/streams set-channel channel:<#channel>` — chooses the announcement channel
    for the server; a channel named `streams` is suggested when it exists.
  - `/streams add streamer:<name or URL>` — registers a streamer for the server;
    accepts `ilra` or `https://twitch.tv/ilra`, and verifies the channel exists.
  - `/streams remove streamer:<registration>` — offers this server's registered
    streamers as autocomplete choices, unregisters the selected identity and
    deletes its active announcement, if any.
  - `/streams list` — shows registered streamers and which are live now.
- A background poller checks registered streamers about every 60 seconds and:
  - posts one announcement in the configured channel when a streamer goes live;
  - deletes that announcement when the streamer has been offline for two
    consecutive checks (tolerates short drops without delete/repost churn).
- Announcement message IDs are persisted, so a bot restart neither orphans
  announcements nor posts duplicates.
- Streaming platforms are modelled as pluggable providers keyed by platform.
  **Only Twitch is implemented**; YouTube and Kick are future work that must not
  require a schema, command or use-case change.
- Channels are stored by the platform's stable channel ID plus a display name, so
  a streamer renaming their channel does not silently break notifications.
- New environment variables `TWITCH_CLIENT_ID` and `TWITCH_CLIENT_SECRET` (an
  app identity for the bot, not a user login). When they are absent, the feature
  is disabled and the bot starts normally.
- Command names are English, like every existing command; descriptions and
  announcement text are localized (`pt-BR`, `en-US`) through the existing i18n
  catalog, using the server's interface language.

Not breaking: no existing command, entity, schema or runtime behavior changes.

### Non-goals

- Counting or listing members who have Twitch connected (not possible through
  the bot API).
- Discord presence detection and privileged gateway intents.
- Members registering themselves (`/streams me`); only admins register in v1.
- YouTube and Kick providers.
- Webhook/EventSub delivery or any new public inbound endpoint.
- Desktop App changes.

## Capabilities

### New Capabilities
- `stream-notifications`: Per-server live-stream announcements — announcement
  channel configuration, streamer registration, live/offline detection through
  platform providers, and the lifecycle of the announcement message.

### Modified Capabilities
<!-- None. openspec/specs/ is empty; no existing spec's requirements change. -->

## Impact

**Code (bot runtime only):**
- `src/application/` — new stream-notification use cases and the contracts they
  depend on (provider, repository, announcer).
- `src/infrastructure/` — Twitch Helix client (`aiohttp`), JSON and PostgreSQL
  repositories, Discord announcer.
- `src/presentation/` — `/streams` command group, handlers, i18n entries.
- `src/bot_runtime/` — settings for the Twitch credentials, container wiring,
  poller start/stop alongside the queue worker.

**Persistence:** new tables in a new `deploy/postgres/003_stream_notifications.sql`
(plus the k8s initdb copy). Production on the GCP VM uses JSON storage and is
unaffected by the SQL file; Postgres deployment shapes must apply it.

**Config:** `.env.example`, `scripts/deploy/vm-bootstrap-env.sh` (optional keys),
`deploy/winsw/.env.windows-server.example`, `deploy/k8s/base/` (secret, not a
ConfigMap value).

**Dependencies:** none added. Uses `aiohttp` and `discord.py`, already present.

**Untouched:** `src/desktop/**`, `app.py`, gateway intents, the HTTP server.

**Reviews required (HIGH-risk surfaces):** Gard (new secrets, outbound
integration), Archie (new contracts and data model), Pipe (SQL migration and
rollout of new env keys).
