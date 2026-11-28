"""Tests for stream-notification use cases, input parsing and the poll cycle."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import replace
from typing import cast

import pytest

from src.application.stream_notifications import (
    AddStreamer,
    AddStreamerStatus,
    AnnounceFailure,
    AnnounceResult,
    ChannelLookup,
    ChannelRef,
    ConfigureStreamsChannel,
    DeleteOutcome,
    ListStreamers,
    LiveStream,
    ParseStatus,
    PollStreamsOnce,
    RemoveStreamer,
    RemoveStreamerStatus,
    StatusBatch,
    StreamNotificationRepository,
    StreamSubscription,
    parse_streamer_input,
)

ILRA = ChannelRef("twitch", "111", "ilra")


def live(display_name: str = "ilra", channel_id: str = "111") -> LiveStream:
    return LiveStream(
        platform="twitch",
        platform_channel_id=channel_id,
        display_name=display_name,
        title="Playing games",
        url=f"https://www.twitch.tv/{display_name}",
        category="Just Chatting",
    )


class FakeRepo:
    def __init__(self) -> None:
        self.channels: dict[int, int] = {}
        self.subs: dict[tuple[int, str, str], StreamSubscription] = {}
        self.fail_record_announced = False

    async def get_announcement_channel(self, guild_id):
        return self.channels.get(guild_id)

    async def set_announcement_channel(self, guild_id, channel_id):
        self.channels[guild_id] = channel_id

    async def add_subscription(self, subscription):
        key = (subscription.guild_id, subscription.platform, subscription.platform_channel_id)
        if key in self.subs:
            return False
        self.subs[key] = subscription
        return True

    async def remove_subscription(self, guild_id, platform, platform_channel_id):
        return self.subs.pop((guild_id, platform, platform_channel_id), None)

    async def list_subscriptions(self, guild_id):
        return [sub for sub in self.subs.values() if sub.guild_id == guild_id]

    async def list_all_subscriptions(self):
        grouped = defaultdict(list)
        for sub in self.subs.values():
            grouped[(sub.platform, sub.platform_channel_id)].append(sub)
        return dict(grouped)

    def _update(self, guild_id, platform, channel_id, **changes):
        key = (guild_id, platform, channel_id)
        if key not in self.subs:
            return False
        self.subs[key] = replace(self.subs[key], **changes)
        return True

    async def record_announced(self, guild_id, platform, channel_id, live_channel_id, live_message_id, display_name):
        if self.fail_record_announced:
            raise RuntimeError("disk full")
        return self._update(
            guild_id,
            platform,
            channel_id,
            live_channel_id=live_channel_id,
            live_message_id=live_message_id,
            display_name=display_name,
            offline_misses=0,
        )

    async def record_live_seen(self, guild_id, platform, channel_id, display_name):
        return self._update(guild_id, platform, channel_id, display_name=display_name, offline_misses=0)

    async def record_offline_miss(self, guild_id, platform, channel_id):
        sub = self.subs.get((guild_id, platform, channel_id))
        if sub is None:
            return None
        self._update(guild_id, platform, channel_id, offline_misses=sub.offline_misses + 1)
        return sub.offline_misses + 1

    async def clear_live(self, guild_id, platform, channel_id):
        return self._update(
            guild_id, platform, channel_id, live_channel_id=None, live_message_id=None, offline_misses=0
        )


class FakeProvider:
    platform = "twitch"

    def __init__(self) -> None:
        self.channels: dict[str, ChannelRef] = {"ilra": ILRA}
        self.lookup_override: ChannelLookup | None = None
        self.batch: StatusBatch = StatusBatch.ok({})
        self.raise_on_status = False
        self.status_calls: list[list[str]] = []

    async def resolve_channel(self, raw):
        if self.lookup_override is not None:
            return self.lookup_override
        ref = self.channels.get(raw.lower())
        return ChannelLookup.found(ref) if ref else ChannelLookup.not_found()

    async def live_status(self, platform_channel_ids: Sequence[str]):
        self.status_calls.append(list(platform_channel_ids))
        if self.raise_on_status:
            raise RuntimeError("boom")
        return self.batch


class FakeAnnouncer:
    def __init__(self) -> None:
        self.posts: list[tuple[int, int, LiveStream]] = []
        self.deletes: list[tuple[int, int]] = []
        self.next_message_id = 1000
        self.post_failure: dict[int, AnnounceFailure] = {}
        self.delete_outcome = DeleteOutcome.DELETED
        self.channel_override: int | None = None

    async def post(self, guild_id, announcement_channel_id, stream):
        failure = self.post_failure.get(guild_id)
        if failure is not None:
            return AnnounceResult(failure=failure)
        self.posts.append((guild_id, announcement_channel_id, stream))
        self.next_message_id += 1
        return AnnounceResult(
            message_id=self.next_message_id, channel_id=self.channel_override or announcement_channel_id
        )

    async def delete(self, channel_id, message_id):
        self.deletes.append((channel_id, message_id))
        return self.delete_outcome


@pytest.fixture
def repo():
    return FakeRepo()


@pytest.fixture
def provider():
    return FakeProvider()


@pytest.fixture
def announcer():
    return FakeAnnouncer()


# --------------------------------------------------------------------------- #
# 1.2 Input normalization
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("raw", "platform", "name"),
    [
        ("ilra", "twitch", "ilra"),
        ("  ilra  ", "twitch", "ilra"),
        ("@ilra", "twitch", "ilra"),
        ("https://twitch.tv/ilra", "twitch", "ilra"),
        ("https://www.twitch.tv/ilra", "twitch", "ilra"),
        ("https://m.twitch.tv/ilra", "twitch", "ilra"),
        ("http://TWITCH.TV/Ilra/", "twitch", "Ilra"),
        ("twitch.tv/ilra", "twitch", "ilra"),
        ("https://www.twitch.tv/ilra?sr=a#top", "twitch", "ilra"),
        ("https://kick.com/someone", "kick", "someone"),
        ("https://www.youtube.com/@someone", "youtube", "@someone"),
        # The path reaches the (unsupported) platform intact instead of being cut to "channel".
        ("https://www.youtube.com/channel/UCabc123", "youtube", "channel/UCabc123"),
        ("https://www.twitch.tv/ilra/videos", "twitch", "ilra/videos"),
    ],
)
def test_parse_streamer_input_accepts(raw, platform, name):
    parsed = parse_streamer_input(raw)

    assert parsed.status is ParseStatus.OK
    assert (parsed.platform, parsed.name) == (platform, name)


@pytest.mark.parametrize(
    "raw",
    ["", "   ", "two words", "https://example.com/ilra", "https://twitch.tv/", "https://twitch.tv", "ilra!", "a/b"],
)
def test_parse_streamer_input_rejects_garbage(raw):
    assert parse_streamer_input(raw).status is ParseStatus.INVALID


# --------------------------------------------------------------------------- #
# 1.3 Management use cases
# --------------------------------------------------------------------------- #


async def test_configure_channel_stores_it(repo):
    await ConfigureStreamsChannel(repo).execute(1, 55)

    assert repo.channels == {1: 55}


async def test_add_by_name_and_by_url_register_the_same_streamer(repo, provider):
    use_case = AddStreamer(repo, {"twitch": provider})

    first = await use_case.execute(1, 9, "ilra")
    second = await use_case.execute(1, 9, "https://twitch.tv/ilra")

    assert first.status is AddStreamerStatus.ADDED
    assert first.ref == ILRA
    assert second.status is AddStreamerStatus.ALREADY_REGISTERED
    assert len(repo.subs) == 1
    stored = repo.subs[(1, "twitch", "111")]
    assert (stored.display_name, stored.added_by) == ("ilra", 9)


async def test_add_unknown_channel_stores_nothing(repo, provider):
    result = await AddStreamer(repo, {"twitch": provider}).execute(1, 9, "ghost")

    assert result.status is AddStreamerStatus.NOT_FOUND
    assert repo.subs == {}


async def test_add_unsupported_platform_stores_nothing(repo, provider):
    result = await AddStreamer(repo, {"twitch": provider}).execute(1, 9, "https://kick.com/someone")

    assert result.status is AddStreamerStatus.UNSUPPORTED_PLATFORM
    assert repo.subs == {}


async def test_add_garbage_is_invalid(repo, provider):
    result = await AddStreamer(repo, {"twitch": provider}).execute(1, 9, "not a streamer")

    assert result.status is AddStreamerStatus.INVALID_INPUT


async def test_add_when_provider_unavailable_stores_nothing(repo, provider):
    provider.lookup_override = ChannelLookup.unavailable()

    result = await AddStreamer(repo, {"twitch": provider}).execute(1, 9, "ilra")

    assert result.status is AddStreamerStatus.UNAVAILABLE
    assert repo.subs == {}


async def test_add_respects_the_per_guild_cap(repo, provider):
    provider.channels["other"] = ChannelRef("twitch", "222", "other")
    use_case = AddStreamer(repo, {"twitch": provider}, max_subscriptions_per_guild=1)

    await use_case.execute(1, 9, "ilra")
    capped = await use_case.execute(1, 9, "other")
    other_guild = await use_case.execute(2, 9, "other")

    assert capped.status is AddStreamerStatus.LIMIT_REACHED
    assert capped.limit == 1
    assert (1, "twitch", "222") not in repo.subs
    assert other_guild.status is AddStreamerStatus.ADDED


async def test_concurrent_adds_cannot_exceed_the_per_guild_cap(provider):
    class YieldingRepo(FakeRepo):
        # Suspend between the count read and the insert, as real storage does.
        async def list_subscriptions(self, guild_id):
            result = await super().list_subscriptions(guild_id)
            await asyncio.sleep(0)
            return result

    repo = YieldingRepo()
    provider.channels["other"] = ChannelRef("twitch", "222", "other")
    use_case = AddStreamer(
        cast(StreamNotificationRepository, repo), {"twitch": provider}, max_subscriptions_per_guild=1
    )

    results = await asyncio.gather(use_case.execute(1, 9, "ilra"), use_case.execute(1, 9, "other"))

    assert sorted(r.status for r in results) == sorted([AddStreamerStatus.ADDED, AddStreamerStatus.LIMIT_REACHED])
    assert len(repo.subs) == 1


async def test_add_reports_already_registered_when_the_store_loses_a_race(provider):
    class RacingRepo(FakeRepo):
        async def add_subscription(self, subscription):
            return False

    result = await AddStreamer(cast(StreamNotificationRepository, RacingRepo()), {"twitch": provider}).execute(
        1, 9, "ilra"
    )

    assert result.status is AddStreamerStatus.ALREADY_REGISTERED


async def test_remove_live_streamer_deletes_the_announcement_from_its_channel(repo, provider, announcer):
    repo.subs[(1, "twitch", "111")] = StreamSubscription(
        1, "twitch", "111", "stale_name", 9, live_message_id=77, live_channel_id=500
    )

    result = await RemoveStreamer(repo, announcer).execute(1, "twitch", "111")

    assert result.status is RemoveStreamerStatus.REMOVED
    assert result.announcement_deleted is True
    assert announcer.deletes == [(500, 77)]
    assert repo.subs == {}


async def test_remove_renamed_streamer_by_stored_identity(repo, announcer):
    # The stored name is stale after an offline rename; the identity still matches.
    repo.subs[(1, "twitch", "111")] = StreamSubscription(1, "twitch", "111", "old_name", 9)

    result = await RemoveStreamer(repo, announcer).execute(1, "twitch", "111")

    assert result.status is RemoveStreamerStatus.REMOVED
    assert result.ref is not None
    assert result.ref.display_name == "old_name"
    assert announcer.deletes == []


async def test_remove_channel_that_no_longer_exists_on_the_platform(repo, announcer):
    # No provider is involved at all: a banned or deleted channel cannot be resolved, yet is removable.
    repo.subs[(1, "twitch", "999")] = StreamSubscription(1, "twitch", "999", "banned_user", 9)

    result = await RemoveStreamer(repo, announcer).execute(1, "twitch", "999")

    assert result.status is RemoveStreamerStatus.REMOVED
    assert repo.subs == {}


async def test_remove_unregistered_streamer(repo, announcer):
    repo.subs[(2, "twitch", "111")] = StreamSubscription(2, "twitch", "111", "ilra", 9)  # another server's

    result = await RemoveStreamer(repo, announcer).execute(1, "twitch", "111")

    assert result.status is RemoveStreamerStatus.NOT_REGISTERED
    assert (2, "twitch", "111") in repo.subs


async def test_remove_keeps_the_removal_when_announcement_delete_fails(repo, provider, announcer):
    announcer.delete_outcome = DeleteOutcome.FORBIDDEN
    repo.subs[(1, "twitch", "111")] = StreamSubscription(
        1, "twitch", "111", "ilra", 9, live_message_id=77, live_channel_id=500
    )

    result = await RemoveStreamer(repo, announcer).execute(1, "twitch", "111")

    assert result.status is RemoveStreamerStatus.REMOVED
    assert result.announcement_deleted is False
    assert repo.subs == {}


async def test_list_shows_channel_registrations_and_live_state(repo):
    repo.channels[1] = 55
    repo.subs[(1, "twitch", "111")] = StreamSubscription(
        1, "twitch", "111", "ilra", 9, live_message_id=77, live_channel_id=500
    )
    repo.subs[(1, "twitch", "222")] = StreamSubscription(1, "twitch", "222", "Bravo", 9)
    repo.subs[(2, "twitch", "333")] = StreamSubscription(2, "twitch", "333", "elsewhere", 9)

    listing = await ListStreamers(repo).execute(1)

    assert listing.announcement_channel_id == 55
    assert [(s.display_name, s.is_announced) for s in listing.subscriptions] == [("Bravo", False), ("ilra", True)]


async def test_list_without_channel(repo):
    listing = await ListStreamers(repo).execute(1)

    assert listing.announcement_channel_id is None
    assert listing.subscriptions == ()


# --------------------------------------------------------------------------- #
# 1.4 PollStreamsOnce
# --------------------------------------------------------------------------- #


def subscribe(repo, guild_id=1, channel_id="111", name="ilra", **extra):
    repo.subs[(guild_id, "twitch", channel_id)] = StreamSubscription(guild_id, "twitch", channel_id, name, 9, **extra)


def poller(repo, provider, announcer, **kwargs):
    return PollStreamsOnce(repo, {"twitch": provider}, announcer, **kwargs)


async def test_going_live_posts_one_announcement_and_persists_state(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo)
    provider.batch = StatusBatch.ok({"111": live()})

    summary = await poller(repo, provider, announcer).execute()

    assert len(announcer.posts) == 1
    guild_id, channel_id, stream = announcer.posts[0]
    assert (guild_id, channel_id) == (1, 55)
    assert (stream.title, stream.category, stream.url) == (
        "Playing games",
        "Just Chatting",
        "https://www.twitch.tv/ilra",
    )
    stored = repo.subs[(1, "twitch", "111")]
    assert stored.is_announced
    assert (stored.live_channel_id, stored.live_message_id) == (55, 1001)
    assert summary.announced == 1


async def test_still_live_on_later_checks_does_not_repost(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo)
    provider.batch = StatusBatch.ok({"111": live()})
    checker = poller(repo, provider, announcer)

    await checker.execute()
    await checker.execute()
    await checker.execute()

    assert len(announcer.posts) == 1


async def test_same_streamer_in_two_guilds_is_queried_once_and_announced_twice(repo, provider, announcer):
    repo.channels.update({1: 55, 2: 66})
    subscribe(repo, guild_id=1)
    subscribe(repo, guild_id=2)
    provider.batch = StatusBatch.ok({"111": live()})

    await poller(repo, provider, announcer).execute()

    assert provider.status_calls == [["111"]]
    assert sorted((g, c) for g, c, _ in announcer.posts) == [(1, 55), (2, 66)]


async def test_no_channel_configured_posts_nothing(repo, provider, announcer):
    subscribe(repo)
    provider.batch = StatusBatch.ok({"111": live()})

    await poller(repo, provider, announcer).execute()

    assert announcer.posts == []
    assert not repo.subs[(1, "twitch", "111")].is_announced


async def test_deleted_announcement_channel_does_not_block_other_guilds(repo, provider, announcer):
    repo.channels.update({1: 55, 2: 66})
    subscribe(repo, guild_id=1)
    subscribe(repo, guild_id=2)
    announcer.post_failure[1] = AnnounceFailure.CHANNEL_MISSING
    provider.batch = StatusBatch.ok({"111": live()})

    await poller(repo, provider, announcer).execute()

    assert [g for g, _, _ in announcer.posts] == [2]
    assert not repo.subs[(1, "twitch", "111")].is_announced
    assert repo.subs[(2, "twitch", "111")].is_announced


async def test_forbidden_post_keeps_state_clear_so_it_retries(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo)
    announcer.post_failure[1] = AnnounceFailure.FORBIDDEN
    provider.batch = StatusBatch.ok({"111": live()})
    checker = poller(repo, provider, announcer)

    await checker.execute()
    assert not repo.subs[(1, "twitch", "111")].is_announced
    announcer.post_failure.clear()
    await checker.execute()

    assert len(announcer.posts) == 1
    assert repo.subs[(1, "twitch", "111")].is_announced


async def test_offline_twice_in_a_row_deletes_the_announcement(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55)
    provider.batch = StatusBatch.ok({"111": None})
    checker = poller(repo, provider, announcer)

    await checker.execute()
    assert announcer.deletes == []
    summary = await checker.execute()

    assert announcer.deletes == [(55, 77)]
    stored = repo.subs[(1, "twitch", "111")]
    assert not stored.is_announced
    assert stored.offline_misses == 0
    assert summary.deleted == 1


async def test_short_drop_keeps_the_announcement_without_repost(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55)
    checker = poller(repo, provider, announcer)

    provider.batch = StatusBatch.ok({"111": None})
    await checker.execute()
    provider.batch = StatusBatch.ok({"111": live()})
    await checker.execute()
    provider.batch = StatusBatch.ok({"111": None})
    await checker.execute()  # the counter restarted: still only one miss

    assert announcer.deletes == []
    assert announcer.posts == []
    assert repo.subs[(1, "twitch", "111")].live_message_id == 77
    assert repo.subs[(1, "twitch", "111")].offline_misses == 1


async def test_failed_batch_changes_nothing_and_counts_no_miss(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    provider.batch = StatusBatch.failure("http 503")

    summary = await poller(repo, provider, announcer).execute()

    stored = repo.subs[(1, "twitch", "111")]
    assert (stored.live_message_id, stored.offline_misses) == (77, 1)
    assert announcer.deletes == []
    assert summary.platforms_failed == 1


async def test_provider_exception_is_contained(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55)
    provider.raise_on_status = True

    summary = await poller(repo, provider, announcer).execute()

    assert summary.platforms_failed == 1
    assert announcer.deletes == []


async def test_failed_platform_does_not_affect_other_platforms(repo, announcer):
    repo.channels[1] = 55
    repo.subs[(1, "twitch", "111")] = StreamSubscription(
        1, "twitch", "111", "ilra", 9, live_message_id=77, live_channel_id=55
    )
    repo.subs[(1, "other", "abc")] = StreamSubscription(1, "other", "abc", "someone", 9)
    broken = FakeProvider()
    broken.batch = StatusBatch.failure("down")
    healthy = FakeProvider()
    healthy.platform = "other"
    healthy.batch = StatusBatch.ok({"abc": LiveStream("other", "abc", "someone", "t", "https://x/someone")})

    await PollStreamsOnce(repo, {"twitch": broken, "other": healthy}, announcer).execute()

    assert repo.subs[(1, "twitch", "111")].live_message_id == 77
    assert repo.subs[(1, "other", "abc")].is_announced


async def test_missing_key_in_successful_batch_means_unknown_no_change(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    provider.batch = StatusBatch.ok({})  # "111" absent: unknown, not offline

    await poller(repo, provider, announcer).execute()

    stored = repo.subs[(1, "twitch", "111")]
    assert (stored.live_message_id, stored.offline_misses) == (77, 1)
    assert announcer.deletes == []


async def test_restart_while_live_does_not_duplicate(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55)
    provider.batch = StatusBatch.ok({"111": live()})

    # A new PollStreamsOnce instance stands for a restarted process.
    await poller(repo, provider, announcer).execute()

    assert announcer.posts == []


async def test_stream_ended_while_down_is_deleted_after_two_checks(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55)
    provider.batch = StatusBatch.ok({"111": None})

    await poller(repo, provider, announcer).execute()
    await poller(repo, provider, announcer).execute()

    assert announcer.deletes == [(55, 77)]


async def test_moderator_deleted_message_clears_state_without_error(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    announcer.delete_outcome = DeleteOutcome.ALREADY_GONE
    provider.batch = StatusBatch.ok({"111": None})

    summary = await poller(repo, provider, announcer).execute()

    assert not repo.subs[(1, "twitch", "111")].is_announced
    assert summary.errors == 0


async def test_forbidden_delete_forgets_the_announcement(repo, provider, announcer):
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    announcer.delete_outcome = DeleteOutcome.FORBIDDEN
    provider.batch = StatusBatch.ok({"111": None})

    await poller(repo, provider, announcer).execute()

    assert not repo.subs[(1, "twitch", "111")].is_announced


async def test_transient_delete_failure_keeps_state_for_retry(repo, provider, announcer):
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    announcer.delete_outcome = DeleteOutcome.FAILED
    provider.batch = StatusBatch.ok({"111": None})
    checker = poller(repo, provider, announcer)

    await checker.execute()
    assert repo.subs[(1, "twitch", "111")].is_announced
    announcer.delete_outcome = DeleteOutcome.DELETED
    await checker.execute()

    assert not repo.subs[(1, "twitch", "111")].is_announced


async def test_deletion_targets_the_channel_where_it_was_posted(repo, provider, announcer):
    repo.channels[1] = 999  # admin changed the channel during the stream
    subscribe(repo, live_message_id=77, live_channel_id=55, offline_misses=1)
    provider.batch = StatusBatch.ok({"111": None})

    await poller(repo, provider, announcer).execute()

    assert announcer.deletes == [(55, 77)]


async def test_renamed_channel_is_announced_with_the_new_name_and_stored(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo, name="ilra")
    provider.batch = StatusBatch.ok({"111": live(display_name="ilra_tv")})

    await poller(repo, provider, announcer).execute()

    assert announcer.posts[0][2].display_name == "ilra_tv"
    assert repo.subs[(1, "twitch", "111")].display_name == "ilra_tv"


async def test_rename_while_announced_refreshes_the_stored_name(repo, provider, announcer):
    subscribe(repo, name="ilra", live_message_id=77, live_channel_id=55)
    provider.batch = StatusBatch.ok({"111": live(display_name="ilra_tv")})

    await poller(repo, provider, announcer).execute()

    assert repo.subs[(1, "twitch", "111")].display_name == "ilra_tv"
    assert announcer.posts == []


async def test_one_failing_subscription_does_not_abort_the_cycle(repo, provider, announcer):
    repo.channels.update({1: 55, 2: 66})
    subscribe(repo, guild_id=1)
    subscribe(repo, guild_id=2)
    provider.batch = StatusBatch.ok({"111": live()})
    original = repo.get_announcement_channel

    async def flaky(guild_id):
        if guild_id == 1:
            raise RuntimeError("storage hiccup")
        return await original(guild_id)

    repo.get_announcement_channel = flaky

    summary = await poller(repo, provider, announcer).execute()

    assert summary.errors == 1
    assert [g for g, _, _ in announcer.posts] == [2]


async def test_remove_during_post_does_not_recreate_registration_and_deletes_orphan(repo, provider, announcer):
    repo.channels[1] = 55
    subscribe(repo)
    provider.batch = StatusBatch.ok({"111": live()})
    original_post = announcer.post

    async def post_then_admin_removes(guild_id, channel_id, stream):
        result = await original_post(guild_id, channel_id, stream)
        repo.subs.pop((1, "twitch", "111"))  # /streams remove lands mid-flight
        return result

    announcer.post = post_then_admin_removes

    await poller(repo, provider, announcer).execute()

    assert repo.subs == {}
    assert announcer.deletes == [(55, 1001)]


async def test_persist_failure_after_post_is_isolated_and_reported(repo, provider, announcer, caplog):
    repo.channels[1] = 55
    subscribe(repo)
    repo.fail_record_announced = True
    provider.batch = StatusBatch.ok({"111": live()})

    with caplog.at_level("ERROR"):
        summary = await poller(repo, provider, announcer).execute()

    assert summary.errors == 1
    assert any("could not persist" in record.getMessage() for record in caplog.records)


async def test_repeated_post_failure_logs_a_warning_once(repo, provider, announcer, caplog):
    repo.channels[1] = 55
    subscribe(repo)
    announcer.post_failure[1] = AnnounceFailure.CHANNEL_MISSING
    provider.batch = StatusBatch.ok({"111": live()})
    checker = poller(repo, provider, announcer)

    with caplog.at_level("WARNING"):
        await checker.execute()
        await checker.execute()

    warnings = [r for r in caplog.records if "Could not post announcement" in r.getMessage()]
    assert len(warnings) == 1


async def test_platform_without_provider_is_skipped(repo, announcer):
    repo.subs[(1, "kick", "x")] = StreamSubscription(1, "kick", "x", "someone", 9)

    summary = await PollStreamsOnce(repo, {}, announcer).execute()

    assert summary.errors == 0
    assert summary.channels_checked == 0
