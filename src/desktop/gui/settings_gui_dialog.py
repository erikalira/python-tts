"""Tk-based settings dialog for the Desktop App."""

from __future__ import annotations

import logging
import queue
import threading
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    import tkinter

from src.application.dto import CommunityVoiceDTO, DesktopVoiceSearchResultDTO
from src.application.tts_voice_catalog import TTSCatalog, TTSVoiceOption
from src.infrastructure.tts.voice_catalog import RuntimeTTSCatalog

from ..config.desktop_config import BotTokenOrigin, ConfigurationValidator, DesktopAppConfig
from ..services.discord_bot_client import HttpDiscordBotClient
from .config_dialog_contracts import ConfigInterface
from .config_dialog_presenter import ConfigDialogsPresenter
from .config_helpers import build_updated_config
from .settings_console_dialog import ConsoleConfig

logger = logging.getLogger(__name__)

_TOKEN_ORIGIN_TEXT = {
    BotTokenOrigin.STORED: "Token in use: stored in Windows Credential Manager",
    BotTokenOrigin.ENVIRONMENT: "Token in use: BOT_SPEAK_TOKEN environment variable",
    BotTokenOrigin.NONE: "Token in use: none",
}
_SEARCH_POLL_INTERVAL_MS = 100
_MAX_VOICE_TITLE_CHARS = 40
_MAX_VOICE_AUTHOR_CHARS = 20


class _TextVariable(Protocol):
    def get(self) -> str: ...

    def set(self, value: str) -> None: ...


class _FlagVariable(Protocol):
    def get(self) -> bool: ...

    def set(self, value: bool) -> None: ...


class VoiceSearchClient(Protocol):
    """What the settings dialog needs to search community voices."""

    def search_voices(self, query: str, *, language: str) -> DesktopVoiceSearchResultDTO:
        """Return the voices matching the query, or why there are none."""
        ...


def _clip(text: str, limit: int) -> str:
    """Make third-party text safe to show: printable only, truncated."""
    printable = "".join(character for character in text if character.isprintable())
    return printable if len(printable) <= limit else printable[: limit - 3] + "..."


def _voice_label(position: int, voice: CommunityVoiceDTO) -> str:
    label = f"{position}. {_clip(voice.title, _MAX_VOICE_TITLE_CHARS)}"
    if voice.author:
        label += f" - {_clip(voice.author, _MAX_VOICE_AUTHOR_CHARS)}"
    languages = _clip(", ".join(voice.languages), _MAX_VOICE_AUTHOR_CHARS)
    return f"{label} ({languages})" if languages else label


class GUIConfig(ConfigInterface):
    """GUI configuration interface."""

    _MAX_NOTEBOOK_TAB_HEIGHT = 200

    def __init__(
        self,
        tts_catalog: TTSCatalog | None = None,
        voice_search_factory: Callable[[DesktopAppConfig], VoiceSearchClient] = HttpDiscordBotClient,
    ) -> None:
        self.root: Any | None = None
        self.config: DesktopAppConfig | None = None
        self.result: DesktopAppConfig | None = None
        self._main_frame: Any | None = None
        self._button_frame: Any | None = None
        self._notebook: Any | None = None
        self._tab_scroll_pairs: list[tuple[Any, Any]] = []
        self._presenter = ConfigDialogsPresenter()
        self._tts_catalog = tts_catalog or RuntimeTTSCatalog()
        self.member_id_var: Any | None = None
        self.bot_url_var: Any | None = None
        self.engine_var: Any | None = None
        self.voice_selection_var: Any | None = None
        self.language_var: Any | None = None
        self.voice_id_var: Any | None = None
        self.rate_var: Any | None = None
        self.trigger_open_var: Any | None = None
        self.trigger_close_var: Any | None = None
        self.show_notifications_var: Any | None = None
        self.console_logs_var: Any | None = None
        self.local_tts_enabled_var: Any | None = None
        self._voice_options_by_label: dict[str, TTSVoiceOption] = {}
        self.bot_token_var: _TextVariable | None = None
        self.remove_token_var: _FlagVariable | None = None
        self.token_origin_var: _TextVariable | None = None
        self.use_discord_voice_var: _FlagVariable | None = None
        self.voice_search_var: _TextVariable | None = None
        self.voice_search_status_var: _TextVariable | None = None
        self.voice_result_var: _TextVariable | None = None
        self._voice_search_factory = voice_search_factory
        self._voice_search_thread: threading.Thread | None = None
        self._voice_search_running = False
        # object: only configure() is used, looked up at call time.
        self._voice_search_button: object = None
        self._voice_results_widget: object = None
        self._voices_by_label: dict[str, CommunityVoiceDTO] = {}

    def show_config(self, config: DesktopAppConfig) -> DesktopAppConfig | None:
        from . import tk_support as compat

        if not compat.TKINTER_AVAILABLE:
            print("Tkinter is not available, using console...")
            return ConsoleConfig().show_config(config)
        self.config = config
        self.result = None
        self.root = compat.tk.Tk()
        self.root.title("Desktop App - Configuration")
        self.root.resizable(True, True)
        self.root.protocol("WM_DELETE_WINDOW", self._cancel)
        self._create_interface()
        if hasattr(self.root, "update_idletasks"):
            self.root.update_idletasks()
        self._resize_to_selected_tab(center_window=True)
        self.root.mainloop()
        return self.result

    def _create_interface(self) -> None:
        from . import tk_support as compat

        if not self.root or not self.config:
            return
        self._main_frame = compat.ttk.Frame(self.root, padding="10")
        self._main_frame.pack(fill="both", expand=True)
        compat.ttk.Label(self._main_frame, text="Desktop App Configuration", font=("Arial", 14, "bold")).pack(
            pady=(0, 20)
        )
        self._build_config_notebook(self._main_frame)
        self._button_frame = compat.ttk.Frame(self._main_frame)
        self._button_frame.pack(fill="x", pady=(10, 0))
        compat.ttk.Button(self._button_frame, text="Save", command=self._save_config).pack(side="right", padx=(10, 0))
        compat.ttk.Button(self._button_frame, text="Cancel", command=self._cancel).pack(side="right")

    def _build_config_notebook(self, parent: Any) -> Any:
        from . import tk_support as compat

        notebook = compat.ttk.Notebook(parent)
        notebook.pack(fill="x", expand=False, pady=(0, 10))
        self._notebook = notebook

        discord_frame = self._create_scrollable_tab(notebook, "Discord")
        self._create_discord_tab(discord_frame)

        tts_frame = self._create_scrollable_tab(notebook, "TTS")
        self._create_tts_tab(tts_frame)

        hotkey_frame = self._create_scrollable_tab(notebook, "Hotkey")
        self._create_hotkey_tab(hotkey_frame)

        interface_frame = self._create_scrollable_tab(notebook, "Interface")
        self._create_interface_tab(interface_frame)
        self._fit_notebook_to_selected_tab()
        self._update_tab_scrollbars()
        if hasattr(notebook, "bind"):
            notebook.bind("<<NotebookTabChanged>>", self._handle_tab_changed)
        return notebook

    def _create_scrollable_tab(self, notebook: Any, title: str) -> Any:
        from . import tk_support as compat

        tab_container = compat.ttk.Frame(notebook)
        notebook.add(tab_container, text=title)

        canvas_factory = getattr(compat.tk, "Canvas", None)
        if canvas_factory is None:
            content_frame = compat.ttk.Frame(tab_container, padding="10")
            content_frame.pack(fill="both", expand=True)
            return content_frame

        canvas = canvas_factory(tab_container, highlightthickness=0, borderwidth=0)
        scrollbar = compat.ttk.Scrollbar(tab_container, orient="vertical", command=canvas.yview)
        content_frame = compat.ttk.Frame(canvas, padding="10")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        window_id = canvas.create_window((0, 0), window=content_frame, anchor="nw")

        def _refresh_scroll_region(_event: object = None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _sync_content_width(event: Any) -> None:
            canvas.itemconfigure(window_id, width=event.width)

        content_frame.bind("<Configure>", _refresh_scroll_region)
        canvas.bind("<Configure>", _sync_content_width)
        self._bind_mousewheel(canvas, content_frame)
        self._tab_scroll_pairs.append((canvas, scrollbar))
        return content_frame

    def _bind_mousewheel(self, canvas: Any, content_frame: Any) -> None:
        def _on_mousewheel(event: object) -> None:
            delta = getattr(event, "delta", 0)
            if delta == 0:
                return
            canvas.yview_scroll(int(-delta / 120), "units")

        def _bind(_event: object = None) -> None:
            if self.root and hasattr(self.root, "bind_all"):
                self.root.bind_all("<MouseWheel>", _on_mousewheel)

        def _unbind(_event: object = None) -> None:
            if self.root and hasattr(self.root, "unbind_all"):
                self.root.unbind_all("<MouseWheel>")

        for widget in (canvas, content_frame):
            if hasattr(widget, "bind"):
                widget.bind("<Enter>", _bind)
                widget.bind("<Leave>", _unbind)

    def _create_discord_tab(self, parent: Any) -> None:
        from . import tk_support as compat

        if not self.config:
            return
        compat.ttk.Label(parent, text="Discord User ID:").pack(anchor="w", pady=(0, 5))
        self.member_id_var = compat.tk.StringVar(value=self.config.discord.member_id or "")
        member_id_var = self.member_id_var
        member_id_entry = compat.ttk.Entry(parent, textvariable=member_id_var, width=50)
        member_id_entry.pack(fill="x", pady=(0, 10))
        if hasattr(member_id_entry, "focus_set"):
            root = self.root
            if root is not None:
                root.after(0, member_id_entry.focus_set)
        compat.ttk.Label(parent, text="Bot URL:").pack(anchor="w", pady=(0, 5))
        self.bot_url_var = compat.tk.StringVar(value=self.config.discord.bot_url)
        compat.ttk.Entry(parent, textvariable=self.bot_url_var, width=50).pack(fill="x", pady=(0, 10))
        self._create_bot_token_fields(parent)
        compat.ttk.Label(
            parent,
            text=(
                "Tip: Right-click your name in Discord, "
                "then use 'Copy ID' to get your User ID. "
                "The bot will discover the server from your current voice channel."
            ),
            wraplength=400,
            justify="left",
            font=("Arial", 8),
        ).pack(anchor="w", pady=(10, 0))

    def _create_bot_token_fields(self, parent: tkinter.Misc) -> None:
        from . import tk_support as compat

        if not self.config:
            return
        compat.ttk.Label(parent, text="New bot token (leave blank to keep the current one):").pack(
            anchor="w", pady=(0, 5)
        )
        # Never prefilled: the current token is not shown.
        self.bot_token_var = compat.tk.StringVar(value="")
        compat.ttk.Entry(parent, textvariable=self.bot_token_var, width=50, show="*").pack(fill="x", pady=(0, 5))
        self.token_origin_var = compat.tk.StringVar(value=_TOKEN_ORIGIN_TEXT[self.config.discord.speak_token_origin])
        compat.ttk.Label(parent, textvariable=self.token_origin_var, font=("Arial", 8)).pack(anchor="w")
        self.remove_token_var = compat.tk.BooleanVar(value=False)
        compat.ttk.Checkbutton(parent, text="Remove stored token", variable=self.remove_token_var).pack(
            anchor="w", pady=(0, 5)
        )
        compat.ttk.Label(
            parent,
            text=(
                "The token is sent to the Bot URL above, also when searching voices before saving. "
                "Use HTTPS for a remote bot."
            ),
            wraplength=400,
            justify="left",
            font=("Arial", 8),
        ).pack(anchor="w", pady=(0, 10))

    def show_saved_token_state(self, config: DesktopAppConfig, *, keep_input: bool) -> None:
        """Adopt a saved configuration in a form that stays open.

        ``keep_input`` leaves the typed token in place so a failed save can be
        retried; otherwise a later save would write it again.
        """
        self.config = config
        if not keep_input:
            if self.bot_token_var is not None:
                self.bot_token_var.set("")
            if self.remove_token_var is not None:
                self.remove_token_var.set(False)
        if self.token_origin_var is not None:
            self.token_origin_var.set(_TOKEN_ORIGIN_TEXT[config.discord.speak_token_origin])

    def _create_tts_tab(self, parent: Any) -> None:
        from . import tk_support as compat

        if not self.config:
            return
        self.use_discord_voice_var = compat.tk.BooleanVar(value=self.config.discord.use_discord_voice)
        compat.ttk.Checkbutton(
            parent,
            text="Use the voice configured in Discord (the settings below are not sent to the bot)",
            variable=self.use_discord_voice_var,
        ).pack(anchor="w", pady=(0, 10))
        compat.ttk.Label(parent, text="Bot voice engine:").pack(anchor="w", pady=(0, 5))
        self.engine_var = compat.tk.StringVar(value=self.config.tts.engine)
        compat.ttk.Combobox(
            parent,
            textvariable=self.engine_var,
            values=self._list_engine_values(),
            state="readonly",
        ).pack(fill="x", pady=(0, 10))
        compat.ttk.Label(
            parent,
            text=(
                "The app's main path sends text to the Discord bot. "
                "Local Windows voice is optional and lives in interface preferences."
            ),
            wraplength=420,
            justify="left",
            font=("Arial", 8),
        ).pack(anchor="w", pady=(0, 10))
        compat.ttk.Label(parent, text="Catalog voice:").pack(anchor="w", pady=(0, 5))
        self.voice_selection_var = compat.tk.StringVar(value=self._resolve_selected_voice_label())
        voice_combobox = compat.ttk.Combobox(
            parent,
            textvariable=self.voice_selection_var,
            values=self._list_voice_labels(),
            state="readonly",
        )
        voice_combobox.pack(fill="x", pady=(0, 10))
        if hasattr(voice_combobox, "bind"):
            voice_combobox.bind("<<ComboboxSelected>>", self._handle_voice_selection)
        compat.ttk.Label(
            parent,
            text=(
                "Choosing a catalog voice updates engine, language, and Voice ID automatically. "
                "The fields below remain editable for custom settings."
            ),
            wraplength=420,
            justify="left",
            font=("Arial", 8),
        ).pack(anchor="w", pady=(0, 10))
        compat.ttk.Label(parent, text="Language:").pack(anchor="w", pady=(0, 5))
        self.language_var = compat.tk.StringVar(value=self.config.tts.language)
        compat.ttk.Entry(parent, textvariable=self.language_var, width=50).pack(fill="x", pady=(0, 10))
        compat.ttk.Label(parent, text="Voice ID:").pack(anchor="w", pady=(0, 5))
        self.voice_id_var = compat.tk.StringVar(value=self.config.tts.voice_id)
        compat.ttk.Entry(parent, textvariable=self.voice_id_var, width=50).pack(fill="x", pady=(0, 10))
        self._create_voice_search_fields(parent)
        compat.ttk.Label(parent, text="Speed (50-400):").pack(anchor="w", pady=(0, 5))
        self.rate_var = compat.tk.StringVar(value=str(self.config.tts.rate))
        compat.ttk.Entry(parent, textvariable=self.rate_var, width=50).pack(fill="x", pady=(0, 10))

    def _create_voice_search_fields(self, parent: tkinter.Misc) -> None:
        from . import tk_support as compat

        compat.ttk.Label(parent, text="Search Fish Audio voices by name (blank: most used):").pack(
            anchor="w", pady=(0, 5)
        )
        self.voice_search_var = compat.tk.StringVar(value="")
        compat.ttk.Entry(parent, textvariable=self.voice_search_var, width=50).pack(fill="x", pady=(0, 5))
        search_button = compat.ttk.Button(parent, text="Search", command=self._start_voice_search)
        search_button.pack(anchor="w", pady=(0, 5))
        self._voice_search_button = search_button
        self.voice_search_status_var = compat.tk.StringVar(value="Or paste a reference_id in Voice ID.")
        compat.ttk.Label(
            parent, textvariable=self.voice_search_status_var, wraplength=420, justify="left", font=("Arial", 8)
        ).pack(anchor="w", pady=(0, 5))
        self.voice_result_var = compat.tk.StringVar(value="")
        results = compat.ttk.Combobox(parent, textvariable=self.voice_result_var, values=[], state="readonly")
        results.pack(fill="x", pady=(0, 10))
        if hasattr(results, "bind"):
            results.bind("<<ComboboxSelected>>", self._handle_voice_result_selection)
        self._voice_results_widget = results

    def _start_voice_search(self) -> None:
        """Search with the URL, token and language in the form, off the Tk thread."""
        if (
            self._voice_search_running
            or not self.root
            or not self.config
            or self.voice_search_var is None
            or self.voice_search_status_var is None
            or self.bot_url_var is None
            or self.language_var is None
        ):
            return
        try:
            search_config = build_updated_config(
                self.config,
                bot_url=self.bot_url_var.get().strip(),
                bot_token_input=self.bot_token_var.get() if self.bot_token_var is not None else "",
                remove_stored_bot_token=bool(self.remove_token_var.get()) if self.remove_token_var else False,
            )
        except ValueError as exc:
            self.voice_search_status_var.set(str(exc))
            return

        client = self._voice_search_factory(search_config)
        query = self.voice_search_var.get()
        language = self.language_var.get()
        outcomes: queue.Queue[DesktopVoiceSearchResultDTO] = queue.Queue(maxsize=1)

        def _search() -> None:
            try:
                result = client.search_voices(query, language=language)
            except Exception as exc:
                # The button must come back; the type only, never a header value.
                logger.error("[CONFIG] Voice search failed: %s", type(exc).__name__)
                result = DesktopVoiceSearchResultDTO(success=False, message="Voice search failed")
            outcomes.put(result)

        self._set_voice_search_running(True)
        self.voice_search_status_var.set("Searching...")
        self._voice_search_thread = threading.Thread(target=_search, name="desktop-app-voice-search", daemon=True)
        self._voice_search_thread.start()
        self.root.after(_SEARCH_POLL_INTERVAL_MS, lambda: self._collect_voice_search(outcomes))

    def _collect_voice_search(self, outcomes: queue.Queue[DesktopVoiceSearchResultDTO]) -> None:
        """Runs on the Tk thread until the search thread has an answer."""
        try:
            result = outcomes.get_nowait()
        except queue.Empty:
            if self.root:
                self.root.after(_SEARCH_POLL_INTERVAL_MS, lambda: self._collect_voice_search(outcomes))
            return
        self._set_voice_search_running(False)
        self._show_voice_search_result(result)

    def _set_voice_search_running(self, running: bool) -> None:
        self._voice_search_running = running
        configure = getattr(self._voice_search_button, "configure", None)
        if callable(configure):
            configure(state="disabled" if running else "normal")

    def _show_voice_search_result(self, result: DesktopVoiceSearchResultDTO) -> None:
        self._voices_by_label = {
            _voice_label(position, voice): voice for position, voice in enumerate(result.voices, start=1)
        }
        configure = getattr(self._voice_results_widget, "configure", None)
        if callable(configure):
            configure(values=list(self._voices_by_label))
        if self.voice_result_var is not None:
            self.voice_result_var.set("")
        if self.voice_search_status_var is not None:
            self.voice_search_status_var.set(result.message)

    def _handle_voice_result_selection(self, _event: object = None) -> None:
        if self.voice_result_var is None:
            return
        voice = self._voices_by_label.get(self.voice_result_var.get())
        if voice is None:
            return
        if self.engine_var is not None:
            self.engine_var.set("fish-audio")
        if self.voice_id_var is not None:
            self.voice_id_var.set(voice.reference_id)
        if self.voice_selection_var is not None:
            self.voice_selection_var.set("")

    def _create_hotkey_tab(self, parent: Any) -> None:
        from . import tk_support as compat

        if not self.config:
            return
        compat.ttk.Label(parent, text="Start trigger:").pack(anchor="w", pady=(0, 5))
        self.trigger_open_var = compat.tk.StringVar(value=self.config.hotkey.trigger_open)
        compat.ttk.Entry(parent, textvariable=self.trigger_open_var, width=50).pack(fill="x", pady=(0, 10))
        compat.ttk.Label(parent, text="End trigger:").pack(anchor="w", pady=(0, 5))
        self.trigger_close_var = compat.tk.StringVar(value=self.config.hotkey.trigger_close)
        compat.ttk.Entry(parent, textvariable=self.trigger_close_var, width=50).pack(fill="x", pady=(0, 10))
        compat.ttk.Label(
            parent,
            text=(
                f"Example: type '{self.config.hotkey.trigger_open}hello world"
                f"{self.config.hotkey.trigger_close}' to say 'hello world'"
            ),
            wraplength=400,
            font=("Arial", 8),
        ).pack(anchor="w", pady=(10, 0))

    def _create_interface_tab(self, parent: Any) -> None:
        from . import tk_support as compat

        if not self.config:
            return
        self.show_notifications_var = compat.tk.BooleanVar(value=self.config.interface.show_notifications)
        self.console_logs_var = compat.tk.BooleanVar(value=self.config.interface.console_logs)
        self.local_tts_enabled_var = compat.tk.BooleanVar(value=self.config.interface.local_tts_enabled)
        compat.ttk.Checkbutton(parent, text="Show app notifications", variable=self.show_notifications_var).pack(
            anchor="w", pady=(0, 10)
        )
        compat.ttk.Checkbutton(parent, text="Keep detailed logs in the interface", variable=self.console_logs_var).pack(
            anchor="w", pady=(0, 10)
        )
        compat.ttk.Checkbutton(
            parent,
            text="Enable optional local voice in the Windows app (pyttsx3)",
            variable=self.local_tts_enabled_var,
        ).pack(anchor="w", pady=(0, 10))
        compat.ttk.Label(
            parent,
            text=(
                "Default behavior: when opening the executable, the main window remains visible. "
                "The tray works as quick access and does not perform automatic connection checks."
            ),
            wraplength=420,
            justify="left",
            font=("Arial", 8),
        ).pack(anchor="w", pady=(10, 0))

    def _save_config(self) -> None:
        from . import tk_support as compat

        try:
            new_config = self._build_config_from_form()
            if new_config is None:
                return
            is_valid, errors = ConfigurationValidator.validate(new_config)
            if is_valid:
                self.result = new_config
                if self.root:
                    self.root.destroy()
            else:
                compat.messagebox.showerror(
                    "Validation Error",
                    self._presenter.format_validation_errors(errors),
                )
        except ValueError as exc:
            compat.messagebox.showerror("Error", f"Invalid value: {exc}")
        except Exception as exc:
            compat.messagebox.showerror("Error", f"Unexpected error: {exc}")

    def _build_config_from_form(self) -> DesktopAppConfig | None:
        member_id_var = self.member_id_var
        bot_url_var = self.bot_url_var
        engine_var = self.engine_var
        language_var = self.language_var
        voice_id_var = self.voice_id_var
        rate_var = self.rate_var
        trigger_open_var = self.trigger_open_var
        trigger_close_var = self.trigger_close_var
        show_notifications_var = self.show_notifications_var
        console_logs_var = self.console_logs_var
        local_tts_enabled_var = self.local_tts_enabled_var
        if (
            not self.config
            or member_id_var is None
            or bot_url_var is None
            or engine_var is None
            or language_var is None
            or voice_id_var is None
            or rate_var is None
            or trigger_open_var is None
            or trigger_close_var is None
            or show_notifications_var is None
            or console_logs_var is None
            or local_tts_enabled_var is None
        ):
            return None
        return build_updated_config(
            self.config,
            member_id=member_id_var.get().strip(),
            bot_url=bot_url_var.get().strip(),
            engine=engine_var.get(),
            language=language_var.get().strip(),
            voice_id=voice_id_var.get().strip(),
            rate=int(rate_var.get()),
            trigger_open=trigger_open_var.get().strip(),
            trigger_close=trigger_close_var.get().strip(),
            show_notifications=bool(show_notifications_var.get()),
            console_logs=bool(console_logs_var.get()),
            local_tts_enabled=bool(local_tts_enabled_var.get()),
            use_discord_voice=(None if self.use_discord_voice_var is None else bool(self.use_discord_voice_var.get())),
            bot_token_input="" if self.bot_token_var is None else self.bot_token_var.get(),
            remove_stored_bot_token=self.remove_token_var is not None and bool(self.remove_token_var.get()),
        )

    def _list_engine_values(self) -> list[str]:
        available_engines = {option.engine for option in self._tts_catalog.list_voice_options()}
        ordered_engines = ["gtts", "pyttsx3", "edge-tts"]
        catalog_engines = [engine for engine in ordered_engines if engine in available_engines] or ordered_engines
        # fish-audio has no catalog voices: they are searched or pasted.
        return [*catalog_engines, "fish-audio"]

    def _list_voice_labels(self) -> list[str]:
        options = self._tts_catalog.list_voice_options()
        self._voice_options_by_label = {option.label: option for option in options}
        return [option.label for option in options]

    def _resolve_selected_voice_label(self) -> str:
        if not self.config:
            return ""

        selected_option = self._tts_catalog.find_voice_option(
            engine=self.config.tts.engine,
            language=self.config.tts.language,
            voice_id=self.config.tts.voice_id,
        )
        return selected_option.label if selected_option is not None else ""

    def _handle_voice_selection(self, _event: object = None) -> None:
        if not self.voice_selection_var:
            return

        selected_label = self.voice_selection_var.get().strip()
        selected_option = self._voice_options_by_label.get(selected_label)
        if selected_option is None:
            return

        if self.engine_var is not None and hasattr(self.engine_var, "set"):
            self.engine_var.set(selected_option.engine)
        if self.language_var is not None and hasattr(self.language_var, "set"):
            self.language_var.set(selected_option.language)
        if self.voice_id_var is not None and hasattr(self.voice_id_var, "set"):
            self.voice_id_var.set(selected_option.voice_id)

    def _cancel(self) -> None:
        self.result = None
        if self.root:
            self.root.destroy()

    def _handle_tab_changed(self, _event: object = None) -> None:
        self._fit_notebook_to_selected_tab()
        self._update_tab_scrollbars()
        self._resize_to_selected_tab()

    def _fit_notebook_to_selected_tab(self) -> None:
        if not self._notebook or not hasattr(self._notebook, "update_idletasks"):
            return

        self._notebook.update_idletasks()
        selected_tab = self._notebook.select() if hasattr(self._notebook, "select") else None
        selected_widget = self._notebook.nametowidget(selected_tab) if selected_tab else None
        if selected_widget is None:
            return

        tab_height = min(selected_widget.winfo_reqheight(), self._MAX_NOTEBOOK_TAB_HEIGHT)
        if hasattr(self._notebook, "configure"):
            self._notebook.configure(height=tab_height)

    def _update_tab_scrollbars(self) -> None:
        for canvas, scrollbar in self._tab_scroll_pairs:
            if not hasattr(canvas, "update_idletasks") or not hasattr(scrollbar, "winfo_manager"):
                continue

            canvas.update_idletasks()
            scrollregion = canvas.bbox("all")
            viewport_height = canvas.winfo_height()
            content_height = 0 if scrollregion is None else scrollregion[3] - scrollregion[1]
            should_show = content_height > viewport_height + 1
            is_visible = bool(scrollbar.winfo_manager())

            if should_show and not is_visible:
                scrollbar.pack(side="right", fill="y")
            elif not should_show and is_visible:
                scrollbar.pack_forget()

    def _resize_to_selected_tab(self, center_window: bool = False) -> None:
        if not self.root or not self._main_frame or not self._notebook or not self._button_frame:
            return

        self.root.update_idletasks()
        selected_tab = self._notebook.select() if hasattr(self._notebook, "select") else None
        selected_widget = self._notebook.nametowidget(selected_tab) if selected_tab else None
        if selected_widget is None:
            return

        header_height = max(
            0,
            self._main_frame.winfo_reqheight()
            - self._notebook.winfo_reqheight()
            - self._button_frame.winfo_reqheight(),
        )
        notebook_height = self._notebook.winfo_reqheight()
        target_width = max(600, self.root.winfo_reqwidth())
        target_height = header_height + notebook_height + self._button_frame.winfo_reqheight()

        if center_window:
            x = (self.root.winfo_screenwidth() // 2) - (target_width // 2)
            y = (self.root.winfo_screenheight() // 2) - (target_height // 2)
            self.root.geometry(f"{target_width}x{target_height}+{x}+{y}")
            self.root.update_idletasks()
            self._update_tab_scrollbars()
            return

        x = self.root.winfo_x()
        y = self.root.winfo_y()
        self.root.geometry(f"{target_width}x{target_height}+{x}+{y}")
        self.root.update_idletasks()
        self._update_tab_scrollbars()
