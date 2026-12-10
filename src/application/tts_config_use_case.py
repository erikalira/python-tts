"""TTS configuration application use case."""

from __future__ import annotations

import asyncio
import logging
from collections import defaultdict
from dataclasses import replace

from src.application.dto import (
    CONFIG_RESULT_INVALID_FISH_AUDIO_VOICE_ID,
    CONFIG_RESULT_MISSING_GUILD_ID,
    CONFIG_RESULT_OK,
    CONFIG_RESULT_RATE_OUT_OF_RANGE,
    CONFIG_RESULT_RESET_FAILED,
    CONFIG_RESULT_SAVE_FAILED,
    CONFIG_RESULT_UNSUPPORTED_ENGINE,
    ConfigureTTSResult,
    TTSConfigurationData,
)
from src.application.tts_config_validation import TTSSettingsError, validate_tts_settings
from src.core.entities import TTSConfig
from src.core.interfaces import IConfigRepository

logger = logging.getLogger(__name__)

_VALIDATION_CODES = {
    TTSSettingsError.UNSUPPORTED_ENGINE: CONFIG_RESULT_UNSUPPORTED_ENGINE,
    TTSSettingsError.INVALID_FISH_AUDIO_VOICE_ID: CONFIG_RESULT_INVALID_FISH_AUDIO_VOICE_ID,
    TTSSettingsError.RATE_OUT_OF_RANGE: CONFIG_RESULT_RATE_OUT_OF_RANGE,
}


class ConfigureTTSUseCase:
    """Use case for configuring TTS settings per guild.

    Results carry a code, not text: each runtime words it in its own language.
    """

    def __init__(self, config_repository: IConfigRepository):
        self._config_repository = config_repository
        # An update reads, merges and saves; without this, two concurrent ones
        # for the same guild would each save over the other's change.
        self._write_locks: defaultdict[int, asyncio.Lock] = defaultdict(asyncio.Lock)

    async def get_config_async(self, guild_id: int, user_id: int | None = None) -> ConfigureTTSResult:
        if guild_id is None:
            return ConfigureTTSResult(success=False, code=CONFIG_RESULT_MISSING_GUILD_ID)

        config = await self._config_repository.get_config_async(guild_id, user_id=user_id)
        scope = await self._config_repository.get_effective_scope_async(guild_id, user_id=user_id)
        return self._succeeded(guild_id, config, scope)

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
            return ConfigureTTSResult(success=False, code=CONFIG_RESULT_MISSING_GUILD_ID)

        logger.info("[CONFIG_USE_CASE] Updating config for guild %s", guild_id)
        async with self._write_locks[guild_id]:
            current_config = await self._config_repository.get_config_async(guild_id, user_id=user_id)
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
                return ConfigureTTSResult(success=False, code=_VALIDATION_CODES[validation.error])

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
            return ConfigureTTSResult(success=False, code=CONFIG_RESULT_SAVE_FAILED)

        return self._succeeded(guild_id, current_config, "user" if user_id is not None else "guild")

    async def reset_config_async(self, guild_id: int, user_id: int | None = None) -> ConfigureTTSResult:
        if guild_id is None:
            return ConfigureTTSResult(success=False, code=CONFIG_RESULT_MISSING_GUILD_ID)

        async with self._write_locks[guild_id]:
            deleted = await self._config_repository.delete_config_async(guild_id, user_id=user_id)
        if not deleted:
            return ConfigureTTSResult(success=False, code=CONFIG_RESULT_RESET_FAILED)

        return await self.get_config_async(guild_id, user_id=user_id)

    def _succeeded(self, guild_id: int, config: TTSConfig, scope: str) -> ConfigureTTSResult:
        return ConfigureTTSResult(
            success=True,
            code=CONFIG_RESULT_OK,
            guild_id=guild_id,
            config=TTSConfigurationData(
                engine=config.engine,
                language=config.language,
                voice_id=config.voice_id,
                rate=config.rate,
            ),
            scope=scope,
        )
