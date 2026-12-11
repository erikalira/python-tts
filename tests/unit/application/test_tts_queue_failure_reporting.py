"""Result codes of failed queued speech, one test per spec scenario.

Spec: openspec capability ``voice-playback-failure-reporting``.
"""

import asyncio

import pytest

from src.application.dto import (
    SPEAK_RESULT_GENERATION_TIMEOUT,
    SPEAK_RESULT_PLAYBACK_TIMEOUT,
    SPEAK_RESULT_UNKNOWN_ERROR,
    SPEAK_RESULT_USER_LEFT_CHANNEL,
    SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
    SPEAK_RESULT_VOICE_CONNECTION_FAILED,
    SPEAK_RESULT_VOICE_PERMISSION_DENIED,
)
from src.application.telemetry import NoOpBotRuntimeTelemetry
from src.application.tts_queue_orchestrator import TTSQueueOrchestrator
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioQueueItem, TTSRequest
from src.core.exceptions import VoiceConnectionError, VoicePermissionError
from src.infrastructure.audio_queue import InMemoryAudioQueue
from tests.conftest import (
    MockAudioCleanup,
    MockConfigRepository,
    MockTTSEngine,
    MockVoiceChannel,
    MockVoiceChannelRepository,
)


class RecordingTelemetry(NoOpBotRuntimeTelemetry):
    def __init__(self):
        self.codes = []

    def record_processing_result(self, *, item, success: bool, code: str, engine: str) -> None:
        del item, success, engine
        self.codes.append(code)


class FailingVoiceChannel(MockVoiceChannel):
    def __init__(self, *, connect_error=None, play_error=None):
        super().__init__()
        self.connect_error = connect_error
        self.play_error = play_error

    async def connect(self) -> None:
        if self.connect_error is not None:
            raise self.connect_error
        await super().connect()

    async def play_audio(self, audio) -> None:
        if self.play_error is not None:
            raise self.play_error
        await super().play_audio(audio)


class FailingTTSEngine(MockTTSEngine):
    def __init__(self, error: Exception):
        super().__init__()
        self.error = error

    async def generate_audio(self, text, config):
        raise self.error


class HangingTTSEngine(MockTTSEngine):
    async def generate_audio(self, text, config):
        await asyncio.Future()


class HangingVoiceChannel(MockVoiceChannel):
    async def play_audio(self, audio) -> None:
        await asyncio.Future()


class DepartedMemberResolution(VoiceChannelResolutionService):
    async def is_member_in_channel(self, member_id: int, channel) -> bool:
        return False


async def process_failure(
    *,
    channel=None,
    engine=None,
    resolution=None,
    expected_code: str,
    **timeouts,
) -> MockAudioCleanup:
    """Process one item and check that the failure is recorded consistently."""
    telemetry = RecordingTelemetry()
    cleanup = MockAudioCleanup()
    orchestrator = TTSQueueOrchestrator(
        tts_engine=engine or MockTTSEngine(),
        config_repository=MockConfigRepository(),
        audio_queue=InMemoryAudioQueue(),
        voice_channel_resolution=resolution or VoiceChannelResolutionService(MockVoiceChannelRepository(channel)),
        audio_cleanup=cleanup,
        telemetry=telemetry,
        **timeouts,
    )
    item = AudioQueueItem(request=TTSRequest(text="hello", guild_id=789012, member_id=345678, channel_id=123456))

    result = await orchestrator._process_item(item)

    assert result.code == expected_code
    assert result.success is False
    assert item.status == "failed"
    assert item.error_message == result.error_detail
    assert result.error_detail
    assert telemetry.codes == [expected_code]
    return cleanup


@pytest.mark.asyncio
class TestVoicePlaybackFailureReporting:
    @pytest.mark.parametrize(
        "channel",
        [
            FailingVoiceChannel(connect_error=VoiceConnectionError("Failed to connect to voice channel: ")),
            FailingVoiceChannel(play_error=VoiceConnectionError("Failed to reconnect to voice channel")),
            FailingVoiceChannel(
                connect_error=VoiceConnectionError("Failed to connect to voice channel: closed with 4017")
            ),
            FailingVoiceChannel(play_error=VoiceConnectionError("Audio playback error: broken pipe")),
        ],
        ids=["connect_timeout", "reconnection_failed", "gateway_rejects", "drop_during_playback"],
    )
    async def test_voice_connection_failures(self, channel):
        await process_failure(channel=channel, expected_code=SPEAK_RESULT_VOICE_CONNECTION_FAILED)

    async def test_forbidden_connection(self):
        channel = FailingVoiceChannel(connect_error=VoicePermissionError("403 Forbidden"))

        await process_failure(channel=channel, expected_code=SPEAK_RESULT_VOICE_PERMISSION_DENIED)

    @pytest.mark.parametrize(
        "error",
        [
            ConnectionError("Connection reset by peer"),
            RuntimeError("provider not connected: dave 4017"),
            PermissionError("[Errno 13] Permission denied: '/tmp/mock_audio.wav'"),
        ],
        ids=["provider_network", "voice_keywords", "local_file_permission"],
    )
    async def test_unrelated_failures_are_unknown(self, error):
        await process_failure(engine=FailingTTSEngine(error), expected_code=SPEAK_RESULT_UNKNOWN_ERROR)

    async def test_generation_timeout(self):
        await process_failure(
            engine=HangingTTSEngine(),
            generation_timeout_seconds=0.01,
            expected_code=SPEAK_RESULT_GENERATION_TIMEOUT,
        )

    async def test_playback_timeout(self):
        await process_failure(
            channel=HangingVoiceChannel(),
            playback_timeout_seconds=0.01,
            expected_code=SPEAK_RESULT_PLAYBACK_TIMEOUT,
        )

    async def test_failure_before_audio_is_generated(self):
        cleanup = await process_failure(
            resolution=VoiceChannelResolutionService(MockVoiceChannelRepository(return_none=True)),
            expected_code=SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
        )

        assert cleanup.cleaned_paths == []

    async def test_failure_after_audio_is_generated(self):
        cleanup = await process_failure(
            resolution=DepartedMemberResolution(MockVoiceChannelRepository()),
            expected_code=SPEAK_RESULT_USER_LEFT_CHANNEL,
        )

        assert cleanup.cleaned_paths == ["/tmp/mock_audio.wav"]


# pyright: reportArgumentType=false, reportIncompatibleMethodOverride=false
