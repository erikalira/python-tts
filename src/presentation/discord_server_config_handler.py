"""The `/server-config` and `/server-config-reset` command flows."""

from __future__ import annotations

import logging

import discord

from src.application.dto import ConfigureTTSResult
from src.application.tts_config_use_case import ConfigureTTSUseCase
from src.application.tts_voice_catalog import TTSCatalog
from src.presentation.discord_config_embeds import BaseConfigEmbedBuilder
from src.presentation.discord_i18n import DEFAULT_LOCALE
from src.presentation.discord_permissions import can_manage_guild

logger = logging.getLogger(__name__)


class DiscordServerConfigCommandHandler(BaseConfigEmbedBuilder):
    """Handle the `/server-config` command flow for guild defaults."""

    def __init__(self, config_use_case: ConfigureTTSUseCase, tts_catalog: TTSCatalog) -> None:
        super().__init__(tts_catalog)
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

        if not can_manage_guild(interaction):
            await interaction.response.send_message(
                self._messages.text("server_config.permission.update", locale),
                ephemeral=True,
            )
            return

        guild_id = interaction.guild.id

        if voice is None:
            result = await self._config_use_case.get_config_async(guild_id)
            if not result.success:
                await interaction.response.send_message(
                    self._config_presenter.build_error_message(result, locale), ephemeral=True
                )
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
                await interaction.edit_original_response(
                    content=self._config_presenter.build_error_message(result, locale)
                )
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

        if not can_manage_guild(interaction):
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
                await interaction.edit_original_response(
                    content=self._config_presenter.build_error_message(result, locale)
                )
                return
            await interaction.edit_original_response(
                embed=self._build_server_reset_embed(interaction.guild.name, guild_id, result, locale)
            )
        except Exception as exc:
            logger.error("[SERVER_CONFIG] Error resetting config for guild %s: %s", guild_id, exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("server_config.reset_error", locale))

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
