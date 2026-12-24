# Design

## Context

See proposal.md - Why. Relevant current state:

- The app posts `config_override` (engine, language, voice_id, rate) on every
  `/speak`. The bot already accepts and validates `fish-audio` there.
- Without an override the queue orchestrator loads the configuration for
  `(guild, member)`, so "use the Discord voice" needs no bot change.
- `FishAudioVoiceDirectory` already searches, caches and swallows failures behind
  the `CommunityVoiceDirectory` port, and is wired in the bot container.
- The token is read only from `BOT_SPEAK_TOKEN`; `config.json` never holds it.

## Goals / Non-Goals

**Goals:** the three behaviours in `specs/`, with the two runtimes independent.

**Non-Goals:**

- A Fish Audio key, or local Fish synthesis, in the Desktop App.
- Voice search in the console fallback dialog (it takes a pasted id).
- Changes to `/speak`, `/voice-context` or stored bot configuration.
- Showing which voice Discord has configured. That needs another endpoint.

## Decisions

### `GET /voices` on the bot, backed by the existing directory

The controller depends on the `CommunityVoiceDirectory` port directly (no
pass-through use case) and reuses `http_access`: authenticate, limit, check
`is_available`, validate, search. The rate limit scope is per token. The
container passes `community_voices or NoCommunityVoiceDirectory()`, the same
instance Discord autocomplete uses, so the cache is shared. `voices_handler` is a
required `HTTPServer` argument (wired in `src/bot.py`), so a wiring mistake cannot
look like an old bot. `CommunityVoice` is mapped to a wire DTO field by field.

Without a configured token (loopback only) the route is open, like the others:
any local web page can then send a simple GET and spend quota, bounded only by the
rate limit, though CORS stops it reading the answer. With a token, browsers cannot
call it (no preflight).

The response is JSON typed by DTOs in `src/application/dto`, with `code` values
`ok`, `unauthorized`, `rate_limited`, `invalid_query` and
`voice_search_unavailable`.

*Alternative:* the app calls `api.fish.audio` itself. Rejected: it needs the key
on every user's machine.

*Alternative:* an empty list when unconfigured. Rejected: the user could not tell
a missing key from no match. A provider failure does stay an empty list, because
the port does not report it.

### Token in the credential store through `keyring`

A port declared in `src/desktop/config`, with the only `keyring` import in an
adapter in `src/desktop/adapters`. The repository gets the port by injection, with
the real adapter as default wherever it is constructed (`bootstrap.py`,
`desktop_app.py`). `keyring` is declared with `sys_platform == "win32"`, so the
bot image does not install it. The adapter uses `WinVaultKeyring` explicitly, so
configuration or a plugin cannot redirect it to a plain-text backend. Where it is
missing or fails, the environment fallback still works.

- **Origin and intent.** The configuration keeps where the effective token came
  from (stored or environment), apart from its value. The store is touched only on
  an explicit edit: unchanged, set or clear. The dialog never prefills the token;
  it says which origin is in use, takes a new value, and has a "remove stored
  token" box. Otherwise any save would copy the environment value into the store.
- **Resolved once** for every load exit, including a missing or corrupt
  `config.json`.
- **Outcome.** `save` reports the file and the token results separately, and the
  settings, main window and initial setup paths show a token failure.
- **Environment updater** stops reading or writing `BOT_SPEAK_TOKEN`; after a
  clear, the in-memory configuration re-resolves to it.
- **Hygiene.** Trim and validate the token from every source (printable ASCII, no
  whitespace), `repr=False` on the field, log only exception types on request
  paths, `allow_redirects=False` on every request that carries it.

*Alternative:* `config.json`. Rejected by the maintainer (plain text).
*Alternative:* DPAPI through `ctypes`. No dependency, but our own secret-handling
code to maintain.

### A boolean in the app configuration for the Discord voice

`use_discord_voice`, on the desktop `DiscordConfig` (not the shared core
`TTSConfig`), persisted in `config.json`, default `false`. When true,
`build_request` leaves `config_override` empty. Modelling it as a pseudo-engine
was rejected: it would leak into engine validation and the local fallback. The
local `pyttsx3` fallback keeps using the app's own settings.

### Search in the settings dialog

The dialog searches with the URL and token currently in the form, so it works
before saving. The request runs off the Tk thread and the result returns through
`root.after`. An empty query browses the most used voices in the primary subtag of
the app's language field. Titles and authors are third-party text: shown as plain
text and truncated. Only the `reference_id` is stored.

### The build stops packaging `.env`

`build_clean_architecture.ps1` added `.env` with `--add-data`, so a locally built
executable carried its secrets and overrode the user's environment. The block is
removed (maintainer's decision). `load_dotenv` stays for source runs.

## Risks / Trade-offs

- [The token is sent to whatever bot URL is in the form, including for a search
  before saving] → the dialog and guide say so.
- [`BOT_SPEAK_TOKEN` is one operator token: anyone given it can speak as any
  member and spend Fish quota] → state it in the guide; per-user tokens are out of
  scope.
- [A local build that relied on the packaged `.env` loses those defaults] →
  everything it needs has a field in the app.

- [Token holders can spend the operator's Fish Audio quota through search] →
  auth, rate limit, input bounds and the existing 10-minute cache.
- [User-authored voices include clones of public figures] → same library the
  Discord autocomplete already exposes; no new class of content.
- [`keyring` fails to load its Windows backend inside a PyInstaller build] →
  explicit hidden imports, and a manual check on the built `.exe` before tagging.
  It cannot be verified from Linux or CI unit tests.
- [A plain `http://` bot URL sends the token unencrypted] → existing behaviour;
  document HTTPS for remote bots.
- [A saved hex id shows no voice name after restart] → accepted for this release.

## Migration Plan

Deploy the bot, then ship the Desktop App. On the VM, also copy
`deploy/vm/Caddyfile` to the host by hand and recreate Caddy (a release does not
ship it); until then `GET /voices` answers `404` over HTTPS. No data migration: a missing
`use_discord_voice` reads as `false`. Rollback is the previous tag; an older app
ignores the new config key and the stored credential.
