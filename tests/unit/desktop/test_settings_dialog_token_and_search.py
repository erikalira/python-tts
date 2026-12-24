"""Token fields, Fish Audio selection and voice search in the settings dialog."""

import queue
from types import SimpleNamespace
from typing import ClassVar
from unittest.mock import Mock

import pytest

from src.application.dto import CommunityVoiceDTO, DesktopVoiceSearchResultDTO
from src.desktop.config.desktop_config import BotTokenEdit, BotTokenOrigin, DesktopAppConfig
from src.desktop.gui import tk_support
from src.desktop.gui.settings_gui_dialog import GUIConfig
from tests.conftest import MockTTSCatalog
from tests.unit.desktop.test_config_dialogs import DummyRoot, DummyWidget, build_fake_tk_module

REFERENCE_ID = "0123456789abcdef0123456789abcdef"


class RecordingWidget(DummyWidget):
    created: ClassVar[list["RecordingWidget"]] = []

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.options = dict(kwargs)
        self.bindings = {}
        RecordingWidget.created.append(self)

    def bind(self, event, handler):
        self.bindings[event] = handler

    def configure(self, **kwargs):
        self.options.update(kwargs)


@pytest.fixture
def widgets(monkeypatch):
    RecordingWidget.created = []
    names = ("Frame", "Label", "LabelFrame", "Entry", "Button", "Checkbutton", "Scrollbar", "Combobox", "Notebook")
    monkeypatch.setattr(tk_support, "tk", build_fake_tk_module())
    monkeypatch.setattr(tk_support, "ttk", SimpleNamespace(**dict.fromkeys(names, RecordingWidget)))
    return RecordingWidget.created


def _dialog(client=None) -> GUIConfig:
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = "http://saved-bot"
    config.discord.member_id = "20"
    config.discord.speak_token = "current-token"
    config.discord.speak_token_origin = BotTokenOrigin.STORED
    gui = GUIConfig(tts_catalog=MockTTSCatalog(), voice_search_factory=lambda cfg: client)
    gui.root = DummyRoot()
    gui.config = config
    gui._create_interface()
    return gui


def _finish_search(gui: GUIConfig) -> None:
    """Wait for the worker, then run what the dialog scheduled on the Tk thread."""
    assert gui._voice_search_thread is not None
    gui._voice_search_thread.join(timeout=5)
    _delay, callback = gui.root.after_calls[-1]
    callback()


def test_token_field_is_masked_and_never_prefilled(widgets):
    gui = _dialog()

    assert gui.bot_token_var.get() == ""
    assert gui.remove_token_var.get() is False
    assert "Credential Manager" in gui.token_origin_var.get()
    masked = [widget for widget in widgets if widget.options.get("show") == "*"]
    assert len(masked) == 1
    assert all("current-token" not in str(widget.options) for widget in widgets)


def test_form_carries_the_token_edit(widgets):
    gui = _dialog()

    assert gui._build_config_from_form().discord.speak_token_edit is BotTokenEdit.UNCHANGED

    gui.bot_token_var.set("typed-token")
    built = gui._build_config_from_form()
    assert (built.discord.speak_token_edit, built.discord.speak_token) == (BotTokenEdit.SET, "typed-token")

    gui.bot_token_var.set("")
    gui.remove_token_var.set(True)
    assert gui._build_config_from_form().discord.speak_token_edit is BotTokenEdit.CLEAR


def test_form_carries_the_discord_voice_option(widgets):
    gui = _dialog()
    gui.use_discord_voice_var.set(True)

    assert gui._build_config_from_form().discord.use_discord_voice is True


def test_saved_token_state_clears_the_input_unless_the_save_failed(widgets):
    gui = _dialog()
    gui.bot_token_var.set("typed-token")
    saved = DesktopAppConfig.create_default()
    saved.discord.speak_token_origin = BotTokenOrigin.NONE

    gui.show_saved_token_state(saved, keep_input=True)
    assert gui.bot_token_var.get() == "typed-token"
    assert gui.token_origin_var.get().endswith("none")

    gui.show_saved_token_state(saved, keep_input=False)
    assert gui.bot_token_var.get() == ""


def test_search_uses_the_form_and_picking_a_voice_fills_it(widgets):
    voice = CommunityVoiceDTO(
        reference_id=REFERENCE_ID, title="Nar\x1brator " + "x" * 100, languages=("en",), author="someone"
    )
    client = Mock()
    client.search_voices.return_value = DesktopVoiceSearchResultDTO(success=True, message="1 voices", voices=(voice,))
    built_with = []
    gui = _dialog()
    gui._voice_search_factory = lambda cfg: built_with.append(cfg) or client
    gui.bot_url_var.set("http://typed-bot")
    gui.bot_token_var.set("typed-token")
    gui.language_var.set("pt-BR")
    gui.voice_search_var.set("narrator")

    gui._start_voice_search()

    assert gui._voice_search_button.options["state"] == "disabled"
    assert gui.voice_search_status_var.get() == "Searching..."
    _finish_search(gui)

    assert (built_with[0].discord.bot_url, built_with[0].discord.speak_token) == ("http://typed-bot", "typed-token")
    client.search_voices.assert_called_once_with("narrator", language="pt-BR")
    assert gui._voice_search_button.options["state"] == "normal"
    assert gui.voice_search_status_var.get() == "1 voices"
    (label,) = gui._voice_results_widget.options["values"]
    assert "\x1b" not in label
    assert len(label) < 80

    gui.voice_result_var.set(label)
    gui._handle_voice_result_selection()

    built = gui._build_config_from_form()
    assert (built.tts.engine, built.tts.voice_id) == ("fish-audio", REFERENCE_ID)


def test_search_controls_are_wired_to_their_handlers(widgets):
    gui = _dialog()

    assert gui._voice_search_button.options["command"] == gui._start_voice_search
    assert gui._voice_results_widget.bindings["<<ComboboxSelected>>"] == gui._handle_voice_result_selection


def test_search_keeps_polling_while_the_request_runs(widgets):
    gui = _dialog(Mock())
    gui._voice_search_factory = lambda cfg: Mock()
    pending = queue.Queue()
    scheduled = len(gui.root.after_calls)

    gui._collect_voice_search(pending)

    assert len(gui.root.after_calls) == scheduled + 1


def test_unexpected_search_error_frees_the_button(widgets):
    client = Mock()
    client.search_voices.side_effect = RuntimeError("boom")
    gui = _dialog(client)

    gui._start_voice_search()
    _finish_search(gui)

    assert gui._voice_search_button.options["state"] == "normal"
    assert gui.voice_search_status_var.get() == "Voice search failed"


def test_search_with_a_malformed_token_explains_and_sends_nothing(widgets):
    client = Mock()
    gui = _dialog(client)
    gui.bot_token_var.set("two words")

    gui._start_voice_search()

    client.search_voices.assert_not_called()
    assert "printable ASCII" in gui.voice_search_status_var.get()
    assert "two words" not in gui.voice_search_status_var.get()


def test_engine_picker_offers_fish_audio():
    assert "fish-audio" in GUIConfig(tts_catalog=MockTTSCatalog())._list_engine_values()


# The dialog's variables and widgets are optional until built, and are fakes here.
# pyright: reportOptionalMemberAccess=false, reportAttributeAccessIssue=false, reportArgumentType=false
