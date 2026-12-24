"""Tests for bot runtime container behavior."""

from typing import Any, cast
from unittest.mock import AsyncMock, Mock

import pytest

from src.bot_runtime.container import Container


@pytest.fixture(autouse=True)
def restore_process_environment():
    """Config loads .env values into os.environ; do not leak them into other test modules."""
    import os

    original_env = dict(os.environ)
    yield
    os.environ.clear()
    os.environ.update(original_env)


@pytest.mark.asyncio
class TestContainer:
    async def test_sync_commands_once_only_calls_sync_on_first_attempt(self):
        container = Container.__new__(Container)
        container._commands_synced = False
        container.command_tree = type("Tree", (), {})()
        container.command_tree.sync = AsyncMock()

        await Container._sync_commands_once(container)
        await Container._sync_commands_once(container)

        container.command_tree.sync.assert_awaited_once()
        assert container._commands_synced is True

    async def test_sync_commands_once_does_not_mark_synced_on_failure(self):
        container = Container.__new__(Container)
        container._commands_synced = False
        container.command_tree = type("Tree", (), {})()
        container.command_tree.sync = AsyncMock(side_effect=RuntimeError("boom"))

        await Container._sync_commands_once(container)

        assert container._commands_synced is False

    async def test_start_queue_worker_once_only_runs_single_time(self):
        container = Container.__new__(Container)
        container.queue_worker = type("Worker", (), {})()
        container.queue_worker.start = AsyncMock()
        container.queue_worker.is_running = Mock(side_effect=[False, True])

        await Container._start_queue_worker_once(container)
        await Container._start_queue_worker_once(container)

        container.queue_worker.start.assert_awaited_once()

    async def test_shutdown_only_stops_queue_worker_after_start(self):
        container = Container.__new__(Container)
        container.queue_worker = type("Worker", (), {})()
        container.queue_worker.stop = AsyncMock()
        container.queue_worker.is_running = Mock(return_value=True)
        container.audio_queue = type("Queue", (), {})()
        container.audio_queue.aclose = AsyncMock()

        await Container.shutdown(container)

        container.queue_worker.stop.assert_awaited_once()
        container.audio_queue.aclose.assert_awaited_once()

    async def test_shutdown_flushes_otel_runtime_when_available(self):
        container = Container.__new__(Container)
        container.queue_worker = type("Worker", (), {})()
        container.queue_worker.stop = AsyncMock()
        container.queue_worker.is_running = Mock(return_value=False)
        container.audio_queue = type("Queue", (), {})()
        container.audio_queue.aclose = AsyncMock()
        container.otel_runtime = type("OTel", (), {})()
        container.otel_runtime.shutdown = Mock()

        await Container.shutdown(container)

        container.audio_queue.aclose.assert_awaited_once()
        container.otel_runtime.shutdown.assert_called_once_with()

    async def test_start_queue_worker_restarts_when_previous_runner_died(self):
        container = Container.__new__(Container)
        container.queue_worker = type("Worker", (), {})()
        container.queue_worker.start = AsyncMock()
        container.queue_worker.is_running = Mock(side_effect=[False, False])

        await Container._start_queue_worker_once(container)
        await Container._start_queue_worker_once(container)

        assert container.queue_worker.start.await_count == 2


def _write_env(tmp_path, extra: list[str] | None = None):
    lines = [
        "DISCORD_TOKEN=test-token",
        f"CONFIG_STORAGE_DIR={tmp_path / 'configs'}",
        "CONFIG_STORAGE_BACKEND=json",
        "TTS_QUEUE_BACKEND=inmemory",
        *(extra or []),
    ]
    env_file = tmp_path / ".env"
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return env_file


class TestContainerWiring:
    """Build a real Container and assert what __init__ actually hands over.

    The per-helper tests prove each builder in isolation; only constructing the
    container proves __init__ passes their results to the collaborators that
    need them. A dropped keyword there leaves every helper test green.
    """

    def test_fish_audio_settings_reach_the_routed_engine(self, tmp_path):
        from src.bot_runtime.settings import Config
        from src.infrastructure.tts.engines import FishAudioSettings

        config = Config(env_file=_write_env(tmp_path, ["FISH_AUDIO=fish-key", "FISH_AUDIO_MODEL=s2.1-pro"]))
        container = Container(config)

        assert container.tts_engine._fish_audio == FishAudioSettings(api_key="fish-key", model="s2.1-pro")

    def test_fish_key_wires_community_voice_suggestions_into_commands(self, tmp_path):
        from src.bot_runtime.settings import Config
        from src.infrastructure.tts.fish_audio_voice_directory import FishAudioVoiceDirectory

        container = Container(Config(env_file=_write_env(tmp_path, ["FISH_AUDIO=fish-key"])))

        assert isinstance(container.community_voices, FishAudioVoiceDirectory)
        assert container.discord_commands._community_voices is container.community_voices
        assert container.discord_commands._config_handler._community_voices is container.community_voices
        assert container.discord_commands._server_config_handler._community_voices is container.community_voices
        # GET /voices shares that instance, and therefore its cache.
        assert container.voice_search_controller._voice_directory is container.community_voices

    def test_no_fish_settings_when_no_key_is_configured(self, tmp_path):
        from src.bot_runtime.settings import Config

        container = Container(Config(env_file=_write_env(tmp_path)))

        assert container.tts_engine._fish_audio is None
        assert container.community_voices is None
        assert container.discord_commands._community_voices.is_available is False
        assert container.voice_search_controller._voice_directory.is_available is False

    def test_container_warns_about_third_party_retention(self, tmp_path, caplog):
        """An operator must not be able to enable this engine silently."""
        import logging

        from src.bot_runtime.settings import Config

        config = Config(env_file=_write_env(tmp_path, ["FISH_AUDIO=fish-key"]))
        with caplog.at_level(logging.WARNING):
            Container(config)

        assert "retain" in caplog.text.lower()
        assert "fish-key" not in caplog.text

    def test_security_relevant_settings_reach_their_collaborators(self, tmp_path):
        """The constructor can drop these silently, and nothing else notices.

        All three kwargs have permissive defaults (None, None, 500), so cutting
        one raises no TypeError. Dropping `auth_token` leaves HTTP /speak
        unauthenticated in production; mutation testing confirmed the whole
        suite stayed green through exactly that cut. Six `is not None` checks
        proved only that the attribute names exist, which no realistic bug
        produces on its own.
        """
        from src.bot_runtime.settings import Config

        config = Config(
            env_file=_write_env(
                tmp_path,
                [
                    "BOT_SPEAK_TOKEN=http-secret",
                    "MAX_TEXT_LENGTH=321",
                    "BOT_RATE_LIMIT_MAX_REQUESTS=5",
                ],
            )
        )
        container = Container(config)

        assert container.speak_controller._auth_token == "http-secret"
        assert container.speak_controller._rate_limiter is container.rate_limiter
        assert container.speak_controller._rate_limit_max_requests == 5
        assert container.speak_controller._max_text_length == 321
        assert container.speak_use_case._max_text_length == 321
        assert container.voice_context_controller._auth_token == "http-secret"
        assert container.voice_context_controller._rate_limiter is container.rate_limiter
        assert container.voice_context_controller._rate_limit_max_requests == 5
        assert container.voice_context_controller._rate_limit_window_seconds == config.rate_limit_window_seconds
        assert container.voice_search_controller._auth_token == "http-secret"
        assert container.voice_search_controller._rate_limiter is container.rate_limiter
        assert container.voice_search_controller._rate_limit_max_requests == 5
        assert container.voice_search_controller._rate_limit_window_seconds == config.rate_limit_window_seconds


STREAM_CREDENTIALS = ["TWITCH_CLIENT_ID=test-id", "TWITCH_CLIENT_SECRET=test-secret"]


def _streams_group(container):
    return container.command_tree.get_command("streams")


class TestStreamNotificationsWiring:
    def test_without_credentials_the_commands_exist_but_nothing_runs(self, tmp_path, monkeypatch):
        from src.bot_runtime.settings import Config

        monkeypatch.delenv("TWITCH_CLIENT_ID", raising=False)
        monkeypatch.delenv("TWITCH_CLIENT_SECRET", raising=False)
        container = Container(Config(env_file=_write_env(tmp_path)))

        assert container.stream_poller is None
        assert not container.stream_providers
        assert _streams_group(container) is not None
        assert container.discord_commands._streams_handler._use_cases is None
        assert not (tmp_path / "configs" / "stream_notifications").exists()

    def test_json_backend_wires_use_cases_and_poller(self, tmp_path):
        from src.application.stream_notifications import PollStreamsOnce
        from src.bot_runtime.settings import Config
        from src.bot_runtime.stream_poller import StreamPoller
        from src.infrastructure.persistence.stream_notifications import JSONStreamNotificationRepository
        from src.presentation.discord_command_handlers import StreamCommandUseCases

        config = Config(env_file=_write_env(tmp_path, [*STREAM_CREDENTIALS, "STREAM_MAX_SUBSCRIPTIONS_PER_GUILD=7"]))
        container = Container(config)

        use_cases = container.discord_commands._streams_handler._use_cases
        assert isinstance(container.stream_poller, StreamPoller)
        assert isinstance(use_cases, StreamCommandUseCases)
        poll = cast(PollStreamsOnce, container.stream_poller._poll)
        assert isinstance(use_cases.list_streamers._repository, JSONStreamNotificationRepository)
        assert use_cases.add_streamer._max_subscriptions == 7
        # One repository instance and one provider map are shared by commands and poller.
        assert use_cases.add_streamer._repository is poll._repository
        assert set(use_cases.add_streamer._providers) == {"twitch"}
        assert use_cases.add_streamer._providers is container.stream_providers
        assert use_cases.remove_streamer._repository is poll._repository
        assert use_cases.remove_streamer._announcer is poll._announcer

    def test_postgres_backend_wires_the_postgres_repository_without_connecting(self, tmp_path):
        from src.application.stream_notifications import PollStreamsOnce
        from src.bot_runtime.settings import Config
        from src.infrastructure.persistence.stream_notifications import PostgreSQLStreamNotificationRepository

        config = Config(
            env_file=_write_env(
                tmp_path,
                [
                    *STREAM_CREDENTIALS,
                    "CONFIG_STORAGE_BACKEND=postgres",
                    "DATABASE_URL=postgresql://u:p@localhost:1/db",
                ],
            )
        )
        container = Container(config)

        poller = container.stream_poller
        assert poller is not None
        poll = cast(PollStreamsOnce, poller._poll)
        repository = poll._repository
        assert isinstance(repository, PostgreSQLStreamNotificationRepository)
        assert repository._database_url == "postgresql://u:p@localhost:1/db"

    def test_credentials_are_not_logged_while_wiring(self, tmp_path, caplog):
        from src.bot_runtime.settings import Config

        with caplog.at_level("DEBUG"):
            Container(Config(env_file=_write_env(tmp_path, STREAM_CREDENTIALS)))

        assert "test-secret" not in caplog.text


@pytest.mark.asyncio
class TestStreamPollerLifecycle:
    async def test_poller_starts_once_across_reconnects(self):
        container = Container.__new__(Container)
        container.stream_poller = Mock()
        container.stream_poller.start = AsyncMock()
        container.stream_poller.is_running = Mock(side_effect=[False, True])

        await Container._start_stream_poller_once(container)
        await Container._start_stream_poller_once(container)

        container.stream_poller.start.assert_awaited_once()

    async def test_poller_is_not_started_without_credentials(self):
        container = Container.__new__(Container)

        await Container._start_stream_poller_once(container)

        assert container.stream_poller is None

    async def test_shutdown_stops_the_poller_and_closes_the_provider(self):
        container = Container.__new__(Container)
        container.queue_worker = Mock(is_running=Mock(return_value=False))
        container.audio_queue = type("Queue", (), {})()
        container.stream_poller = Mock(stop=AsyncMock())
        first, second = Mock(aclose=AsyncMock()), Mock(aclose=AsyncMock())
        container.stream_providers = {"twitch": first, "other": second}

        await Container.shutdown(container)

        container.stream_poller.stop.assert_awaited_once()
        first.aclose.assert_awaited_once()
        second.aclose.assert_awaited_once()

    async def test_on_ready_starts_the_poller_next_to_the_queue_worker(self, tmp_path):
        from src.bot_runtime.settings import Config

        container = Container(Config(env_file=_write_env(tmp_path, STREAM_CREDENTIALS)))
        container._sync_commands_once = AsyncMock()
        container._start_queue_worker_once = AsyncMock()
        container._start_stream_poller_once = AsyncMock()

        client = cast(Any, container.discord_client)
        await client.on_ready()
        await client.on_ready()

        assert container._start_queue_worker_once.await_count == 2
        assert container._start_stream_poller_once.await_count == 2  # idempotence lives in the method
