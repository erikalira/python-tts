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
browsers cannot call `/voice-context`: sending the token header needs a
preflight, which would require an `OPTIONS` route for that endpoint.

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
