"""Stripe gateway against a local fake server (no external network)."""

from __future__ import annotations

import asyncio
import logging

import pytest
from aiohttp import web
from aiohttp.test_utils import TestServer

from src.application.premium_subscription import (
    CachedEntitlement,
    CustomerNotFoundError,
    SubscriptionCredentialsError,
    SubscriptionProviderError,
)
from src.infrastructure import stripe_gateway
from src.infrastructure.stripe_gateway import StripeSubscriptionGateway

API_KEY = "rk_test_SUPERSECRETKEY"
SESSION_URL = "https://checkout.stripe.example/c/pay/cs_test_SECRETSESSION"


class FakeStripe:
    """Just enough of the five endpoints, keeping what each request carried."""

    def __init__(self):
        self.subscriptions: list[dict[str, str]] = []
        self.sessions: list[dict[str, str]] = []
        self.failure: tuple[int, dict[str, object]] | None = None
        self.delay = 0.0
        self.requests: list[tuple[str, str, dict[str, str], dict[str, str]]] = []

    async def handle(self, request: web.Request) -> web.StreamResponse:
        received = await request.post() if request.method == "POST" else request.query
        data = {key: str(value) for key, value in received.items()}
        self.requests.append((request.method, request.path, data, dict(request.headers)))
        await asyncio.sleep(self.delay)
        if self.failure is not None:
            status, body = self.failure
            headers = {"Request-Id": "req_123", "Location": "/elsewhere"}
            return web.json_response(body, status=status, headers=headers)
        path = request.path
        if path == "/v1/customers":
            return web.json_response({"id": "cus_123"})
        if path == "/v1/subscriptions":
            wanted = data.get("status")
            matching = [s for s in self.subscriptions if wanted is None or s["status"] == wanted]
            return web.json_response({"data": matching})
        if path == "/v1/checkout/sessions" and request.method == "GET":
            return web.json_response({"data": self.sessions})
        return web.json_response({"url": SESSION_URL})


@pytest.fixture
async def stripe(monkeypatch):
    fake = FakeStripe()
    app = web.Application()
    app.router.add_route("*", "/{tail:.*}", fake.handle)
    server = TestServer(app)
    await server.start_server()
    monkeypatch.setattr(stripe_gateway, "STRIPE_API_URL", str(server.make_url("/v1")))
    yield fake
    await server.close()


@pytest.fixture
async def gateway(stripe):
    client = StripeSubscriptionGateway(API_KEY, "price_1", timeout_seconds=2)
    yield client
    await client.aclose()


@pytest.mark.parametrize(
    ("status", "active", "unended"),
    [
        ("active", True, True),
        ("past_due", False, True),
        ("unpaid", False, True),
        ("incomplete", False, True),
        ("paused", False, True),
        ("trialing", False, True),
        ("canceled", False, False),
        ("incomplete_expired", False, False),
    ],
)
async def test_subscription_statuses(stripe, gateway, status, active, unended):
    stripe.subscriptions = [{"status": status}]

    assert await gateway.has_active_subscription("cus_123") is active
    assert await gateway.has_unended_subscription("cus_123") is unended


async def test_requests_carry_form_data_auth_and_idempotency_keys(stripe, gateway):
    assert await gateway.create_customer(42, idempotency_key="customer-key") == "cus_123"
    assert await gateway.create_checkout_url("cus_123", idempotency_key="checkout-key") == SESSION_URL
    assert await gateway.create_portal_url("cus_123") == SESSION_URL

    customer, checkout, portal = stripe.requests
    assert customer[:3] == ("POST", "/v1/customers", {"metadata[discord_user_id]": "42"})
    assert customer[3]["Authorization"] == f"Bearer {API_KEY}"
    assert customer[3]["Idempotency-Key"] == "customer-key"
    assert checkout[2]["mode"] == "subscription"
    assert checkout[2]["line_items[0][price]"] == "price_1"
    assert checkout[2]["customer"] == "cus_123"
    assert checkout[3]["Idempotency-Key"] == "checkout-key"
    assert portal[1] == "/v1/billing_portal/sessions"


async def test_only_an_open_subscription_checkout_is_reused(stripe, gateway):
    stripe.sessions = [{"mode": "payment", "url": "https://other.example"}]
    assert await gateway.find_open_checkout_url("cus_123") is None

    stripe.sessions.append({"mode": "subscription", "url": SESSION_URL})
    assert await gateway.find_open_checkout_url("cus_123") == SESSION_URL
    assert stripe.requests[-1][2]["status"] == "open"


@pytest.mark.parametrize(
    ("status", "code", "expected"),
    [
        (500, None, SubscriptionProviderError),
        (401, None, SubscriptionCredentialsError),
        (403, None, SubscriptionCredentialsError),
        (400, "resource_missing", CustomerNotFoundError),
        (302, None, SubscriptionProviderError),
    ],
)
async def test_failures_are_classified_and_carry_no_body(stripe, gateway, caplog, status, code, expected):
    caplog.set_level(logging.DEBUG)
    body = {"error": {"type": "invalid_request_error", "code": code, "message": f"{API_KEY} {SESSION_URL}"}}
    stripe.failure = (status, body)

    with pytest.raises(expected) as failure:
        await gateway.has_active_subscription("cus_123")

    assert type(failure.value) is expected
    assert "req_123" in str(failure.value)
    error = failure.value
    assert (error.status, error.error_type, error.code, error.request_id) == (
        status,
        "invalid_request_error",
        code,
        "req_123",
    )
    for text in (str(failure.value), repr(failure.value), repr(gateway), caplog.text):
        assert "SECRET" not in text
    assert len(stripe.requests) == 1, "redirects are not followed"


async def test_missing_price_at_checkout_is_not_a_missing_customer(stripe, gateway):
    stripe.failure = (400, {"error": {"code": "resource_missing"}})

    with pytest.raises(SubscriptionProviderError) as failure:
        await gateway.create_checkout_url("cus_123", idempotency_key="k")

    assert not isinstance(failure.value, CustomerNotFoundError)


async def test_client_timeout_and_refused_connection(stripe, monkeypatch):
    stripe.delay = 0.3
    slow = StripeSubscriptionGateway(API_KEY, "price_1", timeout_seconds=0.05)
    with pytest.raises(SubscriptionProviderError, match="timed out"):
        await slow.has_active_subscription("cus_123")

    monkeypatch.setattr(stripe_gateway, "STRIPE_API_URL", "http://127.0.0.1:9/v1")
    with pytest.raises(SubscriptionProviderError) as failure:
        await slow.has_active_subscription("cus_123")
    assert "127.0.0.1" not in str(failure.value)
    await slow.aclose()


async def test_a_key_aiohttp_refuses_is_not_echoed(stripe):
    broken = StripeSubscriptionGateway("rk_test_SECRET\nX: 1", "price_1")

    with pytest.raises(SubscriptionProviderError) as failure:
        await broken.has_active_subscription("cus_123")

    assert "SECRET" not in str(failure.value)
    assert failure.value.__cause__ is None
    await broken.aclose()


async def test_outage_keeps_premium_only_while_the_answer_is_fresh_enough(stripe, gateway, caplog):
    now = [0.0]

    class Customers:
        async def get_customer_id(self, user_id, livemode):
            return "cus_123"

        async def save_customer_id(self, user_id, livemode, customer_id):
            return customer_id

    stripe.subscriptions = [{"status": "active"}]
    entitlement = CachedEntitlement(customers=Customers(), gateway=gateway, clock=lambda: now[0])
    assert await entitlement.is_premium(1) is True

    stripe.failure = (503, {})
    now[0] = 3600
    assert await entitlement.is_premium(1) is True
    now[0] = 25 * 3600
    assert await entitlement.is_premium(1) is False
    assert "SECRET" not in caplog.text


@pytest.mark.parametrize(("key", "livemode"), [("rk_test_x", False), ("sk_test_x", False), ("rk_live_x", True)])
def test_livemode_follows_the_key_prefix(key, livemode):
    assert StripeSubscriptionGateway(key, "price_1").livemode is livemode
