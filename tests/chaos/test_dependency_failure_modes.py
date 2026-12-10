from unittest.mock import AsyncMock, Mock

import pytest

from src.bot_runtime.readiness import BotReadinessProbe
from src.infrastructure.audio_queue import RedisAudioQueue
from src.infrastructure.persistence.postgres_storage import PostgreSQLConfigStorage


def _config(*, storage_backend: str = "json", queue_backend: str = "inmemory") -> Mock:
    config = Mock()
    config.config_storage_backend = storage_backend
    config.tts_queue_backend = queue_backend
    return config


@pytest.mark.asyncio
@pytest.mark.chaos
async def test_readiness_reports_not_ready_when_postgres_is_unavailable():
    def refuse_connection():
        raise TimeoutError("postgres unavailable")

    probe = BotReadinessProbe(
        config=_config(storage_backend="postgres"),
        discord_client=Mock(is_ready=Mock(return_value=True)),
        queue_worker=Mock(is_running=Mock(return_value=True)),
        config_storage=PostgreSQLConfigStorage("postgresql://unused", connection_factory=refuse_connection),
        audio_queue=Mock(),
    )

    payload = await probe.payload()

    assert payload["status"] == "not_ready"
    postgres = _dependency(payload, "postgres")
    assert postgres["status"] == "not_ready"
    assert "postgres unavailable" in postgres["detail"]


@pytest.mark.asyncio
@pytest.mark.chaos
async def test_readiness_reports_postgres_ready_after_running_a_query():
    connection = Mock()
    connection.__enter__ = Mock(return_value=connection)
    connection.__exit__ = Mock(return_value=False)
    cursor = Mock()
    cursor.__enter__ = Mock(return_value=cursor)
    cursor.__exit__ = Mock(return_value=False)
    connection.cursor.return_value = cursor
    probe = BotReadinessProbe(
        config=_config(storage_backend="postgres"),
        discord_client=Mock(is_ready=Mock(return_value=True)),
        queue_worker=Mock(is_running=Mock(return_value=True)),
        config_storage=PostgreSQLConfigStorage("postgresql://unused", connection_factory=lambda: connection),
        audio_queue=Mock(),
    )

    payload = await probe.payload()

    assert _dependency(payload, "postgres")["status"] == "ready"
    cursor.execute.assert_called_once_with("SELECT 1")


@pytest.mark.asyncio
@pytest.mark.chaos
async def test_readiness_reports_not_ready_when_redis_ping_raises():
    redis_client = Mock()
    redis_client.ping = AsyncMock(side_effect=ConnectionError("redis unavailable"))
    probe = BotReadinessProbe(
        config=_config(queue_backend="redis"),
        discord_client=Mock(is_ready=Mock(return_value=True)),
        queue_worker=Mock(is_running=Mock(return_value=True)),
        config_storage=Mock(),
        audio_queue=RedisAudioQueue(redis_client),
    )

    payload = await probe.payload()

    assert payload["status"] == "not_ready"
    redis = _dependency(payload, "redis")
    assert redis["status"] == "not_ready"
    assert "redis unavailable" in redis["detail"]


@pytest.mark.asyncio
@pytest.mark.chaos
async def test_readiness_reports_not_ready_when_queue_worker_is_stopped():
    probe = BotReadinessProbe(
        config=_config(),
        discord_client=Mock(is_ready=Mock(return_value=True)),
        queue_worker=Mock(is_running=Mock(return_value=False)),
        config_storage=Mock(),
        audio_queue=Mock(),
    )

    payload = await probe.payload()

    assert payload["status"] == "not_ready"
    queue_worker = _dependency(payload, "queue_worker")
    assert queue_worker["status"] == "not_ready"
    assert queue_worker["detail"] == "worker not running"


def _dependency(payload: dict[str, object], name: str) -> dict[str, object]:
    dependencies = payload["dependencies"]
    assert isinstance(dependencies, list)
    for dependency in dependencies:
        if dependency["name"] == name:
            return dependency
    raise AssertionError(f"dependency {name!r} not found in {dependencies!r}")
