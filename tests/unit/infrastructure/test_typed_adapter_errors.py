"""Adapters report voice and shutdown failures with types from ``src.core.exceptions``."""

from unittest.mock import AsyncMock, MagicMock

import discord
import pytest

from src.application.dto import JOIN_RESULT_RUNTIME_SHUTTING_DOWN
from src.application.voice_channel_use_cases import JoinVoiceChannelUseCase
from src.core.entities import AudioFile, AudioQueueItem, TTSRequest
from src.core.exceptions import RuntimeShuttingDownError, VoiceConnectionError, VoicePermissionError
from src.infrastructure.audio_queue import RedisAudioQueue
from src.infrastructure.discord import voice_channel as voice_channel_module
from src.infrastructure.discord.voice_channel import DiscordVoiceChannel

SHUTDOWN_MESSAGE = "cannot schedule new futures after interpreter shutdown"


def _discord_channel(*, connect_error: BaseException) -> MagicMock:
    channel = MagicMock(spec=discord.VoiceChannel)
    channel.id = 11
    channel.name = "voice"
    channel.guild = MagicMock()
    channel.guild.id = 1
    channel.guild.voice_client = None
    channel.connect = AsyncMock(side_effect=connect_error)
    return channel


def _forbidden() -> discord.Forbidden:
    return discord.Forbidden(MagicMock(status=403, reason="Forbidden"), "Missing Permissions")


def _playing_channel(monkeypatch) -> tuple[DiscordVoiceChannel, MagicMock]:
    """Return an already connected channel and its fake voice client, with FFmpeg stubbed."""
    monkeypatch.setattr(voice_channel_module, "resolve_ffmpeg_executable", lambda: "ffmpeg")
    monkeypatch.setattr(voice_channel_module.discord, "FFmpegPCMAudio", MagicMock())
    discord_channel = _discord_channel(connect_error=AssertionError("must not reconnect"))
    voice_client = MagicMock()
    voice_client.channel = discord_channel
    voice_client.is_connected.return_value = True
    voice_client.is_playing.return_value = False
    discord_channel.guild.voice_client = voice_client
    return DiscordVoiceChannel(discord_channel, idle_disconnect_timeout_seconds=0), voice_client


CONNECT_FAILURES = [
    pytest.param(TimeoutError(), VoiceConnectionError, id="timeout"),
    pytest.param(RuntimeError("DAVE protocol rejected"), VoiceConnectionError, id="gateway"),
    pytest.param(_forbidden(), VoicePermissionError, id="forbidden"),
    pytest.param(RuntimeError(SHUTDOWN_MESSAGE), RuntimeShuttingDownError, id="shutdown"),
]


@pytest.mark.asyncio
class TestVoiceChannelErrors:
    @pytest.mark.parametrize(("raised", "expected"), CONNECT_FAILURES)
    async def test_connect_failure_is_typed(self, raised, expected):
        channel = DiscordVoiceChannel(_discord_channel(connect_error=raised))

        with pytest.raises(expected) as caught:
            await channel.connect()

        assert caught.value.__cause__ is raised

    @pytest.mark.parametrize(("raised", "expected"), CONNECT_FAILURES)
    async def test_failed_reconnect_before_playback_keeps_the_type(self, raised, expected):
        channel = DiscordVoiceChannel(_discord_channel(connect_error=raised))

        with pytest.raises(expected):
            await channel.play_audio(AudioFile(path="unused.mp3"))

    async def test_connection_dropped_before_play_is_a_connection_error(self, monkeypatch):
        channel, voice_client = _playing_channel(monkeypatch)
        # Connected on the first check, gone by the time play() is refused.
        voice_client.is_connected.side_effect = [True, False]
        voice_client.play.side_effect = discord.ClientException("Not connected to voice.")

        with pytest.raises(VoiceConnectionError):
            await channel.play_audio(AudioFile(path="unused.mp3"))

    @pytest.mark.parametrize(
        ("callback_error", "still_connected", "expected"),
        [
            pytest.param(
                discord.ConnectionClosed(MagicMock(), shard_id=None, code=4017),
                True,
                VoiceConnectionError,
                id="gateway-closed",
            ),
            pytest.param(OSError("broken pipe"), False, VoiceConnectionError, id="disconnected"),
            pytest.param(OSError("bad audio stream"), True, RuntimeError, id="player-error"),
        ],
    )
    async def test_playback_callback_error_is_classified(self, monkeypatch, callback_error, still_connected, expected):
        channel, voice_client = _playing_channel(monkeypatch)

        def fail_during_playback(source, *, after):
            voice_client.is_connected.return_value = still_connected
            after(callback_error)

        voice_client.play.side_effect = fail_during_playback

        with pytest.raises(RuntimeError, match="Audio playback error") as caught:
            await channel.play_audio(AudioFile(path="unused.mp3"))

        assert type(caught.value) is expected

    async def test_play_refused_while_still_connected_is_not_a_connection_error(self, monkeypatch):
        channel, voice_client = _playing_channel(monkeypatch)
        refusal = discord.ClientException("Already playing audio.")
        voice_client.play.side_effect = refusal

        with pytest.raises(discord.ClientException) as caught:
            await channel.play_audio(AudioFile(path="unused.mp3"))

        assert caught.value is refusal

    async def test_join_reports_shutdown_as_its_own_code(self):
        channel = DiscordVoiceChannel(_discord_channel(connect_error=RuntimeError(SHUTDOWN_MESSAGE)))
        repository = MagicMock()
        repository.find_by_member_id = AsyncMock(return_value=channel)

        result = await JoinVoiceChannelUseCase(repository).execute(guild_id=1, member_id=2)

        assert result.code == JOIN_RESULT_RUNTIME_SHUTTING_DOWN


@pytest.mark.asyncio
class TestRedisQueueShutdownErrors:
    async def test_wrapped_shutdown_error_is_typed(self):
        async def fail(*args, **kwargs):
            try:
                raise RuntimeError(SHUTDOWN_MESSAGE)
            except RuntimeError as exc:
                raise ConnectionError("Error connecting to Redis") from exc

        redis = MagicMock()
        redis.llen = fail
        queue = RedisAudioQueue(redis)

        with pytest.raises(RuntimeShuttingDownError):
            await queue.enqueue(AudioQueueItem(request=TTSRequest(text="x", guild_id=1, member_id=2)))

    async def test_other_backend_errors_propagate_unchanged(self):
        redis = MagicMock()
        redis.get = AsyncMock(side_effect=ConnectionError("refused"))

        with pytest.raises(ConnectionError, match="refused"):
            await RedisAudioQueue(redis).is_guild_processing(1)
