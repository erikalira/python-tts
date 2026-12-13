"""Characterization of every exit of queue item processing.

Pins item state, result fields, the engine label, span attributes and audio
cleanup. Every record of an item names the engine that handles it: the loaded
configuration, else the label resolved from the request.
"""

import asyncio
from contextlib import contextmanager
from dataclasses import dataclass, field

import pytest

from src.application.dto import SpeakTextInputDTO, SpeakTextResult
from src.application.telemetry import NoOpBotRuntimeTelemetry
from src.application.tts_queue_orchestrator import TTSQueueOrchestrator
from src.application.use_cases import SpeakTextUseCase
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioQueueItem, TTSConfig, TTSRequest
from src.core.exceptions import VoiceConnectionError, VoicePermissionError
from src.infrastructure.audio_queue import InMemoryAudioQueue
from src.infrastructure.runtime_observability import InMemoryBotRuntimeTelemetry
from tests.conftest import (
    MockAudioCleanup,
    MockConfigRepository,
    MockTTSEngine,
    MockVoiceChannel,
    MockVoiceChannelRepository,
)

GUILD_ID = 789012
AUDIO_PATH = "/tmp/mock_audio.wav"
LOADED_ENGINE = "gtts"


class RecordingSpan:
    def __init__(self, name, attributes):
        self.name = name
        self.attributes = dict(attributes or {})
        self.errors = []

    def set_attribute(self, key, value) -> None:
        self.attributes[key] = value


class RecordingOtelRuntime:
    def __init__(self):
        self.spans: list[RecordingSpan] = []
        self.processed = []
        self.latencies = []

    @contextmanager
    def start_internal_span(self, name, *, attributes=None):
        span = RecordingSpan(name, attributes)
        self.spans.append(span)
        yield span

    def mark_span_error(self, span, exc) -> None:
        span.errors.append(exc)

    def record_queue_item_processed(self, *, guild_id, engine, result_code, success, timeout_flag) -> None:
        self.processed.append((guild_id, engine, result_code, success, timeout_flag))

    def record_enqueue_to_playback_latency(self, *, guild_id, engine, latency_seconds) -> None:
        assert latency_seconds >= 0
        self.latencies.append((guild_id, engine))


class RecordingTelemetry(NoOpBotRuntimeTelemetry):
    def __init__(self, *, failures_before_success=0):
        self.results = []
        self.failures_before_success = failures_before_success

    def record_processing_result(self, *, item, success, code, engine) -> None:
        if self.failures_before_success:
            self.failures_before_success -= 1
            raise ValueError("telemetry backend down")
        self.results.append((item.item_id, success, code, engine))


class RecordingQueue(InMemoryAudioQueue):
    def __init__(self, *, fail_on_status: str | None = None, error: Exception | None = None):
        super().__init__()
        self.persisted_statuses = []
        self.fail_on_status = fail_on_status
        self.error = error

    async def update_item(self, item) -> None:
        self.persisted_statuses.append(item.status)
        if item.status == self.fail_on_status and self.error is not None:
            raise self.error
        await super().update_item(item)


class ScriptedChannel(MockVoiceChannel):
    def __init__(self, *, connect_error=None, play_error=None, hang_on_play=False, guild_id=GUILD_ID):
        super().__init__(guild_id=guild_id)
        self.connect_error = connect_error
        self.play_error = play_error
        self.hang_on_play = hang_on_play

    async def connect(self) -> None:
        if self.connect_error is not None:
            raise self.connect_error
        await super().connect()

    async def play_audio(self, audio) -> None:
        if self.hang_on_play:
            await asyncio.Future()
        if self.play_error is not None:
            raise self.play_error
        await super().play_audio(audio)


class ScriptedEngine(MockTTSEngine):
    def __init__(self, *, error=None, hang=False):
        super().__init__()
        self.error = error
        self.hang = hang

    async def generate_audio(self, text, config):
        if self.hang:
            await asyncio.Future()
        if self.error is not None:
            raise self.error
        return await super().generate_audio(text, config)


class ScriptedResolution(VoiceChannelResolutionService):
    def __init__(self, channel_repository, *, resolve_error=None, member_present=True):
        super().__init__(channel_repository)
        self.resolve_error = resolve_error
        self.member_present = member_present

    async def resolve_for_request(self, request):
        if self.resolve_error is not None:
            raise self.resolve_error
        return await super().resolve_for_request(request)

    async def is_member_in_channel(self, member_id, channel) -> bool:
        return self.member_present


class FailingConfigRepository(MockConfigRepository):
    async def load_config_async(self, guild_id=None, user_id=None):
        raise ValueError("config store down")


class UnreadableConfigRepository(FailingConfigRepository):
    async def get_config_async(self, guild_id=None, user_id=None):
        raise ValueError("config store down")


@dataclass
class Run:
    result: SpeakTextResult
    item: AudioQueueItem
    telemetry: RecordingTelemetry
    otel: RecordingOtelRuntime
    queue: RecordingQueue
    cleanup: MockAudioCleanup

    @property
    def processing_span(self) -> RecordingSpan:
        return self.otel.spans[0]

    def child_spans(self):
        return [(span.name, span.attributes) for span in self.otel.spans[1:]]


async def run_item(
    *,
    guild_id: int | None = GUILD_ID,
    override=None,
    channel=None,
    no_channel=False,
    engine=None,
    config_repository=None,
    resolve_error=None,
    member_present=True,
    queue=None,
    telemetry=None,
    cleanup=None,
) -> Run:
    otel = RecordingOtelRuntime()
    telemetry = telemetry or RecordingTelemetry()
    queue = queue or RecordingQueue()
    cleanup = cleanup or MockAudioCleanup()
    repository = MockVoiceChannelRepository(channel or ScriptedChannel(), return_none=no_channel)
    orchestrator = TTSQueueOrchestrator(
        tts_engine=engine or ScriptedEngine(),
        config_repository=config_repository or MockConfigRepository(),
        audio_queue=queue,
        voice_channel_resolution=ScriptedResolution(
            repository, resolve_error=resolve_error, member_present=member_present
        ),
        audio_cleanup=cleanup,
        generation_timeout_seconds=0.05,
        playback_timeout_seconds=0.05,
        telemetry=telemetry,
        otel_runtime=otel,
    )
    item = AudioQueueItem(
        request=TTSRequest(
            text="hello", guild_id=guild_id, member_id=345678, channel_id=123456, config_override=override
        )
    )
    result = await orchestrator._process_item(item)
    return Run(result, item, telemetry, otel, queue, cleanup)


@dataclass
class FailureExit:
    setup: dict = field(default_factory=dict)
    code: str = "unknown_error"
    detail: str = ""
    timeout: bool = False
    cleaned: bool = False
    unexpected: bool = False
    child_spans: tuple = ()


GENERATE_OK = ("tts_engine.generate_audio", LOADED_ENGINE, "ok")
GENERATE_FAILED = ("tts_engine.generate_audio", LOADED_ENGINE, None)
PLAY_FAILED = ("tts_engine.play_audio", LOADED_ENGINE, None)


def failure_exits():
    return {
        "missing_guild_id": FailureExit(
            setup={"guild_id": None},
            code="missing_guild_id",
            detail="Guild ID was not provided - server isolation failed",
        ),
        "channel_not_found": FailureExit(
            setup={"no_channel": True},
            code="voice_channel_not_found",
            detail="Bot could not find your voice channel",
        ),
        "cross_guild_channel": FailureExit(
            setup={"channel": ScriptedChannel(guild_id=999999)},
            code="cross_guild_channel",
            detail="Voice channel belongs to a different server",
        ),
        "generation_timeout": FailureExit(
            setup={"engine": ScriptedEngine(hang=True)},
            code="generation_timeout",
            detail="Tempo limite excedido durante geracao do audio",
            timeout=True,
            child_spans=(GENERATE_FAILED,),
        ),
        "user_left_channel": FailureExit(
            setup={"member_present": False},
            code="user_left_channel",
            detail="You left the voice channel",
            cleaned=True,
            child_spans=(GENERATE_OK,),
        ),
        "playback_timeout": FailureExit(
            setup={"channel": ScriptedChannel(hang_on_play=True)},
            code="playback_timeout",
            detail="Tempo limite excedido durante reproducao",
            timeout=True,
            cleaned=True,
            child_spans=(GENERATE_OK, PLAY_FAILED),
        ),
        "resolution_error": FailureExit(
            setup={"resolve_error": ValueError("lookup broke")},
            detail="lookup broke",
            unexpected=True,
        ),
        "config_error": FailureExit(
            setup={"config_repository": FailingConfigRepository()},
            detail="config store down",
            unexpected=True,
        ),
        "generation_error": FailureExit(
            setup={"engine": ScriptedEngine(error=ValueError("provider broke"))},
            detail="provider broke",
            unexpected=True,
            child_spans=(GENERATE_FAILED,),
        ),
        "connect_error": FailureExit(
            setup={"channel": ScriptedChannel(connect_error=VoiceConnectionError("no voice"))},
            code="voice_connection_failed",
            detail="no voice",
            cleaned=True,
            unexpected=True,
            child_spans=(GENERATE_OK,),
        ),
        "permission_error": FailureExit(
            setup={"channel": ScriptedChannel(connect_error=VoicePermissionError("refused"))},
            code="voice_permission_denied",
            detail="refused",
            cleaned=True,
            unexpected=True,
            child_spans=(GENERATE_OK,),
        ),
        "playback_error": FailureExit(
            setup={"channel": ScriptedChannel(play_error=ValueError("player broke"))},
            detail="player broke",
            cleaned=True,
            unexpected=True,
            child_spans=(GENERATE_OK, PLAY_FAILED),
        ),
    }


@pytest.mark.asyncio
class TestProcessItemExits:
    @pytest.mark.parametrize("name", list(failure_exits()))
    async def test_failure_exit(self, name):
        expected = failure_exits()[name]
        guild_id = expected.setup.get("guild_id", GUILD_ID)

        run = await run_item(**expected.setup)

        assert run.result == SpeakTextResult(
            success=False,
            code=expected.code,
            queued=True,
            item_id=run.item.item_id,
            error_detail=expected.detail,
            engine=LOADED_ENGINE,
        )
        assert run.item.status == "failed"
        assert run.item.error_message == expected.detail
        assert run.queue.persisted_statuses == ["processing", "failed"]
        assert run.telemetry.results == [(run.item.item_id, False, expected.code, LOADED_ENGINE)]
        assert run.otel.processed == [(guild_id, LOADED_ENGINE, expected.code, False, expected.timeout)]
        assert run.otel.latencies == []
        assert run.processing_span.name == "tts_queue.process_item"
        assert run.processing_span.attributes == {
            "guild_id": str(guild_id) if guild_id is not None else "unknown",
            "engine": LOADED_ENGINE,
            "result_code": expected.code,
            "timeout_flag": expected.timeout,
        }
        assert [str(error) for error in run.processing_span.errors] == (
            [expected.detail] if expected.unexpected else []
        )
        assert run.child_spans() == [
            (span_name, {"guild_id": str(GUILD_ID), "engine": engine} | ({"result_code": code} if code else {}))
            for span_name, engine, code in expected.child_spans
        ]
        assert run.cleanup.cleaned_paths == ([AUDIO_PATH] if expected.cleaned else [])

    @pytest.mark.parametrize(
        ("override", "loaded_engine"),
        [
            (None, LOADED_ENGINE),
            (TTSConfig(engine="edge-tts", language="en", voice_id="x", rate=180), "edge-tts"),
        ],
        ids=["configured", "override"],
    )
    async def test_success_exit(self, override, loaded_engine):
        run = await run_item(override=override)

        assert run.result == SpeakTextResult(
            success=True, code="ok", queued=False, item_id=run.item.item_id, engine=loaded_engine
        )
        assert run.item.status == "completed"
        assert run.item.error_message is None
        assert run.queue.persisted_statuses == ["processing", "completed"]
        assert run.telemetry.results == [(run.item.item_id, True, "ok", loaded_engine)]
        assert run.otel.processed == [(GUILD_ID, loaded_engine, "ok", True, False)]
        assert run.otel.latencies == [(GUILD_ID, loaded_engine)]
        assert run.processing_span.attributes == {
            "guild_id": str(GUILD_ID),
            "engine": loaded_engine,
            "result_code": "ok",
            "timeout_flag": False,
        }
        assert run.processing_span.errors == []
        child_attributes = {"guild_id": str(GUILD_ID), "engine": loaded_engine, "result_code": "ok"}
        assert run.child_spans() == [
            ("tts_engine.generate_audio", child_attributes),
            ("tts_engine.play_audio", child_attributes),
        ]
        assert run.cleanup.cleaned_paths == [AUDIO_PATH]

    @pytest.mark.parametrize(
        ("setup", "override", "engine"),
        [
            ({"no_channel": True}, None, "pyttsx3"),
            ({"engine": ScriptedEngine(error=ValueError("boom"))}, None, "pyttsx3"),
            ({"no_channel": True}, TTSConfig(engine="edge-tts"), "edge-tts"),
            ({"engine": ScriptedEngine(error=ValueError("boom"))}, TTSConfig(engine="edge-tts"), "edge-tts"),
        ],
        ids=["configured-before-load", "configured-after-load", "override-before-load", "override-after-load"],
    )
    async def test_failure_is_labelled_with_the_engine_that_handles_the_item(self, setup, override, engine):
        config_repository = MockConfigRepository()
        config_repository.set_config(GUILD_ID, TTSConfig(engine="pyttsx3"))

        run = await run_item(override=override, config_repository=config_repository, **setup)

        assert run.result.engine == engine
        assert run.telemetry.results[0][3] == engine
        assert run.otel.processed[0][1] == engine
        assert run.processing_span.attributes["engine"] == engine

    async def test_engine_label_is_unresolved_when_the_config_cannot_be_read(self):
        run = await run_item(config_repository=UnreadableConfigRepository())

        assert run.result.engine == "unresolved"
        assert run.telemetry.results == [(run.item.item_id, False, "unknown_error", "unresolved")]
        assert run.otel.processed == [(GUILD_ID, "unresolved", "unknown_error", False, False)]
        assert run.processing_span.attributes["engine"] == "unresolved"

    async def test_timeout_while_persisting_completion_is_a_playback_timeout(self):
        run = await run_item(queue=RecordingQueue(fail_on_status="completed", error=TimeoutError()))

        assert run.result.code == "playback_timeout"
        assert run.item.status == "failed"
        assert run.cleanup.cleaned_paths == [AUDIO_PATH]

    async def test_error_while_recording_a_failure_is_recorded_as_unknown(self):
        run = await run_item(no_channel=True, telemetry=RecordingTelemetry(failures_before_success=1))

        assert run.result.code == "unknown_error"
        assert run.result.error_detail == "telemetry backend down"
        assert run.item.error_message == "telemetry backend down"
        assert run.telemetry.results == [(run.item.item_id, False, "unknown_error", LOADED_ENGINE)]

    async def test_error_while_persisting_an_unexpected_failure_propagates_after_cleanup(self):
        cleanup = MockAudioCleanup()

        with pytest.raises(OSError, match="queue down"):
            await run_item(
                channel=ScriptedChannel(play_error=ValueError("player broke")),
                queue=RecordingQueue(fail_on_status="failed", error=OSError("queue down")),
                cleanup=cleanup,
            )

        assert cleanup.cleaned_paths == [AUDIO_PATH]

    async def test_queued_failure_counts_against_the_engine_recorded_at_submission(self):
        telemetry = InMemoryBotRuntimeTelemetry()
        config_repository = MockConfigRepository()
        channel_repository = MockVoiceChannelRepository(ScriptedChannel())
        resolution = VoiceChannelResolutionService(channel_repository)
        queue = InMemoryAudioQueue()
        orchestrator = TTSQueueOrchestrator(
            tts_engine=ScriptedEngine(error=ValueError("provider broke")),
            config_repository=config_repository,
            audio_queue=queue,
            voice_channel_resolution=resolution,
            audio_cleanup=MockAudioCleanup(),
            telemetry=telemetry,
        )
        use_case = SpeakTextUseCase(
            channel_repository=channel_repository,
            audio_queue=queue,
            voice_channel_resolution=resolution,
            queue_orchestrator=orchestrator,
            config_repository=config_repository,
            telemetry=telemetry,
        )

        await use_case.execute(SpeakTextInputDTO(text="hello", guild_id=GUILD_ID, member_id=345678))
        await orchestrator.start_processing_for_item(GUILD_ID)

        assert [
            (bucket.key, bucket.total_requests, bucket.failed_requests)
            for bucket in telemetry.snapshot().error_rate_by_engine
        ] == [(LOADED_ENGINE, 1, 1)]

    async def test_cleanup_error_does_not_change_the_result(self):
        class FailingCleanup(MockAudioCleanup):
            async def cleanup(self, audio) -> None:
                raise OSError("disk")

        run = await run_item(cleanup=FailingCleanup())

        assert run.result.code == "ok"


# pyright: reportArgumentType=false, reportIncompatibleMethodOverride=false
