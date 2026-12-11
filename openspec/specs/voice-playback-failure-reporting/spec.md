# voice-playback-failure-reporting Specification

## Purpose

Defines how a failed queued speech request is classified and recorded, so that users and operators can tell voice problems apart from other failures.

## Requirements

### Requirement: Voice connection failures are reported as such
The system SHALL report `voice_connection_failed` when a queued request fails because the voice connection cannot be established, restored or kept, regardless of how the underlying error is worded.

#### Scenario: Connection attempt times out
- **WHEN** connecting to the voice channel times out
- **THEN** the result code is `voice_connection_failed`

#### Scenario: Reconnection before playback fails
- **WHEN** the connection is lost before playback and cannot be restored
- **THEN** the result code is `voice_connection_failed`

#### Scenario: Voice gateway rejects the session
- **WHEN** the voice gateway closes the session with a fatal close code
- **THEN** the result code is `voice_connection_failed`

#### Scenario: Connection drops during playback
- **WHEN** playback raises or the player reports an error, and the bot is no longer connected to voice
- **THEN** the result code is `voice_connection_failed`

### Requirement: Voice permission refusals are reported as such
The system SHALL report `voice_permission_denied` when Discord explicitly refuses a voice operation for lack of permission.

#### Scenario: Discord refuses the connection
- **WHEN** Discord answers the voice connection with a forbidden error
- **THEN** the result code is `voice_permission_denied`

### Requirement: Unrelated failures are not reported as voice failures
The system SHALL report `unknown_error` for a failure that is neither a timeout, a voice connection failure nor a voice permission refusal, even if its message mentions connections or permissions.

#### Scenario: Speech provider network error
- **WHEN** audio generation fails with an error whose message mentions a connection
- **THEN** the result code is `unknown_error`

#### Scenario: Local file permission error
- **WHEN** a local file operation fails with a permission error
- **THEN** the result code is `unknown_error`

### Requirement: Timeouts keep their own codes
The system SHALL report `generation_timeout` when audio generation exceeds its limit and `playback_timeout` when playback exceeds its limit.

#### Scenario: Generation exceeds its limit
- **WHEN** audio generation does not finish within the configured timeout
- **THEN** the result code is `generation_timeout`

#### Scenario: Playback exceeds its limit
- **WHEN** playback does not finish within the configured timeout
- **THEN** the result code is `playback_timeout`

### Requirement: Every failed item is recorded consistently
For every queued item that fails during processing, the system SHALL mark the item as failed with an error detail, record one processing result carrying the same code returned to the caller, and remove any generated audio file.

#### Scenario: Failure before audio is generated
- **WHEN** the request is rejected because no valid voice channel is found
- **THEN** the item is marked failed and one processing result is recorded with that code

#### Scenario: Failure after audio is generated
- **WHEN** the requester leaves the channel after the audio was generated
- **THEN** the item is marked failed, one processing result is recorded and the audio file is removed
