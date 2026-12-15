## Why

Choosing a Fish Audio voice today means leaving Discord, browsing fish.audio,
copying a 32-character id out of a URL and pasting it into `/config voice:`.
The reference doc even states that Fish voices "do not appear in the voice
autocomplete". Few members discover the engine at all.

Separately, Fish Audio replaced the free `s2.1-pro-free` model with
`s3-pro-free` on 2026-12-02. The old name is still routed to the new model, but
the provider asks callers to switch, and the bot still defaults to the old name.

## What Changes

- Default `FISH_AUDIO_MODEL` to `s3-pro-free` (code, env examples, k8s ConfigMap,
  docs). Existing deployments that pin `s2.1-pro-free` keep working.
- The `voice` autocomplete of `/config`, `/server-config` and `/speak` also
  suggests public voices from the fish.audio library, via
  `GET https://api.fish.audio/model` (the endpoint behind fish.audio *Discover*).
  Empty input browses the most used voices in the user's Discord language; typed
  input searches titles, descriptions and tags in every language.
- Suggestions are marked 🐟 and show languages and use count; their value is the
  raw reference_id the option already accepts. No new command or parameter.
- Config embeds name a recently suggested voice and its author, and, when the
  directory is available, tell the user how to search community voices.
- Option descriptions in both locales mention the community search.

Not breaking: no stored data, entity or HTTP contract changes. The desktop app is
untouched (Fish stays bot-only).

## Non-goals

- No curated or persisted catalog of Fish voices; suggestions are live and only
  cached in memory.
- No operator switch to disable suggestions. Suggestions grant nothing a pasted
  id did not already allow; the existing impersonation note in
  `docs/reference/FISH_AUDIO_TTS.md` still applies and now mentions discovery.
- No audio preview of voices.
