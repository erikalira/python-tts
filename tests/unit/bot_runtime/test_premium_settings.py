"""Premium configuration rules and their wiring."""

from __future__ import annotations

import os
from unittest.mock import AsyncMock, Mock

import pytest

from src.bot_runtime.container import Container
from src.bot_runtime.settings import Config
from src.infrastructure.persistence.premium import JSONUsageStore, PostgreSQLUsageStore
from src.presentation.http_access import check_rate_limit

_KEYS = (
    "STRIPE_API_KEY",
    "STRIPE_PRICE_ID",
    "PREMIUM_FREE_BYTES",
    "PREMIUM_PAID_BYTES",
    "FISH_AUDIO_COMMERCIAL_PERMISSION",
    "FISH_AUDIO_MODEL",
    "FISH_AUDIO",
    "CONFIG_STORAGE_BACKEND",
    "CONFIG_STORAGE_DIR",
    "TTS_QUEUE_BACKEND",
    "DATABASE_URL",
    "DISCORD_BOT_HOST",
    "HOST",
    "TTS_ENGINE",
    "OTEL_ENABLED",
    "BOT_RATE_LIMIT_MAX_REQUESTS",
    "BOT_RATE_LIMIT_WINDOW_SECONDS",
)


@pytest.fixture(autouse=True)
def isolated_environment():
    original = dict(os.environ)
    for key in _KEYS:
        os.environ.pop(key, None)
    yield
    os.environ.clear()
    os.environ.update(original)


def config_from(tmp_path, **values) -> Config:
    env_file = tmp_path / ".env"
    lines = ["DISCORD_TOKEN=test-token", f"CONFIG_STORAGE_DIR={tmp_path / 'configs'}"]
    lines += [f"{key}={value}" for key, value in values.items()]
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return Config(env_file=env_file)


ON = {"STRIPE_API_KEY": "rk_test_abc", "STRIPE_PRICE_ID": "price_1"}


def test_premium_is_off_by_default_and_empty_values_do_not_block(tmp_path):
    config = config_from(tmp_path, STRIPE_API_KEY="", STRIPE_PRICE_ID="", PREMIUM_FREE_BYTES="nonsense")

    assert config.premium_enabled is False
    assert config.validate() == (True, "")


@pytest.mark.parametrize(
    ("present", "missing"), [("STRIPE_API_KEY", "STRIPE_PRICE_ID"), ("STRIPE_PRICE_ID", "STRIPE_API_KEY")]
)
def test_partial_configuration_fails_naming_the_missing_setting(tmp_path, present, missing):
    valid, error = config_from(tmp_path, **{present: ON[present]}).validate()

    assert valid is False
    assert error.startswith(f"{missing} not set")


def test_test_key_starts_with_any_model_and_default_limits(tmp_path):
    config = config_from(tmp_path, **ON)

    assert config.validate() == (True, "")
    assert (config.premium_free_bytes, config.premium_paid_bytes) == (5000, 30000)


@pytest.mark.parametrize("key", ["sk_live_abc", "' sk_live_abc '", '"sk_live_abc"'])
def test_full_secret_key_fails_even_when_quoted(tmp_path, key):
    os.environ.pop("STRIPE_API_KEY", None)
    valid, error = config_from(tmp_path, **{**ON, "STRIPE_API_KEY": key}).validate()

    assert valid is False
    assert "STRIPE_API_KEY" in error
    assert "abc" not in error


@pytest.mark.parametrize("key", ["sk_org_abc", "sk_org_live_abc", "pk_live_abc", "rk_abc", "abc"])
def test_live_key_that_is_not_restricted_fails(tmp_path, key):
    valid, error = config_from(tmp_path, **{**ON, "STRIPE_API_KEY": key, "FISH_AUDIO_MODEL": "s3-pro"}).validate()

    assert valid is False
    assert "rk_live_" in error
    assert "abc" not in error


def test_literal_quotes_left_by_an_env_file_loader_are_stripped(tmp_path):
    config = config_from(tmp_path, **ON)
    config._env["STRIPE_API_KEY"] = '  "rk_test_abc"  '
    config._load_premium_settings()

    assert config.stripe_api_key == "rk_test_abc"


@pytest.mark.parametrize("model", ["s3-pro-free", "S3-PRO-FREE"])
@pytest.mark.parametrize("permission", [None, "false", "True", "1", "yes"])
def test_live_key_with_a_free_model_needs_the_exact_permission(tmp_path, model, permission):
    values = {**ON, "STRIPE_API_KEY": "rk_live_abc", "FISH_AUDIO_MODEL": model}
    if permission is not None:
        values["FISH_AUDIO_COMMERCIAL_PERMISSION"] = permission

    valid, error = config_from(tmp_path, **values).validate()

    assert valid is False
    assert "FISH_AUDIO_COMMERCIAL_PERMISSION" in error


@pytest.mark.parametrize("extra", [{"FISH_AUDIO_COMMERCIAL_PERMISSION": "true"}, {"FISH_AUDIO_MODEL": "s3-pro"}])
def test_live_key_starts_with_permission_or_a_paid_model(tmp_path, extra):
    assert config_from(tmp_path, **{**ON, "STRIPE_API_KEY": "rk_live_abc", **extra}).validate() == (True, "")


def test_json_storage_with_the_redis_queue_fails(tmp_path):
    valid, error = config_from(tmp_path, **ON, TTS_QUEUE_BACKEND="redis").validate()

    assert valid is False
    assert "CONFIG_STORAGE_BACKEND=postgres" in error


@pytest.mark.parametrize(
    "limits",
    [{"PREMIUM_FREE_BYTES": "-1"}, {"PREMIUM_PAID_BYTES": "abc"}, {"PREMIUM_PAID_BYTES": "100"}],
)
def test_invalid_limits_fail(tmp_path, limits):
    valid, error = config_from(tmp_path, **ON, **limits).validate()

    assert valid is False
    assert "PREMIUM_" in error


def test_container_wires_nothing_when_off(tmp_path):
    container = Container.__new__(Container)

    assert container._build_premium(config_from(tmp_path)) is None
    assert container.subscription_gateway is None


@pytest.mark.parametrize(
    ("values", "store"),
    [
        ({}, JSONUsageStore),
        (
            {"CONFIG_STORAGE_BACKEND": "postgres", "DATABASE_URL": "postgresql://u:p@localhost:1/db"},
            PostgreSQLUsageStore,
        ),
    ],
)
async def test_container_wires_the_configured_store(tmp_path, values, store):
    container = Container.__new__(Container)

    premium = container._build_premium(config_from(tmp_path, **ON, **values))

    assert premium is not None
    assert isinstance(premium.quota._usage, store)
    assert container.subscription_gateway is not None
    await container.subscription_gateway.aclose()


@pytest.mark.parametrize("speak_window", [1, 60])
async def test_premium_cooldown_and_speak_limit_do_not_erase_each_other(tmp_path, speak_window):
    container = Container(
        config_from(tmp_path, **ON, BOT_RATE_LIMIT_MAX_REQUESTS=1, BOT_RATE_LIMIT_WINDOW_SECONDS=speak_window)
    )
    now = [1000.0]
    container.rate_limiter._clock = lambda: now[0]
    premium = container.discord_commands._premium_handler

    async def manage() -> str:
        # A user without a customer: no provider call.
        interaction = Mock(user=Mock(id=42), response=AsyncMock(), edit_original_response=AsyncMock())
        await premium.handle_manage(interaction, "en-US")
        return interaction.edit_original_response.await_args.kwargs["content"]

    def speak_allowed() -> bool:
        return check_rate_limit(
            container.speak_controller._rate_limiter,
            scope="http:speak:test",
            limit=container.config.rate_limit_max_requests,
            window_seconds=container.config.rate_limit_window_seconds,
        ).allowed

    await manage()
    assert speak_allowed()
    # Past the shorter window only.
    now[0] += 5 if speak_window == 1 else 30
    if speak_window == 1:
        assert speak_allowed()
        assert "Try again in" in await manage()
    else:
        assert "Try again in" not in await manage()
        assert not speak_allowed()

    await container.shutdown()
    await container.discord_client.close()


async def test_full_container_registers_premium_and_closes_cleanly(tmp_path):
    for values, enabled in ((ON, True), ({}, False)):
        container = Container(config_from(tmp_path, **values))

        assert container.command_tree.get_command("premium") is not None
        assert (container.subscription_gateway is not None) is enabled
        assert (container.speak_use_case._quota_admission is not None) is enabled
        assert (container.tts_queue_orchestrator._quota is not None) is enabled
        await container.shutdown()
        await container.discord_client.close()
