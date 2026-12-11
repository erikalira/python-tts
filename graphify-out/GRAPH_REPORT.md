# Graph Report - python-tts  (2026-12-11)

## Corpus Check
- 354 files · ~227,813 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5281 nodes · 10984 edges · 283 communities (194 shown, 89 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 841 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `852ef9bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- container.py
- test_tts_queue_orchestrator_exits.py
- RedisAudioQueue
- TTSQueueOrchestrator
- dto/__init__.py
- tts_queue_orchestrator.py
- ._resolve_locale
- IAudioQueue
- SpeakTextResult
- AudioQueueItem
- TestFishAudioEngine
- engines.py
- Config
- DesktopAppLifecycleCoordinator
- FakeConnection
- Request
- TTSRequest
- FakeRedis
- VoiceContextController
- ConsoleNotificationService
- TTSDeliveryEngine
- test_twitch_provider.py
- test_config_dialogs.py
- test_discord_commands.py
- ConfigureTTSUseCase
- TTSCatalog
- DesktopTTSBotClient
- HotkeyManagerLike
- TestBotModule
- http_controllers.py
- ADR 0001: Record Architecture Decisions
- ConfigurationService
- generate_architecture_diagrams.py
- TestDiscordCommands
- ADDED Requirements
- unittest_mock
- RuntimeTTSCatalog
- FileAudioCleanup
- FakeDiscordChannel
- GUIConfig
- TTSConfigLookup
- test_notification_services.py
- StreamPoller
- test_tts_queue_failure_reporting.py
- test_config_helpers.py
- .play_audio
- test_tts_engines.py
- ConfigureTTSResult
- Small Cloud VM Deploy
- DesktopAppConfig
- desktop_app.py
- speak_use_case.py
- InMemoryConfigRepository
- DiscordBotHttpTransport
- ADDED Requirements
- AudioFile
- .create_default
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
- StreamNotificationRepository
- Requirements
- resolve_ffmpeg_executable
- ARCHITECTURE.md
- quality_gates.py
- Disaster Recovery Drills
- DiscordVoiceChannelRepository
- test_bot_desktop_http_contract.py
- DummyWidget
- test_stream_notifications.py
- HTTPServer
- HTTPSpeakPresenter
- Environment Setup
- SystemTrayIcon
- VoiceRuntimeStatus
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- DesktopTTSFlowService
- DummyRoot
- Environment Configuration
- Testing
- Dependency Maintenance
- normalize_fish_audio_reference_id
- DesktopTTSStatusDTO
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- .claude/agents/dana.md
- entities.py
- Release Checklist
- dana.agent.md
- .opencode/agents/dana.md
- DiscordBotClient
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- JSONInterfaceLanguagePreferenceRepository
- ConfigureInterfaceLanguageUseCase
- Elite Upgrade Implementation Plan
- Project Architecture - Windows Desktop App And Discord Bot
- RateLimitResult
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- DiscordCommands
- Deployment Guide
- fetch_observability_payload
- TTSConfig
- use_cases.py
- _FakeProvider
- add-fish-audio-engine/design.md
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- application/stream_notifications.py
- Runtime Flows
- NotificationService
- ConfigOverrideError
- DesktopAppUIRuntimeCoordinator
- vm-deploy.sh
- test_tts_services.py
- FakeLanguageRepo
- Any
- PostgreSQLStreamNotificationRepository
- TestConfigVoiceFallThrough
- .claude/agents/nova.md
- ._read_state
- Backup And Restore Database
- Desktop App Guide
- nova.agent.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- .opencode/agents/nova.md
- DiscordCommandTranslator
- Container
- TTSFallbackChain
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- explore.md
- AddStreamer
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- Handoff: one-command production deploy
- SystemTrayIconAdapter
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- Project Rules
- normalize_discord_locale
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- TestSpeakControllerConfigOverrideValidation
- Fish Audio TTS Engine
- ADDED Requirements
- __init__
- .github/skills/openspec-explore/SKILL.md
- _FakeCounter
- JoinVoiceChannelUseCase
- Chaos Testing
- Mutation Testing
- Infrastructure
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- BotReadinessProbe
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
- ._cors_middleware
- DesktopConfigEnvironment
- DiscordVoiceChannel
- Requirement: Streamers are registered by name or URL
- test_system_tray_service_start_returns_true_only_after_running_confirmation
- TODO
- one-command-deploy/tasks.md
- SecurityTestChannel
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- TTSEnginePort
- .__init__
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- language
- discord_presenters.py
- Requirement: Announcement state survives restarts
- Requirement: Discord-side failures are contained
- Requirement: Feature is optional and credentials stay private
- Requirement: Going offline deletes the announcement
- Requirement: Registrations are scoped per server and capped
- Any
- Proposal
- _null_span_context
- test_system_tray_service_start_returns_false_when_tray_thread_exits_early
- .autocomplete_registrations
- Requirement: Error classification
- one-command-deploy/proposal.md
- TestConfigOverrideErrorDoesNotLeakInternals
- Requirement: Configuration parameter mapping
- Requirement: Credential and model configuration
- Design
- Changelog
- Requirement: Configuration override validation on the HTTP entrypoint
- Requirement: Fish Audio engine selection
- .get_status
- Requirement: Voice identifier shape validation

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 168 edges
2. `AudioQueueItem` - 110 edges
3. `TTSRequest` - 90 edges
4. `Container` - 79 edges
5. `Config` - 75 edges
6. `RedisAudioQueue` - 70 edges
7. `DesktopApp` - 69 edges
8. `SpeakTextResult` - 68 edges
9. `SpeakController` - 68 edges
10. `TTSQueueOrchestrator` - 64 edges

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

## Communities (283 total, 89 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.09
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - "container.py"
Cohesion: 0.03
Nodes (13): _configure_logging(), main(), run(), AudioQueueHealthPort, BotReadinessConfig, ConfigRepositoryHealthPort, DiscordClientReadinessPort, QueueWorkerReadinessPort (+5 more)

### Community 2 - "test_tts_queue_orchestrator_exits.py"
Cohesion: 0.04
Nodes (21): Decisions, Error types live in `src/core/`, The adapter decides the type, VoiceChannelError, VoiceConnectionError, VoicePermissionError, FailingConfigRepository, failure_exits() (+13 more)

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.05
Nodes (15): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), TTSQueueOrchestrator, InMemoryAudioQueue, MockAudioCleanup, MockConfigRepository, MockTTSEngine (+7 more)

### Community 5 - "dto/__init__.py"
Cohesion: 0.03
Nodes (26): AudioQueueItemStatusDTO, BotDependencyReadinessDTO, BotHealthResponseDTO, BotReadinessResponseDTO, BotRuntimeErrorRateDTO, BotSpeakRequestDTO, DesktopTTSServiceStatusDTO, DiscordVoiceChannelCacheStatsDTO (+18 more)

### Community 6 - "tts_queue_orchestrator.py"
Cohesion: 0.07
Nodes (12): Stages return a failure value, one function records it, 1. Typed voice errors, 2. Split queue item processing, 3. Integration, Tasks, NullRuntimeSpan, NullRuntimeSpanContext, RuntimeSpan (+4 more)

### Community 7 - "._resolve_locale"
Cohesion: 0.14
Nodes (11): about(), config(), config_reset(), leave(), server_config(), server_config_reset(), speak(), streams_add() (+3 more)

### Community 9 - "SpeakTextResult"
Cohesion: 0.07
Nodes (9): SpeakTextResult, SpeakController, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), _FakeSpanContext (+1 more)

### Community 10 - "AudioQueueItem"
Cohesion: 0.04
Nodes (14): AudioQueueItem, RecordingTelemetry, _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_consumer_span(), start_internal_span(), start_processing_for_item() (+6 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.06
Nodes (12): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why, FishAudioEngine, _FakeFishResponse (+4 more)

### Community 12 - "engines.py"
Cohesion: 0.10
Nodes (9): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), _remove_temp_audio_file(), configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3VoiceLike (+1 more)

### Community 13 - "Config"
Cohesion: 0.06
Nodes (42): _clear_stale_dotenv_values(), Config, _load_environment_snapshot(), _read_dotenv_values(), restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup() (+34 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 17 - "TTSRequest"
Cohesion: 0.08
Nodes (6): VoiceChannelResolutionService, TTSRequest, MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService, TestTTSRequest

### Community 19 - "VoiceContextController"
Cohesion: 0.18
Nodes (4): VoiceContextQueryDTO, GetCurrentVoiceContextUseCase, VoiceContextController, TestVoiceContextController

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.06
Nodes (41): LookupStatus, AiohttpTransport, HttpResponse, HttpTransport, TransportError, assert_no_secret(), calls_to(), Clock (+33 more)

### Community 23 - "test_config_dialogs.py"
Cohesion: 0.10
Nodes (17): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, DummyVar, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults() (+9 more)

### Community 24 - "test_discord_commands.py"
Cohesion: 0.15
Nodes (5): DiscordLocaleResolver, supported_locales(), supported_message_locales(), TestDiscordI18n, test_streams_messages_exist_in_every_locale()

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.05
Nodes (7): TTSConfigurationData, ConfigureTTSUseCase, IConfigRepository, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 26 - "TTSCatalog"
Cohesion: 0.14
Nodes (4): TTSCatalog, DiscordAboutCommandHandler, DiscordConfigCommandHandler, DiscordMessageCatalog

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.09
Nodes (4): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort, NotificationInfoPort

### Community 30 - "http_controllers.py"
Cohesion: 0.11
Nodes (10): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+2 more)

### Community 31 - "ADR 0001: Record Architecture Decisions"
Cohesion: 0.33
Nodes (5): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status

### Community 32 - "ConfigurationService"
Cohesion: 0.10
Nodes (5): ConfigInterface, ConfigurationService, test_configuration_service_falls_back_to_console_when_gui_is_disabled(), test_configuration_service_falls_back_to_console_when_gui_raises(), test_configuration_service_uses_gui_when_preferred_and_available()

### Community 33 - "generate_architecture_diagrams.py"
Cohesion: 0.09
Nodes (13): sanitize_leak_prone_env(), tmp_path(), main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure(), DiagramTarget (+5 more)

### Community 35 - "ADDED Requirements"
Cohesion: 0.25
Nodes (7): ADDED Requirements, Requirement: Engine scope limited to the bot runtime, Requirement: Temporary audio lifecycle, Scenario: Cancelled synthesis removes its artifact, Scenario: Desktop engine picker omits Fish Audio, Scenario: Desktop reaches Fish Audio only through the bot, Scenario: Failed synthesis removes its artifact

### Community 36 - "unittest_mock"
Cohesion: 0.18
Nodes (4): InMemoryBotRuntimeTelemetry, test_bot_health_endpoint_smoke(), test_bot_observability_sli_baseline_smoke(), test_runtime_observability_snapshot_is_empty_when_no_data_exists()

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.08
Nodes (8): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, TestFishAudioIsAbsentFromCatalogAndDesktop, list_voice_options(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "FileAudioCleanup"
Cohesion: 0.08
Nodes (5): FileAudioCleanup, GTTSEngine, Pyttsx3Engine, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration

### Community 39 - "FakeDiscordChannel"
Cohesion: 0.14
Nodes (6): build_adapter(), connected_client(), FakeDiscordChannel, FakeVoiceClient, forbidden_error(), TestDiscordVoiceChannelErrors

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (4): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel()

### Community 42 - "test_notification_services.py"
Cohesion: 0.11
Nodes (5): PySystemTrayIcon, test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_py_system_tray_icon_uses_open_as_default_menu_action()

### Community 43 - "StreamPoller"
Cohesion: 0.15
Nodes (13): PollSummary, PollPort, StreamPoller, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop(), test_first_check_does_not_wait_for_the_interval(), test_first_check_runs_immediately_then_repeats_each_interval() (+5 more)

### Community 44 - "test_tts_queue_failure_reporting.py"
Cohesion: 0.10
Nodes (7): DepartedMemberResolution, FailingTTSEngine, FailingVoiceChannel, HangingVoiceChannel, process_failure(), RecordingTelemetry, TestVoicePlaybackFailureReporting

### Community 45 - "test_config_helpers.py"
Cohesion: 0.11
Nodes (18): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank(), test_build_updated_config_applies_new_values() (+10 more)

### Community 47 - "test_tts_engines.py"
Cohesion: 0.06
Nodes (11): 3. Runtime wiring, EdgeTTSEngine, FishAudioSettings, RoutedTTSEngine, TTSEngineFactory, TestEdgeTTSEngine, TestFishAudioSettingsDoNotDiscloseTheKey, TestGTTSEngine (+3 more)

### Community 48 - "ConfigureTTSResult"
Cohesion: 0.24
Nodes (4): 4. Validation and presentation, ConfigureTTSResult, _BaseConfigEmbedBuilder, DiscordServerConfigCommandHandler

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.06
Nodes (30): 1. Prerequisites, 2. Provision with OpenTofu, 3. Runtime env file, 4. First deploy, Access, Architecture, Destroy, Disaster recovery (+22 more)

### Community 50 - "DesktopAppConfig"
Cohesion: 0.04
Nodes (23): load_env_file(), main(), test_discord_request(), EnvironmentUpdater, DesktopAppConfig, DiscordConfig, get_default_bot_speak_token(), HotkeyConfig (+15 more)

### Community 51 - "desktop_app.py"
Cohesion: 0.03
Nodes (21): KeyboardHookBackend, is_pyttsx3_available(), Pyttsx3Adapter, create_system_tray_icon(), create_desktop_application(), build_hotkey_manager(), build_notification_service(), build_tts_processor() (+13 more)

### Community 52 - "speak_use_case.py"
Cohesion: 0.05
Nodes (8): Notes, Bot `/speak`, BotRuntimeObservabilityDTO, SpeakTextInputDTO, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry, TestSpeakTextUseCase

### Community 54 - "DiscordBotHttpTransport"
Cohesion: 0.22
Nodes (3): BotErrorResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 55 - "ADDED Requirements"
Cohesion: 0.10
Nodes (19): ADDED Requirements, Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Scenario: Connection attempt times out (+11 more)

### Community 56 - "AudioFile"
Cohesion: 0.03
Nodes (21): Goals / Non-Goals, VoiceChannelResolution, AudioFile, IAudioFileCleanup, IInputListener, ITTSEngine, IVoiceChannel, IVoiceChannelRepository (+13 more)

### Community 57 - ".create_default"
Cohesion: 0.03
Nodes (30): TTSExecutionResult, prepare_tts_text(), DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, DesktopApp, DesktopAppHotkeyHandler, DesktopAppTTSResultPresenter, HotkeyEvent (+22 more)

### Community 59 - "docs/README.md"
Cohesion: 0.20
Nodes (3): Argo CD GitOps, Architecture Decision Records, Index

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.22
Nodes (6): DiscordSpeakRequestBuilder, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.10
Nodes (55): AddStreamerResult, RemoveStreamerResult, StreamListing, announcer_for(), assert_logged_class_only(), build_real_commands(), http_error(), interaction() (+47 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "HotkeyTextCaptureSession"
Cohesion: 0.11
Nodes (9): is_keyboard_backend_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_keyboard_hook_backend_delegates_to_keyboard_module(), test_keyboard_hook_backend_handles_missing_library_gracefully() (+1 more)

### Community 65 - "DesktopAppMainWindow"
Cohesion: 0.05
Nodes (22): DesktopAppMainWindow, DesktopAppMainWindowPresenter, MainWindowMessage, build_main_window(), DummyLabel, DummyRoot, DummyTextWidget, DummyVar (+14 more)

### Community 66 - "DesktopBotGateway"
Cohesion: 0.06
Nodes (10): CheckDesktopBotConnectionUseCase, DesktopBotGateway, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway() (+2 more)

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.10
Nodes (14): Context, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation) (+6 more)

### Community 70 - "SystemTrayService"
Cohesion: 0.09
Nodes (4): SystemTrayService, test_system_tray_service_get_status_reflects_runtime(), test_system_tray_service_initialize_sets_handlers(), test_system_tray_service_notify_respects_configuration()

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (12): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+4 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.07
Nodes (4): Discord Bot, StreamAnnouncer, StreamNotificationRepository, StreamStatusProvider

### Community 73 - "Requirements"
Cohesion: 0.10
Nodes (19): Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Requirements, Scenario: Connection attempt times out (+11 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.24
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "ARCHITECTURE.md"
Cohesion: 0.11
Nodes (14): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist, Bot Runtime, Notes (+6 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.15
Nodes (23): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+15 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.14
Nodes (17): BotVoiceContextResponseDTO, _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload() (+9 more)

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.23
Nodes (28): StatusBatch, live(), poller(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds(), test_deletion_targets_the_channel_where_it_was_posted(), test_failed_batch_changes_nothing_and_counts_no_miss(), test_failed_platform_does_not_affect_other_platforms() (+20 more)

### Community 82 - "HTTPServer"
Cohesion: 0.15
Nodes (11): HTTPServer, test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes(), test_http_server_rejects_speak_preflight_for_unlisted_origin(), test_http_server_returns_503_when_readiness_provider_is_missing(), test_http_server_returns_503_when_readiness_provider_reports_not_ready() (+3 more)

### Community 83 - "HTTPSpeakPresenter"
Cohesion: 0.15
Nodes (5): VoiceContextResult, HTTPSpeakPresenter, HTTPVoiceContextPresenter, TestHTTPSpeakPresenter, TestHTTPVoiceContextPresenter

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 86 - "VoiceRuntimeStatus"
Cohesion: 0.10
Nodes (3): VoiceRuntimeAvailability, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 90 - "DesktopTTSFlowService"
Cohesion: 0.17
Nodes (5): DesktopTTSFlowService, FakeEngine, test_desktop_tts_flow_service_ignores_blank_text(), test_desktop_tts_flow_service_reports_unavailable_when_no_engine_is_available(), test_desktop_tts_flow_service_truncates_text_before_speaking()

### Community 91 - "DummyRoot"
Cohesion: 0.10
Nodes (7): build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, prevent_real_messageboxes(), test_gui_config_create_tabs_populates_variables(), test_gui_config_show_config_creates_window_and_returns_result(), test_initial_setup_gui_create_widgets_populates_variables()

### Community 92 - "Environment Configuration"
Cohesion: 0.13
Nodes (15): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres, Bundled Docker + Postgres + Redis Stack (+7 more)

### Community 93 - "Testing"
Cohesion: 0.07
Nodes (25): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Integration tests, Manual validation, Recommended Execution Flow, Running Integration Tests (+17 more)

### Community 94 - "Dependency Maintenance"
Cohesion: 0.12
Nodes (15): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+7 more)

### Community 95 - "normalize_fish_audio_reference_id"
Cohesion: 0.15
Nodes (4): DiscordSpeakPreparationResult, normalize_fish_audio_reference_id(), _VoiceSelection, TestFishAudioReferenceIdShape

### Community 96 - "DesktopTTSStatusDTO"
Cohesion: 0.05
Nodes (14): Desktop hotkey to speech, Shared flow examples, DesktopTTSStatusUseCase, DesktopTTSStatusDTO, SpeakTextExecutionUseCase, DesktopTTSExecutionService, KeyboardCleanupPort, _DesktopAppTTSStatusGateway (+6 more)

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.24
Nodes (9): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+1 more)

### Community 99 - ".claude/agents/dana.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 100 - "entities.py"
Cohesion: 0.09
Nodes (14): AudioQueueStatusDTO, AudioQueueItemStatus, _build_status_dto(), _item_from_payload(), _request_from_payload(), _build_item(), redis_queue(), _require_redis_integration() (+6 more)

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
Nodes (16): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D5. One check = `PollStreamsOnce`, a pure decision over fetched state, D6. Poller runtime in `bot_runtime/`, D8. Settings, Decisions (+8 more)

### Community 108 - "JSONInterfaceLanguagePreferenceRepository"
Cohesion: 0.07
Nodes (9): JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete() (+1 more)

### Community 109 - "ConfigureInterfaceLanguageUseCase"
Cohesion: 0.11
Nodes (4): ConfigureInterfaceLanguageUseCase, InterfaceLanguagePreferenceResult, FakeInterfaceLanguagePreferenceRepository, record_defer()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - "Project Architecture - Windows Desktop App And Discord Bot"
Cohesion: 0.14
Nodes (14): Config, Dependency Rules, Desktop App, Desktop App, Entry Points, Execution, Main Structure, Diagrams (+6 more)

### Community 112 - "RateLimitResult"
Cohesion: 0.14
Nodes (7): RateLimitResult, DiscordSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordSpeakPresenter, TestRateLimitPrecedesOverrideValidation, check(), check()

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.24
Nodes (5): DiscordStreamsCommandHandler, action(), action(), action(), escape_user_text()

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.47
Nodes (10): check_instance(), check_ssh_key(), fail(), log(), main(), remote(), require(), deploy-gcp.sh script (+2 more)

### Community 116 - "DiscordCommands"
Cohesion: 0.16
Nodes (3): DiscordCommands, join(), server_language()

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "fetch_observability_payload"
Cohesion: 0.33
Nodes (4): fetch_observability_payload(), _validate_http_url(), test_fetch_observability_payload_reads_live_endpoint(), test_fetch_observability_payload_rejects_non_http_urls()

### Community 119 - "TTSConfig"
Cohesion: 0.05
Nodes (16): main(), migrate(), TTSConfig, GuildConfigRepository, IConfigStorage, JSONConfigStorage, PostgreSQLConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss() (+8 more)

### Community 120 - "use_cases.py"
Cohesion: 0.07
Nodes (10): Bot stream notifications (bot runtime only), ConfigureStreamsChannel, ListStreamers, _ProviderFailure, TwitchStreamStatusProvider, StreamCommandUseCases, test_configure_channel_stores_it(), test_list_shows_channel_registrations_and_live_state() (+2 more)

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 122 - "add-fish-audio-engine/design.md"
Cohesion: 0.14
Nodes (12): Constraints, Context, Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Measured facts, Migration Plan, Open Questions (+4 more)

### Community 123 - "JSONStreamNotificationRepository"
Cohesion: 0.13
Nodes (8): JSONStreamNotificationRepository, change(), apply(), change(), change(), change(), change(), test_json_round_trip()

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
Cohesion: 0.14
Nodes (14): parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, RemoveStreamer, RemoveStreamerStatus, StreamSubscription, test_parse_streamer_input_accepts() (+6 more)

### Community 129 - "Runtime Flows"
Cohesion: 0.17
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 132 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.06
Nodes (14): Desktop Runtime, Notes, DesktopAppRuntimeStatusDTO, DesktopAppStatusBuilder, DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort, DesktopAppUIRuntimeCoordinator (+6 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - "test_tts_services.py"
Cohesion: 0.03
Nodes (30): build_tts_engine_chain(), get_default_discord_bot_url(), HttpDiscordBotClient, DesktopAppTTSService, DiscordTTSService, FakeDiscordBotClient, FakeEngine, test_build_tts_engine_chain_prefers_local_engine_when_configured() (+22 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.14
Nodes (3): _optional_int(), PostgreSQLStreamNotificationRepository, test_pg_requires_driver_when_no_factory()

### Community 139 - ".claude/agents/nova.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 140 - "._read_state"
Cohesion: 0.23
Nodes (3): _group(), load(), run()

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

### Community 148 - "DiscordCommandTranslator"
Cohesion: 0.20
Nodes (4): D7. Presentation, command_text(), DiscordCommandTranslator, test_streams_commands_are_translated_to_portuguese()

### Community 149 - "Container"
Cohesion: 0.06
Nodes (20): Container, on_connect(), on_disconnect(), on_resumed(), _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend() (+12 more)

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

### Community 156 - "explore.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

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

### Community 168 - "Project Rules"
Cohesion: 0.18
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 169 - "normalize_discord_locale"
Cohesion: 0.18
Nodes (3): _process(), command_translation(), normalize_discord_locale()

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
Cohesion: 0.25
Nodes (7): Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Privacy, What this engine does not do

### Community 178 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Deletion targets the channel where the announcement was posted, Requirement: Listing shows registrations and live state, Requirement: No announcements without a configured channel, Requirement: Provider failures never delete announcements, Requirement: Renamed channels keep working, Scenario: Channel changed during a live stream (+5 more)

### Community 180 - ".github/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 181 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 183 - "JoinVoiceChannelUseCase"
Cohesion: 0.09
Nodes (3): JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, TestVoiceChannelUseCases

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

### Community 193 - "BotReadinessProbe"
Cohesion: 0.10
Nodes (11): BotReadinessProbe, ConfigStorageHealthPort, DatabaseConnectionPort, DatabaseCursorPort, RedisHealthPort, _config(), _dependency(), test_readiness_reports_not_ready_when_postgres_connect_method_is_missing() (+3 more)

### Community 194 - "ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine"
Cohesion: 0.29
Nodes (7): ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine, Alternatives considered, Consequences, Context, Decision, Revisit when, Status

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.10
Nodes (13): 10. Second review round applied, 11. Open, with owners, 12. Third review round applied, 13. Production deploy (GCP e2-micro), 14. Still open, 1. Configuration and credentials, 5. Tests, 6. Deployment and documentation (+5 more)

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

### Community 226 - "NullSystemTrayIcon"
Cohesion: 0.20
Nodes (3): NullSystemTrayIcon, test_null_system_tray_icon_is_never_available(), test_system_tray_service_start_returns_false_when_unavailable()

### Community 232 - "Requirement: Streamers are registered by name or URL"
Cohesion: 0.33
Nodes (6): Requirement: Streamers are registered by name or URL, Scenario: Already registered, Scenario: Channel does not exist, Scenario: Register by name, Scenario: Register by URL, Scenario: Unsupported platform

### Community 235 - "TODO"
Cohesion: 0.29
Nodes (6): Only if a real need appears, P1, P2 - Inconsistent rules and reliability, P3, P4 - Dead code, TODO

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

### Community 244 - "language"
Cohesion: 0.25
Nodes (8): Anyone in a guild can choose the voice, Selecting a voice, The voice may not be yours, Requirement: User-supplied voice identity, Scenario: A one-off voice for a single utterance, Scenario: User configures an arbitrary voice model, Scenario: Voice autocomplete excludes Fish Audio, language()

### Community 245 - "discord_presenters.py"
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

### Community 252 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 256 - "Requirement: Error classification"
Cohesion: 0.29
Nodes (7): Requirement: Error classification, Scenario: Free model withdrawn or quota exhausted, Scenario: Invalid or revoked credential, Scenario: Network failure or timeout, Scenario: Request rejected as invalid, Scenario: Voice model unavailable, as actually observed, Scenario: Voice model unavailable, as documented

### Community 265 - "one-command-deploy/proposal.md"
Cohesion: 0.50
Nodes (3): Impact, What Changes, Why

### Community 268 - "Requirement: Configuration parameter mapping"
Cohesion: 0.40
Nodes (5): Requirement: Configuration parameter mapping, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed, Scenario: High rate stays within the accepted maximum, Scenario: Low rate clamped to the accepted minimum

### Community 269 - "Requirement: Credential and model configuration"
Cohesion: 0.40
Nodes (5): Requirement: Credential and model configuration, Scenario: Credential never disclosed, Scenario: Engine selected without a configured key, Scenario: Key absent but engine unused, Scenario: Model header always present

### Community 270 - "Design"
Cohesion: 0.40
Nodes (4): Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs

### Community 271 - "Changelog"
Cohesion: 0.50
Nodes (3): Changed, Changelog, Unreleased

### Community 272 - "Requirement: Configuration override validation on the HTTP entrypoint"
Cohesion: 0.50
Nodes (4): Requirement: Configuration override validation on the HTTP entrypoint, Scenario: Malformed Fish Audio voice in an override, Scenario: Unknown engine in an override, Scenario: Valid Fish Audio override accepted

### Community 273 - "Requirement: Fish Audio engine selection"
Cohesion: 0.50
Nodes (4): Requirement: Fish Audio engine selection, Scenario: Engine selected through environment, Scenario: Operator selects the engine at runtime, Scenario: Unresolvable voice still rejected

### Community 275 - "Requirement: Voice identifier shape validation"
Cohesion: 0.67
Nodes (3): Requirement: Voice identifier shape validation, Scenario: Malformed identifier rejected before any request, Scenario: Well-formed but nonexistent identifier accepted at config time

## Knowledge Gaps
- **706 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+701 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2292 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **89 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `container.py`, `test_tts_queue_orchestrator_exits.py`, `TTSQueueOrchestrator`, `dto/__init__.py`, `tts_queue_orchestrator.py`, `test_tts_services.py`, `SpeakTextResult`, `.save_config_async`, `TestFishAudioEngine`, `Requirement: Configuration parameter mapping`, `Config`, `engines.py`, `AudioQueueItem`, `ConfigureTTSUseCase`, `http_controllers.py`, `FileAudioCleanup`, `test_tts_engines.py`, `DesktopAppConfig`, `desktop_app.py`, `speak_use_case.py`, `InMemoryConfigRepository`, `AudioFile`, `.create_default`, `DiscordSpeakRequestBuilder`, `add-fish-audio-engine/tasks.md`, `on_ready`, `normalize_fish_audio_reference_id`, `TestTTSConfig`, `entities.py`, `.get_config`, `add-fish-audio-engine/design.md`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.128) - this node is a cross-community bridge._
- **Are the 49 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 49 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _706 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09292929292929293 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `container.py`, `RedisAudioQueue`, `TTSQueueOrchestrator`, `IAudioQueue`, `PostgreSQLStreamNotificationRepository`, `SpeakTextResult`, `Config`, `TTSRequest`, `VoiceContextController`, `http_controllers.py`, `BotQueueWorker`, `unittest_mock`, `RuntimeTTSCatalog`, `FileAudioCleanup`, `StreamPoller`, `test_tts_engines.py`, `BotReadinessProbe`, `on_ready`, `StreamNotificationRepository`, `ARCHITECTURE.md`, `DiscordVoiceChannelRepository`, `VoiceRuntimeStatus`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `DiscordStreamAnnouncer`, `JSONInterfaceLanguagePreferenceRepository`, `DiscordCommands`, `TTSConfig`, `use_cases.py`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 19 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 19 INFERRED edges - model-reasoned connections that need verification._
- **Should `container.py` be split into smaller, more focused modules?**
  _Cohesion score 0.03212496315944592 - nodes in this community are weakly interconnected._