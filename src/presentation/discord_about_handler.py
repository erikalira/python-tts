"""The `/about` command response."""

from __future__ import annotations

import platform

import discord

from src.application.voice_runtime import VoiceRuntimeStatus
from src.presentation.discord_i18n import DiscordMessageCatalog


class DiscordAboutCommandHandler:
    """Build and send the `/about` response."""

    def __init__(self) -> None:
        self._messages = DiscordMessageCatalog()

    async def handle(
        self,
        interaction: discord.Interaction,
        runtime_status: VoiceRuntimeStatus,
        locale: str,
    ) -> None:
        from src.__version__ import __author__, __description__, __version__

        embed = discord.Embed(
            title=self._messages.text("about.title", locale),
            description=__description__,
            color=discord.Color.blue(),
        )
        embed.add_field(name=self._messages.text("about.version", locale), value=f"`{__version__}`", inline=True)
        embed.add_field(name=self._messages.text("about.author", locale), value=__author__, inline=True)
        embed.add_field(
            name="FFmpeg",
            value=self._messages.text(
                "about.available" if runtime_status.ffmpeg_available else "about.not_found", locale
            ),
            inline=True,
        )
        embed.add_field(
            name="PyNaCl",
            value=self._messages.text(
                "about.installed" if runtime_status.pynacl_installed else "about.not_installed", locale
            ),
            inline=True,
        )
        embed.add_field(
            name="davey",
            value=self._messages.text(
                "about.installed" if runtime_status.davey_installed else "about.not_installed", locale
            ),
            inline=True,
        )
        embed.add_field(
            name=self._messages.text("about.commands", locale),
            value=self._messages.text("about.commands.value", locale),
            inline=False,
        )
        embed.set_footer(
            text=self._messages.text("about.footer", locale, system=platform.system(), release=platform.release())
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)
