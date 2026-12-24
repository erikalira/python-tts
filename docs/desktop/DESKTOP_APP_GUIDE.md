# Desktop App Guide

This guide summarizes the operational view of the Windows Desktop App.

## Entry Points

- local execution: `app.py`
- internal runtime: `src/desktop/`
- composition root: `src/desktop/app/bootstrap.py`

## Configuration

Use the persisted Desktop App configuration in `src/desktop/config/desktop_config.py`
and the app's own graphical interface to adjust Discord, TTS, hotkeys, and UI preferences.

The Desktop App's main flow is to send captured text to the Discord bot.
The local Windows voice path with `pyttsx3` remains available only as an optional
accessibility/fallback feature and is disabled by default.

### Discord ID

The Desktop App can use the user ID to discover which voice channel you are in.

To copy that ID in Discord:

1. Open `User Settings`
2. Under `Advanced`, enable `Developer Mode`
3. Right-click your name in any chat
4. Choose `Copy User ID`
5. Paste the value into the app configuration interface

### Bot token

A bot that configures `BOT_SPEAK_TOKEN` rejects speech, channel detection and
voice search without the token. Enter it in the Discord tab of the settings (or
at the console prompt). The field is masked, is never prefilled, and the dialog
says which token is in use.

- The token is stored in Windows Credential Manager, never in `config.json`.
- With nothing stored, the app uses the `BOT_SPEAK_TOKEN` environment variable,
  and never modifies it.
- "Remove stored token" deletes it on save; the app then falls back to the
  variable.
- The token is printable ASCII without spaces.

Things to know:

- The token is sent to whatever Bot URL is in the form, including when you
  search voices before saving. Check the URL first.
- Use HTTPS for a remote bot: over plain `http://` the token travels
  unencrypted. The app does not follow redirects on requests that carry it, so
  set the final address in Bot URL.
- The bot has one operator token. Anyone you give it to can speak as any member
  and spend the operator's Fish Audio quota.

### Voice

- **Use the voice configured in Discord** (off by default): speech requests carry
  no voice settings, so the bot uses what `/config` or `/server-config` set for
  you. The optional local `pyttsx3` voice keeps using the app's own settings.
- **Fish Audio**: pick the `fish-audio` engine, then search by name (an empty
  search lists the most used voices in the app's language) and choose a result,
  or paste the voice's 32-character `reference_id` into Voice ID. The console
  dialog only accepts a pasted id. Search and synthesis happen in the bot, so the
  bot needs a Fish Audio key and, for search, a version with `GET /voices`; an
  older bot still accepts a pasted id. After a restart the app shows the id, not
  the voice name. See
  [../reference/FISH_AUDIO_TTS.md](../reference/FISH_AUDIO_TTS.md).

### Hotkeys

Prefer key combinations that:

- do not conflict with Windows global shortcuts
- do not conflict with common editor, browser, Discord, or OBS shortcuts
- are easy to remember
- are comfortable for opening and closing capture

If your configuration uses an opening key and a closing key, choose a pair that
is easy to recognize while typing.

The default usage flow is:

1. join a Discord voice channel
2. open the Desktop App
3. press the opening hotkey
4. type the text
5. press the closing hotkey
6. let the text go to the bot

When the app depends on the bot for speech, it uses this priority order to discover the channel:

1. already connected channel, if you used `/join` before
2. user ID lookup to locate the current voice channel
3. error if no strategy works

## Environment

When run from source, the local project environment is based on `.env`. The
executable does not contain it: set the bot URL, user ID and token in the app.

- a source run uses `.env` as a source for environment variables and defaults
- persisted configuration values can coexist with variables defined in `.env`
- keep `.env` configured to reproduce local behavior and test scenarios

## Main Panel

When the executable opens, the user sees a main panel that:

- stays open as the app's main window
- allows Discord, TTS, hotkey, and UI preference configuration
- makes it explicit when the optional local Windows voice path is enabled
- offers an on-demand `Test connection` action without continuous polling
- offers a manual `Send voice test` action with a short message
- shows useful activity and logs without depending on the terminal

## UX Guidelines

The Desktop App should preserve a predictable end-user experience:

- the interface should remain responsive during common interactions
- GUI handlers should not block the main thread with long-running work
- editable fields should reliably accept focus, selection, typing, and paste
- read-only or disabled states should be visually clear
- the main window should guide the initial flow without depending on the terminal
- minimize, restore, and exit should follow a consistent flow
- the GUI should collect data and delegate actions without absorbing business rules

## Build

```powershell
python app.py
./scripts/build/build_clean_architecture.ps1
```

## Related

- [../architecture/ARCHITECTURE.md](../architecture/ARCHITECTURE.md)
- [../architecture/BOT_DESKTOP_HTTP_CONTRACT.md](../architecture/BOT_DESKTOP_HTTP_CONTRACT.md)
