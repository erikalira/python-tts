# Graph Report - python-tts  (2026-11-26)

## Corpus Check
- 303 files · ~149,731 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 4324 nodes · 8812 edges · 223 communities (142 shown, 81 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 591 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `074ec0f3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- .create_default
- desktop_app.py
- RedisAudioQueue
- TTSQueueOrchestrator
- StandardKeyboardMonitor
- tts_queue_orchestrator.py
- discord_commands.py
- DesktopTTSStatusDTO
- SpeakController
- dto/__init__.py
- TestFishAudioEngine
- IAudioQueue
- Config
- DesktopAppLifecycleCoordinator
- GuildConfigRepository
- HTTPServer
- TTSRequest
- AudioQueueItem
- http_controllers.py
- entities.py
- test_apps.py
- DesktopApp
- test_config_dialogs.py
- InMemoryAudioQueue
- ConfigureTTSUseCase
- TTSConfig
- DesktopAppTTSService
- DiscordCommands
- container.py
- discord_presenters.py
- adr/README.md
- engines.py
- readiness.py
- TestDiscordCommands
- ADDED Requirements
- TTSCatalog
- RuntimeTTSCatalog
- FileAudioCleanup
- RateLimitResult
- GUIConfig
- DiscordServerConfigCommandHandler
- Container
- DesktopAppMainWindow
- tasks.md
- test_config_helpers.py
- DiscordVoiceChannel
- test_tts_engines.py
- test_bot_desktop_http_contract.py
- Small Cloud VM Deploy
- desktop_config.py
- HotkeyTextCaptureSession
- SpeakTextInputDTO
- InMemoryConfigRepository
- InMemoryRateLimiter
- ConfigurationService
- IVoiceChannel
- PostgreSQLConfigStorage
- MockAudioQueue
- docs/README.md
- Engine Degradation
- DiscordSpeakRequestBuilder
- tests/conftest.py
- Core References And Their Practical Impact
- DesktopAppConfig
- test_main_window.py
- EdgeTTSEngine
- InMemoryBotRuntimeTelemetry
- Windows Bot Deploy With WinSW
- TestContainer
- PySystemTrayIcon
- test_opentelemetry_runtime.py
- BotReadinessProbe
- ARCHITECTURE_DIAGRAMS.md
- resolve_ffmpeg_executable
- DesktopAppUIRuntimeCoordinator
- SystemTrayService
- Disaster Recovery Drills
- design.md
- DiscordBotHttpTransport
- AudioFile
- DesktopConfigurationApplicationService
- DesktopAppMainWindowPresenter
- Environment Setup
- SystemTrayIcon
- DiscordVoiceChannelRepository
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- runtime_status.py
- DummyRoot
- Environment Configuration
- Testing
- Dependency Maintenance
- DesktopBotGateway
- DesktopTTSExecutionService
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- Project Architecture - Windows Desktop App And Discord Bot
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- pyttsx3_support.py
- Distributed TTS System
- DesktopTTSStatusGateway
- test_notification_services.py
- JSONInterfaceLanguagePreferenceRepository
- FakeInterfaceLanguagePreferenceRepository
- Elite Upgrade Implementation Plan
- generate_architecture_diagrams.py
- VoiceContextResult
- Pyttsx3EngineLike
- HotkeyManagerLike
- ConfigurationRepository
- Runtime Flows
- Deployment Guide
- json
- ConfigureTTSResult
- manual_integration_check.py
- _FakeProvider
- DesktopTTSExecutionPort
- test_interface_language_preferences.py
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- Baseline And Release Gates
- Project Rules
- Fish Audio TTS Engine
- test_discord_connection.py
- main_window.py
- vm-deploy.sh
- NotificationService
- DesktopTTSBotClient
- Any
- PostgreSQLInterfaceLanguagePreferenceRepository
- _FakeCounter
- .claude/agents/nova.md
- FakeDesktopBotGateway
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- ConfigureInterfaceLanguageUseCase
- NullSystemTrayIcon
- DesktopConfigEnvironment
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- .__init__
- SystemTrayIconAdapter
- TestConfigVoiceFallThrough
- Bot/Desktop HTTP Contract
- Documentation
- SendDesktopBotTestMessageUseCase
- IConfigStorage
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- normalize_fish_audio_reference_id
- test_system_tray_service_start_returns_true_only_after_running_confirmation
- FakeCursor
- Python
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- SecurityTestChannel
- CheckDesktopBotConnectionUseCase
- FetchDesktopBotVoiceContextUseCase
- TTSConfigLookup
- NotificationInfoPort
- NotificationFeedbackPort
- DummyTextWidget
- test_system_tray_service_start_returns_false_when_tray_thread_exits_early
- TestSpeakControllerConfigOverrideValidation
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- HotkeyConfig
- Load Testing
- Documentation Organization
- DiscordVoiceChannelCacheStatsDTO
- DummyWidget
- __init__
- tts-hotkey-windows

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 164 edges
2. `AudioQueueItem` - 100 edges
3. `TTSRequest` - 86 edges
4. `RedisAudioQueue` - 70 edges
5. `DesktopApp` - 69 edges
6. `SpeakController` - 68 edges
7. `SpeakTextResult` - 63 edges
8. `Container` - 62 edges
9. `Config` - 58 edges
10. `DesktopAppConfig` - 58 edges

## Surprising Connections (you probably didn't know these)
- `Notes` --references--> `Container`  [INFERRED]
  docs/architecture/diagrams/bot-runtime.md → src/bot_runtime/container.py
- `Scenario: Audio returned in a playable format` --references--> `AudioFile`  [INFERRED]
  openspec/changes/add-fish-audio-engine/specs/fish-audio-tts/spec.md → src/core/entities.py
- `Why Postgres` --references--> `IConfigRepository`  [INFERRED]
  docs/deploy/BOT_PRODUCTION_PERSISTENCE.md → src/core/interfaces.py
- `Config` --references--> `DesktopAppConfig`  [INFERRED]
  docs/architecture/ARCHITECTURE.md → src/desktop/config/models.py
- `Scenario: User configures an arbitrary voice model` --references--> `language()`  [INFERRED]
  openspec/changes/add-fish-audio-engine/specs/fish-audio-tts/spec.md → src/presentation/discord_commands.py

## Import Cycles
- None detected.

## Communities (223 total, 81 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.05
Nodes (57): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+49 more)

### Community 1 - ".create_default"
Cohesion: 0.04
Nodes (33): get_default_discord_bot_url(), HttpDiscordBotClient, DiscordTTSService, test_desktop_app_refresh_voice_context_uses_http_client(), test_desktop_app_save_configuration_from_ui_applies_changes(), test_desktop_app_send_test_message_requires_discord_identifiers(), test_desktop_app_send_test_message_returns_bot_error_details(), test_desktop_app_send_test_message_uses_http_client() (+25 more)

### Community 2 - "desktop_app.py"
Cohesion: 0.05
Nodes (14): KeyboardHookBackend, Pyttsx3Adapter, create_system_tray_icon(), is_system_tray_available(), create_desktop_application(), build_notification_service(), build_tts_processor(), create_desktop_application() (+6 more)

### Community 3 - "RedisAudioQueue"
Cohesion: 0.06
Nodes (15): BotQueueWorker, _null_span_context, _normalize_guild_id(), _null_span_context, RedisAudioQueue, _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator (+7 more)

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.06
Nodes (14): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, MockAudioCleanup, MockConfigRepository, MockTTSEngine, MockVoiceChannelRepository (+6 more)

### Community 5 - "StandardKeyboardMonitor"
Cohesion: 0.04
Nodes (13): HotkeyManagerStatusDTO, build_hotkey_manager(), HotkeyHandler, HotkeyManager, HotkeyService, KeyboardMonitor, StandardKeyboardMonitor, test_hotkey_manager_status_before_initialization() (+5 more)

### Community 6 - "tts_queue_orchestrator.py"
Cohesion: 0.05
Nodes (12): Notes, Bot `/speak`, BotRuntimeObservabilityDTO, NullRuntimeSpan, NullRuntimeSpanContext, RuntimeSpan, RuntimeTelemetry, SpeakTextUseCase (+4 more)

### Community 7 - "discord_commands.py"
Cohesion: 0.05
Nodes (13): VoiceRuntimeAvailability, VoiceRuntimeStatus, _process(), DiscordAboutCommandHandler, command_text(), command_translation(), DiscordCommandTranslator, DiscordLocaleResolver (+5 more)

### Community 8 - "DesktopTTSStatusDTO"
Cohesion: 0.04
Nodes (14): DesktopTTSFlowService, DesktopTTSStatusUseCase, TTSEnginePort, DesktopTTSStatusDTO, build_tts_engine_chain(), TTSDeliveryEngine, TTSDeliveryEngineWithError, TTSFallbackChain (+6 more)

### Community 9 - "SpeakController"
Cohesion: 0.05
Nodes (9): SpeakTextResult, SpeakController, start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), TestBearerTokenParsing, TestConfigOverrideErrorDoesNotLeakInternals (+1 more)

### Community 10 - "dto/__init__.py"
Cohesion: 0.05
Nodes (9): BotHealthResponseDTO, BotSpeakRequestDTO, BotVoiceContextResponseDTO, DesktopBotActionResultDTO, DesktopBotConnectionStatusDTO, DesktopBotVoiceContextResultDTO, DesktopBotVoiceContextStatusDTO, DesktopConfigurationSaveResultDTO (+1 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.09
Nodes (5): _FakeFishResponse, _FakeFishSession, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "IAudioQueue"
Cohesion: 0.04
Nodes (5): AudioQueueStatusView, IAudioFileCleanup, IAudioQueue, IConfigRepository, IInputListener

### Community 13 - "Config"
Cohesion: 0.06
Nodes (36): _clear_stale_dotenv_values(), Config, _load_environment_snapshot(), _read_dotenv_values(), restore_process_environment(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+28 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (14): DesktopTTSServiceStatusDTO, DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running() (+6 more)

### Community 15 - "GuildConfigRepository"
Cohesion: 0.07
Nodes (10): main(), migrate(), GuildConfigRepository, JSONConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss() (+2 more)

### Community 16 - "HTTPServer"
Cohesion: 0.07
Nodes (14): _append_vary_origin(), HTTPServer, _null_span_context, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes() (+6 more)

### Community 17 - "TTSRequest"
Cohesion: 0.07
Nodes (7): VoiceChannelResolution, VoiceChannelResolutionService, TTSRequest, MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService, TestTTSRequest

### Community 18 - "AudioQueueItem"
Cohesion: 0.07
Nodes (4): AudioQueueItem, TestAudioQueueItemTiming, FakeRedis, TestRedisAudioQueue

### Community 19 - "http_controllers.py"
Cohesion: 0.06
Nodes (9): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, ConfigOverrideError, VoiceContextController, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), _FakeSpan, _FakeSpanContext, TestConfigOverrideErrorInvariants (+1 more)

### Community 20 - "entities.py"
Cohesion: 0.08
Nodes (18): sanitize_leak_prone_env(), tmp_path(), AudioQueueItemStatusDTO, AudioQueueStatusDTO, AudioQueueItemStatus, _build_status_dto(), _item_from_payload(), _item_to_payload() (+10 more)

### Community 21 - "test_apps.py"
Cohesion: 0.07
Nodes (19): Desktop hotkey to speech, SpeakTextExecutionUseCase, TTSExecutionResult, DesktopAppHotkeyHandler, DesktopAppTTSProcessor, DesktopAppTTSResultPresenter, HotkeyEvent, test_desktop_app_hotkey_handler_ignores_empty_text() (+11 more)

### Community 22 - "DesktopApp"
Cohesion: 0.05
Nodes (8): Desktop Runtime, Notes, DesktopApp, test_desktop_runtime_startup_and_minimum_flow_smoke(), test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open(), test_desktop_app_handle_configure_rejects_invalid_config(), test_desktop_app_handle_configure_updates_services(), test_desktop_app_update_services_config_rebuilds_hotkey_manager()

### Community 23 - "test_config_dialogs.py"
Cohesion: 0.09
Nodes (21): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, build_fake_tk_module(), build_fake_ttk_module(), DummyVar, test_config_dialogs_presenter_builds_initial_setup_result() (+13 more)

### Community 24 - "InMemoryAudioQueue"
Cohesion: 0.06
Nodes (10): InMemoryAudioQueue, _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_consumer_span(), start_internal_span(), start_processing_for_item(), __init__() (+2 more)

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.08
Nodes (5): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 26 - "TTSConfig"
Cohesion: 0.05
Nodes (8): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, TTSConfig, TestTTSConfig

### Community 27 - "DesktopAppTTSService"
Cohesion: 0.05
Nodes (5): is_pyttsx3_available(), DesktopAppTTSService, _DesktopAppTTSStatusGateway, TTSEngine, test_pyttsx3_adapter_reports_availability_from_module_state()

### Community 28 - "DiscordCommands"
Cohesion: 0.11
Nodes (10): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+2 more)

### Community 29 - "container.py"
Cohesion: 0.08
Nodes (5): _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 30 - "discord_presenters.py"
Cohesion: 0.07
Nodes (9): JoinVoiceChannelResult, LeaveVoiceChannelResult, ResultBase, JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, DiscordJoinPresenter, DiscordLeavePresenter, TestDiscordJoinPresenter (+1 more)

### Community 31 - "adr/README.md"
Cohesion: 0.05
Nodes (32): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status, ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context (+24 more)

### Community 32 - "engines.py"
Cohesion: 0.08
Nodes (10): Constraints, Context, Measured facts, 3. Runtime wiring, ITTSEngine, FishAudioEngine, GTTSEngine, Pyttsx3Engine (+2 more)

### Community 33 - "readiness.py"
Cohesion: 0.08
Nodes (9): AudioQueueHealthPort, BotReadinessConfig, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort, DatabaseCursorPort, DiscordClientReadinessPort, QueueWorkerReadinessPort (+1 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.06
Nodes (34): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Error classification, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: User-supplied voice identity (+26 more)

### Community 36 - "TTSCatalog"
Cohesion: 0.09
Nodes (4): TTSCatalog, ConfigInterface, ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank()

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.10
Nodes (8): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "FileAudioCleanup"
Cohesion: 0.09
Nodes (3): FileAudioCleanup, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration

### Community 39 - "RateLimitResult"
Cohesion: 0.10
Nodes (9): RateLimitResult, DiscordSpeakPresenter, HTTPSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordSpeakPresenter, TestRateLimitPrecedesOverrideValidation, check(), check() (+1 more)

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (4): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "DiscordServerConfigCommandHandler"
Cohesion: 0.19
Nodes (5): 12. Third review round applied, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, DiscordServerConfigCommandHandler, _VoiceSelection

### Community 42 - "Container"
Cohesion: 0.13
Nodes (13): Container, _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend(), test_container_uses_inmemory_audio_queue_by_default(), test_container_uses_json_storage_when_configured(), test_container_uses_postgres_storage_when_configured() (+5 more)

### Community 44 - "tasks.md"
Cohesion: 0.08
Nodes (12): 10. Second review round applied, 11. Open, with owners, 13. Production deploy (GCP e2-micro), 14. Still open, 1. Configuration and credentials, 2. Engine implementation, 6. Deployment and documentation, 7. Review gates (+4 more)

### Community 45 - "test_config_helpers.py"
Cohesion: 0.13
Nodes (16): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), test_build_updated_config_applies_new_values(), test_build_updated_config_preserves_existing_values_for_none_fields(), test_normalize_optional_text_returns_none_for_blank_value() (+8 more)

### Community 47 - "test_tts_engines.py"
Cohesion: 0.12
Nodes (7): FishAudioSettings, RoutedTTSEngine, TestEdgeTTSEngine, TestFishAudioSettingsDoNotDiscloseTheKey, TestGTTSEngine, TestRoutedTTSEngine, fake_create()

### Community 48 - "test_bot_desktop_http_contract.py"
Cohesion: 0.15
Nodes (16): _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload(), test_desktop_parses_voice_context_not_in_channel_payload() (+8 more)

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.08
Nodes (25): Architecture, Deployment, Destroy, Disaster recovery, DNS and HTTPS, First deployment, Free-tier notes, GCP (+17 more)

### Community 50 - "desktop_config.py"
Cohesion: 0.13
Nodes (4): EnvironmentUpdater, DiscordConfig, get_default_bot_speak_token(), NetworkConfig

### Community 51 - "HotkeyTextCaptureSession"
Cohesion: 0.10
Nodes (10): HotkeyServiceStatusDTO, is_keyboard_backend_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_keyboard_hook_backend_delegates_to_keyboard_module() (+2 more)

### Community 52 - "SpeakTextInputDTO"
Cohesion: 0.09
Nodes (3): SpeakTextInputDTO, TestSpeakTextUseCase, TestVoiceChannelUseCases

### Community 54 - "InMemoryRateLimiter"
Cohesion: 0.15
Nodes (9): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+1 more)

### Community 55 - "ConfigurationService"
Cohesion: 0.11
Nodes (6): ConfigurationService, UILogHandler, test_ui_log_handler_reports_queue_errors(), test_configuration_service_falls_back_to_console_when_gui_is_disabled(), test_configuration_service_falls_back_to_console_when_gui_raises(), test_configuration_service_uses_gui_when_preferred_and_available()

### Community 57 - "PostgreSQLConfigStorage"
Cohesion: 0.12
Nodes (6): PostgreSQLConfigStorage, FakeConnection, FakeCursor, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config(), test_postgres_storage_saves_and_loads_user_config()

### Community 60 - "Engine Degradation"
Cohesion: 0.08
Nodes (24): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+16 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.16
Nodes (7): DiscordSpeakPreparationResult, DiscordSpeakRequestBuilder, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "tests/conftest.py"
Cohesion: 0.12
Nodes (11): build_speak_use_case(), _build(), mock_audio_cleanup(), mock_audio_queue(), mock_channel_repository(), mock_config_repository(), mock_tts_catalog(), mock_tts_engine() (+3 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "DesktopAppConfig"
Cohesion: 0.10
Nodes (4): DesktopAppConfig, ConfigurationValidator, test_configuration_validator_is_configured_requires_member_id(), test_configuration_validator_reports_invalid_values()

### Community 65 - "test_main_window.py"
Cohesion: 0.18
Nodes (14): build_main_window(), DummyLabel, DummyRoot, DummyVar, test_main_window_clear_logs_resets_widget_and_pushes_log(), test_main_window_drain_logs_appends_messages_and_reschedules(), test_main_window_drain_ui_actions_runs_callback_and_reschedules(), test_main_window_handle_refresh_voice_context_updates_voice_context_message() (+6 more)

### Community 66 - "EdgeTTSEngine"
Cohesion: 0.12
Nodes (5): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), EdgeTTSEngine, _remove_temp_audio_file()

### Community 67 - "InMemoryBotRuntimeTelemetry"
Cohesion: 0.16
Nodes (5): BotRuntimeErrorRateDTO, InMemoryBotRuntimeTelemetry, test_bot_observability_sli_baseline_smoke(), test_runtime_observability_snapshot_is_empty_when_no_data_exists(), test_runtime_observability_tracks_percentiles_and_error_rates()

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "TestContainer"
Cohesion: 0.13
Nodes (5): on_connect(), on_disconnect(), on_ready(), on_resumed(), TestContainer

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (11): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+3 more)

### Community 72 - "BotReadinessProbe"
Cohesion: 0.23
Nodes (9): BotDependencyReadinessDTO, BotReadinessResponseDTO, BotReadinessProbe, _config(), _dependency(), test_readiness_reports_not_ready_when_postgres_connect_method_is_missing(), test_readiness_reports_not_ready_when_postgres_is_unavailable(), test_readiness_reports_not_ready_when_queue_worker_is_stopped() (+1 more)

### Community 73 - "ARCHITECTURE_DIAGRAMS.md"
Cohesion: 0.12
Nodes (14): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist, Bot Runtime, Notes (+6 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.15
Nodes (7): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), DependencyVoiceRuntimeAvailability, test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.15
Nodes (8): DesktopAppRuntimeStatusDTO, DesktopAppUIRuntimeCoordinator, test_ui_runtime_coordinator_drains_queued_actions(), test_ui_runtime_coordinator_handle_configure_focuses_existing_window(), test_ui_runtime_coordinator_queues_actions(), test_ui_runtime_coordinator_show_status_focuses_existing_window(), test_ui_runtime_coordinator_show_status_notifies_when_window_is_closed(), test_ui_runtime_coordinator_shows_main_window()

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 78 - "design.md"
Cohesion: 0.11
Nodes (16): Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Goals / Non-Goals, Migration Plan, Open Questions, `rate` maps to `prosody.speed`, Risks / Trade-offs (+8 more)

### Community 79 - "DiscordBotHttpTransport"
Cohesion: 0.22
Nodes (3): BotErrorResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 80 - "AudioFile"
Cohesion: 0.12
Nodes (3): AudioFile, generate_audio(), TestAudioFile

### Community 81 - "DesktopConfigurationApplicationService"
Cohesion: 0.16
Nodes (7): DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, test_handle_initial_configuration_applies_updated_config_through_application_service(), test_configuration_application_service_applies_config_side_effects(), test_configuration_application_service_delegates_validation(), test_configuration_application_service_keeps_applying_side_effects_when_save_fails(), test_configuration_application_service_reports_when_config_is_complete()

### Community 82 - "DesktopAppMainWindowPresenter"
Cohesion: 0.18
Nodes (6): DesktopAppMainWindowPresenter, MainWindowMessage, test_main_window_presenter_builds_incomplete_config_message_with_local_fallback(), test_main_window_presenter_builds_invalid_value_message(), test_main_window_presenter_builds_ready_config_message(), test_main_window_presenter_builds_success_status()

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - "runtime_status.py"
Cohesion: 0.15
Nodes (4): DesktopAppStatusBuilder, DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort

### Community 92 - "Environment Configuration"
Cohesion: 0.13
Nodes (15): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres, Bundled Docker + Postgres + Redis Stack (+7 more)

### Community 93 - "Testing"
Cohesion: 0.12
Nodes (16): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Integration tests, Manual validation, Running Integration Tests, Running Smoke Tests (+8 more)

### Community 94 - "Dependency Maintenance"
Cohesion: 0.12
Nodes (15): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+7 more)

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
Cohesion: 0.13
Nodes (15): Config, Dependency Rules, Desktop App, Desktop App, Discord Bot, Entry Points, Execution, Main Structure (+7 more)

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "dana.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 103 - ".opencode/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 104 - "pyttsx3_support.py"
Cohesion: 0.19
Nodes (5): configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3VoiceLike, _voice_matches()

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "test_notification_services.py"
Cohesion: 0.15
Nodes (8): SystemTrayStatusDTO, ConsoleNotificationService, test_console_notification_service_is_available(), test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_system_tray_service_get_status_reflects_runtime(), test_system_tray_service_initialize_sets_handlers()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "generate_architecture_diagrams.py"
Cohesion: 0.24
Nodes (6): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index()

### Community 112 - "VoiceContextResult"
Cohesion: 0.26
Nodes (3): VoiceContextResult, HTTPVoiceContextPresenter, TestHTTPVoiceContextPresenter

### Community 116 - "Runtime Flows"
Cohesion: 0.15
Nodes (12): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+4 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "json"
Cohesion: 0.18
Nodes (7): get_config_directory(), _write_report(), test_configuration_repository_loads_defaults_when_file_missing(), test_configuration_repository_returns_defaults_on_invalid_json(), test_configuration_repository_save_and_load_roundtrip(), test_get_config_directory_windows(), test_get_config_directory_windows_reuses_legacy_directory()

### Community 119 - "ConfigureTTSResult"
Cohesion: 0.22
Nodes (3): 4. Validation and presentation, ConfigureTTSResult, TTSConfigurationData

### Community 120 - "manual_integration_check.py"
Cohesion: 0.21
Nodes (5): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure()

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 123 - "test_interface_language_preferences.py"
Cohesion: 0.24
Nodes (5): FailingConnection, FakeConnection, test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete(), test_postgres_user_language_read_exception_does_not_cache_missing_locale()

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - "openspec-explore/SKILL.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.18
Nodes (11): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, Credential change note, Docker + Postgres + Redis Deploy (+3 more)

### Community 128 - "Baseline And Release Gates"
Cohesion: 0.18
Nodes (9): Recommended Execution Flow, Baseline And Release Gates, Branch protection expectation, Desktop app, Discord bot, Initial SLI And SLO Baseline, Notes, Release Gates (+1 more)

### Community 129 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 130 - "Fish Audio TTS Engine"
Cohesion: 0.18
Nodes (10): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+2 more)

### Community 131 - "test_discord_connection.py"
Cohesion: 0.25
Nodes (3): load_env_file(), main(), test_discord_request()

### Community 132 - "main_window.py"
Cohesion: 0.24
Nodes (3): build_action_buttons(), build_header(), build_help_section()

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 138 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 139 - ".claude/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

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

### Community 149 - "NullSystemTrayIcon"
Cohesion: 0.20
Nodes (3): NullSystemTrayIcon, test_null_system_tray_icon_is_never_available(), test_system_tray_service_start_returns_false_when_unavailable()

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

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 161 - "SendDesktopBotTestMessageUseCase"
Cohesion: 0.36
Nodes (4): SendDesktopBotTestMessageUseCase, test_send_desktop_bot_test_message_delegates_to_gateway(), test_send_desktop_bot_test_message_requires_member_id(), test_send_desktop_bot_test_message_returns_last_error_message()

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

### Community 171 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 172 - "0007. Adopt Argo CD For Kubernetes GitOps Deployments"
Cohesion: 0.33
Nodes (5): 0007. Adopt Argo CD For Kubernetes GitOps Deployments, Consequences, Context, Decision, Status

### Community 173 - "ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target"
Cohesion: 0.33
Nodes (6): ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target, Alternatives Considered, Consequences, Context, Decision, Status

### Community 174 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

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

### Community 189 - "Load Testing"
Cohesion: 0.50
Nodes (3): Current Baseline, Load Testing, Local Run

### Community 190 - "Documentation Organization"
Cohesion: 0.50
Nodes (3): Documentation Organization, Quick examples, Rules

## Knowledge Gaps
- **551 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+546 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1914 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **81 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `.create_default`, `desktop_app.py`, `TTSQueueOrchestrator`, `tts_queue_orchestrator.py`, `SpeakController`, `dto/__init__.py`, `TestFishAudioEngine`, `IAudioQueue`, `Config`, `GuildConfigRepository`, `AudioQueueItem`, `http_controllers.py`, `entities.py`, `container.py`, `engines.py`, `IConfigStorage`, `FileAudioCleanup`, `tasks.md`, `test_tts_engines.py`, `desktop_config.py`, `SpeakTextInputDTO`, `InMemoryConfigRepository`, `PostgreSQLConfigStorage`, `DiscordSpeakRequestBuilder`, `tests/conftest.py`, `DesktopAppConfig`, `EdgeTTSEngine`, `design.md`, `AudioFile`, `pyttsx3_support.py`, `Pyttsx3EngineLike`, `ConfigurationRepository`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _551 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05253077975376197 - nodes in this community are weakly interconnected._
- **Why does `IConfigRepository` connect `IAudioQueue` to `TTSQueueOrchestrator`, `tts_queue_orchestrator.py`, `SpeakController`, `GuildConfigRepository`, `http_controllers.py`, `InMemoryConfigRepository`, `ConfigureTTSResult`, `ConfigureTTSUseCase`, `TTSConfig`, `Environment Configuration`, `container.py`, `tests/conftest.py`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `.create_default` be split into smaller, more focused modules?**
  _Cohesion score 0.04388984509466437 - nodes in this community are weakly interconnected._