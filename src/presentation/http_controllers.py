"""HTTP controllers for handling web requests."""

import logging
import re

from aiohttp import web

from src.application.community_voices import CommunityVoiceDirectory
from src.application.dto import BotSpeakRequestDTO, SpeakTextInputDTO, VoiceContextQueryDTO
from src.application.rate_limiting import RateLimiter
from src.application.runtime_telemetry import NullRuntimeSpanContext, RuntimeTelemetry
from src.application.use_cases import GetCurrentVoiceContextUseCase, SpeakTextUseCase
from src.core.entities import SUPPORTED_TTS_ENGINES, TTSConfig, normalize_fish_audio_reference_id
from src.core.interfaces import IConfigRepository
from src.presentation.http_access import check_rate_limit, is_authorized, presented_token, token_fingerprint
from src.presentation.http_presenters import (
    HTTPSpeakPresenter,
    HTTPVoiceContextPresenter,
    HTTPVoiceSearchPresenter,
)

logger = logging.getLogger(__name__)

_VOICE_SEARCH_LIMIT = 25
_MAX_VOICE_QUERY_LENGTH = 100
_VOICE_LANGUAGE_PATTERN = re.compile(r"[A-Za-z]{2,3}(-[A-Za-z]{2,4})?")


class ConfigOverrideError(ValueError):
    """A caller-supplied configuration override was rejected.

    Carries its own ``public_message`` rather than relying on ``str(exc)``: the
    handler reflects that attribute into a 400 body, so only text authored here
    can reach a caller. Catching bare ``ValueError`` would also catch one raised
    from the config repository and relay its internals.

    Subclasses ``ValueError`` so existing callers that catch it still behave.
    """

    def __init__(self, public_message: str) -> None:
        super().__init__(public_message)
        self.public_message = public_message


class SpeakController:
    """Controller for /speak endpoint."""

    def __init__(
        self,
        speak_use_case: SpeakTextUseCase,
        config_repository: IConfigRepository | None = None,
        rate_limiter: RateLimiter | None = None,
        rate_limit_max_requests: int = 0,
        rate_limit_window_seconds: float = 0,
        auth_token: str | None = None,
        max_text_length: int = 500,
        otel_runtime: RuntimeTelemetry | None = None,
    ):
        self._speak_use_case = speak_use_case
        self._config_repository = config_repository
        self._rate_limiter = rate_limiter
        self._rate_limit_max_requests = rate_limit_max_requests
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._auth_token = auth_token
        self._max_text_length = max_text_length
        self._presenter = HTTPSpeakPresenter()
        self._otel_runtime = otel_runtime

    async def handle(self, request: web.Request) -> web.Response:
        headers = getattr(request, "headers", {}) or {}
        with (
            self._otel_runtime.start_http_span(
                "http.speak",
                headers=headers,
                attributes={"http.route": "/speak", "http.method": "POST"},
            )
            if self._otel_runtime is not None
            else NullRuntimeSpanContext() as span
        ):
            token = self._presented_token(headers)
            if not is_authorized(token, self._auth_token):
                logger.warning("[AUTH] HTTP /speak rejected unauthorized request")
                span.set_attribute("result_code", "unauthorized")
                return web.Response(text="unauthorized", status=401)

            content_type = getattr(request, "content_type", "application/json") or ""
            if isinstance(content_type, str) and content_type != "application/json":
                span.set_attribute("result_code", "unsupported_media_type")
                return web.Response(text="unsupported media type", status=415)

            try:
                data = await request.json()
            except Exception as exc:
                logger.error("Invalid JSON: %s", exc)
                span.set_attribute("result_code", "invalid_json")
                if self._otel_runtime is not None:
                    self._otel_runtime.mark_span_error(span, exc)
                return web.Response(text="invalid json", status=400)
            if not isinstance(data, dict):
                span.set_attribute("result_code", "invalid_json_object")
                return web.Response(text="invalid json object", status=400)
            parsed_text = self._parse_text(data.get("text"))
            if len(parsed_text) > self._max_text_length:
                span.set_attribute("result_code", "text_too_long")
                return web.Response(text="text too long", status=413)

            guild_id = self._parse_int(data.get("guild_id"))
            member_id_value = data.get("member_id") or data.get("user_id")

            # Rate limit before validating the override, so a caller cannot emit
            # unlimited rejected requests - and unlimited log lines - for free.
            rate_limit_result = check_rate_limit(
                self._rate_limiter,
                scope=self._rate_limit_scope(guild_id, self._parse_int(member_id_value), token),
                limit=self._rate_limit_max_requests,
                window_seconds=self._rate_limit_window_seconds,
            )
            if not rate_limit_result.allowed:
                logger.warning(
                    "[RATE_LIMIT] HTTP /speak blocked scope=%s retry_after_seconds=%.2f",
                    rate_limit_result.scope,
                    rate_limit_result.retry_after_seconds or 0,
                )
                span.set_attribute("result_code", "rate_limited")
                span.set_attribute("rate_limited", True)
                span.set_attribute("rate_limit_scope", rate_limit_result.scope)
                return web.Response(
                    text=self._presenter.build_rate_limit_message(rate_limit_result),
                    status=self._presenter.get_rate_limit_status_code(rate_limit_result),
                )

            try:
                config_override = await self._parse_config_override(data, guild_id, self._parse_int(member_id_value))
            except ConfigOverrideError as exc:
                logger.warning("Rejected config override on /speak: %s", exc.public_message)
                span.set_attribute("result_code", "invalid_config_override")
                return web.Response(text=exc.public_message, status=400)
            request_dto = BotSpeakRequestDTO(
                text=parsed_text,
                channel_id=self._parse_int(data.get("channel_id")),
                guild_id=guild_id,
                member_id=str(member_id_value) if member_id_value is not None else None,
                config_override=config_override,
            )
            span.set_attribute("guild_id", str(guild_id) if guild_id is not None else "unknown")
            span.set_attribute(
                "engine",
                config_override.engine if config_override is not None else "configured_default",
            )
            tts_request = SpeakTextInputDTO(
                text=request_dto.text,
                channel_id=request_dto.channel_id,
                guild_id=request_dto.guild_id,
                member_id=self._parse_int(request_dto.member_id),
                config_override=request_dto.config_override,
                trace_context=self._otel_runtime.inject_current_context() if self._otel_runtime is not None else None,
            )
            result = await self._speak_use_case.execute(tts_request)
            span.set_attribute("result_code", result.code)
            span.set_attribute("timeout_flag", result.code in {"generation_timeout", "playback_timeout"})
            return web.Response(
                text=self._presenter.build_message(result),
                status=self._presenter.get_status_code(result),
            )

    def _rate_limit_scope(self, guild_id: int | None, member_id: int | None, token: str | None = None) -> str:
        guild = str(guild_id) if guild_id is not None else "unknown"
        member = str(member_id) if member_id is not None else "unknown"
        if self._auth_token and token:
            return f"http:speak:token:{token_fingerprint(token)}:guild:{guild}:member:{member}"
        return f"http:speak:guild:{guild}:member:{member}"

    def _presented_token(self, headers) -> str | None:
        return presented_token(headers)

    def _parse_int(self, value) -> int | None:
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    def _parse_text(self, value) -> str:
        if isinstance(value, str):
            return value
        return ""

    async def _parse_config_override(
        self,
        data: dict,
        guild_id: int | None = None,
        member_id: int | None = None,
    ) -> TTSConfig | None:
        override = data.get("config_override")
        if not isinstance(override, dict):
            override = data

        engine = override.get("engine")
        language = override.get("language")
        voice_id = override.get("voice_id")
        rate = override.get("rate")

        if engine is None and language is None and voice_id is None and rate is None:
            return None

        base_config = await self._get_base_config(guild_id, member_id)
        resolved_engine = str(engine or base_config.engine)
        resolved_voice_id = str(voice_id or base_config.voice_id)

        # Validate the override the same way /config does. Before Fish Audio
        # every engine was keyless, so an unvalidated engine override cost
        # nothing; now a caller holding BOT_SPEAK_TOKEN could otherwise drive the
        # operator's credentialed provider account with an arbitrary voice.
        if resolved_engine not in SUPPORTED_TTS_ENGINES:
            # Name the field, not the value: the value is caller-supplied and this
            # message reaches a response body and a log line, where a CRLF
            # would let an authorized caller forge log entries.
            raise ConfigOverrideError("Unsupported engine override: not a supported TTS engine")
        if resolved_engine == "fish-audio":
            normalized_voice_id = normalize_fish_audio_reference_id(resolved_voice_id)
            if normalized_voice_id is None:
                raise ConfigOverrideError(
                    "Invalid voice_id override for fish-audio: expected a 32-character hexadecimal id"
                )
            # Use the validated value, not the raw one.
            resolved_voice_id = normalized_voice_id

        return TTSConfig(
            engine=resolved_engine,
            language=str(language or base_config.language),
            voice_id=resolved_voice_id,
            rate=self._parse_int(rate) or base_config.rate,
            output_device=base_config.output_device,
        )

    async def _get_base_config(self, guild_id: int | None, member_id: int | None = None) -> TTSConfig:
        if self._config_repository is None:
            return TTSConfig()
        return await self._config_repository.get_config_async(guild_id, user_id=member_id)


class VoiceSearchController:
    """Controller for searching community voices on behalf of bot clients."""

    def __init__(
        self,
        voice_directory: CommunityVoiceDirectory,
        rate_limiter: RateLimiter | None = None,
        rate_limit_max_requests: int = 0,
        rate_limit_window_seconds: float = 0,
        auth_token: str | None = None,
    ):
        self._voice_directory = voice_directory
        self._rate_limiter = rate_limiter
        self._rate_limit_max_requests = rate_limit_max_requests
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._auth_token = auth_token
        self._presenter = HTTPVoiceSearchPresenter()

    async def handle(self, request: web.Request) -> web.Response:
        # Token, rate limit, provider credential, input: in this order, all
        # before the provider is contacted.
        token = presented_token(getattr(request, "headers", None))
        if not is_authorized(token, self._auth_token):
            logger.warning("[AUTH] HTTP /voices rejected unauthorized request")
            return web.json_response(self._presenter.unauthorized_payload(), status=401)

        rate_limit_result = check_rate_limit(
            self._rate_limiter,
            scope=self._rate_limit_scope(token),
            limit=self._rate_limit_max_requests,
            window_seconds=self._rate_limit_window_seconds,
        )
        if not rate_limit_result.allowed:
            logger.warning(
                "[RATE_LIMIT] HTTP /voices blocked scope=%s retry_after_seconds=%.2f",
                rate_limit_result.scope,
                rate_limit_result.retry_after_seconds or 0,
            )
            return web.json_response(self._presenter.rate_limited_payload(rate_limit_result), status=429)

        if not self._voice_directory.is_available:
            return web.json_response(self._presenter.unavailable_payload(), status=503)

        query = request.query.get("query", "")
        if len(query) > _MAX_VOICE_QUERY_LENGTH:
            return self._invalid_query("query must be at most 100 characters")
        language = request.query.get("language")
        if language is not None and not _VOICE_LANGUAGE_PATTERN.fullmatch(language):
            return self._invalid_query("language must be a tag such as 'pt' or 'pt-BR'")

        voices = await self._voice_directory.search(query, language=language, limit=_VOICE_SEARCH_LIMIT)
        return web.json_response(self._presenter.voices_payload(voices[:_VOICE_SEARCH_LIMIT]))

    def _invalid_query(self, message: str) -> web.Response:
        return web.json_response(self._presenter.invalid_query_payload(message), status=400)

    def _rate_limit_scope(self, token: str | None) -> str:
        if self._auth_token and token:
            return f"http:voices:token:{token_fingerprint(token)}"
        return "http:voices:anonymous"


class VoiceContextController:
    """Controller for querying the current voice context for a member."""

    def __init__(
        self,
        voice_context_use_case: GetCurrentVoiceContextUseCase,
        rate_limiter: RateLimiter | None = None,
        rate_limit_max_requests: int = 0,
        rate_limit_window_seconds: float = 0,
        auth_token: str | None = None,
    ):
        self._voice_context_use_case = voice_context_use_case
        self._rate_limiter = rate_limiter
        self._rate_limit_max_requests = rate_limit_max_requests
        self._rate_limit_window_seconds = rate_limit_window_seconds
        self._auth_token = auth_token
        self._presenter = HTTPVoiceContextPresenter()

    async def handle(self, request: web.Request) -> web.Response:
        # Auth, then rate limit, then the query: a rejected request must reveal
        # nothing about the member, and unauthorized callers must not fill buckets.
        token = presented_token(getattr(request, "headers", None))
        if not is_authorized(token, self._auth_token):
            logger.warning("[AUTH] HTTP /voice-context rejected unauthorized request")
            return web.json_response(self._presenter.unauthorized_payload(), status=401)

        rate_limit_result = check_rate_limit(
            self._rate_limiter,
            scope=self._rate_limit_scope(token),
            limit=self._rate_limit_max_requests,
            window_seconds=self._rate_limit_window_seconds,
        )
        if not rate_limit_result.allowed:
            logger.warning(
                "[RATE_LIMIT] HTTP /voice-context blocked scope=%s retry_after_seconds=%.2f",
                rate_limit_result.scope,
                rate_limit_result.retry_after_seconds or 0,
            )
            return web.json_response(self._presenter.rate_limited_payload(rate_limit_result), status=429)

        query = VoiceContextQueryDTO(
            member_id=self._parse_int(request.query.get("member_id") or request.query.get("user_id"))
        )
        result = await self._voice_context_use_case.execute(query)
        return web.json_response(
            self._presenter.to_payload(result),
            status=self._presenter.get_status_code(result),
        )

    def _rate_limit_scope(self, token: str | None) -> str:
        # No member id in the scope: it would give each id a fresh allowance.
        if self._auth_token and token:
            return f"http:voice-context:token:{token_fingerprint(token)}"
        return "http:voice-context:anonymous"

    def _parse_int(self, value) -> int | None:
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None
