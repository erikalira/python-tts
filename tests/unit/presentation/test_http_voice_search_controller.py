"""Tests for the GET /voices controller."""

import json
from unittest.mock import AsyncMock, Mock

import pytest
from aiohttp.test_utils import make_mocked_request

from src.application.community_voices import CommunityVoice
from src.infrastructure.rate_limiting import InMemoryRateLimiter
from src.presentation.http_controllers import VoiceSearchController

VOICE = CommunityVoice(
    reference_id="0123456789abcdef0123456789abcdef",
    title="Narrator",
    languages=("en",),
    use_count=7,
    author="someone",
)


def _directory(voices=(VOICE,), *, available=True) -> Mock:
    directory = Mock()
    directory.is_available = available
    directory.search = AsyncMock(return_value=list(voices))
    return directory


def _request(path="/voices", token=None):
    return make_mocked_request("GET", path, headers={"X-Bot-Token": token} if token else {})


@pytest.mark.asyncio
async def test_search_returns_voices_with_exactly_the_wire_fields():
    directory = _directory()

    response = await VoiceSearchController(directory).handle(_request("/voices?query=narrator&language=pt-BR"))

    assert response.status == 200
    assert json.loads(response.text) == {
        "success": True,
        "code": "ok",
        "voices": [
            {
                "reference_id": VOICE.reference_id,
                "title": "Narrator",
                "languages": ["en"],
                "use_count": 7,
                "author": "someone",
            }
        ],
    }
    directory.search.assert_awaited_once_with("narrator", language="pt-BR", limit=25)


@pytest.mark.asyncio
async def test_no_query_browses_and_keeps_provider_order_capped_at_25():
    voices = [CommunityVoice(reference_id=f"{index:032x}", title=str(index)) for index in range(30)]
    directory = _directory(voices)

    response = await VoiceSearchController(directory).handle(_request())

    payload = json.loads(response.text)
    assert [voice["title"] for voice in payload["voices"]] == [str(index) for index in range(25)]
    directory.search.assert_awaited_once_with("", language=None, limit=25)


@pytest.mark.asyncio
async def test_provider_failure_is_an_empty_list():
    response = await VoiceSearchController(_directory(())).handle(_request("/voices?query=x"))

    assert response.status == 200
    assert json.loads(response.text) == {"success": True, "code": "ok", "voices": []}


@pytest.mark.asyncio
@pytest.mark.parametrize("token", [None, "wrong"])
async def test_missing_or_wrong_token_is_401_without_contacting_the_provider(token):
    directory = _directory()

    response = await VoiceSearchController(directory, auth_token="secret").handle(_request(token=token))

    assert response.status == 401
    assert json.loads(response.text)["code"] == "unauthorized"
    directory.search.assert_not_awaited()


@pytest.mark.asyncio
async def test_over_the_limit_is_429_in_an_allowance_of_its_own():
    limiter = InMemoryRateLimiter(clock=lambda: 100.0)
    controller = VoiceSearchController(
        _directory(),
        rate_limiter=limiter,
        rate_limit_max_requests=1,
        rate_limit_window_seconds=10,
        auth_token="secret",
    )

    first = await controller.handle(_request(token="secret"))
    second = await controller.handle(_request(token="secret"))

    assert first.status == 200
    assert second.status == 429
    assert json.loads(second.text)["code"] == "rate_limited"
    scope = controller._rate_limit_scope("secret")
    assert scope.startswith("http:voices:token:")
    assert "secret" not in scope


@pytest.mark.asyncio
async def test_missing_provider_credential_is_503():
    directory = _directory(available=False)

    response = await VoiceSearchController(directory).handle(_request())

    assert response.status == 503
    assert json.loads(response.text)["code"] == "voice_search_unavailable"
    directory.search.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path",
    [
        "/voices?query=" + "a" * 101,
        "/voices?language=portuguese",
        "/voices?language=pt_BR",
        "/voices?language=",
        "/voices?language=pt%0A",
    ],
)
async def test_oversized_or_malformed_input_is_400(path):
    directory = _directory()

    response = await VoiceSearchController(directory).handle(_request(path))

    assert response.status == 400
    assert json.loads(response.text)["code"] == "invalid_query"
    directory.search.assert_not_awaited()


@pytest.mark.asyncio
async def test_a_query_of_exactly_100_characters_is_accepted():
    response = await VoiceSearchController(_directory()).handle(_request("/voices?query=" + "a" * 100))

    assert response.status == 200


@pytest.mark.asyncio
async def test_checks_run_in_order_token_limit_credential_input():
    """Each step is reached only when the ones before it pass."""
    bad_input = "/voices?language=nope-nope"
    controller = VoiceSearchController(
        _directory(available=False),
        rate_limiter=InMemoryRateLimiter(clock=lambda: 100.0),
        rate_limit_max_requests=1,
        rate_limit_window_seconds=10,
        auth_token="secret",
    )

    statuses = [
        (await controller.handle(_request(bad_input))).status,
        (await controller.handle(_request(bad_input, token="secret"))).status,
        (await controller.handle(_request(bad_input, token="secret"))).status,
    ]

    # The unauthorized call did not consume the allowance.
    assert statuses == [401, 503, 429]


# aiohttp types Response.text as optional; json_response always sets it.
# pyright: reportArgumentType=false
