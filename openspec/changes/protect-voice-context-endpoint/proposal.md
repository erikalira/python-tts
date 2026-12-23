# Proposal

## Why

`GET /voice-context` returns the server name and voice channel name a Discord
member is in right now, given only their member id. The production Caddy proxy
publishes it on the internet (`deploy/vm/Caddyfile`), and the endpoint checks
no token and has no rate limit. Discord member ids are easy to find, so anyone
can track where a person is in voice. `/speak` already requires
`BOT_SPEAK_TOKEN`; this endpoint discloses more about people and is guarded
less.

## What Changes

- `GET /voice-context` requires the same token as `/speak` whenever
  `BOT_SPEAK_TOKEN` is configured (`X-Bot-Token` or `Authorization: Bearer`).
  A missing or wrong token gets `401` and no voice context.
- `GET /voice-context` is rate limited with the bot's existing limiter and
  settings (`BOT_RATE_LIMIT_MAX_REQUESTS`, `BOT_RATE_LIMIT_WINDOW_SECONDS`). The
  bucket does not depend on the member id asked for, so trying many ids does
  not get a fresh allowance per id.
- The Desktop App sends its configured speak token on `/voice-context`, the
  same way it already does on `/speak`.
- **BREAKING** for older Desktop App builds talking to a bot with a token
  configured: they do not send the token on `/voice-context`, so channel
  detection reports an HTTP 401 error. `/speak` is unaffected. Updating the
  Desktop App fixes it.
- The production Caddy proxy deletes `X-Bot-Token` from its logs.
- The bot/desktop HTTP contract doc records the new authentication and rate
  limit rule for `/voice-context`.

## Capabilities

### New Capabilities

- `bot-http-access-control`: who may call the bot's HTTP endpoints that act on
  or disclose Discord state, and how often. This change adds the
  `/voice-context` requirements. `/speak`'s existing token rule can move here
  later.

### Modified Capabilities

None.

## Impact

- Code: `src/presentation/http_controllers.py` (`VoiceContextController`),
  `src/presentation/http_presenters.py` (error payloads),
  `src/bot_runtime/container.py` (wiring),
  `src/desktop/services/discord_bot_client.py` (send token).
- Tests: `tests/unit/presentation/test_http_controllers.py`,
  `tests/contract/test_bot_desktop_http_contract.py`,
  `tests/e2e/test_desktop_to_bot_speak_flow.py`, desktop client tests.
- Docs: `docs/architecture/BOT_DESKTOP_HTTP_CONTRACT.md`, `CHANGELOG.md`.
- Public contract: changes the `/voice-context` wire behavior (new 401 and 429
  responses). This is a HIGH-risk surface (auth and public contract), so it
  needs review from security-reviewer and architect.
- No new dependency, setting or infrastructure.
- Operations: `deploy/vm/Caddyfile` changes. The proxy was writing `X-Bot-Token`
  in plain text to its logs (already so for `/speak`; this change would have
  added `/voice-context` checks). A release does not ship the Caddyfile, so the
  maintainer copies it, recreates Caddy, purges old logs and rotates the token
  (`docs/deploy/SMALL_CLOUD_VM_DEPLOY.md`).
