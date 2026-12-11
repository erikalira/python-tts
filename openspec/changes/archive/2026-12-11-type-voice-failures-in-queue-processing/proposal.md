# Proposal

## Why

Queued speech failures are classified by searching the exception message for `"connection"`, `"dave"`, `"4017"`, `"not connected"` or `"permission"`. This misreports real cases today: "Failed to reconnect to voice channel" and a connection timeout are reported as `unknown_error`, while an unrelated failure whose message mentions "connection" (a TTS provider or Redis error) is reported as `voice_connection_failed`. The same method that does this is about 300 lines long and records failures in four different shapes.

## What Changes

- The voice channel adapter raises typed errors for connection failures and permission refusals; the queue orchestrator classifies by type instead of by message text.
- Result codes change for the cases the text search got wrong (see the spec). No code is added, renamed or removed.
- The queue item processing method is split into stages, with a single path that marks an item failed, records telemetry and builds the result.
- Telemetry names, attributes and values stay as they are, apart from the result code in the reclassified cases.

## Capabilities

### New Capabilities

- `voice-playback-failure-reporting`: which result code a queued speech request reports when it fails, and what is recorded for it.

### Modified Capabilities

None. The project has no main specs yet.

## Impact

- `src/core/`: new voice error types, declared by the voice channel contract.
- `src/infrastructure/discord/voice_channel.py`: raises the typed errors.
- `src/application/tts_queue_orchestrator.py`: type-based classification and the split.
- Discord replies, HTTP error messages and metrics grouped by `result_code` shift for the reclassified cases.
- The `/join` flow and the desktop app are not changed; the desktop receives the same set of codes over HTTP.
- No new dependency, configuration or persisted data change.
