from __future__ import annotations

"""Interfaces (abstract base classes) following Dependency Inversion Principle."""
from abc import ABC, abstractmethod
from typing import Protocol

from .entities import AudioFile, AudioQueueItem, TTSConfig


class AudioQueueStatusView(Protocol):
    """Core-facing view of queue status without depending on application DTOs."""

    @property
    def size(self) -> int:
        """Current queue size."""
        ...


class ITTSEngine(ABC):
    """Interface for text-to-speech engines."""

    @abstractmethod
    async def generate_audio(self, text: str, config: TTSConfig) -> AudioFile:
        """Generate audio file from text.

        Args:
            text: Text to convert to speech
            config: TTS configuration

        Returns:
            AudioFile object with path to generated audio
        """


class IVoiceChannel(ABC):
    """Interface for voice channel operations."""

    @abstractmethod
    async def connect(self) -> None:
        """Connect to the voice channel.

        Raises:
            VoicePermissionError: Discord refused the connection for lack of permission.
            VoiceConnectionError: The connection could not be established.
            RuntimeShuttingDownError: The process is shutting down.
        """

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from the voice channel."""

    @abstractmethod
    async def play_audio(self, audio: AudioFile) -> None:
        """Play audio in the voice channel.

        Args:
            audio: AudioFile to play

        Raises:
            VoicePermissionError: Discord refused to restore the connection for lack of permission.
            VoiceConnectionError: The connection could not be restored or was lost during playback.
            TimeoutError: Playback exceeded its limit.
        """

    @abstractmethod
    def is_connected(self) -> bool:
        """Check if connected to voice channel."""

    @abstractmethod
    def get_channel_id(self) -> int:
        """Get the channel ID."""

    @abstractmethod
    def get_channel_name(self) -> str:
        """Get the channel name."""

    @abstractmethod
    def get_guild_id(self) -> int:
        """Get the guild ID for the voice channel."""

    @abstractmethod
    def get_guild_name(self) -> str:
        """Get the guild name for the voice channel."""


class IVoiceChannelRepository(ABC):
    """Interface for finding voice channels."""

    @abstractmethod
    async def find_connected_channel(self) -> IVoiceChannel | None:
        """Find any voice channel where bot is already connected."""

    @abstractmethod
    async def find_by_member_id(self, member_id: int) -> IVoiceChannel | None:
        """Find voice channel where member is connected."""

    @abstractmethod
    async def find_by_channel_id(self, channel_id: int) -> IVoiceChannel | None:
        """Find voice channel by ID."""

    @abstractmethod
    async def find_by_guild_id(self, guild_id: int | None) -> IVoiceChannel | None:
        """Find the voice channel the bot is connected to in a guild, or None."""


class IConfigRepository(ABC):
    """Interface for guild-scoped TTS configuration management."""

    @abstractmethod
    def get_config(self, guild_id: int | None = None, user_id: int | None = None) -> TTSConfig:
        """Get resolved TTS configuration for a guild/user scope or the global default.

        May block on storage; code running on the event loop uses ``get_config_async``.
        """

    @abstractmethod
    async def get_config_async(self, guild_id: int | None = None, user_id: int | None = None) -> TTSConfig:
        """Same resolution as ``get_config``, without blocking the event loop."""

    @abstractmethod
    async def load_config_async(self, guild_id: int | None = None, user_id: int | None = None) -> TTSConfig:
        """Load resolved TTS configuration asynchronously for a guild/user scope or the global default."""

    @abstractmethod
    def set_config(self, guild_id: int, config: TTSConfig, user_id: int | None = None) -> None:
        """Set TTS configuration for a specific guild or guild/user scope."""

    @abstractmethod
    async def save_config_async(self, guild_id: int, config: TTSConfig, user_id: int | None = None) -> bool:
        """Persist TTS configuration asynchronously for a specific guild or guild/user scope."""

    @abstractmethod
    async def delete_config_async(self, guild_id: int, user_id: int | None = None) -> bool:
        """Delete TTS configuration for a specific guild or guild/user scope."""

    @abstractmethod
    async def get_effective_scope_async(self, guild_id: int | None = None, user_id: int | None = None) -> str:
        """Return whether the resolved config comes from user, guild, or default scope."""


class IAudioQueue(ABC):
    """Interface for managing audio queue per guild.

    Supports multiple users per server with FIFO queue processing.
    Separate queues per guild for multi-server support.
    """

    @abstractmethod
    async def enqueue(self, item: AudioQueueItem) -> str | None:
        """Add item to queue for its guild.

        Args:
            item: AudioQueueItem to enqueue

        Returns:
            item_id: Unique identifier for the queued item, or None if rejected
        """

    @abstractmethod
    async def dequeue(self, guild_id: int | None) -> AudioQueueItem | None:
        """Remove and return next item from guild's queue.

        Args:
            guild_id: Guild identifier

        Returns:
            Next AudioQueueItem or None if queue empty
        """

    @abstractmethod
    async def peek_next(self, guild_id: int | None) -> AudioQueueItem | None:
        """Look at next item without removing it.

        Args:
            guild_id: Guild identifier

        Returns:
            Next AudioQueueItem or None if queue empty
        """

    @abstractmethod
    async def get_queue_status(self, guild_id: int | None) -> AudioQueueStatusView:
        """Get current queue status for a guild.

        Args:
            guild_id: Guild identifier

        Returns:
            Queue details for the given guild.
        """

    @abstractmethod
    async def get_item_position(self, item_id: str) -> int:
        """Get position of specific item in any queue.

        Args:
            item_id: Item identifier to search for

        Returns:
            Position (0-indexed) or -1 if not found
        """

    @abstractmethod
    async def update_item(self, item: AudioQueueItem) -> None:
        """Persist state changes for a queued item.

        Args:
            item: AudioQueueItem with updated status/metadata.
        """

    @abstractmethod
    async def list_guild_ids(self) -> list[int | None]:
        """List guilds that currently have queued work.

        Returns:
            Guild identifiers with pending items.
        """

    @abstractmethod
    async def acquire_guild_lock(self, guild_id: int | None, owner_token: str, ttl_seconds: int = 30) -> bool:
        """Acquire the distributed processing lock for a guild.

        Args:
            guild_id: Guild identifier
            owner_token: Lock owner token
            ttl_seconds: Lock TTL

        Returns:
            True when the lock was acquired by this owner.
        """

    @abstractmethod
    async def release_guild_lock(self, guild_id: int | None, owner_token: str) -> None:
        """Release the distributed processing lock for a guild.

        Args:
            guild_id: Guild identifier
            owner_token: Lock owner token
        """

    @abstractmethod
    async def renew_guild_lock(self, guild_id: int | None, owner_token: str, ttl_seconds: int = 30) -> bool:
        """Refresh the distributed guild lock while processing is still active.

        Args:
            guild_id: Guild identifier
            owner_token: Lock owner token
            ttl_seconds: New lock TTL
        """

    @abstractmethod
    async def acquire_processing_lease(
        self,
        guild_id: int | None,
        owner_token: str,
        ttl_seconds: int = 30,
    ) -> bool:
        """Acquire the active-playback lease for a guild."""

    @abstractmethod
    async def release_processing_lease(self, guild_id: int | None, owner_token: str) -> None:
        """Release the active-playback lease for a guild."""

    @abstractmethod
    async def renew_processing_lease(
        self,
        guild_id: int | None,
        owner_token: str,
        ttl_seconds: int = 30,
    ) -> bool:
        """Refresh the active-playback lease for a guild."""

    @abstractmethod
    async def is_guild_processing(self, guild_id: int | None) -> bool:
        """Return whether the guild currently has an active playback lease."""

    @abstractmethod
    async def clear_completed(self, guild_id: int | None, older_than_seconds: int = 3600):
        """Remove completed/failed items older than threshold.

        Args:
            guild_id: Guild identifier
            older_than_seconds: Remove items older than this duration
        """

    async def ping(self) -> object:
        """Check that the backend is reachable.

        Returns the backend's reply, falsy when unhealthy, and raises when it
        cannot be reached. In-process backends have nothing to reach.
        """
        return True

    async def aclose(self) -> None:  # noqa: B027 - optional hook, no-op by default
        """Release backend connections. In-process backends hold none."""


class IAudioFileCleanup(ABC):
    """Interface for cleaning up generated audio artifacts."""

    @abstractmethod
    async def cleanup(self, audio: AudioFile) -> None:
        """Delete or release generated audio resources."""
