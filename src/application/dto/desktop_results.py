"""Typed Desktop App result DTOs."""

from __future__ import annotations

from dataclasses import dataclass

from .contracts import CommunityVoiceDTO


@dataclass(frozen=True)
class DesktopVoiceSearchResultDTO:
    """Outcome of a community voice search, with the message to show the user."""

    success: bool
    message: str
    voices: tuple[CommunityVoiceDTO, ...] = ()


@dataclass(frozen=True)
class DesktopBotConnectionStatusDTO:
    """Structured health-check response from the bot runtime."""

    success: bool
    message: str


@dataclass(frozen=True)
class DesktopBotVoiceContextStatusDTO:
    """Structured voice-context response from the bot runtime."""

    success: bool
    message: str
    guild_name: str | None = None
    guild_id: int | None = None
    channel_name: str | None = None
    channel_id: int | None = None


@dataclass(frozen=True)
class DesktopBotActionResultDTO:
    """Structured result for Desktop App actions against the bot runtime."""

    success: bool
    message: str


@dataclass(frozen=True)
class DesktopBotVoiceContextResultDTO(DesktopBotActionResultDTO):
    """Structured result for Desktop App voice-context detection."""

    guild_name: str | None = None
    channel_name: str | None = None


@dataclass(frozen=True)
class DesktopConfigurationSaveResultDTO:
    """Structured result for Desktop App configuration saves from the main window.

    ``warning`` reports a part that failed while the rest was applied.
    """

    success: bool
    message: str
    warning: str | None = None
