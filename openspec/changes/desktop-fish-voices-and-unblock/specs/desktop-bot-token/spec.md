# Spec Delta

## Purpose

Lets a user of the Windows executable authenticate against a token-protected bot
without editing environment variables, and keeps that secret out of plain files.

## ADDED Requirements

### Requirement: Token entry in the settings
The Desktop App settings SHALL have a masked field for the bot token, and the
token SHALL be sent on speech, channel detection and voice search requests.

#### Scenario: Save a token
- **WHEN** the user enters a token and saves
- **THEN** the next request uses it, also after restarting the app

#### Scenario: Clear the token
- **WHEN** the user empties the field and saves
- **THEN** the stored token is removed

### Requirement: Protected storage
The Desktop App SHALL store the token only in the operating system's credential
store, and MUST NOT write it to `config.json` or to logs.

#### Scenario: Credential store unavailable
- **WHEN** the token cannot be written to the credential store
- **THEN** the user is told it was not saved, and no plain-text copy is written

### Requirement: Environment variable fallback
The Desktop App SHALL use `BOT_SPEAK_TOKEN` when no token is stored.

#### Scenario: Existing setup
- **WHEN** nothing is stored and `BOT_SPEAK_TOKEN` is set
- **THEN** requests use the environment value
