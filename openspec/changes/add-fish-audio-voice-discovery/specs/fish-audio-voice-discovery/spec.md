## ADDED Requirements

### Requirement: Community voice suggestions

When a Fish Audio API key is configured, the `voice` option autocomplete of
`/config`, `/server-config` and `/speak` SHALL include public voices from the
Fish Audio voice library after the curated catalog matches. Each suggestion's
value SHALL be the voice's reference_id. Suggestions SHALL be live provider
results, not a catalog shipped or persisted by the application.

#### Scenario: Browsing with an empty field
- **WHEN** a user opens the `voice` option without typing
- **THEN** the bot SHALL request the most used public voices filtered by the language of the user's Discord locale
- **AND** show them after the curated options, marked as Fish Audio voices

#### Scenario: Searching by name
- **WHEN** a user types text in the `voice` option
- **THEN** the bot SHALL search the public library by that text, best match first, without a language filter
- **AND** at least 10 of the 25 suggestions SHALL be community voices when that many are returned

#### Scenario: Pasted reference id
- **WHEN** the typed text is already a well-formed reference_id
- **THEN** the bot SHALL NOT query the voice library

#### Scenario: Only usable voices are suggested
- **WHEN** the library returns non-TTS models, models not yet trained, or malformed ids
- **THEN** those items SHALL NOT be suggested

### Requirement: Suggestions never break the option

Voice suggestions SHALL be bounded so the autocomplete answers within Discord's
deadline, and a provider failure SHALL degrade to curated suggestions only.

#### Scenario: Provider slow or failing
- **WHEN** the library request times out, fails, or returns an unexpected payload
- **THEN** the autocomplete SHALL return only the curated suggestions
- **AND** the failure SHALL NOT be cached
- **AND** no log line SHALL contain the API key or the provider's response body

#### Scenario: No key configured
- **WHEN** `FISH_AUDIO` is not set
- **THEN** the bot SHALL NOT call the voice library and SHALL NOT show community-search hints

#### Scenario: Repeated query
- **WHEN** the same query is typed again within 10 minutes
- **THEN** the cached answer SHALL be used without a new request

### Requirement: Discoverable guidance

Configuration replies SHALL tell users how to find community voices, and SHALL
name a recently suggested voice instead of only its id.

#### Scenario: Viewing the configuration
- **WHEN** a user runs `/config` or `/server-config` and the voice library is available
- **THEN** the voice resolution field SHALL explain that typing a name in `voice` searches fish.audio community voices

#### Scenario: Confirming a picked voice
- **WHEN** the configured Fish reference_id was returned by a recent search
- **THEN** the reply SHALL show the voice title and author, escaped as untrusted text

### Requirement: Free model default

`FISH_AUDIO_MODEL` SHALL default to `s3-pro-free`, the free tier that replaced
`s2.1-pro-free` on 2026-12-02.

#### Scenario: Model unset
- **WHEN** the bot starts without `FISH_AUDIO_MODEL`
- **THEN** every synthesis request SHALL send `model: s3-pro-free`
