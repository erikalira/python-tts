import asyncio
from dataclasses import replace
from unittest.mock import AsyncMock, Mock

import pytest
from aiohttp import web

from src.application.community_voices import CommunityVoice
from src.application.dto import SPEAK_RESULT_QUEUED, SpeakTextResult
from src.application.use_cases import GetCurrentVoiceContextUseCase, SpeakTextUseCase
from src.desktop.config.desktop_config import DesktopAppConfig
from src.desktop.services.discord_bot_client import HttpDiscordBotClient
from src.infrastructure.http.server import HTTPServer
from src.infrastructure.rate_limiting import InMemoryRateLimiter
from src.presentation.http_controllers import SpeakController, VoiceContextController, VoiceSearchController


@pytest.mark.asyncio
async def test_desktop_voice_context_check_authenticates_against_a_local_bot(mock_channel_repository):
    controller = VoiceContextController(
        GetCurrentVoiceContextUseCase(mock_channel_repository),
        rate_limiter=InMemoryRateLimiter(),
        rate_limit_max_requests=8,
        rate_limit_window_seconds=10,
        auth_token="e2e-token",
    )
    http_server = HTTPServer(
        speak_handler=AsyncMock(), voice_context_handler=controller.handle, voices_handler=AsyncMock(), port=0
    )
    runner = web.AppRunner(http_server._build_app())
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)

    try:
        await site.start()
        port = site._server.sockets[0].getsockname()[1]

        config = DesktopAppConfig.create_default()
        config.discord.bot_url = f"http://127.0.0.1:{port}"
        config.discord.member_id = "345678"
        config.discord.speak_token = "e2e-token"
        accepted = await asyncio.to_thread(HttpDiscordBotClient(config).fetch_voice_context)

        config.discord.speak_token = "stale-token"
        rejected = await asyncio.to_thread(HttpDiscordBotClient(config).fetch_voice_context)

        assert accepted.success is True
        assert accepted.message == "Detected channel: Mock Guild / Mock Voice"
        assert rejected.success is False
        assert "rejected the speak token" in rejected.message
    finally:
        await runner.cleanup()


@pytest.mark.asyncio
async def test_desktop_voice_search_against_a_local_bot():
    voice = CommunityVoice(
        reference_id="0123456789abcdef0123456789abcdef", title="Narrator", languages=("en",), use_count=3
    )
    directory = Mock()
    directory.is_available = True
    directory.search = AsyncMock(return_value=[voice])
    controller = VoiceSearchController(directory, auth_token="e2e-token")
    http_server = HTTPServer(
        speak_handler=AsyncMock(), voice_context_handler=AsyncMock(), voices_handler=controller.handle, port=0
    )
    runner = web.AppRunner(http_server._build_app())
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)

    try:
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        config = DesktopAppConfig.create_default()
        config.discord.bot_url = f"http://127.0.0.1:{port}"
        config.discord.speak_token = "e2e-token"
        client = HttpDiscordBotClient(config)

        found = await asyncio.to_thread(client.search_voices, "narrator voz ção", language="pt-BR")
        config.discord.speak_token = "stale-token"
        rejected = await asyncio.to_thread(client.search_voices, "narrator", language="pt-BR")

        assert found.success is True
        assert [(item.reference_id, item.title) for item in found.voices] == [(voice.reference_id, "Narrator")]
        directory.search.assert_awaited_once_with("narrator voz ção", language=None, limit=25)
        assert rejected.success is False
        assert "rejected the token" in rejected.message
    finally:
        await runner.cleanup()


@pytest.mark.asyncio
async def test_desktop_client_posts_speak_request_to_bot_http_endpoint():
    use_case = Mock(spec=SpeakTextUseCase)
    use_case.execute = AsyncMock(
        return_value=SpeakTextResult(
            success=True,
            code=SPEAK_RESULT_QUEUED,
            queued=True,
            position=0,
            queue_size=1,
        )
    )
    controller = SpeakController(use_case, auth_token="e2e-token", max_text_length=500)
    http_server = HTTPServer(
        speak_handler=controller.handle,
        voice_context_handler=AsyncMock(return_value=web.json_response({"success": True, "code": "ok"})),
        voices_handler=AsyncMock(),
        port=0,
    )
    app = http_server._build_app()
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "127.0.0.1", 0)

    try:
        await site.start()
        socket = site._server.sockets[0]
        port = socket.getsockname()[1]

        config = DesktopAppConfig.create_default()
        config.discord.bot_url = f"http://127.0.0.1:{port}"
        config.discord.member_id = "123"
        config.discord.speak_token = "e2e-token"
        config.tts = replace(
            config.tts, engine="edge-tts", language="pt-BR", voice_id="pt-BR-FranciscaNeural", rate=210
        )

        client = HttpDiscordBotClient(config)
        accepted = await asyncio.to_thread(client.send_text, "hello from desktop")

        assert accepted is True
        assert client.get_last_error_message() is None
        use_case.execute.assert_awaited_once()
        speak_input = use_case.execute.await_args.args[0]
        assert speak_input.text == "hello from desktop"
        assert speak_input.member_id == 123
        assert speak_input.config_override is not None
        assert speak_input.config_override.engine == "edge-tts"
    finally:
        await runner.cleanup()
