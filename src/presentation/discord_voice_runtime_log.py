"""Operator log for commands blocked by missing voice dependencies."""

from __future__ import annotations

import logging

from src.application.voice_runtime import VoiceRuntimeStatus

logger = logging.getLogger(__name__)


def log_voice_runtime_unavailable(command_name: str, status: VoiceRuntimeStatus) -> None:
    missing = status.missing_dependencies()
    logger.error(
        "[VOICE_RUNTIME] Command '%s' blocked because required server dependencies are missing: %s",
        command_name,
        ", ".join(missing) if missing else "unknown",
    )
