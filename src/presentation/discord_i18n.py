"""Discord-facing internationalization helpers."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import discord
from discord import app_commands

SUPPORTED_LOCALES = ("pt-BR", "en-US")
DEFAULT_LOCALE = "en-US"


_MESSAGES: dict[str, dict[str, str]] = {
    "pt-BR": {
        "voice.runtime_unavailable": "❌ O recurso de voz do bot está indisponível no momento. Tente novamente mais tarde.",
        "bot.inactive": (
            "❌ **Bot está desligando ou inativo!**\n\nTente novamente em alguns instantes ou avise um administrador."
        ),
        "bot.inactive.short": "❌ Bot está inativo ou desligando.",
        "error.unexpected": "❌ Erro inesperado",
        "error.guild_only": "❌ Este comando só pode ser usado em um servidor.",
        "error.invalid_voice": "❌ Voz inválida ou indisponível.",
        "error.load_voice_config": "❌ Não foi possível carregar a configuração atual da voz.",
        "config.update_error": "❌ Erro ao atualizar sua configuração",
        "config.reset_error": "❌ Erro ao resetar sua configuração",
        "config.title.current": "Sua Configuração de Voz",
        "config.description.current": "Configurações pessoais em {guild_name}",
        "config.title.updated": "✅ Configuração Atualizada",
        "config.description.updated": "Sua configuração de voz em {guild_name} foi atualizada",
        "config.title.reset": "Configuração Pessoal Resetada",
        "config.description.reset": "Seu override pessoal foi removido em {guild_name}",
        "config.field.voice": "Voz",
        "config.field.rate": "Taxa de Fala",
        "config.field.scope": "Escopo",
        "config.field.effective_source": "Origem Efetiva",
        "config.field.active_voice": "Voz Ativa Agora",
        "config.scope.personal": "Configuração pessoal neste servidor",
        "config.scope.saved": "Override pessoal salvo com sucesso",
        "config.scope.user": "Configuração pessoal",
        "config.scope.guild": "Padrão do servidor",
        "config.scope.global": "Padrão global",
        "config.footer.guild": "Servidor (Guild ID: {guild_id})",
        "voice_resolution.name": "Resolução da Voz",
        "voice_resolution.gtts": "Google TTS usa o idioma selecionado; não há catálogo local de vozes do sistema.",
        "voice_resolution.edge": "Edge TTS usará a voz neural '{voice_id}'.",
        "voice_resolution.fish": (
            "Fish Audio usará o reference_id '{voice_id}'. A voz é hospedada no fish.audio e "
            "não é validada aqui; se ela deixar de existir, a fala falhará com erro de voz não encontrada. "
            "Atenção: o texto enviado sai deste servidor para o Fish Audio, que pode retê-lo para treinar "
            "os modelos dele."
        ),
        "voice_resolution.fish.author": "Voz da comunidade **{title}**, criada por {author}.",
        "voice_resolution.fish.discover": (
            "💡 Para trocar, use `/config voice:` e digite um nome (ex.: narrador, anime, pt-br): "
            "as vozes da comunidade do fish.audio aparecem nas sugestões com 🐟."
        ),
        "voice_resolution.pyttsx3.found": "Voz do Windows encontrada para '{voice_id}'.",
        "voice_resolution.pyttsx3.missing": "Voice ID '{voice_id}' não encontrado; o pyttsx3 usará a voz padrão do Windows.",
        "server_config.permission.update": "❌ Você precisa da permissão de gerenciar o servidor para alterar a voz padrão.",
        "server_config.permission.reset": "❌ Você precisa da permissão de gerenciar o servidor para resetar a voz padrão.",
        "server_config.update_error": "❌ Erro ao atualizar a configuração padrão do servidor",
        "server_config.reset_error": "❌ Erro ao resetar a configuração padrão do servidor",
        "server_config.title.current": "Configuração Padrão do Servidor",
        "server_config.description.current": "Voz usada em {guild_name} quando o usuário não tem configuração pessoal",
        "server_config.title.updated": "✅ Padrão do Servidor Atualizado",
        "server_config.description.updated": "Usuários sem voz pessoal agora usarão esta voz em {guild_name}",
        "server_config.title.reset": "Padrão do Servidor Resetado",
        "server_config.description.reset": "O padrão do servidor foi removido em {guild_name}",
        "server_config.scope.saved": "Padrão do servidor salvo com sucesso",
        "about.title": "Informações do TTS Bot",
        "about.version": "Versão",
        "about.author": "Autor",
        "about.available": "Disponível",
        "about.not_found": "Não encontrado",
        "about.installed": "Instalado",
        "about.not_installed": "Não instalado",
        "about.commands": "Comandos",
        "about.footer": "Rodando em {system} {release}",
        "about.commands.value": (
            "• `/join` - Entrar no seu canal de voz\n"
            "• `/leave` - Sair do canal de voz\n"
            "• `/speak` - Falar um texto\n"
            "• `/config` - Configurar sua voz pessoal\n"
            "• `/config-reset` - Resetar sua voz pessoal\n"
            "• `/server-config` - Configurar a voz padrão do servidor\n"
            "• `/server-config-reset` - Resetar a voz padrão do servidor\n"
            "• `/premium` - Plano premium e cota do Fish Audio\n"
            "• `/about` - Mostrar estas informações"
        ),
        "speak.queued": "Sua mensagem entrou na **fila** (**{position}**/{queue_size}).",
        "speak.supplied_provider_voice_notice": (
            "Voz do Fish Audio: o texto desta mensagem sai deste servidor para o Fish Audio, "
            "que pode retê-lo para treinar os modelos dele."
        ),
        "speak.missing_text": "Texto não informado.",
        "speak.user_not_in_channel": "Você não está em nenhuma sala de voz. Entre em uma sala e tente novamente.",
        "speak.queue_full": "Fila de áudio cheia. Tente novamente mais tarde.",
        "speak.missing_guild_id": "Erro: Não foi possível determinar o servidor.",
        "speak.voice_channel_not_found": "Bot não conseguiu encontrar sua sala de voz.",
        "speak.cross_guild_channel": "Canal de voz pertence a servidor diferente.",
        "speak.user_left_channel": "Você saiu do canal de voz.",
        "speak.generation_timeout": "Tempo limite excedido durante geração do áudio.",
        "speak.playback_timeout": "Tempo limite excedido durante reprodução.",
        "speak.voice_connection_failed": "Bot não conseguiu se conectar ao canal.",
        "speak.voice_permission_denied": "Bot não tem permissão neste canal.",
        "speak.unknown_error": "Erro ao reproduzir áudio.",
        "speak.unexpected_error": "Erro inesperado ao processar áudio.",
        "speak.quota_exceeded.free": (
            "Sua cota mensal do Fish Audio não cobre este texto (restam {remaining} bytes; renova em {renews_on}, "
            "UTC). Assine com `/premium subscribe` ou use outra voz."
        ),
        "speak.quota_exceeded.premium": (
            "Sua cota mensal do Fish Audio não cobre este texto (restam {remaining} bytes; renova em {renews_on}, "
            "UTC). Use outra voz até lá."
        ),
        "premium.unavailable": "❌ A assinatura premium não está disponível neste bot.",
        "premium.error": "❌ Não consegui falar com o serviço de pagamento agora. Tente novamente mais tarde.",
        "premium.plan.free": "Gratuito",
        "premium.plan.premium": "Premium",
        "premium.status": (
            "Plano: **{plan}**\nUsado neste mês (Fish Audio): {used} de {limit} bytes\n"
            "Restante: {remaining} bytes\nRenova em: {renews_on} (UTC)"
        ),
        "premium.status.upsell": "Para uma cota maior, use `/premium subscribe`.",
        "premium.checkout": "Assine o premium neste link (só você vê esta mensagem):\n<{url}>",
        "premium.already_subscribed": "Você já tem uma assinatura. Gerencie ou cancele neste link:\n<{url}>",
        "premium.manage": "Gerencie ou cancele sua assinatura neste link:\n<{url}>",
        "premium.not_subscribed": "Você não tem uma assinatura. Use `/premium subscribe` para assinar.",
        "rate_limit.without_retry": "Muitas solicitações em pouco tempo. Tente novamente daqui a pouco.",
        "rate_limit.with_retry": "Muitas solicitações em pouco tempo. Tente novamente em {seconds} segundos.",
        "join.ok": "Entrei no seu canal.",
        "join.user_not_in_channel": "Você não está conectado a um canal de voz.",
        "join.missing_guild_id": "Este comando só pode ser usado em um servidor.",
        "join.voice_channel_not_found": "Não consegui encontrar o canal de voz.",
        "join.voice_connection_failed": "Não foi possível entrar no canal. Tente novamente.",
        "leave.ok": "Desconectado.",
        "leave.not_connected": "Não estou conectado a um canal de voz.",
        "leave.missing_guild_id": "Este comando só pode ser usado em um servidor.",
        "leave.voice_connection_failed": "Erro ao desconectar: {error_detail}",
        "leave.error": "Erro ao desconectar.",
        "language.invalid": "❌ Idioma de interface inválido.",
        "language.name.en-US": "inglês",
        "language.name.pt-BR": "português",
        "language.user.updated": "✅ O idioma da sua interface agora é {language_name}.",
        "language.user.automatic": "✅ Sua interface agora seguirá o idioma do seu Discord.",
        "language.guild.updated": "✅ O idioma padrão da interface do servidor agora é {language_name}.",
        "language.guild.automatic": "✅ Usuários sem idioma pessoal agora seguirão o idioma do Discord/servidor.",
        "language.update_error": "❌ Erro ao atualizar o idioma da interface.",
        "server_language.permission": "❌ Você precisa da permissão de gerenciar o servidor para alterar o idioma padrão.",
        "streams.permission": "❌ Você precisa da permissão de gerenciar o servidor para usar este comando.",
        "streams.not_configured": "❌ As notificações de lives não estão configuradas neste bot.",
        "streams.error": "❌ Erro ao processar o comando de lives.",
        "streams.channel.choose": "❌ Escolha um canal de texto (não encontrei um canal chamado #streams).",
        "streams.channel.invalid": "❌ O canal precisa ser um canal de texto.",
        "streams.channel.missing_permissions": "❌ Não consigo usar {channel}: falta a permissão {permissions}.",
        "streams.channel.set": "✅ Os anúncios de lives serão postados em {channel}.",
        "streams.add.ok": "✅ **{name}** ({platform}) foi registrado.",
        "streams.add.already_registered": "⚠️ **{name}** já está registrado neste servidor.",
        "streams.add.limit_reached": "❌ O limite de {limit} streamers por servidor foi atingido.",
        "streams.add.not_found": "❌ Canal não encontrado na plataforma.",
        "streams.unsupported_platform": "❌ Essa plataforma ainda não é suportada.",
        "streams.invalid_input": (
            "❌ Informe o nome do canal ou uma URL, por exemplo `ilra` ou `https://twitch.tv/ilra`."
        ),
        "streams.unavailable": "❌ Não consegui consultar a plataforma agora. Tente novamente em instantes.",
        "streams.remove.ok": "✅ **{name}** foi removido.",
        "streams.remove.ok_deleted": "✅ **{name}** foi removido e o anúncio ativo foi apagado.",
        "streams.remove.not_registered": "❌ Esse streamer não está registrado neste servidor.",
        "streams.list.title": "Streamers registrados",
        "streams.list.channel": "Canal de anúncios",
        "streams.list.channel_unset": "Nenhum canal configurado. Use `/streams set-channel`.",
        "streams.list.empty": "Nenhum streamer registrado. Use `/streams add`.",
        "streams.list.live": "🟢 **{name}** · {platform} · ao vivo",
        "streams.list.idle": "⚫ **{name}** · {platform}",
        "streams.announce.title": "🟢 {name} está ao vivo!",
        "streams.announce.category": "Categoria",
        "streams.announce.watch": "Assistir",
    },
    "en-US": {
        "voice.runtime_unavailable": "❌ Bot voice is unavailable right now. Try again later.",
        "bot.inactive": (
            "❌ **Bot is shutting down or inactive!**\n\nTry again in a moment or notify an administrator."
        ),
        "bot.inactive.short": "❌ Bot is inactive or shutting down.",
        "error.unexpected": "❌ Unexpected error",
        "error.guild_only": "❌ This command can only be used in a server.",
        "error.invalid_voice": "❌ Invalid or unavailable voice.",
        "error.load_voice_config": "❌ Could not load the current voice configuration.",
        "config.update_error": "❌ Error updating your configuration",
        "config.reset_error": "❌ Error resetting your configuration",
        "config.title.current": "Your Voice Configuration",
        "config.description.current": "Personal settings in {guild_name}",
        "config.title.updated": "✅ Configuration Updated",
        "config.description.updated": "Your voice configuration in {guild_name} was updated",
        "config.title.reset": "Personal Configuration Reset",
        "config.description.reset": "Your personal override was removed in {guild_name}",
        "config.field.voice": "Voice",
        "config.field.rate": "Speech Rate",
        "config.field.scope": "Scope",
        "config.field.effective_source": "Effective Source",
        "config.field.active_voice": "Active Voice Now",
        "config.scope.personal": "Personal configuration in this server",
        "config.scope.saved": "Personal override saved successfully",
        "config.scope.user": "Personal configuration",
        "config.scope.guild": "Server default",
        "config.scope.global": "Global default",
        "config.footer.guild": "Server (Guild ID: {guild_id})",
        "voice_resolution.name": "Voice Resolution",
        "voice_resolution.gtts": "Google TTS uses the selected language; there is no local system voice catalog.",
        "voice_resolution.edge": "Edge TTS will use the neural voice '{voice_id}'.",
        "voice_resolution.fish": (
            "Fish Audio will use reference_id '{voice_id}'. The voice is hosted on fish.audio and "
            "is not validated here; if it stops existing, speech fails with a voice-not-found error. "
            "Note: text spoken through this engine leaves this server for Fish Audio, which may retain "
            "it to train their models."
        ),
        "voice_resolution.fish.author": "Community voice **{title}**, created by {author}.",
        "voice_resolution.fish.discover": (
            "💡 To switch, use `/config voice:` and type a name (e.g. narrator, anime, british): "
            "fish.audio community voices show up in the suggestions marked 🐟."
        ),
        "voice_resolution.pyttsx3.found": "Windows voice found for '{voice_id}'.",
        "voice_resolution.pyttsx3.missing": "Voice ID '{voice_id}' was not found; pyttsx3 will use the default Windows voice.",
        "server_config.permission.update": "❌ You need the manage server permission to change the default voice.",
        "server_config.permission.reset": "❌ You need the manage server permission to reset the default voice.",
        "server_config.update_error": "❌ Error updating the server default configuration",
        "server_config.reset_error": "❌ Error resetting the server default configuration",
        "server_config.title.current": "Server Default Configuration",
        "server_config.description.current": "Voice used in {guild_name} when a user has no personal configuration",
        "server_config.title.updated": "✅ Server Default Updated",
        "server_config.description.updated": "Users without a personal voice will now use this voice in {guild_name}",
        "server_config.title.reset": "Server Default Reset",
        "server_config.description.reset": "The server default was removed in {guild_name}",
        "server_config.scope.saved": "Server default saved successfully",
        "about.title": "TTS Bot Information",
        "about.version": "Version",
        "about.author": "Author",
        "about.available": "Available",
        "about.not_found": "Not found",
        "about.installed": "Installed",
        "about.not_installed": "Not installed",
        "about.commands": "Commands",
        "about.footer": "Running on {system} {release}",
        "about.commands.value": (
            "• `/join` - Join your voice channel\n"
            "• `/leave` - Leave the voice channel\n"
            "• `/speak` - Speak text\n"
            "• `/config` - Configure your personal TTS settings\n"
            "• `/config-reset` - Reset your personal voice override\n"
            "• `/server-config` - Configure the server default voice\n"
            "• `/server-config-reset` - Reset the server default voice\n"
            "• `/premium` - Premium plan and Fish Audio quota\n"
            "• `/about` - Show this info"
        ),
        "speak.queued": "Your message entered the **queue** (**{position}**/{queue_size}).",
        "speak.supplied_provider_voice_notice": (
            "Fish Audio voice: the text of this message leaves this server for Fish Audio, "
            "which may retain it to train their models."
        ),
        "speak.missing_text": "No text was provided.",
        "speak.user_not_in_channel": "You are not in a voice channel. Join one and try again.",
        "speak.queue_full": "Audio queue is full. Try again later.",
        "speak.missing_guild_id": "Error: Could not determine the server.",
        "speak.voice_channel_not_found": "Bot could not find your voice channel.",
        "speak.cross_guild_channel": "Voice channel belongs to a different server.",
        "speak.user_left_channel": "You left the voice channel.",
        "speak.generation_timeout": "Timed out while generating audio.",
        "speak.playback_timeout": "Timed out during playback.",
        "speak.voice_connection_failed": "Bot could not connect to the channel.",
        "speak.voice_permission_denied": "Bot does not have permission in this channel.",
        "speak.unknown_error": "Error playing audio.",
        "speak.unexpected_error": "Unexpected error while processing audio.",
        "speak.quota_exceeded.free": (
            "This text does not fit in your monthly Fish Audio quota ({remaining} bytes left; renews on {renews_on}, "
            "UTC). Subscribe with `/premium subscribe` or use another voice."
        ),
        "speak.quota_exceeded.premium": (
            "This text does not fit in your monthly Fish Audio quota ({remaining} bytes left; renews on {renews_on}, "
            "UTC). Use another voice until then."
        ),
        "premium.unavailable": "❌ Premium subscription is not available on this bot.",
        "premium.error": "❌ I could not reach the payment service right now. Try again later.",
        "premium.plan.free": "Free",
        "premium.plan.premium": "Premium",
        "premium.status": (
            "Plan: **{plan}**\nUsed this month (Fish Audio): {used} of {limit} bytes\n"
            "Remaining: {remaining} bytes\nRenews on: {renews_on} (UTC)"
        ),
        "premium.status.upsell": "For a larger quota, use `/premium subscribe`.",
        "premium.checkout": "Subscribe to premium with this link (only you can see this message):\n<{url}>",
        "premium.already_subscribed": "You already have a subscription. Manage or cancel it here:\n<{url}>",
        "premium.manage": "Manage or cancel your subscription here:\n<{url}>",
        "premium.not_subscribed": "You do not have a subscription. Use `/premium subscribe` to get one.",
        "rate_limit.without_retry": "Too many requests in a short time. Try again in a moment.",
        "rate_limit.with_retry": "Too many requests in a short time. Try again in {seconds} seconds.",
        "join.ok": "Joined your channel.",
        "join.user_not_in_channel": "You are not connected to a voice channel.",
        "join.missing_guild_id": "This command can only be used in a server.",
        "join.voice_channel_not_found": "Could not find voice channel.",
        "join.voice_connection_failed": "Could not join the channel. Try again.",
        "leave.ok": "Disconnected.",
        "leave.not_connected": "I am not connected to a voice channel.",
        "leave.missing_guild_id": "This command can only be used in a server.",
        "leave.voice_connection_failed": "Error disconnecting: {error_detail}",
        "leave.error": "Error disconnecting.",
        "language.invalid": "❌ Invalid interface language.",
        "language.name.en-US": "English",
        "language.name.pt-BR": "Portuguese",
        "language.user.updated": "✅ Your interface language is now {language_name}.",
        "language.user.automatic": "✅ Your interface will now follow your Discord language.",
        "language.guild.updated": "✅ The server default interface language is now {language_name}.",
        "language.guild.automatic": "✅ Users without a personal language will now follow Discord/server language.",
        "language.update_error": "❌ Error updating the interface language.",
        "server_language.permission": "❌ You need the manage server permission to change the default language.",
        "streams.permission": "❌ You need the Manage Server permission to use this command.",
        "streams.not_configured": "❌ Stream notifications are not configured on this bot.",
        "streams.error": "❌ Error handling the streams command.",
        "streams.channel.choose": "❌ Choose a text channel (no channel named #streams was found).",
        "streams.channel.invalid": "❌ The channel must be a text channel.",
        "streams.channel.missing_permissions": "❌ I can't use {channel}: missing permission {permissions}.",
        "streams.channel.set": "✅ Live announcements will be posted in {channel}.",
        "streams.add.ok": "✅ **{name}** ({platform}) was registered.",
        "streams.add.already_registered": "⚠️ **{name}** is already registered in this server.",
        "streams.add.limit_reached": "❌ The limit of {limit} streamers per server was reached.",
        "streams.add.not_found": "❌ Channel not found on the platform.",
        "streams.unsupported_platform": "❌ That platform is not supported yet.",
        "streams.invalid_input": "❌ Enter a channel name or a URL, for example `ilra` or `https://twitch.tv/ilra`.",
        "streams.unavailable": "❌ I could not reach the platform right now. Try again in a moment.",
        "streams.remove.ok": "✅ **{name}** was removed.",
        "streams.remove.ok_deleted": "✅ **{name}** was removed and its active announcement was deleted.",
        "streams.remove.not_registered": "❌ That streamer is not registered in this server.",
        "streams.list.title": "Registered streamers",
        "streams.list.channel": "Announcement channel",
        "streams.list.channel_unset": "No channel configured. Use `/streams set-channel`.",
        "streams.list.empty": "No streamers registered. Use `/streams add`.",
        "streams.list.live": "🟢 **{name}** · {platform} · live",
        "streams.list.idle": "⚫ **{name}** · {platform}",
        "streams.announce.title": "🟢 {name} is live!",
        "streams.announce.category": "Category",
        "streams.announce.watch": "Watch",
    },
}

_COMMAND_TRANSLATIONS: dict[str, dict[str, str]] = {
    "pt-BR": {
        "cmd.join.description": "Faz o bot entrar no seu canal de voz",
        "cmd.leave.description": "Faz o bot sair do canal de voz",
        "cmd.speak.description": "Faz o bot falar o texto informado no canal de voz",
        "cmd.speak.text": "Texto para falar",
        "cmd.speak.voice": "Voz só para esta fala; digite para buscar também vozes da comunidade Fish Audio 🐟",
        "cmd.config.description": "Configura suas preferências pessoais de TTS",
        "cmd.config.voice": "Escolha uma voz; digite um nome para buscar vozes da comunidade Fish Audio 🐟",
        "cmd.config_reset.description": "Reseta seu override pessoal de voz",
        "cmd.server_config.description": "Configura a voz padrão do servidor",
        "cmd.server_config.voice": "Voz padrão do servidor; digite para buscar vozes da comunidade Fish Audio 🐟",
        "cmd.server_config_reset.description": "Reseta a voz padrão do servidor",
        "cmd.language.description": "Configura o idioma da sua interface",
        "cmd.language.language": "Escolha o idioma da interface",
        "cmd.server_language.description": "Configura o idioma padrão da interface do servidor",
        "cmd.server_language.language": "Escolha o idioma padrão da interface do servidor",
        "cmd.about.description": "Mostra informações e versão do bot",
        "cmd.streams.description": "Gerencia os anúncios de lives do servidor",
        "cmd.streams.set_channel.description": "Escolhe o canal onde as lives serão anunciadas",
        "cmd.streams.channel": "Canal de texto dos anúncios (padrão: #streams)",
        "cmd.streams.add.description": "Registra um streamer para anunciar quando ele ficar ao vivo",
        "cmd.streams.remove.description": "Remove um streamer e apaga o anúncio ativo dele",
        "cmd.streams.list.description": "Mostra os streamers registrados e quem está ao vivo",
        "cmd.streams.streamer": "Nome do canal ou URL (ex.: ilra ou https://twitch.tv/ilra)",
        "cmd.streams.remove_streamer": "Escolha o streamer registrado a remover",
        "cmd.premium.description": "Plano premium e cota do Fish Audio",
        "cmd.premium.status.description": "Mostra seu plano e o uso do mês",
        "cmd.premium.subscribe.description": "Assina o premium para ter uma cota maior",
        "cmd.premium.manage.description": "Gerencia ou cancela sua assinatura",
    },
    "en-US": {
        "cmd.join.description": "Make the bot join your voice channel",
        "cmd.leave.description": "Make the bot leave the voice channel",
        "cmd.speak.description": "Make the bot speak the given text in voice channel",
        "cmd.speak.text": "Text to speak",
        "cmd.speak.voice": "Voice for this speech only; type to also search Fish Audio community voices 🐟",
        "cmd.config.description": "Configure your personal TTS settings",
        "cmd.config.voice": "Pick a voice; type a name to search Fish Audio community voices 🐟",
        "cmd.config_reset.description": "Reset your personal voice override",
        "cmd.server_config.description": "Configure the default server voice",
        "cmd.server_config.voice": "Server default voice; type to search Fish Audio community voices 🐟",
        "cmd.server_config_reset.description": "Reset the default server voice",
        "cmd.language.description": "Configure your interface language",
        "cmd.language.language": "Choose the interface language",
        "cmd.server_language.description": "Configure the server default interface language",
        "cmd.server_language.language": "Choose the server default interface language",
        "cmd.about.description": "Show bot information and version",
        "cmd.streams.description": "Manage the server's live-stream announcements",
        "cmd.streams.set_channel.description": "Choose the channel where live streams are announced",
        "cmd.streams.channel": "Text channel for announcements (default: #streams)",
        "cmd.streams.add.description": "Register a streamer to announce when they go live",
        "cmd.streams.remove.description": "Remove a streamer and delete their active announcement",
        "cmd.streams.list.description": "Show registered streamers and who is live",
        "cmd.streams.streamer": "Channel name or URL (e.g. ilra or https://twitch.tv/ilra)",
        "cmd.streams.remove_streamer": "Pick the registered streamer to remove",
        "cmd.premium.description": "Premium plan and Fish Audio quota",
        "cmd.premium.status.description": "Show your plan and this month's usage",
        "cmd.premium.subscribe.description": "Subscribe to premium for a larger quota",
        "cmd.premium.manage.description": "Manage or cancel your subscription",
    },
}


def normalize_discord_locale(locale: Any) -> str | None:
    """Normalize a Discord locale-like value to a supported message locale."""

    if locale is None:
        return None

    value = getattr(locale, "value", locale)
    normalized = str(value).replace("_", "-").lower()
    if normalized.startswith("pt"):
        return "pt-BR"
    if normalized.startswith("en"):
        return "en-US"
    return None


class DiscordLocaleResolver:
    """Resolve user locale first, then server locale, then the project default."""

    def resolve(self, interaction: discord.Interaction | None) -> str:
        if interaction is None:
            return DEFAULT_LOCALE

        user_locale = normalize_discord_locale(getattr(interaction, "locale", None))
        if user_locale is not None:
            return user_locale

        guild_locale = normalize_discord_locale(getattr(interaction, "guild_locale", None))
        if guild_locale is not None:
            return guild_locale

        return DEFAULT_LOCALE

    def resolve_candidates(self, *locales: object) -> str:
        """Resolve the first supported locale from an ordered candidate list."""

        for locale in locales:
            resolved_locale = normalize_discord_locale(locale)
            if resolved_locale is not None:
                return resolved_locale
        return DEFAULT_LOCALE


class DiscordMessageCatalog:
    """Small in-memory catalog for Discord user-facing text."""

    def text(self, key: str, locale: str | None = None, **values: object) -> str:
        resolved_locale = normalize_discord_locale(locale) or DEFAULT_LOCALE
        template = _MESSAGES.get(resolved_locale, _MESSAGES[DEFAULT_LOCALE]).get(key)
        if template is None:
            template = _MESSAGES[DEFAULT_LOCALE][key]
        return template.format(**values)


class DiscordCommandTranslator(app_commands.Translator):
    """Translate slash-command metadata for Discord-supported locales."""

    async def translate(
        self,
        string: app_commands.locale_str,
        locale: discord.Locale,
        context: app_commands.TranslationContextTypes,
    ) -> str | None:
        del context
        resolved_locale = normalize_discord_locale(locale)
        if resolved_locale is None:
            return None
        return _COMMAND_TRANSLATIONS.get(resolved_locale, {}).get(str(string))


def escape_user_text(text: str) -> str:
    """Neutralize Discord markdown, including links, in text a third party controls."""

    return discord.utils.escape_markdown(text, ignore_links=False)


def command_text(key: str) -> app_commands.locale_str:
    """Create a translatable command metadata string."""

    return app_commands.locale_str(key)


def command_translation(locale: str, key: str) -> str:
    """Return the configured command text for tests and explicit defaults."""

    resolved_locale = normalize_discord_locale(locale) or DEFAULT_LOCALE
    return _COMMAND_TRANSLATIONS[resolved_locale][key]


def supported_locales() -> Mapping[str, Mapping[str, str]]:
    """Expose command translations for tests without allowing mutation."""

    return _COMMAND_TRANSLATIONS


def supported_message_locales() -> Mapping[str, Mapping[str, str]]:
    """Expose message translations for tests without allowing mutation."""

    return _MESSAGES
