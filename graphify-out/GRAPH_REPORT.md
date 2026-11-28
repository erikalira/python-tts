# Graph Report - python-tts  (2026-11-28)

## Corpus Check
- 337 files · ~217,506 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5014 nodes · 10447 edges · 242 communities (168 shown, 74 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 796 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `628b6c18`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- .create_default
- pyttsx3_support.py
- RedisAudioQueue
- InMemoryAudioQueue
- tts_services.py
- RuntimeTelemetry
- DiscordCommands
- tests/conftest.py
- SpeakController
- DiscordBotClient
- TestFishAudioEngine
- container.py
- Config
- DesktopAppLifecycleCoordinator
- asyncio
- HTTPServer
- TTSRequest
- test_queue_worker.py
- http_controllers.py
- audio_queue.py
- desktop_tts.py
- test_twitch_provider.py
- InitialSetupGUI
- test_discord_commands.py
- ConfigureTTSUseCase
- settings_gui_dialog.py
- DesktopTTSBotClient
- HotkeyManagerLike
- bot.py
- InMemoryRateLimiter
- adr/README.md
- test_inmemory_queue_load_baseline_records_throughput
- readiness.py
- TestDiscordCommands
- ADDED Requirements
- TTSCatalog
- RuntimeTTSCatalog
- Pyttsx3Engine
- application/rate_limiting.py
- GUIConfig
- ConfigureTTSResult
- test_container_config_storage.py
- RateLimitResult
- FishAudioEngine
- test_config_helpers.py
- DiscordVoiceChannel
- AudioFile
- fixture
- Small Cloud VM Deploy
- ConfigurationRepository
- HotkeyTextCaptureSession
- SpeakTextInputDTO
- TTSConfig
- DiscordBotHttpTransport
- DesktopAppConfig
- IVoiceChannel
- DesktopTTSFlowService
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- DesktopTTSStatusDTO
- DesktopAppMainWindow
- JSONInterfaceLanguagePreferenceRepository
- DesktopTTSExecutionPort
- Windows Bot Deploy With WinSW
- on_ready
- SystemTrayService
- test_opentelemetry_runtime.py
- StreamSubscription
- Architecture Diagrams
- os
- diagrams/README.md
- quality_gates.py
- Disaster Recovery Drills
- TTSFallbackChain
- test_bot_desktop_http_contract.py
- test_discord_connection.py
- test_stream_notifications.py
- test_audio_queue_redis_integration.py
- IConfigStorage
- Environment Setup
- SystemTrayIcon
- discord_commands.py
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- .__init__
- test_config_dialogs.py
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
- PostgreSQLInterfaceLanguagePreferenceRepository
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- test_interface_language_preferences.py
- ConfigureInterfaceLanguageUseCase
- Elite Upgrade Implementation Plan
- manual_integration_check.py
- HTTPSpeakPresenter
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- Runtime Flows
- Deployment Guide
- TTSEnginePort
- GuildConfigRepository
- KeyboardMonitor
- _FakeProvider
- TTSEngine
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- application/stream_notifications.py
- Project Rules
- Fish Audio TTS Engine
- _null_span_context
- dto/__init__.py
- vm-deploy.sh
- DesktopApp
- FakeLanguageRepo
- Any
- PostgreSQLStreamNotificationRepository
- TestStreamPollerLifecycle
- .claude/agents/nova.md
- ._read_state
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- FakeCursor
- Container
- SecurityTestChannel
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- .__init__
- helix.py
- IInputListener
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- StreamPoller
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- _FakePropagate
- AudioQueueItem
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- TestSpeakControllerConfigOverrideValidation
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
- ITTSEngine
- test_stream_notification_repositories.py
- tts-hotkey-windows
- add-stream-notifications/proposal.md
- ADR 0005: Require Staging And Rollback For Production Deploys
- Requirement: Streamers are registered by name or URL
- AudioQueueStatusView
- RecordingOtelRuntime
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- .__init__
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- .__init__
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

## Communities (242 total, 74 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - ".create_default"
Cohesion: 0.03
Nodes (35): get_default_discord_bot_url(), HttpDiscordBotClient, DesktopAppTTSService, DiscordTTSService, test_desktop_app_refresh_voice_context_uses_http_client(), test_desktop_app_save_configuration_from_ui_applies_changes(), test_desktop_app_send_test_message_requires_discord_identifiers(), test_desktop_app_send_test_message_returns_bot_error_details() (+27 more)

### Community 2 - "pyttsx3_support.py"
Cohesion: 0.10
Nodes (6): configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3EngineLike, Pyttsx3VoiceLike, _voice_matches()

### Community 4 - "InMemoryAudioQueue"
Cohesion: 0.06
Nodes (13): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, InMemoryAudioQueue, MockAudioCleanup, MockConfigRepository, MockTTSEngine (+5 more)

### Community 5 - "tts_services.py"
Cohesion: 0.03
Nodes (24): HotkeyManagerStatusDTO, is_keyboard_backend_available(), KeyboardHookBackend, Pyttsx3Adapter, create_desktop_application(), build_hotkey_manager(), build_tts_processor(), create_default_cleanup_service() (+16 more)

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.10
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "DiscordCommands"
Cohesion: 0.10
Nodes (14): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+6 more)

### Community 8 - "tests/conftest.py"
Cohesion: 0.04
Nodes (11): Notes, Bot `/speak`, BotRuntimeObservabilityDTO, NullRuntimeSpanContext, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry, IAudioFileCleanup (+3 more)

### Community 9 - "SpeakController"
Cohesion: 0.06
Nodes (10): SpeakTextResult, SpeakController, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), TestBearerTokenParsing (+2 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.10
Nodes (5): _FakeFishResponse, _FakeFishSession, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "container.py"
Cohesion: 0.07
Nodes (4): sanitize_leak_prone_env(), tmp_path(), _write_report(), restore_process_environment()

### Community 13 - "Config"
Cohesion: 0.07
Nodes (39): Config, restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+31 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "asyncio"
Cohesion: 0.15
Nodes (7): main(), migrate(), PostgreSQLConfigStorage, FakeConnection, test_postgres_storage_deletes_config(), test_postgres_storage_saves_and_loads_config(), test_postgres_storage_saves_and_loads_user_config()

### Community 16 - "HTTPServer"
Cohesion: 0.06
Nodes (14): _append_vary_origin(), HTTPServer, _null_span_context, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes() (+6 more)

### Community 17 - "TTSRequest"
Cohesion: 0.06
Nodes (7): VoiceChannelResolutionService, TTSRequest, MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService, TestAudioQueueItemTiming, TestTTSRequest

### Community 18 - "test_queue_worker.py"
Cohesion: 0.08
Nodes (10): _default_lock_renew_interval_seconds(), _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_consumer_span(), start_internal_span(), start_processing_for_item(), __init__() (+2 more)

### Community 19 - "http_controllers.py"
Cohesion: 0.08
Nodes (8): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, ConfigOverrideError, VoiceContextController, _FakeSpan, _FakeSpanContext, TestConfigOverrideErrorInvariants, TestVoiceContextController

### Community 20 - "audio_queue.py"
Cohesion: 0.15
Nodes (8): AudioQueueItemStatusDTO, AudioQueueStatusDTO, AudioQueueItemStatus, _build_status_dto(), _item_from_payload(), _item_to_payload(), _request_from_payload(), _request_to_payload()

### Community 21 - "desktop_tts.py"
Cohesion: 0.15
Nodes (3): build_tts_engine_chain(), TTSDeliveryEngine, TTSDeliveryEngineWithError

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.06
Nodes (40): LookupStatus, AiohttpTransport, HttpResponse, TransportError, assert_no_secret(), calls_to(), Clock, FakeTransport (+32 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.13
Nodes (8): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults(), test_initial_setup_gui_skip_discord_sets_result_and_destroys_root()

### Community 24 - "test_discord_commands.py"
Cohesion: 0.07
Nodes (11): _process(), command_text(), command_translation(), DiscordCommandTranslator, DiscordLocaleResolver, normalize_discord_locale(), supported_locales(), supported_message_locales() (+3 more)

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.08
Nodes (5): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 26 - "settings_gui_dialog.py"
Cohesion: 0.11
Nodes (3): ConfigInterface, ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank()

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.12
Nodes (3): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort

### Community 29 - "bot.py"
Cohesion: 0.12
Nodes (5): _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 30 - "InMemoryRateLimiter"
Cohesion: 0.17
Nodes (9): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+1 more)

### Community 31 - "adr/README.md"
Cohesion: 0.05
Nodes (32): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status, ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context (+24 more)

### Community 32 - "test_inmemory_queue_load_baseline_records_throughput"
Cohesion: 0.67
Nodes (3): load(), test_inmemory_queue_load_baseline_records_backpressure(), test_inmemory_queue_load_baseline_records_throughput()

### Community 33 - "readiness.py"
Cohesion: 0.06
Nodes (18): BotDependencyReadinessDTO, BotReadinessResponseDTO, AudioQueueHealthPort, BotReadinessConfig, BotReadinessProbe, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort (+10 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.06
Nodes (34): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Error classification, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: User-supplied voice identity (+26 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.08
Nodes (9): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, TestConfigVoiceFallThrough, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values() (+1 more)

### Community 38 - "Pyttsx3Engine"
Cohesion: 0.07
Nodes (7): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), Pyttsx3Engine, _remove_temp_audio_file(), TestGTTSEngineIntegration, TestPyttsx3EngineIntegration

### Community 39 - "application/rate_limiting.py"
Cohesion: 0.14
Nodes (7): JoinVoiceChannelResult, LeaveVoiceChannelResult, ResultBase, DiscordJoinPresenter, DiscordLeavePresenter, TestDiscordJoinPresenter, TestDiscordLeavePresenter

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (4): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "ConfigureTTSResult"
Cohesion: 0.15
Nodes (7): 4. Validation and presentation, ConfigureTTSResult, TTSConfigurationData, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, DiscordServerConfigCommandHandler, _VoiceSelection

### Community 42 - "test_container_config_storage.py"
Cohesion: 0.23
Nodes (10): _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend(), test_container_uses_inmemory_audio_queue_by_default(), test_container_uses_json_storage_when_configured(), test_container_uses_postgres_storage_when_configured(), test_container_uses_redis_audio_queue_when_configured() (+2 more)

### Community 43 - "RateLimitResult"
Cohesion: 0.14
Nodes (7): RateLimitResult, DiscordSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordSpeakPresenter, TestRateLimitPrecedesOverrideValidation, check(), check()

### Community 44 - "FishAudioEngine"
Cohesion: 0.09
Nodes (8): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, 10. Second review round applied, FishAudioEngine

### Community 45 - "test_config_helpers.py"
Cohesion: 0.13
Nodes (16): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), test_build_updated_config_applies_new_values(), test_build_updated_config_preserves_existing_values_for_none_fields(), test_normalize_optional_text_returns_none_for_blank_value() (+8 more)

### Community 47 - "AudioFile"
Cohesion: 0.06
Nodes (14): 5. Tests, AudioFile, FileAudioCleanup, FishAudioSettings, GTTSEngine, RoutedTTSEngine, TTSEngineFactory, TestAudioFile (+6 more)

### Community 48 - "fixture"
Cohesion: 0.10
Nodes (11): build_speak_use_case(), _build(), mock_audio_cleanup(), mock_audio_queue(), mock_channel_repository(), mock_config_repository(), mock_tts_catalog(), mock_tts_engine() (+3 more)

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.07
Nodes (27): Architecture, Deployment, Destroy, Disaster recovery, DNS and HTTPS, First deployment, Free-tier notes, GCP (+19 more)

### Community 50 - "ConfigurationRepository"
Cohesion: 0.07
Nodes (12): DiscordConfig, HotkeyConfig, InterfaceConfig, NetworkConfig, get_config_directory(), ConfigurationRepository, test_configuration_repository_loads_defaults_when_file_missing(), test_configuration_repository_returns_defaults_on_invalid_json() (+4 more)

### Community 51 - "HotkeyTextCaptureSession"
Cohesion: 0.08
Nodes (9): is_pyttsx3_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, _DesktopAppTTSStatusGateway, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_pyttsx3_adapter_raises_when_library_is_unavailable() (+1 more)

### Community 52 - "SpeakTextInputDTO"
Cohesion: 0.09
Nodes (3): SpeakTextInputDTO, prepare_tts_text(), TestSpeakTextUseCase

### Community 53 - "TTSConfig"
Cohesion: 0.05
Nodes (4): TTSConfig, InMemoryConfigRepository, TestTTSConfig, TestInMemoryConfigRepository

### Community 54 - "DiscordBotHttpTransport"
Cohesion: 0.22
Nodes (3): BotErrorResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 55 - "DesktopAppConfig"
Cohesion: 0.03
Nodes (20): DesktopConfigEnvironment, DesktopConfigRepository, DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, EnvironmentUpdater, DesktopAppConfig, ConfigurationValidator, ConfigurationService (+12 more)

### Community 57 - "DesktopTTSFlowService"
Cohesion: 0.17
Nodes (5): DesktopTTSFlowService, FakeEngine, test_desktop_tts_flow_service_ignores_blank_text(), test_desktop_tts_flow_service_reports_unavailable_when_no_engine_is_available(), test_desktop_tts_flow_service_truncates_text_before_speaking()

### Community 59 - "docs/README.md"
Cohesion: 0.15
Nodes (4): Argo CD GitOps, Generated Architecture Diagrams, When to use generated diagrams, Shared TTS Core

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.12
Nodes (8): DiscordSpeakPreparationResult, DiscordSpeakRequestBuilder, TTSConfigLookup, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.10
Nodes (55): AddStreamerResult, RemoveStreamerResult, StreamListing, announcer_for(), assert_logged_class_only(), build_real_commands(), http_error(), interaction() (+47 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "DesktopTTSStatusDTO"
Cohesion: 0.16
Nodes (5): DesktopTTSStatusUseCase, DesktopTTSStatusDTO, test_desktop_tts_status_use_case_builds_status_payload(), test_desktop_tts_status_use_case_builds_status_payload(), test_speak_text_execution_use_case_delegates_to_tts_service()

### Community 65 - "DesktopAppMainWindow"
Cohesion: 0.05
Nodes (22): DesktopAppMainWindow, DesktopAppMainWindowPresenter, MainWindowMessage, build_main_window(), DummyLabel, DummyRoot, DummyTextWidget, DummyVar (+14 more)

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.08
Nodes (18): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 2. Persistence, 3. Twitch provider (+10 more)

### Community 70 - "SystemTrayService"
Cohesion: 0.02
Nodes (23): SystemTrayStatusDTO, create_system_tray_icon(), is_system_tray_available(), NullSystemTrayIcon, PySystemTrayIcon, SystemTrayIconAdapter, build_notification_service(), ConsoleNotificationService (+15 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.09
Nodes (13): _FakeCounter, _FakeHistogram, _FakeMeter, _FakeMetricExporter, _FakeMetricReader, _FakeResource, _FakeSpanExporter, _FakeSpanKind (+5 more)

### Community 72 - "StreamSubscription"
Cohesion: 0.06
Nodes (12): Bot stream notifications (bot runtime only), RemoveStreamer, RemoveStreamerStatus, StreamAnnouncer, StreamNotificationRepository, StreamStatusProvider, StreamSubscription, test_remove_channel_that_no_longer_exists_on_the_platform() (+4 more)

### Community 73 - "Architecture Diagrams"
Cohesion: 0.33
Nodes (6): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist

### Community 74 - "os"
Cohesion: 0.08
Nodes (18): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index(), get_default_bot_speak_token(), has_ffmpeg_runtime() (+10 more)

### Community 75 - "diagrams/README.md"
Cohesion: 0.15
Nodes (9): Bot Runtime, Notes, Desktop Runtime, Notes, Layer Overview, Notes, Architecture Diagram Sources, Files (+1 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.08
Nodes (31): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+23 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.13
Nodes (18): BotHealthResponseDTO, BotVoiceContextResponseDTO, _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload() (+10 more)

### Community 80 - "test_discord_connection.py"
Cohesion: 0.25
Nodes (3): load_env_file(), main(), test_discord_request()

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.19
Nodes (32): AnnounceFailure, StatusBatch, announcer(), live(), poller(), provider(), repo(), subscribe() (+24 more)

### Community 82 - "test_audio_queue_redis_integration.py"
Cohesion: 0.35
Nodes (4): _build_item(), test_redis_queue_expires_completed_items_and_rewrites_history(), test_redis_queue_preserves_fifo_and_refreshes_positions(), test_redis_queue_uses_real_lock_and_processing_lease_semantics()

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 86 - "discord_commands.py"
Cohesion: 0.12
Nodes (4): VoiceRuntimeAvailability, VoiceRuntimeStatus, DiscordAboutCommandHandler, DiscordMessageCatalog

### Community 87 - "generated/README.md"
Cohesion: 0.14
Nodes (8): Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files, Generated Architecture Diagrams, Regeneration

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - ".__init__"
Cohesion: 0.12
Nodes (4): DesktopAppStatusBuilder, DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort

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

### Community 95 - "DesktopBotGateway"
Cohesion: 0.05
Nodes (10): CheckDesktopBotConnectionUseCase, DesktopBotGateway, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway() (+2 more)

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

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.08
Nodes (15): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D7. Presentation, D8. Settings, Decisions (+7 more)

### Community 108 - "test_interface_language_preferences.py"
Cohesion: 0.13
Nodes (7): FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete(), test_postgres_user_language_read_exception_does_not_cache_missing_locale()

### Community 109 - "ConfigureInterfaceLanguageUseCase"
Cohesion: 0.09
Nodes (4): ConfigureInterfaceLanguageUseCase, InterfaceLanguagePreferenceResult, FakeInterfaceLanguagePreferenceRepository, record_defer()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "manual_integration_check.py"
Cohesion: 0.21
Nodes (5): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure()

### Community 112 - "HTTPSpeakPresenter"
Cohesion: 0.15
Nodes (5): VoiceContextResult, HTTPSpeakPresenter, HTTPVoiceContextPresenter, TestHTTPSpeakPresenter, TestHTTPVoiceContextPresenter

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.13
Nodes (6): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice, escape_user_text()

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.56
Nodes (8): fail(), log(), main(), require(), resolve_host(), deploy-gcp.sh script, usage(), wait_for_release()

### Community 116 - "Runtime Flows"
Cohesion: 0.18
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 119 - "GuildConfigRepository"
Cohesion: 0.07
Nodes (8): GuildConfigRepository, JSONConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss(), test_update_config_async_user_scope_does_not_mutate_guild_cache(), test_user_scope_fallback_returns_isolated_copy_of_guild_cache()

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

### Community 128 - "application/stream_notifications.py"
Cohesion: 0.06
Nodes (23): Discord Bot, AddStreamer, AddStreamerStatus, ConfigureStreamsChannel, ListStreamers, parse_streamer_input(), _parse_url(), ParsedStreamerInput (+15 more)

### Community 129 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 130 - "Fish Audio TTS Engine"
Cohesion: 0.18
Nodes (10): Anyone in a guild can choose the voice, Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, Selecting a voice (+2 more)

### Community 132 - "dto/__init__.py"
Cohesion: 0.03
Nodes (25): BotRuntimeErrorRateDTO, BotSpeakRequestDTO, DesktopAppRuntimeStatusDTO, DesktopTTSServiceStatusDTO, DiscordVoiceChannelCacheStatsDTO, HotkeyServiceStatusDTO, DesktopBotActionResultDTO, DesktopBotConnectionStatusDTO (+17 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - "DesktopApp"
Cohesion: 0.03
Nodes (23): Desktop hotkey to speech, Shared flow examples, SpeakTextExecutionUseCase, TTSExecutionResult, DesktopApp, DesktopAppHotkeyHandler, DesktopAppTTSResultPresenter, HotkeyEvent (+15 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.12
Nodes (4): _group(), _optional_int(), PostgreSQLStreamNotificationRepository, test_pg_requires_driver_when_no_factory()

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

### Community 149 - "Container"
Cohesion: 0.15
Nodes (5): Container, _streams_group(), TestContainerWiring, TestStreamNotificationsWiring, _write_env()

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
Cohesion: 0.10
Nodes (7): 1. Contracts and decision logic (application), ChannelLookup, ChannelRef, HttpTransport, _ProviderFailure, TwitchStreamStatusProvider, FakeProvider

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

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

### Community 168 - "_FakePropagate"
Cohesion: 0.33
Nodes (3): _FakePropagate, test_runtime_marks_enabled_spans_as_errors(), test_runtime_wires_enabled_otel_providers_and_records_runtime_metrics()

### Community 169 - "AudioQueueItem"
Cohesion: 0.05
Nodes (5): AudioQueueItem, RecordingTelemetry, FakeRedis, TestRedisAudioQueue, test_runtime_observability_tracks_percentiles_and_error_rates()

### Community 170 - "test_queue_worker_redis_integration.py"
Cohesion: 0.25
Nodes (8): _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator, _seed_orphan_guild_lock(), _seed_orphan_processing_lease(), test_worker_recovers_after_orphan_guild_lock_expires(), test_worker_recovers_after_orphan_processing_lease_expires(), test_workers_compete_for_same_guild_without_parallel_processing()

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

### Community 195 - "ITTSEngine"
Cohesion: 0.05
Nodes (33): Constraints, Context, Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Goals / Non-Goals, Measured facts, Migration Plan (+25 more)

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.10
Nodes (19): guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds(), test_json_malformed_entry_is_skipped_without_losing_the_others() (+11 more)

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

### Community 240 - ".__init__"
Cohesion: 0.21
Nodes (3): _clear_stale_dotenv_values(), _load_environment_snapshot(), _read_dotenv_values()

### Community 242 - "Requirement: Going live posts one announcement"
Cohesion: 0.50
Nodes (4): Requirement: Going live posts one announcement, Scenario: Server language is Portuguese, Scenario: Still live on later checks, Scenario: Streamer goes live

### Community 243 - "Requirement: Management commands require Manage Server"
Cohesion: 0.50
Nodes (4): Requirement: Management commands require Manage Server, Scenario: Any member lists streamers, Scenario: Command used outside a server, Scenario: Member without permission tries to register

### Community 245 - ".__init__"
Cohesion: 0.07
Nodes (5): JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, normalize_fish_audio_reference_id(), TestFishAudioReferenceIdShape, TestVoiceChannelUseCases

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
- **637 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+632 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2158 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **74 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `.create_default`, `pyttsx3_support.py`, `dto/__init__.py`, `InMemoryAudioQueue`, `RuntimeTelemetry`, `tts_services.py`, `tests/conftest.py`, `SpeakController`, `TestFishAudioEngine`, `container.py`, `Config`, `asyncio`, `http_controllers.py`, `audio_queue.py`, `.get_config`, `Pyttsx3Engine`, `FishAudioEngine`, `AudioFile`, `fixture`, `.save_config_async`, `ConfigurationRepository`, `SpeakTextInputDTO`, `DesktopAppConfig`, `DiscordSpeakRequestBuilder`, `ITTSEngine`, `on_ready`, `IConfigStorage`, `.__init__`, `GuildConfigRepository`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.124) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _637 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `application/stream_notifications.py`, `RedisAudioQueue`, `InMemoryAudioQueue`, `DiscordCommands`, `tests/conftest.py`, `PostgreSQLStreamNotificationRepository`, `TestStreamPollerLifecycle`, `SpeakController`, `container.py`, `Config`, `asyncio`, `TTSRequest`, `http_controllers.py`, `bot.py`, `InMemoryRateLimiter`, `BotQueueWorker`, `readiness.py`, `StreamPoller`, `RuntimeTTSCatalog`, `test_container_config_storage.py`, `DiscordVoiceChannel`, `AudioFile`, `JSONInterfaceLanguagePreferenceRepository`, `on_ready`, `StreamSubscription`, `os`, `diagrams/README.md`, `quality_gates.py`, `IConfigStorage`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `PostgreSQLInterfaceLanguagePreferenceRepository`, `DiscordStreamAnnouncer`, `GuildConfigRepository`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `.create_default` be split into smaller, more focused modules?**
  _Cohesion score 0.034266133637921185 - nodes in this community are weakly interconnected._