"""Discord permission checks shared by command handlers."""

from __future__ import annotations

import discord


def can_manage_guild(interaction: discord.Interaction) -> bool:
    """Return whether the caller may change server-wide settings.

    Denies by default: a DM user is a ``discord.User``, which has no
    ``guild_permissions``.
    """
    permissions = getattr(getattr(interaction, "user", None), "guild_permissions", None)
    return bool(getattr(permissions, "manage_guild", False))
