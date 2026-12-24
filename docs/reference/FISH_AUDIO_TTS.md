# Fish Audio TTS Engine

Reference for the `fish-audio` TTS engine: how to select a voice, how billing
actually behaves, and what each failure mode means.

Synthesis happens **in the bot**. The Desktop App can select the engine and
search voices, but both go through the bot, and its local synthesis path supports
`pyttsx3` exclusively, so no Fish Audio credential is ever distributed to an
end-user machine.

## Selecting a voice

Unlike the other engines, this one ships no curated voice catalog. The voice is
a Fish Audio **`reference_id`**: a 32-hexadecimal identifier of a voice model in
the fish.audio public library (or your own account).

### From Discord: search as you type

When `FISH_AUDIO` is set, the `voice` option of `/config`, `/server-config` and
`/speak` suggests community voices from the fish.audio library next to the
curated ones. They are marked with 🐟 and show the voice languages and how many
times the voice was used:

```
/config voice:narrador        →  🐟 Fish Audio · Narrador Épico (pt · ▶ 12.3k)
```

- **Empty field:** the most used voices in your Discord language.
- **Typed text:** a search over voice titles, descriptions and tags in every
  language, best match first (e.g. `anime`, `narrator`, `pt-br`, a character
  name).
- Picking a suggestion stores its `reference_id`; the confirmation shows the
  voice title and author.

Suggestions come from `GET https://api.fish.audio/model`, the endpoint behind
fish.audio's *Discover* page, with `title`, `language` and `sort_by`
(`score` for a search, `task_count` when browsing). Each request has a 2-second
budget, because Discord drops an autocomplete answer after 3 seconds, and the
answers are cached in memory for 10 minutes. If the provider is slow or
failing, only the curated suggestions appear; nothing errors.

### Pasting an id

You can still paste an id found on <https://fish.audio> (copy it from the voice
page URL), for example `0123456789abcdef0123456789abcdef`:

```
/config voice:0123456789abcdef0123456789abcdef          # for yourself in this guild
/server-config voice:0123456789abcdef0123456789abcdef   # for the whole guild
/speak text:olá voice:0123456789abcdef0123456789abcdef  # one utterance only, config unchanged
```

The `voice` option takes either a catalog key or a raw Fish `reference_id`. A
catalog key always wins; anything that is not one but has the shape of a
reference_id selects Fish Audio with that voice. Anything else is rejected with
the usual invalid-voice message.

Only the *shape* is validated. A well-formed id that does not exist remotely is
accepted here and fails later with a voice-not-found error. Your stored
`language` is left untouched, because the Fish voice model determines it.

### From the Desktop App

Choose the `fish-audio` engine, then search by name in the settings or paste a
`reference_id` into Voice ID (the console dialog takes a pasted id only). The
search calls the bot's `GET /voices`
([contract](../architecture/BOT_DESKTOP_HTTP_CONTRACT.md)), which uses the same
directory and 10-minute cache as the Discord autocomplete, so it spends the
operator's quota and needs the bot token when one is configured. An empty search
lists the most used voices in the app's language. See
[../desktop/DESKTOP_APP_GUIDE.md](../desktop/DESKTOP_APP_GUIDE.md).

### The voice may not be yours

Public voices on fish.audio are authored by other people. If the author deletes
a voice or makes it private, every scope configured with that id stops speaking.
For anything you depend on, clone the voice into your own Fish Audio account and
configure that id instead.

### Anyone in a guild can choose the voice

`/config voice:` has no permission gate, which is correct for picking a curated
voice for yourself, and means any member can also point your account at any
public voice on fish.audio. `/speak voice:` does the same for a single utterance
without storing anything.

The autocomplete makes that library easier to browse; it grants nothing a
pasted id did not already allow, but it does put the most used voices one
click away. That matters because the fish.audio library contains clones of real
people, including public figures, and impersonation is restricted by both Fish Audio's
and Discord's terms. The account at risk is the one holding `FISH_AUDIO`:
enforcement would take the credential, and the engine with it. On a private
server with known members this is usually acceptable. Before putting this bot
anywhere shared, decide deliberately whether members should hold that lever —
there is currently no switch that disables the un-curated path short of
unsetting `FISH_AUDIO` and losing the engine.

## Configuration

| Variable | Required | Notes |
|---|---|---|
| `FISH_AUDIO` | Only when the engine is used | API key from <https://fish.audio/app/api-keys/>. Store as a secret. In Kubernetes it is an optional key of the `bot-secrets` Secret. Also enables community voice suggestions in the `voice` autocomplete. |
| `FISH_AUDIO_MODEL` | No | Model sent as the `model` request header. Defaults to `s3-pro-free`. Not a secret; lives in the `bot-config` ConfigMap. |

### Models

Valid `model` header values (per the official `fish-audio-sdk` 1.17):
`s1`, `s2-pro`, `s2.1-pro`, `s2.1-pro-free`, `drama-3`, `s3-pro`, `s3-pro-free`.

- **`s3-pro-free`** (default) — the free tier of S3 Pro, for testing and
  development under fair-use limits. It replaced `s2.1-pro-free` on 2026-12-02;
  requests that still send `s2.1-pro-free` are routed to it and stay free. It
  does not accept `latency: "low"` (this engine does not send it) and carries no
  enterprise latency or data-processing guarantees.
- **`s3-pro`** — the paid model Fish Audio recommends for production, and what
  the API uses when the header is omitted.
- **`s1`** — deprecated; retired on 2026-12-31, after which it is served by
  `s3-pro`.

Startup fails when the bot boots with `TTS_ENGINE=fish-audio` and `FISH_AUDIO`
is empty, rather than letting the first `/speak` discover the gap. A guild can
still select the engine through `/config` on a bot that started with a different
default; synthesis then fails with a configuration error until the key is set.

`TTS_LANGUAGE` has no effect on this engine. The Fish voice model determines the
spoken language, so the field is not sent.

`TTS_RATE` maps onto the API's `prosody.speed`: `rate / 180`, clamped to the
accepted 0.5–2.0 range. The 180 default is neutral speed.

## How billing actually behaves

Measured against a live account on 2026-10-07. The vendor blog describes the
free model as "unlimited under Fair Use" and is correct, but the mechanism is
not obvious and is worth recording.

There are **two independent ledgers**, as the API's own 402 response states:
*"API credit is managed independently from platform credit."*

| Ledger | Endpoint | Consumed by |
|---|---|---|
| Platform credit | `GET /wallet/self/package` | The fish.audio web UI |
| API credit | `GET /wallet/self/api-credit` | The paid models (`s1`, `s2.1-pro`, `s3-pro`) |

The `s2.1-pro-free` model drew on **neither**. A synthesis request with that
model header was measured leaving the platform package balance unchanged, on an
account with zero API credit. Its replacement `s3-pro-free` is documented as
free under the same fair-use terms; it has not been re-measured here.

Two consequences:

- **Omitting the `model` header does not silently bill you.** The header
  defaults to the paid `s3-pro`, which answers `402` on an account without
  credit — no audio, no charge. The bot therefore always sends the header
  explicitly, and the value is configurable rather than hardcoded.
- **Free tiers get renamed and retired.** `s2.1-pro-free` was announced only
  through 2026-11-30 and was replaced by `s3-pro-free`. When a free tier stops
  being served, the failure is a loud `402` naming the configured model, not a
  surprise invoice. Switch `FISH_AUDIO_MODEL` to the current free tier, or to
  `s3-pro` with funded API credit, or move the affected scopes to another engine.

## Credential status

The key currently on the production host is one that was exposed in a terminal
on 2026-10-07. Rotation was declined at the time, deliberately, and the risk was
accepted on this basis: the account carries `credit: 0.000000`, so the realistic
worst case is consumption of the free quota and misuse of the account's identity
to generate content, not financial loss.

**That bound disappears the moment the account is funded.** Adding API credit —
which this document names as the fallback when a free tier ends — converts an
exposed key from a quota nuisance into a spending credential.

**Rotate the key before adding any API credit.** Treat that as a precondition of
funding, not a follow-up.

There is no local telemetry for misuse of this credential. The observable signal
is the Fish Audio account's own usage and billing history, at fish.audio; that is
where to look if misuse is suspected.

Timeline, for whoever investigates: exposed in a terminal 2026-10-07, rotation
declined the same day, placed on the production host when this engine shipped.

## Failure modes

| Status | Meaning | Action |
|---|---|---|
| `401` | Key invalid, revoked, or malformed | Check `FISH_AUDIO`. |
| `402` | Configured model requires API credit | The free model may have ended. Change `FISH_AUDIO_MODEL` or fund the account. The message names the model in use. |
| `400` *(reference not found)* | The voice no longer exists or is not visible to this account | Reconfigure `voice_id`. The message names the id. |
| `404` | Same as above, per the vendor docs | Reconfigure `voice_id`. |
| `422` | Request rejected as invalid | Read the reason the API reports in the message. |
| timeout | Network failure or a slow provider | Bounded by `TTS_GENERATION_TIMEOUT_SECONDS` (default 60s). |

The documented status for a missing voice is `404`, but an unknown
`reference_id` was measured answering `400 Reference not found`. Both are mapped
to the voice-not-found message; other `400`s keep the generic rejection text.

No failure message contains the API key.

## What this engine does not do

- **No streaming.** The vendor's headline ~90 ms time-to-first-audio is not
  realized: the engine port returns a file path, so the full response is written
  to disk before playback starts. You get the voice quality and the language
  coverage, not the latency.
- **No zero-shot cloning** (`references`), which needs msgpack encoding.
- **No multi-speaker synthesis**, which needs `reference_id` arrays.

## Privacy

Under the free tier's terms, Fish Audio may retain submitted text to improve its
models. In a multi-tenant bot that text is written by guild members, not by the
operator. Weigh this before enabling the engine on a server whose members have
not been told.
