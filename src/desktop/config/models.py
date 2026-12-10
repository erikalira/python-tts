#!/usr/bin/env python3
"""Configuration models for the Desktop App."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

from src.core.entities import TTSConfig, clamp_speech_rate
from src.core.timeouts import DEFAULT_DESKTOP_HTTP_REQUEST_TIMEOUT_SECONDS

# Load environment variables from .env file once for Desktop App defaults.
load_dotenv(Path(__file__).resolve().parents[3] / ".env", override=True)


def get_default_discord_bot_url() -> str:
    """Return the default Discord bot URL for the current environment."""
    explicit_url = os.getenv("DISCORD_BOT_URL")
    if explicit_url:
        return explicit_url

    port = os.getenv("DISCORD_BOT_PORT", "10000")
    return f"http://localhost:{port}"


def get_default_bot_speak_token() -> str | None:
    """Return the optional shared token used by Desktop App calls to /speak."""
    token = os.getenv("BOT_SPEAK_TOKEN")
    if token and token.strip():
        return token.strip()
    return None


@dataclass
class DiscordConfig:
    """Discord bot configuration."""

    bot_url: str = field(default_factory=get_default_discord_bot_url)
    member_id: str | None = None
    speak_token: str | None = field(default_factory=get_default_bot_speak_token)


@dataclass
class HotkeyConfig:
    """Hotkey configuration."""

    trigger_open: str = "{"
    trigger_close: str = "}"

    @property
    def keys(self) -> str:
        """Get formatted hotkey display string."""
        return f"{self.trigger_open}text{self.trigger_close}"


@dataclass
class InterfaceConfig:
    """Interface configuration."""

    show_notifications: bool = True
    console_logs: bool = True
    local_tts_enabled: bool = False


@dataclass
class NetworkConfig:
    """Network configuration."""

    request_timeout: int = DEFAULT_DESKTOP_HTTP_REQUEST_TIMEOUT_SECONDS
    user_agent: str = "DesktopApp/2.0"
    max_text_length: int = 500


@dataclass
class DesktopAppConfig:
    """Main configuration container for the Desktop App."""

    tts: TTSConfig
    discord: DiscordConfig
    hotkey: HotkeyConfig
    interface: InterfaceConfig
    network: NetworkConfig

    @classmethod
    def create_default(cls) -> "DesktopAppConfig":
        """Create configuration with default values."""
        return cls(
            tts=TTSConfig(
                engine=os.getenv("TTS_ENGINE", "gtts"),
                language=os.getenv("TTS_LANGUAGE", "pt"),
                voice_id=os.getenv("TTS_VOICE_ID", "roa/pt-br"),
                rate=clamp_speech_rate(int(os.getenv("TTS_RATE", "180"))),
                output_device=os.getenv("TTS_OUTPUT_DEVICE"),
            ),
            discord=DiscordConfig(),
            hotkey=HotkeyConfig(),
            interface=InterfaceConfig(),
            network=NetworkConfig(),
        )
