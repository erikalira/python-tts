# Design

## Context

See proposal.md for motivation and spec `stream-notifications` for behavior.

Current state that shapes the approach:

- The bot client uses `Intents.default()` plus `voice_states`
  (`src/bot_runtime/container.py`). No presence or member intents.
- Persistence offers a JSON and a PostgreSQL backend selected by
  `CONFIG_STORAGE_BACKEND`. Both store only `TTSConfig` per guild/user, plus the
  separate interface-language repository. Postgres schemas ship as numbered SQL
  files (`deploy/postgres/001_…`, `002_…`) with copies in
  `deploy/k8s/base/postgres-initdb/`.
- Production (GCP e2-micro) runs the **JSON** backend, with configs on a bind
  mount at `/opt/python-tts/configs`. No Postgres on that host.
- The newer application contracts are `Protocol`s in `src/application/`
  (`InterfaceLanguagePreferenceRepository`), implemented in `src/infrastructure/`
  and bound in the container. `src/core/interfaces.py` holds the older ABCs.
- Long-running work starts once from `on_ready` (`_start_queue_worker_once`) and
  stops in `Container.shutdown()`.
- Admin gating already exists as `_can_manage_guild` in
  `src/presentation/discord_command_handlers.py`.
- The VM exposes HTTPS `/speak` through Caddy when a domain is configured. This
  change adds no inbound route.

## Goals / Non-Goals

**Goals:**
- Twitch support now, with YouTube/Kick addable as one new provider adapter plus
  container wiring, without touching the schema, commands or use cases.
- One code path for "who is live" decisions, testable without Discord or Twitch.
- Bounded load on a 1 GB e2-micro: polling cost grows with distinct channels,
  not with servers.

**Non-Goals:**
- Push delivery (EventSub, PubSubHubbub). The contract allows it later, but no
  inbound endpoint is built.
- A plugin registry, per-platform settings UI, or placeholder adapters.
- Editing the announcement while live (title/category updates).

## Decisions

### D1. Detect by polling Twitch Helix with an app access token
`GET /helix/streams?user_id=…` takes up to 100 IDs per call. An app token
(client-credentials grant, `TWITCH_CLIENT_ID` + `TWITCH_CLIENT_SECRET`) is enough
for public stream status. The adapter caches the token and fetches a new one on
expiry or on a 401, once per check.

- *Alternative: EventSub webhooks.* Instant, but needs a new public HTTPS route,
  signature verification and subscription management for each channel. Rejected
  for v1: it adds an inbound attack surface and a stateful subscription lifecycle.
- *Alternative: EventSub WebSocket.* No inbound route, but needs a **user**
  access token with a refresh token, which is another secret that expires.
  Rejected.
- *Alternative: Discord presence.* Needs privileged intents and only covers
  server members. Rejected (proposal non-goal).

Polling also makes restarts safe: every check compares fresh platform state with
persisted state, so nothing depends on receiving an event that was missed.

### D2. Contracts are application-layer Protocols
New module `src/application/stream_notifications.py` (use cases) and the
contracts it consumes:

```
StreamStatusProvider (one per platform)
  platform: str                                   # "twitch"
  resolve_channel(raw: str) -> ChannelLookup       # found(ref) | not_found | unavailable
  live_status(refs) -> StatusBatch                 # ok({platform_channel_id: LiveStream|None}) | failed(reason)
                                                   # MUST return an entry for every requested ref:
                                                   # None = offline; a missing key = unknown (no change)

StreamNotificationRepository
  get/set announcement channel (guild)
  add/remove/list subscriptions (guild)
  list_all_subscriptions() -> grouped by (platform, channel_id)
  record_announced / record_live_seen / record_offline_miss / clear_live

StreamAnnouncer
  post(guild_id, announcement_channel_id, LiveStream) -> AnnounceResult(message_id) | failure kind
  delete(announcement_channel_id, message_id) -> deleted | already_gone | forbidden | failed
```

The announcer implementation lives in `src/presentation/` (not
`infrastructure/discord/`) because it renders localized text through
`discord_i18n`, and infrastructure may not import presentation
(`tests/unit/test_architecture_boundaries.py`). It resolves the announcement
locale itself: guild interface language, then the Discord guild locale, then
`en-US`. Application never sees Discord locale data.

"Absent means offline" is a Twitch Helix detail. The Twitch adapter converts
absence into an explicit `None`, and the use case treats a missing key as
unknown. This way a future push-based provider with a cold cache after a
restart cannot read as "everyone went offline".

The results are typed (`ChannelLookup`, `StatusBatch`, `AnnounceResult`), not
dicts, as `docs/PROJECT_RULES.md` (Contracts) requires. `LiveStream` carries
display name, title, category, URL and started-at.

These go in `application/` and not in `core/interfaces.py`, following the
interface-language precedent. Archie confirms the placement.

### D3. Platform inference lives in application, URL parsing per provider
`AddStreamer` normalizes input: a URL host selects the provider (`twitch.tv`,
`www.twitch.tv`, `m.twitch.tv` → twitch). A bare name goes to the default
platform (`twitch`). A recognized host without a registered provider (`kick.com`,
`youtube.com`) yields "unsupported platform". The host→platform map is a small
table in application. Application interprets only the host: for a URL it hands
the provider the URL path untouched (`ilra`, `channel/UCxxx`). Each provider
extracts the channel from it (Twitch: the first path segment) and validates its
own name syntax inside `resolve_channel`.

### D4. Data model keyed by `(guild_id, platform, channel_id)`

```
stream_notification_settings
  guild_id                  BIGINT PRIMARY KEY
  announcement_channel_id   BIGINT NOT NULL
  updated_at                TIMESTAMPTZ NOT NULL DEFAULT now()

stream_subscriptions
  guild_id              BIGINT NOT NULL
  platform              TEXT   NOT NULL        -- no CHECK: new platforms need no migration
  platform_channel_id   TEXT   NOT NULL        -- platform's stable ID (Twitch user_id)
  display_name          TEXT   NOT NULL
  live_message_id       BIGINT NULL
  live_channel_id       BIGINT NULL            -- Discord channel the announcement was posted in
  offline_misses        SMALLINT NOT NULL DEFAULT 0
  added_by              BIGINT NOT NULL
  added_at              TIMESTAMPTZ NOT NULL DEFAULT now()
  PRIMARY KEY (guild_id, platform, platform_channel_id)
  INDEX (platform, platform_channel_id)        -- poller fan-out
```

Column names keep Discord channels (`announcement_channel_id`,
`live_channel_id`) and platform channels (`platform_channel_id`) apart, because
renaming a column later would need a migration. `live_channel_id` satisfies
"delete from the channel it was posted in". `platform_channel_id` is TEXT
because YouTube IDs are strings.

- `RemoveStreamer` takes the stored identity `(platform, platform_channel_id)`
  that the `/streams remove` autocomplete returns (D7). It never calls the
  provider, so banned, deleted or renamed channels can still be removed. It never
  matches the stored `display_name`, which goes stale after an offline rename. If
  the value typed is not a valid autocomplete value, the command replies "not
  registered".
- The `record_*` methods update existing rows only. They never re-create a
  registration that `/streams remove` deleted while a post was in flight: in
  Postgres the `UPDATE` matches no row, and the JSON repo behaves the same way.
  The JSON repo does not read-modify-write across an `await`. A per-guild
  `asyncio.Lock` serializes its writes.

JSON backend: one file per guild,
`<CONFIG_STORAGE_DIR>/stream_notifications/<guild_id>.json`, written atomically
(temp file + `os.replace`). The existing JSON repositories write in place. This
file changes on every transition, so a torn write would lose message IDs.

### D5. One check = `PollStreamsOnce`, a pure decision over fetched state

```
subs = repo.list_all_subscriptions()           # grouped by (platform, channel_id)
for platform, refs in subs.by_platform():
    batch = providers[platform].live_status(refs)
    if batch.failed: log; continue             # spec: provider failure = no changes
    for (guild, sub) in subs[platform]:
        if sub.platform_channel_id not in batch.status: continue   # unknown: no change
        live = batch.status[sub.platform_channel_id]
        match (sub.is_announced, live):
          (False, live)   -> if guild has channel: announcer.post -> record_announced
          (True,  live)   -> if offline_misses>0: reset; refresh display_name
          (True,  None)   -> misses+1; if misses>=2: announcer.delete -> clear_live
          (False, None)   -> nothing
```

- The offline threshold (2) and the interval (60 s) are constructor parameters
  with defaults, not env vars. YAGNI until someone needs to tune them.
- Each guild/subscription step is isolated with its own exception handling. One
  bad guild cannot abort the cycle.
- `already_gone` and `not_found` on delete clear the state (spec: moderator
  deleted it). `forbidden` on delete also clears the state and logs a warning;
  keeping it would block that streamer's next announcement forever. A transient
  `failed` keeps the state and retries. `forbidden` on post logs and does not set
  state, so it retries on the next check. That is bounded by the 60 s interval.
- If a post succeeds but `record_announced` finds no row (the streamer was
  removed mid-post), the poller deletes the orphan message.
- `record_live_seen` (reset misses, refresh `display_name`) belongs to the
  repository contract alongside the other `record_*` methods.
- Display-name refresh comes for free from the `live_status` response while
  live. Offline renames are picked up at the next live session.

### D6. Poller runtime in `bot_runtime/`
`StreamPoller` (asyncio task) calls `PollStreamsOnce` every interval and logs
the duration and counts. It starts from `on_ready` next to the queue worker,
guarded the same way, and only when credentials are present. It is stopped in
`Container.shutdown()`. The first check runs right after startup, which is how
the restart reconciliation happens.

### D7. Presentation
- `/streams` is an `app_commands.Group` with `set-channel`, `add`, `remove`,
  `list`, registered with the existing tree and `DiscordCommandTranslator`.
- `set-channel` takes an optional native text-channel parameter. discord.py
  allows autocomplete only on string and number options, not on channel options.
  When the parameter is omitted, the bot uses the text channel named `streams`,
  or asks the admin to pick one when none exists.
- `remove` takes a string option with autocomplete over the guild's
  registrations. Each choice is labelled with the display name and platform, and
  its value encodes `platform:platform_channel_id`. That value is parsed in
  presentation and handed to `RemoveStreamer` as a typed identity.
- Permission check reuses `_can_manage_guild`. The bot's own channel
  permissions (`view_channel`, `send_messages`, `embed_links`) are checked from
  `channel.permissions_for(guild.me)` at set time. Deleting its own messages
  needs no extra permission.
- The announcement is an embed (title link, category, a "live" marker). Its
  locale resolves through the guild interface language, falling back to the
  guild locale, then `en-US`, the same order the bot already documents.
- i18n keys are added to both catalogs (`pt-BR`, `en-US`). Command names stay
  English.

### D8. Settings
`Config` gains `twitch_client_id` and `twitch_client_secret` (optional, read like
`FISH_AUDIO`), plus `stream_max_subscriptions_per_guild` (default 50). If only
one of the two credentials is set, startup logs a configuration error, and the
feature stays disabled. The bot is not blocked.

## Risks / Trade-offs

- [Up to ~60 s (plus one check) detection lag] → Acceptable for announcements.
  Push delivery remains possible behind the same provider contract.
- [Twitch outage looks like "everyone went offline"] → Failed batches are not
  observations (spec). Only successful checks count misses.
- [Partial batch: a channel missing from a successful response] → The Twitch
  adapter maps absence to `None` (offline), because Helix omits offline streams
  by design. Inside the use case, a missing key means unknown and causes no
  change (D2).
- [Rate limit] → Distinct channels / 100 calls per check. 50 registrations ×
  N guilds deduplicated, far under Helix's ~800 req/min app limit.
- [JSON torn writes on the VM] → Atomic replace (D4).
- [Secret leakage via logs/exception text] → The client never logs request
  headers or the token response body. Error messages carry the status code only.
  Gard reviews.
- [A post succeeds but persisting the message ID fails] → The next check sees
  "not announced" and posts again, which creates a duplicate. This is rare and
  logged at error level. Accepted over a two-phase scheme.
- [YouTube may need push delivery] → The contract returns status in batches and
  does not assume polling. A push provider can keep an in-memory status cache
  that `live_status` reads.

## Migration Plan

1. Ship `deploy/postgres/003_stream_notifications.sql` (idempotent:
   `CREATE TABLE IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`) and its copy in
   `deploy/k8s/base/postgres-initdb/`, and add it to `kustomization.yaml`.
2. Postgres deployment shapes apply it in filename order before deploying the
   new image (`docs/deploy/BOT_PRODUCTION_PERSISTENCE.md`, *Suggested rollout*).
   `docker-compose.prod.yml` and `docker-compose.postgres.yml` currently mount
   only `001` into initdb (a pre-existing gap for `002`). Both files will mount
   `002` and `003` so a fresh volume gets the full schema. initdb runs only on
   an empty volume, so existing databases still apply the files by hand. Pipe
   reviews this.
3. GCP VM (JSON): add `TWITCH_CLIENT_ID` / `TWITCH_CLIENT_SECRET` to the VM
   `.env`, then deploy manually over SSH (`vm-deploy.sh <tag>`). There is no
   schema step.
4. **Rollback:** `vm-deploy.sh --rollback`. The old image ignores the new JSON
   directory and the new tables, and has no `/streams` commands. Announcements
   posted before the rollback stay in the channel until deleted manually. Tables
   can stay in place. Dropping them is optional and loses only registrations.
