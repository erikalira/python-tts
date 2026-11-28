"""Tests for the stream poller loop."""

from __future__ import annotations

import asyncio

from src.application.stream_notifications import PollSummary
from src.bot_runtime.stream_poller import StreamPoller


class CountingPoll:
    def __init__(self, summary: PollSummary | None = None, fail_first: int = 0) -> None:
        self.calls = 0
        self.summary = summary or PollSummary()
        self.fail_first = fail_first
        self.first_call = asyncio.Event()

    async def execute(self) -> PollSummary:
        self.calls += 1
        self.first_call.set()
        if self.calls <= self.fail_first:
            raise RuntimeError("check blew up")
        return self.summary


async def wait_for_calls(poll: CountingPoll, count: int) -> None:
    async with asyncio.timeout(2):
        while poll.calls < count:
            await asyncio.sleep(0.005)


async def test_first_check_runs_immediately_then_repeats_each_interval():
    poll = CountingPoll()
    poller = StreamPoller(poll, interval_seconds=0.01)

    await poller.start()
    await wait_for_calls(poll, 3)
    await poller.stop()

    assert poll.calls >= 3


async def test_first_check_does_not_wait_for_the_interval():
    poll = CountingPoll()
    poller = StreamPoller(poll, interval_seconds=3600)

    await poller.start()
    async with asyncio.timeout(1):
        await poll.first_call.wait()
    await poller.stop()

    assert poll.calls == 1


async def test_an_exception_in_a_check_does_not_end_the_loop(caplog):
    poll = CountingPoll(fail_first=2)
    poller = StreamPoller(poll, interval_seconds=0.01)

    with caplog.at_level("ERROR"):
        await poller.start()
        await wait_for_calls(poll, 4)
        running = poller.is_running()
        await poller.stop()

    assert running
    assert "Check failed" in caplog.text


async def test_start_is_idempotent_and_stop_ends_the_task():
    poll = CountingPoll()
    poller = StreamPoller(poll, interval_seconds=3600)

    await poller.start()
    task = poller._task
    assert task is not None
    await poller.start()
    assert poller._task is task and poller.is_running()

    await poller.stop()
    assert not poller.is_running()
    assert task.cancelled() or task.done()
    await poller.stop()  # stopping twice is harmless


async def test_logs_one_line_at_start_and_one_at_stop(caplog):
    poller = StreamPoller(CountingPoll(), interval_seconds=60, platforms=("twitch",))

    with caplog.at_level("INFO"):
        await poller.start()
        await poller.start()  # idempotent: no second line
        await poller.stop()

    messages = [r.getMessage() for r in caplog.records if "Stream poller" in r.getMessage()]
    assert messages == [
        "[STREAMS] Stream poller started, interval=60s, platforms=['twitch']",
        "[STREAMS] Stream poller stopped",
    ]


async def test_a_stopped_poller_can_start_again():
    poll = CountingPoll()
    poller = StreamPoller(poll, interval_seconds=3600)

    await poller.start()
    await poller.stop()
    await poller.start()
    running = poller.is_running()
    await poller.stop()

    assert running


async def test_logs_duration_and_counts_when_something_happened(caplog):
    poll = CountingPoll(PollSummary(channels_checked=4, announced=1, deleted=2))
    poller = StreamPoller(poll, interval_seconds=3600)

    with caplog.at_level("INFO"):
        await poller.start()
        await poll.first_call.wait()
        await asyncio.sleep(0.02)
        await poller.stop()

    assert "channels=4 announced=1 deleted=2" in caplog.text
    assert " ms: " in caplog.text


async def test_quiet_checks_log_below_info(caplog):
    poll = CountingPoll(PollSummary(channels_checked=4))
    poller = StreamPoller(poll, interval_seconds=3600)

    with caplog.at_level("INFO"):
        await poller.start()
        await poll.first_call.wait()
        await asyncio.sleep(0.02)
        await poller.stop()

    assert "Check done" not in caplog.text
