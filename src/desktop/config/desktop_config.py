#!/usr/bin/env python3
"""Public Desktop App configuration facade."""

import os

from .bot_token import (
    BotTokenEdit,
    BotTokenOrigin,
    BotTokenSaveResult,
    BotTokenStore,
    CredentialStoreError,
    InvalidBotTokenError,
    describe_bot_token_failure,
    normalize_bot_token,
)
from .environment import EnvironmentUpdater
from .models import (
    DesktopAppConfig,
    DiscordConfig,
    HotkeyConfig,
    InterfaceConfig,
    NetworkConfig,
    TTSConfig,
    get_default_discord_bot_url,
)
from .paths import get_config_directory
from .repository import ConfigurationRepository, ConfigurationSaveOutcome
from .validation import ConfigurationValidator

__all__ = [
    "BotTokenEdit",
    "BotTokenOrigin",
    "BotTokenSaveResult",
    "BotTokenStore",
    "ConfigurationRepository",
    "ConfigurationSaveOutcome",
    "ConfigurationValidator",
    "CredentialStoreError",
    "DesktopAppConfig",
    "DiscordConfig",
    "EnvironmentUpdater",
    "HotkeyConfig",
    "InterfaceConfig",
    "InvalidBotTokenError",
    "NetworkConfig",
    "TTSConfig",
    "describe_bot_token_failure",
    "get_config_directory",
    "get_default_discord_bot_url",
    "normalize_bot_token",
    "os",
]
