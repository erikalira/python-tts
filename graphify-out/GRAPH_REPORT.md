# Graph Report - python-tts  (2026-12-22)

## Corpus Check
- 382 files · ~249,369 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 23 file(s) not represented in the graph (top: (none) 9, .example 7, .tftpl 2)

## Summary
- 5651 nodes · 11768 edges · 303 communities (218 shown, 85 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 889 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1425d3b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- dependency_maintenance.py
- pathlib
- run_item
- ._load_item
- InMemoryAudioQueue
- create_desktop_application
- TTSQueueOrchestrator
- entities.py
- tests/conftest.py
- SpeakTextResult
- AudioQueueItem
- TestFishAudioEngine
- engines.py
- Config
- DesktopAppLifecycleCoordinator
- PostgreSQLConfigStorage
- MockVoiceChannel
- test_audio_queue.py
- DiscordVoiceChannel
- speak_use_case.py
- os
- test_twitch_provider.py
- ConfigDialogsPresenter
- DiscordLocaleResolver
- ConfigureTTSUseCase
- dataclasses
- DesktopTTSBotClient
- HotkeyManagerLike
- bot.py
- InMemoryRateLimiter
- ADR 0001: Record Architecture Decisions
- ._create_main_layout
- generate_architecture_diagrams.py
- TestDiscordCommands
- ADDED Requirements
- PySystemTrayIcon
- RuntimeTTSCatalog
- test_tts_engines.py
- test_discord_voice_channel.py
- GUIConfig
- FishAudioEngine
- SystemTrayService
- StreamPoller
- SystemTrayIcon
- test_config_helpers.py
- test_main_window.py
- TTSConfig
- TTSCatalog
- Small Cloud VM Deploy
- DesktopAppConfig
- logging
- TestSpeakTextUseCase
- IConfigRepository
- contracts.py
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
- RateLimitResult
- test_opentelemetry_runtime.py
- StreamNotificationRepository
- Requirements
- resolve_ffmpeg_executable
- ARCHITECTURE.md
- quality_gates.py
- Dependency Maintenance
- IVoiceChannel
- test_bot_desktop_http_contract.py
- test_release_script.py
- test_stream_notifications.py
- HTTPServer
- test_discord_community_voices.py
- Environment Setup
- test_fish_audio_voice_directory.py
- container.py
- generated/README.md
- Scripts Directory
- ConfigureInterfaceLanguageUseCase
- readiness.py
- test_config_dialogs.py
- Environment Configuration
- Testing
- DesktopAppMainWindowPresenter
- ConfigureTTSResult
- TTSFallbackChain
- OpenTelemetryRuntime
- test_architecture_boundaries.py
- FishAudioSettings
- pytest
- Release Checklist
- RedisAudioQueue
- DiscordBotClient
- Distributed TTS System
- DesktopTTSStatusGateway
- DiscordStreamAnnouncer
- PostgreSQLInterfaceLanguagePreferenceRepository
- FakeRedis
- Elite Upgrade Implementation Plan
- .claude/agents/data-analyst.md
- http_controllers.py
- Handoff: stream notifications (add-stream-notifications)
- DiscordStreamsCommandHandler
- deploy-gcp.sh
- DiscordCommands
- Deployment Guide
- CommunityVoice
- asyncio
- helix.py
- _FakeProvider
- ADDED Requirements
- JSONStreamNotificationRepository
- _FakeSpan
- TestSpeakControllerOverrideEdgeCases
- .claude/skills/openspec-explore/SKILL.md
- Docker + Postgres + Redis Deploy
- application/stream_notifications.py
- Runtime Flows
- settings.py
- test_http_controllers.py
- dto/__init__.py
- vm-deploy.sh
- test_tts_services.py
- FakeLanguageRepo
- ._start_span
- PostgreSQLStreamNotificationRepository
- TestConfigVoiceFallThrough
- data-analyst.agent.md
- server.py
- Backup And Restore Database
- Desktop App Guide
- .opencode/agents/data-analyst.md
- Contributing To TTS Hotkey Windows
- Codacy Rules
- PULL_REQUEST_TEMPLATE.md
- _null_span_context
- TTSExecutionResult
- TestStreamNotificationsWiring
- config_dialogs.py
- Explicit Contracts Guide
- Shared Vs Runtime-Only Decision Guide
- Staging And Rollback
- Windows Build Guide
- Runtime Threat Model
- explore.md
- JSONInterfaceLanguagePreferenceRepository
- 0007. Adopt Argo CD For Kubernetes GitOps Deployments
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
- LocalPyTTSX3Engine
- test_queue_worker_redis_integration.py
- Python
- FakeRepo
- ADR 0008: Add OCI Ampere A1 As A Lightweight Always-On Deployment Target
- Python
- FakeCursor
- Fish Audio TTS Engine
- ADDED Requirements
- Container
- .github/skills/openspec-explore/SKILL.md
- _FakeCounter
- use_cases.py
- Chaos Testing
- Mutation Testing
- .claude/agents/visual-designer.md
- vm-bootstrap-env.sh
- opsx-explore.prompt.md
- Load Testing
- Documentation Organization
- visual-designer.agent.md
- Protocol
- ADR 0010: Approved Deploys From GitHub Actions Through IAP
- add-fish-audio-engine/tasks.md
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
- DesktopConfigEnvironment
- Rendered interface review
- Proposal
- Requirement: Streamers are registered by name or URL
- setup-ci-deploy.sh
- Rendered interface review
- FakeInterfaceLanguagePreferenceRepository
- one-command-deploy/tasks.md
- persistence/stream_notifications.py
- Requirement: Announcement channel is configured per server
- Requirement: Unregistering removes the active announcement
- Bot Production Persistence
- StreamSubscription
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
- TestFishAudioIsAbsentFromCatalogAndDesktop
- Selecting a voice
- add-fish-audio-voice-discovery/proposal.md
- Requirement: Error classification
- one-command-deploy/proposal.md
- approved-ci-deploys/proposal.md
- approved-ci-deploys/tasks.md
- vm-ci-deploy-gate.sh
- Requirement: Credential and model configuration
- approved-ci-deploys/design.md
- 1.5.0 - 2026-12-15
- Requirement: Configuration override validation on the HTTP entrypoint
- Requirement: Fish Audio engine selection
- Interface design
- Interface design
- shutil
- ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine
- add-fish-audio-engine/proposal.md
- AudioQueueStatusDTO
- ADR 0005: Require Staging And Rollback For Production Deploys
- TTSConfigLookup
- DummyTextWidget
- _FakeFishSession
- TestSpeakControllerConfigOverrideValidation
- DummyWidget
- __init__

## God Nodes (most connected - your core abstractions)
1. `TTSConfig` - 175 edges
2. `AudioQueueItem` - 113 edges
3. `TTSRequest` - 94 edges
4. `RedisAudioQueue` - 86 edges
5. `Container` - 83 edges
6. `Config` - 76 edges
7. `DiscordCommands` - 70 edges
8. `DesktopApp` - 69 edges
9. `SpeakTextResult` - 68 edges
10. `SpeakController` - 68 edges

## Surprising Connections (you probably didn't know these)
- `D3. Platform inference lives in application, URL parsing per provider` --references--> `AddStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `D4. Data model keyed by `(guild_id, platform, channel_id)`` --references--> `RemoveStreamer`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/application/stream_notifications.py
- `Notes` --references--> `Container`  [INFERRED]
  docs/architecture/diagrams/bot-runtime.md → src/bot_runtime/container.py
- `2. Discord, Container, optional dependencies` --references--> `Container`  [INFERRED]
  openspec/changes/eliminate-explicit-any/tasks.md → src/bot_runtime/container.py
- `D8. Settings` --references--> `Config`  [INFERRED]
  openspec/changes/add-stream-notifications/design.md → src/bot_runtime/settings.py

## Import Cycles
- None detected.

## Communities (303 total, 85 thin omitted)

### Community 0 - "dependency_maintenance.py"
Cohesion: 0.10
Nodes (30): build_parser(), build_requirement_report(), command_pin(), command_report(), command_validate(), get_installed_version(), get_outdated_versions(), is_safe_python_executable() (+22 more)

### Community 2 - "run_item"
Cohesion: 0.07
Nodes (9): RecordingOtelRuntime, RecordingQueue, RecordingSpan, RecordingTelemetry, Run, run_item(), ScriptedChannel, ScriptedResolution (+1 more)

### Community 4 - "InMemoryAudioQueue"
Cohesion: 0.05
Nodes (16): SecurityTestRepository, test_security_valid_scenario(), test_security_vulnerability(), VoiceChannelResolutionService, InMemoryAudioQueue, MockAudioCleanup, MockConfigRepository, MockTTSEngine (+8 more)

### Community 5 - "create_desktop_application"
Cohesion: 0.03
Nodes (22): HotkeyManagerStatusDTO, HotkeyServiceStatusDTO, create_system_tray_icon(), create_desktop_application(), build_hotkey_manager(), build_notification_service(), HotkeyHandler, HotkeyManager (+14 more)

### Community 6 - "TTSQueueOrchestrator"
Cohesion: 0.07
Nodes (13): Stages return a failure value, one function records it, 1. Typed voice errors, 2. Split queue item processing, 3. Integration, Tasks, NullRuntimeSpan, NullRuntimeSpanContext, RuntimeSpan (+5 more)

### Community 7 - "entities.py"
Cohesion: 0.06
Nodes (17): Decisions, Error types live in `src/core/`, The adapter decides the type, VoiceChannelError, VoiceConnectionError, VoicePermissionError, DepartedMemberResolution, FailingTTSEngine (+9 more)

### Community 8 - "tests/conftest.py"
Cohesion: 0.03
Nodes (16): AudioQueueStatusView, IAudioFileCleanup, IAudioQueue, IInputListener, IVoiceChannelRepository, build_speak_use_case(), _build(), mock_audio_cleanup() (+8 more)

### Community 9 - "SpeakTextResult"
Cohesion: 0.05
Nodes (9): SpeakTextResult, SpeakController, start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), start_processing_for_item(), TestBearerTokenParsing, TestConfigOverrideErrorDoesNotLeakInternals (+1 more)

### Community 10 - "AudioQueueItem"
Cohesion: 0.05
Nodes (18): AudioQueueItem, TTSRequest, load(), test_inmemory_queue_load_baseline_records_backpressure(), test_inmemory_queue_load_baseline_records_throughput(), _write_report(), _FakeSpan, _FakeSpanContext (+10 more)

### Community 11 - "TestFishAudioEngine"
Cohesion: 0.13
Nodes (4): _FakeFishResponse, _patch_fish_session(), TestFishAudioEngine, _tracking_create()

### Community 12 - "engines.py"
Cohesion: 0.09
Nodes (6): _cleanup_temp_audio_file_when_done(), _cleanup(), _create_temp_audio_path(), EdgeTTSEngine, Pyttsx3Engine, _remove_temp_audio_file()

### Community 13 - "Config"
Cohesion: 0.07
Nodes (39): Config, restore_process_environment(), _stream_env(), test_a_blank_twitch_pair_counts_as_unset_and_logs_nothing(), test_a_partial_twitch_pair_disables_the_feature_without_failing_startup(), test_config_accepts_a_padded_fish_voice_id_at_boot(), test_config_accepts_fish_audio_engine_when_key_is_present(), test_config_accepts_postgres_backend_when_database_url_is_present() (+31 more)

### Community 14 - "DesktopAppLifecycleCoordinator"
Cohesion: 0.06
Nodes (13): DesktopAppLifecycleCoordinator, DesktopTTSProcessorLike, HotkeyManagerLike, NotificationServiceLike, test_runtime_lifecycle_process_pending_ui_action_runs_next_action(), test_runtime_lifecycle_run_main_loop_falls_back_to_input_when_console_backend_is_unavailable(), test_runtime_lifecycle_run_main_loop_processes_ui_actions_while_tray_is_running(), test_runtime_lifecycle_run_main_loop_shows_main_window_when_tkinter_is_available() (+5 more)

### Community 15 - "PostgreSQLConfigStorage"
Cohesion: 0.09
Nodes (10): 1. Data, persistence, telemetry, generics, 2. Discord, Container, optional dependencies, 3. GUI and tray, Tasks, PostgreSQLConfigStorage, FakeConnection, FakeCursor, test_postgres_storage_deletes_config() (+2 more)

### Community 17 - "MockVoiceChannel"
Cohesion: 0.08
Nodes (5): SecurityTestChannel, __init__(), MockVoiceChannel, ResolutionRepository, TestVoiceChannelResolutionService

### Community 18 - "test_audio_queue.py"
Cohesion: 0.19
Nodes (5): _assert_removed(), _seed(), _stored_payload(), TestMalformedStoredItems, _without()

### Community 19 - "DiscordVoiceChannel"
Cohesion: 0.08
Nodes (6): Context, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, DiscordVoiceChannel

### Community 20 - "speak_use_case.py"
Cohesion: 0.10
Nodes (6): Notes, Bot `/speak`, BotRuntimeObservabilityDTO, SpeakTextUseCase, BotRuntimeTelemetry, NoOpBotRuntimeTelemetry

### Community 21 - "os"
Cohesion: 0.18
Nodes (6): load_env_file(), main(), test_discord_request(), get_default_bot_speak_token(), redis_queue(), _require_redis_integration()

### Community 22 - "test_twitch_provider.py"
Cohesion: 0.06
Nodes (40): LookupStatus, AiohttpTransport, HttpResponse, TransportError, assert_no_secret(), calls_to(), Clock, FakeTransport (+32 more)

### Community 23 - "ConfigDialogsPresenter"
Cohesion: 0.20
Nodes (3): ConfigDialogsPresenter, DialogFeedback, test_config_dialogs_presenter_validates_initial_setup()

### Community 24 - "DiscordLocaleResolver"
Cohesion: 0.08
Nodes (7): _process(), command_translation(), DiscordLocaleResolver, normalize_discord_locale(), supported_message_locales(), TestDiscordI18n, test_streams_messages_exist_in_every_locale()

### Community 25 - "ConfigureTTSUseCase"
Cohesion: 0.09
Nodes (5): ConfigureTTSUseCase, TestConfigureTTSUseCase, TestConfigureTTSUseCaseRejectionPaths, _refuse(), TestFishAudioStoresWhatItValidated

### Community 26 - "dataclasses"
Cohesion: 0.12
Nodes (4): DiscordSpeakPreparationResult, SpeakTextInputDTO, normalize_fish_audio_reference_id(), TestFishAudioReferenceIdShape

### Community 28 - "HotkeyManagerLike"
Cohesion: 0.12
Nodes (3): ConfigurationCoordinatorLike, HotkeyManagerLike, NotificationFeedbackPort

### Community 29 - "bot.py"
Cohesion: 0.12
Nodes (5): _configure_logging(), main(), run(), TestBot, TestBotModule

### Community 30 - "InMemoryRateLimiter"
Cohesion: 0.15
Nodes (9): RateLimiter, RateLimitRequest, InMemoryRateLimiter, test_in_memory_rate_limiter_allows_requests_under_limit(), test_in_memory_rate_limiter_blocks_requests_over_limit(), test_in_memory_rate_limiter_evicts_expired_scopes(), test_in_memory_rate_limiter_isolates_scopes(), test_in_memory_rate_limiter_reopens_scope_after_window() (+1 more)

### Community 31 - "ADR 0001: Record Architecture Decisions"
Cohesion: 0.33
Nodes (5): ADR 0001: Record Architecture Decisions, Consequences, Context, Decision, Status

### Community 32 - "._create_main_layout"
Cohesion: 0.24
Nodes (3): build_action_buttons(), build_header(), build_help_section()

### Community 33 - "generate_architecture_diagrams.py"
Cohesion: 0.24
Nodes (6): DiagramTarget, main(), _pyreverse_args(), _run_pyreverse(), _wrap_mermaid(), _write_index()

### Community 35 - "ADDED Requirements"
Cohesion: 0.18
Nodes (10): ADDED Requirements, Requirement: Engine scope limited to the bot runtime, Requirement: Temporary audio lifecycle, Requirement: Voice identifier shape validation, Scenario: Cancelled synthesis removes its artifact, Scenario: Desktop engine picker omits Fish Audio, Scenario: Desktop reaches Fish Audio only through the bot, Scenario: Failed synthesis removes its artifact (+2 more)

### Community 37 - "RuntimeTTSCatalog"
Cohesion: 0.10
Nodes (7): TTSVoiceOption, RuntimeTTSCatalog, MockTTSCatalog, test_gui_config_handle_voice_selection_updates_fields(), test_runtime_tts_catalog_caches_pyttsx3_voice_enumeration(), test_runtime_tts_catalog_exposes_pyttsx3_voice_names_as_selectable_values(), test_runtime_tts_catalog_includes_edge_tts_profiles()

### Community 38 - "test_tts_engines.py"
Cohesion: 0.08
Nodes (7): FileAudioCleanup, GTTSEngine, TestGTTSEngineIntegration, TestPyttsx3EngineIntegration, TestEdgeTTSEngine, TestGTTSEngine, TestRoutedTTSEngine

### Community 39 - "test_discord_voice_channel.py"
Cohesion: 0.10
Nodes (8): build_adapter(), connected_client(), FakeDiscordChannel, FakeVoiceClient, fatal_close_error(), forbidden_error(), isolate_playback(), TestDiscordVoiceChannelErrors

### Community 40 - "GUIConfig"
Cohesion: 0.14
Nodes (3): GUIConfig, _bind(), _on_mousewheel()

### Community 41 - "FishAudioEngine"
Cohesion: 0.13
Nodes (4): 10. Second review round applied, 8. Review findings applied, FishAudioEngine, FishAudioError

### Community 42 - "SystemTrayService"
Cohesion: 0.05
Nodes (14): SystemTrayStatusDTO, NullSystemTrayIcon, SystemTrayService, test_null_system_tray_icon_is_never_available(), test_py_system_tray_icon_quit_with_handler_delegates_without_hiding(), test_py_system_tray_icon_quit_without_handler_only_hides_tray(), test_py_system_tray_icon_status_click_delegates_to_open_handler(), test_py_system_tray_icon_uses_open_as_default_menu_action() (+6 more)

### Community 43 - "StreamPoller"
Cohesion: 0.15
Nodes (13): PollSummary, PollPort, StreamPoller, CountingPoll, test_a_stopped_poller_can_start_again(), test_an_exception_in_a_check_does_not_end_the_loop(), test_first_check_does_not_wait_for_the_interval(), test_first_check_runs_immediately_then_repeats_each_interval() (+5 more)

### Community 45 - "test_config_helpers.py"
Cohesion: 0.13
Nodes (16): build_updated_config(), normalize_optional_text(), prompt_numeric_input(), resolve_text_value(), validate_numeric_field(), test_build_updated_config_applies_new_values(), test_build_updated_config_preserves_existing_values_for_none_fields(), test_normalize_optional_text_returns_none_for_blank_value() (+8 more)

### Community 46 - "test_main_window.py"
Cohesion: 0.18
Nodes (14): build_main_window(), DummyLabel, DummyRoot, DummyVar, test_main_window_clear_logs_resets_widget_and_pushes_log(), test_main_window_drain_logs_appends_messages_and_reschedules(), test_main_window_drain_ui_actions_runs_callback_and_reschedules(), test_main_window_handle_refresh_voice_context_updates_voice_context_message() (+6 more)

### Community 47 - "TTSConfig"
Cohesion: 0.06
Nodes (11): Constraints, Context, Measured facts, 3. Runtime wiring, TTSConfig, ITTSEngine, _SyncLoadable, RoutedTTSEngine (+3 more)

### Community 48 - "TTSCatalog"
Cohesion: 0.11
Nodes (8): 12. Third review round applied, Decisions, CommunityVoiceDirectory, TTSCatalog, _BaseConfigEmbedBuilder, DiscordConfigCommandHandler, DiscordServerConfigCommandHandler, _shorten()

### Community 49 - "Small Cloud VM Deploy"
Cohesion: 0.06
Nodes (34): 1. Prerequisites, 2. Provision with OpenTofu, 3. Runtime env file, 4. First deploy, Access, Architecture, Daily use, Deploy from GitHub (+26 more)

### Community 50 - "DesktopAppConfig"
Cohesion: 0.04
Nodes (19): EnvironmentUpdater, DesktopAppConfig, DiscordConfig, HotkeyConfig, InterfaceConfig, NetworkConfig, get_config_directory(), ConfigurationRepository (+11 more)

### Community 51 - "logging"
Cohesion: 0.05
Nodes (9): is_keyboard_backend_available(), KeyboardHookBackend, is_system_tray_available(), create_desktop_application(), main(), create_default_cleanup_service(), KeyboardCleanupService, test_keyboard_hook_backend_delegates_to_keyboard_module() (+1 more)

### Community 53 - "IConfigRepository"
Cohesion: 0.06
Nodes (3): IConfigRepository, InMemoryConfigRepository, TestInMemoryConfigRepository

### Community 54 - "contracts.py"
Cohesion: 0.10
Nodes (6): BotErrorResponseDTO, BotHealthResponseDTO, BotSpeakRequestDTO, BotVoiceContextResponseDTO, DiscordBotHttpResponse, DiscordBotHttpTransport

### Community 55 - "ADDED Requirements"
Cohesion: 0.10
Nodes (19): ADDED Requirements, Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Scenario: Connection attempt times out (+11 more)

### Community 56 - "AudioFile"
Cohesion: 0.08
Nodes (9): Requirement: Configuration parameter mapping, Scenario: Audio returned in a playable format, Scenario: Default rate maps to neutral speed, Scenario: High rate stays within the accepted maximum, Scenario: Low rate clamped to the accepted minimum, AudioFile, generate_audio(), TestAudioFile (+1 more)

### Community 57 - ".create_default"
Cohesion: 0.04
Nodes (27): DesktopConfigurationApplicationService, DesktopConfigurationCoordinator, DesktopApp, DesktopAppHotkeyHandler, ConfigurationService, HotkeyEvent, test_desktop_runtime_startup_and_minimum_flow_smoke(), test_desktop_app_handle_configure_pauses_hotkeys_while_gui_is_open() (+19 more)

### Community 59 - "docs/README.md"
Cohesion: 0.17
Nodes (3): Argo CD GitOps, Architecture Decision Records, Index

### Community 60 - "Production Runbooks"
Cohesion: 0.07
Nodes (30): Alertmanager Incident Routing, Contain, Contain, Contain, Engine Degradation, First Response, Follow-Up, Follow-Up (+22 more)

### Community 61 - "DiscordSpeakRequestBuilder"
Cohesion: 0.24
Nodes (5): DiscordSpeakRequestBuilder, _config_use_case_stub(), test_builder_requires_guild_id(), TestFishAudioVoiceFallThrough, TestSuppliedProviderVoiceSignal

### Community 62 - "test_discord_streams_commands.py"
Cohesion: 0.09
Nodes (56): AddStreamerResult, RemoveStreamerResult, StreamListing, announcer_for(), assert_logged_class_only(), build_real_commands(), http_error(), interaction() (+48 more)

### Community 63 - "Core References And Their Practical Impact"
Cohesion: 0.09
Nodes (22): Building Evolutionary Architectures, Clean Architecture, Clean Code, Concepts The Repository Intentionally Applies, Concepts To Apply Carefully, Core References And Their Practical Impact, Design Patterns: Elements of Reusable Object-Oriented Software (GoF), Designing Data-Intensive Applications (+14 more)

### Community 64 - "HotkeyTextCaptureSession"
Cohesion: 0.07
Nodes (9): is_pyttsx3_available(), HotkeyCaptureResult, HotkeyTextCaptureSession, _DesktopAppTTSStatusGateway, test_hotkey_capture_session_ignores_empty_capture_and_reset_clears_state(), test_hotkey_capture_session_returns_result_for_completed_text(), test_hotkey_capture_session_supports_alias_keys_and_backspace(), test_pyttsx3_adapter_raises_when_library_is_unavailable() (+1 more)

### Community 66 - "DesktopBotGateway"
Cohesion: 0.05
Nodes (10): CheckDesktopBotConnectionUseCase, DesktopBotGateway, FetchDesktopBotVoiceContextUseCase, SendDesktopBotTestMessageUseCase, FakeDesktopBotGateway, test_check_desktop_bot_connection_requires_bot_url(), test_fetch_desktop_bot_voice_context_requires_member_id(), test_send_desktop_bot_test_message_delegates_to_gateway() (+2 more)

### Community 68 - "Windows Bot Deploy With WinSW"
Cohesion: 0.10
Nodes (21): 1. Download WinSW, 2.5. Prepare the server `.env`, 2. Copy the XML template, 3. Optional: run with a dedicated service account, 4. Install the service, Bot HTTP API is not reachable from another machine, Does it auto-update when `main` changes?, Install steps (+13 more)

### Community 69 - "on_ready"
Cohesion: 0.10
Nodes (10): Context, D6. Poller runtime in `bot_runtime/`, Design, Goals / Non-Goals, Migration Plan, Risks / Trade-offs, 5. Runtime wiring and configuration, on_ready() (+2 more)

### Community 70 - "RateLimitResult"
Cohesion: 0.16
Nodes (7): RateLimitResult, DiscordSpeakPresenter, test_rate_limit_retry_without_retry_after_keeps_contract_message(), TestDiscordSpeakPresenter, TestRateLimitPrecedesOverrideValidation, check(), check()

### Community 71 - "test_opentelemetry_runtime.py"
Cohesion: 0.10
Nodes (12): _FakeMetricExporter, _FakeMetricReader, _FakePropagate, _FakeResource, _FakeSpanExporter, _FakeSpanKind, _FakeSpanProcessor, _FakeStatus (+4 more)

### Community 72 - "StreamNotificationRepository"
Cohesion: 0.06
Nodes (14): Desktop App, Discord Bot, Entry Points, Bot stream notifications (bot runtime only), Desktop hotkey to speech, Shared flow examples, ConfigureStreamsChannel, ListStreamers (+6 more)

### Community 73 - "Requirements"
Cohesion: 0.10
Nodes (19): Purpose, Requirement: Every failed item is recorded consistently, Requirement: Timeouts keep their own codes, Requirement: Unrelated failures are not reported as voice failures, Requirement: Voice connection failures are reported as such, Requirement: Voice permission refusals are reported as such, Requirements, Scenario: Connection attempt times out (+11 more)

### Community 74 - "resolve_ffmpeg_executable"
Cohesion: 0.24
Nodes (6): has_ffmpeg_runtime(), _is_usable_executable(), resolve_ffmpeg_executable(), test_has_ffmpeg_runtime_is_false_when_configured_path_is_invalid_and_path_lookup_fails(), test_resolve_ffmpeg_executable_falls_back_to_path_when_configured_path_is_invalid(), test_resolve_ffmpeg_executable_uses_valid_configured_path()

### Community 75 - "ARCHITECTURE.md"
Cohesion: 0.07
Nodes (27): Config, Dependency Rules, Desktop App, Architecture Diagrams, Diagram set, Editing guidance, How to keep them updated, Recommended reading order (+19 more)

### Community 76 - "quality_gates.py"
Cohesion: 0.08
Nodes (31): _build_parser(), _class_matches_path(), _coverage_line_totals(), CoverageDomainGate, CoverageGateConfig, CoverageGateResult, evaluate_coverage_gates(), _evaluate_domain_gate() (+23 more)

### Community 77 - "Dependency Maintenance"
Cohesion: 0.06
Nodes (34): 1. Inspect the current state, 2. Choose the upgrade style, 3. Upgrade in the environment first, 4. Update the requirement files deliberately, 5. Validate the migration, Best Practices, Dependency Maintenance, Goals (+26 more)

### Community 78 - "IVoiceChannel"
Cohesion: 0.05
Nodes (4): DiscordVoiceChannelCacheStatsDTO, VoiceChannelResolution, IVoiceChannel, DiscordVoiceChannelRepository

### Community 79 - "test_bot_desktop_http_contract.py"
Cohesion: 0.14
Nodes (16): _desktop_transport(), _FakeResponse, _route(), _speak_request(), test_desktop_handles_non_json_error_body(), test_desktop_parses_bot_health_payload(), test_desktop_parses_bot_voice_context_success_payload(), test_desktop_parses_voice_context_not_in_channel_payload() (+8 more)

### Community 80 - "test_release_script.py"
Cohesion: 0.30
Nodes (9): _assert_nothing_released(), _run_script(), test_check_honours_target_overrides(), test_check_refuses_deploy_arguments(), test_failed_instance_check_stops_before_tagging(), test_gcloud_warning_does_not_hide_running_status(), test_instance_lookup_gets_no_stdin(), test_running_instance_is_checked_before_tag_and_push() (+1 more)

### Community 81 - "test_stream_notifications.py"
Cohesion: 0.17
Nodes (33): AnnounceFailure, StatusBatch, announcer(), FakeProvider, live(), poller(), provider(), repo() (+25 more)

### Community 82 - "HTTPServer"
Cohesion: 0.18
Nodes (12): HTTPServer, test_bot_health_endpoint_smoke(), test_http_server_applies_cors_headers_for_allowed_origin(), test_http_server_configures_max_request_body_size(), test_http_server_does_not_apply_cors_headers_for_unlisted_origin(), test_http_server_exposes_health_version_and_about_routes(), test_http_server_rejects_speak_preflight_for_unlisted_origin(), test_http_server_returns_503_when_readiness_provider_is_missing() (+4 more)

### Community 83 - "test_discord_community_voices.py"
Cohesion: 0.11
Nodes (20): _compact_count(), _Catalog, _commands(), _Directory, _field(), _interaction(), _result(), test_autocomplete_appends_community_voices_after_catalog() (+12 more)

### Community 84 - "Environment Setup"
Cohesion: 0.11
Nodes (18): 1. Create `.venv`, 2. Activate `.venv`, 3. Install Dependencies, 4. Install FFmpeg On Windows For Discord Voice, 5.1. Local Bot Storage, 5.2. Optional Redis Queue For The Bot, 5.3. Full Local Production Stack, 5. Validate The Environment (+10 more)

### Community 85 - "test_fish_audio_voice_directory.py"
Cohesion: 0.16
Nodes (13): _Clock, _directory(), _FakeResponse, _FakeSession, _item(), test_browse_sorts_by_use_and_filters_language(), test_cached_voice_remembers_search_results_without_io(), test_failures_return_empty_without_leaking_the_key() (+5 more)

### Community 86 - "container.py"
Cohesion: 0.05
Nodes (13): VoiceRuntimeAvailability, VoiceRuntimeStatus, DependencyVoiceRuntimeAvailability, DiscordAboutCommandHandler, StreamCommandUseCases, _VoiceSelection, command_text(), DiscordCommandTranslator (+5 more)

### Community 87 - "generated/README.md"
Cohesion: 0.12
Nodes (10): Generated Architecture Diagrams, When to use generated diagrams, Generated Application Diagram, Generated Core Diagram, Generated Desktop Runtime Diagram, Generated Infrastructure Diagram, Generated Presentation And Bot Runtime Diagram, Files (+2 more)

### Community 88 - "Scripts Directory"
Cohesion: 0.12
Nodes (17): Build Scripts, CI/CD Integration, Contributing, Dependency Errors, Included Capabilities, Linux Permissions, Manual Checks, OCI Deployment (+9 more)

### Community 89 - "ConfigureInterfaceLanguageUseCase"
Cohesion: 0.08
Nodes (3): ConfigureInterfaceLanguageUseCase, InterfaceLanguagePreferenceRepository, InterfaceLanguagePreferenceResult

### Community 90 - "readiness.py"
Cohesion: 0.15
Nodes (11): BotDependencyReadinessDTO, BotReadinessResponseDTO, BotReadinessProbe, ConfigStorageHealthPort, RedisHealthPort, _config(), _dependency(), test_readiness_reports_not_ready_when_postgres_connect_method_is_missing() (+3 more)

### Community 91 - "test_config_dialogs.py"
Cohesion: 0.08
Nodes (19): InitialSetupResult, InitialSetupGUI, build_fake_tk_module(), build_fake_ttk_module(), DummyRoot, DummyVar, test_config_dialogs_presenter_builds_initial_setup_result(), test_console_initial_setup_handles_invalid_ids_and_defaults() (+11 more)

### Community 92 - "Environment Configuration"
Cohesion: 0.25
Nodes (8): Bundled Docker + Postgres + Redis Stack, Cloud Production, Environment Configuration, Environment Inventory, Environment Summary, Local Development, Local Postgres Only, Runtime Sources

### Community 93 - "Testing"
Cohesion: 0.07
Nodes (25): Desktop App in `.venv`, Environment, Future Categories, Good Practices, Integration tests, Manual validation, Recommended Execution Flow, Running Integration Tests (+17 more)

### Community 94 - "DesktopAppMainWindowPresenter"
Cohesion: 0.18
Nodes (6): DesktopAppMainWindowPresenter, MainWindowMessage, test_main_window_presenter_builds_incomplete_config_message_with_local_fallback(), test_main_window_presenter_builds_invalid_value_message(), test_main_window_presenter_builds_ready_config_message(), test_main_window_presenter_builds_success_status()

### Community 95 - "ConfigureTTSResult"
Cohesion: 0.17
Nodes (5): 4. Validation and presentation, ConfigureTTSResult, ResultBase, TTSConfigurationData, test_builder_creates_request_with_voice_override()

### Community 96 - "TTSFallbackChain"
Cohesion: 0.10
Nodes (3): TTSDeliveryEngine, TTSDeliveryEngineWithError, TTSFallbackChain

### Community 98 - "test_architecture_boundaries.py"
Cohesion: 0.13
Nodes (14): _find_forbidden_imports(), _iter_python_files(), _matches_forbidden_prefix(), _resolve_module(), test_application_layer_does_not_import_infrastructure(), test_clean_architecture_layers_keep_inward_dependency_flow(), test_desktop_runtime_stays_independent_from_bot_runtime(), test_presentation_layer_does_not_import_infrastructure() (+6 more)

### Community 100 - "pytest"
Cohesion: 0.26
Nodes (7): _build_item(), redis_queue(), _require_redis_integration(), test_redis_queue_expires_completed_items_and_rewrites_history(), test_redis_queue_preserves_fifo_and_refreshes_positions(), test_redis_queue_skips_a_head_without_stored_content(), test_redis_queue_uses_real_lock_and_processing_lease_semantics()

### Community 101 - "Release Checklist"
Cohesion: 0.13
Nodes (15): Bot, Closeout, Deploy, Desktop, Desktop App, Discord Bot, Immediate Post-Deploy Checks, Metrics Check (+7 more)

### Community 102 - "RedisAudioQueue"
Cohesion: 0.18
Nodes (3): AudioQueueItemStatus, RedisAudioQueue, TestRedisAudioQueue

### Community 105 - "Distributed TTS System"
Cohesion: 0.13
Nodes (15): Architecture, Author, Contents, Distributed TTS System, Documentation, Future Improvements, License, Notes (+7 more)

### Community 107 - "DiscordStreamAnnouncer"
Cohesion: 0.08
Nodes (14): D1. Detect by polling Twitch Helix with an app access token, D2. Contracts are application-layer Protocols, D3. Platform inference lives in application, URL parsing per provider, D4. Data model keyed by `(guild_id, platform, channel_id)`, D7. Presentation, D8. Settings, Decisions, AnnounceResult (+6 more)

### Community 108 - "PostgreSQLInterfaceLanguagePreferenceRepository"
Cohesion: 0.10
Nodes (8): PostgreSQLInterfaceLanguagePreferenceRepository, FailingConnection, FakeConnection, FakeCursor, test_json_interface_language_preferences_save_load_and_delete(), test_postgres_guild_language_read_exception_does_not_cache_missing_locale(), test_postgres_interface_language_preferences_save_load_and_delete(), test_postgres_user_language_read_exception_does_not_cache_missing_locale()

### Community 110 - "Elite Upgrade Implementation Plan"
Cohesion: 0.14
Nodes (13): Chosen Upgrade Stack, Commit And Validation Rule, Current Baseline, Elite Upgrade Implementation Plan, Implementation Status, Non-Goals For The First Pass, Phase 1: Supply Chain Security, Phase 2: Release Engineering (+5 more)

### Community 111 - ".claude/agents/data-analyst.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 112 - "http_controllers.py"
Cohesion: 0.10
Nodes (6): VoiceContextResult, VoiceContextQueryDTO, HTTPSpeakPresenter, HTTPVoiceContextPresenter, TestHTTPSpeakPresenter, TestHTTPVoiceContextPresenter

### Community 113 - "Handoff: stream notifications (add-stream-notifications)"
Cohesion: 0.50
Nodes (3): Handoff: stream notifications (add-stream-notifications), Open, State

### Community 114 - "DiscordStreamsCommandHandler"
Cohesion: 0.14
Nodes (5): DiscordStreamsCommandHandler, action(), action(), action(), StreamChoice

### Community 115 - "deploy-gcp.sh"
Cohesion: 0.25
Nodes (17): check_instance(), check_ssh_key(), fail(), log(), main(), remote(), require(), deploy-gcp.sh script (+9 more)

### Community 116 - "DiscordCommands"
Cohesion: 0.09
Nodes (14): DiscordCommands, about(), config(), config_reset(), join(), leave(), server_config(), server_config_reset() (+6 more)

### Community 117 - "Deployment Guide"
Cohesion: 0.15
Nodes (13): Deployment Guide, I need backup and restore for the database, I need production runbooks or release operations, I need staging or rollback guidance, I only need environment variables, I want a lightweight always-on cloud deploy, I want Docker plus Postgres, I want only local Postgres (+5 more)

### Community 118 - "CommunityVoice"
Cohesion: 0.10
Nodes (7): 1. Free model, 2. Voice directory, 3. Presentation, 4. Validation, CommunityVoice, NoCommunityVoiceDirectory, FishAudioVoiceDirectory

### Community 119 - "asyncio"
Cohesion: 0.10
Nodes (10): main(), migrate(), GuildConfigRepository, JSONConfigStorage, test_guild_config_repository_get_config_loads_persisted_value_on_cache_miss(), test_guild_config_repository_prefers_user_scope_over_guild_scope(), test_update_config_async_can_persist_user_scoped_voice(), test_update_config_async_preserves_persisted_fields_after_cache_miss() (+2 more)

### Community 120 - "helix.py"
Cohesion: 0.09
Nodes (8): D5. One check = `PollStreamsOnce`, a pure decision over fetched state, 1. Contracts and decision logic (application), ChannelLookup, ChannelRef, is_json_array(), HttpTransport, _ProviderFailure, TwitchStreamStatusProvider

### Community 121 - "_FakeProvider"
Cohesion: 0.18
Nodes (4): _FakeMeterProvider, _FakeProvider, _FakeTracerProvider, test_shutdown_flushes_meter_and_tracer_providers()

### Community 122 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Requirement: Community voice suggestions, Requirement: Discoverable guidance, Requirement: Free model default, Requirement: Suggestions never break the option, Scenario: Browsing with an empty field, Scenario: Confirming a picked voice, Scenario: Model unset (+7 more)

### Community 123 - "JSONStreamNotificationRepository"
Cohesion: 0.11
Nodes (9): 1. Replacement by kind of value, JSONStreamNotificationRepository, change(), run(), apply(), change(), change(), change() (+1 more)

### Community 124 - "_FakeSpan"
Cohesion: 0.17
Nodes (3): _FakeSpan, _FakeStartedSpan, _FakeTracer

### Community 126 - ".claude/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 127 - "Docker + Postgres + Redis Deploy"
Cohesion: 0.14
Nodes (13): 1. Prepare environment, 2.1. Local Postgres only, 2. Start the stack, 3. Check status, 3. Explore telemetry, 4. Stop the stack, `BOT_SPEAK_TOKEN must be set when DISCORD_BOT_HOST is not loopback`, Credential change note (+5 more)

### Community 128 - "application/stream_notifications.py"
Cohesion: 0.12
Nodes (16): AddStreamer, AddStreamerStatus, parse_streamer_input(), _parse_url(), ParsedStreamerInput, ParseStatus, test_add_by_name_and_by_url_register_the_same_streamer(), test_add_garbage_is_invalid() (+8 more)

### Community 129 - "Runtime Flows"
Cohesion: 0.18
Nodes (11): Design note, Desktop App flow, Discord bot flow, Entry path, Entry path, Main responsibilities, Main responsibilities, Reading order for new contributors (+3 more)

### Community 130 - "settings.py"
Cohesion: 0.18
Nodes (3): _clear_stale_dotenv_values(), _load_environment_snapshot(), _read_dotenv_values()

### Community 131 - "test_http_controllers.py"
Cohesion: 0.11
Nodes (7): GetCurrentVoiceContextUseCase, ConfigOverrideError, VoiceContextController, _FakeSpan, _FakeSpanContext, TestConfigOverrideErrorInvariants, TestVoiceContextController

### Community 132 - "dto/__init__.py"
Cohesion: 0.04
Nodes (20): DesktopAppRuntimeStatusDTO, DesktopTTSServiceStatusDTO, DesktopBotActionResultDTO, DesktopBotConnectionStatusDTO, DesktopBotVoiceContextResultDTO, DesktopBotVoiceContextStatusDTO, DesktopConfigurationSaveResultDTO, DesktopAppStatusBuilder (+12 more)

### Community 133 - "vm-deploy.sh"
Cohesion: 0.36
Nodes (10): compose(), detect_architecture(), fail(), log(), main(), read_env_value(), vm-deploy.sh script, usage() (+2 more)

### Community 134 - "test_tts_services.py"
Cohesion: 0.03
Nodes (36): Notes, DesktopTTSFlowService, DesktopTTSStatusUseCase, build_tts_engine_chain(), get_default_discord_bot_url(), HttpDiscordBotClient, DesktopAppTTSService, DiscordTTSService (+28 more)

### Community 137 - "PostgreSQLStreamNotificationRepository"
Cohesion: 0.12
Nodes (5): _group(), _is_row(), PostgreSQLStreamNotificationRepository, _require_row(), test_pg_requires_driver_when_no_factory()

### Community 139 - "data-analyst.agent.md"
Cohesion: 0.13
Nodes (14): Anti-patterns to avoid, Authority, Boundaries, Collaboration, Context rules, Data quality checklist, Expected output, Experiment protocol (+6 more)

### Community 140 - "server.py"
Cohesion: 0.20
Nodes (3): _append_vary_origin(), _null_span_context, test_desktop_client_posts_speak_request_to_bot_http_endpoint()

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

### Community 148 - "TTSExecutionResult"
Cohesion: 0.04
Nodes (18): DesktopTTSStatusDTO, SpeakTextExecutionUseCase, TTSExecutionResult, prepare_tts_text(), DesktopAppTTSProcessor, DesktopAppTTSResultPresenter, DesktopTTSExecutionService, KeyboardCleanupPort (+10 more)

### Community 149 - "TestStreamNotificationsWiring"
Cohesion: 0.18
Nodes (4): _streams_group(), TestContainerWiring, TestStreamNotificationsWiring, _write_env()

### Community 150 - "config_dialogs.py"
Cohesion: 0.18
Nodes (3): ConfigInterface, ConsoleConfig, test_console_config_keeps_existing_values_when_inputs_are_blank()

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

### Community 158 - "0007. Adopt Argo CD For Kubernetes GitOps Deployments"
Cohesion: 0.33
Nodes (5): 0007. Adopt Argo CD For Kubernetes GitOps Deployments, Consequences, Context, Decision, Status

### Community 159 - "Bot/Desktop HTTP Contract"
Cohesion: 0.29
Nodes (7): Bot/Desktop HTTP Contract, Endpoints, `GET /health`, `GET /voice-context`, Implementation rule, `POST /speak`, Why this exists

### Community 160 - "Documentation"
Cohesion: 0.25
Nodes (8): Conventions, Documentation, Getting Started, Governance, Maintenance, Navigation, Operate And Deploy, Understand The System

### Community 161 - "BotQueueWorker"
Cohesion: 0.10
Nodes (4): BotQueueWorker, _default_lock_renew_interval_seconds(), _null_span_context, QueueOrchestratorPort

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
Cohesion: 0.20
Nodes (10): Architecture boundary (hard rule), Contracts, Documentation placement, Environment, Language and encoding, Project Rules, Transition code, Two runtimes (+2 more)

### Community 169 - "LocalPyTTSX3Engine"
Cohesion: 0.05
Nodes (11): Pyttsx3Adapter, build_tts_processor(), LocalPyTTSX3Engine, TTSEngine, configure_pyttsx3_engine(), list_pyttsx3_voices(), _normalize_voice_token(), Pyttsx3EngineLike (+3 more)

### Community 170 - "test_queue_worker_redis_integration.py"
Cohesion: 0.19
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

### Community 177 - "Fish Audio TTS Engine"
Cohesion: 0.22
Nodes (8): Configuration, Credential status, Failure modes, Fish Audio TTS Engine, How billing actually behaves, Models, Privacy, What this engine does not do

### Community 178 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Deletion targets the channel where the announcement was posted, Requirement: Listing shows registrations and live state, Requirement: No announcements without a configured channel, Requirement: Provider failures never delete announcements, Requirement: Renamed channels keep working, Scenario: Channel changed during a live stream (+5 more)

### Community 179 - "Container"
Cohesion: 0.12
Nodes (14): Container, on_connect(), on_disconnect(), on_resumed(), _build_config(), test_container_builds_fish_audio_settings_from_config(), test_container_builds_no_fish_audio_settings_without_a_key(), test_container_requires_redis_dependency_for_redis_backend() (+6 more)

### Community 180 - ".github/skills/openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 181 - "_FakeCounter"
Cohesion: 0.20
Nodes (4): _FakeCounter, _FakeHistogram, _FakeMeter, test_runtime_records_tts_submission_and_latency_metrics()

### Community 183 - "use_cases.py"
Cohesion: 0.09
Nodes (3): JoinVoiceChannelUseCase, LeaveVoiceChannelUseCase, TestVoiceChannelUseCases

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

### Community 189 - "Load Testing"
Cohesion: 0.50
Nodes (3): Current Baseline, Load Testing, Local Run

### Community 190 - "Documentation Organization"
Cohesion: 0.50
Nodes (3): Documentation Organization, Quick examples, Rules

### Community 192 - "visual-designer.agent.md"
Cohesion: 0.20
Nodes (9): Analysis protocol, Authority, Boundaries, Collaboration, Context rules, Expected output, Mission, Responsibilities (+1 more)

### Community 193 - "Protocol"
Cohesion: 0.08
Nodes (7): AudioQueueHealthPort, BotReadinessConfig, ConfigRepositoryHealthPort, DatabaseConnectionPort, DatabaseCursorPort, DiscordClientReadinessPort, QueueWorkerReadinessPort

### Community 194 - "ADR 0010: Approved Deploys From GitHub Actions Through IAP"
Cohesion: 0.07
Nodes (22): ADR 0003: Use Redis For Queue Coordination, Consequences, Context, Decision, Status, ADR 0006: Use OpenTofu As The Infrastructure Baseline, Consequences, Context (+14 more)

### Community 195 - "add-fish-audio-engine/tasks.md"
Cohesion: 0.15
Nodes (10): 11. Open, with owners, 13. Production deploy (GCP e2-micro), 14. Still open, 1. Configuration and credentials, 2. Engine implementation, 5. Tests, 6. Deployment and documentation, 7. Review gates (+2 more)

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
Cohesion: 0.09
Nodes (21): guild_file(), pg(), pg_state(), repo(), sub(), test_json_concurrent_updates_do_not_lose_each_other(), test_json_corrupt_file_is_moved_aside_and_service_recovers(), test_json_duplicate_add_keeps_one_registration() (+13 more)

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
Cohesion: 0.20
Nodes (9): 2. No type claims more than the code checks, 3. Guard test with a shrinking allowance, from stage 1, 4. No new suppressions, Context, Decisions, Design, Goals / Non-Goals, Migration Plan (+1 more)

### Community 227 - "add-fish-audio-engine/design.md"
Cohesion: 0.18
Nodes (10): Decisions, Fail closed at startup when the engine is selected without a key, Findings from implementation and review, Goals / Non-Goals, Migration Plan, Open Questions, `rate` maps to `prosody.speed`, Risks / Trade-offs (+2 more)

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

### Community 237 - "persistence/stream_notifications.py"
Cohesion: 0.11
Nodes (10): coerce_float(), coerce_int(), _name(), require_json_object(), change(), _optional_int(), _Registration, _outcome() (+2 more)

### Community 238 - "Requirement: Announcement channel is configured per server"
Cohesion: 0.40
Nodes (5): Requirement: Announcement channel is configured per server, Scenario: Admin sets the channel, Scenario: Channel lacks bot permissions, Scenario: Default channel used when omitted, Scenario: No default channel available

### Community 239 - "Requirement: Unregistering removes the active announcement"
Cohesion: 0.40
Nodes (5): Requirement: Unregistering removes the active announcement, Scenario: Remove a channel that no longer exists on the platform, Scenario: Remove a renamed streamer, Scenario: Remove a streamer who is live, Scenario: Remove an unknown streamer

### Community 240 - "Bot Production Persistence"
Cohesion: 0.25
Nodes (7): Bot Production Persistence, Initial schema, Next recommended evolution, Recommendation, Runtime configuration, Suggested rollout, Why Postgres

### Community 241 - "StreamSubscription"
Cohesion: 0.10
Nodes (15): 2. Persistence, 3. Twitch provider, 4. Discord announcer and commands (presentation), 6. Documentation, 7. Integration checks and reviews, Tasks, RemoveStreamer, RemoveStreamerStatus (+7 more)

### Community 242 - "Requirement: Going live posts one announcement"
Cohesion: 0.50
Nodes (4): Requirement: Going live posts one announcement, Scenario: Server language is Portuguese, Scenario: Still live on later checks, Scenario: Streamer goes live

### Community 243 - "Requirement: Management commands require Manage Server"
Cohesion: 0.50
Nodes (4): Requirement: Management commands require Manage Server, Scenario: Any member lists streamers, Scenario: Command used outside a server, Scenario: Member without permission tries to register

### Community 244 - "language"
Cohesion: 0.20
Nodes (9): From Discord: search as you type, Requirement: User-supplied voice identity, Scenario: A one-off voice for a single utterance, Scenario: User configures an arbitrary voice model, Scenario: Voice autocomplete excludes Fish Audio, Context, Risks, language() (+1 more)

### Community 245 - "discord_presenters.py"
Cohesion: 0.19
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

### Community 251 - "audio_queue.py"
Cohesion: 0.16
Nodes (18): is_json_object(), _config_from_payload(), _ConfigPayload, _Discarded, _item_from_json(), _item_to_payload(), _ItemPayload, _MalformedItemError (+10 more)

### Community 252 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 254 - "Selecting a voice"
Cohesion: 0.50
Nodes (4): Anyone in a guild can choose the voice, Pasting an id, Selecting a voice, The voice may not be yours

### Community 255 - "add-fish-audio-voice-discovery/proposal.md"
Cohesion: 0.50
Nodes (3): Non-goals, What Changes, Why

### Community 256 - "Requirement: Error classification"
Cohesion: 0.29
Nodes (7): Requirement: Error classification, Scenario: Free model withdrawn or quota exhausted, Scenario: Invalid or revoked credential, Scenario: Network failure or timeout, Scenario: Request rejected as invalid, Scenario: Voice model unavailable, as actually observed, Scenario: Voice model unavailable, as documented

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

### Community 269 - "Requirement: Credential and model configuration"
Cohesion: 0.40
Nodes (5): Requirement: Credential and model configuration, Scenario: Credential never disclosed, Scenario: Engine selected without a configured key, Scenario: Key absent but engine unused, Scenario: Model header always present

### Community 271 - "1.5.0 - 2026-12-15"
Cohesion: 0.25
Nodes (7): 1.5.0 - 2026-12-15, Added, Added, Changed, Changelog, Fixed, Unreleased

### Community 272 - "Requirement: Configuration override validation on the HTTP entrypoint"
Cohesion: 0.50
Nodes (4): Requirement: Configuration override validation on the HTTP entrypoint, Scenario: Malformed Fish Audio voice in an override, Scenario: Unknown engine in an override, Scenario: Valid Fish Audio override accepted

### Community 273 - "Requirement: Fish Audio engine selection"
Cohesion: 0.50
Nodes (4): Requirement: Fish Audio engine selection, Scenario: Engine selected through environment, Scenario: Operator selects the engine at runtime, Scenario: Unresolvable voice still rejected

### Community 274 - "Interface design"
Cohesion: 0.25
Nodes (7): Evidence and handoff, Interface design, M1 — Direction and concrete finish, M2 — States and promised outcomes, M3 — Design for actual content and operation, M4 — Purposeful and stable motion, Scope and authority

### Community 276 - "Interface design"
Cohesion: 0.25
Nodes (7): Evidence and handoff, Interface design, M1 — Direction and concrete finish, M2 — States and promised outcomes, M3 — Design for actual content and operation, M4 — Purposeful and stable motion, Scope and authority

### Community 283 - "ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine"
Cohesion: 0.29
Nodes (7): ADR 0009: Reach The Production Host Through IAP And Deploy From The Maintainer's Machine, Alternatives considered, Consequences, Context, Decision, Revisit when, Status

### Community 284 - "add-fish-audio-engine/proposal.md"
Cohesion: 0.29
Nodes (6): Capabilities, Impact, Modified Capabilities, New Capabilities, What Changes, Why

### Community 285 - "AudioQueueStatusDTO"
Cohesion: 0.29
Nodes (3): AudioQueueItemStatusDTO, AudioQueueStatusDTO, _build_status_dto()

### Community 286 - "ADR 0005: Require Staging And Rollback For Production Deploys"
Cohesion: 0.33
Nodes (5): ADR 0005: Require Staging And Rollback For Production Deploys, Consequences, Context, Decision, Status

## Knowledge Gaps
- **792 isolated node(s):** `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind`, `Mission`, `Governing principle` (+787 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 2464 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **85 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TTSConfig` connect `TTSConfig` to `pathlib`, `settings.py`, `run_item`, `InMemoryAudioQueue`, `test_http_controllers.py`, `TTSQueueOrchestrator`, `entities.py`, `tests/conftest.py`, `test_tts_services.py`, `SpeakTextResult`, `AudioQueueItem`, `engines.py`, `Config`, `TestFishAudioEngine`, `PostgreSQLConfigStorage`, `test_audio_queue.py`, `dataclasses`, `add-fish-audio-engine/proposal.md`, `test_tts_engines.py`, `FishAudioEngine`, `LocalPyTTSX3Engine`, `._clone_config`, `DesktopAppConfig`, `logging`, `IConfigRepository`, `contracts.py`, `AudioFile`, `.create_default`, `DiscordSpeakRequestBuilder`, `add-fish-audio-engine/tasks.md`, `on_ready`, `add-fish-audio-engine/design.md`, `http_controllers.py`, `asyncio`, `audio_queue.py`, `TestSpeakControllerOverrideEdgeCases`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Are the 52 inferred relationships involving `TTSConfig` (e.g. with `Constraints` and `Goals / Non-Goals`) actually correct?**
  _`TTSConfig` has 52 INFERRED edges - model-reasoned connections that need verification._
- **What connects `tts-hotkey-windows`, `_FakeStatusCode`, `_FakeSpanKind` to the rest of the system?**
  _792 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `dependency_maintenance.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09513742071881606 - nodes in this community are weakly interconnected._
- **Why does `Container` connect `Container` to `pathlib`, `test_http_controllers.py`, `InMemoryAudioQueue`, `TTSQueueOrchestrator`, `tests/conftest.py`, `PostgreSQLStreamNotificationRepository`, `SpeakTextResult`, `Config`, `PostgreSQLConfigStorage`, `TestStreamNotificationsWiring`, `bot.py`, `JSONInterfaceLanguagePreferenceRepository`, `InMemoryRateLimiter`, `BotQueueWorker`, `RuntimeTTSCatalog`, `test_tts_engines.py`, `StreamPoller`, `TTSConfig`, `Protocol`, `on_ready`, `StreamNotificationRepository`, `ARCHITECTURE.md`, `quality_gates.py`, `IVoiceChannel`, `container.py`, `ConfigureInterfaceLanguageUseCase`, `readiness.py`, `OpenTelemetryRuntime`, `FishAudioSettings`, `RedisAudioQueue`, `Proposal`, `DiscordStreamAnnouncer`, `PostgreSQLInterfaceLanguagePreferenceRepository`, `DiscordCommands`, `CommunityVoice`, `asyncio`, `JSONStreamNotificationRepository`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `AudioQueueItem` (e.g. with `SpeakTextUseCase` and `BotRuntimeTelemetry`) actually correct?**
  _`AudioQueueItem` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `pathlib` be split into smaller, more focused modules?**
  _Cohesion score 0.1038961038961039 - nodes in this community are weakly interconnected._