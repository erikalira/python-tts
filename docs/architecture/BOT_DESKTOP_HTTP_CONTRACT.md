# Bot/Desktop HTTP Contract

This guide documents the durable HTTP contract between the Windows Desktop App
and the Discord bot runtime.

## Why this exists

The repository contains two independent applications:

- Discord bot
- Windows Desktop App

They communicate through local HTTP endpoints exposed by the bot. The wire
format must remain explicit so both runtimes can evolve without depending on
hidden field conventions.

## Endpoints

Browser CORS is explicit and disabled by default. Configure
`BOT_HTTP_CORS_ALLOWED_ORIGINS` only when a browser client intentionally calls
the bot HTTP API. Native Desktop App HTTP calls do not require CORS.

Only `/speak` answers CORS preflight. When `BOT_SPEAK_TOKEN` is configured,
browsers cannot call `/voice-context` or `/voices`: sending the token header
needs a preflight, which would require an `OPTIONS` route for those endpoints.

### `GET /health`

Purpose: liveness and reachability check used by the Desktop App.

Success payload:

```json
{
  "status": "healthy"
}
```

### `GET /voice-context`

Purpose: detect the current guild/channel for a specific Discord member.

Query params:

- `member_id`: preferred identifier
- `user_id`: accepted alias for compatibility

Authentication:

- when `BOT_SPEAK_TOKEN` is configured, callers must send either
  `X-Bot-Token: <token>` or `Authorization: Bearer <token>`, as on `/speak`
- when the token is missing or wrong, the endpoint returns `401` before it reads
  `member_id` or looks up any Discord state
- without a configured token (loopback binds only) no token is required
- the Desktop App sends its configured token in `X-Bot-Token`

Rate limit:

- authorized requests are limited by `BOT_RATE_LIMIT_MAX_REQUESTS` per
  `BOT_RATE_LIMIT_WINDOW_SECONDS`; `0` disables the check
- the limit is one allowance per token, shared by every client that uses it
  (without a configured token, one anonymous allowance); it covers all member
  ids asked about and is separate from the `/speak` allowance
- a request over the limit returns `429`

Success payload:

```json
{
  "success": true,
  "code": "ok",
  "member_id": 123,
  "guild_id": 456,
  "guild_name": "Guild A",
  "channel_id": 789,
  "channel_name": "Sala 1"
}
```

Known failure payloads:

```json
{
  "success": false,
  "code": "member_required",
  "message": "member id is required"
}
```

```json
{
  "success": false,
  "code": "not_in_channel",
  "message": "user is not connected to a voice channel"
}
```

`401`:

```json
{
  "success": false,
  "code": "unauthorized",
  "message": "unauthorized"
}
```

`429` (the number of seconds varies):

```json
{
  "success": false,
  "code": "rate_limited",
  "message": "rate limit exceeded; retry after 10 seconds"
}
```

### `GET /voices`

Purpose: search the Fish Audio public voice library for a client of the bot. The
Fish Audio key stays in the bot.

Query params, both optional:

- `query`: text to search for, at most 100 characters. Without it the most used
  voices are returned
- `language`: narrows by voice language; when present it must fully match
  `[A-Za-z]{2,3}(-[A-Za-z]{2,4})?`, so an empty value is refused

Authentication:

- the same token rule as `/speak`
- without a configured token (loopback binds only) the route is open: a local web
  page can send a simple `GET` and spend Fish Audio quota, bounded only by the
  rate limit, although CORS stops it from reading the answer

Rate limit:

- `BOT_RATE_LIMIT_MAX_REQUESTS` per `BOT_RATE_LIMIT_WINDOW_SECONDS`, one
  allowance per token (without a configured token, one anonymous allowance),
  separate from `/speak` and `/voice-context`

The bot checks, in this order, the token, the rate limit, the Fish Audio
credential and the input, before it contacts the provider.

Success payload, with at most 25 voices in the provider's order:

```json
{
  "success": true,
  "code": "ok",
  "voices": [
    {
      "reference_id": "0123456789abcdef0123456789abcdef",
      "title": "Narrator",
      "languages": ["en", "pt"],
      "use_count": 42,
      "author": "someone"
    }
  ]
}
```

`title`, `languages` and `author` are written by third parties; show them as
plain text.

An empty `voices` list is ambiguous: nothing matched, or Fish Audio failed or
timed out. The provider's response body and error text are never returned.

`400` (the message names the rejected field, never its value):

```json
{
  "success": false,
  "code": "invalid_query",
  "message": "query must be at most 100 characters"
}
```

```json
{
  "success": false,
  "code": "invalid_query",
  "message": "language must be a tag such as 'pt' or 'pt-BR'"
}
```

`401`:

```json
{
  "success": false,
  "code": "unauthorized",
  "message": "unauthorized"
}
```

`429` (the number of seconds varies):

```json
{
  "success": false,
  "code": "rate_limited",
  "message": "rate limit exceeded; retry after 10 seconds"
}
```

`503`, when the bot has no Fish Audio key:

```json
{
  "success": false,
  "code": "voice_search_unavailable",
  "message": "voice search is not configured on the bot"
}
```

A bot older than this endpoint answers `404`.

### `POST /speak`

Purpose: enqueue or execute speech through the bot runtime.

Authentication:

- when `BOT_SPEAK_TOKEN` is configured, callers must send either
  `X-Bot-Token: <token>` or `Authorization: Bearer <token>`
- when the token is missing or wrong, the endpoint returns `401` with
  `unauthorized`
- production and non-loopback bot binds must configure `BOT_SPEAK_TOKEN`

Request payload:

```json
{
  "text": "hello",
  "member_id": "123",
  "guild_id": 456,
  "channel_id": 789,
  "config_override": {
    "engine": "edge-tts",
    "language": "pt-BR",
    "voice_id": "pt-BR-FranciscaNeural",
    "rate": 210
  }
}
```

Notes:

- `member_id` is sent by the Desktop App as configured text and normalized by
  the bot before reaching the use case.
- `guild_id` and `channel_id` remain optional.
- `config_override` is optional and partial values are merged against the bot's
  resolved base config.

Response behavior:

- the endpoint keeps returning plain text plus HTTP status, preserving the
  current external behavior
- requests must use `application/json`
- requests must be JSON objects
- request bodies are bounded by `BOT_HTTP_MAX_BODY_BYTES`
- text values longer than `MAX_TEXT_LENGTH` are rejected before queueing
- typed request parsing and response mapping now happen before final
  serialization at the HTTP boundary

`402`, only when the bot has a premium subscription configured:

- the monthly Fish Audio quota of `member_id` does not fit the text; nothing was
  queued or sent to the provider
- the body is a plain-text message that makes sense on its own, for clients that
  only show it. Only the status is stable: do not parse the body. There is no
  result code on the wire, and `402` on `/speak` is reserved for this case.
  Example body for a user without a subscription:

  ```text
  monthly Fish Audio quota exceeded: 3 bytes left, renews on 2027-01-01 (UTC). Subscribe with /premium subscribe in Discord or use another voice
  ```
- the Desktop App keys on the status and points to `/premium` in Discord. With
  the local-voice fallback enabled, it speaks locally without showing the
  message, as for other failures
- a text accepted here can still be dropped later, without a reply, if earlier
  queued requests used the remaining quota first

## Implementation rule

- DTOs define the cross-runtime contract
- transports parse JSON into DTOs before application/runtime code consumes it
- presenters/controllers may serialize DTOs into JSON or text only at the final
  HTTP boundary
- `tests/contract/test_bot_desktop_http_contract.py` encodes the durable
  Desktop App to bot HTTP expectations that release CI runs on Linux and
  Windows
- `tests/e2e/test_desktop_to_bot_speak_flow.py` proves the Desktop App HTTP
  client can call a real local bot HTTP server without Discord voice
  connectivity
