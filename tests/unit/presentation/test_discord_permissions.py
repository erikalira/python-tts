"""Who may manage guild-wide settings."""

from types import SimpleNamespace

import discord
import pytest

from src.presentation.discord_permissions import can_manage_guild


def _member(manage_guild: bool) -> SimpleNamespace:
    return SimpleNamespace(guild_permissions=discord.Permissions(manage_guild=manage_guild))


CASES = {
    "manager": (SimpleNamespace(user=_member(True)), True),
    "member_without_permission": (SimpleNamespace(user=_member(False)), False),
    "direct_message_user": (SimpleNamespace(user=SimpleNamespace(id=1)), False),
    "no_user": (SimpleNamespace(user=None), False),
    "no_user_attribute": (SimpleNamespace(), False),
    "permissions_none": (SimpleNamespace(user=SimpleNamespace(guild_permissions=None)), False),
}


@pytest.mark.parametrize(("interaction", "allowed"), CASES.values(), ids=CASES.keys())
def test_manage_guild_permission(interaction, allowed):
    assert can_manage_guild(interaction) is allowed
