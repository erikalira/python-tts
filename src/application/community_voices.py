"""Application contract for discovering community-authored provider voices.

The curated ``TTSCatalog`` lists voices this application ships and can vouch
for. A community voice directory is different: it searches a remote,
user-authored library (today the Fish Audio public voice library) so that
presentation layers can *suggest* voices instead of asking users to paste a
32-character identifier they found elsewhere.

Suggestions grant nothing new. Any well-formed reference_id is already accepted
by the ``voice`` option; the directory only removes the trip to the provider's
website to find one.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class CommunityVoice:
    """One voice from a provider's public library.

    ``reference_id`` is the value the ``voice`` option accepts and the engine
    sends to the provider. The remaining fields are display-only metadata
    authored by third parties; render them as untrusted text.
    """

    reference_id: str
    title: str
    languages: tuple[str, ...] = ()
    use_count: int = 0
    author: str = ""


class CommunityVoiceDirectory(Protocol):
    """Port for searching and naming community voices.

    Implementations MUST NOT raise for provider failures: a directory backs
    autocomplete, where an exception would leave the user with an empty, broken
    suggestion list. They return an empty result instead and log the cause.
    """

    @property
    def is_available(self) -> bool:
        """Return whether the directory can be queried at all (e.g. a credential exists)."""
        ...

    async def search(self, query: str, *, language: str | None, limit: int) -> list[CommunityVoice]:
        """Return up to ``limit`` public voices matching ``query``.

        An empty ``query`` browses the most used voices, narrowed to
        ``language`` when one is given.
        """
        ...

    def cached_voice(self, reference_id: str) -> CommunityVoice | None:
        """Return a voice already seen by a recent search, without network I/O.

        Lets configuration replies name the voice a user just picked from the
        suggestions instead of showing only its identifier.
        """
        ...


class NoCommunityVoiceDirectory:
    """Directory used when no provider is configured: it never suggests anything."""

    @property
    def is_available(self) -> bool:
        return False

    async def search(self, query: str, *, language: str | None, limit: int) -> list[CommunityVoice]:
        return []

    def cached_voice(self, reference_id: str) -> CommunityVoice | None:
        return None
