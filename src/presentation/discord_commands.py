"""Discord bot commands."""

import inspect
import logging
import time
from collections.abc import Callable
from datetime import datetime, timedelta

import discord
from discord import app_commands

from src.application.community_voices import CommunityVoice, CommunityVoiceDirectory, NoCommunityVoiceDirectory
from src.application.discord_speak_request_builder import (
    DISCORD_SPEAK_PREP_MISSING_GUILD_ID,
    DISCORD_SPEAK_PREP_VOICE_CONFIG_UNAVAILABLE,
    DiscordSpeakPreparationErrorCode,
    DiscordSpeakRequestBuilder,
)
from src.application.dto import (
    SPEAK_RESULT_OK,
    SPEAK_RESULT_QUEUED,
    SPEAK_RESULT_QUOTA_EXCEEDED,
    SpeakTextResult,
)
from src.application.rate_limiting import RateLimiter, RateLimitRequest, RateLimitResult
from src.application.tts_voice_catalog import TTSCatalog
from src.application.use_cases import (
    ConfigureInterfaceLanguageUseCase,
    ConfigureTTSUseCase,
    JoinVoiceChannelUseCase,
    LeaveVoiceChannelUseCase,
    SpeakTextUseCase,
)
from src.application.voice_runtime import VoiceRuntimeAvailability, VoiceRuntimeStatus
from src.core.entities import normalize_fish_audio_reference_id
from src.presentation.discord_command_handlers import (
    DiscordAboutCommandHandler,
    DiscordConfigCommandHandler,
    DiscordPremiumCommandHandler,
    DiscordServerConfigCommandHandler,
    DiscordStreamsCommandHandler,
    PremiumCommandUseCases,
    StreamCommandUseCases,
)
from src.presentation.discord_i18n import (
    DiscordCommandTranslator,
    DiscordLocaleResolver,
    DiscordMessageCatalog,
    command_text,
    normalize_discord_locale,
)
from src.presentation.discord_presenters import (
    DiscordJoinPresenter,
    DiscordLeavePresenter,
    DiscordSpeakPresenter,
)

logger = logging.getLogger(__name__)
_DISCORD_MAX_CHOICES = 25
_DISCORD_MAX_CHOICE_NAME = 100
_MIN_COMMUNITY_SUGGESTIONS = 10
_ALLOW_RATE_LIMIT_RESULT = RateLimitResult(allowed=True, scope="disabled")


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
        community_voices: CommunityVoiceDirectory | None = None,
        premium_use_cases: PremiumCommandUseCases | None = None,
    ) -> None:
        self._tree = tree
        self._speak_use_case = speak_use_case
        self._config_use_case = config_use_case
        self._interface_language_use_case = interface_language_use_case
        self._join_use_case = join_use_case
        self._leave_use_case = leave_use_case
        self._voice_runtime_availability = voice_runtime_availability
        self._tts_catalog = tts_catalog
        self._community_voices: CommunityVoiceDirectory = community_voices or NoCommunityVoiceDirectory()
        self._runtime_context_provider = runtime_context_provider
        self._rate_limiter = rate_limiter
        self._rate_limit_max_requests = rate_limit_max_requests
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._locale_resolver = DiscordLocaleResolver()
        self._messages = DiscordMessageCatalog()
        self._join_presenter = DiscordJoinPresenter()
        self._leave_presenter = DiscordLeavePresenter()
        self._speak_presenter = DiscordSpeakPresenter()
        self._config_handler = DiscordConfigCommandHandler(config_use_case, tts_catalog, self._community_voices)
        self._server_config_handler = DiscordServerConfigCommandHandler(
            config_use_case, tts_catalog, self._community_voices
        )
        self._about_handler = DiscordAboutCommandHandler()
        self._streams_handler = DiscordStreamsCommandHandler(stream_use_cases)
        self._premium_handler = DiscordPremiumCommandHandler(premium_use_cases, rate_limiter)
        self._speak_request_builder = DiscordSpeakRequestBuilder(config_use_case, tts_catalog)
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
        self._register_premium_commands()

    def _register_premium_commands(self) -> None:
        """Register `/premium`. Always present; replies "unavailable" when the feature is off.

        The commands take no user or customer option: they act on the invoker only.
        """
        premium = app_commands.Group(name="premium", description=command_text("cmd.premium.description"))

        @premium.command(name="status", description=command_text("cmd.premium.status.description"))
        async def premium_status(interaction: discord.Interaction) -> None:
            await self._premium_handler.handle_status(interaction, self._resolve_locale(interaction))

        @premium.command(name="subscribe", description=command_text("cmd.premium.subscribe.description"))
        async def premium_subscribe(interaction: discord.Interaction) -> None:
            await self._premium_handler.handle_subscribe(interaction, self._resolve_locale(interaction))

        @premium.command(name="manage", description=command_text("cmd.premium.manage.description"))
        async def premium_manage(interaction: discord.Interaction) -> None:
            await self._premium_handler.handle_manage(interaction, self._resolve_locale(interaction))

        self._tree.add_command(premium)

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

    def _log_voice_runtime_unavailable(self, command_name: str) -> None:
        missing = self._get_voice_runtime_status().missing_dependencies()
        logger.error(
            "[VOICE_RUNTIME] Command '%s' blocked because required server dependencies are missing: %s",
            command_name,
            ", ".join(missing) if missing else "unknown",
        )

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
        if not self._get_voice_runtime_status().is_available:
            self._log_voice_runtime_unavailable("join")
            await interaction.response.send_message(
                self._messages.text("voice.runtime_unavailable", locale), ephemeral=True
            )
            return

        guild_id = interaction.guild.id if interaction.guild else None
        member_id = interaction.user.id if interaction.user else None
        await interaction.response.defer(ephemeral=True)
        result = await self._join_use_case.execute(guild_id=guild_id, member_id=member_id)

        if result.code == "voice_connection_failed":
            error_msg = (result.error_detail or "").lower()
            if "interpreter shutdown" in error_msg or "cannot schedule new futures" in error_msg:
                await self._send_bot_inactive_message(interaction)
                return

        await interaction.edit_original_response(content=self._join_presenter.build_message(result, locale))

    async def _handle_leave(self, interaction: discord.Interaction) -> None:
        locale = self._resolve_locale(interaction)
        guild_id = interaction.guild.id if interaction.guild else None
        result = await self._leave_use_case.execute(guild_id=guild_id)
        await interaction.response.send_message(self._leave_presenter.build_message(result, locale), ephemeral=True)

    async def _handle_speak(self, interaction: discord.Interaction, text: str, voice: str | None = None) -> None:
        locale = self._resolve_locale(interaction)
        request_started_at = time.perf_counter()
        runtime_context = self._runtime_log_context()
        logger.debug(
            "[SPEAK] Received interaction_id=%s from user %s (%s) in guild %s | process=%s | session_id=%s",
            interaction.id,
            interaction.user.id,
            interaction.user.name,
            interaction.guild.id if interaction.guild else "None",
            runtime_context["process"],
            runtime_context["session_id"],
        )

        if not await self._defer_speak_interaction(interaction):
            return

        defer_ms = (time.perf_counter() - request_started_at) * 1000
        logger.debug(
            "[SPEAK] Deferred interaction_id=%s from user %s (%s) in guild %s | defer_ms=%.2f | process=%s | session_id=%s",
            interaction.id,
            interaction.user.id,
            interaction.user.name,
            interaction.guild.id if interaction.guild else "None",
            defer_ms,
            runtime_context["process"],
            runtime_context["session_id"],
        )

        if not self._get_voice_runtime_status().is_available:
            self._log_voice_runtime_unavailable("speak")
            await interaction.edit_original_response(content=self._messages.text("voice.runtime_unavailable", locale))
            return

        rate_limit_result = self._check_speak_rate_limit(interaction)
        if not rate_limit_result.allowed:
            logger.warning(
                "[RATE_LIMIT] Discord /speak blocked interaction_id=%s scope=%s retry_after_seconds=%.2f",
                interaction.id,
                rate_limit_result.scope,
                rate_limit_result.retry_after_seconds or 0,
            )
            await interaction.edit_original_response(
                content=self._speak_presenter.build_rate_limit_message(rate_limit_result, locale)
            )
            return

        try:
            prepared_request = self._speak_request_builder.build(
                text=text,
                guild_id=interaction.guild.id if interaction.guild else None,
                member_id=interaction.user.id if interaction.user else None,
                voice_key=voice,
            )
            if prepared_request.error_message:
                await interaction.edit_original_response(
                    content=self._build_preparation_error_message(prepared_request.error_code, locale)
                )
                return
            if prepared_request.request is None:
                await interaction.edit_original_response(content=self._messages.text("error.unexpected", locale))
                return

            result = await self._speak_use_case.execute(prepared_request.request)
            submit_ms = (time.perf_counter() - request_started_at) * 1000
            logger.debug(
                "[SPEAK] Submission completed interaction_id=%s item_id=%s code=%s queued=%s starts_immediately=%s total_submit_ms=%.2f",
                interaction.id,
                result.item_id,
                result.code,
                result.queued,
                result.starts_immediately,
                submit_ms,
            )

            # A user-supplied third-party voice sends this text off the server,
            # so the notice is shown instead of dismissing the response. The
            # curated engines are keyless and retain nothing, so they keep the
            # quieter behaviour of deleting the reply on success.
            provider_notice = (
                self._messages.text("speak.supplied_provider_voice_notice", locale)
                if prepared_request.used_supplied_provider_voice
                else None
            )

            try:
                # A refused request sent no text to the provider, so no notice.
                if provider_notice is not None and result.code != SPEAK_RESULT_QUOTA_EXCEEDED:
                    # The notice is appended rather than substituted: replacing
                    # the reply would cost the caller their queue position, and
                    # the disclosure must not depend on whether playback worked.
                    await interaction.edit_original_response(
                        content=self._compose_speak_notice(result, provider_notice, locale)
                    )
                elif result.code == SPEAK_RESULT_QUEUED:
                    if result.starts_immediately:
                        await interaction.delete_original_response()
                    else:
                        await interaction.edit_original_response(content=self._build_speak_message(result, locale))
                elif result.code == SPEAK_RESULT_OK:
                    await interaction.delete_original_response()
                else:
                    await interaction.edit_original_response(content=self._build_speak_message(result, locale))
            except discord.HTTPException as msg_error:
                logger.debug("[SPEAK] Could not update interaction message: %s", msg_error)
        except Exception as exc:
            logger.error("[SPEAK] Unexpected error: %s", exc, exc_info=True)
            try:
                error_msg = str(exc).lower()
                if "interpreter shutdown" in error_msg or "cannot schedule new futures" in error_msg:
                    await interaction.edit_original_response(content=self._messages.text("bot.inactive.short", locale))
                else:
                    await interaction.edit_original_response(content=self._messages.text("error.unexpected", locale))
            except Exception as send_error:
                logger.debug("[SPEAK] Could not send error message: %s", send_error)

    async def _defer_speak_interaction(self, interaction: discord.Interaction) -> bool:
        runtime_context = self._runtime_log_context()
        defer_attempt_started_at = time.perf_counter()
        response_done = await self._interaction_response_done(interaction)
        pre_defer_check_ms = (time.perf_counter() - defer_attempt_started_at) * 1000
        if response_done:
            logger.warning(
                "[SPEAK] Interaction already acknowledged before defer attempt | pre_defer_check_ms=%.2f | guild=%s | user=%s | process=%s | session_id=%s",
                pre_defer_check_ms,
                interaction.guild.id if interaction.guild else "None",
                interaction.user.id if interaction.user else "None",
                runtime_context["process"],
                runtime_context["session_id"],
            )
            return False

        try:
            api_defer_started_at = time.perf_counter()
            await interaction.response.defer(ephemeral=True, thinking=True)
            api_defer_ms = (time.perf_counter() - api_defer_started_at) * 1000
            total_defer_attempt_ms = (time.perf_counter() - defer_attempt_started_at) * 1000
            logger.debug(
                "[SPEAK] Defer timing interaction_id=%s | pre_defer_check_ms=%.2f | api_defer_ms=%.2f | total_defer_attempt_ms=%.2f",
                interaction.id,
                pre_defer_check_ms,
                api_defer_ms,
                total_defer_attempt_ms,
            )
            return True
        except discord.NotFound as exc:
            created_at = getattr(interaction, "created_at", None)
            interaction_age_ms = None
            if isinstance(created_at, datetime):
                interaction_age = discord.utils.utcnow() - created_at
                interaction_age_ms = max(int(interaction_age / timedelta(milliseconds=1)), 0)
            total_defer_attempt_ms = (time.perf_counter() - defer_attempt_started_at) * 1000

            logger.warning(
                "[SPEAK] Interaction expired before initial defer: %s | age_ms=%s | pre_defer_check_ms=%.2f | total_defer_attempt_ms=%.2f | response_done=%s | guild=%s | user=%s | process=%s | session_id=%s",
                exc,
                interaction_age_ms if interaction_age_ms is not None else "unknown",
                pre_defer_check_ms,
                total_defer_attempt_ms,
                interaction.response.is_done() if hasattr(interaction.response, "is_done") else "unknown",
                interaction.guild.id if interaction.guild else "None",
                interaction.user.id if interaction.user else "None",
                runtime_context["process"],
                runtime_context["session_id"],
            )
            return False
        except discord.HTTPException as exc:
            if getattr(exc, "code", None) == 40060:
                created_at = getattr(interaction, "created_at", None)
                interaction_age_ms = None
                if isinstance(created_at, datetime):
                    interaction_age = discord.utils.utcnow() - created_at
                    interaction_age_ms = max(int(interaction_age / timedelta(milliseconds=1)), 0)
                total_defer_attempt_ms = (time.perf_counter() - defer_attempt_started_at) * 1000

                logger.warning(
                    "[SPEAK] Interaction already acknowledged during defer attempt: %s | age_ms=%s | pre_defer_check_ms=%.2f | total_defer_attempt_ms=%.2f | response_done=%s | guild=%s | user=%s | process=%s | session_id=%s",
                    exc,
                    interaction_age_ms if interaction_age_ms is not None else "unknown",
                    pre_defer_check_ms,
                    total_defer_attempt_ms,
                    await self._interaction_response_done(interaction),
                    interaction.guild.id if interaction.guild else "None",
                    interaction.user.id if interaction.user else "None",
                    runtime_context["process"],
                    runtime_context["session_id"],
                )
                return False

            raise

    async def _interaction_response_done(self, interaction: discord.Interaction) -> bool:
        response = getattr(interaction, "response", None)
        if response is None or not hasattr(response, "is_done"):
            return False

        is_done_result = response.is_done()
        if inspect.isawaitable(is_done_result):
            is_done_result = await is_done_result
        if isinstance(is_done_result, bool):
            return is_done_result
        return False

    def _runtime_log_context(self) -> dict[str, str]:
        if self._runtime_context_provider is None:
            return {"process": "unknown", "session_id": "unknown"}

        try:
            context = self._runtime_context_provider() or {}
        except Exception:
            return {"process": "unknown", "session_id": "unknown"}

        return {
            "process": str(context.get("process", "unknown")),
            "session_id": str(context.get("session_id", "unknown")),
        }

    def _build_speak_message(self, result: SpeakTextResult, locale: str) -> str:
        return self._speak_presenter.build_message(result, locale)

    def _compose_speak_notice(self, result: SpeakTextResult, notice: str, locale: str) -> str:
        """Combine the normal speak reply with a third-party disclosure notice.

        A reply that would otherwise be deleted carries the notice alone; one
        that carries information the caller needs - a queue position, an error -
        keeps it and gains the notice underneath.
        """
        if result.code == SPEAK_RESULT_OK or (result.code == SPEAK_RESULT_QUEUED and result.starts_immediately):
            return notice
        return f"{self._build_speak_message(result, locale)}\n\n-# {notice}"

    def _build_preparation_error_message(
        self,
        error_code: DiscordSpeakPreparationErrorCode | None,
        locale: str,
    ) -> str:
        if error_code == DISCORD_SPEAK_PREP_MISSING_GUILD_ID:
            return self._messages.text("speak.missing_guild_id", locale)
        if error_code == DISCORD_SPEAK_PREP_VOICE_CONFIG_UNAVAILABLE:
            return self._messages.text("error.load_voice_config", locale)
        return self._messages.text("error.invalid_voice", locale)

    def _check_speak_rate_limit(self, interaction: discord.Interaction) -> RateLimitResult:
        if self._rate_limiter is None:
            return _ALLOW_RATE_LIMIT_RESULT

        guild_id = interaction.guild.id if interaction.guild else None
        user_id = interaction.user.id if interaction.user else None
        scope = self._speak_rate_limit_scope(guild_id, user_id)
        return self._rate_limiter.check(
            RateLimitRequest(
                scope=scope,
                limit=self._rate_limit_max_requests,
                window_seconds=self._rate_limit_window_seconds,
            )
        )

    def _speak_rate_limit_scope(self, guild_id: int | None, user_id: int | None) -> str:
        guild = str(guild_id) if guild_id is not None else "unknown"
        user = str(user_id) if user_id is not None else "unknown"
        return f"discord:speak:guild:{guild}:user:{user}"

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
        if not self._can_manage_guild(interaction):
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
            getattr(interaction, "locale", None),
            self._interface_language_use_case.get_guild_language(guild_id),
            getattr(interaction, "guild_locale", None),
        )

    def _can_manage_guild(self, interaction: discord.Interaction) -> bool:
        permissions = getattr(getattr(interaction, "user", None), "guild_permissions", None)
        return bool(getattr(permissions, "manage_guild", False))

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
        """Suggest curated catalog voices first, then Fish Audio community voices.

        Community voices fill whatever room the catalog leaves, but always get
        at least ``_MIN_COMMUNITY_SUGGESTIONS`` slots so a broad query does not
        hide them behind curated matches. Their choice value is the raw
        reference_id, which the ``voice`` option already accepts.
        """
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

        catalog_choices = [app_commands.Choice(name=option.label, value=option.key) for option in options]
        community_choices = await self._community_voice_choices(interaction, current)
        if community_choices:
            catalog_room = max(
                _DISCORD_MAX_CHOICES - len(community_choices), _DISCORD_MAX_CHOICES - _MIN_COMMUNITY_SUGGESTIONS
            )
            catalog_choices = catalog_choices[:catalog_room]
        return (catalog_choices + community_choices)[:_DISCORD_MAX_CHOICES]

    async def _community_voice_choices(
        self, interaction: discord.Interaction, current: str
    ) -> list[app_commands.Choice[str]]:
        if not self._community_voices.is_available:
            return []
        query = current.strip()
        # A pasted reference_id is already a complete answer; searching for it
        # as a title would only add noise under the user's own input.
        if normalize_fish_audio_reference_id(query) is not None:
            return []
        # Browsing (empty query) is narrowed to the user's language so the first
        # list is useful; a typed search is not, so any voice can be found.
        language = None if query else self._community_voice_language(interaction)
        try:
            voices = await self._community_voices.search(
                query, language=language, limit=_DISCORD_MAX_CHOICES - _MIN_COMMUNITY_SUGGESTIONS
            )
        except Exception:
            logger.warning("[AUTOCOMPLETE] Community voice search failed", exc_info=True)
            return []
        return [
            app_commands.Choice(name=self._community_voice_choice_name(voice), value=voice.reference_id)
            for voice in voices
        ]

    @staticmethod
    def _community_voice_language(interaction: discord.Interaction) -> str | None:
        locale = getattr(interaction, "locale", None)
        raw = str(getattr(locale, "value", locale) or "").strip()
        language = raw.split("-")[0].lower()
        return language or None

    @staticmethod
    def _community_voice_choice_name(voice: CommunityVoice) -> str:
        details = []
        if voice.languages:
            details.append("/".join(voice.languages[:3]))
        if voice.use_count:
            details.append(f"▶ {_compact_count(voice.use_count)}")
        suffix = f" ({' · '.join(details)})" if details else ""
        prefix = "🐟 Fish Audio · "
        title_room = _DISCORD_MAX_CHOICE_NAME - len(prefix) - len(suffix)
        title = " ".join(voice.title.split())
        if len(title) > title_room:
            title = title[: max(title_room - 1, 1)] + "…"
        return f"{prefix}{title}{suffix}"[:_DISCORD_MAX_CHOICE_NAME]


def _compact_count(value: int) -> str:
    """Render a use count the way the fish.audio library does (12.3k, 1.2M)."""
    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M".replace(".0M", "M")
    if value >= 1_000:
        return f"{value / 1_000:.1f}k".replace(".0k", "k")
    return str(value)
