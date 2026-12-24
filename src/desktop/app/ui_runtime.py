"""UI runtime coordination for the Desktop App."""

from __future__ import annotations

import logging
import queue
from collections.abc import Callable
from typing import Protocol

from src.application.dto import (
    DesktopAppRuntimeStatusDTO,
    DesktopBotActionResultDTO,
    DesktopBotVoiceContextResultDTO,
    DesktopConfigurationSaveResultDTO,
)

from ..config.desktop_config import DesktopAppConfig
from ..gui.main_window import DesktopAppMainWindow

logger = logging.getLogger(__name__)


class NotificationInfoPort(Protocol):
    """Contract needed to show tray status notifications."""

    def notify_info(self, title: str, message: str) -> None:
        """Show an informational notification."""


class HotkeyManagerLike(Protocol):
    """Contract needed for configure flows triggered from the tray."""

    def is_active(self) -> bool:
        """Return whether hotkeys are active."""
        ...

    def stop(self) -> None:
        """Pause hotkeys."""

    def start(self) -> bool:
        """Resume hotkeys."""
        ...


class NotificationFeedbackPort(Protocol):
    """Contract used to show configuration feedback."""

    def notify_error(self, title: str, message: str) -> None:
        """Show an error notification."""

    def notify_success(self, title: str, message: str) -> None:
        """Show a success notification."""


class ConfigurationCoordinatorLike(Protocol):
    """Contract for the tray-triggered configuration flow."""

    def reconfigure(
        self,
        current_config: DesktopAppConfig,
        hotkeys_were_active: bool,
        resume_hotkeys: Callable[[], None],
        notify_error: Callable[[str, str], None] | None = None,
        notify_success: Callable[[str, str], None] | None = None,
        are_hotkeys_active: Callable[[], bool] | None = None,
    ) -> tuple[DesktopAppConfig | None, bool]:
        """Run the configuration flow and return the updated config."""
        ...


class DesktopAppUIRuntimeCoordinator:
    """Own Desktop App window state, queued UI actions, and tray-triggered UI flows."""

    def __init__(self):
        self._main_loop_actions: queue.Queue[Callable[[], None]] = queue.Queue()
        self._main_window: DesktopAppMainWindow | None = None

    @property
    def action_queue(self) -> queue.Queue[Callable[[], None]]:
        return self._main_loop_actions

    @property
    def main_window(self) -> DesktopAppMainWindow | None:
        return self._main_window

    def show_main_window(
        self,
        *,
        config: DesktopAppConfig,
        on_save: Callable[[DesktopAppConfig], DesktopConfigurationSaveResultDTO],
        on_test_connection: Callable[[DesktopAppConfig], DesktopBotActionResultDTO],
        on_send_test: Callable[[DesktopAppConfig], DesktopBotActionResultDTO],
        on_refresh_voice_context: Callable[[DesktopAppConfig], DesktopBotVoiceContextResultDTO],
    ) -> None:
        """Create and show the main Desktop App window."""
        self._main_window = DesktopAppMainWindow(
            config,
            on_save=on_save,
            on_test_connection=on_test_connection,
            on_send_test=on_send_test,
            on_refresh_voice_context=on_refresh_voice_context,
            on_process_ui_actions=self.drain_queued_actions,
        )
        self._main_window.show()

    def queue(self, action: Callable[[], None]) -> None:
        """Queue a UI action to run on the main thread."""
        self._main_loop_actions.put(action)

    def show_status(
        self,
        *,
        get_status: Callable[[], DesktopAppRuntimeStatusDTO],
        notification_service: NotificationInfoPort | None,
    ) -> None:
        """Show current app status via the main window or tray notifications."""
        if self._main_window:
            self._main_window.focus()
            self._main_window.push_log("Main window brought to front from tray")
            return

        status = get_status()
        mode = "Discord" if status.discord_configured else "Local"
        hotkeys = "active" if status.hotkey_active else "inactive"
        tts = "available" if status.tts_available else "unavailable"
        summary = f"{mode} mode | Hotkeys {hotkeys} | TTS {tts}"
        logger.info("[DESKTOP_APP] Status requested: %s", summary)
        if notification_service:
            notification_service.notify_info("Desktop App", summary)

    def handle_configure(
        self,
        *,
        ensure_action_coordinators: Callable[[], None],
        get_hotkey_manager: Callable[[], HotkeyManagerLike | None],
        get_configuration_coordinator: Callable[[], ConfigurationCoordinatorLike | None],
        current_config: DesktopAppConfig,
        get_notification_service: Callable[[], NotificationFeedbackPort | None],
    ) -> tuple[DesktopAppConfig | None, bool]:
        """Handle configure requests from tray or fallback UI flow.

        Applying a configuration replaces the hotkey manager and the notification
        service, so both are looked up when used, not captured on entry.
        """
        if self._main_window:
            self._main_window.focus()
            self._main_window.push_log("Configuration action requested from tray")
            return None, False

        logger.info("[DESKTOP_APP] Opening settings...")
        ensure_action_coordinators()
        configuration_coordinator = get_configuration_coordinator()

        active_hotkey_manager = get_hotkey_manager()
        hotkeys_were_active = active_hotkey_manager is not None and active_hotkey_manager.is_active()
        if active_hotkey_manager is not None and hotkeys_were_active:
            active_hotkey_manager.stop()

        if configuration_coordinator is None:
            logger.error("[DESKTOP_APP] Configuration coordinator is unavailable")
            return None, False

        def resume_hotkeys() -> None:
            manager = get_hotkey_manager()
            if manager is not None:
                manager.start()

        def are_hotkeys_active() -> bool:
            manager = get_hotkey_manager()
            return manager is not None and manager.is_active()

        def notify_error(title: str, message: str) -> None:
            service = get_notification_service()
            if service is not None:
                service.notify_error(title, message)

        def notify_success(title: str, message: str) -> None:
            service = get_notification_service()
            if service is not None:
                service.notify_success(title, message)

        return configuration_coordinator.reconfigure(
            current_config=current_config,
            hotkeys_were_active=hotkeys_were_active,
            resume_hotkeys=resume_hotkeys,
            notify_error=notify_error,
            notify_success=notify_success,
            are_hotkeys_active=are_hotkeys_active,
        )

    def drain_queued_actions(self) -> None:
        """Run all queued UI actions without blocking the Tk main loop."""
        while True:
            try:
                action = self._main_loop_actions.get_nowait()
            except queue.Empty:
                return
            action()
