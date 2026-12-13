import asyncio
import json
import os
from dataclasses import FrozenInstanceError

import pytest

from src.application.dto import ConfigureTTSResult, TTSConfigurationData
from src.application.use_cases import ConfigureTTSUseCase
from src.core.entities import TTSConfig
from src.infrastructure.persistence.config_storage import GuildConfigRepository, JSONConfigStorage


def test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)

    saved = TTSConfig(engine="pyttsx3", language="en", voice_id="en-us", rate=220)
    save_result = asyncio.run(storage.save(123, saved))
    assert save_result is True

    repo = GuildConfigRepository(default_config=default_config, storage=storage)

    loaded = repo.get_config(123)

    assert loaded.engine == "pyttsx3"
    assert loaded.language == "en"
    assert loaded.voice_id == "en-us"
    assert loaded.rate == 220


def test_update_config_async_preserves_persisted_fields_after_cache_miss(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)

    original = TTSConfig(engine="pyttsx3", language="es", voice_id="custom-voice", rate=240)
    save_result = asyncio.run(storage.save(456, original))
    assert save_result is True

    repo = GuildConfigRepository(default_config=default_config, storage=storage)
    use_case = ConfigureTTSUseCase(config_repository=repo)

    result = asyncio.run(use_case.update_config_async(guild_id=456, language="fr"))

    assert result == ConfigureTTSResult(
        success=True,
        code="ok",
        guild_id=456,
        config=TTSConfigurationData(
            engine="pyttsx3",
            language="fr",
            voice_id="custom-voice",
            rate=240,
        ),
        scope="guild",
    )
    assert result.config is not None
    assert result.config.engine == "pyttsx3"
    assert result.config.language == "fr"
    assert result.config.voice_id == "custom-voice"
    assert result.config.rate == 240

    persisted = asyncio.run(storage.load(456))
    assert persisted is not None
    assert persisted.engine == "pyttsx3"
    assert persisted.language == "fr"
    assert persisted.voice_id == "custom-voice"
    assert persisted.rate == 240


def test_guild_config_repository_prefers_user_scope_over_guild_scope(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)

    asyncio.run(
        storage.save(123, TTSConfig(engine="edge-tts", language="pt-BR", voice_id="pt-BR-FranciscaNeural", rate=210))
    )
    asyncio.run(
        storage.save(123, TTSConfig(engine="pyttsx3", language="system", voice_id="Maria", rate=190), user_id=999)
    )

    repo = GuildConfigRepository(default_config=default_config, storage=storage)

    loaded = repo.get_config(123, user_id=999)

    assert loaded.engine == "pyttsx3"
    assert loaded.voice_id == "Maria"


def test_update_config_async_can_persist_user_scoped_voice(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)
    repo = GuildConfigRepository(default_config=default_config, storage=storage)
    use_case = ConfigureTTSUseCase(config_repository=repo)

    result = asyncio.run(
        use_case.update_config_async(
            guild_id=456,
            user_id=777,
            voice_id="custom-user-voice",
        )
    )

    assert result.success is True
    persisted = asyncio.run(storage.load(456, user_id=777))
    assert persisted is not None
    assert persisted.voice_id == "custom-user-voice"


def test_user_scope_fallback_returns_isolated_copy_of_guild_cache(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)
    repo = GuildConfigRepository(default_config=default_config, storage=storage)

    guild_config = TTSConfig(engine="edge-tts", language="pt-BR", voice_id="David", rate=210)
    repo.set_config(123, guild_config)

    resolved = repo.get_config(123, user_id=999)
    with pytest.raises(FrozenInstanceError):
        resolved.voice_id = "Maria"  # type: ignore[misc]

    cached_guild = repo.get_config(123)
    assert cached_guild.voice_id == "David"


def test_update_config_async_user_scope_does_not_mutate_guild_cache(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    default_config = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)
    repo = GuildConfigRepository(default_config=default_config, storage=storage)
    use_case = ConfigureTTSUseCase(config_repository=repo)

    asyncio.run(storage.save(123, TTSConfig(engine="edge-tts", language="pt-BR", voice_id="David", rate=210)))

    result = asyncio.run(use_case.update_config_async(guild_id=123, user_id=999, voice_id="Maria"))

    assert result.success is True
    assert repo.get_config(123).voice_id == "David"
    assert repo.get_config(123, user_id=999).voice_id == "Maria"


DEFAULT = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)
STORED = TTSConfig(engine="edge-tts", language="pt-BR", voice_id="David", rate=210)


class FailingStorage(JSONConfigStorage):
    """JSON storage that behaves like an unavailable database on demand.

    Writes fail, by return value or by raising, and reads find nothing.
    """

    failure: str | None = None

    def load_sync(self, guild_id, user_id=None):
        return None if self.failure else super().load_sync(guild_id, user_id=user_id)

    async def save(self, guild_id, config, user_id=None):
        if self.failure == "raise":
            raise OSError("disk full")
        if self.failure == "false":
            return False
        return await super().save(guild_id, config, user_id=user_id)

    async def delete(self, guild_id, user_id=None):
        if self.failure == "raise":
            raise OSError("disk full")
        if self.failure == "false":
            return False
        return await super().delete(guild_id, user_id=user_id)


@pytest.mark.parametrize("failure", ["false", "raise"])
@pytest.mark.parametrize("user_id", [None, 999])
def test_failed_save_does_not_take_effect(tmp_path, failure, user_id):
    storage = FailingStorage(storage_dir=str(tmp_path))
    repo = GuildConfigRepository(default_config=DEFAULT, storage=storage)
    assert asyncio.run(repo.save_config_async(123, STORED, user_id=user_id)) is True
    storage.failure = failure

    saved = asyncio.run(repo.save_config_async(123, TTSConfig(engine="pyttsx3"), user_id=user_id))

    assert saved is False
    assert repo.get_config(123, user_id=user_id) == STORED


@pytest.mark.parametrize("failure", ["false", "raise"])
@pytest.mark.parametrize("user_id", [None, 999])
def test_failed_delete_keeps_the_stored_config_in_effect(tmp_path, failure, user_id):
    storage = FailingStorage(storage_dir=str(tmp_path))
    repo = GuildConfigRepository(default_config=DEFAULT, storage=storage)
    asyncio.run(repo.save_config_async(123, STORED, user_id=user_id))
    storage.failure = failure

    deleted = asyncio.run(repo.delete_config_async(123, user_id=user_id))

    assert deleted is False
    assert repo.get_config(123, user_id=user_id) == STORED
    assert asyncio.run(repo.get_effective_scope_async(123, user_id=user_id)) == ("user" if user_id else "guild")


def test_interrupted_save_leaves_the_previous_file_intact(tmp_path, monkeypatch):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    asyncio.run(storage.save(123, STORED))
    before = (tmp_path / "guild_123.json").read_text(encoding="utf-8")

    def interrupted_dump(data, file, **kwargs):
        file.write('{"engine": ')
        raise OSError("disk full")

    monkeypatch.setattr(json, "dump", interrupted_dump)

    assert asyncio.run(storage.save(123, TTSConfig(engine="pyttsx3"))) is False
    assert (tmp_path / "guild_123.json").read_text(encoding="utf-8") == before
    assert [path.name for path in tmp_path.iterdir()] == ["guild_123.json"]


@pytest.mark.skipif(os.name == "nt", reason="POSIX permission bits")
def test_save_keeps_the_config_file_readable_and_preserves_its_mode(tmp_path):
    storage = JSONConfigStorage(storage_dir=str(tmp_path))
    path = tmp_path / "guild_123.json"

    asyncio.run(storage.save(123, STORED))
    assert path.stat().st_mode & 0o777 == 0o644

    path.chmod(0o640)
    asyncio.run(storage.save(123, STORED))
    assert path.stat().st_mode & 0o777 == 0o640


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "[1, 2]",
        '"text"',
        '{"rate": "fast"}',
        '{"rate": null}',
        '{"rate": [180]}',
        '{"rate": Infinity}',
        b"\xff\xfe\x00",
    ],
)
def test_malformed_config_file_falls_back_to_the_default(tmp_path, content):
    path = tmp_path / "guild_123.json"
    path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))
    repo = GuildConfigRepository(default_config=DEFAULT, storage=JSONConfigStorage(storage_dir=str(tmp_path)))

    assert repo.get_config(123) == DEFAULT
    assert asyncio.run(repo.get_effective_scope_async(123)) == "default"
