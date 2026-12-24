"""Stripe REST client implementing ``SubscriptionGateway`` over ``aiohttp``.

Secrecy rules for this module: the API key is only placed in the request
header. Failures keep the HTTP status, Stripe's error ``type`` and ``code`` and
the request id, never the response body, the URL, headers or the ``repr`` of an
underlying exception. Session URLs are returned and never logged.
"""

from __future__ import annotations

from collections.abc import Mapping

import aiohttp

from src.application.premium_subscription import (
    CustomerNotFoundError,
    SubscriptionCredentialsError,
    SubscriptionProviderError,
)
from src.core.parsed_values import is_json_array, is_json_object

# Fixed on purpose: a configurable base URL would let configuration redirect the key.
STRIPE_API_URL = "https://api.stripe.com/v1"
# Where Stripe sends the browser after checkout or the portal. The bot exposes no page of its own.
RETURN_URL = "https://discord.com/channels/@me"
REQUEST_TIMEOUT_SECONDS = 10.0
# Statuses of a subscription that is over and can never charge again.
_ENDED_STATUSES = frozenset({"canceled", "incomplete_expired"})
_LIST_LIMIT = "100"


class StripeSubscriptionGateway:
    def __init__(self, api_key: str, price_id: str, *, timeout_seconds: float = REQUEST_TIMEOUT_SECONDS) -> None:
        self._api_key = api_key
        self._price_id = price_id
        self._timeout = aiohttp.ClientTimeout(total=timeout_seconds)
        self._session: aiohttp.ClientSession | None = None

    def __repr__(self) -> str:
        return f"StripeSubscriptionGateway(livemode={self.livemode})"

    @property
    def livemode(self) -> bool:
        return not is_test_key(self._api_key)

    async def aclose(self) -> None:
        if self._session is not None and not self._session.closed:
            await self._session.close()
        self._session = None

    async def create_customer(self, user_id: int, *, idempotency_key: str) -> str:
        body = await self._request(
            "POST",
            "/customers",
            form={"metadata[discord_user_id]": str(user_id)},
            idempotency_key=idempotency_key,
        )
        return _required_text(body, "id")

    async def has_active_subscription(self, customer_id: str) -> bool:
        body = await self._request(
            "GET",
            "/subscriptions",
            params={"customer": customer_id, "status": "active", "limit": "1"},
            about_customer=True,
        )
        return bool(_items(body))

    async def has_unended_subscription(self, customer_id: str) -> bool:
        # Without a status filter Stripe lists every subscription that is not canceled.
        body = await self._request(
            "GET",
            "/subscriptions",
            params={"customer": customer_id, "limit": _LIST_LIMIT},
            about_customer=True,
        )
        # An unknown status counts as not ended: refusing a checkout is the safe side.
        return any(item.get("status") not in _ENDED_STATUSES for item in _items(body))

    async def find_open_checkout_url(self, customer_id: str) -> str | None:
        body = await self._request(
            "GET",
            "/checkout/sessions",
            params={"customer": customer_id, "status": "open", "limit": _LIST_LIMIT},
            about_customer=True,
        )
        for session in _items(body):
            url = session.get("url")
            if session.get("mode") == "subscription" and isinstance(url, str) and url:
                return url
        return None

    async def create_checkout_url(self, customer_id: str, *, idempotency_key: str) -> str:
        body = await self._request(
            "POST",
            "/checkout/sessions",
            form={
                "customer": customer_id,
                "mode": "subscription",
                "line_items[0][price]": self._price_id,
                "line_items[0][quantity]": "1",
                "success_url": RETURN_URL,
                "cancel_url": RETURN_URL,
            },
            idempotency_key=idempotency_key,
        )
        return _required_text(body, "url")

    async def create_portal_url(self, customer_id: str) -> str:
        body = await self._request(
            "POST",
            "/billing_portal/sessions",
            form={"customer": customer_id, "return_url": RETURN_URL},
            about_customer=True,
        )
        return _required_text(body, "url")

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, str] | None = None,
        form: Mapping[str, str] | None = None,
        idempotency_key: str | None = None,
        about_customer: bool = False,
    ) -> dict[str, object]:
        """One call. ``about_customer`` marks calls whose only referenced object is the customer."""
        headers = {"Authorization": f"Bearer {self._api_key}"}
        if idempotency_key is not None:
            headers["Idempotency-Key"] = idempotency_key
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self._timeout)
        try:
            async with self._session.request(
                method,
                f"{STRIPE_API_URL}{path}",
                params=dict(params) if params else None,
                data=dict(form) if form else None,
                headers=headers,
                allow_redirects=False,
            ) as response:
                status = response.status
                request_id = response.headers.get("Request-Id")
                try:
                    body: object = await response.json(content_type=None)
                except ValueError:
                    body = None
        except TimeoutError:
            raise SubscriptionProviderError("Stripe request timed out") from None
        except (aiohttp.ClientError, ValueError) as exc:
            # Class name only: the text of these errors can quote the URL or a header.
            # ValueError covers a header value aiohttp refuses, such as a key with a newline.
            raise SubscriptionProviderError(f"Stripe request failed: {type(exc).__name__}") from None

        if status != 200:
            raise _failure(status, body, request_id, about_customer=about_customer)
        if not is_json_object(body):
            raise SubscriptionProviderError(
                f"Unexpected Stripe response (request {request_id})", status=status, request_id=request_id
            )
        return body


def is_test_key(api_key: str) -> bool:
    return api_key.startswith(("rk_test_", "sk_test_"))


def _failure(status: int, body: object, request_id: str | None, *, about_customer: bool) -> SubscriptionProviderError:
    error = body.get("error") if is_json_object(body) else None
    error_type = code = None
    if is_json_object(error):
        error_type, code = _optional_text(error, "type"), _optional_text(error, "code")
    message = f"Stripe answered {status} (type={error_type}, code={code}, request={request_id})"
    kind = SubscriptionProviderError
    if status in (401, 403):
        kind = SubscriptionCredentialsError
    elif about_customer and code == "resource_missing":
        kind = CustomerNotFoundError
    return kind(message, status=status, error_type=error_type, code=code, request_id=request_id)


def _optional_text(body: dict[str, object], key: str) -> str | None:
    value = body.get(key)
    return value if isinstance(value, str) else None


def _items(body: dict[str, object]) -> list[dict[str, object]]:
    data = body.get("data")
    if not is_json_array(data):
        raise SubscriptionProviderError("Unexpected Stripe list response")
    items: list[dict[str, object]] = []
    for item in data:
        if not is_json_object(item):
            raise SubscriptionProviderError("Unexpected Stripe list response")
        items.append(item)
    return items


def _required_text(body: dict[str, object], key: str) -> str:
    value = body.get(key)
    if not isinstance(value, str) or not value:
        raise SubscriptionProviderError(f"Stripe response has no '{key}'")
    return value
