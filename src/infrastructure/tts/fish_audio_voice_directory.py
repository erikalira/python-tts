"""Fish Audio public voice library adapter for voice suggestions.

Backs the ``voice`` option's autocomplete with ``GET https://api.fish.audio/model``,
the endpoint behind the "Discover" page on fish.audio. Query parameters follow
the official ``fish-audio-sdk`` (``voices.list``): ``title`` searches title,
description and tags; ``language`` narrows by voice language; ``sort_by`` is
``score`` for a title search and ``task_count`` (most used first) for browsing.

Discord gives an autocomplete callback three seconds to answer, so every request
here is bounded by a short timeout, answers are cached, and every failure is
swallowed into an empty list: a missing suggestion is a nuisance, a failed
autocomplete callback is a broken command option.
"""

from __future__ import annotations

import logging
import time
from collections import OrderedDict
from collections.abc import Callable

import aiohttp

from src.application.community_voices import CommunityVoice
from src.core.entities import normalize_fish_audio_reference_id
from src.infrastructure.tts.engines import FishAudioSettings

logger = logging.getLogger(__name__)

FISH_AUDIO_MODEL_LIST_URL = "https://api.fish.audio/model"
_DEFAULT_TIMEOUT_SECONDS = 2.0
_DEFAULT_CACHE_TTL_SECONDS = 600.0
_MAX_CACHED_QUERIES = 256
_MAX_KNOWN_VOICES = 2048
_MAX_PAGE_SIZE = 25

SessionFactory = Callable[..., aiohttp.ClientSession]


class FishAudioVoiceDirectory:
    """``CommunityVoiceDirectory`` backed by the Fish Audio public voice library."""

    def __init__(
        self,
        settings: FishAudioSettings,
        *,
        timeout_seconds: float = _DEFAULT_TIMEOUT_SECONDS,
        cache_ttl_seconds: float = _DEFAULT_CACHE_TTL_SECONDS,
        session_factory: SessionFactory | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._settings = settings
        self._timeout_seconds = timeout_seconds
        self._cache_ttl_seconds = cache_ttl_seconds
        self._session_factory = session_factory or aiohttp.ClientSession
        self._clock = clock
        self._results: OrderedDict[tuple[str, str, int], tuple[float, list[CommunityVoice]]] = OrderedDict()
        self._known_voices: OrderedDict[str, CommunityVoice] = OrderedDict()

    @property
    def is_available(self) -> bool:
        return self._settings.is_configured

    async def search(self, query: str, *, language: str | None, limit: int) -> list[CommunityVoice]:
        if not self.is_available or limit <= 0:
            return []

        normalized_query = " ".join(query.split())
        normalized_language = (language or "").strip().lower()
        page_size = min(limit, _MAX_PAGE_SIZE)
        cache_key = (normalized_query.lower(), normalized_language, page_size)

        cached = self._results.get(cache_key)
        if cached is not None and self._clock() - cached[0] < self._cache_ttl_seconds:
            self._results.move_to_end(cache_key)
            return list(cached[1])

        voices = await self._fetch(normalized_query, normalized_language, page_size)
        if voices is None:
            # Failures are not cached, so the next keystroke retries.
            return []

        self._results[cache_key] = (self._clock(), voices)
        self._results.move_to_end(cache_key)
        while len(self._results) > _MAX_CACHED_QUERIES:
            self._results.popitem(last=False)
        self._remember(voices)
        return list(voices)

    def cached_voice(self, reference_id: str) -> CommunityVoice | None:
        return self._known_voices.get(reference_id.strip().lower())

    async def _fetch(self, query: str, language: str, page_size: int) -> list[CommunityVoice] | None:
        params: dict[str, str] = {
            "page_size": str(page_size),
            "page_number": "1",
            "sort_by": "score" if query else "task_count",
        }
        if query:
            params["title"] = query
        if language:
            params["language"] = language
        headers = {"Authorization": f"Bearer {self._settings.api_key}"}

        try:
            timeout = aiohttp.ClientTimeout(total=self._timeout_seconds)
            async with (
                self._session_factory(timeout=timeout) as session,
                session.get(
                    FISH_AUDIO_MODEL_LIST_URL, params=params, headers=headers, allow_redirects=False
                ) as response,
            ):
                if response.status != 200:
                    # The body is not relayed: it is remote text, and a status is
                    # all an operator needs to tell a bad key from an outage.
                    logger.warning("Fish Audio voice search failed with status %s", response.status)
                    return None
                payload = await response.json(content_type=None)
        except TimeoutError:
            logger.warning("Fish Audio voice search timed out after %.1fs", self._timeout_seconds)
            return None
        except (aiohttp.ClientError, ValueError) as exc:
            # Type name only: a ClientResponseError's text can carry request
            # details, and this credential must never reach a log line.
            logger.warning("Fish Audio voice search failed: %s", type(exc).__name__)
            return None

        return self._parse_voices(payload)

    @staticmethod
    def _parse_voices(payload: object) -> list[CommunityVoice] | None:
        """Parse one page; None for a payload that is not a page at all (not cached)."""
        items = payload.get("items") if isinstance(payload, dict) else None
        if not isinstance(items, list):
            logger.warning("Fish Audio voice search returned an unexpected payload")
            return None

        voices: list[CommunityVoice] = []
        for item in items:
            voice = FishAudioVoiceDirectory._parse_voice(item)
            if voice is not None:
                voices.append(voice)
        return voices

    @staticmethod
    def _parse_voice(item: object) -> CommunityVoice | None:
        if not isinstance(item, dict):
            return None
        # Only text-to-speech models can be used as a reference_id; "svc" models
        # are singing voice conversion and would fail at synthesis time.
        if item.get("type", "tts") != "tts":
            return None
        if item.get("state", "trained") != "trained":
            return None
        reference_id = normalize_fish_audio_reference_id(str(item.get("_id", "")))
        if reference_id is None:
            return None

        title = item.get("title")
        languages = item.get("languages")
        task_count = item.get("task_count")
        author = item.get("author")
        nickname = author.get("nickname") if isinstance(author, dict) else None
        return CommunityVoice(
            reference_id=reference_id.lower(),
            title=" ".join(title.split()) if isinstance(title, str) and title.strip() else reference_id,
            languages=tuple(lang for lang in languages if isinstance(lang, str)) if isinstance(languages, list) else (),
            use_count=task_count if isinstance(task_count, int) and task_count > 0 else 0,
            author=" ".join(nickname.split()) if isinstance(nickname, str) else "",
        )

    def _remember(self, voices: list[CommunityVoice]) -> None:
        for voice in voices:
            self._known_voices[voice.reference_id] = voice
            self._known_voices.move_to_end(voice.reference_id)
        while len(self._known_voices) > _MAX_KNOWN_VOICES:
            self._known_voices.popitem(last=False)
