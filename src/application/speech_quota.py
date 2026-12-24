"""Monthly Fish Audio quota per Discord user, counted in UTF-8 bytes of text.

A request is checked at admission (nothing is reserved) and debited just before
the provider is called; the debit is the authoritative check.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from typing import Protocol

from src.application.dto import SpeechQuotaDetail
from src.core.entities import TTSConfig, TTSRequest
from src.core.interfaces import IConfigRepository

METERED_ENGINE = "fish-audio"


class UsageStore(Protocol):
    """Bytes used per user and UTC month (``YYYY-MM``).

    Implementations must not block the event loop. A store that cannot be read
    or written raises; it never reports zero.
    """

    async def used_bytes(self, user_id: int, month: str) -> int: ...

    async def try_debit(self, user_id: int, month: str, amount: int, limit: int) -> bool:
        """Atomically add ``amount`` unless the month total would pass ``limit``."""
        ...

    async def credit(self, user_id: int, month: str, amount: int) -> None:
        """Give ``amount`` back to ``month``, never taking the total below zero."""
        ...


class Entitlement(Protocol):
    async def is_premium(self, user_id: int) -> bool: ...


@dataclass(frozen=True, slots=True)
class QuotaLimits:
    free_bytes: int
    paid_bytes: int


@dataclass(frozen=True, slots=True)
class QuotaReceipt:
    """What a debit took, so the same month can be credited back."""

    user_id: int
    month: str
    amount: int


@dataclass(frozen=True, slots=True)
class QuotaStatus:
    premium: bool
    used_bytes: int
    limit_bytes: int
    renews_on: date

    @property
    def remaining_bytes(self) -> int:
        return max(0, self.limit_bytes - self.used_bytes)


@dataclass(frozen=True, slots=True)
class EffectiveTTSConfig:
    config: TTSConfig
    metered: bool


async def resolve_effective_config(config_repository: IConfigRepository, request: TTSRequest) -> EffectiveTTSConfig:
    """The configuration a request will be generated with, and whether it is metered.

    A request override replaces the stored voice settings; the output device
    always comes from the stored configuration.
    """
    config = await config_repository.load_config_async(request.guild_id, user_id=request.member_id)
    override = request.config_override
    if override is not None:
        config = TTSConfig(
            engine=override.engine,
            language=override.language,
            voice_id=override.voice_id,
            rate=override.rate,
            output_device=config.output_device,
        )
    # The engine router lower-cases the name, so metering must too.
    return EffectiveTTSConfig(config=config, metered=config.engine.lower() == METERED_ENGINE)


def text_cost(text: str) -> int:
    """UTF-8 bytes billed for ``text``; a lone surrogate counts as one byte."""
    return len(text.encode("utf-8", errors="replace"))


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _renewal_date(moment: datetime) -> date:
    if moment.month == 12:
        return date(moment.year + 1, 1, 1)
    return date(moment.year, moment.month + 1, 1)


class SpeechQuotaService:
    """Apply the free and paid limits. Premium is only asked when the free limit is not enough."""

    def __init__(
        self,
        *,
        usage_store: UsageStore,
        entitlement: Entitlement,
        limits: QuotaLimits,
        now: Callable[[], datetime] = _utc_now,
    ) -> None:
        self._usage = usage_store
        self._entitlement = entitlement
        self._limits = limits
        self._now = now

    async def check(self, user_id: int, text: str) -> SpeechQuotaDetail | None:
        """Return why ``text`` does not fit, or None. Reserves nothing."""
        moment = self._now()
        amount = text_cost(text)
        used = await self._usage.used_bytes(user_id, _month(moment))
        if used + amount <= self._limits.free_bytes:
            return None
        premium = await self._entitlement.is_premium(user_id)
        limit = self._limit_for(premium)
        if used + amount <= limit:
            return None
        return SpeechQuotaDetail(premium=premium, remaining_bytes=max(0, limit - used), renews_on=_renewal_date(moment))

    async def debit(self, user_id: int, text: str) -> QuotaReceipt | SpeechQuotaDetail:
        moment = self._now()
        month = _month(moment)
        amount = text_cost(text)
        receipt = QuotaReceipt(user_id=user_id, month=month, amount=amount)
        if await self._usage.try_debit(user_id, month, amount, self._limits.free_bytes):
            return receipt
        premium = await self._entitlement.is_premium(user_id)
        limit = self._limit_for(premium)
        if premium and await self._usage.try_debit(user_id, month, amount, limit):
            return receipt
        used = await self._usage.used_bytes(user_id, month)
        return SpeechQuotaDetail(premium=premium, remaining_bytes=max(0, limit - used), renews_on=_renewal_date(moment))

    async def refund(self, receipt: QuotaReceipt) -> None:
        await self._usage.credit(receipt.user_id, receipt.month, receipt.amount)

    async def status(self, user_id: int) -> QuotaStatus:
        moment = self._now()
        premium = await self._entitlement.is_premium(user_id)
        return QuotaStatus(
            premium=premium,
            used_bytes=await self._usage.used_bytes(user_id, _month(moment)),
            limit_bytes=self._limit_for(premium),
            renews_on=_renewal_date(moment),
        )

    def _limit_for(self, premium: bool) -> int:
        return self._limits.paid_bytes if premium else self._limits.free_bytes


def _month(moment: datetime) -> str:
    return f"{moment.year:04d}-{moment.month:02d}"


class QuotaAdmission:
    """Refuse an over-quota request while the caller can still be told."""

    def __init__(self, quota: SpeechQuotaService, config_repository: IConfigRepository) -> None:
        self._quota = quota
        self._config_repository = config_repository

    async def check(self, request: TTSRequest) -> SpeechQuotaDetail | None:
        if request.member_id is None:
            return None
        effective = await resolve_effective_config(self._config_repository, request)
        if not effective.metered:
            return None
        return await self._quota.check(request.member_id, request.text)
