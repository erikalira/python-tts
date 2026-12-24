"""HTTP-specific presentation mapping for typed application results."""

from __future__ import annotations

from dataclasses import asdict

from src.application.community_voices import CommunityVoice
from src.application.dto import (
    SPEAK_RESULT_CROSS_GUILD_CHANNEL,
    SPEAK_RESULT_GENERATION_TIMEOUT,
    SPEAK_RESULT_MISSING_GUILD_ID,
    SPEAK_RESULT_MISSING_TEXT,
    SPEAK_RESULT_OK,
    SPEAK_RESULT_PLAYBACK_TIMEOUT,
    SPEAK_RESULT_QUEUE_FULL,
    SPEAK_RESULT_QUEUED,
    SPEAK_RESULT_QUOTA_EXCEEDED,
    SPEAK_RESULT_UNKNOWN_ERROR,
    SPEAK_RESULT_USER_LEFT_CHANNEL,
    SPEAK_RESULT_USER_NOT_IN_CHANNEL,
    SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND,
    SPEAK_RESULT_VOICE_CONNECTION_FAILED,
    SPEAK_RESULT_VOICE_PERMISSION_DENIED,
    VOICE_CONTEXT_RESULT_MEMBER_REQUIRED,
    VOICE_CONTEXT_RESULT_NOT_IN_CHANNEL,
    BotVoiceContextResponseDTO,
    BotVoiceSearchResponseDTO,
    CommunityVoiceDTO,
    SpeakTextResult,
    VoiceContextResult,
)
from src.application.rate_limiting import RateLimitResult


def _rate_limit_message(result: RateLimitResult) -> str:
    retry_after = result.retry_after_seconds
    if retry_after is None:
        return "rate limit exceeded"
    return f"rate limit exceeded; retry after {max(int(retry_after), 1)} seconds"


class HTTPSpeakPresenter:
    """Map speak results to HTTP text and status."""

    def build_rate_limit_message(self, result: RateLimitResult) -> str:
        return _rate_limit_message(result)

    def _quota_message(self, result: SpeakTextResult) -> str:
        """Shown as is by older Desktop clients, so it has to make sense alone."""
        quota = result.quota
        if quota is None:
            return "monthly Fish Audio quota exceeded"
        message = (
            f"monthly Fish Audio quota exceeded: {quota.remaining_bytes} bytes left, "
            f"renews on {quota.renews_on.isoformat()} (UTC)"
        )
        if quota.premium:
            return f"{message}. Use another voice until then"
        return f"{message}. Subscribe with /premium subscribe in Discord or use another voice"

    def build_message(self, result: SpeakTextResult) -> str:
        if result.code == SPEAK_RESULT_QUOTA_EXCEEDED:
            return self._quota_message(result)
        if result.code == SPEAK_RESULT_OK:
            return "audio played"
        if result.code == SPEAK_RESULT_QUEUED:
            position = (result.position or 0) + 1
            queue_size = result.queue_size or position
            return f"queued at position {position}/{queue_size}"
        if result.code == SPEAK_RESULT_MISSING_TEXT:
            return "missing text"
        if result.code == SPEAK_RESULT_USER_NOT_IN_CHANNEL:
            return "user is not connected to a voice channel"
        if result.code == SPEAK_RESULT_QUEUE_FULL:
            return "audio queue is full"
        if result.code == SPEAK_RESULT_MISSING_GUILD_ID:
            return "missing guild id"
        if result.code == SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND:
            return "voice channel not found"
        if result.code == SPEAK_RESULT_CROSS_GUILD_CHANNEL:
            return "voice channel belongs to another guild"
        if result.code == SPEAK_RESULT_USER_LEFT_CHANNEL:
            return "user left the voice channel"
        if result.code == SPEAK_RESULT_GENERATION_TIMEOUT:
            return "audio generation timeout"
        if result.code == SPEAK_RESULT_PLAYBACK_TIMEOUT:
            return "playback timeout"
        if result.code == SPEAK_RESULT_VOICE_CONNECTION_FAILED:
            return "failed to connect to voice channel"
        if result.code == SPEAK_RESULT_VOICE_PERMISSION_DENIED:
            return "missing voice permissions"
        if result.code == SPEAK_RESULT_UNKNOWN_ERROR:
            return "playback failed"
        return "unknown speak result"

    def get_status_code(self, result: SpeakTextResult) -> int:
        if result.code in (SPEAK_RESULT_OK, SPEAK_RESULT_QUEUED):
            return 200
        # 402 on /speak is reserved for this result: the Desktop App keys on it.
        if result.code == SPEAK_RESULT_QUOTA_EXCEEDED:
            return 402
        return 400

    def get_rate_limit_status_code(self, result: RateLimitResult) -> int:
        del result
        return 429


class HTTPVoiceSearchPresenter:
    """Map community voice search outcomes to the HTTP JSON body."""

    def voices_payload(self, voices: list[CommunityVoice]) -> dict:
        return self._serialize(
            BotVoiceSearchResponseDTO(
                success=True,
                code="ok",
                voices=tuple(
                    CommunityVoiceDTO(
                        reference_id=voice.reference_id,
                        title=voice.title,
                        languages=voice.languages,
                        use_count=voice.use_count,
                        author=voice.author,
                    )
                    for voice in voices
                ),
            )
        )

    def unauthorized_payload(self) -> dict:
        return self._error_payload("unauthorized", "unauthorized")

    def rate_limited_payload(self, result: RateLimitResult) -> dict:
        return self._error_payload("rate_limited", _rate_limit_message(result))

    def unavailable_payload(self) -> dict:
        return self._error_payload("voice_search_unavailable", "voice search is not configured on the bot")

    def invalid_query_payload(self, message: str) -> dict:
        return self._error_payload("invalid_query", message)

    def _error_payload(self, code: str, message: str) -> dict:
        return self._serialize(BotVoiceSearchResponseDTO(success=False, code=code, message=message))

    def _serialize(self, response: BotVoiceSearchResponseDTO) -> dict:
        return {key: value for key, value in asdict(response).items() if value is not None}


class HTTPVoiceContextPresenter:
    """Map voice-context results to HTTP JSON/status."""

    def to_response_dto(self, result: VoiceContextResult) -> BotVoiceContextResponseDTO:
        """Build the explicit HTTP response DTO for voice-context lookups."""
        message = None
        if result.code == VOICE_CONTEXT_RESULT_NOT_IN_CHANNEL:
            message = "user is not connected to a voice channel"
        elif result.code == VOICE_CONTEXT_RESULT_MEMBER_REQUIRED:
            message = "member id is required"

        return BotVoiceContextResponseDTO(
            success=result.success,
            code=result.code,
            member_id=result.member_id,
            guild_id=result.guild_id,
            guild_name=result.guild_name,
            channel_id=result.channel_id,
            channel_name=result.channel_name,
            message=message,
        )

    def to_payload(self, result: VoiceContextResult) -> dict:
        return self._serialize(self.to_response_dto(result))

    def unauthorized_payload(self) -> dict:
        return self._serialize(BotVoiceContextResponseDTO(success=False, code="unauthorized", message="unauthorized"))

    def rate_limited_payload(self, result: RateLimitResult) -> dict:
        return self._serialize(
            BotVoiceContextResponseDTO(success=False, code="rate_limited", message=_rate_limit_message(result))
        )

    def _serialize(self, response: BotVoiceContextResponseDTO) -> dict:
        return {key: value for key, value in asdict(response).items() if value is not None}

    def get_status_code(self, result: VoiceContextResult) -> int:
        if result.code == VOICE_CONTEXT_RESULT_MEMBER_REQUIRED:
            return 400
        if result.code == VOICE_CONTEXT_RESULT_NOT_IN_CHANNEL:
            return 404
        return 200
