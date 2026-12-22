# TODO

Findings from the whole-repository review of 2026-12-22 (head `e1425d3`), in
priority order. The `/voice-context` exposure found in the same review is
handled by the OpenSpec change `protect-voice-context-endpoint`.

Line numbers refer to `e1425d3` and may move.

## 1. Shared pyttsx3 engine runs on several threads at once (major)

- Where: `src/infrastructure/tts/engines.py:128-153` (`Pyttsx3Engine`),
  `src/infrastructure/tts/engines.py:416-422` (`RoutedTTSEngine` keeps one
  instance per engine name for the whole process).
- What happens: the queue worker drains each guild in its own task. Two guilds
  set to `pyttsx3` call `configure_pyttsx3_engine` and `runAndWait()` on the same
  engine from two executor threads. pyttsx3 does not support that, so expect
  `run loop already started` errors, or one guild's voice and rate in another
  guild's audio. A generation timeout makes it worse: `asyncio.shield` leaves
  the thread running, and the next item starts a second run alongside it.
- Fix idea: one lock around configure and save, or a single-thread executor for
  this engine. Add a test with two concurrent generations.
- Confidence: high on the shared instance and the concurrent calls; the exact
  pyttsx3 failure mode depends on the driver (espeak-ng in the image).

## 2. Playback callback sets an asyncio Event from another thread (major)

- Where: `src/infrastructure/discord/voice_channel.py:175-195`.
- What happens: discord.py calls the `after=` callback from its audio thread,
  and the callback calls `playback_done.set()` directly. `asyncio.Event` is not
  thread-safe, so the loop may not wake up when playback ends. The item is
  seen as done only when other activity wakes the loop, or at the playback
  timeout. Users notice random gaps between messages.
- Fix idea: capture the running loop before `voice_client.play(...)` and call
  `loop.call_soon_threadsafe(playback_done.set)` in the callback.
- Confidence: high on the cross-thread call; the size of the delay in
  production is not measured.

## 3. Queue worker stops for good after one polling error (major, later)

- Where: `src/bot_runtime/queue_worker.py:91-112`.
- What happens: if `list_guild_ids()` raises once (a short Redis drop, for
  example), `_run` logs it and returns. Nothing restarts it. `/ready` turns 503
  and Docker marks the container unhealthy, but `restart: unless-stopped`
  (`docker-compose.vm.yml`) only restarts a container whose process exits. The
  bot stays online in Discord and never speaks again.
- When it matters: production runs `TTS_QUEUE_BACKEND=inmemory`, where this is
  unlikely. It becomes real when Redis is turned on.
- Fix idea: catch errors inside the loop, log them, back off and keep polling.
  Add a test where `list_guild_ids` fails once and then succeeds.
- Confidence: high.

## 4. Raw exception text stored on failed queue items (minor)

- Where: `src/application/tts_queue_orchestrator.py:302-310`
  (`error_detail=str(exc)` for unknown errors).
- What happens: the text goes into the queue item and the logs. It does NOT
  reach the HTTP caller: `HTTPSpeakPresenter.build_message` maps unknown
  errors to `playback failed`. Still check the Discord-side messages, which
  show `error_detail` in at least one place
  (`src/presentation/discord_presenters.py:107-108`, leave failures), so a
  provider or path message is not shown to Discord users.
- Confidence: medium; the Discord paths were not traced in full.

## Not reviewed yet

- CI workflows and deploy scripts in depth (recently changed in #97 to #99).
- Integration tests with Redis and Postgres were not run.
- The graphify graph is stale (built at `852ef9bc`); run `graphify update .`.
