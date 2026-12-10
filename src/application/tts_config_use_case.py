"""TTS configuration application use case."""

from __future__ import annotations

import logging
from dataclasses import replace

from src.application.dto import ConfigureTTSResult, TTSConfigurationData
from src.application.tts_config_validation import TTSSettingsError, validate_tts_settings
from src.core.entities import MAX_SPEECH_RATE, MIN_SPEECH_RATE, SUPPORTED_TTS_ENGINES
from src.core.interfaces import IConfigRepository

logger = logging.getLogger(__name__)

_VALIDATION_MESSAGES = {
    TTSSettingsError.UNSUPPORTED_ENGINE: (
        "Invalid engine. Use one of: " + ", ".join(f"'{name}'" for name in SUPPORTED_TTS_ENGINES)
    ),
    TTSSettingsError.INVALID_FISH_AUDIO_VOICE_ID: (
        "Invalid voice_id for fish-audio. Expected a 32-character hexadecimal "
        "reference_id copied from fish.audio, for example "
        "0123456789abcdef0123456789abcdef"
    ),
    TTSSettingsError.RATE_OUT_OF_RANGE: f"Rate must be between {MIN_SPEECH_RATE} and {MAX_SPEECH_RATE}",
}


class ConfigureTTSUseCase:
    """Use case for configuring TTS settings per guild."""

    def __init__(self, config_repository: IConfigRepository):
        self._config_repository = config_repository

    def get_config(self, guild_id: int, user_id: int | None = None) -> ConfigureTTSResult:
        if guild_id is None:
            return ConfigureTTSResult(success=False, message="Guild ID is required")

        config = self._config_repository.get_config(guild_id, user_id=user_id)
        return ConfigureTTSResult(
            success=True,
            guild_id=guild_id,
            config=TTSConfigurationData(
                engine=config.engine,
                language=config.language,
                voice_id=config.voice_id,
                rate=config.rate,
            ),
            scope=self._config_repository.get_effective_scope(guild_id, user_id=user_id),
        )

    async def update_config_async(
        self,
        guild_id: int,
        user_id: int | None = None,
        engine: str | None = None,
        language: str | None = None,
        voice_id: str | None = None,
        rate: int | None = None,
    ) -> ConfigureTTSResult:
        if guild_id is None:
            return ConfigureTTSResult(success=False, message="Guild ID is required")

        logger.info("[CONFIG_USE_CASE] Updating config for guild %s", guild_id)
        current_config = self._config_repository.get_config(guild_id, user_id=user_id)
        # Validate what this update resolves to, not just what it sets: switching
        # to fish-audio while keeping another engine's voice_id would otherwise
        # persist a configuration that can never speak.
        validation = validate_tts_settings(
            engine=current_config.engine if engine is None else engine,
            voice_id=current_config.voice_id if voice_id is None else voice_id,
            rate=rate,
            # A stored engine that is no longer supported must not block
            # changing the rate, language or voice.
            require_supported_engine=engine is not None,
        )
        if validation.error is not None:
            return ConfigureTTSResult(success=False, message=_VALIDATION_MESSAGES[validation.error])

        updates: dict[str, object] = {"voice_id": validation.voice_id}
        if engine is not None:
            updates["engine"] = validation.engine
        if language is not None:
            updates["language"] = language.lower()
        if rate is not None:
            updates["rate"] = rate

        # Build a new config instead of mutating the repository's instance: an
        # IConfigRepository that returns a cached object would otherwise leak
        # this guild's edits into every other caller holding the same instance.
        current_config = replace(current_config, **updates)

        saved = await self._config_repository.save_config_async(guild_id, current_config, user_id=user_id)
        if not saved:
            logger.error("[CONFIG_USE_CASE] Failed to persist config for guild %s", guild_id)
            return ConfigureTTSResult(success=False, message="Failed to save configuration")

        return ConfigureTTSResult(
            success=True,
            guild_id=guild_id,
            config=TTSConfigurationData(
                engine=current_config.engine,
                language=current_config.language,
                voice_id=current_config.voice_id,
                rate=current_config.rate,
            ),
            scope="user" if user_id is not None else "guild",
        )

    async def reset_config_async(self, guild_id: int, user_id: int | None = None) -> ConfigureTTSResult:
        if guild_id is None:
            return ConfigureTTSResult(success=False, message="Guild ID is required")

        deleted = await self._config_repository.delete_config_async(guild_id, user_id=user_id)
        if not deleted:
            return ConfigureTTSResult(success=False, message="Failed to reset configuration")

        config = self._config_repository.get_config(guild_id, user_id=user_id)
        return ConfigureTTSResult(
            success=True,
            guild_id=guild_id,
            config=TTSConfigurationData(
                engine=config.engine,
                language=config.language,
                voice_id=config.voice_id,
                rate=config.rate,
            ),
            scope=self._config_repository.get_effective_scope(guild_id, user_id=user_id),
        )
