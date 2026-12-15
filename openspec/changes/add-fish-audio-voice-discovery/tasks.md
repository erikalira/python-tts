## 1. Free model

- [x] 1.1 Default `DEFAULT_FISH_AUDIO_MODEL` to `s3-pro-free`; update `.env*.example`, `deploy/winsw`, `deploy/k8s/base/bot-config.yaml`, `docs/deploy/ENVIRONMENTS.md`, `docs/reference/FISH_AUDIO_TTS.md`
- [x] 1.2 Update the in-flight `add-fish-audio-engine` spec default to match
- [ ] 1.3 Operator: set `FISH_AUDIO_MODEL=s3-pro-free` in the production `.env.runtime` if it pins `s2.1-pro-free` (still routed, so not urgent)

## 2. Voice directory

- [x] 2.1 Add the `CommunityVoiceDirectory` port and `NoCommunityVoiceDirectory` in `src/application/community_voices.py`
- [x] 2.2 Add `FishAudioVoiceDirectory` (`GET /model`, 2 s timeout, 10 min LRU cache, failures uncached, key never logged, redirects not followed)
- [x] 2.3 Wire it in `bot_runtime/container.py` only when `FISH_AUDIO` is set

## 3. Presentation

- [x] 3.1 Merge community voices into `_autocomplete_voice` (≥10 of 25 slots, locale language when browsing, skip a pasted id)
- [x] 3.2 Name the picked voice and author in config embeds; add the discovery hint under every engine
- [x] 3.3 Update `cmd.*.voice` descriptions and add `voice_resolution.fish.*` texts in pt-BR and en-US

## 4. Validation

- [x] 4.1 Adapter tests, autocomplete and embed tests, container wiring tests
- [x] 4.2 Full suite, ruff, pyright, architecture boundaries
- [ ] 4.3 Live check against `api.fish.audio` (unreachable from the authoring session): browse, search, and pick a suggestion in a test guild
