"""Usage and customer-mapping stores, run against every backend.

``postgres-sql`` runs the PostgreSQL adapter's statements on SQLite, which only
checks their logic. ``postgres`` needs a real, disposable server in
``PREMIUM_TEST_DATABASE_URL`` and is skipped without it.
"""

from __future__ import annotations

import asyncio
import os
import sqlite3
from collections.abc import Callable
from contextlib import contextmanager
from pathlib import Path
from typing import LiteralString, cast

import psycopg
import pytest

from src.infrastructure.persistence.premium import (
    JSONCustomerStore,
    JSONUsageStore,
    PostgreSQLCustomerStore,
    PostgreSQLUsageStore,
    PremiumStorageError,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA = REPO_ROOT / "deploy" / "postgres" / "004_premium_subscription.sql"
BACKENDS = ["json", "postgres-sql", "postgres"]


class _SqliteCursor:
    def __init__(self, cursor):
        self._cursor = cursor

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self._cursor.close()

    def execute(self, query, params):
        self._cursor.execute(query.replace("%s", "?"), params)

    def fetchone(self):
        return self._cursor.fetchone()


class _SqliteConnection:
    def __init__(self, path):
        self._conn = sqlite3.connect(path, timeout=30)

    def cursor(self):
        return _SqliteCursor(self._conn.cursor())

    def commit(self):
        self._conn.commit()


def _sqlite_factory(path):
    @contextmanager
    def connect():
        connection = _SqliteConnection(path)
        try:
            yield connection
        finally:
            connection._conn.close()

    return connect


@pytest.fixture(params=BACKENDS)
def stores(request, tmp_path):
    if request.param == "json":
        yield JSONUsageStore(str(tmp_path)), JSONCustomerStore(str(tmp_path))
        return
    if request.param == "postgres-sql":
        path = tmp_path / "premium.sqlite"
        schema = SCHEMA.read_text(encoding="utf-8").replace(
            "TIMESTAMPTZ NOT NULL DEFAULT NOW()", "TEXT DEFAULT CURRENT_TIMESTAMP"
        )
        with sqlite3.connect(path) as conn:
            conn.executescript(schema)
        factory = cast("Callable[[], psycopg.Connection]", _sqlite_factory(path))
        yield PostgreSQLUsageStore("unused", factory), PostgreSQLCustomerStore("unused", factory)
        return

    url = os.environ.get("PREMIUM_TEST_DATABASE_URL")
    if not url:
        pytest.skip("PREMIUM_TEST_DATABASE_URL not set: no real PostgreSQL server")

    def reset():
        with psycopg.connect(url) as conn:
            conn.execute(cast("LiteralString", SCHEMA.read_text(encoding="utf-8")))
            conn.execute("TRUNCATE premium_usage, premium_customers")

    reset()
    yield PostgreSQLUsageStore(url), PostgreSQLCustomerStore(url)
    reset()


async def test_concurrent_debits_never_pass_the_limit(stores):
    usage, _ = stores

    accepted = await asyncio.gather(*(usage.try_debit(1, "2026-12", 30, 100) for _ in range(10)))

    assert sum(accepted) == 3
    assert await usage.used_bytes(1, "2026-12") == 90


async def test_limit_applies_to_the_first_debit_of_a_month(stores):
    usage, _ = stores

    assert await usage.try_debit(1, "2026-12", 101, 100) is False
    assert await usage.used_bytes(1, "2026-12") == 0
    assert await usage.try_debit(1, "2026-12", 100, 100) is True


async def test_credit_goes_to_its_month_and_never_below_zero(stores):
    usage, _ = stores
    await usage.try_debit(1, "2026-12", 40, 100)
    await usage.try_debit(1, "2027-01", 10, 100)

    await usage.credit(1, "2026-12", 1000)

    assert await usage.used_bytes(1, "2026-12") == 0
    assert await usage.used_bytes(1, "2027-01") == 10
    assert await usage.used_bytes(2, "2027-01") == 0


async def test_first_customer_id_wins_and_modes_are_separate(stores):
    _, customers = stores

    assert await customers.get_customer_id(1, False) is None
    assert await customers.save_customer_id(1, False, "cus_test") == "cus_test"
    assert await customers.save_customer_id(1, False, "cus_other") == "cus_test"
    assert await customers.get_customer_id(1, True) is None
    assert await customers.save_customer_id(1, True, "cus_live") == "cus_live"
    assert await customers.get_customer_id(1, False) == "cus_test"


async def test_a_customer_id_cannot_belong_to_two_users(stores):
    _, customers = stores
    await customers.save_customer_id(1, False, "cus_1")

    with pytest.raises(Exception):  # noqa: B017 - each backend raises its own integrity error
        await customers.save_customer_id(2, False, "cus_1")
    assert await customers.get_customer_id(2, False) is None


async def test_json_records_survive_a_restart(tmp_path):
    await JSONUsageStore(str(tmp_path)).try_debit(1, "2026-12", 5, 100)
    await JSONCustomerStore(str(tmp_path)).save_customer_id(1, False, "cus_1")

    assert await JSONUsageStore(str(tmp_path)).used_bytes(1, "2026-12") == 5
    assert await JSONCustomerStore(str(tmp_path)).get_customer_id(1, False) == "cus_1"
    assert list((tmp_path / "premium").rglob("*.tmp")) == []


async def test_unreadable_json_records_raise_instead_of_reading_as_empty(tmp_path):
    usage, customers = JSONUsageStore(str(tmp_path)), JSONCustomerStore(str(tmp_path))
    (tmp_path / "premium" / "usage" / "1.json").write_text("{broken", encoding="utf-8")
    (tmp_path / "premium" / "customers.json").write_text("[]", encoding="utf-8")

    with pytest.raises(PremiumStorageError):
        await usage.used_bytes(1, "2026-12")
    with pytest.raises(PremiumStorageError):
        await usage.try_debit(1, "2026-12", 1, 100)
    with pytest.raises(PremiumStorageError):
        await customers.get_customer_id(1, False)


def test_kubernetes_schema_copy_matches():
    copy = REPO_ROOT / "deploy" / "k8s" / "base" / "postgres-initdb" / SCHEMA.name

    assert copy.read_text(encoding="utf-8") == SCHEMA.read_text(encoding="utf-8")
