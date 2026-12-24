# Spec Delta

## Purpose

Defines which voice the Desktop App asks the bot to speak with.

## ADDED Requirements

### Requirement: Fish Audio voices are selectable
The Desktop App SHALL let the user choose the `fish-audio` engine and identify the
voice by searching by name or by pasting a `reference_id`.

#### Scenario: Pick a search result
- **WHEN** the user picks a voice from the search results and saves
- **THEN** speech requests carry `fish-audio` and that voice's `reference_id`

#### Scenario: Malformed reference_id
- **WHEN** the engine is `fish-audio` and the voice id is not 32 hexadecimal characters
- **THEN** saving is refused with a message saying what is expected

### Requirement: Search failures are explained
The Desktop App SHALL tell the user why a search returned nothing, and SHALL stay
responsive while a search is running.

#### Scenario: Empty result
- **WHEN** the bot answers `200` with no voices
- **THEN** the message says there was no match or Fish Audio did not answer

#### Scenario: Bot without voice search
- **WHEN** the bot answers `404`
- **THEN** the app says the bot must be updated and that an id can still be pasted

#### Scenario: Rejected, limited or unconfigured
- **WHEN** the bot answers `401`, `429` or `503`
- **THEN** the message names the token, the wait or the missing Fish Audio key respectively

### Requirement: Use the voice configured in Discord
The Desktop App SHALL offer an option, off by default, under which speech requests
carry no voice configuration.

#### Scenario: Option on
- **WHEN** the option is on and the user speaks
- **THEN** the request has no `config_override`, and the bot uses the voice set for that user or server

#### Scenario: Option off
- **WHEN** the option is off
- **THEN** the request carries the app's engine, language, voice and speed, as before
