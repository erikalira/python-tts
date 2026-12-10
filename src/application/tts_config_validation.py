"""Validation of caller-supplied TTS settings, shared by /config and HTTP /speak."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from src.core.entities import (
    SUPPORTED_TTS_ENGINES,
    TTSEngineName,
    is_supported_speech_rate,
    normalize_fish_audio_reference_id,
)


class TTSSettingsError(StrEnum):
    """Why TTS settings were rejected. Each caller words its own message."""

    UNSUPPORTED_ENGINE = "unsupported_engine"
    INVALID_FISH_AUDIO_VOICE_ID = "invalid_fish_audio_voice_id"
    RATE_OUT_OF_RANGE = "rate_out_of_range"


@dataclass(frozen=True, slots=True)
class TTSSettingsValidation:
    """Outcome of a validation.

    ``engine`` and ``voice_id`` are the canonical values to persist or send, and
    are only meaningful when ``error`` is None.
    """

    engine: str
    voice_id: str
    error: TTSSettingsError | None = None


def validate_tts_settings(
    *, engine: str, voice_id: str, rate: int | None, require_supported_engine: bool = True
) -> TTSSettingsValidation:
    """Validate and normalize the settings a request resolves to.

    Args:
        engine: Engine the settings resolve to, in any letter case.
        voice_id: Voice the settings resolve to.
        rate: Rate supplied by the caller, or None when it supplied none.
        require_supported_engine: False when the engine is only the stored one
            and the caller is changing something else.
    """
    canonical_engine = engine.lower()

    def rejected(error: TTSSettingsError) -> TTSSettingsValidation:
        return TTSSettingsValidation(engine=canonical_engine, voice_id=voice_id, error=error)

    if require_supported_engine and canonical_engine not in SUPPORTED_TTS_ENGINES:
        return rejected(TTSSettingsError.UNSUPPORTED_ENGINE)
    if canonical_engine == TTSEngineName.FISH_AUDIO:
        normalized_voice_id = normalize_fish_audio_reference_id(voice_id)
        if normalized_voice_id is None:
            return rejected(TTSSettingsError.INVALID_FISH_AUDIO_VOICE_ID)
        # A pasted identifier often carries whitespace; never pass it on.
        voice_id = normalized_voice_id
    if rate is not None and not is_supported_speech_rate(rate):
        return rejected(TTSSettingsError.RATE_OUT_OF_RANGE)
    return TTSSettingsValidation(engine=canonical_engine, voice_id=voice_id)
