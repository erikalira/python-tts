"""Use cases and contracts for per-server live-stream announcements.

The contracts here (provider, repository, announcer) are implemented outside
this layer: platform adapters and persistence in ``src/infrastructure``, the
Discord announcer in ``src/presentation``. Nothing in this module knows about
Discord, Twitch or storage details.
"""

from __future__ import annotations

import logging
import re
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Protocol
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

DEFAULT_PLATFORM = "twitch"
DEFAULT_OFFLINE_THRESHOLD = 2
DEFAULT_MAX_SUBSCRIPTIONS_PER_GUILD = 50

# Hosts the bot recognizes. A host mapped to a platform without a registered
# provider is reported as "unsupported", not as garbage input.
_HOST_PLATFORMS: dict[str, str] = {
    "twitch.tv": "twitch",
    "www.twitch.tv": "twitch",
    "m.twitch.tv": "twitch",
    "kick.com": "kick",
    "www.kick.com": "kick",
    "youtube.com": "youtube",
    "www.youtube.com": "youtube",
    "m.youtube.com": "youtube",
    "youtu.be": "youtube",
}
_BARE_NAME = re.compile(r"^@?[A-Za-z0-9_]{1,64}$")


# --------------------------------------------------------------------------- #
# Value objects
# --------------------------------------------------------------------------- #


@dataclass(frozen=True, slots=True)
class ChannelRef:
    """A channel on a platform, identified by the platform's stable ID."""

    platform: str
    platform_channel_id: str
    display_name: str


@dataclass(frozen=True, slots=True)
class LiveStream:
    """A live session as reported by a platform."""

    platform: str
    platform_channel_id: str
    display_name: str
    title: str
    url: str
    category: str | None = None
    started_at: datetime | None = None


class LookupStatus(StrEnum):
    FOUND = "found"
    NOT_FOUND = "not_found"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class ChannelLookup:
    """Result of resolving user input to a platform channel."""

    status: LookupStatus
    ref: ChannelRef | None = None

    @classmethod
    def found(cls, ref: ChannelRef) -> ChannelLookup:
        return cls(LookupStatus.FOUND, ref)

    @classmethod
    def not_found(cls) -> ChannelLookup:
        return cls(LookupStatus.NOT_FOUND)

    @classmethod
    def unavailable(cls) -> ChannelLookup:
        return cls(LookupStatus.UNAVAILABLE)


@dataclass(frozen=True, slots=True)
class StatusBatch:
    """Result of one live-status query against a platform.

    On success ``statuses`` holds an entry for every requested channel:
    ``None`` means offline. A requested channel with no key is *unknown* and
    must cause no state change. A failed batch is not an observation at all.
    """

    statuses: Mapping[str, LiveStream | None] = field(default_factory=dict)
    failure_reason: str | None = None

    @property
    def failed(self) -> bool:
        return self.failure_reason is not None

    @classmethod
    def ok(cls, statuses: Mapping[str, LiveStream | None]) -> StatusBatch:
        return cls(statuses=dict(statuses))

    @classmethod
    def failure(cls, reason: str) -> StatusBatch:
        return cls(failure_reason=reason or "unknown")


class AnnounceFailure(StrEnum):
    CHANNEL_MISSING = "channel_missing"
    FORBIDDEN = "forbidden"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class AnnounceResult:
    """Outcome of posting an announcement."""

    message_id: int | None = None
    channel_id: int | None = None
    failure: AnnounceFailure | None = None

    @property
    def posted(self) -> bool:
        return self.failure is None and self.message_id is not None


class DeleteOutcome(StrEnum):
    DELETED = "deleted"
    ALREADY_GONE = "already_gone"
    FORBIDDEN = "forbidden"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class StreamSubscription:
    """A streamer registered in one server, plus its announcement state."""

    guild_id: int
    platform: str
    platform_channel_id: str
    display_name: str
    added_by: int
    live_message_id: int | None = None
    live_channel_id: int | None = None
    offline_misses: int = 0

    @property
    def is_announced(self) -> bool:
        return self.live_message_id is not None and self.live_channel_id is not None


SubscriptionKey = tuple[str, str]
"""``(platform, platform_channel_id)``."""


# --------------------------------------------------------------------------- #
# Contracts
# --------------------------------------------------------------------------- #


class StreamStatusProvider(Protocol):
    """One streaming platform. Implementations never raise for platform errors."""

    platform: str

    async def resolve_channel(self, raw: str) -> ChannelLookup:
        """Resolve a user-supplied channel name to the platform's stable channel."""
        ...

    async def live_status(self, platform_channel_ids: Sequence[str]) -> StatusBatch:
        """Report live state for the given channels, in as few calls as it can."""
        ...


class StreamNotificationRepository(Protocol):
    """Persistence for announcement channels, registrations and live state.

    The ``record_*`` and ``clear_live`` methods only update an existing
    registration. They never re-create one that ``remove_subscription`` deleted
    while an announcement was being posted.
    """

    async def get_announcement_channel(self, guild_id: int) -> int | None: ...

    async def set_announcement_channel(self, guild_id: int, channel_id: int) -> None: ...

    async def add_subscription(self, subscription: StreamSubscription) -> bool:
        """Store a registration. Return False when it already exists."""
        ...

    async def remove_subscription(
        self, guild_id: int, platform: str, platform_channel_id: str
    ) -> StreamSubscription | None:
        """Delete a registration and return the removed row, or None if absent."""
        ...

    async def list_subscriptions(self, guild_id: int) -> list[StreamSubscription]: ...

    async def list_all_subscriptions(self) -> dict[SubscriptionKey, list[StreamSubscription]]:
        """Every registration, grouped by ``(platform, platform_channel_id)``."""
        ...

    async def record_announced(
        self,
        guild_id: int,
        platform: str,
        platform_channel_id: str,
        live_channel_id: int,
        live_message_id: int,
        display_name: str,
    ) -> bool:
        """Mark a registration announced. Return False if the row no longer exists."""
        ...

    async def record_live_seen(self, guild_id: int, platform: str, platform_channel_id: str, display_name: str) -> bool:
        """Reset the offline counter and refresh the display name."""
        ...

    async def record_offline_miss(self, guild_id: int, platform: str, platform_channel_id: str) -> int | None:
        """Increment the offline counter and return it, or None if the row is gone."""
        ...

    async def clear_live(self, guild_id: int, platform: str, platform_channel_id: str) -> bool:
        """Forget the announcement message and reset the offline counter."""
        ...


class StreamAnnouncer(Protocol):
    """Posts and deletes announcement messages. Never raises for Discord errors."""

    async def post(self, guild_id: int, announcement_channel_id: int, stream: LiveStream) -> AnnounceResult: ...

    async def delete(self, channel_id: int, message_id: int) -> DeleteOutcome: ...


# --------------------------------------------------------------------------- #
# Input normalization
# --------------------------------------------------------------------------- #


class ParseStatus(StrEnum):
    OK = "ok"
    INVALID = "invalid"


@dataclass(frozen=True, slots=True)
class ParsedStreamerInput:
    status: ParseStatus
    platform: str | None = None
    name: str | None = None


_INVALID_INPUT = ParsedStreamerInput(ParseStatus.INVALID)


def parse_streamer_input(raw: str, default_platform: str = DEFAULT_PLATFORM) -> ParsedStreamerInput:
    """Turn ``ilra`` or ``https://twitch.tv/ilra`` into a platform and a name.

    The platform is only inferred here. Whether the name is valid on that
    platform is the provider's call, inside ``resolve_channel``.
    """
    text = (raw or "").strip()
    if not text or any(ch.isspace() for ch in text):
        return _INVALID_INPUT

    if "/" in text or "://" in text:
        return _parse_url(text)

    if not _BARE_NAME.match(text):
        return _INVALID_INPUT
    return ParsedStreamerInput(ParseStatus.OK, default_platform, text.lstrip("@"))


def _parse_url(text: str) -> ParsedStreamerInput:
    candidate = text if "://" in text else f"https://{text}"
    try:
        parsed = urlparse(candidate)
        host = (parsed.hostname or "").lower()
    except ValueError:
        return _INVALID_INPUT

    platform = _HOST_PLATFORMS.get(host)
    if platform is None:
        return _INVALID_INPUT

    segments = [segment for segment in parsed.path.split("/") if segment]
    if not segments:
        return _INVALID_INPUT
    # The first path segment names the channel; a leading "@" is a handle marker.
    name = segments[0].lstrip("@")
    if not name:
        return _INVALID_INPUT
    return ParsedStreamerInput(ParseStatus.OK, platform, name)


# --------------------------------------------------------------------------- #
# Management use cases
# --------------------------------------------------------------------------- #


class ConfigureStreamsChannel:
    """Store the announcement channel for a server."""

    def __init__(self, repository: StreamNotificationRepository) -> None:
        self._repository = repository

    async def execute(self, guild_id: int, channel_id: int) -> None:
        await self._repository.set_announcement_channel(guild_id, channel_id)


class AddStreamerStatus(StrEnum):
    ADDED = "added"
    ALREADY_REGISTERED = "already_registered"
    LIMIT_REACHED = "limit_reached"
    NOT_FOUND = "not_found"
    UNSUPPORTED_PLATFORM = "unsupported_platform"
    INVALID_INPUT = "invalid_input"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class AddStreamerResult:
    status: AddStreamerStatus
    ref: ChannelRef | None = None
    limit: int | None = None


class AddStreamer:
    """Register a streamer for a server after confirming the channel exists."""

    def __init__(
        self,
        repository: StreamNotificationRepository,
        providers: Mapping[str, StreamStatusProvider],
        max_subscriptions_per_guild: int = DEFAULT_MAX_SUBSCRIPTIONS_PER_GUILD,
    ) -> None:
        self._repository = repository
        self._providers = providers
        self._max_subscriptions = max_subscriptions_per_guild

    async def execute(self, guild_id: int, added_by: int, raw: str) -> AddStreamerResult:
        parsed = parse_streamer_input(raw)
        if parsed.status is not ParseStatus.OK or parsed.platform is None or parsed.name is None:
            return AddStreamerResult(AddStreamerStatus.INVALID_INPUT)

        provider = self._providers.get(parsed.platform)
        if provider is None:
            return AddStreamerResult(AddStreamerStatus.UNSUPPORTED_PLATFORM)

        lookup = await provider.resolve_channel(parsed.name)
        if lookup.status is LookupStatus.UNAVAILABLE:
            return AddStreamerResult(AddStreamerStatus.UNAVAILABLE)
        if lookup.status is not LookupStatus.FOUND or lookup.ref is None:
            return AddStreamerResult(AddStreamerStatus.NOT_FOUND)

        ref = lookup.ref
        existing = await self._repository.list_subscriptions(guild_id)
        if any(sub.platform == ref.platform and sub.platform_channel_id == ref.platform_channel_id for sub in existing):
            return AddStreamerResult(AddStreamerStatus.ALREADY_REGISTERED, ref)
        if len(existing) >= self._max_subscriptions:
            return AddStreamerResult(AddStreamerStatus.LIMIT_REACHED, ref, limit=self._max_subscriptions)

        stored = await self._repository.add_subscription(
            StreamSubscription(
                guild_id=guild_id,
                platform=ref.platform,
                platform_channel_id=ref.platform_channel_id,
                display_name=ref.display_name,
                added_by=added_by,
            )
        )
        if not stored:
            # Lost a race with a concurrent identical /streams add.
            return AddStreamerResult(AddStreamerStatus.ALREADY_REGISTERED, ref)
        return AddStreamerResult(AddStreamerStatus.ADDED, ref)


class RemoveStreamerStatus(StrEnum):
    REMOVED = "removed"
    NOT_REGISTERED = "not_registered"
    UNSUPPORTED_PLATFORM = "unsupported_platform"
    INVALID_INPUT = "invalid_input"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class RemoveStreamerResult:
    status: RemoveStreamerStatus
    ref: ChannelRef | None = None
    announcement_deleted: bool = False


class RemoveStreamer:
    """Unregister a streamer and delete its active announcement.

    The input is resolved through the provider to the stable channel ID. The
    stored display name is never matched: it goes stale when the streamer
    renames the channel while offline.
    """

    def __init__(
        self,
        repository: StreamNotificationRepository,
        providers: Mapping[str, StreamStatusProvider],
        announcer: StreamAnnouncer,
    ) -> None:
        self._repository = repository
        self._providers = providers
        self._announcer = announcer

    async def execute(self, guild_id: int, raw: str) -> RemoveStreamerResult:
        parsed = parse_streamer_input(raw)
        if parsed.status is not ParseStatus.OK or parsed.platform is None or parsed.name is None:
            return RemoveStreamerResult(RemoveStreamerStatus.INVALID_INPUT)

        provider = self._providers.get(parsed.platform)
        if provider is None:
            return RemoveStreamerResult(RemoveStreamerStatus.UNSUPPORTED_PLATFORM)

        lookup = await provider.resolve_channel(parsed.name)
        if lookup.status is LookupStatus.UNAVAILABLE:
            return RemoveStreamerResult(RemoveStreamerStatus.UNAVAILABLE)
        if lookup.status is not LookupStatus.FOUND or lookup.ref is None:
            return RemoveStreamerResult(RemoveStreamerStatus.NOT_REGISTERED)

        ref = lookup.ref
        removed = await self._repository.remove_subscription(guild_id, ref.platform, ref.platform_channel_id)
        if removed is None:
            return RemoveStreamerResult(RemoveStreamerStatus.NOT_REGISTERED, ref)

        deleted = False
        if removed.live_channel_id is not None and removed.live_message_id is not None:
            outcome = await self._announcer.delete(removed.live_channel_id, removed.live_message_id)
            deleted = outcome is DeleteOutcome.DELETED
            if outcome in (DeleteOutcome.FORBIDDEN, DeleteOutcome.FAILED):
                logger.warning(
                    "[STREAMS] Could not delete announcement for removed streamer %s/%s in guild %s: %s",
                    ref.platform,
                    ref.platform_channel_id,
                    guild_id,
                    outcome.value,
                )
        return RemoveStreamerResult(RemoveStreamerStatus.REMOVED, ref, announcement_deleted=deleted)


@dataclass(frozen=True, slots=True)
class StreamListing:
    announcement_channel_id: int | None
    subscriptions: tuple[StreamSubscription, ...]


class ListStreamers:
    """Show the announcement channel and the registrations with their live state."""

    def __init__(self, repository: StreamNotificationRepository) -> None:
        self._repository = repository

    async def execute(self, guild_id: int) -> StreamListing:
        channel_id = await self._repository.get_announcement_channel(guild_id)
        subscriptions = await self._repository.list_subscriptions(guild_id)
        ordered = sorted(subscriptions, key=lambda sub: (sub.platform, sub.display_name.lower()))
        return StreamListing(channel_id, tuple(ordered))


# --------------------------------------------------------------------------- #
# Poll cycle
# --------------------------------------------------------------------------- #


@dataclass(slots=True)
class PollSummary:
    """Counts for one check, for logging."""

    channels_checked: int = 0
    platforms_failed: int = 0
    announced: int = 0
    deleted: int = 0
    errors: int = 0


class PollStreamsOnce:
    """One check: compare fresh platform state with persisted state and act.

    Provider failures are not observations. A subscription whose channel is
    missing from a successful batch is treated as unknown and left untouched.
    Every subscription is handled in isolation so one bad server cannot abort
    the cycle.
    """

    def __init__(
        self,
        repository: StreamNotificationRepository,
        providers: Mapping[str, StreamStatusProvider],
        announcer: StreamAnnouncer,
        offline_threshold: int = DEFAULT_OFFLINE_THRESHOLD,
    ) -> None:
        self._repository = repository
        self._providers = providers
        self._announcer = announcer
        self._offline_threshold = max(1, offline_threshold)
        # Keys whose post failure was already logged at warning level, so a
        # deleted channel does not log a warning every 60 seconds.
        self._reported_post_failures: set[tuple[int, str, str]] = set()

    async def execute(self) -> PollSummary:
        summary = PollSummary()
        grouped = await self._repository.list_all_subscriptions()

        by_platform: dict[str, list[str]] = defaultdict(list)
        for platform, channel_id in grouped:
            by_platform[platform].append(channel_id)

        channel_cache: dict[int, int | None] = {}
        for platform, channel_ids in by_platform.items():
            provider = self._providers.get(platform)
            if provider is None:
                logger.warning("[STREAMS] No provider registered for platform %s; skipping", platform)
                continue

            summary.channels_checked += len(channel_ids)
            try:
                batch = await provider.live_status(channel_ids)
            except Exception:
                logger.exception("[STREAMS] Provider %s raised during live_status", platform)
                summary.platforms_failed += 1
                continue
            if batch.failed:
                logger.warning("[STREAMS] Provider %s check failed (%s); no changes", platform, batch.failure_reason)
                summary.platforms_failed += 1
                continue

            for channel_id in channel_ids:
                if channel_id not in batch.statuses:
                    continue  # unknown: no change
                live = batch.statuses[channel_id]
                for subscription in grouped[(platform, channel_id)]:
                    try:
                        await self._apply(subscription, live, channel_cache, summary)
                    except Exception:
                        summary.errors += 1
                        logger.exception(
                            "[STREAMS] Failed to process %s/%s in guild %s",
                            platform,
                            channel_id,
                            subscription.guild_id,
                        )
        return summary

    async def _apply(
        self,
        sub: StreamSubscription,
        live: LiveStream | None,
        channel_cache: dict[int, int | None],
        summary: PollSummary,
    ) -> None:
        if live is not None:
            if sub.is_announced:
                if sub.offline_misses > 0 or sub.display_name != live.display_name:
                    await self._repository.record_live_seen(
                        sub.guild_id, sub.platform, sub.platform_channel_id, live.display_name
                    )
                return
            await self._announce(sub, live, channel_cache, summary)
            return

        if not sub.is_announced:
            return
        misses = await self._repository.record_offline_miss(sub.guild_id, sub.platform, sub.platform_channel_id)
        if misses is None or misses < self._offline_threshold:
            return
        await self._retire(sub, summary)

    async def _announce(
        self,
        sub: StreamSubscription,
        live: LiveStream,
        channel_cache: dict[int, int | None],
        summary: PollSummary,
    ) -> None:
        if sub.guild_id not in channel_cache:
            channel_cache[sub.guild_id] = await self._repository.get_announcement_channel(sub.guild_id)
        announcement_channel = channel_cache[sub.guild_id]
        if announcement_channel is None:
            return

        failure_key = (sub.guild_id, sub.platform, sub.platform_channel_id)
        result = await self._announcer.post(sub.guild_id, announcement_channel, live)
        if not result.posted or result.message_id is None:
            level = logging.DEBUG if failure_key in self._reported_post_failures else logging.WARNING
            self._reported_post_failures.add(failure_key)
            logger.log(
                level,
                "[STREAMS] Could not post announcement for %s/%s in guild %s: %s",
                sub.platform,
                sub.platform_channel_id,
                sub.guild_id,
                result.failure.value if result.failure else "unknown",
            )
            return
        self._reported_post_failures.discard(failure_key)

        posted_in = result.channel_id if result.channel_id is not None else announcement_channel
        try:
            recorded = await self._repository.record_announced(
                sub.guild_id,
                sub.platform,
                sub.platform_channel_id,
                posted_in,
                result.message_id,
                live.display_name,
            )
        except Exception:
            logger.error(
                "[STREAMS] Posted announcement %s for %s/%s in guild %s but could not persist it; "
                "the next check may post a duplicate",
                result.message_id,
                sub.platform,
                sub.platform_channel_id,
                sub.guild_id,
            )
            raise
        if not recorded:
            # The registration was removed while the post was in flight.
            await self._announcer.delete(posted_in, result.message_id)
            return
        summary.announced += 1

    async def _retire(self, sub: StreamSubscription, summary: PollSummary) -> None:
        if sub.live_channel_id is None or sub.live_message_id is None:
            return
        outcome = await self._announcer.delete(sub.live_channel_id, sub.live_message_id)
        if outcome is DeleteOutcome.FAILED:
            logger.warning(
                "[STREAMS] Could not delete announcement %s for %s/%s in guild %s; will retry",
                sub.live_message_id,
                sub.platform,
                sub.platform_channel_id,
                sub.guild_id,
            )
            return
        if outcome is DeleteOutcome.FORBIDDEN:
            # Retrying cannot succeed until an admin fixes permissions, and keeping
            # the state would block the next live announcement for this streamer.
            logger.warning(
                "[STREAMS] Not allowed to delete announcement %s in channel %s (guild %s); forgetting it",
                sub.live_message_id,
                sub.live_channel_id,
                sub.guild_id,
            )
        await self._repository.clear_live(sub.guild_id, sub.platform, sub.platform_channel_id)
        summary.deleted += 1
