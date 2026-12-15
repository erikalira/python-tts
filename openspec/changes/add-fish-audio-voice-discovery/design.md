## Context

`DiscordCommands._autocomplete_voice` filtered the static `TTSCatalog`. Fish
voices are remote, community-authored and unbounded, so they cannot join that
catalog. The official `fish-audio-sdk` 1.17 (`voices.list`) documents the list
endpoint: `GET /model` with `page_size`, `page_number`, `title` (matches title,
description, tags), `language`, `tag`, `self`, `author_id` and `sort_by`
(`score` for a public title search, `task_count` = most used, `created_at`).
Items carry `_id`, `type` (`tts`/`svc`), `state`, `title`, `languages`,
`task_count` and `author.nickname`.

## Decisions

**A new application port, `CommunityVoiceDirectory`** (`src/application/community_voices.py`),
separate from `TTSCatalog`. The catalog is synchronous, curated and complete; the
directory is async, partial and may fail. Merging them would force failure
handling into every catalog caller. Presentation depends on the port only; the
`FishAudioVoiceDirectory` adapter lives in `src/infrastructure/tts/` and is bound
in `bot_runtime/container.py`, keeping the architecture boundary.

**Autocomplete budget.** Discord drops an autocomplete answer after 3 s. Each
request has a 2 s total timeout; successful answers are cached in memory for
10 minutes (LRU, 256 queries); failures are not cached so the next keystroke
retries; every failure returns an empty list and logs only the status or
exception type, never the body or the key.

**Ordering.** Curated matches first, community voices after, with at least 10 of
the 25 slots reserved for community voices so a broad query cannot hide them.

**Language.** Browsing (empty input) is filtered by the interaction locale's
language; a typed search is not, so any voice can be found by name.

**Filtering.** Only `type == "tts"` and `state == "trained"` items with a
well-formed reference_id are suggested; `svc` models would fail at synthesis.

**Naming in embeds without I/O.** The adapter remembers voices it returned
(bounded, 2048), so the confirmation right after a pick can show title and
author synchronously. After a restart the embed falls back to the id, as before.
Titles and nicknames are third-party text: escaped with `escape_user_text` and
length-bounded; the field value is capped at Discord's 1024 characters.

**Wiring only with a key.** The list endpoint is authenticated, and without the
engine a suggested voice could not be spoken.

## Risks

- The public library contains clones of real people; suggestions make them one
  click away. Accepted for this deployment (private server, see the
  `add-fish-audio-engine` retention/impersonation decision); documented.
- `sort_by`/`language` semantics come from the SDK, not a live probe: this
  session's network cannot reach `api.fish.audio`. Unit tests cover the request
  shape; a live check is listed in tasks.
