"""Tests for application use cases."""

import pytest

from src.application.dto import (
    JOIN_RESULT_OK,
    JOIN_RESULT_USER_NOT_IN_CHANNEL,
    LEAVE_RESULT_NOT_CONNECTED,
    LEAVE_RESULT_OK,
    SPEAK_RESULT_MISSING_TEXT,
    SPEAK_RESULT_QUEUE_FULL,
    SPEAK_RESULT_QUEUED,
    SPEAK_RESULT_USER_NOT_IN_CHANNEL,
    ConfigureTTSResult,
    SpeakTextInputDTO,
    TTSConfigurationData,
)
from src.application.use_cases import (
    ConfigureTTSUseCase,
    JoinVoiceChannelUseCase,
    LeaveVoiceChannelUseCase,
)
from src.core.entities import TTSConfig
from src.infrastructure.audio_queue import InMemoryAudioQueue


@pytest.mark.asyncio
class TestSpeakTextUseCase:
    """Test SpeakTextUseCase."""

    async def test_execute_success(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
        sample_tts_request,
    ):
        """Test successful execution of speak use case."""
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        result = await use_case.execute(sample_tts_request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.queued is True
        assert result.starts_immediately is True
        assert len(mock_tts_engine.calls) == 0
        assert len(mock_channel_repository.channel.played_audio) == 0

    @pytest.mark.parametrize(("stored_engine", "text"), [("pyttsx3", "hello"), ("edge-tts", "")])
    async def test_submission_is_labelled_with_the_configured_engine(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
        stored_engine,
        text,
    ):
        mock_config_repository.set_config(789012, TTSConfig(engine=stored_engine))
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        result = await use_case.execute(SpeakTextInputDTO(text=text, guild_id=789012, member_id=345678))

        assert result.engine == stored_engine

    async def test_execute_missing_text(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
    ):
        """Test execution with missing text."""
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        request = SpeakTextInputDTO(text="")
        result = await use_case.execute(request)

        assert result.success is False
        assert result.code == SPEAK_RESULT_MISSING_TEXT

    async def test_execute_no_channel_found(
        self, mock_tts_engine, mock_config_repository, mock_audio_queue, build_speak_use_case, sample_tts_request
    ):
        """Test execution when no voice channel is found."""
        from tests.conftest import MockVoiceChannelRepository

        # Repository that returns None
        repo = MockVoiceChannelRepository(return_none=True)

        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=repo,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        result = await use_case.execute(sample_tts_request)

        assert result.success is False
        assert result.code == SPEAK_RESULT_USER_NOT_IN_CHANNEL
        assert result.queued is False

    async def test_execute_truncates_text_with_shared_policy(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
    ):
        """Speak use case should reuse the shared TTS text preparation rules."""
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
            max_text_length=5,
        )

        request = SpeakTextInputDTO(text="  abcdefgh  ", channel_id=123456, guild_id=789012, member_id=345678)
        result = await use_case.execute(request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.starts_immediately is True
        assert mock_audio_queue.items[0].request.text == "abcde"

    async def test_execute_infers_guild_id_from_member_channel_when_missing(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
    ):
        """Speak use case should derive the guild from the member's current voice channel."""
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        request = SpeakTextInputDTO(text="test", member_id=345678)
        result = await use_case.execute(request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.starts_immediately is True
        assert mock_audio_queue.items[0].request.guild_id == mock_channel_repository.channel.get_guild_id()

    async def test_execute_finds_by_channel_id(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
    ):
        """Test that use case finds channel by channel_id first."""
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )

        request = SpeakTextInputDTO(text="test", channel_id=123456, guild_id=789012, member_id=345678)
        result = await use_case.execute(request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.starts_immediately is True
        assert mock_audio_queue.items[0].request.channel_id == 123456

    async def test_execute_marks_request_as_queued_when_guild_is_already_processing(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
        sample_tts_request,
    ):
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
        )
        mock_audio_queue.processing_guilds.add(sample_tts_request.guild_id)

        result = await use_case.execute(sample_tts_request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.starts_immediately is False

    async def test_execute_keeps_queue_feedback_when_queue_worker_is_not_active(
        self,
        mock_tts_engine,
        mock_channel_repository,
        mock_config_repository,
        mock_audio_queue,
        build_speak_use_case,
        sample_tts_request,
    ):
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=mock_audio_queue,
            queue_runtime_is_active=lambda: False,
        )

        result = await use_case.execute(sample_tts_request)

        assert result.success is True
        assert result.code == SPEAK_RESULT_QUEUED
        assert result.starts_immediately is False

    async def test_execute_returns_failure_when_queue_is_full(
        self, mock_tts_engine, mock_channel_repository, mock_config_repository, build_speak_use_case, sample_tts_request
    ):
        """Queue overflow should reject the request instead of faking a queued success."""
        audio_queue = InMemoryAudioQueue(max_queue_size=0)
        use_case = build_speak_use_case(
            mock_tts_engine=mock_tts_engine,
            mock_channel_repository=mock_channel_repository,
            mock_config_repository=mock_config_repository,
            mock_audio_queue=audio_queue,
        )

        result = await use_case.execute(sample_tts_request)

        assert result.success is False
        assert result.code == SPEAK_RESULT_QUEUE_FULL
        assert result.queued is False


class TestConfigureTTSUseCase:
    """Test ConfigureTTSUseCase."""

    @pytest.mark.asyncio
    async def test_get_current_config(self, mock_config_repository):
        """Test getting current configuration."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.get_config_async(guild_id=123)

        assert result == ConfigureTTSResult(
            success=True,
            code="ok",
            guild_id=123,
            config=TTSConfigurationData(
                engine="gtts",
                language="pt",
                voice_id="roa/pt-br",
                rate=180,
            ),
            scope="default",
        )
        assert result.config is not None
        assert result.config.engine == "gtts"
        assert result.config.language == "pt"

    @pytest.mark.asyncio
    async def test_update_engine(self, mock_config_repository):
        """Test updating TTS engine."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, engine="pyttsx3")

        assert result.success is True
        assert result.config is not None
        assert result.config.engine == "pyttsx3"

        # Verify it was saved
        saved_config = mock_config_repository.get_config(123)
        assert saved_config.engine == "pyttsx3"

    @pytest.mark.asyncio
    async def test_update_language(self, mock_config_repository):
        """Test updating TTS language."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, language="en")

        assert result.success is True
        assert result.config is not None
        assert result.config.language == "en"

    @pytest.mark.asyncio
    async def test_update_voice_id(self, mock_config_repository):
        """Test updating voice ID."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, voice_id="en-us")

        assert result.success is True
        assert result.config is not None
        assert result.config.voice_id == "en-us"

    @pytest.mark.asyncio
    async def test_update_user_scoped_voice_id(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, user_id=999, voice_id="Maria")

        assert result.success is True
        assert mock_config_repository.get_config(123, user_id=999).voice_id == "Maria"

    @pytest.mark.asyncio
    async def test_reset_user_scoped_voice_id(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)
        await use_case.update_config_async(guild_id=123, user_id=999, voice_id="Maria")
        await use_case.update_config_async(guild_id=123, voice_id="David")

        result = await use_case.reset_config_async(guild_id=123, user_id=999)

        assert result.success is True
        assert result.scope == "guild"
        assert result.config is not None
        assert result.config.voice_id == "David"

    @pytest.mark.asyncio
    async def test_update_edge_tts_engine(self, mock_config_repository):
        """Test updating TTS engine to edge-tts."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, engine="edge-tts")

        assert result.success is True
        assert result.config is not None
        assert result.config.engine == "edge-tts"

    @pytest.mark.asyncio
    async def test_invalid_engine(self, mock_config_repository):
        """Test setting invalid engine."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, engine="invalid")

        assert result == ConfigureTTSResult(success=False, code="unsupported_engine")

    @pytest.mark.asyncio
    async def test_update_fish_audio_engine_with_reference_id(self, mock_config_repository):
        """Switching to fish-audio requires a well-formed reference_id."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(
            guild_id=123,
            engine="fish-audio",
            voice_id="0123456789abcdef0123456789abcdef",
        )

        assert result.success is True
        assert result.config is not None
        assert result.config.engine == "fish-audio"
        assert result.config.voice_id == "0123456789abcdef0123456789abcdef"

    @pytest.mark.asyncio
    async def test_fish_audio_rejects_malformed_reference_id(self, mock_config_repository):
        """A malformed reference_id fails at config time, not at synthesis time."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(
            guild_id=123,
            engine="fish-audio",
            voice_id="not-a-valid-id",
        )

        assert result.success is False
        assert result.code == "invalid_fish_audio_voice_id"
        # Nothing was persisted.
        assert mock_config_repository.get_config(123).engine == "gtts"

    @pytest.mark.asyncio
    async def test_fish_audio_rejects_switch_that_keeps_another_engines_voice(self, mock_config_repository):
        """Selecting fish-audio alone leaves a voice_id that can never speak."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, engine="fish-audio")

        assert result.success is False
        assert mock_config_repository.get_config(123).engine == "gtts"

    @pytest.mark.asyncio
    async def test_fish_audio_validates_voice_id_against_already_stored_engine(self, mock_config_repository):
        """Changing only voice_id is validated when the stored engine is fish-audio."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)
        await use_case.update_config_async(
            guild_id=123,
            engine="fish-audio",
            voice_id="0123456789abcdef0123456789abcdef",
        )

        result = await use_case.update_config_async(guild_id=123, voice_id="bogus")

        assert result.success is False
        assert mock_config_repository.get_config(123).voice_id == "0123456789abcdef0123456789abcdef"

    @pytest.mark.asyncio
    async def test_reference_id_shape_not_enforced_for_other_engines(self, mock_config_repository):
        """The 32-hex rule is Fish-specific and must not leak onto other engines."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(
            guild_id=123,
            engine="edge-tts",
            voice_id="pt-BR-FranciscaNeural",
        )

        assert result.success is True
        assert result.config is not None
        assert result.config.voice_id == "pt-BR-FranciscaNeural"


@pytest.mark.asyncio
class TestVoiceChannelUseCases:
    """Test voice channel connection use cases."""

    async def test_join_voice_channel_success(self, mock_channel_repository):
        """Join use case should connect to the member channel."""
        use_case = JoinVoiceChannelUseCase(mock_channel_repository)

        result = await use_case.execute(guild_id=789012, member_id=345678)

        assert result.success is True
        assert result.code == JOIN_RESULT_OK
        assert mock_channel_repository.channel.is_connected() is True

    async def test_join_voice_channel_requires_member_channel(self):
        """Join use case should fail when the member is not in voice."""
        from tests.conftest import MockVoiceChannelRepository

        use_case = JoinVoiceChannelUseCase(MockVoiceChannelRepository(return_none=True))

        result = await use_case.execute(guild_id=789012, member_id=345678)

        assert result.success is False
        assert result.code == JOIN_RESULT_USER_NOT_IN_CHANNEL

    async def test_leave_voice_channel_success(self, mock_channel_repository):
        """Leave use case should disconnect an active guild voice channel."""
        use_case = LeaveVoiceChannelUseCase(mock_channel_repository)
        await mock_channel_repository.channel.connect()

        result = await use_case.execute(guild_id=789012)

        assert result.success is True
        assert result.code == LEAVE_RESULT_OK
        assert mock_channel_repository.channel.is_connected() is False

    async def test_leave_voice_channel_when_not_connected(self, mock_channel_repository):
        """Leave use case should report not connected when no voice session exists."""
        use_case = LeaveVoiceChannelUseCase(mock_channel_repository)

        result = await use_case.execute(guild_id=789012)

        assert result.success is False
        assert result.code == LEAVE_RESULT_NOT_CONNECTED

    @pytest.mark.asyncio
    async def test_update_multiple_settings(self, mock_config_repository):
        """Test updating multiple settings at once."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, engine="pyttsx3", language="en", voice_id="en-us")

        assert result.success is True
        assert result.config is not None
        assert result.config.engine == "pyttsx3"
        assert result.config.language == "en"
        assert result.config.voice_id == "en-us"


class TestFishAudioReferenceIdShape:
    """Boundary cases for the shared reference_id shape check."""

    @pytest.mark.parametrize(
        "value",
        [
            "0123456789abcdef0123456789abcdef",
            "ED7DE8309B7F4643932DF8F4B56AC988",
            "0123456789abcdef0123456789abcdef\n",
            "  0123456789abcdef0123456789abcdef  ",
        ],
    )
    def test_accepts_well_formed_identifiers(self, value):
        from src.core.entities import normalize_fish_audio_reference_id

        # Assert the canonical value, not truthiness: the whole point of
        # returning it is that callers persist exactly what was validated.
        assert normalize_fish_audio_reference_id(value) == value.strip()

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "roa/pt-br",
            "pt-BR-FranciscaNeural",
            "0123456789abcdef0123456789abcde",  # 31 chars
            "0123456789abcdef0123456789abcdef8",  # 33 chars
            "0123456789abcdef0123456789abcdeg",  # non-hex
            "01234567-89ab-cdef-0123-456789abcdef",  # dashed uuid form
            "https://fish.audio/m/0123456789abcdef0123456789abcdef",
        ],
    )
    def test_rejects_malformed_identifiers(self, value):
        from src.core.entities import normalize_fish_audio_reference_id

        assert normalize_fish_audio_reference_id(value) is None


class TestFishAudioStoresWhatItValidated:
    """Validation stripped the value; storage must not keep the raw one.

    Validating a stripped identifier and then persisting the unstripped input
    sent the surrounding whitespace to the provider, producing the very
    not-found failure the shape check exists to prevent.
    """

    @pytest.mark.asyncio
    async def test_trailing_newline_is_stripped_before_persisting(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(
            guild_id=123,
            engine="fish-audio",
            voice_id="0123456789abcdef0123456789abcdef\n",
        )

        assert result.success is True
        assert mock_config_repository.get_config(123).voice_id == "0123456789abcdef0123456789abcdef"
        assert result.config is not None
        assert result.config.voice_id == "0123456789abcdef0123456789abcdef"

    @pytest.mark.asyncio
    async def test_surrounding_whitespace_is_stripped_before_persisting(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(
            guild_id=123,
            engine="fish-audio",
            voice_id="  0123456789abcdef0123456789abcdef  ",
        )

        assert result.success is True
        assert mock_config_repository.get_config(123).voice_id == "0123456789abcdef0123456789abcdef"

    @pytest.mark.asyncio
    async def test_other_engines_keep_their_voice_id_verbatim(self, mock_config_repository):
        """The normalization is Fish-specific and must not touch other engines."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        await use_case.update_config_async(guild_id=123, engine="pyttsx3", voice_id="  David  ")

        assert mock_config_repository.get_config(123).voice_id == "  David  "


class TestConfigureTTSUseCaseRejectionPaths:
    """Validation and persistence failures that had no test."""

    @pytest.mark.asyncio
    async def test_rate_below_range_is_rejected(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, rate=49)

        assert result.success is False
        assert result.code == "rate_out_of_range"
        assert mock_config_repository.get_config(123).rate == 180

    @pytest.mark.asyncio
    async def test_rate_above_range_is_rejected(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, rate=301)

        assert result.success is False
        assert mock_config_repository.get_config(123).rate == 180

    @pytest.mark.asyncio
    @pytest.mark.parametrize("changes", [{"rate": 200}, {"language": "en"}, {"voice_id": "other"}])
    async def test_stored_unsupported_engine_does_not_block_other_changes(self, mock_config_repository, changes):
        mock_config_repository.set_config(123, TTSConfig(engine="retired-engine"))
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, **changes)

        assert result.success is True
        saved = mock_config_repository.get_config(123)
        assert saved.engine == "retired-engine"
        assert {field: getattr(saved, field) for field in changes} == changes

    @pytest.mark.asyncio
    async def test_voice_only_update_is_validated_against_a_stored_fish_audio_engine(self, mock_config_repository):
        stored = TTSConfig(engine="fish-audio", voice_id="0123456789abcdef0123456789abcdef")
        mock_config_repository.set_config(123, stored)
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        result = await use_case.update_config_async(guild_id=123, voice_id="not-hex")

        assert result.success is False
        assert mock_config_repository.get_config(123).voice_id == stored.voice_id

    @pytest.mark.asyncio
    async def test_failed_persistence_is_reported_not_swallowed(self, mock_config_repository):
        """A storage layer that refuses the write must not look like success."""
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        async def _refuse(*_args, **_kwargs):
            return False

        mock_config_repository.save_config_async = _refuse

        result = await use_case.update_config_async(guild_id=123, engine="gtts")

        assert result.success is False
        assert result.code == "save_failed"

    @pytest.mark.asyncio
    async def test_reset_reports_a_failed_delete(self, mock_config_repository):
        use_case = ConfigureTTSUseCase(config_repository=mock_config_repository)

        async def _refuse(*_args, **_kwargs):
            return False

        mock_config_repository.delete_config_async = _refuse

        result = await use_case.reset_config_async(guild_id=123)

        assert result.success is False
        assert result.code == "reset_failed"
