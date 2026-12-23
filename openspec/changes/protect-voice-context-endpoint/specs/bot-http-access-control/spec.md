# Spec Delta

## Purpose

Defines who may call the bot's HTTP endpoints that act on or disclose Discord
state, and how often, so that a member's voice presence and the bot's voice
output are only available to holders of the bot's shared token.

## ADDED Requirements

### Requirement: Voice context requires the bot token when one is configured
When `BOT_SPEAK_TOKEN` is configured, `GET /voice-context` SHALL answer with
voice context only for a request that presents that token, either as
`X-Bot-Token: <token>` or as `Authorization: Bearer <token>`. A request with a
missing or wrong token SHALL receive HTTP `401` and a body that names no
member, guild or channel. When no token is configured, the endpoint SHALL keep
answering without one.

#### Scenario: Request without a token is rejected
- **WHEN** `BOT_SPEAK_TOKEN` is configured and a client calls `GET /voice-context?member_id=123` with no token
- **THEN** the bot responds `401` with a JSON body whose `code` is `unauthorized`
- **AND** the body contains no member id, guild id or name, or channel id or name

#### Scenario: Request with a wrong token is rejected
- **WHEN** `BOT_SPEAK_TOKEN` is configured and a client sends `X-Bot-Token` with a different value
- **THEN** the bot responds `401` with `code` `unauthorized`

#### Scenario: Request with the token in X-Bot-Token succeeds
- **WHEN** `BOT_SPEAK_TOKEN` is configured, the member is in a voice channel, and the client sends the token as `X-Bot-Token`
- **THEN** the bot responds `200` with the member's guild and channel, as before

#### Scenario: Request with the token as a bearer credential succeeds
- **WHEN** `BOT_SPEAK_TOKEN` is configured and the client sends `Authorization: Bearer <token>`
- **THEN** the bot responds as it would for the same token in `X-Bot-Token`

#### Scenario: No token configured keeps loopback use working
- **WHEN** `BOT_SPEAK_TOKEN` is not configured (only allowed on a loopback bind) and a client calls `GET /voice-context?member_id=123`
- **THEN** the bot answers with the voice context without requiring a token

### Requirement: Authentication is checked before the member is looked up
The bot SHALL reject an unauthorized `GET /voice-context` request before it
reads the requested member id or looks up any Discord state, so a rejected
request reveals nothing about whether the member exists or is in voice.

#### Scenario: Unauthorized request reveals nothing about the member
- **WHEN** `BOT_SPEAK_TOKEN` is configured and an unauthorized client asks about a member who is in voice and then about one who is not
- **THEN** both requests receive the same `401` status and body

#### Scenario: Unauthorized request without member id still gets 401
- **WHEN** `BOT_SPEAK_TOKEN` is configured and an unauthorized client calls `GET /voice-context` with no `member_id`
- **THEN** the bot responds `401`, not `400`

### Requirement: Voice context requests are rate limited per caller
The bot SHALL limit authorized `GET /voice-context` requests using the bot's
configured request limit and window (`BOT_RATE_LIMIT_MAX_REQUESTS`,
`BOT_RATE_LIMIT_WINDOW_SECONDS`). The allowance SHALL be shared across all
member ids a caller asks about, and SHALL be separate from the `/speak`
allowance. A request over the limit SHALL receive HTTP `429` and no voice
context. A limit of `0` SHALL disable the check, as it does for `/speak`.

#### Scenario: Asking about many members hits the limit
- **WHEN** the limit is 8 requests per 10 seconds and an authorized client asks about 9 different member ids within 10 seconds
- **THEN** the 9th request receives `429` with a JSON body whose `code` is `rate_limited`
- **AND** the body contains no member, guild or channel details

#### Scenario: Voice context lookups do not use up the speak allowance
- **WHEN** an authorized client reaches the `/voice-context` limit
- **THEN** its next `POST /speak` within the same window is still evaluated against its own, unused `/speak` allowance

#### Scenario: Limit of zero disables the check
- **WHEN** `BOT_RATE_LIMIT_MAX_REQUESTS` is `0`
- **THEN** `GET /voice-context` is never answered with `429`

### Requirement: The reverse proxy does not log the bot token
The production reverse proxy SHALL NOT write the value of the `X-Bot-Token` or
`Authorization` request header to any of its logs, including the access log and
the logs of proxy errors.

#### Scenario: Proxied request with a token
- **WHEN** a client calls `/speak` or `/voice-context` through the proxy with `X-Bot-Token`
- **THEN** the new access log line for the request does not contain the token value or an `X-Bot-Token` request header

#### Scenario: Proxy error on a request with a token
- **WHEN** the bot is unreachable and the proxy logs an error for a request that carried `X-Bot-Token`
- **THEN** the logged entry does not contain the token value

### Requirement: Desktop App presents its token on voice context requests
The Desktop App SHALL send its configured speak token on `GET /voice-context`
in the same way it sends it on `POST /speak`. When it receives `401` or `429`
from that endpoint, it SHALL report a channel detection error that says the
token was rejected or that too many requests were made, without failing
`/speak`.

#### Scenario: Desktop sends the configured token
- **WHEN** the Desktop App has a speak token configured and checks the voice channel
- **THEN** its `GET /voice-context` request carries the token in `X-Bot-Token`

#### Scenario: Desktop reports a rejected token
- **WHEN** the bot answers the Desktop App's `GET /voice-context` with `401`
- **THEN** channel detection reports that the bot rejected the token, and speaking through `/speak` is not blocked by it
