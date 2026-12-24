"""Quota rules, and the speech flow from admission to debit and refund."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import UTC, date, datetime
from unittest.mock import MagicMock

import pytest

from src.application.dto import (
    SPEAK_RESULT_GENERATION_TIMEOUT,
    SPEAK_RESULT_OK,
    SPEAK_RESULT_QUEUED,
    SPEAK_RESULT_QUOTA_EXCEEDED,
    SPEAK_RESULT_UNKNOWN_ERROR,
    SpeakTextInputDTO,
    SpeechQuotaDetail,
)
from src.application.speak_use_case import SpeakTextUseCase
from src.application.speech_quota import (
    QuotaAdmission,
    QuotaLimits,
    QuotaReceipt,
    SpeechQuotaService,
    resolve_effective_config,
)
from src.application.tts_queue_orchestrator import TTSQueueOrchestrator
from src.application.voice_channel_resolution import VoiceChannelResolutionService
from src.core.entities import AudioQueueItem, TTSConfig, TTSRequest
from src.infrastructure.audio_queue import InMemoryAudioQueue
from tests.conftest import (
    MockAudioCleanup,
    MockConfigRepository,
    MockTTSEngine,
    MockVoiceChannel,
    MockVoiceChannelRepository,
)

GUILD_ID = 123456789
USER_ID = 987654321
LIMITS = QuotaLimits(free_bytes=5000, paid_bytes=30000)
FISH = TTSConfig(engine="fish-audio", language="pt", voice_id="a" * 32, rate=180)


class MemoryUsageStore:
    def __init__(self):
        self.usage: dict[tuple[int, str], int] = {}
        self.fail_debit = False
        self.fail_credit = False

    async def used_bytes(self, user_id, month):
        return self.usage.get((user_id, month), 0)

    async def try_debit(self, user_id, month, amount, limit):
        if self.fail_debit:
            raise OSError("store is down")
        total = self.usage.get((user_id, month), 0) + amount
        if total > limit:
            return False
        self.usage[(user_id, month)] = total
        return True

    async def credit(self, user_id, month, amount):
        if self.fail_credit:
            raise OSError("store is down")
        self.usage[(user_id, month)] = max(0, self.usage.get((user_id, month), 0) - amount)


class FakeEntitlement:
    def __init__(self, premium=False):
        self.premium = premium
        self.calls = 0

    async def is_premium(self, user_id):
        self.calls += 1
        return self.premium


class Clock:
    def __init__(self):
        self.moment = datetime(2026, 12, 31, 23, 59, tzinfo=UTC)

    def __call__(self):
        return self.moment


def build_quota(store=None, entitlement=None, clock=None):
    return SpeechQuotaService(
        usage_store=store or MemoryUsageStore(),
        entitlement=entitlement or FakeEntitlement(),
        limits=LIMITS,
        now=clock or Clock(),
    )


class TestQuotaService:
    async def test_free_limit_is_exact_and_premium_is_only_asked_above_it(self):
        store, entitlement = MemoryUsageStore(), FakeEntitlement()
        quota = build_quota(store, entitlement)

        assert isinstance(await quota.debit(USER_ID, "a" * 5000), QuotaReceipt)
        assert entitlement.calls == 0

        refusal = await quota.debit(USER_ID, "a")
        assert refusal == SpeechQuotaDetail(premium=False, remaining_bytes=0, renews_on=date(2027, 1, 1))
        assert entitlement.calls == 1
        assert store.usage == {(USER_ID, "2026-12"): 5000}

    async def test_bytes_are_counted_as_utf8(self):
        store = MemoryUsageStore()
        quota = build_quota(store)

        await quota.debit(USER_ID, "çã€🐟")

        assert store.usage[(USER_ID, "2026-12")] == 2 + 2 + 3 + 4

    async def test_free_user_near_the_limit_is_refused_with_what_is_left(self):
        store = MemoryUsageStore()
        store.usage[(USER_ID, "2026-12")] = 4990
        quota = build_quota(store)

        refusal = await quota.check(USER_ID, "a" * 20)

        assert refusal is not None
        assert refusal.remaining_bytes == 10
        assert store.usage[(USER_ID, "2026-12")] == 4990

    async def test_premium_user_gets_the_paid_limit(self):
        store = MemoryUsageStore()
        store.usage[(USER_ID, "2026-12")] = 29990
        quota = build_quota(store, FakeEntitlement(premium=True))

        assert await quota.check(USER_ID, "a" * 10) is None
        assert isinstance(await quota.debit(USER_ID, "a" * 10), QuotaReceipt)
        refusal = await quota.debit(USER_ID, "a")
        assert isinstance(refusal, SpeechQuotaDetail)
        assert refusal.premium is True

    async def test_new_month_starts_from_zero_and_refund_goes_to_the_debited_month(self):
        store, clock = MemoryUsageStore(), Clock()
        quota = build_quota(store, clock=clock)
        receipt = await quota.debit(USER_ID, "a" * 5000)
        assert isinstance(receipt, QuotaReceipt)

        clock.moment = datetime(2027, 1, 1, 0, 0, tzinfo=UTC)
        assert isinstance(await quota.debit(USER_ID, "a" * 100), QuotaReceipt)
        await quota.refund(receipt)

        assert store.usage == {(USER_ID, "2026-12"): 0, (USER_ID, "2027-01"): 100}
        assert (await quota.status(USER_ID)).renews_on == date(2027, 2, 1)

    async def test_status_reports_plan_usage_and_renewal(self):
        store = MemoryUsageStore()
        store.usage[(USER_ID, "2026-12")] = 120

        status = await build_quota(store).status(USER_ID)

        assert (status.premium, status.used_bytes, status.remaining_bytes) == (False, 120, 4880)
        assert status.renews_on == date(2027, 1, 1)


class TestEffectiveConfig:
    async def test_stored_configuration_decides_when_there_is_no_override(self):
        repository = MockConfigRepository()
        repository.configs[GUILD_ID] = replace(FISH, engine="Fish-Audio")

        effective = await resolve_effective_config(
            repository, TTSRequest(text="x", guild_id=GUILD_ID, member_id=USER_ID)
        )

        assert effective.metered is True

    async def test_override_replaces_the_engine_and_keeps_the_stored_output_device(self):
        repository = MockConfigRepository()
        repository.default_config = replace(repository.default_config, engine="fish-audio")
        override = TTSConfig(engine="gtts", language="en", voice_id="en", rate=200, output_device="ignored")

        effective = await resolve_effective_config(
            repository, TTSRequest(text="x", guild_id=GUILD_ID, member_id=USER_ID, config_override=override)
        )

        assert effective.metered is False
        assert effective.config.output_device is None
        assert effective.config.language == "en"


class SlowEngine(MockTTSEngine):
    def __init__(self):
        super().__init__()
        self.started = asyncio.Event()

    async def generate_audio(self, text, config):
        self.started.set()
        await asyncio.sleep(60)
        raise AssertionError("not reached")


class FailingEngine(MockTTSEngine):
    async def generate_audio(self, text, config):
        raise RuntimeError("provider refused")


class Flow:
    """The use case and the orchestrator wired the way the container does it."""

    def __init__(self, *, engine=None, quota_enabled=True, stored=FISH, timeout=30.0, store=None):
        self.store = store or MemoryUsageStore()
        self.entitlement = FakeEntitlement()
        self.quota = build_quota(self.store, self.entitlement)
        self.engine = engine or MockTTSEngine()
        self.repository = MockConfigRepository()
        self.repository.configs[GUILD_ID] = stored
        self.queue = InMemoryAudioQueue()
        channel = MockVoiceChannel(guild_id=GUILD_ID)
        self.channel = channel
        channels = MockVoiceChannelRepository(channel)
        resolution = VoiceChannelResolutionService(channels)
        self.orchestrator = TTSQueueOrchestrator(
            tts_engine=self.engine,
            config_repository=self.repository,
            audio_queue=self.queue,
            voice_channel_resolution=resolution,
            audio_cleanup=MockAudioCleanup(),
            generation_timeout_seconds=timeout,
            quota=self.quota if quota_enabled else None,
        )
        self.use_case = SpeakTextUseCase(
            channel_repository=channels,
            audio_queue=self.queue,
            voice_channel_resolution=resolution,
            queue_orchestrator=self.orchestrator,
            quota_admission=QuotaAdmission(self.quota, self.repository) if quota_enabled else None,
        )

    async def submit(self, text="hello", override=None):
        return await self.use_case.execute(
            SpeakTextInputDTO(text=text, guild_id=GUILD_ID, member_id=USER_ID, config_override=override)
        )

    async def enqueue(self, text="hello"):
        await self.queue.enqueue(AudioQueueItem(request=TTSRequest(text=text, guild_id=GUILD_ID, member_id=USER_ID)))

    async def process(self):
        return await self.orchestrator.start_processing_for_item(GUILD_ID)

    @property
    def used(self):
        return self.store.usage.get((USER_ID, "2026-12"), 0)


class TestSpeechFlow:
    async def test_successful_synthesis_is_debited(self):
        flow = Flow()

        assert (await flow.submit("a" * 120)).code == SPEAK_RESULT_QUEUED
        assert flow.used == 0, "admission reserves nothing"
        assert (await flow.process()).code == SPEAK_RESULT_OK
        assert flow.used == 120

    async def test_admission_refuses_over_quota_without_queueing_or_calling_the_provider(self):
        flow = Flow()
        flow.store.usage[(USER_ID, "2026-12")] = 4999

        result = await flow.submit("hello")

        assert (result.success, result.code, result.queued) == (False, SPEAK_RESULT_QUOTA_EXCEEDED, False)
        assert result.quota == SpeechQuotaDetail(premium=False, remaining_bytes=1, renews_on=date(2027, 1, 1))
        assert flow.engine.calls == []
        assert (await flow.queue.get_queue_status(GUILD_ID)).size == 0

    async def test_accepted_item_that_no_longer_fits_is_dropped_without_calling_the_provider(self):
        flow = Flow()
        assert (await flow.submit("hello")).code == SPEAK_RESULT_QUEUED
        flow.store.usage[(USER_ID, "2026-12")] = 4999

        result = await flow.process()

        assert result.code == SPEAK_RESULT_QUOTA_EXCEEDED
        assert result.quota is not None
        assert flow.engine.calls == []
        assert flow.used == 4999

    async def test_other_engines_are_neither_counted_nor_limited(self):
        flow = Flow(stored=TTSConfig(engine="gtts"))
        flow.store.usage[(USER_ID, "2026-12")] = 5000

        assert (await flow.submit()).code == SPEAK_RESULT_QUEUED
        assert (await flow.process()).code == SPEAK_RESULT_OK
        assert flow.used == 5000

    async def test_premium_disabled_meters_nothing(self):
        flow = Flow(quota_enabled=False)

        assert (await flow.submit("a" * 500)).code == SPEAK_RESULT_QUEUED
        assert (await flow.process()).code == SPEAK_RESULT_OK
        assert flow.store.usage == {}

    async def test_provider_error_is_refunded(self):
        flow = Flow(engine=FailingEngine())
        await flow.enqueue()

        assert (await flow.process()).code == SPEAK_RESULT_UNKNOWN_ERROR
        assert flow.used == 0

    async def test_generation_timeout_is_refunded(self):
        flow = Flow(engine=SlowEngine(), timeout=0.01)
        await flow.enqueue()

        assert (await flow.process()).code == SPEAK_RESULT_GENERATION_TIMEOUT
        assert flow.used == 0

    async def test_cancelled_generation_is_refunded(self):
        engine = SlowEngine()
        flow = Flow(engine=engine)
        await flow.enqueue()
        task = asyncio.create_task(flow.process())
        await engine.started.wait()
        assert flow.used == 5

        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task

        assert flow.used == 0

    async def test_cancellation_during_the_debit_is_refunded(self):
        entered, release = asyncio.Event(), asyncio.Event()

        class SlowStore(MemoryUsageStore):
            async def try_debit(self, user_id, month, amount, limit):
                entered.set()
                await release.wait()
                return await super().try_debit(user_id, month, amount, limit)

        flow = Flow(store=SlowStore())
        await flow.enqueue()
        task = asyncio.create_task(flow.process())
        await entered.wait()

        task.cancel()
        await asyncio.sleep(0)
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await task

        assert flow.used == 0

    async def test_store_error_during_a_cancelled_debit_keeps_the_cancellation(self, caplog):
        entered, release = asyncio.Event(), asyncio.Event()

        class BrokenStore(MemoryUsageStore):
            async def try_debit(self, user_id, month, amount, limit):
                entered.set()
                await release.wait()
                raise OSError("store down")

        flow = Flow(store=BrokenStore())
        await flow.enqueue()
        task = asyncio.create_task(flow.process())
        await entered.wait()

        task.cancel()
        await asyncio.sleep(0)
        release.set()
        with pytest.raises(asyncio.CancelledError):
            await task

        assert "Quota debit failed" in caplog.text
        assert flow.engine.calls == []

    async def test_refusal_is_recorded_under_the_effective_engine(self):
        flow = Flow()
        otel = MagicMock()
        flow.orchestrator._otel_runtime = otel
        await flow.enqueue()
        flow.store.usage[(USER_ID, "2026-12")] = 5000

        assert (await flow.process()).code == SPEAK_RESULT_QUOTA_EXCEEDED
        assert otel.record_queue_item_processed.call_args.kwargs["engine"] == FISH.engine

    async def test_audio_generated_but_not_played_stays_debited(self):
        flow = Flow()

        async def broken_play(audio):
            raise RuntimeError("playback failed")

        flow.channel.play_audio = broken_play
        await flow.enqueue()

        assert (await flow.process()).success is False
        assert flow.used == 5

    async def test_store_error_at_debit_means_no_provider_call(self):
        engine = SlowEngine()
        flow = Flow(engine=engine)
        flow.store.fail_debit = True
        await flow.enqueue()

        assert (await flow.process()).code == SPEAK_RESULT_UNKNOWN_ERROR
        assert not engine.started.is_set()

    async def test_refund_error_does_not_replace_the_original_result(self, caplog):
        flow = Flow(engine=SlowEngine(), timeout=0.01)
        flow.store.fail_credit = True
        await flow.enqueue()

        assert (await flow.process()).code == SPEAK_RESULT_GENERATION_TIMEOUT
        assert "Quota refund failed" in caplog.text
