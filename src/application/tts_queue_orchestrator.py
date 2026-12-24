"""Queue draining and playback orchestration for shared TTS flows."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass
from typing import NamedTuple

from src.application.dto import (
    SPEAK_RESULT_CROSS_GUILD_CHANNEL,
    SPEAK_RESULT_GENERATION_TIMEOUT,
    SPEAK_RESULT_MISSING_GUILD_ID,
    SPEAK_RESULT_OK,
    SPEAK_RESULT_PLAYBACK_TIMEOUT,
    SPEAK_RESULT_QUOTA_EXCEEDED,
    SPEAK_RESULT_UNKNOWN_ERROR,
    SPEAK_RESULT_USER_LEFT_CHANNEL,
    SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
    SPEAK_RESULT_VOICE_CONNECTION_FAILED,
    SPEAK_RESULT_VOICE_PERMISSION_DENIED,
    SpeakTextResult,
    SpeechQuotaDetail,
)
from src.application.runtime_telemetry import NullRuntimeSpanContext, RuntimeSpan, RuntimeTelemetry
from src.application.speech_quota import QuotaReceipt, SpeechQuotaService, resolve_effective_config
from src.application.telemetry import BotRuntimeTelemetry, NoOpBotRuntimeTelemetry
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioFile, AudioQueueItem, TTSConfig
from src.core.exceptions import VoiceConnectionError, VoicePermissionError
from src.core.interfaces import IAudioFileCleanup, IAudioQueue, IConfigRepository, ITTSEngine, IVoiceChannel
from src.core.timeouts import (
    DEFAULT_BOT_TTS_GENERATION_TIMEOUT_SECONDS,
    DEFAULT_BOT_TTS_PLAYBACK_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _Failure:
    """Why a queue item failed, as needed to record it."""

    code: str
    error_detail: str
    otel_engine: str
    timed_out: bool = False
    cause: Exception | None = None
    quota: SpeechQuotaDetail | None = None


class _Generation(NamedTuple):
    audio: AudioFile
    config: TTSConfig
    config_load_ms: float
    generation_ms: float


class _Playback(NamedTuple):
    connect_ms: float
    member_validation_status: str
    member_validation_ms: float
    playback_ms: float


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
        quota: SpeechQuotaService | None = None,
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
        self._quota = quota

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

        with (
            self._otel_runtime.start_internal_span(
                "tts_queue.process_item",
                attributes={
                    "guild_id": str(request.guild_id) if request.guild_id is not None else "unknown",
                    "engine": self._resolve_engine_name(item),
                },
            )
            if self._otel_runtime is not None
            else NullRuntimeSpanContext() as processing_span
        ):
            try:
                resolution_started_at = time.perf_counter()
                voice_channel = await self._resolve_voice_channel(item)
                resolution_ms = (time.perf_counter() - resolution_started_at) * 1000
                if isinstance(voice_channel, _Failure):
                    return await self._record_failure(item, voice_channel, processing_span)

                generation = await self._generate_audio(item)
                if isinstance(generation, _Failure):
                    return await self._record_failure(item, generation, processing_span)
                audio = generation.audio

                playback = await self._verify_member_and_play(item, voice_channel, generation)
                if isinstance(playback, _Failure):
                    return await self._record_failure(item, playback, processing_span)

                total_processing_ms = (time.perf_counter() - processing_started_at) * 1000
                logger.info(
                    "[QUEUE_ORCHESTRATOR] Item %s processed | guild_id=%s | engine=%s | resolution_ms=%.2f | config_load_ms=%.2f | generation_ms=%.2f | connect_ms=%.2f | member_validation=%s | member_validation_ms=%.2f | playback_ms=%.2f | total_processing_ms=%.2f",
                    item.item_id,
                    request.guild_id,
                    generation.config.engine,
                    resolution_ms,
                    generation.config_load_ms,
                    generation.generation_ms,
                    playback.connect_ms,
                    playback.member_validation_status,
                    playback.member_validation_ms,
                    playback.playback_ms,
                    total_processing_ms,
                )
                return self._record_success(item, generation.config.engine, processing_span)
            except Exception as exc:
                return await self._record_failure(item, self._classify_error(item, exc), processing_span)
            finally:
                if audio:
                    try:
                        await self._audio_cleanup.cleanup(audio)
                    except Exception as cleanup_error:
                        logger.warning(
                            "[QUEUE_ORCHESTRATOR] Error cleaning up audio file %s: %s",
                            audio.path,
                            cleanup_error,
                        )

    async def _resolve_voice_channel(self, item: AudioQueueItem) -> IVoiceChannel | _Failure:
        request = item.request
        engine = self._resolve_engine_name(item)
        if not request.guild_id:
            return _Failure(
                code=SPEAK_RESULT_MISSING_GUILD_ID,
                error_detail="Guild ID was not provided - server isolation failed",
                otel_engine=engine,
            )

        resolution = await self._voice_channel_resolution.resolve_for_request(request)
        if not resolution:
            return _Failure(
                code=SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
                error_detail="Bot could not find your voice channel",
                otel_engine=engine,
            )

        if resolution.channel.get_guild_id() != request.guild_id:
            return _Failure(
                code=SPEAK_RESULT_CROSS_GUILD_CHANNEL,
                error_detail="Voice channel belongs to a different server",
                otel_engine=engine,
            )

        return resolution.channel

    async def _generate_audio(self, item: AudioQueueItem) -> _Generation | _Failure:
        request = item.request
        config_started_at = time.perf_counter()
        effective = await resolve_effective_config(self._config_repository, request)
        config = effective.config
        config_load_ms = (time.perf_counter() - config_started_at) * 1000
        # Debit and refund stay outside the generation timeout. A store error here
        # propagates, so the provider is not called.
        receipt: QuotaReceipt | None = None
        if self._quota is not None and effective.metered:
            debit = await self._debit_quota(item, self._quota, config.engine)
            if isinstance(debit, _Failure):
                return debit
            receipt = debit
        try:
            generation_started_at = time.perf_counter()
            with (
                self._otel_runtime.start_internal_span(
                    "tts_engine.generate_audio",
                    attributes={"guild_id": str(request.guild_id), "engine": config.engine},
                )
                if self._otel_runtime is not None
                else NullRuntimeSpanContext() as generate_span
            ):
                audio = await asyncio.wait_for(
                    self._tts_engine.generate_audio(request.text, config),
                    timeout=self._generation_timeout_seconds,
                )
                generate_span.set_attribute("result_code", "ok")
            generation_ms = (time.perf_counter() - generation_started_at) * 1000
        except TimeoutError:
            logger.warning(
                "[QUEUE_ORCHESTRATOR] Audio generation timed out for item %s after %ss",
                item.item_id,
                self._generation_timeout_seconds,
            )
            await self._refund_quota(receipt)
            return _Failure(
                code=SPEAK_RESULT_GENERATION_TIMEOUT,
                error_detail="Tempo limite excedido durante geracao do audio",
                otel_engine=config.engine,
                timed_out=True,
            )
        except BaseException:
            # Includes cancellation: no audio was generated, so nothing is owed.
            await self._refund_quota(receipt)
            raise

        return _Generation(audio, config, config_load_ms, generation_ms)

    async def _debit_quota(
        self, item: AudioQueueItem, quota: SpeechQuotaService, engine: str
    ) -> QuotaReceipt | _Failure:
        request = item.request
        if request.member_id is None:
            return _Failure(
                code=SPEAK_RESULT_UNKNOWN_ERROR,
                error_detail="Metered speech needs a requesting user",
                otel_engine=engine,
            )
        debit = asyncio.ensure_future(quota.debit(request.member_id, request.text))
        try:
            outcome = await asyncio.shield(debit)
        except asyncio.CancelledError:
            # The store write cannot be interrupted: wait for it and give it back.
            try:
                outcome = await debit
            except Exception:
                # Logged only: the caller still has to see the cancellation.
                logger.error(
                    "[QUEUE_ORCHESTRATOR] Quota debit failed for cancelled item %s", item.item_id, exc_info=True
                )
            else:
                if isinstance(outcome, QuotaReceipt):
                    await self._refund_quota(outcome)
            raise
        if isinstance(outcome, SpeechQuotaDetail):
            return _Failure(
                code=SPEAK_RESULT_QUOTA_EXCEEDED,
                error_detail="Monthly Fish Audio quota exceeded",
                otel_engine=engine,
                quota=outcome,
            )
        return outcome

    async def _refund_quota(self, receipt: QuotaReceipt | None) -> None:
        if receipt is None or self._quota is None:
            return
        try:
            await asyncio.shield(self._quota.refund(receipt))
        except Exception:
            # Logged only: it must not replace the result of the generation.
            logger.error(
                "[QUEUE_ORCHESTRATOR] Quota refund failed for user %s month %s bytes %s",
                receipt.user_id,
                receipt.month,
                receipt.amount,
                exc_info=True,
            )

    async def _verify_member_and_play(
        self,
        item: AudioQueueItem,
        voice_channel: IVoiceChannel,
        generation: _Generation,
    ) -> _Playback | _Failure:
        """Connect if needed, confirm the requester is still there, play and mark the item completed."""
        request = item.request
        connect_ms = 0.0
        if not voice_channel.is_connected():
            connect_started_at = time.perf_counter()
            await voice_channel.connect()
            connect_ms = (time.perf_counter() - connect_started_at) * 1000

        member_validation_status = "not_needed"
        member_validation_ms = 0.0
        if request.member_id is not None:
            member_validation_started_at = time.perf_counter()
            if not await self._voice_channel_resolution.is_member_in_channel(request.member_id, voice_channel):
                return _Failure(
                    code=SPEAK_RESULT_USER_LEFT_CHANNEL,
                    error_detail="You left the voice channel",
                    otel_engine=self._resolve_engine_name(item),
                )
            member_validation_ms = (time.perf_counter() - member_validation_started_at) * 1000
            member_validation_status = "executed"

        try:
            playback_started_at = time.perf_counter()
            with (
                self._otel_runtime.start_internal_span(
                    "tts_engine.play_audio",
                    attributes={"guild_id": str(request.guild_id), "engine": generation.config.engine},
                )
                if self._otel_runtime is not None
                else NullRuntimeSpanContext() as playback_span
            ):
                await asyncio.wait_for(
                    voice_channel.play_audio(generation.audio), timeout=self._playback_timeout_seconds
                )
                playback_span.set_attribute("result_code", "ok")
            item.mark_completed()
            await self._audio_queue.update_item(item)
            playback_ms = (time.perf_counter() - playback_started_at) * 1000
        except TimeoutError:
            logger.warning(
                "[QUEUE_ORCHESTRATOR] Audio playback timed out for item %s after %ss",
                item.item_id,
                self._playback_timeout_seconds,
            )
            return _Failure(
                code=SPEAK_RESULT_PLAYBACK_TIMEOUT,
                error_detail="Tempo limite excedido durante reproducao",
                otel_engine=generation.config.engine,
                timed_out=True,
            )

        return _Playback(connect_ms, member_validation_status, member_validation_ms, playback_ms)

    def _classify_error(self, item: AudioQueueItem, exc: Exception) -> _Failure:
        if isinstance(exc, VoiceConnectionError):
            code = SPEAK_RESULT_VOICE_CONNECTION_FAILED
        elif isinstance(exc, VoicePermissionError):
            code = SPEAK_RESULT_VOICE_PERMISSION_DENIED
        else:
            code = SPEAK_RESULT_UNKNOWN_ERROR

        return _Failure(code=code, error_detail=str(exc), otel_engine=self._resolve_engine_name(item), cause=exc)

    async def _record_failure(
        self,
        item: AudioQueueItem,
        failure: _Failure,
        processing_span: RuntimeSpan,
    ) -> SpeakTextResult:
        item.mark_failed(failure.error_detail)
        await self._audio_queue.update_item(item)
        processing_span.set_attribute("result_code", failure.code)
        processing_span.set_attribute("timeout_flag", failure.timed_out)
        self._telemetry.record_processing_result(
            item=item,
            success=False,
            code=failure.code,
            engine=self._resolve_engine_name(item),
        )
        if self._otel_runtime is not None:
            if failure.cause is not None:
                self._otel_runtime.mark_span_error(processing_span, failure.cause)
            self._otel_runtime.record_queue_item_processed(
                guild_id=item.request.guild_id,
                engine=failure.otel_engine,
                result_code=failure.code,
                success=False,
                timeout_flag=failure.timed_out,
            )
        return SpeakTextResult(
            success=False,
            code=failure.code,
            queued=True,
            item_id=item.item_id,
            error_detail=failure.error_detail,
            quota=failure.quota,
        )

    def _record_success(
        self,
        item: AudioQueueItem,
        otel_engine: str,
        processing_span: RuntimeSpan,
    ) -> SpeakTextResult:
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
                engine=otel_engine,
                result_code=SPEAK_RESULT_OK,
                success=True,
                timeout_flag=False,
            )
            if item.completed_at is not None:
                self._otel_runtime.record_enqueue_to_playback_latency(
                    guild_id=item.request.guild_id,
                    engine=otel_engine,
                    latency_seconds=item.completed_at - item.created_at,
                )
        return SpeakTextResult(
            success=True,
            code=SPEAK_RESULT_OK,
            queued=False,
            item_id=item.item_id,
        )

    def _resolve_engine_name(self, item: AudioQueueItem) -> str:
        override = item.request.config_override
        if override is not None and override.engine:
            return override.engine
        return "configured_default"
