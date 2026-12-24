"""Persistence adapters for quota usage and the Discord-to-Stripe customer mapping.

Unlike preference storage, nothing here turns a failure into an empty answer: an
unreadable usage record must not become zero usage, and an unreadable mapping
must not lead to a second customer.
"""

from __future__ import annotations

import asyncio
import contextlib
import json
import os
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, LiteralString

from src.core.parsed_values import coerce_int, is_json_object

try:  # pragma: no cover - import availability is validated through behavior
    import psycopg
except ImportError:  # pragma: no cover - exercised via backend validation paths
    psycopg = None

if TYPE_CHECKING:
    from psycopg import Connection


class PremiumStorageError(RuntimeError):
    """A premium record exists but cannot be used."""


def _as_object(value: object) -> dict[str, object]:
    if not is_json_object(value):
        raise TypeError("not a JSON object")
    return value


def _read_object(path: Path) -> dict[str, object]:
    """The JSON object in ``path``, or empty when the file does not exist."""
    try:
        with open(path, encoding="utf-8") as file:
            return _as_object(json.load(file))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError, TypeError) as exc:
        raise PremiumStorageError(f"cannot read {path}: {type(exc).__name__}") from exc


def _write_object(path: Path, data: dict[str, object]) -> None:
    """Replace ``path`` atomically."""
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=f"{path.stem}.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(tmp_name, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp_name)
        raise


class JSONUsageStore:
    """``<storage_dir>/premium/usage/<user_id>.json``: ``{"YYYY-MM": bytes}``.

    The lock is per process, so only one bot process may use a storage directory;
    startup refuses JSON storage together with the Redis queue.
    """

    def __init__(self, storage_dir: str = "configs") -> None:
        self._dir = Path(storage_dir) / "premium" / "usage"
        self._dir.mkdir(parents=True, exist_ok=True)
        self._lock = asyncio.Lock()

    def _path(self, user_id: int) -> Path:
        return self._dir / f"{int(user_id)}.json"

    def _used(self, state: dict[str, object], month: str) -> int:
        try:
            return coerce_int(state.get(month, 0))
        except (TypeError, ValueError) as exc:
            raise PremiumStorageError(f"usage of month {month} is not a number") from exc

    async def used_bytes(self, user_id: int, month: str) -> int:
        def read() -> int:
            return self._used(_read_object(self._path(user_id)), month)

        async with self._lock:
            return await asyncio.to_thread(read)

    async def try_debit(self, user_id: int, month: str, amount: int, limit: int) -> bool:
        def debit() -> bool:
            path = self._path(user_id)
            state = _read_object(path)
            total = self._used(state, month) + amount
            if total > limit:
                return False
            state[month] = total
            _write_object(path, state)
            return True

        async with self._lock:
            return await asyncio.to_thread(debit)

    async def credit(self, user_id: int, month: str, amount: int) -> None:
        def give_back() -> None:
            path = self._path(user_id)
            state = _read_object(path)
            state[month] = max(0, self._used(state, month) - amount)
            _write_object(path, state)

        async with self._lock:
            await asyncio.to_thread(give_back)


class JSONCustomerStore:
    """``<storage_dir>/premium/customers.json``: ``{"test"|"live": {user_id: customer_id}}``.

    One file, so the customer id can be kept unique. It is read whole on each
    lookup, which grows with the number of subscribers.
    """

    def __init__(self, storage_dir: str = "configs") -> None:
        directory = Path(storage_dir) / "premium"
        directory.mkdir(parents=True, exist_ok=True)
        self._path = directory / "customers.json"
        self._lock = asyncio.Lock()

    @staticmethod
    def _section(state: dict[str, object], livemode: bool) -> dict[str, object]:
        try:
            return _as_object(state.get("live" if livemode else "test", {}))
        except TypeError as exc:
            raise PremiumStorageError("customer mapping has an unexpected structure") from exc

    async def get_customer_id(self, user_id: int, livemode: bool) -> str | None:
        def read() -> str | None:
            value = self._section(_read_object(self._path), livemode).get(str(user_id))
            return None if value is None else str(value)

        async with self._lock:
            return await asyncio.to_thread(read)

    async def save_customer_id(self, user_id: int, livemode: bool, customer_id: str) -> str:
        def save() -> str:
            state = _read_object(self._path)
            section = self._section(state, livemode)
            existing = section.get(str(user_id))
            if existing is not None:
                return str(existing)
            if customer_id in section.values():
                raise PremiumStorageError("payment customer is already mapped to another user")
            section[str(user_id)] = customer_id
            state["live" if livemode else "test"] = section
            _write_object(self._path, state)
            return customer_id

        async with self._lock:
            return await asyncio.to_thread(save)


class _PostgreSQLStore:
    def __init__(self, database_url: str, connection_factory: Callable[[], Connection] | None = None) -> None:
        self._database_url = database_url
        self._connection_factory = connection_factory

    def _connect(self) -> Connection:
        if self._connection_factory is not None:
            return self._connection_factory()
        if psycopg is None:
            raise RuntimeError("Postgres premium storage requires the optional 'psycopg' dependency.")
        return psycopg.connect(self._database_url)

    def _execute(self, query: LiteralString, params: tuple[object, ...], *, fetch: bool) -> object:
        """Run one statement in its own transaction; return its first row when ``fetch``."""
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, params)
                row: object = cursor.fetchone() if fetch else None
            conn.commit()
        return row


def _first_column(row: object) -> object:
    if not isinstance(row, (tuple, list)):
        raise PremiumStorageError("database row has an unexpected shape")
    return row[0]


class PostgreSQLUsageStore(_PostgreSQLStore):
    """Table ``premium_usage`` (``deploy/postgres/004_premium_subscription.sql``)."""

    async def used_bytes(self, user_id: int, month: str) -> int:
        row = await asyncio.to_thread(
            self._execute,
            "SELECT used_bytes FROM premium_usage WHERE discord_user_id = %s AND usage_month = %s",
            (user_id, month),
            fetch=True,
        )
        return 0 if row is None else coerce_int(_first_column(row))

    async def try_debit(self, user_id: int, month: str, amount: int, limit: int) -> bool:
        # One statement: the limit is checked on the insert path and on the update
        # path, and the row lock serializes concurrent debits.
        row = await asyncio.to_thread(
            self._execute,
            """
            INSERT INTO premium_usage (discord_user_id, usage_month, used_bytes)
            SELECT CAST(%s AS BIGINT), CAST(%s AS TEXT), CAST(%s AS BIGINT)
            WHERE CAST(%s AS BIGINT) <= CAST(%s AS BIGINT)
            ON CONFLICT (discord_user_id, usage_month)
            DO UPDATE SET used_bytes = premium_usage.used_bytes + EXCLUDED.used_bytes, updated_at = CURRENT_TIMESTAMP
            WHERE premium_usage.used_bytes + EXCLUDED.used_bytes <= CAST(%s AS BIGINT)
            RETURNING used_bytes
            """,
            (user_id, month, amount, amount, limit, limit),
            fetch=True,
        )
        return row is not None

    async def credit(self, user_id: int, month: str, amount: int) -> None:
        await asyncio.to_thread(
            self._execute,
            """
            UPDATE premium_usage
            SET used_bytes = CASE WHEN used_bytes > %s THEN used_bytes - %s ELSE 0 END, updated_at = CURRENT_TIMESTAMP
            WHERE discord_user_id = %s AND usage_month = %s
            """,
            (amount, amount, user_id, month),
            fetch=False,
        )


class PostgreSQLCustomerStore(_PostgreSQLStore):
    """Table ``premium_customers``; the database enforces both uniqueness rules."""

    async def get_customer_id(self, user_id: int, livemode: bool) -> str | None:
        row = await asyncio.to_thread(
            self._execute,
            "SELECT stripe_customer_id FROM premium_customers WHERE discord_user_id = %s AND livemode = %s",
            (user_id, livemode),
            fetch=True,
        )
        return None if row is None else str(_first_column(row))

    async def save_customer_id(self, user_id: int, livemode: bool, customer_id: str) -> str:
        await asyncio.to_thread(
            self._execute,
            """
            INSERT INTO premium_customers (discord_user_id, livemode, stripe_customer_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (discord_user_id, livemode) DO NOTHING
            """,
            (user_id, livemode, customer_id),
            fetch=False,
        )
        stored = await self.get_customer_id(user_id, livemode)
        if stored is None:
            raise PremiumStorageError("customer mapping was not persisted")
        return stored
