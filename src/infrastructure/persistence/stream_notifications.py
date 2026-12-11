"""Persistence adapters for stream-notification settings, registrations and live state."""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import os
import tempfile
from collections import defaultdict
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, TypedDict, TypeGuard, TypeVar

from src.application.stream_notifications import StreamSubscription, SubscriptionKey
from src.core.parsed_values import coerce_int, is_json_array, is_json_object, require_json_object

logger = logging.getLogger(__name__)

try:  # pragma: no cover - import availability is validated through behavior
    import psycopg
except ImportError:  # pragma: no cover - exercised via backend validation paths
    psycopg = None

# The counter only matters up to the poller's threshold; the cap keeps it inside
# the SMALLINT column when a delete keeps failing and is retried.
_MAX_OFFLINE_MISSES = 100

_SUBSCRIPTION_COLUMNS = (
    "guild_id, platform, platform_channel_id, display_name, added_by, live_message_id, live_channel_id, offline_misses"
)


_Result = TypeVar("_Result")


class _Registration(TypedDict):
    """One entry of ``subscriptions`` as this module writes it."""

    platform: str
    platform_channel_id: str
    display_name: str
    added_by: int
    live_message_id: int | None
    live_channel_id: int | None
    offline_misses: int


def _is_row(value: object) -> TypeGuard[Sequence[object]]:
    return isinstance(value, Sequence)


def _require_row(value: object) -> Sequence[object]:
    if not _is_row(value):
        raise TypeError(f"database row is a '{type(value).__name__}', not a sequence")
    return value


def _registrations(state: dict[str, object]) -> list[object]:
    """The registration list of a state returned by ``_read_state``, which guarantees it is one."""
    subscriptions = state["subscriptions"]
    if not is_json_array(subscriptions):
        raise TypeError("'subscriptions' is not a list")
    return subscriptions


def _group(subscriptions: list[StreamSubscription]) -> dict[SubscriptionKey, list[StreamSubscription]]:
    grouped: dict[SubscriptionKey, list[StreamSubscription]] = defaultdict(list)
    for subscription in subscriptions:
        grouped[(subscription.platform, subscription.platform_channel_id)].append(subscription)
    return dict(grouped)


class JSONStreamNotificationRepository:
    """One JSON file per guild: ``<storage_dir>/stream_notifications/<guild_id>.json``.

    The file changes on every live/offline transition, and it holds the message
    IDs that stop announcements being orphaned, so writes go to a temporary
    file that replaces the original atomically. A per-guild lock serializes the
    read-modify-write cycle so concurrent updates cannot lose each other.
    """

    def __init__(self, storage_dir: str = "configs"):
        self._dir = Path(storage_dir) / "stream_notifications"
        self._dir.mkdir(parents=True, exist_ok=True)
        self._locks: dict[int, asyncio.Lock] = {}

    # -- file handling ------------------------------------------------------ #

    def _path(self, guild_id: int) -> Path:
        return self._dir / f"{int(guild_id)}.json"

    def _lock(self, guild_id: int) -> asyncio.Lock:
        lock = self._locks.get(guild_id)
        if lock is None:
            lock = self._locks[guild_id] = asyncio.Lock()
        return lock

    def _read_state(self, guild_id: int) -> dict[str, object]:
        path = self._path(guild_id)
        empty: dict[str, object] = {"announcement_channel_id": None, "subscriptions": []}
        try:
            with open(path, encoding="utf-8") as file:
                data: object = json.load(file)
        except FileNotFoundError:
            return empty
        except (OSError, json.JSONDecodeError) as exc:
            logger.error("[STREAMS] Failed to read %s: %s", path, exc)
            self._set_corrupt_file_aside(path)
            return empty

        if not is_json_object(data) or not is_json_array(data.get("subscriptions", [])):
            logger.error("[STREAMS] Unexpected structure in %s", path)
            self._set_corrupt_file_aside(path)
            return empty
        data.setdefault("announcement_channel_id", None)
        data.setdefault("subscriptions", [])
        return data

    def _set_corrupt_file_aside(self, path: Path) -> None:
        """Keep an unreadable file for inspection instead of overwriting it later."""
        aside = path.with_name(path.name + ".corrupt")
        try:
            os.replace(path, aside)
            logger.error("[STREAMS] Moved unreadable file to %s", aside)
        except OSError as exc:
            logger.error("[STREAMS] Could not move unreadable file %s aside: %s", path, exc)

    def _write_state(self, guild_id: int, state: dict[str, object]) -> None:
        path = self._path(guild_id)
        fd, tmp_name = tempfile.mkstemp(dir=self._dir, prefix=f"{int(guild_id)}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                json.dump(state, file, indent=2)
                file.flush()
                os.fsync(file.fileno())
            os.replace(tmp_name, path)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp_name)
            raise

    @staticmethod
    def _to_subscription(guild_id: int, raw: object) -> StreamSubscription | None:
        try:
            if not is_json_object(raw):
                raise TypeError("registration is not an object")
            return StreamSubscription(
                guild_id=guild_id,
                platform=str(raw["platform"]),
                platform_channel_id=str(raw["platform_channel_id"]),
                display_name=str(raw["display_name"]),
                added_by=coerce_int(raw.get("added_by", 0)),
                live_message_id=_optional_int(raw.get("live_message_id")),
                live_channel_id=_optional_int(raw.get("live_channel_id")),
                offline_misses=coerce_int(raw.get("offline_misses", 0)),
            )
        except (KeyError, TypeError, ValueError) as exc:
            logger.error("[STREAMS] Skipping malformed registration in guild %s: %s", guild_id, exc)
            return None

    @staticmethod
    def _find(state: dict[str, object], platform: str, platform_channel_id: str) -> dict[str, object] | None:
        for entry in _registrations(state):
            raw = require_json_object(entry)
            if raw.get("platform") == platform and str(raw.get("platform_channel_id")) == platform_channel_id:
                return raw
        return None

    async def _mutate(self, guild_id: int, change: Callable[[dict[str, object]], tuple[_Result, bool]]) -> _Result:
        """Apply ``change`` to the guild state under its lock; write only if it reports a change."""

        def run() -> _Result:
            state = self._read_state(guild_id)
            result, changed = change(state)
            if changed:
                self._write_state(guild_id, state)
            return result

        async with self._lock(guild_id):
            return await asyncio.to_thread(run)

    # -- contract ----------------------------------------------------------- #

    async def get_announcement_channel(self, guild_id: int) -> int | None:
        state = await asyncio.to_thread(self._read_state, guild_id)
        return _optional_int(state.get("announcement_channel_id"))

    async def set_announcement_channel(self, guild_id: int, channel_id: int) -> None:
        def change(state: dict[str, object]) -> tuple[None, bool]:
            state["announcement_channel_id"] = int(channel_id)
            return None, True

        await self._mutate(guild_id, change)

    async def add_subscription(self, subscription: StreamSubscription) -> bool:
        def change(state: dict[str, object]) -> tuple[bool, bool]:
            if self._find(state, subscription.platform, subscription.platform_channel_id) is not None:
                return False, False
            registration: _Registration = {
                "platform": subscription.platform,
                "platform_channel_id": subscription.platform_channel_id,
                "display_name": subscription.display_name,
                "added_by": subscription.added_by,
                "live_message_id": subscription.live_message_id,
                "live_channel_id": subscription.live_channel_id,
                "offline_misses": subscription.offline_misses,
            }
            _registrations(state).append(registration)
            return True, True

        return await self._mutate(subscription.guild_id, change)

    async def remove_subscription(
        self, guild_id: int, platform: str, platform_channel_id: str
    ) -> StreamSubscription | None:
        def change(state: dict[str, object]) -> tuple[StreamSubscription | None, bool]:
            raw = self._find(state, platform, platform_channel_id)
            if raw is None:
                return None, False
            _registrations(state).remove(raw)
            return self._to_subscription(guild_id, raw), True

        return await self._mutate(guild_id, change)

    async def list_subscriptions(self, guild_id: int) -> list[StreamSubscription]:
        state = await asyncio.to_thread(self._read_state, guild_id)
        parsed = (self._to_subscription(guild_id, raw) for raw in _registrations(state))
        return [sub for sub in parsed if sub is not None]

    async def list_all_subscriptions(self) -> dict[SubscriptionKey, list[StreamSubscription]]:
        def load() -> list[StreamSubscription]:
            collected: list[StreamSubscription] = []
            for path in sorted(self._dir.glob("*.json")):
                try:
                    guild_id = int(path.stem)
                except ValueError:
                    continue
                for raw in _registrations(self._read_state(guild_id)):
                    sub = self._to_subscription(guild_id, raw)
                    if sub is not None:
                        collected.append(sub)
            return collected

        return _group(await asyncio.to_thread(load))

    def _update_existing(
        self,
        guild_id: int,
        platform: str,
        platform_channel_id: str,
        apply: Callable[[dict[str, object]], _Result],
    ) -> Callable[[dict[str, object]], tuple[_Result | None, bool]]:
        """Build a ``change`` that touches an existing row only and never creates one."""

        def change(state: dict[str, object]) -> tuple[_Result | None, bool]:
            raw = self._find(state, platform, platform_channel_id)
            if raw is None:
                return None, False
            return apply(raw), True

        return change

    async def record_announced(
        self,
        guild_id: int,
        platform: str,
        platform_channel_id: str,
        live_channel_id: int,
        live_message_id: int,
        display_name: str,
    ) -> bool:
        def apply(raw: dict[str, object]) -> bool:
            raw.update(
                live_channel_id=int(live_channel_id),
                live_message_id=int(live_message_id),
                display_name=display_name,
                offline_misses=0,
            )
            return True

        return bool(await self._mutate(guild_id, self._update_existing(guild_id, platform, platform_channel_id, apply)))

    async def record_live_seen(self, guild_id: int, platform: str, platform_channel_id: str, display_name: str) -> bool:
        def apply(raw: dict[str, object]) -> bool:
            raw.update(display_name=display_name, offline_misses=0)
            return True

        return bool(await self._mutate(guild_id, self._update_existing(guild_id, platform, platform_channel_id, apply)))

    async def record_offline_miss(self, guild_id: int, platform: str, platform_channel_id: str) -> int | None:
        def change(state: dict[str, object]) -> tuple[int | None, bool]:
            raw = self._find(state, platform, platform_channel_id)
            if raw is None or raw.get("live_message_id") is None:
                return None, False
            misses = min(coerce_int(raw.get("offline_misses", 0)) + 1, _MAX_OFFLINE_MISSES)
            raw["offline_misses"] = misses
            return misses, True

        return await self._mutate(guild_id, change)

    async def clear_live(self, guild_id: int, platform: str, platform_channel_id: str) -> bool:
        def apply(raw: dict[str, object]) -> bool:
            raw.update(live_message_id=None, live_channel_id=None, offline_misses=0)
            return True

        return bool(await self._mutate(guild_id, self._update_existing(guild_id, platform, platform_channel_id, apply)))


class PostgreSQLStreamNotificationRepository:
    """Postgres storage for ``stream_notification_settings`` and ``stream_subscriptions``.

    Errors propagate: the poller isolates them per registration and the command
    handlers report them, so nothing here turns a failed write into a quiet
    ``False``. The ``record_*`` methods are plain ``UPDATE`` statements, so a row
    that ``remove_subscription`` deleted is never re-created.
    """

    def __init__(
        self,
        database_url: str,
        connection_factory: Callable[[], Any] | None = None,
    ):
        self._database_url = database_url
        self._connection_factory = connection_factory

    def _connect(self) -> Any:
        if self._connection_factory is not None:
            return self._connection_factory()

        if psycopg is None:
            raise RuntimeError("Postgres stream notification storage requires the optional 'psycopg' dependency.")

        return psycopg.connect(self._database_url)

    def _read(self, query: str, params: tuple[object, ...], *, many: bool) -> object:
        with self._connect() as conn, conn.cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall() if many else cursor.fetchone()

    def _write(self, query: str, params: tuple[object, ...], *, fetch: bool = False) -> tuple[int, object]:
        """Run one statement in a transaction; return ``(rowcount, first row or None)``."""
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                rowcount = int(cursor.rowcount)
                row = cursor.fetchone() if fetch else None
            conn.commit()
        return rowcount, row

    @staticmethod
    def _row_to_subscription(row: object) -> StreamSubscription:
        guild_id, platform, platform_channel_id, display_name, added_by, message_id, channel_id, misses = _require_row(
            row
        )
        return StreamSubscription(
            guild_id=coerce_int(guild_id),
            platform=str(platform),
            platform_channel_id=str(platform_channel_id),
            display_name=str(display_name),
            added_by=coerce_int(added_by),
            live_message_id=_optional_int(message_id),
            live_channel_id=_optional_int(channel_id),
            offline_misses=coerce_int(misses),
        )

    async def get_announcement_channel(self, guild_id: int) -> int | None:
        row = await asyncio.to_thread(
            self._read,
            "SELECT announcement_channel_id FROM stream_notification_settings WHERE guild_id = %s",
            (guild_id,),
            many=False,
        )
        return coerce_int(_require_row(row)[0]) if row else None

    async def set_announcement_channel(self, guild_id: int, channel_id: int) -> None:
        await asyncio.to_thread(
            self._write,
            """
            INSERT INTO stream_notification_settings (guild_id, announcement_channel_id)
            VALUES (%s, %s)
            ON CONFLICT (guild_id)
            DO UPDATE SET announcement_channel_id = EXCLUDED.announcement_channel_id, updated_at = NOW()
            """,
            (guild_id, channel_id),
        )

    async def add_subscription(self, subscription: StreamSubscription) -> bool:
        rowcount, _ = await asyncio.to_thread(
            self._write,
            """
            INSERT INTO stream_subscriptions
                (guild_id, platform, platform_channel_id, display_name, added_by)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (guild_id, platform, platform_channel_id) DO NOTHING
            """,
            (
                subscription.guild_id,
                subscription.platform,
                subscription.platform_channel_id,
                subscription.display_name,
                subscription.added_by,
            ),
        )
        return rowcount == 1

    async def remove_subscription(
        self, guild_id: int, platform: str, platform_channel_id: str
    ) -> StreamSubscription | None:
        _, row = await asyncio.to_thread(
            self._write,
            "DELETE FROM stream_subscriptions"  # nosec B608 - interpolates only the constant column list
            " WHERE guild_id = %s AND platform = %s AND platform_channel_id = %s"
            f" RETURNING {_SUBSCRIPTION_COLUMNS}",
            (guild_id, platform, platform_channel_id),
            fetch=True,
        )
        return self._row_to_subscription(row) if row else None

    async def list_subscriptions(self, guild_id: int) -> list[StreamSubscription]:
        rows = await asyncio.to_thread(
            self._read,
            f"SELECT {_SUBSCRIPTION_COLUMNS} FROM stream_subscriptions WHERE guild_id = %s",  # nosec B608 - constant columns
            (guild_id,),
            many=True,
        )
        return [self._row_to_subscription(row) for row in _require_row(rows)]

    async def list_all_subscriptions(self) -> dict[SubscriptionKey, list[StreamSubscription]]:
        rows = await asyncio.to_thread(
            self._read,
            f"SELECT {_SUBSCRIPTION_COLUMNS} FROM stream_subscriptions",  # nosec B608 - constant column list
            (),
            many=True,
        )
        return _group([self._row_to_subscription(row) for row in _require_row(rows)])

    async def record_announced(
        self,
        guild_id: int,
        platform: str,
        platform_channel_id: str,
        live_channel_id: int,
        live_message_id: int,
        display_name: str,
    ) -> bool:
        rowcount, _ = await asyncio.to_thread(
            self._write,
            """
            UPDATE stream_subscriptions
            SET live_channel_id = %s, live_message_id = %s, display_name = %s, offline_misses = 0
            WHERE guild_id = %s AND platform = %s AND platform_channel_id = %s
            """,
            (live_channel_id, live_message_id, display_name, guild_id, platform, platform_channel_id),
        )
        return rowcount > 0

    async def record_live_seen(self, guild_id: int, platform: str, platform_channel_id: str, display_name: str) -> bool:
        rowcount, _ = await asyncio.to_thread(
            self._write,
            """
            UPDATE stream_subscriptions
            SET display_name = %s, offline_misses = 0
            WHERE guild_id = %s AND platform = %s AND platform_channel_id = %s
            """,
            (display_name, guild_id, platform, platform_channel_id),
        )
        return rowcount > 0

    async def record_offline_miss(self, guild_id: int, platform: str, platform_channel_id: str) -> int | None:
        _, row = await asyncio.to_thread(
            self._write,
            """
            UPDATE stream_subscriptions
            SET offline_misses = LEAST(offline_misses + 1, %s)
            WHERE guild_id = %s AND platform = %s AND platform_channel_id = %s
              AND live_message_id IS NOT NULL
            RETURNING offline_misses
            """,
            (_MAX_OFFLINE_MISSES, guild_id, platform, platform_channel_id),
            fetch=True,
        )
        return coerce_int(_require_row(row)[0]) if row else None

    async def clear_live(self, guild_id: int, platform: str, platform_channel_id: str) -> bool:
        rowcount, _ = await asyncio.to_thread(
            self._write,
            """
            UPDATE stream_subscriptions
            SET live_message_id = NULL, live_channel_id = NULL, offline_misses = 0
            WHERE guild_id = %s AND platform = %s AND platform_channel_id = %s
            """,
            (guild_id, platform, platform_channel_id),
        )
        return rowcount > 0


def _optional_int(value: object) -> int | None:
    return None if value is None else coerce_int(value)
