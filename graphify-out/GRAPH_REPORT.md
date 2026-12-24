# Graph Report - python-tts  (2026-12-23)

## Corpus Check
- 394 files · ~257,394 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5811 nodes · 12049 edges · 312 communities (225 shown, 87 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 943 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e9f6ec5f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- InMemoryAudioQueue
- pytest
- RedisAudioQueue
- TTSQueueOrchestrator
- StandardKeyboardMonitor
- RuntimeTelemetry
- SystemTrayService
- IAudioQueue
- SpeakController
- AudioQueueItem
- TestFishAudioEngine
- engines.py
- Config
- DesktopAppLifecycleCoordinator
- PostgreSQLConfigStorage
- run_item
- TTSRequest
- TestMalformedStoredItems
- DiscordVoiceChannel
- desktop_app.py
- main_window.py
- test_twitch_provider.py
- InitialSetupGUI
- http_access.py
- ConfigureTTSUseCase
- TestFishAudioReferenceIdShape
- SystemTrayIcon
- DesktopAppUIRuntimeCoordinator
- asyncio
- InMemoryRateLimiter
- ADR 0001: Record Architecture Decisions
- RemoveStreamer
- generate_architecture_diagrams.py
- TestDiscordCommands
- ADDED Requirements
- PySystemTrayIcon
- RuntimeTTSCatalog
- FileAudioCleanup
- FakeDiscordChannel
- GUIConfig
- FishAudioEngine
- dto/__init__.py
- StreamPoller
- settings_gui_dialog.py
- test_config_helpers.py
- ADDED Requirements
- announcer_for
- ConfigureTTSResult
- Small Cloud VM Deploy
- desktop_config.py
- container.py
- test_use_cases.py
- InMemoryConfigRepository
- DiscordBotHttpTransport
- ADDED Requirements
- AudioFile
- DesktopApp
- MockAudioQueue
- docs/README.md
- Production Runbooks
- DiscordSpeakRequestBuilder
- test_discord_streams_commands.py
- Core References And Their Practical Impact
- hotkey_services.py
- DesktopAppMainWindow
- DesktopBotGateway
- DesktopTTSExecutionPort
- Windows Bot Deploy With WinSW
- on_ready
- DiscordBotClient
- test_opentelemetry_runtime.py
- StreamNotificationRepository
- Requirements
- resolve_ffmpeg_executable
- ARCHITECTURE_DIAGRAMS.md
- quality_gates.py
- Disaster Recovery Drills
- IVoiceChannel
- test_bot_desktop_http_contract.py
- test_release_script.py
- test_stream_notifications.py
- HTTPServer
- test_discord_community_voices.py
- Environment Setup
- test_fish_audio_voice_directory.py
- DiscordLocaleResolver
- generated/README.md
- Scripts Directory
- InterfaceLanguagePreferenceRepository
- DesktopTTSBotClient
- test_config_dialogs.py
- Environment Configuration
- Testing
- Dependency Maintenance
- HotkeyManagerLike
- TTSDeliveryEngine
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- DesktopAppTTSService
- test_audio_queue_redis_integration.py
- Release Checklist
- SpeakTextResult
- ADDED Requirements
- Distributed TTS System
- DesktopTTSFlowService
- DiscordStreamAnnouncer
- JSONInterfaceLanguagePreferenceRepository
- FakeRedis
- Elite Upgrade Implementation Plan
- .claude/agents/data-analyst.md
- BotVoiceContextResponseDTO
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- DiscordCommands
- Deployment Guide
- CommunityVoice
- TTSConfig
- TwitchStreamStatusProvider
- _FakeProvider
- ADDED Requirements
- Project Architecture - Windows Desktop App And Discord Bot
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- KeyboardCleanupService
- Runtime Flows
- .__init__
- VoiceContextController
- .__init__
- vm-deploy.sh
- .create_default
- FakeLanguageRepo
- ._start_span
- StreamSubscription
- TestConfigVoiceFallThrough
- data-analyst.agent.md
- VoiceRuntimeStatus
- Backup And Restore Database
- Desktop App Guide
- .opencode/agents/data-analyst.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- JSONStreamNotificationRepository
- tts_runtime.py
- Container
- Baseline And Release Gates
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- explore.md
- DiscordCommandTranslator
- Design
- Bot/Desktop HTTP Contract
- Documentation
- BotQueueWorker
- Handoff: one-command production deploy
- Requirement: Approved deploys from CI
- Kubernetes Manifests
- Architecture Transitions
- Security Gates
- GitHub Copilot Instructions
- Project Rules
- AddStreamer
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- TTSFallbackChain
- Python
- FakeCursor
- ADDED Requirements
- Fish Audio TTS Engine
- ADDED Requirements
- test_container_config_storage.py
- .github/skills/openspec-explore/SKILL.md
- _FakeCounter
- ConfigureInterfaceLanguageUseCase
- Chaos Testing
- Mutation Testing
- .claude/agents/visual-designer.md
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- ConfigOverrideError
- Documentation Organization
- visual-designer.agent.md
- BotReadinessProbe
- adr/README.md
- test_tts_engines.py
- manual_integration_check.py
- ADR 0002: Use Postgres For Production Bot Configuration
- Requirement: Deploy over IAP
- .opencode/agents/visual-designer.md
- test_stream_notification_repositories.py
- ADR 0004: Use OpenTelemetry With No-Op Fallback
- tts-hotkey-windows
- ADDED Requirements
- test_ci_deploy_gate.py
- add-stream-notifications/proposal.md
- Design
- add-fish-audio-engine/design.md
- normalize_discord_locale
- DesktopAppConfig
- Rendered interface review
- Proposal
- Requirement: Streamers are registered by name or URL
- setup-ci-deploy.sh
- Rendered interface review
- FakeInterfaceLanguagePreferenceRepository
- one-command-deploy/tasks.md
- ._update_existing
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- Bot Production Persistence
- FakeConnection
- Requirement: Going live posts one announcement
- Requirement: Management commands require Manage Server
- language
- discord_presenters.py
- Requirement: Announcement state survives restarts
- Requirement: Discord-side failures are contained
- Requirement: Feature is optional and credentials stay private
- Requirement: Going offline deletes the announcement
- Requirement: Registrations are scoped per server and capped
- audio_queue.py
- Proposal
- Proposal
- NotificationService
- add-fish-audio-voice-discovery/proposal.md
- parse_streamer_input
- one-command-deploy/proposal.md
- approved-ci-deploys/proposal.md
- approved-ci-deploys/tasks.md
- vm-ci-deploy-gate.sh
- DesktopAppRuntimeStatusDTO
- approved-ci-deploys/design.md
- 1.6.0 - 2026-12-22
- JoinVoiceChannelUseCase
- ._register_events
- Interface design
- TODO
- Interface design
- TestTTSConfig
- TestFishAudioIsAbsentFromCatalogAndDesktop
- shutil
- Proposal
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- TTSCatalog
- .__init__
- Tasks
- TestSpeakControllerConfigOverrideValidation
- RecordingOtelRuntime
- _FakeFishSession
- Infrastructure
- TestRateLimitPrecedesOverrideValidation
- add-fish-audio-engine/proposal.md
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
- SecurityTestChannel
- TTSConfigLookup
- NotificationFeedbackPort
- build_real_commands
- Test Types
- _FakeSpanContext
- Load Testing
- restore_process_environment
- restore_process_environment
- DummyWidget

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 175 edges
2. `AudioQueueItem` - 113 edges
3. `TTSRequest` - 94 edges
4. `RedisAudioQueue` - 86 edges
5. `Container` - 83 edges
6. `Config` - 77 edges
7. `DiscordCommands` - 70 edges
8. `SpeakTextResult` - 69 edges
9. `DesktopApp` - 69 edges
10. `SpeakController` - 69 edges

## Surprising Connections (you probably didn't know these)
- `D3. Platform inference lives in application, URL parsing per provider` --references--> `AddStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `Notes` --references--> `Container`  [INFERRED]
  docs/architecture/diagrams/bot-runtime.md → src/bot_runtime/container.py
- `2. Discord, Container, optional dependencies` --references--> `Container`  [INFERRED]
  openspec/changes/eliminate-explicit-any/tasks.md → src/bot_runtime/container.py
- `D8. Settings` --references--> `Config`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/bot_runtime/settings.py
- `New Capabilities` --references--> `TTSConfig`  [INFERRED]
  openspec/changes/add-fish-audio-engine/proposal.md → src/core/entities.py

## Import Cycles
- None detected.

## Communities (312 total, 87 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 1 - "InMemoryAudioQueue"
Cohesion: 0.05
Nodes (15): _default_lock_renew_interval_seconds(), InMemoryAudioQueue, _FakeSpan, _FakeSpanContext, TestBotQueueWorker, start_processing_for_item(), start_processing_for_item(), start_consumer_span() (+7 more)

### Community 2 - "pytest"
Cohesion: 0.05
Nodes (18): Decisions, Error types live in `src/core/`, The adapter decides the type, NoOpBotRuntimeTelemetry, VoiceChannelError, VoiceConnectionError, VoicePermissionError, FailingTTSEngine (+10 more)

### Community 3 - "RedisAudioQueue"
Cohesion: 0.14
Nodes (3): _normalize_guild_id(), _null_span_context, RedisAudioQueue

### Community 4 - "TTSQueueOrchestrator"
Cohesion: 0.05
Nodes (27): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), SpeakTextInputDTO, TTSQueueOrchestrator, VoiceChannelResolutionService, build_speak_use_case(), _build() (+19 more)

### Community 5 - "StandardKeyboardMonitor"
Cohesion: 0.07
Nodes (8): HotkeyManager, StandardKeyboardMonitor, test_hotkey_manager_status_before_initialization(), test_hotkey_manager_update_config_restarts_active_service(), test_standard_keyboard_monitor_captures_text_sequence(), test_standard_keyboard_monitor_handles_space_and_backspace(), test_standard_keyboard_monitor_ignores_non_keydown(), test_standard_keyboard_monitor_respects_suppression()

### Community 6 - "RuntimeTelemetry"
Cohesion: 0.14
Nodes (3): NullRuntimeSpan, RuntimeSpan, RuntimeTelemetry

### Community 7 - "SystemTrayService"
Cohesion: 0.06
Nodes (5): SystemTrayService, test_system_tray_service_initialize_sets_handlers(), test_system_tray_service_notify_respects_configuration(), test_system_tray_service_start_returns_false_when_tray_thread_exits_early(), test_system_tray_service_start_returns_true_only_after_running_confirmation()

### Community 8 - "IAudioQueue"
Cohesion: 0.04
Nodes (8): BotRuntimeTelemetry, prepare_tts_text(), AudioQueueStatusView, IAudioFileCleanup, IAudioQueue, IConfigRepository, IInputListener, IVoiceChannelRepository

### Community 9 - "SpeakController"
Cohesion: 0.07
Nodes (4): SpeakController, TestBearerTokenParsing, TestConfigOverrideErrorDoesNotLeakInternals, TestSpeakController

### Community 10 - "AudioQueueItem"
Cohesion: 0.06
Nodes (9): Stages return a failure value, one function records it, 2. Split queue item processing, NullRuntimeSpanContext, _Failure, _Generation, _Playback, AudioQueueItem, Run (+1 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.13
Nodes (4): _FakeFishResponse, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "engines.py"
Cohesion: 0.07
Nodes (10): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), _remove_temp_audio_file(), configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3EngineLike (+2 more)

### Community 13 - "Config"
Cohesion: 0.09
Nodes (38): Config, _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present(), test_config_allows_missing_fish_audio_key_for_other_engines() (+30 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "PostgreSQLConfigStorage"
Cohesion: 0.07
Nodes (11): 1. Data, persistence, telemetry, generics, 2. Discord, Container, optional dependencies, 3. GUI and tray, Tasks, IConfigStorage, PostgreSQLConfigStorage, FakeConnection, FakeCursor (+3 more)

### Community 16 - "run_item"
Cohesion: 0.07
Nodes (8): RecordingOtelRuntime, RecordingQueue, RecordingSpan, RecordingTelemetry, run_item(), ScriptedChannel, ScriptedResolution, TestProcessItemExits

### Community 17 - "TTSRequest"
Cohesion: 0.05
Nodes (10): Notes, Bot `/speak`, Shared flow examples, SpeakTextUseCase, TTSRequest, MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService (+2 more)

### Community 18 - "TestMalformedStoredItems"
Cohesion: 0.21
Nodes (4): _assert_removed(), _seed(), _stored_payload(), TestMalformedStoredItems

### Community 19 - "DiscordVoiceChannel"
Cohesion: 0.07
Nodes (9): Context, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 1. Typed voice errors, 3. Integration, Tasks (+1 more)

### Community 20 - "desktop_app.py"
Cohesion: 0.08
Nodes (10): DesktopConfigurationCoordinator, create_desktop_application(), main(), ConfigurationService, test_handle_initial_configuration_applies_updated_config_through_application_service(), test_create_desktop_application_wires_desktop_dependencies(), __init__(), test_configuration_service_falls_back_to_console_when_gui_is_disabled() (+2 more)

### Community 21 - "main_window.py"
Cohesion: 0.06
Nodes (9): DesktopBotActionResultDTO, DesktopBotConnectionStatusDTO, DesktopBotVoiceContextResultDTO, DesktopBotVoiceContextStatusDTO, DesktopConfigurationSaveResultDTO, build_action_buttons(), build_header(), build_help_section() (+1 more)

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.05
Nodes (41): LookupStatus, AiohttpTransport, HttpResponse, HttpTransport, TransportError, assert_no_secret(), calls_to(), Clock (+33 more)

### Community 23 - "InitialSetupGUI"
Cohesion: 0.13
Nodes (8): ConfigDialogsPresenter, DialogFeedback, InitialSetupResult, InitialSetupGUI, test_config_dialogs_presenter_builds_initial_setup_result(), test_config_dialogs_presenter_validates_initial_setup(), test_console_initial_setup_handles_invalid_ids_and_defaults(), test_initial_setup_gui_skip_discord_sets_result_and_destroys_root()

### Community 24 - "http_access.py"
Cohesion: 0.12
Nodes (5): Decisions, check_rate_limit(), is_authorized(), presented_token(), token_fingerprint()

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.07
Nodes (5): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 28 - "DesktopAppUIRuntimeCoordinator"
Cohesion: 0.21
Nodes (7): DesktopAppUIRuntimeCoordinator, test_ui_runtime_coordinator_drains_queued_actions(), test_ui_runtime_coordinator_handle_configure_focuses_existing_window(), test_ui_runtime_coordinator_queues_actions(), test_ui_runtime_coordinator_show_status_focuses_existing_window(), test_ui_runtime_coordinator_show_status_notifies_when_window_is_closed(), test_ui_runtime_coordinator_shows_main_window()

### Community 29 - "asyncio"
Cohesion: 0.10
Nodes (7): main(), migrate(), _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 30 - "InMemoryRateLimiter"
Cohesion: 0.12
Nodes (14): Context, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, RateLimiter, RateLimitRequest, InMemoryRateLimiter (+6 more)

### Community 31 - "ADR 0001: Record Architecture Decisions"
Cohesion: 0.33
Nodes (5): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status

### Community 32 - "RemoveStreamer"
Cohesion: 0.11
Nodes (19): D1. Detect by polling Twitch Helix with an app access token, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D7. Presentation, D8. Settings, Decisions, 2. Persistence, 3. Twitch provider (+11 more)

### Community 33 - "generate_architecture_diagrams.py"
Cohesion: 0.24
Nodes (6): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index()

### Community 35 - "ADDED Requirements"
Cohesion: 0.06
Nodes (34): ADDED Requirements, Requirement: Configuration override validation on the HTTP entrypoint, Requirement: Credential and model configuration, Requirement: Engine scope limited to the bot runtime, Requirement: Error classification, Requirement: Fish Audio engine selection, Requirement: Temporary audio lifecycle, Requirement: User-supplied voice identity (+26 more)

### Community 36 - "PySystemTrayIcon"
Cohesion: 0.05
Nodes (10): NullSystemTrayIcon, PySystemTrayIcon, SystemTrayIconAdapter, test_null_system_tray_icon_is_never_available(), test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_py_system_tray_icon_uses_open_as_default_menu_action() (+2 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.11
Nodes (6): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "FileAudioCleanup"
Cohesion: 0.09
Nodes (4): FileAudioCleanup, Pyttsx3Engine, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration

### Community 39 - "FakeDiscordChannel"
Cohesion: 0.14
Nodes (6): build_adapter(), connected_client(), FakeDiscordChannel, FakeVoiceClient, forbidden_error(), TestDiscordVoiceChannelErrors

### Community 40 - "GUIConfig"
Cohesion: 0.13
Nodes (4): User-supplied `reference_id` instead of a curated catalog, GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "FishAudioEngine"
Cohesion: 0.08
Nodes (13): 10. Second review round applied, 11. Open, with owners, 12. Third review round applied, 13. Production deploy (GCP e2-micro), 14. Still open, 1. Configuration and credentials, 6. Deployment and documentation, 7. Review gates (+5 more)

### Community 42 - "dto/__init__.py"
Cohesion: 0.05
Nodes (17): AudioQueueItemStatusDTO, AudioQueueStatusDTO, BotDependencyReadinessDTO, BotReadinessResponseDTO, BotRuntimeErrorRateDTO, BotRuntimeObservabilityDTO, BotSpeakRequestDTO, DesktopTTSServiceStatusDTO (+9 more)

### Community 43 - "StreamPoller"
Cohesion: 0.16
Nodes (13): PollSummary, PollPort, StreamPoller, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop(), test_first_check_does_not_wait_for_the_interval(), test_first_check_runs_immediately_then_repeats_each_interval() (+5 more)

### Community 45 - "test_config_helpers.py"
Cohesion: 0.11
Nodes (18): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank(), test_build_updated_config_applies_new_values() (+10 more)

### Community 46 - "ADDED Requirements"
Cohesion: 0.09
Nodes (22): ADDED Requirements, Purpose, Requirement: Authentication is checked before the member is looked up, Requirement: Desktop App presents its token on voice context requests, Requirement: The reverse proxy does not log the bot token, Requirement: Voice context requests are rate limited per caller, Requirement: Voice context requires the bot token when one is configured, Scenario: Asking about many members hits the limit (+14 more)

### Community 47 - "announcer_for"
Cohesion: 0.22
Nodes (18): announcer_for(), http_error(), messageable(), stream(), test_announcement_embed_has_name_title_category_and_link(), test_announcement_falls_back_to_guild_locale_then_english(), test_announcement_locale_without_language_use_case_uses_guild_locale(), test_announcement_uses_portuguese_when_the_server_interface_language_is_pt_br() (+10 more)

### Community 48 - "ConfigureTTSResult"
Cohesion: 0.16
Nodes (6): 4. Validation and presentation, ConfigureTTSResult, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, _shorten(), _VoiceSelection

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.05
Nodes (36): 1. Prerequisites, 2. Provision with OpenTofu, 3. Runtime env file, 4. First deploy, Access, Architecture, Daily use, Deploy from GitHub (+28 more)

### Community 50 - "desktop_config.py"
Cohesion: 0.06
Nodes (18): load_env_file(), main(), test_discord_request(), EnvironmentUpdater, DiscordConfig, get_default_bot_speak_token(), HotkeyConfig, InterfaceConfig (+10 more)

### Community 51 - "container.py"
Cohesion: 0.05
Nodes (5): normalize_fish_audio_reference_id(), StreamCommandUseCases, DiscordMessageCatalog, supported_locales(), _without()

### Community 52 - "test_use_cases.py"
Cohesion: 0.06
Nodes (3): LeaveVoiceChannelUseCase, TestSpeakTextUseCase, TestVoiceChannelUseCases

### Community 54 - "DiscordBotHttpTransport"
Cohesion: 0.13
Nodes (10): 1. Shared token check, 2. Protect GET /voice-context on the bot, 3. Desktop App sends the token, 4. Documentation, 5. Integration and review, 6. Keep the token out of the proxy logs, Tasks, BotErrorResponseDTO (+2 more)

### Community 55 - "ADDED Requirements"
Cohesion: 0.10
Nodes (19): ADDED Requirements, Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Scenario: Connection attempt times out (+11 more)

### Community 56 - "AudioFile"
Cohesion: 0.08
Nodes (6): Goals / Non-Goals, AudioFile, ITTSEngine, GTTSEngine, generate_audio(), TestAudioFile

### Community 57 - "DesktopApp"
Cohesion: 0.04
Nodes (23): Desktop Runtime, Notes, Desktop hotkey to speech, DesktopApp, DesktopAppHotkeyHandler, DesktopAppTTSResultPresenter, HotkeyEvent, test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open() (+15 more)

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.17
Nodes (8): DiscordSpeakPreparationResult, DiscordSpeakRequestBuilder, TTSConfigurationData, _config_use_case_stub(), test_builder_creates_request_with_voice_override(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.15
Nodes (33): AddStreamerResult, RemoveStreamerResult, StreamListing, assert_logged_class_only(), interaction(), reply_text(), test_add_failure_messages(), test_add_registers_and_confirms() (+25 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "hotkey_services.py"
Cohesion: 0.05
Nodes (11): is_keyboard_backend_available(), KeyboardHookBackend, HotkeyCaptureResult, HotkeyTextCaptureSession, KeyboardMonitor, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace() (+3 more)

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
Nodes (10): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready() (+2 more)

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (12): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+4 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.07
Nodes (12): Desktop App, Discord Bot, Entry Points, Bot stream notifications (bot runtime only), ConfigureStreamsChannel, ListStreamers, StreamAnnouncer, StreamNotificationRepository (+4 more)

### Community 73 - "Requirements"
Cohesion: 0.10
Nodes (19): Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Requirements, Scenario: Connection attempt times out (+11 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.24
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "ARCHITECTURE_DIAGRAMS.md"
Cohesion: 0.12
Nodes (14): Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order, Why these diagrams exist, Bot Runtime, Notes (+6 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.08
Nodes (32): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+24 more)

### Community 77 - "Disaster Recovery Drills"
Cohesion: 0.11
Nodes (19): Disaster Recovery Drills, Drill Cadence, Environment Rollback, Image-Based Rollback, Non-Destructive Drill, Postgres Restore Drill, Preconditions, Preconditions (+11 more)

### Community 78 - "IVoiceChannel"
Cohesion: 0.05
Nodes (4): DiscordVoiceChannelCacheStatsDTO, VoiceChannelResolution, IVoiceChannel, DiscordVoiceChannelRepository

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.13
Nodes (19): BotHealthResponseDTO, _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload() (+11 more)

### Community 80 - "test_release_script.py"
Cohesion: 0.30
Nodes (9): _assert_nothing_released(), _run_script(), test_check_honours_target_overrides(), test_check_refuses_deploy_arguments(), test_failed_instance_check_stops_before_tagging(), test_gcloud_warning_does_not_hide_running_status(), test_instance_lookup_gets_no_stdin(), test_running_instance_is_checked_before_tag_and_push() (+1 more)

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.25
Nodes (28): AnnounceFailure, StatusBatch, live(), poller(), subscribe(), test_deleted_announcement_channel_does_not_block_other_guilds(), test_deletion_targets_the_channel_where_it_was_posted(), test_failed_batch_changes_nothing_and_counts_no_miss() (+20 more)

### Community 82 - "HTTPServer"
Cohesion: 0.07
Nodes (14): _append_vary_origin(), HTTPServer, _null_span_context, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes() (+6 more)

### Community 83 - "test_discord_community_voices.py"
Cohesion: 0.12
Nodes (20): _compact_count(), _Catalog, _commands(), _Directory, _field(), _interaction(), _result(), test_autocomplete_appends_community_voices_after_catalog() (+12 more)

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 85 - "test_fish_audio_voice_directory.py"
Cohesion: 0.16
Nodes (13): _Clock, _directory(), _FakeResponse, _FakeSession, _item(), test_browse_sorts_by_use_and_filters_language(), test_cached_voice_remembers_search_results_without_io(), test_failures_return_empty_without_leaking_the_key() (+5 more)

### Community 86 - "DiscordLocaleResolver"
Cohesion: 0.20
Nodes (4): DiscordLocaleResolver, supported_message_locales(), TestDiscordI18n, test_streams_messages_exist_in_every_locale()

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 91 - "test_config_dialogs.py"
Cohesion: 0.10
Nodes (15): build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, DummyVar, test_gui_config_create_tabs_populates_variables(), test_gui_config_handle_voice_selection_updates_fields(), test_gui_config_save_config_saves_valid_configuration(), test_gui_config_save_config_shows_validation_errors() (+7 more)

### Community 92 - "Environment Configuration"
Cohesion: 0.25
Nodes (8): Bundled Docker + Postgres + Redis Stack, Cloud Production, Environment Configuration, Environment Inventory, Environment Summary, Local Development, Local Postgres Only, Runtime Sources

### Community 93 - "Testing"
Cohesion: 0.18
Nodes (11): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Running Integration Tests, Running Smoke Tests, Running Tests, Structure (+3 more)

### Community 94 - "Dependency Maintenance"
Cohesion: 0.12
Nodes (15): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+7 more)

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.13
Nodes (14): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+6 more)

### Community 99 - "DesktopAppTTSService"
Cohesion: 0.03
Nodes (13): is_pyttsx3_available(), Pyttsx3Adapter, create_system_tray_icon(), create_desktop_application(), build_notification_service(), build_tts_processor(), ConsoleNotificationService, DesktopAppTTSService (+5 more)

### Community 100 - "test_audio_queue_redis_integration.py"
Cohesion: 0.21
Nodes (8): AudioQueueItemStatus, _build_item(), redis_queue(), _require_redis_integration(), test_redis_queue_expires_completed_items_and_rewrites_history(), test_redis_queue_preserves_fifo_and_refreshes_positions(), test_redis_queue_skips_a_head_without_stored_content(), test_redis_queue_uses_real_lock_and_processing_lease_semantics()

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "SpeakTextResult"
Cohesion: 0.13
Nodes (9): SpeakTextResult, RateLimitResult, DiscordSpeakPresenter, HTTPSpeakPresenter, _rate_limit_message(), test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordSpeakPresenter, TestHTTPSpeakPresenter (+1 more)

### Community 104 - "ADDED Requirements"
Cohesion: 0.15
Nodes (12): ADDED Requirements, Purpose, Requirement: Fish Audio voices are selectable, Requirement: Search failures are explained, Requirement: Use the voice configured in Discord, Scenario: Bot without voice search, Scenario: Malformed reference_id, Scenario: Option off (+4 more)

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 106 - "DesktopTTSFlowService"
Cohesion: 0.05
Nodes (11): Constraints, DesktopTTSFlowService, DesktopTTSStatusGateway, DesktopTTSStatusUseCase, TTSEnginePort, FakeEngine, test_desktop_tts_flow_service_ignores_blank_text(), test_desktop_tts_flow_service_reports_unavailable_when_no_engine_is_available() (+3 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.10
Nodes (8): D2. Contracts are application-layer Protocols, AnnounceResult, DeleteOutcome, DiscordStreamAnnouncer, announcer(), FakeAnnouncer, provider(), repo()

### Community 108 - "JSONInterfaceLanguagePreferenceRepository"
Cohesion: 0.07
Nodes (9): JSONInterfaceLanguagePreferenceRepository, PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete() (+1 more)

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - ".claude/agents/data-analyst.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 112 - "BotVoiceContextResponseDTO"
Cohesion: 0.26
Nodes (4): BotVoiceContextResponseDTO, VoiceContextResult, HTTPVoiceContextPresenter, TestHTTPVoiceContextPresenter

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.14
Nodes (6): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice, escape_user_text()

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.25
Nodes (17): check_instance(), check_ssh_key(), fail(), log(), main(), remote(), require(), deploy-gcp.sh script (+9 more)

### Community 116 - "DiscordCommands"
Cohesion: 0.10
Nodes (14): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+6 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "CommunityVoice"
Cohesion: 0.10
Nodes (7): 1. Free model, 2. Voice directory, 3. Presentation, 4. Validation, CommunityVoice, NoCommunityVoiceDirectory, FishAudioVoiceDirectory

### Community 119 - "TTSConfig"
Cohesion: 0.05
Nodes (10): TTSConfig, GuildConfigRepository, JSONConfigStorage, _SyncLoadable, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss() (+2 more)

### Community 120 - "TwitchStreamStatusProvider"
Cohesion: 0.10
Nodes (7): D5. One check = `PollStreamsOnce`, a pure decision over fetched state, 1. Contracts and decision logic (application), ChannelLookup, ChannelRef, _ProviderFailure, TwitchStreamStatusProvider, FakeProvider

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 122 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Requirement: Community voice suggestions, Requirement: Discoverable guidance, Requirement: Free model default, Requirement: Suggestions never break the option, Scenario: Browsing with an empty field, Scenario: Confirming a picked voice, Scenario: Model unset (+7 more)

### Community 123 - "Project Architecture - Windows Desktop App And Discord Bot"
Cohesion: 0.17
Nodes (12): Config, Dependency Rules, Desktop App, Execution, Main Structure, Diagrams, Overview, Project Architecture - Windows Desktop App And Discord Bot (+4 more)

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - ".claude/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.15
Nodes (13): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, `BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback`, Credential change note (+5 more)

### Community 128 - "KeyboardCleanupService"
Cohesion: 0.17
Nodes (3): create_default_cleanup_service(), KeyboardCleanupService, test_keyboard_cleanup_service_reports_suppression()

### Community 129 - "Runtime Flows"
Cohesion: 0.17
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 130 - ".__init__"
Cohesion: 0.21
Nodes (3): _clear_stale_dotenv_values(), _load_environment_snapshot(), _read_dotenv_values()

### Community 131 - "VoiceContextController"
Cohesion: 0.15
Nodes (7): GetCurrentVoiceContextUseCase, VoiceContextController, test_desktop_voice_context_check_authenticates_against_a_local_bot(), TestVoiceContextAuthentication, TestVoiceContextController, TestVoiceContextRateLimit, _voice_context_request()

### Community 132 - ".__init__"
Cohesion: 0.12
Nodes (4): DesktopAppStatusBuilder, DesktopTTSProcessorStatusPort, HotkeyManagerStatusPort, NotificationServiceStatusPort

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - ".create_default"
Cohesion: 0.04
Nodes (31): build_tts_engine_chain(), get_default_discord_bot_url(), HttpDiscordBotClient, DiscordTTSService, test_desktop_client_posts_speak_request_to_bot_http_endpoint(), test_environment_updater_removes_optional_identifiers_when_missing(), test_environment_updater_sets_expected_variables(), FakeDiscordBotClient (+23 more)

### Community 137 - "StreamSubscription"
Cohesion: 0.07
Nodes (11): LiveStream, PollStreamsOnce, StreamSubscription, _group(), _is_row(), PostgreSQLStreamNotificationRepository, _require_row(), test_failed_platform_does_not_affect_other_platforms() (+3 more)

### Community 139 - "data-analyst.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 140 - "VoiceRuntimeStatus"
Cohesion: 0.11
Nodes (4): VoiceRuntimeAvailability, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability, DiscordAboutCommandHandler

### Community 141 - "Backup And Restore Database"
Cohesion: 0.20
Nodes (10): Backup, Backup And Restore Database, Linux note, Provided scripts, Recommended strategy, Recovery expectations, Restore, Suggested production routine (+2 more)

### Community 142 - "Desktop App Guide"
Cohesion: 0.20
Nodes (10): Build, Configuration, Desktop App Guide, Discord ID, Entry Points, Environment, Hotkeys, Main Panel (+2 more)

### Community 143 - ".opencode/agents/data-analyst.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 144 - "Contributing To TTS Hotkey Windows"
Cohesion: 0.20
Nodes (9): Adding Features, Contributing To TTS Hotkey Windows, Dependency Rules, Project Architecture, Pull Request Checklist, Questions, Reporting Bugs, Resources (+1 more)

### Community 145 - "Codacy Rules"
Cohesion: 0.20
Nodes (9): After every response, Codacy Rules, CRITICAL: After ANY successful `edit_file` or `reapply` operation, CRITICAL: Dependencies and Security Checks, General, Trying to call a tool that needs a rootPath as a parameter, When there are no Codacy MCP Server tools available, or the MCP Server is not reachable, When you tried to run the `codacy_cli_analyze` tool and the Codacy CLI is not installed (+1 more)

### Community 146 - "PULL_REQUEST_TEMPLATE.md"
Cohesion: 0.20
Nodes (9): Architecture Impact, Change Type, Documentation Impact, Notes, Related Issues, Risks and Review Focus, Screenshots or Recordings, Summary (+1 more)

### Community 147 - "JSONStreamNotificationRepository"
Cohesion: 0.17
Nodes (4): JSONStreamNotificationRepository, run(), change(), test_json_round_trip()

### Community 148 - "tts_runtime.py"
Cohesion: 0.05
Nodes (11): SpeakTextExecutionUseCase, TTSExecutionResult, DesktopAppTTSProcessor, DesktopTTSExecutionService, KeyboardCleanupPort, test_desktop_app_tts_processor_runs_cleanup_after_success(), test_desktop_app_tts_processor_skips_cleanup_when_execution_fails(), test_speak_text_execution_use_case_delegates_to_tts_service() (+3 more)

### Community 149 - "Container"
Cohesion: 0.15
Nodes (5): Container, _streams_group(), TestContainerWiring, TestStreamNotificationsWiring, _write_env()

### Community 150 - "Baseline And Release Gates"
Cohesion: 0.18
Nodes (9): Recommended Execution Flow, Baseline And Release Gates, Branch protection expectation, Desktop app, Discord bot, Initial SLI And SLO Baseline, Notes, Release Gates (+1 more)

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

### Community 157 - "DiscordCommandTranslator"
Cohesion: 0.22
Nodes (3): command_text(), DiscordCommandTranslator, test_streams_commands_are_translated_to_portuguese()

### Community 158 - "Design"
Cohesion: 0.18
Nodes (10): A boolean in the app configuration for the Discord voice, Context, Decisions, Design, `GET /voices` on the bot, backed by the existing directory, Goals / Non-Goals, Migration Plan, Risks / Trade-offs (+2 more)

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.25
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 162 - "Handoff: one-command production deploy"
Cohesion: 0.22
Nodes (8): Documentation pass (Spencer), Goal, Handoff: one-command production deploy, Non-goals, Risk and routing, Scope, Validation, Verified facts (2026-11-28, v1.4.0 deploy)

### Community 163 - "Requirement: Approved deploys from CI"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Requirement: Approved deploys from CI, Requirement: Release tagging from CI, Requirement: Restricted deploy key, Scenario: Deploy after release, Scenario: Host key substitution, Scenario: Identity outside the environment, Scenario: Mismatched or existing version (+5 more)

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

### Community 169 - "AddStreamer"
Cohesion: 0.27
Nodes (10): AddStreamer, AddStreamerStatus, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid(), test_add_reports_already_registered_when_the_store_loses_a_race(), test_add_respects_the_per_guild_cap(), test_add_unknown_channel_stores_nothing(), test_add_unsupported_platform_stores_nothing() (+2 more)

### Community 170 - "test_queue_worker_redis_integration.py"
Cohesion: 0.18
Nodes (10): _build_item(), _CoordinatedOrchestrator, _RecordingOrchestrator, redis_queue(), _require_redis_integration(), _seed_orphan_guild_lock(), _seed_orphan_processing_lease(), test_worker_recovers_after_orphan_guild_lock_expires() (+2 more)

### Community 171 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 174 - "Python"
Cohesion: 0.33
Nodes (5): Establish the project, Implementation and diagnosis, Python, Team boundary, Verify the changed boundary

### Community 176 - "ADDED Requirements"
Cohesion: 0.18
Nodes (10): ADDED Requirements, Purpose, Requirement: Environment variable fallback, Requirement: Protected storage, Requirement: Token entry in the settings, Scenario: Clear the token, Scenario: Credential store unavailable, Scenario: Existing setup (+2 more)

### Community 177 - "Fish Audio TTS Engine"
Cohesion: 0.22
Nodes (8): Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Models, Privacy, What this engine does not do

### Community 178 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Deletion targets the channel where the announcement was posted, Requirement: Listing shows registrations and live state, Requirement: No announcements without a configured channel, Requirement: Provider failures never delete announcements, Requirement: Renamed channels keep working, Scenario: Channel changed during a live stream (+5 more)

### Community 179 - "test_container_config_storage.py"
Cohesion: 0.23
Nodes (10): _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend(), test_container_uses_inmemory_audio_queue_by_default(), test_container_uses_json_storage_when_configured(), test_container_uses_postgres_storage_when_configured(), test_container_uses_redis_audio_queue_when_configured() (+2 more)

### Community 180 - ".github/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 181 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 184 - "Chaos Testing"
Cohesion: 0.40
Nodes (4): Chaos Testing, Current Scope, Future Runtime Drills, Local Run

### Community 185 - "Mutation Testing"
Cohesion: 0.40
Nodes (4): Current CI Limitation, Local Run, Mutation Testing, Scope

### Community 186 - ".claude/agents/visual-designer.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 187 - "vm-bootstrap-env.sh"
Cohesion: 0.56
Nodes (8): fail(), log(), put(), remote(), require_iap_ssh_key(), vm-bootstrap-env.sh script, usage(), validate_app_dir()

### Community 188 - "opsx-explore.prompt.md"
Cohesion: 0.18
Nodes (10): Check for context, Ending Discovery, Guardrails, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do, What You Might Do (+2 more)

### Community 190 - "Documentation Organization"
Cohesion: 0.50
Nodes (3): Documentation Organization, Quick examples, Rules

### Community 192 - "visual-designer.agent.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 193 - "BotReadinessProbe"
Cohesion: 0.07
Nodes (15): BotReadinessConfig, BotReadinessProbe, ConfigRepositoryHealthPort, ConfigStorageHealthPort, DatabaseConnectionPort, DatabaseCursorPort, DiscordClientReadinessPort, QueueWorkerReadinessPort (+7 more)

### Community 194 - "adr/README.md"
Cohesion: 0.06
Nodes (31): ADR 0003: Use Redis For Queue Coordination, Consequences, Context, Decision, Status, ADR 0005: Require Staging And Rollback For Production Deploys, Consequences, Context (+23 more)

### Community 195 - "test_tts_engines.py"
Cohesion: 0.05
Nodes (13): 2. Engine implementation, 3. Runtime wiring, 5. Tests, EdgeTTSEngine, FishAudioSettings, RoutedTTSEngine, TTSEngineFactory, TestEdgeTTSEngine (+5 more)

### Community 196 - "manual_integration_check.py"
Cohesion: 0.21
Nodes (5): main(), test_basic_functionality(), test_dependencies(), test_discord_integration(), test_file_structure()

### Community 197 - "ADR 0002: Use Postgres For Production Bot Configuration"
Cohesion: 0.33
Nodes (5): ADR 0002: Use Postgres For Production Bot Configuration, Consequences, Context, Decision, Status

### Community 204 - "Requirement: Deploy over IAP"
Cohesion: 0.20
Nodes (9): ADDED Requirements, Requirement: Deploy over IAP, Requirement: One-command release, Scenario: IAP connection failure, Scenario: Pre-flight fails, Scenario: Pre-flight passes, Scenario: Remote deploy failure, Scenario: Successful deploy (+1 more)

### Community 205 - ".opencode/agents/visual-designer.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 208 - "test_stream_notification_repositories.py"
Cohesion: 0.10
Nodes (17): guild_file(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration(), test_json_failed_write_leaves_the_previous_file_intact(), test_json_list_all_groups_by_platform_and_channel_across_guilds(), test_json_malformed_entry_is_skipped_without_losing_the_others() (+9 more)

### Community 213 - "ADR 0004: Use OpenTelemetry With No-Op Fallback"
Cohesion: 0.33
Nodes (5): ADR 0004: Use OpenTelemetry With No-Op Fallback, Consequences, Context, Decision, Status

### Community 223 - "ADDED Requirements"
Cohesion: 0.17
Nodes (11): ADDED Requirements, Purpose, Requirement: Malformed stored audio requests are discarded, Requirement: Valid requests continue past a malformed one, Requirement: Well-formed requests are unaffected, Scenario: Malformed request at the head of the queue, Scenario: Queue status with a malformed request, Scenario: Request stored before this change (+3 more)

### Community 224 - "test_ci_deploy_gate.py"
Cohesion: 0.26
Nodes (5): cwd_log(), gate(), test_accepted_requests_run_only_the_expected_command(), test_deploys_do_not_run_in_the_ci_account_home(), test_everything_else_is_refused_without_running_anything()

### Community 225 - "add-stream-notifications/proposal.md"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Non-goals, What Changes, Why

### Community 226 - "Design"
Cohesion: 0.18
Nodes (10): 1. Replacement by kind of value, 2. No type claims more than the code checks, 3. Guard test with a shrinking allowance, from stage 1, 4. No new suppressions, Context, Decisions, Design, Goals / Non-Goals (+2 more)

### Community 227 - "add-fish-audio-engine/design.md"
Cohesion: 0.18
Nodes (10): Context, Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Measured facts, Migration Plan, Open Questions, `rate` maps to `prosody.speed` (+2 more)

### Community 228 - "normalize_discord_locale"
Cohesion: 0.18
Nodes (3): _process(), command_translation(), normalize_discord_locale()

### Community 229 - "DesktopAppConfig"
Cohesion: 0.04
Nodes (14): build_hotkey_manager(), DesktopConfigEnvironment, DesktopConfigRepository, DesktopConfigurationApplicationService, DesktopAppConfig, HotkeyHandler, HotkeyService, test_configuration_application_service_applies_config_side_effects() (+6 more)

### Community 230 - "Rendered interface review"
Cohesion: 0.22
Nodes (8): Choose the relevant checks, Composite controls when the risk calls for it, Evidence, verdict and recheck, M1 — Inspect the intended visual language, M2 — Exercise applicable states and outcomes, M3 — Rendered content, access and failures, M4 — Motion, geometry and continuity, Rendered interface review

### Community 231 - "Proposal"
Cohesion: 0.22
Nodes (8): Capabilities, Impact, Modified Capabilities, New Capabilities, Non-goals, Proposal, What Changes, Why

### Community 232 - "Requirement: Streamers are registered by name or URL"
Cohesion: 0.33
Nodes (6): Requirement: Streamers are registered by name or URL, Scenario: Already registered, Scenario: Channel does not exist, Scenario: Register by name, Scenario: Register by URL, Scenario: Unsupported platform

### Community 233 - "setup-ci-deploy.sh"
Cohesion: 0.47
Nodes (7): fail(), log(), pin_host_keys(), remote_root(), setup-ci-deploy.sh script, tofu_setting(), usage()

### Community 234 - "Rendered interface review"
Cohesion: 0.22
Nodes (8): Choose the relevant checks, Composite controls when the risk calls for it, Evidence, verdict and recheck, M1 — Inspect the intended visual language, M2 — Exercise applicable states and outcomes, M3 — Rendered content, access and failures, M4 — Motion, geometry and continuity, Rendered interface review

### Community 236 - "one-command-deploy/tasks.md"
Cohesion: 0.33
Nodes (5): 1. Scripts, 2. Documentation, 3. Validation, 4. Bootstrap over IAP (added after Pipe's review), 5. Follow-ups from Gard's review

### Community 238 - "Requirement: Announcement channel is configured per server"
Cohesion: 0.40
Nodes (5): Requirement: Announcement channel is configured per server, Scenario: Admin sets the channel, Scenario: Channel lacks bot permissions, Scenario: Default channel used when omitted, Scenario: No default channel available

### Community 239 - "Requirement: Unregistering removes the active announcement"
Cohesion: 0.40
Nodes (5): Requirement: Unregistering removes the active announcement, Scenario: Remove a channel that no longer exists on the platform, Scenario: Remove a renamed streamer, Scenario: Remove a streamer who is live, Scenario: Remove an unknown streamer

### Community 240 - "Bot Production Persistence"
Cohesion: 0.29
Nodes (7): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres

### Community 241 - "FakeConnection"
Cohesion: 0.20
Nodes (4): FakeConnection, pg(), pg_state(), repo()

### Community 242 - "Requirement: Going live posts one announcement"
Cohesion: 0.50
Nodes (4): Requirement: Going live posts one announcement, Scenario: Server language is Portuguese, Scenario: Still live on later checks, Scenario: Streamer goes live

### Community 243 - "Requirement: Management commands require Manage Server"
Cohesion: 0.50
Nodes (4): Requirement: Management commands require Manage Server, Scenario: Any member lists streamers, Scenario: Command used outside a server, Scenario: Member without permission tries to register

### Community 244 - "language"
Cohesion: 0.08
Nodes (27): Anyone in a guild can choose the voice, From Discord: search as you type, Pasting an id, Selecting a voice, The voice may not be yours, Requirement: Configuration parameter mapping, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed (+19 more)

### Community 245 - "discord_presenters.py"
Cohesion: 0.18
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

### Community 251 - "audio_queue.py"
Cohesion: 0.06
Nodes (36): coerce_float(), coerce_int(), is_json_array(), is_json_object(), _name(), require_json_object(), _config_from_payload(), _ConfigPayload (+28 more)

### Community 252 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 253 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 255 - "add-fish-audio-voice-discovery/proposal.md"
Cohesion: 0.50
Nodes (3): Non-goals, What Changes, Why

### Community 256 - "parse_streamer_input"
Cohesion: 0.31
Nodes (6): parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_parse_streamer_input_accepts(), test_parse_streamer_input_rejects_garbage()

### Community 265 - "one-command-deploy/proposal.md"
Cohesion: 0.50
Nodes (3): Impact, What Changes, Why

### Community 266 - "approved-ci-deploys/proposal.md"
Cohesion: 0.50
Nodes (3): Non-goals, What Changes, Why

### Community 267 - "approved-ci-deploys/tasks.md"
Cohesion: 0.50
Nodes (3): 1. Implementation, 2. Validation, 3. Review

### Community 268 - "vm-ci-deploy-gate.sh"
Cohesion: 1.00
Nodes (3): audit(), refuse(), vm-ci-deploy-gate.sh script

### Community 271 - "1.6.0 - 2026-12-22"
Cohesion: 0.20
Nodes (9): 1.5.0 - 2026-12-15, 1.6.0 - 2026-12-22, Added, Added, Changed, Changed, Changelog, Fixed (+1 more)

### Community 273 - "._register_events"
Cohesion: 0.38
Nodes (3): on_connect(), on_disconnect(), on_resumed()

### Community 274 - "Interface design"
Cohesion: 0.25
Nodes (7): Evidence and handoff, Interface design, M1 — Direction and concrete finish, M2 — States and promised outcomes, M3 — Design for actual content and operation, M4 — Purposeful and stable motion, Scope and authority

### Community 275 - "TODO"
Cohesion: 0.20
Nodes (7): 1. Shared pyttsx3 engine runs on several threads at once (major), 2. Playback callback sets an asyncio Event from another thread (major), 3. Queue worker stops for good after one polling error (major, later), Branch `fix/voice-context-auth` (release 1.6.0), Not reviewed yet, Repository review backlog, TODO

### Community 276 - "Interface design"
Cohesion: 0.25
Nodes (7): Evidence and handoff, Interface design, M1 — Direction and concrete finish, M2 — States and promised outcomes, M3 — Design for actual content and operation, M4 — Purposeful and stable motion, Scope and authority

### Community 285 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 286 - "ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target"
Cohesion: 0.33
Nodes (6): ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target, Alternatives Considered, Consequences, Context, Decision, Status

### Community 287 - "TTSCatalog"
Cohesion: 0.15
Nodes (4): Decisions, CommunityVoiceDirectory, TTSCatalog, DiscordServerConfigCommandHandler

### Community 289 - "Tasks"
Cohesion: 0.25
Nodes (7): 0. Design review, 1. Bot voice search endpoint, 2. Desktop bot token, 3. Desktop voice selection, 4. Documentation, 5. Integration checks, Tasks

### Community 293 - "Infrastructure"
Cohesion: 0.40
Nodes (5): Infrastructure, Layout, Local Commands, OCI Environment, Provider Adoption Rule

### Community 294 - "TestRateLimitPrecedesOverrideValidation"
Cohesion: 0.32
Nodes (3): TestRateLimitPrecedesOverrideValidation, check(), check()

### Community 295 - "add-fish-audio-engine/proposal.md"
Cohesion: 0.29
Nodes (6): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why

### Community 296 - "0007. Adopt Argo CD For Kubernetes GitOps Deployments"
Cohesion: 0.33
Nodes (5): 0007. Adopt Argo CD For Kubernetes GitOps Deployments, Consequences, Context, Decision, Status

### Community 300 - "build_real_commands"
Cohesion: 0.27
Nodes (5): build_real_commands(), test_remove_streamer_option_is_a_string_with_autocomplete(), test_set_channel_channel_option_is_optional_and_text_only(), test_streams_group_is_registered_with_and_without_the_feature(), use_cases()

### Community 302 - "Test Types"
Cohesion: 0.40
Nodes (5): Integration tests, Manual validation, Smoke tests, Test Types, Unit tests

### Community 306 - "Load Testing"
Cohesion: 0.50
Nodes (3): Current Baseline, Load Testing, Local Run

## Knowledge Gaps
- **860 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+855 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2547 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **87 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `pytest`, `.__init__`, `TTSQueueOrchestrator`, `.create_default`, `IAudioQueue`, `SpeakController`, `AudioQueueItem`, `TestFishAudioEngine`, `engines.py`, `Config`, `PostgreSQLConfigStorage`, `run_item`, `TTSRequest`, `TestMalformedStoredItems`, `TestTTSConfig`, `http_access.py`, `FileAudioCleanup`, `add-fish-audio-engine/proposal.md`, `FishAudioEngine`, `dto/__init__.py`, `desktop_config.py`, `container.py`, `InMemoryConfigRepository`, `AudioFile`, `DiscordSpeakRequestBuilder`, `test_tts_engines.py`, `on_ready`, `add-fish-audio-engine/design.md`, `DesktopAppTTSService`, `DesktopAppConfig`, `DesktopTTSFlowService`, `language`, `audio_queue.py`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Are the 52 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 52 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _860 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09634551495016612 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `InMemoryAudioQueue`, `RedisAudioQueue`, `TTSQueueOrchestrator`, `VoiceContextController`, `IAudioQueue`, `StreamSubscription`, `SpeakController`, `VoiceRuntimeStatus`, `Config`, `PostgreSQLConfigStorage`, `._register_events`, `JSONStreamNotificationRepository`, `asyncio`, `InMemoryRateLimiter`, `BotQueueWorker`, `RuntimeTTSCatalog`, `FileAudioCleanup`, `dto/__init__.py`, `StreamPoller`, `container.py`, `test_container_config_storage.py`, `BotReadinessProbe`, `test_tts_engines.py`, `on_ready`, `StreamNotificationRepository`, `ARCHITECTURE_DIAGRAMS.md`, `quality_gates.py`, `IVoiceChannel`, `InterfaceLanguagePreferenceRepository`, `OpenTelemetryRuntime`, `Proposal`, `DiscordStreamAnnouncer`, `JSONInterfaceLanguagePreferenceRepository`, `DiscordCommands`, `CommunityVoice`, `TTSConfig`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `InMemoryAudioQueue` be split into smaller, more focused modules?**
  _Cohesion score 0.04716981132075472 - nodes in this community are weakly interconnected._