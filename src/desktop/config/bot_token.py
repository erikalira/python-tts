"""The bot token: where it came from, how it is edited and where it is stored."""

from __future__ import annotations

from enum import Enum
from typing import Protocol


class BotTokenOrigin(Enum):
    """Where the token in use came from."""

    NONE = "none"
    STORED = "stored"
    ENVIRONMENT = "environment"


class BotTokenEdit(Enum):
    """What the user asked to do with the stored token on the next save."""

    UNCHANGED = "unchanged"
    SET = "set"
    CLEAR = "clear"


class BotTokenSaveResult(Enum):
    """What a configuration save did with the stored token."""

    UNCHANGED = "unchanged"
    SAVED = "saved"
    REMOVED = "removed"
    SAVE_FAILED = "save_failed"
    REMOVE_FAILED = "remove_failed"


_FAILURE_MESSAGES = {
    BotTokenSaveResult.SAVE_FAILED: "The bot token was not saved to the Windows Credential Manager.",
    BotTokenSaveResult.REMOVE_FAILED: "The stored bot token was not removed from the Windows Credential Manager.",
}


def describe_bot_token_failure(result: BotTokenSaveResult) -> str | None:
    """Return the message for a failed token save or removal, else None."""
    return _FAILURE_MESSAGES.get(result)


class InvalidBotTokenError(ValueError):
    """A token that must not be sent or stored. The message never holds it."""

    def __init__(self) -> None:
        super().__init__("The bot token must contain only printable ASCII characters and no spaces")


def normalize_bot_token(value: str | None) -> str | None:
    """Return the trimmed token, or None when blank.

    Raises ``InvalidBotTokenError`` for anything that is not printable ASCII
    without whitespace: such a value cannot travel in an HTTP header, and the
    HTTP library would quote it in its own error message.
    """
    token = (value or "").strip()
    if not token:
        return None
    if not all("!" <= character <= "~" for character in token):
        raise InvalidBotTokenError
    return token


class CredentialStoreError(Exception):
    """The credential store could not be read or written."""


class BotTokenStore(Protocol):
    """Port for the operating system's storage of the bot token.

    Every method raises ``CredentialStoreError`` when the store fails.
    """

    def load(self) -> str | None:
        """Return the stored token, or None when there is none."""
        ...

    def save(self, token: str) -> None:
        """Store the token, replacing any stored one."""
        ...

    def delete(self) -> None:
        """Remove the stored token; a no-op when there is none."""
        ...


class NoBotTokenStore:
    """Store used when no adapter is injected: it holds nothing and refuses writes."""

    def load(self) -> str | None:
        return None

    def save(self, token: str) -> None:
        raise CredentialStoreError("no credential store")

    def delete(self) -> None:
        raise CredentialStoreError("no credential store")
