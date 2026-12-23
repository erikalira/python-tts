# Design

## Context

See proposal.md for why. Today:

- `SpeakController` (`src/presentation/http_controllers.py`) reads the token
  from `X-Bot-Token` or `Authorization: Bearer`, compares it with
  `hmac.compare_digest`, and rate limits with the shared `RateLimiter` before it
  does any other work. `VoiceContextController` does none of this.
- `Config` (`src/bot_runtime/settings.py`) already refuses to start when the bot binds a non-loopback host
  without `BOT_SPEAK_TOKEN`, so every reachable deployment has a token.
- The container builds one `InMemoryRateLimiter` and passes it, with the
  configured limit and window, to `SpeakController` and the Discord commands.
- The Desktop transport builds headers with `_build_headers(include_speak_token=...)`.
  `/speak` passes `True`. `/voice-context` and `/health` pass nothing, so no
  token is sent.
- `/voice-context` answers in JSON (`BotVoiceContextResponseDTO`), while `/speak`
  answers in plain text.

## Goals / Non-Goals

**Goals:**

- One token check and rate limit path for both endpoints, so they cannot drift.
- Error responses on `/voice-context` stay JSON, so the Desktop parser keeps
  one shape for that endpoint.

**Non-Goals:**

- No change to `/health`, `/ready`, `/observability`, `/version` or `/about`,
  or to what Caddy publishes (its logging does change, see decision 7).
- No per-IP limiting. Behind Caddy every request comes from `127.0.0.1`, and
  trusting `X-Forwarded-For` needs its own decision.
- No new settings. The endpoint reuses the existing limit and window.
- No move of `/speak`'s requirements into the new capability in this change.

## Decisions

1. **Pull the token check into one small shared helper in the presentation
   layer.** Both controllers call it, so header parsing and the constant-time
   compare live in one place. The alternative was copying `_presented_token` and
   `_is_authorized` into `VoiceContextController`, which is less work now but lets
   the two drift. An aiohttp middleware was the other option. It was rejected
   because the controllers are tested without aiohttp's app, and `/health` must
   stay open, which a middleware would need a route list for.

2. **Rate limit scope is `http:voice-context:token:<sha256[:12]>` (or
   `http:voice-context:anonymous` without a token) and does not include
   `member_id`.** Putting the member id in the scope, as `/speak` does, would
   give an enumerating caller a fresh allowance for each id, which defeats the
   point. The `http:voice-context:` prefix keeps the allowance separate from
   `/speak`, so normal desktop polling does not block speaking.

3. **Check order: auth, then rate limit, then query parsing.** This follows
   `/speak`, so an unauthorized caller cannot fill the limiter's buckets, and a
   rejected request reveals nothing about the member (spec: "Authentication is
   checked before the member is looked up").

4. **401 and 429 bodies are JSON** in the existing `BotVoiceContextResponseDTO`
   shape: `{"success": false, "code": "unauthorized", "message": "unauthorized"}`
   and `{"success": false, "code": "rate_limited", "message": "rate limit exceeded; retry after N seconds"}`.
   The Desktop parser already reads `code` and `message` from that shape. Plain
   text, as `/speak` uses, was rejected because it would give one endpoint two
   body formats.

5. **Desktop sends the token with `include_speak_token=True` on
   `get_voice_context`** and maps 401 and 429 to specific messages in
   `fetch_voice_context`, next to the existing 404 handling.

6. **Architecture boundary.** The shared helper stays in `src/presentation/`
   and depends only on `src/application/rate_limiting`. Nothing new imports
   `src/infrastructure/`. `tests/unit/test_architecture_boundaries.py` checks this.

7. **Caddy deletes `X-Bot-Token` from both its loggers** with the `filter`
   encoder around `json`. Caddy redacts only `Cookie`, `Set-Cookie`,
   `Authorization` and `Proxy-Authorization` by default. The site access log is
   not enough: proxy errors and warnings carry the request headers and go to the
   default logger (stderr, kept by Docker), so the global `log default` is
   filtered too. Turning the access log off was not chosen: it is the record of
   who called the public endpoints.

## Risks / Trade-offs

- [Older Desktop App builds lose channel detection against a bot with a token]
  → Release the Desktop App build in the same version as the bot change, and
  call it out in the release notes. `/speak` keeps working on old builds, so
  speech is not lost.
- [Desktop use could hit the limit and show detection errors] → The Desktop
  only calls `/voice-context` when the user clicks "Refresh detected channel"
  (`src/desktop/gui/main_window_sections.py`). There is no polling, so normal use
  stays well under 8 requests per 10 seconds. The separate scope keeps `/speak`
  unaffected.
- [Limiter is in memory and per process] → Same as `/speak` today. A restart
  resets buckets. This is acceptable because the token is the main control and
  the limit is a second layer.

## Migration Plan

1. Ship bot and Desktop App in one release (`release.sh vX.Y.Z`, then the
   Windows build).
2. No setting or data migration. Production already has `BOT_SPEAK_TOKEN` set.
   The release does not ship the Caddyfile: the maintainer copies it, recreates
   Caddy, purges old logs, verifies with a dummy token and only then rotates the
   token (`docs/deploy/SMALL_CLOUD_VM_DEPLOY.md`). An image rollback keeps the
   fixed Caddyfile.
3. After deploy and after the rotation, from the host: `curl -i https://<host>/voice-context?member_id=1`
   returns `401`, and the same call with `X-Bot-Token` returns `200` or `404`.
4. Rollback: `./scripts/deploy/deploy-gcp.sh --rollback` restores the previous
   image. The endpoint is open again until the fix is redeployed.
