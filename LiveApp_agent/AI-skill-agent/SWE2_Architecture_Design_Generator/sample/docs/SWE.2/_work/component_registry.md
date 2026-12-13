# Component Registry — LD (trích mẫu cho LiveGuardian)

> Nguồn: `_COMMON/ADAPTATION_MAP.md` §1 + các khối thêm bởi `/component-generator`. Một dòng / component. Thêm dòng mới khi SAD của function khác cần.

| Component ID | Name | Module | Layer | Type | Package | Functions |
|---|---|---|---|---|---|---|
| CMP-UI | ui (module) | — | UI | Gradle module | app.livedirector.ui | * |
| CMP-LIVE | live-engine (module) | — | Domain | Gradle module | app.livedirector.live | * |
| CMP-ASR | AsrEngine | asr | Data | Kotlin interface + adapters | app.livedirector.asr | LiveGuardian, Teleprompter |
| CMP-MATCH | Matcher | matcher | Domain | Kotlin module (pure) | app.livedirector.matcher | LiveGuardian, Teleprompter |
| CMP-DICT | DictionaryStore | dict-store | Data | Repository (Room) | app.livedirector.dict | LiveGuardian, DictionarySync |
| CMP-SYNC | sync (module) | — | Data | Gradle module | app.livedirector.sync | * |
| CMP-BILL | billing (module) | — | Data | Gradle module | app.livedirector.billing | * |
| CMP-CORE | core (module) | — | Core | Kotlin library | app.livedirector.core | * |
| CMP-EF-GEN | generate-script | — | Backend | Supabase Edge Function | supabase/functions/generate-script | ScriptAI |
| CMP-EF-VERIFY | verify-purchase | — | Backend | Supabase Edge Function | supabase/functions/verify-purchase | Billing |
| CMP-EF-RTDN | rtdn-webhook | — | Backend | Supabase Edge Function | supabase/functions/rtdn-webhook | Billing |
| CMP-EF-DICT | dict-delta | — | Backend | Supabase Edge Function | supabase/functions/dict-delta | DictionarySync |
| EXT-SUPABASE | Supabase | — | External | External System | — | * |
| EXT-PLAY | Google Play | — | External | External System | — | Billing |
| EXT-AI | AI provider | — | External | External System | — | ScriptAI |
| CMP-UI-LIVE | LiveScreen | CMP-UI | UI | Compose Screen | app.livedirector.ui.live | LiveGuardian |
| CMP-UI-LIVEVM | LiveViewModel | CMP-UI | Presentation | Hilt ViewModel | app.livedirector.ui.live | LiveGuardian |
| CMP-LIVE-GUARD | GuardianEngine | CMP-LIVE | Domain | Kotlin engine (pure) | app.livedirector.live.guardian | LiveGuardian |
| CMP-LIVE-ALERT | AlertDispatcher | CMP-LIVE | Data | Adapter (implements AlertSink) | app.livedirector.live.alert | LiveGuardian |
| CMP-LIVE-LOG | ViolationLogger | CMP-LIVE | Data | Repository (Room) | app.livedirector.live.log | LiveGuardian |
| CMP-LIVE-ENGINE | LiveEngine | CMP-LIVE | Domain | Session state machine | app.livedirector.live | LiveGuardian (RELATED), Teleprompter |
| PLT-SPEECH | SpeechRecognizer | — | Platform | Android framework API | android.speech | LiveGuardian |
| PLT-VIB | Vibrator | — | Platform | Android framework API | android.os | LiveGuardian |
