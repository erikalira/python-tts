"""`/premium` commands and the quota messages of every transport."""

from __future__ import annotations

import asyncio
import json
from datetime import date
from unittest.mock import AsyncMock, Mock

import discord
import pytest
from discord import app_commands

from src.application.dto import SPEAK_RESULT_QUOTA_EXCEEDED, SpeakTextResult, SpeechQuotaDetail
from src.application.premium_subscription import (
    CachedEntitlement,
    PremiumSubscriptionService,
    SubscriptionProviderError,
)
from src.application.speech_quota import QuotaLimits, SpeechQuotaService
from src.infrastructure.persistence.premium import JSONCustomerStore, JSONUsageStore
from src.infrastructure.rate_limiting import InMemoryRateLimiter
from src.presentation.discord_command_handlers import DiscordPremiumCommandHandler, PremiumCommandUseCases
from src.presentation.discord_commands import DiscordCommands
from src.presentation.discord_i18n import supported_locales, supported_message_locales
from src.presentation.discord_presenters import DiscordSpeakPresenter
from src.presentation.http_presenters import HTTPSpeakPresenter
from tests.unit.application.test_premium_subscription import Clock, FakeGateway

LOCALES = ["en-US", "pt-BR"]


def interaction(user_id=42, guild_id=100):
    item = Mock()
    item.user = Mock(id=user_id)
    item.guild = Mock(id=guild_id)
    item.response = AsyncMock()
    item.edit_original_response = AsyncMock()
    return item


def reply(item) -> str:
    item.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
    return item.edit_original_response.await_args.kwargs["content"]


class Premium:
    def __init__(self, tmp_path):
        self.gateway = FakeGateway()
        self.clock = Clock()
        self.limiter_clock = Clock()
        self.usage = JSONUsageStore(str(tmp_path))
        self.customers = JSONCustomerStore(str(tmp_path))
        self.use_cases = PremiumCommandUseCases(
            subscriptions=PremiumSubscriptionService(customers=self.customers, gateway=self.gateway),
            quota=SpeechQuotaService(
                usage_store=self.usage,
                entitlement=CachedEntitlement(customers=self.customers, gateway=self.gateway, clock=self.clock),
                limits=QuotaLimits(free_bytes=5000, paid_bytes=30000),
            ),
        )
        self.handler = DiscordPremiumCommandHandler(self.use_cases, InMemoryRateLimiter(self.limiter_clock))

    async def run(self, command, locale="en-US", **kwargs) -> str:
        item = interaction(**kwargs)
        await getattr(self.handler, f"handle_{command}")(item, locale)
        self.limiter_clock.now += 60
        return reply(item)


@pytest.fixture
def premium(tmp_path):
    return Premium(tmp_path)


@pytest.mark.parametrize("locale", LOCALES)
async def test_status_of_a_free_user_shows_plan_usage_and_renewal(premium, locale):
    content = await premium.run("status", locale)

    for expected in ("0", "5000", "(UTC)", supported_message_locales()[locale]["premium.plan.free"]):
        assert expected in content
    assert "/premium subscribe" in content
    assert premium.gateway.calls == []


async def test_status_of_past_due_and_stale_premium(premium):
    await premium.customers.save_customer_id(42, False, "cus_1")
    assert "Premium" in await premium.run("status")

    premium.gateway.error = SubscriptionProviderError("outage")
    premium.clock.now += 3600
    stale = await premium.run("status")
    assert "30000" in stale

    premium.gateway.error = None
    premium.gateway.active = False  # past_due is not an active subscription
    premium.clock.now += 3600
    assert "5000" in await premium.run("status")


async def test_subscribe_replies_with_the_checkout_link_without_logging_it(premium, caplog):
    caplog.set_level("DEBUG")

    content = await premium.run("subscribe")

    assert "<https://checkout.example/session>" in content
    assert "checkout.example" not in caplog.text


async def test_past_due_subscriber_gets_the_manage_link(premium):
    premium.gateway.unended = True

    content = await premium.run("subscribe")

    assert "https://portal.example/session" in content
    assert "create_checkout" not in premium.gateway.calls


async def test_two_concurrent_subscribes_produce_one_customer_and_one_session(premium):
    premium.gateway.delay = 0.01
    # Without the cooldown, so both reach the service.
    handler = DiscordPremiumCommandHandler(premium.use_cases, Mock(check=Mock(return_value=Mock(allowed=True))))

    first, second = interaction(), interaction(guild_id=200)
    await asyncio.gather(handler.handle_subscribe(first, "en-US"), handler.handle_subscribe(second, "en-US"))

    assert reply(first) == reply(second)
    assert premium.gateway.calls.count("create_customer") == 1
    assert premium.gateway.calls.count("create_checkout") == 1


async def test_cooldown_is_per_user_across_servers_and_subcommands(premium):
    first, again, other = interaction(), interaction(guild_id=200), interaction(user_id=43)

    await premium.handler.handle_subscribe(first, "en-US")
    calls = list(premium.gateway.calls)
    await premium.handler.handle_manage(again, "en-US")

    assert "Try again in" in reply(again)
    assert premium.gateway.calls == calls
    await premium.handler.handle_manage(other, "en-US")
    assert "do not have a subscription" in reply(other)


async def test_provider_error_gives_no_link_and_logs_only_the_class(premium, caplog):
    premium.gateway.error = SubscriptionProviderError("rk_test_SECRET https://checkout.example")

    content = await premium.run("subscribe")

    assert content.startswith("❌")
    assert "http" not in content
    assert "SECRET" not in caplog.text


async def test_provider_error_logs_what_identifies_the_request(premium, caplog):
    premium.gateway.error = SubscriptionProviderError(
        "rk_test_SECRET", status=400, error_type="invalid_request_error", code="price_missing", request_id="req_123"
    )

    await premium.run("subscribe")

    assert "status=400 type=invalid_request_error code=price_missing request=req_123" in caplog.text
    assert "SECRET" not in caplog.text


@pytest.mark.parametrize("command", ["status", "subscribe", "manage"])
@pytest.mark.parametrize("locale", LOCALES)
async def test_commands_say_unavailable_when_premium_is_off(command, locale):
    handler = DiscordPremiumCommandHandler(None, None)
    item = interaction()

    await getattr(handler, f"handle_{command}")(item, locale)

    assert reply(item) == supported_message_locales()[locale]["premium.unavailable"]


def test_commands_are_registered_without_options_and_translated():
    tree = app_commands.CommandTree(discord.Client(intents=discord.Intents.none()))
    DiscordCommands(
        tree=tree,
        speak_use_case=Mock(),
        config_use_case=Mock(),
        join_use_case=Mock(),
        leave_use_case=Mock(),
        voice_runtime_availability=Mock(),
        tts_catalog=Mock(),
    )

    group = tree.get_command("premium")
    assert isinstance(group, app_commands.Group)
    assert sorted(command.name for command in group.commands) == ["manage", "status", "subscribe"]
    for command in group.commands:
        assert isinstance(command, app_commands.Command)
        assert command.parameters == []
    for locale in LOCALES:
        assert "cmd.premium.description" in supported_locales()[locale]


def test_cooldown_cannot_be_left_out(premium):
    with pytest.raises(ValueError):
        DiscordPremiumCommandHandler(premium.use_cases, None)


def refused(is_premium: bool) -> SpeakTextResult:
    return SpeakTextResult(
        success=False,
        code=SPEAK_RESULT_QUOTA_EXCEEDED,
        queued=False,
        quota=SpeechQuotaDetail(premium=is_premium, remaining_bytes=10, renews_on=date(2027, 1, 1)),
    )


@pytest.mark.parametrize("locale", LOCALES)
def test_discord_offers_a_subscription_to_free_users_only(locale):
    free = DiscordSpeakPresenter().build_message(refused(False), locale)
    paid = DiscordSpeakPresenter().build_message(refused(True), locale)

    assert "/premium subscribe" in free
    assert "/premium" not in paid
    assert "2027-01-01" in free and "2027-01-01" in paid


def test_http_answers_402_with_a_standalone_message():
    presenter = HTTPSpeakPresenter()
    free, paid = presenter.build_message(refused(False)), presenter.build_message(refused(True))

    assert presenter.get_status_code(refused(False)) == 402
    assert "quota" in free and "/premium subscribe" in free and "2027-01-01" in free
    assert "quota" in paid and "subscribe" not in paid
    assert json.dumps(free)
