# Tasks

## 1. Contracts and decision logic (application)

- [x] 1.1 Create `src/application/stream_notifications.py` with the typed value objects (`ChannelRef`, `LiveStream`, `ChannelLookup`, `StatusBatch`, `AnnounceResult`, delete outcome) and the `StreamStatusProvider`, `StreamNotificationRepository` and `StreamAnnouncer` Protocols from design D2; verify `tests/unit/test_architecture_boundaries.py` passes (no `src.infrastructure` import)
- [x] 1.2 Implement streamer input normalization (bare name → default platform; `twitch.tv`/`www.`/`m.` URLs → twitch; `kick.com`/`youtube.com` → unsupported; garbage → invalid) and verify with table-driven unit tests in `tests/unit/application/test_stream_notifications.py`
- [x] 1.3 Implement `ConfigureStreamsChannel`, `AddStreamer` (exists check, duplicate, per-guild cap, provider `unavailable`), `RemoveStreamer` (removes by stored `(platform, platform_channel_id)` identity, never by display name; deletes active announcement from `live_channel_id`) and `ListStreamers` use cases; verify each spec scenario under "Streamers are registered…", "Registrations are scoped…", "Unregistering…" and "Listing…" with fake provider/repo/announcer. Task 4.4 records the later command change to supply that stored identity through autocomplete.
- [x] 1.4 Implement `PollStreamsOnce` per design D5 (dedupe by `(platform, platform_channel_id)`, threshold 2, failed batch = no changes, missing key in a successful batch = unknown/no change, per-subscription isolation, display-name refresh, no-channel guilds skipped, `already_gone` clears state, `forbidden` keeps state); verify one unit test per scenario in "Going live…", "Going offline…", "Provider failures…", "Announcement state survives restarts", "Discord-side failures…", "Deletion targets…" and "Renamed channels…"
- [x] 1.5 Export the new use cases from `src/application/use_cases.py` if that module remains the public import surface; verify the existing `tests/unit/application/test_use_cases.py` still passes

## 2. Persistence

- [x] 2.1 Add `deploy/postgres/003_stream_notifications.sql` with the two tables and index from design D4 (`IF NOT EXISTS`, no CHECK on `platform`); verified two successful applications with `ON_ERROR_STOP=1` against temporary PostgreSQL 16, then confirmed both tables and the subscription indexes
- [x] 2.2 Copy it to `deploy/k8s/base/postgres-initdb/` and add it to `deploy/k8s/base/kustomization.yaml`; verified the SQL copies have identical hashes and Kustomize v5.6.0 renders exactly one `003_stream_notifications.sql` ConfigMap entry
- [x] 2.3 Mount `002_interface_language_preferences.sql` and `003_stream_notifications.sql` into initdb in `docker-compose.prod.yml` and `docker-compose.postgres.yml`; verify `docker compose -f <file> config` succeeds
- [x] 2.4 Implement the JSON repository (`<CONFIG_STORAGE_DIR>/stream_notifications/<guild_id>.json`, atomic temp-file + `os.replace` writes, per-guild `asyncio.Lock`, `record_*` never re-creates a removed registration) in `src/infrastructure/persistence/`; verify with unit tests covering round-trip, missing file, corrupt file, a failed write leaving the previous file intact, and the remove-during-post race (a `record_announced` after `remove` stores nothing)
- [x] 2.5 Implement the PostgreSQL repository following `postgres_storage.py` conventions; verify with unit tests using the same fakes/mocks as the existing Postgres storage tests, plus the integration test pattern in `tests/integration/` if one exists for Postgres
- [x] 2.6 Update `docs/deploy/BOT_PRODUCTION_PERSISTENCE.md` (schema file list and table descriptions) and `docs/deploy/DOCKER_POSTGRES_DEPLOY.md` (file list); verify the listed files exist

## 3. Twitch provider

- [x] 3.1 Implement the Twitch Helix client in `src/infrastructure/twitch/` with `aiohttp`: client-credentials token, cached until expiry, refetched once on 401; `resolve_channel` via `GET /helix/users?login=`; `live_status` via `GET /helix/streams?user_id=` in batches of 100; timeouts on every request; verify with unit tests using a fake HTTP layer (success, 401→refresh→success, 401 twice → failed batch, 5xx/timeout → failed batch, >100 IDs → multiple calls, absent ID → offline)
- [x] 3.2 Verify no log record, exception message or result field contains the client secret or the access token, with a test that captures logs across all failure paths and asserts neither value appears

## 4. Discord announcer and commands (presentation)

- [x] 4.1 Implement the Discord announcer in `src/presentation/` (it uses `discord_i18n`; infrastructure may not import presentation), resolving locale guild interface language → guild locale → `en-US` (post an embed with title link, category and live marker; delete by `(channel_id, message_id)` mapping `NotFound` → `already_gone` and `Forbidden` → `forbidden`); verify with unit tests on mocked `discord` objects
- [x] 4.2 Add the `/streams` `app_commands.Group` (`set-channel`, `add`, `remove`, `list`) to `src/presentation/discord_commands.py` with handlers in `discord_command_handlers.py`: guild-only, `_can_manage_guild` for management, bot channel-permission check on `set-channel`, autocomplete ranking a `streams` text channel first, "not configured" reply when the feature is disabled; verify with tests in `tests/unit/presentation/test_discord_commands.py` covering each permission and error scenario in the spec
- [x] 4.4 Switch `/streams remove` to a string option with autocomplete over the guild's registrations (label: display name + platform; value: `platform:platform_channel_id`), and change `RemoveStreamer` to take that stored identity without calling the provider (design D4/D7); verify tests for the spec scenarios "Remove a channel that no longer exists on the platform", "Remove a renamed streamer", "Remove an unknown streamer" (including a typed value that is not a valid choice), and the autocomplete listing only the current guild's registrations
- [x] 4.3 Add `pt-BR` and `en-US` entries for command descriptions, replies and the announcement to `discord_i18n.py`, and resolve announcement locale from the guild interface language → guild locale → `en-US`; verify the existing i18n completeness tests pass and a test asserts the `pt-BR` announcement text

## 5. Runtime wiring and configuration

- [x] 5.1 Add `twitch_client_id`, `twitch_client_secret` and `stream_max_subscriptions_per_guild` (default 50) to `src/bot_runtime/settings.py`; when only one credential is set, log a configuration error and disable the feature without failing startup; verify in `tests/unit/infrastructure/test_bot_runtime_settings.py`
- [x] 5.2 Add `StreamPoller` in `src/bot_runtime/` (interval 60 s, first check immediately, logs duration and counts, survives exceptions in a check); start it from `on_ready` next to `_start_queue_worker_once` only when credentials are set, stop it in `Container.shutdown()`; verify in `tests/unit/infrastructure/test_bot_runtime_container.py` (started once across reconnects, not started without credentials, stopped on shutdown)
- [x] 5.3 Bind the repository (by `CONFIG_STORAGE_BACKEND`), Twitch provider, announcer and use cases in `Container`; verify the bot container test builds with both backends and that `test_architecture_boundaries.py` passes
- [x] 5.4 Document `TWITCH_CLIENT_ID` / `TWITCH_CLIENT_SECRET` (optional, app identity from dev.twitch.tv, not a user login) in `.env.example` and `deploy/winsw/.env.windows-server.example`; add them as optional keys in `scripts/deploy/vm-bootstrap-env.sh`; add them to the k8s Secret (not the ConfigMap) in `deploy/k8s/base/`; verify the existing env-example/deploy tests pass

## 6. Documentation

- [x] 6.1 Add a stream-notifications section to `docs/architecture/RUNTIME_FLOWS.md` (poll cycle and announcement lifecycle) and list the new components in `docs/architecture/ARCHITECTURE.md`; verify the docs reference files that exist
- [x] 6.2 Add an operator note to `docs/deploy/SMALL_CLOUD_VM_DEPLOY.md` and `docs/operations/PRODUCTION_RUNBOOKS.md`: how to obtain Twitch credentials, enable the feature on the VM, and what "announcements not appearing" looks like in the logs; update `docs/README.md` if navigation changes

## 7. Integration checks and reviews

- [x] 7.1 Run the full unit suite with `.venv/bin/python -m pytest tests/unit` and the coverage gate; verify both pass without lowering the threshold
- [x] 7.2 Validate both runtimes: bot starts with and without Twitch credentials (`/streams` registered, poller running only with credentials); Desktop App startup is unaffected (`app.py` imports and its test suite pass)
- [x] 7.3 Manual end-to-end on a test server with real credentials: set channel, add a live and an offline streamer, observe the announcement, end the stream and observe deletion after two checks, restart the bot mid-stream and confirm no duplicate
  - Local Docker E2E: the user confirmed that a live Twitch announcement appeared, remained the only announcement after the bot restarted, and was deleted after the stream ended. The user also confirmed that a second registered streamer was announced on going live and its announcement was removed after going offline.
- [x] 7.4 Independent reviews after the last edit: Gard (credentials handling, logging, outbound calls), Archie (contracts and data model), Pipe (SQL file, compose/k8s mounts, env rollout); record findings and resolutions
  - Archie (pre-implementation): approved with conditions, no veto. The conditions were folded into D2/D4/D5 and tasks 1.3, 1.4, 2.4 and 4.1.
  - Gard: no veto. Fixed: markdown escaping of titles and names, and class-only failure logs in the handler paths. Rejected: `default_member_permissions` on the group, because it would hide `/streams list`, which the spec opens to every member.
  - Archie (post-implementation): no veto. Fixed: URL path extraction moved to the provider (D3), and providers held in a mapping in the container.
  - Pipe: no block on the VM/JSON path. Fixed: Twitch and Fish env passthrough in `docker-compose.prod.yml`; runbook row and `DROP TABLE` rollback; `ON_ERROR_STOP=1`; VM `--force-recreate` note and configs ownership pre-check; poller start/stop INFO lines.
  - Quinn (fix round, after the last code edit): approved, no veto. Accepted: the poller's "Check failed" log keeps its traceback, because the runbook relies on it (logs are internal). Open LOW items, not acted on: underscores escaped inside raw URLs in titles, and no test asserting the escaped category.
  - Verified that `docker-compose.vm.yml` forwards the `.env.runtime` keys through `env_file`.
  - Spencer (documentation drift check): no veto. Architecture, persistence, VM and runbook documentation match the implementation and delta spec. Corrected the proposal's `/streams remove` input description and task 1.3's stale provider-resolution wording after task 4.4 changed removal to stored-identity autocomplete. Main-spec sync remains pending by design. Release-note draft (GitHub generates release notes; version not set): "Added optional Twitch live-stream notifications for Discord servers. Admins can configure an announcement channel and register streamers with `/streams`; announcements are removed after two successful offline checks. Set both `TWITCH_CLIENT_ID` and `TWITCH_CLIENT_SECRET` to enable the feature."
- [x] 7.5 Run `graphify update .` and `openspec validate add-stream-notifications --strict`; verify both succeed
