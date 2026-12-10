"""Queue draining and playback orchestration for shared TTS flows."""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import AbstractContextManager
from dataclasses import dataclass

from src.application.dto import (
    SPEAK_RESULT_CROSS_GUILD_CHANNEL,
    SPEAK_RESULT_GENERATION_TIMEOUT,
    SPEAK_RESULT_MISSING_GUILD_ID,
    SPEAK_RESULT_OK,
    SPEAK_RESULT_PLAYBACK_TIMEOUT,
    SPEAK_RESULT_UNKNOWN_ERROR,
    SPEAK_RESULT_USER_LEFT_CHANNEL,
    SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
    SPEAK_RESULT_VOICE_CONNECTION_FAILED,
    SPEAK_RESULT_VOICE_PERMISSION_DENIED,
    SpeakTextResult,
)
from src.application.runtime_telemetry import NullRuntimeSpanContext, RuntimeSpan, RuntimeTelemetry
from src.application.telemetry import BotRuntimeTelemetry, NoOpBotRuntimeTelemetry
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioFile, AudioQueueItem, TTSConfig, TTSRequest
from src.core.errors import VoiceConnectionError, VoicePermissionError
from src.core.interfaces import IAudioFileCleanup, IAudioQueue, IConfigRepository, ITTSEngine, IVoiceChannel
from src.core.timeouts import (
    DEFAULT_BOT_TTS_GENERATION_TIMEOUT_SECONDS,
    DEFAULT_BOT_TTS_PLAYBACK_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)

_TIMEOUT_RESULT_CODES = frozenset({SPEAK_RESULT_GENERATION_TIMEOUT, SPEAK_RESULT_PLAYBACK_TIMEOUT})


@dataclass(eq=False)
class _StageFailed(Exception):
    """An expected failure of one processing stage, already classified."""

    code: str
    error: str
    # OpenTelemetry label when it differs from the requested engine.
    otel_engine: str | None = None


class TTSQueueOrchestrator:
    """Coordinate queue draining and playback per guild."""

    def __init__(
        self,
        *,
        tts_engine: ITTSEngine,
        config_repository: IConfigRepository,
        audio_queue: IAudioQueue,
        voice_channel_resolution: VoiceChannelResolutionService,
        audio_cleanup: IAudioFileCleanup,
        generation_timeout_seconds: float = DEFAULT_BOT_TTS_GENERATION_TIMEOUT_SECONDS,
        playback_timeout_seconds: float = DEFAULT_BOT_TTS_PLAYBACK_TIMEOUT_SECONDS,
        telemetry: BotRuntimeTelemetry | None = None,
        otel_runtime: RuntimeTelemetry | None = None,
    ):
        self._tts_engine = tts_engine
        self._config_repository = config_repository
        self._audio_queue = audio_queue
        self._voice_channel_resolution = voice_channel_resolution
        self._audio_cleanup = audio_cleanup
        self._generation_timeout_seconds = generation_timeout_seconds
        self._playback_timeout_seconds = playback_timeout_seconds
        self._processing_guilds: set[int | None] = set()
        self._telemetry = telemetry or NoOpBotRuntimeTelemetry()
        self._otel_runtime = otel_runtime

    def is_processing(self, guild_id: int | None) -> bool:
        return guild_id in self._processing_guilds

    async def start_processing_for_item(self, guild_id: int | None) -> SpeakTextResult:
        self._processing_guilds.add(guild_id)
        try:
            item = await self._audio_queue.dequeue(guild_id)
            if item is None:
                self._clear_guild_processing(guild_id)
                return SpeakTextResult(
                    success=False,
                    code=SPEAK_RESULT_UNKNOWN_ERROR,
                    queued=False,
                    error_detail="Queue item disappeared before processing",
                )

            result = await self._process_item(item)
            self._clear_guild_processing(guild_id)
            return result
        except Exception:
            self._clear_guild_processing(guild_id)
            raise

    def _clear_guild_processing(self, guild_id: int | None) -> None:
        self._processing_guilds.discard(guild_id)

    async def _process_item(self, item: AudioQueueItem) -> SpeakTextResult:
        item.mark_processing()
        await self._audio_queue.update_item(item)
        request = item.request
        audio = None
        processing_started_at = time.perf_counter()

        with self._start_span(
            "tts_queue.process_item",
            guild_id=str(request.guild_id) if request.guild_id is not None else "unknown",
            engine=self._resolve_engine_name(item),
        ) as processing_span:
            try:
                try:
                    if not request.guild_id:
                        raise _StageFailed(
                            SPEAK_RESULT_MISSING_GUILD_ID,
                            "Guild ID was not provided - server isolation failed",
                        )

                    started_at = time.perf_counter()
                    voice_channel = await self._resolve_voice_channel(request)
                    resolution_ms = (time.perf_counter() - started_at) * 1000

                    started_at = time.perf_counter()
                    config = await self._load_effective_config(request)
                    config_load_ms = (time.perf_counter() - started_at) * 1000

                    started_at = time.perf_counter()
                    audio = await self._generate_audio(item, config)
                    generation_ms = (time.perf_counter() - started_at) * 1000

                    connect_ms = await self._ensure_connected(voice_channel)
                    member_validation_status, member_validation_ms = await self._validate_member_still_present(
                        request, voice_channel
                    )

                    started_at = time.perf_counter()
                    await self._play_audio(item, voice_channel, audio, config)
                    item.mark_completed()
                    await self._audio_queue.update_item(item)
                    playback_ms = (time.perf_counter() - started_at) * 1000

                    total_processing_ms = (time.perf_counter() - processing_started_at) * 1000
                    logger.info(
                        "[QUEUE_ORCHESTRATOR] Item %s processed | guild_id=%s | engine=%s | resolution_ms=%.2f | config_load_ms=%.2f | generation_ms=%.2f | connect_ms=%.2f | member_validation=%s | member_validation_ms=%.2f | playback_ms=%.2f | total_processing_ms=%.2f",
                        item.item_id,
                        request.guild_id,
                        config.engine,
                        resolution_ms,
                        config_load_ms,
                        generation_ms,
                        connect_ms,
                        member_validation_status,
                        member_validation_ms,
                        playback_ms,
                        total_processing_ms,
                    )
                    return self._succeed(item, config=config, processing_span=processing_span)
                except _StageFailed as failure:
                    return await self._fail(
                        item,
                        code=failure.code,
                        error=failure.error,
                        processing_span=processing_span,
                        otel_engine=failure.otel_engine,
                    )
            except Exception as exc:
                return await self._fail(
                    item,
                    code=self._classify_error(exc),
                    error=str(exc),
                    processing_span=processing_span,
                    exception=exc,
                )
            finally:
                await self._cleanup_audio(audio)

    async def _resolve_voice_channel(self, request: TTSRequest) -> IVoiceChannel:
        resolution = await self._voice_channel_resolution.resolve_for_request(request)
        if not resolution:
            raise _StageFailed(SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND, "Bot could not find your voice channel")
        if resolution.channel.get_guild_id() != request.guild_id:
            raise _StageFailed(SPEAK_RESULT_CROSS_GUILD_CHANNEL, "Voice channel belongs to a different server")
        return resolution.channel

    async def _load_effective_config(self, request: TTSRequest) -> TTSConfig:
        config = await self._config_repository.load_config_async(request.guild_id, user_id=request.member_id)
        return self._apply_request_override(config, request.config_override)

    async def _generate_audio(self, item: AudioQueueItem, config: TTSConfig) -> AudioFile:
        try:
            with self._start_span(
                "tts_engine.generate_audio", guild_id=str(item.request.guild_id), engine=config.engine
            ) as span:
                audio = await asyncio.wait_for(
                    self._tts_engine.generate_audio(item.request.text, config),
                    timeout=self._generation_timeout_seconds,
                )
                span.set_attribute("result_code", "ok")
                return audio
        except TimeoutError:
            logger.warning(
                "[QUEUE_ORCHESTRATOR] Audio generation timed out for item %s after %ss",
                item.item_id,
                self._generation_timeout_seconds,
            )
            raise _StageFailed(
                SPEAK_RESULT_GENERATION_TIMEOUT,
                "Tempo limite excedido durante geracao do audio",
                otel_engine=config.engine,
            ) from None

    async def _ensure_connected(self, voice_channel: IVoiceChannel) -> float:
        """Connect when needed and return the time spent connecting, in milliseconds."""
        if voice_channel.is_connected():
            return 0.0
        started_at = time.perf_counter()
        await voice_channel.connect()
        return (time.perf_counter() - started_at) * 1000

    async def _validate_member_still_present(
        self, request: TTSRequest, voice_channel: IVoiceChannel
    ) -> tuple[str, float]:
        """Return the validation status and its duration in milliseconds."""
        if request.member_id is None:
            return "not_needed", 0.0
        started_at = time.perf_counter()
        if not await self._voice_channel_resolution.is_member_in_channel(request.member_id, voice_channel):
            raise _StageFailed(SPEAK_RESULT_USER_LEFT_CHANNEL, "You left the voice channel")
        return "executed", (time.perf_counter() - started_at) * 1000

    async def _play_audio(
        self, item: AudioQueueItem, voice_channel: IVoiceChannel, audio: AudioFile, config: TTSConfig
    ) -> None:
        try:
            with self._start_span(
                "tts_engine.play_audio", guild_id=str(item.request.guild_id), engine=config.engine
            ) as span:
                await asyncio.wait_for(voice_channel.play_audio(audio), timeout=self._playback_timeout_seconds)
                span.set_attribute("result_code", "ok")
        except TimeoutError:
            logger.warning(
                "[QUEUE_ORCHESTRATOR] Audio playback timed out for item %s after %ss",
                item.item_id,
                self._playback_timeout_seconds,
            )
            raise _StageFailed(
                SPEAK_RESULT_PLAYBACK_TIMEOUT,
                "Tempo limite excedido durante reproducao",
                otel_engine=config.engine,
            ) from None

    def _succeed(self, item: AudioQueueItem, *, config: TTSConfig, processing_span: RuntimeSpan) -> SpeakTextResult:
        processing_span.set_attribute("result_code", SPEAK_RESULT_OK)
        processing_span.set_attribute("timeout_flag", False)
        self._telemetry.record_processing_result(
            item=item,
            success=True,
            code=SPEAK_RESULT_OK,
            engine=self._resolve_engine_name(item),
        )
        if self._otel_runtime is not None:
            self._otel_runtime.record_queue_item_processed(
                guild_id=item.request.guild_id,
                engine=config.engine,
                result_code=SPEAK_RESULT_OK,
                success=True,
                timeout_flag=False,
            )
            if item.completed_at is not None:
                self._otel_runtime.record_enqueue_to_playback_latency(
                    guild_id=item.request.guild_id,
                    engine=config.engine,
                    latency_seconds=item.completed_at - item.created_at,
                )
        return SpeakTextResult(success=True, code=SPEAK_RESULT_OK, queued=False, item_id=item.item_id)

    async def _fail(
        self,
        item: AudioQueueItem,
        *,
        code: str,
        error: str,
        processing_span: RuntimeSpan,
        otel_engine: str | None = None,
        exception: Exception | None = None,
    ) -> SpeakTextResult:
        item.mark_failed(error)
        await self._audio_queue.update_item(item)

        engine = self._resolve_engine_name(item)
        timeout_flag = code in _TIMEOUT_RESULT_CODES
        processing_span.set_attribute("result_code", code)
        processing_span.set_attribute("timeout_flag", timeout_flag)
        self._telemetry.record_processing_result(item=item, success=False, code=code, engine=engine)
        if self._otel_runtime is not None:
            if exception is not None:
                self._otel_runtime.mark_span_error(processing_span, exception)
            self._otel_runtime.record_queue_item_processed(
                guild_id=item.request.guild_id,
                engine=otel_engine or engine,
                result_code=code,
                success=False,
                timeout_flag=timeout_flag,
            )
        return SpeakTextResult(success=False, code=code, queued=True, item_id=item.item_id, error_detail=error)

    async def _cleanup_audio(self, audio: AudioFile | None) -> None:
        if not audio:
            return
        try:
            await self._audio_cleanup.cleanup(audio)
        except Exception as cleanup_error:
            logger.warning(
                "[QUEUE_ORCHESTRATOR] Error cleaning up audio file %s: %s",
                audio.path,
                cleanup_error,
            )

    def _start_span(self, name: str, **attributes: str) -> AbstractContextManager[RuntimeSpan]:
        if self._otel_runtime is None:
            return NullRuntimeSpanContext()
        return self._otel_runtime.start_internal_span(name, attributes=attributes)

    def _classify_error(self, exc: Exception) -> str:
        if isinstance(exc, VoiceConnectionError):
            return SPEAK_RESULT_VOICE_CONNECTION_FAILED
        if isinstance(exc, VoicePermissionError):
            return SPEAK_RESULT_VOICE_PERMISSION_DENIED
        return SPEAK_RESULT_UNKNOWN_ERROR

    def _apply_request_override(self, base_config: TTSConfig, override: TTSConfig | None) -> TTSConfig:
        if override is None:
            return base_config

        return TTSConfig(
            engine=override.engine,
            language=override.language,
            voice_id=override.voice_id,
            rate=override.rate,
            output_device=base_config.output_device,
        )

    def _resolve_engine_name(self, item: AudioQueueItem) -> str:
        override = item.request.config_override
        if override is not None and override.engine:
            return override.engine
        return "configured_default"
