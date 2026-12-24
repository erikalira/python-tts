# Spec Delta

## Purpose

Lets clients of the bot find community voices by name without holding the voice
provider's credential.

## ADDED Requirements

### Requirement: Authenticated voice search
The bot SHALL answer `GET /voices` with the Fish Audio voices matching `query`,
optionally narrowed by `language`, under the same token rule as `/speak`.

#### Scenario: Search by name
- **WHEN** an authorized caller requests `/voices?query=narrator`
- **THEN** the response is `200` with `{"success": true, "code": "ok", "voices": [...]}`
- **AND** each voice has exactly `reference_id`, `title`, `languages`, `use_count` and `author`
- **AND** there are at most 25, in the provider's relevance order

#### Scenario: Empty query
- **WHEN** an authorized caller sends no `query`
- **THEN** the most used voices are returned, narrowed by `language` when given

#### Scenario: Error shape
- **WHEN** the request is refused
- **THEN** the body is `{"success": false, "code": ..., "message": ...}`

#### Scenario: Missing or wrong token
- **WHEN** a token is configured and the caller does not present it
- **THEN** the response is `401` with code `unauthorized` and the provider is not contacted

### Requirement: Bounded use of the provider
The bot SHALL check, in this order, the token, the rate limit, the provider
credential and the input, before contacting the provider. The rate limit SHALL use
the configured limit and window, in an allowance separate from `/speak` and
`/voice-context`.

#### Scenario: Over the limit
- **WHEN** an authorized caller exceeds the configured limit
- **THEN** the response is `429` with code `rate_limited`

#### Scenario: Oversized or malformed input
- **WHEN** `query` is longer than 100 characters, or `language` is given and does not fully match `[A-Za-z]{2,3}(-[A-Za-z]{2,4})?`
- **THEN** the response is `400` with code `invalid_query`

### Requirement: Unavailable or failing provider
The bot SHALL report a missing provider credential distinctly, and SHALL never
return the provider's credential, response body or error text.

#### Scenario: No credential configured
- **WHEN** the bot has no Fish Audio key
- **THEN** the response is `503` with code `voice_search_unavailable`

#### Scenario: Provider failure
- **WHEN** the provider fails or times out
- **THEN** the response is `200` with an empty list
