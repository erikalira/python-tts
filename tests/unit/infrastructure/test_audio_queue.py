"""Tests for audio queue backends."""

from __future__ import annotations

import json
import logging
import time
from unittest.mock import MagicMock, Mock

import pytest

from src.bot_runtime.queue_worker import BotQueueWorker
from src.core.entities import AudioQueueItem, AudioQueueItemStatus, TTSConfig, TTSRequest
from src.infrastructure.audio_queue import InMemoryAudioQueue, RedisAudioQueue
from src.infrastructure.opentelemetry_runtime import OpenTelemetryRuntime


class FakeRedis:
    def __init__(self):
        self._strings: dict[str, str] = {}
        self._lists: dict[str, list[str]] = {}
        self._sets: dict[str, set[str]] = {}
        self._expirations: dict[str, float] = {}

    def _is_expired(self, key: str) -> bool:
        expiration = self._expirations.get(key)
        if expiration is None:
            return False
        if time.time() >= expiration:
            self._strings.pop(key, None)
            self._lists.pop(key, None)
            self._sets.pop(key, None)
            self._expirations.pop(key, None)
            return True
        return False

    async def expire(self, key: str, seconds: int) -> bool:
        if self._is_expired(key) or key not in self._strings:
            return False
        self._expirations[key] = time.time() + seconds
        return True

    async def aclose(self) -> None:
        return None

    async def llen(self, key: str) -> int:
        self._is_expired(key)
        return len(self._lists.get(key, []))

    async def set(self, key: str, value: str, ex: int | None = None, nx: bool = False):
        self._is_expired(key)
        if nx and key in self._strings:
            return False
        self._strings[key] = value
        if ex is not None:
            self._expirations[key] = time.time() + ex
        else:
            self._expirations.pop(key, None)
        return True

    async def rpush(self, key: str, *values: str) -> int:
        self._is_expired(key)
        target = self._lists.setdefault(key, [])
        target.extend(values)
        return len(target)

    async def sadd(self, key: str, *values: str) -> int:
        target = self._sets.setdefault(key, set())
        before = len(target)
        target.update(values)
        return len(target) - before

    async def srem(self, key: str, *values: str) -> int:
        target = self._sets.setdefault(key, set())
        removed = 0
        for value in values:
            if value in target:
                target.remove(value)
                removed += 1
        return removed

    async def smembers(self, key: str) -> set[str]:
        self._is_expired(key)
        return set(self._sets.get(key, set()))

    async def lpop(self, key: str):
        self._is_expired(key)
        values = self._lists.get(key, [])
        if not values:
            return None
        return values.pop(0)

    async def lindex(self, key: str, index: int):
        self._is_expired(key)
        values = self._lists.get(key, [])
        if 0 <= index < len(values):
            return values[index]
        return None

    async def lrange(self, key: str, start: int, end: int):
        self._is_expired(key)
        values = list(self._lists.get(key, []))
        if end == -1:
            end = len(values) - 1
        return values[start : end + 1]

    async def get(self, key: str):
        self._is_expired(key)
        return self._strings.get(key)

    async def lrem(self, key: str, count: int, value: str) -> int:
        assert count == 0, "only remove-all is supported"
        values = self._lists.get(key, [])
        kept = [entry for entry in values if entry != value]
        self._lists[key] = kept
        return len(values) - len(kept)

    async def delete(self, key: str) -> int:
        removed = 0
        for storage in (self._strings, self._lists, self._sets):
            if key in storage:
                del storage[key]
                removed += 1
        self._expirations.pop(key, None)
        return removed

    async def expire(self, key: str, seconds: int) -> bool:
        if key not in self._strings and key not in self._lists and key not in self._sets:
            return False
        self._expirations[key] = time.time() + seconds
        return True

    async def aclose(self) -> None:
        return None


@pytest.mark.asyncio
class TestRedisAudioQueue:
    async def test_enqueue_and_dequeue_preserve_fifo_per_guild(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")
        first = AudioQueueItem(request=TTSRequest(text="first", guild_id=1, member_id=10), item_id="item-first")
        second = AudioQueueItem(request=TTSRequest(text="second", guild_id=1, member_id=10), item_id="item-second")

        await queue.enqueue(first)
        await queue.enqueue(second)

        first_out = await queue.dequeue(1)
        second_out = await queue.dequeue(1)

        assert first_out is not None
        assert second_out is not None
        assert first_out.request.text == "first"
        assert second_out.request.text == "second"

    async def test_queues_are_isolated_by_guild(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")
        guild_one = AudioQueueItem(request=TTSRequest(text="guild-1", guild_id=1, member_id=10), item_id="guild-one")
        guild_two = AudioQueueItem(request=TTSRequest(text="guild-2", guild_id=2, member_id=20), item_id="guild-two")

        await queue.enqueue(guild_one)
        await queue.enqueue(guild_two)

        item = await queue.dequeue(2)

        assert item is not None
        assert item.request.text == "guild-2"
        assert await queue.get_item_position(guild_one.item_id) == 0

    async def test_enqueue_rejects_when_queue_is_full(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=0, key_prefix="test")
        item = AudioQueueItem(request=TTSRequest(text="full", guild_id=1, member_id=10), item_id="full-item")

        item_id = await queue.enqueue(item)
        status = await queue.get_queue_status(1)

        assert item_id is None
        assert status.size == 0
        assert status.items[0].status == AudioQueueItemStatus.FAILED.value

    async def test_get_queue_status_and_clear_completed(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")
        pending = AudioQueueItem(request=TTSRequest(text="pending", guild_id=1, member_id=10), item_id="pending-item")
        completed = AudioQueueItem(request=TTSRequest(text="done", guild_id=1, member_id=11), item_id="done-item")
        completed.mark_completed()
        completed.completed_at = time.time() - 4000

        await queue.enqueue(pending)
        await queue._store_item(completed)
        await queue._redis.rpush(queue._items_key(1), completed.item_id)

        before = await queue.get_queue_status(1)
        await queue.clear_completed(1, older_than_seconds=3600)
        after = await queue.get_queue_status(1)

        assert before.size == 1
        assert len(before.items) == 2
        assert after.size == 1
        assert [item.id for item in after.items] == [pending.item_id]

    async def test_update_item_persists_processed_status(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")
        item = AudioQueueItem(request=TTSRequest(text="speak", guild_id=1, member_id=10), item_id="item-status")

        await queue.enqueue(item)
        dequeued = await queue.dequeue(1)

        assert dequeued is not None
        dequeued.mark_processing()
        await queue.update_item(dequeued)
        status = await queue.get_queue_status(1)
        assert status.items[0].status == AudioQueueItemStatus.PROCESSING.value

        dequeued.mark_completed()
        await queue.update_item(dequeued)
        status = await queue.get_queue_status(1)
        assert status.items[0].status == AudioQueueItemStatus.COMPLETED.value

    async def test_enqueue_and_dequeue_preserve_trace_context(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")
        item = AudioQueueItem(
            request=TTSRequest(text="trace", guild_id=1, member_id=10),
            item_id="item-trace",
            trace_context={"traceparent": "00-abc-123-01"},
        )

        await queue.enqueue(item)
        dequeued = await queue.dequeue(1)

        assert dequeued is not None
        assert dequeued.trace_context == {"traceparent": "00-abc-123-01"}

    async def test_completed_items_expire_after_observability_ttl(self):
        fake_redis = FakeRedis()
        queue = RedisAudioQueue(fake_redis, max_queue_size=5, key_prefix="test", completed_item_ttl_seconds=1)
        item = AudioQueueItem(request=TTSRequest(text="speak", guild_id=1, member_id=10), item_id="item-expire")

        await queue.enqueue(item)
        dequeued = await queue.dequeue(1)

        assert dequeued is not None
        dequeued.mark_completed()
        await queue.update_item(dequeued)

        status = await queue.get_queue_status(1)
        assert len(status.items) == 1

        fake_redis._expirations[queue._item_key(dequeued.item_id)] = time.time() - 1
        status = await queue.get_queue_status(1)
        assert status.items == []

    async def test_acquire_and_release_guild_lock(self):
        queue = RedisAudioQueue(FakeRedis(), max_queue_size=5, key_prefix="test")

        assert await queue.acquire_guild_lock(1, "worker-a") is True
        assert await queue.acquire_guild_lock(1, "worker-b") is False

        await queue.release_guild_lock(1, "worker-a")

        assert await queue.acquire_guild_lock(1, "worker-b") is True

    async def test_renew_guild_lock_extends_existing_lock(self):
        fake_redis = FakeRedis()
        queue = RedisAudioQueue(fake_redis, max_queue_size=5, key_prefix="test")

        assert await queue.acquire_guild_lock(1, "worker-a", ttl_seconds=5) is True
        original_expiration = fake_redis._expirations[queue._lock_key(1)]

        renewed = await queue.renew_guild_lock(1, "worker-a", ttl_seconds=20)

        assert renewed is True
        assert fake_redis._expirations[queue._lock_key(1)] > original_expiration

    async def test_processing_lease_reflects_active_guild_playback(self):
        fake_redis = FakeRedis()
        queue = RedisAudioQueue(fake_redis, max_queue_size=5, key_prefix="test")

        assert await queue.is_guild_processing(1) is False
        assert await queue.acquire_processing_lease(1, "worker-a", ttl_seconds=5) is True
        assert await queue.is_guild_processing(1) is True
        assert await queue.acquire_processing_lease(1, "worker-b", ttl_seconds=5) is False

        original_expiration = fake_redis._expirations[queue._processing_key(1)]
        renewed = await queue.renew_processing_lease(1, "worker-a", ttl_seconds=20)

        assert renewed is True
        assert fake_redis._expirations[queue._processing_key(1)] > original_expiration

        await queue.release_processing_lease(1, "worker-a")

        assert await queue.is_guild_processing(1) is False


@pytest.mark.asyncio
class TestInMemoryAudioQueueHistory:
    async def test_finished_items_are_released_beyond_the_history_cap(self):
        queue = InMemoryAudioQueue()
        for index in range(200):
            item = AudioQueueItem(request=TTSRequest(text="done", guild_id=1, member_id=10), item_id=f"item-{index}")
            await queue.enqueue(item)
            dequeued = await queue.dequeue(1)
            assert dequeued is not None
            dequeued.mark_completed()
            await queue.update_item(dequeued)

        status = await queue.get_queue_status(1)

        assert len(status.items) == 50
        assert status.items[0].id == "item-150"
        assert status.items[-1].id == "item-199"

    async def test_rejected_items_are_released_and_pending_ones_are_kept(self):
        queue = InMemoryAudioQueue(max_queue_size=2)
        for index in range(200):
            await queue.enqueue(
                AudioQueueItem(request=TTSRequest(text="x", guild_id=1, member_id=10), item_id=f"item-{index}")
            )

        status = await queue.get_queue_status(1)

        assert status.size == 2
        assert len(status.items) == 52
        assert [item.id for item in status.items[:2]] == ["item-0", "item-1"]


SECRET_TEXT = "private words nobody should log"


def _stored_payload(
    item_id: str, /, *, request: dict[str, object] | None = None, **fields: object
) -> dict[str, object]:
    """A stored item exactly as the previous version wrote it, with overrides."""
    return {
        "item_id": item_id,
        "status": "pending",
        "created_at": 1700000000.25,
        "started_at": None,
        "completed_at": None,
        "error_message": None,
        "trace_context": {"traceparent": "00-abc-123-01"},
        "position_in_queue": 0,
        "request": {
            "text": SECRET_TEXT,
            "channel_id": 123,
            "guild_id": 1,
            "member_id": 10,
            "config_override": {
                "engine": "gtts",
                "language": "pt",
                "voice_id": "roa/pt-br",
                "rate": 180,
                "output_device": None,
            },
            **(request or {}),
        },
        **fields,
    }


async def _seed(queue: RedisAudioQueue, item_id: str, document: str | bytes) -> None:
    """Put a raw stored value on guild 1, as the real client would return it."""
    await queue._redis.set(queue._item_key(item_id), document)
    await queue._redis.rpush(queue._queue_key(1), item_id)
    await queue._redis.rpush(queue._items_key(1), item_id)
    await queue._redis.sadd(queue._active_guilds_key(), "1")


async def _assert_removed(queue: RedisAudioQueue, item_id: str) -> None:
    assert await queue._redis.get(queue._item_key(item_id)) is None
    assert item_id not in await queue._redis.lrange(queue._queue_key(1), 0, -1)
    assert item_id not in await queue._redis.lrange(queue._items_key(1), 0, -1)


def _without(key: str) -> str:
    payload = _stored_payload("bad")
    del payload[key]
    return json.dumps(payload)


WRONG_VALUES = [
    ("channel_id", {"request": {"channel_id": SECRET_TEXT}}),
    ("channel_id", {"request": {"channel_id": "123"}}),
    ("guild_id", {"request": {"guild_id": 1.5}}),
    ("member_id", {"request": {"member_id": True}}),
    ("text", {"request": {"text": None}}),
    ("text", {"request": {"text": [SECRET_TEXT]}}),
    ("config_override", {"request": {"config_override": SECRET_TEXT}}),
    ("engine", {"request": {"config_override": {"engine": 5}}}),
    ("language", {"request": {"config_override": {"language": None}}}),
    ("voice_id", {"request": {"config_override": {"voice_id": [SECRET_TEXT]}}}),
    ("rate", {"request": {"config_override": {"rate": SECRET_TEXT}}}),
    ("rate", {"request": {"config_override": {"rate": None}}}),
    ("rate", {"request": {"config_override": {"rate": float("inf")}}}),
    ("output_device", {"request": {"config_override": {"output_device": 3}}}),
    ("item_id", {"item_id": 7}),
    ("status", {"status": SECRET_TEXT}),
    ("created_at", {"created_at": SECRET_TEXT}),
    ("started_at", {"started_at": "1700000000"}),
    ("completed_at", {"completed_at": {}}),
    ("error_message", {"error_message": 1}),
    ("trace_context", {"trace_context": {"traceparent": 1}}),
    ("trace_context", {"trace_context": SECRET_TEXT}),
    ("position_in_queue", {"position_in_queue": []}),
]

UNREADABLE = {
    "invalid-json": f'{{"text": "{SECRET_TEXT}"',
    "invalid-utf8": b"\xff\xfe" + SECRET_TEXT.encode(),
    "root-not-object": json.dumps([SECRET_TEXT]),
    "no-item-id": _without("item_id"),
    "no-request": _without("request"),
    "request-not-object": json.dumps(_stored_payload("bad") | {"request": SECRET_TEXT}),
}


@pytest.mark.asyncio
class TestMalformedStoredItems:
    async def test_payload_written_by_previous_version_is_delivered_unchanged(self):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "old", json.dumps(_stored_payload("old")).encode())

        item = await queue.dequeue(1)

        assert item == AudioQueueItem(
            request=TTSRequest(
                text=SECRET_TEXT,
                channel_id=123,
                guild_id=1,
                member_id=10,
                config_override=TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180),
            ),
            item_id="old",
            created_at=1700000000.25,
            trace_context={"traceparent": "00-abc-123-01"},
        )

    async def test_absent_optional_values_and_numeric_text_are_still_accepted(self):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        document = {
            "item_id": "sparse",
            "created_at": "100.5",
            "position_in_queue": "2",
            "request": {"config_override": {"rate": "200"}},
        }
        await _seed(queue, "sparse", json.dumps(document))

        item = await queue.peek_next(1)

        assert item is not None
        assert item.created_at == 100.5
        assert item.position_in_queue == 2
        assert item.request == TTSRequest(text="", config_override=TTSConfig(rate=200))

    @pytest.mark.parametrize(("field", "overrides"), WRONG_VALUES)
    async def test_wrong_type_is_removed_and_logged_by_item_and_field(
        self, field, overrides, caplog: pytest.LogCaptureFixture
    ):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "bad", json.dumps(_stored_payload("bad", **overrides)))

        with caplog.at_level(logging.DEBUG):
            assert await queue.dequeue(1) is None

        await _assert_removed(queue, "bad")
        errors = [record for record in caplog.records if record.levelno == logging.ERROR]
        assert [record.getMessage() for record in errors] == [
            f"[QUEUE] Discarding malformed item bad from guild 1: invalid {field}"
        ]
        assert all(record.exc_info is None for record in caplog.records)
        assert SECRET_TEXT not in caplog.text

    @pytest.mark.parametrize("document", UNREADABLE.values(), ids=UNREADABLE.keys())
    async def test_unreadable_content_is_removed_and_logged(self, document, caplog):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "bad", document)

        with caplog.at_level(logging.DEBUG):
            assert await queue.peek_next(1) is None

        await _assert_removed(queue, "bad")
        assert "Discarding malformed item bad" in caplog.text
        assert SECRET_TEXT not in caplog.text

    @pytest.mark.parametrize("operation", ["dequeue", "peek_next"])
    async def test_valid_request_behind_malformed_ones_is_next(self, operation):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "bad-1", "not json")
        await _seed(queue, "bad-2", json.dumps(_stored_payload("bad-2", status="lost")))
        await _seed(queue, "good", json.dumps(_stored_payload("good")))

        item = await getattr(queue, operation)(1)

        assert item is not None
        assert item.item_id == "good"
        await _assert_removed(queue, "bad-1")
        await _assert_removed(queue, "bad-2")

    async def test_queue_status_lists_the_valid_requests(self):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "bad", "not json")
        await _seed(queue, "good", json.dumps(_stored_payload("good")))

        status = await queue.get_queue_status(1)

        assert status.size == 1
        assert [item.id for item in status.items] == ["good"]
        await _assert_removed(queue, "bad")

    async def test_clear_completed_removes_the_malformed_request(self):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        await _seed(queue, "bad", "not json")
        await _seed(queue, "good", json.dumps(_stored_payload("good")))

        await queue.clear_completed(1)

        await _assert_removed(queue, "bad")
        assert await queue.get_item_position("good") == 0

    async def test_enqueue_numbers_positions_and_metrics_without_the_malformed_request(self):
        telemetry = Mock(spec=OpenTelemetryRuntime)
        telemetry.start_internal_span.return_value = MagicMock()
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test", telemetry=telemetry)
        await _seed(queue, "bad", "not json")
        item = AudioQueueItem(request=TTSRequest(text="next", guild_id=1, member_id=10), item_id="new")

        await queue.enqueue(item)

        head = await queue.peek_next(1)
        assert head is not None
        assert (head.item_id, head.position_in_queue) == ("new", 0)
        telemetry.record_queue_depth.assert_called_once_with(guild_id=1, depth=1)

    @pytest.mark.parametrize("operation", ["dequeue", "peek_next"])
    async def test_valid_request_behind_ones_without_stored_content_is_next(self, operation):
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test")
        for item_id in ("gone-1", "gone-2"):
            await _seed(queue, item_id, "deleted below")
            await queue._redis.delete(queue._item_key(item_id))
        await _seed(queue, "good", json.dumps(_stored_payload("good")))

        item = await getattr(queue, operation)(1)

        assert item is not None
        assert item.item_id == "good"
        await _assert_removed(queue, "gone-1")
        await _assert_removed(queue, "gone-2")

    async def test_worker_drains_past_a_request_whose_content_expired(self):
        fake_redis = FakeRedis()
        queue = RedisAudioQueue(fake_redis, key_prefix="test")
        await _seed(queue, "gone", json.dumps(_stored_payload("gone")))
        await _seed(queue, "good", json.dumps(_stored_payload("good")))
        fake_redis._expirations[queue._item_key("gone")] = time.time() - 1
        processed: list[str] = []

        async def process(guild_id: int | None) -> Mock:
            item = await queue.dequeue(guild_id)
            assert item is not None
            processed.append(item.item_id)
            return Mock(code="ok")

        worker = BotQueueWorker(audio_queue=queue, queue_orchestrator=Mock(start_processing_for_item=process))

        await worker._drain_guild(1)

        assert processed == ["good"]
        assert await queue.list_guild_ids() == []

    async def test_metrics_skip_a_malformed_head(self):
        telemetry = Mock(spec=OpenTelemetryRuntime)
        queue = RedisAudioQueue(FakeRedis(), key_prefix="test", telemetry=telemetry)
        await _seed(queue, "bad", "not json")
        await _seed(queue, "good", json.dumps(_stored_payload("good")))

        await queue._record_queue_metrics(1)

        telemetry.record_queue_depth.assert_called_once_with(guild_id=1, depth=1)
        telemetry.record_queue_age.assert_called_once()
