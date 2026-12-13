"""Readiness checks for the Discord bot runtime."""

from __future__ import annotations

from dataclasses import asdict
from typing import Protocol

from src.application.dto import BotDependencyReadinessDTO, BotReadinessResponseDTO


class BotReadinessConfig(Protocol):
    """Configuration values needed by readiness checks."""

    config_storage_backend: str
    tts_queue_backend: str


class DiscordClientReadinessPort(Protocol):
    """Discord client readiness surface."""

    def is_ready(self) -> bool:
        """Return whether the Discord client is connected and ready."""
        ...


class QueueWorkerReadinessPort(Protocol):
    """Queue worker readiness surface."""

    def is_running(self) -> bool:
        """Return whether queue processing is active."""
        ...


class ConfigStorageHealthPort(Protocol):
    """Config storage surface used for readiness pings."""

    async def ping(self) -> None:
        """Raise when the backend cannot be reached."""
        ...


class AudioQueueHealthPort(Protocol):
    """Audio queue surface used for readiness pings."""

    async def ping(self) -> object:
        """Return the backend's reply, falsy when unhealthy."""
        ...


class BotReadinessProbe:
    """Evaluate whether the bot runtime is ready to receive production traffic."""

    def __init__(
        self,
        *,
        config: BotReadinessConfig,
        discord_client: DiscordClientReadinessPort,
        queue_worker: QueueWorkerReadinessPort,
        config_storage: ConfigStorageHealthPort,
        audio_queue: AudioQueueHealthPort,
    ) -> None:
        self._config = config
        self._discord_client = discord_client
        self._queue_worker = queue_worker
        self._config_storage = config_storage
        self._audio_queue = audio_queue

    async def payload(self) -> dict[str, object]:
        dependencies = [
            self._dependency(
                "discord",
                ok=self._discord_client.is_ready(),
                required=True,
                detail="client ready" if self._discord_client.is_ready() else "client not ready",
            ),
            self._dependency(
                "queue_worker",
                ok=self._queue_worker.is_running(),
                required=True,
                detail="worker running" if self._queue_worker.is_running() else "worker not running",
            ),
        ]
        dependencies.append(await self._check_config_storage())
        dependencies.append(await self._check_queue_backend())

        ready = all(dependency.status == "ready" for dependency in dependencies if dependency.required)
        response = BotReadinessResponseDTO(
            status="ready" if ready else "not_ready",
            dependencies=dependencies,
        )
        return asdict(response)

    async def _check_config_storage(self) -> BotDependencyReadinessDTO:
        if self._config.config_storage_backend != "postgres":
            return self._dependency(
                "config_storage",
                ok=True,
                required=True,
                detail=f"{self._config.config_storage_backend} backend configured",
            )

        try:
            await self._config_storage.ping()
        except Exception as exc:
            return self._dependency("postgres", ok=False, required=True, detail=str(exc))
        return self._dependency("postgres", ok=True, required=True, detail="SELECT 1 succeeded")

    async def _check_queue_backend(self) -> BotDependencyReadinessDTO:
        if self._config.tts_queue_backend != "redis":
            return self._dependency(
                "queue_backend",
                ok=True,
                required=True,
                detail=f"{self._config.tts_queue_backend} backend configured",
            )

        try:
            result = await self._audio_queue.ping()
        except Exception as exc:
            return self._dependency("redis", ok=False, required=True, detail=str(exc))
        return self._dependency("redis", ok=bool(result), required=True, detail=f"ping returned {result!r}")

    def _dependency(
        self,
        name: str,
        *,
        ok: bool,
        required: bool,
        detail: str | None = None,
    ) -> BotDependencyReadinessDTO:
        return BotDependencyReadinessDTO(
            name=name,
            status="ready" if ok else "not_ready",
            required=required,
            detail=detail,
        )
