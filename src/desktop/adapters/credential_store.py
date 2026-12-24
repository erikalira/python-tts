"""Bot token storage in Windows Credential Manager, through ``keyring``."""

from __future__ import annotations

from typing import Any

from ..config.bot_token import CredentialStoreError

_SERVICE_NAME = "HotkeyTTS"
_ACCOUNT_NAME = "bot-speak-token"


class WindowsCredentialBotTokenStore:
    """``BotTokenStore`` backed by Windows Credential Manager.

    The backend is instantiated explicitly instead of going through
    ``keyring.get_keyring()``, so configuration or a plugin cannot redirect the
    token to a plain-text backend.
    """

    def load(self) -> str | None:
        try:
            return self._backend().get_password(_SERVICE_NAME, _ACCOUNT_NAME)
        except Exception as exc:
            # The backend raises pywin32, import and keyring errors alike. Only
            # the type is kept: an error text could carry the value.
            raise CredentialStoreError(type(exc).__name__) from None

    def save(self, token: str) -> None:
        try:
            self._backend().set_password(_SERVICE_NAME, _ACCOUNT_NAME, token)
        except Exception as exc:
            raise CredentialStoreError(type(exc).__name__) from None

    def delete(self) -> None:
        try:
            backend = self._backend()
            if backend.get_password(_SERVICE_NAME, _ACCOUNT_NAME) is None:
                return
            backend.delete_password(_SERVICE_NAME, _ACCOUNT_NAME)
        except Exception as exc:
            raise CredentialStoreError(type(exc).__name__) from None

    @staticmethod
    def _backend() -> Any:
        # Imported here: keyring is a Windows-only dependency.
        from keyring.backends.Windows import WinVaultKeyring

        return WinVaultKeyring()
