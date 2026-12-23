# Spec Delta

## Purpose

Lets clients of the bot find community voices by name without holding the voice
provider's credential.

## ADDED Requirements

### Requirement: Authenticated voice search
The bot SHALL answer `GET /voices` with the community voices matching `query`,
optionally narrowed by `language`, under the same token rule as `/speak`.

#### Scenario: Search by name
- **WHEN** an authorized caller requests `/voices?query=narrator`
- **THEN** the response is `200` with `success: true` and a list of at most 25 voices
- **AND** each voice has `reference_id`, `title`, `languages`, `use_count` and `author`

#### Scenario: Empty query
- **WHEN** an authorized caller sends no `query`
- **THEN** the most used voices are returned, narrowed by `language` when given

#### Scenario: Missing or wrong token
- **WHEN** a token is configured and the caller does not present it
- **THEN** the response is `401` and the provider is not contacted

### Requirement: Bounded use of the provider
The bot SHALL rate limit `/voices` with the configured limit and window, in an
allowance separate from `/speak` and `/voice-context`, and SHALL bound the
length of `query` and `language`.

#### Scenario: Over the limit
- **WHEN** an authorized caller exceeds the configured limit
- **THEN** the response is `429` with code `rate_limited`

#### Scenario: Oversized input
- **WHEN** `query` is longer than 100 characters or `language` is not a short language code
- **THEN** the response is `400` and the provider is not contacted

### Requirement: Unavailable or failing provider
The bot SHALL report a missing provider credential distinctly, and SHALL never
return the provider's credential, response body or error text.

#### Scenario: No credential configured
- **WHEN** the bot has no Fish Audio key
- **THEN** the response is `503` with code `voice_search_unavailable`

#### Scenario: Provider failure
- **WHEN** the provider fails or times out
- **THEN** the response is `200` with an empty list
