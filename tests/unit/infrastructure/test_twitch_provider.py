"""Tests for the Twitch Helix provider. No test touches the real Twitch API."""

from __future__ import annotations

import logging
from unittest.mock import Mock

import pytest
from aiohttp import ClientConnectorError, web
from aiohttp.client_reqrep import ConnectionKey
from aiohttp.test_utils import TestServer

from src.application.stream_notifications import LookupStatus
from src.infrastructure.twitch.helix import (
    HELIX_URL,
    TOKEN_URL,
    AiohttpTransport,
    HttpResponse,
    TransportError,
    TwitchStreamStatusProvider,
)

CLIENT_ID = "client-id-123"
CLIENT_SECRET = "super-secret-value-XYZ"
ACCESS_TOKEN = "access-token-ABC"
SECRETS = (CLIENT_SECRET, ACCESS_TOKEN)


class FakeTransport:
    """Scripted transport: ``routes`` maps (method, url) to a list of responses or errors."""

    def __init__(self) -> None:
        self.routes: dict[tuple[str, str], list[object]] = {}
        self.calls: list[dict] = []
        self.closed = False

    def script(self, method: str, url: str, *responses: object) -> None:
        self.routes[(method, url)] = list(responses)

    async def request(self, method, url, *, params=None, headers=None, form=None, timeout_seconds=10.0):
        self.calls.append({"method": method, "url": url, "params": params, "headers": headers, "form": form})
        queue = self.routes[(method, url)]
        item = queue.pop(0) if len(queue) > 1 else queue[0]
        if isinstance(item, Exception):
            raise item
        return item

    async def aclose(self):
        self.closed = True


def token_response(token=ACCESS_TOKEN, expires_in=3600):
    return HttpResponse(200, {"access_token": token, "expires_in": expires_in, "token_type": "bearer"})


def stream_entry(user_id="111", login="ilra", name="Ilra", game="Chess", title="Hello"):
    return {
        "user_id": user_id,
        "user_login": login,
        "user_name": name,
        "game_name": game,
        "title": title,
        "type": "live",
        "started_at": "2026-11-28T12:00:00Z",
    }


class Clock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def transport():
    fake = FakeTransport()
    fake.script("POST", TOKEN_URL, token_response())
    return fake


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def provider(transport, clock):
    return TwitchStreamStatusProvider(CLIENT_ID, CLIENT_SECRET, transport=transport, clock=clock)


def calls_to(transport, suffix):
    return [c for c in transport.calls if c["url"].endswith(suffix)]


def assert_no_secret(*texts: str) -> None:
    for text in texts:
        for secret in SECRETS:
            assert secret not in text


# --------------------------------------------------------------------------- #
# live_status
# --------------------------------------------------------------------------- #


async def test_live_status_maps_live_and_offline_explicitly(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": [stream_entry()]}))

    batch = await provider.live_status(["111", "222"])

    assert not batch.failed
    assert set(batch.statuses) == {"111", "222"}  # an entry per requested channel
    assert batch.statuses["222"] is None
    live = batch.statuses["111"]
    assert (live.display_name, live.title, live.category) == ("Ilra", "Hello", "Chess")
    assert live.url == "https://www.twitch.tv/ilra"
    assert live.started_at is not None and live.started_at.tzinfo is not None


async def test_live_status_sends_app_token_headers_and_ids(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": []}))

    await provider.live_status(["111", "222", "111"])

    (call,) = calls_to(transport, "/streams")
    assert call["headers"] == {"Authorization": f"Bearer {ACCESS_TOKEN}", "Client-Id": CLIENT_ID}
    assert [v for k, v in call["params"] if k == "user_id"] == ["111", "222"]


async def test_live_status_batches_by_one_hundred(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": []}))
    ids = [str(i) for i in range(250)]

    batch = await provider.live_status(ids)

    sizes = [len([1 for k, _ in c["params"] if k == "user_id"]) for c in calls_to(transport, "/streams")]
    assert sizes == [100, 100, 50]
    assert len(batch.statuses) == 250


async def test_live_status_with_no_ids_makes_no_calls(provider, transport):
    batch = await provider.live_status([])

    assert batch.statuses == {} and not batch.failed
    assert transport.calls == []


async def test_non_live_entry_is_offline(provider, transport):
    entry = stream_entry()
    entry["type"] = ""
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": [entry]}))

    batch = await provider.live_status(["111"])

    assert batch.statuses == {"111": None}


async def test_token_is_cached_across_calls(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": []}))

    await provider.live_status(["1"])
    await provider.live_status(["1"])

    assert len(calls_to(transport, "/token")) == 1


async def test_token_is_refetched_after_expiry(provider, transport, clock):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": []}))

    await provider.live_status(["1"])
    clock.now += 3600  # past expires_in minus the skew
    await provider.live_status(["1"])

    assert len(calls_to(transport, "/token")) == 2


async def test_401_refreshes_the_token_once_and_succeeds(provider, transport):
    transport.script("POST", TOKEN_URL, token_response("old-token"), token_response(ACCESS_TOKEN))
    transport.script(
        "GET",
        f"{HELIX_URL}/streams",
        HttpResponse(401, {"message": "Invalid OAuth token"}),
        HttpResponse(200, {"data": [stream_entry()]}),
    )

    batch = await provider.live_status(["111"])

    assert not batch.failed and batch.statuses["111"] is not None
    assert len(calls_to(transport, "/token")) == 2
    assert len(calls_to(transport, "/streams")) == 2
    assert calls_to(transport, "/streams")[1]["headers"]["Authorization"] == f"Bearer {ACCESS_TOKEN}"


async def test_401_twice_is_a_failed_batch(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(401, {}))

    batch = await provider.live_status(["111"])

    assert batch.failed
    assert batch.statuses == {}
    assert len(calls_to(transport, "/streams")) == 2


@pytest.mark.parametrize("response", [HttpResponse(500, None), HttpResponse(503, {}), HttpResponse(429, {})])
async def test_server_errors_are_a_failed_batch(provider, transport, response):
    transport.script("GET", f"{HELIX_URL}/streams", response)

    batch = await provider.live_status(["111"])

    assert batch.failed
    assert batch.failure_reason == f"http {response.status}"


async def test_timeout_is_a_failed_batch(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", TransportError("timeout"))

    batch = await provider.live_status(["111"])

    assert batch.failed and batch.failure_reason == "timeout"


async def test_malformed_body_is_a_failed_batch(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, "<html>"))

    assert (await provider.live_status(["111"])).failed


async def test_a_failing_chunk_fails_the_whole_batch(provider, transport):
    transport.script("GET", f"{HELIX_URL}/streams", HttpResponse(200, {"data": []}), HttpResponse(502, None))

    batch = await provider.live_status([str(i) for i in range(150)])

    assert batch.failed and batch.statuses == {}


async def test_token_endpoint_rejection_is_a_failed_batch(provider, transport):
    transport.script("POST", TOKEN_URL, HttpResponse(400, {"message": "invalid client secret"}))

    batch = await provider.live_status(["111"])

    assert batch.failed and batch.failure_reason == "credentials rejected"
    assert calls_to(transport, "/streams") == []


@pytest.mark.parametrize(
    "response",
    [HttpResponse(500, None), HttpResponse(200, {"nope": 1}), HttpResponse(200, {"access_token": "t"})],
)
async def test_bad_token_responses_are_failed_batches(provider, transport, response):
    transport.script("POST", TOKEN_URL, response)

    assert (await provider.live_status(["111"])).failed


async def test_token_transport_error_is_a_failed_batch(provider, transport):
    transport.script("POST", TOKEN_URL, TransportError("ClientConnectorError"))

    batch = await provider.live_status(["111"])

    assert batch.failed and batch.failure_reason == "ClientConnectorError"


# --------------------------------------------------------------------------- #
# resolve_channel
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("raw", ["ilra", "ilra/videos", "/ilra/", "@ilra"])
async def test_resolve_takes_the_login_from_the_first_path_segment(provider, transport, raw):
    transport.script("GET", f"{HELIX_URL}/users", HttpResponse(200, {"data": []}))

    await provider.resolve_channel(raw)

    assert calls_to(transport, "/users")[0]["params"] == [("login", "ilra")]


async def test_resolve_found(provider, transport):
    transport.script(
        "GET",
        f"{HELIX_URL}/users",
        HttpResponse(200, {"data": [{"id": "111", "login": "ilra", "display_name": "Ilra"}]}),
    )

    lookup = await provider.resolve_channel("ILRA")

    assert lookup.status is LookupStatus.FOUND
    assert (lookup.ref.platform, lookup.ref.platform_channel_id, lookup.ref.display_name) == ("twitch", "111", "Ilra")
    assert calls_to(transport, "/users")[0]["params"] == [("login", "ilra")]


async def test_resolve_not_found_when_twitch_returns_nothing(provider, transport):
    transport.script("GET", f"{HELIX_URL}/users", HttpResponse(200, {"data": []}))

    assert (await provider.resolve_channel("nobody1")).status is LookupStatus.NOT_FOUND


@pytest.mark.parametrize("raw", ["a", "has space", "way_too_long_for_a_twitch_login_name", "bad!chars"])
async def test_resolve_rejects_invalid_logins_without_calling_twitch(provider, transport, raw):
    lookup = await provider.resolve_channel(raw)

    assert lookup.status is LookupStatus.NOT_FOUND
    assert transport.calls == []


async def test_resolve_is_unavailable_on_provider_failure(provider, transport):
    transport.script("GET", f"{HELIX_URL}/users", HttpResponse(500, None))

    assert (await provider.resolve_channel("ilra")).status is LookupStatus.UNAVAILABLE


async def test_resolve_with_malformed_user_is_not_found(provider, transport):
    transport.script("GET", f"{HELIX_URL}/users", HttpResponse(200, {"data": [{"login": "ilra"}]}))

    assert (await provider.resolve_channel("ilra")).status is LookupStatus.NOT_FOUND


async def test_aclose_closes_the_transport(provider, transport):
    await provider.aclose()

    assert transport.closed


# --------------------------------------------------------------------------- #
# 3.2 Secrecy across every failure path
# --------------------------------------------------------------------------- #


async def test_secrets_never_reach_logs_exceptions_or_results(transport, clock, caplog):
    transport.script("POST", TOKEN_URL, token_response())
    scenarios = [
        HttpResponse(401, {"message": f"bad token {ACCESS_TOKEN}"}),
        HttpResponse(500, {"error": f"{CLIENT_SECRET} leaked by server"}),
        HttpResponse(200, "garbage"),
        TransportError("timeout"),
    ]
    caplog.set_level(logging.DEBUG)
    exposed: list[str] = []

    for scenario in scenarios:
        provider = TwitchStreamStatusProvider(CLIENT_ID, CLIENT_SECRET, transport=transport, clock=clock)
        transport.script("GET", f"{HELIX_URL}/streams", scenario)
        transport.script("GET", f"{HELIX_URL}/users", scenario)
        batch = await provider.live_status(["111"])
        lookup = await provider.resolve_channel("ilra")
        exposed += [repr(batch), repr(lookup)]

    transport.script("POST", TOKEN_URL, HttpResponse(401, {"message": f"{CLIENT_SECRET}"}))
    provider = TwitchStreamStatusProvider(CLIENT_ID, CLIENT_SECRET, transport=transport, clock=clock)
    exposed += [repr(await provider.live_status(["111"])), repr(await provider.resolve_channel("ilra"))]

    assert_no_secret(caplog.text, *exposed, *(r.getMessage() for r in caplog.records))


def test_transport_error_message_is_only_the_reason():
    error = TransportError("timeout")

    assert str(error) == "timeout"
    assert_no_secret(str(error), repr(error))


# --------------------------------------------------------------------------- #
# AiohttpTransport against a local server (no external network)
# --------------------------------------------------------------------------- #


@pytest.fixture
async def local_server():
    seen: dict = {}

    async def echo(request: web.Request) -> web.Response:
        seen["query"] = request.rel_url.query.getall("user_id", [])
        seen["auth"] = request.headers.get("Authorization")
        return web.json_response({"ok": True})

    async def form(request: web.Request) -> web.Response:
        seen["form"] = dict(await request.post())
        return web.json_response({"posted": True})

    async def html(request: web.Request) -> web.Response:
        return web.Response(text="<html>not json</html>", content_type="text/html")

    async def slow(request: web.Request) -> web.Response:
        import asyncio

        await asyncio.sleep(2)
        return web.json_response({})

    app = web.Application()
    app.add_routes([web.get("/echo", echo), web.post("/form", form), web.get("/html", html), web.get("/slow", slow)])
    server = TestServer(app)
    await server.start_server()
    yield server, seen
    await server.close()


async def test_aiohttp_transport_get_sends_params_and_headers(local_server):
    server, seen = local_server
    transport = AiohttpTransport()

    response = await transport.request(
        "GET",
        str(server.make_url("/echo")),
        params=[("user_id", "1"), ("user_id", "2")],
        headers={"Authorization": "Bearer t"},
    )
    await transport.aclose()

    assert (response.status, response.body) == (200, {"ok": True})
    assert seen["query"] == ["1", "2"] and seen["auth"] == "Bearer t"


async def test_aiohttp_transport_post_form_and_non_json_body(local_server):
    server, seen = local_server
    transport = AiohttpTransport()

    posted = await transport.request("POST", str(server.make_url("/form")), form={"a": "b"})
    html = await transport.request("GET", str(server.make_url("/html")))
    await transport.aclose()

    assert posted.body == {"posted": True} and seen["form"] == {"a": "b"}
    assert html.status == 200 and html.body is None


async def test_aiohttp_transport_maps_timeout_and_connection_errors(local_server, monkeypatch):
    server, _ = local_server
    transport = AiohttpTransport()

    with pytest.raises(TransportError) as timeout:
        await transport.request("GET", str(server.make_url("/slow")), timeout_seconds=0.05)
    session = transport._session
    assert session is not None
    connection_key = ConnectionKey("127.0.0.1", 1, False, False, None, None, None)
    connector_error = ClientConnectorError(connection_key, OSError("connection refused"))
    monkeypatch.setattr(session, "request", Mock(side_effect=connector_error))
    with pytest.raises(TransportError) as refused:
        await transport.request("GET", str(server.make_url("/never")), timeout_seconds=1)
    await transport.aclose()

    assert timeout.value.reason == "timeout"
    assert refused.value.reason == "ClientConnectorError"
    assert "127.0.0.1" not in str(refused.value)
