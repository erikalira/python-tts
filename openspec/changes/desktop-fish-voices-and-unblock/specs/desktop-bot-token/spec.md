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

#### Scenario: Stored token without a config file
- **WHEN** `config.json` is missing or unreadable and a token is stored
- **THEN** the stored token is used

#### Scenario: Clear the token
- **WHEN** the user asks to remove the stored token and saves
- **THEN** it is deleted, and the running app falls back to `BOT_SPEAK_TOKEN` when set

#### Scenario: Saving other settings
- **WHEN** the user saves without editing the token
- **THEN** the credential store is not written, also when the token in use came from the environment

#### Scenario: Malformed token
- **WHEN** the token, after trimming, has whitespace or non-printable or non-ASCII characters
- **THEN** it is not sent or stored, and no message or log contains its value

### Requirement: Protected storage
The Desktop App SHALL store the token only in the operating system's credential
store, and MUST NOT write it to `config.json` or to logs.

#### Scenario: Credential store unavailable
- **WHEN** the token cannot be written to the credential store
- **THEN** the user is told it was not saved, and no plain-text copy is written

### Requirement: Environment variable fallback
The Desktop App SHALL use `BOT_SPEAK_TOKEN` when no token is stored, and MUST NOT
modify that variable.

#### Scenario: Existing setup
- **WHEN** nothing is stored and `BOT_SPEAK_TOKEN` is set
- **THEN** requests use the environment value

### Requirement: The token is not forwarded
The Desktop App MUST NOT follow HTTP redirects on requests that carry the token.

#### Scenario: Redirect answer
- **WHEN** the bot URL answers with a 3xx status
- **THEN** the request fails with a message and nothing is sent to the new location

### Requirement: No secrets inside the executable
The Desktop App build MUST NOT package the `.env` file.

#### Scenario: Local build with a .env present
- **WHEN** the executable is built from a checkout that has a `.env`
- **THEN** the executable contains no copy of it
