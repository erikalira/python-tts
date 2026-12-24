"""Focused handlers for Discord bot command flows."""

from __future__ import annotations

import logging
import platform
import re
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import discord
from discord.app_commands import Choice

from src.application.community_voices import CommunityVoiceDirectory, NoCommunityVoiceDirectory
from src.application.dto import ConfigureTTSResult, TTSConfigurationData
from src.application.premium_subscription import (
    PremiumLinkKind,
    PremiumSubscriptionService,
    SubscriptionProviderError,
)
from src.application.rate_limiting import RateLimiter, RateLimitRequest
from src.application.speech_quota import SpeechQuotaService
from src.application.stream_notifications import (
    AddStreamer,
    AddStreamerStatus,
    ConfigureStreamsChannel,
    ListStreamers,
    RemoveStreamer,
    RemoveStreamerStatus,
)
from src.application.tts_config_use_case import ConfigureTTSUseCase
from src.application.tts_voice_catalog import TTSCatalog
from src.application.voice_runtime import VoiceRuntimeStatus
from src.core.entities import normalize_fish_audio_reference_id
from src.presentation.discord_i18n import DEFAULT_LOCALE, DiscordMessageCatalog, escape_user_text

logger = logging.getLogger(__name__)
_EMBED_FIELD_VALUE_LIMIT = 1024


def _shorten(text: str, limit: int) -> str:
    """Cut ``text`` to ``limit`` characters, marking the cut with an ellipsis."""
    return text if len(text) <= limit else text[: limit - 1] + "…"


@dataclass(frozen=True)
class _VoiceSelection:
    """A resolved voice choice, from the catalog or supplied by the user."""

    engine: str
    voice_id: str
    language: str | None = None
    """None leaves the stored language untouched.

    Fish Audio ignores language entirely - the voice model determines it - so
    overwriting the stored value would imply control the provider does not offer.
    """


class _BaseConfigEmbedBuilder:
    def __init__(self, tts_catalog: TTSCatalog, community_voices: CommunityVoiceDirectory | None = None) -> None:
        self._tts_catalog = tts_catalog
        self._community_voices: CommunityVoiceDirectory = community_voices or NoCommunityVoiceDirectory()
        self._messages = DiscordMessageCatalog()

    def _resolve_voice_selection(self, voice: str) -> _VoiceSelection | None:
        """Resolve the `voice` option into a concrete engine and voice.

        A catalog key selects a curated voice. Anything that is not a catalog
        key but has the shape of a Fish Audio reference_id is taken as one:
        Fish voices are account-scoped and community-authored, so the
        application ships no catalog for them and the user supplies the id.
        """
        option = self._tts_catalog.get_voice_option(voice)
        if option is not None:
            return _VoiceSelection(
                engine=option.engine,
                voice_id=option.voice_id,
                language=option.language,
            )

        supplied_reference_id = normalize_fish_audio_reference_id(voice)
        if supplied_reference_id is not None:
            return _VoiceSelection(engine="fish-audio", voice_id=supplied_reference_id)

        return None

    def _resolve_voice_name(self, config: TTSConfigurationData) -> str:
        resolved_voice = self._tts_catalog.find_voice_option(
            engine=config.engine,
            language=config.language,
            voice_id=config.voice_id,
        )
        return (
            resolved_voice.label if resolved_voice else self._build_fallback_voice_label(config.engine, config.voice_id)
        )

    def _build_fallback_voice_label(self, engine: str, voice_id: str) -> str:
        if engine == "gtts":
            return f"Google TTS - {voice_id}"
        if engine == "edge-tts":
            return f"Edge TTS - {voice_id}"
        if engine == "fish-audio":
            community_voice = self._community_voices.cached_voice(voice_id)
            if community_voice is not None:
                return f"Fish Audio - {escape_user_text(_shorten(community_voice.title, 80))}"
            return f"Fish Audio - {voice_id}"
        return f"R.E.P.O. - {voice_id}"

    def _add_voice_resolution_field(self, embed: discord.Embed, engine: str, voice_id: str, locale: str) -> None:
        message = self._voice_resolution_text(engine, voice_id, locale)
        # Shown under every engine, not only Fish: the point is that someone on
        # a curated voice learns the community library exists at all.
        if self._community_voices.is_available:
            message = f"{message}\n{self._messages.text('voice_resolution.fish.discover', locale)}"
        embed.add_field(
            name=self._messages.text("voice_resolution.name", locale),
            value=_shorten(message, _EMBED_FIELD_VALUE_LIMIT),
            inline=False,
        )

    def _voice_resolution_text(self, engine: str, voice_id: str, locale: str) -> str:
        if engine == "gtts":
            return self._messages.text("voice_resolution.gtts", locale)
        if engine == "edge-tts":
            return self._messages.text("voice_resolution.edge", locale, voice_id=voice_id)
        # Fish Audio voices are remote and user-supplied, so there is no local
        # catalog to check against: falling through would reach the pyttsx3
        # branch and report a Windows voice lookup for a remote reference_id.
        if engine == "fish-audio":
            return self._fish_voice_resolution_text(voice_id, locale)
        if self._tts_catalog.is_voice_available(engine=engine, voice_id=voice_id):
            return self._messages.text("voice_resolution.pyttsx3.found", locale, voice_id=voice_id)
        return self._messages.text("voice_resolution.pyttsx3.missing", locale, voice_id=voice_id)

    def _fish_voice_resolution_text(self, voice_id: str, locale: str) -> str:
        text = self._messages.text("voice_resolution.fish", locale, voice_id=voice_id)
        community_voice = self._community_voices.cached_voice(voice_id)
        if community_voice is not None and community_voice.author:
            # Community metadata is third-party text: escaped so a crafted
            # title or nickname cannot inject markdown or masked links.
            text = (
                self._messages.text(
                    "voice_resolution.fish.author",
                    locale,
                    title=escape_user_text(_shorten(community_voice.title, 80)),
                    author=escape_user_text(_shorten(community_voice.author, 40)),
                )
                + " "
                + text
            )
        return text

    def _scope_label(self, scope: str | None, locale: str) -> str:
        if scope == "user":
            return self._messages.text("config.scope.user", locale)
        if scope == "guild":
            return self._messages.text("config.scope.guild", locale)
        return self._messages.text("config.scope.global", locale)

    def _require_config(self, result: ConfigureTTSResult) -> TTSConfigurationData:
        if result.config is None:
            raise ValueError("ConfigureTTSResult.config is required for config embeds")
        return result.config


class DiscordConfigCommandHandler(_BaseConfigEmbedBuilder):
    """Handle the `/config` command flow and embed construction."""

    def __init__(
        self,
        config_use_case: ConfigureTTSUseCase,
        tts_catalog: TTSCatalog,
        community_voices: CommunityVoiceDirectory | None = None,
    ) -> None:
        super().__init__(tts_catalog, community_voices)
        self._config_use_case = config_use_case

    async def handle(
        self,
        interaction: discord.Interaction,
        voice: str | None,
        locale: str,
    ) -> None:
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return

        guild_id = interaction.guild.id
        user_id = interaction.user.id if interaction.user else None
        logger.info(
            "[CONFIG] User %s in guild %s updating personal config: voice=%s",
            interaction.user.id,
            guild_id,
            voice,
        )

        if voice is None:
            result = self._config_use_case.get_config(guild_id, user_id=user_id)
            if not result.success:
                await interaction.response.send_message(f"❌ {result.message}", ephemeral=True)
                return

            await interaction.response.send_message(
                embed=self._build_current_config_embed(interaction.guild.name, guild_id, result, locale),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            selected_voice = self._resolve_voice_selection(voice)
            if selected_voice is None:
                await interaction.edit_original_response(content=self._messages.text("error.invalid_voice", locale))
                return

            result = await self._config_use_case.update_config_async(
                guild_id=guild_id,
                user_id=user_id,
                engine=selected_voice.engine,
                language=selected_voice.language,
                voice_id=selected_voice.voice_id,
            )
            if not result.success:
                await interaction.edit_original_response(content=f"❌ {result.message}")
                return

            await interaction.edit_original_response(
                embed=self._build_updated_config_embed(interaction.guild.name, guild_id, result, locale)
            )
        except Exception as exc:
            logger.error("[CONFIG] Error updating config for guild %s: %s", guild_id, exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("config.update_error", locale))

    async def handle_reset(self, interaction: discord.Interaction, locale: str) -> None:
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return

        guild_id = interaction.guild.id
        user_id = interaction.user.id if interaction.user else None
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            result = await self._config_use_case.reset_config_async(guild_id, user_id=user_id)
            if not result.success:
                await interaction.edit_original_response(content=f"❌ {result.message}")
                return
            await interaction.edit_original_response(
                embed=self._build_reset_config_embed(interaction.guild.name, guild_id, result, locale)
            )
        except Exception as exc:
            logger.error("[CONFIG] Error resetting personal config for guild %s: %s", guild_id, exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("config.reset_error", locale))

    def _build_current_config_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("config.title.current", locale),
            description=self._messages.text("config.description.current", locale, guild_name=guild_name),
            color=discord.Color.blue(),
        )
        embed.add_field(name=self._messages.text("config.field.voice", locale), value=voice_name, inline=True)
        embed.add_field(name=self._messages.text("config.field.rate", locale), value=str(config.rate), inline=True)
        embed.add_field(
            name=self._messages.text("config.field.scope", locale),
            value=self._messages.text("config.scope.personal", locale),
            inline=False,
        )
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed

    def _build_updated_config_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("config.title.updated", locale),
            description=self._messages.text("config.description.updated", locale, guild_name=guild_name),
            color=discord.Color.green(),
        )
        embed.add_field(name=self._messages.text("config.field.voice", locale), value=voice_name, inline=True)
        embed.add_field(
            name=self._messages.text("config.field.scope", locale),
            value=self._messages.text("config.scope.saved", locale),
            inline=False,
        )
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed

    def _build_reset_config_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("config.title.reset", locale),
            description=self._messages.text("config.description.reset", locale, guild_name=guild_name),
            color=discord.Color.orange(),
        )
        embed.add_field(name=self._messages.text("config.field.active_voice", locale), value=voice_name, inline=True)
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed


class DiscordServerConfigCommandHandler(_BaseConfigEmbedBuilder):
    """Handle the `/server-config` command flow for guild defaults."""

    def __init__(
        self,
        config_use_case: ConfigureTTSUseCase,
        tts_catalog: TTSCatalog,
        community_voices: CommunityVoiceDirectory | None = None,
    ) -> None:
        super().__init__(tts_catalog, community_voices)
        self._config_use_case = config_use_case

    async def handle(
        self,
        interaction: discord.Interaction,
        voice: str | None,
        locale: str,
    ) -> None:
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return

        if not self._can_manage_guild(interaction):
            await interaction.response.send_message(
                self._messages.text("server_config.permission.update", locale),
                ephemeral=True,
            )
            return

        guild_id = interaction.guild.id

        if voice is None:
            result = self._config_use_case.get_config(guild_id)
            if not result.success:
                await interaction.response.send_message(f"❌ {result.message}", ephemeral=True)
                return

            await interaction.response.send_message(
                embed=self._build_server_config_embed(interaction.guild.name, guild_id, result, locale),
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            selected_voice = self._resolve_voice_selection(voice)
            if selected_voice is None:
                await interaction.edit_original_response(content=self._messages.text("error.invalid_voice", locale))
                return

            result = await self._config_use_case.update_config_async(
                guild_id=guild_id,
                engine=selected_voice.engine,
                language=selected_voice.language,
                voice_id=selected_voice.voice_id,
            )
            if not result.success:
                await interaction.edit_original_response(content=f"❌ {result.message}")
                return

            await interaction.edit_original_response(
                embed=self._build_server_config_updated_embed(interaction.guild.name, guild_id, result, locale)
            )
        except Exception as exc:
            logger.error("[SERVER_CONFIG] Error updating config for guild %s: %s", guild_id, exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("server_config.update_error", locale))

    async def handle_reset(self, interaction: discord.Interaction, locale: str) -> None:
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return

        if not self._can_manage_guild(interaction):
            await interaction.response.send_message(
                self._messages.text("server_config.permission.reset", locale),
                ephemeral=True,
            )
            return

        guild_id = interaction.guild.id
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            result = await self._config_use_case.reset_config_async(guild_id)
            if not result.success:
                await interaction.edit_original_response(content=f"❌ {result.message}")
                return
            await interaction.edit_original_response(
                embed=self._build_server_reset_embed(interaction.guild.name, guild_id, result, locale)
            )
        except Exception as exc:
            logger.error("[SERVER_CONFIG] Error resetting config for guild %s: %s", guild_id, exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("server_config.reset_error", locale))

    def _can_manage_guild(self, interaction: discord.Interaction) -> bool:
        permissions = getattr(getattr(interaction, "user", None), "guild_permissions", None)
        return bool(getattr(permissions, "manage_guild", False))

    def _build_server_config_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("server_config.title.current", locale),
            description=self._messages.text("server_config.description.current", locale, guild_name=guild_name),
            color=discord.Color.blurple(),
        )
        embed.add_field(name=self._messages.text("config.field.voice", locale), value=voice_name, inline=True)
        embed.add_field(name=self._messages.text("config.field.rate", locale), value=str(config.rate), inline=True)
        embed.add_field(
            name=self._messages.text("config.field.scope", locale),
            value=self._messages.text("config.scope.guild", locale),
            inline=False,
        )
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed

    def _build_server_config_updated_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("server_config.title.updated", locale),
            description=self._messages.text("server_config.description.updated", locale, guild_name=guild_name),
            color=discord.Color.green(),
        )
        embed.add_field(name=self._messages.text("config.field.voice", locale), value=voice_name, inline=True)
        embed.add_field(
            name=self._messages.text("config.field.scope", locale),
            value=self._messages.text("server_config.scope.saved", locale),
            inline=False,
        )
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed

    def _build_server_reset_embed(
        self,
        guild_name: str,
        guild_id: int,
        result: ConfigureTTSResult,
        locale: str = DEFAULT_LOCALE,
    ) -> discord.Embed:
        config = self._require_config(result)
        voice_name = self._resolve_voice_name(config)
        embed = discord.Embed(
            title=self._messages.text("server_config.title.reset", locale),
            description=self._messages.text("server_config.description.reset", locale, guild_name=guild_name),
            color=discord.Color.orange(),
        )
        embed.add_field(name=self._messages.text("config.field.active_voice", locale), value=voice_name, inline=True)
        embed.add_field(
            name=self._messages.text("config.field.effective_source", locale),
            value=self._scope_label(result.scope, locale),
            inline=False,
        )
        self._add_voice_resolution_field(embed, config.engine, config.voice_id, locale)
        embed.set_footer(text=self._messages.text("config.footer.guild", locale, guild_id=guild_id))
        return embed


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
        if requires_manage_guild and not self._can_manage_guild(interaction):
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

    def _can_manage_guild(self, interaction: discord.Interaction) -> bool:
        permissions = getattr(getattr(interaction, "user", None), "guild_permissions", None)
        return bool(getattr(permissions, "manage_guild", False))


@dataclass(frozen=True)
class PremiumCommandUseCases:
    """What `/premium` needs; absent when Stripe is not configured."""

    subscriptions: PremiumSubscriptionService
    quota: SpeechQuotaService


# One command per user in this window, across servers and subcommands. Not
# configurable: it bounds how often a user can make the bot call Stripe.
PREMIUM_COOLDOWN_SECONDS = 10.0


def _describe_failure(exc: Exception) -> str:
    """The error class and, for a provider failure, what identifies the request at the provider."""
    name = type(exc).__name__
    if not isinstance(exc, SubscriptionProviderError):
        return name
    return f"{name} status={exc.status} type={exc.error_type} code={exc.code} request={exc.request_id}"


class DiscordPremiumCommandHandler:
    """Handle `/premium`. Every reply is ephemeral and acts only on the invoking user."""

    def __init__(self, use_cases: PremiumCommandUseCases | None, rate_limiter: RateLimiter | None) -> None:
        if use_cases is not None and rate_limiter is None:
            raise ValueError("/premium needs a rate limiter: its cooldown cannot be turned off")
        self._use_cases = use_cases
        self._rate_limiter = rate_limiter
        self._messages = DiscordMessageCatalog()

    async def handle_status(self, interaction: discord.Interaction, locale: str) -> None:
        async def action(use_cases: PremiumCommandUseCases, user_id: int) -> str:
            status = await use_cases.quota.status(user_id)
            text = self._messages.text(
                "premium.status",
                locale,
                plan=self._messages.text(f"premium.plan.{'premium' if status.premium else 'free'}", locale),
                used=status.used_bytes,
                limit=status.limit_bytes,
                remaining=status.remaining_bytes,
                renews_on=status.renews_on.isoformat(),
            )
            if status.premium:
                return text
            return f"{text}\n{self._messages.text('premium.status.upsell', locale)}"

        await self._run(interaction, locale, action)

    async def handle_subscribe(self, interaction: discord.Interaction, locale: str) -> None:
        async def action(use_cases: PremiumCommandUseCases, user_id: int) -> str:
            link = await use_cases.subscriptions.subscribe(user_id)
            key = "premium.checkout" if link.kind is PremiumLinkKind.CHECKOUT else "premium.already_subscribed"
            return self._messages.text(key, locale, url=link.url)

        await self._run(interaction, locale, action)

    async def handle_manage(self, interaction: discord.Interaction, locale: str) -> None:
        async def action(use_cases: PremiumCommandUseCases, user_id: int) -> str:
            link = await use_cases.subscriptions.manage(user_id)
            if link.kind is PremiumLinkKind.NOT_SUBSCRIBED:
                return self._messages.text("premium.not_subscribed", locale)
            return self._messages.text("premium.manage", locale, url=link.url)

        await self._run(interaction, locale, action)

    async def _run(
        self,
        interaction: discord.Interaction,
        locale: str,
        action: Callable[[PremiumCommandUseCases, int], Awaitable[str]],
    ) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        if self._use_cases is None or self._rate_limiter is None:
            await interaction.edit_original_response(content=self._messages.text("premium.unavailable", locale))
            return

        user_id = interaction.user.id
        cooldown = self._rate_limiter.check(
            RateLimitRequest(scope=f"discord:premium:user:{user_id}", limit=1, window_seconds=PREMIUM_COOLDOWN_SECONDS)
        )
        if not cooldown.allowed:
            seconds = max(int(cooldown.retry_after_seconds or 0), 1)
            await interaction.edit_original_response(
                content=self._messages.text("rate_limit.with_retry", locale, seconds=seconds)
            )
            return

        try:
            content = await action(self._use_cases, user_id)
        except Exception as exc:
            # Never the message: provider and storage errors stay out of the reply,
            # and nothing that could carry a link or a key is logged.
            logger.error("[PREMIUM] Command failed for user %s: %s", user_id, _describe_failure(exc))
            content = self._messages.text("premium.error", locale)
        await interaction.edit_original_response(content=content)


class DiscordAboutCommandHandler:
    """Build and send the `/about` response."""

    def __init__(self) -> None:
        self._messages = DiscordMessageCatalog()

    async def handle(
        self,
        interaction: discord.Interaction,
        runtime_status: VoiceRuntimeStatus,
        locale: str,
    ) -> None:
        from src.__version__ import __author__, __description__, __version__

        embed = discord.Embed(
            title=self._messages.text("about.title", locale),
            description=__description__,
            color=discord.Color.blue(),
        )
        embed.add_field(name=self._messages.text("about.version", locale), value=f"`{__version__}`", inline=True)
        embed.add_field(name=self._messages.text("about.author", locale), value=__author__, inline=True)
        embed.add_field(
            name="FFmpeg",
            value=self._messages.text(
                "about.available" if runtime_status.ffmpeg_available else "about.not_found", locale
            ),
            inline=True,
        )
        embed.add_field(
            name="PyNaCl",
            value=self._messages.text(
                "about.installed" if runtime_status.pynacl_installed else "about.not_installed", locale
            ),
            inline=True,
        )
        embed.add_field(
            name="davey",
            value=self._messages.text(
                "about.installed" if runtime_status.davey_installed else "about.not_installed", locale
            ),
            inline=True,
        )
        embed.add_field(
            name=self._messages.text("about.commands", locale),
            value=self._messages.text("about.commands.value", locale),
            inline=False,
        )
        embed.set_footer(
            text=self._messages.text("about.footer", locale, system=platform.system(), release=platform.release())
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
