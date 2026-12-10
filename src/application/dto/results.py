"""Typed application result objects for shared TTS flows."""

from __future__ import annotations

from dataclasses import dataclass

SPEAK_RESULT_OK = "ok"
SPEAK_RESULT_QUEUED = "queued"
SPEAK_RESULT_MISSING_TEXT = "missing_text"
SPEAK_RESULT_USER_NOT_IN_CHANNEL = "user_not_in_channel"
SPEAK_RESULT_QUEUE_FULL = "queue_full"
SPEAK_RESULT_MISSING_GUILD_ID = "missing_guild_id"
SPEAK_RESULT_VOICE_CHANNEL_NOT_FOUND = "voice_channel_not_found"
SPEAK_RESULT_CROSS_GUILD_CHANNEL = "cross_guild_channel"
SPEAK_RESULT_USER_LEFT_CHANNEL = "user_left_channel"
SPEAK_RESULT_GENERATION_TIMEOUT = "generation_timeout"
SPEAK_RESULT_PLAYBACK_TIMEOUT = "playback_timeout"
SPEAK_RESULT_VOICE_CONNECTION_FAILED = "voice_connection_failed"
SPEAK_RESULT_VOICE_PERMISSION_DENIED = "voice_permission_denied"
SPEAK_RESULT_UNKNOWN_ERROR = "unknown_error"
SPEAK_TIMEOUT_RESULT_CODES = frozenset({SPEAK_RESULT_GENERATION_TIMEOUT, SPEAK_RESULT_PLAYBACK_TIMEOUT})

CONFIG_RESULT_OK = "ok"
CONFIG_RESULT_MISSING_GUILD_ID = "missing_guild_id"
CONFIG_RESULT_UNSUPPORTED_ENGINE = "unsupported_engine"
CONFIG_RESULT_INVALID_FISH_AUDIO_VOICE_ID = "invalid_fish_audio_voice_id"
CONFIG_RESULT_RATE_OUT_OF_RANGE = "rate_out_of_range"
CONFIG_RESULT_SAVE_FAILED = "save_failed"
CONFIG_RESULT_RESET_FAILED = "reset_failed"

JOIN_RESULT_OK = "ok"
JOIN_RESULT_MISSING_GUILD_ID = "missing_guild_id"
JOIN_RESULT_USER_NOT_IN_CHANNEL = "user_not_in_channel"
JOIN_RESULT_VOICE_CHANNEL_NOT_FOUND = "voice_channel_not_found"
JOIN_RESULT_VOICE_CONNECTION_FAILED = "voice_connection_failed"
JOIN_RESULT_RUNTIME_SHUTTING_DOWN = "runtime_shutting_down"

LEAVE_RESULT_OK = "ok"
LEAVE_RESULT_MISSING_GUILD_ID = "missing_guild_id"
LEAVE_RESULT_NOT_CONNECTED = "not_connected"
LEAVE_RESULT_VOICE_CONNECTION_FAILED = "voice_connection_failed"

VOICE_CONTEXT_RESULT_OK = "ok"
VOICE_CONTEXT_RESULT_MEMBER_REQUIRED = "member_required"
VOICE_CONTEXT_RESULT_NOT_IN_CHANNEL = "not_in_channel"


@dataclass(slots=True)
class ResultBase:
    """Typed result base for shared application flows."""


@dataclass(slots=True)
class JoinVoiceChannelResult(ResultBase):
    success: bool
    code: str
    error_detail: str | None = None


@dataclass(slots=True)
class LeaveVoiceChannelResult(ResultBase):
    success: bool
    code: str
    error_detail: str | None = None


@dataclass(slots=True)
class VoiceContextResult(ResultBase):
    success: bool
    code: str
    member_id: int | None = None
    guild_id: int | None = None
    guild_name: str | None = None
    channel_id: int | None = None
    channel_name: str | None = None


@dataclass(slots=True)
class SpeakTextResult(ResultBase):
    success: bool
    code: str
    queued: bool
    starts_immediately: bool = False
    position: int | None = None
    queue_size: int | None = None
    item_id: str | None = None
    error_detail: str | None = None
    engine: str | None = None
    """Telemetry label for the TTS engine; None when no request reached it."""


@dataclass(slots=True)
class TTSConfigurationData(ResultBase):
    engine: str
    language: str
    voice_id: str
    rate: int


@dataclass(slots=True)
class ConfigureTTSResult(ResultBase):
    success: bool
    code: str
    guild_id: int | None = None
    config: TTSConfigurationData | None = None
    scope: str | None = None
