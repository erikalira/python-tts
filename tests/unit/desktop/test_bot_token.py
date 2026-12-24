"""Storage, origin, edit intent and hygiene of the Desktop App bot token."""

import logging
import sys
from types import ModuleType, SimpleNamespace
from typing import ClassVar
from unittest.mock import Mock

import pytest

from src.desktop.adapters.credential_store import WindowsCredentialBotTokenStore
from src.desktop.config.desktop_config import (
    BotTokenEdit,
    BotTokenOrigin,
    BotTokenSaveResult,
    ConfigurationRepository,
    CredentialStoreError,
    DesktopAppConfig,
    InvalidBotTokenError,
    normalize_bot_token,
)
from src.desktop.gui.config_helpers import build_updated_config
from src.desktop.services.discord_bot_client import HttpDiscordBotClient

SECRET = "s3cret-token"


class FakeTokenStore:
    def __init__(self, token=None, *, failing=False):
        self.token = token
        self.failing = failing
        self.writes = []

    def _check(self):
        if self.failing:
            raise CredentialStoreError("Boom")

    def load(self):
        self._check()
        return self.token

    def save(self, token):
        self.writes.append("save")
        self._check()
        self.token = token

    def delete(self):
        self.writes.append("delete")
        self._check()
        self.token = None


@pytest.fixture(autouse=True)
def no_env_token(monkeypatch):
    monkeypatch.delenv("BOT_SPEAK_TOKEN", raising=False)


def _repository(tmp_path, store):
    return ConfigurationRepository(tmp_path / "config.json", token_store=store)


def test_saved_token_is_used_after_a_restart_and_is_not_in_the_file(tmp_path):
    store = FakeTokenStore()
    repository = _repository(tmp_path, store)
    config = build_updated_config(repository.load(), bot_token_input=f"  {SECRET}\n")

    outcome = repository.save(config)

    assert outcome.token is BotTokenSaveResult.SAVED
    assert config.discord.speak_token_origin is BotTokenOrigin.STORED
    assert config.discord.speak_token_edit is BotTokenEdit.UNCHANGED
    assert SECRET not in (tmp_path / "config.json").read_text(encoding="utf-8")
    restarted = _repository(tmp_path, store).load()
    assert restarted.discord.speak_token == SECRET
    assert restarted.discord.speak_token_origin is BotTokenOrigin.STORED


def test_stored_token_wins_over_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_SPEAK_TOKEN", "from-env")

    config = _repository(tmp_path, FakeTokenStore(SECRET)).load()

    assert config.discord.speak_token == SECRET


@pytest.mark.parametrize("contents", [None, "{broken", "[]"])
def test_stored_token_is_used_with_a_missing_or_corrupt_config(tmp_path, contents):
    if contents is not None:
        (tmp_path / "config.json").write_text(contents, encoding="utf-8")

    config = _repository(tmp_path, FakeTokenStore(SECRET)).load()

    assert config.discord.speak_token == SECRET
    assert config.discord.speak_token_origin is BotTokenOrigin.STORED


def test_environment_is_the_fallback_when_nothing_is_stored(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_SPEAK_TOKEN", " from-env ")

    config = _repository(tmp_path, FakeTokenStore()).load()

    assert config.discord.speak_token == "from-env"
    assert config.discord.speak_token_origin is BotTokenOrigin.ENVIRONMENT


@pytest.mark.parametrize("stored", [None, SECRET])
def test_saving_other_settings_does_not_write_the_store(monkeypatch, tmp_path, stored):
    monkeypatch.setenv("BOT_SPEAK_TOKEN", "from-env")
    store = FakeTokenStore(stored)
    repository = _repository(tmp_path, store)
    config = build_updated_config(repository.load(), member_id="123")

    outcome = repository.save(config)

    assert outcome.token is BotTokenSaveResult.UNCHANGED
    assert store.writes == []


def test_clear_deletes_and_falls_back_to_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_SPEAK_TOKEN", "from-env")
    store = FakeTokenStore(SECRET)
    repository = _repository(tmp_path, store)
    config = build_updated_config(repository.load(), remove_stored_bot_token=True)

    # Before saving, the form already points at what will be used.
    assert config.discord.speak_token == "from-env"
    outcome = repository.save(config)

    assert outcome.token is BotTokenSaveResult.REMOVED
    assert store.token is None
    assert config.discord.speak_token == "from-env"
    assert config.discord.speak_token_origin is BotTokenOrigin.ENVIRONMENT


def test_store_that_cannot_be_written_reports_it_and_keeps_no_plain_copy(caplog, tmp_path):
    store = FakeTokenStore(failing=True)
    repository = _repository(tmp_path, store)
    with caplog.at_level(logging.DEBUG):
        config = build_updated_config(repository.load(), bot_token_input=SECRET)
        outcome = repository.save(config)

    assert outcome.file_saved is True
    assert outcome.token is BotTokenSaveResult.SAVE_FAILED
    assert config.discord.speak_token is None
    assert SECRET not in (tmp_path / "config.json").read_text(encoding="utf-8")
    assert SECRET not in caplog.text


def test_failed_removal_is_reported_and_the_stored_token_stays_in_use(tmp_path):
    store = FakeTokenStore(SECRET)
    repository = _repository(tmp_path, store)
    config = build_updated_config(repository.load(), remove_stored_bot_token=True)
    store.delete = Mock(side_effect=CredentialStoreError("Boom"))

    outcome = repository.save(config)

    assert outcome.token is BotTokenSaveResult.REMOVE_FAILED
    assert config.discord.speak_token == SECRET


def test_failing_store_still_allows_the_environment_fallback(monkeypatch, tmp_path):
    monkeypatch.setenv("BOT_SPEAK_TOKEN", "from-env")

    config = _repository(tmp_path, FakeTokenStore(failing=True)).load()

    assert config.discord.speak_token == "from-env"


@pytest.mark.parametrize("malformed", ["two words", "tab\there", "line\nbreak", "acentuação", "nul\x00byte", "del\x7f"])
def test_malformed_token_is_rejected_from_every_source_without_echoing_it(monkeypatch, caplog, tmp_path, malformed):
    with pytest.raises(InvalidBotTokenError) as raised:
        normalize_bot_token(malformed)
    assert malformed not in str(raised.value)

    with pytest.raises(ValueError):
        build_updated_config(DesktopAppConfig.create_default(), bot_token_input=malformed)

    if "\x00" not in malformed:  # the environment cannot hold a NUL
        monkeypatch.setenv("BOT_SPEAK_TOKEN", malformed)
    with caplog.at_level(logging.DEBUG):
        config = _repository(tmp_path, FakeTokenStore(malformed)).load()

    assert config.discord.speak_token is None
    assert malformed not in caplog.text


def test_typing_a_token_and_asking_to_remove_it_is_refused():
    with pytest.raises(ValueError, match="not both"):
        build_updated_config(DesktopAppConfig.create_default(), bot_token_input=SECRET, remove_stored_bot_token=True)


def test_repr_never_shows_the_token():
    config = build_updated_config(DesktopAppConfig.create_default(), bot_token_input=SECRET)

    assert SECRET not in repr(config)


@pytest.mark.parametrize("call", ["speak", "voice_context", "voice_search"])
def test_requests_with_the_token_do_not_follow_redirects(monkeypatch, call):
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = "http://bot"
    config.discord.member_id = "20"
    config.discord.speak_token = SECRET
    response = SimpleNamespace(ok=True, status_code=302, text="", json=dict)
    send = Mock(return_value=response)
    method = "post" if call == "speak" else "get"
    monkeypatch.setattr(f"src.desktop.services.discord_bot_client.requests.{method}", send)
    client = HttpDiscordBotClient(config)

    if call == "speak":
        success = client.send_text("hello")
        message = client.get_last_error_message()
    else:
        result = client.fetch_voice_context() if call == "voice_context" else client.search_voices("a", language="pt")
        success, message = result.success, result.message

    assert success is False
    assert "redirect" in message
    send.assert_called_once()
    assert send.call_args.kwargs["allow_redirects"] is False


@pytest.mark.parametrize("call", ["speak", "voice_context", "voice_search"])
def test_request_errors_are_reported_by_type_only(monkeypatch, caplog, call):
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = "http://bot"
    config.discord.member_id = "20"
    failure = Mock(side_effect=ValueError(f"bad header {SECRET}"))
    method = "post" if call == "speak" else "get"
    monkeypatch.setattr(f"src.desktop.services.discord_bot_client.requests.{method}", failure)
    client = HttpDiscordBotClient(config)

    with caplog.at_level(logging.DEBUG):
        if call == "speak":
            client.send_text("hello")
            message = client.get_last_error_message()
        elif call == "voice_context":
            message = client.fetch_voice_context().message
        else:
            message = client.search_voices("a", language="pt").message

    assert "ValueError" in message
    assert SECRET not in message
    assert SECRET not in caplog.text


class _FakeVault:
    """Stand-in for keyring's WinVaultKeyring, which needs Windows."""

    passwords: ClassVar[dict[tuple[str, str], str]] = {}
    written_with: ClassVar[list[str]] = []
    persist = "enterprise"  # keyring's default

    def get_password(self, service, username):
        return self.passwords.get((service, username))

    def set_password(self, service, username, password):
        self.passwords[(service, username)] = password
        self.written_with.append(self.persist)

    def delete_password(self, service, username):
        del self.passwords[(service, username)]


def _install_backend(monkeypatch, backend_class):
    module = ModuleType("keyring.backends.Windows")
    monkeypatch.setattr(module, "WinVaultKeyring", backend_class, raising=False)
    monkeypatch.setitem(sys.modules, "keyring", ModuleType("keyring"))
    monkeypatch.setitem(sys.modules, "keyring.backends", ModuleType("keyring.backends"))
    monkeypatch.setitem(sys.modules, "keyring.backends.Windows", module)


def test_adapter_round_trips_through_the_windows_vault(monkeypatch):
    _FakeVault.passwords = {}
    _install_backend(monkeypatch, _FakeVault)
    store = WindowsCredentialBotTokenStore()

    store.delete()  # nothing stored: not an error
    store.save(SECRET)
    assert store.load() == SECRET
    store.delete()

    assert store.load() is None


def test_adapter_keeps_the_token_on_this_machine(monkeypatch):
    _FakeVault.passwords = {}
    _FakeVault.written_with = []
    _install_backend(monkeypatch, _FakeVault)

    WindowsCredentialBotTokenStore().save(SECRET)

    assert _FakeVault.written_with == ["local machine"]


@pytest.mark.parametrize("operation", ["load", "save", "delete"])
def test_adapter_wraps_backend_failures_without_their_text(monkeypatch, operation):
    class _BrokenVault:
        def __init__(self):
            raise OSError(f"cannot store {SECRET}")

    _install_backend(monkeypatch, _BrokenVault)
    store = WindowsCredentialBotTokenStore()
    arguments = (SECRET,) if operation == "save" else ()

    with pytest.raises(CredentialStoreError) as raised:
        getattr(store, operation)(*arguments)

    assert str(raised.value) == "OSError"


def test_adapter_without_keyring_installed_fails_as_a_store_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "keyring.backends.Windows", None)

    with pytest.raises(CredentialStoreError):
        WindowsCredentialBotTokenStore().load()


# Client messages are typed optional; these tests assert on their text.
# pyright: reportOperatorIssue=false
