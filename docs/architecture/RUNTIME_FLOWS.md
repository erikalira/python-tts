# Runtime Flows

This guide helps contributors quickly understand how the two application modes start, compose dependencies, and reach the main shared flows.

## Why this exists

The repository has two independent runtimes:

- Discord bot
- Windows Desktop App

The architecture is easier to maintain when contributors can identify:

- the entrypoint for each runtime
- the composition root
- the main runtime coordinator
- where shared logic begins

For visual structure, pair this guide with [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md).

## Discord bot flow

### Entry path

1. `src/bot.py`
2. `src/bot_runtime/container.py`
3. `src/presentation/discord_commands.py`
4. shared use cases in `src/application/`

### Main responsibilities

- `src/bot.py`
  Starts the bot process and runtime setup.

- `src/bot_runtime/container.py`
  Builds dependencies and wires the Discord client, HTTP server, presenters, and use cases.

- `src/presentation/discord_commands.py`
  Registers slash commands and delegates command flows.

- `src/presentation/http_controllers.py`
  Handles HTTP requests exposed by the bot runtime.

### Shared logic boundary

Once the request reaches a use case in `src/application/`, the flow should be reusable and not Discord-specific.

## Desktop App flow

### Entry path

1. `app.py`
2. `src/desktop/app/bootstrap.py`
3. `src/desktop/app/desktop_app.py`
4. Desktop runtime coordinators and services
5. shared use cases in `src/application/` where applicable

### Main responsibilities

- `app.py`
  Starts the Desktop App runtime.

- `src/desktop/app/bootstrap.py`
  Creates the Desktop App composition root.

- `src/desktop/app/desktop_app.py`
  Coordinates initialization, runtime lifecycle, UI, tray, hotkeys, and shutdown.

- `src/desktop/app/tts_runtime.py`
  Coordinates TTS execution feedback and keyboard cleanup.

- `src/desktop/gui/main_window.py`
  Hosts the main panel used for configuration, visibility, and operator feedback.

## Shared flow examples

### Bot `/speak`

1. Discord slash command enters through `DiscordCommands`
2. A `TTSRequest` is built
3. `SpeakTextUseCase` in `src/application/` processes and queues the request
4. Presentation maps the typed result back to Discord

With the premium subscription on
([ADR 0011](../adr/0011-premium-subscription-with-stripe.md)), `fish-audio` text
is checked against the monthly quota before it is queued, debited just before
synthesis and refunded if synthesis fails or is cancelled. The same applies to
HTTP `/speak`.

### Bot stream notifications (bot runtime only)

Per-server live-stream announcements. Off unless both `TWITCH_CLIENT_ID` and
`TWITCH_CLIENT_SECRET` are set; `/streams` is registered either way and replies
"not configured" when the feature is off. The Desktop App does not take part.

Management (`/streams set-channel | add | remove | list`):

1. `DiscordStreamsCommandHandler` checks guild-only, Manage Server (except `list`) and feature-enabled
2. `ConfigureStreamsChannel`, `AddStreamer`, `RemoveStreamer` and `ListStreamers` in
   `src/application/stream_notifications.py` run against the `StreamNotificationRepository` and
   `StreamStatusProvider` contracts
3. `AddStreamer` resolves the input through the platform provider to the platform's stable channel ID.
   `/streams remove` offers this server's registrations as autocomplete choices (value
   `platform:platform_channel_id`); `RemoveStreamer` removes by that stored identity without calling the provider,
   so banned, deleted or renamed channels can still be removed, and deletes the active announcement through
   `StreamAnnouncer`

Poll cycle (`StreamPoller` in `src/bot_runtime/`, started from `on_ready`, stopped in `Container.shutdown()`):

1. The first check runs right after startup, then one check every 60 seconds. That first check is the restart
   reconciliation: persisted state is compared with fresh platform state.
2. `PollStreamsOnce` lists every registration grouped by `(platform, channel)` and asks each provider once per
   group (`TwitchStreamStatusProvider`: Helix `GET /streams`, up to 100 IDs per call, app access token).
3. A failed batch is not an observation: nothing changes and no offline miss is counted. A channel absent from a
   successful batch is unknown and also changes nothing.
4. Not announced and live: post one announcement (`DiscordStreamAnnouncer`, localized embed) in the server's
   channel, then persist the message ID and the channel it was posted in.
5. Announced and offline: count a miss; at two consecutive misses delete the message from the channel it was posted
   in and clear the state. Seen live again before that: reset the counter, no repost.
6. Each registration is processed in isolation, so one failing server cannot abort the cycle.

State lives in `stream_notification_settings` and `stream_subscriptions` (Postgres) or
`<CONFIG_STORAGE_DIR>/stream_notifications/<guild_id>.json` (JSON, atomic replace writes).

### Desktop hotkey to speech

1. Hotkey capture happens in `src/desktop/services/`
2. `DesktopAppHotkeyHandler` forwards captured text
3. `SpeakTextExecutionUseCase` coordinates execution
4. `DesktopAppTTSService` routes to remote bot delivery or local fallback
5. Desktop notification and cleanup are handled in desktop runtime modules

## Reading order for new contributors

When onboarding into the codebase, prefer this reading order:

1. `README.md`
2. `docs/architecture/ARCHITECTURE.md`
3. this file
4. the entrypoint and composition root for the runtime you are touching
5. the relevant shared use case or desktop runtime coordinator

## Design note

Large files are acceptable when they act as:

- entrypoints
- composition roots
- runtime coordinators
- narrow facades used during safe refactors

They should still remain readable enough for a contributor to follow the flow without relying on hidden historical knowledge.
