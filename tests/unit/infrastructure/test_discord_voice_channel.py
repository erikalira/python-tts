"""Error typing of the Discord voice channel adapter."""

from types import SimpleNamespace

import discord
import pytest

from src.core.entities import AudioFile
from src.core.exceptions import VoiceChannelError, VoiceConnectionError, VoicePermissionError
from src.infrastructure.discord import voice_channel as voice_channel_module
from src.infrastructure.discord.voice_channel import DiscordVoiceChannel

GUILD_ID = 789012
CHANNEL_ID = 123456


class FakeVoiceClient:
    def __init__(self, channel, *, connected=True):
        self.channel = channel
        self.connected = connected
        self.play_error: Exception | None = None
        self.callback_error: Exception | None = None
        self.drops_during_playback = False
        self.never_finishes = False
        self.stop_calls = 0

    def is_connected(self):
        return self.connected

    def is_playing(self):
        return False

    def play(self, source, *, after):
        del source
        if self.drops_during_playback:
            self.connected = False
        if self.play_error is not None:
            raise self.play_error
        if not self.never_finishes:
            after(self.callback_error)

    def stop(self):
        self.stop_calls += 1

    async def disconnect(self, *, force=False):
        del force
        self.connected = False
        self.channel.guild.voice_client = None


class FakeDiscordChannel:
    def __init__(self):
        self.id = CHANNEL_ID
        self.name = "Voice"
        self.guild = SimpleNamespace(id=GUILD_ID, name="Guild", voice_client=None)
        self.connect_error: Exception | None = None
        self.connects_as_disconnected = False

    async def connect(self, **kwargs):
        del kwargs
        if self.connect_error is not None:
            raise self.connect_error
        client = FakeVoiceClient(self, connected=not self.connects_as_disconnected)
        self.guild.voice_client = client
        return client


def forbidden_error() -> discord.Forbidden:
    return discord.Forbidden(SimpleNamespace(status=403, reason="Forbidden"), "Missing Permissions")


def fatal_close_error() -> discord.ConnectionClosed:
    return discord.ConnectionClosed(SimpleNamespace(close_code=4017), shard_id=None, code=4017)


@pytest.fixture(autouse=True)
def isolate_playback(monkeypatch):
    async def no_sleep(_seconds):
        return None

    monkeypatch.setattr(voice_channel_module.asyncio, "sleep", no_sleep)
    monkeypatch.setattr(voice_channel_module, "resolve_ffmpeg_executable", lambda: "ffmpeg")
    monkeypatch.setattr(voice_channel_module.discord, "FFmpegPCMAudio", lambda path, executable: object())


def build_adapter(channel: FakeDiscordChannel, **kwargs) -> DiscordVoiceChannel:
    return DiscordVoiceChannel(channel, idle_disconnect_timeout_seconds=0, **kwargs)


def connected_client(channel: FakeDiscordChannel) -> FakeVoiceClient:
    client = FakeVoiceClient(channel)
    channel.guild.voice_client = client
    return client


AUDIO = AudioFile(path="/tmp/mock_audio.wav")


@pytest.mark.asyncio
class TestDiscordVoiceChannelErrors:
    @pytest.mark.parametrize("cause", [TimeoutError(), fatal_close_error()], ids=["timeout", "fatal_close_code"])
    async def test_connect_failure_is_a_connection_error(self, cause):
        channel = FakeDiscordChannel()
        channel.connect_error = cause

        with pytest.raises(VoiceConnectionError) as raised:
            await build_adapter(channel).connect()

        assert str(raised.value) == f"Failed to connect to voice channel: {cause}"
        assert raised.value.__cause__ is cause

    async def test_forbidden_connect_is_a_permission_error(self):
        channel = FakeDiscordChannel()
        channel.connect_error = forbidden_error()

        with pytest.raises(VoicePermissionError, match="Failed to connect to voice channel: 403"):
            await build_adapter(channel).connect()

    async def test_failed_verification_is_a_connection_error(self):
        channel = FakeDiscordChannel()
        channel.connects_as_disconnected = True

        with pytest.raises(VoiceConnectionError, match="Connection verification failed"):
            await build_adapter(channel).connect()

    @pytest.mark.parametrize(
        ("cause", "expected_type"),
        [(TimeoutError(), VoiceConnectionError), (forbidden_error(), VoicePermissionError)],
        ids=["timeout", "forbidden"],
    )
    async def test_failed_reconnection_keeps_the_connect_error_type(self, cause, expected_type):
        channel = FakeDiscordChannel()
        channel.connect_error = cause

        with pytest.raises(expected_type, match=r"^Failed to reconnect to voice channel$"):
            await build_adapter(channel).play_audio(AUDIO)

    async def test_missing_voice_client_after_connecting_is_a_connection_error(self, monkeypatch):
        adapter = build_adapter(FakeDiscordChannel())

        async def connect_without_client():
            return None

        monkeypatch.setattr(adapter, "connect", connect_without_client)

        with pytest.raises(VoiceConnectionError, match="Voice client unavailable after connection"):
            await adapter.play_audio(AUDIO)

    async def test_client_error_after_disconnect_is_a_connection_error(self):
        channel = FakeDiscordChannel()
        client = connected_client(channel)
        client.drops_during_playback = True
        client.play_error = discord.ClientException("Not connected to voice.")

        with pytest.raises(VoiceConnectionError, match=r"Not connected to voice\."):
            await build_adapter(channel).play_audio(AUDIO)

    async def test_callback_error_after_disconnect_is_a_connection_error(self):
        channel = FakeDiscordChannel()
        client = connected_client(channel)
        client.drops_during_playback = True
        client.callback_error = OSError("socket closed")

        with pytest.raises(VoiceConnectionError, match="Audio playback error: socket closed"):
            await build_adapter(channel).play_audio(AUDIO)

    async def test_client_error_while_connected_propagates_unchanged(self):
        channel = FakeDiscordChannel()
        client = connected_client(channel)
        error = discord.ClientException("Already playing audio.")
        client.play_error = error

        with pytest.raises(discord.ClientException) as raised:
            await build_adapter(channel).play_audio(AUDIO)

        assert raised.value is error

    async def test_callback_error_while_connected_is_not_a_voice_error(self):
        channel = FakeDiscordChannel()
        connected_client(channel).callback_error = ValueError("bad frame")

        with pytest.raises(RuntimeError, match="Audio playback error: bad frame") as raised:
            await build_adapter(channel).play_audio(AUDIO)

        assert not isinstance(raised.value, VoiceChannelError)

    async def test_playback_timeout_stays_a_timeout_error(self):
        channel = FakeDiscordChannel()
        client = connected_client(channel)
        client.never_finishes = True
        client.drops_during_playback = True

        with pytest.raises(TimeoutError, match="Audio playback exceeded"):
            await build_adapter(channel, playback_timeout_seconds=0.01).play_audio(AUDIO)

        assert client.stop_calls == 1

    async def test_missing_ffmpeg_is_not_a_voice_error(self, monkeypatch):
        channel = FakeDiscordChannel()
        connected_client(channel)
        monkeypatch.setattr(voice_channel_module, "resolve_ffmpeg_executable", lambda: None)

        with pytest.raises(RuntimeError, match="FFmpeg executable not available") as raised:
            await build_adapter(channel).play_audio(AUDIO)

        assert not isinstance(raised.value, VoiceChannelError)


# pyright: reportArgumentType=false, reportAttributeAccessIssue=false
