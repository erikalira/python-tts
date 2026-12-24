# Proposal

## Why

The Windows Desktop App cannot use the Fish Audio voices the Discord bot offers:
its engine list stops at `gtts`, `pyttsx3` and `edge-tts`. It also cannot be
given the bot token outside an environment variable, which 1.6.0 now requires
for channel detection, and it always overrides the voice the user configured in
Discord. All three are fixed in 1.6.0, which is not tagged yet.

## What Changes

- New authenticated bot endpoint `GET /voices` that searches the Fish Audio
  public voice library. The Fish Audio key stays in the bot.
- The Desktop App offers `fish-audio`: search a voice by name, or paste its
  32-character `reference_id`.
- The Desktop App settings get a field for the bot token, stored in Windows
  Credential Manager. `BOT_SPEAK_TOKEN` in the environment keeps working.
- New Desktop App option to use the voice configured in Discord. When on, the
  app sends no voice override. Off by default.
- New Windows-only dependency: `keyring`.

This reverses the "Fish Audio in the Desktop App" non-goal of
`add-fish-audio-engine`. Its reason, not shipping a provider credential in the
executable, still holds: synthesis and search both happen in the bot.

## Capabilities

### New Capabilities

- `community-voice-search-api`: authenticated HTTP search of community voices for
  clients of the bot.
- `desktop-voice-selection`: which voice the Desktop App asks the bot to use,
  including Fish Audio voices and the Discord-configured voice.
- `desktop-bot-token`: how the Desktop App receives, stores and removes the bot
  token.

### Modified Capabilities

None.

## Impact

- Public HTTP contract: one new route. `/speak` and `/voice-context` unchanged.
- Bot: HTTP controller, presenter, server route and container wiring.
- Desktop App: configuration model and repository, HTTP client, settings dialogs.
- Build: `keyring` dependency, `uv.lock`, PyInstaller arguments.
- Docs: HTTP contract, desktop guide, Fish Audio reference, CHANGELOG 1.6.0.
- Release: the bot must be deployed for search to work; a new Desktop App against
  an older bot can still paste a `reference_id`.
