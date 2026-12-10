"""Discord bot commands."""

import logging
from collections.abc import Callable

import discord
from discord import app_commands

from src.application.discord_speak_request_builder import DiscordSpeakRequestBuilder
from src.application.dto import JOIN_RESULT_RUNTIME_SHUTTING_DOWN
from src.application.rate_limiting import RateLimiter
from src.application.tts_voice_catalog import TTSCatalog
from src.application.use_cases import (
    ConfigureInterfaceLanguageUseCase,
    ConfigureTTSUseCase,
    JoinVoiceChannelUseCase,
    LeaveVoiceChannelUseCase,
    SpeakTextUseCase,
)
from src.application.voice_runtime import VoiceRuntimeAvailability, VoiceRuntimeStatus
from src.presentation.discord_about_handler import DiscordAboutCommandHandler
from src.presentation.discord_config_handler import DiscordConfigCommandHandler
from src.presentation.discord_i18n import (
    DiscordCommandTranslator,
    DiscordLocaleResolver,
    DiscordMessageCatalog,
    command_text,
    normalize_discord_locale,
)
from src.presentation.discord_permissions import can_manage_guild
from src.presentation.discord_presenters import DiscordJoinPresenter, DiscordLeavePresenter
from src.presentation.discord_server_config_handler import DiscordServerConfigCommandHandler
from src.presentation.discord_speak_handler import DiscordSpeakCommandHandler
from src.presentation.discord_streams_handler import DiscordStreamsCommandHandler, StreamCommandUseCases
from src.presentation.discord_voice_runtime_log import log_voice_runtime_unavailable

logger = logging.getLogger(__name__)


class DiscordCommands:
    """Discord slash commands handler."""

    def __init__(
        self,
        tree: app_commands.CommandTree,
        speak_use_case: SpeakTextUseCase,
        config_use_case: ConfigureTTSUseCase,
        join_use_case: JoinVoiceChannelUseCase,
        leave_use_case: LeaveVoiceChannelUseCase,
        voice_runtime_availability: VoiceRuntimeAvailability,
        tts_catalog: TTSCatalog,
        runtime_context_provider: Callable[[], dict[str, str]] | None = None,
        rate_limiter: RateLimiter | None = None,
        rate_limit_max_requests: int = 0,
        rate_limit_window_seconds: float = 0,
        interface_language_use_case: ConfigureInterfaceLanguageUseCase | None = None,
        stream_use_cases: StreamCommandUseCases | None = None,
    ) -> None:
        self._tree = tree
        self._interface_language_use_case = interface_language_use_case
        self._join_use_case = join_use_case
        self._leave_use_case = leave_use_case
        self._voice_runtime_availability = voice_runtime_availability
        self._tts_catalog = tts_catalog
        self._locale_resolver = DiscordLocaleResolver()
        self._messages = DiscordMessageCatalog()
        self._join_presenter = DiscordJoinPresenter()
        self._leave_presenter = DiscordLeavePresenter()
        self._speak_handler = DiscordSpeakCommandHandler(
            speak_use_case=speak_use_case,
            request_builder=DiscordSpeakRequestBuilder(config_use_case, tts_catalog),
            voice_runtime_availability=voice_runtime_availability,
            runtime_context_provider=runtime_context_provider,
            rate_limiter=rate_limiter,
            rate_limit_max_requests=rate_limit_max_requests,
            rate_limit_window_seconds=rate_limit_window_seconds,
        )
        self._config_handler = DiscordConfigCommandHandler(config_use_case, tts_catalog)
        self._server_config_handler = DiscordServerConfigCommandHandler(config_use_case, tts_catalog)
        self._about_handler = DiscordAboutCommandHandler()
        self._streams_handler = DiscordStreamsCommandHandler(stream_use_cases)
        self._register_commands()

    def _register_commands(self) -> None:
        @self._tree.command(name="join", description=command_text("cmd.join.description"))
        async def join(interaction: discord.Interaction) -> None:
            await self._handle_join(interaction)

        @self._tree.command(name="leave", description=command_text("cmd.leave.description"))
        async def leave(interaction: discord.Interaction) -> None:
            await self._handle_leave(interaction)

        @self._tree.command(name="speak", description=command_text("cmd.speak.description"))
        @app_commands.describe(text=command_text("cmd.speak.text"), voice=command_text("cmd.speak.voice"))
        @app_commands.autocomplete(voice=self._autocomplete_voice)
        async def speak(interaction: discord.Interaction, text: str, voice: str | None = None) -> None:
            await self._handle_speak(interaction, text, voice)

        @self._tree.command(name="config", description=command_text("cmd.config.description"))
        @app_commands.describe(voice=command_text("cmd.config.voice"))
        @app_commands.autocomplete(voice=self._autocomplete_voice)
        async def config(interaction: discord.Interaction, voice: str | None = None) -> None:
            await self._handle_config(interaction, voice)

        @self._tree.command(name="config-reset", description=command_text("cmd.config_reset.description"))
        async def config_reset(interaction: discord.Interaction) -> None:
            await self._handle_config_reset(interaction)

        @self._tree.command(name="server-config", description=command_text("cmd.server_config.description"))
        @app_commands.describe(voice=command_text("cmd.server_config.voice"))
        @app_commands.autocomplete(voice=self._autocomplete_voice)
        async def server_config(interaction: discord.Interaction, voice: str | None = None) -> None:
            await self._handle_server_config(interaction, voice)

        @self._tree.command(name="server-config-reset", description=command_text("cmd.server_config_reset.description"))
        async def server_config_reset(interaction: discord.Interaction) -> None:
            await self._handle_server_config_reset(interaction)

        @self._tree.command(name="language", description=command_text("cmd.language.description"))
        @app_commands.describe(language=command_text("cmd.language.language"))
        @app_commands.choices(
            language=[
                app_commands.Choice(name="Automatic", value="auto"),
                app_commands.Choice(name="English", value="en-US"),
                app_commands.Choice(name="Portuguese (Brazil)", value="pt-BR"),
            ]
        )
        async def language(interaction: discord.Interaction, language: app_commands.Choice[str]) -> None:
            await self._handle_language(interaction, language.value)

        @self._tree.command(name="server-language", description=command_text("cmd.server_language.description"))
        @app_commands.describe(language=command_text("cmd.server_language.language"))
        @app_commands.choices(
            language=[
                app_commands.Choice(name="Automatic", value="auto"),
                app_commands.Choice(name="English", value="en-US"),
                app_commands.Choice(name="Portuguese (Brazil)", value="pt-BR"),
            ]
        )
        async def server_language(interaction: discord.Interaction, language: app_commands.Choice[str]) -> None:
            await self._handle_server_language(interaction, language.value)

        @self._tree.command(name="about", description=command_text("cmd.about.description"))
        async def about(interaction: discord.Interaction) -> None:
            await self._handle_about(interaction)

        self._register_streams_commands()

    def _register_streams_commands(self) -> None:
        """Register `/streams`. Always present; replies "not configured" when the feature is off."""
        streams = app_commands.Group(name="streams", description=command_text("cmd.streams.description"))

        # A native channel option cannot carry autocomplete (Discord only allows it on
        # string, integer and number options), so the `streams` suggestion is the
        # default used when the option is omitted.
        @streams.command(name="set-channel", description=command_text("cmd.streams.set_channel.description"))
        @app_commands.describe(channel=command_text("cmd.streams.channel"))
        async def streams_set_channel(
            interaction: discord.Interaction,
            channel: discord.TextChannel | None = None,
        ) -> None:
            await self._streams_handler.handle_set_channel(interaction, channel, self._resolve_locale(interaction))

        @streams.command(name="add", description=command_text("cmd.streams.add.description"))
        @app_commands.describe(streamer=command_text("cmd.streams.streamer"))
        async def streams_add(interaction: discord.Interaction, streamer: str) -> None:
            await self._streams_handler.handle_add(interaction, streamer, self._resolve_locale(interaction))

        @streams.command(name="remove", description=command_text("cmd.streams.remove.description"))
        @app_commands.describe(streamer=command_text("cmd.streams.remove_streamer"))
        @app_commands.autocomplete(streamer=self._streams_handler.autocomplete_registrations)
        async def streams_remove(interaction: discord.Interaction, streamer: str) -> None:
            await self._streams_handler.handle_remove(interaction, streamer, self._resolve_locale(interaction))

        @streams.command(name="list", description=command_text("cmd.streams.list.description"))
        async def streams_list(interaction: discord.Interaction) -> None:
            await self._streams_handler.handle_list(interaction, self._resolve_locale(interaction))

        self._tree.add_command(streams)

    def command_translator(self) -> DiscordCommandTranslator:
        return DiscordCommandTranslator()

    def _get_voice_runtime_status(self) -> VoiceRuntimeStatus:
        return self._voice_runtime_availability.get_status()

    async def _send_bot_inactive_message(self, interaction: discord.Interaction) -> bool:
        locale = self._resolve_locale(interaction)
        try:
            await interaction.edit_original_response(content=self._messages.text("bot.inactive", locale))
            return True
        except Exception as exc:
            logger.error("Failed to send bot inactive message: %s", exc)
            return False

    async def _handle_join(self, interaction: discord.Interaction) -> None:
        locale = self._resolve_locale(interaction)
        voice_runtime_status = self._get_voice_runtime_status()
        if not voice_runtime_status.is_available:
            log_voice_runtime_unavailable("join", voice_runtime_status)
            await interaction.response.send_message(
                self._messages.text("voice.runtime_unavailable", locale), ephemeral=True
            )
            return

        guild_id = interaction.guild.id if interaction.guild else None
        member_id = interaction.user.id if interaction.user else None
        await interaction.response.defer(ephemeral=True)
        result = await self._join_use_case.execute(guild_id=guild_id, member_id=member_id)

        if result.code == JOIN_RESULT_RUNTIME_SHUTTING_DOWN:
            await self._send_bot_inactive_message(interaction)
            return

        await interaction.edit_original_response(content=self._join_presenter.build_message(result, locale))

    async def _handle_leave(self, interaction: discord.Interaction) -> None:
        locale = self._resolve_locale(interaction)
        guild_id = interaction.guild.id if interaction.guild else None
        result = await self._leave_use_case.execute(guild_id=guild_id)
        await interaction.response.send_message(self._leave_presenter.build_message(result, locale), ephemeral=True)

    async def _handle_speak(self, interaction: discord.Interaction, text: str, voice: str | None = None) -> None:
        await self._speak_handler.handle(interaction, text, voice, self._resolve_locale(interaction))

    async def _handle_config(self, interaction: discord.Interaction, voice: str | None) -> None:
        await self._config_handler.handle(interaction, voice, self._resolve_locale(interaction))

    async def _handle_config_reset(self, interaction: discord.Interaction) -> None:
        await self._config_handler.handle_reset(interaction, self._resolve_locale(interaction))

    async def _handle_server_config(self, interaction: discord.Interaction, voice: str | None) -> None:
        await self._server_config_handler.handle(interaction, voice, self._resolve_locale(interaction))

    async def _handle_server_config_reset(self, interaction: discord.Interaction) -> None:
        await self._server_config_handler.handle_reset(interaction, self._resolve_locale(interaction))

    async def _handle_language(self, interaction: discord.Interaction, language: str) -> None:
        locale = self._resolve_locale(interaction)
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return
        if self._interface_language_use_case is None:
            await interaction.response.send_message(
                self._messages.text("language.update_error", locale), ephemeral=True
            )
            return

        user_id = interaction.user.id if interaction.user else None
        resolved_language = self._resolve_requested_interface_language(language)
        if language != "auto" and resolved_language is None:
            await interaction.response.send_message(self._messages.text("language.invalid", locale), ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            if language == "auto":
                result = await self._interface_language_use_case.reset_user_language(interaction.guild.id, user_id)
                response_locale = self._resolve_locale(interaction)
                message = self._messages.text("language.user.automatic", response_locale)
            else:
                result = await self._interface_language_use_case.set_user_language(
                    interaction.guild.id,
                    user_id,
                    resolved_language or language,
                )
                response_locale = resolved_language or locale
                message = self._messages.text(
                    "language.user.updated",
                    response_locale,
                    language_name=self._language_name(response_locale, response_locale),
                )

            if not result.success:
                await interaction.edit_original_response(content=self._messages.text("language.update_error", locale))
                return
            await interaction.edit_original_response(content=message)
        except Exception as exc:
            logger.error("[LANGUAGE] Error updating user interface language: %s", exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("language.update_error", locale))

    async def _handle_server_language(self, interaction: discord.Interaction, language: str) -> None:
        locale = self._resolve_locale(interaction)
        if not interaction.guild or not interaction.guild.id:
            await interaction.response.send_message(self._messages.text("error.guild_only", locale), ephemeral=True)
            return
        if not can_manage_guild(interaction):
            await interaction.response.send_message(
                self._messages.text("server_language.permission", locale), ephemeral=True
            )
            return
        if self._interface_language_use_case is None:
            await interaction.response.send_message(
                self._messages.text("language.update_error", locale), ephemeral=True
            )
            return

        resolved_language = self._resolve_requested_interface_language(language)
        if language != "auto" and resolved_language is None:
            await interaction.response.send_message(self._messages.text("language.invalid", locale), ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            if language == "auto":
                result = await self._interface_language_use_case.reset_guild_language(interaction.guild.id)
                response_locale = self._resolve_locale(interaction)
                message = self._messages.text("language.guild.automatic", response_locale)
            else:
                result = await self._interface_language_use_case.set_guild_language(
                    interaction.guild.id,
                    resolved_language or language,
                )
                response_locale = self._resolve_locale(interaction)
                message = self._messages.text(
                    "language.guild.updated",
                    response_locale,
                    language_name=self._language_name(resolved_language or language, response_locale),
                )

            if not result.success:
                await interaction.edit_original_response(content=self._messages.text("language.update_error", locale))
                return
            await interaction.edit_original_response(content=message)
        except Exception as exc:
            logger.error("[LANGUAGE] Error updating guild interface language: %s", exc, exc_info=True)
            await interaction.edit_original_response(content=self._messages.text("language.update_error", locale))

    async def _handle_about(self, interaction: discord.Interaction) -> None:
        await self._about_handler.handle(
            interaction, self._get_voice_runtime_status(), self._resolve_locale(interaction)
        )

    def _resolve_locale(self, interaction: discord.Interaction) -> str:
        if self._interface_language_use_case is None:
            return self._locale_resolver.resolve(interaction)

        guild_id = interaction.guild.id if interaction.guild else None
        user_id = interaction.user.id if interaction.user else None
        return self._locale_resolver.resolve_candidates(
            self._interface_language_use_case.get_user_language(guild_id, user_id),
            interaction.locale,
            self._interface_language_use_case.get_guild_language(guild_id),
            interaction.guild_locale,
        )

    def _resolve_requested_interface_language(self, language: str) -> str | None:
        if language == "auto":
            return None
        return normalize_discord_locale(language)

    def _language_name(self, language: str, locale: str) -> str:
        return self._messages.text(f"language.name.{language}", locale)

    async def _autocomplete_voice(
        self,
        interaction: discord.Interaction,
        current: str,
    ) -> list[app_commands.Choice[str]]:
        options = self._tts_catalog.list_voice_options()
        current_normalized = current.lower().strip()

        if current_normalized:
            options = [
                option
                for option in options
                if current_normalized in option.label.lower()
                or current_normalized in option.voice_id.lower()
                or current_normalized in option.key.lower()
            ]

        return [app_commands.Choice(name=option.label, value=option.key) for option in options[:25]]
