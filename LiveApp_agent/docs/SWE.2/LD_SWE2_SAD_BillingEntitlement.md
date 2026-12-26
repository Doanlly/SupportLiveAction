Software Architectural Design

BillingEntitlement

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 5 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1.4: shared_ports.md v1.1<br>Section 2: align with the shared decisions A-SP-26, A-SP-31 and A-SP-33 (the Consumers column of the SP-13 rows lists only callers of module `ui`; the hosting signature of the sign-in gate and `countSaved` are shared ports SP-20 and SP-19) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | 2026-12-21 PROP-02 and review fixes<br>Section 1: shared_ports.md v1.2; scope and boundary (inbound edges of S13, no `SyncEngine` call of `refresh`)<br>Section 2: `LiveStateHolder` provides `LiveActivityGate.isLive` (A-SP-48); `awaitLoaded` and the loaded gate (A-SP-51); quota in quarter-turn units (A-SP-52); `NavTarget` and `ReturnTargetStore` for the sign-in gate (A-SP-53, A-SP-60); ports owned by `PurchaseCoordinator`; reversed Source and Target of four Repository Dependency rows; one rule for Pro; row choice of `subscriptions` and `usage_quotas`; Play product ids in `BillingConfig`; error path of the encrypted cache<br>Section 3: one serialization rule, read-failure branches, purchase lifecycle, 3 retries of the verification, clock rule of the cache, pending downgrade when online, cache and clock steps | Apply PROP-02 (A-SP-48..64) and the findings of the static and dynamic review of 2026-12-17; decisions A-F13-200..A-F13-221 | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Sections 2 and 3: the AI usage is read from `ai_usage.units` as stored (no x 4) and an earlier period counts as 0 used; `RuleIndexHolder` replaces the class `SetupViewModel` as consumer of the plan; `Plan` is declared in `app.livedirector.matcher.model` | Cross-SAD reconciliation (A-SP-65, A-SP-66) | AI agent (SWE.2) | Owner | - |

# Table of Contents

- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms, and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Overview](#15-overview)
- [2 Static Architecture](#2-static-architecture)
  - [2.1 Component Model](#21-component-model)
  - [2.2 Component Descriptions](#22-component-descriptions)
    - [2.2.1 MAIN Components](#221-main-components)
    - [2.2.2 RELATED Components](#222-related-components)
  - [2.3 Component Relationships](#23-component-relationships)
  - [2.4 Interface Definition](#24-interface-definition)
    - [2.4.1 Data Types & Contracts](#241-data-types--contracts)
    - [2.4.2 SWE.1 Interface Traceability](#242-swe1-interface-traceability)
- [3 Dynamic Architecture](#3-dynamic-architecture)
  - [3.1 Scenario Realization](#31-scenario-realization)
    - [3.1.1 Initialization](#311-initialization)
    - [3.1.2 PlayBilling – Purchase Pro Subscription](#312-playbilling--purchase-pro-subscription)
    - [3.1.3 PlayBilling – Verify Purchase and Activate Pro](#313-playbilling--verify-purchase-and-activate-pro)
    - [3.1.4 PlayBilling – Apply Subscription Changes from RTDN](#314-playbilling--apply-subscription-changes-from-rtdn)
    - [3.1.5 Quota – Resolve Entitlement](#315-quota--resolve-entitlement)
    - [3.1.6 Quota – Show Plan Benefits and Limits](#316-quota--show-plan-benefits-and-limits)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction

## 1.1 Purpose
This SAD defines the architecture of the function BillingEntitlement (F13) of the Android app "Trợ lý Đạo diễn Livestream" (project code LD). It realizes `LD_SWE1_BillingEntitlement_SRS.md` (FR-PAY-001, FR-PAY-002, FR-PAY-003, BR-003, C-2): purchase of the Pro monthly and yearly plans through Google Play Billing only, verification of the purchase on the server, the entitlement Free or Pro with an encrypted cache of at most 7 days, and screen S13 with the benefits table.

The architecture follows these rules:
- C-2: the only payment entry is `BillingClient`; the prices come from `ProductDetails` (parameters `PRICE_X1` for Pro monthly and `PRICE_X2` for Pro yearly), so no price amount is written in the code (PD-01); there is no web channel (PD-03).
- Pro is granted only after the server confirms the purchase token; the purchase is acknowledged after that (SRS Q2, A-F13-119). A guest is always Free, reads nothing from the server and sees the sign-in gate when a purchase button is tapped.
- The plan is never lowered while a session is LIVE; the downgrade is applied when the session leaves LIVE (`LiveActivityGate`, provider `LiveStateHolder`, A-SP-02, A-SP-48). The live path itself needs no network.
- No secret is stored in the APK: the Google Play check happens in the Edge Functions with server-side credentials (C-1 is not touched by this function).

## 1.2 Scope
The SAD covers 5 usecases and 26 scenarios: `LD_PlayBilling_UC_001` (purchase, 7 scenarios), `LD_PlayBilling_UC_002` (verify and activate Pro, 3), `LD_PlayBilling_UC_003` (RTDN, 4), `LD_Quota_UC_001` (resolve the entitlement, 9) and `LD_Quota_UC_002` (benefits and limits on S13, 3). Target modules: `billing` (and `ui` for S13 and the notice host), the Edge Functions `verify-purchase` and `rtdn-webhook` and the Postgres tables of the subscription. Screen: S13 `plan`; the Google Play products are `ld_pro_monthly` and `ld_pro_yearly` (A-F13-208).

Components in scope (MAIN): PlanScreen, EntitlementNoticeHost, PlanViewModel, EntitlementNoticeViewModel, PurchaseCoordinator, QuotaService, EntitlementRepository, PlayBillingAdapter, BillingApiClient, EntitlementCache. EntitlementRepository and QuotaService own the shared port SP-13; the Edge Function contracts of `verify-purchase` and `rtdn-webhook` are defined in section 2.4.1.

Boundary with other functions:
- AccountPrivacy (F01) owns `AuthRepository`, the sign-in gate and the sign-out flow; BillingEntitlement reads `authState` and the JWT only, and `SignOutService` and `DeleteAccountService` call `clearCache()`.
- SessionSetup (F02), LiveSessionLifecycle (F10), LiveDirectorClock (F09) and the other functions enforce their own BR-003 limit and read the plan only through SP-13; ScriptAI (F03) enforces the AI quota on the server and F13 only displays the usage. The callers of `canSaveScript` and `canGenerateAi` (`ScriptEditor`, `SessionDuplicator`, `AiScriptGenerator`) and of `clearCache` (`SignOutService`, `DeleteAccountService`) are classes of module `ui`; no `core` or `sync` class calls `billing` (A-SP-26, A-F13-134).
- The sign-in gate dialog belongs to F01 and the route `plan` belongs to the navigation graph; F13 hosts the dialog on S13 and remembers `NavTarget("plan", null)` before it does (A-SP-60). The inbound edges of S13 belong to the other functions (A-SP-53, A-F13-210): the row "Gói của tôi" of S12 (F14); the action "Nâng cấp" of the snackbar `free_limit_reached` and of the out-of-quota dialog (F02, F03; never during LIVE); the sign-in gate of a guest.
- `SyncEngine` (F01) does not call `EntitlementRepository.refresh()`; the refresh triggers are listed in A-F13-206.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Entitlement | Free or Pro; decides the limits of BR-003; the value `Entitlement(plan, expiresAtMs, verifiedAtMs, isPro)` of SP-13 |
| 2 | PRICE_X1 / PRICE_X2 | Parameters for the Pro monthly and Pro yearly price; the amount is never in the code, the label is the `formattedPrice` of `ProductDetails` |
| 3 | ProductDetails | Product information of Google Play Billing, the only source of the displayed price |
| 4 | Purchase token | Code issued by Google Play for a purchase; sent to `verify-purchase` |
| 5 | RTDN | Real-time Developer Notifications of Google Play, pushed to `rtdn-webhook` |
| 6 | Entitlement cache | Encrypted copy of plan, `expires_at` and `verified_at` of the signed-in account; valid up to 7 days from `verified_at` |
| 7 | Account key | Obfuscated account id that binds a purchase to the account that bought it (A-F13-118) |
| 8 | Pending downgrade | A lower plan that is computed while a session is live and applied after the session leaves live |
| 9 | Acknowledge | Confirmation to Google Play that the purchase was granted; an unacknowledged purchase is refunded by Google after 3 days |
| 10 | Sign-in gate | Dialog `Cần đăng nhập để dùng tính năng này` with `Đăng nhập` and `Để sau` (F01) |
| 11 | RLS | PostgreSQL row-level security; a user reads only the own subscription and usage rows |
| 12 | Live flag | `LiveActivityGate.isLive`, provided by `LiveStateHolder`: true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK |
| 13 | SP-nn | Shared port nn of `shared_ports.md`, with a frozen signature |
| 14 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 15 | Quarter-turn unit | Unit of the AI quota: 1 turn = 4 units (a regenerated block costs 1 unit); `QuotaDecision.remaining`, `UsageSummary` and `AiLimit` use units, S13 divides by 4 (A-SP-52, A-F13-203) |
| 16 | Refresh epoch | Counter that `EntitlementRepository` raises at `applyVerified`, sign-in change and sign-out; an answer that started before the last raise is dropped (A-F13-209) |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-PAY-001..003, BR-003, C-2, section 7.1) |
| 2 | LD_SWE1_BillingEntitlement_SRS.md | 0.2 | SWE.1 requirements of this function: 5 usecases, 26 scenarios |
| 3 | BillingEntitlement_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited as QA SWE.1 A-F13-nnn |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types (PROP-02, A-SP-48..64) |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | BillingEntitlement_QA_Log.md | - | SWE.2 assumptions (A-F13-nnn) and open questions of this SAD |
| 7 | Google Play Billing Library, Google Play Developer API (subscriptions), Real-time developer notifications | - | Purchase flow, server verification, RTDN (not verified in this SAD, A-F13-127) |
| 8 | Supabase documentation: Edge Functions, Row Level Security | - | Server side of the contracts (not verified in this SAD, A-F13-127) |
| 9 | Android Developers: Kotlin coroutines, SharedPreferences, Jetpack Security | - | Dispatchers, StateFlow, encrypted storage |

## 1.5 Overview
Section 2 describes the static architecture: 10 MAIN components, the related platform, backend and external components, the relationships and the interfaces with their data types and the two Edge Function contracts. Section 3 describes the dynamic architecture: the initialization, one matrix and one T-SEQ for each of the 26 scenarios, the modes, the concurrency model and the resource usage. Decisions are recorded in `BillingEntitlement_QA_Log.md` as A-F13-101 and following.

# 2 Static Architecture

## 2.1 Component Model

#### Component Model: CM-BillingEntitlement-01 — Purchase, verification and entitlement of the Pro plan

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-PLAN | PlanScreen | UI | Compose Screen (S13 plan) | Hiển thị S13 Nâng cấp Pro: bảng quyền lợi, giá, gói hiện tại, lượng dùng AI, hai nút mua; nhớ NavTarget("plan") rồi nhúng cổng đăng nhập cho khách | CMP-UI-PLANVM, CMP-UI-ACC-GATE, CMP-CORE-RTS |
| CMP-UI-BIL-NOTICE | EntitlementNoticeHost | UI | Compose host (app root) | Hiển thị thông báo toàn app khi không xác minh được quyền lợi Pro, trên mọi màn hình | CMP-UI-BIL-NOTICEVM |
| CMP-UI-ACC-GATE | SignInGateDialog | UI | Compose Dialog | Cổng đăng nhập của F01 với nút Đăng nhập và Để sau, do S13 nhúng cho khách | — |
| CMP-UI-PLANVM | PlanViewModel | Presentation | Hilt ViewModel | Dựng UiState của S13 từ gói hiện tại, bảng quyền lợi, giá, lượng dùng và tiến trình mua; nhận thao tác mua; xóa trạng thái cuối của lần mua sau khi báo một lần | CMP-BILL-ENT, CMP-BILL-QUOTA, CMP-BILL-BIL-PURCHASE, CMP-CORE-AUTH |
| CMP-UI-BIL-NOTICEVM | EntitlementNoticeViewModel | Presentation | Hilt ViewModel | Chuyển thông báo quyền lợi của repository thành UiEffect một lần cho host | CMP-BILL-ENT |
| CMP-BILL-QUOTA | QuotaService | Domain | Kotlin component (pure) | Quy tắc thuần: Free hay Pro theo máy chủ hoặc bộ nhớ đệm 7 ngày, hạn mức BR-003, bảng quyền lợi 6 dòng | — |
| CMP-BILL-BIL-PURCHASE | PurchaseCoordinator | Domain | Kotlin use case | Điều phối mua: kiểm tra đăng nhập, mở luồng mua, xác minh token với máy chủ (một hàng đợi, thử lại 3 lần), acknowledge; sở hữu hai cổng PlayBillingPort và VerifyPurchaseClient | CMP-BILL-PLAY, CMP-BILL-BIL-API, CMP-BILL-ENT, CMP-CORE-AUTH, CMP-CORE-NET, CMP-CORE-TIME, CMP-CORE-LSH |
| CMP-UI-ACC-SIGNOUT | SignOutService | Domain | Kotlin use case (F01) | Gọi xóa bộ nhớ đệm quyền lợi khi người dùng xác nhận đăng xuất (F01) | CMP-BILL-ENT |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine (F10) | Đọc gói hiện tại và giới hạn phút của phiên (EntitlementRepository.current, liveLimitMinutes); không còn là nhà cung cấp cờ isLive (A-SP-48) | CMP-BILL-ENT |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton; implements LiveStateReader, LiveStateWriter, LiveActivityGate | Giữ trạng thái phiên LIVE (chỉ LiveEngine ghi); cung cấp cờ isLive để không hạ quyền lợi và không thử lại xác minh khi còn LIVE (A-SP-48) | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Nguồn duy nhất của gói Free/Pro: đọc máy chủ, bộ nhớ đệm, hoãn hạ cấp khi LIVE, thông báo, lượng dùng; một Mutex và số lượt làm mới cho mọi bên ghi | CMP-BILL-QUOTA, CMP-BILL-BIL-CACHE, CMP-BILL-BIL-API, CMP-CORE-SCRIPT, CMP-CORE-AUTH, CMP-CORE-NET, CMP-CORE-LSH, CMP-CORE-TIME |
| CMP-BILL-PLAY | PlayBillingAdapter | Data | Adapter (PLT-PLAYBILLING) | Bọc BillingClient: kết nối, ProductDetails, mở luồng mua, kết quả mua, acknowledge, truy vấn mua chưa xác nhận | PLT-PLAYBILLING, CMP-CORE-DISP |
| CMP-BILL-BIL-API | BillingApiClient | Data | HTTPS client (Supabase) | Gọi verify-purchase và đọc subscriptions, ai_usage của chính người dùng bằng JWT | CMP-EF-VERIFY, CMP-EF-BIL-DB, CMP-CORE-AUTH, CMP-CORE-DISP |
| CMP-BILL-BIL-CACHE | EntitlementCache | Data | Encrypted key-value store | Lưu và đọc gói, verified_at, expires_at đã mã hóa trên máy; xóa khi đăng xuất; không bao giờ ném lỗi ra ngoài | PLT-ENCPREFS, CMP-CORE-DISP, CMP-CORE-ACC-TECHLOG |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth + Credential Manager); guest mode | Cho biết khách hay đã đăng nhập và cấp JWT (F01) | — |
| CMP-CORE-RTS | ReturnTargetStore | Core | Singleton holder (RAM) | Giữ NavTarget để quay lại S13 sau khi khách đăng nhập (F01) | — |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Đếm kịch bản đã lưu của chủ sở hữu cho giới hạn Free (F02) | — |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) | Nhận một dòng nhật ký kỹ thuật khi kho mã hóa lỗi (F01) | — |
| CMP-CORE-NET | NetworkMonitor | Data | Adapter (PLT-CONN) | Cho biết thiết bị có mạng hay không | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cung cấp giờ hiện tại theo đồng hồ thiết bị | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cung cấp các dispatcher main, io, default | — |
| CMP-APP-INIT | AppStartInitializer | Core | Application start task (module app) | Chờ awaitLoaded của kho quyền lợi (và bốn kho khác) tối đa 2 giây rồi mở AppStartGate (F01, A-SP-51) | CMP-BILL-ENT |
| PLT-PLAYBILLING | BillingClient | Platform | Library API (Play Billing) | Kết nối Google Play, ProductDetails, luồng mua, acknowledge, truy vấn mua | — |
| PLT-ENCPREFS | EncryptedSharedPreferences | Platform | Library API (androidx.security.crypto) | Lưu cặp khóa-giá trị đã mã hóa trong bộ nhớ riêng của app | — |
| CMP-EF-VERIFY | verify-purchase | Backend | Supabase Edge Function | Kiểm JWT, hỏi Google Play về purchase token, ghi subscriptions, trả gói và hạn | EXT-PLAY, CMP-EF-BIL-DB |
| CMP-EF-RTDN | rtdn-webhook | Backend | Supabase Edge Function | Nhận RTDN, xác thực người gửi, hỏi lại Google Play và cập nhật subscriptions | EXT-PLAY, CMP-EF-BIL-DB |
| CMP-EF-BIL-DB | SubscriptionDb | Backend | Postgres tables and RLS | Bảng subscriptions và nhật ký kỹ thuật, đọc bảng ai_usage của F03; RLS chỉ cho đọc dòng của chính người dùng | — |
| EXT-PLAY | GooglePlay | External | External System (Play Billing, Developer API, RTDN) | Cấp ProductDetails và kết quả mua, trả trạng thái đăng ký cho server, đẩy RTDN | — |

#### Component Relationships: CM-BillingEntitlement-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | PlanScreen | PlanViewModel | PlanViewModel.onEvent, PlanViewModel.uiState, PlanViewModel.effects | sync | Gửi thao tác, thu UiState và UiEffect của S13 |
| R-02 | PlanScreen | SignInGateDialog | SignInGateDialog.host | sync | Nhúng cổng đăng nhập khi khách chạm nút mua |
| R-03 | EntitlementNoticeHost | EntitlementNoticeViewModel | EntitlementNoticeViewModel.effects | sync | Thu thông báo quyền lợi một lần |
| R-04 | EntitlementRepository | PlanViewModel | EntitlementRepository.current | event | StateFlow gói hiện tại |
| R-05 | PlanViewModel | EntitlementRepository | EntitlementRepository.refresh, EntitlementRepository.usage | sync | Làm mới gói và đọc lượng dùng khi mở S13 |
| R-06 | PlanViewModel | QuotaService | QuotaService.benefits | sync | Lấy bảng quyền lợi 6 dòng |
| R-07 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans, PurchaseCoordinator.beginPurchase, PurchaseCoordinator.clearTerminal | sync | Lấy giá từ ProductDetails, bắt đầu mua và xóa trạng thái cuối (REJECTED, FAILED, VERIFY_FAILED) sau khi đã báo một lần |
| R-08 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress | event | StateFlow tiến trình mua và xác minh |
| R-09 | AuthRepository | PlanViewModel | AuthRepository.authState | event | StateFlow khách hay đã đăng nhập |
| R-10 | EntitlementRepository | EntitlementNoticeViewModel | EntitlementRepository.notices | event | Luồng thông báo không xác minh được quyền lợi |
| R-11 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.productDetails, PlayBillingAdapter.launchPurchase, PlayBillingAdapter.acknowledge, PlayBillingAdapter.unacknowledged | sync | Qua cổng PlayBillingPort do PurchaseCoordinator sở hữu (A-F13-202): lấy giá, mở luồng mua, acknowledge, tìm mua chưa xác nhận |
| R-12 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates | event | Flow kết quả mua của Google Play |
| R-13 | PurchaseCoordinator | BillingApiClient | BillingApiClient.verifyPurchase | sync | Qua cổng VerifyPurchaseClient do PurchaseCoordinator sở hữu (A-F13-202): gửi purchase token lên verify-purchase |
| R-14 | PurchaseCoordinator | EntitlementRepository | EntitlementRepository.applyVerified | sync | Ghi kết quả máy chủ xác nhận và công bố Pro |
| R-15 | AuthRepository | PurchaseCoordinator | AuthRepository.authState | event | StateFlow khách hay đã đăng nhập |
| R-16 | NetworkMonitor | PurchaseCoordinator | NetworkMonitor.isOnline | event | StateFlow mạng để thử lại khi mạng trở lại |
| R-17 | PurchaseCoordinator | TimeSource | TimeSource.nowMs | sync | Đóng dấu lần gửi để giữ tối đa 10 yêu cầu mỗi phút |
| R-18 | EntitlementRepository | QuotaService | QuotaService.resolveGuest, QuotaService.resolveFromServer, QuotaService.resolveFromCache, QuotaService.decideSave, QuotaService.decideAi, QuotaService.liveLimitMinutes, QuotaService.aiLimit | sync | Áp quy tắc thuần để chọn gói và quyết định hạn mức |
| R-19 | EntitlementRepository | EntitlementCache | EntitlementCache.read, EntitlementCache.write, EntitlementCache.markExpired, EntitlementCache.clear, EntitlementCache.clearAll | sync | Đọc, ghi, đánh dấu hết hạn và xóa bộ nhớ đệm |
| R-20 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription, BillingApiClient.readUsage | sync | Đọc subscriptions và ai_usage của chính người dùng |
| R-21 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved | sync | Đếm kịch bản đã lưu cho giới hạn Free |
| R-22 | AuthRepository | EntitlementRepository | AuthRepository.authState | event | StateFlow khách hay đã đăng nhập |
| R-23 | NetworkMonitor | EntitlementRepository | NetworkMonitor.isOnline | event | StateFlow mạng để làm mới khi mạng trở lại |
| R-24 | LiveStateHolder | EntitlementRepository | LiveActivityGate.isLive | event | StateFlow cờ LIVE để hoãn hạ cấp (A-SP-48) |
| R-25 | EntitlementRepository | TimeSource | TimeSource.nowMs, TimeSource.elapsedNanos | sync | Đọc giờ treo tường và đồng hồ đơn điệu để tính tuổi bộ nhớ đệm |
| R-26 | EntitlementRepository | RuleIndexHolder | EntitlementRepository.current | event | Gói hiện tại |
| R-27 | EntitlementRepository | SettingsViewModel | EntitlementRepository.current | event | Gói hiện tại cho mục tài khoản |
| R-28 | EntitlementRepository | PanicController | EntitlementRepository.current | event | Gói hiện tại cho panic tự soạn của Pro |
| R-29 | LiveEngine | EntitlementRepository | EntitlementRepository.current, EntitlementRepository.liveLimitMinutes | sync | Gói hiện tại và giới hạn phút mỗi phiên |
| R-30 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi, EntitlementRepository.canSaveScript | sync | Hỏi giới hạn lưu và hạn mức AI (đơn vị 1/4 lượt) trước khi gọi generate-script (F03, A-SP-26) |
| R-31 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript | sync | Hỏi giới hạn Free trước khi lưu kịch bản (F02, A-SP-26) |
| R-32 | LiveStateHolder | PurchaseCoordinator | LiveActivityGate.isLive | event | StateFlow cờ LIVE: thử lại xác minh chỉ chạy khi không LIVE (A-F13-204) |
| R-33 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache | sync | Xóa bộ nhớ đệm quyền lợi khi đăng xuất |
| R-34 | BillingApiClient | AuthRepository | AuthRepository.accessToken | sync | Lấy JWT để gọi verify-purchase và đọc bảng của chính mình |
| R-35 | BillingApiClient | AppDispatchers | AppDispatchers.io | sync | Chạy HTTPS trên IO |
| R-36 | BillingApiClient | verify-purchase | VerifyPurchaseFunction.invoke | sync | Gọi Edge Function xác minh với JWT |
| R-37 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription, SubscriptionDb.readOwnUsage | sync | Đọc dòng của chính người dùng qua RLS |
| R-38 | PlayBillingAdapter | BillingClient | BillingClient.startConnection, BillingClient.queryProductDetailsAsync, BillingClient.launchBillingFlow, BillingClient.acknowledgePurchase, BillingClient.queryPurchasesAsync | sync | Gọi Play Billing Library |
| R-39 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated | async | Play trả kết quả mua qua listener |
| R-40 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io | sync | Chạy cầu nối callback trên IO |
| R-41 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString, EncryptedSharedPreferences.putString, EncryptedSharedPreferences.remove | sync | Đọc, ghi, xóa giá trị mã hóa |
| R-42 | EntitlementCache | AppDispatchers | AppDispatchers.io | sync | Chạy I/O mã hóa trên IO |
| R-43 | verify-purchase | GooglePlay | GooglePlay.getSubscription | sync | Hỏi trạng thái đăng ký của purchase token |
| R-44 | verify-purchase | SubscriptionDb | SubscriptionDb.findByToken, SubscriptionDb.upsertSubscription | sync | Kiểm token đã gắn tài khoản khác và ghi đăng ký |
| R-45 | GooglePlay | rtdn-webhook | RtdnWebhookFunction.invoke | sync | Google đẩy thông báo RTDN |
| R-46 | rtdn-webhook | GooglePlay | GooglePlay.getSubscription | sync | Hỏi lại trạng thái hiện tại từ Google Play |
| R-47 | rtdn-webhook | SubscriptionDb | SubscriptionDb.findByToken, SubscriptionDb.upsertSubscription, SubscriptionDb.logRejected | sync | Cập nhật subscriptions hoặc ghi nhật ký khi từ chối |
| R-48 | SessionDuplicator | EntitlementRepository | EntitlementRepository.canSaveScript | sync | Hỏi giới hạn Free trước khi chép kịch bản khi nhân bản phiên (F02, A-SP-26) |
| R-49 | DeleteAccountService | EntitlementRepository | EntitlementRepository.clearCache | sync | Xóa bộ nhớ đệm quyền lợi khi người dùng xóa tài khoản (F01, A-SP-26) |
| R-50 | PlanScreen | ReturnTargetStore | ReturnTargetStore.remember | sync | Nhớ NavTarget("plan", null) trước khi hiện cổng đăng nhập cho khách (A-SP-60) |
| R-51 | EntitlementCache | TechLogStore | TechLogStore.append | sync | Ghi một dòng nhật ký kỹ thuật khi kho mã hóa không tạo hoặc không giải mã được (A-F13-201) |
| R-52 | EntitlementRepository | AuthRepository | AuthRepository.awaitLoaded | sync | Chờ đọc xong phiên đăng nhập trước lần giải quyết đầu (A-SP-51) |
| R-53 | PurchaseCoordinator | AuthRepository | AuthRepository.awaitLoaded | sync | Chờ đọc xong phiên đăng nhập trước khi nối lại xác minh (A-SP-51) |
| R-54 | AppStartInitializer | EntitlementRepository | EntitlementRepository.awaitLoaded | sync | Chờ lần giải quyết đầu xong, tối đa 2 giây theo cổng khởi động (A-SP-51) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 PlanScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PLAN |
| Layer | UI |
| Type | Compose Screen (S13 plan) |
| Package | app.livedirector.ui.plan |

**Description:** Compose screen S13 `Nâng cấp Pro` (route `plan`). It shows the benefits table, the prices returned by Google Play, the current plan marker, the AI usage line and two purchase buttons, and it hosts the sign-in gate of F01 when a guest taps a purchase button. The route `plan` has three inbound edges that belong to other functions (A-SP-53, A-F13-210): the row "Gói của tôi" of S12 (F14), the action "Nâng cấp" of the snackbar `free_limit_reached` and of the out-of-quota dialog (F02, F03; never during LIVE), and the sign-in gate of a guest; the screen needs no argument.

**Responsibilities:**
- Render `PlanUiState` (benefits table, price labels, plan marker, usage line, messages, button state) and collect `UiEffect`
- Send `PlanUiEvent` (screen opened, plan chosen, gate dismissed or signed in), show the one-shot snackbar of a purchase result and pass the screen as `BillingHost` for the purchase flow
- For a guest call `ReturnTargetStore.remember(NavTarget("plan", null))` and host `SignInGateDialog` over the screen (its visibility comes from `PlanUiState.showSignInGate`, A-SP-63); show no payment entry other than the two Google Play buttons

**Required Permissions:** N/A

---

#### 2.2.1.2 EntitlementNoticeHost

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-BIL-NOTICE |
| Layer | UI |
| Type | Compose host (app root) |
| Package | app.livedirector.ui.billing |

**Description:** Compose host placed at the app root next to `AppNavHost`. It shows the one-time notice that the Pro entitlement could not be verified over whichever screen is displayed, without interrupting a LIVE session screen.

**Responsibilities:**
- Collect `NoticeUiEffect` from `EntitlementNoticeViewModel`
- Show one notice for each effect and dismiss it on the user action or after the display time

**Required Permissions:** N/A

---

#### 2.2.1.3 PlanViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-PLANVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.plan |

**Description:** Hilt ViewModel of S13. It combines the current plan, the sign-in state, the prices, the purchase progress and the AI usage into one `PlanUiState`, and turns a purchase tap into `PurchaseCoordinator.beginPurchase`.

**Responsibilities:**
- Build `PlanUiState` from `current()`, `authState()`, `progress()`, the benefits table and the usage of the period (units divided by 4 for the display; no usage line for a guest, offline or when the usage read failed)
- Handle `PlanUiEvent`: refresh the plan and read the usage on open, start a purchase, show or hide the sign-in gate
- Map the progress to message keys: PENDING and the unavailable state stay in `PlanUiState`; REJECTED, FAILED and VERIFY_FAILED become one `ShowSnackbar` effect followed by `PurchaseCoordinator.clearTerminal()`; `buyEnabled` is false while the progress is LAUNCHED, VERIFYING or PENDING; never hold a price amount of its own

**Required Permissions:** N/A

---

#### 2.2.1.4 EntitlementNoticeViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-BIL-NOTICEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.billing |

**Description:** Hilt ViewModel of the app-root notice host. It has no state of its own: it forwards each `EntitlementNotice` of the repository as a one-shot `NoticeUiEffect`.

**Responsibilities:**
- Collect `EntitlementRepository.notices()` for the lifetime of the app
- Emit one `NoticeUiEffect.ShowNotice(messageKey)` per notice through a buffered channel

**Required Permissions:** N/A

---

#### 2.2.1.5 PurchaseCoordinator

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-BIL-PURCHASE |
| Layer | Domain |
| Type | Kotlin use case |
| Package | app.livedirector.billing.purchase |

**Description:** Use case that owns the purchase and verification flow. It never grants Pro by itself: the entitlement changes only after the server confirms the purchase token (SRS Q2), then the purchase is acknowledged to Google Play. It owns two ports in package `app.livedirector.billing.purchase` that the Data classes implement (A-F13-202): `PlayBillingPort` (product details, launch, purchase updates, acknowledge, unacknowledged) is implemented by `PlayBillingAdapter` and `VerifyPurchaseClient` (verify) by `BillingApiClient`; the call rows of this SAD name the implementing class.

**Responsibilities:**
- Start a purchase: reject a guest (sign-in required), return BUSY while a flow or a verification is running, check the product details, open the Google Play flow bound to the account
- Verify a completed purchase with `verify-purchase`, apply the confirmed subscription, then acknowledge; map reject, error and cancel to `PurchaseProgress`; every source (resume at start, network return, purchase updates, a new purchase) feeds one queue with a single consumer, keyed by `purchaseToken` (A-F13-209)
- Resume pending verification at app start and when the network returns, only while the live flag is false (it runs again when the session leaves LIVE), at most 10 requests per minute; retries after 30 s, 5 min and the next app start, then VERIFY_FAILED (A-F13-204, A-F13-216); stop when the user signs out

**Required Permissions:** N/A

---

#### 2.2.1.6 QuotaService

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-QUOTA |
| Layer | Domain |
| Type | Kotlin component (pure) |
| Package | app.livedirector.billing.quota |

**Description:** Pure Kotlin rules of the plan. It decides Free or Pro from the server record or from the cache (7 days from `verified_at`, inclusive, measured with the monotonic clock and a 5-minute backwards-clock rule), returns the BR-003 limits and the six benefit rows, and has no Android or I/O dependency.

**Responsibilities:**
- Resolve the plan: guest is Free; a server record with status active or canceled and `expires_at` after now is Pro; cache is Pro up to exactly 604,800 s old by the monotonic clock and expired when the wall clock is more than 5 minutes behind the stored mark (A-F13-205, A-F13-217)
- Decide the script save limit (Free 3), the AI limit in quarter-turn units (Free 12 per week, Pro 400 per month, 4 units = 1 turn, values in `BillingConfig`) and the session limit (Free 30 minutes, Pro none)
- Provide the six rows of the benefits table verbatim

**Required Permissions:** N/A

---

#### 2.2.1.7 EntitlementRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-ENT |
| Layer | Data |
| Type | Repository (cache + Supabase) |
| Package | app.livedirector.billing.entitlement |

**Description:** Owner of SP-13. It keeps the current entitlement as a StateFlow, resolves it at start and at every sign-in change, refreshes it from the server when online and not live, falls back to the 7-day encrypted cache offline, and never lowers the plan while a session is live. It injects `LiveStateHolder` through `LiveActivityGate`, never `LiveEngine` (A-SP-48), so the injection graph has no cycle.

**Responsibilities:**
- Serve `current`, `canSaveScript`, `canGenerateAi`, `liveLimitMinutes`, `refresh`, `clearCache` and `awaitLoaded` (SP-13) and `usage`; `awaitLoaded` returns after the first resolution, and the suspend decisions wait for it (A-SP-51)
- A usage value of an earlier period, read or kept, counts as 0 used (the Free week starts on Monday 00:00 UTC+7, the Pro month is the calendar month UTC+7; A-F13-222)
- Resolve on every `authState`, `isOnline` and `isLive` change; write the cache after each server read and remove it for Free; one `Mutex` and a refresh epoch serialize every writer of `current` and of the cache, and a failed server read keeps the plan and the cache (A-F13-209, A-F13-211)
- Hold a downgrade as pending while `isLive` is true; when the session leaves live read the server first if online (an active or canceled subscription cancels the downgrade) or apply it at once if offline; emit one notice when Pro could not be verified (A-F13-213)

**Required Permissions:** N/A

---

#### 2.2.1.8 PlayBillingAdapter

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-PLAY |
| Layer | Data |
| Type | Adapter (PLT-PLAYBILLING) |
| Package | app.livedirector.billing.play |

**Description:** Data adapter over the Play Billing Library (`BillingClient`). It turns the callback API into suspend functions and flows, and it is the only place that touches `BillingClient` (C-2).

**Responsibilities:**
- Connect on demand and return the `ProductDetails` of `ld_pro_monthly` (base plan `monthly`) and `ld_pro_yearly` (base plan `yearly`) with the formatted prices and the offer token (A-F13-208)
- Launch the purchase flow bound to the account key and publish `PurchaseEvent` (purchased, canceled, error); return UNAVAILABLE and clear the in-flight flag when `launchBillingFlow` is not OK, and clear it on every purchase result (A-F13-212)
- Acknowledge a purchase and list purchases that are not yet acknowledged

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| com.android.vending.BILLING | Android (normal, merged by the Play Billing Library) | Connect to the Google Play billing service of the device |

---

#### 2.2.1.9 BillingApiClient

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-BIL-API |
| Layer | Data |
| Type | HTTPS client (Supabase) |
| Package | app.livedirector.billing.api |

**Description:** HTTPS client of the server side of billing. It sends the purchase token to `verify-purchase` and reads the own `subscriptions` and `ai_usage` rows, always with the user JWT, and maps every failure to a typed error.

**Responsibilities:**
- Call `verify-purchase` with the token, product and account key; map rejection and transient errors to different failures
- Read the own subscription row (status active or canceled, latest `expires_at`) and the own usage row of the requested period through RLS with the JWT of `AuthRepository.accessToken`; a failed read is a failure, never null; `ai_usage.units` are taken as stored, in quarter-turn units, not multiplied (A-SP-65, A-F13-207, A-F13-211)
- Run on the IO dispatcher and keep no state

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android (normal) | Send HTTPS requests to the Edge Function and the Supabase REST API |

---

#### 2.2.1.10 EntitlementCache

| Item | Value |
| --- | --- |
| Component ID | CMP-BILL-BIL-CACHE |
| Layer | Data |
| Type | Encrypted key-value store |
| Package | app.livedirector.billing.cache |

**Description:** Encrypted on-device copy of the entitlement of the signed-in account: plan, `expires_at`, `verified_at` and an expired flag. The key is the account id, so the cache of one account is never used by another. No failure leaves the class (A-F13-201): the file is excluded from Auto Backup and is deleted and created again when it cannot be opened.

**Responsibilities:**
- Read, write and mark expired the entry of an account in `EncryptedSharedPreferences`; when the store cannot be created or the entry cannot be decrypted the entry (or the file) is deleted, `read` returns null and one technical log line is written; a failed write is swallowed the same way
- Remove the entry of one account (Free) or every entry (sign-out, SP-13 `clearCache`)

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in BillingEntitlement function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | SignInGateDialog | CMP-UI-ACC-GATE | UI | Sign-in gate of F01 (`Cần đăng nhập để dùng tính năng này`, buttons `Đăng nhập` and `Để sau`) that S13 hosts for a guest through `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)` (SP-20, A-SP-60); after the sign-in the app returns to S13 through the `NavTarget` kept in `ReturnTargetStore` | LD_PlayBilling_UC_001: sign-in gate for a guest |
| 2 | SignOutService | CMP-UI-ACC-SIGNOUT | Domain | F01 use case that calls `EntitlementRepository.clearCache()` when the user confirms the sign-out | LD_Quota_UC_001: delete the entitlement cache at sign-out |
| 3 | LiveEngine | CMP-LIVE-ENGINE | Domain | Consumer of `current()` and `liveLimitMinutes()` (the session limit of the plan); it no longer provides the live flag, which `LiveStateHolder` provides (A-SP-48); appears in no sequence of this SAD | LD_Quota_UC_001: provide the plan to other functions |
| 4 | AuthRepository | CMP-CORE-AUTH | Data | Gives `authState` (guest, signed in), `awaitLoaded` and the JWT of the signed-in user (SP-14, A-SP-51); the entitlement of a guest is always Free | LD_PlayBilling_UC_001: guest tap<br>LD_Quota_UC_001: guest, sign-in and sign-out |
| 5 | ScriptRepository | CMP-CORE-SCRIPT | Data | Counts the saved scripts of an owner for the Free limit of 3 (`countSaved`, SP-19); appears in no sequence of this SAD | LD_Quota_UC_002: benefits of the plan (limit table) |
| 6 | NetworkMonitor | CMP-CORE-NET | Data | Gives the online flag: refresh and verification are sent only when it is true | LD_PlayBilling_UC_002: retry when the network returns<br>LD_Quota_UC_001: offline cache |
| 7 | TimeSource | CMP-CORE-TIME | Core | Gives `nowMs` for the age of the cache, the `verified_at` stamp and the 10 requests per minute limit | LD_Quota_UC_001: 7-day rule<br>LD_PlayBilling_UC_002: request limit |
| 8 | AppDispatchers | CMP-CORE-DISP | Core | Gives IO for HTTPS, Play Billing callbacks and encrypted preference I/O | LD_PlayBilling_UC_001: all purchase scenarios<br>LD_Quota_UC_001: all refresh scenarios |
| 9 | RuleIndexHolder | CMP-LIVE-PRE-IDX | Domain | Consumer of `current()` (plan of the rules query, F04); appears in no sequence of this SAD | LD_Quota_UC_001: provide the plan to other functions |
| 10 | SettingsViewModel | CMP-UI-SETTINGSVM | Presentation | Consumer of `current()` for the plan shown in S12 (F14); its row "Gói của tôi" sends `Navigate("plan", null)` to S13 (F14, A-SP-53); appears in no sequence of this SAD | LD_Quota_UC_001: provide the plan to other functions |
| 11 | PanicController | CMP-LIVE-PANIC | Domain | Consumer of `current()`: custom panic is a Pro benefit (F09); appears in no sequence of this SAD | LD_Quota_UC_001: provide the plan to other functions |
| 12 | AiScriptGenerator | CMP-UI-AIG-GENERATOR | Domain | Consumer of `canSaveScript` and `canGenerateAi()` before `generate-script` (F03); it runs in module `ui`, so no `sync` class calls `billing` (A-SP-26); appears in no sequence of this SAD | LD_Quota_UC_002: AI usage of the period |
| 13 | ScriptEditor | CMP-UI-SES-SCREDIT | Domain | Consumer of `canSaveScript` before it stores a script (F02 write path); appears in no sequence of this SAD | LD_Quota_UC_002: limits of the plan |
| 14 | LiveStateHolder | CMP-CORE-LSH | Core | Holds the session phase (only `LiveEngine` writes it) and provides `LiveActivityGate.isLive` (true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK); EntitlementRepository never lowers the plan and PurchaseCoordinator never retries a verification while it is true (A-SP-48, A-F13-204) | LD_Quota_UC_001: keep the LIVE session running<br>LD_PlayBilling_UC_002: no retry while live |
| 15 | BillingClient | PLT-PLAYBILLING | Platform | Play Billing Library client: connection, product details, purchase flow, acknowledge and purchase query; library version not verified (A-F13-109) | LD_PlayBilling_UC_001: purchase flow<br>LD_PlayBilling_UC_002: acknowledge |
| 16 | EncryptedSharedPreferences | PLT-ENCPREFS | Platform | Encrypted key-value storage required by SRS 5.4.1; support status of the library is not verified (A-F13-107) | LD_Quota_UC_001: cache read, write and delete |
| 17 | verify-purchase | CMP-EF-VERIFY | Backend | Edge Function that verifies a purchase token for the signed-in user and records the subscription (EF-CONTRACT A-F13-110) | LD_PlayBilling_UC_002: verify and reject |
| 18 | rtdn-webhook | CMP-EF-RTDN | Backend | Edge Function that receives RTDN, authenticates the sender and updates the subscription (EF-CONTRACT A-F13-111) | LD_PlayBilling_UC_003: renew, cancel, expire, reject |
| 19 | SubscriptionDb | CMP-EF-BIL-DB | Backend | Postgres tables `subscriptions` and the billing technical log, with RLS (A-F13-113), and the read of the table `ai_usage` of F03 (A-SP-65) | LD_PlayBilling_UC_002: record the subscription<br>LD_Quota_UC_001: read the own subscription<br>LD_Quota_UC_002: read the own usage |
| 20 | GooglePlay | EXT-PLAY | External | Google Play: Billing service on the device, Developer API for the server and Pub/Sub push of RTDN; endpoints are not verified (A-F13-112) | LD_PlayBilling_UC_001: product details and purchase flow<br>LD_PlayBilling_UC_003: RTDN |
| 21 | SessionDuplicator | CMP-UI-SES-DUP | Domain | Consumer of `canSaveScript` before it copies the script of a duplicated session (F02); appears in no sequence of this SAD | LD_Quota_UC_002: limits of the plan |
| 22 | DeleteAccountService | CMP-UI-ACC-DELETE | Domain | F01 use case that calls `EntitlementRepository.clearCache()` when the user deletes the account; appears in no sequence of this SAD | LD_Quota_UC_001: delete the entitlement cache |
| 23 | AppStartInitializer | CMP-APP-INIT | Core | Application start task (F01, module `app`): calls `EntitlementRepository.awaitLoaded()` with the other four stores and opens `AppStartGate` after 2 s at most (A-SP-51) | LD_BillingEntitlement_INIT: first resolution of the plan |
| 24 | ReturnTargetStore | CMP-CORE-RTS | Core | Holder of the `NavTarget` to return to after a sign-in (F01, SP-30); PlanScreen calls `remember` before it hosts the gate (A-SP-60) | LD_PlayBilling_UC_001: sign-in gate for a guest |
| 25 | TechLogStore | CMP-CORE-ACC-TECHLOG | Data | Technical log of F01 (SP-20, A-SP-32); EntitlementCache writes one line when the encrypted store fails (A-F13-201) | LD_Quota_UC_001: damaged cache entry |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | PlanScreen | PlanViewModel | Presentation Dependency | PlanScreen uses 3 interfaces of PlanViewModel, for example PlanViewModel.onEvent | UI to Presentation |
| 2 | PlanScreen | SignInGateDialog | Presentation Dependency | S13 hosts the sign-in gate of F01 for a guest (SP-20, A-SP-33) | UI to UI |
| 3 | EntitlementNoticeHost | EntitlementNoticeViewModel | Presentation Dependency | The app-root host collects the one-shot notice effects | UI to Presentation |
| 4 | EntitlementRepository | PlanViewModel | Flow Subscription | PlanViewModel observes the plan shown on S13 (SP-13) | Data to Presentation |
| 5 | PlanViewModel | EntitlementRepository | Repository Dependency | PlanViewModel refreshes the plan and reads the AI usage of the period | Presentation to Data |
| 6 | PlanViewModel | QuotaService | UseCase Dependency | PlanViewModel reads the six rows of the benefits table | Presentation to Domain |
| 7 | PlanViewModel | PurchaseCoordinator | UseCase Dependency | PlanViewModel asks for the prices, starts a purchase and clears the terminal state after one message | Presentation to Domain |
| 8 | PurchaseCoordinator | PlanViewModel | Flow Subscription | PlanViewModel observes the purchase progress for the S13 messages | Domain to Presentation |
| 9 | AuthRepository | PlanViewModel | Flow Subscription | PlanViewModel observes the sign-in state (guest: no usage line) | Data to Presentation (SP-14) |
| 10 | EntitlementRepository | EntitlementNoticeViewModel | Flow Subscription | The notice ViewModel observes entitlement notices | Data to Presentation |
| 11 | PurchaseCoordinator | PlayBillingAdapter | Repository Dependency | PurchaseCoordinator drives the Play Billing adapter through its own port PlayBillingPort (A-F13-202) | Domain to Data (port owned by the Domain) |
| 12 | PlayBillingAdapter | PurchaseCoordinator | Flow Subscription | PurchaseCoordinator observes purchase results (purchased, canceled, error) | Data to Domain |
| 13 | PurchaseCoordinator | BillingApiClient | Repository Dependency | PurchaseCoordinator asks the server to verify a token through its own port VerifyPurchaseClient (A-F13-202) | Domain to Data (port owned by the Domain) |
| 14 | PurchaseCoordinator | EntitlementRepository | Repository Dependency | PurchaseCoordinator hands the confirmed subscription to the repository | Domain to Data |
| 15 | AuthRepository | PurchaseCoordinator | Flow Subscription | PurchaseCoordinator blocks guests and stops retries at sign-out (SP-14) | Data to Domain |
| 16 | NetworkMonitor | PurchaseCoordinator | Flow Subscription | PurchaseCoordinator retries a pending verification when the network returns (SP-18) | Core service |
| 17 | PurchaseCoordinator | TimeSource | Service Dependency | PurchaseCoordinator keeps the 10 requests per minute limit | Domain to Core |
| 18 | EntitlementRepository | QuotaService | UseCase Dependency | EntitlementRepository delegates every plan rule to QuotaService (pure functions, no port; kept on purpose, A-F13-202) | Data to Domain (pure rules) |
| 19 | EntitlementRepository | EntitlementCache | Persistence Dependency | EntitlementRepository keeps the encrypted entitlement cache | Data to Data |
| 20 | EntitlementRepository | BillingApiClient | Service Dependency | EntitlementRepository reads the server state when online and not live | Data to Data |
| 21 | EntitlementRepository | ScriptRepository | Repository Dependency | canSaveScript counts the saved scripts of the owner (SP-19, A-SP-31) | Data to Data |
| 22 | AuthRepository | EntitlementRepository | Flow Subscription | EntitlementRepository resolves the plan again when the sign-in state changes (SP-14) | Data to Data |
| 23 | NetworkMonitor | EntitlementRepository | Flow Subscription | EntitlementRepository refreshes when the network returns and the session is not live (SP-18) | Core service |
| 24 | LiveStateHolder | EntitlementRepository | Flow Subscription | EntitlementRepository keeps the Pro limits while live and applies a pending downgrade when the session leaves live (SP-02, A-SP-48) | Core to Data |
| 25 | EntitlementRepository | TimeSource | Service Dependency | EntitlementRepository reads the device clock and the monotonic clock for the 7-day rule | Data to Core |
| 26 | EntitlementRepository | RuleIndexHolder | Flow Subscription | RuleIndexHolder reads the plan for the rules query (SP-13) | Data to Domain |
| 27 | EntitlementRepository | SettingsViewModel | Flow Subscription | SettingsViewModel shows the current plan (SP-13) | Data to Presentation |
| 28 | EntitlementRepository | PanicController | Flow Subscription | PanicController enables custom panic only for Pro (SP-13) | Data to Domain |
| 29 | LiveEngine | EntitlementRepository | Repository Dependency | LiveEngine reads the plan and the session limit of the plan (SP-13) | Domain to Data |
| 30 | AiScriptGenerator | EntitlementRepository | Repository Dependency | AiScriptGenerator asks the save limit and whether an AI script may be generated (SP-13, A-SP-26) | Domain to Data |
| 31 | ScriptEditor | EntitlementRepository | Repository Dependency | ScriptEditor asks the Free save limit before it stores a script (SP-13, A-SP-26) | Domain to Data |
| 32 | LiveStateHolder | PurchaseCoordinator | Flow Subscription | PurchaseCoordinator retries a pending verification only while the session is not live (SP-02, A-F13-204) | Core to Domain |
| 33 | SignOutService | EntitlementRepository | Repository Dependency | SignOutService deletes the cached entitlement at sign-out (SP-13, A-021) | Domain to Data |
| 34 | BillingApiClient | AuthRepository | Service Dependency | BillingApiClient sends the user JWT (SP-14) | Data to Data |
| 35 | BillingApiClient | AppDispatchers | Service Dependency | BillingApiClient moves the request to the IO dispatcher | Data to Core |
| 36 | BillingApiClient | verify-purchase | Backend Dependency | Client sends the purchase token with the user JWT | Data to Backend (EF-CONTRACT) |
| 37 | BillingApiClient | SubscriptionDb | Backend Dependency | Client reads its own rows with the user JWT (IF-SYNC) | Data to Backend |
| 38 | PlayBillingAdapter | BillingClient | Platform Dependency | Adapter wraps the callback API of the Play Billing Library | Data to Platform (ANDROID) |
| 39 | BillingClient | PlayBillingAdapter | Platform Callback | BillingClient reports the purchase result to the adapter listener | Platform to Data (ANDROID) |
| 40 | PlayBillingAdapter | AppDispatchers | Service Dependency | Adapter bridges callbacks off the Main thread | Data to Core |
| 41 | EntitlementCache | EncryptedSharedPreferences | Platform Dependency | Cache keeps one JSON entry per account in the encrypted preferences | Data to Platform (ANDROID) |
| 42 | EntitlementCache | AppDispatchers | Service Dependency | Cache moves blocking preference I/O to the IO dispatcher | Data to Core |
| 43 | verify-purchase | GooglePlay | External Dependency | The Edge Function queries Google Play for the token | Backend to External |
| 44 | verify-purchase | SubscriptionDb | Backend Dependency | The Edge Function writes subscriptions with the service-role key | Backend to Backend |
| 45 | GooglePlay | rtdn-webhook | External Callback | Pub/Sub push of a subscription notification | External to Backend (EF-CONTRACT) |
| 46 | rtdn-webhook | GooglePlay | External Dependency | The Edge Function re-queries Google Play instead of trusting the push body | Backend to External |
| 47 | rtdn-webhook | SubscriptionDb | Backend Dependency | The Edge Function updates one record or writes one technical log entry | Backend to Backend |
| 48 | SessionDuplicator | EntitlementRepository | Repository Dependency | SessionDuplicator asks the Free save limit before it copies the script (SP-13, A-SP-26) | Domain to Data |
| 49 | DeleteAccountService | EntitlementRepository | Repository Dependency | DeleteAccountService deletes the cached entitlement when the account is deleted (SP-13, A-SP-26) | Domain to Data |
| 50 | PlanScreen | ReturnTargetStore | Service Dependency | PlanScreen remembers NavTarget("plan", null) before the sign-in gate (SP-30, A-SP-60) | UI to Core |
| 51 | EntitlementCache | TechLogStore | Service Dependency | EntitlementCache writes one technical log line when the encrypted store fails (SP-20, A-F13-201) | Data to Data |
| 52 | EntitlementRepository | AuthRepository | Service Dependency | EntitlementRepository waits until the stored session is loaded before the first resolution (SP-14, A-SP-51) | Data to Data |
| 53 | PurchaseCoordinator | AuthRepository | Service Dependency | PurchaseCoordinator waits until the stored session is loaded before it resumes a verification (SP-14, A-SP-51) | Domain to Data |
| 54 | AppStartInitializer | EntitlementRepository | Repository Dependency | AppStartInitializer waits for the first resolution of the plan (SP-13, A-SP-51) | Core to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | RuleIndexHolder, SessionRulesLoader, PanicController, LiveEngine, SettingsViewModel, PlanViewModel | Publish the current plan; a guest is always FREE; the value is Free until the first resolution at app start, so a consumer collects the flow and never reads `.value` before `awaitLoaded()` returned (A-SP-51) | DESIGNED A-SP-13 |
| 2 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canSaveScript(ownerId: String): QuotaDecision` | EntitlementRepository | ScriptEditor, SessionDuplicator, AiScriptGenerator | Decide whether the owner may save another script (Free: 3 saved scripts, BR-003); waits for `awaitLoaded()` first; the callers are classes of module `ui` (A-SP-26) | DESIGNED A-SP-13 |
| 3 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canGenerateAi(): QuotaDecision` | EntitlementRepository | AiScriptGenerator | Decide from the plan and the last known usage of the current period whether an AI script may be requested; `remaining` is in quarter-turn units (A-SP-52); waits for `awaitLoaded()` first; the server stays the authority and decides the fractional quota of a block regeneration (A-SP-26) | DESIGNED A-SP-13 |
| 4 | app.livedirector.billing.entitlement | `EntitlementRepository.liveLimitMinutes(): Int?` | EntitlementRepository | LiveEngine | Give the session limit of the plan in minutes (Free 30, Pro null) | DESIGNED A-SP-13 |
| 5 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.refresh(): Result<Entitlement>` | EntitlementRepository | PlanViewModel | Read the subscription from the server and resolve the plan; online only and not during LIVE; a failed read keeps the plan and the cache (A-F13-211); `SyncEngine` does not call it (A-F13-206) | DESIGNED A-SP-13 |
| 6 | app.livedirector.billing.entitlement | `EntitlementRepository.clearCache(): Unit` | EntitlementRepository | SignOutService, DeleteAccountService | Delete the entitlement cache and set the plan to Free at sign-out or when the account is deleted | DESIGNED A-SP-13 |
| 7 | app.livedirector.core.gate | `LiveActivityGate.isLive(): StateFlow<Boolean>` | LiveStateHolder | EntitlementRepository, PurchaseCoordinator | Collect the live flag so that the plan is never lowered and a verification is never retried while a session is live; provider `LiveStateHolder`, no `LiveEngine` injection (A-SP-48) | DESIGNED A-SP-02 |
| 8 | app.livedirector.core.auth | `AuthRepository.authState(): StateFlow<AuthState>` | AuthRepository | EntitlementRepository, PlanViewModel, PurchaseCoordinator | Observe guest or signed-in state to resolve the plan, show the usage line and block a guest purchase | DESIGNED A-SP-14 |
| 9 | app.livedirector.core.auth | `suspend AuthRepository.accessToken(): String?` | AuthRepository | BillingApiClient | Read the JWT for verify-purchase and for the own-row reads; null for a guest | DESIGNED A-SP-14 |
| 10 | app.livedirector.core.net | `NetworkMonitor.isOnline(): StateFlow<Boolean>` | NetworkMonitor | EntitlementRepository, PurchaseCoordinator | Refresh or retry the verification when the network returns | DESIGNED A-SP-18 |
| 11 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | EntitlementRepository, PurchaseCoordinator | Read the device clock for the cache age, the verified_at stamp and the request limit | DESIGNED A-SP-18 |
| 12 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | BillingApiClient, PlayBillingAdapter, EntitlementCache | Dispatcher for HTTPS, Play Billing callbacks and encrypted preference I/O | DESIGNED A-SP-18 |
| 13 | app.livedirector.core.script | `suspend ScriptRepository.countSaved(ownerId: String): Int` | ScriptRepository | EntitlementRepository | Count the saved scripts of the owner for the Free limit (SP-19) | DESIGNED A-SP-31 |
| 14 | app.livedirector.ui.account.gate | `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback): Unit` | SignInGateDialog | PlanScreen | Show the sign-in gate over S13 for a guest and return to S13 after the sign-in through `NavTarget("plan", null)` (SP-20, A-SP-60) | DESIGNED A-SP-60 |
| 15 | app.livedirector.billing.entitlement | `EntitlementRepository.start(): Unit` | EntitlementRepository | System | Register the authState, isOnline and isLive collectors and resolve the first plan (called once at app start) | DESIGNED A-F13-101 |
| 16 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.applyVerified(subscription: SubscriptionRecord): Entitlement` | EntitlementRepository | PurchaseCoordinator | Store the subscription that the server just confirmed in the cache and publish Pro | DESIGNED A-F13-101 |
| 17 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.usage(): Result<UsageSummary?>` | EntitlementRepository | PlanViewModel | Read the AI usage of the current period; null for a guest or when offline | DESIGNED A-F13-101 |
| 18 | app.livedirector.billing.entitlement | `EntitlementRepository.notices(): Flow<EntitlementNotice>` | EntitlementRepository | EntitlementNoticeViewModel | Stream the one-shot notice that the Pro entitlement could not be verified | DESIGNED A-F13-101 |
| 19 | app.livedirector.billing.quota | `QuotaService.resolveGuest(): EntitlementResolution` | QuotaService | EntitlementRepository | Resolve the plan of a guest: Free, no server read, no cache | DESIGNED A-F13-102 |
| 20 | app.livedirector.billing.quota | `QuotaService.resolveFromServer(record: SubscriptionRecord?, nowMs: Long): EntitlementResolution` | QuotaService | EntitlementRepository | Pro when `status` is active or canceled and `expires_at` is after now; otherwise Free; the same rule serves `applyVerified` (A-F13-205) | DESIGNED A-F13-102 |
| 21 | app.livedirector.billing.quota | `QuotaService.resolveFromCache(entry: CachedEntitlement?, nowMs: Long, elapsedNanos: Long): EntitlementResolution` | QuotaService | EntitlementRepository | Pro while the cache age (monotonic clock) is at most 604,800 s from verified_at; Free when older, when the wall clock is more than 5 minutes behind the stored mark, or without an entry (A-F13-217) | DESIGNED A-F13-102 |
| 22 | app.livedirector.billing.quota | `QuotaService.decideSave(plan: Plan, savedCount: Int): QuotaDecision` | QuotaService | EntitlementRepository | Free allows 3 saved scripts, Pro is unlimited | DESIGNED A-F13-102 |
| 23 | app.livedirector.billing.quota | `QuotaService.decideAi(plan: Plan, usage: UsageSummary?): QuotaDecision` | QuotaService | EntitlementRepository | Free 12 units per week, Pro 400 units per month (quarter-turn units, A-SP-52); `remaining` = limit - used in units; allowed with unknown remaining when the usage is not known | DESIGNED A-F13-102 |
| 24 | app.livedirector.billing.quota | `QuotaService.liveLimitMinutes(plan: Plan): Int?` | QuotaService | EntitlementRepository | Free 30 minutes, Pro none | DESIGNED A-F13-102 |
| 25 | app.livedirector.billing.quota | `QuotaService.aiLimit(plan: Plan): AiLimit` | QuotaService | EntitlementRepository | Give the AI limit in units (from `BillingConfig`) and its period (week or month) for the usage summary | DESIGNED A-F13-102 |
| 26 | app.livedirector.billing.quota | `QuotaService.benefits(): List<BenefitRow>` | QuotaService | PlanViewModel | Give the six rows of the benefits table verbatim (BR-003) | DESIGNED A-F13-102 |
| 27 | app.livedirector.billing.play | `suspend PlayBillingAdapter.productDetails(): Result<List<PlanProduct>>` | PlayBillingAdapter | PurchaseCoordinator | Return the product details (formatted price, base plan, offer token) of `ld_pro_monthly` and `ld_pro_yearly`; failure when Play cannot answer (A-F13-208) | DESIGNED A-F13-103 |
| 28 | app.livedirector.billing.play | `PlayBillingAdapter.launchPurchase(plan: Plan, accountKey: String, host: BillingHost): PurchaseLaunch` | PlayBillingAdapter | PurchaseCoordinator | Open the Google Play purchase flow of the plan bound to the account key; UNAVAILABLE (and the in-flight flag cleared) when `BillingResult` is not OK | DESIGNED A-F13-103 |
| 29 | app.livedirector.billing.play | `PlayBillingAdapter.purchaseUpdates(): Flow<PurchaseEvent>` | PlayBillingAdapter | PurchaseCoordinator | Stream purchase results: purchased, canceled by the user, error | DESIGNED A-F13-103 |
| 30 | app.livedirector.billing.play | `suspend PlayBillingAdapter.acknowledge(purchaseToken: String): Result<Unit>` | PlayBillingAdapter | PurchaseCoordinator | Acknowledge a purchase after the server confirmed it | DESIGNED A-F13-103 |
| 31 | app.livedirector.billing.play | `suspend PlayBillingAdapter.unacknowledged(): Result<List<PlayPurchase>>` | PlayBillingAdapter | PurchaseCoordinator | List purchases of Pro products that are completed but not yet acknowledged | DESIGNED A-F13-103 |
| 32 | app.livedirector.billing.play | `PlayBillingAdapter.onPurchasesUpdated(billingResult: BillingResult, purchases: List<Purchase>?): Unit` | PlayBillingAdapter | BillingClient | Listener (PurchasesUpdatedListener) that receives the purchase result of the Play flow | ANDROID |
| 33 | app.livedirector.billing.purchase | `PurchaseCoordinator.start(): Unit` | PurchaseCoordinator | System | Register the purchase, network and sign-in collectors and resume pending verification (called once at app start) | DESIGNED A-F13-104 |
| 34 | app.livedirector.billing.purchase | `suspend PurchaseCoordinator.plans(): Result<List<PlanProduct>>` | PurchaseCoordinator | PlanViewModel | Give the products with the prices of Google Play; failure disables the purchase buttons | DESIGNED A-F13-104 |
| 35 | app.livedirector.billing.purchase | `suspend PurchaseCoordinator.beginPurchase(plan: Plan, host: BillingHost): PurchaseStart` | PurchaseCoordinator | PlanViewModel | Start a purchase: sign-in required for a guest, BUSY while another flow or verification runs, UNAVAILABLE when Play cannot open the flow, otherwise open the Google Play flow | DESIGNED A-F13-104 |
| 36 | app.livedirector.billing.purchase | `PurchaseCoordinator.progress(): StateFlow<PurchaseProgress>` | PurchaseCoordinator | PlanViewModel | Publish the purchase and verification progress that S13 turns into messages | DESIGNED A-F13-104 |
| 37 | app.livedirector.billing.api | `suspend BillingApiClient.verifyPurchase(request: VerifyPurchaseRequest): Result<SubscriptionRecord>` | BillingApiClient | PurchaseCoordinator | Call verify-purchase; failure VerifyError.Rejected for a definitive rejection, VerifyError.Unavailable otherwise | DESIGNED A-F13-105 |
| 38 | app.livedirector.billing.api | `suspend BillingApiClient.readSubscription(): Result<SubscriptionRecord?>` | BillingApiClient | EntitlementRepository | Read the own subscription row with the user JWT: the row with `status` active or canceled and the largest `expires_at`, null when there is none; a failed read (401, 5xx, timeout) is a failure, not null (A-F13-207, A-F13-211) | DESIGNED A-F13-105 |
| 39 | app.livedirector.billing.api | `suspend BillingApiClient.readUsage(period: UsagePeriod): Result<UsageRow?>` | BillingApiClient | EntitlementRepository | Read the own `ai_usage` row of the requested period (the row with that `period_kind` and the largest `period_start`) with the user JWT; units as stored (A-SP-65, A-F13-207, A-F13-203) | DESIGNED A-F13-105 |
| 40 | app.livedirector.billing.cache | `suspend EntitlementCache.read(userId: String): CachedEntitlement?` | EntitlementCache | EntitlementRepository | Read the cache entry of the account; never throws: a store that cannot be created or an entry that cannot be decrypted is deleted and the result is null (A-F13-201) | DESIGNED A-F13-106 |
| 41 | app.livedirector.billing.cache | `suspend EntitlementCache.write(entry: CachedEntitlement): Unit` | EntitlementCache | EntitlementRepository | Write plan, expires_at, verified_at and the monotonic mark of the account; a failure is swallowed (one log line), the plan stays as published (A-F13-201) | DESIGNED A-F13-106 |
| 42 | app.livedirector.billing.cache | `suspend EntitlementCache.markExpired(userId: String): Unit` | EntitlementCache | EntitlementRepository | Mark the entry expired so that it is never used again; a failure is swallowed with one log line (A-F13-201) | DESIGNED A-F13-106 |
| 43 | app.livedirector.billing.cache | `suspend EntitlementCache.clear(userId: String): Unit` | EntitlementCache | EntitlementRepository | Remove the entry of one account; a failure is swallowed with one log line (A-F13-201) | DESIGNED A-F13-106 |
| 44 | app.livedirector.billing.cache | `suspend EntitlementCache.clearAll(): Unit` | EntitlementCache | EntitlementRepository | Remove every entry (sign-out); a failure deletes the whole file (A-F13-201) | DESIGNED A-F13-106 |
| 45 | androidx.security.crypto | `EncryptedSharedPreferences.getString(key: String, defValue: String?): String?` | EncryptedSharedPreferences | EntitlementCache | Read one encrypted value (SharedPreferences contract) | ANDROID |
| 46 | androidx.security.crypto | `EncryptedSharedPreferences.putString(key: String, value: String): Unit` | EncryptedSharedPreferences | EntitlementCache | Write one encrypted value; stands for `edit().putString(key, value).apply()` (A-F13-107) | ANDROID |
| 47 | androidx.security.crypto | `EncryptedSharedPreferences.remove(key: String): Unit` | EncryptedSharedPreferences | EntitlementCache | Remove one value; stands for `edit().remove(key).apply()` (A-F13-107) | ANDROID |
| 48 | app.livedirector.ui.plan | `PlanViewModel.onEvent(event: PlanUiEvent): Unit` | PlanViewModel | PlanScreen | Receive one user action of S13 | DESIGNED A-F13-108 |
| 49 | app.livedirector.ui.plan | `PlanViewModel.uiState(): StateFlow<PlanUiState>` | PlanViewModel | PlanScreen | Expose the state of S13 | DESIGNED A-F13-108 |
| 50 | app.livedirector.ui.plan | `PlanViewModel.effects(): Flow<PlanUiEffect>` | PlanViewModel | PlanScreen | Stream one-shot effects of S13 | DESIGNED A-F13-108 |
| 51 | app.livedirector.ui.billing | `EntitlementNoticeViewModel.effects(): Flow<NoticeUiEffect>` | EntitlementNoticeViewModel | EntitlementNoticeHost | Stream the one-shot entitlement notice to the app-root host | DESIGNED A-F13-108 |
| 52 | com.android.billingclient.api | `BillingClient.startConnection(listener: BillingClientStateListener): Unit` | BillingClient | PlayBillingAdapter | Connect to the Google Play billing service (listener bridged to a suspend call) | ANDROID |
| 53 | com.android.billingclient.api | `BillingClient.queryProductDetailsAsync(params: QueryProductDetailsParams, listener: ProductDetailsResponseListener): Unit` | BillingClient | PlayBillingAdapter | Query the product details of the two Pro products (result through the listener) | ANDROID |
| 54 | com.android.billingclient.api | `BillingClient.launchBillingFlow(activity: Activity, params: BillingFlowParams): BillingResult` | BillingClient | PlayBillingAdapter | Open the Google Play purchase flow over the screen | ANDROID |
| 55 | com.android.billingclient.api | `BillingClient.acknowledgePurchase(params: AcknowledgePurchaseParams, listener: AcknowledgePurchaseResponseListener): Unit` | BillingClient | PlayBillingAdapter | Acknowledge one purchase to Google Play | ANDROID |
| 56 | com.android.billingclient.api | `BillingClient.queryPurchasesAsync(params: QueryPurchasesParams, listener: PurchasesResponseListener): Unit` | BillingClient | PlayBillingAdapter | Query the purchases of the device that Google Play still holds | ANDROID |
| 57 | supabase/functions/verify-purchase | `VerifyPurchaseFunction.invoke(request: VerifyPurchaseRequest): Result<SubscriptionRecord>` | verify-purchase | BillingApiClient | Edge Function `POST /functions/v1/verify-purchase`: verify a purchase token for the signed-in user (section 2.4.1) | EF-CONTRACT A-F13-110 |
| 58 | supabase/functions/rtdn-webhook | `RtdnWebhookFunction.invoke(message: RtdnPushMessage): Result<RtdnAck>` | rtdn-webhook | GooglePlay | Edge Function `POST /functions/v1/rtdn-webhook`: receive a subscription notification pushed by Google (section 2.4.1) | EF-CONTRACT A-F13-111 |
| 59 | googleapis.com (Play Developer API) | `GooglePlay.getSubscription(purchaseToken: String): Result<PlaySubscriptionState>` | GooglePlay | verify-purchase, rtdn-webhook | Read the current state of a subscription purchase on the server side | DESIGNED A-F13-112 |
| 60 | supabase (Postgres) | `SubscriptionDb.readOwnSubscription(): SubscriptionRecord?` | SubscriptionDb | BillingApiClient | Read the subscription row of the JWT user through RLS: `status` in (active, canceled), ordered by `expires_at` descending, first row (A-F13-207) | DESIGNED A-F13-113 |
| 61 | supabase (Postgres) | `SubscriptionDb.readOwnUsage(period: UsagePeriod): UsageRow?` | SubscriptionDb | BillingApiClient | Read the `ai_usage` row of the JWT user through RLS for the given `period_kind`, ordered by `period_start` descending, first row (A-F13-207) | DESIGNED A-F13-113 |
| 62 | supabase (Postgres) | `SubscriptionDb.findByToken(purchaseToken: String): SubscriptionRecord?` | SubscriptionDb | verify-purchase, rtdn-webhook | Find the subscription bound to a purchase token (service role) | DESIGNED A-F13-113 |
| 63 | supabase (Postgres) | `SubscriptionDb.upsertSubscription(record: SubscriptionUpsert): Result<SubscriptionRecord>` | SubscriptionDb | verify-purchase, rtdn-webhook | Insert or update the subscription row by purchase token (service role) | DESIGNED A-F13-113 |
| 64 | supabase (Postgres) | `SubscriptionDb.logRejected(entry: BillingLogEntry): Unit` | SubscriptionDb | rtdn-webhook | Write one technical log entry for a rejected message | DESIGNED A-F13-113 |
| 65 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.awaitLoaded(): Unit` | EntitlementRepository | AppStartInitializer | Return after the first resolution of the plan (the cache read at app start); the app start gate waits at most 2 s for it (A-SP-51) | DESIGNED A-SP-51 |
| 66 | app.livedirector.core.auth | `suspend AuthRepository.awaitLoaded(): Unit` | AuthRepository | EntitlementRepository, PurchaseCoordinator | Return after the stored session is read, so that the first resolution and the resume of a verification never see an unloaded sign-in state (A-SP-51) | DESIGNED A-SP-51 |
| 67 | app.livedirector.core.auth | `ReturnTargetStore.remember(target: NavTarget): Unit` | ReturnTargetStore | PlanScreen | Keep `NavTarget("plan", null)` before the sign-in gate so that the sign-in returns to S13 (SP-30) | DESIGNED A-SP-60 |
| 68 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | EntitlementCache | Write one technical log line when the encrypted store fails; no token, no personal data (SP-20) | DESIGNED A-SP-32 |
| 69 | app.livedirector.core.time | `TimeSource.elapsedNanos(): Long` | TimeSource | EntitlementRepository | Read the monotonic clock for the age of the cache that a change of the device clock cannot extend (SP-18, A-F13-217) | DESIGNED A-SP-18 |
| 70 | app.livedirector.billing.purchase | `PurchaseCoordinator.clearTerminal(): Unit` | PurchaseCoordinator | PlanViewModel | Return the progress from REJECTED, FAILED or VERIFY_FAILED to IDLE after S13 showed the message once (A-F13-212) | DESIGNED A-F13-212 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| Plan / Entitlement / QuotaDecision / AuthState (shared) | Plan enum FREE, PRO_MONTH, PRO_YEAR (declared in package `app.livedirector.matcher.model`, A-SP-66); Entitlement(plan: Plan, expiresAtMs: Long?, verifiedAtMs: Long?, isPro: Boolean); QuotaDecision(allowed: Boolean, reasonCode: String?, remaining: Int?) (v1.2, A-SP-52: for the AI quota `remaining` is in quarter-turn units, for saved scripts it counts scripts); AuthState sealed Guest, SignedIn(userId: String, email: String?), Authenticating | shared_ports.md; EntitlementRepository, QuotaService, PlanViewModel |
| SubscriptionRecord | plan: Plan (PRO_MONTH or PRO_YEAR), status: SubscriptionStatus, expiresAtMs: Long, verifiedAtMs: Long | BillingApiClient, QuotaService, EntitlementRepository, SubscriptionDb |
| SubscriptionStatus / SubscriptionUpsert | enum ACTIVE, CANCELED, EXPIRED / userId: String?, purchaseToken: String, productId: String, plan: Plan, status: SubscriptionStatus, expiresAtMs: Long, verifiedAtMs: Long | SubscriptionDb, verify-purchase, rtdn-webhook |
| CachedEntitlement | userId: String, plan: Plan, expiresAtMs: Long?, verifiedAtMs: Long (wall clock at the verification, also the mark of the backwards-clock rule), verifiedElapsedNanos: Long (`TimeSource.elapsedNanos()` at the verification), expired: Boolean | EntitlementCache, QuotaService, EntitlementRepository |
| EntitlementResolution / ResolutionReason | entitlement: Entitlement, reason: ResolutionReason / enum GUEST, SERVER_ACTIVE, SERVER_NONE, CACHE_VALID, CACHE_EXPIRED, NO_CACHE | QuotaService, EntitlementRepository |
| EntitlementNotice | enum PRO_NOT_VERIFIED | EntitlementRepository, EntitlementNoticeViewModel |
| UsageRow / UsageSummary / UsagePeriod / AiLimit | row: periodKind: UsagePeriod, periodStartMs: Long (00:00 UTC+7 of `ai_usage.period_start`), units: Int (column `ai_usage.units`, quarter-turn units, not multiplied; A-SP-65) / summary: period: UsagePeriod, used: Int (units), limit: Int (units) / enum WEEK, MONTH / limit: Int (units), period: UsagePeriod | BillingApiClient, EntitlementRepository, QuotaService, PlanViewModel |
| BenefitRow | label: String, free: String, pro: String (six rows verbatim from the SRS) | QuotaService, PlanViewModel, PlanScreen |
| PlanProduct | plan: Plan, productId: String (`ld_pro_monthly` or `ld_pro_yearly`), basePlanId: String (`monthly` or `yearly`), offerToken: String (of the offer of that base plan, taken from `subscriptionOfferDetails`), formattedPrice: String (from ProductDetails), billingPeriod: String | PlayBillingAdapter, PurchaseCoordinator, PlanViewModel |
| BillingHost | opaque handle of the foreground screen created by PlanScreen from its Activity; only PlayBillingAdapter unwraps it | PlanScreen, PlanViewModel, PurchaseCoordinator, PlayBillingAdapter |
| PlayPurchase / PurchaseEvent / PurchaseLaunch | purchase: purchaseToken: String, productId: String, plan: Plan, accountKey: String?, acknowledged: Boolean / sealed Purchased(purchase: PlayPurchase), Canceled, Failed(code: Int) / enum LAUNCHED, UNAVAILABLE | PlayBillingAdapter, PurchaseCoordinator |
| PurchaseStart / PurchaseProgress | enum LAUNCHED, SIGN_IN_REQUIRED, UNAVAILABLE, BUSY / enum IDLE, LAUNCHED, VERIFYING, PENDING, REJECTED, FAILED, VERIFY_FAILED (REJECTED, FAILED and VERIFY_FAILED are terminal: S13 shows them once, then `clearTerminal()` returns IDLE) | PurchaseCoordinator, PlanViewModel |
| VerifyPurchaseRequest / VerifyError | schemaVersion: Int (=1), purchaseToken: String, productId: String, accountKey: String / sealed (Throwable) Rejected(reason: String), Unavailable(httpStatus: Int?) | BillingApiClient, PurchaseCoordinator, verify-purchase |
| RtdnPushMessage / RtdnAck | envelope: messageId: String, dataBase64: String, authorizationHeader: String / ack: httpStatus: Int (200 ack, 401 or 403 rejected, 5xx retry) | rtdn-webhook, GooglePlay |
| PlaySubscriptionState | purchaseToken: String, productId: String, state: String (ACTIVE, CANCELED, EXPIRED), expiresAtMs: Long, accountKey: String? | GooglePlay, verify-purchase, rtdn-webhook |
| BillingLogEntry | atMs: Long, event: String (RTDN_REJECTED, VERIFY_REJECTED), detail: String (no token, no personal data) | SubscriptionDb, rtdn-webhook |
| PlanUiState / PlanOption / UsageLine | benefits: List<BenefitRow>, plans: List<PlanOption>, currentPlan: Plan, periodKey: String?, expiresAtMs: Long?, usage: UsageLine?, buyEnabled: Boolean (false while the progress is LAUNCHED, VERIFYING or PENDING, when the plan is Pro or without ProductDetails), messageKey: String? (state messages only: plan_unavailable, plan_verify_pending), showSignInGate: Boolean / PlanOption(plan: Plan, priceLabel: String) / UsageLine(used: Int, limit: Int, period: UsagePeriod) (units; the screen shows units / 4 with at most 2 decimals) | PlanViewModel, PlanScreen |
| PlanUiEvent / PlanUiEffect | sealed ScreenOpened, BuyClicked(plan: Plan, host: BillingHost), GateDismissed, GateSignedIn(target: NavTarget) / sealed ShowSnackbar(messageKey: String) (one-shot result of a purchase: plan_purchase_failed, plan_verify_rejected, plan_verify_failed) | PlanViewModel, PlanScreen |
| GateCallback / NavTarget | interface with `onSignedIn(target: NavTarget): Unit` and `onDismiss(): Unit` (A-SP-60); `onDismiss` is called when the user taps `Để sau` or closes the gate; the gate is shown from `PlanUiState.showSignInGate`, not from an effect (A-SP-63) / NavTarget(route: String, sessionId: String?) (shared, v1.2); the gate of S13 uses NavTarget("plan", null) | PlanScreen, SignInGateDialog, ReturnTargetStore |
| NoticeUiEffect | sealed ShowNotice(messageKey: String) | EntitlementNoticeViewModel, EntitlementNoticeHost |
| BillingConfig | constants of module `billing` (no price amount): PRODUCT_PRO_MONTHLY = `ld_pro_monthly`, BASE_PLAN_MONTHLY = `monthly`, PRODUCT_PRO_YEARLY = `ld_pro_yearly`, BASE_PLAN_YEARLY = `yearly`; FREE_AI_UNITS_PER_WEEK = 12, PRO_AI_UNITS_PER_MONTH = 400, UNITS_PER_TURN = 4; CACHE_MAX_AGE_MS = 604,800,000; CLOCK_BACK_TOLERANCE_MS = 300,000; VERIFY_RETRY_DELAYS = 30 s, 5 min, then the next app start; VERIFY_RATE_LIMIT = 10 per 60 s | QuotaService, PlayBillingAdapter, PurchaseCoordinator, EntitlementRepository |
| PlayBillingPort / VerifyPurchaseClient | interfaces owned by PurchaseCoordinator (package `app.livedirector.billing.purchase`): PlayBillingPort = productDetails, launchPurchase, purchaseUpdates, acknowledge, unacknowledged; VerifyPurchaseClient = verifyPurchase; implemented by PlayBillingAdapter and BillingApiClient; the rows of 2.4 name the implementing class (A-F13-202) | PurchaseCoordinator, PlayBillingAdapter, BillingApiClient |

**UI strings.** Verbatim from the SRS: screen title `Nâng cấp Pro`; benefits table rows (`Thời lượng/phiên` — `30 phút` / `Không giới hạn`; `Kịch bản AI` — `3/tuần` / `100/tháng`; `Lưu kịch bản` — `3` / `Không giới hạn`; `Luật` — `Toàn bộ severity 3 + câu bắt buộc` / `Bộ luật theo ngành đầy đủ`; `Panic` — `Mẫu hệ thống` / `Tự soạn`; `Rehearsal chấm điểm` — `—` / `Có`); usage line `ai_scripts_used / 3` (week) or `ai_scripts_used / 100` (month), where `ai_scripts_used` is the used `ai_usage.units` divided by 4, shown with at most 2 decimals (A-F13-203, A-SP-65). The sign-in gate text of F01 is `Cần đăng nhập để dùng tính năng này` with `Đăng nhập` and `Để sau`. Messages that the SRS describes without wording are message keys only (A-F13-121): `plan_unavailable` (purchase currently unavailable), `plan_purchase_failed`, `plan_verify_rejected` (could not be verified), `plan_verify_pending` (verification will continue when a connection is available), `entitlement_unverified` (Pro entitlement could not be verified), `plan_verify_failed` (could not be verified after the retries, with the contact of support; string not in the SRS, A-F13-218). Prices are the `formattedPrice` of `ProductDetails`; no price amount exists in the code (PD-01, A-F13-114).

**Contract `verify-purchase` (EF-CONTRACT A-F13-110).**

| Item | Value |
| --- | --- |
| Endpoint | `POST /functions/v1/verify-purchase` (unverified, A-F13-127) |
| Request headers | `Authorization: Bearer <user JWT>` (JWT verification on), `apikey: <public project key>`, `Content-Type: application/json` |
| Request body | `{"schema_version":1,"purchase_token":"<token>","product_id":"<sku>","account_key":"<obfuscated account id>"}` |
| Response 200 | `{"schema_version":1,"plan":"pro_month","status":"active","expires_at":"<ISO UTC>","verified_at":"<ISO UTC>"}` (`plan` is `pro_month` or `pro_year`) |
| Rejection | 403 account mismatch or token bound to another user; 422 purchase not valid (not purchased, pending, expired) |
| Transient | 401 invalid JWT (the client asks `accessToken()` again), 429 over 10 requests per minute per user, 5xx, timeout |
| Server steps | check the JWT user; rate limit; `GooglePlay.getSubscription(purchaseToken)`; compare `account_key` with the Google value; `findByToken` (a token bound to another user is rejected); `upsertSubscription` (status active, `verified_at` = now); answer; the call is idempotent for the same user and token; `product_id` `ld_pro_monthly` maps to `pro_month` and `ld_pro_yearly` to `pro_year` (A-F13-208) |

**Contract `rtdn-webhook` (EF-CONTRACT A-F13-111, A-F13-128).**

| Item | Value |
| --- | --- |
| Endpoint | `POST /functions/v1/rtdn-webhook` (unverified, A-F13-127); JWT verification of Supabase is off because the caller is Google Pub/Sub |
| Request | Pub/Sub push envelope: `message.data` (base64 of the developer notification with `notificationType` and `purchaseToken`), `message.messageId`, header `Authorization: Bearer <OIDC token of the push service account>` |
| Authentication | The function verifies the OIDC token (signature, issuer, audience, service account e-mail) before it reads the body; unverified method (A-F13-128) |
| Processing | The notification type only decides whether to re-query: renewed, canceled, expired or revoked. The state is always read again with `GooglePlay.getSubscription`; `findByToken` finds the row; `upsertSubscription` writes `expires_at`, `status`, `verified_at` |
| Status mapping | renewed: `active` and the new `expires_at`; canceled: `canceled`, `expires_at` unchanged; expired or revoked: `expired` |
| Response | 200 ack (also for a test notification and for an unknown token, no change); 401 or 403 when the sender cannot be authenticated, one `logRejected` entry, no change; 5xx so that Pub/Sub retries |

**Server tables (SubscriptionDb, A-F13-113).** `subscriptions` (`user_id`, `plan` free, pro_month or pro_year, `status` active, canceled or expired, `purchase_token` unique, `product_id`, `expires_at`, `verified_at`) and `usage_quotas` (`user_id`, `period_kind` week or month, `period_start`, `ai_scripts_used`, `live_minutes_used`) as in SRS 7.1 (the column `period_kind` is an addition outside SRS 7.1), plus `billing_log` (`at`, `event`, `detail`). The AI usage is not read from `usage_quotas`: F03 owns the table `ai_usage` (`user_id`, `period_kind` week or month, `period_start` as a date of UTC+7, `units` in quarter turns) and `usage_quotas.ai_scripts_used` is not written (A-SP-65). Row choice (A-F13-207): a user may own several `subscriptions` rows (one per purchase token), so `readOwnSubscription` returns the row with `status` in (active, canceled) and the largest `expires_at`, or none; `ai_usage` has one row per period, so `readOwnUsage(period)` returns the row with that `period_kind` and the largest `period_start` (Free uses WEEK, Pro uses MONTH, the same period rule as `GenerationDb.chargeUsage` of F03); the client counts a row of an earlier period as 0 used (A-F13-222). RLS: an authenticated user may select only the rows with `user_id = auth.uid()`; no insert, update or delete policy exists for users, so only the service role used by the Edge Functions writes. The tables are not synchronized by `SyncEngine`, so the columns `dirty` and `deleted_at` of A-SP-20 do not apply.

**Entitlement cache entry (A-F13-106).** One JSON text per account under the key `entitlement.<userId>` with `plan`, `expiresAtMs`, `verifiedAtMs`, `expired`; no purchase token and no e-mail address are stored. The entry also keeps `verifiedElapsedNanos` (A-F13-217). Failure rule (A-F13-201): any exception of `EncryptedSharedPreferences.create` or `getString` is caught inside `EntitlementCache`; `read` deletes the damaged entry (or the whole file when the store cannot be created) and returns null, which the repository treats as NO_CACHE; `write`, `markExpired`, `clear` and `clearAll` swallow a failure after one `TechLogStore.append`; the preferences file is excluded from Auto Backup and from device transfer.

**Rules of QuotaService (A-F13-102, A-F13-203, A-F13-205, A-F13-217).** Server: Pro when `status` is active or canceled and `expires_at` is after now; Free otherwise; the same rule serves `applyVerified` and agrees with `GenerationDb.planOf` of F03. Cache: age = (`elapsedNanos` - `verifiedElapsedNanos`) as milliseconds while the monotonic clock has not restarted, otherwise now - `verifiedAtMs` (after a reboot); the entry is expired at once when now is more than 300,000 ms before `verifiedAtMs` (the wall clock was turned back); Pro when age <= 604,800,000 ms (exactly 7 days is still Pro); `expires_at` is not read offline (SRS Q3). Limits: Free 30 minutes per session, 3 saved scripts, 12 AI units per week (3 turns); Pro no session limit, no script limit, 400 AI units per month (100 turns); 4 units = 1 turn, a regenerated block costs 1 unit; the AI numbers are configuration (`BillingConfig`), and the server (`app_config`, F03) remains the authority.

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-AUTH-STATE | No. 8, 9, 66, 67 | Guest: Free, no server read, no purchase, the sign-in gate after `ReturnTargetStore.remember`; sign-in completed: read the entitlement again; sign-out: `clearCache()` |
| IF-BILLING | No. 27 to 32, 34, 35, 52 to 56, 70 | Google Play Billing only (C-2): product details with prices, purchase flow, result, acknowledge, clear of a terminal state after one message; no other payment entry |
| IF-BILLING-SESSION-STATE | No. 7 | A downgrade is held, and a verification retry is deferred, while the session is live; applied when it leaves live (provider LiveStateHolder) |
| IF-BILLING-VERIFY | No. 37, 57, 59, 63 | Purchase token with the user JWT; the server answers plan and expiry; Pro only after the answer |
| IF-ENTITLEMENT | No. 1 to 6, 19 to 26, 65 | SP-13 is the single source of the BR-003 limits; a guest is always Free |
| IF-ENTITLEMENT-CACHE | No. 40 to 47, 68, 69 | Encrypted cache with plan, expires_at, verified_at; 7 days from verified_at; removed at sign-out |
| IF-RTDN | No. 58, 59, 62, 64 | Push of Google Play; authenticated sender; state read again from Google Play; one log entry when rejected |
| IF-SYNC | No. 38, 39, 60, 61, 5 | Own subscription and usage rows with the JWT under RLS, only when online, signed in and not live |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_BillingEntitlement_INIT_SQ_001<br>
**Description:** At app start the repository and the coordinator register their collectors and the notice host subscribes; S13 subscribes to its ViewModel when it opens and drops the collectors when it closes. Trigger: Mixed

| Step | PlanScreen | EntitlementNoticeHost | PlanViewModel | EntitlementNoticeViewModel | PurchaseCoordinator | LiveStateHolder | EntitlementRepository | PlayBillingAdapter | AuthRepository | NetworkMonitor | AppDispatchers | AppStartInitializer | BillingClient |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not displayed | Not composed | Not created | — | Not started | Flow available | Not started | Not connected | Flow available | Flow available | — | Waiting for the stores | — |
| 1. Start the repository | — | — | — | — | — | Provide the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Receive the start call<br>2. Wait until the stored session is loaded<br>3. Collect the sign-in state<br>4. Collect the network flag<br>5. Collect the live flag<br>6. publish current = Free until the first resolution (A-F13-117)<br>*Incoming Interface: EntitlementRepository.start*<br>*Outgoing Interface: AuthRepository.awaitLoaded*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: NetworkMonitor.isOnline*<br>*Outgoing Interface: LiveActivityGate.isLive* | — | Return when the session is loaded and provide the sign-in state flow<br>*Interface: AuthRepository.awaitLoaded*<br>*Interface: AuthRepository.authState* | Provide the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| 2. Start the coordinator | — | — | — | — | 1. Receive the start call<br>2. Wait until the stored session is loaded<br>3. Collect the sign-in state<br>4. Collect the network flag<br>5. Collect the live flag<br>6. Collect the purchase results<br>7. List the purchases not yet acknowledged, only while the live flag is false<br>*Incoming Interface: PurchaseCoordinator.start*<br>*Outgoing Interface: AuthRepository.awaitLoaded*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: NetworkMonitor.isOnline*<br>*Outgoing Interface: LiveActivityGate.isLive*<br>*Outgoing Interface: PlayBillingAdapter.purchaseUpdates*<br>*Outgoing Interface: PlayBillingAdapter.unacknowledged* | Provide the live flag<br>*Interface: LiveActivityGate.isLive* | — | 1. Provide the purchase event flow<br>2. Pick the IO dispatcher<br>3. Connect to the billing service<br>4. Query the open purchases<br>5. Query the purchases held by Google Play<br>*Incoming Interface: PlayBillingAdapter.purchaseUpdates*<br>*Incoming Interface: PlayBillingAdapter.unacknowledged*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: BillingClient.startConnection*<br>*Outgoing Interface: BillingClient.queryPurchasesAsync* | Return when the session is loaded and provide the sign-in state flow<br>*Interface: AuthRepository.awaitLoaded*<br>*Interface: AuthRepository.authState* | Provide the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | 1. Start the connection<br>2. Return the purchases through the listener<br>*Interface: BillingClient.startConnection*<br>*Interface: BillingClient.queryPurchasesAsync* |
| 3. Wait for the first resolution | — | — | — | — | — | — | Publish the first plan from the cache, then return to the waiting caller<br>*Incoming Interface: EntitlementRepository.awaitLoaded* | — | — | — | — | Wait for the first resolution of the plan, at most 2 s (A-SP-51)<br>*Outgoing Interface: EntitlementRepository.awaitLoaded* | — |
| 4. Register the notice host | — | 1. Start the host<br>2. Collect the notice effects<br>*Interface: EntitlementNoticeViewModel.effects* | — | 1. Provide the effect flow<br>2. Collect the entitlement notices<br>*Incoming Interface: EntitlementNoticeViewModel.effects*<br>*Outgoing Interface: EntitlementRepository.notices* | — | — | Provide the notice flow<br>*Interface: EntitlementRepository.notices* | — | — | — | — | — | — |
| 5. Open S13 (entry edges of A-SP-53) | 1. Compose the screen<br>2. Collect the screen state<br>3. Collect the one-shot effects<br>*Interface: PlanViewModel.uiState*<br>*Interface: PlanViewModel.effects* | — | 1. Provide the state flow<br>2. Collect the current plan<br>3. Collect the sign-in state<br>4. Collect the purchase progress<br>5. Provide the effect flow<br>*Incoming Interface: PlanViewModel.uiState*<br>*Incoming Interface: PlanViewModel.effects*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: PurchaseCoordinator.progress* | — | Provide the progress flow<br>*Interface: PurchaseCoordinator.progress* | — | Provide the plan flow<br>*Interface: EntitlementRepository.current* | — | Provide the sign-in state flow<br>*Interface: AuthRepository.authState* | — | — | — | — |
| 6. Leave S13 | 1. Leave the screen<br>2. Cancel the collectors<br>*Interface: Not needed* | — | 1. Clear the ViewModel<br>2. Cancel the plan collector<br>3. Cancel the sign-in collector<br>4. Cancel the progress collector<br>*Interface: Not needed* | — | Drop the collector<br>*Interface: Not needed* | — | Drop the collector<br>*Interface: Not needed* | — | Drop the collector<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Not displayed after exit | Collecting notice effects | Cleared on exit | — | Collectors registered; pending verification checked | — | Collectors registered; current = Free until the first resolution | Connection requested; purchase updates collected | — | — | — | Released after the first resolution or after 2 s | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_BillingEntitlement_INIT_SQ_001

#### Sequence: LD_BillingEntitlement_INIT_SQ_001 — App start and S13: register collectors, resolve the first plan, open and leave S13   (Scenario: INIT)
Participants: P1=User · P2=System · P3=PlanScreen · P4=EntitlementNoticeHost · P5=PlanViewModel · P6=EntitlementNoticeViewModel · P7=PurchaseCoordinator · P8=LiveStateHolder · P9=EntitlementRepository · P10=PlayBillingAdapter · P11=AuthRepository · P12=NetworkMonitor · P13=AppDispatchers · P14=AppStartInitializer · P15=BillingClient
Input States: EntitlementRepository = Not started; PurchaseCoordinator = Not started; EntitlementNoticeHost = Not composed; PlanScreen = Not displayed; PlanViewModel = Not created; PlayBillingAdapter = Not connected; AuthRepository = Flow available; NetworkMonitor = Flow available; LiveStateHolder = Flow available; AppStartInitializer = Waiting for the stores
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | EntitlementRepository | EntitlementRepository.start() | — → Unit | sync |  | Trigger: System; called once from the application class; main-safe |
| 1.1 | EntitlementRepository | AuthRepository | AuthRepository.awaitLoaded() | — → Unit | sync |  | wait until the stored session is read, so that the first resolution never sees an unloaded sign-in state (A-SP-51); main-safe |
| 1.2 | EntitlementRepository | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | collector registered (architectural subscription); the first value triggers the resolution of the plan |
| 1.3 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription): refresh when the network returns |
| 1.4 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription): apply a pending downgrade when false |
| 1.5 | EntitlementRepository | EntitlementRepository | publish current = Free until the first resolution (A-F13-117) (internal) | — | self |  | Output: EntitlementRepository = Free until resolved |
| 2 | System | PurchaseCoordinator | PurchaseCoordinator.start() | — → Unit | sync |  | Trigger: System; called once after EntitlementRepository.start(); main-safe |
| 2.1 | PurchaseCoordinator | AuthRepository | AuthRepository.awaitLoaded() | — → Unit | sync |  | wait until the stored session is read before the collectors and the resume (A-SP-51); main-safe |
| 2.2 | PurchaseCoordinator | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | collector registered (architectural subscription): block a guest, stop retries at sign-out |
| 2.3 | PurchaseCoordinator | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription): retry a pending verification when the network returns |
| 2.4 | PurchaseCoordinator | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription): a verification is resumed or retried only while the flag is false and runs again when it turns false (A-F13-204) |
| 2.5 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.purchaseUpdates() | — → Flow<PurchaseEvent> | sync |  | collector registered (architectural subscription) |
| 2.5.1 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the callback bridge |
| 2.5.2 | PlayBillingAdapter | BillingClient | BillingClient.startConnection(listener) | BillingClientStateListener → Unit | sync |  | connect to Google Play on demand; the adapter is the purchases listener; thread=Dispatchers.IO |
| 2.6 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.unacknowledged() | — → Result<List<PlayPurchase>> | sync |  | resume a pending verification at app start (SRS: retry at each app start); only when the live flag is false (A-F13-204) |
| 2.6.1 | PlayBillingAdapter | BillingClient | BillingClient.queryPurchasesAsync(params, listener) | QueryPurchasesParams, PurchasesResponseListener → Unit | sync |  | SUBS purchases; an empty list ends the resume step; thread=Dispatchers.IO |
| 3 | AppStartInitializer | EntitlementRepository | EntitlementRepository.awaitLoaded() | — → Unit | sync |  | Trigger: System; the app start task waits for the first resolution of the plan (the cache read of LD_Quota_UC_001), at most 2 s through the app start gate (A-SP-51); until then current = Free; main-safe |
| 4 | System | EntitlementNoticeHost | compose the notice host at the app root | — | sync |  | Trigger: System; host placed next to AppNavHost |
| 4.1 | EntitlementNoticeHost | EntitlementNoticeViewModel | EntitlementNoticeViewModel.effects() | — → Flow<NoticeUiEffect> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 4.1.1 | EntitlementNoticeViewModel | EntitlementRepository | EntitlementRepository.notices() | — → Flow<EntitlementNotice> | sync |  | collector registered (architectural subscription) |
| 5 | User | PlanScreen | open S13 Nâng cấp Pro | — | async |  | Trigger: Touch; route plan without argument; entry edges (A-SP-53): the row Gói của tôi of S12 (F14), the Nâng cấp action of free_limit_reached and of the out-of-quota dialog (F02, F03; never during LIVE), the return of a guest after the sign-in gate (A-SP-60); thread=Main |
| 5.1 | PlanScreen | PlanViewModel | PlanViewModel.uiState() | — → StateFlow<PlanUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 5.1.1 | PlanViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | collector registered (architectural subscription) |
| 5.1.2 | PlanViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | collector registered (architectural subscription) |
| 5.1.3 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.progress() | — → StateFlow<PurchaseProgress> | sync |  | collector registered (architectural subscription) |
| 5.2 | PlanScreen | PlanViewModel | PlanViewModel.effects() | — → Flow<PlanUiEffect> | sync |  | collector registered (architectural subscription) |
| 6 | User | PlanScreen | leave S13 (back) | — | async |  | Trigger: Touch; exit sequence |
| 6.1 | PlanScreen | PlanViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 6.1.1 | PlanViewModel | EntitlementRepository | cancel the current collector | — | destroy |  | collector cancelled |
| 6.1.2 | PlanViewModel | AuthRepository | cancel the authState collector | — | destroy |  | collector cancelled |
| 6.1.3 | PlanViewModel | PurchaseCoordinator | cancel the progress collector | — | destroy |  | collector cancelled; Output: PlanViewModel = Cleared |

---

### 3.1.2 PlayBilling – Purchase Pro Subscription

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PlayBilling_UC_001<br>
**Description:** The SW shall let a signed-in Free user purchase the Pro monthly plan or the Pro yearly plan on S13 through Google Play Billing only, shall show no price that does not come from Google Play Billing, shall offer no other payment method in the app, and shall display the sign-in gate instead of launching a purchase when the user is in guest mode.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Start Purchase of the Pro Monthly Plan

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_001<br>
**Description:** A signed-in Free user taps the monthly button; the coordinator opens the Google Play flow of the monthly product and the plan stays Free. Trigger: Touch

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | PlayBillingAdapter | AuthRepository | BillingClient |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed, monthly price from ProductDetails (PRICE_X1) | Plan Free, purchase not started | Progress IDLE | Connected, product details loaded | SignedIn(userId) | — |
| 1. Tap the monthly button | 1. Receive the tap<br>2. Send the purchase action<br>*Interface: PlanViewModel.onEvent* | Receive BuyClicked(PRO_MONTH)<br>*Interface: PlanViewModel.onEvent* | — | — | — | — |
| 2. Check that a purchase may start | — | Ask the coordinator to start the purchase<br>*Interface: PurchaseCoordinator.beginPurchase* | 1. Receive the plan and the host<br>2. Read the sign-in state<br>3. take the product ld_pro_monthly (base plan monthly) and its offer token of the plan from the loaded product details; set the in-flight flag, BUSY when it is already set; derive the account key from userId<br>*Incoming Interface: PurchaseCoordinator.beginPurchase*<br>*Outgoing Interface: AuthRepository.authState* | — | Return SignedIn(userId)<br>*Interface: AuthRepository.authState* | — |
| 3. Launch the Google Play flow | — | — | 1. Open the Google Play flow of the plan<br>2. decide on the result of the launch; when BillingResult is not OK clear the in-flight flag, return UNAVAILABLE and keep the progress IDLE (A-F13-212)<br>*Interface: PlayBillingAdapter.launchPurchase*<br>*Interface: Not needed* | 1. Receive the plan, the account key and the host<br>2. Launch the billing flow<br>*Incoming Interface: PlayBillingAdapter.launchPurchase*<br>*Outgoing Interface: BillingClient.launchBillingFlow* | — | 1. Start the Google Play flow<br>2. Display the Google Play flow over S13<br>*Interface: BillingClient.launchBillingFlow* |
| 4. Keep the entitlement Free | Render S13 under the Google Play flow<br>*Interface: PlanViewModel.uiState* | 1. Receive LAUNCHED from the collector<br>2. Emit the screen state<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState* | 1. publish progress = LAUNCHED; the entitlement stays Free until the server verifies the purchase<br>2. Emit the progress<br>*Interface: PurchaseCoordinator.progress* | — | — | — |
| → Output State | Google Play flow over S13 | Plan Free, flow launched | 1. Progress LAUNCHED<br>2. not OK: UNAVAILABLE, flag cleared | Flow open for the monthly product | — | Billing flow shown |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_001

#### Sequence: LD_PlayBilling_UC_001_SQ_001 — Start the purchase of the Pro monthly plan   (Scenario: LD_PlayBilling_UC_001_SC_MAIN_001)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=AuthRepository · P7=BillingClient
Input States: PlanScreen = S13 displayed, monthly price from ProductDetails (PRICE_X1); PlanViewModel = Plan Free, purchase not started; PurchaseCoordinator = Progress IDLE; AuthRepository = SignedIn(userId); PlayBillingAdapter = Connected, product details loaded; EntitlementRepository = current: Free
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | tap the purchase button of the Pro monthly plan | — | async |  | Trigger: Touch; S13; the button shows the price of ProductDetails (PRICE_X1); thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | BuyClicked(PRO_MONTH, host); host wraps the Activity of PlanScreen |
| 1.1.1 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.beginPurchase(plan, host) | Plan, BillingHost → PurchaseStart | sync |  | main-safe; plan = PRO_MONTH |
| 1.1.1.1 | PurchaseCoordinator | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.1.1.2 | PurchaseCoordinator | PurchaseCoordinator | take the product ld_pro_monthly (base plan monthly) and its offer token of the plan from the loaded product details; set the in-flight flag, BUSY when it is already set; derive the account key from userId (internal) | — | self |  | no price amount is read from code; the account key is an obfuscated id (A-F13-118) |
| 1.1.1.3 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.launchPurchase(plan, accountKey, host) | Plan, String, BillingHost → PurchaseLaunch | sync |  | plan = PRO_MONTH |
| 1.1.1.3.1 | PlayBillingAdapter | BillingClient | BillingClient.launchBillingFlow(activity, params) | Activity, BillingFlowParams → BillingResult | sync |  | params carry the ProductDetails of ld_pro_monthly (base plan monthly, offer token) and the account key; result OK = flow shown; main thread call |
| 1.1.1.3.1.1 | BillingClient | BillingClient | the Google Play service shows the purchase flow of the monthly product over S13 (internal) | — | self |  | Google Play owns the payment UI; no other payment entry exists (C-2) |
| 1.1.1.4 | PurchaseCoordinator | PurchaseCoordinator | decide on the result of the launch (internal) | — | self | alt [PurchaseLaunch = LAUNCHED (BillingResult OK)] | A-F13-212 |
| 1.1.1.4.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = LAUNCHED; the entitlement stays Free until the server verifies the purchase (internal) | — | self |  | Output: PurchaseCoordinator = LAUNCHED |
| 1.1.1.4.1.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit LAUNCHED; thread=Dispatchers.Default |
| 1.1.1.4.1.1.1 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | plan stays Free; Google Play flow displayed over S13; thread=Main |
| 1.1.1.4.2 | — | — | — | — | — | else [BillingResult is not OK: the flow could not be shown] | A-F13-212 |
| 1.1.1.4.3 | PurchaseCoordinator | PurchaseCoordinator | clear the in-flight flag and return UNAVAILABLE; the progress stays IDLE and S13 shows plan_unavailable (internal) | — | self |  | Output: PurchaseCoordinator = IDLE, no flow, no token |
| 1.1.1.4.4 | — | — | — | — | — | end |  |

##### 3.1.2.1.2 Start Purchase of the Pro Yearly Plan

###### 3.1.2.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_MAIN_002<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_002<br>
**Description:** A signed-in Free user taps the yearly button; the coordinator opens the Google Play flow of the yearly product and the plan stays Free. Trigger: Touch

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | PlayBillingAdapter | AuthRepository | BillingClient |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed, yearly price from ProductDetails (PRICE_X2) | Plan Free, purchase not started | Progress IDLE | Connected, product details loaded | SignedIn(userId) | — |
| 1. Tap the yearly button | 1. Receive the tap<br>2. Send the purchase action<br>*Interface: PlanViewModel.onEvent* | Receive BuyClicked(PRO_YEAR)<br>*Interface: PlanViewModel.onEvent* | — | — | — | — |
| 2. Check that a purchase may start | — | Ask the coordinator to start the purchase<br>*Interface: PurchaseCoordinator.beginPurchase* | 1. Receive the plan and the host<br>2. Read the sign-in state<br>3. take the product ld_pro_yearly (base plan yearly) and its offer token of the plan from the loaded product details; set the in-flight flag, BUSY when it is already set; derive the account key from userId<br>*Incoming Interface: PurchaseCoordinator.beginPurchase*<br>*Outgoing Interface: AuthRepository.authState* | — | Return SignedIn(userId)<br>*Interface: AuthRepository.authState* | — |
| 3. Launch the Google Play flow | — | — | 1. Open the Google Play flow of the plan<br>2. decide on the result of the launch; when BillingResult is not OK clear the in-flight flag, return UNAVAILABLE and keep the progress IDLE (A-F13-212)<br>*Interface: PlayBillingAdapter.launchPurchase*<br>*Interface: Not needed* | 1. Receive the plan, the account key and the host<br>2. Launch the billing flow<br>*Incoming Interface: PlayBillingAdapter.launchPurchase*<br>*Outgoing Interface: BillingClient.launchBillingFlow* | — | 1. Start the Google Play flow<br>2. Display the Google Play flow over S13<br>*Interface: BillingClient.launchBillingFlow* |
| 4. Keep the entitlement Free | Render S13 under the Google Play flow<br>*Interface: PlanViewModel.uiState* | 1. Receive LAUNCHED from the collector<br>2. Emit the screen state<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState* | 1. publish progress = LAUNCHED; the entitlement stays Free until the server verifies the purchase<br>2. Emit the progress<br>*Interface: PurchaseCoordinator.progress* | — | — | — |
| → Output State | Google Play flow over S13 | Plan Free, flow launched | 1. Progress LAUNCHED<br>2. not OK: UNAVAILABLE, flag cleared | Flow open for the yearly product | — | Billing flow shown |

###### 3.1.2.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_002

#### Sequence: LD_PlayBilling_UC_001_SQ_002 — Start the purchase of the Pro yearly plan   (Scenario: LD_PlayBilling_UC_001_SC_MAIN_002)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=AuthRepository · P7=BillingClient
Input States: PlanScreen = S13 displayed, yearly price from ProductDetails (PRICE_X2); PlanViewModel = Plan Free, purchase not started; PurchaseCoordinator = Progress IDLE; AuthRepository = SignedIn(userId); PlayBillingAdapter = Connected, product details loaded; EntitlementRepository = current: Free
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | tap the purchase button of the Pro yearly plan | — | async |  | Trigger: Touch; S13; the button shows the price of ProductDetails (PRICE_X2); thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | BuyClicked(PRO_YEAR, host); host wraps the Activity of PlanScreen |
| 1.1.1 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.beginPurchase(plan, host) | Plan, BillingHost → PurchaseStart | sync |  | main-safe; plan = PRO_YEAR |
| 1.1.1.1 | PurchaseCoordinator | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.1.1.2 | PurchaseCoordinator | PurchaseCoordinator | take the product ld_pro_yearly (base plan yearly) and its offer token of the plan from the loaded product details; set the in-flight flag, BUSY when it is already set; derive the account key from userId (internal) | — | self |  | no price amount is read from code; the account key is an obfuscated id (A-F13-118) |
| 1.1.1.3 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.launchPurchase(plan, accountKey, host) | Plan, String, BillingHost → PurchaseLaunch | sync |  | plan = PRO_YEAR |
| 1.1.1.3.1 | PlayBillingAdapter | BillingClient | BillingClient.launchBillingFlow(activity, params) | Activity, BillingFlowParams → BillingResult | sync |  | params carry the ProductDetails of ld_pro_yearly (base plan yearly, offer token) and the account key; result OK = flow shown; main thread call |
| 1.1.1.3.1.1 | BillingClient | BillingClient | the Google Play service shows the purchase flow of the yearly product over S13 (internal) | — | self |  | Google Play owns the payment UI; no other payment entry exists (C-2) |
| 1.1.1.4 | PurchaseCoordinator | PurchaseCoordinator | decide on the result of the launch (internal) | — | self | alt [PurchaseLaunch = LAUNCHED (BillingResult OK)] | A-F13-212 |
| 1.1.1.4.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = LAUNCHED; the entitlement stays Free until the server verifies the purchase (internal) | — | self |  | Output: PurchaseCoordinator = LAUNCHED |
| 1.1.1.4.1.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit LAUNCHED; thread=Dispatchers.Default |
| 1.1.1.4.1.1.1 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | plan stays Free; Google Play flow displayed over S13; thread=Main |
| 1.1.1.4.2 | — | — | — | — | — | else [BillingResult is not OK: the flow could not be shown] | A-F13-212 |
| 1.1.1.4.3 | PurchaseCoordinator | PurchaseCoordinator | clear the in-flight flag and return UNAVAILABLE; the progress stays IDLE and S13 shows plan_unavailable (internal) | — | self |  | Output: PurchaseCoordinator = IDLE, no flow, no token |
| 1.1.1.4.4 | — | — | — | — | — | end |  |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Return to S13 When the User Cancels the Purchase Flow

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_003<br>
**Description:** The user cancels the Google Play flow; the adapter reports Canceled, the coordinator goes back to IDLE, no verification request is sent and S13 shows no message. Trigger: Touch

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | PlayBillingAdapter | BillingClient |
| --- | --- | --- | --- | --- | --- |
| Input State | Google Play flow over S13 | Plan Free, flow launched | Progress LAUNCHED | Flow open | — |
| 1. Cancel the flow | — | — | — | — | Close the flow and keep the result<br>*Interface: Not needed* |
| 2. Map the result | — | — | — | 1. Receive the result<br>2. map the result to PurchaseEvent.Canceled and send it to the buffered channel; no purchase token exists<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* | Call the purchases listener<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* |
| 3. Return to S13 | Render S13 without a message<br>*Interface: PlanViewModel.uiState* | 1. Receive IDLE from the collector<br>2. Emit the screen state<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState* | 1. Receive Canceled from the collector<br>2. publish progress = IDLE and clear the in-flight flag; no token to verify, so BillingApiClient.verifyPurchase is not called<br>3. Emit the progress<br>*Incoming Interface: PlayBillingAdapter.purchaseUpdates*<br>*Outgoing Interface: PurchaseCoordinator.progress* | Emit the purchase event<br>*Interface: PlayBillingAdapter.purchaseUpdates* | — |
| → Output State | S13 with 2 enabled buttons, no message | Plan Free, no message | Progress IDLE; 0 verification requests | Flow closed (canceled) | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_003

#### Sequence: LD_PlayBilling_UC_001_SQ_003 — Return to S13 when the user cancels the purchase flow   (Scenario: LD_PlayBilling_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=BillingClient
Input States: PlanScreen = Google Play flow over S13; PurchaseCoordinator = Progress LAUNCHED; PlayBillingAdapter = Flow open; EntitlementRepository = current: Free; PlanViewModel = Plan Free, flow launched
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | BillingClient | cancel the Google Play purchase flow | — | async |  | Trigger: Touch; Google Play flow displayed over S13; responseCode USER_CANCELED |
| 1.1 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated(billingResult, purchases) | BillingResult, List<Purchase>? → Unit | async |  | responseCode USER_CANCELED; purchases null; thread=library callback |
| 1.1.1 | PlayBillingAdapter | PlayBillingAdapter | map the result to PurchaseEvent.Canceled and send it to the buffered channel; no purchase token exists (internal) | — | self |  | the callback does no other work |
| 1.1.2 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates() | — → PurchaseEvent | async |  | emit Canceled; thread=Dispatchers.Default |
| 1.1.2.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = IDLE and clear the in-flight flag; no token to verify, so BillingApiClient.verifyPurchase is not called (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |
| 1.1.2.1.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit IDLE; thread=Dispatchers.Default |
| 1.1.2.1.1.1 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | no message, both purchase buttons enabled, plan Free; thread=Main |

#### 3.1.2.3 Edge Scenario

*None defined.*

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Disable Purchase When Google Play Billing Cannot Return Product Details

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_004<br>
**Description:** S13 asks for the plans; Google Play cannot answer, so the adapter fails, the ViewModel disables both buttons, shows no price and one unavailability message and keeps the benefits table. Trigger: System

| Step | PlanScreen | PlanViewModel | QuotaService | PurchaseCoordinator | PlayBillingAdapter | AppDispatchers | BillingClient |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 opening | State not built | Pure rules | Progress IDLE | Service not connected or no product details | — | — |
| 1. Load the plans | Send the screen-opened action<br>*Interface: PlanViewModel.onEvent* | 1. Receive ScreenOpened<br>2. Ask for the products and their prices<br>*Incoming Interface: PlanViewModel.onEvent*<br>*Outgoing Interface: PurchaseCoordinator.plans* | — | 1. Receive the request<br>2. Ask the adapter for the ProductDetails<br>*Incoming Interface: PurchaseCoordinator.plans*<br>*Outgoing Interface: PlayBillingAdapter.productDetails* | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Query the product details<br>*Incoming Interface: PlayBillingAdapter.productDetails*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: BillingClient.queryProductDetailsAsync* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Answer without product details<br>*Interface: BillingClient.queryProductDetailsAsync* |
| 2. Detect the failure | — | — | — | — | map the failed response to Result.failure(ProductDetailsUnavailable)<br>*Interface: Not needed* | — | — |
| 3. Keep the benefits table | — | Read the six benefit rows<br>*Interface: QuotaService.benefits* | Return the six rows<br>*Interface: QuotaService.benefits* | — | — | — | — |
| 4. Disable the purchase | Render S13 with the message<br>*Interface: PlanViewModel.uiState* | 1. build the state: buyEnabled = false, no price labels, messageKey = plan_unavailable, no other payment entry<br>2. Emit the screen state<br>*Interface: PlanViewModel.uiState* | — | — | — | — | — |
| → Output State | 2 disabled buttons, no price, 1 message, 6-row table | Message plan_unavailable, buyEnabled = false | Six rows still given | 0 purchase flows launched | Result.failure | — | No product details returned |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_004

#### Sequence: LD_PlayBilling_UC_001_SQ_004 — Disable the purchase when Google Play Billing cannot return product details   (Scenario: LD_PlayBilling_UC_001_SC_EXCEPTION_001)
Participants: P1=PlanScreen · P2=PlanViewModel · P3=QuotaService · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=AppDispatchers · P7=BillingClient
Input States: PlanScreen = S13 opening; PlanViewModel = State not built; PurchaseCoordinator = Progress IDLE; PlayBillingAdapter = Service not connected or no product details; EntitlementRepository = current: Free; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | ScreenOpened; Trigger: System; S13 opens while Google Play Billing is unavailable |
| 1.1 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.1 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.productDetails() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.1.1 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the callback bridge |
| 1.1.1.2 | PlayBillingAdapter | BillingClient | BillingClient.queryProductDetailsAsync(params, listener) | QueryProductDetailsParams, ProductDetailsResponseListener → Unit | sync |  | service not connected, no network or empty list: response code is not OK; thread=Dispatchers.IO |
| 1.1.1.3 | PlayBillingAdapter | PlayBillingAdapter | map the failed response to Result.failure(ProductDetailsUnavailable) (internal) | — | self |  | failure detected here; no retry loop (A-F13-103) |
| 1.2 | PlanViewModel | QuotaService | QuotaService.benefits() | — → List<BenefitRow> | sync |  | the table does not depend on Google Play |
| 1.3 | PlanViewModel | PlanViewModel | build the state: buyEnabled = false, no price labels, messageKey = plan_unavailable, no other payment entry (internal) | — | self |  | Output: PlanViewModel = purchase unavailable |
| 1.4 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | 2 disabled buttons, no price, 1 unavailability message, 6 benefit rows; thread=Main |

##### 3.1.2.4.2 Keep Free Plan When the Purchase Flow Returns an Error

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_005<br>
**Description:** Google Play returns an error result; the adapter reports Failed, the coordinator publishes FAILED, S13 shows one failure message and no verification request is sent. Trigger: System

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | PlayBillingAdapter | BillingClient |
| --- | --- | --- | --- | --- | --- |
| Input State | Google Play flow over S13 | Plan Free, flow launched | Progress LAUNCHED | Flow open | — |
| 1. Google Play returns an error | — | — | — | — | Close the flow and keep the result<br>*Interface: Not needed* |
| 2. Map the result | — | — | — | 1. Receive the result<br>2. map the result to PurchaseEvent.Failed(code) and send it to the buffered channel; no purchase token exists<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* | Call the purchases listener<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* |
| 3. Return to S13 | Show the failure message once as a snackbar and render S13 without a message<br>*Interface: PlanViewModel.uiState*<br>*Interface: PlanViewModel.effects* | 1. Receive FAILED from the collector<br>2. map FAILED to one ShowSnackbar(plan_purchase_failed) effect and keep both buttons enabled<br>3. Emit the screen state<br>4. Emit the one-shot effect<br>5. Ask the coordinator to return to IDLE once the message was shown<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState*<br>*Outgoing Interface: PlanViewModel.effects*<br>*Outgoing Interface: PurchaseCoordinator.clearTerminal* | 1. Receive Failed(code) from the collector<br>2. publish progress = FAILED and clear the in-flight flag; error detected in the listener, handled here; no token, so no verification and no acknowledge<br>3. Emit the progress<br>4. Receive the clear request and publish progress = IDLE<br>*Incoming Interface: PlayBillingAdapter.purchaseUpdates*<br>*Outgoing Interface: PurchaseCoordinator.progress*<br>*Incoming Interface: PurchaseCoordinator.clearTerminal* | Emit the purchase event<br>*Interface: PlayBillingAdapter.purchaseUpdates* | — |
| → Output State | S13 with 1 snackbar plan_purchase_failed and 2 enabled buttons | One snackbar effect plan_purchase_failed; no message left in the state | Progress FAILED, then IDLE after the message; 0 verification requests | Flow closed (error) | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_005

#### Sequence: LD_PlayBilling_UC_001_SQ_005 — Keep the Free plan when the purchase flow returns an error   (Scenario: LD_PlayBilling_UC_001_SC_EXCEPTION_002)
Participants: P1=System · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=BillingClient
Input States: PlanScreen = Google Play flow over S13; PurchaseCoordinator = Progress LAUNCHED; PlayBillingAdapter = Flow open; EntitlementRepository = current: Free; PlanViewModel = Plan Free, flow launched
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | BillingClient | return an error result for the purchase | — | async |  | Trigger: System; Google Play flow displayed over S13; responseCode ERROR (not a user cancellation) |
| 1.1 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated(billingResult, purchases) | BillingResult, List<Purchase>? → Unit | async |  | responseCode ERROR (not a user cancellation); purchases null; thread=library callback |
| 1.1.1 | PlayBillingAdapter | PlayBillingAdapter | map the result to PurchaseEvent.Failed(code) and send it to the buffered channel; no purchase token exists (internal) | — | self |  | the callback does no other work |
| 1.1.2 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates() | — → PurchaseEvent | async |  | emit Failed(code); thread=Dispatchers.Default |
| 1.1.2.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = FAILED and clear the in-flight flag; error detected in the listener, handled here; no token, so no verification and no acknowledge (internal) | — | self |  | Output: PurchaseCoordinator = FAILED |
| 1.1.2.1.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit FAILED; thread=Dispatchers.Default |
| 1.1.2.1.1.1 | PlanViewModel | PlanViewModel | map FAILED to one ShowSnackbar(plan_purchase_failed) effect and keep both buttons enabled (internal) | — | self |  | A-F13-121 |
| 1.1.2.1.1.2 | PlanViewModel | PlanScreen | PlanViewModel.effects() | — → PlanUiEffect | async |  | ShowSnackbar(plan_purchase_failed) once; thread=Main |
| 1.1.2.1.1.3 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.clearTerminal() | — → Unit | sync |  | called once the effect is emitted: a terminal state is shown once (A-F13-212) |
| 1.1.2.1.1.3.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = IDLE (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |
| 1.1.2.1.1.5 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | plan Free, 2 enabled buttons, no message left in the state; thread=Main |

##### 3.1.2.4.3 Prohibit Payment Entries Other Than Google Play Billing

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_006<br>
**Description:** S13 is built from two plan options only; the screen renders exactly two Google Play buttons and no state field, component or route leads to VietQR, PayOS, SePay, an activation code or a web page. Trigger: Touch

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | EntitlementRepository |
| --- | --- | --- | --- | --- |
| Input State | S13 not displayed | State not built | Plans from Google Play only | Any plan |
| 1. Open S13 | 1. Compose the screen<br>2. Collect the screen state<br>*Interface: PlanViewModel.uiState* | 1. Provide the state with 2 plan options<br>2. Read the current plan<br>*Incoming Interface: PlanViewModel.uiState*<br>*Outgoing Interface: EntitlementRepository.current* | — | Return the plan<br>*Interface: EntitlementRepository.current* |
| 2. Read the plan options | — | Ask for the plan options<br>*Interface: PurchaseCoordinator.plans* | Return the monthly and yearly product<br>*Interface: PurchaseCoordinator.plans* | — |
| 3. Offer only Google Play | — | — | Offer only the Google Play route<br>*Interface: Not needed* | — |
| 4. Render the payment entries | Render only the two Google Play buttons<br>*Interface: Not needed* | — | — | — |
| → Output State | 2 Google Play payment entries, 0 external payment elements | State holds 2 PlanOption entries and no other payment field | Only PlayBillingAdapter is used for payment | Plan unchanged |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_006

#### Sequence: LD_PlayBilling_UC_001_SQ_006 — Prohibit payment entries other than Google Play Billing   (Scenario: LD_PlayBilling_UC_001_SC_EXCEPTION_003)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=EntitlementRepository
Input States: PlanScreen = S13 not displayed; PlanViewModel = State not built; PurchaseCoordinator = Plans from Google Play only; EntitlementRepository = Any plan
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | open S13 Nâng cấp Pro | — | async |  | Trigger: Touch; inspection of S13 and of S01 to S14 |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.uiState() | — → StateFlow<PlanUiState> | sync |  | the state has plans: List<PlanOption> (2 entries) and no field for another payment method |
| 1.1.1 | PlanViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for the marker; no payment data |
| 1.1.2 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans() | — → Result<List<PlanProduct>> | sync |  | products come from Google Play only |
| 1.1.2.1 | PurchaseCoordinator | PurchaseCoordinator | offer no payment route except PlayBillingAdapter.launchPurchase (internal) | — | self |  | Output: PurchaseCoordinator = Google Play only |
| 1.2 | PlanScreen | PlanScreen | render exactly two purchase buttons that send BuyClicked and nothing else: no QR code, no VietQR, PayOS or SePay link, no activation-code field, no web purchase link (internal) | — | self |  | no such element exists in S01 to S14; there is no payment code path outside PlayBillingAdapter (C-2, PD-03) |

##### 3.1.2.4.4 Show the Sign-in Gate When a Guest Taps a Pro Purchase Button

###### 3.1.2.4.4.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_001_SC_EXCEPTION_004<br>
**Sequence ID:** LD_PlayBilling_UC_001_SQ_007<br>
**Description:** A guest taps a purchase button; the coordinator returns SIGN_IN_REQUIRED, no Google Play flow and no verification request happen, and S13 shows the sign-in gate over its content. Trigger: Touch

| Step | PlanScreen | SignInGateDialog | PlanViewModel | PurchaseCoordinator | ReturnTargetStore | AuthRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed, 2 enabled buttons, prices from ProductDetails | Not shown | Plan Free | Progress IDLE | — | Guest (no JWT) |
| 1. Tap a purchase button | 1. Receive the tap<br>2. Send the purchase action<br>*Interface: PlanViewModel.onEvent* | — | Receive BuyClicked<br>*Interface: PlanViewModel.onEvent* | — | — | — |
| 2. Check the sign-in state | — | — | Ask the coordinator to start the purchase<br>*Interface: PurchaseCoordinator.beginPurchase* | 1. Receive the plan and the host<br>2. Read the sign-in state<br>3. return SIGN_IN_REQUIRED: PlayBillingAdapter.launchPurchase is not called, no token exists, no request is sent<br>*Incoming Interface: PurchaseCoordinator.beginPurchase*<br>*Outgoing Interface: AuthRepository.authState* | — | Return Guest<br>*Interface: AuthRepository.authState* |
| 3. Show the gate | 1. Render S13 with the gate<br>2. Remember the return target<br>3. Host the sign-in gate<br>*Incoming Interface: PlanViewModel.uiState*<br>*Outgoing Interface: SignInGateDialog.host*<br>*Outgoing Interface: ReturnTargetStore.remember* | Show the gate over S13<br>*Interface: SignInGateDialog.host* | 1. set showSignInGate = true; the plan stays Free<br>2. Emit the screen state<br>*Interface: PlanViewModel.uiState* | — | Keep NavTarget(plan, null) in RAM<br>*Interface: ReturnTargetStore.remember* | — |
| → Output State | S13 with the gate over the benefits table | Gate shown with Đăng nhập and Để sau | showSignInGate = true | Not started; 0 flows, 0 tokens, 0 requests | NavTarget(plan, null) kept for the return after the sign-in | — |

###### 3.1.2.4.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_001_SQ_007

#### Sequence: LD_PlayBilling_UC_001_SQ_007 — Show the sign-in gate when a guest taps a Pro purchase button   (Scenario: LD_PlayBilling_UC_001_SC_EXCEPTION_004)
Participants: P1=User · P2=PlanScreen · P3=SignInGateDialog · P4=PlanViewModel · P5=PurchaseCoordinator · P6=ReturnTargetStore · P7=AuthRepository
Input States: PlanScreen = S13 displayed, 2 enabled buttons, prices from ProductDetails; PlanViewModel = Plan Free; PurchaseCoordinator = Progress IDLE; AuthRepository = Guest (no JWT); EntitlementRepository = Current plan Free; SignInGateDialog = Not shown
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | tap the purchase button of a Pro plan | — | async |  | Trigger: Touch; S13; guest mode; thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | BuyClicked(plan, host) |
| 1.1.1 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.beginPurchase(plan, host) | Plan, BillingHost → PurchaseStart | sync |  | main-safe |
| 1.1.1.1 | PurchaseCoordinator | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value Guest: no Supabase Auth session, no JWT |
| 1.1.1.2 | PurchaseCoordinator | PurchaseCoordinator | return SIGN_IN_REQUIRED: PlayBillingAdapter.launchPurchase is not called, no token exists, no request is sent (internal) | — | self |  | Output: PurchaseCoordinator = Not started |
| 1.1.2 | PlanViewModel | PlanViewModel | set showSignInGate = true; the plan stays Free (internal) | — | self |  | Output: PlanViewModel = sign-in gate shown |
| 1.1.3 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | showSignInGate = true, benefits table kept; thread=Main |
| 1.1.3.1 | PlanScreen | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | keeps NavTarget(plan, null) before the gate opens, so that the sign-in returns to S13 (A-SP-60) |
| 1.1.3.2 | PlanScreen | SignInGateDialog | SignInGateDialog.host(returnTarget, callback) | NavTarget, GateCallback → Unit | sync |  | returnTarget = NavTarget(plan, null); texts Cần đăng nhập để dùng tính năng này, Đăng nhập, Để sau (F01); after the sign-in the app returns to S13 and does not start the purchase by itself (A-F13-215) |

---

### 3.1.3 PlayBilling – Verify Purchase and Activate Pro

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PlayBilling_UC_002<br>
**Description:** The SW shall send each completed Google Play purchase of a Pro product to the verify-purchase Edge Function and shall activate the Pro entitlement only after the server confirms the purchase.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Activate Pro After Server Verification

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_PlayBilling_UC_002_SQ_001<br>
**Description:** A completed purchase is sent to verify-purchase; after the server confirms it the cache is written, Pro is published, the purchase is acknowledged and S13 shows Pro with both buttons disabled. Trigger: System

| Step | PlanScreen | PlanViewModel | QuotaService | PurchaseCoordinator | EntitlementRepository | PlayBillingAdapter | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | BillingClient | EncryptedSharedPreferences | verify-purchase | SubscriptionDb | GooglePlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed, flow just closed | Plan Free | — | Progress LAUNCHED | Current plan Free | Purchase completed in Google Play | Idle | — | SignedIn(userId) | Online | — | — | — | — | Idle | No subscription for the token | — |
| 1. Receive the purchased result | — | — | — | 1. Receive Purchased from the collector<br>2. take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers<br>*Interface: PlayBillingAdapter.purchaseUpdates* | — | 1. Receive the purchased result<br>2. map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel<br>3. Emit the purchase event<br>*Incoming Interface: PlayBillingAdapter.onPurchasesUpdated*<br>*Outgoing Interface: PlayBillingAdapter.purchaseUpdates* | — | — | — | — | — | — | Call the purchases listener<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* | — | — | — | — |
| 2. Check before sending | — | — | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. Read the current time<br>4. fewer than 10 verification requests in the last 60 s; the account key of the purchase equals the key of userId<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return SignedIn(userId)<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — |
| 3. Verify on the server | — | — | — | Send the purchase token to the server<br>*Interface: BillingApiClient.verifyPurchase* | — | — | 1. Receive the verification request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function<br>*Incoming Interface: BillingApiClient.verifyPurchase*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: VerifyPurchaseFunction.invoke* | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the request with the JWT<br>2. verify the JWT and take the user id; check the limit of 10 requests per minute for the user<br>3. Ask Google Play for the token state<br>4. Look for a record of the token<br>5. Record the subscription as active<br>*Incoming Interface: VerifyPurchaseFunction.invoke*<br>*Outgoing Interface: GooglePlay.getSubscription*<br>*Outgoing Interface: SubscriptionDb.findByToken*<br>*Outgoing Interface: SubscriptionDb.upsertSubscription* | 1. Return no record<br>2. Write the subscription row<br>*Interface: SubscriptionDb.findByToken*<br>*Interface: SubscriptionDb.upsertSubscription* | Return the subscription state<br>*Interface: GooglePlay.getSubscription* |
| 4. Activate Pro | Render the Pro plan<br>*Interface: PlanViewModel.uiState* | 1. Receive Pro from the collector<br>2. Emit the screen state<br>*Incoming Interface: EntitlementRepository.current*<br>*Outgoing Interface: PlanViewModel.uiState* | Return Pro for an active subscription<br>*Interface: QuotaService.resolveFromServer* | Hand over the confirmed subscription<br>*Interface: EntitlementRepository.applyVerified* | 1. Receive the confirmed subscription<br>2. Take the Mutex and raise the refresh epoch; read the current time and the monotonic clock<br>3. Write the entitlement cache<br>4. publish current = Pro with expires_at and verified_at and schedule the 7-day expiry timer<br>5. Emit the plan<br>6. Resolve the plan from the confirmed record<br>*Incoming Interface: EntitlementRepository.applyVerified*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: EntitlementCache.write*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: TimeSource.elapsedNanos*<br>*Outgoing Interface: QuotaService.resolveFromServer* | — | — | 1. Receive the entry<br>2. Pick the IO dispatcher<br>3. Write the encrypted entry<br>*Incoming Interface: EntitlementCache.write*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* | — | — | — |
| 5. Acknowledge to Google Play | — | — | — | 1. Acknowledge the purchase<br>2. publish progress = IDLE and clear the in-flight flag: the purchase is verified and acknowledged<br>*Interface: PlayBillingAdapter.acknowledge* | — | 1. Receive the token<br>2. Acknowledge the purchase<br>*Incoming Interface: PlayBillingAdapter.acknowledge*<br>*Outgoing Interface: BillingClient.acknowledgePurchase* | — | — | — | — | — | — | Confirm the purchase to Google Play<br>*Interface: BillingClient.acknowledgePurchase* | — | — | — | — |
| → Output State | Current plan Pro, 2 purchase buttons disabled | Plan Pro | Pro (SERVER_ACTIVE) | Progress IDLE after VERIFYING | Pro with expires_at and verified_at | Purchase acknowledged | SubscriptionRecord returned | Entry written with verified_at and 7-day validity | — | — | — | — | — | — | Token verified for the user | subscriptions: active, expires_at, verified_at | Subscription state ACTIVE returned |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_002_SQ_001

#### Sequence: LD_PlayBilling_UC_002_SQ_001 — Activate Pro after server verification   (Scenario: LD_PlayBilling_UC_002_SC_MAIN_001)
Participants: P1=PlanScreen · P2=PlanViewModel · P3=QuotaService · P4=PurchaseCoordinator · P5=EntitlementRepository · P6=PlayBillingAdapter · P7=BillingApiClient · P8=EntitlementCache · P9=AuthRepository · P10=NetworkMonitor · P11=TimeSource · P12=AppDispatchers · P13=BillingClient · P14=EncryptedSharedPreferences · P15=verify-purchase · P16=SubscriptionDb · P17=GooglePlay
Input States: PlayBillingAdapter = Purchase completed in Google Play; PurchaseCoordinator = Progress LAUNCHED; EntitlementRepository = Current plan Free; AuthRepository = SignedIn(userId); NetworkMonitor = Online; BillingApiClient = Idle; verify-purchase = Idle; SubscriptionDb = No subscription for the token; PlanViewModel = Plan Free; PlanScreen = S13 displayed, flow just closed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated(billingResult, purchases) | BillingResult, List<Purchase>? → Unit | async |  | Trigger: System; the Play flow closed with responseCode OK and one PURCHASED purchase of a Pro product (token, product id, account key); thread=library callback |
| 1.1 | PlayBillingAdapter | PlayBillingAdapter | map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel (internal) | — | self |  | the callback does no other work |
| 1.2 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates() | — → PurchaseEvent | async |  | emit Purchased; thread=Dispatchers.Default |
| 1.2.1 | PurchaseCoordinator | PurchaseCoordinator | take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers (internal) | — | self |  | Output: PurchaseCoordinator = VERIFYING |
| 1.2.2 | PurchaseCoordinator | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.2.3 | PurchaseCoordinator | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.2.4 | PurchaseCoordinator | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stamp for the limit of 10 requests per minute |
| 1.2.5 | PurchaseCoordinator | PurchaseCoordinator | fewer than 10 verification requests in the last 60 s; the account key of the purchase equals the key of userId (internal) | — | self |  | A-F13-118, A-F13-120 |
| 1.2.6 | PurchaseCoordinator | BillingApiClient | BillingApiClient.verifyPurchase(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | token, product id and account key; budget: whole verification at most 10 s |
| 1.2.6.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.2.6.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.2.6.3 | BillingApiClient | verify-purchase | VerifyPurchaseFunction.invoke(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | POST with Authorization Bearer JWT, product_id and account_key; thread=Dispatchers.IO |
| 1.2.6.3.1 | verify-purchase | verify-purchase | verify the JWT and take the user id; check the limit of 10 requests per minute for the user (internal) | — | self |  | 401 when the JWT is invalid, 429 over the limit |
| 1.2.6.3.2 | verify-purchase | GooglePlay | GooglePlay.getSubscription(purchaseToken) | String → Result<PlaySubscriptionState> | sync |  | state ACTIVE, expiresAt, account key equals the JWT user |
| 1.2.6.3.3 | verify-purchase | SubscriptionDb | SubscriptionDb.findByToken(purchaseToken) | String → SubscriptionRecord? | sync |  | null: the token is not bound to any user yet |
| 1.2.6.3.4 | verify-purchase | SubscriptionDb | SubscriptionDb.upsertSubscription(record) | SubscriptionUpsert → Result<SubscriptionRecord> | sync |  | plan pro_month or pro_year from product_id ld_pro_monthly or ld_pro_yearly, status active, expires_at, verified_at = now; service role |
| 1.2.7 | PurchaseCoordinator | EntitlementRepository | EntitlementRepository.applyVerified(subscription) | SubscriptionRecord → Entitlement | sync |  | only after the server confirmed; the same Pro rule as the server read: status active or canceled and expires_at after now (A-F13-205) |
| 1.2.7.1 | EntitlementRepository | EntitlementRepository | take the Mutex and raise the refresh epoch, so that a server read started before this answer is dropped (internal) | — | self |  | A-F13-209 |
| 1.2.7.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | device receipt time becomes verified_at of the cache (A-F13-115) |
| 1.2.7.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic mark stored with the entry (A-F13-217) |
| 1.2.7.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | status active and expires_at after now: Pro (SERVER_ACTIVE) (A-F13-205) |
| 1.2.7.5 | EntitlementRepository | EntitlementCache | EntitlementCache.write(entry) | CachedEntitlement → Unit | sync |  | plan, expiresAtMs, verifiedAtMs = now, expired = false; valid for 7 days |
| 1.2.7.5.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.2.7.5.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2.7.6 | EntitlementRepository | EntitlementRepository | publish current = Pro with expires_at and verified_at and schedule the 7-day expiry timer (internal) | — | self |  | Output: EntitlementRepository = Pro with expires_at and verified_at |
| 1.2.7.6.1 | EntitlementRepository | PlanViewModel | EntitlementRepository.current() | — → Entitlement | async |  | emit Pro; thread=Dispatchers.Default |
| 1.2.7.6.1.1 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | current plan Pro, both purchase buttons disabled; thread=Main |
| 1.2.8 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.acknowledge(purchaseToken) | String → Result<Unit> | sync |  | after the server confirmed (A-F13-119) |
| 1.2.8.1 | PlayBillingAdapter | BillingClient | BillingClient.acknowledgePurchase(params, listener) | AcknowledgePurchaseParams, AcknowledgePurchaseResponseListener → Unit | sync |  | thread=Dispatchers.IO |
| 1.2.9 | PurchaseCoordinator | PurchaseCoordinator | publish progress = IDLE and clear the in-flight flag: the purchase is verified and acknowledged (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |

#### 3.1.3.2 Alternate Scenario

*None defined.*

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

##### 3.1.3.4.1 Keep Free Plan When the Server Rejects the Purchase

###### 3.1.3.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PlayBilling_UC_002_SQ_002<br>
**Description:** verify-purchase rejects the token; the client maps it to Rejected, does not acknowledge, keeps Free and S13 shows one message that the purchase could not be verified. Trigger: System

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | PlayBillingAdapter | BillingApiClient | AuthRepository | AppDispatchers | BillingClient | verify-purchase | GooglePlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed | Plan Free | Progress LAUNCHED | Purchase completed in Google Play | Idle | SignedIn(userId) | — | — | Idle | — |
| 1. Receive the purchased result | — | — | 1. Receive Purchased from the collector<br>2. take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers<br>*Interface: PlayBillingAdapter.purchaseUpdates* | 1. Receive the purchased result<br>2. map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel<br>3. Emit the purchase event<br>*Incoming Interface: PlayBillingAdapter.onPurchasesUpdated*<br>*Outgoing Interface: PlayBillingAdapter.purchaseUpdates* | — | — | — | Call the purchases listener<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* | — | — |
| 2. Ask the server | — | — | Send the purchase token to the server<br>*Interface: BillingApiClient.verifyPurchase* | — | 1. Receive the verification request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function<br>*Incoming Interface: BillingApiClient.verifyPurchase*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: VerifyPurchaseFunction.invoke* | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | 1. Receive the request with the JWT<br>2. verify the JWT and take the user id; check the limit of 10 requests per minute for the user<br>3. Ask Google Play for the token state<br>*Incoming Interface: VerifyPurchaseFunction.invoke*<br>*Outgoing Interface: GooglePlay.getSubscription* | Return a state that is not valid<br>*Interface: GooglePlay.getSubscription* |
| 3. The server rejects | — | — | — | — | map 403 or 422 to VerifyError.Rejected(reason)<br>*Interface: Not needed* | — | — | — | answer 422 (403 for an account mismatch); SubscriptionDb.upsertSubscription is not called, so no record becomes active<br>*Interface: Not needed* | — |
| 4. Keep Free and tell the user | Show the message once as a snackbar and render S13 without a message<br>*Interface: PlanViewModel.uiState*<br>*Interface: PlanViewModel.effects* | 1. Receive REJECTED from the collector<br>2. map REJECTED to one ShowSnackbar(plan_verify_rejected) effect<br>3. Emit the screen state<br>4. Emit the one-shot effect<br>5. Ask the coordinator to return to IDLE once the message was shown<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState*<br>*Outgoing Interface: PlanViewModel.effects*<br>*Outgoing Interface: PurchaseCoordinator.clearTerminal* | 1. publish progress = REJECTED and clear the in-flight flag; no acknowledge; the plan stays Free; the purchase stays unacknowledged in Google Play (A-F13-119)<br>2. Emit the progress<br>3. Receive the clear request and publish progress = IDLE<br>*Interface: PurchaseCoordinator.progress*<br>*Incoming Interface: PurchaseCoordinator.clearTerminal* | — | — | — | — | — | — | — |
| → Output State | 1 snackbar that the purchase could not be verified; no message left in the state | One snackbar effect plan_verify_rejected | Progress REJECTED, then IDLE after the message | No acknowledge | VerifyError.Rejected | — | — | — | Token rejected, nothing written | State not purchased or account mismatch |

###### 3.1.3.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_002_SQ_002

#### Sequence: LD_PlayBilling_UC_002_SQ_002 — Keep the Free plan when the server rejects the purchase   (Scenario: LD_PlayBilling_UC_002_SC_EXCEPTION_001)
Participants: P1=PlanScreen · P2=PlanViewModel · P3=PurchaseCoordinator · P4=PlayBillingAdapter · P5=BillingApiClient · P6=AuthRepository · P7=AppDispatchers · P8=BillingClient · P9=verify-purchase · P10=GooglePlay
Input States: PlayBillingAdapter = Purchase completed in Google Play; PurchaseCoordinator = Progress LAUNCHED; AuthRepository = SignedIn(userId); NetworkMonitor = Online; BillingApiClient = Idle; verify-purchase = Idle; PlanViewModel = Plan Free; PlanScreen = S13 displayed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated(billingResult, purchases) | BillingResult, List<Purchase>? → Unit | async |  | Trigger: System; the Play flow closed with responseCode OK and one PURCHASED purchase of a Pro product (token, product id, account key); thread=library callback |
| 1.1 | PlayBillingAdapter | PlayBillingAdapter | map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel (internal) | — | self |  | the callback does no other work |
| 1.2 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates() | — → PurchaseEvent | async |  | emit Purchased; thread=Dispatchers.Default |
| 1.2.1 | PurchaseCoordinator | PurchaseCoordinator | take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers (internal) | — | self |  | Output: PurchaseCoordinator = VERIFYING |
| 1.2.2 | PurchaseCoordinator | BillingApiClient | BillingApiClient.verifyPurchase(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | token, product id and account key |
| 1.2.2.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.2.2.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.2.2.3 | BillingApiClient | verify-purchase | VerifyPurchaseFunction.invoke(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | POST with Authorization Bearer JWT, product_id and account_key; thread=Dispatchers.IO |
| 1.2.2.3.1 | verify-purchase | verify-purchase | verify the JWT and take the user id; check the limit of 10 requests per minute for the user (internal) | — | self |  | the call is allowed |
| 1.2.2.3.2 | verify-purchase | GooglePlay | GooglePlay.getSubscription(purchaseToken) | String → Result<PlaySubscriptionState> | sync |  | the token is not a valid purchase, or the account key differs from the JWT user |
| 1.2.2.3.3 | verify-purchase | verify-purchase | answer 422 (403 for an account mismatch); SubscriptionDb.upsertSubscription is not called, so no record becomes active (internal) | — | self |  | rejection is detected here |
| 1.2.2.4 | BillingApiClient | BillingApiClient | map 403 or 422 to VerifyError.Rejected(reason) (internal) | — | self |  | a definitive answer, not a transient error |
| 1.2.3 | PurchaseCoordinator | PurchaseCoordinator | publish progress = REJECTED and clear the in-flight flag; no acknowledge; the plan stays Free; the purchase stays unacknowledged in Google Play (A-F13-119) (internal) | — | self |  | Output: PurchaseCoordinator = REJECTED |
| 1.2.3.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit REJECTED; thread=Dispatchers.Default |
| 1.2.3.1.1 | PlanViewModel | PlanViewModel | map REJECTED to one ShowSnackbar(plan_verify_rejected) effect (internal) | — | self |  | A-F13-121 |
| 1.2.3.1.2 | PlanViewModel | PlanScreen | PlanViewModel.effects() | — → PlanUiEffect | async |  | ShowSnackbar(plan_verify_rejected) once; thread=Main |
| 1.2.3.1.3 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.clearTerminal() | — → Unit | sync |  | called once the effect is emitted: a terminal state is shown once (A-F13-212) |
| 1.2.3.1.3.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = IDLE (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |
| 1.2.3.1.5 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | plan Free, no message left in the state; thread=Main |

##### 3.1.3.4.2 Keep Free Plan Pending When the Verification Cannot Be Completed

###### 3.1.3.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_002_SC_EXCEPTION_002<br>
**Sequence ID:** LD_PlayBilling_UC_002_SQ_003<br>
**Description:** The device is offline or verify-purchase fails; the coordinator publishes PENDING, S13 says that verification continues, and the network return retries with at most 10 requests per minute. Trigger: System

| Step | PlanScreen | PlanViewModel | PurchaseCoordinator | LiveStateHolder | PlayBillingAdapter | BillingApiClient | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | BillingClient | verify-purchase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 displayed | Plan Free | Progress LAUNCHED | — | Purchase completed in Google Play | Idle | — | Offline, or online with a failing server | — | — | — | Unavailable (503 or timeout) |
| 1. Receive the purchased result | — | — | 1. Receive Purchased from the collector<br>2. take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers<br>*Interface: PlayBillingAdapter.purchaseUpdates* | — | 1. Receive the purchased result<br>2. map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel<br>3. Emit the purchase event<br>*Incoming Interface: PlayBillingAdapter.onPurchasesUpdated*<br>*Outgoing Interface: PlayBillingAdapter.purchaseUpdates* | — | — | — | — | — | Call the purchases listener<br>*Interface: PlayBillingAdapter.onPurchasesUpdated* | — |
| 2. Try to verify | — | — | 1. Read the network flag<br>2. the network flag is false: send no request and keep the token as the pending purchase<br>3. keep the token; nothing is sent<br>4. Read the current time<br>5. fewer than 10 verification requests in the last 60 s<br>6. Send the purchase token to the server<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: TimeSource.nowMs*<br>*Interface: BillingApiClient.verifyPurchase* | — | — | 1. Receive the verification request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function<br>5. map 5xx, 401 and timeout to VerifyError.Unavailable(httpStatus)<br>*Incoming Interface: BillingApiClient.verifyPurchase*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: VerifyPurchaseFunction.invoke* | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time<br>*Interface: TimeSource.nowMs* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Fail with a server error<br>*Interface: VerifyPurchaseFunction.invoke* |
| 3. Keep Free and tell the user | Render S13 with the message<br>*Interface: PlanViewModel.uiState* | 1. Receive PENDING from the collector<br>2. map PENDING to messageKey = plan_verify_pending<br>3. Emit the screen state<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.uiState* | 1. publish progress = PENDING; the plan stays Free; no acknowledge; the token stays unacknowledged<br>2. Emit the progress<br>*Interface: PurchaseCoordinator.progress* | — | — | — | — | — | — | — | — | — |
| 4. Retry when the connection returns | — | — | 1. Receive true from the collector<br>2. Read the live flag; list the purchases not yet acknowledged<br>3. apply the limit of at most 10 requests per minute and the account key check, then verify again<br>*Incoming Interface: NetworkMonitor.isOnline*<br>*Outgoing Interface: PlayBillingAdapter.unacknowledged*<br>*Outgoing Interface: LiveActivityGate.isLive* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Return the pending purchase<br>2. Query the purchases held by Google Play<br>*Incoming Interface: PlayBillingAdapter.unacknowledged*<br>*Outgoing Interface: BillingClient.queryPurchasesAsync* | — | — | Emit true when the network returns<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the purchases through the listener<br>*Interface: BillingClient.queryPurchasesAsync* | — |
| 5. Retry on the timer | — | — | 1. Receive the retry timer after 30 s or 5 min<br>2. Read the live flag<br>3. send the token again as in LD_PlayBilling_UC_002_SQ_001<br>*Interface: LiveActivityGate.isLive* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — |
| 6. Give up after the third retry | 1. Show the snackbar once<br>2. Render S13 without a message<br>*Interface: PlanViewModel.effects*<br>*Interface: PlanViewModel.uiState* | 1. Receive VERIFY_FAILED from the collector<br>2. map VERIFY_FAILED to one ShowSnackbar(plan_verify_failed) effect with a contact line<br>3. Emit the one-shot effect<br>4. Ask the coordinator to return to IDLE<br>5. Emit the screen state<br>*Incoming Interface: PurchaseCoordinator.progress*<br>*Outgoing Interface: PlanViewModel.effects*<br>*Outgoing Interface: PurchaseCoordinator.clearTerminal*<br>*Outgoing Interface: PlanViewModel.uiState* | 1. Receive the third failure at the next app start<br>2. publish progress = VERIFY_FAILED and clear the in-flight flag; no Pro, no acknowledge<br>3. Emit the progress<br>4. Receive the clear request and publish progress = IDLE<br>*Interface: PurchaseCoordinator.progress*<br>*Incoming Interface: PurchaseCoordinator.clearTerminal* | — | — | — | — | — | — | — | — | — |
| → Output State | 1 message that verification will continue | Message plan_verify_pending | 1. Progress PENDING, then VERIFYING again when the network returns<br>2. after 3 retries without an answer: VERIFY_FAILED, then IDLE | — | Token kept unacknowledged | VerifyError.Unavailable on a server error | — | Network flag true triggers the retry | — | — | — | — |

###### 3.1.3.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_002_SQ_003

#### Sequence: LD_PlayBilling_UC_002_SQ_003 — Keep the Free plan pending when the verification cannot be completed   (Scenario: LD_PlayBilling_UC_002_SC_EXCEPTION_002)
Participants: P1=System · P2=PlanScreen · P3=PlanViewModel · P4=PurchaseCoordinator · P5=PlayBillingAdapter · P6=BillingApiClient · P7=AuthRepository · P8=LiveStateHolder · P9=NetworkMonitor · P10=TimeSource · P11=AppDispatchers · P12=BillingClient · P13=verify-purchase
Input States: PlayBillingAdapter = Purchase completed in Google Play; PurchaseCoordinator = Progress LAUNCHED; NetworkMonitor = Offline, or online with a failing server; BillingApiClient = Idle; verify-purchase = Unavailable (503 or timeout); PlanViewModel = Plan Free; PlanScreen = S13 displayed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | BillingClient | PlayBillingAdapter | PlayBillingAdapter.onPurchasesUpdated(billingResult, purchases) | BillingResult, List<Purchase>? → Unit | async |  | Trigger: System; the Play flow closed with responseCode OK and one PURCHASED purchase of a Pro product (token, product id, account key); thread=library callback |
| 1.1 | PlayBillingAdapter | PlayBillingAdapter | map the purchase to PurchaseEvent.Purchased(PlayPurchase) and send it to the buffered channel (internal) | — | self |  | the callback does no other work |
| 1.2 | PlayBillingAdapter | PurchaseCoordinator | PlayBillingAdapter.purchaseUpdates() | — → PurchaseEvent | async |  | emit Purchased; thread=Dispatchers.Default |
| 1.2.1 | PurchaseCoordinator | PurchaseCoordinator | take the purchase from the single queue keyed by purchaseToken and publish progress = VERIFYING; the entitlement stays Free until the server answers (internal) | — | self |  | Output: PurchaseCoordinator = VERIFYING |
| 1.2.2 | PurchaseCoordinator | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false (offline) or true |
| 1.2.3 | PurchaseCoordinator | PurchaseCoordinator | the network flag is false: send no request and keep the token as the pending purchase (internal) | — | self | alt [device offline] | request limit not used |
| 1.2.3.1 | PurchaseCoordinator | PurchaseCoordinator | keep the token; nothing is sent (internal) | — | self |  |  |
| 1.2.3.2 | — | — | — | — | — | else [device online and verify-purchase answers 503 or times out] | transient server error |
| 1.2.3.3 | PurchaseCoordinator | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stamp for the limit of 10 requests per minute |
| 1.2.3.4 | PurchaseCoordinator | PurchaseCoordinator | fewer than 10 verification requests in the last 60 s (internal) | — | self |  | A-F13-120 |
| 1.2.3.5 | PurchaseCoordinator | BillingApiClient | BillingApiClient.verifyPurchase(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | token, product id and account key |
| 1.2.3.5.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.2.3.5.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.2.3.5.3 | BillingApiClient | verify-purchase | VerifyPurchaseFunction.invoke(request) | VerifyPurchaseRequest → Result<SubscriptionRecord> | sync |  | answers 503 or times out; thread=Dispatchers.IO |
| 1.2.3.5.4 | BillingApiClient | BillingApiClient | map 5xx, 401 and timeout to VerifyError.Unavailable(httpStatus) (internal) | — | self |  | transient, not a rejection |
| 1.2.3.6 | — | — | — | — | — | end |  |
| 1.2.4 | PurchaseCoordinator | PurchaseCoordinator | publish progress = PENDING, count the failure and schedule the next retry after 30 s, then after 5 min, then at the next app start; the plan stays Free; no acknowledge; the token stays unacknowledged (internal) | — | self |  | Output: PurchaseCoordinator = PENDING |
| 1.2.4.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit PENDING; thread=Dispatchers.Default |
| 1.2.4.1.1 | PlanViewModel | PlanViewModel | map PENDING to messageKey = plan_verify_pending (internal) | — | self |  | A-F13-121 |
| 1.2.4.1.2 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | 1 message that verification will continue; plan Free; thread=Main |
| 2 | NetworkMonitor | PurchaseCoordinator | NetworkMonitor.isOnline() | — → Boolean | async |  | Trigger: System; the network returns (also tried at each app start, see the initialization); emit true; thread=Dispatchers.Default |
| 2.1 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.unacknowledged() | — → Result<List<PlayPurchase>> | sync |  | returns the pending token |
| 2.1.1 | PlayBillingAdapter | BillingClient | BillingClient.queryPurchasesAsync(params, listener) | QueryPurchasesParams, PurchasesResponseListener → Unit | sync |  | SUBS purchases; thread=Dispatchers.IO |
| 2.2 | PurchaseCoordinator | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live, the retry may run; while true it waits and runs again when the flag turns false (A-F13-204) |
| 2.3 | PurchaseCoordinator | PurchaseCoordinator | apply the limit of at most 10 requests per minute and the account key check, then verify again (internal) | — | self |  | the retry repeats at 30 s, 5 min and the next app start (A-F13-216) |
| 2.4 | — | — | — | — | — | ref [LD_PlayBilling_UC_002_SQ_001] | send the token, apply the confirmed subscription and acknowledge as in the main sequence |
| 3 | System | PurchaseCoordinator | the retry timer fires: 30 s after the first failure, 5 min after the second (A-F13-216) | — | async |  | Trigger: System; the retry counter is 1 or 2; thread=Dispatchers.Default |
| 3.1 | PurchaseCoordinator | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the retry runs; while true it waits (A-F13-204) |
| 3.2 | — | — | — | — | — | ref [LD_PlayBilling_UC_002_SQ_001] | send the token again; a confirmed answer applies the subscription and acknowledges as in the main sequence; an unavailable answer counts the next failure |
| 4 | System | PurchaseCoordinator | the third retry at the next app start fails (503 or timeout) (A-F13-216) | — | async |  | Trigger: System; app start with the pending token; the retry counter is 3; thread=Dispatchers.Default |
| 4.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = VERIFY_FAILED and clear the in-flight flag; no Pro, no acknowledge; the token stays in Google Play (internal) | — | self |  | Output: PurchaseCoordinator = VERIFY_FAILED |
| 4.1.1 | PurchaseCoordinator | PlanViewModel | PurchaseCoordinator.progress() | — → PurchaseProgress | async |  | emit VERIFY_FAILED; thread=Dispatchers.Default |
| 4.1.1.1 | PlanViewModel | PlanViewModel | map VERIFY_FAILED to one ShowSnackbar(plan_verify_failed) effect with a contact line (internal) | — | self |  | A-F13-216, A-F13-218 |
| 4.1.1.2 | PlanViewModel | PlanScreen | PlanViewModel.effects() | — → PlanUiEffect | async |  | ShowSnackbar(plan_verify_failed) once; thread=Main |
| 4.1.1.3 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.clearTerminal() | — → Unit | sync |  | called once the effect is emitted (A-F13-212) |
| 4.1.1.3.1 | PurchaseCoordinator | PurchaseCoordinator | publish progress = IDLE (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |
| 4.1.1.4 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | plan Free, no message left in the state; thread=Main |

---

### 3.1.4 PlayBilling – Apply Subscription Changes from RTDN

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PlayBilling_UC_003<br>
**Description:** The SW shall update the subscription record on the server from each authentic RTDN message of Google Play so that renewal, cancellation, expiry and revocation of a subscription are reflected in the entitlement without a new purchase.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Extend the Subscription on a Renewal Notification

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_PlayBilling_UC_003_SQ_001<br>
**Description:** Google pushes a renewal; the function authenticates it, reads the new period end from Google Play and extends expires_at while the status stays active. Trigger: System

| Step | rtdn-webhook | SubscriptionDb | GooglePlay |
| --- | --- | --- | --- |
| Input State | Idle | Subscription active, expires_at = previous period end | Subscription renewed, new period end known |
| 1. Receive and authenticate | 1. Receive the push message<br>2. authenticate the push: signature, issuer, audience and service account of the OIDC token are valid<br>3. decode message.data: notification type renewed and purchase token<br>*Interface: RtdnWebhookFunction.invoke* | — | Push the subscription notification<br>*Interface: RtdnWebhookFunction.invoke* |
| 2. Find the record | Find the record of the token<br>*Interface: SubscriptionDb.findByToken* | Return the record<br>*Interface: SubscriptionDb.findByToken* | — |
| 3. Read the state from Google Play | Read the current subscription state<br>*Interface: GooglePlay.getSubscription* | — | Return the subscription state<br>*Interface: GooglePlay.getSubscription* |
| 4. Extend the subscription | Extend the subscription<br>*Interface: SubscriptionDb.upsertSubscription* | Write expires_at and verified_at<br>*Interface: SubscriptionDb.upsertSubscription* | — |
| 5. Answer | Acknowledge the message<br>*Interface: Result.success* | — | Receive the acknowledgement<br>*Interface: Result.success* |
| → Output State | 200 acknowledgement sent | status active, expires_at = new period end, verified_at = update time | Acknowledgement received, no resend |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_003_SQ_001

#### Sequence: LD_PlayBilling_UC_003_SQ_001 — Extend the subscription on a renewal notification   (Scenario: LD_PlayBilling_UC_003_SC_MAIN_001)
Participants: P1=rtdn-webhook · P2=SubscriptionDb · P3=GooglePlay
Input States: GooglePlay = Subscription renewed, new period end known; rtdn-webhook = Idle; SubscriptionDb = Subscription active, expires_at: previous period end
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GooglePlay | rtdn-webhook | RtdnWebhookFunction.invoke(message) | RtdnPushMessage → Result<RtdnAck> | sync |  | Trigger: System; Pub/Sub push of a renewed notification with Authorization Bearer OIDC token |
| 1.1 | rtdn-webhook | rtdn-webhook | authenticate the push: signature, issuer, audience and service account of the OIDC token are valid (internal) | — | self |  | unverified method (A-F13-128) |
| 1.2 | rtdn-webhook | rtdn-webhook | decode message.data: notification type renewed and purchase token (internal) | — | self |  | the type only decides whether to re-query; the state is never taken from the push body |
| 1.3 | rtdn-webhook | SubscriptionDb | SubscriptionDb.findByToken(purchaseToken) | String → SubscriptionRecord? | sync |  | found: status active, expires_at = previous period end |
| 1.4 | rtdn-webhook | GooglePlay | GooglePlay.getSubscription(purchaseToken) | String → Result<PlaySubscriptionState> | sync |  | state ACTIVE, expiresAt = new period end |
| 1.5 | rtdn-webhook | SubscriptionDb | SubscriptionDb.upsertSubscription(record) | SubscriptionUpsert → Result<SubscriptionRecord> | sync |  | status active, expires_at = new period end, verified_at = now; service role |
| 1.6 | rtdn-webhook | GooglePlay | Result.success(RtdnAck 200) | — | return |  | acknowledged so that Pub/Sub does not resend |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Keep Pro Until Expiry After a Cancellation Notification

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PlayBilling_UC_003_SQ_002<br>
**Description:** Google pushes a cancellation; the function sets the status to canceled and keeps expires_at, so the next refresh of the user still resolves Pro until expires_at. Trigger: System

| Step | QuotaService | LiveStateHolder | EntitlementRepository | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences | rtdn-webhook | SubscriptionDb | GooglePlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | — | Current plan Pro | Idle | — | SignedIn(userId) | — | — | — | — | Idle | Subscription active | Subscription canceled, paid period not over |
| 1. Receive and authenticate | — | — | — | — | — | — | — | — | — | — | 1. Receive the push message<br>2. authenticate the push: signature, issuer, audience and service account of the OIDC token are valid<br>3. decode message.data: notification type canceled and purchase token<br>*Interface: RtdnWebhookFunction.invoke* | — | Push the subscription notification<br>*Interface: RtdnWebhookFunction.invoke* |
| 2. Find the record | — | — | — | — | — | — | — | — | — | — | Find the record of the token<br>*Interface: SubscriptionDb.findByToken* | Return the record<br>*Interface: SubscriptionDb.findByToken* | — |
| 3. Read the state from Google Play | — | — | — | — | — | — | — | — | — | — | Read the current subscription state<br>*Interface: GooglePlay.getSubscription* | — | Return the subscription state<br>*Interface: GooglePlay.getSubscription* |
| 4. Mark it canceled | — | — | — | — | — | — | — | — | — | — | 1. Mark the subscription canceled<br>2. Acknowledge the message<br>*Interface: SubscriptionDb.upsertSubscription*<br>*Interface: Result.success* | Write the status and verified_at<br>*Interface: SubscriptionDb.upsertSubscription* | Receive the acknowledgement<br>*Interface: Result.success* |
| 5. The next refresh of the user | Return Pro until expires_at<br>*Interface: QuotaService.resolveFromServer* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Receive the refresh trigger<br>2. Read the network flag<br>3. Read the live flag<br>4. Read the own subscription row<br>5. Read the current time and the monotonic clock<br>6. Resolve the plan from the record<br>7. Write the entitlement cache<br>8. publish current = Pro until expires_at<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive*<br>*Interface: BillingApiClient.readSubscription*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromServer*<br>*Interface: EntitlementCache.write*<br>*Interface: TimeSource.elapsedNanos* | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the subscription row<br>*Incoming Interface: BillingApiClient.readSubscription*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnSubscription* | 1. Receive the entry<br>2. Pick the IO dispatcher<br>3. Write the encrypted entry<br>*Incoming Interface: EntitlementCache.write*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* | — | Return the own row or null<br>*Interface: SubscriptionDb.readOwnSubscription* | — |
| → Output State | Pro for canceled with expires_at in the future | — | Pro until expires_at | — | Entry rewritten with the new verified_at | — | — | — | — | — | 200 acknowledgement sent | status canceled, expires_at unchanged, verified_at = update time | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_003_SQ_002

#### Sequence: LD_PlayBilling_UC_003_SQ_002 — Keep Pro until expiry after a cancellation notification   (Scenario: LD_PlayBilling_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=QuotaService · P3=LiveStateHolder · P4=EntitlementRepository · P5=BillingApiClient · P6=EntitlementCache · P7=AuthRepository · P8=NetworkMonitor · P9=TimeSource · P10=AppDispatchers · P11=EncryptedSharedPreferences · P12=rtdn-webhook · P13=SubscriptionDb · P14=GooglePlay
Input States: GooglePlay = Subscription canceled, paid period not over; rtdn-webhook = Idle; SubscriptionDb = Subscription active; EntitlementRepository = Current plan Pro; BillingApiClient = Idle; QuotaService = Pure rules; AuthRepository = SignedIn(userId)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GooglePlay | rtdn-webhook | RtdnWebhookFunction.invoke(message) | RtdnPushMessage → Result<RtdnAck> | sync |  | Trigger: System; Pub/Sub push of a canceled notification with Authorization Bearer OIDC token |
| 1.1 | rtdn-webhook | rtdn-webhook | authenticate the push: signature, issuer, audience and service account of the OIDC token are valid (internal) | — | self |  | unverified method (A-F13-128) |
| 1.2 | rtdn-webhook | rtdn-webhook | decode message.data: notification type canceled and purchase token (internal) | — | self |  | the type only decides whether to re-query; the state is never taken from the push body |
| 1.3 | rtdn-webhook | SubscriptionDb | SubscriptionDb.findByToken(purchaseToken) | String → SubscriptionRecord? | sync |  | found: status active, expires_at = end of the paid period |
| 1.4 | rtdn-webhook | GooglePlay | GooglePlay.getSubscription(purchaseToken) | String → Result<PlaySubscriptionState> | sync |  | state CANCELED, auto-renew off, expiresAt unchanged |
| 1.5 | rtdn-webhook | SubscriptionDb | SubscriptionDb.upsertSubscription(record) | SubscriptionUpsert → Result<SubscriptionRecord> | sync |  | status canceled, expires_at unchanged, verified_at = now; service role |
| 1.6 | rtdn-webhook | GooglePlay | Result.success(RtdnAck 200) | — | return |  | acknowledged so that Pub/Sub does not resend |
| 2 | System | EntitlementRepository | next entitlement refresh of the user (app start or network return) | — | async |  | Trigger: System; online, signed in, not live; runs at app start, sign-in change, network return, S13 opening or the end of LIVE (A-F13-206); the epoch is noted before the read and a failed read keeps the plan (A-F13-209, A-F13-211) |
| 2.1 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.2 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription() | — → Result<SubscriptionRecord?> | sync |  | own row only, RLS; status canceled, expires_at in the future |
| 2.3.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.3.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.3.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription() | — → SubscriptionRecord? | sync |  | GET with the user JWT under RLS; thread=Dispatchers.IO |
| 2.4 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now for the expires_at comparison |
| 2.5 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic mark stored with the entry (A-F13-217) |
| 2.6 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | canceled and expires_at after now: Pro (SERVER_ACTIVE) |
| 2.7 | EntitlementRepository | EntitlementCache | EntitlementCache.write(entry) | CachedEntitlement → Unit | sync |  | plan, expiresAtMs unchanged, verifiedAtMs = now |
| 2.7.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 2.7.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 2.8 | EntitlementRepository | EntitlementRepository | publish current = Pro until expires_at (internal) | — | self |  | Output: EntitlementRepository = Pro until expires_at |

##### 3.1.4.2.2 End Pro on an Expiry or Revocation Notification

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PlayBilling_UC_003_SQ_003<br>
**Description:** Google pushes an expiry or revocation; the function sets the status to expired, and the next refresh of the user finds no active subscription and resolves Free. Trigger: System

| Step | QuotaService | LiveStateHolder | EntitlementRepository | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences | rtdn-webhook | SubscriptionDb | GooglePlay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | isLive false | Current plan Pro | Idle | — | SignedIn(userId) | — | — | — | — | Idle | Subscription active or canceled | Subscription expired or revoked |
| 1. Receive and authenticate | — | — | — | — | — | — | — | — | — | — | 1. Receive the push message<br>2. authenticate the push: signature, issuer, audience and service account of the OIDC token are valid<br>3. decode message.data: notification type expired or revoked and purchase token<br>*Interface: RtdnWebhookFunction.invoke* | — | Push the subscription notification<br>*Interface: RtdnWebhookFunction.invoke* |
| 2. Find the record | — | — | — | — | — | — | — | — | — | — | Find the record of the token<br>*Interface: SubscriptionDb.findByToken* | Return the record<br>*Interface: SubscriptionDb.findByToken* | — |
| 3. Read the state from Google Play | — | — | — | — | — | — | — | — | — | — | Read the current subscription state<br>*Interface: GooglePlay.getSubscription* | — | Return the subscription state<br>*Interface: GooglePlay.getSubscription* |
| 4. Mark it expired | — | — | — | — | — | — | — | — | — | — | 1. Mark the subscription expired<br>2. Acknowledge the message<br>*Interface: SubscriptionDb.upsertSubscription*<br>*Interface: Result.success* | Write the status<br>*Interface: SubscriptionDb.upsertSubscription* | Receive the acknowledgement<br>*Interface: Result.success* |
| 5. The next refresh of the user | Return Free<br>*Interface: QuotaService.resolveFromServer* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Receive the refresh trigger<br>2. Read the network flag<br>3. Read the live flag<br>4. Read the own subscription row<br>5. Read the current time<br>6. Resolve the plan from the record<br>7. Remove the Pro entry of the account<br>8. publish current = Free (the session is not live, so no pending downgrade)<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive*<br>*Interface: BillingApiClient.readSubscription*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromServer*<br>*Interface: EntitlementCache.clear* | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the subscription row<br>*Incoming Interface: BillingApiClient.readSubscription*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnSubscription* | 1. Receive the account id<br>2. Pick the IO dispatcher<br>3. Remove the encrypted entry<br>*Incoming Interface: EntitlementCache.clear*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.remove* | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time<br>*Interface: TimeSource.nowMs* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Delete the stored value<br>*Interface: EncryptedSharedPreferences.remove* | — | Return the own row or null<br>*Interface: SubscriptionDb.readOwnSubscription* | — |
| → Output State | No active subscription gives Free | — | Free after the refresh | — | Pro entry removed | — | — | — | — | — | 200 acknowledgement sent | status expired | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_003_SQ_003

#### Sequence: LD_PlayBilling_UC_003_SQ_003 — End Pro on an expiry or revocation notification   (Scenario: LD_PlayBilling_UC_003_SC_ALTERNATE_002)
Participants: P1=System · P2=QuotaService · P3=LiveStateHolder · P4=EntitlementRepository · P5=BillingApiClient · P6=EntitlementCache · P7=AuthRepository · P8=NetworkMonitor · P9=TimeSource · P10=AppDispatchers · P11=EncryptedSharedPreferences · P12=rtdn-webhook · P13=SubscriptionDb · P14=GooglePlay
Input States: GooglePlay = Subscription expired or revoked; rtdn-webhook = Idle; SubscriptionDb = Subscription active or canceled; EntitlementRepository = Current plan Pro; BillingApiClient = Idle; QuotaService = Pure rules; LiveStateHolder = isLive false; AuthRepository = SignedIn(userId)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GooglePlay | rtdn-webhook | RtdnWebhookFunction.invoke(message) | RtdnPushMessage → Result<RtdnAck> | sync |  | Trigger: System; Pub/Sub push of a expired or revoked notification with Authorization Bearer OIDC token |
| 1.1 | rtdn-webhook | rtdn-webhook | authenticate the push: signature, issuer, audience and service account of the OIDC token are valid (internal) | — | self |  | unverified method (A-F13-128) |
| 1.2 | rtdn-webhook | rtdn-webhook | decode message.data: notification type expired or revoked and purchase token (internal) | — | self |  | the type only decides whether to re-query; the state is never taken from the push body |
| 1.3 | rtdn-webhook | SubscriptionDb | SubscriptionDb.findByToken(purchaseToken) | String → SubscriptionRecord? | sync |  | found: status active or canceled |
| 1.4 | rtdn-webhook | GooglePlay | GooglePlay.getSubscription(purchaseToken) | String → Result<PlaySubscriptionState> | sync |  | state EXPIRED (revoked is reported as expired) |
| 1.5 | rtdn-webhook | SubscriptionDb | SubscriptionDb.upsertSubscription(record) | SubscriptionUpsert → Result<SubscriptionRecord> | sync |  | status expired, verified_at = now; service role |
| 1.6 | rtdn-webhook | GooglePlay | Result.success(RtdnAck 200) | — | return |  | acknowledged so that Pub/Sub does not resend |
| 2 | System | EntitlementRepository | next entitlement refresh of the user (app start or network return) | — | async |  | Trigger: System; online, signed in, not live; runs at app start, sign-in change, network return, S13 opening or the end of LIVE (A-F13-206); the epoch is noted before the read and a failed read keeps the plan (A-F13-209, A-F13-211) |
| 2.1 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.2 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription() | — → Result<SubscriptionRecord?> | sync |  | own row only, RLS; status expired: no active subscription |
| 2.3.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.3.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.3.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription() | — → SubscriptionRecord? | sync |  | GET with the user JWT under RLS; thread=Dispatchers.IO |
| 2.4 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now for the expires_at comparison |
| 2.5 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | expired: Free (SERVER_NONE) |
| 2.6 | EntitlementRepository | EntitlementCache | EntitlementCache.clear(userId) | String → Unit | sync |  | no active subscription: remove the Pro entry |
| 2.6.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 2.6.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.remove(key) | String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 2.7 | EntitlementRepository | EntitlementRepository | publish current = Free (the session is not live, so no pending downgrade) (internal) | — | self |  | Output: EntitlementRepository = Free |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Reject an RTDN Message That Cannot Be Authenticated

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PlayBilling_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PlayBilling_UC_003_SQ_004<br>
**Description:** A push without a valid sender authentication is rejected before the body is read; the record stays unchanged and one technical log entry is written. Trigger: System

| Step | rtdn-webhook | SubscriptionDb | GooglePlay |
| --- | --- | --- | --- |
| Input State | Idle | Subscription active | Message without valid sender authentication |
| 1. Receive the message | Receive the push message<br>*Interface: RtdnWebhookFunction.invoke* | — | Push a notification without valid authentication<br>*Interface: RtdnWebhookFunction.invoke* |
| 2. Reject it | authenticate the push: the OIDC token is missing or its signature, issuer or audience is wrong; reject before the body is decoded<br>*Interface: Not needed* | — | — |
| 3. Log it | Write one technical log entry<br>*Interface: SubscriptionDb.logRejected* | Store the log entry<br>*Interface: SubscriptionDb.logRejected* | — |
| 4. Answer | Answer with a rejection<br>*Interface: Result.failure* | — | Receive the rejection<br>*Interface: Result.failure* |
| → Output State | 401 answer, body not used | 0 subscription rows changed; 1 technical log entry | Rejection received |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PlayBilling_UC_003_SQ_004

#### Sequence: LD_PlayBilling_UC_003_SQ_004 — Reject an RTDN message that cannot be authenticated   (Scenario: LD_PlayBilling_UC_003_SC_EXCEPTION_001)
Participants: P1=rtdn-webhook · P2=SubscriptionDb · P3=GooglePlay
Input States: GooglePlay = Message without valid sender authentication; rtdn-webhook = Idle; SubscriptionDb = Subscription active
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GooglePlay | rtdn-webhook | RtdnWebhookFunction.invoke(message) | RtdnPushMessage → Result<RtdnAck> | sync |  | Trigger: System; the Authorization header is missing or the OIDC token is not valid |
| 1.1 | rtdn-webhook | rtdn-webhook | authenticate the push: the OIDC token is missing or its signature, issuer or audience is wrong; reject before the body is decoded (internal) | — | self |  | unverified method (A-F13-128); the purchase token is never read |
| 1.2 | rtdn-webhook | SubscriptionDb | SubscriptionDb.logRejected(entry) | BillingLogEntry → Unit | sync |  | event RTDN_REJECTED, detail without token and without personal data; 1 technical log entry |
| 1.3 | rtdn-webhook | GooglePlay | Result.failure(RtdnAck 401) | — | return |  | rejected; no record read or changed; Google may retry later |

---

### 3.1.5 Quota – Resolve Entitlement

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Quota_UC_001<br>
**Description:** The SW shall determine the entitlement of the signed-in user as Free or Pro, from the server when the device is online and from an offline cache of at most 7 days when the device is offline, shall not interrupt a LIVE session when the entitlement falls back to Free, shall keep the entitlement of a user in guest mode as Free without reading the server, shall read the entitlement again from the server when a user completes the sign-in, and shall delete the entitlement cache of the account from the device when the user signs out.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Refresh the Entitlement as Pro When the Device Is Online

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_Quota_UC_001_SQ_001<br>
**Description:** At app start a signed-in user with an active subscription has the plan resolved from the server, the cache is written with the 7-day validity and Pro is published. Trigger: System

| Step | QuotaService | LiveStateHolder | EntitlementRepository | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | TechLogStore | EncryptedSharedPreferences | SubscriptionDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | isLive false | Plan not yet determined | Idle | No entry on this device | SignedIn(userId) | Online | — | — | — | — | Subscription active, expires_at in the future |
| 1. The sign-in state arrives | — | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — | — | — |
| 2. Use the cache first | Return Free<br>*Interface: QuotaService.resolveFromCache* | — | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>4. keep current = Free until the server answers<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | — | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>4. when the read fails: delete the damaged entry, write one technical log line and return null (A-F13-201)<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString*<br>*Outgoing Interface: EncryptedSharedPreferences.remove*<br>*Outgoing Interface: TechLogStore.append* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Store one technical log line<br>*Interface: TechLogStore.append* | 1. Return the stored value<br>2. Delete the damaged value<br>*Interface: EncryptedSharedPreferences.getString*<br>*Interface: EncryptedSharedPreferences.remove* | — |
| 3. Read the server | Return Pro<br>*Interface: QuotaService.resolveFromServer* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Read the network flag<br>2. Read the live flag<br>3. Read the own subscription row<br>4. Read the current time and the monotonic clock<br>5. Resolve the plan from the server record<br>6. note the refresh epoch before the read; take the Mutex after it and drop an answer of a changed epoch<br>7. decide on the result of the server read; a failed read keeps the plan and the cache and sends no notice (A-F13-211)<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive*<br>*Interface: BillingApiClient.readSubscription*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromServer*<br>*Interface: TimeSource.elapsedNanos* | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the subscription row<br>*Incoming Interface: BillingApiClient.readSubscription*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnSubscription* | — | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | Return the own row or null<br>*Interface: SubscriptionDb.readOwnSubscription* |
| 4. Store the cache | — | — | Write the entitlement cache with the wall clock and the monotonic mark<br>*Interface: EntitlementCache.write* | — | 1. Receive the entry<br>2. Pick the IO dispatcher<br>3. Write the encrypted entry<br>*Incoming Interface: EntitlementCache.write*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* | — |
| 5. Provide Pro | — | — | publish current = Pro and schedule the 7-day expiry timer at verified_at + 7 days + 1 ms<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Pro (SERVER_ACTIVE) | — | 1. Pro published to the consumers of SP-13<br>2. a failed server read changes nothing | SubscriptionRecord returned | Entry written: plan, expires_at, verified_at = now, 7-day validity | — | — | — | — | — | — | Own row read, 0 rows changed |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_001

#### Sequence: LD_Quota_UC_001_SQ_001 — Refresh the entitlement as Pro when the device is online   (Scenario: LD_Quota_UC_001_SC_MAIN_001)
Participants: P1=QuotaService · P2=LiveStateHolder · P3=EntitlementRepository · P4=BillingApiClient · P5=EntitlementCache · P6=AuthRepository · P7=NetworkMonitor · P8=TimeSource · P9=AppDispatchers · P10=TechLogStore · P11=EncryptedSharedPreferences · P12=SubscriptionDb
Input States: AuthRepository = SignedIn(userId); EntitlementRepository = Plan not yet determined; EntitlementCache = No entry on this device; NetworkMonitor = Online; LiveStateHolder = isLive false; BillingApiClient = Idle; SubscriptionDb = Subscription active, expires_at in the future; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts and the collector delivers its first value; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | no entry: new device or reinstall |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.1.3 | EntitlementCache | EntitlementCache | catch the failure of getString or of the key store inside EntitlementCache (internal) | — | self | alt [the store cannot be opened or the entry cannot be decrypted] | A-F13-201: nothing is thrown to the caller |
| 1.1.3.1 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.remove(key) | String → Unit | sync |  | delete the damaged entry; thread=Dispatchers.IO |
| 1.1.3.2 | EntitlementCache | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | one technical log line without token and personal data; the read returns null (NO_CACHE) |
| 1.1.3.3 | — | — | — | — | — | else [the value is read and decoded] | normal path: the decoded entry is returned |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age needs the current time |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | no entry: Free (NO_CACHE) |
| 1.5 | EntitlementRepository | EntitlementRepository | keep current = Free until the server answers (internal) | — | self |  | Output: EntitlementRepository = Free until the server answers |
| 1.6 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.7 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 1.8 | EntitlementRepository | EntitlementRepository | note the refresh epoch; the read runs outside the lock (internal) | — | self |  | A-F13-209 |
| 1.9 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription() | — → Result<SubscriptionRecord?> | sync |  | own row only, RLS; plan pro_month or pro_year, status active or canceled, expires_at in the future |
| 1.9.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.9.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.9.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription() | — → SubscriptionRecord? | sync |  | GET with the user JWT under RLS; thread=Dispatchers.IO |
| 1.10 | EntitlementRepository | EntitlementRepository | decide on the result of the server read (internal) | — | self | alt [the server read returned a value] | A-F13-211 |
| 1.10.1 | EntitlementRepository | EntitlementRepository | take the Mutex and drop the answer when the epoch or the sign-in state changed during the read (internal) | — | self |  | A-F13-209 |
| 1.10.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now for the expires_at comparison |
| 1.10.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic mark stored with the entry (A-F13-217) |
| 1.10.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | active and expires_at after now: Pro (SERVER_ACTIVE) |
| 1.10.5 | EntitlementRepository | EntitlementCache | EntitlementCache.write(entry) | CachedEntitlement → Unit | sync |  | plan, expiresAtMs, verifiedAtMs = now, monotonic mark; valid for 7 days |
| 1.10.5.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.10.5.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.10.6 | EntitlementRepository | EntitlementRepository | publish current = Pro and schedule the 7-day expiry timer at verified_at + 7 days + 1 ms (internal) | — | self |  | Output: EntitlementRepository = Pro |
| 1.10.7 | — | — | — | — | — | else [the server read failed: HTTP 401, 5xx or timeout] | A-F13-211: failure is not a plan |
| 1.10.8 | EntitlementRepository | EntitlementRepository | keep current and the cache as they are; no notice; the next trigger reads again (internal) | — | self |  | Output: EntitlementRepository = unchanged |
| 1.10.9 | — | — | — | — | — | end |  |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Resolve the Entitlement as Free When No Active Subscription Exists

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Quota_UC_001_SQ_002<br>
**Description:** The cache still holds an old Pro entry but the server has no active subscription; the plan becomes Free, the Pro entry is removed and Free is published. Trigger: System

| Step | QuotaService | LiveStateHolder | EntitlementRepository | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences | SubscriptionDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | isLive false | Plan not yet determined | Idle | Old Pro entry, verified 2 days ago | SignedIn(userId) | Online | — | — | — | No subscription, or status expired |
| 1. The sign-in state arrives | — | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — | — |
| 2. Use the cache first | Return Pro until the server answers<br>*Interface: QuotaService.resolveFromCache* | — | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>4. publish current = Pro from the cache while the server is read<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | — | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the stored value<br>*Interface: EncryptedSharedPreferences.getString* | — |
| 3. Read the server | Return Free<br>*Interface: QuotaService.resolveFromServer* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Read the network flag<br>2. Read the live flag<br>3. Read the own subscription row<br>4. Read the current time<br>5. Resolve the plan from the server record<br>6. note the refresh epoch before the read; take the Mutex after it and drop an answer of a changed epoch<br>7. decide on the result of the server read; a failed read keeps the plan and the cache and sends no notice (A-F13-211)<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive*<br>*Interface: BillingApiClient.readSubscription*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromServer* | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the subscription row<br>*Incoming Interface: BillingApiClient.readSubscription*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnSubscription* | — | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time<br>*Interface: TimeSource.nowMs* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Return the own row or null<br>*Interface: SubscriptionDb.readOwnSubscription* |
| 4. Remove the Pro entry | — | — | Remove the Pro entry of the account<br>*Interface: EntitlementCache.clear* | — | 1. Receive the account id<br>2. Pick the IO dispatcher<br>3. Remove the encrypted entry<br>*Incoming Interface: EntitlementCache.clear*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.remove* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Delete the stored value<br>*Interface: EncryptedSharedPreferences.remove* | — |
| 5. Provide Free | — | — | publish current = Free and cancel the expiry timer; the session is not live, so no downgrade is held back<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| → Output State | Free (SERVER_NONE) | — | 1. Free published to the consumers of SP-13<br>2. a failed server read changes nothing | Record null or expired | No Pro entry | — | — | — | — | — | Own row read, 0 rows changed |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_002

#### Sequence: LD_Quota_UC_001_SQ_002 — Resolve the entitlement as Free when no active subscription exists   (Scenario: LD_Quota_UC_001_SC_ALTERNATE_001)
Participants: P1=QuotaService · P2=LiveStateHolder · P3=EntitlementRepository · P4=BillingApiClient · P5=EntitlementCache · P6=AuthRepository · P7=NetworkMonitor · P8=TimeSource · P9=AppDispatchers · P10=EncryptedSharedPreferences · P11=SubscriptionDb
Input States: AuthRepository = SignedIn(userId); EntitlementRepository = Plan not yet determined; EntitlementCache = Old Pro entry, verified 2 days ago; NetworkMonitor = Online; LiveStateHolder = isLive false; BillingApiClient = Idle; SubscriptionDb = No subscription, or status expired; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts and the collector delivers its first value; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | old entry: plan pro_month, verified 2 days ago |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age = 2 days |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | age at most 604,800 s: Pro (CACHE_VALID) |
| 1.5 | EntitlementRepository | EntitlementRepository | publish current = Pro from the cache while the server is read (internal) | — | self |  | the answer of the server follows |
| 1.6 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.7 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 1.8 | EntitlementRepository | EntitlementRepository | note the refresh epoch; the read runs outside the lock (internal) | — | self |  | A-F13-209 |
| 1.9 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription() | — → Result<SubscriptionRecord?> | sync |  | own row only, RLS; none, or status expired |
| 1.9.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.9.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.9.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription() | — → SubscriptionRecord? | sync |  | GET with the user JWT under RLS; thread=Dispatchers.IO |
| 1.10 | EntitlementRepository | EntitlementRepository | decide on the result of the server read (internal) | — | self | alt [the server read returned a value] | A-F13-211 |
| 1.10.1 | EntitlementRepository | EntitlementRepository | take the Mutex and drop the answer when the epoch or the sign-in state changed during the read (internal) | — | self |  | A-F13-209 |
| 1.10.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now for the expires_at comparison |
| 1.10.3 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | record null or expired: Free (SERVER_NONE) |
| 1.10.4 | EntitlementRepository | EntitlementCache | EntitlementCache.clear(userId) | String → Unit | sync |  | no active subscription: remove the Pro entry |
| 1.10.4.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.10.4.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.remove(key) | String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.10.5 | EntitlementRepository | EntitlementRepository | publish current = Free and cancel the expiry timer; the session is not live, so no downgrade is held back (internal) | — | self |  | Output: EntitlementRepository = Free |
| 1.10.6 | — | — | — | — | — | else [the server read failed: HTTP 401, 5xx or timeout] | A-F13-211: failure is not a plan |
| 1.10.7 | EntitlementRepository | EntitlementRepository | keep current and the cache as they are; no notice; the next trigger reads again (internal) | — | self |  | Output: EntitlementRepository = unchanged |
| 1.10.8 | — | — | — | — | — | end |  |

##### 3.1.5.2.2 Keep Pro From the Offline Cache Within 7 Days

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Quota_UC_001_SQ_003<br>
**Description:** Offline, a cache entry verified 3 days ago is still valid; Pro is published from the cache, no request is sent and the cache stays unchanged. Trigger: System

| Step | QuotaService | EntitlementRepository | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | Plan not yet determined | Pro entry verified 3 days ago | SignedIn(userId) | Offline | — | — | — |
| 1. The sign-in state arrives | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — |
| 2. Use the cache | Return Pro from the cache<br>*Interface: QuotaService.resolveFromCache* | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the stored value<br>*Interface: EncryptedSharedPreferences.getString* |
| 3. Provide Pro | — | publish current = Pro from the cache and schedule the expiry timer at verified_at + 7 days + 1 ms<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Send no request | — | Read the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| → Output State | Pro (CACHE_VALID) | Pro from cache; expiry timer set | Entry unchanged | — | Offline: 0 entitlement requests | — | — | — |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_003

#### Sequence: LD_Quota_UC_001_SQ_003 — Keep Pro from the offline cache within 7 days   (Scenario: LD_Quota_UC_001_SC_ALTERNATE_002)
Participants: P1=QuotaService · P2=EntitlementRepository · P3=EntitlementCache · P4=AuthRepository · P5=NetworkMonitor · P6=TimeSource · P7=AppDispatchers · P8=EncryptedSharedPreferences
Input States: AuthRepository = SignedIn(userId); EntitlementRepository = Plan not yet determined; EntitlementCache = Pro entry verified 3 days ago; NetworkMonitor = Offline; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts and the collector delivers its first value; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | entry: plan pro_month, verified_at = 3 days ago |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age = 259,200 s |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | age at most 604,800 s: Pro (CACHE_VALID); expires_at is not read offline |
| 1.5 | EntitlementRepository | EntitlementRepository | publish current = Pro from the cache and schedule the expiry timer at verified_at + 7 days + 1 ms (internal) | — | self |  | Output: EntitlementRepository = Pro from cache |
| 1.6 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: offline, so no request to the server |

##### 3.1.5.2.3 Resolve the Entitlement as Free for a Guest Without Reading the Server

###### 3.1.5.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_Quota_UC_001_SQ_004<br>
**Description:** A guest has no account: the plan is Free, the cache is not read, no server request is sent and no Pro entry exists. Trigger: System

| Step | QuotaService | EntitlementRepository | AuthRepository |
| --- | --- | --- | --- |
| Input State | Pure rules | Plan not yet determined | Guest (no Auth session, no JWT) |
| 1. The sign-in state arrives | — | Receive Guest from the collector<br>*Interface: AuthRepository.authState* | Emit the sign-in state<br>*Interface: AuthRepository.authState* |
| 2. Resolve a guest | Return Free<br>*Interface: QuotaService.resolveGuest* | Resolve the plan of a guest<br>*Interface: QuotaService.resolveGuest* | — |
| 3. Provide Free | — | publish current = Free, cancel any expiry timer; no request, no cache access, so no Pro entry is kept<br>*Interface: Not needed* | — |
| → Output State | Free (GUEST) | Free published to the consumers of SP-13 | — |

###### 3.1.5.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_004

#### Sequence: LD_Quota_UC_001_SQ_004 — Resolve the entitlement as Free for a guest without reading the server   (Scenario: LD_Quota_UC_001_SC_ALTERNATE_003)
Participants: P1=QuotaService · P2=EntitlementRepository · P3=AuthRepository
Input States: AuthRepository = Guest (no Auth session, no JWT); EntitlementRepository = Plan not yet determined; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts in guest mode; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | QuotaService | QuotaService.resolveGuest() | — → EntitlementResolution | sync |  | Free (GUEST): no cache read, no server read |
| 1.2 | EntitlementRepository | EntitlementRepository | publish current = Free, cancel any expiry timer; no request, no cache access, so no Pro entry is kept (internal) | — | self |  | Output: EntitlementRepository = Free |

##### 3.1.5.2.4 Delete the Entitlement Cache of the Account When the User Signs Out

###### 3.1.5.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_Quota_UC_001_SQ_005<br>
**Description:** On the sign-out confirmation SignOutService clears the cache, the plan becomes Free and the sign-in state returns to guest; the server record and a pending verification are not touched. Trigger: Touch

| Step | QuotaService | PurchaseCoordinator | SignOutService | EntitlementRepository | EntitlementCache | AuthRepository | AppDispatchers | EncryptedSharedPreferences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | Verification may be pending | Sign-out confirmed, Đăng xuất? answered | Pro from the account cache | Pro entry of the account | SignedIn(userId), then Guest | — | — |
| 1. Confirm the sign-out | — | — | Receive the confirmation<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Delete the entitlement cache | — | — | Delete the entitlement cache<br>*Interface: EntitlementRepository.clearCache* | 1. Receive the clear request<br>2. Remove every cache entry<br>*Incoming Interface: EntitlementRepository.clearCache*<br>*Outgoing Interface: EntitlementCache.clearAll* | 1. Receive the clear request<br>2. Pick the IO dispatcher<br>3. Remove the encrypted entry<br>*Incoming Interface: EntitlementCache.clearAll*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.remove* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Delete the stored value<br>*Interface: EncryptedSharedPreferences.remove* |
| 3. Set the plan to Free | — | — | — | take the Mutex, raise the refresh epoch, cancel the expiry timer and publish current = Free; no request is sent to the server<br>*Interface: Not needed* | — | — | — | — |
| 4. The sign-in state becomes guest | Return Free<br>*Interface: QuotaService.resolveGuest* | — | — | 1. Receive Guest from the collector<br>2. Resolve the plan of a guest<br>3. stay Free; no cache access and no request<br>*Incoming Interface: AuthRepository.authState*<br>*Outgoing Interface: QuotaService.resolveGuest* | — | Emit Guest after the sign-out<br>*Interface: AuthRepository.authState* | — | — |
| 5. Stop the verification | — | 1. Receive Guest from the collector<br>2. drop a pending verification of the account and do not acknowledge it (SRS Q24, A-F13-123)<br>*Interface: AuthRepository.authState* | — | — | — | Emit Guest after the sign-out<br>*Interface: AuthRepository.authState* | — | — |
| → Output State | Free (GUEST) | Pending verification dropped, no acknowledge | Sign-out flow continues in F01 | Free; expiry timer cancelled | 0 entries of the account | Guest | — | — |

###### 3.1.5.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_005

#### Sequence: LD_Quota_UC_001_SQ_005 — Delete the entitlement cache of the account when the user signs out   (Scenario: LD_Quota_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=QuotaService · P3=PurchaseCoordinator · P4=SignOutService · P5=EntitlementRepository · P6=EntitlementCache · P7=AuthRepository · P8=AppDispatchers · P9=EncryptedSharedPreferences
Input States: SignOutService = Sign-out confirmed, Đăng xuất? answered; EntitlementRepository = Pro from the account cache; EntitlementCache = Pro entry of the account; AuthRepository = SignedIn(userId), then Guest; PurchaseCoordinator = Verification may be pending; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SignOutService | confirm the sign-out with the button Đăng xuất in the confirmation Đăng xuất? (choice Giữ dữ liệu trên máy or Xóa dữ liệu trên máy) | — | async |  | Trigger: Touch; S12 (F01 flow); thread=Main |
| 1.1 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | main-safe; subscriptions on the server stay unchanged |
| 1.1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.clearAll() | — → Unit | sync |  | removes every account entry |
| 1.1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.remove(key) | String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.1.2 | EntitlementRepository | EntitlementRepository | take the Mutex, raise the refresh epoch, cancel the expiry timer and publish current = Free; no request is sent to the server (internal) | — | self |  | Output: EntitlementRepository = Free; a read that started before the sign-out is dropped (A-F13-209) |
| 2 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the sign-out finishes; emit Guest; thread=Dispatchers.Default |
| 2.1 | EntitlementRepository | QuotaService | QuotaService.resolveGuest() | — → EntitlementResolution | sync |  | Free (GUEST) |
| 2.2 | EntitlementRepository | EntitlementRepository | stay Free; no cache access and no request (internal) | — | self |  |  |
| 3 | AuthRepository | PurchaseCoordinator | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; emit Guest; thread=Dispatchers.Default |
| 3.1 | PurchaseCoordinator | PurchaseCoordinator | drop a pending verification of the account and do not acknowledge it (SRS Q24, A-F13-123) (internal) | — | self |  | Output: PurchaseCoordinator = IDLE |

##### 3.1.5.2.5 Restore Pro When a Guest Signs In to an Account With an Active Subscription

###### 3.1.5.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_Quota_UC_001_SQ_006<br>
**Description:** When the sign-in completes the collector sees SignedIn; the plan is read from the server, the cache is written and Pro is published, so S13 shows Pro if it is the screen the app returns to. Trigger: System

| Step | PlanScreen | PlanViewModel | QuotaService | LiveStateHolder | EntitlementRepository | BillingApiClient | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences | SubscriptionDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 is the screen to return to | Plan Free | Pure rules | isLive false | Free (guest) | Idle | No entry | Guest, then SignedIn(userId) | Online | — | — | — | Subscription of the account active |
| 1. The sign-in completes | — | — | — | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — | — |
| 2. Use the cache first | — | — | Return Free<br>*Interface: QuotaService.resolveFromCache* | — | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | — | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the stored value<br>*Interface: EncryptedSharedPreferences.getString* | — |
| 3. Read the server | — | — | Return Pro<br>*Interface: QuotaService.resolveFromServer* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Read the network flag<br>2. Read the live flag<br>3. Read the own subscription row<br>4. Read the current time and the monotonic clock<br>5. Resolve the plan from the server record<br>6. note the refresh epoch before the read; take the Mutex after it and drop an answer of a changed epoch<br>7. decide on the result of the server read; a failed read keeps the plan and the cache and sends no notice (A-F13-211)<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive*<br>*Interface: BillingApiClient.readSubscription*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromServer*<br>*Interface: TimeSource.elapsedNanos* | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the subscription row<br>*Incoming Interface: BillingApiClient.readSubscription*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnSubscription* | — | Return the access token<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Return the own row or null<br>*Interface: SubscriptionDb.readOwnSubscription* |
| 4. Store the cache | — | — | — | — | Write the entitlement cache<br>*Interface: EntitlementCache.write* | — | 1. Receive the entry<br>2. Pick the IO dispatcher<br>3. Write the encrypted entry<br>*Incoming Interface: EntitlementCache.write*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* | — |
| 5. Provide Pro | Render the Pro plan<br>*Interface: PlanViewModel.uiState* | 1. Receive Pro from the collector<br>2. Emit the screen state<br>*Incoming Interface: EntitlementRepository.current*<br>*Outgoing Interface: PlanViewModel.uiState* | — | — | 1. publish current = Pro and schedule the 7-day expiry timer<br>2. Emit the plan<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | — | — |
| → Output State | S13 shows Pro with both buttons disabled | Plan Pro | Pro (SERVER_ACTIVE) | — | 1. Pro published<br>2. a failed server read changes nothing | — | Entry written with verified_at = now and 7-day validity | — | — | — | — | — | — |

###### 3.1.5.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_006

#### Sequence: LD_Quota_UC_001_SQ_006 — Restore Pro when a guest signs in to an account with an active subscription   (Scenario: LD_Quota_UC_001_SC_ALTERNATE_005)
Participants: P1=PlanScreen · P2=PlanViewModel · P3=QuotaService · P4=LiveStateHolder · P5=EntitlementRepository · P6=BillingApiClient · P7=EntitlementCache · P8=AuthRepository · P9=NetworkMonitor · P10=TimeSource · P11=AppDispatchers · P12=EncryptedSharedPreferences · P13=SubscriptionDb
Input States: AuthRepository = Guest, then SignedIn(userId); EntitlementRepository = Free (guest); EntitlementCache = No entry; NetworkMonitor = Online; LiveStateHolder = isLive false; BillingApiClient = Idle; SubscriptionDb = Subscription of the account active; QuotaService = Pure rules; PlanViewModel = Plan Free; PlanScreen = S13 is the screen to return to
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the user completes the sign-in; the value changes from Guest to SignedIn; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | no entry: a guest keeps no cache |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age needs the current time |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | no entry: Free (NO_CACHE) |
| 1.5 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.6 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 1.7 | EntitlementRepository | EntitlementRepository | note the refresh epoch; the read runs outside the lock (internal) | — | self |  | A-F13-209 |
| 1.8 | EntitlementRepository | BillingApiClient | BillingApiClient.readSubscription() | — → Result<SubscriptionRecord?> | sync |  | own row only, RLS; plan pro_month or pro_year, status active or canceled, expires_at in the future |
| 1.8.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.8.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.8.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnSubscription() | — → SubscriptionRecord? | sync |  | GET with the user JWT under RLS; thread=Dispatchers.IO |
| 1.9 | EntitlementRepository | EntitlementRepository | decide on the result of the server read (internal) | — | self | alt [the server read returned a value] | A-F13-211 |
| 1.9.1 | EntitlementRepository | EntitlementRepository | take the Mutex and drop the answer when the epoch or the sign-in state changed during the read (internal) | — | self |  | A-F13-209 |
| 1.9.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now for the expires_at comparison |
| 1.9.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic mark stored with the entry (A-F13-217) |
| 1.9.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromServer(record, nowMs) | SubscriptionRecord?, Long → EntitlementResolution | sync |  | active and expires_at after now: Pro (SERVER_ACTIVE) |
| 1.9.5 | EntitlementRepository | EntitlementCache | EntitlementCache.write(entry) | CachedEntitlement → Unit | sync |  | plan, expiresAtMs, verifiedAtMs = now, monotonic mark; valid for 7 days |
| 1.9.5.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.9.5.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.9.6 | EntitlementRepository | EntitlementRepository | publish current = Pro and schedule the 7-day expiry timer (internal) | — | self |  | Output: EntitlementRepository = Pro |
| 1.9.6.1 | EntitlementRepository | PlanViewModel | EntitlementRepository.current() | — → Entitlement | async |  | emit Pro; thread=Dispatchers.Default |
| 1.9.6.1.1 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | current plan Pro, both purchase buttons disabled; thread=Main |
| 1.9.7 | — | — | — | — | — | else [the server read failed: HTTP 401, 5xx or timeout] | A-F13-211: failure is not a plan |
| 1.9.8 | EntitlementRepository | EntitlementRepository | keep current and the cache as they are; no notice; the next trigger reads again (internal) | — | self |  | Output: EntitlementRepository = unchanged |
| 1.9.9 | — | — | — | — | — | end |  |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Keep Pro at Exactly 7 Days of Cache Age

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_Quota_UC_001_SQ_007<br>
**Description:** Offline with a cache entry verified exactly 604,800 s ago, the rule age at most 7 days is inclusive, so Pro is kept and the cache is unchanged. Trigger: System

| Step | QuotaService | EntitlementRepository | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Pure rules | Plan not yet determined | Pro entry verified exactly 7 days ago | SignedIn(userId) | Offline | — | — | — |
| 1. The sign-in state arrives | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — |
| 2. Compare the age with 7 days | Return Pro from the cache<br>*Interface: QuotaService.resolveFromCache* | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the stored value<br>*Interface: EncryptedSharedPreferences.getString* |
| 3. Provide Pro | — | publish current = Pro from the cache; the expiry timer is set 1 ms ahead because the boundary is the last valid instant<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Send no request | — | Read the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| → Output State | Pro (CACHE_VALID) at the boundary | Pro from cache | Entry unchanged | — | — | — | — | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_007

#### Sequence: LD_Quota_UC_001_SQ_007 — Keep Pro at exactly 7 days of cache age   (Scenario: LD_Quota_UC_001_SC_EDGE_001)
Participants: P1=QuotaService · P2=EntitlementRepository · P3=EntitlementCache · P4=AuthRepository · P5=NetworkMonitor · P6=TimeSource · P7=AppDispatchers · P8=EncryptedSharedPreferences
Input States: AuthRepository = SignedIn(userId); EntitlementRepository = Plan not yet determined; EntitlementCache = Pro entry verified exactly 7 days ago; NetworkMonitor = Offline; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts and the collector delivers its first value; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | entry: verified_at = now minus 604,800,000 ms |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age = 604,800,000 ms on the wall clock; the age that counts is read on the monotonic clock (A-F13-217) |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | boundary: age is not greater than 604,800,000 ms, so Pro (CACHE_VALID); one more millisecond gives Free |
| 1.5 | EntitlementRepository | EntitlementRepository | publish current = Pro from the cache; the expiry timer is set 1 ms ahead because the boundary is the last valid instant (internal) | — | self |  | Output: EntitlementRepository = Pro from cache |
| 1.6 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: offline |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Fall Back to Free When the Offline Cache Is Older Than 7 Days

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_Quota_UC_001_SQ_008<br>
**Description:** Offline with a cache entry 8 days old, the entry is marked expired and never used, the plan is Free and one notice says that the Pro entitlement could not be verified. Trigger: System

| Step | EntitlementNoticeHost | EntitlementNoticeViewModel | QuotaService | LiveStateHolder | EntitlementRepository | EntitlementCache | AuthRepository | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | Pure rules | isLive false | Plan not yet determined | Pro entry verified 8 days ago | SignedIn(userId) | Offline | — | — | — |
| 1. The sign-in state arrives | — | — | — | — | Receive SignedIn(userId) from the collector<br>*Interface: AuthRepository.authState* | — | Emit the sign-in state<br>*Interface: AuthRepository.authState* | — | — | — | — |
| 2. Refuse the old cache | — | — | Return Free<br>*Interface: QuotaService.resolveFromCache* | — | 1. Read the cache entry of the account<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>*Interface: EntitlementCache.read*<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | 1. Return the entry or null<br>2. Pick the IO dispatcher<br>3. Read the encrypted entry<br>*Incoming Interface: EntitlementCache.read*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.getString* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the stored value<br>*Interface: EncryptedSharedPreferences.getString* |
| 3. Check live and network | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Read the network flag<br>2. Read the live flag<br>*Interface: NetworkMonitor.isOnline*<br>*Interface: LiveActivityGate.isLive* | — | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| 4. Mark the cache expired | — | — | — | — | Mark the cache entry expired<br>*Interface: EntitlementCache.markExpired* | 1. Receive the account id<br>2. Pick the IO dispatcher<br>3. Rewrite the encrypted entry<br>*Incoming Interface: EntitlementCache.markExpired*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* |
| 5. Provide Free | — | — | — | — | publish current = Free; the expiry timer is not needed<br>*Interface: Not needed* | — | — | — | — | — | — |
| 6. Tell the user | 1. Receive the effect<br>2. Show the entitlement notice<br>*Interface: EntitlementNoticeViewModel.effects* | 1. Receive the notice from the collector<br>2. Emit the one-shot effect<br>*Incoming Interface: EntitlementRepository.notices*<br>*Outgoing Interface: EntitlementNoticeViewModel.effects* | — | — | Emit the notice<br>*Interface: EntitlementRepository.notices* | — | — | — | — | — | — |
| → Output State | 1 notice shown over the current screen | 1 effect emitted | Free (CACHE_EXPIRED) | — | Free published; 1 notice emitted | Entry marked expired; 0 uses of the cached Pro | — | — | — | — | — |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_008

#### Sequence: LD_Quota_UC_001_SQ_008 — Fall back to Free when the offline cache is older than 7 days   (Scenario: LD_Quota_UC_001_SC_EXCEPTION_001)
Participants: P1=EntitlementNoticeHost · P2=EntitlementNoticeViewModel · P3=QuotaService · P4=LiveStateHolder · P5=EntitlementRepository · P6=EntitlementCache · P7=AuthRepository · P8=NetworkMonitor · P9=TimeSource · P10=AppDispatchers · P11=EncryptedSharedPreferences
Input States: AuthRepository = SignedIn(userId); EntitlementRepository = Plan not yet determined; EntitlementCache = Pro entry verified 8 days ago; NetworkMonitor = Offline; LiveStateHolder = isLive false; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | AuthRepository | EntitlementRepository | AuthRepository.authState() | — → AuthState | async |  | Trigger: System; the app starts and the collector delivers its first value; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | EntitlementCache | EntitlementCache.read(userId) | String → CachedEntitlement? | sync |  | entry: plan pro_month, verified_at = 8 days ago |
| 1.1.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference read |
| 1.1.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.getString(key, defValue) | String, String? → String? | sync |  | key entitlement.<userId>; thread=Dispatchers.IO |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age = 691,200 s |
| 1.3 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.4 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | age greater than 604,800 s, or the wall clock is more than 5 minutes behind the stored mark (A-F13-217): Free (CACHE_EXPIRED) |
| 1.5 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: offline, no request |
| 1.6 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the downgrade is applied at once |
| 1.7 | EntitlementRepository | EntitlementCache | EntitlementCache.markExpired(userId) | String → Unit | sync |  | the entry must never be used again |
| 1.7.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 1.7.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | entry rewritten with expired = true; thread=Dispatchers.IO |
| 1.8 | EntitlementRepository | EntitlementRepository | publish current = Free; the expiry timer is not needed (internal) | — | self |  | Output: EntitlementRepository = Free |
| 1.9 | EntitlementRepository | EntitlementNoticeViewModel | EntitlementRepository.notices() | — → EntitlementNotice | async |  | emit PRO_NOT_VERIFIED once; buffered channel; thread=Dispatchers.Default |
| 1.9.1 | EntitlementNoticeViewModel | EntitlementNoticeHost | EntitlementNoticeViewModel.effects() | — → NoticeUiEffect | async |  | ShowNotice(entitlement_unverified); thread=Main |
| 1.9.1.1 | EntitlementNoticeHost | EntitlementNoticeHost | show 1 notice that the Pro entitlement could not be verified over the current screen (internal) | — | self |  | the screen underneath is not interrupted; A-F13-121 |

##### 3.1.5.4.2 Keep the LIVE Session Running When the Offline Cache Expires

###### 3.1.5.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_Quota_UC_001_SQ_009<br>
**Description:** The expiry timer fires during a LIVE session: the plan is held as Pro with a pending downgrade, nothing is shown, and when the session leaves live Free is applied with one notice. Trigger: System

| Step | EntitlementNoticeHost | EntitlementNoticeViewModel | QuotaService | LiveStateHolder | EntitlementRepository | EntitlementCache | NetworkMonitor | TimeSource | AppDispatchers | EncryptedSharedPreferences |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | — | Pure rules | isLive true (LIVE) | Pro from cache; expiry timer pending | Pro entry; age 7 days + 1 s at the timer | Offline at the timer; online or offline at the end of LIVE | — | — | — |
| 1. The cache age passes 7 days | — | — | Return Free<br>*Interface: QuotaService.resolveFromCache* | — | 1. Receive the timer<br>2. Read the current time and the monotonic clock<br>3. Resolve the plan from the cache<br>*Interface: TimeSource.nowMs*<br>*Interface: QuotaService.resolveFromCache*<br>*Interface: TimeSource.elapsedNanos* | — | — | Return the time and the monotonic clock<br>*Interface: TimeSource.nowMs*<br>*Interface: TimeSource.elapsedNanos* | — | — |
| 2. Do not lower the plan during LIVE | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | 1. Read the live flag<br>2. decide whether the downgrade may be applied now<br>3. keep current = Pro for the running session and store pendingDowngrade = Free; no notice, no banner; the session is not interrupted<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — |
| 3. The session leaves LIVE | — | — | — | Emit false when the session ends<br>*Interface: LiveActivityGate.isLive* | 1. Receive false from the collector<br>2. a pending downgrade exists: ask the server first when the device is online (A-F13-213)<br>3. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| 4. Refresh first when online | — | — | — | — | online: read the server first as in LD_Quota_UC_001_SQ_001; an active or canceled subscription drops pendingDowngrade, rewrites the cache and sends no notice (A-F13-213)<br>*Interface: Not needed* | — | — | — | — | — |
| 5. Apply the downgrade when the plan is not confirmed | — | — | — | — | 1. Mark the cache entry expired<br>2. publish current = Free and drop the pending downgrade<br>*Interface: EntitlementCache.markExpired* | 1. Receive the account id<br>2. Pick the IO dispatcher<br>3. Rewrite the encrypted entry<br>*Incoming Interface: EntitlementCache.markExpired*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: EncryptedSharedPreferences.putString* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Persist the encrypted value<br>*Interface: EncryptedSharedPreferences.putString* |
| 6. Tell the user | 1. Receive the effect<br>2. Show the entitlement notice<br>*Interface: EntitlementNoticeViewModel.effects* | 1. Receive the notice from the collector<br>2. Emit the one-shot effect<br>*Incoming Interface: EntitlementRepository.notices*<br>*Outgoing Interface: EntitlementNoticeViewModel.effects* | — | — | Emit the notice<br>*Interface: EntitlementRepository.notices* | — | — | — | — | — |
| → Output State | 1 notice after the session | 1 effect emitted after the session | Free (CACHE_EXPIRED) | Session never interrupted | Pro held for the running session, then Pro confirmed (online) or Free (offline or not confirmed) | Entry marked expired after the session | — | — | — | — |

###### 3.1.5.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_001_SQ_009

#### Sequence: LD_Quota_UC_001_SQ_009 — Keep the LIVE session running when the offline cache expires   (Scenario: LD_Quota_UC_001_SC_EXCEPTION_002)
Participants: P1=System · P2=EntitlementNoticeHost · P3=EntitlementNoticeViewModel · P4=QuotaService · P5=LiveStateHolder · P6=EntitlementRepository · P7=EntitlementCache · P8=NetworkMonitor · P9=TimeSource · P10=AppDispatchers · P11=EncryptedSharedPreferences
Input States: EntitlementRepository = Pro from cache, expiry timer pending; LiveStateHolder = isLive true (LIVE); EntitlementCache = Pro entry, age 7 days + 1 s at the timer; NetworkMonitor = Offline; QuotaService = Pure rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | EntitlementRepository | the expiry timer fires at verified_at + 7 days + 1 ms (one delay, no polling) | — | async |  | Trigger: System; offline; session LIVE; thread=Dispatchers.Default |
| 1.1 | EntitlementRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | age = 7 days + 1 s |
| 1.2 | EntitlementRepository | TimeSource | TimeSource.elapsedNanos() | — → Long | sync |  | monotonic age of the cache entry (A-F13-217) |
| 1.3 | EntitlementRepository | QuotaService | QuotaService.resolveFromCache(entry, nowMs, elapsedNanos) | CachedEntitlement?, Long, Long → EntitlementResolution | sync |  | entry kept in memory from the last resolution; age greater than 604,800 s: Free (CACHE_EXPIRED) |
| 1.4 | EntitlementRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value true: the session is LIVE |
| 1.5 | EntitlementRepository | EntitlementRepository | decide whether the downgrade may be applied now (internal) | — | self | alt [session is LIVE] |  |
| 1.5.1 | EntitlementRepository | EntitlementRepository | keep current = Pro for the running session and store pendingDowngrade = Free; no notice, no banner; the session is not interrupted (internal) | — | self |  | Output: EntitlementRepository = Pro held, pending Free |
| 1.5.2 | — | — | — | — | — | else [session is not live] | no session to protect |
| 1.5.3 | — | — | — | — | — | ref [LD_Quota_UC_001_SQ_008] | apply Free at once and show the notice as in the exception without a live session |
| 1.5.4 | — | — | — | — | — | end |  |
| 2 | LiveStateHolder | EntitlementRepository | LiveActivityGate.isLive() | — → Boolean | async |  | Trigger: System; the session leaves LIVE; emit false; thread=Dispatchers.Default |
| 2.1 | EntitlementRepository | EntitlementRepository | a pending downgrade exists: do not apply it before the server is asked when the device is online (A-F13-213) (internal) | — | self |  |  |
| 2.2 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value read at the moment the session leaves LIVE; true: online, false: offline |
| 2.3 | EntitlementRepository | EntitlementRepository | decide the order of the refresh and the downgrade (internal) | — | self | alt [online and the server confirms an active or canceled subscription with expires_at after now] | A-F13-213 |
| 2.3.1 | — | — | — | — | — | ref [LD_Quota_UC_001_SQ_001] | Steps 1.8 to 1.10 only: note the epoch, read the own subscription, resolve the plan, write the cache; nothing before them is repeated |
| 2.3.2 | EntitlementRepository | EntitlementRepository | drop pendingDowngrade and keep current = Pro; the cache was rewritten; no notice (internal) | — | self |  | Output: EntitlementRepository = Pro confirmed |
| 2.3.3 | — | — | — | — | — | else [offline, or the read failed, or no active subscription] | the downgrade is applied at once (A-F13-116, A-F13-213) |
| 2.3.4 | EntitlementRepository | EntitlementCache | EntitlementCache.markExpired(userId) | String → Unit | sync |  | the entry must never be used again |
| 2.3.4.1 | EntitlementCache | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the encrypted preference write |
| 2.3.4.2 | EntitlementCache | EncryptedSharedPreferences | EncryptedSharedPreferences.putString(key, value) | String, String → Unit | sync |  | entry rewritten with expired = true; thread=Dispatchers.IO |
| 2.3.5 | EntitlementRepository | EntitlementRepository | publish current = Free and drop the pending downgrade (internal) | — | self |  | Output: EntitlementRepository = Free |
| 2.3.6 | EntitlementRepository | EntitlementNoticeViewModel | EntitlementRepository.notices() | — → EntitlementNotice | async |  | emit PRO_NOT_VERIFIED once; buffered channel; thread=Dispatchers.Default |
| 2.3.6.1 | EntitlementNoticeViewModel | EntitlementNoticeHost | EntitlementNoticeViewModel.effects() | — → NoticeUiEffect | async |  | ShowNotice(entitlement_unverified); thread=Main |
| 2.3.6.1.1 | EntitlementNoticeHost | EntitlementNoticeHost | show 1 notice that the Pro entitlement could not be verified over the current screen (internal) | — | self |  | the screen underneath is not interrupted; A-F13-121 |
| 2.3.7 | — | — | — | — | — | end |  |

---

### 3.1.6 Quota – Show Plan Benefits and Limits

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Quota_UC_002<br>
**Description:** The SW shall show on S13 the Free and Pro benefits of BR-003, the current plan of the user, the price of each Pro plan returned by Google Play Billing, and the AI script usage of the current period; for a user in guest mode it shall show the Free plan and no AI script usage.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Show Free and Pro Benefits to a Free User

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_Quota_UC_002_SQ_001<br>
**Description:** S13 opens for a signed-in Free user: the six-row table, the Google Play prices, the Free marker, the weekly AI usage out of 3 and two enabled buttons. Trigger: Touch

| Step | PlanScreen | PlanViewModel | QuotaService | PurchaseCoordinator | EntitlementRepository | PlayBillingAdapter | BillingApiClient | AuthRepository | NetworkMonitor | AppDispatchers | BillingClient | SubscriptionDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 opening | State not built | Pure rules | Progress IDLE | Current plan Free | Connected | Idle | SignedIn(userId) | — | — | — | ai_usage row of the current week |
| 1. Open S13 | 1. Compose the screen<br>2. Send the screen-opened action<br>*Interface: PlanViewModel.onEvent* | Receive ScreenOpened<br>*Interface: PlanViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 2. Show the benefits table | — | Read the six benefit rows<br>*Interface: QuotaService.benefits* | Return the six rows<br>*Interface: QuotaService.benefits* | — | — | — | — | — | — | — | — | — |
| 3. Get the prices from Google Play | — | Ask for the products and their prices<br>*Interface: PurchaseCoordinator.plans* | — | 1. Receive the request<br>2. Ask the adapter for the ProductDetails<br>*Incoming Interface: PurchaseCoordinator.plans*<br>*Outgoing Interface: PlayBillingAdapter.productDetails* | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Query the product details<br>*Incoming Interface: PlayBillingAdapter.productDetails*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: BillingClient.queryProductDetailsAsync* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the two products through the listener<br>*Interface: BillingClient.queryProductDetailsAsync* | — |
| 4. Refresh the plan and read the usage | — | 1. Read the sign-in state<br>2. Refresh the plan<br>3. Read the AI usage<br>*Interface: AuthRepository.authState*<br>*Interface: EntitlementRepository.refresh*<br>*Interface: EntitlementRepository.usage* | Return 12 units per week (3 turns)<br>*Interface: QuotaService.aiLimit* | — | 1. Receive the refresh request<br>2. Receive the usage request<br>3. Read the sign-in state<br>4. Read the network flag<br>5. Ask for the AI limit and the period of the plan<br>6. Read the own usage row of that period<br>*Incoming Interface: EntitlementRepository.refresh*<br>*Incoming Interface: EntitlementRepository.usage*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: NetworkMonitor.isOnline*<br>*Outgoing Interface: BillingApiClient.readUsage*<br>*Outgoing Interface: QuotaService.aiLimit* | — | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the usage row<br>*Incoming Interface: BillingApiClient.readUsage*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnUsage* | 1. Return SignedIn(userId)<br>2. Return the access token<br>*Interface: AuthRepository.authState*<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Return the own usage row<br>*Interface: SubscriptionDb.readOwnUsage* |
| 5. Build the state | Render S13<br>*Interface: PlanViewModel.uiState* | 1. build PlanUiState: Free marker, usage = used units divided by 4 over 3, price labels from ProductDetails, buyEnabled = true, no message<br>2. Emit the screen state<br>*Interface: PlanViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Benefits table, prices, Free marker, usage (units / 4) / 3, 2 enabled buttons | State built with 0 hard-coded prices | AI limit 12 units per week | — | Free confirmed by the server | Two products returned | Usage row returned | — | — | — | — | Own rows read, 0 rows changed |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_002_SQ_001

#### Sequence: LD_Quota_UC_002_SQ_001 — Show Free and Pro benefits to a Free user   (Scenario: LD_Quota_UC_002_SC_MAIN_001)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=QuotaService · P5=PurchaseCoordinator · P6=EntitlementRepository · P7=PlayBillingAdapter · P8=BillingApiClient · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=BillingClient · P13=SubscriptionDb
Input States: PlanScreen = S13 opening; PlanViewModel = State not built; PurchaseCoordinator = Progress IDLE; AuthRepository = SignedIn(userId); EntitlementRepository = Current plan Free; BillingApiClient = Idle; SubscriptionDb = ai_usage row of the current week; QuotaService = Pure rules; PlayBillingAdapter = Connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | open S13 Nâng cấp Pro | — | async |  | Trigger: Touch; the collectors of the initialization are registered; thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | ScreenOpened |
| 1.1.1 | PlanViewModel | QuotaService | QuotaService.benefits() | — → List<BenefitRow> | sync |  | six rows verbatim: Thời lượng/phiên, Kịch bản AI, Lưu kịch bản, Luật, Panic, Rehearsal chấm điểm |
| 1.1.2 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.productDetails() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1.1 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the callback bridge |
| 1.1.2.1.2 | PlayBillingAdapter | BillingClient | BillingClient.queryProductDetailsAsync(params, listener) | QueryProductDetailsParams, ProductDetailsResponseListener → Unit | sync |  | monthly (PRICE_X1) and yearly (PRICE_X2) products; formattedPrice is shown, no amount in code; thread=Dispatchers.IO |
| 1.1.3 | PlanViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.1.4 | PlanViewModel | EntitlementRepository | EntitlementRepository.refresh() | — → Result<Entitlement> | sync |  | online, signed in, not live |
| 1.1.4.1 | — | — | — | — | — | ref [LD_Quota_UC_001_SQ_002] | read the own subscription and resolve the plan: no active subscription, so Free; cache entry removed if present |
| 1.1.5 | PlanViewModel | EntitlementRepository | EntitlementRepository.usage() | — → Result<UsageSummary?> | sync |  | usage of the current period |
| 1.1.5.1 | EntitlementRepository | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId): a guest returns null at once |
| 1.1.5.2 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.1.5.3 | EntitlementRepository | QuotaService | QuotaService.aiLimit(plan) | Plan → AiLimit | sync |  | FREE: 12 units per week (3 turns); the period is WEEK (A-SP-52) |
| 1.1.5.4 | EntitlementRepository | BillingApiClient | BillingApiClient.readUsage(period) | UsagePeriod → Result<UsageRow?> | sync |  | own row only, RLS; period from the AI limit; a failed read is a failure and S13 shows no usage line (A-F13-211) |
| 1.1.5.4.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.1.5.4.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.1.5.4.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnUsage(period) | UsagePeriod → UsageRow? | sync |  | GET with the user JWT under RLS; period WEEK, ai_usage.units = 4n units, read as stored, not multiplied (A-SP-65, A-F13-203); thread=Dispatchers.IO |
| 1.1.6 | PlanViewModel | PlanViewModel | build PlanUiState: Free marker, usage line = used units divided by 4 over 3, price labels from ProductDetails, buyEnabled = true, no message (internal) | — | self |  | Output: PlanViewModel = S13 state ready |
| 1.1.7 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | benefits table, prices, marker on the Free column, usage line, 2 enabled buttons; thread=Main |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Show the Current Pro Plan to a Pro User

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Quota_UC_002_SQ_002<br>
**Description:** S13 opens for a Pro user: the same table, the marker on the Pro column with the period and the expiry date, the monthly usage out of 100 and both buttons disabled. Trigger: Touch

| Step | PlanScreen | PlanViewModel | QuotaService | PurchaseCoordinator | EntitlementRepository | PlayBillingAdapter | BillingApiClient | AuthRepository | NetworkMonitor | AppDispatchers | BillingClient | SubscriptionDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 opening | State not built | Pure rules | Progress IDLE | Current plan Pro | Connected | Idle | SignedIn(userId) | — | — | — | ai_usage row of the current month |
| 1. Open S13 | 1. Compose the screen<br>2. Send the screen-opened action<br>*Interface: PlanViewModel.onEvent* | Receive ScreenOpened<br>*Interface: PlanViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 2. Show the benefits table | — | Read the six benefit rows<br>*Interface: QuotaService.benefits* | Return the six rows<br>*Interface: QuotaService.benefits* | — | — | — | — | — | — | — | — | — |
| 3. Get the prices from Google Play | — | Ask for the products and their prices<br>*Interface: PurchaseCoordinator.plans* | — | 1. Receive the request<br>2. Ask the adapter for the ProductDetails<br>*Incoming Interface: PurchaseCoordinator.plans*<br>*Outgoing Interface: PlayBillingAdapter.productDetails* | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Query the product details<br>*Incoming Interface: PlayBillingAdapter.productDetails*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: BillingClient.queryProductDetailsAsync* | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the two products through the listener<br>*Interface: BillingClient.queryProductDetailsAsync* | — |
| 4. Refresh the plan and read the usage | — | 1. Read the sign-in state<br>2. Refresh the plan<br>3. Read the AI usage<br>*Interface: AuthRepository.authState*<br>*Interface: EntitlementRepository.refresh*<br>*Interface: EntitlementRepository.usage* | Return 400 units per month (100 turns)<br>*Interface: QuotaService.aiLimit* | — | 1. Receive the refresh request<br>2. Receive the usage request<br>3. Read the sign-in state<br>4. Read the network flag<br>5. Ask for the AI limit and the period of the plan<br>6. Read the own usage row of that period<br>*Incoming Interface: EntitlementRepository.refresh*<br>*Incoming Interface: EntitlementRepository.usage*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: NetworkMonitor.isOnline*<br>*Outgoing Interface: BillingApiClient.readUsage*<br>*Outgoing Interface: QuotaService.aiLimit* | — | 1. Receive the read request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Read the usage row<br>*Incoming Interface: BillingApiClient.readUsage*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: SubscriptionDb.readOwnUsage* | 1. Return SignedIn(userId)<br>2. Return the access token<br>*Interface: AuthRepository.authState*<br>*Interface: AuthRepository.accessToken* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Return the own usage row<br>*Interface: SubscriptionDb.readOwnUsage* |
| 5. Build the state | Render S13<br>*Interface: PlanViewModel.uiState* | 1. build PlanUiState: Pro marker with the period (monthly or yearly) and the expiry date from expiresAtMs, usage = used units divided by 4 over 100, buyEnabled = false<br>2. Emit the screen state<br>*Interface: PlanViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Pro marker with period and expiry date, usage (units / 4) / 100, 2 disabled buttons | State built from the plan and expires_at | AI limit 400 units per month | — | Pro confirmed with expires_at | Two products returned | Usage row returned | — | — | — | — | Own rows read, 0 rows changed |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_002_SQ_002

#### Sequence: LD_Quota_UC_002_SQ_002 — Show the current Pro plan to a Pro user   (Scenario: LD_Quota_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=QuotaService · P5=PurchaseCoordinator · P6=EntitlementRepository · P7=PlayBillingAdapter · P8=BillingApiClient · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=BillingClient · P13=SubscriptionDb
Input States: PlanScreen = S13 opening; PlanViewModel = State not built; PurchaseCoordinator = Progress IDLE; AuthRepository = SignedIn(userId); EntitlementRepository = Current plan Pro; BillingApiClient = Idle; SubscriptionDb = ai_usage row of the current month; QuotaService = Pure rules; PlayBillingAdapter = Connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | open S13 Nâng cấp Pro | — | async |  | Trigger: Touch; the collectors of the initialization are registered; thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | ScreenOpened |
| 1.1.1 | PlanViewModel | QuotaService | QuotaService.benefits() | — → List<BenefitRow> | sync |  | six rows verbatim: Thời lượng/phiên, Kịch bản AI, Lưu kịch bản, Luật, Panic, Rehearsal chấm điểm |
| 1.1.2 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.productDetails() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1.1 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the callback bridge |
| 1.1.2.1.2 | PlayBillingAdapter | BillingClient | BillingClient.queryProductDetailsAsync(params, listener) | QueryProductDetailsParams, ProductDetailsResponseListener → Unit | sync |  | monthly (PRICE_X1) and yearly (PRICE_X2) products; formattedPrice is shown, no amount in code; thread=Dispatchers.IO |
| 1.1.3 | PlanViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.1.4 | PlanViewModel | EntitlementRepository | EntitlementRepository.refresh() | — → Result<Entitlement> | sync |  | online, signed in, not live |
| 1.1.4.1 | — | — | — | — | — | ref [LD_Quota_UC_001_SQ_001] | read the own subscription and resolve the plan: active subscription, so Pro with expires_at; cache rewritten |
| 1.1.5 | PlanViewModel | EntitlementRepository | EntitlementRepository.usage() | — → Result<UsageSummary?> | sync |  | usage of the current period |
| 1.1.5.1 | EntitlementRepository | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 1.1.5.2 | EntitlementRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.1.5.3 | EntitlementRepository | QuotaService | QuotaService.aiLimit(plan) | Plan → AiLimit | sync |  | PRO_MONTH or PRO_YEAR: 400 units per month (100 turns); the period is MONTH (A-SP-52) |
| 1.1.5.4 | EntitlementRepository | BillingApiClient | BillingApiClient.readUsage(period) | UsagePeriod → Result<UsageRow?> | sync |  | own row only, RLS; period from the AI limit; a failed read is a failure and S13 shows no usage line (A-F13-211) |
| 1.1.5.4.1 | BillingApiClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 1.1.5.4.2 | BillingApiClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.1.5.4.3 | BillingApiClient | SubscriptionDb | SubscriptionDb.readOwnUsage(period) | UsagePeriod → UsageRow? | sync |  | GET with the user JWT under RLS; period MONTH, ai_usage.units = 4n units, read as stored, not multiplied (A-SP-65, A-F13-203); thread=Dispatchers.IO |
| 1.1.6 | PlanViewModel | PlanViewModel | build PlanUiState: Pro marker with the period (monthly or yearly) and the expiry date from expiresAtMs, usage line = used units divided by 4 over 100, buyEnabled = false (internal) | — | self |  | Output: PlanViewModel = S13 state ready |
| 1.1.7 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | benefits table, marker on the Pro column with period and expiry date, usage line, 2 disabled buttons; thread=Main |

##### 3.1.6.2.2 Show the Free Benefits Without AI Usage to a Guest

###### 3.1.6.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Quota_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Quota_UC_002_SQ_003<br>
**Description:** S13 opens for a guest: the table, the Google Play prices, the Free marker and two enabled buttons, with no AI usage line and no request to the server. Trigger: Touch

| Step | PlanScreen | PlanViewModel | QuotaService | PurchaseCoordinator | EntitlementRepository | PlayBillingAdapter | AuthRepository | AppDispatchers | BillingClient |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S13 opening | State not built | Pure rules | Progress IDLE | Current plan Free | Connected | Guest (no JWT) | — | — |
| 1. Open S13 | 1. Compose the screen<br>2. Send the screen-opened action<br>*Interface: PlanViewModel.onEvent* | Receive ScreenOpened<br>*Interface: PlanViewModel.onEvent* | — | — | — | — | — | — | — |
| 2. Show the benefits table | — | Read the six benefit rows<br>*Interface: QuotaService.benefits* | Return the six rows<br>*Interface: QuotaService.benefits* | — | — | — | — | — | — |
| 3. Get the prices from Google Play | — | Ask for the products and their prices<br>*Interface: PurchaseCoordinator.plans* | — | 1. Receive the request<br>2. Ask the adapter for the ProductDetails<br>*Incoming Interface: PurchaseCoordinator.plans*<br>*Outgoing Interface: PlayBillingAdapter.productDetails* | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Query the product details<br>*Incoming Interface: PlayBillingAdapter.productDetails*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: BillingClient.queryProductDetailsAsync* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the two products through the listener<br>*Interface: BillingClient.queryProductDetailsAsync* |
| 4. Skip the server for a guest | — | 1. Read the sign-in state<br>2. Read the AI usage<br>*Interface: AuthRepository.authState*<br>*Interface: EntitlementRepository.usage* | — | — | 1. Receive the usage request<br>2. Read the sign-in state<br>*Incoming Interface: EntitlementRepository.usage*<br>*Outgoing Interface: AuthRepository.authState* | — | Return Guest<br>*Interface: AuthRepository.authState* | — | — |
| 5. Build the state | Render S13<br>*Interface: PlanViewModel.uiState* | 1. build PlanUiState: Free marker, no usage line, price labels from ProductDetails, buyEnabled = true<br>2. Emit the screen state<br>*Interface: PlanViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | Benefits table, prices, Free marker, 0 usage lines, 2 enabled buttons | State built without usage | Six rows given | — | usage() returned null without a request | Two products returned | — | — | — |

###### 3.1.6.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Quota_UC_002_SQ_003

#### Sequence: LD_Quota_UC_002_SQ_003 — Show the Free benefits without AI usage to a guest   (Scenario: LD_Quota_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=PlanScreen · P3=PlanViewModel · P4=QuotaService · P5=PurchaseCoordinator · P6=EntitlementRepository · P7=PlayBillingAdapter · P8=AuthRepository · P9=AppDispatchers · P10=BillingClient
Input States: PlanScreen = S13 opening; PlanViewModel = State not built; PurchaseCoordinator = Progress IDLE; AuthRepository = Guest (no JWT); EntitlementRepository = Current plan Free; QuotaService = Pure rules; PlayBillingAdapter = Connected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | PlanScreen | open S13 Nâng cấp Pro | — | async |  | Trigger: Touch; the collectors of the initialization are registered; thread=Main |
| 1.1 | PlanScreen | PlanViewModel | PlanViewModel.onEvent(event) | PlanUiEvent → Unit | sync |  | ScreenOpened |
| 1.1.1 | PlanViewModel | QuotaService | QuotaService.benefits() | — → List<BenefitRow> | sync |  | six rows verbatim: Thời lượng/phiên, Kịch bản AI, Lưu kịch bản, Luật, Panic, Rehearsal chấm điểm |
| 1.1.2 | PlanViewModel | PurchaseCoordinator | PurchaseCoordinator.plans() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1 | PurchaseCoordinator | PlayBillingAdapter | PlayBillingAdapter.productDetails() | — → Result<List<PlanProduct>> | sync |  | main-safe |
| 1.1.2.1.1 | PlayBillingAdapter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the callback bridge |
| 1.1.2.1.2 | PlayBillingAdapter | BillingClient | BillingClient.queryProductDetailsAsync(params, listener) | QueryProductDetailsParams, ProductDetailsResponseListener → Unit | sync |  | monthly (PRICE_X1) and yearly (PRICE_X2) products; formattedPrice is shown, no amount in code; thread=Dispatchers.IO |
| 1.1.3 | PlanViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value Guest: no refresh is requested |
| 1.1.4 | PlanViewModel | EntitlementRepository | EntitlementRepository.usage() | — → Result<UsageSummary?> | sync |  | usage of the current period |
| 1.1.4.1 | EntitlementRepository | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value Guest: return Result.success(null); no ai_usage row exists, 0 requests |
| 1.1.5 | PlanViewModel | PlanViewModel | build PlanUiState: Free marker, no usage line, price labels from ProductDetails, buyEnabled = true (internal) | — | self |  | Output: PlanViewModel = S13 state ready |
| 1.1.6 | PlanViewModel | PlanScreen | PlanViewModel.uiState() | — → PlanUiState | async |  | benefits table, prices, marker on the Free column, 0 usage lines, 2 enabled buttons; thread=Main |

#### 3.1.6.3 Edge Scenario

*None defined.*

#### 3.1.6.4 Exception Scenario

*None defined.*


## 3.2 Software Modes

The modes follow `SM_BILLINGENTITLEMENT_MODES` of the SRS. The mode is derived from the sign-in state, the purchase progress, the origin of the plan (server or cache) and `LiveActivityGate.isLive`; the session state itself is owned by F10 (A-F13-116).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| FREE | The plan is Free; a guest is always here | App start without Pro, guest mode, server answers no active subscription, rejected purchase, sign-out | A purchase result arrives, or the server or the cache returns Pro | Free limits apply; S13 enables both purchase buttons (a guest sees the sign-in gate) |
| PURCHASE_UNVERIFIED | A purchase completed in Google Play, not yet confirmed by the server | `PlayBillingAdapter.purchaseUpdates()` emits `Purchased` | Server confirms (PRO_VERIFIED), server rejects (FREE), or sign-out stops the verification (FREE) | The plan stays Free; the token is sent to `verify-purchase`; when it cannot be sent the progress is PENDING and the retry runs at network return and at each app start, at most 10 requests per minute, only while the session is not live; after 30 s, 5 min and the next app start without an answer the progress is VERIFY_FAILED (message plan_verify_failed), no Pro, no acknowledge (A-F13-216) |
| PRO_VERIFIED | Pro, confirmed by the server in this run or read from the server | `applyVerified` or a server read with an active or canceled subscription | Device offline, a server read without an active subscription, sign-out | Pro limits; cache written with `verified_at` = now; the purchase is acknowledged |
| PRO_OFFLINE_CACHE | Pro from the encrypted cache, no server answer | Offline at start or the network is lost | Network returns and the server answers (PRO_VERIFIED or FREE), cache age exceeds 7 days, sign-out | Pro while the age (monotonic clock) is at most 604,800 s and the wall clock is not more than 5 minutes behind the stored mark; when it passes 7 days outside live the plan becomes Free with one notice; when live the Pro limits stay until the session leaves live |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The repositories and adapters are main-safe suspend functions or flows (A-F13-126). No network, Play Billing or encrypted preference call runs on the Main thread.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | PlanScreen, EntitlementNoticeHost, PlanViewModel, EntitlementNoticeViewModel | Compose and `viewModelScope` (`AppDispatchers.main`) | UI | One state update per user action or flow emission | `PlanUiState` | StateFlow; the ViewModels only combine flows and call suspend functions |
| Default | EntitlementRepository (collectors, resolution), PurchaseCoordinator (flow collectors, limiter), QuotaService | Dispatchers.Default scope with a SupervisorJob | Normal | Emissions of `authState`, `isOnline`, `isLive`, `purchaseUpdates`; one expiry timer (a single `delay` until `verified_at` + 7 days, no polling) | `current` StateFlow, refresh epoch, pending downgrade, verification queue, request timestamps, retry counters | One `Mutex` and a refresh epoch per repository serialize every writer of `current`, the cache and the pending downgrade (`resolve`, `refresh`, `applyVerified`, `clearCache`, the expiry timer and the application of `pendingDowngrade`); the network read runs outside the lock and its answer is dropped when the epoch changed or the sign-in state changed since it started; `PurchaseCoordinator` has one `Channel` with a single consumer and a set of in-flight tokens, so one token is verified and acknowledged once (A-F13-209); the expiry timer is cancelled and recreated at each resolution; QuotaService is pure and holds no state |
| IO | BillingApiClient, EntitlementCache, PlayBillingAdapter (callback bridge) | Dispatchers.IO (`AppDispatchers.io`) | Background | One HTTPS call per refresh, usage read or verification; cache I/O per resolution | Encrypted preferences file, the BillingClient connection | The encrypted preferences serialize their own writes; the adapter keeps one connection and one in-flight purchase flow, cleared on every purchase result and when the launch is refused |
| Play Billing callback | PlayBillingAdapter | Library callback thread (BillingClient listeners; the thread is not verified, A-F13-109) | Normal | Product details, purchase result and acknowledge callbacks | Channel of `PurchaseEvent` | Callbacks only complete a continuation or send to a buffered channel; no work is done on that thread |
| Server (Edge Functions and Postgres) | verify-purchase, rtdn-webhook, SubscriptionDb | Supabase runtime | Not applicable | One call per purchase verification, per RTDN message, per client read | `subscriptions` row of the purchase token | Upsert by the unique purchase token; the same token cannot be bound to two users |

## 3.4 Resource Usage

The SRS has no performance or resource requirement for this function (SRS 4.1 and 4.5). The numbers below are estimates for the reference device (2019 mid-range phone with 3 GB RAM), recorded as A-F13-125 and not yet measured.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | PlanScreen, EntitlementNoticeHost, PlanViewModel, EntitlementNoticeViewModel | 3 | 0 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F13-125) | Screen state and one Compose table of 6 rows; alive only while S13 is open (the notice host is a few KB) |
| 2 | Default | EntitlementRepository, PurchaseCoordinator, QuotaService | 1 | 0 | 2 | CPU steady ≤ 15 % (ASSUMPTION A-F13-125) | Four collectors, one timer and a few small objects; no polling |
| 3 | IO | BillingApiClient, EntitlementCache, PlayBillingAdapter | 2 | 0 | 5 | CPU steady ≤ 15 % (ASSUMPTION A-F13-125) | One HTTPS body of at most a few KB and one encrypted preference entry; the Play Billing connection is shared |
| 4 | Total | All client components of the function | 6 | 0 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F13-125) | Steady values are summed; Peak values are not summed (the maximum is shown) because the tasks run one after another and never in the live path |
