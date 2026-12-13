"""The `/speak` command flow."""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import timedelta

import discord

from src.application.discord_speak_request_builder import (
    DISCORD_SPEAK_PREP_MISSING_GUILD_ID,
    DISCORD_SPEAK_PREP_VOICE_CONFIG_UNAVAILABLE,
    DiscordSpeakPreparationErrorCode,
    DiscordSpeakRequestBuilder,
)
from src.application.dto import SPEAK_RESULT_OK, SPEAK_RESULT_QUEUED, SpeakTextResult
from src.application.rate_limiting import RateLimiter, RateLimitRequest, RateLimitResult
from src.application.use_cases import SpeakTextUseCase
from src.application.voice_runtime import VoiceRuntimeAvailability
from src.core.exceptions import RuntimeShuttingDownError
from src.presentation.discord_i18n import DiscordMessageCatalog
from src.presentation.discord_presenters import DiscordSpeakPresenter
from src.presentation.discord_voice_runtime_log import log_voice_runtime_unavailable

logger = logging.getLogger(__name__)
_ALLOW_RATE_LIMIT_RESULT = RateLimitResult(allowed=True, scope="disabled")
_INTERACTION_ALREADY_ACKNOWLEDGED = 40060


class DiscordSpeakCommandHandler:
    """Acknowledge, validate, submit and answer a `/speak` interaction."""

    def __init__(
        self,
        *,
        speak_use_case: SpeakTextUseCase,
        request_builder: DiscordSpeakRequestBuilder,
        voice_runtime_availability: VoiceRuntimeAvailability,
        runtime_context_provider: Callable[[], dict[str, str]] | None = None,
        rate_limiter: RateLimiter | None = None,
        rate_limit_max_requests: int = 0,
        rate_limit_window_seconds: float = 0,
    ) -> None:
        self._speak_use_case = speak_use_case
        self._speak_request_builder = request_builder
        self._voice_runtime_availability = voice_runtime_availability
        self._runtime_context_provider = runtime_context_provider
        self._rate_limiter = rate_limiter
        self._rate_limit_max_requests = rate_limit_max_requests
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._messages = DiscordMessageCatalog()
        self._speak_presenter = DiscordSpeakPresenter()

    async def handle(
        self,
        interaction: discord.Interaction,
        text: str,
        voice: str | None,
        locale: str,
    ) -> None:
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

        if not await self._defer(interaction):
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

        voice_runtime_status = self._voice_runtime_availability.get_status()
        if not voice_runtime_status.is_available:
            log_voice_runtime_unavailable("speak", voice_runtime_status)
            await interaction.edit_original_response(content=self._messages.text("voice.runtime_unavailable", locale))
            return

        rate_limit_result = self._check_rate_limit(interaction)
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
            prepared_request = await self._speak_request_builder.build(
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
                if provider_notice is not None:
                    # The notice is appended rather than substituted: replacing
                    # the reply would cost the caller their queue position, and
                    # the disclosure must not depend on whether playback worked.
                    await interaction.edit_original_response(
                        content=self._compose_notice(result, provider_notice, locale)
                    )
                elif result.code == SPEAK_RESULT_QUEUED:
                    if result.starts_immediately:
                        await interaction.delete_original_response()
                    else:
                        await interaction.edit_original_response(
                            content=self._speak_presenter.build_message(result, locale)
                        )
                elif result.code == SPEAK_RESULT_OK:
                    await interaction.delete_original_response()
                else:
                    await interaction.edit_original_response(
                        content=self._speak_presenter.build_message(result, locale)
                    )
            except discord.HTTPException as msg_error:
                logger.debug("[SPEAK] Could not update interaction message: %s", msg_error)
        except Exception as exc:
            logger.error("[SPEAK] Unexpected error: %s", exc, exc_info=True)
            try:
                if isinstance(exc, RuntimeShuttingDownError):
                    await interaction.edit_original_response(content=self._messages.text("bot.inactive.short", locale))
                else:
                    await interaction.edit_original_response(content=self._messages.text("error.unexpected", locale))
            except Exception as send_error:
                logger.debug("[SPEAK] Could not send error message: %s", send_error)

    async def _defer(self, interaction: discord.Interaction) -> bool:
        """Acknowledge the interaction. False means it can no longer be answered here."""
        runtime_context = self._runtime_log_context()
        defer_attempt_started_at = time.perf_counter()
        response_done = interaction.response.is_done()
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
            total_defer_attempt_ms = (time.perf_counter() - defer_attempt_started_at) * 1000
            logger.warning(
                "[SPEAK] Interaction expired before initial defer: %s | age_ms=%s | pre_defer_check_ms=%.2f | total_defer_attempt_ms=%.2f | response_done=%s | guild=%s | user=%s | process=%s | session_id=%s",
                exc,
                self._age_ms(interaction),
                pre_defer_check_ms,
                total_defer_attempt_ms,
                interaction.response.is_done(),
                interaction.guild.id if interaction.guild else "None",
                interaction.user.id if interaction.user else "None",
                runtime_context["process"],
                runtime_context["session_id"],
            )
            return False
        except discord.HTTPException as exc:
            if exc.code != _INTERACTION_ALREADY_ACKNOWLEDGED:
                raise

            total_defer_attempt_ms = (time.perf_counter() - defer_attempt_started_at) * 1000
            logger.warning(
                "[SPEAK] Interaction already acknowledged during defer attempt: %s | age_ms=%s | pre_defer_check_ms=%.2f | total_defer_attempt_ms=%.2f | response_done=%s | guild=%s | user=%s | process=%s | session_id=%s",
                exc,
                self._age_ms(interaction),
                pre_defer_check_ms,
                total_defer_attempt_ms,
                interaction.response.is_done(),
                interaction.guild.id if interaction.guild else "None",
                interaction.user.id if interaction.user else "None",
                runtime_context["process"],
                runtime_context["session_id"],
            )
            return False

    def _age_ms(self, interaction: discord.Interaction) -> int:
        age = discord.utils.utcnow() - interaction.created_at
        return max(int(age / timedelta(milliseconds=1)), 0)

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

    def _compose_notice(self, result: SpeakTextResult, notice: str, locale: str) -> str:
        """Combine the normal speak reply with a third-party disclosure notice.

        A reply that would otherwise be deleted carries the notice alone; one
        that carries information the caller needs - a queue position, an error -
        keeps it and gains the notice underneath.
        """
        if result.code == SPEAK_RESULT_OK or (result.code == SPEAK_RESULT_QUEUED and result.starts_immediately):
            return notice
        return f"{self._speak_presenter.build_message(result, locale)}\n\n-# {notice}"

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

    def _check_rate_limit(self, interaction: discord.Interaction) -> RateLimitResult:
        if self._rate_limiter is None:
            return _ALLOW_RATE_LIMIT_RESULT

        guild_id = interaction.guild.id if interaction.guild else None
        user_id = interaction.user.id if interaction.user else None
        return self._rate_limiter.check(
            RateLimitRequest(
                scope=self._rate_limit_scope(guild_id, user_id),
                limit=self._rate_limit_max_requests,
                window_seconds=self._rate_limit_window_seconds,
            )
        )

    def _rate_limit_scope(self, guild_id: int | None, user_id: int | None) -> str:
        guild = str(guild_id) if guild_id is not None else "unknown"
        user = str(user_id) if user_id is not None else "unknown"
        return f"discord:speak:guild:{guild}:user:{user}"
