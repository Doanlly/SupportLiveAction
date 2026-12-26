# Component Index — LD (SWE.2)

> Generated 2026-12-24 from `component_registry.md` and `registry_additions/*.md` (14 Functions). One row per component id; `Defined in` lists where the row came from. The SADs are the source of truth for the interfaces.

| Component ID | Name | Module | Layer | Type | Defined in |
|---|---|---|---|---|---|
| CMP-APP-INIT | AppStartInitializer | app | Core | Application start task: awaits the five stores (2 s), sets … | registry |
| CMP-ASR | AsrEngine | asr | Data | Kotlin interface + adapters (SpeechRecognizerAdapter, Sherp… | registry |
| CMP-ASR-LSL-PROBE | MicLevelProbe | asr | Data | Adapter (PLT-AUDIOREC) | LiveSessionLifecycle |
| CMP-ASR-LSL-SHERPA | SherpaOnnxAdapter | asr | Data | Adapter (offline model engine; PLT-AUDIOREC) | LiveSessionLifecycle |
| CMP-ASR-LSL-SR | SpeechRecognizerAdapter | asr | Data | Adapter (PLT-SPEECH) | LiveSessionLifecycle |
| CMP-BILL | billing (module) | — | Data | Gradle module | registry |
| CMP-BILL-BIL-API | BillingApiClient | billing | Data | HTTPS client (Supabase) | BillingEntitlement |
| CMP-BILL-BIL-CACHE | EntitlementCache | billing | Data | Encrypted key-value store | BillingEntitlement |
| CMP-BILL-BIL-PURCHASE | PurchaseCoordinator | billing | Domain | Kotlin use case | BillingEntitlement |
| CMP-BILL-ENT | EntitlementRepository | billing | Data | Repository (cache + Supabase) | registry |
| CMP-BILL-PLAY | PlayBillingAdapter | billing | Data | Adapter (PLT-PLAYBILLING) | registry |
| CMP-BILL-QUOTA | QuotaService | billing | Domain | Kotlin component | registry |
| CMP-CORE | core (module) | — | Core | Kotlin library | registry |
| CMP-CORE-ACC-DAO | AccountDao | core | Data | Room DAO | AccountPrivacy |
| CMP-CORE-ACC-FILES | PrivateFileStore | core | Data | Adapter (app-private files) | AccountPrivacy |
| CMP-CORE-ACC-PREFS | AccountPrefs | core | Data | Store (DataStore; session encrypted) | AccountPrivacy |
| CMP-CORE-ACC-RETENTION | RetentionWorker | core | Data | WorkManager worker | AccountPrivacy |
| CMP-CORE-ACC-RETSCHED | RetentionScheduler | core | Data | WorkManager scheduler (enqueues the unique periodic work) | AccountPrivacy |
| CMP-CORE-ACC-TABLES | UserTableDao | core | Data | Room DAO (raw queries over the synced tables) | AccountPrivacy |
| CMP-CORE-ACC-TECHLOG | TechLogStore | core | Data | Store (Room) | AccountPrivacy, BillingEntitlement, DictionarySync, LiveDirectorClock, LiveSessionLifecycle, PreCheck |
| CMP-CORE-ACC-TRANSCRIPT | TranscriptRepository | core | Data | Repository (Room; device only) | AccountPrivacy, LiveSessionLifecycle |
| CMP-CORE-ACT | LiveActivityGate | core | Core | Kotlin interface (isLive flow) implemented by CMP-CORE-LSH … | registry |
| CMP-CORE-ASG | AppStartGate | core | Core | Singleton (ready flow, await); made ready by CMP-APP-INIT (… | registry |
| CMP-CORE-AUTH | AuthRepository | core | Data | Repository (Supabase Auth + CMP via PLT-CREDMGR); guest mode | registry |
| CMP-CORE-CLIP | ClipboardGateway | core | Data | Adapter (PLT-CLIP) | registry |
| CMP-CORE-CLK-PNC | PanicTemplateRepository | core | Data | Repository (Room) | LiveDirectorClock |
| CMP-CORE-CLK-PNCDAO | PanicTemplateDao | core | Data | Room DAO | LiveDirectorClock |
| CMP-CORE-CLK-RES | MilestoneResultRepository | core | Data | Repository (Room) | LiveDirectorClock, PostLiveReport |
| CMP-CORE-CLK-RESDAO | MilestoneResultDao | core | Data | Room DAO | LiveDirectorClock |
| CMP-CORE-CONSENT | ConsentStore | core | Data | Store (DataStore) | registry |
| CMP-CORE-CUE | AudioCuePlayer | core | Data | Adapter (PLT-SOUND) | registry |
| CMP-CORE-DB | AppDatabase | core | Data | Room database holder (entities of SRS §7.1) | registry |
| CMP-CORE-DISP | AppDispatchers | core | Core | Kotlin object (main, io, default, matcher = Default.limited… | registry |
| CMP-CORE-FILE | FileGateway | core | Data | Adapter (PLT-SAF; read/write text through Uri) | registry |
| CMP-CORE-GRD-DAO | GuardianEventDao | core | Data | Room DAO | LiveGuardian |
| CMP-CORE-HAPTIC | HapticPlayer | core | Data | Adapter (PLT-VIB) | registry |
| CMP-CORE-LAUNCH | ExternalLauncher | core | Data | Adapter (PLT-BROWSER, PLT-EMAIL) | registry |
| CMP-CORE-LOCALDATA | LocalDataManager | core | Data | Backup, restore, export, wipe | registry |
| CMP-CORE-LSH | LiveStateHolder | core | Core | Singleton; implements LiveStateReader, LiveStateWriter, Liv… | registry |
| CMP-CORE-NET | NetworkMonitor | core | Data | Adapter (PLT-CONN) | registry |
| CMP-CORE-PKW | PersonalKeywordStore | core | Data | Store (Room; local only, owner-scoped) | registry |
| CMP-CORE-PRODUCT | ProductRepository | core | Data | Repository (Room) | registry |
| CMP-CORE-RPT | ReportRepository | core | Data | Repository (Room) | registry |
| CMP-CORE-RPT-CALC | ReportCalculator | core | Domain | Kotlin component (pure, no Android dependency) | PostLiveReport |
| CMP-CORE-RPT-DAO | ReportDao | core | Data | Room DAO | PostLiveReport |
| CMP-CORE-RTS | ReturnTargetStore | core | Core | Holder of the NavTarget to return to after sign-in (A-SP-60) | registry |
| CMP-CORE-SCRIPT | ScriptRepository | core | Data | Repository (Room) | registry |
| CMP-CORE-SES-PRODUCTDAO | ProductDao | core | Data | Room DAO | SessionSetup |
| CMP-CORE-SES-SCRIPTDAO | ScriptDao | core | Data | Room DAO | SessionSetup |
| CMP-CORE-SES-SESSIONDAO | SessionDao | core | Data | Room DAO | SessionSetup |
| CMP-CORE-SESS | SessionRepository | core | Data | Repository (Room) | registry |
| CMP-CORE-SET | AppSettingsStore | core | Data | Store (DataStore) | registry |
| CMP-CORE-STG-PKWDAO | PersonalKeywordDao | core | Data | Room DAO | AppSettings |
| CMP-CORE-TELEM | TelemetryQueue | core | Data | Queue (local; consent-gated) | registry |
| CMP-CORE-TIME | TimeSource | core | Core | Kotlin interface (nowMs, elapsedNanos) | registry |
| CMP-CORE-TML | TimelineRepository | core | Data | Repository (Room) | registry |
| CMP-CORE-TML-DAO | TimelineDao | core | Data | Room DAO | TimelinePlanner |
| CMP-CORE-VIOL | ViolationRepository | core | Data | Repository (Room; keyword, time, severity only — BR-004) | registry |
| CMP-DICT | DictionaryStore | dict-store | Data | Repository (Room) | registry |
| CMP-DICT-DCS-DAO | DictDao | dict-store | Data | Room DAO | DictionarySync |
| CMP-DICT-DCS-VERIFY | DictionaryVerifier | dict-store | Data | Kotlin component (pure) | DictionarySync |
| CMP-EF-ACCDEL | delete-account | — | Backend | Supabase Edge Function (5th function, QA A-016) | registry |
| CMP-EF-AIG-DB | GenerationDb | — | Backend | Postgres functions over subscriptions, ai_usage, app_config | ScriptAI |
| CMP-EF-AIG-FILTER | DictionaryFilter | — | Backend | TypeScript module (pure) | ScriptAI |
| CMP-EF-AIG-MODEL | ModelGateway | — | Backend | TypeScript module (HTTPS client) | ScriptAI |
| CMP-EF-AIG-PROMPT | PromptBuilder | — | Backend | TypeScript module (pure) | ScriptAI |
| CMP-EF-AIG-QUOTA | QuotaPolicy | — | Backend | TypeScript module (pure) | ScriptAI |
| CMP-EF-AIG-RULES | RuleResolver | — | Backend | TypeScript module (pure) | ScriptAI |
| CMP-EF-AIG-VALIDATE | OutputValidator | — | Backend | TypeScript module (pure) | ScriptAI |
| CMP-EF-BIL-DB | SubscriptionDb | — | Backend | Postgres tables and RLS | BillingEntitlement |
| CMP-EF-DCS-DB | DictServerDb | — | Backend | Postgres tables, RLS policies and triggers | DictionarySync, ScriptAI |
| CMP-EF-DCS-PUBLISH | DictPublishFunction | — | Backend | Postgres function (RPC) | DictionarySync |
| CMP-EF-DCS-REVIEW | DictReviewFunction | — | Backend | Postgres function (RPC) | DictionarySync |
| CMP-EF-DICT | dict-delta | — | Backend | Supabase Edge Function | registry |
| CMP-EF-GEN | generate-script | — | Backend | Supabase Edge Function | registry |
| CMP-EF-RTDN | rtdn-webhook | — | Backend | Supabase Edge Function | registry |
| CMP-EF-VERIFY | verify-purchase | — | Backend | Supabase Edge Function | registry |
| CMP-LIVE | live-engine (module) | — | Domain | Gradle module | registry |
| CMP-LIVE-ALERT | AlertDispatcher | live-engine | Data | Adapter (implements AlertSink) | registry |
| CMP-LIVE-CKPT | CheckpointStore | live-engine | Data | Repository (Room) | registry |
| CMP-LIVE-CLK-FBK | FeedbackPolicy | live-engine | Domain | Kotlin component (pure) | LiveDirectorClock |
| CMP-LIVE-CLK-SCHED | MilestoneSchedule | live-engine | Domain | Kotlin component (pure) | LiveDirectorClock |
| CMP-LIVE-CLOCK | DirectorClock | live-engine | Domain | Kotlin engine | registry |
| CMP-LIVE-ENGINE | LiveEngine | live-engine | Domain | Session state machine; writes the live state through LiveSt… | registry |
| CMP-LIVE-FGS | LiveForegroundService | live-engine | Data | Android Service (type microphone) | registry |
| CMP-LIVE-GRD-MAND | MandatoryPhraseTracker | live-engine | Domain | Kotlin component (pure) | LiveGuardian, TextMatcher |
| CMP-LIVE-GRD-TLOG | GuardianTechLog | live-engine | Data | File logger (app-private directory) | LiveGuardian |
| CMP-LIVE-GUARD | GuardianEngine | live-engine | Domain | Kotlin engine (pure) | registry |
| CMP-LIVE-INT | InterruptionHandler | live-engine | Domain | Kotlin component | registry |
| CMP-LIVE-KEYS | MediaKeyHandler | live-engine | Data | Adapter (PLT-MEDIASESS) | registry |
| CMP-LIVE-LOG | ViolationLogger | live-engine | Data | Async writer to ViolationRepository | registry |
| CMP-LIVE-LSL-AUDSET | AudioSettingsGuard | live-engine | Data | Adapter (PLT-AUDIOMGR) | LiveSessionLifecycle |
| CMP-LIVE-LSL-CHECK | ChecklistEvaluator | live-engine | Domain | Kotlin use case (pure, no Android dependency) | LiveSessionLifecycle |
| CMP-LIVE-LSL-CKPTW | CheckpointWriter | live-engine | Domain | Kotlin component (pure; periodic 5-second checkpoint writer… | registry |
| CMP-LIVE-LSL-DAO | LifecycleDao | live-engine | Data | Room DAO | LiveSessionLifecycle |
| CMP-LIVE-LSL-DEVICE | DeviceStatusMonitor | live-engine | Data | Adapter (PLT-PERM, PLT-BATT, PLT-PROCLIFE); implements the … | LiveSessionLifecycle |
| CMP-LIVE-LSL-FGSCTL | FgsController | live-engine | Data | Kotlin component (Android Context; starts and stops LiveFor… | registry |
| CMP-LIVE-LSL-FOCUS | AudioFocusMonitor | live-engine | Data | Adapter (PLT-AUDIOMGR); implements the Domain port Interrup… | LiveSessionLifecycle |
| CMP-LIVE-LSL-MICTEST | MicTestService | live-engine | Domain | Kotlin use case (pure, no Android dependency) | LiveSessionLifecycle |
| CMP-LIVE-LSL-TTS | TtsReader | live-engine | Data | Adapter (PLT-TTS) | LiveSessionLifecycle |
| CMP-LIVE-PANIC | PanicController | live-engine | Domain | Kotlin component | registry |
| CMP-LIVE-PRE | PreCheckService | live-engine | Domain | Kotlin service (scan, coverage, gate, override log) | registry |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | live-engine | Domain | Kotlin component (holds the rule index of the open session) | AppSettings, BillingEntitlement, DictionarySync, PreCheck |
| CMP-LIVE-PRE-SCAN | ScriptScanner | live-engine | Domain | Kotlin component (pure) | PreCheck, TextMatcher |
| CMP-LIVE-PRE-SCHED | ScanScheduler | live-engine | Domain | Kotlin component (coroutine timer, no Android dependency) | PreCheck |
| CMP-LIVE-REH | RehearsalController | live-engine | Domain | Kotlin component | registry |
| CMP-LIVE-TPR | TeleprompterEngine | live-engine | Domain | Kotlin engine | registry |
| CMP-LIVE-TPR-ERR | AsrErrorWindow | live-engine | Domain | Kotlin component (pure) | LiveTeleprompter |
| CMP-LIVE-TPR-PACE | FixedPaceScroller | live-engine | Domain | Kotlin component (pure) | LiveTeleprompter |
| CMP-LIVE-TPR-PLAN | SentencePlanner | live-engine | Domain | Kotlin component (pure) | LiveTeleprompter |
| CMP-LIVE-TPR-SPM | SmartPauseMonitor | live-engine | Domain | Kotlin component (pure) | LiveTeleprompter |
| CMP-MATCH | Matcher | matcher | Domain | Kotlin facade (pure) | registry |
| CMP-MATCH-ALIGN | ScriptAligner | matcher | Domain | Kotlin component (pure) | registry |
| CMP-MATCH-IDX | PhraseIndexBuilder | matcher | Domain | Kotlin component (pure; syllable trie) | registry |
| CMP-MATCH-NORM | TextNormalizer | matcher | Domain | Kotlin component (pure) | registry |
| CMP-MATCH-RULES | EffectiveRulesResolver | matcher | Domain | Kotlin component (pure) | registry |
| CMP-SYNC | sync (module) | — | Data | Gradle module | registry |
| CMP-SYNC-DCS-CLIENT | DictDeltaClient | sync | Data | HTTPS client (Supabase Edge Function) | DictionarySync |
| CMP-SYNC-DCS-STATE | DictSyncStateStore | sync | Data | Preferences DataStore wrapper | DictionarySync |
| CMP-SYNC-DCS-WORKER | DictSyncWorker | sync | Data | CoroutineWorker adapter | DictionarySync |
| CMP-SYNC-DICT | DictionarySyncManager | sync | Data | Sync manager | registry |
| CMP-SYNC-ENGINE | SyncEngine | sync | Data | Sync manager (offline-first, last-write-wins) | registry |
| CMP-SYNC-GEN | ScriptGenClient | sync | Data | Edge Function client | registry |
| CMP-UI | ui (module) | — | UI | Gradle module | registry |
| CMP-UI-ACC-CONSENT | ConsentService | ui | Domain | Kotlin use case (pure) | AccountPrivacy |
| CMP-UI-ACC-DATA | MyDataSection | ui | UI | Compose section of S12 | AccountPrivacy |
| CMP-UI-ACC-DATAVM | MyDataViewModel | ui | Presentation | Hilt ViewModel | AccountPrivacy, DictionarySync |
| CMP-UI-ACC-DELETE | DeleteAccountService | ui | Domain | Kotlin use case (pure) | AccountPrivacy, BillingEntitlement |
| CMP-UI-ACC-GATE | SignInGateDialog | ui | UI | Compose Dialog | AccountPrivacy, BillingEntitlement, ScriptAI |
| CMP-UI-ACC-GATEVM | SignInGateViewModel | ui | Presentation | Hilt ViewModel | AccountPrivacy |
| CMP-UI-ACC-MERGE | MergeDialogHost | ui | UI | Compose Dialog host (app root) | AccountPrivacy |
| CMP-UI-ACC-MERGESVC | MergeService | ui | Domain | Kotlin use case (pure) | AccountPrivacy |
| CMP-UI-ACC-MERGEVM | MergeDialogViewModel | ui | Presentation | Hilt ViewModel (activity scope) | AccountPrivacy |
| CMP-UI-ACC-MYDATASVC | MyDataService | ui | Domain | Kotlin use case (pure) | AccountPrivacy |
| CMP-UI-ACC-PRIV | PrivacySection | ui | UI | Compose section of S12 | AccountPrivacy |
| CMP-UI-ACC-PRIVVM | PrivacyViewModel | ui | Presentation | Hilt ViewModel | AccountPrivacy |
| CMP-UI-ACC-SECTION | AccountSection | ui | UI | Compose section of S12 | AccountPrivacy |
| CMP-UI-ACC-SIGNIN | SignInService | ui | Domain | Kotlin use case (pure) | AccountPrivacy |
| CMP-UI-ACC-SIGNOUT | SignOutService | ui | Domain | Kotlin use case (pure) | AccountPrivacy, BillingEntitlement |
| CMP-UI-ACC-STARTUP | StartupService | ui | Domain | Kotlin use case (pure) | AccountPrivacy |
| CMP-UI-ACC-VM | AccountViewModel | ui | Presentation | Hilt ViewModel | AccountPrivacy |
| CMP-UI-AIG-GENERATOR | AiScriptGenerator | ui | Domain | Kotlin use case | BillingEntitlement, ScriptAI |
| CMP-UI-AIGEN | AiGenScreen | ui | UI | Compose Screen | ScriptAI |
| CMP-UI-AIGENVM | AiGenViewModel | ui | Presentation | Hilt ViewModel | ScriptAI |
| CMP-UI-ALERT | AlertOverlay | ui | UI | Composable (border, banner, reminder card) | registry |
| CMP-UI-ALERTPRES | GuardianPresenter | ui | Presentation | Presenter | registry |
| CMP-UI-BIL-NOTICE | EntitlementNoticeHost | ui | UI | Compose host (app root) | BillingEntitlement |
| CMP-UI-BIL-NOTICEVM | EntitlementNoticeViewModel | ui | Presentation | Hilt ViewModel | BillingEntitlement |
| CMP-UI-CLK-COMPOSE | PanicTextComposer | ui | Domain | Kotlin use case | LiveDirectorClock, PreCheck |
| CMP-UI-CLK-PEDIT | PanicEditorPane | ui | UI | Composable | LiveDirectorClock, SessionSetup |
| CMP-UI-CLK-PEDITVM | PanicEditorViewModel | ui | Presentation | Hilt ViewModel | LiveDirectorClock |
| CMP-UI-CLOCK | ClockBar | ui | UI | Composable | registry |
| CMP-UI-CLOCKPRES | ClockPresenter | ui | Presentation | Presenter | registry |
| CMP-UI-LIVE | LiveScreen (S10 host) | ui | UI | Compose Screen | registry |
| CMP-UI-LIVEVM | LiveViewModel (S10) | ui | Presentation | Hilt ViewModel; composes the pane states into `LiveUiState` | registry |
| CMP-UI-NAV | AppNavHost | ui | UI | Compose NavHost (routes S01–S14, section 5) | registry |
| CMP-UI-PANIC | PanicPanel | ui | UI | Composable (panic buttons and popup) | registry |
| CMP-UI-PANICPRES | PanicPresenter | ui | Presentation | Presenter | registry |
| CMP-UI-PLAN | PlanScreen | ui | UI | Compose Screen | BillingEntitlement |
| CMP-UI-PLANVM | PlanViewModel | ui | Presentation | Hilt ViewModel | BillingEntitlement |
| CMP-UI-PRE-FIX | PreCheckFixer | ui | Domain | Kotlin use case (pure edit; saves through the F02 script ed… | PreCheck |
| CMP-UI-PRECHECK | PreCheckPanel | ui | UI | Compose Composable (pre-check layer of S07: mark transforma… | PreCheck, SessionSetup, TimelinePlanner |
| CMP-UI-PRECHECKVM | PreCheckViewModel | ui | Presentation | Hilt ViewModel | PreCheck |
| CMP-UI-REPORT | ReportScreen | ui | UI | Compose Screen | PostLiveReport |
| CMP-UI-REPORTVM | ReportViewModel | ui | Presentation | Hilt ViewModel | PostLiveReport |
| CMP-UI-RPT-TREND | TrendBuilder | ui | Domain | Kotlin use case (pure, no Android dependency) | PostLiveReport |
| CMP-UI-RPT-VIEW | ReportViewBuilder | ui | Domain | Kotlin use case (no Android dependency) | PostLiveReport |
| CMP-UI-SES-DUP | SessionDuplicator | ui | Domain | Kotlin use case (pure) | BillingEntitlement, SessionSetup, TimelinePlanner |
| CMP-UI-SES-FORM | SessionFormScreen | ui | UI | Compose Screen | SessionSetup |
| CMP-UI-SES-FORMVM | SessionFormViewModel | ui | Presentation | Hilt ViewModel | SessionSetup |
| CMP-UI-SES-IMPORT | ScriptImporter | ui | Domain | Kotlin use case (pure) | SessionSetup |
| CMP-UI-SES-LIST | SessionListScreen | ui | UI | Compose Screen | LiveSessionLifecycle, SessionSetup |
| CMP-UI-SES-LISTVM | SessionListViewModel | ui | Presentation | Hilt ViewModel | LiveSessionLifecycle, SessionSetup |
| CMP-UI-SES-PRDEDIT | ProductEditor | ui | Domain | Kotlin use case (pure) | DictionarySync, SessionSetup |
| CMP-UI-SES-PRODUCTS | ProductScreen | ui | UI | Compose Screen | SessionSetup |
| CMP-UI-SES-PRODUCTSVM | ProductViewModel | ui | Presentation | Hilt ViewModel | SessionSetup |
| CMP-UI-SES-RULES | SessionRulesLoader | ui | Domain | Kotlin use case (pure) | DictionarySync, SessionSetup, TextMatcher |
| CMP-UI-SES-SCREDIT | ScriptEditor | ui | Domain | Kotlin use case (pure) | BillingEntitlement, PreCheck, ScriptAI, SessionSetup |
| CMP-UI-SES-SCRIPT | ScriptEditorScreen | ui | UI | Compose Screen | LiveDirectorClock, PreCheck, SessionSetup |
| CMP-UI-SES-SCRIPTVM | ScriptEditorViewModel | ui | Presentation | Hilt ViewModel | PreCheck, SessionSetup |
| CMP-UI-SES-SESEDIT | SessionEditor | ui | Domain | Kotlin use case (pure) | DictionarySync, SessionSetup |
| CMP-UI-SES-TYPES | SessionTypeCatalog | ui | Domain | Kotlin object (pure, compile-time constants) | SessionSetup |
| CMP-UI-SETTINGS | SettingsScreen | ui | UI | Compose Screen | AppSettings |
| CMP-UI-SETTINGSVM | SettingsViewModel | ui | Presentation | Hilt ViewModel | AppSettings |
| CMP-UI-STG-ACCSLOT | AccountSectionSlot | ui | UI | Composable slot (content owned by F01) | AppSettings |
| CMP-UI-STG-APPEARADAPT | AppearanceAdapter | ui | Data | Adapter (SystemTheme, AppCompatDelegate) | AppSettings |
| CMP-UI-STG-APPEARVM | AppearanceViewModel | ui | Presentation | Hilt ViewModel (activity scoped) | AppSettings |
| CMP-UI-STG-APPINFO | AppInfoProvider | ui | Data | Adapter (PackageManager, raw resources) | AppSettings |
| CMP-UI-STG-KWEDIT | PersonalKeywordEditor | ui | Domain | Kotlin use case (pure) | AppSettings |
| CMP-UI-STG-LIVESTD | LiveDisplayStandards | ui | Domain | Kotlin object (pure) | AppSettings, LiveGuardian |
| CMP-UI-STG-PALETTE | PalettePolicy | ui | Domain | Kotlin use case (pure) | AppSettings |
| CMP-UI-STG-SECTIONS | SettingsSectionPlanner | ui | Domain | Kotlin use case (pure) | AppSettings |
| CMP-UI-STG-THEME | AppThemeHost | ui | UI | Compose theme host | AppSettings |
| CMP-UI-STG-WINADAPT | LiveWindowAdapter | ui | Data | Adapter (Activity, Window) | AppSettings |
| CMP-UI-STG-WINCTRL | LiveWindowController | ui | Presentation | Activity-scoped controller | AppSettings |
| CMP-UI-TIMELINE | TimelineScreen | ui | UI | Compose Screen | TimelinePlanner |
| CMP-UI-TIMELINEVM | TimelineViewModel | ui | Presentation | Hilt ViewModel | TimelinePlanner |
| CMP-UI-TML-EDIT | TimelineEditor | ui | Domain | Kotlin use case (pure) | TimelinePlanner |
| CMP-UI-TML-FRAME | TemplateFramePlanner | ui | Domain | Kotlin use case (pure) | TimelinePlanner |
| CMP-UI-TML-REPEAT | RepeatMilestoneService | ui | Domain | Kotlin use case (pure) | TimelinePlanner |
| CMP-UI-TPR | TeleprompterPane | ui | UI | Composable | registry |
| CMP-UI-TPRPRES | TeleprompterPresenter | ui | Presentation | Presenter (pane state reducer) | registry |
| EXT-AI | AI provider (called only from CMP-EF-GEN) | — | External | External System | registry |
| EXT-DELETION-WEB | Account-deletion request web page (static) | — | External | External System | registry |
| EXT-GOOGLE | Google identity (Credential Manager token) | — | External | External System | registry |
| EXT-PLAY | Google Play (Billing, RTDN) | — | External | External System | registry |
| EXT-SMTP | Email OTP sender (SMTP behind Supabase Auth) | — | External | External System | registry |
| EXT-STUDIO | Supabase Studio (dictionary admin) | — | External | External System | registry |
| EXT-SUPABASE | Supabase (Auth, Postgres, RLS) | — | External | External System | registry |
| PLT-ASSETS | AssetManager | — | Platform | Android framework API | DictionarySync |
| PLT-AUDIOMGR | AudioManager / audio focus | — | Platform | Android framework API | registry |
| PLT-AUDIOREC | AudioRecord (feeds the offline ASR adapter) | — | Platform | Android framework API | registry |
| PLT-BATT | BatteryManager / PowerManager (battery, thermal status) | — | Platform | Android framework API | registry |
| PLT-BROWSER | Custom Tabs / ACTION_VIEW | — | Platform | Android framework API | registry |
| PLT-CLIP | ClipboardManager | — | Platform | Android framework API | registry |
| PLT-CONN | ConnectivityManager | — | Platform | Android framework API | registry |
| PLT-CREDMGR | Credential Manager (Google sign-in) | — | Platform | Library API | registry |
| PLT-DATASTORE | Jetpack DataStore | — | Platform | Library API | registry |
| PLT-EMAIL | ACTION_SENDTO email intent | — | Platform | Android framework API | registry |
| PLT-ENCPREFS | EncryptedSharedPreferences | — | Platform | Library API (androidx.security.crypto) | BillingEntitlement |
| PLT-FGS | Service + NotificationManager (foreground service, type microphone) | — | Platform | Android framework API | registry |
| PLT-LOCALE | Per-app locale (AppCompatDelegate) | — | Platform | Library API | registry |
| PLT-MEDIASESS | MediaSession / key events (Bluetooth remote, volume keys) | — | Platform | Android framework API | registry |
| PLT-PERM | Runtime permission APIs | — | Platform | Android framework API | registry |
| PLT-PLAYBILLING | Play Billing Library BillingClient | — | Platform | Library API | registry |
| PLT-PROCLIFE | ProcessLifecycle | — | Platform | Library API | LiveSessionLifecycle |
| PLT-SAF | Storage Access Framework (document picker) | — | Platform | Android framework API | registry |
| PLT-SETTINGS | SystemSettingsApi | — | Platform | Android framework API | LiveSessionLifecycle |
| PLT-SOUND | SoundPool / audio output for the "Ting" cue | — | Platform | Android framework API | registry |
| PLT-SPEECH | SpeechRecognizer | — | Platform | Android framework API | registry |
| PLT-STG-ACT | Activity | - | Platform | Android framework API | AppSettings |
| PLT-STG-PKG | PackageManager | - | Platform | Android framework API | AppSettings |
| PLT-STG-RES | Resources | - | Platform | Android framework API | AppSettings |
| PLT-THEME | Dynamic color / UiModeManager | — | Platform | Android framework API | registry |
| PLT-TTS | TextToSpeech | — | Platform | Android framework API | registry |
| PLT-VIB | Vibrator | — | Platform | Android framework API | registry |
| PLT-WINDOW | Window / display (keep screen on, orientation, brightness) | — | Platform | Android framework API | registry |
| PLT-WORKMGR | WorkManager (deferred sync, backup) | — | Platform | Library API | registry |
