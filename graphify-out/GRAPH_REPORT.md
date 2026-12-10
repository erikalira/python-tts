# Graph Report - python-tts  (2026-12-10)

## Corpus Check
- 355 files · ~216,680 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5327 nodes · 11378 edges · 271 communities (191 shown, 80 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 886 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `87a0b7f1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- container.py
- pyttsx3_support.py
- RedisAudioQueue
- TTSQueueOrchestrator
- StandardKeyboardMonitor
- RuntimeTelemetry
- DiscordCommands
- entities.py
- SpeakController
- AudioQueueItem
- TestFishAudioEngine
- .generate_audio
- Config
- DesktopAppLifecycleCoordinator
- test_postgres_config_storage.py
- HTTPServer
- TTSRequest
- FakeRedis
- VoiceContextController
- test_notification_services.py
- TTSDeliveryEngine
- test_twitch_provider.py
- InitialSetupGUI
- DiscordLocaleResolver
- ConfigureTTSUseCase
- TTSCatalog
- LocalPyTTSX3Engine
- HotkeyManagerLike
- logging
- test_http_controllers.py
- ADR 0001: Record Architecture Decisions
- main_window.py
- readiness.py
- TestDiscordCommands
- ADDED Requirements
- InMemoryBotRuntimeTelemetry
- RuntimeTTSCatalog
- FileAudioCleanup
- test_tts_queue_process_item_exits.py
- GUIConfig
- ConfigureTTSResult
- PySystemTrayIcon
- StreamPoller
- ._process_item
- settings_gui_dialog.py
- AudioFile
- test_tts_engines.py
- GuildConfigRepository
- Small Cloud VM Deploy
- DesktopAppConfig
- desktop_app.py
- pytest
- TTSConfig
- DiscordBotHttpTransport
- test_speech_rate.py
- IVoiceChannel
- ConfigurationService
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- HotkeyTextCaptureSession
- DesktopAppMainWindow
- DesktopBotGateway
- DesktopTTSExecutionPort
- Windows Bot Deploy With WinSW
- on_ready
- SystemTrayService
- test_opentelemetry_runtime.py
- StreamSubscription
- DesktopAppHotkeyHandler
- resolve_ffmpeg_executable
- ARCHITECTURE.md
- quality_gates.py
- Disaster Recovery Drills
- Tasks
- test_bot_desktop_http_contract.py
- DummyWidget
- test_stream_notifications.py
- test_http_server.py
- HTTPSpeakPresenter
- Environment Setup
- SystemTrayIcon
- discord_commands.py
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- fixture
- test_config_dialogs.py
- Environment Configuration
- Testing
- Dependency Maintenance
- test_voice_channel_repository.py
- TTSExecutionResult
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- test_audio_queue_redis_integration.py
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- .test_worker_uses_dedicated_processing_lease_ttl_and_renew_interval
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- JSONInterfaceLanguagePreferenceRepository
- ConfigureInterfaceLanguageUseCase
- Elite Upgrade Implementation Plan
- test_container_config_storage.py
- SpeakTextResult
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- DiscordSpeakCommandHandler
- Deployment Guide
- unittest_mock
- JSONConfigStorage
- TwitchStreamStatusProvider
- _FakeProvider
- ._synthesize_to_file
- ._mutate
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- parse_streamer_input
- notification_services.py
- ConfigOverrideError
- dto/__init__.py
- vm-deploy.sh
- .create_default
- FakeLanguageRepo
- Any
- PostgreSQLStreamNotificationRepository
- TestConfigVoiceFallThrough
- .claude/agents/nova.md
- JSONStreamNotificationRepository
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- TestRateLimitPrecedesOverrideValidation
- Container
- PostgreSQLConfigStorage
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- ._gateway_session_id
- AddStreamer
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- Handoff: one-command production deploy
- create_system_tray_icon
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- .test_worker_records_lock_loss_metric_when_guild_lock_is_lost
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- TestSpeakControllerConfigOverrideValidation
- Fish Audio TTS Engine
- ADDED Requirements
- test_py_system_tray_icon_uses_open_as_default_menu_action
- .github/skills/openspec-explore/SKILL.md
- restore_process_environment
- _raises_typed_shutdown
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- test_dependency_failure_modes.py
- ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine
- add-fish-audio-engine/tasks.md
- release.sh
- ADR 0002: Use Postgres For Production Bot Configuration
- Requirement: Deploy over IAP
- ADR 0003: Use Redis For Queue Coordination
- test_stream_notification_repositories.py
- ADR 0004: Use OpenTelemetry With No-Op Fallback
- tts-hotkey-windows
- ADR 0005: Require Staging And Rollback For Production Deploys
- ADR 0006: Use OpenTofu As The Infrastructure Baseline
- add-stream-notifications/proposal.md
- NullSystemTrayIcon
- TestTTSConfig
- RecordingOtel
- BotReadinessProbe
- FailingStorage
- AudioQueueStatusDTO
- Requirement: Streamers are registered by name or URL
- test_system_tray_service_start_returns_true_only_after_running_confirmation
- TODO
- one-command-deploy/tasks.md
- SecurityTestChannel
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- .__init__
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- AudioQueueStatusView
- test_discord_commands.py
- Requirement: Announcement state survives restarts
- Requirement: Discord-side failures are contained
- Requirement: Feature is optional and credentials stay private
- Requirement: Going offline deletes the announcement
- Requirement: Registrations are scoped per server and capped
- _item_from_payload
- twitch/__init__.py
- RecordingOtelRuntime
- test_system_tray_service_start_returns_false_when_tray_thread_exits_early
- _FakePropagate
- RuntimeShuttingDownError
- one-command-deploy/proposal.md
- restore_process_environment

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 193 edges
2. `AudioQueueItem` - 112 edges
3. `TTSRequest` - 101 edges
4. `Config` - 78 edges
5. `RedisAudioQueue` - 78 edges
6. `Container` - 76 edges
7. `SpeakController` - 70 edges
8. `DesktopApp` - 69 edges
9. `SpeakTextResult` - 68 edges
10. `TTSQueueOrchestrator` - 68 edges

## Surprising Connections (you probably didn't know these)
- `D3. Platform inference lives in application, URL parsing per provider` --references--> `AddStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `D4. Data model keyed by `(guild_id, platform, channel_id)`` --references--> `RemoveStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `4. Discord announcer and commands (presentation)` --references--> `RemoveStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/tasks.md → src/application/stream_notifications.py
- `D8. Settings` --references--> `Config`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/bot_runtime/settings.py
- `Scenario: Audio returned in a playable format` --references--> `AudioFile`  [INFERRED]
  openspec/changes/add-fish-audio-engine/specs/fish-audio-tts/spec.md → src/core/entities.py

## Import Cycles
- None detected.

## Communities (271 total, 80 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.05
Nodes (41): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure(), build_parser(), build_requirement_report(), command_pin() (+33 more)

### Community 1 - "container.py"
Cohesion: 0.05
Nodes (6): main(), migrate(), IConfigStorage, write_json_atomically(), test_inmemory_queue_load_baseline_records_throughput(), _write_report()

### Community 2 - "pyttsx3_support.py"
Cohesion: 0.08
Nodes (6): Pyttsx3Adapter, configure_pyttsx3_engine(), _normalize_voice_token(), Pyttsx3EngineLike, Pyttsx3VoiceLike, _voice_matches()

### Community 3 - "RedisAudioQueue"
Cohesion: 0.16
Nodes (3): NullRuntimeSpanContext, _normalize_guild_id(), RedisAudioQueue

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.06
Nodes (16): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, VoiceChannelResolutionService, build_speak_use_case(), _build(), mock_audio_cleanup() (+8 more)

### Community 5 - "StandardKeyboardMonitor"
Cohesion: 0.05
Nodes (11): HotkeyManagerStatusDTO, HotkeyHandler, HotkeyManager, KeyboardMonitor, StandardKeyboardMonitor, test_hotkey_manager_status_before_initialization(), test_hotkey_manager_update_config_restarts_active_service(), test_standard_keyboard_monitor_captures_text_sequence() (+3 more)

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.13
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "DiscordCommands"
Cohesion: 0.13
Nodes (14): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+6 more)

### Community 8 - "entities.py"
Cohesion: 0.04
Nodes (13): DiscordSpeakPreparationResult, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry, TTSSettingsError, TTSSettingsValidation, validate_tts_settings(), rejected(), resolve_engine_label() (+5 more)

### Community 9 - "SpeakController"
Cohesion: 0.07
Nodes (5): SpeakController, _request_mock(), TestBearerTokenParsing, TestConfigOverrideErrorDoesNotLeakInternals, TestSpeakController

### Community 10 - "AudioQueueItem"
Cohesion: 0.04
Nodes (10): _default_lock_renew_interval_seconds(), AudioQueueItem, InMemoryAudioQueue, test_inmemory_queue_load_baseline_records_backpressure(), RecordingTelemetry, RecordingQueue, TestBotQueueWorker, TestAudioQueueItemTiming (+2 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.10
Nodes (5): _FakeFishResponse, _FakeFishSession, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - ".generate_audio"
Cohesion: 0.21
Nodes (4): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), _remove_temp_audio_file()

### Community 13 - "Config"
Cohesion: 0.09
Nodes (38): Config, _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present(), test_config_allows_missing_fish_audio_key_for_other_engines() (+30 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "test_postgres_config_storage.py"
Cohesion: 0.16
Nodes (5): FakeConnection, FakeCursor, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config(), test_postgres_storage_saves_and_loads_user_config()

### Community 17 - "TTSRequest"
Cohesion: 0.06
Nodes (8): Notes, Bot `/speak`, SpeakTextUseCase, TTSRequest, MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService, TestTTSRequest

### Community 19 - "VoiceContextController"
Cohesion: 0.14
Nodes (4): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, VoiceContextController, TestVoiceContextController

### Community 20 - "test_notification_services.py"
Cohesion: 0.14
Nodes (9): SystemTrayStatusDTO, ConsoleNotificationService, test_console_notification_service_is_available(), test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_system_tray_service_get_status_reflects_runtime(), test_system_tray_service_initialize_sets_handlers() (+1 more)

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.06
Nodes (40): LookupStatus, AiohttpTransport, HttpResponse, TransportError, assert_no_secret(), calls_to(), Clock, FakeTransport (+32 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.13
Nodes (8): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults(), test_initial_setup_gui_skip_discord_sets_result_and_destroys_root()

### Community 24 - "DiscordLocaleResolver"
Cohesion: 0.06
Nodes (11): D7. Presentation, _process(), command_text(), command_translation(), DiscordCommandTranslator, DiscordLocaleResolver, normalize_discord_locale(), supported_locales() (+3 more)

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.06
Nodes (6): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioReferenceIdShape, TestFishAudioStoresWhatItValidated

### Community 26 - "TTSCatalog"
Cohesion: 0.06
Nodes (10): 12. Third review round applied, 4. Validation and presentation, TTSCatalog, BaseConfigEmbedBuilder, VoiceSelection, DiscordConfigCommandHandler, can_manage_guild(), DiscordServerConfigCommandHandler (+2 more)

### Community 27 - "LocalPyTTSX3Engine"
Cohesion: 0.05
Nodes (5): AudioDevice, DesktopTTSBotClient, LocalPyTTSX3Engine, TTSEngine, test_local_pyttsx3_engine_initializes_and_speaks()

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.12
Nodes (3): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort

### Community 29 - "logging"
Cohesion: 0.09
Nodes (8): _configure_logging(), main(), run(), _clear_stale_dotenv_values(), _load_environment_snapshot(), _read_dotenv_values(), TestBot, TestBotModule

### Community 30 - "test_http_controllers.py"
Cohesion: 0.10
Nodes (13): RateLimiter, RateLimitRequest, RateLimitResult, InMemoryRateLimiter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes() (+5 more)

### Community 31 - "ADR 0001: Record Architecture Decisions"
Cohesion: 0.33
Nodes (5): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status

### Community 32 - "main_window.py"
Cohesion: 0.10
Nodes (5): build_action_buttons(), build_header(), build_help_section(), UILogHandler, test_ui_log_handler_reports_queue_errors()

### Community 33 - "readiness.py"
Cohesion: 0.13
Nodes (5): AudioQueueHealthPort, BotReadinessConfig, ConfigStorageHealthPort, DiscordClientReadinessPort, QueueWorkerReadinessPort

### Community 35 - "ADDED Requirements"
Cohesion: 0.06
Nodes (34): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Error classification, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: User-supplied voice identity (+26 more)

### Community 36 - "InMemoryBotRuntimeTelemetry"
Cohesion: 0.14
Nodes (4): BotRuntimeObservabilityDTO, InMemoryBotRuntimeTelemetry, test_runtime_observability_snapshot_is_empty_when_no_data_exists(), test_runtime_observability_tracks_percentiles_and_error_rates()

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.07
Nodes (9): TTSVoiceOption, list_pyttsx3_voices(), RuntimeTTSCatalog, MockTTSCatalog, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values() (+1 more)

### Community 38 - "FileAudioCleanup"
Cohesion: 0.12
Nodes (3): FileAudioCleanup, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration

### Community 39 - "test_tts_queue_process_item_exits.py"
Cohesion: 0.07
Nodes (11): _connected(), FailingConnectChannel, FailingEngine, FailingPlayChannel, HangingEngine, HangingPlayChannel, Harness, LeavingMemberResolution (+3 more)

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (5): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel(), Only if a real need appears

### Community 41 - "ConfigureTTSResult"
Cohesion: 0.15
Nodes (5): TTSConfigLookup, ConfigureTTSResult, ResultBase, TTSConfigurationData, get_config_async()

### Community 43 - "StreamPoller"
Cohesion: 0.09
Nodes (22): D1. Detect by polling Twitch Helix with an app access token, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D6. Poller runtime in `bot_runtime/`, D8. Settings, Decisions, PollStreamsOnce (+14 more)

### Community 45 - "settings_gui_dialog.py"
Cohesion: 0.07
Nodes (19): ConfigInterface, build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank() (+11 more)

### Community 46 - "AudioFile"
Cohesion: 0.05
Nodes (9): AudioFile, VoiceChannelError, VoiceConnectionError, VoicePermissionError, DiscordVoiceChannel, TestAudioFile, _discord_channel(), _playing_channel() (+1 more)

### Community 47 - "test_tts_engines.py"
Cohesion: 0.04
Nodes (21): Constraints, Context, Measured facts, 3. Runtime wiring, 8. Review findings applied, TTSEngineName, ITTSEngine, EdgeTTSEngine (+13 more)

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.06
Nodes (30): 1. Prerequisites, 2. Provision with OpenTofu, 3. Runtime env file, 4. First deploy, Access, Architecture, Destroy, Disaster recovery (+22 more)

### Community 50 - "DesktopAppConfig"
Cohesion: 0.05
Nodes (22): load_env_file(), main(), test_discord_request(), clamp_speech_rate(), EnvironmentUpdater, DesktopAppConfig, DiscordConfig, get_default_bot_speak_token() (+14 more)

### Community 51 - "desktop_app.py"
Cohesion: 0.03
Nodes (19): is_keyboard_backend_available(), KeyboardHookBackend, create_desktop_application(), build_hotkey_manager(), build_tts_processor(), create_desktop_application(), main(), create_default_cleanup_service() (+11 more)

### Community 52 - "pytest"
Cohesion: 0.07
Nodes (3): SpeakTextInputDTO, TestSpeakTextUseCase, TestVoiceChannelUseCases

### Community 53 - "TTSConfig"
Cohesion: 0.05
Nodes (9): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, TTSConfig, InMemoryConfigRepository (+1 more)

### Community 54 - "DiscordBotHttpTransport"
Cohesion: 0.19
Nodes (5): BotErrorResponseDTO, BotHealthResponseDTO, BotVoiceContextResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 55 - "test_speech_rate.py"
Cohesion: 0.19
Nodes (15): _desktop_config(), _post_speak(), test_bot_default_rate_from_the_environment_is_clamped(), test_config_use_case_rejects_rates_outside_the_range(), test_desktop_console_asks_again_above_the_maximum(), test_desktop_default_rate_from_the_environment_is_clamped(), test_desktop_validator_accepts_the_range(), test_desktop_validator_rejects_rates_outside_the_range() (+7 more)

### Community 56 - "IVoiceChannel"
Cohesion: 0.04
Nodes (6): VoiceChannelResolution, JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, IVoiceChannel, IVoiceChannelRepository, DiscordVoiceChannelRepository

### Community 57 - "ConfigurationService"
Cohesion: 0.06
Nodes (12): DesktopConfigEnvironment, DesktopConfigRepository, DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, ConfigurationService, test_configuration_application_service_applies_config_side_effects(), test_configuration_application_service_delegates_validation(), test_configuration_application_service_keeps_applying_side_effects_when_save_fails() (+4 more)

### Community 59 - "docs/README.md"
Cohesion: 0.10
Nodes (13): Argo CD GitOps, Architecture Decision Records, Index, Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding (+5 more)

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.23
Nodes (6): DiscordSpeakRequestBuilder, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.08
Nodes (58): AddStreamerResult, RemoveStreamerResult, StreamListing, supported_message_locales(), announcer_for(), assert_logged_class_only(), build_real_commands(), http_error() (+50 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "HotkeyTextCaptureSession"
Cohesion: 0.08
Nodes (9): is_pyttsx3_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, _DesktopAppTTSStatusGateway, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_pyttsx3_adapter_raises_when_library_is_unavailable() (+1 more)

### Community 65 - "DesktopAppMainWindow"
Cohesion: 0.05
Nodes (22): DesktopAppMainWindow, DesktopAppMainWindowPresenter, MainWindowMessage, build_main_window(), DummyLabel, DummyRoot, DummyTextWidget, DummyVar (+14 more)

### Community 66 - "DesktopBotGateway"
Cohesion: 0.05
Nodes (10): CheckDesktopBotConnectionUseCase, DesktopBotGateway, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway() (+2 more)

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.11
Nodes (10): Context, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready(), TestContainer (+2 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.09
Nodes (13): _FakeCounter, _FakeHistogram, _FakeMeter, _FakeMetricExporter, _FakeMetricReader, _FakeResource, _FakeSpanExporter, _FakeSpanKind (+5 more)

### Community 72 - "StreamSubscription"
Cohesion: 0.04
Nodes (33): Desktop App, Discord Bot, Entry Points, Bot stream notifications (bot runtime only), Design note, Desktop App flow, Discord bot flow, Entry path (+25 more)

### Community 73 - "DesktopAppHotkeyHandler"
Cohesion: 0.13
Nodes (5): Desktop hotkey to speech, DesktopAppHotkeyHandler, HotkeyEvent, test_desktop_app_hotkey_handler_ignores_empty_text(), test_desktop_app_hotkey_handler_processes_captured_text()

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.15
Nodes (8): sanitize_leak_prone_env(), tmp_path(), has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "ARCHITECTURE.md"
Cohesion: 0.08
Nodes (24): Config, Dependency Rules, Desktop App, Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order (+16 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.15
Nodes (20): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+12 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 78 - "Tasks"
Cohesion: 0.29
Nodes (6): 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation), 6. Documentation, 7. Integration checks and reviews, Tasks

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.15
Nodes (16): _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload(), test_desktop_parses_voice_context_not_in_channel_payload() (+8 more)

### Community 80 - "DummyWidget"
Cohesion: 0.11
Nodes (3): DummyCanvas, DummyWidget, record_label()

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.23
Nodes (29): AnnounceFailure, StatusBatch, live(), poller(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds(), test_deletion_targets_the_channel_where_it_was_posted(), test_failed_batch_changes_nothing_and_counts_no_miss() (+21 more)

### Community 82 - "test_http_server.py"
Cohesion: 0.18
Nodes (10): test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes(), test_http_server_rejects_speak_preflight_for_unlisted_origin(), test_http_server_returns_503_when_readiness_provider_is_missing(), test_http_server_returns_503_when_readiness_provider_reports_not_ready(), test_http_server_returns_disabled_observability_when_provider_is_missing() (+2 more)

### Community 83 - "HTTPSpeakPresenter"
Cohesion: 0.15
Nodes (5): VoiceContextResult, HTTPSpeakPresenter, HTTPVoiceContextPresenter, TestHTTPSpeakPresenter, TestHTTPVoiceContextPresenter

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 86 - "discord_commands.py"
Cohesion: 0.09
Nodes (7): VoiceRuntimeAvailability, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability, DiscordAboutCommandHandler, DiscordMessageCatalog, StreamCommandUseCases, log_voice_runtime_unavailable()

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - "fixture"
Cohesion: 0.12
Nodes (8): mock_audio_queue(), mock_channel_repository(), mock_config_repository(), mock_tts_catalog(), mock_tts_engine(), mock_voice_channel(), sample_tts_config(), sample_tts_request()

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

### Community 95 - "test_voice_channel_repository.py"
Cohesion: 0.26
Nodes (6): _guild(), _make_stale(), _repository(), TestFindByGuildId, TestStaleInstanceCleanup, _voice_channel()

### Community 96 - "TTSExecutionResult"
Cohesion: 0.04
Nodes (26): DesktopTTSFlowService, DesktopTTSStatusUseCase, DesktopTTSStatusDTO, SpeakTextExecutionUseCase, TTSExecutionResult, build_tts_engine_chain(), TTSFallbackChain, prepare_tts_text() (+18 more)

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (9): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+1 more)

### Community 99 - ".claude/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 100 - "test_audio_queue_redis_integration.py"
Cohesion: 0.22
Nodes (7): AudioQueueItemStatus, _build_item(), redis_queue(), _require_redis_integration(), test_redis_queue_expires_completed_items_and_rewrites_history(), test_redis_queue_preserves_fifo_and_refreshes_positions(), test_redis_queue_uses_real_lock_and_processing_lease_semantics()

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "dana.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 103 - ".opencode/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 104 - ".test_worker_uses_dedicated_processing_lease_ttl_and_renew_interval"
Cohesion: 0.12
Nodes (6): __init__(), __init__(), list_guild_ids(), __init__(), __init__(), start_processing_for_item()

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.15
Nodes (6): D2. Contracts are application-layer Protocols, AnnounceResult, DeleteOutcome, LiveStream, DiscordStreamAnnouncer, FakeAnnouncer

### Community 108 - "JSONInterfaceLanguagePreferenceRepository"
Cohesion: 0.07
Nodes (9): JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete() (+1 more)

### Community 109 - "ConfigureInterfaceLanguageUseCase"
Cohesion: 0.11
Nodes (4): ConfigureInterfaceLanguageUseCase, InterfaceLanguagePreferenceResult, FakeInterfaceLanguagePreferenceRepository, record_defer()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "test_container_config_storage.py"
Cohesion: 0.24
Nodes (11): _build_config(), _container_for_queue_building(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend(), test_container_uses_inmemory_audio_queue_by_default(), test_container_uses_json_storage_when_configured(), test_container_uses_postgres_storage_when_configured() (+3 more)

### Community 112 - "SpeakTextResult"
Cohesion: 0.17
Nodes (8): SpeakTextResult, DiscordSpeakPresenter, start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), TestDiscordSpeakPresenter

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.14
Nodes (6): escape_user_text(), DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.47
Nodes (10): check_instance(), check_ssh_key(), fail(), log(), main(), remote(), require(), deploy-gcp.sh script (+2 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "unittest_mock"
Cohesion: 0.20
Nodes (10): evaluate_observability_payload(), SLIGateConfig, test_bot_health_endpoint_smoke(), test_bot_observability_sli_baseline_smoke(), test_desktop_runtime_startup_and_minimum_flow_smoke(), test_evaluate_observability_payload_accepts_payload_within_thresholds(), test_evaluate_observability_payload_reports_sli_regressions(), test_fetch_observability_payload_reads_live_endpoint() (+2 more)

### Community 119 - "JSONConfigStorage"
Cohesion: 0.15
Nodes (10): JSONConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_interrupted_save_leaves_the_previous_file_intact(), test_malformed_config_file_falls_back_to_the_default(), test_save_keeps_the_config_file_readable_and_preserves_its_mode(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss() (+2 more)

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 123 - "._mutate"
Cohesion: 0.16
Nodes (6): change(), apply(), change(), change(), change(), change()

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - ".claude/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.15
Nodes (13): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, `BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback`, Credential change note (+5 more)

### Community 128 - "parse_streamer_input"
Cohesion: 0.27
Nodes (6): parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_parse_streamer_input_accepts(), test_parse_streamer_input_rejects_garbage()

### Community 132 - "dto/__init__.py"
Cohesion: 0.03
Nodes (24): BotReadinessResponseDTO, BotRuntimeErrorRateDTO, BotSpeakRequestDTO, DesktopAppRuntimeStatusDTO, DesktopTTSServiceStatusDTO, HotkeyServiceStatusDTO, DesktopBotActionResultDTO, DesktopBotConnectionStatusDTO (+16 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - ".create_default"
Cohesion: 0.03
Nodes (41): Desktop Runtime, Notes, DesktopApp, get_default_discord_bot_url(), HttpDiscordBotClient, DiscordTTSService, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open() (+33 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.13
Nodes (3): _group(), PostgreSQLStreamNotificationRepository, test_pg_requires_driver_when_no_factory()

### Community 139 - ".claude/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 140 - "JSONStreamNotificationRepository"
Cohesion: 0.18
Nodes (4): JSONStreamNotificationRepository, load(), run(), _optional_int()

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

### Community 148 - "TestRateLimitPrecedesOverrideValidation"
Cohesion: 0.32
Nodes (3): TestRateLimitPrecedesOverrideValidation, check(), check()

### Community 149 - "Container"
Cohesion: 0.13
Nodes (7): Bot Runtime, Notes, Container, _streams_group(), TestContainerWiring, TestStreamNotificationsWiring, _write_env()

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

### Community 156 - "._gateway_session_id"
Cohesion: 0.47
Nodes (3): on_connect(), on_disconnect(), on_resumed()

### Community 157 - "AddStreamer"
Cohesion: 0.14
Nodes (14): 1. Contracts and decision logic (application), AddStreamer, AddStreamerStatus, ChannelLookup, ChannelRef, FakeProvider, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid() (+6 more)

### Community 158 - "0007. Adopt Argo CD For Kubernetes GitOps Deployments"
Cohesion: 0.33
Nodes (5): 0007. Adopt Argo CD For Kubernetes GitOps Deployments, Consequences, Context, Decision, Status

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 162 - "Handoff: one-command production deploy"
Cohesion: 0.22
Nodes (8): Documentation pass (Spencer), Goal, Handoff: one-command production deploy, Non-goals, Risk and routing, Scope, Validation, Verified facts (2026-11-28, v1.4.0 deploy)

### Community 163 - "create_system_tray_icon"
Cohesion: 0.17
Nodes (3): create_system_tray_icon(), SystemTrayIconAdapter, build_notification_service()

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

### Community 169 - ".test_worker_records_lock_loss_metric_when_guild_lock_is_lost"
Cohesion: 0.18
Nodes (5): _FakeSpan, _FakeSpanContext, start_consumer_span(), start_internal_span(), start_processing_for_item()

### Community 170 - "test_queue_worker_redis_integration.py"
Cohesion: 0.18
Nodes (10): _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator, redis_queue(), _require_redis_integration(), _seed_orphan_guild_lock(), _seed_orphan_processing_lease(), test_worker_recovers_after_orphan_guild_lock_expires() (+2 more)

### Community 171 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 172 - "FakeRepo"
Cohesion: 0.14
Nodes (5): announcer(), FakeRepo, provider(), repo(), list_subscriptions()

### Community 173 - "ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target"
Cohesion: 0.33
Nodes (6): ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target, Alternatives Considered, Consequences, Context, Decision, Status

### Community 174 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 175 - "FakeCursor"
Cohesion: 0.12
Nodes (5): FakeConnection, FakeCursor, pg(), pg_state(), repo()

### Community 177 - "Fish Audio TTS Engine"
Cohesion: 0.18
Nodes (10): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+2 more)

### Community 178 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Deletion targets the channel where the announcement was posted, Requirement: Listing shows registrations and live state, Requirement: No announcements without a configured channel, Requirement: Provider failures never delete announcements, Requirement: Renamed channels keep working, Scenario: Channel changed during a live stream (+5 more)

### Community 180 - ".github/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 182 - "_raises_typed_shutdown"
Cohesion: 0.22
Nodes (3): _raises_typed_shutdown(), wrapper(), is_shutdown_error()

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
Cohesion: 0.56
Nodes (8): fail(), log(), put(), remote(), require_iap_ssh_key(), vm-bootstrap-env.sh script, usage(), validate_app_dir()

### Community 188 - "opsx-explore.prompt.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

### Community 189 - "Load Testing"
Cohesion: 0.50
Nodes (3): Current Baseline, Load Testing, Local Run

### Community 190 - "Documentation Organization"
Cohesion: 0.50
Nodes (3): Documentation Organization, Quick examples, Rules

### Community 193 - "test_dependency_failure_modes.py"
Cohesion: 0.51
Nodes (6): _config(), _dependency(), test_readiness_reports_not_ready_when_postgres_is_unavailable(), test_readiness_reports_not_ready_when_queue_worker_is_stopped(), test_readiness_reports_not_ready_when_redis_ping_raises(), test_readiness_reports_postgres_ready_after_running_a_query()

### Community 194 - "ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine"
Cohesion: 0.29
Nodes (7): ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine, Alternatives considered, Consequences, Context, Decision, Revisit when, Status

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.07
Nodes (25): Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Goals / Non-Goals, Migration Plan, Open Questions, `rate` maps to `prosody.speed`, Risks / Trade-offs (+17 more)

### Community 196 - "release.sh"
Cohesion: 0.57
Nodes (7): check_ci_green(), fail(), log(), main(), preflight(), release.sh script, usage()

### Community 197 - "ADR 0002: Use Postgres For Production Bot Configuration"
Cohesion: 0.33
Nodes (5): ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context, Decision, Status

### Community 204 - "Requirement: Deploy over IAP"
Cohesion: 0.20
Nodes (9): ADDED Requirements, Requirement: Deploy over IAP, Requirement: One-command release, Scenario: IAP connection failure, Scenario: Pre-flight fails, Scenario: Pre-flight passes, Scenario: Remote deploy failure, Scenario: Successful deploy (+1 more)

### Community 205 - "ADR 0003: Use Redis For Queue Coordination"
Cohesion: 0.33
Nodes (5): ADR 0003: Use Redis For Queue Coordination, Consequences, Context, Decision, Status

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.09
Nodes (22): _fail_reads_of(), guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds() (+14 more)

### Community 213 - "ADR 0004: Use OpenTelemetry With No-Op Fallback"
Cohesion: 0.33
Nodes (5): ADR 0004: Use OpenTelemetry With No-Op Fallback, Consequences, Context, Decision, Status

### Community 223 - "ADR 0005: Require Staging And Rollback For Production Deploys"
Cohesion: 0.33
Nodes (5): ADR 0005: Require Staging And Rollback For Production Deploys, Consequences, Context, Decision, Status

### Community 224 - "ADR 0006: Use OpenTofu As The Infrastructure Baseline"
Cohesion: 0.33
Nodes (5): ADR 0006: Use OpenTofu As The Infrastructure Baseline, Consequences, Context, Decision, Status

### Community 225 - "add-stream-notifications/proposal.md"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Non-goals, What Changes, Why

### Community 226 - "NullSystemTrayIcon"
Cohesion: 0.20
Nodes (3): NullSystemTrayIcon, test_null_system_tray_icon_is_never_available(), test_system_tray_service_start_returns_false_when_unavailable()

### Community 230 - "FailingStorage"
Cohesion: 0.29
Nodes (3): FailingStorage, test_failed_delete_keeps_the_stored_config_in_effect(), test_failed_save_does_not_take_effect()

### Community 231 - "AudioQueueStatusDTO"
Cohesion: 0.29
Nodes (3): AudioQueueItemStatusDTO, AudioQueueStatusDTO, _build_status_dto()

### Community 232 - "Requirement: Streamers are registered by name or URL"
Cohesion: 0.33
Nodes (6): Requirement: Streamers are registered by name or URL, Scenario: Already registered, Scenario: Channel does not exist, Scenario: Register by name, Scenario: Register by URL, Scenario: Unsupported platform

### Community 235 - "TODO"
Cohesion: 0.29
Nodes (6): P2 - Inconsistent rules and reliability, P3 - Cohesion and size, P3 - Explicit contracts, P4 - Dead code, Suggested order, TODO

### Community 236 - "one-command-deploy/tasks.md"
Cohesion: 0.33
Nodes (5): 1. Scripts, 2. Documentation, 3. Validation, 4. Bootstrap over IAP (added after Pipe's review), 5. Follow-ups from Gard's review

### Community 238 - "Requirement: Announcement channel is configured per server"
Cohesion: 0.40
Nodes (5): Requirement: Announcement channel is configured per server, Scenario: Admin sets the channel, Scenario: Channel lacks bot permissions, Scenario: Default channel used when omitted, Scenario: No default channel available

### Community 239 - "Requirement: Unregistering removes the active announcement"
Cohesion: 0.40
Nodes (5): Requirement: Unregistering removes the active announcement, Scenario: Remove a channel that no longer exists on the platform, Scenario: Remove a renamed streamer, Scenario: Remove a streamer who is live, Scenario: Remove an unknown streamer

### Community 242 - "Requirement: Going live posts one announcement"
Cohesion: 0.50
Nodes (4): Requirement: Going live posts one announcement, Scenario: Server language is Portuguese, Scenario: Still live on later checks, Scenario: Streamer goes live

### Community 243 - "Requirement: Management commands require Manage Server"
Cohesion: 0.50
Nodes (4): Requirement: Management commands require Manage Server, Scenario: Any member lists streamers, Scenario: Command used outside a server, Scenario: Member without permission tries to register

### Community 245 - "test_discord_commands.py"
Cohesion: 0.20
Nodes (6): JoinVoiceChannelResult, LeaveVoiceChannelResult, DiscordJoinPresenter, DiscordLeavePresenter, TestDiscordJoinPresenter, TestDiscordLeavePresenter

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

### Community 251 - "_item_from_payload"
Cohesion: 0.47
Nodes (4): _item_from_payload(), _item_to_payload(), _request_from_payload(), _request_to_payload()

### Community 255 - "_FakePropagate"
Cohesion: 0.33
Nodes (3): _FakePropagate, test_runtime_marks_enabled_spans_as_errors(), test_runtime_wires_enabled_otel_providers_and_records_runtime_metrics()

### Community 265 - "one-command-deploy/proposal.md"
Cohesion: 0.50
Nodes (3): Impact, What Changes, Why

## Knowledge Gaps
- **662 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+657 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2279 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **80 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `container.py`, `pyttsx3_support.py`, `._clone_config`, `dto/__init__.py`, `TTSQueueOrchestrator`, `.create_default`, `entities.py`, `SpeakController`, `.save_config_async`, `AudioQueueItem`, `.generate_audio`, `Config`, `TestFishAudioEngine`, `test_postgres_config_storage.py`, `PostgreSQLConfigStorage`, `ConfigureTTSUseCase`, `logging`, `test_http_controllers.py`, `FileAudioCleanup`, `test_tts_queue_process_item_exits.py`, `._get_config_path`, `._process_item`, `test_tts_engines.py`, `GuildConfigRepository`, `DesktopAppConfig`, `pytest`, `test_speech_rate.py`, `DiscordSpeakRequestBuilder`, `add-fish-audio-engine/tasks.md`, `on_ready`, `fixture`, `TestTTSConfig`, `FailingStorage`, `.get_config`, `.__init__`, `JSONConfigStorage`, `._synthesize_to_file`, `_item_from_payload`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.125) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 51 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _662 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05191146881287726 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `container.py`, `RedisAudioQueue`, `TTSQueueOrchestrator`, `DiscordCommands`, `entities.py`, `PostgreSQLStreamNotificationRepository`, `AudioQueueItem`, `SpeakController`, `JSONStreamNotificationRepository`, `Config`, `VoiceContextController`, `PostgreSQLConfigStorage`, `._gateway_session_id`, `logging`, `test_http_controllers.py`, `BotQueueWorker`, `InMemoryBotRuntimeTelemetry`, `RuntimeTTSCatalog`, `FileAudioCleanup`, `GUIConfig`, `StreamPoller`, `test_tts_engines.py`, `GuildConfigRepository`, `IVoiceChannel`, `on_ready`, `StreamSubscription`, `discord_commands.py`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `BotReadinessProbe`, `DiscordStreamAnnouncer`, `JSONInterfaceLanguagePreferenceRepository`, `test_container_config_storage.py`, `JSONConfigStorage`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 21 INFERRED edges - model-reasoned connections that need verification._
- **Should `container.py` be split into smaller, more focused modules?**
  _Cohesion score 0.04847963281698221 - nodes in this community are weakly interconnected._