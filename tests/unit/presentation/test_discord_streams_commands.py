"""Tests for the `/streams` command group, its handlers and the Discord announcer."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, cast
from unittest.mock import AsyncMock, Mock

import discord
import pytest
from discord import app_commands

from src.application.interface_language_preferences import ConfigureInterfaceLanguageUseCase
from src.application.stream_notifications import (
    AddStreamerResult,
    AddStreamerStatus,
    AnnounceFailure,
    ChannelRef,
    DeleteOutcome,
    LiveStream,
    RemoveStreamerResult,
    RemoveStreamerStatus,
    StreamListing,
    StreamSubscription,
)
from src.presentation.discord_command_handlers import DiscordStreamsCommandHandler, StreamCommandUseCases
from src.presentation.discord_commands import DiscordCommands
from src.presentation.discord_i18n import DiscordCommandTranslator, command_text, supported_message_locales
from src.presentation.discord_stream_announcer import DiscordStreamAnnouncer

ILRA = ChannelRef("twitch", "111", "ilra")


def http_error(cls, status):
    response = Mock(status=status, reason="x")
    return cls(response, "boom")


def interaction(*, manage_guild=True, guild=True, guild_id=100):
    item = Mock()
    item.user = Mock()
    item.user.id = 7
    item.user.guild_permissions = Mock(manage_guild=manage_guild)
    item.guild = Mock() if guild else None
    if guild:
        item.guild.id = guild_id
        item.guild.text_channels = []
    item.response = AsyncMock()
    item.edit_original_response = AsyncMock()
    return item


def text_channel(channel_id=55, name="streams", can_post=True, missing=()):
    channel = Mock(spec=discord.TextChannel)
    channel.id = channel_id
    channel.name = name
    channel.mention = f"<#{channel_id}>"
    perms = {"view_channel": True, "send_messages": True, "embed_links": True}
    perms.update(dict.fromkeys(missing, False))
    channel.permissions_for.return_value = Mock(**perms)
    return channel


@pytest.fixture
def use_cases():
    return StreamCommandUseCases(
        configure_channel=Mock(execute=AsyncMock()),
        add_streamer=Mock(execute=AsyncMock()),
        remove_streamer=Mock(execute=AsyncMock()),
        list_streamers=Mock(execute=AsyncMock()),
    )


@pytest.fixture
def handler(use_cases):
    return DiscordStreamsCommandHandler(use_cases)


def reply_text(item) -> str:
    """The text of whichever reply the handler sent (immediate or deferred)."""
    if item.response.send_message.await_args is not None:
        return item.response.send_message.await_args.args[0]
    return item.edit_original_response.await_args.kwargs["content"]


# --------------------------------------------------------------------------- #
# Permission, guild-only and disabled-feature gates
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    "call",
    [
        lambda h, i: h.handle_add(i, "ilra", "en-US"),
        lambda h, i: h.handle_remove(i, "ilra", "en-US"),
        lambda h, i: h.handle_set_channel(i, text_channel(), "en-US"),
    ],
    ids=["add", "remove", "set-channel"],
)
async def test_management_requires_manage_server(handler, use_cases, call):
    item = interaction(manage_guild=False)

    await call(handler, item)

    assert "Manage Server" in reply_text(item)
    assert item.response.send_message.await_args.kwargs["ephemeral"] is True
    use_cases.add_streamer.execute.assert_not_awaited()
    use_cases.remove_streamer.execute.assert_not_awaited()
    use_cases.configure_channel.execute.assert_not_awaited()


@pytest.mark.parametrize(
    "call",
    [
        lambda h, i: h.handle_add(i, "ilra", "pt-BR"),
        lambda h, i: h.handle_remove(i, "ilra", "pt-BR"),
        lambda h, i: h.handle_set_channel(i, None, "pt-BR"),
        lambda h, i: h.handle_list(i, "pt-BR"),
    ],
    ids=["add", "remove", "set-channel", "list"],
)
async def test_commands_outside_a_server_reply_guild_only(handler, call):
    item = interaction(guild=False)

    await call(handler, item)

    assert "servidor" in reply_text(item)


async def test_any_member_can_list(handler, use_cases):
    use_cases.list_streamers.execute.return_value = StreamListing(
        55,
        (
            StreamSubscription(100, "twitch", "111", "ilra", 1, live_message_id=9, live_channel_id=55),
            StreamSubscription(100, "twitch", "222", "other", 1),
        ),
    )
    item = interaction(manage_guild=False)

    await handler.handle_list(item, "en-US")

    embed = item.response.send_message.await_args.kwargs["embed"]
    assert embed.fields[0].value == "<#55>"
    assert "🟢 **ilra** · twitch · live" in embed.description
    assert "⚫ **other** · twitch" in embed.description
    assert item.response.send_message.await_args.kwargs["ephemeral"] is True
    use_cases.list_streamers.execute.assert_awaited_once_with(100)


async def test_list_without_channel_or_streamers(handler, use_cases):
    use_cases.list_streamers.execute.return_value = StreamListing(None, ())
    item = interaction()

    await handler.handle_list(item, "en-US")

    embed = item.response.send_message.await_args.kwargs["embed"]
    assert "set-channel" in embed.fields[0].value
    assert "No streamers registered" in embed.description


async def test_list_failure_replies_with_an_error(handler, use_cases):
    use_cases.list_streamers.execute.side_effect = RuntimeError("db")
    item = interaction()

    await handler.handle_list(item, "en-US")

    assert "Error" in reply_text(item)


@pytest.mark.parametrize(
    "call",
    [
        lambda h, i: h.handle_add(i, "ilra", "en-US"),
        lambda h, i: h.handle_remove(i, "ilra", "en-US"),
        lambda h, i: h.handle_set_channel(i, text_channel(), "en-US"),
        lambda h, i: h.handle_list(i, "en-US"),
    ],
    ids=["add", "remove", "set-channel", "list"],
)
async def test_feature_disabled_replies_not_configured(call):
    item = interaction()

    await call(DiscordStreamsCommandHandler(None), item)

    assert "not configured" in reply_text(item)
    assert item.response.send_message.await_args.kwargs["ephemeral"] is True


# --------------------------------------------------------------------------- #
# set-channel
# --------------------------------------------------------------------------- #


async def test_set_channel_stores_and_confirms(handler, use_cases):
    item = interaction()

    await handler.handle_set_channel(item, text_channel(channel_id=55), "en-US")

    use_cases.configure_channel.execute.assert_awaited_once_with(100, 55)
    assert reply_text(item) == "✅ Live announcements will be posted in <#55>."


async def test_set_channel_rejects_channel_where_bot_cannot_send_and_names_the_permission(handler, use_cases):
    item = interaction()

    await handler.handle_set_channel(item, text_channel(missing=("send_messages", "embed_links")), "en-US")

    text = reply_text(item)
    assert "`send_messages`" in text and "`embed_links`" in text and "`view_channel`" not in text
    use_cases.configure_channel.execute.assert_not_awaited()  # the previous channel is kept


async def test_default_channel_used_when_omitted(handler, use_cases):
    item = interaction()
    item.guild.text_channels = [text_channel(channel_id=1, name="general"), text_channel(channel_id=77, name="streams")]

    await handler.handle_set_channel(item, None, "en-US")

    use_cases.configure_channel.execute.assert_awaited_once_with(100, 77)


async def test_no_default_channel_available(handler, use_cases):
    item = interaction()
    item.guild.text_channels = [text_channel(channel_id=1, name="general")]

    await handler.handle_set_channel(item, None, "en-US")

    assert "Choose a text channel" in reply_text(item)
    use_cases.configure_channel.execute.assert_not_awaited()


async def test_set_channel_rejects_non_text_channels(handler, use_cases):
    item = interaction()

    await handler.handle_set_channel(item, Mock(spec=discord.VoiceChannel), "en-US")

    assert "must be a text channel" in reply_text(item)
    use_cases.configure_channel.execute.assert_not_awaited()


async def test_set_channel_storage_failure_replies_with_an_error(handler, use_cases):
    use_cases.configure_channel.execute.side_effect = OSError("disk")
    item = interaction()

    await handler.handle_set_channel(item, text_channel(), "en-US")

    assert "Error" in reply_text(item)


# --------------------------------------------------------------------------- #
# add / remove
# --------------------------------------------------------------------------- #


async def test_add_registers_and_confirms(handler, use_cases):
    use_cases.add_streamer.execute.return_value = AddStreamerResult(AddStreamerStatus.ADDED, ILRA)
    item = interaction()

    await handler.handle_add(item, "https://twitch.tv/ilra", "en-US")

    use_cases.add_streamer.execute.assert_awaited_once_with(100, 7, "https://twitch.tv/ilra")
    item.response.defer.assert_awaited_once_with(ephemeral=True, thinking=True)
    assert reply_text(item) == "✅ **ilra** (twitch) was registered."


@pytest.mark.parametrize(
    ("result", "expected"),
    [
        (AddStreamerResult(AddStreamerStatus.ALREADY_REGISTERED, ILRA), "already registered"),
        (AddStreamerResult(AddStreamerStatus.LIMIT_REACHED, ILRA, limit=50), "limit of 50"),
        (AddStreamerResult(AddStreamerStatus.NOT_FOUND), "not found"),
        (AddStreamerResult(AddStreamerStatus.UNSUPPORTED_PLATFORM), "not supported yet"),
        (AddStreamerResult(AddStreamerStatus.INVALID_INPUT), "channel name or a URL"),
        (AddStreamerResult(AddStreamerStatus.UNAVAILABLE), "could not reach the platform"),
    ],
)
async def test_add_failure_messages(handler, use_cases, result, expected):
    use_cases.add_streamer.execute.return_value = result
    item = interaction()

    await handler.handle_add(item, "x", "en-US")

    assert expected in reply_text(item)


async def test_add_unexpected_error_is_reported_without_leaking_details(handler, use_cases):
    use_cases.add_streamer.execute.side_effect = RuntimeError("secret detail")
    item = interaction()

    await handler.handle_add(item, "ilra", "en-US")

    assert "secret detail" not in reply_text(item)
    assert "Error" in reply_text(item)


async def test_remove_confirms_and_mentions_deleted_announcement(handler, use_cases):
    use_cases.remove_streamer.execute.return_value = RemoveStreamerResult(
        RemoveStreamerStatus.REMOVED, ILRA, announcement_deleted=True
    )
    item = interaction()

    await handler.handle_remove(item, "twitch:111", "en-US")

    use_cases.remove_streamer.execute.assert_awaited_once_with(100, "twitch", "111")
    assert "announcement was deleted" in reply_text(item)


async def test_remove_without_announcement_and_unknown_streamer(handler, use_cases):
    item = interaction()
    use_cases.remove_streamer.execute.return_value = RemoveStreamerResult(RemoveStreamerStatus.REMOVED, ILRA)
    await handler.handle_remove(item, "twitch:111", "en-US")
    assert reply_text(item) == "✅ **ilra** was removed."

    item = interaction()
    use_cases.remove_streamer.execute.return_value = RemoveStreamerResult(RemoveStreamerStatus.NOT_REGISTERED)
    await handler.handle_remove(item, "twitch:111", "en-US")
    assert "not registered" in reply_text(item)


@pytest.mark.parametrize("typed", ["ilra", "https://twitch.tv/ilra", "twitch:", ":111", ""])
async def test_remove_with_a_typed_value_that_is_not_a_choice_is_not_registered(handler, use_cases, typed):
    item = interaction()

    await handler.handle_remove(item, typed, "en-US")

    assert "not registered" in reply_text(item)
    use_cases.remove_streamer.execute.assert_not_awaited()


async def test_remove_autocomplete_lists_only_this_guilds_registrations(handler, use_cases):
    use_cases.list_streamers.execute.return_value = StreamListing(
        None,
        (
            StreamSubscription(100, "twitch", "111", "Ilra", 1),
            StreamSubscription(100, "twitch", "222", "banned_user", 1),
        ),
    )
    item = interaction(guild_id=100)

    choices = await handler.autocomplete_registrations(item, "")

    use_cases.list_streamers.execute.assert_awaited_once_with(100)
    assert [(c.name, c.value) for c in choices] == [
        ("Ilra (twitch)", "twitch:111"),
        ("banned_user (twitch)", "twitch:222"),
    ]


async def test_remove_autocomplete_filters_by_typed_text_and_caps_at_25(handler, use_cases):
    subs = tuple(StreamSubscription(100, "twitch", str(i), f"streamer{i}", 1) for i in range(40))
    use_cases.list_streamers.execute.return_value = StreamListing(None, subs)
    item = interaction()

    assert len(await handler.autocomplete_registrations(item, "")) == 25
    assert [c.value for c in await handler.autocomplete_registrations(item, "STREAMER7")] == ["twitch:7"]


async def test_remove_autocomplete_is_empty_when_disabled_outside_a_server_or_failing(use_cases):
    assert await DiscordStreamsCommandHandler(None).autocomplete_registrations(interaction(), "") == []
    handler = DiscordStreamsCommandHandler(use_cases)
    assert await handler.autocomplete_registrations(interaction(guild=False), "") == []
    use_cases.list_streamers.execute.side_effect = RuntimeError("db")
    assert await handler.autocomplete_registrations(interaction(), "") == []


def test_remove_streamer_option_is_a_string_with_autocomplete(use_cases):
    group_result = build_real_commands(use_cases).get_command("streams")
    assert isinstance(group_result, app_commands.Group)
    group = cast(Any, group_result)
    remove = next(command for command in group.commands if command.name == "remove")

    (parameter,) = remove.parameters

    assert parameter.type is discord.AppCommandOptionType.string
    assert parameter.autocomplete is True


# --------------------------------------------------------------------------- #
# Registration with the command tree
# --------------------------------------------------------------------------- #


def build_real_commands(stream_use_cases):
    client = discord.Client(intents=discord.Intents.none())
    tree = app_commands.CommandTree(client)
    DiscordCommands(
        tree,
        speak_use_case=Mock(),
        config_use_case=Mock(),
        join_use_case=Mock(),
        leave_use_case=Mock(),
        voice_runtime_availability=Mock(),
        tts_catalog=Mock(),
        stream_use_cases=stream_use_cases,
    )
    return tree


@pytest.mark.parametrize("enabled", [True, False], ids=["with-credentials", "without-credentials"])
def test_streams_group_is_registered_with_and_without_the_feature(use_cases, enabled):
    tree = build_real_commands(use_cases if enabled else None)

    group = tree.get_command("streams")

    assert isinstance(group, app_commands.Group)
    assert sorted(command.name for command in group.commands) == ["add", "list", "remove", "set-channel"]


def test_set_channel_channel_option_is_optional_and_text_only(use_cases):
    group_result = build_real_commands(use_cases).get_command("streams")
    assert isinstance(group_result, app_commands.Group)
    group = cast(Any, group_result)
    set_channel = next(command for command in group.commands if command.name == "set-channel")

    (parameter,) = set_channel.parameters

    assert parameter.required is False
    # discord.TextChannel also covers announcement ("news") channels; voice and categories are excluded.
    assert set(parameter.channel_types) == {discord.ChannelType.text, discord.ChannelType.news}


async def test_streams_commands_are_translated_to_portuguese():
    translator = DiscordCommandTranslator()

    translated = await translator.translate(
        command_text("cmd.streams.add.description"), discord.Locale.brazil_portuguese, Mock()
    )

    assert translated is not None and "streamer" in translated.lower()


def test_streams_messages_exist_in_every_locale():
    catalogs = supported_message_locales()
    stream_keys = {key for key in catalogs["en-US"] if key.startswith("streams.")}

    assert stream_keys
    for locale, messages in catalogs.items():
        assert stream_keys <= set(messages), locale


async def test_command_callbacks_delegate_to_the_handler_with_the_resolved_locale(use_cases):
    tree = build_real_commands(use_cases)
    group = tree.get_command("streams")
    use_cases.list_streamers.execute.return_value = StreamListing(None, ())
    item = interaction()
    item.locale = discord.Locale.brazil_portuguese
    item.guild_locale = discord.Locale.brazil_portuguese

    assert isinstance(group, app_commands.Group)
    list_command = next(command for command in group.commands if command.name == "list")
    await cast(Any, list_command).callback(item)

    embed = item.response.send_message.await_args.kwargs["embed"]
    assert embed.title == "Streamers registrados"


# --------------------------------------------------------------------------- #
# Announcer
# --------------------------------------------------------------------------- #


def stream(**overrides) -> LiveStream:
    values = {
        "platform": "twitch",
        "platform_channel_id": "111",
        "display_name": "ilra_tv",
        "title": "Speedrun night",
        "url": "https://www.twitch.tv/ilra_tv",
        "category": "Celeste",
        "started_at": datetime(2026, 11, 28, 12, 0, tzinfo=UTC),
    }
    values.update(overrides)
    return LiveStream(**values)


class FakeLanguageRepo:
    def __init__(self, guild_language: str | None = None) -> None:
        self.guild_language = guild_language

    def get_guild_language(self, guild_id: int) -> str | None:
        return self.guild_language

    def get_user_language(self, guild_id: int, user_id: int) -> str | None:
        return None

    async def set_user_language(self, guild_id: int, user_id: int, locale: str) -> bool:
        return False

    async def set_guild_language(self, guild_id: int, locale: str) -> bool:
        return False

    async def delete_user_language(self, guild_id: int, user_id: int) -> bool:
        return False

    async def delete_guild_language(self, guild_id: int) -> bool:
        return False


def announcer_for(channel, guild_locale=discord.Locale.american_english, guild_language=None, *, found=True):
    client = Mock()
    client.get_channel.return_value = channel if found else None
    client.fetch_channel = AsyncMock(side_effect=http_error(discord.NotFound, 404) if not found else None)
    client.get_guild.return_value = Mock(preferred_locale=guild_locale)
    use_case = ConfigureInterfaceLanguageUseCase(FakeLanguageRepo(guild_language))
    return DiscordStreamAnnouncer(client, use_case), client


def messageable():
    channel = Mock(spec=discord.TextChannel)
    channel.id = 55
    channel.send = AsyncMock(return_value=Mock(id=900))
    partial = Mock()
    partial.delete = AsyncMock()
    channel.get_partial_message = Mock(return_value=partial)
    return channel, partial


async def test_announcement_embed_has_name_title_category_and_link():
    channel, _ = messageable()
    announcer, _ = announcer_for(channel)

    result = await announcer.post(100, 55, stream())

    assert result.posted and (result.message_id, result.channel_id) == (900, 55)
    embed = channel.send.await_args.kwargs["embed"]
    assert embed.title == "🟢 ilra\\_tv is live!"  # markdown characters in the name are escaped
    assert embed.description == "Speedrun night"
    assert embed.url == "https://www.twitch.tv/ilra_tv"
    assert {field.name: field.value for field in embed.fields} == {
        "Category": "Celeste",
        "Watch": "https://www.twitch.tv/ilra_tv",
    }
    assert channel.send.await_args.kwargs["allowed_mentions"].everyone is False


async def test_announcement_without_category_omits_the_field():
    channel, _ = messageable()
    announcer, _ = announcer_for(channel)

    await announcer.post(100, 55, stream(category=None, started_at=None))

    embed = channel.send.await_args.kwargs["embed"]
    assert [field.name for field in embed.fields] == ["Watch"]


async def test_announcement_uses_portuguese_when_the_server_interface_language_is_pt_br():
    channel, _ = messageable()
    announcer, _ = announcer_for(channel, guild_locale=discord.Locale.american_english, guild_language="pt-BR")

    await announcer.post(100, 55, stream())

    embed = channel.send.await_args.kwargs["embed"]
    assert embed.title == "🟢 ilra\\_tv está ao vivo!"
    assert [field.name for field in embed.fields] == ["Categoria", "Assistir"]


async def test_announcement_falls_back_to_guild_locale_then_english():
    channel, _ = messageable()
    announcer, _ = announcer_for(channel, guild_locale=discord.Locale.brazil_portuguese)
    await announcer.post(100, 55, stream())
    assert channel.send.await_args.kwargs["embed"].title.endswith("está ao vivo!")

    channel, _ = messageable()
    announcer, _ = announcer_for(channel, guild_locale=discord.Locale.japanese)
    await announcer.post(100, 55, stream())
    assert channel.send.await_args.kwargs["embed"].title.endswith("is live!")


async def test_announcement_locale_without_language_use_case_uses_guild_locale():
    channel, _ = messageable()
    client = Mock()
    client.get_channel.return_value = channel
    client.get_guild.return_value = Mock(preferred_locale=discord.Locale.brazil_portuguese)

    await DiscordStreamAnnouncer(client).post(100, 55, stream())

    assert channel.send.await_args.kwargs["embed"].title.endswith("está ao vivo!")


async def test_post_to_deleted_channel_reports_channel_missing():
    announcer, client = announcer_for(None, found=False)

    result = await announcer.post(100, 55, stream())

    assert result.failure is AnnounceFailure.CHANNEL_MISSING and not result.posted
    client.fetch_channel.assert_awaited_once_with(55)


async def test_post_fetches_a_channel_missing_from_the_cache():
    channel, _ = messageable()
    announcer, client = announcer_for(channel)
    client.get_channel.return_value = None
    client.fetch_channel = AsyncMock(return_value=channel)

    assert (await announcer.post(100, 55, stream())).posted


async def test_post_to_a_non_messageable_channel_is_channel_missing():
    announcer, _ = announcer_for(Mock(spec=discord.CategoryChannel))

    assert (await announcer.post(100, 55, stream())).failure is AnnounceFailure.CHANNEL_MISSING


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (http_error(discord.Forbidden, 403), AnnounceFailure.FORBIDDEN),
        (http_error(discord.NotFound, 404), AnnounceFailure.CHANNEL_MISSING),
        (http_error(discord.HTTPException, 500), AnnounceFailure.FAILED),
    ],
)
async def test_post_maps_discord_errors(error, expected):
    channel, _ = messageable()
    channel.send.side_effect = error
    announcer, _ = announcer_for(channel)

    assert (await announcer.post(100, 55, stream())).failure is expected


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (http_error(discord.Forbidden, 403), AnnounceFailure.FORBIDDEN),
        (http_error(discord.HTTPException, 500), AnnounceFailure.FAILED),
    ],
)
async def test_post_maps_channel_lookup_errors(error, expected):
    announcer, client = announcer_for(None, found=False)
    client.fetch_channel = AsyncMock(side_effect=error)

    assert (await announcer.post(100, 55, stream())).failure is expected


async def test_delete_removes_the_message_from_the_given_channel():
    channel, partial = messageable()
    announcer, client = announcer_for(channel)

    outcome = await announcer.delete(55, 900)

    assert outcome is DeleteOutcome.DELETED
    client.get_channel.assert_called_once_with(55)
    channel.get_partial_message.assert_called_once_with(900)
    partial.delete.assert_awaited_once()


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (http_error(discord.NotFound, 404), DeleteOutcome.ALREADY_GONE),
        (http_error(discord.Forbidden, 403), DeleteOutcome.FORBIDDEN),
        (http_error(discord.HTTPException, 500), DeleteOutcome.FAILED),
    ],
)
async def test_delete_maps_discord_errors(error, expected):
    channel, partial = messageable()
    partial.delete.side_effect = error
    announcer, _ = announcer_for(channel)

    assert await announcer.delete(55, 900) is expected


async def test_delete_in_a_deleted_channel_is_already_gone():
    announcer, _ = announcer_for(None, found=False)

    assert await announcer.delete(55, 900) is DeleteOutcome.ALREADY_GONE


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (http_error(discord.Forbidden, 403), DeleteOutcome.FORBIDDEN),
        (http_error(discord.HTTPException, 500), DeleteOutcome.FAILED),
    ],
)
async def test_delete_maps_channel_lookup_errors(error, expected):
    announcer, client = announcer_for(None, found=False)
    client.fetch_channel = AsyncMock(side_effect=error)

    assert await announcer.delete(55, 900) is expected


# --------------------------------------------------------------------------- #
# Third-party text and error logging
# --------------------------------------------------------------------------- #

DSN_ERROR = "could not connect to postgresql://user:hunter2@db.internal/tts"


def assert_logged_class_only(caplog, secret="hunter2"):
    assert secret not in caplog.text
    assert "RuntimeError" in caplog.text
    assert all(record.exc_info is None for record in caplog.records)


async def test_stream_title_markdown_and_links_are_escaped_in_the_announcement():
    channel, _ = messageable()
    announcer, _ = announcer_for(channel)

    await announcer.post(
        100,
        55,
        stream(title="[x](https://evil.example) **hi**", display_name="[a](https://evil.example)", category="*c*"),
    )

    embed = channel.send.await_args.kwargs["embed"]
    assert embed.description == r"\[x](https://evil.example) \*\*hi\*\*"
    assert embed.title == "🟢 \\[a](https://evil.example) is live!"
    assert next(f.value for f in embed.fields if f.name == "Category") == r"\*c\*"


async def test_display_name_is_escaped_in_add_and_remove_replies(handler, use_cases):
    evil = ChannelRef("twitch", "111", "[x](https://evil.example)")
    use_cases.add_streamer.execute.return_value = AddStreamerResult(AddStreamerStatus.ADDED, evil)
    use_cases.remove_streamer.execute.return_value = RemoveStreamerResult(RemoveStreamerStatus.REMOVED, evil)

    added, removed = interaction(), interaction()
    await handler.handle_add(added, "x", "en-US")
    await handler.handle_remove(removed, "twitch:111", "en-US")

    assert r"\[x](https://evil.example)" in reply_text(added)
    assert r"\[x](https://evil.example)" in reply_text(removed)


async def test_command_failure_logs_only_the_exception_class(handler, use_cases, caplog):
    use_cases.add_streamer.execute.side_effect = RuntimeError(DSN_ERROR)

    with caplog.at_level("ERROR"):
        await handler.handle_add(interaction(), "ilra", "en-US")

    assert_logged_class_only(caplog)


async def test_autocomplete_and_list_failures_log_only_the_exception_class(handler, use_cases, caplog):
    use_cases.list_streamers.execute.side_effect = RuntimeError(DSN_ERROR)

    with caplog.at_level("ERROR"):
        assert await handler.autocomplete_registrations(interaction(), "") == []
        await handler.handle_list(interaction(), "en-US")

    assert_logged_class_only(caplog)
