"""One speech-rate range and one TTS settings validator across both runtimes."""

import asyncio
import json
from dataclasses import replace
from unittest.mock import AsyncMock, Mock

import pytest
from aiohttp import web

from src.application.dto import SpeakTextResult
from src.application.use_cases import ConfigureTTSUseCase, SpeakTextUseCase
from src.bot_runtime.settings import Config
from src.core.entities import MAX_SPEECH_RATE, MIN_SPEECH_RATE, TTSConfig
from src.desktop.config.desktop_config import ConfigurationValidator, DesktopAppConfig
from src.desktop.config.repository import ConfigurationRepository
from src.desktop.gui.config_dialogs import ConsoleConfig
from src.infrastructure.persistence.config_storage import JSONConfigStorage
from src.infrastructure.persistence.postgres_storage import PostgreSQLConfigStorage
from src.presentation.discord_presenters import DiscordConfigPresenter
from src.presentation.http_controllers import SpeakController
from tests.conftest import MockConfigRepository

OUT_OF_RANGE = [-10, 0, 49, 301, 400, 500]
IN_RANGE = [50, 180, 300]


def test_the_range_is_50_to_300():
    assert (MIN_SPEECH_RATE, MAX_SPEECH_RATE) == (50, 300)


def _desktop_config(rate: int) -> DesktopAppConfig:
    config = DesktopAppConfig.create_default()
    config.tts = replace(config.tts, rate=rate)
    return config


@pytest.mark.parametrize("rate", OUT_OF_RANGE)
def test_desktop_validator_rejects_rates_outside_the_range(rate):
    is_valid, errors = ConfigurationValidator.validate(_desktop_config(rate))

    assert is_valid is False
    assert errors == ["TTS Rate must be between 50 and 300 WPM"]


@pytest.mark.parametrize("rate", IN_RANGE)
def test_desktop_validator_accepts_the_range(rate):
    assert ConfigurationValidator.validate(_desktop_config(rate)) == (True, [])


def test_desktop_console_asks_again_above_the_maximum(monkeypatch, capsys):
    answers = iter(["123", "", "", "", "", "350", "300", "", "", ""])
    catalog = Mock()
    catalog.list_voice_options.return_value = []
    monkeypatch.setattr("builtins.input", lambda prompt: next(answers))

    result = ConsoleConfig(tts_catalog=catalog).show_config(_desktop_config(180))

    assert result is not None
    assert result.tts.rate == 300
    assert "Speed must be between 50 and 300!" in capsys.readouterr().out


@pytest.mark.parametrize(("stored", "loaded"), [(450, 300), (10, 50), (220, 220)])
def test_saved_desktop_config_is_loaded_inside_the_range(tmp_path, stored, loaded):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"tts_rate": stored, "discord_member_id": "123"}), encoding="utf-8")

    config = ConfigurationRepository(path).load()

    assert config.tts.rate == loaded
    assert config.discord.member_id == "123"
    assert ConfigurationValidator.validate(config) == (True, [])


def test_desktop_default_rate_from_the_environment_is_clamped(monkeypatch):
    monkeypatch.setenv("TTS_RATE", "400")

    assert DesktopAppConfig.create_default().tts.rate == 300


@pytest.mark.parametrize("user_id", [None, 9])
def test_saved_json_guild_config_is_loaded_inside_the_range(tmp_path, user_id):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    asyncio.run(storage.save(1, TTSConfig(rate=450), user_id=user_id))

    assert storage.load_sync(1, user_id=user_id).rate == 300


def test_saved_postgres_guild_config_is_loaded_inside_the_range():
    connection = Mock()
    cursor = Mock()
    cursor.fetchone.return_value = ("gtts", "pt", "roa/pt-br", 450)
    for context, value in ((connection, connection), (cursor, cursor)):
        context.__enter__ = Mock(return_value=value)
        context.__exit__ = Mock(return_value=False)
    connection.cursor = Mock(return_value=cursor)
    storage = PostgreSQLConfigStorage(database_url="postgresql://unused", connection_factory=lambda: connection)

    assert storage.load_sync(1).rate == 300


def test_bot_default_rate_from_the_environment_is_clamped(tmp_path, monkeypatch):
    monkeypatch.setattr("os.environ", {})
    env_file = tmp_path / ".env"
    env_file.write_text("DISCORD_TOKEN=test-token\nTTS_RATE=1000\n", encoding="utf-8")

    assert Config(env_file=env_file).tts_config.rate == 300


@pytest.mark.parametrize("rate", OUT_OF_RANGE)
def test_config_use_case_rejects_rates_outside_the_range(rate):
    use_case = ConfigureTTSUseCase(MockConfigRepository())

    result = asyncio.run(use_case.update_config_async(guild_id=1, rate=rate))

    assert result.success is False
    assert result.code == "rate_out_of_range"
    assert DiscordConfigPresenter().build_error_message(result, "en-US") == "❌ Rate must be between 50 and 300"


async def _post_speak(payload: dict):
    use_case = Mock(spec=SpeakTextUseCase)
    use_case.execute = AsyncMock(return_value=SpeakTextResult(success=True, code="queued", queued=True))
    request = Mock(spec=web.Request, headers={}, content_type="application/json")
    request.json = AsyncMock(return_value={"text": "hi", "guild_id": 1, **payload})
    response = await SpeakController(use_case).handle(request)
    override = use_case.execute.await_args.args[0].config_override if use_case.execute.await_count else None
    return response, override


@pytest.mark.parametrize("rate", [*OUT_OF_RANGE, "400", 49.9, True])
@pytest.mark.parametrize("nested", [True, False])
async def test_http_override_rejects_rates_outside_the_range(rate, nested):
    payload = {"config_override": {"rate": rate}} if nested else {"rate": rate}

    response, override = await _post_speak(payload)

    assert response.status == 400
    assert response.text == "Invalid rate override: expected a value between 50 and 300"
    assert override is None


@pytest.mark.parametrize(("rate", "applied"), [(50, 50), (300, 300), ("200", 200), (300.9, 300), ("fast", 180)])
async def test_http_override_accepts_rates_inside_the_range(rate, applied):
    response, override = await _post_speak({"config_override": {"rate": rate}})

    assert response.status == 200
    assert override.rate == applied


async def test_http_override_without_a_rate_keeps_the_stored_one():
    response, override = await _post_speak({"config_override": {"engine": "edge-tts"}})

    assert response.status == 200
    assert override.rate == 180


@pytest.mark.parametrize("engine", ["Edge-TTS", "GTTS"])
async def test_http_override_engine_is_case_insensitive_like_config(engine):
    response, override = await _post_speak({"config_override": {"engine": engine}})

    assert response.status == 200
    assert override.engine == engine.lower()


async def test_mixed_case_fish_audio_override_still_validates_the_voice():
    response, _ = await _post_speak({"config_override": {"engine": "Fish-Audio", "voice_id": "not-hex"}})

    assert response.status == 400
    assert "voice_id" in response.text


# pyright: reportOptionalMemberAccess=false, reportOperatorIssue=false
