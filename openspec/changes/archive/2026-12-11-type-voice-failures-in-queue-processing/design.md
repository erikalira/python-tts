# Design

## Context

See proposal.md for motivation. Observed state:

- `DiscordVoiceChannel.connect()` wraps every failure in `RuntimeError("Failed to connect to voice channel: {e}")`; `play_audio()` raises `RuntimeError` for reconnection, callback and client errors.
- `TTSQueueOrchestrator._process_item` is the only place that classifies by message text. The join use case catches any exception, and `discord_commands.py` inspects `error_detail` for interpreter shutdown messages.
- `src/application/` cannot import `src/infrastructure/`.
- There are no tests for `DiscordVoiceChannel`. Orchestrator tests call `_process_item` directly and one replaces it.
- Two engine labels exist today. `BotRuntimeTelemetry` always receives the request override or `configured_default`. The OpenTelemetry counter receives the loaded `config.engine` on success and on both timeouts, and the request label on other failures.

## Goals / Non-Goals

**Goals:**

- Classification depends only on exception type.
- One place turns a failure into item state, telemetry and result.

**Non-Goals:**

- Turning result codes into an enum.
- Changing the join/leave flow or the interpreter shutdown text checks.
- Changing error detail wording, including the two Portuguese timeout messages.
- Unifying the engine labels or reorganising the two telemetry layers.
- Adding a permission preflight before connecting.

## Decisions

### Error types live in `src/core/`

New `src/core/exceptions.py`: `VoiceChannelError(RuntimeError)`, with `VoiceConnectionError` and `VoicePermissionError`. `IVoiceChannel.connect` and `play_audio` document them. This is the inward contract the boundary rule asks for. Deriving from `RuntimeError` keeps existing broad handlers working.

Alternative: return a status object from the adapter. Rejected: it changes the signature of `connect` and `play_audio` for every caller and test double.

### The adapter decides the type

- `connect()`: a `discord.Forbidden` cause becomes `VoicePermissionError`; any other failure becomes `VoiceConnectionError`. Messages stay the same.
- Reconnection inside `play_audio()`: let the typed error from `connect()` keep its type, with the current message.
- Missing voice client after connecting: `VoiceConnectionError`.
- A client or callback error during playback becomes `VoiceConnectionError` only if the voice client is no longer connected; otherwise it propagates as today.
- `TimeoutError` from playback and a missing FFmpeg are unchanged.

The orchestrator maps the two types to their codes and everything else to `unknown_error`. No text fallback remains, so a missed adapter path shows up as `unknown_error` instead of being guessed.

### Stages return a failure value, one function records it

A private frozen dataclass carries code, error detail, OpenTelemetry engine label, timeout flag and the optional original exception. Stages (validate and resolve the channel, generate audio, verify membership and play) return either their product or that value. `_process_item` keeps the span, the `try`/`finally` cleanup and calls one `_record_failure`, also for unexpected exceptions.

Calling it from inside the `try` preserves today's behaviour when recording itself fails. Raising a private exception handled by a sibling `except` would not.

`_process_item` keeps its name and signature. Everything stays in the same module: a new class or module has no second consumer.

## Risks / Trade-offs

- [An unmapped discord.py error now reports `unknown_error`] → adapter tests per path, and `error_detail` still carries the original message.
- [A missing Connect permission may surface as a timeout, not as `Forbidden`] → it reports `voice_connection_failed`, which is better than today's `unknown_error` but is not a permission diagnosis.
- [The split silently changes telemetry] → write characterization tests for every exit path before refactoring.
- [Dashboards grouped by `result_code` shift] → note it in the release notes.

## Migration Plan

No data or configuration migration. Ships with a normal release; rollback is `./scripts/deploy/deploy-gcp.sh --rollback`.
