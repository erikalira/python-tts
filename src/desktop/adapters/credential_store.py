"""Bot token storage in Windows Credential Manager, through ``keyring``."""

from __future__ import annotations

from typing import Protocol, cast

from ..config.bot_token import CredentialStoreError

_SERVICE_NAME = "HotkeyTTS"
_ACCOUNT_NAME = "bot-speak-token"


class _CredentialBackend(Protocol):
    def get_password(self, service: str, username: str) -> str | None: ...

    def set_password(self, service: str, username: str, password: str) -> None: ...

    def delete_password(self, service: str, username: str) -> None: ...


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
    def _backend() -> _CredentialBackend:
        # Imported here: keyring is a Windows-only dependency.
        from keyring.backends.Windows import WinVaultKeyring  # pyright: ignore[reportMissingImports]

        backend = WinVaultKeyring()
        # keyring defaults to enterprise persistence, which can roam with a
        # domain profile. The token stays on this machine.
        backend.persist = "local machine"
        # keyring's own signatures do not match the protocol for the type checker.
        return cast(_CredentialBackend, backend)
