# Graph Report - python-tts  (2026-11-28)

## Corpus Check
- 340 files · ~218,804 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5043 nodes · 10491 edges · 255 communities (173 shown, 82 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 798 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `eba23b34`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- test_tts_services.py
- logging
- RedisAudioQueue
- InMemoryAudioQueue
- dto/__init__.py
- RuntimeTelemetry
- DiscordCommands
- container.py
- SpeakController
- DiscordBotClient
- TestFishAudioEngine
- AudioFile
- Config
- DesktopAppLifecycleCoordinator
- PostgreSQLConfigStorage
- HTTPServer
- MockVoiceChannel
- AudioQueueItem
- test_http_controllers.py
- bootstrap.py
- TTSDeliveryEngine
- test_twitch_provider.py
- InitialSetupGUI
- discord_commands.py
- ConfigureTTSUseCase
- settings_gui_dialog.py
- DesktopTTSBotClient
- HotkeyManagerLike
- bot.py
- InMemoryRateLimiter
- ADR 0001: Record Architecture Decisions
- ._create_main_layout
- BotReadinessProbe
- TestDiscordCommands
- ADDED Requirements
- TTSRequest
- RuntimeTTSCatalog
- TestPyttsx3EngineIntegration
- DesktopAppConfig
- GUIConfig
- ConfigureTTSResult
- PySystemTrayIcon
- test_main_window.py
- FishAudioSettings
- test_config_helpers.py
- DiscordVoiceChannel
- engines.py
- DesktopAppMainWindowPresenter
- Small Cloud VM Deploy
- ConfigurationRepository
- KeyboardHookBackend
- TestSpeakTextUseCase
- InMemoryConfigRepository
- DiscordBotHttpTransport
- DesktopConfigEnvironment
- IVoiceChannel
- desktop_app.py
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- _DesktopAppTTSStatusGateway
- DesktopAppMainWindow
- DesktopBotGateway
- DesktopTTSExecutionPort
- Windows Bot Deploy With WinSW
- on_ready
- SystemTrayService
- test_opentelemetry_runtime.py
- StreamNotificationRepository
- resolve_ffmpeg_executable
- ARCHITECTURE.md
- quality_gates.py
- Disaster Recovery Drills
- RemoveStreamer
- test_bot_desktop_http_contract.py
- os
- test_stream_notifications.py
- generate_architecture_diagrams.py
- VoiceContextResult
- Environment Setup
- SystemTrayIcon
- TTSCatalog
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- .build
- test_config_dialogs.py
- Environment Configuration
- Testing
- Dependency Maintenance
- FakeDesktopBotGateway
- tts_runtime.py
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- Desktop App
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- test_use_cases.py
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- asyncio
- FakeInterfaceLanguagePreferenceRepository
- Elite Upgrade Implementation Plan
- _FakeCounter
- SpeakTextResult
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- manual_integration_check.py
- Deployment Guide
- ConfigureInterfaceLanguageUseCase
- TTSConfig
- Runtime Flows
- _FakeProvider
- pathlib
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- application/stream_notifications.py
- Project Rules
- NotificationService
- ConfigOverrideError
- DesktopAppUIRuntimeCoordinator
- vm-deploy.sh
- .create_default
- FakeLanguageRepo
- Any
- PostgreSQLStreamNotificationRepository
- TestConfigVoiceFallThrough
- .claude/agents/nova.md
- StreamSubscription
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- TestRateLimitPrecedesOverrideValidation
- Container
- add-fish-audio-engine/proposal.md
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- ._register_events
- helix.py
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- Handoff: one-command production deploy
- get_config_directory
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- TTSEngine
- EdgeTTSEngine
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- TestSpeakControllerConfigOverrideValidation
- SendDesktopBotTestMessageUseCase
- ADDED Requirements
- __init__
- .github/skills/openspec-explore/SKILL.md
- restore_process_environment
- explore.md
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine
- add-fish-audio-engine/tasks.md
- release.sh
- ADR 0002: Use Postgres For Production Bot Configuration
- ADR 0003: Use Redis For Queue Coordination
- test_stream_notification_repositories.py
- ADR 0004: Use OpenTelemetry With No-Op Fallback
- tts-hotkey-windows
- ADR 0005: Require Staging And Rollback For Production Deploys
- ADR 0006: Use OpenTofu As The Infrastructure Baseline
- add-stream-notifications/proposal.md
- CheckDesktopBotConnectionUseCase
- FetchDesktopBotVoiceContextUseCase
- DummyTextWidget
- _FakeFishSession
- Requirement: Streamers are registered by name or URL
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- settings.py
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- test_discord_presenters.py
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

## Communities (255 total, 82 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - "test_tts_services.py"
Cohesion: 0.04
Nodes (24): DesktopTTSFlowService, DesktopTTSStatusUseCase, build_tts_engine_chain(), TTSFallbackChain, DesktopAppTTSService, DiscordTTSService, FakeEngine, test_desktop_tts_flow_service_ignores_blank_text() (+16 more)

### Community 2 - "logging"
Cohesion: 0.05
Nodes (9): BotSpeakRequestDTO, is_system_tray_available(), UILogHandler, configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3EngineLike, Pyttsx3VoiceLike (+1 more)

### Community 3 - "RedisAudioQueue"
Cohesion: 0.08
Nodes (16): AudioQueueStatusDTO, AudioQueueItemStatus, _build_status_dto(), _item_from_payload(), _item_to_payload(), _normalize_guild_id(), _null_span_context, RedisAudioQueue (+8 more)

### Community 4 - "InMemoryAudioQueue"
Cohesion: 0.04
Nodes (27): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), SpeakTextInputDTO, TTSQueueOrchestrator, VoiceChannelResolutionService, InMemoryAudioQueue, build_speak_use_case() (+19 more)

### Community 5 - "dto/__init__.py"
Cohesion: 0.03
Nodes (24): AudioQueueItemStatusDTO, BotHealthResponseDTO, BotReadinessResponseDTO, BotRuntimeErrorRateDTO, DesktopTTSServiceStatusDTO, DiscordVoiceChannelCacheStatsDTO, HotkeyManagerStatusDTO, HotkeyServiceStatusDTO (+16 more)

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.13
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "DiscordCommands"
Cohesion: 0.10
Nodes (14): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+6 more)

### Community 8 - "container.py"
Cohesion: 0.03
Nodes (9): JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, AudioQueueStatusView, IAudioFileCleanup, IAudioQueue, IConfigRepository, IInputListener, IVoiceChannelRepository (+1 more)

### Community 9 - "SpeakController"
Cohesion: 0.07
Nodes (3): SpeakController, TestConfigOverrideErrorDoesNotLeakInternals, TestSpeakController

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.12
Nodes (4): _FakeFishResponse, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "AudioFile"
Cohesion: 0.06
Nodes (13): Requirement: Configuration parameter mapping, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed, Scenario: High rate stays within the accepted maximum, Scenario: Low rate clamped to the accepted minimum, 5. Tests, AudioFile, GTTSEngine (+5 more)

### Community 13 - "Config"
Cohesion: 0.07
Nodes (39): Config, restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+31 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "PostgreSQLConfigStorage"
Cohesion: 0.07
Nodes (9): main(), migrate(), IConfigStorage, PostgreSQLConfigStorage, FakeConnection, FakeCursor, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config() (+1 more)

### Community 16 - "HTTPServer"
Cohesion: 0.07
Nodes (14): _append_vary_origin(), HTTPServer, _null_span_context, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes() (+6 more)

### Community 17 - "MockVoiceChannel"
Cohesion: 0.08
Nodes (5): SecurityTestChannel, __init__(), MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService

### Community 18 - "AudioQueueItem"
Cohesion: 0.05
Nodes (4): AudioQueueItem, RecordingTelemetry, FakeRedis, TestRedisAudioQueue

### Community 19 - "test_http_controllers.py"
Cohesion: 0.11
Nodes (6): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, VoiceContextController, _FakeSpan, _FakeSpanContext, TestVoiceContextController

### Community 20 - "bootstrap.py"
Cohesion: 0.07
Nodes (11): Pyttsx3Adapter, create_system_tray_icon(), create_desktop_application(), build_notification_service(), build_tts_processor(), DesktopAppTTSProcessor, ConsoleNotificationService, LocalPyTTSX3Engine (+3 more)

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.05
Nodes (41): LookupStatus, AiohttpTransport, HttpResponse, HttpTransport, TransportError, assert_no_secret(), calls_to(), Clock (+33 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.13
Nodes (8): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults(), test_initial_setup_gui_skip_discord_sets_result_and_destroys_root()

### Community 24 - "discord_commands.py"
Cohesion: 0.06
Nodes (13): D7. Presentation, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability, DiscordAboutCommandHandler, command_text(), DiscordCommandTranslator, DiscordLocaleResolver, DiscordMessageCatalog (+5 more)

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.06
Nodes (6): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated, TestVoiceChannelUseCases

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.12
Nodes (3): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort

### Community 29 - "bot.py"
Cohesion: 0.12
Nodes (5): _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 30 - "InMemoryRateLimiter"
Cohesion: 0.16
Nodes (9): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+1 more)

### Community 31 - "ADR 0001: Record Architecture Decisions"
Cohesion: 0.33
Nodes (5): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status

### Community 32 - "._create_main_layout"
Cohesion: 0.24
Nodes (3): build_action_buttons(), build_header(), build_help_section()

### Community 33 - "BotReadinessProbe"
Cohesion: 0.06
Nodes (17): BotDependencyReadinessDTO, AudioQueueHealthPort, BotReadinessConfig, BotReadinessProbe, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort, DatabaseCursorPort (+9 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.04
Nodes (45): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+37 more)

### Community 36 - "TTSRequest"
Cohesion: 0.04
Nodes (18): Notes, BotRuntimeObservabilityDTO, NullRuntimeSpanContext, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry, TTSRequest, load() (+10 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.08
Nodes (8): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 39 - "DesktopAppConfig"
Cohesion: 0.08
Nodes (3): EnvironmentUpdater, DesktopAppConfig, ConfigurationValidator

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (4): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "ConfigureTTSResult"
Cohesion: 0.14
Nodes (8): 12. Third review round applied, 4. Validation and presentation, ConfigureTTSResult, TTSConfigurationData, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, DiscordServerConfigCommandHandler, _VoiceSelection

### Community 43 - "test_main_window.py"
Cohesion: 0.18
Nodes (14): build_main_window(), DummyLabel, DummyRoot, DummyVar, test_main_window_clear_logs_resets_widget_and_pushes_log(), test_main_window_drain_logs_appends_messages_and_reschedules(), test_main_window_drain_ui_actions_runs_callback_and_reschedules(), test_main_window_handle_refresh_voice_context_updates_voice_context_message() (+6 more)

### Community 45 - "test_config_helpers.py"
Cohesion: 0.13
Nodes (16): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), test_build_updated_config_applies_new_values(), test_build_updated_config_preserves_existing_values_for_none_fields(), test_normalize_optional_text_returns_none_for_blank_value() (+8 more)

### Community 47 - "engines.py"
Cohesion: 0.05
Nodes (16): Constraints, Context, Measured facts, 10. Second review round applied, 3. Runtime wiring, 8. Review findings applied, ITTSEngine, _cleanup_temp_audio_file_when_done() (+8 more)

### Community 48 - "DesktopAppMainWindowPresenter"
Cohesion: 0.19
Nodes (6): DesktopAppMainWindowPresenter, MainWindowMessage, test_main_window_presenter_builds_incomplete_config_message_with_local_fallback(), test_main_window_presenter_builds_invalid_value_message(), test_main_window_presenter_builds_ready_config_message(), test_main_window_presenter_builds_success_status()

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.07
Nodes (29): 1. Prerequisites, 2. Provision with OpenTofu, 3. Runtime env file, 4. First deploy, Access, Architecture, Destroy, Disaster recovery (+21 more)

### Community 50 - "ConfigurationRepository"
Cohesion: 0.12
Nodes (8): DiscordConfig, HotkeyConfig, InterfaceConfig, NetworkConfig, ConfigurationRepository, test_configuration_repository_loads_defaults_when_file_missing(), test_configuration_repository_returns_defaults_on_invalid_json(), test_hotkey_config_keys_property()

### Community 51 - "KeyboardHookBackend"
Cohesion: 0.06
Nodes (13): is_keyboard_backend_available(), KeyboardHookBackend, create_default_cleanup_service(), HotkeyCaptureResult, HotkeyTextCaptureSession, KeyboardCleanupService, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text() (+5 more)

### Community 54 - "DiscordBotHttpTransport"
Cohesion: 0.10
Nodes (6): BotErrorResponseDTO, _process(), DiscordBotHttpResponse, DiscordBotHttpTransport, command_translation(), normalize_discord_locale()

### Community 56 - "IVoiceChannel"
Cohesion: 0.05
Nodes (3): VoiceChannelResolution, IVoiceChannel, DiscordVoiceChannelRepository

### Community 57 - "desktop_app.py"
Cohesion: 0.05
Nodes (14): DesktopConfigurationSaveResultDTO, DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, create_desktop_application(), main(), DesktopAppStatusBuilder, ConfigurationService, test_configuration_application_service_applies_config_side_effects() (+6 more)

### Community 59 - "docs/README.md"
Cohesion: 0.20
Nodes (3): Argo CD GitOps, Architecture Decision Records, Index

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.12
Nodes (8): DiscordSpeakPreparationResult, DiscordSpeakRequestBuilder, TTSConfigLookup, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.09
Nodes (58): AddStreamerResult, RemoveStreamerResult, StreamListing, __init__(), announcer_for(), assert_logged_class_only(), build_real_commands(), handler() (+50 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "_DesktopAppTTSStatusGateway"
Cohesion: 0.14
Nodes (3): is_pyttsx3_available(), _DesktopAppTTSStatusGateway, test_pyttsx3_adapter_reports_availability_from_module_state()

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.10
Nodes (10): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready() (+2 more)

### Community 70 - "SystemTrayService"
Cohesion: 0.04
Nodes (14): SystemTrayStatusDTO, NullSystemTrayIcon, SystemTrayService, test_null_system_tray_icon_is_never_available(), test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_py_system_tray_icon_uses_open_as_default_menu_action() (+6 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (12): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+4 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.06
Nodes (14): Desktop App, Discord Bot, Entry Points, Bot `/speak`, Bot stream notifications (bot runtime only), Shared flow examples, ConfigureStreamsChannel, ListStreamers (+6 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.19
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "ARCHITECTURE.md"
Cohesion: 0.08
Nodes (24): Dependency Rules, Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist, Execution (+16 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.12
Nodes (27): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+19 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 78 - "RemoveStreamer"
Cohesion: 0.16
Nodes (13): 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation), 6. Documentation, 7. Integration checks and reviews, Tasks, RemoveStreamer, RemoveStreamerStatus (+5 more)

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.14
Nodes (17): BotVoiceContextResponseDTO, _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload() (+9 more)

### Community 80 - "os"
Cohesion: 0.23
Nodes (4): load_env_file(), main(), test_discord_request(), get_default_bot_speak_token()

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.23
Nodes (28): StatusBatch, live(), poller(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds(), test_deletion_targets_the_channel_where_it_was_posted(), test_failed_batch_changes_nothing_and_counts_no_miss(), test_failed_platform_does_not_affect_other_platforms() (+20 more)

### Community 82 - "generate_architecture_diagrams.py"
Cohesion: 0.24
Nodes (6): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index()

### Community 83 - "VoiceContextResult"
Cohesion: 0.26
Nodes (3): VoiceContextResult, HTTPVoiceContextPresenter, TestHTTPVoiceContextPresenter

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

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
Cohesion: 0.07
Nodes (18): build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, DummyVar, DummyWidget, prevent_real_messageboxes(), test_console_config_keeps_existing_values_when_inputs_are_blank(), test_gui_config_create_tabs_populates_variables() (+10 more)

### Community 92 - "Environment Configuration"
Cohesion: 0.13
Nodes (15): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres, Bundled Docker + Postgres + Redis Stack (+7 more)

### Community 93 - "Testing"
Cohesion: 0.07
Nodes (25): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Integration tests, Manual validation, Recommended Execution Flow, Running Integration Tests (+17 more)

### Community 94 - "Dependency Maintenance"
Cohesion: 0.12
Nodes (15): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+7 more)

### Community 96 - "tts_runtime.py"
Cohesion: 0.04
Nodes (21): Desktop hotkey to speech, DesktopTTSStatusDTO, SpeakTextExecutionUseCase, TTSExecutionResult, prepare_tts_text(), DesktopAppHotkeyHandler, DesktopAppTTSResultPresenter, DesktopTTSExecutionService (+13 more)

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (9): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+1 more)

### Community 99 - ".claude/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 100 - "Desktop App"
Cohesion: 0.50
Nodes (4): Config, Desktop App, Runtime, TTS And Hotkeys

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "dana.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 103 - ".opencode/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.08
Nodes (15): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D8. Settings, Decisions, AnnounceFailure (+7 more)

### Community 108 - "asyncio"
Cohesion: 0.05
Nodes (22): PollSummary, PollPort, StreamPoller, JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop() (+14 more)

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 112 - "SpeakTextResult"
Cohesion: 0.12
Nodes (11): SpeakTextResult, RateLimitResult, DiscordSpeakPresenter, HTTPSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item() (+3 more)

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.12
Nodes (7): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice, StreamCommandUseCases, escape_user_text()

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.49
Nodes (9): check_instance(), fail(), log(), main(), remote(), require(), deploy-gcp.sh script, usage() (+1 more)

### Community 116 - "manual_integration_check.py"
Cohesion: 0.21
Nodes (5): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure()

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 119 - "TTSConfig"
Cohesion: 0.04
Nodes (10): TTSConfig, GuildConfigRepository, JSONConfigStorage, TestTTSConfig, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss() (+2 more)

### Community 120 - "Runtime Flows"
Cohesion: 0.17
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 123 - "JSONStreamNotificationRepository"
Cohesion: 0.12
Nodes (7): JSONStreamNotificationRepository, change(), run(), apply(), change(), change(), change()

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
Nodes (16): AddStreamer, AddStreamerStatus, parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid() (+8 more)

### Community 129 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 132 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.11
Nodes (9): DesktopAppRuntimeStatusDTO, DesktopAppUIRuntimeCoordinator, NotificationInfoPort, test_ui_runtime_coordinator_drains_queued_actions(), test_ui_runtime_coordinator_handle_configure_focuses_existing_window(), test_ui_runtime_coordinator_queues_actions(), test_ui_runtime_coordinator_show_status_focuses_existing_window(), test_ui_runtime_coordinator_show_status_notifies_when_window_is_closed() (+1 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - ".create_default"
Cohesion: 0.03
Nodes (31): DesktopApp, get_default_discord_bot_url(), HttpDiscordBotClient, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), test_desktop_runtime_startup_and_minimum_flow_smoke(), test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open(), test_desktop_app_handle_configure_rejects_invalid_config(), test_desktop_app_handle_configure_updates_services() (+23 more)

### Community 139 - ".claude/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 140 - "StreamSubscription"
Cohesion: 0.11
Nodes (5): StreamSubscription, _group(), change(), _optional_int(), test_pg_remove_returns_deleted_row()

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
Cohesion: 0.11
Nodes (15): Container, _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend(), test_container_uses_inmemory_audio_queue_by_default(), test_container_uses_json_storage_when_configured(), test_container_uses_postgres_storage_when_configured() (+7 more)

### Community 150 - "add-fish-audio-engine/proposal.md"
Cohesion: 0.29
Nodes (6): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why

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

### Community 156 - "._register_events"
Cohesion: 0.38
Nodes (3): on_connect(), on_disconnect(), on_resumed()

### Community 157 - "helix.py"
Cohesion: 0.10
Nodes (6): 1. Contracts and decision logic (application), ChannelLookup, ChannelRef, _ProviderFailure, TwitchStreamStatusProvider, FakeProvider

### Community 158 - "0007. Adopt Argo CD For Kubernetes GitOps Deployments"
Cohesion: 0.33
Nodes (5): 0007. Adopt Argo CD For Kubernetes GitOps Deployments, Consequences, Context, Decision, Status

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 161 - "BotQueueWorker"
Cohesion: 0.05
Nodes (13): BotQueueWorker, _default_lock_renew_interval_seconds(), _null_span_context, QueueOrchestratorPort, _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_consumer_span() (+5 more)

### Community 162 - "Handoff: one-command production deploy"
Cohesion: 0.22
Nodes (8): Documentation pass (Spencer), Goal, Handoff: one-command production deploy, Non-goals, Risk and routing, Scope, Validation, Verified facts (2026-11-28, v1.4.0 deploy)

### Community 163 - "get_config_directory"
Cohesion: 0.22
Nodes (3): get_config_directory(), test_get_config_directory_windows(), test_get_config_directory_windows_reuses_legacy_directory()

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

### Community 177 - "SendDesktopBotTestMessageUseCase"
Cohesion: 0.36
Nodes (4): SendDesktopBotTestMessageUseCase, test_send_desktop_bot_test_message_delegates_to_gateway(), test_send_desktop_bot_test_message_requires_member_id(), test_send_desktop_bot_test_message_returns_last_error_message()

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

### Community 194 - "ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine"
Cohesion: 0.29
Nodes (7): ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine, Alternatives considered, Consequences, Context, Decision, Revisit when, Status

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.10
Nodes (18): Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Goals / Non-Goals, Migration Plan, Open Questions, `rate` maps to `prosody.speed`, Risks / Trade-offs (+10 more)

### Community 196 - "release.sh"
Cohesion: 0.57
Nodes (6): fail(), log(), main(), preflight(), release.sh script, usage()

### Community 197 - "ADR 0002: Use Postgres For Production Bot Configuration"
Cohesion: 0.33
Nodes (5): ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context, Decision, Status

### Community 205 - "ADR 0003: Use Redis For Queue Coordination"
Cohesion: 0.33
Nodes (5): ADR 0003: Use Redis For Queue Coordination, Consequences, Context, Decision, Status

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.10
Nodes (18): guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds(), test_json_malformed_entry_is_skipped_without_losing_the_others() (+10 more)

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

### Community 245 - "test_discord_presenters.py"
Cohesion: 0.16
Nodes (7): JoinVoiceChannelResult, LeaveVoiceChannelResult, ResultBase, DiscordJoinPresenter, DiscordLeavePresenter, TestDiscordJoinPresenter, TestDiscordLeavePresenter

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
- **655 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+650 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2176 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **82 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `logging`, `RedisAudioQueue`, `InMemoryAudioQueue`, `dto/__init__.py`, `.create_default`, `container.py`, `SpeakController`, `TestFishAudioEngine`, `AudioFile`, `Config`, `PostgreSQLConfigStorage`, `AudioQueueItem`, `test_http_controllers.py`, `bootstrap.py`, `add-fish-audio-engine/proposal.md`, `TTSRequest`, `TestPyttsx3EngineIntegration`, `DesktopAppConfig`, `EdgeTTSEngine`, `engines.py`, `ConfigurationRepository`, `InMemoryConfigRepository`, `DiscordSpeakRequestBuilder`, `add-fish-audio-engine/tasks.md`, `on_ready`, `settings.py`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _655 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `RedisAudioQueue`, `InMemoryAudioQueue`, `DiscordCommands`, `container.py`, `PostgreSQLStreamNotificationRepository`, `SpeakController`, `AudioFile`, `Config`, `PostgreSQLConfigStorage`, `test_http_controllers.py`, `discord_commands.py`, `._register_events`, `bot.py`, `InMemoryRateLimiter`, `BotQueueWorker`, `BotReadinessProbe`, `TTSRequest`, `RuntimeTTSCatalog`, `FishAudioSettings`, `IVoiceChannel`, `on_ready`, `StreamNotificationRepository`, `ARCHITECTURE.md`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `DiscordStreamAnnouncer`, `asyncio`, `DiscordStreamsCommandHandler`, `TTSConfig`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_tts_services.py` be split into smaller, more focused modules?**
  _Cohesion score 0.039144835892803376 - nodes in this community are weakly interconnected._