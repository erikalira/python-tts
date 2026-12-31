"""Config storage runs off the event loop without losing or reordering writes."""

import asyncio
import threading

from src.application.use_cases import ConfigureTTSUseCase
from src.core.entities import TTSConfig
from src.infrastructure.persistence.config_storage import GuildConfigRepository, JSONConfigStorage

DEFAULT = TTSConfig(engine="gtts", language="pt", voice_id="roa/pt-br", rate=180)
GUILD_ID = 123


class SlowFirstSaveStorage(JSONConfigStorage):
    """Holds the first write in its worker thread until released."""

    def __init__(self, storage_dir: str) -> None:
        super().__init__(storage_dir=storage_dir)
        self.first_save_started = threading.Event()
        self.release_first_save = threading.Event()
        self.io_threads: set[int] = set()
        self._saves = 0

    def _save_sync(self, *args, **kwargs):
        self.io_threads.add(threading.get_ident())
        self._saves += 1
        if self._saves == 1:
            self.first_save_started.set()
            assert self.release_first_save.wait(timeout=5)
        return super()._save_sync(*args, **kwargs)

    def load_sync(self, *args, **kwargs):
        self.io_threads.add(threading.get_ident())
        return super().load_sync(*args, **kwargs)


async def _wait_for(event: threading.Event) -> None:
    assert await asyncio.to_thread(event.wait, 5)


def _stored(tmp_path) -> TTSConfig:
    config = JSONConfigStorage(storage_dir=str(tmp_path)).load_sync(GUILD_ID)
    assert config is not None
    return config


async def test_storage_io_runs_outside_the_event_loop_thread(tmp_path):
    storage = SlowFirstSaveStorage(str(tmp_path))
    storage.release_first_save.set()
    repository = GuildConfigRepository(default_config=DEFAULT, storage=storage)

    await repository.get_config_async(GUILD_ID)
    await repository.save_config_async(GUILD_ID, DEFAULT)

    assert storage.io_threads
    assert threading.get_ident() not in storage.io_threads


async def test_concurrent_saves_apply_in_call_order(tmp_path):
    storage = SlowFirstSaveStorage(str(tmp_path))
    repository = GuildConfigRepository(default_config=DEFAULT, storage=storage)
    older, newer = TTSConfig(engine="pyttsx3"), TTSConfig(engine="edge-tts")

    first = asyncio.create_task(repository.save_config_async(GUILD_ID, older))
    await _wait_for(storage.first_save_started)
    second = asyncio.create_task(repository.save_config_async(GUILD_ID, newer))
    await asyncio.sleep(0.05)  # the second write is now queued behind the first
    read = asyncio.create_task(repository.get_config_async(GUILD_ID))
    storage.release_first_save.set()

    assert await asyncio.gather(first, second) == [True, True]
    assert (await read).engine == "edge-tts"
    assert (await repository.get_config_async(GUILD_ID)).engine == "edge-tts"
    assert _stored(tmp_path).engine == "edge-tts"


async def test_cancelled_save_still_leaves_cache_and_storage_in_agreement(tmp_path):
    storage = SlowFirstSaveStorage(str(tmp_path))
    repository = GuildConfigRepository(default_config=DEFAULT, storage=storage)

    save = asyncio.create_task(repository.save_config_async(GUILD_ID, TTSConfig(engine="pyttsx3")))
    await _wait_for(storage.first_save_started)
    save.cancel()
    await asyncio.sleep(0)
    storage.release_first_save.set()

    assert (await repository.get_config_async(GUILD_ID)).engine == "pyttsx3"
    assert _stored(tmp_path).engine == "pyttsx3"


async def test_concurrent_partial_updates_keep_both_fields(tmp_path):
    storage = SlowFirstSaveStorage(str(tmp_path))
    use_case = ConfigureTTSUseCase(GuildConfigRepository(default_config=DEFAULT, storage=storage))

    first = asyncio.create_task(use_case.update_config_async(guild_id=GUILD_ID, language="fr"))
    await _wait_for(storage.first_save_started)
    second = asyncio.create_task(use_case.update_config_async(guild_id=GUILD_ID, rate=200))
    await asyncio.sleep(0.05)
    storage.release_first_save.set()
    await asyncio.gather(first, second)

    stored = _stored(tmp_path)
    assert (stored.language, stored.rate) == ("fr", 200)
