# Graph Report - python-tts  (2026-11-28)

## Corpus Check
- 335 files · ~215,806 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 4995 nodes · 10411 edges · 265 communities (177 shown, 88 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 794 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1e887ba5`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- .create_default
- desktop_app.py
- RedisAudioQueue
- TTSQueueOrchestrator
- StandardKeyboardMonitor
- RuntimeTelemetry
- discord_commands.py
- desktop_tts.py
- SpeakController
- DiscordBotClient
- TestFishAudioEngine
- dto/__init__.py
- Config
- DesktopAppLifecycleCoordinator
- TTSConfig
- HTTPServer
- MockVoiceChannel
- AudioQueueItem
- test_http_controllers.py
- InMemoryAudioQueue
- test_tts_services.py
- test_twitch_provider.py
- InitialSetupGUI
- .test_worker_records_lock_loss_metric_when_guild_lock_is_lost
- ConfigureTTSUseCase
- TestTTSConfig
- DiscordTTSService
- DiscordCommands
- bot.py
- JoinVoiceChannelUseCase
- adr/README.md
- readiness.py
- TestDiscordCommands
- ADDED Requirements
- TTSCatalog
- RuntimeTTSCatalog
- FileAudioCleanup
- RateLimitResult
- GUIConfig
- ConfigureTTSResult
- Container
- DesktopAppMainWindow
- FishAudioEngine
- settings_gui_dialog.py
- DiscordVoiceChannel
- test_tts_engines.py
- test_bot_desktop_http_contract.py
- Small Cloud VM Deploy
- desktop_config.py
- HotkeyTextCaptureSession
- TestSpeakTextUseCase
- InMemoryConfigRepository
- InMemoryRateLimiter
- ConfigurationService
- IVoiceChannel
- PostgreSQLConfigStorage
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- DesktopAppConfig
- test_main_window.py
- .generate_audio
- InMemoryBotRuntimeTelemetry
- Windows Bot Deploy With WinSW
- on_ready
- SystemTrayService
- test_opentelemetry_runtime.py
- StreamNotificationRepository
- ARCHITECTURE_DIAGRAMS.md
- resolve_ffmpeg_executable
- DesktopAppUIRuntimeCoordinator
- quality_gates.py
- Disaster Recovery Drills
- Requirement: Configuration parameter mapping
- discord_bot_client.py
- AudioFile
- test_stream_notifications.py
- DesktopAppMainWindowPresenter
- Environment Setup
- SystemTrayIcon
- discord_command_handlers.py
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- runtime_status.py
- test_config_dialogs.py
- Environment Configuration
- Testing
- Dependency Maintenance
- desktop_bot.py
- KeyboardCleanupPort
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- Project Architecture - Windows Desktop App And Discord Bot
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- StreamSubscription
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- JSONInterfaceLanguagePreferenceRepository
- FakeInterfaceLanguagePreferenceRepository
- Elite Upgrade Implementation Plan
- generate_architecture_diagrams.py
- SpeakTextResult
- engines.py
- DiscordStreamsCommandHandler
- ConfigurationRepository
- Runtime Flows
- Deployment Guide
- test_desktop_config.py
- TTSConfigurationData
- manual_integration_check.py
- _FakeProvider
- DesktopTTSExecutionPort
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- AddStreamer
- Project Rules
- Fish Audio TTS Engine
- os
- main_window.py
- vm-deploy.sh
- DesktopAppTTSResultPresenter
- announcer_for
- Any
- PostgreSQLStreamNotificationRepository
- _FakeCounter
- .claude/agents/nova.md
- ._resolve_locale
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- ConfigureInterfaceLanguageUseCase
- test_bot_runtime_container.py
- DesktopConfigEnvironment
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- .__init__
- TwitchStreamStatusProvider
- TestConfigVoiceFallThrough
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- StreamPoller
- DesktopBotActionResultDTO
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- normalize_fish_audio_reference_id
- FakeRedis
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- DesktopTTSFlowService
- Request
- ADDED Requirements
- _null_span_context
- .github/skills/openspec-explore/SKILL.md
- TTSFallbackChain
- explore.md
- TestSpeakControllerConfigOverrideValidation
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- test_audio_queue_redis_integration.py
- DummyWidget
- ._cors_middleware
- add-fish-audio-engine/tasks.md
- Clock
- __init__
- TTSEnginePort
- test_stream_notification_repositories.py
- tts-hotkey-windows
- parse_streamer_input
- uuid
- add-stream-notifications/proposal.md
- Requirement: Error classification
- Tasks
- ._read_state
- ._handle_join
- TestBot
- ADR 0005: Require Staging And Rollback For Production Deploys
- Requirement: Streamers are registered by name or URL
- AudioQueueStatusView
- RecordingOtelRuntime
- _FakeFishSession
- FakeTransport
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- _load_environment_snapshot
- RecordingTelemetry
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- Requirement: Announcement state survives restarts
- Requirement: Discord-side failures are contained
- Requirement: Feature is optional and credentials stay private
- Requirement: Going offline deletes the announcement
- Requirement: Registrations are scoped per server and capped

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 165 edges
2. `AudioQueueItem` - 100 edges
3. `TTSRequest` - 86 edges
4. `Container` - 79 edges
5. `Config` - 75 edges
6. `RedisAudioQueue` - 70 edges
7. `DesktopApp` - 69 edges
8. `SpeakController` - 68 edges
9. `SpeakTextResult` - 63 edges
10. `DiscordCommands` - 59 edges

## Surprising Connections (you probably didn't know these)
- `D3. Platform inference lives in application, URL parsing per provider` --references--> `AddStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `D4. Data model keyed by `(guild_id, platform, channel_id)`` --references--> `RemoveStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `4. Discord announcer and commands (presentation)` --references--> `RemoveStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/tasks.md → src/application/stream_notifications.py
- `Notes` --references--> `Container`  [INFERRED]
  docs/architecture/diagrams/bot-runtime.md → src/bot_runtime/container.py
- `D8. Settings` --references--> `Config`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/bot_runtime/settings.py

## Import Cycles
- None detected.

## Communities (265 total, 88 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - ".create_default"
Cohesion: 0.03
Nodes (25): DesktopConfigurationCoordinator, DesktopApp, get_default_discord_bot_url(), HttpDiscordBotClient, test_desktop_runtime_startup_and_minimum_flow_smoke(), test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open(), test_desktop_app_handle_configure_rejects_invalid_config(), test_desktop_app_handle_configure_updates_services() (+17 more)

### Community 2 - "desktop_app.py"
Cohesion: 0.05
Nodes (14): HotkeyServiceStatusDTO, is_keyboard_backend_available(), KeyboardHookBackend, Pyttsx3Adapter, create_desktop_application(), build_tts_processor(), create_desktop_application(), main() (+6 more)

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.05
Nodes (23): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, VoiceChannelResolutionService, build_speak_use_case(), _build(), mock_audio_cleanup() (+15 more)

### Community 5 - "StandardKeyboardMonitor"
Cohesion: 0.04
Nodes (16): HotkeyManagerStatusDTO, build_hotkey_manager(), HotkeyHandler, HotkeyManager, HotkeyService, KeyboardMonitor, StandardKeyboardMonitor, test_create_desktop_application_wires_desktop_dependencies() (+8 more)

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.10
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "discord_commands.py"
Cohesion: 0.07
Nodes (12): D7. Presentation, _process(), command_text(), command_translation(), DiscordCommandTranslator, DiscordLocaleResolver, normalize_discord_locale(), supported_locales() (+4 more)

### Community 8 - "desktop_tts.py"
Cohesion: 0.15
Nodes (3): build_tts_engine_chain(), TTSDeliveryEngine, TTSDeliveryEngineWithError

### Community 9 - "SpeakController"
Cohesion: 0.07
Nodes (3): SpeakController, TestConfigOverrideErrorDoesNotLeakInternals, TestSpeakController

### Community 10 - "DiscordBotClient"
Cohesion: 0.09
Nodes (3): DesktopBotConnectionStatusDTO, DesktopBotVoiceContextStatusDTO, DiscordBotClient

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.13
Nodes (4): _FakeFishResponse, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "dto/__init__.py"
Cohesion: 0.03
Nodes (12): Goals / Non-Goals, DiscordVoiceChannelCacheStatsDTO, SpeakTextInputDTO, VoiceContextQueryDTO, NullRuntimeSpanContext, prepare_tts_text(), IAudioFileCleanup, IAudioQueue (+4 more)

### Community 13 - "Config"
Cohesion: 0.06
Nodes (39): Config, restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+31 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "TTSConfig"
Cohesion: 0.05
Nodes (12): main(), migrate(), TTSConfig, GuildConfigRepository, IConfigStorage, JSONConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope() (+4 more)

### Community 16 - "HTTPServer"
Cohesion: 0.18
Nodes (12): HTTPServer, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes(), test_http_server_rejects_speak_preflight_for_unlisted_origin(), test_http_server_returns_503_when_readiness_provider_is_missing() (+4 more)

### Community 17 - "MockVoiceChannel"
Cohesion: 0.08
Nodes (5): SecurityTestChannel, __init__(), MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService

### Community 18 - "AudioQueueItem"
Cohesion: 0.04
Nodes (14): Notes, Bot `/speak`, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry, AudioQueueItem, TTSRequest, TestBotQueueWorker (+6 more)

### Community 19 - "test_http_controllers.py"
Cohesion: 0.09
Nodes (7): GetCurrentVoiceContextUseCase, ConfigOverrideError, VoiceContextController, _FakeSpan, _FakeSpanContext, TestConfigOverrideErrorInvariants, TestVoiceContextController

### Community 20 - "InMemoryAudioQueue"
Cohesion: 0.07
Nodes (13): AudioQueueItemStatusDTO, AudioQueueStatusDTO, AudioQueueItemStatus, _build_status_dto(), InMemoryAudioQueue, _item_from_payload(), _item_to_payload(), _request_from_payload() (+5 more)

### Community 21 - "test_tts_services.py"
Cohesion: 0.04
Nodes (28): Desktop hotkey to speech, Shared flow examples, DesktopTTSStatusUseCase, DesktopTTSStatusDTO, SpeakTextExecutionUseCase, TTSExecutionResult, DesktopAppTTSProcessor, DesktopTTSExecutionService (+20 more)

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.09
Nodes (35): LookupStatus, AiohttpTransport, HttpResponse, TransportError, assert_no_secret(), calls_to(), stream_entry(), test_401_refreshes_the_token_once_and_succeeds() (+27 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.12
Nodes (8): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults(), test_initial_setup_gui_skip_discord_sets_result_and_destroys_root()

### Community 24 - ".test_worker_records_lock_loss_metric_when_guild_lock_is_lost"
Cohesion: 0.18
Nodes (5): _FakeSpan, _FakeSpanContext, start_consumer_span(), start_internal_span(), start_processing_for_item()

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.08
Nodes (5): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 27 - "DiscordTTSService"
Cohesion: 0.06
Nodes (6): AudioDevice, DesktopTTSBotClient, DiscordTTSService, TTSEngine, test_discord_tts_service_builds_payload_and_sends_request(), test_discord_tts_service_handles_http_error()

### Community 29 - "bot.py"
Cohesion: 0.17
Nodes (4): _configure_logging(), main(), run(), TestBotModule

### Community 30 - "JoinVoiceChannelUseCase"
Cohesion: 0.12
Nodes (3): JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, TestVoiceChannelUseCases

### Community 31 - "adr/README.md"
Cohesion: 0.05
Nodes (32): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status, ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context (+24 more)

### Community 33 - "readiness.py"
Cohesion: 0.06
Nodes (18): BotDependencyReadinessDTO, BotReadinessResponseDTO, AudioQueueHealthPort, BotReadinessConfig, BotReadinessProbe, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort (+10 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.08
Nodes (23): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: Voice identifier shape validation, Scenario: Cancelled synthesis removes its artifact (+15 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.08
Nodes (8): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "FileAudioCleanup"
Cohesion: 0.07
Nodes (7): 5. Tests, FileAudioCleanup, GTTSEngine, Pyttsx3Engine, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration, TestGTTSEngine

### Community 39 - "RateLimitResult"
Cohesion: 0.10
Nodes (13): JoinVoiceChannelResult, LeaveVoiceChannelResult, RateLimitResult, DiscordJoinPresenter, DiscordLeavePresenter, DiscordSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordJoinPresenter (+5 more)

### Community 40 - "GUIConfig"
Cohesion: 0.14
Nodes (3): GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "ConfigureTTSResult"
Cohesion: 0.21
Nodes (5): 4. Validation and presentation, ConfigureTTSResult, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, DiscordServerConfigCommandHandler

### Community 42 - "Container"
Cohesion: 0.09
Nodes (15): Container, on_connect(), on_disconnect(), on_resumed(), StreamCommandUseCases, _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key() (+7 more)

### Community 44 - "FishAudioEngine"
Cohesion: 0.09
Nodes (8): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, 10. Second review round applied, FishAudioEngine

### Community 45 - "settings_gui_dialog.py"
Cohesion: 0.08
Nodes (19): ConfigInterface, build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank() (+11 more)

### Community 47 - "test_tts_engines.py"
Cohesion: 0.06
Nodes (11): 3. Runtime wiring, EdgeTTSEngine, FishAudioError, FishAudioSettings, RoutedTTSEngine, TTSEngineFactory, TestEdgeTTSEngine, TestFishAudioSettingsDoNotDiscloseTheKey (+3 more)

### Community 48 - "test_bot_desktop_http_contract.py"
Cohesion: 0.15
Nodes (16): _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload(), test_desktop_parses_voice_context_not_in_channel_payload() (+8 more)

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.07
Nodes (26): Architecture, Deployment, Destroy, Disaster recovery, DNS and HTTPS, First deployment, Free-tier notes, GCP (+18 more)

### Community 50 - "desktop_config.py"
Cohesion: 0.12
Nodes (5): EnvironmentUpdater, DiscordConfig, InterfaceConfig, NetworkConfig, ConfigurationValidator

### Community 51 - "HotkeyTextCaptureSession"
Cohesion: 0.08
Nodes (9): is_pyttsx3_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, _DesktopAppTTSStatusGateway, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_pyttsx3_adapter_raises_when_library_is_unavailable() (+1 more)

### Community 54 - "InMemoryRateLimiter"
Cohesion: 0.17
Nodes (9): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+1 more)

### Community 55 - "ConfigurationService"
Cohesion: 0.12
Nodes (9): DesktopConfigurationApplicationService, ConfigurationService, test_configuration_application_service_applies_config_side_effects(), test_configuration_application_service_delegates_validation(), test_configuration_application_service_keeps_applying_side_effects_when_save_fails(), test_configuration_application_service_reports_when_config_is_complete(), test_configuration_service_falls_back_to_console_when_gui_is_disabled(), test_configuration_service_falls_back_to_console_when_gui_raises() (+1 more)

### Community 57 - "PostgreSQLConfigStorage"
Cohesion: 0.12
Nodes (6): PostgreSQLConfigStorage, FakeConnection, FakeCursor, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config(), test_postgres_storage_saves_and_loads_user_config()

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.22
Nodes (6): DiscordSpeakRequestBuilder, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.12
Nodes (38): AddStreamerResult, RemoveStreamerResult, StreamListing, assert_logged_class_only(), build_real_commands(), interaction(), reply_text(), test_add_failure_messages() (+30 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "DesktopAppConfig"
Cohesion: 0.10
Nodes (3): DesktopAppConfig, test_configuration_validator_is_configured_requires_member_id(), test_configuration_validator_reports_invalid_values()

### Community 65 - "test_main_window.py"
Cohesion: 0.13
Nodes (15): build_main_window(), DummyLabel, DummyRoot, DummyTextWidget, DummyVar, test_main_window_clear_logs_resets_widget_and_pushes_log(), test_main_window_drain_logs_appends_messages_and_reschedules(), test_main_window_drain_ui_actions_runs_callback_and_reschedules() (+7 more)

### Community 66 - ".generate_audio"
Cohesion: 0.08
Nodes (17): Constraints, Context, Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Measured facts, Migration Plan, Open Questions (+9 more)

### Community 67 - "InMemoryBotRuntimeTelemetry"
Cohesion: 0.12
Nodes (6): BotRuntimeErrorRateDTO, BotRuntimeObservabilityDTO, InMemoryBotRuntimeTelemetry, test_bot_observability_sli_baseline_smoke(), test_runtime_observability_snapshot_is_empty_when_no_data_exists(), test_runtime_observability_tracks_percentiles_and_error_rates()

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.10
Nodes (10): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready() (+2 more)

### Community 70 - "SystemTrayService"
Cohesion: 0.02
Nodes (22): SystemTrayStatusDTO, create_system_tray_icon(), is_system_tray_available(), NullSystemTrayIcon, PySystemTrayIcon, SystemTrayIconAdapter, build_notification_service(), ConsoleNotificationService (+14 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (11): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+3 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.06
Nodes (10): Discord Bot, Bot stream notifications (bot runtime only), ConfigureStreamsChannel, ListStreamers, StreamAnnouncer, StreamNotificationRepository, StreamStatusProvider, test_configure_channel_stores_it() (+2 more)

### Community 73 - "ARCHITECTURE_DIAGRAMS.md"
Cohesion: 0.10
Nodes (16): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist, Bot Runtime, Notes (+8 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.24
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.06
Nodes (12): DesktopAppRuntimeStatusDTO, ConfigurationCoordinatorLike, DesktopAppUIRuntimeCoordinator, HotkeyManagerLike, NotificationFeedbackPort, NotificationInfoPort, test_ui_runtime_coordinator_drains_queued_actions(), test_ui_runtime_coordinator_handle_configure_focuses_existing_window() (+4 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.12
Nodes (27): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+19 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 78 - "Requirement: Configuration parameter mapping"
Cohesion: 0.20
Nodes (10): Requirement: Configuration parameter mapping, Requirement: User-supplied voice identity, Scenario: A one-off voice for a single utterance, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed, Scenario: High rate stays within the accepted maximum, Scenario: Low rate clamped to the accepted minimum, Scenario: User configures an arbitrary voice model (+2 more)

### Community 79 - "discord_bot_client.py"
Cohesion: 0.14
Nodes (6): BotErrorResponseDTO, BotHealthResponseDTO, BotSpeakRequestDTO, BotVoiceContextResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 80 - "AudioFile"
Cohesion: 0.12
Nodes (3): AudioFile, generate_audio(), TestAudioFile

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.23
Nodes (28): StatusBatch, live(), poller(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds(), test_deletion_targets_the_channel_where_it_was_posted(), test_failed_batch_changes_nothing_and_counts_no_miss(), test_failed_platform_does_not_affect_other_platforms() (+20 more)

### Community 82 - "DesktopAppMainWindowPresenter"
Cohesion: 0.18
Nodes (6): DesktopAppMainWindowPresenter, MainWindowMessage, test_main_window_presenter_builds_incomplete_config_message_with_local_fallback(), test_main_window_presenter_builds_invalid_value_message(), test_main_window_presenter_builds_ready_config_message(), test_main_window_presenter_builds_success_status()

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 86 - "discord_command_handlers.py"
Cohesion: 0.09
Nodes (5): VoiceRuntimeAvailability, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability, DiscordAboutCommandHandler, DiscordMessageCatalog

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - "runtime_status.py"
Cohesion: 0.11
Nodes (5): DesktopTTSServiceStatusDTO, DesktopAppStatusBuilder, DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort

### Community 91 - "test_config_dialogs.py"
Cohesion: 0.10
Nodes (15): build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, DummyVar, prevent_real_messageboxes(), test_gui_config_create_tabs_populates_variables(), test_gui_config_handle_voice_selection_updates_fields(), test_gui_config_save_config_saves_valid_configuration() (+7 more)

### Community 92 - "Environment Configuration"
Cohesion: 0.13
Nodes (15): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres, Bundled Docker + Postgres + Redis Stack (+7 more)

### Community 93 - "Testing"
Cohesion: 0.07
Nodes (25): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Integration tests, Manual validation, Recommended Execution Flow, Running Integration Tests (+17 more)

### Community 94 - "Dependency Maintenance"
Cohesion: 0.12
Nodes (15): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+7 more)

### Community 95 - "desktop_bot.py"
Cohesion: 0.08
Nodes (10): CheckDesktopBotConnectionUseCase, DesktopBotGateway, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway() (+2 more)

### Community 97 - "OpenTelemetryRuntime"
Cohesion: 0.17
Nodes (3): OpenTelemetryRuntime, test_disabled_runtime_span_contexts_are_noops(), test_runtime_stays_disabled_when_otel_imports_are_unavailable()

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (9): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+1 more)

### Community 99 - ".claude/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 100 - "Project Architecture - Windows Desktop App And Discord Bot"
Cohesion: 0.14
Nodes (14): Config, Dependency Rules, Desktop App, Desktop App, Entry Points, Execution, Main Structure, Diagrams (+6 more)

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "dana.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 103 - ".opencode/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 104 - "StreamSubscription"
Cohesion: 0.11
Nodes (13): PollStreamsOnce, PollSummary, RemoveStreamer, RemoveStreamerStatus, StreamSubscription, PollPort, test_platform_without_provider_is_skipped(), test_remove_channel_that_no_longer_exists_on_the_platform() (+5 more)

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.10
Nodes (11): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D8. Settings, Decisions, AnnounceResult (+3 more)

### Community 108 - "JSONInterfaceLanguagePreferenceRepository"
Cohesion: 0.07
Nodes (9): JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete() (+1 more)

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "generate_architecture_diagrams.py"
Cohesion: 0.24
Nodes (6): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index()

### Community 112 - "SpeakTextResult"
Cohesion: 0.10
Nodes (11): SpeakTextResult, VoiceContextResult, HTTPSpeakPresenter, HTTPVoiceContextPresenter, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item() (+3 more)

### Community 113 - "engines.py"
Cohesion: 0.09
Nodes (6): configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3EngineLike, Pyttsx3VoiceLike, _voice_matches()

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.13
Nodes (6): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice, escape_user_text()

### Community 115 - "ConfigurationRepository"
Cohesion: 0.23
Nodes (3): HotkeyConfig, ConfigurationRepository, test_hotkey_config_keys_property()

### Community 116 - "Runtime Flows"
Cohesion: 0.17
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "test_desktop_config.py"
Cohesion: 0.15
Nodes (8): get_config_directory(), test_configuration_repository_loads_defaults_when_file_missing(), test_configuration_repository_returns_defaults_on_invalid_json(), test_configuration_repository_save_and_load_roundtrip(), test_environment_updater_removes_optional_identifiers_when_missing(), test_environment_updater_sets_expected_variables(), test_get_config_directory_windows(), test_get_config_directory_windows_reuses_legacy_directory()

### Community 120 - "manual_integration_check.py"
Cohesion: 0.21
Nodes (5): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure()

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 123 - "JSONStreamNotificationRepository"
Cohesion: 0.14
Nodes (7): JSONStreamNotificationRepository, change(), apply(), change(), change(), change(), change()

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - ".claude/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.15
Nodes (13): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, `BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback`, Credential change note (+5 more)

### Community 128 - "AddStreamer"
Cohesion: 0.13
Nodes (13): 1. Contracts and decision logic (application), AddStreamer, AddStreamerStatus, ChannelLookup, ChannelRef, FakeProvider, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid() (+5 more)

### Community 129 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 130 - "Fish Audio TTS Engine"
Cohesion: 0.18
Nodes (10): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+2 more)

### Community 131 - "os"
Cohesion: 0.14
Nodes (8): load_env_file(), main(), test_discord_request(), get_default_bot_speak_token(), redis_queue(), _require_redis_integration(), redis_queue(), _require_redis_integration()

### Community 132 - "main_window.py"
Cohesion: 0.09
Nodes (6): DesktopConfigurationSaveResultDTO, build_action_buttons(), build_header(), build_help_section(), UILogHandler, test_ui_log_handler_reports_queue_errors()

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - "DesktopAppTTSResultPresenter"
Cohesion: 0.09
Nodes (9): DesktopAppHotkeyHandler, DesktopAppTTSResultPresenter, HotkeyEvent, test_desktop_app_hotkey_handler_ignores_empty_text(), test_desktop_app_hotkey_handler_processes_captured_text(), test_desktop_app_tts_result_presenter_notifies_failure(), test_desktop_app_tts_result_presenter_notifies_missing_text_error(), test_desktop_app_tts_result_presenter_notifies_success_after_tts() (+1 more)

### Community 135 - "announcer_for"
Cohesion: 0.15
Nodes (21): AnnounceFailure, DeleteOutcome, announcer_for(), FakeLanguageRepo, http_error(), messageable(), stream(), test_announcement_embed_has_name_title_category_and_link() (+13 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.12
Nodes (4): _group(), _optional_int(), PostgreSQLStreamNotificationRepository, test_pg_requires_driver_when_no_factory()

### Community 138 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 139 - ".claude/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 140 - "._resolve_locale"
Cohesion: 0.14
Nodes (11): config(), config_reset(), leave(), server_config(), server_config_reset(), server_language(), speak(), streams_add() (+3 more)

### Community 141 - "Backup And Restore Database"
Cohesion: 0.20
Nodes (10): Backup, Backup And Restore Database, Linux note, Provided scripts, Recommended strategy, Recovery expectations, Restore, Suggested production routine (+2 more)

### Community 142 - "Desktop App Guide"
Cohesion: 0.20
Nodes (10): Build, Configuration, Desktop App Guide, Discord ID, Entry Points, Environment, Hotkeys, Main Panel (+2 more)

### Community 143 - "nova.agent.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 144 - "Contributing To TTS Hotkey Windows"
Cohesion: 0.20
Nodes (9): Adding Features, Contributing To TTS Hotkey Windows, Dependency Rules, Project Architecture, Pull Request Checklist, Questions, Reporting Bugs, Resources (+1 more)

### Community 145 - "Codacy Rules"
Cohesion: 0.20
Nodes (9): After every response, Codacy Rules, CRITICAL: After ANY successful `edit_file` or `reapply` operation, CRITICAL: Dependencies and Security Checks, General, Trying to call a tool that needs a rootPath as a parameter, When there are no Codacy MCP Server tools available, or the MCP Server is not reachable, When you tried to run the `codacy_cli_analyze` tool and the Codacy CLI is not installed (+1 more)

### Community 146 - "PULL_REQUEST_TEMPLATE.md"
Cohesion: 0.20
Nodes (9): Architecture Impact, Change Type, Documentation Impact, Notes, Related Issues, Risks and Review Focus, Screenshots or Recordings, Summary (+1 more)

### Community 147 - ".opencode/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 149 - "test_bot_runtime_container.py"
Cohesion: 0.15
Nodes (5): restore_process_environment(), _streams_group(), TestContainerWiring, TestStreamNotificationsWiring, _write_env()

### Community 151 - "Explicit Contracts Guide"
Cohesion: 0.22
Nodes (8): DTO Vs `Protocol`, Explicit Contracts Guide, Goal, Keep Dynamic Details At The Edge, Practical Rule Of Thumb, Smells That Indicate An Implicit Contract, When A Contract Should Be Explicit, When `dict` Is Fine

### Community 152 - "Shared Vs Runtime-Only Decision Guide"
Cohesion: 0.22
Nodes (8): Default Rule, Fast Decision Questions, Good Runtime-Only Candidates, Good Shared Candidates, Practical Rule Of Thumb, Shared Vs Runtime-Only Decision Guide, Smells That Say "Keep This Runtime-Specific", Smells That Say "Move This To Shared"

### Community 153 - "Staging And Rollback"
Cohesion: 0.22
Nodes (9): Application Versioning, Done Criteria, Production Deploy, Rollback, Rollback Point, Staging And Rollback, Staging Baseline, Staging Environment (+1 more)

### Community 154 - "Windows Build Guide"
Cohesion: 0.22
Nodes (8): Compile For Windows, Desktop App Clean Architecture, Distribution, Executable Location, Prerequisites, Troubleshooting, Use The Executable, Windows Build Guide

### Community 155 - "Runtime Threat Model"
Cohesion: 0.22
Nodes (9): Abuse Cases, Actors, Assets, Logging Rules, Open Follow-Ups, Runtime Controls, Runtime Threat Model, Scope (+1 more)

### Community 157 - "TwitchStreamStatusProvider"
Cohesion: 0.13
Nodes (3): HttpTransport, _ProviderFailure, TwitchStreamStatusProvider

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 162 - "StreamPoller"
Cohesion: 0.23
Nodes (11): StreamPoller, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop(), test_first_check_does_not_wait_for_the_interval(), test_first_check_runs_immediately_then_repeats_each_interval(), test_logs_duration_and_counts_when_something_happened(), test_logs_one_line_at_start_and_one_at_stop() (+3 more)

### Community 164 - "Kubernetes Manifests"
Cohesion: 0.29
Nodes (6): Database Schema, GitOps, Kubernetes Manifests, Local Validation, Overlays, Secret Handling

### Community 165 - "Architecture Transitions"
Cohesion: 0.29
Nodes (6): Architecture Transitions, Bad repository-specific examples, Good repository-specific examples, How to use this guide, Typical transition shapes in this repository, Where transitions usually belong

### Community 166 - "Security Gates"
Cohesion: 0.29
Nodes (6): Accepted Vulnerability Exceptions, Artifact Verification, Automated Gates, Release Expectations, Runtime Entry Points, Security Gates

### Community 167 - "GitHub Copilot Instructions"
Cohesion: 0.29
Nodes (6): Documentation placement, GitHub Copilot Instructions, Non-negotiable rules, Read first, Repository map, Validation

### Community 168 - "normalize_fish_audio_reference_id"
Cohesion: 0.14
Nodes (5): 12. Third review round applied, DiscordSpeakPreparationResult, normalize_fish_audio_reference_id(), _VoiceSelection, TestFishAudioReferenceIdShape

### Community 170 - "test_queue_worker_redis_integration.py"
Cohesion: 0.23
Nodes (8): _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator, _seed_orphan_guild_lock(), _seed_orphan_processing_lease(), test_worker_recovers_after_orphan_guild_lock_expires(), test_worker_recovers_after_orphan_processing_lease_expires(), test_workers_compete_for_same_guild_without_parallel_processing()

### Community 171 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 172 - "FakeRepo"
Cohesion: 0.15
Nodes (4): announcer(), FakeRepo, provider(), repo()

### Community 173 - "ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target"
Cohesion: 0.33
Nodes (6): ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target, Alternatives Considered, Consequences, Context, Decision, Status

### Community 174 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 175 - "FakeCursor"
Cohesion: 0.12
Nodes (5): FakeConnection, FakeCursor, pg(), pg_state(), repo()

### Community 176 - "DesktopTTSFlowService"
Cohesion: 0.17
Nodes (5): DesktopTTSFlowService, FakeEngine, test_desktop_tts_flow_service_ignores_blank_text(), test_desktop_tts_flow_service_reports_unavailable_when_no_engine_is_available(), test_desktop_tts_flow_service_truncates_text_before_speaking()

### Community 178 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Deletion targets the channel where the announcement was posted, Requirement: Listing shows registrations and live state, Requirement: No announcements without a configured channel, Requirement: Provider failures never delete announcements, Requirement: Renamed channels keep working, Scenario: Channel changed during a live stream (+5 more)

### Community 180 - ".github/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 182 - "explore.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

### Community 184 - "Chaos Testing"
Cohesion: 0.40
Nodes (4): Chaos Testing, Current Scope, Future Runtime Drills, Local Run

### Community 185 - "Mutation Testing"
Cohesion: 0.40
Nodes (4): Current CI Limitation, Local Run, Mutation Testing, Scope

### Community 186 - "Infrastructure"
Cohesion: 0.40
Nodes (5): Infrastructure, Layout, Local Commands, OCI Environment, Provider Adoption Rule

### Community 187 - "vm-bootstrap-env.sh"
Cohesion: 0.70
Nodes (4): fail(), log(), vm-bootstrap-env.sh script, usage()

### Community 188 - "opsx-explore.prompt.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

### Community 189 - "Load Testing"
Cohesion: 0.50
Nodes (3): Current Baseline, Load Testing, Local Run

### Community 190 - "Documentation Organization"
Cohesion: 0.50
Nodes (3): Documentation Organization, Quick examples, Rules

### Community 192 - "test_audio_queue_redis_integration.py"
Cohesion: 0.35
Nodes (4): _build_item(), test_redis_queue_expires_completed_items_and_rewrites_history(), test_redis_queue_preserves_fifo_and_refreshes_positions(), test_redis_queue_uses_real_lock_and_processing_lease_semantics()

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.20
Nodes (9): 11. Open, with owners, 13. Production deploy (GCP e2-micro), 14. Still open, 1. Configuration and credentials, 6. Deployment and documentation, 7. Review gates, 8. Review findings applied, 9. Open, not blocking the diff (+1 more)

### Community 196 - "Clock"
Cohesion: 0.20
Nodes (4): Clock, local_server(), slow(), provider()

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.10
Nodes (18): guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds(), test_json_malformed_entry_is_skipped_without_losing_the_others() (+10 more)

### Community 223 - "parse_streamer_input"
Cohesion: 0.31
Nodes (6): parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_parse_streamer_input_accepts(), test_parse_streamer_input_rejects_garbage()

### Community 225 - "add-stream-notifications/proposal.md"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Non-goals, What Changes, Why

### Community 226 - "Requirement: Error classification"
Cohesion: 0.29
Nodes (7): Requirement: Error classification, Scenario: Free model withdrawn or quota exhausted, Scenario: Invalid or revoked credential, Scenario: Network failure or timeout, Scenario: Request rejected as invalid, Scenario: Voice model unavailable, as actually observed, Scenario: Voice model unavailable, as documented

### Community 227 - "Tasks"
Cohesion: 0.29
Nodes (6): 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation), 6. Documentation, 7. Integration checks and reviews, Tasks

### Community 231 - "ADR 0005: Require Staging And Rollback For Production Deploys"
Cohesion: 0.33
Nodes (5): ADR 0005: Require Staging And Rollback For Production Deploys, Consequences, Context, Decision, Status

### Community 232 - "Requirement: Streamers are registered by name or URL"
Cohesion: 0.33
Nodes (6): Requirement: Streamers are registered by name or URL, Scenario: Already registered, Scenario: Channel does not exist, Scenario: Register by name, Scenario: Register by URL, Scenario: Unsupported platform

### Community 238 - "Requirement: Announcement channel is configured per server"
Cohesion: 0.40
Nodes (5): Requirement: Announcement channel is configured per server, Scenario: Admin sets the channel, Scenario: Channel lacks bot permissions, Scenario: Default channel used when omitted, Scenario: No default channel available

### Community 239 - "Requirement: Unregistering removes the active announcement"
Cohesion: 0.40
Nodes (5): Requirement: Unregistering removes the active announcement, Scenario: Remove a channel that no longer exists on the platform, Scenario: Remove a renamed streamer, Scenario: Remove a streamer who is live, Scenario: Remove an unknown streamer

### Community 240 - "_load_environment_snapshot"
Cohesion: 0.50
Nodes (3): _clear_stale_dotenv_values(), _load_environment_snapshot(), _read_dotenv_values()

### Community 242 - "Requirement: Going live posts one announcement"
Cohesion: 0.50
Nodes (4): Requirement: Going live posts one announcement, Scenario: Server language is Portuguese, Scenario: Still live on later checks, Scenario: Streamer goes live

### Community 243 - "Requirement: Management commands require Manage Server"
Cohesion: 0.50
Nodes (4): Requirement: Management commands require Manage Server, Scenario: Any member lists streamers, Scenario: Command used outside a server, Scenario: Member without permission tries to register

### Community 246 - "Requirement: Announcement state survives restarts"
Cohesion: 0.67
Nodes (3): Requirement: Announcement state survives restarts, Scenario: Restart while live, Scenario: Stream ended during downtime

### Community 247 - "Requirement: Discord-side failures are contained"
Cohesion: 0.67
Nodes (3): Requirement: Discord-side failures are contained, Scenario: Announcement channel was deleted, Scenario: Announcement deleted by a moderator

### Community 248 - "Requirement: Feature is optional and credentials stay private"
Cohesion: 0.67
Nodes (3): Requirement: Feature is optional and credentials stay private, Scenario: Credentials missing, Scenario: Invalid credentials

### Community 249 - "Requirement: Going offline deletes the announcement"
Cohesion: 0.67
Nodes (3): Requirement: Going offline deletes the announcement, Scenario: Short drop, Scenario: Stream ends

### Community 250 - "Requirement: Registrations are scoped per server and capped"
Cohesion: 0.67
Nodes (3): Requirement: Registrations are scoped per server and capped, Scenario: Limit reached, Scenario: Same streamer in two servers

## Knowledge Gaps
- **634 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+629 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2149 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **88 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `.create_default`, `desktop_app.py`, `TTSQueueOrchestrator`, `RuntimeTelemetry`, `SpeakController`, `TestFishAudioEngine`, `dto/__init__.py`, `Config`, `test_http_controllers.py`, `InMemoryAudioQueue`, `TestTTSConfig`, `container.py`, `FileAudioCleanup`, `normalize_fish_audio_reference_id`, `FishAudioEngine`, `test_tts_engines.py`, `desktop_config.py`, `InMemoryConfigRepository`, `PostgreSQLConfigStorage`, `DiscordSpeakRequestBuilder`, `DesktopAppConfig`, `.generate_audio`, `on_ready`, `Requirement: Configuration parameter mapping`, `discord_bot_client.py`, `AudioFile`, `.get_config`, `engines.py`, `ConfigurationRepository`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _634 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `RedisAudioQueue`, `TTSQueueOrchestrator`, `PostgreSQLStreamNotificationRepository`, `SpeakController`, `dto/__init__.py`, `Config`, `TTSConfig`, `test_http_controllers.py`, `InMemoryAudioQueue`, `test_bot_runtime_container.py`, `DiscordCommands`, `bot.py`, `container.py`, `BotQueueWorker`, `readiness.py`, `StreamPoller`, `RuntimeTTSCatalog`, `FileAudioCleanup`, `DiscordVoiceChannel`, `test_tts_engines.py`, `InMemoryRateLimiter`, `PostgreSQLConfigStorage`, `InMemoryBotRuntimeTelemetry`, `on_ready`, `StreamNotificationRepository`, `ARCHITECTURE_DIAGRAMS.md`, `discord_command_handlers.py`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `DiscordStreamAnnouncer`, `JSONInterfaceLanguagePreferenceRepository`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `.create_default` be split into smaller, more focused modules?**
  _Cohesion score 0.033003300330033 - nodes in this community are weakly interconnected._