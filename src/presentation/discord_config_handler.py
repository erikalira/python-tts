"""The `/config` and `/config-reset` command flows."""

from __future__ import annotations

import logging

import discord

from src.application.dto import ConfigureTTSResult
from src.application.tts_config_use_case import ConfigureTTSUseCase
from src.application.tts_voice_catalog import TTSCatalog
from src.presentation.discord_config_embeds import BaseConfigEmbedBuilder
from src.presentation.discord_i18n import DEFAULT_LOCALE

logger = logging.getLogger(__name__)


class DiscordConfigCommandHandler(BaseConfigEmbedBuilder):
    """Handle the `/config` command flow and embed construction."""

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

        guild_id = interaction.guild.id
        user_id = interaction.user.id if interaction.user else None
        logger.info(
            "[CONFIG] User %s in guild %s updating personal config: voice=%s",
            interaction.user.id,
            guild_id,
            voice,
        )

        if voice is None:
            result = await self._config_use_case.get_config_async(guild_id, user_id=user_id)
            if not result.success:
                await interaction.response.send_message(
                    self._config_presenter.build_error_message(result, locale), ephemeral=True
                )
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
                await interaction.edit_original_response(
                    content=self._config_presenter.build_error_message(result, locale)
                )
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
                await interaction.edit_original_response(
                    content=self._config_presenter.build_error_message(result, locale)
                )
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
