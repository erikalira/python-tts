"""Background poller that runs the stream-notification check on an interval."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Protocol

from src.application.stream_notifications import PollSummary

logger = logging.getLogger(__name__)

DEFAULT_POLL_INTERVAL_SECONDS = 60.0


class PollPort(Protocol):
    async def execute(self) -> PollSummary: ...


class StreamPoller:
    """Run one check immediately, then one per interval, until stopped.

    The immediate first check is the restart reconciliation: persisted state is
    compared with fresh platform state before the first interval elapses. An
    exception in one check is logged and never ends the loop.
    """

    def __init__(
        self,
        poll: PollPort,
        interval_seconds: float = DEFAULT_POLL_INTERVAL_SECONDS,
        platforms: tuple[str, ...] = (),
    ) -> None:
        self._poll = poll
        self._interval_seconds = max(0.0, interval_seconds)
        self._platforms = platforms
        self._task: asyncio.Task[None] | None = None

    async def start(self) -> None:
        if self.is_running():
            return
        self._task = asyncio.create_task(self._run(), name="discord-bot-stream-poller")
        logger.info(
            "[STREAMS] Stream poller started, interval=%.0fs, platforms=%s",
            self._interval_seconds,
            list(self._platforms),
        )

    def is_running(self) -> bool:
        return self._task is not None and not self._task.done()

    async def stop(self) -> None:
        task, self._task = self._task, None
        if task is None or task.done():
            return
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        logger.info("[STREAMS] Stream poller stopped")

    async def _run(self) -> None:
        while True:
            started = time.monotonic()
            await self._check_once(started)
            elapsed = time.monotonic() - started
            await asyncio.sleep(max(0.0, self._interval_seconds - elapsed))

    async def _check_once(self, started: float) -> None:
        try:
            summary = await self._poll.execute()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("[STREAMS] Check failed; will retry next interval")
            return

        quiet = (
            summary.announced == 0 and summary.deleted == 0 and summary.errors == 0 and summary.platforms_failed == 0
        )
        logger.log(
            logging.DEBUG if quiet else logging.INFO,
            "[STREAMS] Check done in %.0f ms: channels=%s announced=%s deleted=%s platform_failures=%s errors=%s",
            (time.monotonic() - started) * 1000,
            summary.channels_checked,
            summary.announced,
            summary.deleted,
            summary.platforms_failed,
            summary.errors,
        )
