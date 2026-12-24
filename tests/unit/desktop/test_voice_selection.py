"""Which voice the Desktop App asks the bot for, and voice search."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from src.desktop.config.desktop_config import (
    ConfigurationRepository,
    ConfigurationValidator,
    DesktopAppConfig,
)
from src.desktop.gui.config_helpers import build_updated_config
from src.desktop.gui.settings_console_dialog import ConsoleConfig
from src.desktop.services.discord_bot_client import HttpDiscordBotClient

REFERENCE_ID = "0123456789abcdef0123456789abcdef"


def _config() -> DesktopAppConfig:
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = "http://bot"
    config.discord.member_id = "20"
    config.discord.speak_token = "token"
    return config


def test_option_off_sends_the_app_voice_settings():
    config = build_updated_config(_config(), engine="fish-audio", voice_id=REFERENCE_ID)

    payload = HttpDiscordBotClient(config).build_request("hello").to_payload()

    assert payload["config_override"]["engine"] == "fish-audio"
    assert payload["config_override"]["voice_id"] == REFERENCE_ID


def test_option_on_sends_no_voice_configuration():
    config = build_updated_config(_config(), use_discord_voice=True)

    payload = HttpDiscordBotClient(config).build_request("hello").to_payload()

    assert payload == {"text": "hello", "member_id": "20"}


def test_option_is_persisted_and_off_for_an_old_config_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({"tts_engine": "gtts"}), encoding="utf-8")
    repository = ConfigurationRepository(path)
    config = repository.load()
    assert config.discord.use_discord_voice is False

    repository.save(build_updated_config(config, use_discord_voice=True))

    assert repository.load().discord.use_discord_voice is True


@pytest.mark.parametrize("voice_id", ["", "roa/pt-br", "a" * 31, "a" * 33, "g" * 32])
def test_fish_audio_requires_a_32_hex_voice_id(voice_id):
    config = build_updated_config(_config(), engine="fish-audio", voice_id=voice_id)

    is_valid, errors = ConfigurationValidator.validate(config)

    assert is_valid is False
    assert "32 hexadecimal" in errors[0]


@pytest.mark.parametrize("voice_id", [REFERENCE_ID, REFERENCE_ID.upper()])
def test_fish_audio_accepts_a_reference_id(voice_id):
    config = build_updated_config(_config(), engine="fish-audio", voice_id=voice_id)

    assert ConfigurationValidator.validate(config) == (True, [])


def _console_inputs(monkeypatch, *, engine_choice, voice_id, discord_voice, token=""):
    # id, url, engine, [catalog voice], language, voice id, speed, discord voice, local, triggers
    answers = ["", "", engine_choice, "", voice_id, "", discord_voice, "", "", ""]
    responses = iter(answers)
    monkeypatch.setattr("builtins.input", lambda _prompt: next(responses))
    monkeypatch.setattr("src.desktop.gui.settings_console_dialog.getpass.getpass", lambda _prompt: token)


def test_console_dialog_takes_fish_audio_discord_voice_and_token(monkeypatch):
    _console_inputs(monkeypatch, engine_choice="4", voice_id=REFERENCE_ID, discord_voice="y", token="new-token")

    result = ConsoleConfig().show_config(_config())

    assert result is not None
    assert (result.tts.engine, result.tts.voice_id) == ("fish-audio", REFERENCE_ID)
    assert result.discord.use_discord_voice is True
    assert result.discord.speak_token == "new-token"


def test_console_dialog_refuses_a_malformed_reference_id(monkeypatch, capsys):
    _console_inputs(monkeypatch, engine_choice="4", voice_id="nope", discord_voice="")

    assert ConsoleConfig().show_config(_config()) is None
    assert "32 hexadecimal" in capsys.readouterr().out


def _search(monkeypatch, *, status=200, payload=None, query="narrator", language="pt-BR"):
    response = SimpleNamespace(ok=status < 400, status_code=status, text="", json=lambda: payload)
    get = Mock(return_value=response)
    monkeypatch.setattr("src.desktop.services.discord_bot_client.requests.get", get)
    result = HttpDiscordBotClient(_config()).search_voices(query, language=language)
    return result, get


def test_search_returns_voices_and_sends_the_token(monkeypatch):
    voice = {"reference_id": REFERENCE_ID, "title": "Narrator", "languages": ["en"], "use_count": 3, "author": "a"}

    result, get = _search(
        monkeypatch,
        payload={"success": True, "code": "ok", "voices": [voice, {"reference_id": "bad"}, "junk"]},
    )

    assert result.success is True
    assert [(item.reference_id, item.title) for item in result.voices] == [(REFERENCE_ID, "Narrator")]
    assert get.call_args.args[0] == "http://bot/voices"
    assert get.call_args.kwargs["params"] == {"query": "narrator"}
    assert get.call_args.kwargs["headers"]["X-Bot-Token"] == "token"


@pytest.mark.parametrize(
    ("language", "params"),
    [("pt-BR", {"language": "pt"}), ("en", {"language": "en"}), ("system", {}), ("", {})],
)
def test_blank_query_browses_the_primary_language(monkeypatch, language, params):
    _, get = _search(monkeypatch, payload={"voices": []}, query="  ", language=language)

    assert get.call_args.kwargs["params"] == params


def test_empty_result_says_it_may_be_the_provider(monkeypatch):
    result, _ = _search(monkeypatch, payload={"success": True, "code": "ok", "voices": []})

    assert result.success is True
    assert result.voices == ()
    assert "No voice matched" in result.message
    assert "did not answer" in result.message


@pytest.mark.parametrize(
    ("status", "code", "expected"),
    [
        (401, "unauthorized", "token"),
        (404, None, "Update the bot; you can still paste a Voice ID"),
        (429, "rate_limited", "Wait a few seconds"),
        (503, "voice_search_unavailable", "no Fish Audio key"),
        (503, None, "Bot returned HTTP 503"),
        (400, "invalid_query", "100 characters"),
    ],
)
def test_search_failures_are_explained(monkeypatch, status, code, expected):
    result, _ = _search(monkeypatch, status=status, payload={"code": code} if code else None)

    assert result.success is False
    assert expected in result.message


def test_search_timeout_is_explained(monkeypatch):
    monkeypatch.setattr(
        "src.desktop.services.discord_bot_client.requests.get", Mock(side_effect=requests.exceptions.Timeout())
    )

    result = HttpDiscordBotClient(_config()).search_voices("a", language="pt")

    assert result.success is False
    assert "Timed out" in result.message


def test_unexpected_success_body_is_reported(monkeypatch):
    result, _ = _search(monkeypatch, payload=None)

    assert result.success is False
    assert "unexpected" in result.message


# The wire payload is dict[str, object]; the tests index into it.
# pyright: reportIndexIssue=false
