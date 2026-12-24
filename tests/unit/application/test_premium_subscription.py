"""Entitlement cache and outage rules, and the subscribe and manage flows."""

from __future__ import annotations

import asyncio

import pytest

from src.application.premium_subscription import (
    CachedEntitlement,
    CustomerNotFoundError,
    PremiumLink,
    PremiumLinkKind,
    PremiumSubscriptionService,
    SubscriptionCredentialsError,
    SubscriptionProviderError,
)

USER_ID = 42


class MemoryCustomers:
    def __init__(self, customer_id=None):
        self.stored: dict[tuple[int, bool], str] = {}
        if customer_id:
            self.stored[(USER_ID, False)] = customer_id
        self.broken = False

    async def get_customer_id(self, user_id, livemode):
        await asyncio.sleep(0)
        if self.broken:
            raise OSError("store is down")
        return self.stored.get((user_id, livemode))

    async def save_customer_id(self, user_id, livemode, customer_id):
        return self.stored.setdefault((user_id, livemode), customer_id)


class FakeGateway:
    livemode = False

    def __init__(self):
        self.active = True
        self.unended = False
        self.open_url = None
        self.error: Exception | None = None
        self.delay = 0.0
        self.calls: list[str] = []
        self.keys: list[str] = []

    async def _call(self, name):
        self.calls.append(name)
        await asyncio.sleep(self.delay)
        if self.error is not None:
            raise self.error

    async def create_customer(self, user_id, *, idempotency_key):
        await self._call("create_customer")
        self.keys.append(idempotency_key)
        return f"cus_{user_id}"

    async def has_active_subscription(self, customer_id):
        await self._call("has_active")
        return self.active

    async def has_unended_subscription(self, customer_id):
        await self._call("has_unended")
        return self.unended

    async def find_open_checkout_url(self, customer_id):
        await self._call("find_open")
        return self.open_url

    async def create_checkout_url(self, customer_id, *, idempotency_key):
        await self._call("create_checkout")
        self.keys.append(idempotency_key)
        self.open_url = "https://checkout.example/session"
        return self.open_url

    async def create_portal_url(self, customer_id):
        await self._call("portal")
        return "https://portal.example/session"


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


@pytest.fixture
def gateway():
    return FakeGateway()


@pytest.fixture
def clock():
    return Clock()


def entitlement_for(gateway, clock, customers=None, timeout=3.0):
    return CachedEntitlement(
        customers=customers or MemoryCustomers("cus_1"),
        gateway=gateway,
        clock=clock,
        lookup_timeout_seconds=timeout,
    )


class TestCachedEntitlement:
    async def test_user_without_customer_never_calls_the_provider(self, gateway, clock):
        entitlement = entitlement_for(gateway, clock, MemoryCustomers())

        assert await entitlement.is_premium(USER_ID) is False
        assert gateway.calls == []

    async def test_premium_answer_lasts_ten_minutes(self, gateway, clock):
        entitlement = entitlement_for(gateway, clock)

        assert await entitlement.is_premium(USER_ID) is True
        gateway.active = False
        clock.now += 599
        assert await entitlement.is_premium(USER_ID) is True
        clock.now += 1
        assert await entitlement.is_premium(USER_ID) is False
        assert len(gateway.calls) == 2

    async def test_not_premium_answer_lasts_one_minute_so_a_payment_is_seen(self, gateway, clock):
        gateway.active = False
        entitlement = entitlement_for(gateway, clock)

        assert await entitlement.is_premium(USER_ID) is False
        gateway.active = True
        clock.now += 59
        assert await entitlement.is_premium(USER_ID) is False
        clock.now += 1
        assert await entitlement.is_premium(USER_ID) is True

    async def test_outage_uses_the_last_answer_for_less_than_24_hours(self, gateway, clock):
        entitlement = entitlement_for(gateway, clock)
        await entitlement.is_premium(USER_ID)
        gateway.error = SubscriptionProviderError("Stripe answered 500")

        clock.now += 24 * 3600 - 1
        assert await entitlement.is_premium(USER_ID) is True
        clock.now += 61
        assert await entitlement.is_premium(USER_ID) is False

    async def test_failed_lookup_is_not_repeated_within_a_minute(self, gateway, clock):
        gateway.error = SubscriptionProviderError("Stripe answered 500")
        entitlement = entitlement_for(gateway, clock)

        assert await entitlement.is_premium(USER_ID) is False
        clock.now += 59
        assert await entitlement.is_premium(USER_ID) is False
        assert len(gateway.calls) == 1
        clock.now += 1
        gateway.error = None
        assert await entitlement.is_premium(USER_ID) is True

    async def test_slow_lookup_times_out_as_a_failure(self, gateway, clock, caplog):
        gateway.delay = 30
        entitlement = entitlement_for(gateway, clock, timeout=0.01)

        assert await entitlement.is_premium(USER_ID) is False
        assert "timed out" in caplog.text

    async def test_concurrent_callers_share_one_lookup(self, gateway, clock):
        gateway.delay = 0.02
        entitlement = entitlement_for(gateway, clock)

        answers = await asyncio.gather(*(entitlement.is_premium(USER_ID) for _ in range(5)))

        assert answers == [True] * 5
        assert gateway.calls == ["has_active"]

    async def test_rejected_key_is_logged_as_an_operator_error(self, gateway, clock, caplog):
        gateway.error = SubscriptionCredentialsError("Stripe answered 401")

        assert await entitlement_for(gateway, clock).is_premium(USER_ID) is False
        assert "Operator error" in caplog.text

    async def test_missing_customer_is_not_premium_and_keeps_the_mapping(self, gateway, clock, caplog):
        gateway.error = CustomerNotFoundError("resource_missing")
        customers = MemoryCustomers("cus_1")

        assert await entitlement_for(gateway, clock, customers).is_premium(USER_ID) is False
        assert customers.stored == {(USER_ID, False): "cus_1"}
        assert "Operator action needed" in caplog.text

    async def test_unreadable_mapping_raises(self, gateway, clock):
        customers = MemoryCustomers("cus_1")
        customers.broken = True

        with pytest.raises(OSError):
            await entitlement_for(gateway, clock, customers).is_premium(USER_ID)


class TestSubscriptionService:
    async def test_new_user_gets_a_checkout_link_after_the_mapping_is_saved(self, gateway):
        customers = MemoryCustomers()

        link = await PremiumSubscriptionService(customers=customers, gateway=gateway).subscribe(USER_ID)

        assert link.kind is PremiumLinkKind.CHECKOUT
        assert customers.stored == {(USER_ID, False): f"cus_{USER_ID}"}
        assert gateway.keys[0] == f"tts-premium-customer-test-{USER_ID}"

    async def test_two_concurrent_subscribes_make_one_customer_and_one_session(self, gateway):
        gateway.delay = 0.01
        service = PremiumSubscriptionService(customers=MemoryCustomers(), gateway=gateway)

        first, second = await asyncio.gather(service.subscribe(USER_ID), service.subscribe(USER_ID))

        assert first.url == second.url
        assert gateway.calls.count("create_customer") == 1
        assert gateway.calls.count("create_checkout") == 1

    async def test_each_checkout_attempt_has_its_own_key(self, gateway):
        service = PremiumSubscriptionService(customers=MemoryCustomers("cus_1"), gateway=gateway)

        await service.subscribe(USER_ID)
        gateway.open_url = None
        await service.subscribe(USER_ID)

        assert len(set(gateway.keys)) == 2

    async def test_unended_subscription_gets_the_manage_link(self, gateway):
        gateway.unended = True

        link = await PremiumSubscriptionService(customers=MemoryCustomers("cus_1"), gateway=gateway).subscribe(USER_ID)

        assert link.kind is PremiumLinkKind.MANAGE
        assert "create_checkout" not in gateway.calls

    @pytest.mark.parametrize("error", [SubscriptionProviderError("x"), CustomerNotFoundError("x")])
    async def test_provider_error_gives_no_link(self, gateway, error):
        gateway.error = error
        customers = MemoryCustomers("cus_1")

        with pytest.raises(SubscriptionProviderError):
            await PremiumSubscriptionService(customers=customers, gateway=gateway).subscribe(USER_ID)
        assert "create_customer" not in gateway.calls

    async def test_unreadable_store_does_not_create_a_customer(self, gateway):
        customers = MemoryCustomers()
        customers.broken = True

        with pytest.raises(OSError):
            await PremiumSubscriptionService(customers=customers, gateway=gateway).subscribe(USER_ID)
        assert gateway.calls == []

    async def test_manage_without_a_customer_does_not_call_the_provider(self, gateway):
        link = await PremiumSubscriptionService(customers=MemoryCustomers(), gateway=gateway).manage(USER_ID)

        assert link.kind is PremiumLinkKind.NOT_SUBSCRIBED
        assert gateway.calls == []

    def test_link_url_is_not_in_repr(self):
        link = PremiumLink(PremiumLinkKind.CHECKOUT, "https://checkout.example/secret")

        assert "secret" not in repr(link)
        assert "secret" not in f"{link}"
