#!/usr/bin/env python3
"""Configuration persistence for the Desktop App."""

import json
import logging
import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from src.core.parsed_values import coerce_int, is_json_object
from src.core.timeouts import DEFAULT_DESKTOP_HTTP_REQUEST_TIMEOUT_SECONDS

from .bot_token import (
    BotTokenEdit,
    BotTokenOrigin,
    BotTokenSaveResult,
    BotTokenStore,
    CredentialStoreError,
    InvalidBotTokenError,
    NoBotTokenStore,
    normalize_bot_token,
)
from .models import (
    DesktopAppConfig,
    DiscordConfig,
    HotkeyConfig,
    InterfaceConfig,
    NetworkConfig,
    TTSConfig,
    get_default_bot_speak_token,
)
from .paths import get_config_directory

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ConfigurationSaveOutcome:
    """Separate results for the configuration file and the stored bot token."""

    file_saved: bool
    token: BotTokenSaveResult


class ConfigurationRepository:
    """Repository for configuration persistence.

    Settings go to ``config.json``; the bot token goes only to ``token_store``.
    """

    def __init__(self, config_file_path: Path | None = None, token_store: BotTokenStore | None = None):
        if config_file_path:
            self._config_file = config_file_path
        else:
            self._config_file = get_config_directory() / "config.json"
        self._token_store = token_store or NoBotTokenStore()

    def load(self) -> DesktopAppConfig:
        """Load configuration from file or create default, then resolve the bot token."""
        config = self._load_settings()
        self._resolve_bot_token(config.discord)
        return config

    def _resolve_bot_token(self, discord: DiscordConfig) -> None:
        """Set the effective token and its origin: stored first, then environment."""
        try:
            token = normalize_bot_token(self._token_store.load())
        except (CredentialStoreError, InvalidBotTokenError) as exc:
            logger.warning("[CONFIG] Stored bot token not used: %s", type(exc).__name__)
            token = None

        if token:
            discord.speak_token, discord.speak_token_origin = token, BotTokenOrigin.STORED
            return

        discord.speak_token = get_default_bot_speak_token()
        discord.speak_token_origin = BotTokenOrigin.ENVIRONMENT if discord.speak_token else BotTokenOrigin.NONE

    def _load_settings(self) -> DesktopAppConfig:
        if not self._config_file.exists():
            return DesktopAppConfig.create_default()

        try:
            with open(self._config_file, encoding="utf-8") as file:
                data: object = json.load(file)
            if not is_json_object(data):
                raise ValueError("Desktop configuration root must be an object")

            return DesktopAppConfig(
                tts=TTSConfig(
                    engine=self._get_str_value(data, "tts_engine", "TTS_ENGINE", "gtts"),
                    language=self._get_str_value(data, "tts_language", "TTS_LANGUAGE", "pt"),
                    voice_id=self._get_str_value(data, "tts_voice_id", "TTS_VOICE_ID", "roa/pt-br"),
                    rate=self._get_int_value(data, "tts_rate", "TTS_RATE", 180),
                    output_device=self._get_optional_str_value(data, "tts_output_device", "TTS_OUTPUT_DEVICE"),
                ),
                discord=DiscordConfig(
                    bot_url=self._get_str_value(data, "discord_bot_url", "DISCORD_BOT_URL", ""),
                    member_id=self._get_optional_str_value(data, "discord_member_id", "DISCORD_MEMBER_ID"),
                    use_discord_voice=data.get("use_discord_voice", False) is True,
                ),
                hotkey=HotkeyConfig(
                    trigger_open=str(data.get("trigger_open", "{")),
                    trigger_close=str(data.get("trigger_close", "}")),
                ),
                interface=InterfaceConfig(
                    show_notifications=bool(data.get("show_notifications", True)),
                    console_logs=bool(data.get("console_logs", True)),
                    local_tts_enabled=bool(data.get("local_tts_enabled", False)),
                ),
                network=NetworkConfig(
                    request_timeout=coerce_int(
                        data.get("request_timeout", DEFAULT_DESKTOP_HTTP_REQUEST_TIMEOUT_SECONDS)
                    ),
                    user_agent=str(data.get("user_agent", "DesktopApp/2.0")),
                    max_text_length=coerce_int(data.get("max_text_length", 500)),
                ),
            )
        except Exception as exc:
            logger.error("[CONFIG] Failed to load configuration: %s", exc)
            return DesktopAppConfig.create_default()

    @staticmethod
    def _get_env_or_file_value(
        data: Mapping[str, object],
        file_key: str,
        env_key: str,
        default: object = None,
    ) -> object:
        """Prefer persisted values; fall back to env only for missing legacy keys."""
        if file_key in data:
            return data[file_key]

        return os.getenv(env_key, default)

    @classmethod
    def _get_str_value(cls, data: Mapping[str, object], file_key: str, env_key: str, default: str) -> str:
        return str(cls._get_env_or_file_value(data, file_key, env_key, default))

    @classmethod
    def _get_optional_str_value(cls, data: Mapping[str, object], file_key: str, env_key: str) -> str | None:
        value = cls._get_env_or_file_value(data, file_key, env_key)
        if value is None:
            return None
        text = str(value)
        return text if text else None

    @classmethod
    def _get_int_value(cls, data: Mapping[str, object], file_key: str, env_key: str, default: int) -> int:
        return int(str(cls._get_env_or_file_value(data, file_key, env_key, default)))

    def save(self, config: DesktopAppConfig) -> ConfigurationSaveOutcome:
        """Save the settings file and apply the pending token edit.

        Also updates ``config.discord`` in place: after a token edit, its token
        and origin become what a restart would resolve, and the edit is consumed.
        """
        return ConfigurationSaveOutcome(
            file_saved=self._save_settings(config),
            token=self._save_bot_token(config.discord),
        )

    def _save_bot_token(self, discord: DiscordConfig) -> BotTokenSaveResult:
        # Only an explicit edit touches the store; otherwise any save would copy
        # an environment token into it.
        edit = discord.speak_token_edit
        if edit is BotTokenEdit.UNCHANGED:
            return BotTokenSaveResult.UNCHANGED

        try:
            if edit is BotTokenEdit.CLEAR:
                self._token_store.delete()
                result = BotTokenSaveResult.REMOVED
            else:
                token = normalize_bot_token(discord.speak_token)
                if token is None:
                    raise InvalidBotTokenError
                self._token_store.save(token)
                result = BotTokenSaveResult.SAVED
        except (CredentialStoreError, InvalidBotTokenError) as exc:
            logger.error("[CONFIG] Failed to update the stored bot token: %s", type(exc).__name__)
            result = (
                BotTokenSaveResult.REMOVE_FAILED if edit is BotTokenEdit.CLEAR else BotTokenSaveResult.SAVE_FAILED
            )

        self._resolve_bot_token(discord)
        discord.speak_token_edit = BotTokenEdit.UNCHANGED
        return result

    def _save_settings(self, config: DesktopAppConfig) -> bool:
        try:
            data = {
                "tts_engine": config.tts.engine,
                "tts_language": config.tts.language,
                "tts_voice_id": config.tts.voice_id,
                "tts_rate": config.tts.rate,
                "tts_output_device": config.tts.output_device,
                "discord_bot_url": config.discord.bot_url,
                "discord_member_id": config.discord.member_id,
                "use_discord_voice": config.discord.use_discord_voice,
                "trigger_open": config.hotkey.trigger_open,
                "trigger_close": config.hotkey.trigger_close,
                "show_notifications": config.interface.show_notifications,
                "console_logs": config.interface.console_logs,
                "local_tts_enabled": config.interface.local_tts_enabled,
                "request_timeout": config.network.request_timeout,
                "user_agent": config.network.user_agent,
                "max_text_length": config.network.max_text_length,
            }

            with open(self._config_file, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, ensure_ascii=False)

            logger.info("[CONFIG] Configuration saved at: %s", self._config_file)
            return True
        except Exception as exc:
            logger.error("[CONFIG] Failed to save configuration: %s", exc)
            return False
