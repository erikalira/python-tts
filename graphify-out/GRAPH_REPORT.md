# Graph Report - python-tts  (2026-11-28)

## Corpus Check
- 336 files · ~216,252 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 4999 nodes · 10414 edges · 234 communities (162 shown, 72 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 794 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `053453ec`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- .create_default
- tts_services.py
- RedisAudioQueue
- TTSQueueOrchestrator
- StandardKeyboardMonitor
- RuntimeTelemetry
- DiscordCommands
- IAudioQueue
- SpeakController
- DiscordBotClient
- TestFishAudioEngine
- container.py
- Config
- DesktopAppLifecycleCoordinator
- TTSConfig
- HTTPServer
- MockVoiceChannel
- AudioQueueItem
- .__init__
- audio_queue.py
- TTSExecutionResult
- test_twitch_provider.py
- InitialSetupGUI
- SpeakTextUseCase
- ConfigureTTSUseCase
- settings_gui_dialog.py
- DesktopTTSBotClient
- HotkeyManagerLike
- bot.py
- DiscordVoiceChannelRepository
- adr/README.md
- StreamSubscription
- BotReadinessProbe
- TestDiscordCommands
- ADDED Requirements
- TTSCatalog
- RuntimeTTSCatalog
- AudioFile
- discord_presenters.py
- GUIConfig
- _BaseConfigEmbedBuilder
- Container
- DesktopAppMainWindow
- FishAudioEngine
- test_config_helpers.py
- DiscordVoiceChannel
- test_tts_engines.py
- DesktopBotGateway
- Small Cloud VM Deploy
- DesktopAppConfig
- HotkeyTextCaptureSession
- TestSpeakTextUseCase
- InMemoryConfigRepository
- FishAudioSettings
- DesktopConfigurationApplicationService
- IVoiceChannel
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- NotificationService
- test_main_window.py
- engines.py
- InMemoryBotRuntimeTelemetry
- Windows Bot Deploy With WinSW
- on_ready
- SystemTrayService
- test_opentelemetry_runtime.py
- StreamNotificationRepository
- Architecture Diagrams
- resolve_ffmpeg_executable
- DesktopAppUIRuntimeCoordinator
- quality_gates.py
- Disaster Recovery Drills
- _DesktopAppTTSStatusGateway
- test_bot_desktop_http_contract.py
- TestFishAudioIsAbsentFromCatalogAndDesktop
- test_stream_notifications.py
- DesktopAppMainWindowPresenter
- Environment Setup
- SystemTrayIcon
- dataclasses
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- .build
- test_config_dialogs.py
- Environment Configuration
- Testing
- Dependency Maintenance
- desktop_bot.py
- DesktopTTSExecutionService
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- Project Architecture - Windows Desktop App And Discord Bot
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- RemoveStreamer
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- JSONInterfaceLanguagePreferenceRepository
- ConfigureInterfaceLanguageUseCase
- Elite Upgrade Implementation Plan
- generate_architecture_diagrams.py
- http_controllers.py
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- Runtime Flows
- Deployment Guide
- dto/__init__.py
- _FakeProvider
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- application/stream_notifications.py
- Project Rules
- Fish Audio TTS Engine
- main_window.py
- vm-deploy.sh
- DesktopApp
- announcer_for
- Any
- PostgreSQLStreamNotificationRepository
- _FakeCounter
- .claude/agents/nova.md
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- test_bot_runtime_container.py
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- helix.py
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
- DiscordServerConfigCommandHandler
- TTSRequest
- pytest
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- ADDED Requirements
- .github/skills/openspec-explore/SKILL.md
- explore.md
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- DummyWidget
- add-fish-audio-engine/tasks.md
- test_stream_notification_repositories.py
- tts-hotkey-windows
- add-stream-notifications/proposal.md
- ADR 0005: Require Staging And Rollback For Production Deploys
- Requirement: Streamers are registered by name or URL
- AudioQueueStatusView
- RecordingOtelRuntime
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- settings.py
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- VoiceRuntimeStatus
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
- `Notes` --references--> `Container`  [INFERRED]
  docs/architecture/diagrams/bot-runtime.md → src/bot_runtime/container.py
- `D8. Settings` --references--> `Config`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/bot_runtime/settings.py
- `New Capabilities` --references--> `TTSConfig`  [INFERRED]
  openspec/changes/add-fish-audio-engine/proposal.md → src/core/entities.py

## Import Cycles
- None detected.

## Communities (234 total, 72 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - ".create_default"
Cohesion: 0.03
Nodes (33): get_default_discord_bot_url(), HttpDiscordBotClient, DesktopAppTTSService, DiscordTTSService, test_desktop_app_refresh_voice_context_uses_http_client(), test_desktop_app_save_configuration_from_ui_applies_changes(), test_desktop_app_send_test_message_requires_discord_identifiers(), test_desktop_app_send_test_message_returns_bot_error_details() (+25 more)

### Community 2 - "tts_services.py"
Cohesion: 0.03
Nodes (14): KeyboardHookBackend, is_pyttsx3_available(), Pyttsx3Adapter, create_desktop_application(), build_hotkey_manager(), build_tts_processor(), create_default_cleanup_service(), HotkeyService (+6 more)

### Community 3 - "RedisAudioQueue"
Cohesion: 0.13
Nodes (5): AudioQueueStatusDTO, _build_status_dto(), _normalize_guild_id(), _null_span_context, RedisAudioQueue

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.05
Nodes (23): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, VoiceChannelResolutionService, build_speak_use_case(), _build(), mock_audio_cleanup() (+15 more)

### Community 5 - "StandardKeyboardMonitor"
Cohesion: 0.04
Nodes (14): HotkeyManagerStatusDTO, HotkeyHandler, HotkeyManager, KeyboardMonitor, StandardKeyboardMonitor, test_create_desktop_application_wires_desktop_dependencies(), __init__(), test_hotkey_manager_status_before_initialization() (+6 more)

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.14
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "DiscordCommands"
Cohesion: 0.05
Nodes (22): D7. Presentation, DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config() (+14 more)

### Community 9 - "SpeakController"
Cohesion: 0.04
Nodes (15): SpeakTextResult, ConfigOverrideError, SpeakController, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item() (+7 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.13
Nodes (4): _FakeFishResponse, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "container.py"
Cohesion: 0.05
Nodes (10): NullRuntimeSpanContext, IAudioFileCleanup, IConfigRepository, IInputListener, IVoiceChannelRepository, IConfigStorage, list_pyttsx3_voices(), _normalize_voice_token() (+2 more)

### Community 13 - "Config"
Cohesion: 0.07
Nodes (39): Config, restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+31 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "TTSConfig"
Cohesion: 0.04
Nodes (8): TTSConfig, PostgreSQLConfigStorage, TestTTSConfig, FakeConnection, FakeCursor, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config(), test_postgres_storage_saves_and_loads_user_config()

### Community 16 - "HTTPServer"
Cohesion: 0.07
Nodes (14): _append_vary_origin(), HTTPServer, _null_span_context, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes() (+6 more)

### Community 17 - "MockVoiceChannel"
Cohesion: 0.08
Nodes (5): SecurityTestChannel, __init__(), MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService

### Community 18 - "AudioQueueItem"
Cohesion: 0.04
Nodes (14): _default_lock_renew_interval_seconds(), AudioQueueItem, InMemoryAudioQueue, RecordingTelemetry, _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_consumer_span() (+6 more)

### Community 19 - ".__init__"
Cohesion: 0.12
Nodes (4): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, VoiceContextController, TestVoiceContextController

### Community 20 - "audio_queue.py"
Cohesion: 0.11
Nodes (14): AudioQueueItemStatus, _item_from_payload(), _item_to_payload(), _request_from_payload(), _request_to_payload(), _build_item(), redis_queue(), _require_redis_integration() (+6 more)

### Community 21 - "TTSExecutionResult"
Cohesion: 0.03
Nodes (24): DesktopTTSFlowService, DesktopTTSStatusUseCase, DesktopTTSStatusDTO, DesktopTTSExecutionPort, SpeakTextExecutionUseCase, TTSExecutionResult, build_tts_engine_chain(), TTSDeliveryEngine (+16 more)

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.06
Nodes (40): LookupStatus, AiohttpTransport, HttpResponse, TransportError, assert_no_secret(), calls_to(), Clock, FakeTransport (+32 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.13
Nodes (7): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults()

### Community 24 - "SpeakTextUseCase"
Cohesion: 0.11
Nodes (5): Notes, Bot `/speak`, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.05
Nodes (8): ConfigureTTSUseCase, JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated, TestVoiceChannelUseCases

### Community 26 - "settings_gui_dialog.py"
Cohesion: 0.14
Nodes (3): ConfigInterface, ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank()

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.12
Nodes (3): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort

### Community 29 - "bot.py"
Cohesion: 0.12
Nodes (5): _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 31 - "adr/README.md"
Cohesion: 0.05
Nodes (32): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status, ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context (+24 more)

### Community 32 - "StreamSubscription"
Cohesion: 0.14
Nodes (4): StreamSubscription, _group(), load(), test_pg_remove_returns_deleted_row()

### Community 33 - "BotReadinessProbe"
Cohesion: 0.07
Nodes (16): BotDependencyReadinessDTO, BotReadinessConfig, BotReadinessProbe, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort, DatabaseCursorPort, DiscordClientReadinessPort (+8 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.06
Nodes (34): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Error classification, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: User-supplied voice identity (+26 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.14
Nodes (6): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "AudioFile"
Cohesion: 0.06
Nodes (7): AudioFile, FileAudioCleanup, Pyttsx3Engine, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration, generate_audio(), TestAudioFile

### Community 39 - "discord_presenters.py"
Cohesion: 0.14
Nodes (8): JoinVoiceChannelResult, LeaveVoiceChannelResult, DiscordJoinPresenter, DiscordLeavePresenter, DiscordSpeakPresenter, TestDiscordJoinPresenter, TestDiscordLeavePresenter, TestDiscordSpeakPresenter

### Community 40 - "GUIConfig"
Cohesion: 0.14
Nodes (3): GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "_BaseConfigEmbedBuilder"
Cohesion: 0.32
Nodes (3): 4. Validation and presentation, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler

### Community 42 - "Container"
Cohesion: 0.14
Nodes (14): Container, on_connect(), on_disconnect(), on_resumed(), _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend() (+6 more)

### Community 44 - "FishAudioEngine"
Cohesion: 0.09
Nodes (10): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, 10. Second review round applied, 8. Review findings applied (+2 more)

### Community 45 - "test_config_helpers.py"
Cohesion: 0.13
Nodes (16): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), test_build_updated_config_applies_new_values(), test_build_updated_config_preserves_existing_values_for_none_fields(), test_normalize_optional_text_returns_none_for_blank_value() (+8 more)

### Community 47 - "test_tts_engines.py"
Cohesion: 0.05
Nodes (21): Constraints, Context, Findings from implementation and review, Goals / Non-Goals, Measured facts, Migration Plan, Open Questions, Risks / Trade-offs (+13 more)

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.07
Nodes (26): Architecture, Deployment, Destroy, Disaster recovery, DNS and HTTPS, First deployment, Free-tier notes, GCP (+18 more)

### Community 50 - "DesktopAppConfig"
Cohesion: 0.04
Nodes (21): load_env_file(), main(), test_discord_request(), EnvironmentUpdater, DesktopAppConfig, DiscordConfig, get_default_bot_speak_token(), HotkeyConfig (+13 more)

### Community 51 - "HotkeyTextCaptureSession"
Cohesion: 0.11
Nodes (9): is_keyboard_backend_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_keyboard_hook_backend_delegates_to_keyboard_module(), test_keyboard_hook_backend_handles_missing_library_gracefully() (+1 more)

### Community 55 - "DesktopConfigurationApplicationService"
Cohesion: 0.07
Nodes (9): DesktopConfigEnvironment, DesktopConfigRepository, DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, test_handle_initial_configuration_applies_updated_config_through_application_service(), test_configuration_application_service_applies_config_side_effects(), test_configuration_application_service_delegates_validation(), test_configuration_application_service_keeps_applying_side_effects_when_save_fails() (+1 more)

### Community 59 - "docs/README.md"
Cohesion: 0.11
Nodes (9): Argo CD GitOps, Bot Runtime, Notes, Layer Overview, Notes, Architecture Diagram Sources, Files, Maintenance rule (+1 more)

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.15
Nodes (7): DiscordSpeakRequestBuilder, TTSConfigLookup, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.11
Nodes (39): AddStreamerResult, RemoveStreamerResult, StreamListing, supported_message_locales(), assert_logged_class_only(), build_real_commands(), interaction(), reply_text() (+31 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 65 - "test_main_window.py"
Cohesion: 0.13
Nodes (15): build_main_window(), DummyLabel, DummyRoot, DummyTextWidget, DummyVar, test_main_window_clear_logs_resets_widget_and_pushes_log(), test_main_window_drain_logs_appends_messages_and_reschedules(), test_main_window_drain_ui_actions_runs_callback_and_reschedules() (+7 more)

### Community 66 - "engines.py"
Cohesion: 0.16
Nodes (5): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), _remove_temp_audio_file(), configure_pyttsx3_engine()

### Community 67 - "InMemoryBotRuntimeTelemetry"
Cohesion: 0.22
Nodes (3): InMemoryBotRuntimeTelemetry, test_runtime_observability_snapshot_is_empty_when_no_data_exists(), test_runtime_observability_tracks_percentiles_and_error_rates()

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.10
Nodes (10): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready() (+2 more)

### Community 70 - "SystemTrayService"
Cohesion: 0.03
Nodes (22): SystemTrayStatusDTO, create_system_tray_icon(), is_system_tray_available(), NullSystemTrayIcon, PySystemTrayIcon, SystemTrayIconAdapter, build_notification_service(), ConsoleNotificationService (+14 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (12): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+4 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.06
Nodes (14): Desktop App, Discord Bot, Entry Points, Bot stream notifications (bot runtime only), ConfigureStreamsChannel, ListStreamers, StreamAnnouncer, StreamNotificationRepository (+6 more)

### Community 73 - "Architecture Diagrams"
Cohesion: 0.33
Nodes (6): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.19
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.10
Nodes (11): Desktop Runtime, Notes, DesktopAppRuntimeStatusDTO, DesktopAppUIRuntimeCoordinator, NotificationInfoPort, test_ui_runtime_coordinator_drains_queued_actions(), test_ui_runtime_coordinator_handle_configure_focuses_existing_window(), test_ui_runtime_coordinator_queues_actions() (+3 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.12
Nodes (28): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+20 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.07
Nodes (22): BotErrorResponseDTO, BotHealthResponseDTO, BotSpeakRequestDTO, BotVoiceContextResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport, _desktop_transport(), _FakeResponse (+14 more)

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.19
Nodes (31): StatusBatch, announcer(), live(), poller(), provider(), repo(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds() (+23 more)

### Community 82 - "DesktopAppMainWindowPresenter"
Cohesion: 0.18
Nodes (6): DesktopAppMainWindowPresenter, MainWindowMessage, test_main_window_presenter_builds_incomplete_config_message_with_local_fallback(), test_main_window_presenter_builds_invalid_value_message(), test_main_window_presenter_builds_ready_config_message(), test_main_window_presenter_builds_success_status()

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 86 - "dataclasses"
Cohesion: 0.07
Nodes (9): DiscordSpeakPreparationResult, VoiceRuntimeAvailability, normalize_fish_audio_reference_id(), _process(), DiscordAboutCommandHandler, DiscordMessageCatalog, escape_user_text(), supported_locales() (+1 more)

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - ".build"
Cohesion: 0.15
Nodes (3): DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort

### Community 91 - "test_config_dialogs.py"
Cohesion: 0.09
Nodes (16): build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, DummyVar, prevent_real_messageboxes(), test_gui_config_create_tabs_populates_variables(), test_gui_config_handle_voice_selection_updates_fields(), test_gui_config_save_config_saves_valid_configuration() (+8 more)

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
Cohesion: 0.13
Nodes (9): CheckDesktopBotConnectionUseCase, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway(), test_send_desktop_bot_test_message_requires_member_id() (+1 more)

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (9): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+1 more)

### Community 99 - ".claude/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 100 - "Project Architecture - Windows Desktop App And Discord Bot"
Cohesion: 0.17
Nodes (12): Config, Dependency Rules, Desktop App, Execution, Main Structure, Diagrams, Overview, Project Architecture - Windows Desktop App And Discord Bot (+4 more)

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "dana.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 103 - ".opencode/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 104 - "RemoveStreamer"
Cohesion: 0.16
Nodes (13): 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation), 6. Documentation, 7. Integration checks and reviews, Tasks, RemoveStreamer, RemoveStreamerStatus (+5 more)

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.08
Nodes (13): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D8. Settings, Decisions, AnnounceResult (+5 more)

### Community 108 - "JSONInterfaceLanguagePreferenceRepository"
Cohesion: 0.07
Nodes (9): JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete() (+1 more)

### Community 109 - "ConfigureInterfaceLanguageUseCase"
Cohesion: 0.11
Nodes (4): ConfigureInterfaceLanguageUseCase, InterfaceLanguagePreferenceResult, FakeInterfaceLanguagePreferenceRepository, record_defer()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "generate_architecture_diagrams.py"
Cohesion: 0.09
Nodes (13): sanitize_leak_prone_env(), tmp_path(), main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure(), DiagramTarget (+5 more)

### Community 112 - "http_controllers.py"
Cohesion: 0.06
Nodes (19): VoiceContextResult, RateLimiter, RateLimitRequest, RateLimitResult, InMemoryRateLimiter, HTTPSpeakPresenter, HTTPVoiceContextPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message() (+11 more)

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.15
Nodes (5): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice

### Community 116 - "Runtime Flows"
Cohesion: 0.15
Nodes (13): Design note, Desktop App flow, Desktop hotkey to speech, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities (+5 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 119 - "dto/__init__.py"
Cohesion: 0.05
Nodes (25): main(), migrate(), AudioQueueItemStatusDTO, BotReadinessResponseDTO, BotRuntimeErrorRateDTO, BotRuntimeObservabilityDTO, DesktopTTSServiceStatusDTO, DiscordVoiceChannelCacheStatsDTO (+17 more)

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 123 - "JSONStreamNotificationRepository"
Cohesion: 0.12
Nodes (8): JSONStreamNotificationRepository, change(), run(), apply(), change(), change(), change(), change()

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - ".claude/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.15
Nodes (13): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, `BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback`, Credential change note (+5 more)

### Community 128 - "application/stream_notifications.py"
Cohesion: 0.13
Nodes (15): AddStreamer, AddStreamerStatus, parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid() (+7 more)

### Community 129 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 130 - "Fish Audio TTS Engine"
Cohesion: 0.18
Nodes (10): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+2 more)

### Community 132 - "main_window.py"
Cohesion: 0.08
Nodes (9): ConfigurationService, build_action_buttons(), build_header(), build_help_section(), UILogHandler, test_ui_log_handler_reports_queue_errors(), test_configuration_service_falls_back_to_console_when_gui_is_disabled(), test_configuration_service_falls_back_to_console_when_gui_raises() (+1 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - "DesktopApp"
Cohesion: 0.04
Nodes (19): create_desktop_application(), DesktopApp, main(), DesktopAppStatusBuilder, DesktopAppHotkeyHandler, DesktopAppTTSProcessor, DesktopAppTTSResultPresenter, HotkeyEvent (+11 more)

### Community 135 - "announcer_for"
Cohesion: 0.15
Nodes (21): AnnounceFailure, DeleteOutcome, announcer_for(), FakeLanguageRepo, http_error(), messageable(), stream(), test_announcement_embed_has_name_title_category_and_link() (+13 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.15
Nodes (3): _optional_int(), PostgreSQLStreamNotificationRepository, test_pg_requires_driver_when_no_factory()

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

### Community 157 - "helix.py"
Cohesion: 0.09
Nodes (7): 1. Contracts and decision logic (application), ChannelLookup, ChannelRef, HttpTransport, _ProviderFailure, TwitchStreamStatusProvider, FakeProvider

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 161 - "BotQueueWorker"
Cohesion: 0.12
Nodes (3): BotQueueWorker, _null_span_context, QueueOrchestratorPort

### Community 162 - "StreamPoller"
Cohesion: 0.15
Nodes (13): PollSummary, PollPort, StreamPoller, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop(), test_first_check_does_not_wait_for_the_interval(), test_first_check_runs_immediately_then_repeats_each_interval() (+5 more)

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

### Community 169 - "TTSRequest"
Cohesion: 0.08
Nodes (4): TTSRequest, TestTTSRequest, FakeRedis, TestRedisAudioQueue

### Community 170 - "pytest"
Cohesion: 0.18
Nodes (10): _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator, redis_queue(), _require_redis_integration(), _seed_orphan_guild_lock(), _seed_orphan_processing_lease(), test_worker_recovers_after_orphan_guild_lock_expires() (+2 more)

### Community 171 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 173 - "ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target"
Cohesion: 0.33
Nodes (6): ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target, Alternatives Considered, Consequences, Context, Decision, Status

### Community 174 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 175 - "FakeCursor"
Cohesion: 0.12
Nodes (5): FakeConnection, FakeCursor, pg(), pg_state(), repo()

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

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.09
Nodes (21): Decisions, Fail closed at startup when the engine is selected without a key, `rate` maps to `prosody.speed`, User-supplied `reference_id` instead of a curated catalog, Validate identifier shape, not existence, Requirement: Configuration parameter mapping, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed (+13 more)

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.10
Nodes (18): guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds(), test_json_malformed_entry_is_skipped_without_losing_the_others() (+10 more)

### Community 225 - "add-stream-notifications/proposal.md"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Non-goals, What Changes, Why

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

### Community 240 - "settings.py"
Cohesion: 0.20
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
- **636 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+631 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2152 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **72 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `.create_default`, `tts_services.py`, `TTSQueueOrchestrator`, `SpeakController`, `TestFishAudioEngine`, `container.py`, `Config`, `AudioQueueItem`, `audio_queue.py`, `AudioFile`, `FishAudioEngine`, `test_tts_engines.py`, `DesktopAppConfig`, `InMemoryConfigRepository`, `.load_sync`, `DiscordSpeakRequestBuilder`, `engines.py`, `add-fish-audio-engine/tasks.md`, `on_ready`, `test_bot_desktop_http_contract.py`, `dataclasses`, `settings.py`, `http_controllers.py`, `dto/__init__.py`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.095) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _636 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `RedisAudioQueue`, `TTSQueueOrchestrator`, `DiscordCommands`, `IAudioQueue`, `PostgreSQLStreamNotificationRepository`, `SpeakController`, `container.py`, `Config`, `TTSConfig`, `AudioQueueItem`, `.__init__`, `test_bot_runtime_container.py`, `bot.py`, `DiscordVoiceChannelRepository`, `BotQueueWorker`, `BotReadinessProbe`, `StreamPoller`, `RuntimeTTSCatalog`, `AudioFile`, `test_tts_engines.py`, `FishAudioSettings`, `docs/README.md`, `InMemoryBotRuntimeTelemetry`, `on_ready`, `StreamNotificationRepository`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `DiscordStreamAnnouncer`, `JSONInterfaceLanguagePreferenceRepository`, `http_controllers.py`, `VoiceRuntimeStatus`, `dto/__init__.py`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `.create_default` be split into smaller, more focused modules?**
  _Cohesion score 0.03398058252427184 - nodes in this community are weakly interconnected._