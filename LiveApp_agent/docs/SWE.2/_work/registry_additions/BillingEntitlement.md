# Registry additions — F13 BillingEntitlement (TAG BIL)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-PLAN | PlanScreen | ui | UI | Compose Screen | app.livedirector.ui.plan | F13 / - | Screen S13 is listed only in registry section 4 (screen map), not in the component table. It shows the benefits table, the Google Play prices, the plan marker and the AI usage, and hosts the sign-in gate of F01 for a guest. |
| CMP-UI-PLANVM | PlanViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.plan | F13 / - | ViewModel of S13, same reason as CMP-UI-PLAN (A-F13-108). |
| CMP-UI-BIL-NOTICE | EntitlementNoticeHost | ui | UI | Compose host (app root) | app.livedirector.ui.billing | F13 / Core (AppNavHost places it) | The notice "Pro entitlement could not be verified" appears on any screen (SRS LD_Quota_UC_001_SC_EXCEPTION_001); no registry row hosts an app-wide notice (A-F13-108). |
| CMP-UI-BIL-NOTICEVM | EntitlementNoticeViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.billing | F13 / - | Turns `EntitlementRepository.notices()` into a one-shot effect for the host above (A-F13-108). |
| CMP-BILL-BIL-PURCHASE | PurchaseCoordinator | billing | Domain | Kotlin use case | app.livedirector.billing.purchase | F13 / - | Owns the purchase and verification flow: sign-in check, Google Play flow, verify-purchase, acknowledge, retry (A-F13-104). Registry has only QuotaService as Domain component of `billing`. |
| CMP-BILL-BIL-API | BillingApiClient | billing | Data | HTTPS client (Supabase) | app.livedirector.billing.api | F13 / - | Calls `verify-purchase` and reads the own `subscriptions` and `ai_usage` rows with the user JWT (A-F13-105). |
| CMP-BILL-BIL-CACHE | EntitlementCache | billing | Data | Encrypted key-value store | app.livedirector.billing.cache | F13 / - | Encrypted on-device entitlement cache of at most 7 days (SRS 5.4.1, A-F13-106). |
| PLT-ENCPREFS | EncryptedSharedPreferences | — | Platform | Library API (androidx.security.crypto) | androidx.security.crypto | F13 | Encrypted key-value storage required by SRS 5.4.1; no registry row exists. Support status of the library is not verified (A-F13-107). |
| CMP-EF-BIL-DB | SubscriptionDb | — | Backend | Postgres tables and RLS | supabase (Postgres) | F13 | Tables `subscriptions` and `billing_log` with RLS, read of `ai_usage` of F03 (A-SP-65); the registry lists only the two Edge Functions (A-F13-113). |
| CMP-UI-ACC-GATE | SignInGateDialog | ui | UI | Compose Dialog | app.livedirector.ui.account.gate | F01 / F03, F13 | Not a new row: defined in `registry_additions/AccountPrivacy.md`. Repeated only so that `check_sad` resolves the ID of this SAD; the coordinator keeps one row. |
| CMP-UI-ACC-SIGNOUT | SignOutService | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.account.domain | F01 / - | Not a new row: defined in `registry_additions/AccountPrivacy.md`. Repeated for the same reason; it calls `EntitlementRepository.clearCache()`. |
| CMP-UI-ACC-DELETE | DeleteAccountService | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.account.domain | F01 / F13 (caller of `clearCache`) | Not a new component: defined by F01 in `registry_additions/AccountPrivacy.md`. Repeated only so that `check_sad` resolves the ID of this SAD (A-F13-134). |
| CMP-UI-SES-SCREDIT | ScriptEditor | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.setup.domain | F02 / F13 (caller of `canSaveScript`) | Not a new component: defined by F02 in `registry_additions/SessionSetup.md`. Repeated only so that `check_sad` resolves the ID of this SAD (A-F13-134). |
| CMP-UI-SES-DUP | SessionDuplicator | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.setup.domain | F02 / F13 (caller of `canSaveScript`) | Not a new component: defined by F02 in `registry_additions/SessionSetup.md`. Repeated only so that `check_sad` resolves the ID of this SAD (A-F13-134). |
| CMP-UI-AIG-GENERATOR | AiScriptGenerator | ui | Domain | Kotlin use case | app.livedirector.ui.aigen.domain | F03 / F13 (caller of `canSaveScript` and `canGenerateAi`) | Not a new component: defined by F03 in `registry_additions/ScriptAI.md`. Repeated only so that `check_sad` resolves the ID of this SAD (A-F13-134). |
| CMP-CORE-ACC-TECHLOG | TechLogStore | core | Data | Store (Room) | app.livedirector.core.techlog | F01 / F13 (EntitlementCache writes one line) | Not a new component: defined by F01 in `registry_additions/AccountPrivacy.md`. Repeated only so that `check_sad` resolves the ID of this SAD (A-F13-201). |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | live-engine | Domain | Kotlin component (holds the rule index of the open session) | app.livedirector.live.precheck | F04 / F13 (consumer of `current`) | Not a new component: defined by F04 in `registry_additions/PreCheck.md`. Repeated only so that `check_sad` resolves the ID of this SAD. |

## Name notes (no new row)

The registry names of these rows contain spaces or a bracket, which the sequence tool does not accept in participant names. The SAD of F13 uses the class name that the SAD calls, keeping the Component ID of the registry:

- EXT-PLAY: "Google Play (Billing, RTDN)" is written GooglePlay.
- PLT-PLAYBILLING: "Play Billing Library BillingClient" is written BillingClient.
