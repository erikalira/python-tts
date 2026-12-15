"""Tests for Fish Audio community voice suggestions in Discord commands."""

from unittest.mock import Mock

import discord
import pytest
from discord import app_commands

from src.application.community_voices import CommunityVoice
from src.application.dto import ConfigureTTSResult, TTSConfigurationData
from src.application.tts_voice_catalog import TTSVoiceOption
from src.presentation.discord_command_handlers import DiscordConfigCommandHandler
from src.presentation.discord_commands import DiscordCommands, _compact_count

FISH_ID = "0123456789abcdef0123456789abcdef"


class _Catalog:
    def __init__(self, count: int = 3):
        self._options = [
            TTSVoiceOption(key=f"edge-{i}", engine="edge-tts", label=f"Edge Voz {i}", language="pt", voice_id=f"v{i}")
            for i in range(count)
        ]

    def list_voice_options(self):
        return list(self._options)

    def get_voice_option(self, key):
        return next((option for option in self._options if option.key == key), None)

    def find_voice_option(self, *, engine, language, voice_id):
        return None

    def is_voice_available(self, *, engine, voice_id):
        return True


class _Directory:
    def __init__(self, voices=None, *, available=True, error: Exception | None = None):
        self.voices = voices or []
        self.available = available
        self.error = error
        self.calls = []

    @property
    def is_available(self):
        return self.available

    async def search(self, query, *, language, limit):
        self.calls.append({"query": query, "language": language, "limit": limit})
        if self.error:
            raise self.error
        return self.voices[:limit]

    def cached_voice(self, reference_id):
        return next((voice for voice in self.voices if voice.reference_id == reference_id.lower()), None)


def _voice(index: int, **overrides) -> CommunityVoice:
    values = {
        "reference_id": f"{index:032x}",
        "title": f"Narrador {index}",
        "languages": ("pt",),
        "use_count": 12_345,
        "author": "Autora",
    }
    values.update(overrides)
    return CommunityVoice(**values)


def _commands(catalog=None, directory=None) -> DiscordCommands:
    tree = Mock(spec=app_commands.CommandTree)
    tree.command = Mock(return_value=lambda func: func)
    return DiscordCommands(
        tree,
        Mock(),
        Mock(),
        Mock(),
        Mock(),
        Mock(),
        catalog or _Catalog(),
        community_voices=directory,
    )


def _interaction(locale: discord.Locale | None = discord.Locale.brazil_portuguese):
    interaction = Mock()
    interaction.locale = locale
    return interaction


@pytest.mark.asyncio
async def test_autocomplete_appends_community_voices_after_catalog():
    directory = _Directory([_voice(1)])
    commands = _commands(directory=directory)

    choices = await commands._autocomplete_voice(_interaction(), "")

    assert [choice.value for choice in choices] == ["edge-0", "edge-1", "edge-2", _voice(1).reference_id]
    assert choices[-1].name == "🐟 Fish Audio · Narrador 1 (pt · ▶ 12.3k)"
    # Browsing is narrowed to the user's language.
    assert directory.calls == [{"query": "", "language": "pt", "limit": 15}]


@pytest.mark.asyncio
async def test_typed_search_is_not_language_filtered_and_filters_catalog():
    directory = _Directory([_voice(1)])
    commands = _commands(directory=directory)

    choices = await commands._autocomplete_voice(_interaction(), "voz 1")

    assert [choice.value for choice in choices] == ["edge-1", _voice(1).reference_id]
    assert directory.calls == [{"query": "voz 1", "language": None, "limit": 15}]


@pytest.mark.asyncio
async def test_community_voices_keep_at_least_ten_slots_and_total_is_capped():
    directory = _Directory([_voice(i) for i in range(1, 16)])
    commands = _commands(catalog=_Catalog(count=30), directory=directory)

    choices = await commands._autocomplete_voice(_interaction(), "")

    assert len(choices) == 25
    assert sum(choice.name.startswith("🐟") for choice in choices) == 10
    assert sum(choice.value.startswith("edge-") for choice in choices) == 15


@pytest.mark.asyncio
async def test_pasted_reference_id_does_not_trigger_a_search():
    directory = _Directory([_voice(1)])
    commands = _commands(directory=directory)

    await commands._autocomplete_voice(_interaction(), f" {FISH_ID} ")

    assert directory.calls == []


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "directory", [None, _Directory([_voice(1)], available=False), _Directory(error=RuntimeError())]
)
async def test_autocomplete_falls_back_to_catalog_only(directory):
    commands = _commands(directory=directory)

    choices = await commands._autocomplete_voice(_interaction(), "")

    assert [choice.value for choice in choices] == ["edge-0", "edge-1", "edge-2"]


def test_choice_name_is_bounded_and_collapses_whitespace():
    voice = _voice(1, title="Muito   longo\n" + "x" * 200, languages=("pt", "en", "ja", "zh"))

    name = DiscordCommands._community_voice_choice_name(voice)

    assert len(name) <= 100
    assert name.startswith("🐟 Fish Audio · Muito longo x")
    assert "…" in name
    assert name.endswith("(pt/en/ja · ▶ 12.3k)")


def test_choice_name_without_metadata():
    voice = _voice(1, languages=(), use_count=0)

    assert DiscordCommands._community_voice_choice_name(voice) == "🐟 Fish Audio · Narrador 1"


@pytest.mark.parametrize(("value", "expected"), [(999, "999"), (1_000, "1k"), (12_345, "12.3k"), (2_500_000, "2.5M")])
def test_compact_count(value, expected):
    assert _compact_count(value) == expected


def test_language_is_derived_from_the_interaction_locale():
    assert DiscordCommands._community_voice_language(_interaction(discord.Locale.american_english)) == "en"
    assert DiscordCommands._community_voice_language(_interaction(None)) is None


def _result(engine: str, voice_id: str) -> ConfigureTTSResult:
    return ConfigureTTSResult(
        success=True,
        guild_id=1,
        config=TTSConfigurationData(engine=engine, language="pt", voice_id=voice_id, rate=180),
        scope="user",
    )


def _field(embed: discord.Embed, name: str) -> str:
    return next(field.value or "" for field in embed.fields if field.name == name)


def test_config_embed_names_a_known_community_voice_and_escapes_it():
    voice = _voice(1, title="*Narrador*", author="[link](https://x)")
    handler = DiscordConfigCommandHandler(Mock(), _Catalog(), _Directory([voice]))

    embed = handler._build_current_config_embed("Guild", 1, _result("fish-audio", voice.reference_id), "pt-BR")

    assert _field(embed, "Voz") == "Fish Audio - \\*Narrador\\*"
    resolution = _field(embed, "Resolução da Voz")
    assert "Voz da comunidade **\\*Narrador\\***, criada por \\[link](https://x)" in resolution
    assert "`/config voice:`" in resolution
    assert len(resolution) <= 1024


def test_config_embed_shows_discovery_hint_for_curated_engines_too():
    handler = DiscordConfigCommandHandler(Mock(), _Catalog(), _Directory())

    embed = handler._build_current_config_embed("Guild", 1, _result("gtts", "pt"), "en-US")

    assert "fish.audio community voices" in _field(embed, "Voice Resolution")


def test_config_embed_without_directory_is_unchanged():
    handler = DiscordConfigCommandHandler(Mock(), _Catalog())

    embed = handler._build_current_config_embed("Guild", 1, _result("fish-audio", FISH_ID), "en-US")

    assert _field(embed, "Voice") == f"Fish Audio - {FISH_ID}"
    resolution = _field(embed, "Voice Resolution")
    assert "community" not in resolution
    assert FISH_ID in resolution
