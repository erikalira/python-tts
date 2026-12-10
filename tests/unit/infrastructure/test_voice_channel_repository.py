"""Tests for the real Discord voice channel repository against a faked client."""

from unittest.mock import MagicMock

import discord
import pytest

from src.infrastructure.discord.voice_channel import DiscordVoiceChannelRepository


def _voice_channel(channel_id: int, guild: MagicMock) -> MagicMock:
    channel = MagicMock(spec=discord.VoiceChannel)
    channel.id = channel_id
    channel.guild = guild
    return channel


def _guild(guild_id: int, *, connected_channel_index: int | None) -> MagicMock:
    guild = MagicMock()
    guild.id = guild_id
    guild.voice_channels = [_voice_channel(guild_id * 10 + 1, guild), _voice_channel(guild_id * 10 + 2, guild)]
    guild.voice_client = None
    if connected_channel_index is not None:
        guild.voice_client = MagicMock()
        guild.voice_client.is_connected.return_value = True
        guild.voice_client.channel = guild.voice_channels[connected_channel_index]
    return guild


def _repository(*guilds: MagicMock) -> DiscordVoiceChannelRepository:
    client = MagicMock()
    client.guilds = list(guilds)
    client.get_guild.side_effect = {guild.id: guild for guild in guilds}.get
    return DiscordVoiceChannelRepository(client)


@pytest.mark.asyncio
class TestFindByGuildId:
    async def test_returns_the_channel_the_bot_is_in_when_it_is_not_the_first(self):
        repository = _repository(_guild(1, connected_channel_index=1))

        channel = await repository.find_by_guild_id(1)

        assert channel is not None
        assert channel.get_channel_id() == 12
        assert channel.is_connected() is True

    async def test_returns_none_when_the_guild_has_no_connection(self):
        repository = _repository(_guild(1, connected_channel_index=None), _guild(2, connected_channel_index=0))

        assert await repository.find_by_guild_id(1) is None

    @pytest.mark.parametrize("guild_id", [None, 999])
    async def test_never_falls_back_to_another_guild(self, guild_id):
        repository = _repository(_guild(2, connected_channel_index=0))

        assert await repository.find_by_guild_id(guild_id) is None
