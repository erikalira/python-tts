"""Tests for the JSON and PostgreSQL stream-notification repositories."""

from __future__ import annotations

import asyncio
import json
import os

import pytest

from src.application.stream_notifications import StreamSubscription
from src.infrastructure.persistence import stream_notifications as module
from src.infrastructure.persistence.stream_notifications import (
    JSONStreamNotificationRepository,
    PostgreSQLStreamNotificationRepository,
)


def sub(guild_id=1, channel_id="111", name="ilra", **extra) -> StreamSubscription:
    return StreamSubscription(guild_id, "twitch", channel_id, name, 9, **extra)


@pytest.fixture
def repo(tmp_path):
    return JSONStreamNotificationRepository(storage_dir=str(tmp_path))


def guild_file(tmp_path, guild_id=1):
    return tmp_path / "stream_notifications" / f"{guild_id}.json"


# --------------------------------------------------------------------------- #
# JSON
# --------------------------------------------------------------------------- #


async def test_json_round_trip(repo, tmp_path):
    await repo.set_announcement_channel(1, 55)
    assert await repo.add_subscription(sub())
    assert await repo.add_subscription(sub(channel_id="222", name="other"))

    reopened = JSONStreamNotificationRepository(storage_dir=str(tmp_path))
    assert await reopened.get_announcement_channel(1) == 55
    listed = await reopened.list_subscriptions(1)
    assert [(s.platform_channel_id, s.display_name, s.added_by) for s in listed] == [
        ("111", "ilra", 9),
        ("222", "other", 9),
    ]


async def test_json_missing_file_reads_as_empty(repo):
    assert await repo.get_announcement_channel(404) is None
    assert await repo.list_subscriptions(404) == []
    assert await repo.list_all_subscriptions() == {}
    assert await repo.remove_subscription(404, "twitch", "1") is None


async def test_json_duplicate_add_keeps_one_registration(repo):
    assert await repo.add_subscription(sub()) is True
    assert await repo.add_subscription(sub(name="renamed")) is False

    assert len(await repo.list_subscriptions(1)) == 1


async def test_json_corrupt_file_is_moved_aside_and_service_recovers(repo, tmp_path):
    path = guild_file(tmp_path)
    path.write_text("{not json", encoding="utf-8")

    assert await repo.list_subscriptions(1) == []
    assert (path.parent / "1.json.corrupt").read_text(encoding="utf-8") == "{not json"

    assert await repo.add_subscription(sub()) is True
    assert len(await repo.list_subscriptions(1)) == 1


def _fail_reads_of(monkeypatch, failing_path):
    real_open = open

    def flaky_open(file, *args, **kwargs):
        if os.fspath(file) == os.fspath(failing_path):
            raise OSError("temporary read error")
        return real_open(file, *args, **kwargs)

    monkeypatch.setattr(module, "open", flaky_open, raising=False)


async def test_json_read_error_keeps_the_registrations(repo, tmp_path, monkeypatch):
    await repo.add_subscription(sub())
    _fail_reads_of(monkeypatch, guild_file(tmp_path))

    with pytest.raises(OSError):
        await repo.list_subscriptions(1)
    with pytest.raises(OSError):
        await repo.add_subscription(sub(channel_id="222", name="other"))
    monkeypatch.undo()

    assert [path.name for path in guild_file(tmp_path).parent.iterdir()] == ["1.json"]
    assert [s.platform_channel_id for s in await repo.list_subscriptions(1)] == ["111"]


async def test_json_read_error_in_one_guild_does_not_hide_the_others(repo, tmp_path, monkeypatch):
    await repo.add_subscription(sub(guild_id=1))
    await repo.add_subscription(sub(guild_id=2, channel_id="222"))
    _fail_reads_of(monkeypatch, guild_file(tmp_path, 1))

    grouped = await repo.list_all_subscriptions()

    assert list(grouped) == [("twitch", "222")]
    assert guild_file(tmp_path, 1).exists()


async def test_json_undecodable_bytes_are_treated_as_corrupt(repo, tmp_path):
    path = guild_file(tmp_path)
    path.write_bytes(b"\xff\xfe\x00")

    assert await repo.list_subscriptions(1) == []
    assert (path.parent / "1.json.corrupt").exists()


async def test_json_wrong_structure_is_treated_as_corrupt(repo, tmp_path):
    path = guild_file(tmp_path)
    path.write_text("[1, 2]", encoding="utf-8")

    assert await repo.list_subscriptions(1) == []
    assert (path.parent / "1.json.corrupt").exists()


async def test_json_malformed_entry_is_skipped_without_losing_the_others(repo, tmp_path):
    path = guild_file(tmp_path)
    path.write_text(
        json.dumps(
            {
                "announcement_channel_id": None,
                "subscriptions": [
                    {"platform": "twitch"},
                    "not an object",
                    None,
                    {"platform": "twitch", "platform_channel_id": "111", "display_name": "bad", "added_by": None},
                    {"platform": "twitch", "platform_channel_id": "222", "display_name": "ok", "added_by": 1},
                ],
            }
        ),
        encoding="utf-8",
    )

    listed = await repo.list_subscriptions(1)

    assert [s.platform_channel_id for s in listed] == ["222"]


async def test_json_failed_write_leaves_the_previous_file_intact(repo, tmp_path, monkeypatch):
    await repo.add_subscription(sub())
    before = guild_file(tmp_path).read_text(encoding="utf-8")

    def broken_replace(src, dst):
        raise OSError("disk full")

    monkeypatch.setattr(module.os, "replace", broken_replace)
    with pytest.raises(OSError):
        await repo.add_subscription(sub(channel_id="222", name="other"))
    monkeypatch.undo()

    assert guild_file(tmp_path).read_text(encoding="utf-8") == before
    assert [p.name for p in guild_file(tmp_path).parent.iterdir()] == ["1.json"]


async def test_json_writes_are_atomic_replaces(repo, tmp_path, monkeypatch):
    calls = []
    real_replace = os.replace

    def spy(src, dst):
        calls.append((os.path.basename(src), os.path.basename(dst)))
        real_replace(src, dst)

    monkeypatch.setattr(module.os, "replace", spy)
    await repo.add_subscription(sub())

    assert len(calls) == 1
    assert calls[0][0].endswith(".tmp") and calls[0][1] == "1.json"


async def test_json_concurrent_updates_do_not_lose_each_other(repo):
    await asyncio.gather(*(repo.add_subscription(sub(channel_id=str(i), name=f"s{i}")) for i in range(25)))

    assert len(await repo.list_subscriptions(1)) == 25


async def test_json_record_announced_then_offline_misses_then_clear(repo):
    await repo.add_subscription(sub())

    assert await repo.record_offline_miss(1, "twitch", "111") is None  # not announced: nothing to count
    assert await repo.record_announced(1, "twitch", "111", 55, 77, "ilra_tv") is True
    stored = (await repo.list_subscriptions(1))[0]
    assert (stored.live_channel_id, stored.live_message_id, stored.display_name) == (55, 77, "ilra_tv")
    assert stored.is_announced

    assert await repo.record_offline_miss(1, "twitch", "111") == 1
    assert await repo.record_offline_miss(1, "twitch", "111") == 2
    assert await repo.record_live_seen(1, "twitch", "111", "ilra_tv2") is True
    assert (await repo.list_subscriptions(1))[0].offline_misses == 0

    assert await repo.clear_live(1, "twitch", "111") is True
    cleared = (await repo.list_subscriptions(1))[0]
    assert not cleared.is_announced and cleared.offline_misses == 0


async def test_json_record_after_remove_stores_nothing(repo):
    await repo.add_subscription(sub())
    removed = await repo.remove_subscription(1, "twitch", "111")
    assert removed is not None

    assert await repo.record_announced(1, "twitch", "111", 55, 77, "ilra") is False
    assert await repo.record_live_seen(1, "twitch", "111", "ilra") is False
    assert await repo.record_offline_miss(1, "twitch", "111") is None
    assert await repo.clear_live(1, "twitch", "111") is False
    assert await repo.list_subscriptions(1) == []


async def test_json_remove_returns_the_row_with_its_announcement(repo):
    await repo.add_subscription(sub())
    await repo.record_announced(1, "twitch", "111", 55, 77, "ilra")

    removed = await repo.remove_subscription(1, "twitch", "111")

    assert removed is not None
    assert (removed.live_channel_id, removed.live_message_id) == (55, 77)


async def test_json_list_all_groups_by_platform_and_channel_across_guilds(repo, tmp_path):
    await repo.add_subscription(sub(guild_id=1))
    await repo.add_subscription(sub(guild_id=2))
    await repo.add_subscription(sub(guild_id=2, channel_id="222", name="other"))
    (tmp_path / "stream_notifications" / "readme.json").write_text("{}", encoding="utf-8")

    grouped = await repo.list_all_subscriptions()

    assert sorted(grouped) == [("twitch", "111"), ("twitch", "222")]
    assert sorted(s.guild_id for s in grouped[("twitch", "111")]) == [1, 2]


async def test_json_offline_misses_are_capped(repo):
    await repo.add_subscription(sub())
    await repo.record_announced(1, "twitch", "111", 55, 77, "ilra")
    last: int | None = None
    for _ in range(module._MAX_OFFLINE_MISSES + 5):
        last = await repo.record_offline_miss(1, "twitch", "111")

    assert last is not None
    assert last == module._MAX_OFFLINE_MISSES


# --------------------------------------------------------------------------- #
# PostgreSQL
# --------------------------------------------------------------------------- #


class FakeCursor:
    def __init__(self, state):
        self._state = state
        self.rowcount = 0
        self._row = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, query, params=None):
        normalized = " ".join(query.split())
        self._state["queries"].append((normalized, params))
        if self._state.get("raise"):
            raise RuntimeError(self._state["raise"])
        result = self._state["results"].pop(0) if self._state["results"] else {}
        self.rowcount = result.get("rowcount", 0)
        self._row = result.get("row")
        self._rows = result.get("rows", [])

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._rows


class FakeConnection:
    def __init__(self, state):
        self._state = state

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def cursor(self):
        return FakeCursor(self._state)

    def commit(self):
        self._state["commits"] += 1


@pytest.fixture
def pg_state():
    return {"queries": [], "results": [], "commits": 0}


@pytest.fixture
def pg(pg_state):
    return PostgreSQLStreamNotificationRepository(
        "postgres://unused", connection_factory=lambda: FakeConnection(pg_state)
    )


ROW = (1, "twitch", "111", "ilra", 9, 77, 55, 1)


async def test_pg_set_and_get_announcement_channel(pg, pg_state):
    await pg.set_announcement_channel(1, 55)
    pg_state["results"].append({"row": (55,)})
    channel = await pg.get_announcement_channel(1)

    insert, params = pg_state["queries"][0]
    assert "INSERT INTO stream_notification_settings (guild_id, announcement_channel_id)" in insert
    assert "ON CONFLICT (guild_id)" in insert
    assert params == (1, 55)
    assert pg_state["commits"] == 1
    assert channel == 55


async def test_pg_get_announcement_channel_absent(pg, pg_state):
    assert await pg.get_announcement_channel(1) is None


async def test_pg_add_subscription_reports_conflict(pg, pg_state):
    pg_state["results"] += [{"rowcount": 1}, {"rowcount": 0}]

    assert await pg.add_subscription(sub()) is True
    assert await pg.add_subscription(sub()) is False
    query, params = pg_state["queries"][0]
    assert "ON CONFLICT (guild_id, platform, platform_channel_id) DO NOTHING" in query
    assert params == (1, "twitch", "111", "ilra", 9)


async def test_pg_remove_returns_deleted_row(pg, pg_state):
    pg_state["results"].append({"rowcount": 1, "row": ROW})

    removed = await pg.remove_subscription(1, "twitch", "111")

    assert removed == StreamSubscription(1, "twitch", "111", "ilra", 9, 77, 55, 1)
    assert pg_state["queries"][0][0].startswith("DELETE FROM stream_subscriptions")
    assert "RETURNING guild_id, platform, platform_channel_id" in pg_state["queries"][0][0]


async def test_pg_remove_absent(pg, pg_state):
    pg_state["results"].append({"rowcount": 0, "row": None})

    assert await pg.remove_subscription(1, "twitch", "111") is None


async def test_pg_list_and_group(pg, pg_state):
    other = (2, "twitch", "111", "ilra", 9, None, None, 0)
    pg_state["results"] += [{"rows": [ROW]}, {"rows": [ROW, other]}]

    mine = await pg.list_subscriptions(1)
    grouped = await pg.list_all_subscriptions()

    assert mine[0].is_announced
    assert pg_state["queries"][0][1] == (1,)
    assert [s.guild_id for s in grouped[("twitch", "111")]] == [1, 2]
    assert not grouped[("twitch", "111")][1].is_announced


@pytest.mark.parametrize("rowcount,expected", [(1, True), (0, False)])
async def test_pg_record_updates_never_insert(pg, pg_state, rowcount, expected):
    pg_state["results"] += [{"rowcount": rowcount}] * 3

    assert await pg.record_announced(1, "twitch", "111", 55, 77, "ilra") is expected
    assert await pg.record_live_seen(1, "twitch", "111", "ilra") is expected
    assert await pg.clear_live(1, "twitch", "111") is expected

    for query, _ in pg_state["queries"]:
        assert query.startswith("UPDATE stream_subscriptions")
        assert "INSERT" not in query
    assert pg_state["queries"][0][1] == (55, 77, "ilra", 1, "twitch", "111")


async def test_pg_record_offline_miss_returns_count_or_none(pg, pg_state):
    pg_state["results"] += [{"row": (2,)}, {"row": None}]

    assert await pg.record_offline_miss(1, "twitch", "111") == 2
    assert await pg.record_offline_miss(1, "twitch", "111") is None
    query, params = pg_state["queries"][0]
    assert "live_message_id IS NOT NULL" in query
    assert params == (module._MAX_OFFLINE_MISSES, 1, "twitch", "111")


async def test_pg_errors_propagate_instead_of_becoming_false(pg, pg_state):
    pg_state["raise"] = "db down"

    with pytest.raises(RuntimeError, match="db down"):
        await pg.add_subscription(sub())
    with pytest.raises(RuntimeError, match="db down"):
        await pg.list_all_subscriptions()


async def test_pg_requires_driver_when_no_factory(monkeypatch):
    monkeypatch.setattr(module, "psycopg", None)

    with pytest.raises(RuntimeError, match="psycopg"):
        await PostgreSQLStreamNotificationRepository("postgres://x").get_announcement_channel(1)
