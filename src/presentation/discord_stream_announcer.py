"""Discord announcer for live-stream notifications.

It lives in the presentation layer because the message text goes through the
Discord i18n catalog. It resolves the announcement locale on its own - guild
interface language, then the Discord guild locale, then ``en-US`` - so the
application layer never sees Discord locale data.
"""

from __future__ import annotations

import logging
from typing import Any

import discord

from src.application.interface_language_preferences import ConfigureInterfaceLanguageUseCase
from src.application.stream_notifications import (
    AnnounceFailure,
    AnnounceResult,
    DeleteOutcome,
    LiveStream,
)
from src.presentation.discord_i18n import DiscordLocaleResolver, DiscordMessageCatalog, escape_user_text

logger = logging.getLogger(__name__)

_LIVE_COLOR = 0x9146FF
_EMBED_TITLE_LIMIT = 256
_EMBED_DESCRIPTION_LIMIT = 4096


class DiscordStreamAnnouncer:
    """Post and delete announcement messages. Discord errors become typed results."""

    def __init__(
        self,
        client: discord.Client,
        interface_language_use_case: ConfigureInterfaceLanguageUseCase | None = None,
    ) -> None:
        self._client = client
        self._interface_language_use_case = interface_language_use_case
        self._locale_resolver = DiscordLocaleResolver()
        self._messages = DiscordMessageCatalog()

    async def post(self, guild_id: int, announcement_channel_id: int, stream: LiveStream) -> AnnounceResult:
        try:
            channel = await self._messageable_channel(announcement_channel_id)
        except discord.Forbidden:
            return AnnounceResult(failure=AnnounceFailure.FORBIDDEN)
        except discord.NotFound:
            return AnnounceResult(failure=AnnounceFailure.CHANNEL_MISSING)
        except discord.HTTPException as exc:
            logger.warning("[STREAMS] Could not load channel %s: %s", announcement_channel_id, exc.status)
            return AnnounceResult(failure=AnnounceFailure.FAILED)
        if channel is None:
            return AnnounceResult(failure=AnnounceFailure.CHANNEL_MISSING)

        embed = self._build_embed(stream, self._resolve_locale(guild_id))
        try:
            message = await channel.send(embed=embed, allowed_mentions=discord.AllowedMentions.none())
        except discord.Forbidden:
            return AnnounceResult(failure=AnnounceFailure.FORBIDDEN)
        except discord.NotFound:
            return AnnounceResult(failure=AnnounceFailure.CHANNEL_MISSING)
        except discord.HTTPException as exc:
            logger.warning("[STREAMS] Discord rejected the announcement: status=%s", exc.status)
            return AnnounceResult(failure=AnnounceFailure.FAILED)
        return AnnounceResult(message_id=message.id, channel_id=channel.id)

    async def delete(self, channel_id: int, message_id: int) -> DeleteOutcome:
        try:
            channel = await self._messageable_channel(channel_id)
        except discord.Forbidden:
            return DeleteOutcome.FORBIDDEN
        except discord.NotFound:
            return DeleteOutcome.ALREADY_GONE
        except discord.HTTPException as exc:
            logger.warning("[STREAMS] Could not load channel %s: %s", channel_id, exc.status)
            return DeleteOutcome.FAILED
        if channel is None:
            return DeleteOutcome.ALREADY_GONE  # the channel, and with it the message, no longer exists

        try:
            await channel.get_partial_message(message_id).delete()
        except discord.NotFound:
            return DeleteOutcome.ALREADY_GONE
        except discord.Forbidden:
            return DeleteOutcome.FORBIDDEN
        except discord.HTTPException as exc:
            logger.warning("[STREAMS] Could not delete message %s: status=%s", message_id, exc.status)
            return DeleteOutcome.FAILED
        return DeleteOutcome.DELETED

    async def _messageable_channel(self, channel_id: int) -> Any:
        """Return a channel that can hold messages, or None when it is not one."""
        channel = self._client.get_channel(channel_id)
        if channel is None:
            channel = await self._client.fetch_channel(channel_id)
        if isinstance(channel, discord.abc.Messageable) and hasattr(channel, "get_partial_message"):
            return channel
        return None

    def _resolve_locale(self, guild_id: int) -> str:
        guild_language = (
            self._interface_language_use_case.get_guild_language(guild_id)
            if self._interface_language_use_case is not None
            else None
        )
        guild = self._client.get_guild(guild_id)
        return self._locale_resolver.resolve_candidates(guild_language, getattr(guild, "preferred_locale", None))

    def _build_embed(self, stream: LiveStream, locale: str) -> discord.Embed:
        embed = discord.Embed(
            title=self._messages.text("streams.announce.title", locale, name=escape_user_text(stream.display_name))[
                :_EMBED_TITLE_LIMIT
            ],
            description=escape_user_text(stream.title)[:_EMBED_DESCRIPTION_LIMIT] or None,
            url=stream.url,
            color=_LIVE_COLOR,
        )
        if stream.category:
            embed.add_field(
                name=self._messages.text("streams.announce.category", locale),
                value=escape_user_text(stream.category)[:1024],
                inline=True,
            )
        embed.add_field(name=self._messages.text("streams.announce.watch", locale), value=stream.url, inline=True)
        if stream.started_at is not None:
            embed.timestamp = stream.started_at
        return embed
