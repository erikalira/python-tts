"""Pin the observable behavior of every exit of TTSQueueOrchestrator processing.

Each exit is checked for its result, the persisted item states, both telemetry
sinks, the processing span and audio cleanup.
"""

import asyncio
from contextlib import contextmanager

import pytest

from src.application.tts_queue_orchestrator import TTSQueueOrchestrator
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioFile, AudioQueueItem, TTSConfig, TTSRequest
from src.core.errors import VoiceConnectionError, VoicePermissionError
from src.infrastructure.audio_queue import InMemoryAudioQueue
from tests.conftest import (
    MockAudioCleanup,
    MockConfigRepository,
    MockTTSEngine,
    MockVoiceChannel,
    MockVoiceChannelRepository,
)

GUILD_ID = 789012
AUDIO_PATH = "/tmp/mock_audio.wav"


class RecordingQueue(InMemoryAudioQueue):
    def __init__(self):
        super().__init__()
        self.updated_statuses: list[str] = []

    async def update_item(self, item):
        self.updated_statuses.append(item.status.value)
        await super().update_item(item)


class RecordingTelemetry:
    def __init__(self):
        self.results = []

    def record_processing_result(self, *, item, success, code, engine):
        del item
        self.results.append((success, code, engine))


class RecordingSpan:
    def __init__(self):
        self.attributes = {}

    def set_attribute(self, key, value):
        self.attributes[key] = value


class RecordingOtel:
    def __init__(self):
        self.spans: dict[str, RecordingSpan] = {}
        self.processed = []
        self.latencies = []
        self.errors = []

    @contextmanager
    def start_internal_span(self, name, *, attributes=None):
        span = self.spans[name] = RecordingSpan()
        span.attributes.update(attributes or {})
        yield span

    def mark_span_error(self, span, exception):
        self.errors.append((span, exception))

    def record_queue_item_processed(self, *, guild_id, engine, result_code, success, timeout_flag):
        self.processed.append((guild_id, engine, result_code, success, timeout_flag))

    def record_enqueue_to_playback_latency(self, *, guild_id, engine, latency_seconds):
        assert latency_seconds >= 0
        self.latencies.append((guild_id, engine))


class FailingEngine(MockTTSEngine):
    def __init__(self, error):
        super().__init__()
        self.error = error

    async def generate_audio(self, text, config):
        raise self.error


class HangingEngine(MockTTSEngine):
    async def generate_audio(self, text, config):
        await asyncio.Future()


class FailingConnectChannel(MockVoiceChannel):
    def __init__(self, error):
        super().__init__()
        self.error = error

    async def connect(self):
        raise self.error


class FailingPlayChannel(MockVoiceChannel):
    def __init__(self, error):
        super().__init__()
        self.error = error

    async def play_audio(self, audio):
        raise self.error


class HangingPlayChannel(MockVoiceChannel):
    async def play_audio(self, audio):
        await asyncio.Future()


class LeavingMemberResolution(VoiceChannelResolutionService):
    async def is_member_in_channel(self, member_id, channel):
        # Resolution reuses the connected channel only when this is True, so the
        # member "leaves" after the channel was chosen.
        return False


class Harness:
    def __init__(
        self,
        *,
        engine=None,
        channel=None,
        resolution=None,
        config_repository=None,
        cleanup=None,
    ):
        self.queue = RecordingQueue()
        self.telemetry = RecordingTelemetry()
        self.otel = RecordingOtel()
        self.cleanup = cleanup or MockAudioCleanup()
        self.orchestrator = TTSQueueOrchestrator(
            tts_engine=engine or MockTTSEngine(),
            config_repository=config_repository or MockConfigRepository(),
            audio_queue=self.queue,
            voice_channel_resolution=resolution
            or VoiceChannelResolutionService(MockVoiceChannelRepository(channel=channel)),
            audio_cleanup=self.cleanup,
            generation_timeout_seconds=0.05,
            playback_timeout_seconds=0.05,
            telemetry=self.telemetry,
            otel_runtime=self.otel,
        )

    async def process(self, **request_fields):
        fields = {"text": "hello", "guild_id": GUILD_ID, "member_id": 345678, "channel_id": 123456}
        fields.update(request_fields)
        self.item = AudioQueueItem(request=TTSRequest(**fields))
        return await self.orchestrator._process_item(self.item)

    def assert_failed(self, result, *, code, error, engine="gtts", timeout=False, cleaned=()):
        assert (result.success, result.code, result.queued) == (False, code, True)
        assert result.item_id == self.item.item_id
        assert result.engine == engine
        assert result.error_detail == error
        assert self.item.error_message == error
        assert self.queue.updated_statuses == ["processing", "failed"]
        assert self.telemetry.results == [(False, code, engine)]
        guild_id = self.item.request.guild_id
        assert self.otel.processed == [(guild_id, engine, code, False, timeout)]
        assert self.otel.latencies == []
        span = self.otel.spans["tts_queue.process_item"]
        assert span.attributes["engine"] == engine
        assert span.attributes["result_code"] == code
        assert span.attributes["timeout_flag"] is timeout
        assert self.cleanup.cleaned_paths == list(cleaned)


def _connected(channel):
    channel.connected = True
    return channel


@pytest.mark.asyncio
class TestProcessItemExits:
    async def test_missing_guild_id(self):
        harness = Harness()

        result = await harness.process(guild_id=None)

        harness.assert_failed(
            result, code="missing_guild_id", error="Guild ID was not provided - server isolation failed"
        )
        assert harness.otel.errors == []

    async def test_voice_channel_not_found(self):
        harness = Harness(resolution=VoiceChannelResolutionService(MockVoiceChannelRepository(return_none=True)))

        result = await harness.process()

        harness.assert_failed(result, code="voice_channel_not_found", error="Bot could not find your voice channel")

    async def test_cross_guild_channel(self):
        harness = Harness(channel=MockVoiceChannel(guild_id=999999))

        result = await harness.process()

        harness.assert_failed(result, code="cross_guild_channel", error="Voice channel belongs to a different server")

    async def test_generation_timeout(self):
        harness = Harness(engine=HangingEngine())

        result = await harness.process()

        harness.assert_failed(
            result,
            code="generation_timeout",
            error="Audio generation timed out",
            timeout=True,
        )
        assert harness.otel.errors == []

    async def test_member_left_channel(self):
        harness = Harness(resolution=LeavingMemberResolution(MockVoiceChannelRepository()))

        result = await harness.process()

        harness.assert_failed(
            result, code="user_left_channel", error="You left the voice channel", cleaned=[AUDIO_PATH]
        )

    async def test_playback_timeout(self):
        harness = Harness(channel=_connected(HangingPlayChannel()))

        result = await harness.process()

        harness.assert_failed(
            result,
            code="playback_timeout",
            error="Audio playback timed out",
            timeout=True,
            cleaned=[AUDIO_PATH],
        )
        assert harness.otel.errors == []

    async def test_success(self):
        harness = Harness()

        result = await harness.process()

        assert (result.success, result.code, result.queued) == (True, "ok", False)
        assert result.item_id == harness.item.item_id
        assert result.error_detail is None
        assert harness.queue.updated_statuses == ["processing", "completed"]
        assert result.engine == "gtts"
        assert harness.telemetry.results == [(True, "ok", "gtts")]
        assert harness.otel.processed == [(GUILD_ID, "gtts", "ok", True, False)]
        assert harness.otel.latencies == [(GUILD_ID, "gtts")]
        span = harness.otel.spans["tts_queue.process_item"]
        assert span.attributes["result_code"] == "ok"
        assert span.attributes["timeout_flag"] is False
        assert harness.otel.spans["tts_engine.generate_audio"].attributes["result_code"] == "ok"
        assert harness.otel.spans["tts_engine.play_audio"].attributes["result_code"] == "ok"
        assert harness.cleanup.cleaned_paths == [AUDIO_PATH]

    async def test_engine_labels_with_a_configured_guild_engine(self):
        config_repository = MockConfigRepository()
        config_repository.set_config(GUILD_ID, TTSConfig(engine="pyttsx3"))
        harness = Harness(config_repository=config_repository)

        await harness.process()

        assert harness.telemetry.results == [(True, "ok", "pyttsx3")]
        assert harness.otel.processed == [(GUILD_ID, "pyttsx3", "ok", True, False)]

    async def test_engine_label_is_unresolved_when_the_config_cannot_be_read(self):
        class UnreadableConfigRepository(MockConfigRepository):
            async def load_config_async(self, guild_id=None, user_id=None):
                raise OSError("storage down")

            async def get_config_async(self, guild_id=None, user_id=None):
                raise OSError("storage down")

        harness = Harness(config_repository=UnreadableConfigRepository())

        result = await harness.process()

        harness.assert_failed(result, code="unknown_error", error="storage down", engine="unresolved")

    async def test_engine_labels_with_a_request_override(self):
        harness = Harness(engine=FailingEngine(ValueError("boom")))

        await harness.process(config_override=TTSConfig(engine="edge-tts"))

        assert harness.telemetry.results == [(False, "unknown_error", "edge-tts")]
        assert harness.otel.processed == [(GUILD_ID, "edge-tts", "unknown_error", False, False)]

    async def test_cleanup_failure_does_not_change_the_result(self):
        class FailingCleanup(MockAudioCleanup):
            async def cleanup(self, audio: AudioFile):
                self.cleaned_paths.append(audio.path)
                raise OSError("locked")

        harness = Harness(cleanup=FailingCleanup())

        result = await harness.process()

        assert result.code == "ok"
        assert harness.cleanup.cleaned_paths == [AUDIO_PATH]

    async def test_cancellation_propagates_without_recording_a_result(self):
        harness = Harness(channel=_connected(FailingPlayChannel(asyncio.CancelledError())))

        with pytest.raises(asyncio.CancelledError):
            await harness.process()

        assert harness.queue.updated_statuses == ["processing"]
        assert harness.telemetry.results == []
        assert harness.cleanup.cleaned_paths == [AUDIO_PATH]


UNEXPECTED_ERROR_CASES = [
    pytest.param(ValueError("boom"), "unknown_error", id="unknown"),
    pytest.param(VoiceConnectionError("Failed to reconnect to voice channel"), "voice_connection_failed", id="connect"),
    pytest.param(VoicePermissionError("Forbidden"), "voice_permission_denied", id="permission"),
    # The type decides, never the wording of the message.
    pytest.param(RuntimeError("request failed: connection reset"), "unknown_error", id="connection-wording"),
    pytest.param(RuntimeError("permission denied by provider"), "unknown_error", id="permission-wording"),
]


@pytest.mark.asyncio
@pytest.mark.parametrize(("error", "code"), UNEXPECTED_ERROR_CASES)
class TestProcessItemErrors:
    async def _assert_error(self, harness, error, code, *, cleaned=()):
        result = await harness.process()

        harness.assert_failed(result, code=code, error=str(error), cleaned=cleaned)
        assert harness.otel.errors == [(harness.otel.spans["tts_queue.process_item"], error)]

    async def test_config_load_raises(self, error, code):
        class FailingConfigRepository(MockConfigRepository):
            async def load_config_async(self, guild_id=None, user_id=None):
                raise error

        await self._assert_error(Harness(config_repository=FailingConfigRepository()), error, code)

    async def test_generation_raises(self, error, code):
        await self._assert_error(Harness(engine=FailingEngine(error)), error, code)

    async def test_connect_raises(self, error, code):
        harness = Harness(channel=FailingConnectChannel(error))

        await self._assert_error(harness, error, code, cleaned=[AUDIO_PATH])

    async def test_playback_raises(self, error, code):
        harness = Harness(channel=_connected(FailingPlayChannel(error)))

        await self._assert_error(harness, error, code, cleaned=[AUDIO_PATH])


# pyright: reportArgumentType=false, reportAttributeAccessIssue=false, reportIncompatibleMethodOverride=false
