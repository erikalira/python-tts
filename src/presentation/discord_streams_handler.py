"""The `/streams` command group."""

from __future__ import annotations

import logging
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import discord
from discord.app_commands import Choice

from src.application.stream_notifications import (
    AddStreamer,
    AddStreamerStatus,
    ConfigureStreamsChannel,
    ListStreamers,
    RemoveStreamer,
    RemoveStreamerStatus,
)
from src.presentation.discord_i18n import DiscordMessageCatalog, escape_user_text
from src.presentation.discord_permissions import can_manage_guild

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StreamCommandUseCases:
    """The use cases behind `/streams`; absent when Twitch credentials are not configured."""

    configure_channel: ConfigureStreamsChannel
    add_streamer: AddStreamer
    remove_streamer: RemoveStreamer
    list_streamers: ListStreamers


# Announcements need these in the target channel. Deleting the bot's own messages needs none.
_REQUIRED_ANNOUNCEMENT_PERMISSIONS = ("view_channel", "send_messages", "embed_links")
_DEFAULT_ANNOUNCEMENT_CHANNEL_NAME = "streams"

_ADD_FAILURE_KEYS = {
    AddStreamerStatus.NOT_FOUND: "streams.add.not_found",
    AddStreamerStatus.UNSUPPORTED_PLATFORM: "streams.unsupported_platform",
    AddStreamerStatus.INVALID_INPUT: "streams.invalid_input",
    AddStreamerStatus.UNAVAILABLE: "streams.unavailable",
}
_AUTOCOMPLETE_LIMIT = 25
_CHOICE_LIMIT = 100  # Discord caps choice names and values at 100 characters
_CHOICE_PLATFORM = re.compile(r"[a-z0-9_]+")
_CHOICE_CHANNEL_ID = re.compile(r"[A-Za-z0-9_\-]+")


@dataclass(frozen=True)
class StreamChoice:
    """A registration picked in `/streams remove`: the stored identity, not a name."""

    platform: str
    platform_channel_id: str

    def encode(self) -> str:
        return f"{self.platform}:{self.platform_channel_id}"

    @classmethod
    def parse(cls, value: str) -> StreamChoice | None:
        """Parse an autocomplete value; anything else a user typed yields None."""
        platform, separator, channel_id = (value or "").strip().partition(":")
        if not (_CHOICE_PLATFORM.fullmatch(platform) and separator and _CHOICE_CHANNEL_ID.fullmatch(channel_id)):
            return None
        return cls(platform, channel_id)


class DiscordStreamsCommandHandler:
    """Handle the `/streams` command group."""

    def __init__(self, use_cases: StreamCommandUseCases | None) -> None:
        self._use_cases = use_cases
        self._messages = DiscordMessageCatalog()

    async def handle_set_channel(
        self,
        interaction: discord.Interaction,
        channel: discord.abc.GuildChannel | None,
        locale: str,
    ) -> None:
        use_cases = await self._admit(interaction, locale, requires_manage_guild=True)
        if use_cases is None or interaction.guild is None:
            return

        if channel is None:
            channel = discord.utils.get(interaction.guild.text_channels, name=_DEFAULT_ANNOUNCEMENT_CHANNEL_NAME)
            if channel is None:
                await interaction.response.send_message(
                    self._messages.text("streams.channel.choose", locale), ephemeral=True
                )
                return
        if not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                self._messages.text("streams.channel.invalid", locale), ephemeral=True
            )
            return

        me = interaction.guild.me
        if me is not None:
            permissions = channel.permissions_for(me)
            missing = [name for name in _REQUIRED_ANNOUNCEMENT_PERMISSIONS if not getattr(permissions, name, False)]
            if missing:
                await interaction.response.send_message(
                    self._messages.text(
                        "streams.channel.missing_permissions",
                        locale,
                        channel=channel.mention,
                        permissions=", ".join(f"`{name}`" for name in missing),
                    ),
                    ephemeral=True,
                )
                return

        guild_id = interaction.guild.id
        target = channel

        async def action() -> str:
            await use_cases.configure_channel.execute(guild_id, target.id)
            return self._messages.text("streams.channel.set", locale, channel=target.mention)

        await self._run(interaction, locale, action)

    async def handle_add(self, interaction: discord.Interaction, streamer: str, locale: str) -> None:
        use_cases = await self._admit(interaction, locale, requires_manage_guild=True)
        if use_cases is None or interaction.guild is None:
            return
        guild_id, user_id = interaction.guild.id, interaction.user.id

        async def action() -> str:
            result = await use_cases.add_streamer.execute(guild_id, user_id, streamer)
            if result.status is AddStreamerStatus.ADDED and result.ref is not None:
                return self._messages.text(
                    "streams.add.ok",
                    locale,
                    name=escape_user_text(result.ref.display_name),
                    platform=result.ref.platform,
                )
            if result.status is AddStreamerStatus.ALREADY_REGISTERED and result.ref is not None:
                return self._messages.text(
                    "streams.add.already_registered", locale, name=escape_user_text(result.ref.display_name)
                )
            if result.status is AddStreamerStatus.LIMIT_REACHED:
                return self._messages.text("streams.add.limit_reached", locale, limit=result.limit)
            return self._messages.text(_ADD_FAILURE_KEYS.get(result.status, "streams.error"), locale)

        await self._run(interaction, locale, action)

    async def handle_remove(self, interaction: discord.Interaction, streamer: str, locale: str) -> None:
        use_cases = await self._admit(interaction, locale, requires_manage_guild=True)
        if use_cases is None or interaction.guild is None:
            return
        guild_id = interaction.guild.id
        choice = StreamChoice.parse(streamer)

        async def action() -> str:
            if choice is None:  # typed text that is not an autocomplete value
                return self._messages.text("streams.remove.not_registered", locale)
            result = await use_cases.remove_streamer.execute(guild_id, choice.platform, choice.platform_channel_id)
            if result.status is RemoveStreamerStatus.REMOVED and result.ref is not None:
                key = "streams.remove.ok_deleted" if result.announcement_deleted else "streams.remove.ok"
                return self._messages.text(key, locale, name=escape_user_text(result.ref.display_name))
            return self._messages.text("streams.remove.not_registered", locale)

        await self._run(interaction, locale, action)

    async def autocomplete_registrations(self, interaction: discord.Interaction, current: str) -> list[Choice[str]]:
        """Offer this server's registrations for `/streams remove`; never another server's."""
        if self._use_cases is None or not interaction.guild:
            return []
        try:
            listing = await self._use_cases.list_streamers.execute(interaction.guild.id)
        except Exception as exc:
            # Class name only: the message of a storage error can echo connection details.
            logger.error("[STREAMS] Autocomplete failed for guild %s: %s", interaction.guild.id, type(exc).__name__)
            return []
        needle = (current or "").strip().lower()
        choices: list[Choice[str]] = []
        for sub in listing.subscriptions:
            if needle and needle not in sub.display_name.lower():
                continue
            value = StreamChoice(sub.platform, sub.platform_channel_id).encode()
            if len(value) > _CHOICE_LIMIT:
                continue
            choices.append(Choice(name=f"{sub.display_name} ({sub.platform})"[:_CHOICE_LIMIT], value=value))
            if len(choices) == _AUTOCOMPLETE_LIMIT:
                break
        return choices

    async def handle_list(self, interaction: discord.Interaction, locale: str) -> None:
        use_cases = await self._admit(interaction, locale, requires_manage_guild=False)
        if use_cases is None or interaction.guild is None:
            return
        try:
            listing = await use_cases.list_streamers.execute(interaction.guild.id)
        except Exception as exc:
            logger.error("[STREAMS] Error listing streamers for guild %s: %s", interaction.guild.id, type(exc).__name__)
            await interaction.response.send_message(self._messages.text("streams.error", locale), ephemeral=True)
            return

        embed = discord.Embed(title=self._messages.text("streams.list.title", locale), color=discord.Color.purple())
        embed.add_field(
            name=self._messages.text("streams.list.channel", locale),
            value=(
                f"<#{listing.announcement_channel_id}>"
                if listing.announcement_channel_id is not None
                else self._messages.text("streams.list.channel_unset", locale)
            ),
            inline=False,
        )
        if listing.subscriptions:
            lines = [
                self._messages.text(
                    "streams.list.live" if sub.is_announced else "streams.list.idle",
                    locale,
                    name=escape_user_text(sub.display_name),
                    platform=sub.platform,
                )
                for sub in listing.subscriptions
            ]
            embed.description = "\n".join(lines)[:4000]
        else:
            embed.description = self._messages.text("streams.list.empty", locale)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    async def _admit(
        self,
        interaction: discord.Interaction,
        locale: str,
        *,
        requires_manage_guild: bool,
    ) -> StreamCommandUseCases | None:
        """Common gate: server only, then permission, then feature enabled. None means a reply was sent."""
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return None
        if requires_manage_guild and not can_manage_guild(interaction):
            await interaction.response.send_message(self._messages.text("streams.permission", locale), ephemeral=True)
            return None
        if self._use_cases is None:
            await interaction.response.send_message(
                self._messages.text("streams.not_configured", locale), ephemeral=True
            )
            return None
        return self._use_cases

    async def _run(self, interaction: discord.Interaction, locale: str, action: Callable[[], Awaitable[str]]) -> None:
        """Defer (platform calls can exceed Discord's 3 s window), run, and reply with the text."""
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            content = await action()
        except Exception as exc:
            logger.error(
                "[STREAMS] Command failed in guild %s: %s",
                interaction.guild.id if interaction.guild else None,
                type(exc).__name__,
            )
            content = self._messages.text("streams.error", locale)
        await interaction.edit_original_response(content=content)
