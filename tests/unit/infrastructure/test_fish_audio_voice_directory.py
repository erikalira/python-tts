"""Tests for the Fish Audio public voice library adapter."""

import logging
from typing import cast

import aiohttp
import pytest

from src.application.community_voices import CommunityVoice
from src.infrastructure.tts.engines import FishAudioSettings
from src.infrastructure.tts.fish_audio_voice_directory import (
    FISH_AUDIO_MODEL_LIST_URL,
    FishAudioVoiceDirectory,
)

API_KEY = "secret-key-value"
VOICE_A = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
VOICE_B = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"


def _item(voice_id: str, title: str = "Narrador", **overrides) -> dict:
    item = {
        "_id": voice_id,
        "type": "tts",
        "state": "trained",
        "title": title,
        "languages": ["pt"],
        "task_count": 1234,
        "author": {"_id": "author", "nickname": "Autora", "avatar": ""},
    }
    item.update(overrides)
    return item


class _FakeResponse:
    def __init__(self, status: int, payload: object):
        self.status = status
        self._payload = payload

    async def json(self, content_type=None):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_exc):
        return False


class _FakeSession:
    def __init__(self, responses: list, calls: list):
        self._responses = responses
        self._calls = calls

    def get(self, url, params=None, headers=None, allow_redirects=True):
        self._calls.append({"url": url, "params": params, "headers": headers, "allow_redirects": allow_redirects})
        response = self._responses.pop(0)
        if isinstance(response, BaseException):
            raise response
        return response

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_exc):
        return False


class _Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def _directory(responses: list, *, api_key: str = API_KEY, clock: _Clock | None = None):
    calls: list = []
    directory = FishAudioVoiceDirectory(
        FishAudioSettings(api_key=api_key),
        session_factory=lambda **_kw: cast(aiohttp.ClientSession, _FakeSession(responses, calls)),
        clock=clock or _Clock(),
    )
    return directory, calls


@pytest.mark.asyncio
async def test_search_queries_the_public_library_by_title_with_score_sort():
    directory, calls = _directory([_FakeResponse(200, {"items": [_item(VOICE_A)]})])

    voices = await directory.search("  narrador   épico ", language=None, limit=15)

    assert voices == [
        CommunityVoice(reference_id=VOICE_A, title="Narrador", languages=("pt",), use_count=1234, author="Autora")
    ]
    assert calls[0]["url"] == FISH_AUDIO_MODEL_LIST_URL
    assert calls[0]["params"] == {
        "page_size": "15",
        "page_number": "1",
        "sort_by": "score",
        "title": "narrador épico",
    }
    assert calls[0]["headers"] == {"Authorization": f"Bearer {API_KEY}"}
    assert calls[0]["allow_redirects"] is False


@pytest.mark.asyncio
async def test_browse_sorts_by_use_and_filters_language():
    directory, calls = _directory([_FakeResponse(200, {"items": []})])

    await directory.search("", language="PT", limit=50)

    assert calls[0]["params"] == {
        "page_size": "25",
        "page_number": "1",
        "sort_by": "task_count",
        "language": "pt",
    }


@pytest.mark.asyncio
async def test_unusable_items_are_skipped():
    items = [
        _item(VOICE_A, type="svc"),
        _item(VOICE_A, state="training"),
        _item("not-a-reference-id"),
        "garbage",
        _item(VOICE_B.upper(), title="  Voz\n  B ", languages=None, task_count=-1, author=None),
    ]
    directory, _ = _directory([_FakeResponse(200, {"items": items})])

    voices = await directory.search("voz", language=None, limit=10)

    assert voices == [CommunityVoice(reference_id=VOICE_B, title="Voz B")]


@pytest.mark.asyncio
async def test_results_are_cached_until_the_ttl_expires():
    clock = _Clock()
    directory, calls = _directory(
        [_FakeResponse(200, {"items": [_item(VOICE_A)]}), _FakeResponse(200, {"items": [_item(VOICE_B)]})],
        clock=clock,
    )

    first = await directory.search("Narrador", language=None, limit=10)
    again = await directory.search("narrador", language=None, limit=10)
    clock.now = 601
    refreshed = await directory.search("narrador", language=None, limit=10)

    assert first == again
    assert len(calls) == 2
    assert refreshed[0].reference_id == VOICE_B


@pytest.mark.asyncio
async def test_cached_voice_remembers_search_results_without_io():
    directory, calls = _directory([_FakeResponse(200, {"items": [_item(VOICE_A)]})])

    assert directory.cached_voice(VOICE_A) is None
    await directory.search("narrador", language=None, limit=10)

    cached = directory.cached_voice(f" {VOICE_A.upper()}\n")
    assert cached is not None
    assert cached.title == "Narrador"
    assert len(calls) == 1


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "response",
    [
        _FakeResponse(401, {"message": f"bad key {API_KEY}"}),
        _FakeResponse(200, ValueError("not json")),
        _FakeResponse(200, {"items": "nope"}),
        aiohttp.ClientConnectionError(f"boom {API_KEY}"),
        TimeoutError(),
    ],
)
async def test_failures_return_empty_without_leaking_the_key(response, caplog):
    directory, calls = _directory([response, _FakeResponse(200, {"items": [_item(VOICE_A)]})])

    with caplog.at_level(logging.WARNING):
        assert await directory.search("x", language=None, limit=5) == []

    assert API_KEY not in caplog.text
    # Failures are not cached: the next keystroke tries again.
    assert len(await directory.search("x", language=None, limit=5)) == 1
    assert len(calls) == 2


@pytest.mark.asyncio
async def test_unconfigured_directory_never_calls_the_api():
    directory, calls = _directory([], api_key="  ")

    assert directory.is_available is False
    assert await directory.search("x", language=None, limit=5) == []
    assert calls == []


@pytest.mark.asyncio
async def test_non_positive_limit_returns_empty():
    directory, calls = _directory([])

    assert await directory.search("x", language=None, limit=0) == []
    assert calls == []
