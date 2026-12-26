# Shared Ports and Data Types — LD (SWE.2 contract between the 14 SADs) — v1.3

> Owner: SWE.2 coordinator. Written 2026-12-15 BEFORE the SADs so that 14 SADs written in parallel use the same interface names and signatures.
> Rules:
> 0. **Consumers column is indicative.** The frozen part is the signature (`Class.method(params): Return`). The real caller in a SAD may be a Domain use case or a Presentation class that sits in the consumer's module; write the caller you really design, with the same signature and Origin. A mismatch between this column and your design is NOT a port change request.
> 1. Every row is an interface that crosses a Function boundary. The **owner** SAD lists it in its 2.4 with Provider = the owner component. A **consumer** SAD lists the same row in its 2.4 with the SAME signature and the SAME Origin (`DESIGNED A-SP-nn`), and puts the provider component in 2.2.2 RELATED.
> 2. The signatures below are frozen. An agent may ADD methods to an interface it owns (own `A-Fnn-nnn`, Origin `DESIGNED A-Fnn-nnn`), and may add interfaces that stay inside its own Function. It must NOT rename, re-type or remove a row here. If a row is wrong or insufficient, record `Q-des-Fnn-nn` ("port change request: …") in its QA Log, design around it, and report it in the final report; the coordinator changes this file between waves.
> 3. Interface naming is `ClassName.methodName` exactly as written. Types are the names in section 2; their fields may be extended by the owner but never removed.
> 4. The ports' decisions are recorded as `A-SP-nn` in `docs/SWE.2/QA/SharedPorts_QA_Log.md` (one row per port group, same number as the port). Cite them; do not copy them into per-function logs.
> 5. Dynamic data is Flow/StateFlow/SharedFlow (no polling). One-shot facts use `suspend`. Domain code is pure Kotlin; a port needed by the Domain is declared in the Domain's module and implemented by a Data adapter.

## 1. Ports (SP-nn ↔ A-SP-nn)

### SP-01 Speech recognition — owner F10 (`CMP-ASR`, package `app.livedirector.asr`) — SWE.1: IF-ASR-TEXT, IF-ASR-CONTROL
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend AsrEngine.start(config: AsrConfig): Result<Unit>` | AsrEngine | LiveEngine, RehearsalController, InterruptionHandler |
| `AsrEngine.stop(): Unit` | AsrEngine | LiveEngine, RehearsalController, InterruptionHandler |
| `AsrEngine.partials(): Flow<AsrPartial>` | AsrEngine | GuardianEngine, TeleprompterEngine |
| `AsrEngine.finals(): Flow<AsrFinal>` | AsrEngine | TeleprompterEngine, GuardianEngine, LiveEngine |
| `AsrEngine.errors(): Flow<AsrError>` | AsrEngine | InterruptionHandler, TeleprompterEngine |
| `AsrEngine.state(): StateFlow<AsrState>` | AsrEngine | LiveEngine, LiveViewModel, TeleprompterEngine, InterruptionHandler, GuardianEngine (PROP-03/U4) |

### SP-02 Live session state — owner F10 (`CMP-LIVE-ENGINE`, `CMP-CORE-ACT`) — SWE.1: IF-SESSION-STATE, IF-*-SESSION-STATE
| Interface Specification | Provider | Consumers |
|---|---|---|
| `LiveEngine.state(): StateFlow<LiveSessionState>` (package `app.livedirector.live`) | LiveEngine | LiveViewModel (every other reader uses `LiveStateReader.state`, SP-28) |
| `LiveActivityGate.isLive(): StateFlow<Boolean>` (package `app.livedirector.core.gate`; true in LIVE, PAUSED_*, FALLBACK; v1.2: implemented by `LiveStateHolder`, A-SP-48) | LiveStateHolder (implements) | AccountViewModel, AppSettingsStore, AppearanceViewModel, AuthRepository, DictionarySyncManager, EntitlementRepository, LiveWindowController, MyDataViewModel, PersonalKeywordStore, PurchaseCoordinator, RetentionWorker, SignOutService, SyncEngine, TelemetryQueue |

### SP-03 Session, script, product records — owner F02 (`CMP-CORE-SESS`, `CMP-CORE-SCRIPT`, `CMP-CORE-PRODUCT`, package `app.livedirector.core.*`) — SWE.1: IF-LOCALDB (session), IF-SESSION-STATE (DRAFT/READY), IF-SESSION-CONFIG
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | LiveEngine, ReportRepository, PreCheckService |
| `SessionRepository.observePhase(sessionId: String): Flow<SessionPhase>` | SessionRepository | LiveViewModel, ReportRepository |
| `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` (rejects an illegal transition per SRS §5.2) | SessionRepository | LiveEngine, ReportRepository |
| `suspend SessionRepository.config(sessionId: String): SessionConfig` (`SessionConfig.products` is a light snapshot `ProductRef`; use `ProductRepository.products` when full product data is needed) | SessionRepository | Timeline use cases, EffectiveRulesResolver callers, DirectorClock |
| `SessionRepository.observePhase`/`updatePhase` are also the source of the phase for any non-live function (Setup, Timeline, PreCheck screens) | SessionRepository | all screens before LIVE |
| `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | PreCheckService, TeleprompterEngine |
| `ScriptRepository.savedEvents(): SharedFlow<ScriptSavedEvent>` (emitted after a script or block is stored; collectors never block it) | ScriptRepository | PreCheckService |
| `suspend ProductRepository.products(sessionId: String): List<ProductRecord>` | ProductRepository | TimelineRepository, DirectorClock, GuardianEngine |

### SP-04 Matching — owner F05 (`CMP-MATCH`, `CMP-MATCH-NORM`, `CMP-MATCH-IDX`, package `app.livedirector.matcher`) — SWE.1: IF-MATCH-REQUEST, IF-MATCH-RESULT, IF-TEXT-NORMALIZE
| Interface Specification | Provider | Consumers |
|---|---|---|
| `Matcher.buildIndex(rules: EffectiveRules): ForbiddenIndex` (CPU-bound, not suspend; caller picks `AppDispatchers.default`) | Matcher | GuardianEngine, PreCheckService |
| `Matcher.findForbidden(text: String, index: ForbiddenIndex): List<MatchHit>` (hot path, pure, no I/O) | Matcher | GuardianEngine |
| `Matcher.scanWritten(text: String, index: ForbiddenIndex): List<MatchHit>` (written text; hits carry char offsets) | Matcher | PreCheckService |
| `Matcher.coverage(text: String, phrase: MandatoryRule): CoverageResult` | Matcher | PreCheckService, GuardianEngine, ReportRepository |
| `TextNormalizer.normalize(text: String): NormalizedText` | TextNormalizer | Matcher, ScriptAligner |

### SP-05 Script alignment — owner F05 (`CMP-MATCH-ALIGN`) — SWE.1: IF-ALIGN-REQUEST, IF-ALIGN-RESULT
| Interface Specification | Provider | Consumers |
|---|---|---|
| `ScriptAligner.align(request: AlignRequest): AlignResult` | ScriptAligner | TeleprompterEngine |
| `ScriptAligner.step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult` | ScriptAligner | TeleprompterEngine |

### SP-06 Effective rules — owner F05 (`CMP-MATCH-RULES`) — SWE.1: IF-RULES-RESOLVE, IF-EFFECTIVE-RULES, IF-PERSONAL-KEYWORDS
| Interface Specification | Provider | Consumers |
|---|---|---|
| `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` (pure; BR-001 plus personal-keyword merge, highest severity wins) | EffectiveRulesResolver | SessionRulesLoader, RuleIndexHolder, GuardianEngine, DirectorClock, TemplateFramePlanner, RepeatMilestoneService |

### SP-07 Dictionary — owner F12 (`CMP-DICT`, `CMP-SYNC-DICT`, `CMP-EF-DICT`) — SWE.1: IF-DICT-RULES, IF-DICT-DELTA, IF-DICTSYNC-TRIGGER
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | SessionRulesLoader, RuleIndexHolder, GuardianEngine, DirectorClock, TemplateFramePlanner, RepeatMilestoneService |
| `DictionaryStore.activeVersion(): StateFlow<Int>` | DictionaryStore | PreLiveViewModel, LiveEngine, RuleIndexHolder, DictionarySyncManager |
| `suspend DictionaryStore.entry(entryId: String): RuleEntry?` (suggestion lookup by entry id) | DictionaryStore | PreCheckService |
| `suspend DictionarySyncManager.sync(trigger: DictSyncTrigger): Result<DictSyncOutcome>` | DictionarySyncManager | DictSyncWorker, System (app start and manual pull) |
| Edge Function contract `dict-delta` (request `{since_version, anon_key|jwt}` → `{version, delta, checksum_sha256}`): Origin `EF-CONTRACT A-SP-07`; guests read it anonymously (dictionary is not personal data; resolves QA A-026) | CMP-EF-DICT | DictionarySyncManager |

### SP-08 Guardian — owner F08 (`CMP-LIVE-GUARD`) — SWE.1: IF-UI-ALERT, IF-GUARDIAN-MILESTONE, IF-MATCH-RESULT (consumer)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend GuardianEngine.arm(sessionId: String): Result<Unit>` | GuardianEngine | LiveEngine |
| `suspend GuardianEngine.disarm(): Unit` (v1.2, A-SP-49: waits for the pending `ViolationLogger` writes, releases the rule index, never writes `missed`) | GuardianEngine | LiveEngine |
| `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` | GuardianEngine | GuardianPresenter |
| `GuardianEngine.mandatoryStatus(): StateFlow<List<MandatoryStatus>>` | GuardianEngine | GuardianPresenter, LiveEngine (v1.2: read before ENDED to fill `EndedHandover.mandatoryStatus`; not ReportRepository) |
| `GuardianEngine.onMilestone(milestone: GuardianMilestone): Unit` | GuardianEngine | DirectorClock |
| `AlertSink.dispatch(alert: GuardianAlert): Unit` (domain-owned port; adapter AlertDispatcher reads `AppSettingsStore.feedback()`) | AlertDispatcher | GuardianEngine |
| `suspend ViolationLogger.record(event: ViolationEvent): Unit` | ViolationLogger | GuardianEngine |
| `suspend ViolationRepository.insert(event: ViolationEvent): Unit` | ViolationRepository | ViolationLogger |
| `suspend ViolationRepository.eventsFor(sessionId: String): List<ViolationEvent>` | ViolationRepository | ReportRepository |
| `suspend ViolationRepository.purgeOlderThan(cutoffMs: Long): Int` (12-month retention, SRS §7.2) | ViolationRepository | LocalDataManager |

### SP-09 Teleprompter and panic popup — owner F07 (`CMP-LIVE-TPR`, `CMP-LIVE-KEYS`) — SWE.1: IF-UI-TELEPROMPTER, IF-UI-GESTURE, IF-MEDIA-KEYS, IF-PANIC-POPUP
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend TeleprompterEngine.start(sessionId: String): Result<Unit>` | TeleprompterEngine | LiveEngine |
| `TeleprompterEngine.stop(): Unit` | TeleprompterEngine | LiveEngine, RehearsalController |
| `TeleprompterEngine.position(): StateFlow<TeleprompterPosition>` | TeleprompterEngine | TeleprompterPresenter, LiveEngine, CheckpointWriter, RehearsalViewModel (v1.2: not ReportRepository, A-SP-49) |
| `TeleprompterEngine.holdForPopup(open: Boolean): Unit` | TeleprompterEngine | PanicController |
| `TeleprompterEngine.onGesture(gesture: TeleprompterGesture): Unit` | TeleprompterEngine | TeleprompterPresenter |
| `MediaKeyHandler.keys(): Flow<MediaKeyEvent>` | MediaKeyHandler | TeleprompterEngine |

### SP-10 Director clock and panic buttons — owner F09 (`CMP-LIVE-CLOCK`, `CMP-LIVE-PANIC`) — SWE.1: IF-UI-CLOCK, IF-UI-PANIC, IF-TIMELINE-DATA (consumer), IF-GUARDIAN-MILESTONE (producer)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend DirectorClock.start(sessionId: String): Result<Unit>` (reads the timeline once through `TimelineRepository.items`, never mutated in LIVE) | DirectorClock | LiveEngine |
| `suspend DirectorClock.stop(): Unit` (v1.3, A-SP-10 update: returns after the pending milestone result writes, at most 500 ms; never throws) | DirectorClock | LiveEngine |
| `DirectorClock.state(): StateFlow<ClockState>` | DirectorClock | ClockPresenter |
| `DirectorClock.notices(): SharedFlow<ClockNotice>` | DirectorClock | ClockPresenter |
| `DirectorClock.acknowledge(noticeId: String, action: NoticeAction): Unit` | DirectorClock | ClockPresenter |
| `PanicController.buttons(): StateFlow<List<PanicButton>>` | PanicController | PanicPresenter |
| `PanicController.open(buttonCode: String): Unit` | PanicController | PanicPresenter |
| `PanicController.close(): Unit` | PanicController | PanicPresenter |
| `PanicController.popup(): StateFlow<PanicPopupState>` | PanicController | PanicPresenter |

### SP-11 Timeline data — owner F06 (`CMP-CORE-TML`) — SWE.1: IF-TIMELINE-DATA, IF-SESSION-CONFIG (consumer)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend TimelineRepository.items(sessionId: String): List<TimelineItem>` | TimelineRepository | DirectorClock |
| `TimelineRepository.observe(sessionId: String): Flow<List<TimelineItem>>` | TimelineRepository | TimelineViewModel |
| `suspend TimelineRepository.copyItems(fromSessionId: String, toSessionId: String): Result<Int>` (duplicate a session; new ids, same content; returns the number of milestones copied) | TimelineRepository | SessionDuplicator |

### SP-12 Pre-check service — owner F04 (`CMP-LIVE-PRE` = `PreCheckService`, module live-engine, package `app.livedirector.live.precheck`; placed in live-engine so that core callers use the `savedEvents` Flow instead of calling upward) — SWE.1: IF-SCRIPT-SCAN, IF-PRECHECK-SCAN, IF-PRECHECK-RESULT, IF-MATCH-* (consumer)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend PreCheckService.scanSession(sessionId: String): PreCheckReport` | PreCheckService | PreCheckViewModel |
| `suspend PreCheckService.scanText(sessionId: String, text: String): Result<List<MatchHit>>` (panic text, SessionSetup text; v1.2, A-SP-51: failure `IndexNotReady` after at most 3 s, callers treat it as "not checked", never as clean) | PreCheckService | ScriptEditorViewModel, PanicTextComposer |
| `PreCheckService.latestReport(sessionId: String): Flow<PreCheckReport?>` | PreCheckService | PreCheckViewModel |
| `suspend PreCheckService.gate(sessionId: String): GateDecision` (FR-PRE-004) | PreCheckService | LiveEngine |
| `suspend PreCheckService.recordOverride(sessionId: String, override: PreCheckOverride): Result<Unit>` | PreCheckService | PreCheckViewModel |

### SP-13 Entitlement and quota — owner F13 (`CMP-BILL-ENT`, `CMP-BILL-QUOTA`) — SWE.1: IF-ENTITLEMENT, IF-ENTITLEMENT-STATE, IF-BILLING-*
| Interface Specification | Provider | Consumers |
|---|---|---|
| `EntitlementRepository.current(): StateFlow<Entitlement>` (guest is always FREE) | EntitlementRepository | SessionRulesLoader, RuleIndexHolder, PanicController, LiveEngine, SettingsViewModel, PlanViewModel, AccountViewModel, DirectorClock, GuardianEngine, PanicTextComposer, TemplateFramePlanner, RepeatMilestoneService |
| `suspend EntitlementRepository.canSaveScript(ownerId: String): QuotaDecision` (Free: 3 saved scripts, BR-003) | EntitlementRepository | ScriptEditor, SessionDuplicator, AiScriptGenerator, MyDataService |
| `suspend EntitlementRepository.canGenerateAi(): QuotaDecision` (Free 3 per week, Pro 100 per month; server is the authority) | EntitlementRepository | AiScriptGenerator |
| `EntitlementRepository.liveLimitMinutes(): Int?` (Free 30, Pro null) | EntitlementRepository | LiveEngine |
| `suspend EntitlementRepository.refresh(): Result<Entitlement>` (online only; not during LIVE) | EntitlementRepository | PlanViewModel |
| `EntitlementRepository.clearCache(): Unit` (on sign-out, QA A-021) | EntitlementRepository | SignOutService, DeleteAccountService |
| `suspend EntitlementRepository.awaitLoaded(): Unit` (v1.2, A-SP-51) | EntitlementRepository | AppStartInitializer |

### SP-14 Account, sync, consent, telemetry — owner F01 (`CMP-CORE-AUTH`, `CMP-SYNC-ENGINE`, `CMP-CORE-CONSENT`, `CMP-CORE-TELEM`, `CMP-CORE-LOCALDATA`) — SWE.1: IF-AUTH, IF-AUTH-STATE, IF-SYNC, IF-CONSENT-STATE, IF-TELEMETRY-EVENT
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend AuthRepository.awaitLoaded(): Unit` (v1.2, A-SP-51) | AuthRepository | AppStartInitializer, EntitlementRepository, PurchaseCoordinator |
| `AuthRepository.authState(): StateFlow<AuthState>` | AuthRepository | AccountViewModel, AiGenViewModel, EntitlementRepository, PlanViewModel, PrivacyViewModel, PurchaseCoordinator, SettingsViewModel, StartupService |
| `AuthRepository.ownerId(): StateFlow<String>` (user id or the constant `guest`; the owner column of every local record) | AuthRepository | every repository, store, use case and ViewModel that stamps or filters local records by owner (for example SessionRepository, ScriptRepository, ProductRepository, TimelineRepository, ViolationRepository, PersonalKeywordStore, ConsentStore, ReportViewModel) |
| `suspend AuthRepository.accessToken(): String?` (JWT; null for guest) | AuthRepository | ScriptGenClient, BillingApiClient, SyncEngine |
| `SyncEngine.requestSync(reason: SyncReason): Unit` (no-op in guest mode, offline, or LIVE). Gradle note (A-SP-14): `core` repositories reach it through the core-owned interface `SyncRequester` that `SyncEngine` implements, so there is no `core` → `sync` dependency; in a SAD the provider component is still named `SyncEngine` | SyncEngine | every repository that owns synchronised tables (Session, Script, Product, Timeline, PanicTemplate), ConsentService, LocalDataManager, MergeService, SignInService |
| `SyncEngine.state(): StateFlow<SyncState>` | SyncEngine | SettingsViewModel |
| `suspend ConsentStore.awaitLoaded(): Unit` (v1.2, A-SP-51) | ConsentStore | AppStartInitializer |
| `ConsentStore.state(): StateFlow<ConsentState>` | ConsentStore | LiveEngine, TelemetryQueue, PrivacyViewModel, TranscriptRepository |
| `TelemetryQueue.record(event: TelemetryEvent): Unit` (drops the event unless consent (c) is on) | TelemetryQueue | LiveEngine |

### SP-15 Settings, personal keywords, device feedback — owner F14 (`CMP-CORE-SET`, `CMP-CORE-PKW`, `CMP-CORE-HAPTIC`, `CMP-CORE-CUE`, `CMP-CORE-LAUNCH`) — SWE.1: IF-APP-SETTINGS, IF-SETTINGS-STORE, IF-ALERT-FEEDBACK, IF-PERSONAL-KEYWORDS, IF-HAPTIC, IF-AUDIO-CUE
| Interface Specification | Provider | Consumers |
|---|---|---|
| `AppSettingsStore.display(): StateFlow<DisplaySettings>` | AppSettingsStore | TeleprompterPresenter, LiveViewModel |
| `AppSettingsStore.feedback(): StateFlow<FeedbackSettings>` | AppSettingsStore | AlertDispatcher, DirectorClock |
| `AppSettingsStore.theme(): StateFlow<ThemeSettings>` | AppSettingsStore | AppearanceViewModel (v1.2; AppNavHost reads it through that ViewModel) |
| `AppSettingsStore.locale(): StateFlow<LocaleSetting>` | AppSettingsStore | AppearanceViewModel (v1.2) |
| `suspend AppSettingsStore.update(change: SettingsChange): Result<Unit>` | AppSettingsStore | SettingsViewModel |
| `suspend PersonalKeywordStore.awaitLoaded(): Unit` (v1.2, A-SP-51) | PersonalKeywordStore | AppStartInitializer |
| `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` (owner-scoped; never leaves the device) | PersonalKeywordStore | SessionRulesLoader, RuleIndexHolder, GuardianEngine, SettingsViewModel, PersonalKeywordEditor |
| `HapticPlayer.pulse(level: HapticLevel): Unit` (LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms) | HapticPlayer | AlertDispatcher, DirectorClock, SettingsViewModel |
| `HapticPlayer.isAvailable(): Boolean` | HapticPlayer | SettingsViewModel |
| `AudioCuePlayer.playTing(): Unit` (alarm/notification stream, never `STREAM_SYSTEM`) | AudioCuePlayer | DirectorClock, SettingsViewModel |
| `ExternalLauncher.openUrl(url: String): Result<Unit>` | ExternalLauncher | SettingsViewModel, AccountViewModel |
| `ExternalLauncher.composeEmail(to: String, subject: String, body: String): Result<Unit>` | ExternalLauncher | SettingsViewModel |

### SP-16 Report — owner F11 (`CMP-CORE-RPT`) — SWE.1: IF-REPORT-HANDOVER, IF-REPORT-SESSION
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend ReportRepository.createFor(handover: EndedHandover): Result<ReportSummary>` (called once when the session reaches ENDED; moves ENDED → REPORTED through `SessionRepository.updatePhase`) | ReportRepository | LiveEngine |
| `ReportRepository.observe(sessionId: String): Flow<ReportSummary?>` | ReportRepository | ReportViewModel |
| `ReportRepository.history(ownerId: String): Flow<List<ReportSummary>>` | ReportRepository | ReportViewModel |

### SP-17 AI script generation — owner F03 (`CMP-SYNC-GEN`, `CMP-EF-GEN`) — SWE.1: IF-AI-GEN, IF-AI-ERROR, IF-AI-REGEN
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend ScriptGenClient.generate(request: GenRequest): Result<GeneratedScript>` | ScriptGenClient | AiGenViewModel |
| `suspend ScriptGenClient.regenerateBlock(request: RegenRequest): Result<GeneratedBlock>` | ScriptGenClient | AiGenViewModel |
| Edge Function contract `generate-script` (request: session, products, tone, session_type; response: JSON schema of SRS Appendix C; JWT required; AI key only server side, C-1): Origin `EF-CONTRACT A-SP-17` | CMP-EF-GEN | ScriptGenClient |

### SP-18 Platform gateways and core services — owner Core (coordinator) and F02 — SWE.1: IF-NETWORK-STATE, IF-FILE-PICKER, IF-CLIPBOARD
| Interface Specification | Provider | Consumers |
|---|---|---|
| `NetworkMonitor.isOnline(): StateFlow<Boolean>` (v1.3, A-SP-70: the first value is read synchronously from `ConnectivityManager`) | NetworkMonitor | SyncEngine, DictionarySyncManager, EntitlementRepository, AccountViewModel, AiGenViewModel, AuthRepository, DeleteAccountService, PurchaseCoordinator, SettingsViewModel, SignInService, TelemetryQueue |
| `FileGateway.readText(uri: String, maxBytes: Long): Result<TextContent>` (UTF-8, strips BOM, normalizes CRLF to LF) | FileGateway | ScriptImporter, LocalDataManager |
| `FileGateway.writeText(uri: String, content: String): Result<Unit>` | FileGateway | LocalDataManager |
| `ClipboardGateway.readText(): String?` | ClipboardGateway | ScriptImporter |
| `ClipboardGateway.writeText(label: String, text: String): Unit` | ClipboardGateway | SettingsViewModel |
| `TimeSource.nowMs(): Long` | TimeSource | all |
| `TimeSource.elapsedNanos(): Long` | TimeSource | GuardianEngine, DirectorClock, TeleprompterEngine |
| `AppDispatchers.main(): CoroutineDispatcher` / `AppDispatchers.io(): CoroutineDispatcher` / `AppDispatchers.default(): CoroutineDispatcher` / `AppDispatchers.matcher(): CoroutineDispatcher` (matcher = default limited to 1 thread) | AppDispatchers | all |

### SP-19 Script editing and product observation — owner F02 (`CMP-CORE-SCRIPT`, `CMP-CORE-PRODUCT`, `CMP-UI-SES-SCREDIT`) — decision A-SP-31 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend ScriptEditor.saveNew(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptEditor | ScriptEditorViewModel, ScriptImporter, AiScriptGenerator |
| `suspend ScriptEditor.saveBlock(sessionId: String, blockId: String, text: String): Result<Unit>` | ScriptEditor | ScriptEditorViewModel, PreCheckFixer, AiScriptGenerator |
| `ScriptRepository.observeScript(sessionId: String): Flow<ScriptWithBlocks?>` | ScriptRepository | ScriptEditorViewModel, AiGenViewModel, PreCheckViewModel |
| `suspend ScriptRepository.saveScript(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptRepository | ScriptEditor |
| `suspend ScriptRepository.updateBlock(blockId: String, text: String): Result<Unit>` | ScriptRepository | ScriptEditor |
| `ProductRepository.observe(sessionId: String): Flow<List<ProductDetail>>` | ProductRepository | ProductViewModel, AiScriptGenerator |
| `suspend ScriptRepository.countSaved(ownerId: String): Int` | ScriptRepository | EntitlementRepository |

### SP-20 Account additions — owner F01 (`CMP-CORE-ACC-TECHLOG`, `CMP-UI-ACC-GATE`, `CMP-UI-ONB`) — decisions A-SP-32, A-SP-33, A-SP-42 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | SyncEngine, PreCheckService, CheckpointWriter, DictionarySyncManager, DirectorClock, EntitlementCache, InterruptionHandler, LiveEngine |
| `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback): Unit` (v1.2, A-SP-60; was `returnRoute: String`) | SignInGateDialog | AiGenScreen, PlanScreen |
| `OnboardingScreen.Content(replay: Boolean): Unit` | OnboardingScreen | AppNavHost |

### SP-21 Checkpoint read — owner F10 (`CMP-LIVE-LSL-CKPT`) — decision A-SP-30 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend CheckpointStore.latest(sessionId: String): Checkpoint?` | CheckpointStore | LiveEngine, TeleprompterEngine, DirectorClock |

### SP-22 Start flow — owner F10 (`CMP-LIVE-ENGINE`) — decision A-SP-28 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend LiveEngine.beginPrecheck(sessionId: String, overridden: Boolean = false): Result<GateDecision>` | LiveEngine | PreLiveViewModel |

### SP-23 Rehearsal start — owner F07 (`CMP-LIVE-TPR`) — decision A-SP-30 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend TeleprompterEngine.startRehearsal(sessionId: String): Result<Unit>` | TeleprompterEngine | RehearsalController |

### SP-24 Milestone results — owner F09 (`CMP-CORE-CLK-RES`) — decision A-SP-35 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend MilestoneResultRepository.resultsFor(sessionId: String): List<MilestoneResult>` | MilestoneResultRepository | ReportRepository |

### SP-25 Mandatory-phrase events — owner F08 (`CMP-CORE-GRD-DAO`) — decision A-SP-36 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend ViolationRepository.mandatoryEventsFor(sessionId: String): List<MandatoryEvent>` | ViolationRepository | GuardianEngine, ReportRepository |

### SP-26 Dictionary additions — owner F12 (`CMP-DICT`) — decision A-SP-41 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `DictionaryStore.categories(): List<String>` | DictionaryStore | OnboardingViewModel, SessionEditor, ProductEditor |
| `suspend DictionaryStore.cacheSizeBytes(): Long` | DictionaryStore | MyDataViewModel |

### SP-27 Start-gate dialog on S08 — owner F04 (`CMP-UI-PRECHECK`) — decision A-SP-43 (v1.1)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `PreCheckPanel.renderGateDialog(sessionId: String, callback: GateDialogCallback): Unit` | PreCheckPanel | TimelineScreen |
| `GateDialogCallback.onResult(result: GateDialogResult): Unit` | TimelineScreen | PreCheckPanel |

### SP-28 Live state holder — owner Core (coordinator; `CMP-CORE-LSH`, package `app.livedirector.core.gate`) — decision A-SP-48 (v1.2)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `LiveStateReader.state(): StateFlow<LiveSessionState>` | LiveStateHolder | GuardianEngine, TeleprompterEngine, DirectorClock, PanicController, CheckpointWriter, InterruptionHandler |
| `LiveStateReader.isLive(): StateFlow<Boolean>` | LiveStateHolder | same as `LiveActivityGate.isLive()` |
| `LiveStateWriter.publish(state: LiveSessionState): Unit` (visible only to module `live-engine`; the only writer is `LiveEngine`) | LiveStateHolder | LiveEngine |

### SP-29 App start gate — owner Core (coordinator; `CMP-CORE-ASG`, `AppStartInitializer` in module `app`) — decision A-SP-51 (v1.2)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `AppStartGate.ready(): StateFlow<Boolean>` | AppStartGate | AppNavHost, every repository that stamps `ownerId` or reads consent or plan |
| `suspend AppStartGate.await(): Unit` (returns at once when ready; `AppStartInitializer` makes it ready after the `awaitLoaded()` calls or after 2 s) | AppStartGate | same as above |

### SP-30 Return target after sign-in — owner F01 (`CMP-CORE-AUTH`, package `app.livedirector.core.auth`) — decision A-SP-60 (v1.2)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `ReturnTargetStore.remember(target: NavTarget): Unit` | ReturnTargetStore | AiGenScreen, PlanScreen, PreLiveViewModel, AccountViewModel, SignInGateViewModel |
| `ReturnTargetStore.take(): NavTarget?` (returns and clears) | ReturnTargetStore | LoginViewModel |
| `ReturnTargetStore.clear(): Unit` | ReturnTargetStore | LoginViewModel |

### SP-31 Recovery offer — owner F10 (`CMP-LIVE-ENGINE`) — decision A-SP-62 (v1.2)
| Interface Specification | Provider | Consumers |
|---|---|---|
| `suspend LiveEngine.recoverableSession(): RecoverableOffer?` | LiveEngine | SessionListViewModel |

## 2. Shared data types (fields may be extended by the owner, never removed)

| Type | Fields (name: Type) | Owner |
|---|---|---|
| SessionPhase | enum DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE | F10 |
| LiveSessionState | sessionId: String, phase: SessionPhase, sinceElapsedMs: Long | F10 |
| AsrConfig | locale: String = "vi-VN", preferOffline: Boolean = true | F10 |
| AsrPartial / AsrFinal | text: String, receivedAtNanos: Long | F10 |
| AsrError | code: AsrErrorCode, recoverable: Boolean | F10 |
| AsrState | enum IDLE, STARTING, LISTENING, RESTARTING, FAILED | F10 |
| LiveSessionRecord | id: String, ownerId: String, title: String, platform: Platform, sessionType: SessionType, categories: List<String>, plannedMinutes: Int, dictVersion: Int, phase: SessionPhase, sponsored: Boolean (v1.3: added by F02) | F02 |
| SessionConfig | sessionId: String, sessionType: SessionType, plannedMinutes: Int, platform: Platform, categories: List<String>, products: List<ProductRef>, sponsored: Boolean (v1.3: added by F02) | F02 |
| ScriptBlock | id: String, scriptId: String, orderIdx: Int, blockType: String, productId: String?, text: String | F02 |
| ScriptSavedEvent | scriptId: String, sessionId: String, source: ScriptSource (AI, TEMPLATE, MANUAL, IMPORTED) | F02 |
| ProductRecord / ProductRef | id: String, name: String, category: String, pinCode: String? | F02 |
| DictionarySnapshot | version: Int, entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule> | F12 (type lives in module matcher) |
| RulesQuery | platform: Platform, categories: List<String>, sessionType: SessionType, dictVersion: Int, plan: Plan | F05 |
| RuleEntry | entryId: String, phrase: String, variants: List<String>, severity: Int (1..3), replacement: String?, matchMode: MatchMode, source: SourceLabel (DICTIONARY, PERSONAL) | F05 |
| MandatoryRule | phraseId: String, phrase: String, category: String, trigger: MandatoryTrigger (PER_PRODUCT, EVERY_N_MIN, SESSION_START), intervalMin: Int? | F05 |
| EffectiveRules | dictVersion: Int, entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule> | F05 |
| MatchHit | entryId: String, severity: Int, matchedText: String, startChar: Int?, endChar: Int?, replacement: String?, source: SourceLabel, allowlisted: Boolean | F05 |
| CoverageResult | phraseId: String, ratio: Double, covered: Boolean | F05 |
| SentenceUnit / AlignCursor / AlignRequest / AlignResult | SentenceUnit(index: Int, text: String, blockId: String); AlignCursor(sentenceIndex: Int, syllableOffset: Int); AlignRequest(recentText: String, sentences: List<SentenceUnit>, cursor: AlignCursor); AlignResult(cursor: AlignCursor, score: Double, consecutiveSyllables: Int, completedSentenceIndex: Int?, scriptFinished: Boolean) | F05 |
| GuardianAlert | alertId: String, entryId: String, phrase: String, replacement: String?, severity: Int, kind: AlertKind (FORBIDDEN, MANDATORY_REMINDER), source: SourceLabel | F08 |
| GuardianMilestone | kind: MilestoneKind (REPEAT, PRODUCT_CHANGE), productId: String?, category: String? | F08 |
| MandatoryStatus | phraseId: String, status: MandatoryState (PENDING, SAID, REMINDED, MISSED) | F08 |
| ViolationEvent | sessionId: String, entryId: String, severity: Int, atMs: Long, replacement: String? (v1.2, A-SP-49: copied from `RuleEntry.replacement` when the event is recorded) (keyword reference only; no audio, no transcript — BR-004) | F08 |
| TeleprompterPosition | sentenceIndex: Int, syllableOffset: Int, mode: ScrollMode (VOICE, TIMER_FALLBACK, MANUAL, HELD) | F07 |
| TimelineItem | id: String, atSeconds: Int, actionType: String, content: String, productId: String?, repeatEverySec: Int?, sound: Boolean, phraseId: String? (set when the milestone repeats a mandatory phrase; added by F06 in the pilot) | F06 |
| ClockState / ClockNotice | ClockState(elapsedSec: Int, plannedSec: Int, running: Boolean, next: NextMilestone?, unavailable: Boolean); NextMilestone(milestoneId: String, atSec: Int, content: String); ClockNotice(noticeId: String, atSec: Int, actionType: String, content: String, productId: String?, ting: Boolean) | F09 |
| PanicButton / PanicPopupState | PanicButton(code: String, label: String, text: String, isCustom: Boolean); PanicPopupState(open: Boolean, buttonCode: String?) | F09 |
| PreCheckReport / PreCheckItem / GateDecision / PreCheckOverride | PreCheckReport(sessionId: String, items: List<PreCheckItem>, mandatoryCoverage: List<CoverageResult>, indexReady: Boolean, scannedAtMs: Long); PreCheckItem(hit: MatchHit, blockId: String); GateDecision enum ALLOWED, BLOCKED, OVERRIDDEN; PreCheckOverride(reason: String, atMs: Long) | F04 |
| Entitlement / Plan / QuotaDecision | Plan enum FREE, PRO_MONTH, PRO_YEAR; Entitlement(plan: Plan, expiresAtMs: Long?, verifiedAtMs: Long?, isPro: Boolean); QuotaDecision(allowed: Boolean, reasonCode: String?, remaining: Int?) — v1.2, A-SP-52: AI quota is counted in quarter-turn units (1 turn = 4 units; Free 12 per week and Pro 400 per month are configuration), `remaining` is in units; saved-script quota counts scripts | F13 |
| AuthState | sealed Guest, SignedIn(userId: String, email: String?), Authenticating | F01 |
| ConsentState | micAndSpeech: Boolean (a), transcriptStorage: Boolean (b), telemetry: Boolean (c), privacyMode: Boolean | F01 |
| SyncReason / SyncState | SyncReason enum APP_START, LOCAL_WRITE, CONNECTIVITY, MANUAL, SIGN_IN; SyncState enum IDLE, SYNCING, OFFLINE, FAILED, SUSPENDED_LIVE | F01 |
| TelemetryEvent | name: String, dictVersion: Int, asrEngine: String | F01 |
| DisplaySettings | fontSizeSp: Int? (null = not chosen: 40 sp portrait, 48 sp landscape, constants of this type; PROP-03/U1), orientation: Orientation, mirror: Boolean, liveBrightness: Float?, teleprompterTextColor: Int?, lineSpacing: Float, volumeKeysControl: Boolean | F14 |
| FeedbackSettings / HapticLevel | FeedbackSettings(vibrateOn: Boolean, vibrateLevel: HapticLevel, tingOn: Boolean); HapticLevel enum LIGHT, MEDIUM, STRONG (defaults: vibrate on, MEDIUM, Ting on) | F14 |
| ThemeSettings / LocaleSetting / SettingsChange | ThemeSettings(mode: ThemeMode (SYSTEM, LIGHT, DARK), paletteId: String, dynamicColor: Boolean); LocaleSetting(tag: String); SettingsChange sealed, one subclass per setting | F14 |
| PersonalKeyword | id: String, phrase: String, severity: Int?, ownerId: String | F14 |
| GenRequest / GeneratedScript / RegenRequest / GeneratedBlock | defined by F03 from SRS Appendix C; consumers only pass them through | F03 |
| EndedHandover / ReportSummary | EndedHandover(sessionId: String, actualSeconds: Int, violationCount: Int, endedAtMs: Long, mandatoryStatus: List<MandatoryStatus> (v1.2, A-SP-49: the final status taken before `GuardianEngine.disarm()`), blockProgress per A-SP-44); ReportSummary defined by F11 | F11 |
| TextContent | text: String, byteCount: Int, hadBom: Boolean | F02 |
| NavTarget (v1.2) | route: String, sessionId: String? | Core |
| RecoverableOffer (v1.2) | sessionId: String, title: String, elapsedSec: Int | F10 |
| Platform / SessionType / Plan (package, v1.3) | the three enums are declared in package `app.livedirector.matcher.model` next to the rule types (A-SP-66); their values and Function owners are unchanged; `core`, `sync`, `billing` and `dict-store` depend only on `matcher.model` | F05 (package) |
| LiveUiState (S10) | session: SessionPaneState, teleprompter: TeleprompterUiState, alert: AlertUiState, clock: ClockUiState, panic: PanicUiState | F10 (each pane state is owned by its Function) |

## 3. UI vocabulary and effects shared by every ViewModel

`UiState` (StateFlow, immutable data class) · `UiEvent` (user action UI → ViewModel through `onEvent(event)`) · `UiEffect` (one-shot ViewModel → UI through `Channel(BUFFERED).receiveAsFlow()`): common effects `Navigate(route: String, sessionId: String?)`, `ShowSnackbar(messageKey: String)`, `LaunchFilePicker(kind: FilePickerKind)`, `RequestPermission(permission: String)`, `OpenExternal(url: String)`. A pane Presenter (F07, F08, F09) exposes `state(): StateFlow<PaneUiState>` and `onEvent(event)`; `LiveViewModel` combines them. Strings shown to the user are referenced by key (`messageKey`) and taken verbatim from the SRS UI strings.

## 4. v1.1 amendments (post-wave reconciliation, 2026-12-16)

> Source: the 14 SADs written in parallel and the decisions `A-SP-26..A-SP-42` in `QA/SharedPorts_QA_Log.md`. Rows SP-19..SP-26 above are frozen like SP-01..SP-18 and use Origin `DESIGNED A-SP-nn` (nn = the decision cited in the heading).

1. **Module graph (A-SP-26):** `live-engine` may depend on `billing` and `dict-store`; `sync`, `billing`, `dict-store` may depend on `core` and the rule models of `matcher`; `core` never calls up. The Consumers column of SP-13 and SP-14 is indicative (rule 0): callers that would make `core` call `billing` or `sync` live in module `ui` or use a core-owned interface.
2. **Owner additions made inside the 14 SADs (A-SP-36, A-SP-37), documented here so that every consumer uses the same names. Signatures are in the owner SAD section 2.4:**
   - F08: `GuardianAlert.receivedAtNanos`, `GuardianMilestone.phraseId`, `ViolationEvent.matchedText/elapsedSec/source`, type `MandatoryEvent`, `ViolationLogger.recordMandatory`, `ViolationRepository.insertMandatory`.
   - F07: values of `TeleprompterGesture` and fields of `MediaKeyEvent` (SAD F07 section 2.4.1); flows `sentences`, `status`, `notices`.
   - F09: type `NoticeAction` (DONE, SKIPPED); `ClockState.next` (`milestoneId`, `atSec`, `content`).
   - F14: `LiveDisplayStandards.tokens/flashSchedule/maxLineChars`, `AppThemeHost.PureBlackTheme`, `AppSettingsStore.awaitLoaded`, `PersonalKeywordStore.add/update/remove`.
   - F11: `EndedHandover.blockProgress`, `ReportRepository.ensureReport`, `ReportRepository.purgeViolationSnapshots` (A-SP-40).
   - F05: `Matcher.indexStatus`, constant `AlignCursor.NONE`, `RulesQuery.sponsored` (A-SP-38), `RuleEntry.rationale/sourceRef` (A-SP-41).
3. **Local-only tables (A-SP-36, A-SP-40):** `session_reports`, `violation_events`, `mandatory_events`, `milestone_results` are never synced; `LocalDataManager` exports, backs up and deletes them.
4. **Navigation (A-SP-34):** `AppNavHost` duties are listed in the decision; the route table is in `component_registry.md` section 5.

## 5. v1.2 amendments (post-review fixes, 2026-12-21)

> Source: `SHARED_PORT_FIX_PROPOSAL.md` (PROP-02), decisions `A-SP-48..A-SP-64` in `QA/SharedPorts_QA_Log.md`, review reports in `docs/REVIEW/`. Rows SP-28..SP-31 above and the amended rows (SP-02, SP-08, SP-12, SP-13, SP-14, SP-15, SP-20) are frozen like the others and use Origin `DESIGNED A-SP-nn`.

1. **One writer of the live state (A-SP-48):** `LiveStateHolder` implements `LiveStateReader`, `LiveStateWriter` and `LiveActivityGate`. No engine and no repository injects `LiveEngine`; the injection graph is acyclic and the only edge is `LiveEngine` → engines. Engines report upward with Flow (`status`, `notices`, `errors`). `LiveEngine.state()` (SP-02) stays as a delegating facade for the UI module.
2. **Report inputs (A-SP-49):** `ReportRepository` reads only `EndedHandover`, `ViolationRepository`, `MilestoneResultRepository`, `SessionRepository`, `TimelineRepository` (v1.3: the milestones of the Execution Rate, A-F11-203); `MISSED` is derived by `ReportRepository.createFor` from `mandatoryStatus` entries that are not SAID (PENDING or REMINDED) at ENDED; `GuardianEngine.disarm()` is `suspend`, flushes and never writes `missed`.
3. **INIT refs (A-SP-50):** every `ref [<Function>_INIT_SQ_001]` carries `Step 1 only` or `Steps 1 to k only` in its Note.
4. **Loaded gates (A-SP-51):** `awaitLoaded()` on the five stores, `AppStartGate`; `scanText` returns `Result`.
5. **Quota units (A-SP-52), plan route (A-SP-53), start/end order (A-SP-54), ASR owner (A-SP-55), foreground service (A-SP-56):** see the decision rows.
6. **User tables (A-SP-57..59):** `UserTableDao` is the only code for the four system operations (reassign owner, mark synced, apply remote, wipe by owner); non-synced tables: `personal_keywords`, `session_reports`, `violation_events`, `mandatory_events`, `milestone_results`, `live_runs`, `tech_log`; `consent_records` is never reassigned (guest rows stay ownerless and hidden, SRS AccountPrivacy UC_005); `markSynced` is conditional on `updated_at`; `ownerEpoch` and the durable `wipe_pending` flag.
7. **Sign-in and UI rules (A-SP-60..63):** `NavTarget` and `ReturnTargetStore`; Google credential via UiEffect and Screen; recovery offer on S03 through `LiveEngine.recoverableSession`; every dialog outcome has an event and dialog visibility lives in `UiState`.

## 6. v1.3 amendments (cross-SAD reconciliation, 2026-12-24)

> Source: decisions `A-SP-65..A-SP-72` in `QA/SharedPorts_QA_Log.md`. The only changed signature is `suspend DirectorClock.stop(): Unit` (SP-10). The Consumers cells of the rows touched in this round were rewritten from the section 2.4 tables of the 14 SADs; the column stays indicative (rule 0).

1. **AI quota (A-SP-65):** the server keeps it in `ai_usage.units` (quarter-turn units); clients read it as stored; `usage_quotas.ai_scripts_used` is not written.
2. **Common enums (A-SP-66):** `Platform`, `SessionType`, `Plan` in `app.livedirector.matcher.model`.
3. **Data calling Domain (A-SP-67):** a Data class may call pure types and functions of the Domain of its own module; everything else goes through an interface declared in the Domain.
4. **Report history (A-SP-68):** item "Lịch sử" of S03 opens route `report` without `sessionId`.
5. **After sign-in (A-SP-69):** `AppNavHost` pops back to the target when it is already in the back stack, otherwise opens it.
6. **Network state (A-SP-70):** the first value of `NetworkMonitor.isOnline` is read synchronously.
7. **Mandatory phrase window (A-SP-71):** unchanged design of F05 and F04, recorded only.
8. **ASR restart in a manual pause (A-SP-72):** the restart loop of `InterruptionHandler` runs in LIVE and PAUSED_MANUAL and stops in FALLBACK, ENDED and while a resource is lost; no signature changes.
