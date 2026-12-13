#!/usr/bin/env python3
"""Configuration persistence for the Desktop App."""

import json
import logging
import os
from collections.abc import Mapping
from pathlib import Path

from src.core.entities import clamp_speech_rate
from src.core.parsed_values import coerce_int, is_json_object
from src.core.timeouts import DEFAULT_DESKTOP_HTTP_REQUEST_TIMEOUT_SECONDS

from .models import (
    DesktopAppConfig,
    DiscordConfig,
    HotkeyConfig,
    InterfaceConfig,
    NetworkConfig,
    TTSConfig,
)
from .paths import get_config_directory

logger = logging.getLogger(__name__)


class ConfigurationRepository:
    """Repository for configuration persistence."""

    def __init__(self, config_file_path: Path | None = None):
        if config_file_path:
            self._config_file = config_file_path
        else:
            self._config_file = get_config_directory() / "config.json"

    def load(self) -> DesktopAppConfig:
        """Load configuration from file or create default."""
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
                    rate=clamp_speech_rate(self._get_int_value(data, "tts_rate", "TTS_RATE", 180)),
                    output_device=self._get_optional_str_value(data, "tts_output_device", "TTS_OUTPUT_DEVICE"),
                ),
                discord=DiscordConfig(
                    bot_url=self._get_str_value(data, "discord_bot_url", "DISCORD_BOT_URL", ""),
                    member_id=self._get_optional_str_value(data, "discord_member_id", "DISCORD_MEMBER_ID"),
                    speak_token=os.getenv("BOT_SPEAK_TOKEN") or None,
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

    def save(self, config: DesktopAppConfig) -> bool:
        """Save configuration to file."""
        try:
            data = {
                "tts_engine": config.tts.engine,
                "tts_language": config.tts.language,
                "tts_voice_id": config.tts.voice_id,
                "tts_rate": config.tts.rate,
                "tts_output_device": config.tts.output_device,
                "discord_bot_url": config.discord.bot_url,
                "discord_member_id": config.discord.member_id,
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
