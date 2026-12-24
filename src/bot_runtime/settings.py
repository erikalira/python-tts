"""Configuration management using environment variables."""

import logging
import os
from collections.abc import Mapping
from pathlib import Path
from typing import overload

from dotenv import dotenv_values, load_dotenv

from src.application.stream_notifications import DEFAULT_MAX_SUBSCRIPTIONS_PER_GUILD
from src.core.entities import (
    DEFAULT_FISH_AUDIO_MODEL,
    SUPPORTED_TTS_ENGINES,
    TTSConfig,
    normalize_fish_audio_reference_id,
)
from src.core.timeouts import (
    DEFAULT_BOT_TTS_GENERATION_TIMEOUT_SECONDS,
    DEFAULT_BOT_TTS_PLAYBACK_TIMEOUT_SECONDS,
    DEFAULT_DISCORD_IDLE_DISCONNECT_TIMEOUT_SECONDS,
    DEFAULT_DISCORD_VOICE_CONNECTION_TIMEOUT_SECONDS,
)

logger = logging.getLogger(__name__)

_LOADED_DOTENV_VALUES: dict[str, str] = {}

DEFAULT_PREMIUM_FREE_BYTES = 5000
DEFAULT_PREMIUM_PAID_BYTES = 30000


def _load_environment_snapshot(env_file: Path) -> dict[str, str]:
    """Load dotenv values and return the effective environment snapshot."""

    env_values = _read_dotenv_values(env_file)
    _clear_stale_dotenv_values(env_values)

    # Export .env values for process-level runtime helpers that read directly
    # from os.environ, such as Discord voice FFmpeg checks.
    load_dotenv(env_file, override=True)

    _LOADED_DOTENV_VALUES.clear()
    _LOADED_DOTENV_VALUES.update(env_values)
    return dict(os.environ)


def _read_dotenv_values(env_file: Path) -> dict[str, str]:
    return {key: value for key, value in dotenv_values(env_file).items() if value is not None}


def _clear_stale_dotenv_values(next_values: Mapping[str, str]) -> None:
    stale_loaded_keys = set(_LOADED_DOTENV_VALUES) - set(next_values)
    for key in stale_loaded_keys:
        if os.environ.get(key) == _LOADED_DOTENV_VALUES.get(key):
            os.environ.pop(key, None)


class Config:
    """Application configuration.

    Follows Single Responsibility: only handles configuration loading.
    """

    def __init__(self, env_file: Path | None = None) -> None:
        """Initialize configuration.

        Args:
            env_file: Path to .env file or None to use default
        """
        if env_file is None:
            env_file = Path(__file__).resolve().parents[2] / ".env"

        self._env = _load_environment_snapshot(env_file)

        # Discord settings
        self.discord_token = self._getenv("DISCORD_TOKEN")

        # HTTP settings shared by the bot runtime and Desktop App client.
        self.http_port = int(self._getenv("PORT", self._getenv("DISCORD_BOT_PORT", "10000")))
        self.discord_bot_port = self.http_port
        self.http_host = self._getenv("DISCORD_BOT_HOST", self._getenv("HOST", "127.0.0.1"))
        self.http_cors_allowed_origins = self._parse_csv(self._getenv("BOT_HTTP_CORS_ALLOWED_ORIGINS", ""))
        self.http_max_body_bytes = int(self._getenv("BOT_HTTP_MAX_BODY_BYTES", "4096"))
        self.speak_auth_token = self._normalized_optional(self._getenv("BOT_SPEAK_TOKEN"))
        self.max_text_length = int(self._getenv("MAX_TEXT_LENGTH", self._getenv("TTS_MAX_TEXT_LENGTH", "500")))
        self.rate_limit_max_requests = int(self._getenv("BOT_RATE_LIMIT_MAX_REQUESTS", "8"))
        self.rate_limit_window_seconds = float(self._getenv("BOT_RATE_LIMIT_WINDOW_SECONDS", "10"))
        self.tts_generation_timeout_seconds = float(
            self._getenv("TTS_GENERATION_TIMEOUT_SECONDS", str(DEFAULT_BOT_TTS_GENERATION_TIMEOUT_SECONDS))
        )
        self.tts_playback_timeout_seconds = float(
            self._getenv("TTS_PLAYBACK_TIMEOUT_SECONDS", str(DEFAULT_BOT_TTS_PLAYBACK_TIMEOUT_SECONDS))
        )
        self.voice_connection_timeout_seconds = float(
            self._getenv(
                "DISCORD_VOICE_CONNECTION_TIMEOUT_SECONDS",
                str(DEFAULT_DISCORD_VOICE_CONNECTION_TIMEOUT_SECONDS),
            )
        )
        self.voice_idle_disconnect_timeout_seconds = float(
            self._getenv(
                "DISCORD_VOICE_IDLE_DISCONNECT_TIMEOUT_SECONDS",
                str(DEFAULT_DISCORD_IDLE_DISCONNECT_TIMEOUT_SECONDS),
            )
        )
        self.tts_queue_backend = self._getenv("TTS_QUEUE_BACKEND", "inmemory").strip().lower() or "inmemory"
        self.tts_queue_max_size = int(self._getenv("TTS_QUEUE_MAX_SIZE", "50"))
        self.queue_guild_lock_ttl_seconds = int(self._getenv("QUEUE_GUILD_LOCK_TTL_SECONDS", "30"))
        guild_lock_renew = self._getenv("QUEUE_GUILD_LOCK_RENEW_INTERVAL_SECONDS")
        self.queue_guild_lock_renew_interval_seconds = (
            float(guild_lock_renew.strip()) if guild_lock_renew and guild_lock_renew.strip() else None
        )
        self.queue_processing_lease_ttl_seconds = int(
            self._getenv("QUEUE_PROCESSING_LEASE_TTL_SECONDS", str(self.queue_guild_lock_ttl_seconds))
        )
        processing_lease_renew = self._getenv("QUEUE_PROCESSING_LEASE_RENEW_INTERVAL_SECONDS")
        self.queue_processing_lease_renew_interval_seconds = (
            float(processing_lease_renew.strip()) if processing_lease_renew and processing_lease_renew.strip() else None
        )
        self.redis_host = self._getenv("REDIS_HOST", "127.0.0.1")
        self.redis_port = int(self._getenv("REDIS_PORT", "6379"))
        self.redis_db = int(self._getenv("REDIS_DB", "0"))
        self.redis_password: str | None = self._getenv("REDIS_PASSWORD")
        self.redis_key_prefix = self._getenv("REDIS_KEY_PREFIX", "tts").strip() or "tts"
        self.redis_completed_item_ttl_seconds = int(self._getenv("REDIS_COMPLETED_ITEM_TTL_SECONDS", "900"))
        self.otel_enabled = self._getenv("OTEL_ENABLED", "").strip().lower() in {"1", "true", "yes", "on"}
        self.otel_service_name = (
            self._getenv("OTEL_SERVICE_NAME", "tts-hotkey-windows-bot").strip() or "tts-hotkey-windows-bot"
        )
        otlp_endpoint = self._getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
        self.otel_exporter_otlp_endpoint: str | None = otlp_endpoint.strip() if otlp_endpoint else None
        self.log_level = self._parse_log_level(self._getenv("LOG_LEVEL", "INFO"))

        # TTS settings
        self.tts_config = TTSConfig(
            engine=self._getenv("TTS_ENGINE", "gtts").lower(),
            language=self._getenv("TTS_LANGUAGE", "pt"),
            voice_id=self._getenv("TTS_VOICE_ID", "roa/pt-br").strip(),
            rate=int(self._getenv("TTS_RATE", "180")),
        )
        self.config_storage_backend = self._getenv("CONFIG_STORAGE_BACKEND", "json").strip().lower() or "json"
        self.config_storage_dir = self._getenv("CONFIG_STORAGE_DIR", "configs")
        self.database_url: str | None = self._getenv("DATABASE_URL")

        # Fish Audio provider settings. The model is configurable because free
        # tiers are renamed and retired (s2.1-pro-free became s3-pro-free on
        # 2026-12-02); when one stops being served the API answers 402 and an
        # operator switches this value.
        self.fish_audio_api_key = self._normalized_optional(self._getenv("FISH_AUDIO"))
        self.fish_audio_model = (
            self._getenv("FISH_AUDIO_MODEL", DEFAULT_FISH_AUDIO_MODEL).strip() or DEFAULT_FISH_AUDIO_MODEL
        )

        # Stream notifications. Both credentials are an app identity from
        # dev.twitch.tv (not a user login); the feature is on only when both are
        # set. A partial pair is a configuration error that disables the feature
        # without blocking startup, so validate() deliberately does not check it.
        self.twitch_client_id = self._normalized_optional(self._getenv("TWITCH_CLIENT_ID"))
        self.twitch_client_secret = self._normalized_optional(self._getenv("TWITCH_CLIENT_SECRET"))
        if bool(self.twitch_client_id) != bool(self.twitch_client_secret):
            missing = "TWITCH_CLIENT_SECRET" if self.twitch_client_id else "TWITCH_CLIENT_ID"
            logger.error(
                "Stream notifications disabled: %s is not set. Set both TWITCH_CLIENT_ID and "
                "TWITCH_CLIENT_SECRET, or neither.",
                missing,
            )
        self.stream_max_subscriptions_per_guild = self._parse_positive_int(
            "STREAM_MAX_SUBSCRIPTIONS_PER_GUILD", DEFAULT_MAX_SUBSCRIPTIONS_PER_GUILD
        )

        self._load_premium_settings()

    # Premium subscription. The price itself lives in Stripe.
    def _load_premium_settings(self) -> None:
        self.stripe_api_key = self._normalized_secret(self._getenv("STRIPE_API_KEY"))
        self.stripe_price_id = self._normalized_optional(self._getenv("STRIPE_PRICE_ID"))
        self.premium_free_bytes = self._parse_byte_limit("PREMIUM_FREE_BYTES", DEFAULT_PREMIUM_FREE_BYTES)
        self.premium_paid_bytes = self._parse_byte_limit("PREMIUM_PAID_BYTES", DEFAULT_PREMIUM_PAID_BYTES)
        # Exactly "true": this lifts a licensing gate, so no loose spellings.
        self.fish_audio_commercial_permission = self._getenv("FISH_AUDIO_COMMERCIAL_PERMISSION") == "true"

    @property
    def premium_enabled(self) -> bool:
        """True only when both Stripe values are configured; validate() refuses one alone."""
        return bool(self.stripe_api_key and self.stripe_price_id)

    def _validate_premium(self) -> str | None:
        """Why premium is misconfigured, or None. Messages name settings, never values."""
        if bool(self.stripe_api_key) != bool(self.stripe_price_id):
            missing = "STRIPE_PRICE_ID" if self.stripe_api_key else "STRIPE_API_KEY"
            return f"{missing} not set: set both STRIPE_API_KEY and STRIPE_PRICE_ID, or neither"
        if not self.premium_enabled or self.stripe_api_key is None:
            return None
        is_live = not self.stripe_api_key.startswith(("rk_test_", "sk_test_"))
        # Allow-list: any other live key type could be unrestricted.
        if is_live and not self.stripe_api_key.startswith("rk_live_"):
            return "STRIPE_API_KEY must be a restricted key (rk_live_) or a test key (rk_test_, sk_test_)"
        if is_live and self.fish_audio_model.lower().endswith("-free") and not self.fish_audio_commercial_permission:
            return (
                "FISH_AUDIO_COMMERCIAL_PERMISSION must be true to use a live STRIPE_API_KEY with a free "
                "FISH_AUDIO_MODEL (only with written permission from Fish Audio)"
            )
        if self.premium_free_bytes is None:
            return "PREMIUM_FREE_BYTES must be a whole number of bytes, 0 or more"
        if self.premium_paid_bytes is None or self.premium_paid_bytes < self.premium_free_bytes:
            return "PREMIUM_PAID_BYTES must be a whole number of bytes, not below PREMIUM_FREE_BYTES"
        if self.config_storage_backend == "json" and self.tts_queue_backend == "redis":
            return "Premium needs CONFIG_STORAGE_BACKEND=postgres when TTS_QUEUE_BACKEND=redis"
        return None

    def _parse_byte_limit(self, key: str, default: int) -> int | None:
        raw_value = (self._getenv(key) or "").strip()
        if not raw_value:
            return default
        return int(raw_value) if raw_value.isdecimal() else None

    def _normalized_secret(self, raw_value: str | None) -> str | None:
        """Strip whitespace and literal quotes, so a quoted key is still classified by its prefix."""
        return self._normalized_optional((raw_value or "").strip().strip("\"'"))

    @property
    def stream_notifications_enabled(self) -> bool:
        """True only when both Twitch credentials are configured."""
        return bool(self.twitch_client_id and self.twitch_client_secret)

    def validate(self) -> tuple[bool, str]:
        """Validate required configuration.

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.discord_token:
            return False, "DISCORD_TOKEN not set"

        if self.tts_config.engine not in SUPPORTED_TTS_ENGINES:
            return False, f"Invalid TTS_ENGINE: {self.tts_config.engine}"

        # Fail the boot rather than let the first /speak discover the missing
        # credential. Conditional on selection, so operators who never use Fish
        # Audio are unaffected.
        if self.tts_config.engine == "fish-audio":
            if not self.fish_audio_api_key:
                return False, "FISH_AUDIO not set for TTS_ENGINE=fish-audio"
            # TTS_VOICE_ID defaults to another engine's value, which would boot
            # successfully and then fail on the first /speak. Reject it here.
            # The value is already stripped at read time, so discarding the
            # normalizer's return here is safe - and explicit, so a reader
            # can see that this call only checks and never stores.
            if normalize_fish_audio_reference_id(self.tts_config.voice_id) is None:
                return False, (
                    f"Invalid TTS_VOICE_ID for TTS_ENGINE=fish-audio: {self.tts_config.voice_id!r}. "
                    "Expected a 32-character hexadecimal Fish Audio reference_id."
                )

        if self.config_storage_backend not in ["json", "postgres"]:
            return False, f"Invalid CONFIG_STORAGE_BACKEND: {self.config_storage_backend}"

        if self.config_storage_backend == "postgres" and not self.database_url:
            return False, "DATABASE_URL not set for CONFIG_STORAGE_BACKEND=postgres"

        if self.tts_queue_backend not in ["inmemory", "redis"]:
            return False, f"Invalid TTS_QUEUE_BACKEND: {self.tts_queue_backend}"

        if self.rate_limit_max_requests < 0:
            return False, "BOT_RATE_LIMIT_MAX_REQUESTS must be greater than or equal to 0"

        if self.rate_limit_window_seconds < 0:
            return False, "BOT_RATE_LIMIT_WINDOW_SECONDS must be greater than or equal to 0"

        if self.rate_limit_max_requests > 0 and self.rate_limit_window_seconds == 0:
            return False, "BOT_RATE_LIMIT_WINDOW_SECONDS must be greater than 0 when rate limiting is enabled"

        if "*" in self.http_cors_allowed_origins:
            return False, "BOT_HTTP_CORS_ALLOWED_ORIGINS must list explicit origins, not *"

        if self.http_max_body_bytes <= 0:
            return False, "BOT_HTTP_MAX_BODY_BYTES must be greater than 0"

        if self.max_text_length <= 0:
            return False, "MAX_TEXT_LENGTH must be greater than 0"

        if self._requires_speak_auth_token() and not self.speak_auth_token:
            return False, "BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback"

        if self.otel_enabled and not self.otel_exporter_otlp_endpoint:
            return False, "OTEL_EXPORTER_OTLP_ENDPOINT not set for OTEL_ENABLED=true"

        premium_error = self._validate_premium()
        if premium_error is not None:
            return False, premium_error

        return True, ""

    def _parse_log_level(self, raw_level: str | None) -> str:
        normalized = (raw_level or "INFO").strip().upper() or "INFO"
        if normalized in logging.getLevelNamesMapping():
            return normalized
        return "INFO"

    @overload
    def _getenv(self, key: str) -> str | None: ...

    @overload
    def _getenv(self, key: str, default: str) -> str: ...

    @overload
    def _getenv(self, key: str, default: None) -> str | None: ...

    def _getenv(self, key: str, default: str | None = None) -> str | None:
        return self._env.get(key, default)

    def _parse_positive_int(self, key: str, default: int) -> int:
        raw_value = self._getenv(key)
        if raw_value is None or not raw_value.strip():
            return default
        try:
            value = int(raw_value.strip())
        except ValueError:
            value = 0
        if value < 1:
            logger.warning("Ignoring invalid %s=%r; using %s", key, raw_value, default)
            return default
        return value

    def _parse_csv(self, raw_value: str | None) -> tuple[str, ...]:
        if not raw_value:
            return ()
        return tuple(value.strip() for value in raw_value.split(",") if value.strip())

    def _normalized_optional(self, raw_value: str | None) -> str | None:
        if raw_value is None:
            return None
        normalized = raw_value.strip()
        return normalized or None

    def _requires_speak_auth_token(self) -> bool:
        host = (self.http_host or "").strip().lower()
        return host not in {"", "127.0.0.1", "localhost", "::1"}
