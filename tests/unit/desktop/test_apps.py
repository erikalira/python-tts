from unittest.mock import Mock, call

import pytest

from src.application.desktop_bot import (
    DESKTOP_BOT_TEST_MESSAGE,
    DesktopBotActionResult,
    DesktopBotConnectionStatus,
    DesktopBotVoiceContextResult,
    DesktopBotVoiceContextStatus,
)
from src.application.tts_execution import (
    TTS_EXECUTION_RESULT_FAILED,
    TTS_EXECUTION_RESULT_MISSING_TEXT,
    TTS_EXECUTION_RESULT_OK,
    TTSExecutionResult,
)
from src.desktop.app.desktop_actions import DesktopConfigurationCoordinator
from src.desktop.app.desktop_app import DesktopApp
from src.desktop.app.tts_runtime import (
    DesktopAppHotkeyHandler,
    DesktopAppTTSResultPresenter,
)
from src.desktop.config.desktop_config import (
    BotTokenSaveResult,
    ConfigurationSaveOutcome,
    DesktopAppConfig,
    describe_bot_token_failure,
    get_default_discord_bot_url,
)
from src.desktop.results import DesktopConfigurationSaveResult
from src.desktop.services.hotkey_services import HotkeyEvent


def test_desktop_app_hotkey_handler_processes_captured_text():
    processor = Mock()
    presenter = Mock()
    handler = DesktopAppHotkeyHandler(processor, presenter)
    event = HotkeyEvent(text="hello", character_count=7, trigger_open="{", trigger_close="}")

    handler.handle_text_captured(event)

    presenter.show_processing.assert_called_once_with("hello")
    processor.process_text.assert_called_once()
    assert processor.process_text.call_args.args == ("hello", 7)
    assert processor.process_text.call_args.kwargs["on_complete"] == presenter.present


def test_desktop_app_hotkey_handler_ignores_empty_text():
    processor = Mock()
    presenter = Mock()
    handler = DesktopAppHotkeyHandler(processor, presenter)
    event = HotkeyEvent(text="", character_count=2, trigger_open="{", trigger_close="}")

    handler.handle_text_captured(event)

    presenter.show_processing.assert_not_called()
    processor.process_text.assert_not_called()


def test_desktop_app_tts_result_presenter_notifies_success_after_tts():
    notifier = Mock()
    presenter = DesktopAppTTSResultPresenter(notifier)

    presenter.present(TTSExecutionResult(success=True, code=TTS_EXECUTION_RESULT_OK))

    notifier.notify_success.assert_called_once_with("Desktop App", "Text played successfully")


def test_desktop_app_tts_result_presenter_notifies_missing_text_error():
    notifier = Mock()
    presenter = DesktopAppTTSResultPresenter(notifier)

    presenter.present(TTSExecutionResult(success=False, code=TTS_EXECUTION_RESULT_MISSING_TEXT))

    notifier.notify_error.assert_called_once_with("Desktop App", "No valid text was captured")


def test_desktop_app_tts_result_presenter_notifies_failure():
    notifier = Mock()
    presenter = DesktopAppTTSResultPresenter(notifier)

    presenter.present(
        TTSExecutionResult(
            success=False,
            code=TTS_EXECUTION_RESULT_FAILED,
            message="Bot returned HTTP 503: service is suspended or unavailable",
        )
    )

    notifier.notify_error.assert_called_once_with(
        "Desktop App",
        "Bot returned HTTP 503: service is suspended or unavailable",
    )


def test_desktop_app_tts_result_presenter_shows_processing_message():
    notifier = Mock()
    presenter = DesktopAppTTSResultPresenter(notifier)

    presenter.show_processing("hello world")

    notifier.notify_info.assert_called_once()


def test_desktop_app_handle_configure_updates_services():
    app = DesktopApp()
    app._config = DesktopAppConfig.create_default()
    app._config_service = Mock()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.member_id = "123"
    app._config_service.get_configuration.return_value = updated_config
    app._config_repository = Mock()
    app._notification_service = Mock()
    app._update_services_config = Mock()

    app._handle_configure()

    app._config_repository.save.assert_called_once_with(updated_config)
    app._update_services_config.assert_called_once()
    app._notification_service.notify_success.assert_called_once()


def test_handle_initial_configuration_applies_updated_config_through_application_service():
    current_config = DesktopAppConfig.create_default()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.member_id = "123"
    config_service = Mock()
    config_service.get_configuration.return_value = updated_config
    configuration_application = Mock()
    configuration_application.is_configured.return_value = False
    coordinator = DesktopConfigurationCoordinator(
        config_service=config_service,
        configuration_application=configuration_application,
    )

    should_continue, returned_config = coordinator.handle_initial_configuration(current_config)

    assert should_continue is True
    assert returned_config is updated_config
    config_service.get_configuration.assert_called_once_with(current_config)
    configuration_application.apply.assert_called_once_with(updated_config)


def test_desktop_app_handle_configure_rejects_invalid_config():
    app = DesktopApp()
    app._config = DesktopAppConfig.create_default()
    app._config_service = Mock()
    invalid_config = DesktopAppConfig.create_default()
    invalid_config.discord.member_id = "abc"
    app._config_service.get_configuration.return_value = invalid_config
    app._config_repository = Mock()
    app._notification_service = Mock()
    app._update_services_config = Mock()

    app._handle_configure()

    app._config_repository.save.assert_not_called()
    app._update_services_config.assert_not_called()
    app._notification_service.notify_error.assert_called_once()


def test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open():
    app = DesktopApp()
    app._config = DesktopAppConfig.create_default()
    app._config_service = Mock()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.member_id = "123"
    app._config_service.get_configuration.return_value = updated_config
    app._config_repository = Mock()
    app._notification_service = Mock()
    app._update_services_config = Mock()
    app._hotkey_manager = Mock()
    app._hotkey_manager.is_active.side_effect = [True, False]

    app._handle_configure()

    app._hotkey_manager.stop.assert_called_once()
    assert app._hotkey_manager.start.call_count == 1


def test_desktop_app_update_services_config_rebuilds_hotkey_manager():
    app = DesktopApp(
        tts_processor_factory=Mock(return_value=Mock()),
        hotkey_manager_factory=Mock(side_effect=[Mock(), Mock()]),
        notification_service_factory=Mock(side_effect=[Mock(), Mock()]),
    )
    app._config = DesktopAppConfig.create_default()
    app._tts_processor = Mock()
    app._hotkey_manager = Mock()
    app._hotkey_manager.is_active.return_value = False
    app._notification_service = Mock()
    app._notification_service.is_available.return_value = False

    app._update_services_config(app._config)

    assert app._hotkey_manager is not None
    app._hotkey_manager.initialize.assert_called_once()


def _stateful_hotkey_manager() -> Mock:
    """A hotkey manager whose ``is_active`` follows ``start`` and ``stop``."""
    manager = Mock()
    manager.is_active.return_value = False
    manager.start.side_effect = lambda: setattr(manager.is_active, "return_value", True) or True
    manager.stop.side_effect = lambda: setattr(manager.is_active, "return_value", False)
    return manager


def test_tray_configure_leaves_only_the_rebuilt_services_in_use():
    """Applying the settings replaces the hotkey manager and the notifier mid-flow."""
    old_manager, new_manager = _stateful_hotkey_manager(), _stateful_hotkey_manager()
    old_manager.start()
    old_notifier, new_notifier = Mock(), Mock()
    app = DesktopApp(
        tts_processor_factory=lambda cfg: Mock(),
        hotkey_manager_factory=lambda cfg: new_manager,
        notification_service_factory=lambda cfg: new_notifier,
    )
    app._config = DesktopAppConfig.create_default()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.member_id = "123"
    app._config_repository = Mock()
    app._config_service = Mock()
    app._config_service.get_configuration.return_value = updated_config
    app._tts_processor = Mock()
    app._hotkey_manager = old_manager
    app._notification_service = old_notifier

    app._handle_configure()

    assert app._hotkey_manager is new_manager
    assert (old_manager.is_active(), new_manager.is_active()) == (False, True)
    new_notifier.notify_success.assert_called_once()
    old_notifier.notify_success.assert_not_called()


@pytest.mark.parametrize("save_path", ["main_window", "tray"])
def test_services_are_rebuilt_with_the_saved_configuration(save_path):
    """The next speech request must use the new settings without a restart."""
    built_with = []

    def build_processor(config):
        built_with.append(config)
        return Mock()

    app = DesktopApp(tts_processor_factory=build_processor, hotkey_manager_factory=lambda cfg: Mock())
    app._config = DesktopAppConfig.create_default()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.member_id = "123"
    app._config_repository = Mock()
    app._config_service = Mock()
    app._config_service.get_configuration.return_value = updated_config
    app._tts_processor = Mock()

    if save_path == "main_window":
        app._save_configuration_from_ui(updated_config)
    else:
        app._handle_configure()

    assert built_with == [updated_config]
    assert built_with[0] is updated_config


@pytest.mark.parametrize("token_result", [BotTokenSaveResult.SAVE_FAILED, BotTokenSaveResult.REMOVE_FAILED])
def test_token_failure_is_shown_on_every_save_path(token_result):
    outcome = ConfigurationSaveOutcome(file_saved=True, token=token_result)
    message = describe_bot_token_failure(token_result)
    config = DesktopAppConfig.create_default()
    config.discord.member_id = "123"
    config_service = Mock()
    config_service.get_configuration.return_value = config
    application = Mock()
    application.apply.return_value = outcome
    application.validate.return_value = (True, [])
    application.is_configured.return_value = False
    coordinator = DesktopConfigurationCoordinator(config_service, application)
    notify_error = Mock()
    notify_success = Mock()

    main_window = coordinator.save_from_ui(config)
    coordinator.handle_initial_configuration(DesktopAppConfig.create_default())
    coordinator.reconfigure(config, False, Mock(), notify_error=notify_error, notify_success=notify_success)

    assert main_window.success is True
    assert main_window.warning == message
    assert config_service.show_warning.call_args_list == [call("Desktop App", message)] * 2
    notify_error.assert_called_once_with("Desktop App", message)
    notify_success.assert_not_called()


def test_desktop_app_save_configuration_from_ui_applies_changes():
    app = DesktopApp()
    updated_config = DesktopAppConfig.create_default()
    updated_config.discord.bot_url = get_default_discord_bot_url()
    updated_config.discord.member_id = "123"
    app._config = DesktopAppConfig.create_default()
    app._config_repository = Mock()
    app._update_services_config = Mock()

    result = app._save_configuration_from_ui(updated_config)

    assert result == DesktopConfigurationSaveResult(
        success=True,
        message="Configuration applied successfully",
    )
    app._config_repository.save.assert_called_once_with(updated_config)
    app._update_services_config.assert_called_once()


def test_desktop_app_test_bot_connection_uses_http_client(monkeypatch):
    app = DesktopApp()
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = get_default_discord_bot_url()

    fake_client = Mock()
    fake_client.has_bot_url.return_value = True
    fake_client.check_connection.return_value = DesktopBotConnectionStatus(
        success=True,
        message="ok",
    )
    monkeypatch.setattr(app, "_bot_gateway_factory", lambda cfg: fake_client)

    result = app._test_bot_connection(config)

    assert result == DesktopBotActionResult(success=True, message="ok")
    fake_client.check_connection.assert_called_once_with()


def test_desktop_app_send_test_message_requires_discord_identifiers():
    app = DesktopApp()
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = get_default_discord_bot_url()
    config.discord.member_id = None

    result = app._send_test_message(config)

    assert result.success is False
    assert "User ID" in result.message


def test_desktop_app_send_test_message_uses_http_client(monkeypatch):
    app = DesktopApp()
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = get_default_discord_bot_url()
    config.discord.member_id = "123"

    fake_client = Mock()
    fake_client.has_bot_url.return_value = True
    fake_client.has_member_id.return_value = True
    fake_client.send_text.return_value = True
    monkeypatch.setattr(app, "_bot_gateway_factory", lambda cfg: fake_client)

    result = app._send_test_message(config)

    assert result == DesktopBotActionResult(
        success=True,
        message="Test message sent to the bot successfully",
    )
    fake_client.send_text.assert_called_once_with(DESKTOP_BOT_TEST_MESSAGE)


def test_desktop_app_send_test_message_returns_bot_error_details(monkeypatch):
    app = DesktopApp()
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = get_default_discord_bot_url()
    config.discord.member_id = "123"

    fake_client = Mock()
    fake_client.has_bot_url.return_value = True
    fake_client.has_member_id.return_value = True
    fake_client.send_text.return_value = False
    fake_client.get_last_error_message.return_value = "Bot returned HTTP 400: user is not connected to a voice channel"
    monkeypatch.setattr(app, "_bot_gateway_factory", lambda cfg: fake_client)

    result = app._send_test_message(config)

    assert result == DesktopBotActionResult(
        success=False,
        message="Bot returned HTTP 400: user is not connected to a voice channel",
    )
    fake_client.send_text.assert_called_once_with(DESKTOP_BOT_TEST_MESSAGE)


def test_desktop_app_refresh_voice_context_uses_http_client(monkeypatch):
    app = DesktopApp()
    config = DesktopAppConfig.create_default()
    config.discord.bot_url = get_default_discord_bot_url()
    config.discord.member_id = "123"

    fake_client = Mock()
    fake_client.has_bot_url.return_value = True
    fake_client.has_member_id.return_value = True
    fake_client.fetch_voice_context.return_value = DesktopBotVoiceContextStatus(
        success=True,
        message="Detected channel: Guild A / Room 1",
    )
    monkeypatch.setattr(app, "_bot_gateway_factory", lambda cfg: fake_client)

    result = app._refresh_voice_context(config)

    assert result == DesktopBotVoiceContextResult(
        success=True,
        message="Detected channel: Guild A / Room 1",
    )
    fake_client.fetch_voice_context.assert_called_once_with()
