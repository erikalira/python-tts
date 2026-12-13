"""The ``engine`` label shared by every TTS metric and span."""

from __future__ import annotations

import logging

from src.core.entities import TTSRequest
from src.core.interfaces import IConfigRepository

logger = logging.getLogger(__name__)

UNRESOLVED_ENGINE = "unresolved"
"""Label used only when the configuration that names the engine cannot be read."""


async def resolve_engine_label(request: TTSRequest, config_repository: IConfigRepository) -> str:
    """Return the engine that handles ``request``: its override, else the stored config.

    Never raises: a metric label must not decide whether a request is served.
    """
    override = request.config_override
    if override is not None and override.engine:
        return override.engine
    try:
        config = await config_repository.get_config_async(request.guild_id, user_id=request.member_id)
    except Exception:
        logger.warning("[TELEMETRY] Could not resolve the engine label", exc_info=True)
        return UNRESOLVED_ENGINE
    return config.engine
