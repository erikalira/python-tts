"""Who is premium, and how a user subscribes or manages the subscription.

The payment provider is the only source of truth: it is asked, never notified
(no webhook). Design and limits: ``docs/adr/0011-premium-subscription-with-stripe.md``.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

logger = logging.getLogger(__name__)

LOOKUP_TIMEOUT_SECONDS = 3.0
PREMIUM_TTL_SECONDS = 10 * 60
NOT_PREMIUM_TTL_SECONDS = 60
FAILURE_BACKOFF_SECONDS = 60
MAX_STALE_SECONDS = 24 * 60 * 60


class SubscriptionProviderError(Exception):
    """The provider could not give a usable answer. The message carries no secret.

    The optional fields identify the failed request and are safe to log.
    """

    def __init__(
        self,
        message: str,
        *,
        status: int | None = None,
        error_type: str | None = None,
        code: str | None = None,
        request_id: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status = status
        self.error_type = error_type
        self.code = code
        self.request_id = request_id


class SubscriptionCredentialsError(SubscriptionProviderError):
    """The provider refused the key: an operator problem, not an outage."""


class CustomerNotFoundError(SubscriptionProviderError):
    """The stored customer does not exist at the provider."""


class CustomerStore(Protocol):
    """``(discord_user_id, livemode) -> customer_id``. Raises when unreadable."""

    async def get_customer_id(self, user_id: int, livemode: bool) -> str | None: ...

    async def save_customer_id(self, user_id: int, livemode: bool, customer_id: str) -> str:
        """Store the id unless one exists; return the stored one (first writer wins)."""
        ...


class SubscriptionGateway(Protocol):
    """The payment provider. Every failure is a ``SubscriptionProviderError``."""

    @property
    def livemode(self) -> bool: ...

    async def create_customer(self, user_id: int, *, idempotency_key: str) -> str: ...

    async def has_active_subscription(self, customer_id: str) -> bool: ...

    async def has_unended_subscription(self, customer_id: str) -> bool: ...

    async def find_open_checkout_url(self, customer_id: str) -> str | None: ...

    async def create_checkout_url(self, customer_id: str, *, idempotency_key: str) -> str: ...

    async def create_portal_url(self, customer_id: str) -> str: ...


@dataclass(slots=True)
class _CachedStatus:
    premium: bool = False
    answered_at: float | None = None
    failed_at: float | None = None


class CachedEntitlement:
    """``Entitlement`` backed by the provider, with a short cache and an outage fallback.

    The cache is in memory only, one lookup per user is in flight at a time, and
    a user without a stored customer never causes a provider call.
    """

    def __init__(
        self,
        *,
        customers: CustomerStore,
        gateway: SubscriptionGateway,
        clock: Callable[[], float] = time.monotonic,
        lookup_timeout_seconds: float = LOOKUP_TIMEOUT_SECONDS,
    ) -> None:
        self._customers = customers
        self._gateway = gateway
        self._clock = clock
        self._lookup_timeout_seconds = lookup_timeout_seconds
        self._cache: dict[int, _CachedStatus] = {}
        self._in_flight: dict[int, asyncio.Task[bool]] = {}

    async def is_premium(self, user_id: int) -> bool:
        cached = self._cache.get(user_id)
        if cached is not None:
            now = self._clock()
            if cached.failed_at is not None:
                if now - cached.failed_at < FAILURE_BACKOFF_SECONDS:
                    return self._last_known(cached)
            elif cached.answered_at is not None:
                ttl = PREMIUM_TTL_SECONDS if cached.premium else NOT_PREMIUM_TTL_SECONDS
                if now - cached.answered_at < ttl:
                    return cached.premium

        task = self._in_flight.get(user_id)
        if task is None:
            customer_id = await self._customers.get_customer_id(user_id, self._gateway.livemode)
            if customer_id is None:
                return False
            # Another caller may have started the lookup while the store was read.
            task = self._in_flight.get(user_id)
            if task is None:
                task = asyncio.create_task(self._look_up(user_id, customer_id))
                self._in_flight[user_id] = task
                task.add_done_callback(lambda _: self._in_flight.pop(user_id, None))
        # Shielded: one caller giving up must not cancel the lookup others wait for.
        return await asyncio.shield(task)

    async def _look_up(self, user_id: int, customer_id: str) -> bool:
        try:
            premium = await asyncio.wait_for(
                self._gateway.has_active_subscription(customer_id), timeout=self._lookup_timeout_seconds
            )
        except CustomerNotFoundError:
            log_missing_customer(user_id)
            premium = False
        except SubscriptionCredentialsError as exc:
            logger.error("[PREMIUM] Operator error: the payment provider rejected the API key (%s)", exc)
            return self._record_failure(user_id)
        except SubscriptionProviderError as exc:
            logger.warning("[PREMIUM] Subscription lookup failed: %s", exc)
            return self._record_failure(user_id)
        except TimeoutError:
            logger.warning("[PREMIUM] Subscription lookup timed out")
            return self._record_failure(user_id)
        self._cache[user_id] = _CachedStatus(premium=premium, answered_at=self._clock())
        return premium

    def _record_failure(self, user_id: int) -> bool:
        cached = self._cache.setdefault(user_id, _CachedStatus())
        cached.failed_at = self._clock()
        return self._last_known(cached)

    def _last_known(self, cached: _CachedStatus) -> bool:
        if cached.answered_at is None or self._clock() - cached.answered_at >= MAX_STALE_SECONDS:
            return False
        return cached.premium


def log_missing_customer(user_id: int) -> None:
    logger.error(
        "[PREMIUM] Operator action needed: the stored payment customer of user %s does not exist at the provider; "
        "treated as not premium and left unchanged",
        user_id,
    )


class PremiumLinkKind(StrEnum):
    CHECKOUT = "checkout"
    MANAGE = "manage"
    NOT_SUBSCRIBED = "not_subscribed"


@dataclass(frozen=True, slots=True)
class PremiumLink:
    kind: PremiumLinkKind
    # A session link grants access to the user's billing: kept out of repr and logs.
    url: str | None = None

    def __repr__(self) -> str:
        return f"PremiumLink(kind={self.kind.value!r})"


class PremiumSubscriptionService:
    """Hand out checkout and portal links, never offering a second subscription."""

    def __init__(self, *, customers: CustomerStore, gateway: SubscriptionGateway) -> None:
        self._customers = customers
        self._gateway = gateway
        self._locks: dict[int, asyncio.Lock] = {}

    async def subscribe(self, user_id: int) -> PremiumLink:
        """A checkout link, or the manage link when a subscription has not ended.

        Reads the provider fresh. Any provider or store failure raises and no
        link is given.
        """
        # One attempt at a time per user: two quick commands must not create two
        # customers or two sessions.
        lock = self._locks.setdefault(user_id, asyncio.Lock())
        async with lock:
            customer_id = await self._customer_id(user_id)
            if customer_id is None:
                created = await self._gateway.create_customer(user_id, idempotency_key=self._customer_key(user_id))
                # Persisted before any link exists, so no payment can be orphaned.
                customer_id = await self._customers.save_customer_id(user_id, self._gateway.livemode, created)
            try:
                if await self._gateway.has_unended_subscription(customer_id):
                    return PremiumLink(PremiumLinkKind.MANAGE, await self._gateway.create_portal_url(customer_id))
                url = await self._gateway.find_open_checkout_url(customer_id)
                if url is None:
                    url = await self._gateway.create_checkout_url(customer_id, idempotency_key=uuid.uuid4().hex)
            except CustomerNotFoundError:
                log_missing_customer(user_id)
                raise
            return PremiumLink(PremiumLinkKind.CHECKOUT, url)

    async def manage(self, user_id: int) -> PremiumLink:
        customer_id = await self._customer_id(user_id)
        if customer_id is None:
            return PremiumLink(PremiumLinkKind.NOT_SUBSCRIBED)
        try:
            return PremiumLink(PremiumLinkKind.MANAGE, await self._gateway.create_portal_url(customer_id))
        except CustomerNotFoundError:
            log_missing_customer(user_id)
            raise

    async def _customer_id(self, user_id: int) -> str | None:
        return await self._customers.get_customer_id(user_id, self._gateway.livemode)

    def _customer_key(self, user_id: int) -> str:
        mode = "live" if self._gateway.livemode else "test"
        return f"tts-premium-customer-{mode}-{user_id}"
