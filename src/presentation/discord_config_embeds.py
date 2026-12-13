"""Voice selection and embed fields shared by `/config` and `/server-config`."""

from __future__ import annotations

from dataclasses import dataclass

import discord

from src.application.dto import ConfigureTTSResult, TTSConfigurationData
from src.application.tts_voice_catalog import TTSCatalog
from src.core.entities import TTSEngineName, normalize_fish_audio_reference_id
from src.presentation.discord_i18n import DiscordMessageCatalog
from src.presentation.discord_presenters import DiscordConfigPresenter


@dataclass(frozen=True)
class VoiceSelection:
    """A resolved voice choice, from the catalog or supplied by the user."""

    engine: str
    voice_id: str
    language: str | None = None
    """None leaves the stored language untouched.

    Fish Audio ignores language entirely - the voice model determines it - so
    overwriting the stored value would imply control the provider does not offer.
    """


class BaseConfigEmbedBuilder:
    def __init__(self, tts_catalog: TTSCatalog) -> None:
        self._tts_catalog = tts_catalog
        self._messages = DiscordMessageCatalog()
        self._config_presenter = DiscordConfigPresenter()

    def _resolve_voice_selection(self, voice: str) -> VoiceSelection | None:
        """Resolve the `voice` option into a concrete engine and voice.

        A catalog key selects a curated voice. Anything that is not a catalog
        key but has the shape of a Fish Audio reference_id is taken as one:
        Fish voices are account-scoped and community-authored, so the
        application ships no catalog for them and the user supplies the id.
        """
        option = self._tts_catalog.get_voice_option(voice)
        if option is not None:
            return VoiceSelection(
                engine=option.engine,
                voice_id=option.voice_id,
                language=option.language,
            )

        supplied_reference_id = normalize_fish_audio_reference_id(voice)
        if supplied_reference_id is not None:
            return VoiceSelection(engine=TTSEngineName.FISH_AUDIO.value, voice_id=supplied_reference_id)

        return None

    def _resolve_voice_name(self, config: TTSConfigurationData) -> str:
        resolved_voice = self._tts_catalog.find_voice_option(
            engine=config.engine,
            language=config.language,
            voice_id=config.voice_id,
        )
        return (
            resolved_voice.label if resolved_voice else self._build_fallback_voice_label(config.engine, config.voice_id)
        )

    def _build_fallback_voice_label(self, engine: str, voice_id: str) -> str:
        if engine == TTSEngineName.GTTS:
            return f"Google TTS - {voice_id}"
        if engine == TTSEngineName.EDGE_TTS:
            return f"Edge TTS - {voice_id}"
        if engine == TTSEngineName.FISH_AUDIO:
            return f"Fish Audio - {voice_id}"
        return f"R.E.P.O. - {voice_id}"

    def _add_voice_resolution_field(self, embed: discord.Embed, engine: str, voice_id: str, locale: str) -> None:
        if engine == TTSEngineName.GTTS:
            embed.add_field(
                name=self._messages.text("voice_resolution.name", locale),
                value=self._messages.text("voice_resolution.gtts", locale),
                inline=False,
            )
            return

        if engine == TTSEngineName.EDGE_TTS:
            embed.add_field(
                name=self._messages.text("voice_resolution.name", locale),
                value=self._messages.text("voice_resolution.edge", locale, voice_id=voice_id),
                inline=False,
            )
            return

        # Fish Audio voices are remote and user-supplied, so there is no local
        # catalog to check against: falling through would reach the pyttsx3
        # branch and report a Windows voice lookup for a remote reference_id.
        if engine == TTSEngineName.FISH_AUDIO:
            embed.add_field(
                name=self._messages.text("voice_resolution.name", locale),
                value=self._messages.text("voice_resolution.fish", locale, voice_id=voice_id),
                inline=False,
            )
            return

        if self._tts_catalog.is_voice_available(engine=engine, voice_id=voice_id):
            message = self._messages.text("voice_resolution.pyttsx3.found", locale, voice_id=voice_id)
        else:
            message = self._messages.text("voice_resolution.pyttsx3.missing", locale, voice_id=voice_id)
        embed.add_field(name=self._messages.text("voice_resolution.name", locale), value=message, inline=False)

    def _scope_label(self, scope: str | None, locale: str) -> str:
        if scope == "user":
            return self._messages.text("config.scope.user", locale)
        if scope == "guild":
            return self._messages.text("config.scope.guild", locale)
        return self._messages.text("config.scope.global", locale)

    def _require_config(self, result: ConfigureTTSResult) -> TTSConfigurationData:
        if result.config is None:
            raise ValueError("ConfigureTTSResult.config is required for config embeds")
        return result.config
