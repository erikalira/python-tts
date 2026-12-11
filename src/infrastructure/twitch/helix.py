"""Twitch Helix client implementing the stream status provider contract.

Secrecy rules for this module: the client secret and the access token are only
ever placed in the request that needs them. They are never logged, never part of
an exception message and never part of a returned result. Failure reasons are
limited to an HTTP status code or a short fixed phrase.
"""

from __future__ import annotations

import asyncio
import logging
import re
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Protocol

import aiohttp

from src.application.stream_notifications import (
    ChannelLookup,
    ChannelRef,
    LiveStream,
    StatusBatch,
)
from src.core.parsed_values import is_json_array, is_json_object, require_json_object

logger = logging.getLogger(__name__)

PLATFORM = "twitch"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"  # nosec B105 - public OAuth endpoint, not a credential
HELIX_URL = "https://api.twitch.tv/helix"
MAX_IDS_PER_REQUEST = 100
REQUEST_TIMEOUT_SECONDS = 10.0
# Refresh slightly before the token expires so a request never races the expiry.
TOKEN_EXPIRY_SKEW_SECONDS = 60.0

_LOGIN = re.compile(r"^[A-Za-z0-9_]{4,25}$")


class TransportError(Exception):
    """Network-level failure. ``reason`` is a fixed phrase, never response content."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass(frozen=True, slots=True)
class HttpResponse:
    status: int
    body: object = None


class HttpTransport(Protocol):
    async def request(
        self,
        method: str,
        url: str,
        *,
        params: Sequence[tuple[str, str]] | None = None,
        headers: Mapping[str, str] | None = None,
        form: Mapping[str, str] | None = None,
        timeout_seconds: float = REQUEST_TIMEOUT_SECONDS,
    ) -> HttpResponse: ...

    async def aclose(self) -> None: ...


class AiohttpTransport:
    """``HttpTransport`` over a lazily created ``aiohttp`` session."""

    def __init__(self) -> None:
        self._session: aiohttp.ClientSession | None = None

    async def request(
        self,
        method: str,
        url: str,
        *,
        params: Sequence[tuple[str, str]] | None = None,
        headers: Mapping[str, str] | None = None,
        form: Mapping[str, str] | None = None,
        timeout_seconds: float = REQUEST_TIMEOUT_SECONDS,
    ) -> HttpResponse:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        try:
            async with self._session.request(
                method,
                url,
                params=list(params) if params else None,
                headers=dict(headers) if headers else None,
                data=dict(form) if form else None,
                timeout=aiohttp.ClientTimeout(total=timeout_seconds),
            ) as response:
                body: object
                try:
                    body = await response.json(content_type=None)
                except (aiohttp.ContentTypeError, ValueError):
                    body = None
                return HttpResponse(status=response.status, body=body)
        except TimeoutError as exc:
            raise TransportError("timeout") from exc
        except aiohttp.ClientError as exc:
            # The exception text can embed the URL; only its class name is kept.
            raise TransportError(type(exc).__name__) from None

    async def aclose(self) -> None:
        if self._session is not None and not self._session.closed:
            await self._session.close()
        self._session = None


class _ProviderFailure(Exception):
    """Internal: a request could not produce a usable answer."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


class TwitchStreamStatusProvider:
    """Resolve channels and report live status through the Helix API.

    Uses an app access token (client-credentials grant): enough for public
    stream status and independent of any user login.
    """

    platform = PLATFORM

    def __init__(
        self,
        client_id: str,
        client_secret: str,
        transport: HttpTransport | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._client_id = client_id
        self._client_secret = client_secret
        self._transport: HttpTransport = transport or AiohttpTransport()
        self._clock = clock
        self._token: str | None = None
        self._token_expires_at = 0.0
        self._token_lock = asyncio.Lock()

    async def aclose(self) -> None:
        await self._transport.aclose()

    # -- contract ----------------------------------------------------------- #

    async def resolve_channel(self, raw: str) -> ChannelLookup:
        # ``raw`` is a bare login or the URL path (``ilra``, ``ilra/videos``): the
        # login is the first path segment.
        login = raw.strip().strip("/").split("/", 1)[0].lstrip("@")
        if not _LOGIN.match(login):
            return ChannelLookup.not_found()
        try:
            body = await self._get("/users", [("login", login.lower())])
        except _ProviderFailure as failure:
            logger.warning("[TWITCH] Channel lookup failed: %s", failure.reason)
            return ChannelLookup.unavailable()

        users = body.get("data") if is_json_object(body) else None
        if not is_json_array(users) or not users:
            return ChannelLookup.not_found()
        user = require_json_object(users[0])
        user_id, display_name = user.get("id"), user.get("display_name") or user.get("login")
        if not user_id or not display_name:
            return ChannelLookup.not_found()
        return ChannelLookup.found(ChannelRef(PLATFORM, str(user_id), str(display_name)))

    async def live_status(self, platform_channel_ids: Sequence[str]) -> StatusBatch:
        ids = list(dict.fromkeys(platform_channel_ids))
        if not ids:
            return StatusBatch.ok({})

        # Helix omits offline channels, so absence is made an explicit "offline"
        # here and nowhere else: a missing key must stay "unknown" to the caller.
        statuses: dict[str, LiveStream | None] = dict.fromkeys(ids)
        for start in range(0, len(ids), MAX_IDS_PER_REQUEST):
            chunk = ids[start : start + MAX_IDS_PER_REQUEST]
            params = [("user_id", user_id) for user_id in chunk]
            params.append(("first", str(MAX_IDS_PER_REQUEST)))
            try:
                body = await self._get("/streams", params)
            except _ProviderFailure as failure:
                return StatusBatch.failure(failure.reason)

            entries = body.get("data") if is_json_object(body) else None
            if not is_json_array(entries):
                return StatusBatch.failure("unexpected response")
            for entry in entries:
                stream = self._to_live_stream(entry)
                if stream is not None and stream.platform_channel_id in statuses:
                    statuses[stream.platform_channel_id] = stream
        return StatusBatch.ok(statuses)

    # -- HTTP --------------------------------------------------------------- #

    async def _get(self, path: str, params: list[tuple[str, str]]) -> object:
        """GET a Helix path; refresh the token and retry once on a 401."""
        for attempt in (1, 2):
            token = await self._access_token(force_refresh=attempt == 2)
            try:
                response = await self._transport.request(
                    "GET",
                    f"{HELIX_URL}{path}",
                    params=params,
                    headers={"Authorization": f"Bearer {token}", "Client-Id": self._client_id},
                )
            except TransportError as exc:
                raise _ProviderFailure(exc.reason) from None
            if response.status == 401:
                self._token = None
                continue
            if response.status != 200:
                raise _ProviderFailure(f"http {response.status}")
            return response.body
        raise _ProviderFailure("credentials rejected")

    async def _access_token(self, force_refresh: bool = False) -> str:
        async with self._token_lock:
            if not force_refresh and self._token and self._clock() < self._token_expires_at:
                return self._token
            self._token = None
            try:
                response = await self._transport.request(
                    "POST",
                    TOKEN_URL,
                    form={
                        "client_id": self._client_id,
                        "client_secret": self._client_secret,
                        "grant_type": "client_credentials",
                    },
                )
            except TransportError as exc:
                raise _ProviderFailure(exc.reason) from None
            if response.status in (400, 401, 403):
                raise _ProviderFailure("credentials rejected")
            if response.status != 200:
                raise _ProviderFailure(f"http {response.status}")

            body: dict[str, object] = response.body if is_json_object(response.body) else {}
            token = body.get("access_token")
            expires_in = body.get("expires_in")
            if not isinstance(token, str) or not token or not isinstance(expires_in, (int, float)):
                raise _ProviderFailure("unexpected token response")
            self._token = token
            self._token_expires_at = self._clock() + max(0.0, float(expires_in) - TOKEN_EXPIRY_SKEW_SECONDS)
            return token

    @staticmethod
    def _to_live_stream(entry: object) -> LiveStream | None:
        if not is_json_object(entry) or entry.get("type", "live") != "live":
            return None
        user_id, login = entry.get("user_id"), entry.get("user_login")
        if not user_id or not login:
            return None
        started_at: datetime | None = None
        raw_started = entry.get("started_at")
        if isinstance(raw_started, str):
            try:
                started_at = datetime.fromisoformat(raw_started.replace("Z", "+00:00"))
            except ValueError:
                started_at = None
        return LiveStream(
            platform=PLATFORM,
            platform_channel_id=str(user_id),
            display_name=str(entry.get("user_name") or login),
            title=str(entry.get("title") or ""),
            url=f"https://www.twitch.tv/{login}",
            category=str(entry["game_name"]) if entry.get("game_name") else None,
            started_at=started_at,
        )
