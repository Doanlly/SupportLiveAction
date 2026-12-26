Software Architectural Design

ScriptAI

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces, the contract of generate-script and SWE.1 interface traceability<br>Section 3: Add scenario realization of 6 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1.4: shared_ports.md v1.1<br>Section 2: align with the shared decisions A-SP-26, A-SP-31 and A-SP-33 (S06 hosts the sign-in gate through `SignInGateDialog.host`; the SP-19 ports are shared and `ScriptDraft` and `BlockDraft` store tone, model name and the auto-replaced flag; `canGenerateAi()` is kept and the server decides the fractional quota)<br>Section 3: the guest scenario calls `SignInGateDialog.host`; the draft mapping names the flag; mode GUEST_GATED updated | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | 2026-12-21 PROP-02 and review fixes<br>Section 1: shared_ports.md v1.2; sign-in gate with `NavTarget`; quota unit of client and server<br>Section 2: application scope of `AiScriptGenerator`; `ReturnTargetStore` and the two gate callbacks; AI usage stored in `ai_usage.units`; provider-agnostic AI adapter with `AI_MODEL`; dictionary ports designed; JWT checked only by the function<br>Section 3: `ref` to the initialization in every scenario; request that survives leaving S06; out-of-quota dialog with `Nâng cấp`; outcomes of the sign-in gate; saved-event branch; Output and Input States aligned | PROP-02 and review fixes (static S01 to S10, dynamic D01 to D04) | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Sections 1.2 and 2.4.2: the shared test vectors of the server filter are the file `matcher_vectors.json` of module `matcher`, owned by F05 | Cross-SAD reconciliation | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 ScriptGeneration – Generate AI Script](#312-scriptgeneration--generate-ai-script)
    - [3.1.3 ScriptGeneration – Validate Output and Retry Once](#313-scriptgeneration--validate-output-and-retry-once)
    - [3.1.4 ScriptGeneration – Instruct the Model With Compliance Rules](#314-scriptgeneration--instruct-the-model-with-compliance-rules)
    - [3.1.5 ScriptGeneration – Filter Generated Script](#315-scriptgeneration--filter-generated-script)
    - [3.1.6 ScriptGeneration – Enforce AI Quota](#316-scriptgeneration--enforce-ai-quota)
    - [3.1.7 ScriptGeneration – Regenerate One Block](#317-scriptgeneration--regenerate-one-block)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction

## 1.1 Purpose
This SAD defines the architecture of the function ScriptAI (F03) of the Android app "Trợ lý Đạo diễn Livestream" (project code LD). It realizes `LD_SWE1_ScriptAI_SRS.md` (FR-AI-001 to FR-AI-005, AC-AI-001, C-1, NFR-SEC-001, NFR-SEC-003, with BR-002, BR-003 and BR-008 as cited rules): generation of a livestream script on screen S06 `Tạo kịch bản AI` through the Edge Function `generate-script`, validation and dictionary filtering on the server, atomic quota accounting, regeneration of one block, and the sign-in gate for a guest. The SAD covers the client part (module `sync` and the screen in module `ui`) and the server part (the Edge Function and its modules), and it owns the shared port SP-17.

The architecture follows these rules:
- C-1 and NFR-SEC-001: no AI key and no other secret in the APK; the only AI-related endpoint of the app is `generate-script`, and only `ModelGateway` on the server holds the provider key.
- A guest never reaches the function: the ViewModel reads the sign-in state first and shows the sign-in gate of F01 (A-SP-17, PROP-01/A1); the request carries the four data items only, with no audio and no transcript (BR-004).
- The server is the authority for quota, rate limit and plan; the client only pre-checks what it knows. A result is charged once, after it is valid and filtered, in one atomic statement.
- The script is written to Room first and shown from the stored copy. `ScriptRepository.savedEvents()` tells the on-device pre-check about the write while its screen S07 is open; otherwise F04 scans the current script when S07 opens (A-F03-210). F03 calls neither.
- A request that was accepted finishes even when the user leaves S06: it runs in the application scope of `AiScriptGenerator` (A-F03-200).

## 1.2 Scope
The SAD covers 6 usecases and 25 scenarios of `LD_ScriptGeneration`: `UC_001` generate (9 scenarios), `UC_002` validate and retry once (3), `UC_003` instruct the model with the compliance rules (1), `UC_004` filter the generated script (3), `UC_005` enforce the AI quota (5) and `UC_006` regenerate one block (4). Target modules: `sync` (client), `ui` (S06, its ViewModel and the use case, A-SP-24) and the backend `generate-script`.

Components in scope (MAIN, client side): AiGenScreen, AiGenViewModel, AiScriptGenerator, ScriptGenClient. The server modules (PromptBuilder, ModelGateway, OutputValidator, DictionaryFilter, RuleResolver, QuotaPolicy, GenerationDb and the function itself) belong to this function too, but a backend component is never MAIN, so they are listed as RELATED with their own `A-F03-nnn` decisions.

Boundary with other functions:
- AccountPrivacy (F01) owns `AuthRepository`, the JWT, the sign-in gate and `ReturnTargetStore`; F03 reads the sign-in state and the token, remembers the screen to return to and hosts the gate with `SignInGateDialog.host(returnTarget, callback)` (SP-20, SP-30, A-SP-60).
- SessionSetup (F02) owns the sessions, products, scripts and the single write path `ScriptEditor`; F03 stores its result only through it (SP-19, A-SP-31). BillingEntitlement (F13) owns the plan and the Free limits; F03 asks `canSaveScript` and `canGenerateAi` and, when a limit is reached, offers `Nâng cấp` with the route `plan` of S13 (A-SP-53). The server table `ai_usage` belongs to this function and F13 reads it.
- PreCheck (F04) scans the stored script when it receives the saved event or when S07 opens; DictionarySync (F12) owns the published dictionary that the server reads; TextMatcher (F05) owns the behaviour contract of matching that the server filter follows and the shared test vector file `matcher_vectors.json` in the test resources of module `matcher`, which the tests of the server filter reuse (A-F03-219).

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Edge Function (EF) | Supabase Edge Function `generate-script`; the only server entry of this function |
| 2 | JWT | Login token issued by Supabase Auth; sent in every request and verified first by the function |
| 3 | Block | One part of a script: hook, body, urgency, outro, knowledge, qa, experience or verdict; sentences of at most 200 characters |
| 4 | Structured output | Provider mode in which the model returns JSON for a given schema (Appendix C of the source SRS) |
| 5 | Unit | Quota unit of client and server (A-SP-52): 1 turn = 4 units; 1 script = 4 units, 1 regenerated block = 1 unit (0.25 turn) |
| 6 | Period | The week (Free, from Monday 00:00 UTC+7) or the calendar month (Pro, UTC+7) of a request, fixed at receipt |
| 7 | `auto_replaced` | Flag of a block in which at least one severity 3 phrase was replaced by the server filter |
| 8 | Sign-in gate | Dialog `Cần đăng nhập để dùng tính năng này` with `Đăng nhập` and `Để sau` (F01) |
| 9 | Request state | State of the request on S06: Idle, Generating, Shown, ErrorShown (SM_SCRIPTAI_REQUEST) |
| 10 | Allowlist | Contexts such as `không cam kết 100%` that keep a matched phrase unchanged (BR-007) |
| 11 | SP-nn | Shared port nn of `shared_ports.md` with a frozen signature |
| 12 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-AI-001..005, AC-AI-001, C-1, Appendix C prompt and JSON schema, section 7.1) |
| 2 | LD_SWE1_ScriptAI_SRS.md | 0.2 | SWE.1 requirements of this function: 6 usecases, 25 scenarios |
| 3 | ScriptAI_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited as QA SWE.1 A-F03-nnn |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-30 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | ScriptAI_QA_Log.md | - | SWE.2 assumptions (A-F03-nnn) and open questions of this SAD |
| 7 | Supabase documentation: Edge Functions (Deno), Auth, Row Level Security | - | Server side of the contract (not verified in this SAD, A-F03-129) |
| 8 | Documentation of the AI provider chosen by the owner (structured output) | - | Model call (not verified, A-F03-109, Q-spec-F03-13) |
| 9 | Android Developers: Kotlin coroutines, StateFlow, ViewModel | - | Dispatchers, flows, state holders |

## 1.5 Overview
Section 2 describes the static architecture: 4 MAIN components, the related client, backend and external components, the relationships, the interfaces with their data types and the contract of `generate-script`. Section 3 describes the dynamic architecture: the initialization, one matrix and one T-SEQ for each of the 25 scenarios, the modes, the concurrency model and the resource budget. The decisions are in `ScriptAI_QA_Log.md`.

# 2 Static Architecture

## 2.1 Component Model

#### Component Model: CM-ScriptAI-01 — Generation of an AI script, validation, filtering and quota on the server

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-AIGEN | AiGenScreen | UI | Compose Screen (S06 script_ai) | Hiển thị S06 Tạo kịch bản AI: chọn giọng, nút Tạo kịch bản AI, các block, nút tạo lại từng block, thông báo lỗi, hộp hết lượt AI; nhớ màn quay lại, nhúng cổng đăng nhập cho khách bằng SignInGateDialog.host và nhận kết quả của cổng | CMP-UI-AIGENVM, CMP-UI-ACC-GATE, CMP-CORE-RTS |
| CMP-UI-ACC-GATE | SignInGateDialog | UI | Compose Dialog | Cổng đăng nhập của F01 với nút Đăng nhập và Để sau, do S06 nhúng bằng SignInGateDialog.host khi khách bấm Tạo kịch bản AI; báo kết quả qua GateCallback | CMP-UI-AIGEN |
| CMP-UI-AIGENVM | AiGenViewModel | Presentation | Hilt ViewModel | Dựng UiState của S06 và máy trạng thái yêu cầu Idle, Generating, Shown, ErrorShown; chặn khách và thiết bị offline trước khi gọi; đổi lỗi thành thông báo | CMP-UI-AIG-GENERATOR, CMP-CORE-AUTH, CMP-CORE-NET, CMP-CORE-SESS, CMP-CORE-SCRIPT |
| CMP-UI-AIG-GENERATOR | AiScriptGenerator | Domain | Kotlin use case | Dựng yêu cầu từ phiên và sản phẩm, kiểm giới hạn lưu và hạn mức AI, gọi ScriptGenClient, lưu kết quả qua ScriptEditor; chạy trong phạm vi ứng dụng để yêu cầu vẫn hoàn tất khi người dùng rời S06 | CMP-SYNC-GEN, CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-CORE-SCRIPT, CMP-BILL-ENT, CMP-CORE-AUTH, CMP-UI-SES-SCREDIT, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-UI-SES-SCREDIT | ScriptEditor | Domain | Kotlin use case (F02) | Đường ghi kịch bản duy nhất của F02: kiểm giới hạn Free rồi lưu kịch bản hoặc một block | CMP-CORE-SCRIPT |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin service (F04) | Nhận sự kiện kịch bản đã lưu và quét trên thiết bị (F04) | — |
| CMP-SYNC-GEN | ScriptGenClient | Data | Edge Function client | Gọi generate-script kèm JWT, chờ tối đa 60 giây, đổi mã lỗi thành GenError và đọc JSON trả về | CMP-EF-GEN, CMP-CORE-AUTH, CMP-CORE-DISP |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Lưu kịch bản và block, phát sự kiện đã lưu, cho quan sát kịch bản của phiên (F02) | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Cho cấu hình phiên và pha của phiên (F02) | — |
| CMP-CORE-PRODUCT | ProductRepository | Data | Repository (Room) | Cho sản phẩm đầy đủ của phiên: USP, giá, quà tặng (F02) | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Cho quyết định lưu kịch bản và tạo kịch bản AI theo gói (F13) | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth + Credential Manager); guest mode | Cho biết khách hay đã đăng nhập, id chủ bản ghi và JWT (F01) | — |
| CMP-CORE-NET | NetworkMonitor | Data | Adapter (PLT-CONN) | Cho biết thiết bị có mạng hay không | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cung cấp dispatcher io cho lời gọi HTTPS và default cho phạm vi ứng dụng của AiScriptGenerator | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (F01) | Chờ nạp xong tài khoản và gói trước khi đọc id chủ bản ghi và giới hạn (A-SP-51) | — |
| CMP-CORE-RTS | ReturnTargetStore | Core | Holder (F01) | Nhớ màn phải quay lại sau khi đăng nhập: route và sessionId | — |
| CMP-EF-GEN | generate-script | Backend | Supabase Edge Function | Kiểm JWT, giới hạn tốc độ và hạn mức, điều phối prompt, model, kiểm schema, lọc từ điển và ghi hạn mức nguyên tử | EXT-SUPABASE, CMP-EF-AIG-DB, CMP-EF-AIG-QUOTA, CMP-EF-DCS-DB, CMP-EF-AIG-RULES, CMP-EF-AIG-PROMPT, CMP-EF-AIG-MODEL, CMP-EF-AIG-VALIDATE, CMP-EF-AIG-FILTER |
| CMP-EF-AIG-PROMPT | PromptBuilder | Backend | TypeScript module (pure) | Dựng prompt từ loại phiên, giọng, nền tảng, sản phẩm, câu bắt buộc và schema Phụ lục C | — |
| CMP-EF-AIG-MODEL | ModelGateway | Backend | TypeScript module (HTTPS client) | Lớp AiProvider trung lập nhà cung cấp: gọi model có tên trong biến môi trường AI_MODEL; khóa AI là secret của server và chỉ được dùng ở đây | EXT-AI |
| CMP-EF-AIG-VALIDATE | OutputValidator | Backend | TypeScript module (pure) | Kiểm đầu ra: JSON, schema Phụ lục C, câu tối đa 200 ký tự, đủ block bắt buộc của loại phiên hoặc đúng một block đã chọn | — |
| CMP-EF-AIG-FILTER | DictionaryFilter | Backend | TypeScript module (pure) | Thay mục severity 3 bằng gợi ý, tôn trọng allowlist, gắn cờ auto_replaced, lọc cả chuỗi panic; không chèn câu bắt buộc | — |
| CMP-EF-AIG-RULES | RuleResolver | Backend | TypeScript module (pure) | Chọn luật hiệu lực của phiên (BR-001) và câu bắt buộc từ nội dung từ điển đã xuất bản; câu hợp tác quảng cáo chỉ giữ cho phiên review có tài trợ | — |
| CMP-EF-AIG-QUOTA | QuotaPolicy | Backend | TypeScript module (pure) | Quy tắc hạn mức: kỳ tuần hoặc tháng theo giờ VN, chi phí 4 hoặc 1 đơn vị (1 lượt = 4 đơn vị), hạn mức 12 hoặc 400 đơn vị (cấu hình), so sánh used + cost <= limit | — |
| CMP-EF-AIG-DB | GenerationDb | Backend | Postgres functions over subscriptions, ai_usage, app_config | Đếm tốc độ 10 yêu cầu mỗi 60 giây, đọc gói, cấu hình AI và lượng dùng theo đơn vị 1/4 lượt, ghi ai_usage.units nguyên tử bằng một câu lệnh có điều kiện | — |
| CMP-EF-DCS-DB | DictServerDb | Backend | Postgres tables, RLS policies and triggers (F12) | Từ điển đã xuất bản: phiên bản mới nhất và nội dung hiệu lực (F12) | — |
| EXT-SUPABASE | SupabaseAuth | External | External System (Supabase Auth) | Xác minh JWT và cho id người dùng | — |
| EXT-AI | AiProvider | External | External System (AI model provider) | Nhận prompt và schema, trả JSON có cấu trúc; mặc định là model nhanh có gói miễn phí của Google Gemini (chờ chủ dự án xác nhận); chỉ generate-script gọi (C-1) | — |

#### Component Relationships: CM-ScriptAI-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | AiGenScreen | AiGenViewModel | AiGenViewModel.uiState, AiGenViewModel.effects, AiGenViewModel.onEvent | sync | Gửi thao tác, thu UiState và UiEffect của S06 |
| R-02 | AiGenViewModel | AuthRepository | AuthRepository.authState | sync | Đọc khách hay đã đăng nhập trước mọi lời gọi |
| R-03 | AiGenViewModel | SessionRepository | SessionRepository.observePhase | sync | Quan sát pha phiên để bật nút tạo |
| R-04 | AiGenViewModel | ScriptRepository | ScriptRepository.observeScript | sync | Quan sát kịch bản đã lưu của phiên |
| R-05 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline | sync | Đọc cờ mạng khi người dùng bấm |
| R-06 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate, AiScriptGenerator.regenerateBlock | sync | Gọi tạo kịch bản hoặc tạo lại một block |
| R-07 | AiScriptGenerator | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên |
| R-08 | AiScriptGenerator | ProductRepository | ProductRepository.observe | sync | Đọc sản phẩm đầy đủ của phiên |
| R-09 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId | sync | Đọc id chủ bản ghi |
| R-10 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript, EntitlementRepository.canGenerateAi | sync | Hỏi giới hạn lưu và hạn mức AI trước khi gọi |
| R-11 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate, ScriptGenClient.regenerateBlock | sync | Gọi generate hoặc regenerateBlock |
| R-12 | ScriptGenClient | AuthRepository | AuthRepository.accessToken | sync | Lấy JWT để gọi generate-script |
| R-13 | ScriptGenClient | AppDispatchers | AppDispatchers.io | sync | Chạy HTTPS trên IO |
| R-14 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke | sync | Gọi Edge Function với JWT |
| R-15 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt | sync | Xác minh JWT của mỗi yêu cầu |
| R-16 | generate-script | GenerationDb | GenerationDb.admitRequest, GenerationDb.planOf, GenerationDb.aiConfig, GenerationDb.usageOf, GenerationDb.chargeUsage | sync | Giới hạn tốc độ, đọc gói, cấu hình, lượng dùng và ghi hạn mức |
| R-17 | generate-script | QuotaPolicy | QuotaPolicy.periodOf, QuotaPolicy.verdict | sync | Tính kỳ hạn mức và quyết định đủ hạn mức |
| R-18 | generate-script | DictServerDb | DictServerDb.latestVersion, DictServerDb.effectiveContent | sync | Đọc từ điển đã xuất bản |
| R-19 | generate-script | RuleResolver | RuleResolver.resolve | sync | Chọn luật hiệu lực của phiên |
| R-20 | generate-script | PromptBuilder | PromptBuilder.build | sync | Dựng prompt |
| R-21 | generate-script | ModelGateway | ModelGateway.complete | sync | Gọi model tối đa hai lần |
| R-22 | ModelGateway | AiProvider | AiProvider.generateContent | sync | Gọi nhà cung cấp AI |
| R-23 | generate-script | OutputValidator | OutputValidator.validate | sync | Kiểm schema và block bắt buộc |
| R-24 | generate-script | DictionaryFilter | DictionaryFilter.apply | sync | Lọc từ điển lên đầu ra đã hợp lệ |
| R-25 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveNew, ScriptEditor.saveBlock | sync | Lưu kịch bản hoặc một block qua đường ghi duy nhất |
| R-26 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript, ScriptRepository.updateBlock | sync | Ghi kịch bản hoặc block vào Room |
| R-27 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents | event | Sự kiện đã lưu kích hoạt quét |
| R-28 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript | event | Room phát lại kịch bản sau khi lưu |
| R-29 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState | event | StateFlow trạng thái màn hình |
| R-30 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks | sync | Đọc các block đã lưu để chọn block tạo lại |
| R-31 | AiGenScreen | SignInGateDialog | SignInGateDialog.host | sync | S06 nhúng cổng đăng nhập cho khách và không gọi tính năng khi cổng đang hiện (A-SP-33, A-SP-60) |
| R-32 | AiGenScreen | ReturnTargetStore | ReturnTargetStore.remember | sync | Nhớ script_ai và sessionId trước khi mở cổng hoặc S02 |
| R-33 | SignInGateDialog | AiGenScreen | GateCallback.onSignedIn, GateCallback.onDismiss | async | Cổng báo đã đăng nhập xong hoặc người dùng chọn Để sau |
| R-34 | AiScriptGenerator | AppDispatchers | AppDispatchers.default | sync | Phạm vi ứng dụng của yêu cầu đang chạy |
| R-35 | AiScriptGenerator | AppStartGate | AppStartGate.await | sync | Chờ nạp xong trước khi đọc chủ bản ghi và giới hạn |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 AiGenScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-AIGEN |
| Layer | UI |
| Type | Compose Screen (S06 script_ai) |
| Package | app.livedirector.ui.aigen |

**Description:** Compose screen S06 `Tạo kịch bản AI` (route `script_ai`). It shows the tone chooser, the control `Tạo kịch bản AI`, the blocks of the stored script, one regenerate control for each block of an AI script, the progress and the error message, and it hosts the sign-in gate of F01 with `SignInGateDialog.host(returnTarget, callback)` when a guest presses the generate control.

**Responsibilities:**
- Render `AiGenUiState` (tone, request state, blocks in the stored order, error message, out-of-quota dialog) and collect `AiGenUiEffect`
- Send `AiGenUiEvent` (tone chosen, generate, regenerate one block, dismiss the error, upgrade, open the manual editor) and keep the way to S07 reachable in every state
- Before the gate or before S02 call `ReturnTargetStore.remember(NavTarget("script_ai", sessionId))`; then host the gate with `SignInGateDialog.host(returnTarget, callback)` above its own content and call no feature while the gate is shown (A-SP-33, A-SP-60)
- Implement `GateCallback`: `onDismiss` sends `GateDismissed`, `onSignedIn(target)` sends `GateSignedIn(target)`; F03 does not navigate after the sign-in (F01 does) and sends no request by itself (A-F03-202)

**Required Permissions:** N/A

---

#### 2.2.1.2 AiGenViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-AIGENVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.aigen |

**Description:** Hilt ViewModel of S06. It combines the sign-in state, the session phase and the stored script into one `AiGenUiState`, holds the request state of `SM_SCRIPTAI_REQUEST`, and decides before any call whether the user is a guest, offline or allowed to start.

**Responsibilities:**
- Build `AiGenUiState` from `authState()`, `observePhase()` and `observeScript()`; keep the chosen tone in `SavedStateHandle`; while the sign-in state is `Authenticating` the generate and regenerate controls are disabled (A-F03-203)
- Handle `AiGenUiEvent`: guest gate first, then the network flag, then `AiScriptGenerator`; no request is made for a guest or offline
- Map `AiGenError` to message keys, the out-of-quota dialog and the one-shot effects (navigation to S07, S02 or S13 `plan`); never keep a price, a quota number or a secret

**Required Permissions:** N/A

---

#### 2.2.1.3 AiScriptGenerator

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-AIG-GENERATOR |
| Layer | Domain |
| Type | Kotlin use case |
| Package | app.livedirector.ui.aigen.domain |

**Description:** Use case that turns one press into one stored script (or one replaced block). It lives in module `ui` because it needs ports of `sync`, `core` and `billing` (A-SP-24). It builds the request from the session and the full product data, checks the Free save limit and the AI quota before the call, and stores the answer only through `ScriptEditor`, the single write path of F02. It is a `@Singleton` with its own application scope (`SupervisorJob` and `AppDispatchers.default()`), so an accepted request finishes and is stored even when the user leaves S06 (A-F03-200).

**Responsibilities:**
- Build `GenRequest` and `RegenRequest` (the four data items, plus the block selector for a regeneration) from `SessionConfig` (with `sponsored`), `ProductDetail` and the stored blocks; send no audio, no transcript, no account data
- Run every generation and regeneration in the application scope and keep the running requests by key (the session for a script, the session and the block for a block); leaving S06 cancels only the wait, and a second press for the same key joins the running request
- Await `AppStartGate` before the owner id and the limits are read (A-SP-51)
- Read the stored blocks again before `saveNew`: when a script appeared meanwhile, keep it and report `ScriptExists` instead of writing over it
- Check `canSaveScript` and `canGenerateAi` before the call so that no quota is spent on a script that cannot be stored; the server stays the authority
- Map `GeneratedScript` to `ScriptDraft` (source AI, tone, model name, autoReplaced of each block from the server flag, text of a block = its sentences, one per line) and store it, or replace the text of the selected block

**Required Permissions:** N/A

---

#### 2.2.1.4 ScriptGenClient

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-GEN |
| Layer | Data |
| Type | Edge Function client |
| Package | app.livedirector.sync.gen |

**Description:** Data component and the only gateway from the app to the Edge Function `generate-script` (A-SP-17). It sends the JWT of the signed-in user, waits at most 60 seconds, and turns every failure into a typed `GenError`; it holds no AI key and contacts no other host (C-1, NFR-SEC-001).

**Responsibilities:**
- Call `GenerateScriptFunction.invoke` with `Authorization: Bearer <JWT>` on the IO dispatcher and stop waiting after 60 seconds
- Map the error code of the response (`AUTH_INVALID` and any HTTP 401, `RATE_LIMITED`, `QUOTA_EXCEEDED`, `AI_UNAVAILABLE`, `AI_SCHEMA_ERROR`), a lost connection and a timeout to `GenError`; return `AuthInvalid` without a call when there is no access token; never retry
- Read the JSON answer into `GeneratedScript` or `GeneratedBlock` and reject an answer that does not have the expected shape

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android (normal) | Send the HTTPS request to the Edge Function generate-script |

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in ScriptAI function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | SignInGateDialog | CMP-UI-ACC-GATE | UI | Sign-in gate of F01 (`Cần đăng nhập để dùng tính năng này`, buttons `Đăng nhập` and `Để sau`) that S06 hosts above its content for a guest through `SignInGateDialog.host(returnTarget, callback)` (SP-20, A-SP-60); it reports `onDismiss` or `onSignedIn` and never calls the feature | LD_ScriptGeneration_UC_001: guest presses the generate control |
| 2 | ScriptEditor | CMP-UI-SES-SCREDIT | Domain | Single write path of scripts (F02): `saveNew` checks the Free limit and stores the script, `saveBlock` stores one block; signatures in SP-19 (A-SP-31) | LD_ScriptGeneration_UC_001: store the script<br>LD_ScriptGeneration_UC_006: replace one block |
| 3 | PreCheckService | CMP-LIVE-PRE | Domain | F04 service that collects `ScriptRepository.savedEvents()` while S07 is open and scans the stored script or block on the device (FR-PRE-001); when S07 is closed F04 scans the current script at the next opening of S07 (A-F03-210); F03 never calls it | LD_ScriptGeneration_UC_001: pre-check notified once<br>LD_ScriptGeneration_UC_006: pre-check notified once |
| 4 | ScriptRepository | CMP-CORE-SCRIPT | Data | F02 repository that stores the script and its blocks, emits `ScriptSavedEvent` after the commit and streams the script of the session (SP-03 and SP-19, A-SP-31) | LD_ScriptGeneration_UC_001: store and show<br>LD_ScriptGeneration_UC_006: replace one block |
| 5 | SessionRepository | CMP-CORE-SESS | Data | Gives the session config (type, platform, categories, minutes, sponsored) and the phase of the session (SP-03) | LD_ScriptGeneration_UC_001: build the request |
| 6 | ProductRepository | CMP-CORE-PRODUCT | Data | Gives the full product data (USPs, prices, gift, pin code) that the light `products()` of SP-03 does not carry (SP-19, A-SP-31) | LD_ScriptGeneration_UC_001: build the request |
| 7 | EntitlementRepository | CMP-BILL-ENT | Data | Answers `canSaveScript` (Free: 3 saved scripts) and `canGenerateAi` (plan and last known usage; the server decides, SP-13) | LD_ScriptGeneration_UC_001: pre-checks before the call |
| 8 | AuthRepository | CMP-CORE-AUTH | Data | Gives `authState` (guest or signed in), `ownerId` and the JWT of the signed-in user (SP-14) | LD_ScriptGeneration_UC_001: guest gate and JWT |
| 9 | NetworkMonitor | CMP-CORE-NET | Data | Gives the online flag that is read once when the user presses a control (SP-18) | LD_ScriptGeneration_UC_001: offline stop |
| 10 | AppDispatchers | CMP-CORE-DISP | Core | Gives IO for the HTTPS call and Default for the application scope of `AiScriptGenerator` (SP-18) | LD_ScriptGeneration_UC_001: call the Edge Function |
| 11 | generate-script | CMP-EF-GEN | Backend | Edge Function of this function (EF-CONTRACT A-SP-17): verifies the JWT, limits the rate, checks the quota, builds the prompt, calls the model, validates, filters, charges the quota and answers | LD_ScriptGeneration_UC_001 to UC_006 |
| 12 | PromptBuilder | CMP-EF-AIG-PROMPT | Backend | Server module that builds the prompt with the mandatory phrases, the six prohibitions, the session type, tone and platform and the JSON-only instruction (A-F03-108) | LD_ScriptGeneration_UC_003: prompt |
| 13 | ModelGateway | CMP-EF-AIG-MODEL | Backend | Server module with the provider-agnostic `AiProvider` adapter; the model name is the environment variable `AI_MODEL` of the function and the provider key is a server secret (C-1, A-F03-209) | LD_ScriptGeneration_UC_001: model call<br>LD_ScriptGeneration_UC_002: retry once |
| 14 | OutputValidator | CMP-EF-AIG-VALIDATE | Backend | Server module that validates the model output against the JSON schema of Appendix C and the required blocks (A-F03-110) | LD_ScriptGeneration_UC_002: accept, retry, fail |
| 15 | DictionaryFilter | CMP-EF-AIG-FILTER | Backend | Server module that replaces severity 3 phrases and flags the block, keeps allowlisted phrases, filters the panic strings and inserts nothing (A-F03-111) | LD_ScriptGeneration_UC_004: filter |
| 16 | RuleResolver | CMP-EF-AIG-RULES | Backend | Server module that selects the effective rules and the mandatory phrases of the session from the published dictionary and keeps the sponsorship phrase only for a sponsored review session (A-F03-112, A-F03-205) | LD_ScriptGeneration_UC_003: rules for the prompt<br>LD_ScriptGeneration_UC_004: rules for the filter |
| 17 | QuotaPolicy | CMP-EF-AIG-QUOTA | Backend | Server module with the pure quota rules: period (week Free, month Pro, UTC+7), cost (4 or 1 units), limit (12 or 400 units) and the admit rule (A-F03-113) | LD_ScriptGeneration_UC_005: quota |
| 18 | GenerationDb | CMP-EF-AIG-DB | Backend | Postgres functions of this function over `subscriptions`, `ai_usage` and `app_config`: rate limit, plan, AI config, usage in quarter-turn units and the atomic charge (A-F03-114, A-F03-207) | LD_ScriptGeneration_UC_005: charge<br>LD_ScriptGeneration_UC_001: rate limit |
| 19 | DictServerDb | CMP-EF-DCS-DB | Backend | F12 server tables of the published dictionary: latest version and effective content (F12 methods, A-F03-211) | LD_ScriptGeneration_UC_003: rules<br>LD_ScriptGeneration_UC_004: rules |
| 20 | SupabaseAuth | EXT-SUPABASE | External | Supabase Auth: verifies the JWT of each request (FR-ACC-001, NFR-SEC-003); the call is not verified (A-F03-115) | LD_ScriptGeneration_UC_001: JWT check |
| 21 | AiProvider | EXT-AI | External | AI model provider called only through the adapter of `ModelGateway` (C-1); default: a fast Google Gemini model of the free tier; endpoint, limits and parameters are not verified (A-F03-209, Q-spec-F03-13) | LD_ScriptGeneration_UC_001: model call<br>LD_ScriptGeneration_UC_002: second call |
| 22 | AppStartGate | CMP-CORE-ASG | Core | F01 gate: `await()` returns when the account and plan values are loaded, at the latest 2 s after the app start (SP-29) | LD_ScriptGeneration_UC_001: before the owner id and the limits |
| 23 | ReturnTargetStore | CMP-CORE-RTS | Core | F01 store of the screen to return to after the sign-in (SP-30) | LD_ScriptGeneration_UC_001: guest gate and sign-in control |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | AiGenScreen | AiGenViewModel | Presentation Dependency | AiGenScreen uses 3 interfaces of AiGenViewModel, for example AiGenViewModel.onEvent (A-F03-103) | UI to Presentation |
| 2 | AiGenViewModel | AuthRepository | Repository Dependency | AiGenViewModel reads the sign-in state first; a guest gets the gate (SP-14) | Presentation to Data |
| 3 | AiGenViewModel | SessionRepository | Repository Dependency | AiGenViewModel observes the session phase (SP-03) | Presentation to Data |
| 4 | AiGenViewModel | ScriptRepository | Repository Dependency | AiGenViewModel observes the stored script of the session (SP-19) | Presentation to Data |
| 5 | AiGenViewModel | NetworkMonitor | Service Dependency | AiGenViewModel reads the network flag once per press (SP-18) | Presentation to Data |
| 6 | AiGenViewModel | AiScriptGenerator | UseCase Dependency | AiGenViewModel starts one generation or one regeneration | Presentation to Domain |
| 7 | AiScriptGenerator | SessionRepository | Repository Dependency | AiScriptGenerator reads type, platform, categories and minutes (SP-03) | Domain to Data |
| 8 | AiScriptGenerator | ProductRepository | Repository Dependency | AiScriptGenerator reads USPs, prices and gift (SP-19) | Domain to Data |
| 9 | AiScriptGenerator | AuthRepository | Repository Dependency | AiScriptGenerator reads the owner id for the save check (SP-14) | Domain to Data |
| 10 | AiScriptGenerator | EntitlementRepository | Repository Dependency | AiScriptGenerator asks canSaveScript and canGenerateAi (SP-13, A-F03-131) | Domain to Data |
| 11 | AiScriptGenerator | ScriptGenClient | Repository Dependency | AiScriptGenerator sends the request through the client of the Edge Function (SP-17) | Domain to Data |
| 12 | ScriptGenClient | AuthRepository | Service Dependency | ScriptGenClient sends the JWT of the signed-in user (SP-14) | Data to Data |
| 13 | ScriptGenClient | AppDispatchers | Service Dependency | ScriptGenClient moves the call to the IO dispatcher (SP-18) | Data to Core |
| 14 | ScriptGenClient | generate-script | Backend Dependency | The client sends the four data items, plus the selector for one block (EF-CONTRACT A-SP-17) | Data to Backend (EF-CONTRACT) |
| 15 | generate-script | SupabaseAuth | External Dependency | The function verifies the JWT before any other work (NFR-SEC-003) | Backend to External |
| 16 | generate-script | GenerationDb | Backend Dependency | The function reads plan, configuration and usage and charges the quota with the service-role key | Backend to Backend |
| 17 | generate-script | QuotaPolicy | Backend Dependency | The function asks the pure quota rules for the period and the verdict | Backend to Backend |
| 18 | generate-script | DictServerDb | Backend Dependency | The function reads the latest published version and its effective content (Q-if-F03-03) | Backend to Backend |
| 19 | generate-script | RuleResolver | Backend Dependency | The function resolves the rules and the mandatory phrases of the session | Backend to Backend |
| 20 | generate-script | PromptBuilder | Backend Dependency | The function builds the prompt from the configuration, the rules and the request | Backend to Backend |
| 21 | generate-script | ModelGateway | Backend Dependency | The function calls the model once, and once more after an invalid output | Backend to Backend |
| 22 | ModelGateway | AiProvider | External Dependency | The only call to an AI provider; the key stays in the function secrets (C-1) | Backend to External |
| 23 | generate-script | OutputValidator | Backend Dependency | The function validates each model output | Backend to Backend |
| 24 | generate-script | DictionaryFilter | Backend Dependency | The function filters the accepted output | Backend to Backend |
| 25 | AiScriptGenerator | ScriptEditor | UseCase Dependency | AiScriptGenerator stores through the F02 write path (SP-19) | Domain to Domain |
| 26 | ScriptEditor | ScriptRepository | Repository Dependency | The F02 write path stores the script or the block (SP-19) | Domain to Data |
| 27 | ScriptRepository | PreCheckService | Flow Subscription | PreCheckService collects the saved event and scans on the device (SP-03, SP-12) | Data to Domain (A-SP-03) |
| 28 | ScriptRepository | AiGenViewModel | Flow Subscription | ScriptRepository re-emits the stored script after a write | Data to Presentation |
| 29 | AiGenViewModel | AiGenScreen | Flow Subscription | AiGenViewModel emits the screen state that S06 renders | Presentation to UI |
| 30 | AiScriptGenerator | ScriptRepository | Repository Dependency | AiScriptGenerator reads the stored blocks (SP-03) | Domain to Data |
| 31 | AiGenScreen | SignInGateDialog | Presentation Dependency | AiGenScreen hosts the sign-in gate for a guest and calls no feature while it shows (SP-20, A-SP-60) | UI to UI |
| 32 | AiGenScreen | ReturnTargetStore | Service Dependency | AiGenScreen remembers the screen to return to before the sign-in (SP-30) | UI to Core |
| 33 | SignInGateDialog | AiGenScreen | Callback Dependency | SignInGateDialog uses 2 interfaces of AiGenScreen, for example GateCallback.onSignedIn (SP-20) | UI to UI |
| 34 | AiScriptGenerator | AppDispatchers | Service Dependency | AiScriptGenerator builds its application scope on the Default dispatcher (A-F03-200) | Domain to Core |
| 35 | AiScriptGenerator | AppStartGate | Service Dependency | AiScriptGenerator awaits the load gate before the owner id and the limits (SP-29) | Domain to Core |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.sync.gen | `suspend ScriptGenClient.generate(request: GenRequest): Result<GeneratedScript>` | ScriptGenClient | AiScriptGenerator | Send one generation request with the JWT and return the script; failure is a GenError | DESIGNED A-SP-17 |
| 2 | app.livedirector.sync.gen | `suspend ScriptGenClient.regenerateBlock(request: RegenRequest): Result<GeneratedBlock>` | ScriptGenClient | AiScriptGenerator | Send one block regeneration request (the four data items plus the block selector) and return exactly one block | DESIGNED A-SP-17 |
| 3 | supabase/functions/generate-script | `GenerateScriptFunction.invoke(request: GenerateScriptRequest): Result<GenerateScriptResponse>` | generate-script | ScriptGenClient | Edge Function `POST /functions/v1/generate-script`: one request for a script or for one block; a JWT is required and verified by the function itself (A-F03-201); the AI key exists only on the server (section 2.4.1) | EF-CONTRACT A-SP-17 |
| 4 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canGenerateAi(): QuotaDecision` | EntitlementRepository | AiScriptGenerator | Ask from the plan and the last known usage whether an AI script may be requested; `remaining` is in quarter-turn units (A-SP-52); the server stays the authority and decides the fractional quota; the port has no cost parameter (A-F03-131) | DESIGNED A-SP-13 |
| 5 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canSaveScript(ownerId: String): QuotaDecision` | EntitlementRepository | AiScriptGenerator | Ask whether another script may be saved (Free: 3) before any quota is spent | DESIGNED A-SP-13 |
| 6 | app.livedirector.core.auth | `AuthRepository.authState(): StateFlow<AuthState>` | AuthRepository | AiGenViewModel | Observe guest or signed-in state; a guest gets the sign-in gate and no request | DESIGNED A-SP-14 |
| 7 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | AiScriptGenerator | Read the owner id for the Free save check | DESIGNED A-SP-14 |
| 8 | app.livedirector.core.auth | `suspend AuthRepository.accessToken(): String?` | AuthRepository | ScriptGenClient | Read the JWT sent to generate-script; null for a guest, and null while signed in is handled as `AuthInvalid` without a call (A-F03-201) | DESIGNED A-SP-14 |
| 9 | app.livedirector.core.net | `NetworkMonitor.isOnline(): StateFlow<Boolean>` | NetworkMonitor | AiGenViewModel | Read the network flag once when the user presses a control | DESIGNED A-SP-18 |
| 10 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | ScriptGenClient | Dispatcher for the HTTPS call | DESIGNED A-SP-18 |
| 11 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | AiScriptGenerator | Read type, platform, categories, planned minutes and the sponsored flag of the session | DESIGNED A-SP-03 |
| 12 | app.livedirector.core.session | `SessionRepository.observePhase(sessionId: String): Flow<SessionPhase>` | SessionRepository | AiGenViewModel | Enable the generate control only while the phase is DRAFT | DESIGNED A-SP-03 |
| 13 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | AiScriptGenerator | Read the stored blocks: the block to regenerate, and the check before `saveNew` that no script appeared meanwhile | DESIGNED A-SP-03 |
| 14 | app.livedirector.core.script | `ScriptRepository.savedEvents(): SharedFlow<ScriptSavedEvent>` | ScriptRepository | PreCheckService | Emit an event once after a script or block is stored; PreCheckService collects it while S07 is open (no replay), otherwise F04 scans at the next opening of S07 (A-F03-210) | DESIGNED A-SP-03 |
| 15 | app.livedirector.core.product | `ProductRepository.observe(sessionId: String): Flow<List<ProductDetail>>` | ProductRepository | AiScriptGenerator | Read the full product data (USPs, prices, gift, deal quantity) that the light `products()` of SP-03 does not carry; first value only (A-F03-104) | DESIGNED A-SP-31 |
| 16 | app.livedirector.core.script | `ScriptRepository.observeScript(sessionId: String): Flow<ScriptWithBlocks?>` | ScriptRepository | AiGenViewModel | Stream the stored script of the session with its blocks; null when there is none | DESIGNED A-SP-31 |
| 17 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.saveNew(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptEditor | AiScriptGenerator | Check the Free limit and store the generated script (source AI) through the F02 write path | DESIGNED A-SP-31 |
| 18 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.saveBlock(sessionId: String, blockId: String, text: String): Result<Unit>` | ScriptEditor | AiScriptGenerator | Store the new text of the regenerated block | DESIGNED A-SP-31 |
| 19 | app.livedirector.core.script | `suspend ScriptRepository.saveScript(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptRepository | ScriptEditor | Insert the script with its blocks in one Room transaction and emit the saved event | DESIGNED A-SP-31 |
| 20 | app.livedirector.core.script | `suspend ScriptRepository.updateBlock(blockId: String, text: String): Result<Unit>` | ScriptRepository | ScriptEditor | Update the text of one block and emit the saved event | DESIGNED A-SP-31 |
| 21 | supabase (Postgres) | `DictServerDb.latestVersion(): DictVersionRecord?` | DictServerDb | generate-script | Read the highest published dictionary version (F12 table access) | DESIGNED A-F03-211 |
| 22 | supabase (Postgres) | `DictServerDb.effectiveContent(version: Int): DictContent` | DictServerDb | generate-script | Read the published entries, allowlist and mandatory phrases effective at the version | DESIGNED A-F03-211 |
| 23 | app.livedirector.ui.aigen | `AiGenViewModel.onEvent(event: AiGenUiEvent): Unit` | AiGenViewModel | AiGenScreen | Receive one user action as a UiEvent | DESIGNED A-F03-101 |
| 24 | app.livedirector.ui.aigen | `AiGenViewModel.uiState(): StateFlow<AiGenUiState>` | AiGenViewModel | AiGenScreen | Publish the state of S06: tone, request state, stored script, error message, gate flag | DESIGNED A-F03-101 |
| 25 | app.livedirector.ui.aigen | `AiGenViewModel.effects(): Flow<AiGenUiEffect>` | AiGenViewModel | AiGenScreen | Stream one-shot effects: navigation to S07 or S02, snackbar | DESIGNED A-F03-101 |
| 26 | app.livedirector.ui.aigen.domain | `suspend AiScriptGenerator.generate(sessionId: String, tone: String): Result<GenerationDone>` | AiScriptGenerator | AiGenViewModel | Build the request, check the Free save limit and the AI quota, call the client and store the script | DESIGNED A-F03-102 |
| 27 | app.livedirector.ui.aigen.domain | `suspend AiScriptGenerator.regenerateBlock(sessionId: String, blockId: String, tone: String): Result<RegenerationDone>` | AiScriptGenerator | AiGenViewModel | Build the block request from the stored block, call the client and replace only that block | DESIGNED A-F03-102 |
| 28 | supabase/auth | `SupabaseAuth.verifyJwt(jwt: String): Result<AuthClaims>` | SupabaseAuth | generate-script | Verify signature, expiry and issuer of the JWT and return the user id (the API call is not verified) | DESIGNED A-F03-115 |
| 29 | supabase/functions/_shared/aigen/db | `GenerationDb.admitRequest(userId: String, nowMs: Long): RateDecision` | GenerationDb | generate-script | Count the request in a sliding window of 60 s and admit at most 10 per user | DESIGNED A-F03-114 |
| 30 | supabase/functions/_shared/aigen/db | `GenerationDb.planOf(userId: String, nowMs: Long): Plan` | GenerationDb | generate-script | Read the plan from the subscriptions row: status active or canceled with `expires_at` after now is Pro, otherwise Free (A-F03-206) | DESIGNED A-F03-114 |
| 31 | supabase/functions/_shared/aigen/db | `GenerationDb.aiConfig(): AiConfig` | GenerationDb | generate-script | Read `app_config`: limits of both plans in units, prompt text and its version; the model name is taken from `AI_MODEL` (A-F03-209) | DESIGNED A-F03-114 |
| 32 | supabase/functions/_shared/aigen/db | `GenerationDb.usageOf(userId: String, period: UsagePeriod): Int` | GenerationDb | generate-script | Read `ai_usage.units` of the period (one script is 4 units, one block is 1 unit); 0 when there is no row | DESIGNED A-F03-114 |
| 33 | supabase/functions/_shared/aigen/db | `GenerationDb.chargeUsage(userId: String, period: UsagePeriod, costUnits: Int, limitUnits: Int): ChargeResult` | GenerationDb | generate-script | Add the cost to `ai_usage.units` of the period row in one conditional atomic upsert; Refused when used + cost would pass the limit | DESIGNED A-F03-114 |
| 34 | supabase/functions/_shared/aigen/quota | `QuotaPolicy.periodOf(plan: Plan, nowMs: Long): UsagePeriod` | QuotaPolicy | generate-script | Pure: the week from Monday 00:00 UTC+7 for Free, the calendar month in UTC+7 for Pro, from the time of receipt | DESIGNED A-F03-113 |
| 35 | supabase/functions/_shared/aigen/quota | `QuotaPolicy.verdict(plan: Plan, config: AiConfig, kind: RequestKind, usedUnits: Int): QuotaVerdict` | QuotaPolicy | generate-script | Pure: cost (4 or 1 units), limit (12 or 400 units) and the rule used + cost <= limit | DESIGNED A-F03-113 |
| 36 | supabase/functions/_shared/aigen/rules | `RuleResolver.resolve(content: DictContent, session: GenSession): ServerRules` | RuleResolver | generate-script | Pure: effective rules and mandatory phrases of the session (BR-001) from the published content; the sponsorship phrase only for a sponsored review session | DESIGNED A-F03-112 |
| 37 | supabase/functions/_shared/aigen/prompt | `PromptBuilder.build(input: PromptInput): ModelPrompt` | PromptBuilder | generate-script | Pure: system prompt text, mandatory phrases, 6 prohibitions, session type, tone, platform, products, JSON schema | DESIGNED A-F03-108 |
| 38 | supabase/functions/_shared/aigen/model | `ModelGateway.complete(prompt: ModelPrompt, modelName: String): Result<String>` | ModelGateway | generate-script | Call the AI provider through the provider-agnostic adapter with structured output and return the raw JSON text; failure when the provider fails | DESIGNED A-F03-109 |
| 39 | https (AI provider) | `AiProvider.generateContent(request: ProviderRequest): ProviderResponse` | AiProvider | ModelGateway | Provider-agnostic adapter call with the JSON schema of Appendix C; default Google Gemini free tier (endpoint and parameters not verified) | DESIGNED A-F03-109 |
| 40 | supabase/functions/_shared/aigen/validate | `OutputValidator.validate(raw: String, expectation: Expectation): ValidationResult` | OutputValidator | generate-script | Pure: JSON, schema of Appendix C, 200 characters per sentence, required blocks or exactly the selected block | DESIGNED A-F03-110 |
| 41 | supabase/functions/_shared/aigen/filter | `DictionaryFilter.apply(output: ValidatedOutput, rules: ServerRules): FilteredOutput` | DictionaryFilter | generate-script | Pure: replace severity 3 phrases, keep allowlisted ones, flag the block, filter the panic strings, insert nothing | DESIGNED A-F03-111 |
| 42 | app.livedirector.ui.account.gate | `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback): Unit` | SignInGateDialog | AiGenScreen | Show the sign-in gate above S06 for a guest; on `Đăng nhập` the gate keeps the target and opens S02; it reports the result through `GateCallback`; S06 calls no feature while the gate shows | DESIGNED A-SP-60 |
| 43 | app.livedirector.core.auth | `ReturnTargetStore.remember(target: NavTarget): Unit` | ReturnTargetStore | AiGenScreen | Remember `script_ai` and the sessionId before the gate or S02 opens | DESIGNED A-SP-60 |
| 44 | app.livedirector.ui.account.gate | `GateCallback.onSignedIn(target: NavTarget): Unit` | AiGenScreen | SignInGateDialog | Tell S06 that the user signed in: the gate is cleared and no request is sent | DESIGNED A-SP-60 |
| 45 | app.livedirector.ui.account.gate | `GateCallback.onDismiss(): Unit` | AiGenScreen | SignInGateDialog | Tell S06 that the gate was closed (`Để sau` or back): the user stays a guest on S06 | DESIGNED A-SP-60 |
| 46 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | AiScriptGenerator | Dispatcher of the application scope of the running requests | DESIGNED A-SP-18 |
| 47 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | AiScriptGenerator | Wait until the account and plan values are loaded; at most 2 s after the app start | DESIGNED A-SP-51 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| Plan / QuotaDecision / AuthState (shared) | Plan enum FREE, PRO_MONTH, PRO_YEAR; QuotaDecision(allowed: Boolean, reasonCode: String?, remaining: Int?) where `remaining` of the AI quota is in quarter-turn units (A-SP-52); AuthState sealed Guest, SignedIn(userId: String, email: String?), Authenticating | EntitlementRepository, AuthRepository, AiScriptGenerator, AiGenViewModel, GenerationDb |
| SessionConfig / SessionPhase / ScriptBlock / ScriptSavedEvent (shared, SP-03) | SessionConfig(sessionId, sessionType, plannedMinutes, platform, categories, products: List<ProductRef>, sponsored: Boolean, a field added by F02); SessionPhase enum; ScriptBlock(id, scriptId, orderIdx, blockType, productId?, text); ScriptSavedEvent(scriptId, sessionId, source: ScriptSource) | SessionRepository, ScriptRepository, AiScriptGenerator, PreCheckService |
| GenRequest / GenSession / GenProduct | GenRequest(sessionId: String, session: GenSession, products: List<GenProduct>, tone: String, sessionType: SessionType); GenSession(sessionType: SessionType, platform: Platform, categories: List<String>, plannedMinutes: Int, sponsored: Boolean); GenProduct(pinCode: String, name: String, category: String, listPrice: Long, livePrice: Long, gift: String, usps: List<String>, dealQty: Int?); a knowledge session has an empty product list | AiScriptGenerator, ScriptGenClient |
| RegenRequest / BlockSelector | RegenRequest(base: GenRequest, selector: BlockSelector); BlockSelector(blockType: String, productPin: String?) | AiScriptGenerator, ScriptGenClient |
| GeneratedScript / GeneratedBlock | GeneratedScript(modelName: String, blocks: List<GeneratedBlock>, panic: Map<String, List<String>>?); GeneratedBlock(blockType: String, productPin: String?, sentences: List<String>, suggestedMinute: Int?, autoReplaced: Boolean); blockType is one of hook, body, urgency, outro, knowledge, qa, experience, verdict (Appendix C) | ScriptGenClient, AiScriptGenerator |
| GenError | sealed (Throwable): AuthInvalid, RateLimited, QuotaExceeded, AiUnavailable, SchemaError, Timeout, Network, BadResponse (the five server codes, the 60-second stop, a lost connection, and an answer of the wrong shape) | ScriptGenClient, AiScriptGenerator, AiGenViewModel |
| AiGenError / GenerationDone / RegenerationDone | AiGenError sealed (Throwable): GenFailed(error: GenError), FreeScriptLimit, QuotaUsedUp, StorageFailed, SessionNotFound, BlockNotFound, NotAiScript, ScriptExists / GenerationDone(scriptId: String, blockCount: Int, autoReplacedBlocks: Int) / RegenerationDone(blockId: String, autoReplaced: Boolean) | AiScriptGenerator, AiGenViewModel |
| ProductDetail / ScriptDraft / BlockDraft / SavedScript / ScriptWithBlocks (F02, SP-19) | ProductDetail(id, sessionId, pinCode, name, category, listPrice, livePrice, gift, usps, dealQty, hasAdApproval); ScriptDraft(source: ScriptSource, tone: String? = null, modelName: String? = null, blocks: List<BlockDraft>) and BlockDraft(blockType, name?, productId?, text, autoReplaced: Boolean = false) as extended by A-SP-31; F02 stores tone and modelName in `scripts.tone` and `scripts.model_name` and autoReplaced in `script_blocks.flags` (A-F03-132); SavedScript(scriptId, sessionId, source, blockCount); ScriptWithBlocks(scriptId, sessionId, source, tone, modelName, blocks) | ProductRepository, ScriptEditor, ScriptRepository, AiScriptGenerator, AiGenViewModel |
| AiGenUiState / RequestState | AiGenUiState(requestState: RequestState, tone: String?, script: ScriptWithBlocks?, canGenerate: Boolean, canRegenerate: Boolean, regeneratingBlockId: String?, messageKey: String?, messageAction: MessageAction?, dialog: AiGenDialog?, showSignInGate: Boolean, manualEditEnabled: Boolean = true); `showSignInGate` = the gate was requested and the sign-in state is Guest; RequestState enum IDLE, GENERATING, SHOWN, ERROR_SHOWN; MessageAction enum NONE, SIGN_IN, UPGRADE; AiGenDialog enum QUOTA_USED_UP, derived from the state (A-SP-63) | AiGenViewModel, AiGenScreen |
| GateCallback / NavTarget (F01, SP-20, SP-30) | GateCallback: `onSignedIn(target: NavTarget): Unit` and `onDismiss(): Unit`, implemented by `AiGenScreen`, which sends `GateSignedIn(target)` or `GateDismissed`; NavTarget(route: String, sessionId: String?) | SignInGateDialog.host, AiGenScreen, ReturnTargetStore |
| AiGenUiEvent / AiGenUiEffect | AiGenUiEvent sealed: ToneChosen(tone), GenerateClicked, RegenerateBlockClicked(blockId), ErrorDismissed, ManualEditClicked, SignInClicked, UpgradeClicked, GateSignedIn(target: NavTarget), GateDismissed / AiGenUiEffect sealed: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String) | AiGenViewModel, AiGenScreen |
| GenerateScriptRequest / GenerateScriptResponse | Wire JSON, see the contract below: request = {session, products, tone, session_type} plus an optional block selector; response = {model_name, blocks[], panic?} or {error: {code}} | ScriptGenClient, generate-script |
| AuthClaims / RateDecision | AuthClaims(userId: String) / RateDecision enum ADMITTED, LIMITED | SupabaseAuth, GenerationDb, generate-script |
| AiConfig / UsagePeriod / RequestKind / QuotaVerdict / ChargeResult | AiConfig(aiModel: String (from the environment variable `AI_MODEL`), freeLimitUnits: Int, proLimitUnits: Int, promptText: String, promptVersion: String) / UsagePeriod(kind: WEEK or MONTH, startMs: Long) / RequestKind enum SCRIPT, BLOCK / QuotaVerdict(admitted: Boolean, costUnits: Int, limitUnits: Int) / ChargeResult sealed Charged(usedUnits: Int), Refused | GenerationDb, QuotaPolicy, generate-script |
| AiUsageRow (server table `ai_usage`, A-F03-207) | user_id: uuid, period_kind: week or month, period_start: date in UTC+7, units: int (quarter-turn units, not below 0); primary key (user_id, period_kind, period_start) | GenerationDb; read by F13 (`BillingApiClient`) |
| DictVersionRecord / DictContent / ServerRules (F12 types and one F03 type) | DictVersionRecord(version, publishedAt, checksumSha256) and DictContent as defined by F12; ServerRules(entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule>) with the field names of the shared rule types | DictServerDb, RuleResolver, PromptBuilder, DictionaryFilter |
| PromptInput / ModelPrompt / ProviderRequest / ProviderResponse | PromptInput(config: AiConfig, session: GenSession, products: List<GenProduct>, tone: String, rules: ServerRules, selector: BlockSelector?) / ModelPrompt(systemText: String, userText: String, schemaJson: String) / ProviderRequest(model: String, prompt: ModelPrompt, timeoutMs: Int) / ProviderResponse(text: String?, error: String?) | PromptBuilder, ModelGateway, AiProvider |
| Expectation / ValidationResult / ValidatedOutput / FilteredOutput | Expectation(mode: SCRIPT or BLOCK, sessionType: SessionType, productPins: List<String>, selector: BlockSelector?) / ValidationResult sealed Valid(output: ValidatedOutput), Invalid(reason: String) / ValidatedOutput(blocks: List<GeneratedBlock>, panic: Map<String, List<String>>?) / FilteredOutput(same fields, autoReplaced set on the blocks that were changed) | OutputValidator, DictionaryFilter, generate-script |

**UI strings.** Verbatim from the SRS: screen name `Tạo kịch bản AI` (S06); control `Tạo kịch bản AI`; sign-in gate `Cần đăng nhập để dùng tính năng này` with the buttons `Đăng nhập` and `Để sau` (F01 owns the dialog); the sign-in screen S02 is `Đăng nhập`. The tone chooser shows `thân thiện` (default), `chuyên nghiệp` and `sôi động` (A-F03-212). The SRS does not fix the wording of the other messages: the default strings below sit in the resources (NFR-MAINT-001, A-F03-214); `upgrade_action` and `dialog_close` are not in the SRS (A-F03-208).

| messageKey | Chữ mặc định | Meaning (SRS scenario) |
| --- | --- | --- |
| `ai_error_offline` | `Cần có mạng để tạo kịch bản AI. Bạn vẫn có thể viết tay hoặc dùng mẫu.` | An internet connection is needed to generate an AI script; manual and template editing stay available (UC_001 EXCEPTION_001) |
| `ai_error_timeout` | `Chưa tạo được kịch bản. Vui lòng thử lại.` | The script could not be generated; the user can try again (UC_001 EXCEPTION_002) |
| `ai_error_unavailable` | `Dịch vụ AI đang gián đoạn. Bạn không bị trừ lượt.` | The AI service is unavailable and no quota was used (UC_001 EXCEPTION_003) |
| `ai_error_sign_in` | `Vui lòng đăng nhập để tạo kịch bản AI.` | Signing in is needed; the control opens S02 (UC_001 EXCEPTION_004) |
| `ai_error_rate_limited` | `Bạn thao tác quá nhanh. Vui lòng thử lại sau.` | Try again later (UC_001 EXCEPTION_005) |
| `ai_error_schema` | `Chưa tạo được kịch bản hợp lệ. Bạn không bị trừ lượt.` | No valid script could be produced and no quota was used (UC_002 EXCEPTION_001) |
| `ai_error_quota` | `Bạn đã dùng hết lượt AI của kỳ này. Bạn vẫn có thể viết tay hoặc dùng mẫu.` | The AI quota of the current period is used up; shown in the dialog with `Nâng cấp`; manual and template editing stay available (UC_005 EXCEPTION_001, UC_006 EXCEPTION_001) |
| `ai_error_schema_block` | `Chưa tạo lại được block hợp lệ. Bạn không bị trừ lượt.` | No valid block could be produced and no quota was used (UC_006 EXCEPTION_002) |
| `ai_error_free_limit` | `Gói Free đã lưu đủ số kịch bản cho phép.` | The Free plan cannot store another script, so no AI script was requested; with `Nâng cấp` (A-F03-106) |
| `ai_error_script_exists` | `Phiên đã có kịch bản nên kết quả AI không được ghi đè.` | A script was written while the request ran; it is kept and the quota stays used (A-F03-200) |
| `upgrade_action` | `Nâng cấp` | Opens S13 (`plan`) from the dialog or the Free limit message; never shown during LIVE (A-SP-53) |
| `dialog_close` | `Đóng` | Closes the out-of-quota dialog |

**Contract `generate-script` (EF-CONTRACT A-SP-17, details A-F03-125).**

| Item | Value |
| --- | --- |
| Endpoint | `POST /functions/v1/generate-script` (unverified, A-F03-129) |
| Request headers | `Authorization: Bearer <user JWT>` (the function verifies it itself; the platform setting `verify_jwt` is off, A-F03-201), `apikey: <public project key>`, `Content-Type: application/json`, `x-ld-schema: 1` |
| Request body, script | `{"session":{"session_type","platform","categories","planned_minutes","sponsored"},"products":[{"pin_code","name","category","list_price","live_price","gift","usps","deal_qty"}],"tone":"<label>","session_type":"sales"}`; exactly these four keys; a knowledge session sends `"products":[]`; no audio, no transcript, no account data (BR-004, A-F03-104) |
| Request body, one block | the same four keys plus `"block":{"block_type":"body","product_pin":"SP1"}` (A-F03-123) |
| Response 200 | `{"model_name":"<AI_MODEL>","blocks":[{"block_type","product_pin","sentences":["..."],"suggested_minute","flags":{"auto_replaced":true}}],"panic":{"<button code>":["..."]}}`; the block fields are those of Appendix C plus `flags`; `panic` is optional; a block answer holds exactly 1 block |
| Error | `{"error":{"code":"AUTH_INVALID"}}` with HTTP 401, `RATE_LIMITED` 429, `QUOTA_EXCEEDED` 403, `AI_SCHEMA_ERROR` 502, `AI_UNAVAILABLE` 503; the code field decides, the status is informative; a malformed body is 400 `BAD_REQUEST` (one code beyond the five of the SRS, A-F03-125); an error answer has no script text and no charge |
| Server steps | verify the JWT; count the rate limit; read plan, configuration and usage and decide the quota; read the published rules; build the prompt; call the model; validate (one retry); filter; charge the quota atomically; answer |
| Request checks | The function answers 400 `BAD_REQUEST` when a key is missing, `tone` has more than 40 characters or a line break, `products` has more than 20 entries, `session_type` is not sales, review or knowledge, or the block selector does not fit the session type; no model call and no charge (A-F03-125) |
| Client mapping | `ScriptGenClient` reads the code of the error body and ignores the status, except that any HTTP 401 is `AuthInvalid`; a missing access token is `AuthInvalid` without a call; a 200 answer that is not JSON of this shape is `BadResponse`, shown like `AI_SCHEMA_ERROR`; the 60-second limit gives `Timeout` and a lost connection gives `Network`; no retry in any case (A-F03-116, A-F03-124, A-F03-201) |
| Order and cost | 1 script = 4 units, 1 block = 1 unit (0.25 turn); limits 12 units per week (Free) and 400 units per month (Pro) come from `app_config.quota`, stored in units (A-SP-52, A-F03-113, A-F03-207) |

**Server data (A-F03-114, A-F03-126, A-F03-207).** `subscriptions` (read only; owned by F13) and `app_config` (`quota` in units, prompt text and version) as in SRS 7.1 and Appendix E.3, and two tables of this function: `ai_usage` (`user_id`, `period_kind` week or month, `period_start`, `units` integer not null and not below 0; primary key `user_id`, `period_kind`, `period_start`), the only store of the AI usage, written only by `GenerationDb.chargeUsage` with the service-role key, each user may read the own rows under RLS (F13 reads them); and `ai_request_log` (`user_id`, `at`) for the sliding window of 10 requests per 60 s, whose rows older than 10 minutes are deleted by the same function. The column `usage_quotas.ai_scripts_used` of SRS 7.1 is not written: its value in turns is `ai_usage.units` divided by 4. The model name is the environment variable `AI_MODEL` of the function and the provider key is a server secret; `app_config.ai_model` is not used (A-F03-209). The published dictionary tables are those of F12 (`DictServerDb`).

**Rules in short.** Admit rule: `used + cost <= limit` in units (Free: 12 - 11 = 1 unit is enough for a block but not for a script). The charge is one conditional upsert on the key of `ai_usage`: a new period row starts with `units = cost`, an existing row gets `cost` added only where `units + cost <= limit`. Plan: `active` or `canceled` with `expires_at` after now is Pro (A-F03-206). Period: fixed once from the time of receipt of the request and kept for the whole request (A-F03-113). Charge only after a valid, filtered result; a failure, a rejected request and the retry never charge (A-F03-122). The retry is the same prompt, at most once (A-F03-121).

**Open points that touch the design.** A Free user with 3 stored scripts cannot start a generation: the AI script counts as a saved script and is refused before the call (A-F03-106, Q-beh-F03-12). The generate control needs a session without a script (A-F03-130, Q-beh-F03-13). If the local save fails after the server charged the quota, the script is lost and the user presses the control again (A-F03-105, Q-beh-F03-14). The strings `panic` of the answer are filtered on the server, returned and not stored on the device (A-F03-107, A-F03-213). A script written on S07 while a request runs is kept and the AI result is dropped with `ai_error_script_exists` (A-F03-200). The AI provider, its cost and the text that leaves the device wait for the owner (A-F03-209, Q-spec-F03-13).

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-NET-STATE | No. 9 | Read once when the user presses a control; offline: no request and the message `ai_error_offline` |
| IF-AI-GEN | No. 1, 3, 26 | Only the Edge Function is contacted (C-1); the four data items; the answer is the schema of Appendix C plus model_name and flags |
| IF-AI-REGEN | No. 2, 27 | Same function with the block selector; the answer holds exactly one block; cost 0.25 script |
| IF-AI-JWT | No. 8, 28 | JWT of the signed-in user in every request; the function verifies it first (platform verification off, A-F03-201) and takes the user id only from it |
| IF-AI-ERROR | No. 3, 1 | Five codes of the SRS plus BAD_REQUEST; mapped to GenError; no error charges quota |
| IF-AI-MODEL | No. 37, 38, 39 | Prompt and schema go to the provider only from the server; the model name comes from the environment variable `AI_MODEL` (A-F03-209) |
| IF-SERVER-DB | No. 29 to 33, 34, 35 | Plan, configuration and usage are read, `ai_usage.units` is written atomically (A-F03-207) |
| IF-SERVER-DICT | No. 21, 22, 36 | Effective rules and mandatory phrases of the session for the prompt and the filter |
| IF-AI-MATCH | No. 41 | The filter follows the behaviour contract of the matcher (BR-006, BR-007) with a TypeScript implementation and the shared test vectors of `matcher_vectors.json` (module `matcher`, owner F05, A-F03-219); there is no runtime call to the Kotlin matcher (A-F03-111) |
| IF-LOCALDB | No. 17, 18, 19, 20, 16 | Script and blocks are written to Room first through the F02 write path and shown from the stored copy |
| IF-SCRIPT-SCAN | No. 14 | The saved event is emitted once after a stored script or block; PreCheckService (F04) collects it while S07 is open and otherwise scans when S07 opens (A-F03-210) |
| IF-AUTH-STATE | No. 6, 42, 43, 44, 45 | Guest: S06 remembers the return target, hosts the sign-in gate through `SignInGateDialog.host`, gets the result through `GateCallback` and sends no request; signed in: the flow continues |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_ScriptAI_INIT_SQ_001<br>
**Description:** When S06 opens its ViewModel collects the sign-in state, the session phase and the stored script of the session; leaving S06 drops the collectors. The function has no app-start work. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | ScriptRepository | SessionRepository | AuthRepository |
| --- | --- | --- | --- | --- | --- |
| Input State | Not displayed | Not created | Flow available | Flow available | Flow available |
| 1. Open S06 | 1. Compose the screen<br>2. Collect the screen state<br>3. Collect the one-shot effects<br>*Interface: AiGenViewModel.uiState*<br>*Interface: AiGenViewModel.effects* | 1. Provide the state flow<br>2. Read the sign-in state<br>3. Collect the session phase<br>4. Collect the script of the session<br>5. Provide the effect flow<br>*Incoming Interface: AiGenViewModel.uiState*<br>*Incoming Interface: AiGenViewModel.effects*<br>*Outgoing Interface: AuthRepository.authState*<br>*Outgoing Interface: SessionRepository.observePhase*<br>*Outgoing Interface: ScriptRepository.observeScript* | Provide the script flow<br>*Interface: ScriptRepository.observeScript* | Provide the phase flow<br>*Interface: SessionRepository.observePhase* | Return the sign-in state<br>*Interface: AuthRepository.authState* |
| 2. Leave S06 | 1. Leave the screen<br>2. Cancel the collectors<br>*Interface: Not needed* | 1. Clear the ViewModel<br>2. Cancel the sign-in collector<br>3. Cancel the phase collector<br>4. Cancel the script collector<br>5. Leave a running request to the scope of the generator<br>*Interface: Not needed* | Drop the collector<br>*Interface: Not needed* | Drop the collector<br>*Interface: Not needed* | Drop the collector<br>*Interface: Not needed* |
| → Output State | Not displayed after exit | Cleared on exit | Collector dropped | Collector dropped | Collector dropped |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAI_INIT_SQ_001

#### Sequence: LD_ScriptAI_INIT_SQ_001 — Open S06: subscribe to the sign-in state, the phase and the stored script; leave S06   (Scenario: INIT)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=ScriptRepository · P5=SessionRepository · P6=AuthRepository
Input States: AiGenScreen = Not displayed; AiGenViewModel = Not created; AuthRepository = Flow available; SessionRepository = Flow available; ScriptRepository = Flow available
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | AiGenScreen | open S06 Tạo kịch bản AI of a session (route script_ai, argument sessionId) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.uiState() | — → StateFlow<AiGenUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel with the sessionId |
| 1.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | collector registered (architectural subscription): guest or signed in |
| 1.1.2 | AiGenViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription): the generate control is enabled only in DRAFT |
| 1.1.3 | AiGenViewModel | ScriptRepository | ScriptRepository.observeScript(sessionId) | String → Flow<ScriptWithBlocks?> | sync |  | collector registered (architectural subscription): the stored script, null when the session has none; Output: AiGenViewModel = Collectors registered |
| 1.2 | AiGenScreen | AiGenViewModel | AiGenViewModel.effects() | — → Flow<AiGenUiEffect> | sync |  | collector registered (architectural subscription); Output: AiGenScreen = Displayed, collectors registered |
| 2 | User | AiGenScreen | leave S06 (back, or open S07) | — | async |  | Trigger: Touch; exit sequence; a running generation or regeneration is not cancelled (A-F03-200) |
| 2.1 | AiGenScreen | AiGenViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 2.1.1 | AiGenViewModel | AuthRepository | cancel the authState collector | — | destroy |  | collector cancelled; Output: AuthRepository = Collector dropped |
| 2.1.2 | AiGenViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | collector cancelled; Output: SessionRepository = Collector dropped |
| 2.1.3 | AiGenViewModel | ScriptRepository | cancel the observeScript collector | — | destroy |  | collector cancelled; Output: AiGenViewModel = Cleared; ScriptRepository = Collector dropped |

---

### 3.1.2 ScriptGeneration – Generate AI Script

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_001<br>
**Description:** The SW shall generate a script that contains all required blocks of the session type through the Edge Function `generate-script` when the user requests an AI script on S06, shall store the script on the device and shall display it within 30 seconds (p90), and shall show the sign-in gate instead of sending a request when the user is in guest mode.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Generate Sales Script

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_001<br>
**Description:** The signed-in user presses the generate control on S06 for a sales session with 2 products; the request goes to generate-script, the script with 5 blocks is stored on the device and shown. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptEditor | PreCheckService | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | DictionaryFilter | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 displayed, tone selected | Request state Idle | Idle | — | Idle | Idle | No script | Phase DRAFT, sales, tiktok, tpbvsk | SP1 and SP2 with at least 2 USPs each | Free plan, usage unknown | SignedIn(userId) | Online | — | — | Idle | ai_usage.units = 0 this week | — | — | — | — | — | — | — | — | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | Receive the generation request<br>*Interface: AiScriptGenerator.generate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | — | 1. Run the whole request in the application scope<br>2. Read the session config<br>3. Read the full product data of the session<br>4. Wait until the account and plan values are loaded<br>5. Read the owner id of the account<br>6. Ask whether another script may be saved<br>7. Ask whether an AI script may be requested<br>8. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Interface: AppDispatchers.default*<br>*Interface: SessionRepository.config*<br>*Interface: ProductRepository.observe*<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | — | — | — | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | — | — | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Validate the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — | — |
| Filter the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — | — | — | — |
| Charge the quota | — | — | map the 5 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, productId of SP1 and SP2 on the body blocks, sentences one per line<br>*Interface: Not needed* | — | — | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — | — | — | — | — | — |
| 5. Store the script on the device | — | Receive the new script from the collector<br>*Interface: ScriptRepository.observeScript* | 1. Check that no script appeared while the request ran<br>2. Store the new script<br>*Interface: ScriptRepository.blocks*<br>*Interface: ScriptEditor.saveNew* | 1. Receive the draft of the script<br>2. check the Free limit again inside the F02 write path<br>3. Insert the script with its blocks<br>*Incoming Interface: ScriptEditor.saveNew*<br>*Outgoing Interface: ScriptRepository.saveScript* | 1. Receive the event and scan the stored script while S07 is open<br>2. Otherwise scan it at the next opening of S07<br>*Interface: ScriptRepository.savedEvents* | — | 1. Return no stored block<br>2. Write the script and its blocks<br>3. write one scripts row and one script_blocks row per block, then commit<br>4. Emit the saved event once<br>5. Re-emit the stored script<br>*Incoming Interface: ScriptRepository.blocks*<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Show the script | Render the blocks<br>*Interface: AiGenViewModel.uiState* | 1. keep the request state Shown: the script of the session is displayed in the returned order<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows hook, body SP1, body SP2, urgency, outro | Request state Shown | Script stored | Script saved | Scanned once while S07 is open, else scanned at its next opening | GeneratedScript returned | One scripts row (source ai, model_name) and 5 script_blocks rows | Phase DRAFT unchanged | — | — | — | — | — | — | Script returned, quota charged | ai_usage.units = 4 (1 turn) | — | — | — | — | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_001

#### Sequence: LD_ScriptGeneration_UC_001_SQ_001 — Generate a sales script with two products   (Scenario: LD_ScriptGeneration_UC_001_SC_MAIN_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptEditor · P6=PreCheckService · P7=ScriptGenClient · P8=ScriptRepository · P9=SessionRepository · P10=ProductRepository · P11=EntitlementRepository · P12=AuthRepository · P13=NetworkMonitor · P14=AppDispatchers · P15=AppStartGate · P16=generate-script · P17=GenerationDb · P18=DictServerDb · P19=PromptBuilder · P20=ModelGateway · P21=OutputValidator · P22=DictionaryFilter · P23=RuleResolver · P24=QuotaPolicy · P25=SupabaseAuth · P26=AiProvider
Input States: AiGenScreen = S06 displayed, tone selected; AiGenViewModel = Request state Idle; AiScriptGenerator = Idle; ScriptGenClient = Idle; EntitlementRepository = Free plan, usage unknown; AuthRepository = SignedIn(userId); NetworkMonitor = Online; SessionRepository = Phase DRAFT, sales, tiktok, tpbvsk; ProductRepository = SP1 and SP2 with at least 2 USPs each; generate-script = Idle; GenerationDb = ai_usage.units: 0 this week; ScriptRepository = No script; PreCheckService = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; the tone chosen on S06; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored; Output: SessionRepository = Phase DRAFT unchanged |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO; Output: generate-script = Script returned, quota charged |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 0 units before the request (one script = 4 units) |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; admitted: used + 4 <= 12 |
| 2.1.4.9.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.1.4.9.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.1.4.9.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of tiktok and tpbvsk; mandatory phrases of the session |
| 2.1.4.9.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | system prompt of app_config with the mandatory phrases, 6 prohibitions, session type, tone, platform, JSON only |
| 2.1.4.9.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1; model name = AI_MODEL |
| 2.1.4.9.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.1.4.9.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | sales: hook, body for SP1, body for SP2, urgency, outro; schema valid |
| 2.1.4.9.3.14 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 phrase: 0 replacements, no flag |
| 2.1.4.9.3.15 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic: used + 4 <= 12 holds: charged, period row updated; thread=Dispatchers.IO; Output: GenerationDb = ai_usage.units = 4 (1 turn) |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order (internal) | — | self |  | shape checked on the client; no script is shown yet; Output: ScriptGenClient = GeneratedScript returned |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | map the 5 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, productId of SP1 and SP2 on the body blocks, sentences one per line (internal) | — | self |  | A-F03-107; Output: AiScriptGenerator = Script stored |
| 2.1.4.11 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | empty: no script appeared while the request ran, so the draft may be stored; otherwise ScriptExists (A-F03-200) |
| 2.1.4.12 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | source AI, tone, model_name; blocks hook, body SP1, body SP2, urgency, outro |
| 2.1.4.12.1 | ScriptEditor | ScriptEditor | check the Free limit again inside the F02 write path (internal) | — | self |  | A-F03-106; Output: ScriptEditor = Script saved |
| 2.1.4.12.2 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; one Room transaction; thread=Dispatchers.IO |
| 2.1.4.12.2.1 | ScriptRepository | ScriptRepository | write one scripts row and one script_blocks row per block, then commit (internal) | — | self |  |  |
| 2.1.4.12.2.2 | ScriptRepository | ScriptRepository | emit the saved event once after the commit (internal) | — | self |  | Trigger: System; thread=Dispatchers.IO; Output: ScriptRepository = One scripts row (source ai, model_name) and 5 script_blocks rows |
| 2.1.4.12.2.3 | — | — | — | — | — | alt [S07 is open, for example the user moved there while the request ran] |  |
| 2.1.4.12.2.3.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | PreCheckService collects the event of this script and scans it on the device; the pre-check is notified exactly once; thread=Dispatchers.IO; Output: PreCheckService = Scanned once while S07 is open, else scanned at its next opening |
| 2.1.4.12.2.3.2 | — | — | — | — | — | else [S07 is closed: no collector and no replay] |  |
| 2.1.4.12.2.3.3 | ScriptRepository | ScriptRepository | F04 scans the current script at the next opening of S07 (internal) | — | self |  | A-F03-210 |
| 2.1.4.12.2.3.4 | — | — | — | — | — | end |  |
| 2.1.4.12.2.4 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | Room invalidation re-emits the stored script; thread=Dispatchers.IO |
| 2.1.5 | AiGenViewModel | AiGenViewModel | keep the request state Shown: the script of the session is displayed in the returned order (internal) | — | self |  | Output: AiGenViewModel = Shown; collector of observeScript |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; 5 blocks in the order returned; Output: AiGenScreen = S06 shows hook, body SP1, body SP2, urgency, outro |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Generate Review Script

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_002<br>
**Description:** For a review session with 1 product the same request returns hook, experience, body and verdict; the script is stored and shown in that order. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptEditor | PreCheckService | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | DictionaryFilter | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 displayed, tone selected | Request state Idle | Idle | — | — | — | No script | Phase DRAFT, review, tiktok, mỹ phẩm | SP1 with at least 2 USPs | Free plan, usage unknown | SignedIn(userId) | Online | — | — | Idle | ai_usage.units = 4 this week (1 turn) | — | — | — | — | — | — | — | — | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | Receive the generation request<br>*Interface: AiScriptGenerator.generate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | — | 1. Run the whole request in the application scope<br>2. Read the session config<br>3. Read the full product data of the session<br>4. Wait until the account and plan values are loaded<br>5. Read the owner id of the account<br>6. Ask whether another script may be saved<br>7. Ask whether an AI script may be requested<br>8. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Interface: AppDispatchers.default*<br>*Interface: SessionRepository.config*<br>*Interface: ProductRepository.observe*<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | — | — | — | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | — | — | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Validate the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — | — |
| Filter the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — | — | — | — |
| Charge the quota | — | — | map the 4 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, no block of another type<br>*Interface: Not needed* | — | — | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — | — | — | — | — | — |
| 5. Store the script on the device | — | Receive the new script from the collector<br>*Interface: ScriptRepository.observeScript* | 1. Check that no script appeared while the request ran<br>2. Store the new script<br>*Interface: ScriptRepository.blocks*<br>*Interface: ScriptEditor.saveNew* | 1. Receive the draft of the script<br>2. check the Free limit again inside the F02 write path<br>3. Insert the script with its blocks<br>*Incoming Interface: ScriptEditor.saveNew*<br>*Outgoing Interface: ScriptRepository.saveScript* | 1. Receive the event and scan the stored script while S07 is open<br>2. Otherwise scan it at the next opening of S07<br>*Interface: ScriptRepository.savedEvents* | — | 1. Return no stored block<br>2. Write the script and its blocks<br>3. write one scripts row and one script_blocks row per block, then commit<br>4. Emit the saved event once<br>5. Re-emit the stored script<br>*Incoming Interface: ScriptRepository.blocks*<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Show the script | Render the blocks<br>*Interface: AiGenViewModel.uiState* | 1. keep the request state Shown: the script of the session is displayed in the returned order<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows hook, experience, body, verdict | Request state Shown | — | — | Scanned once while S07 is open, else scanned at its next opening | — | One scripts row (source ai) and 4 script_blocks rows | — | — | — | — | — | — | — | Script returned | ai_usage.units = 8 (2 turns) | — | — | — | — | — | — | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_002

#### Sequence: LD_ScriptGeneration_UC_001_SQ_002 — Generate a review script with one product   (Scenario: LD_ScriptGeneration_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptEditor · P6=PreCheckService · P7=ScriptGenClient · P8=ScriptRepository · P9=SessionRepository · P10=ProductRepository · P11=EntitlementRepository · P12=AuthRepository · P13=NetworkMonitor · P14=AppDispatchers · P15=AppStartGate · P16=generate-script · P17=GenerationDb · P18=DictServerDb · P19=PromptBuilder · P20=ModelGateway · P21=OutputValidator · P22=DictionaryFilter · P23=RuleResolver · P24=QuotaPolicy · P25=SupabaseAuth · P26=AiProvider
Input States: AiGenScreen = S06 displayed, tone selected; AiGenViewModel = Request state Idle; AiScriptGenerator = Idle; EntitlementRepository = Free plan, usage unknown; AuthRepository = SignedIn(userId); NetworkMonitor = Online; SessionRepository = Phase DRAFT, review, tiktok, mỹ phẩm; ProductRepository = SP1 with at least 2 USPs; generate-script = Idle; GenerationDb = ai_usage.units: 4 this week (1 turn); ScriptRepository = No script
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; the tone chosen on S06; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 with pin code, USPs, prices and gift |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO; Output: generate-script = Script returned |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 4 units before the request (one script = 4 units) |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; admitted: used + 4 <= 12 |
| 2.1.4.9.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.1.4.9.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.1.4.9.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of tiktok and mỹ phẩm; mandatory phrases of the session |
| 2.1.4.9.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | system prompt of app_config with the mandatory phrases, 6 prohibitions, session type, tone, platform, JSON only |
| 2.1.4.9.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1; model name = AI_MODEL |
| 2.1.4.9.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.1.4.9.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | review: hook, experience, body, verdict; schema valid |
| 2.1.4.9.3.14 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 phrase: 0 replacements, no flag |
| 2.1.4.9.3.15 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic: used + 4 <= 12 holds: charged, period row updated; thread=Dispatchers.IO; Output: GenerationDb = ai_usage.units = 8 (2 turns) |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order (internal) | — | self |  | shape checked on the client; no script is shown yet |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | map the 4 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, no block of another type (internal) | — | self |  | A-F03-107 |
| 2.1.4.11 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | empty: no script appeared while the request ran, so the draft may be stored; otherwise ScriptExists (A-F03-200) |
| 2.1.4.12 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | source AI; blocks hook, experience, body, verdict |
| 2.1.4.12.1 | ScriptEditor | ScriptEditor | check the Free limit again inside the F02 write path (internal) | — | self |  | A-F03-106 |
| 2.1.4.12.2 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; one Room transaction; thread=Dispatchers.IO |
| 2.1.4.12.2.1 | ScriptRepository | ScriptRepository | write one scripts row and one script_blocks row per block, then commit (internal) | — | self |  |  |
| 2.1.4.12.2.2 | ScriptRepository | ScriptRepository | emit the saved event once after the commit (internal) | — | self |  | Trigger: System; thread=Dispatchers.IO; Output: ScriptRepository = One scripts row (source ai) and 4 script_blocks rows |
| 2.1.4.12.2.3 | — | — | — | — | — | alt [S07 is open, for example the user moved there while the request ran] |  |
| 2.1.4.12.2.3.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | PreCheckService collects the event of this script and scans it on the device; the pre-check is notified exactly once; thread=Dispatchers.IO; Output: PreCheckService = Scanned once while S07 is open, else scanned at its next opening |
| 2.1.4.12.2.3.2 | — | — | — | — | — | else [S07 is closed: no collector and no replay] |  |
| 2.1.4.12.2.3.3 | ScriptRepository | ScriptRepository | F04 scans the current script at the next opening of S07 (internal) | — | self |  | A-F03-210 |
| 2.1.4.12.2.3.4 | — | — | — | — | — | end |  |
| 2.1.4.12.2.4 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | Room invalidation re-emits the stored script; thread=Dispatchers.IO |
| 2.1.5 | AiGenViewModel | AiGenViewModel | keep the request state Shown: the script of the session is displayed in the returned order (internal) | — | self |  | Output: AiGenViewModel = Shown; collector of observeScript |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; 4 blocks in the order returned; Output: AiGenScreen = S06 shows hook, experience, body, verdict |

##### 3.1.2.2.2 Generate Knowledge Script

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_003<br>
**Description:** For a knowledge session the request carries an empty product list and the answer holds hook, knowledge, qa and outro; the script is stored without product ids and shown. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptEditor | PreCheckService | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | DictionaryFilter | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 displayed, tone selected | Request state Idle | Idle | — | — | — | No script | Phase DRAFT, knowledge, tiktok | No product | Free plan, usage unknown | SignedIn(userId) | Online | — | — | Idle | ai_usage.units = 0 this week | — | — | — | — | — | — | — | — | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | Receive the generation request<br>*Interface: AiScriptGenerator.generate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | — | 1. Run the whole request in the application scope<br>2. Read the session config<br>3. Read the full product data of the session<br>4. Wait until the account and plan values are loaded<br>5. Read the owner id of the account<br>6. Ask whether another script may be saved<br>7. Ask whether an AI script may be requested<br>8. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Interface: AppDispatchers.default*<br>*Interface: SessionRepository.config*<br>*Interface: ProductRepository.observe*<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | — | — | — | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | — | — | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Validate the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — | — |
| Filter the output | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — | — | — | — |
| Charge the quota | — | — | map the 4 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, productId empty on every block<br>*Interface: Not needed* | — | — | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — | — | — | — | — | — |
| 5. Store the script on the device | — | Receive the new script from the collector<br>*Interface: ScriptRepository.observeScript* | 1. Check that no script appeared while the request ran<br>2. Store the new script<br>*Interface: ScriptRepository.blocks*<br>*Interface: ScriptEditor.saveNew* | 1. Receive the draft of the script<br>2. check the Free limit again inside the F02 write path<br>3. Insert the script with its blocks<br>*Incoming Interface: ScriptEditor.saveNew*<br>*Outgoing Interface: ScriptRepository.saveScript* | 1. Receive the event and scan the stored script while S07 is open<br>2. Otherwise scan it at the next opening of S07<br>*Interface: ScriptRepository.savedEvents* | — | 1. Return no stored block<br>2. Write the script and its blocks<br>3. write one scripts row and one script_blocks row per block, then commit<br>4. Emit the saved event once<br>5. Re-emit the stored script<br>*Incoming Interface: ScriptRepository.blocks*<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Show the script | Render the blocks<br>*Interface: AiGenViewModel.uiState* | 1. keep the request state Shown: the script of the session is displayed in the returned order<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows hook, knowledge, qa, outro | Request state Shown | — | — | Scanned once while S07 is open, else scanned at its next opening | — | One scripts row (source ai) and 4 script_blocks rows with empty product_id | — | — | — | — | — | — | — | Script returned | ai_usage.units = 4 (1 turn) | — | — | — | — | — | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_003

#### Sequence: LD_ScriptGeneration_UC_001_SQ_003 — Generate a knowledge script without products   (Scenario: LD_ScriptGeneration_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptEditor · P6=PreCheckService · P7=ScriptGenClient · P8=ScriptRepository · P9=SessionRepository · P10=ProductRepository · P11=EntitlementRepository · P12=AuthRepository · P13=NetworkMonitor · P14=AppDispatchers · P15=AppStartGate · P16=generate-script · P17=GenerationDb · P18=DictServerDb · P19=PromptBuilder · P20=ModelGateway · P21=OutputValidator · P22=DictionaryFilter · P23=RuleResolver · P24=QuotaPolicy · P25=SupabaseAuth · P26=AiProvider
Input States: AiGenScreen = S06 displayed, tone selected; AiGenViewModel = Request state Idle; AiScriptGenerator = Idle; EntitlementRepository = Free plan, usage unknown; AuthRepository = SignedIn(userId); NetworkMonitor = Online; SessionRepository = Phase DRAFT, knowledge, tiktok; ProductRepository = No product; generate-script = Idle; GenerationDb = ai_usage.units: 0 this week; ScriptRepository = No script
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; the tone chosen on S06; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | empty list: a knowledge session needs no product |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO; Output: generate-script = Script returned |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 0 units before the request (one script = 4 units) |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; admitted: used + 4 <= 12 |
| 2.1.4.9.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.1.4.9.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.1.4.9.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of tiktok; mandatory phrases of the session |
| 2.1.4.9.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | system prompt of app_config with the mandatory phrases, 6 prohibitions, session type, tone, platform, JSON only |
| 2.1.4.9.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1; model name = AI_MODEL |
| 2.1.4.9.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.1.4.9.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | knowledge: hook, at least 1 knowledge, qa, outro; products list empty; schema valid |
| 2.1.4.9.3.14 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 phrase: 0 replacements, no flag |
| 2.1.4.9.3.15 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic: used + 4 <= 12 holds: charged, period row updated; thread=Dispatchers.IO; Output: GenerationDb = ai_usage.units = 4 (1 turn) |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | read the JSON answer into GeneratedScript with the model name and the blocks in the returned order (internal) | — | self |  | shape checked on the client; no script is shown yet |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | map the 4 blocks to a ScriptDraft: source AI, tone, model name, autoReplaced of each block from the server flag, productId empty on every block (internal) | — | self |  | A-F03-107 |
| 2.1.4.11 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | empty: no script appeared while the request ran, so the draft may be stored; otherwise ScriptExists (A-F03-200) |
| 2.1.4.12 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | source AI; blocks hook, knowledge, qa, outro; product_id empty |
| 2.1.4.12.1 | ScriptEditor | ScriptEditor | check the Free limit again inside the F02 write path (internal) | — | self |  | A-F03-106 |
| 2.1.4.12.2 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; one Room transaction; thread=Dispatchers.IO |
| 2.1.4.12.2.1 | ScriptRepository | ScriptRepository | write one scripts row and one script_blocks row per block, then commit (internal) | — | self |  |  |
| 2.1.4.12.2.2 | ScriptRepository | ScriptRepository | emit the saved event once after the commit (internal) | — | self |  | Trigger: System; thread=Dispatchers.IO; Output: ScriptRepository = One scripts row (source ai) and 4 script_blocks rows with empty product_id |
| 2.1.4.12.2.3 | — | — | — | — | — | alt [S07 is open, for example the user moved there while the request ran] |  |
| 2.1.4.12.2.3.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | PreCheckService collects the event of this script and scans it on the device; the pre-check is notified exactly once; thread=Dispatchers.IO; Output: PreCheckService = Scanned once while S07 is open, else scanned at its next opening |
| 2.1.4.12.2.3.2 | — | — | — | — | — | else [S07 is closed: no collector and no replay] |  |
| 2.1.4.12.2.3.3 | ScriptRepository | ScriptRepository | F04 scans the current script at the next opening of S07 (internal) | — | self |  | A-F03-210 |
| 2.1.4.12.2.3.4 | — | — | — | — | — | end |  |
| 2.1.4.12.2.4 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | Room invalidation re-emits the stored script; thread=Dispatchers.IO |
| 2.1.5 | AiGenViewModel | AiGenViewModel | keep the request state Shown: the script of the session is displayed in the returned order (internal) | — | self |  | Output: AiGenViewModel = Shown; collector of observeScript |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; 4 blocks in the order returned; Output: AiGenScreen = S06 shows hook, knowledge, qa, outro |

#### 3.1.2.3 Edge Scenario

*None defined.*

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Stop When the Device Is Offline

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_004<br>
**Description:** A signed-in user presses the generate control while the device is offline; the ViewModel reads the network flag, sends no request, reads no quota and tells the user that a connection is needed. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AuthRepository | NetworkMonitor |
| --- | --- | --- | --- | --- |
| Input State | S06 displayed, tone selected | Request state Idle | SignedIn(userId) | Offline |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* |
| 3. Tell the user that a connection is needed | Render the offline message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_offline; keep the manual editor control enabled; call nobody<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — |
| → Output State | S06 shows the offline message; the way to S07 stays reachable | Request state ErrorShown | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_004

#### Sequence: LD_ScriptGeneration_UC_001_SQ_004 — Stop when the device is offline   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AuthRepository · P5=NetworkMonitor
Input States: AiGenScreen = S06 displayed, tone selected; AiGenViewModel = Request state Idle; AuthRepository = SignedIn(userId); NetworkMonitor = Offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: offline |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_offline; keep the manual editor control enabled; call nobody (internal) | — | self |  | Output: AiGenViewModel = ErrorShown; A-F03-117; AiScriptGenerator, EntitlementRepository and ScriptGenClient are not called |
| 2.1.3.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; message that an internet connection is needed; the way to S07 stays reachable; Output: AiGenScreen = S06 shows the offline message, the way to S07 stays reachable |

##### 3.1.2.4.2 Stop Waiting When the Connection Fails or No Response Arrives

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_005<br>
**Description:** The request was sent, but the connection is lost or no answer comes within 60 seconds; the client stops waiting, shows that the script could not be generated and keeps the stored data unchanged. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent with the JWT | — | — | — | SignedIn(userId) | Online | — | — | No response |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| 3. Prepare and send the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — |
| 4. Wait for the answer | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Wait for the answer<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive no answer in time<br>*Interface: GenerateScriptFunction.invoke* |
| 5. Stop waiting | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | stop waiting after 60 seconds or on the connection error: GenError Timeout or Network; no retry<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Show the failure | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_timeout and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the error message; the control is usable after dismissal | Request state ErrorShown | Failure returned, nothing stored | Timeout or Network failure | — | — | — | — | — | — | — | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_005

#### Sequence: LD_ScriptGeneration_UC_001_SQ_005 — Stop waiting when the connection fails or no response arrives   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=generate-script
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent with the JWT; generate-script = No response; AuthRepository = SignedIn(userId); NetworkMonitor = Online
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | no response within 60 s, or the connection is lost; thread=Dispatchers.IO |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | stop waiting after 60 seconds or on the connection error: GenError Timeout or Network; no retry (internal) | — | self |  | A-F03-116; Output: ScriptGenClient = Timeout or Network failure |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105; Output: AiScriptGenerator = Failure returned, nothing stored |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_timeout and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; message that the script could not be generated and that the user can try again; Output: AiGenScreen = S06 shows the error message, the control is usable after dismissal |

##### 3.1.2.4.3 Return AI_UNAVAILABLE When the Model or the Dictionary Fails

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_006<br>
**Description:** The request is admitted, then the dictionary read or the model call fails; the function answers AI_UNAVAILABLE with no text and no charge, and S06 shows that the AI service is unavailable and that no quota was used. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent | — | — | — | — | — | — | — | Admitted | ai_usage.units unchanged | Unreadable (variant 1) | — | Provider fails (variant 2) | — | — | — | Error or timeout (variant 2) |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | 1. stop before the model call: no prompt can be built without the rules<br>2. Read the latest published version<br>3. Read the effective dictionary content<br>4. Resolve the effective rules of the session<br>5. Build the model prompt<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve*<br>*Interface: PromptBuilder.build* | — | 1. Fail the read<br>2. Return the highest published version<br>3. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code AI_UNAVAILABLE to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | — | answer AI_UNAVAILABLE with no script text and no charge; no usage row is written<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 5. Show that the service is unavailable | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_unavailable and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows that the AI service is unavailable and that no quota was used | Request state ErrorShown | — | GenError AiUnavailable | — | — | — | — | — | — | — | Rejected AI_UNAVAILABLE | ai_usage.units unchanged | — | — | — | — | — | — | — |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_006

#### Sequence: LD_ScriptGeneration_UC_001_SQ_006 — Return AI_UNAVAILABLE when the model or the dictionary fails   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_003)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=generate-script · P14=GenerationDb · P15=DictServerDb · P16=PromptBuilder · P17=ModelGateway · P18=RuleResolver · P19=QuotaPolicy · P20=SupabaseAuth · P21=AiProvider
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent; generate-script = Admitted; GenerationDb = ai_usage.units unchanged; DictServerDb = Unreadable (variant 1); ModelGateway = Provider fails (variant 2); AiProvider = Error or timeout (variant 2)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 4 units before the request; Output: GenerationDb = ai_usage.units unchanged |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; admitted: used + 4 <= 12 |
| 2.1.4.9.3.8 | generate-script | generate-script | stop before the model call: no prompt can be built without the rules (internal) | — | self | alt [the server dictionary cannot be read] | fail closed (A-F03-118) |
| 2.1.4.9.3.8.1 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | the read fails: database error |
| 2.1.4.9.3.8.2 | — | — | — | — | — | else [the dictionary is readable and the model call fails] |  |
| 2.1.4.9.3.8.3 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.1.4.9.3.8.4 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.1.4.9.3.8.5 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of the session and the mandatory phrases |
| 2.1.4.9.3.8.6 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | system prompt of app_config with the mandatory phrases, 6 prohibitions, session type, tone, platform, JSON only |
| 2.1.4.9.3.8.7 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 2.1.4.9.3.8.7.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | the provider answers an error or times out; no retry for a provider error (A-F03-118) |
| 2.1.4.9.3.8.8 | — | — | — | — | — | end |  |
| 2.1.4.9.3.9 | generate-script | generate-script | answer AI_UNAVAILABLE with no script text and no charge; no usage row is written (internal) | — | self |  | Output: generate-script = Rejected AI_UNAVAILABLE |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | map the code AI_UNAVAILABLE to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError AiUnavailable |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_unavailable and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; error message shown; generate control usable after the message is dismissed; Output: AiGenScreen = S06 shows that the AI service is unavailable and that no quota was used |

##### 3.1.2.4.4 Reject Request With Invalid JWT

###### 3.1.2.4.4.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_004<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_007<br>
**Description:** The function cannot verify the JWT of the request and answers AUTH_INVALID without any model call or quota access; S06 tells the user that signing in is needed and offers the way to S02. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | ReturnTargetStore | generate-script | SupabaseAuth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent with a JWT the server rejects | — | — | — | — | — | — | — | — | Received | JWT not valid |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code AUTH_INVALID to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | answer AUTH_INVALID; call no model; read and write no quota; the rate limiter is not touched<br>*Interface: Not needed* | — |
| 5. Offer the sign-in screen | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_sign_in and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Offer the way to S02 | — | set messageAction SIGN_IN so that the message carries the control Đăng nhập<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Open S02 after the tap | 1. Receive the tap on Đăng nhập<br>2. Remember the screen to return to<br>3. Send SignInClicked<br>4. Open S02 on the Navigate effect<br>*Outgoing Interface: ReturnTargetStore.remember*<br>*Outgoing Interface: AiGenViewModel.onEvent*<br>*Incoming Interface: AiGenViewModel.effects* | 1. Receive SignInClicked<br>2. Emit Navigate(login)<br>*Incoming Interface: AiGenViewModel.onEvent*<br>*Outgoing Interface: AiGenViewModel.effects* | — | — | — | — | — | — | — | — | — | Keep script_ai and the sessionId<br>*Interface: ReturnTargetStore.remember* | — | — |
| → Output State | S06 shows the sign-in-required message with the way to S02; S02 opens after the tap | Request state ErrorShown | — | GenError AuthInvalid | — | — | — | — | — | — | — | Target script_ai of the session kept | Rejected AUTH_INVALID | — |

###### 3.1.2.4.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_007

#### Sequence: LD_ScriptGeneration_UC_001_SQ_007 — Reject a request with an invalid JWT   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_004)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=ReturnTargetStore · P14=generate-script · P15=SupabaseAuth
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent with a JWT the server rejects; generate-script = Received; SupabaseAuth = JWT not valid
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user that the server then rejects; a null token would give AuthInvalid without a call (A-F03-201) |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | the JWT is missing, malformed, expired or signed with a wrong key: no user id; no quota is read or written and the AI provider is not called |
| 2.1.4.9.3.2 | generate-script | generate-script | answer AUTH_INVALID; call no model; read and write no quota; the rate limiter is not touched (internal) | — | self |  | Output: generate-script = Rejected AUTH_INVALID |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | map the code AUTH_INVALID to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError AuthInvalid |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_sign_in and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; error message shown; generate control usable after the message is dismissed |
| 2.1.6 | AiGenViewModel | AiGenViewModel | set messageAction SIGN_IN so that the message carries the control Đăng nhập (internal) | — | self |  | A-F03-119 |
| 3 | User | AiGenScreen | tap Đăng nhập in the message | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | AiGenScreen | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("script_ai", sessionId), so that the sign-in returns to S06 of this session (A-F03-202); Output: ReturnTargetStore = Target script_ai of the session kept |
| 3.2 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | SignInClicked |
| 3.2.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.effects() | — → Flow<AiGenUiEffect> | async |  | Navigate("login", null) opens S02; the client does not sign in or resend by itself; thread=Main; Output: AiGenScreen = S06 shows the sign-in-required message with the way to S02, S02 opens after the tap |

##### 3.1.2.4.5 Reject the 11th Request Within One Minute

###### 3.1.2.4.5.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_005<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_008<br>
**Description:** The user already had 10 admitted requests in the last 60 seconds; the function answers RATE_LIMITED, calls no model and charges nothing, and S06 asks the user to try again later. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | SupabaseAuth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent | — | — | Pro plan with ample quota (not the cause) | — | — | — | — | Received | 10 admitted requests in the last 60 s | JWT valid |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code RATE_LIMITED to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | — | answer RATE_LIMITED; call no model and charge no quota; the quota tables are not read<br>*Interface: Not needed* | — | — |
| 5. Ask the user to try again later | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_rate_limited and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the message to try again later | Request state ErrorShown | — | GenError RateLimited | — | — | — | — | — | — | — | Rejected RATE_LIMITED | ai_usage.units unchanged | — |

###### 3.1.2.4.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_008

#### Sequence: LD_ScriptGeneration_UC_001_SQ_008 — Reject the 11th request within one minute   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_005)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=generate-script · P14=GenerationDb · P15=SupabaseAuth
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent; generate-script = Received; SupabaseAuth = JWT valid; GenerationDb = 10 admitted requests in the last 60 s; EntitlementRepository = Pro plan with ample quota (not the cause)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | Pro plan: allowed, remaining null (usage not read by F13) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | 10 admitted requests in the last 60 s: LIMITED; this request is not counted; Output: GenerationDb = ai_usage.units unchanged |
| 2.1.4.9.3.3 | generate-script | generate-script | answer RATE_LIMITED; call no model and charge no quota; the quota tables are not read (internal) | — | self |  | Output: generate-script = Rejected RATE_LIMITED |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | map the code RATE_LIMITED to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError RateLimited |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_rate_limited and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; error message shown; generate control usable after the message is dismissed; Output: AiGenScreen = S06 shows the message to try again later |

##### 3.1.2.4.6 Show the Sign-in Gate When a Guest Presses Create AI Script

###### 3.1.2.4.6.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_001_SC_EXCEPTION_006<br>
**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_009<br>
**Description:** A guest presses the generate control on S06; the ViewModel reads the sign-in state first, sends no request and reads no network flag or quota, and S06 hosts the sign-in gate above its content through `SignInGateDialog.host`. Trigger: Touch

| Step | AiGenScreen | SignInGateDialog | AiGenViewModel | AuthRepository | ReturnTargetStore |
| --- | --- | --- | --- | --- | --- |
| Input State | S06 displayed, tone selected | Not composed | Request state Idle | Guest mode, no Auth session | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — |
| 2. Check the account first | — | — | Read the sign-in state<br>*Interface: AuthRepository.authState* | Return the sign-in state<br>*Interface: AuthRepository.authState* | — |
| 3. Request the gate | — | — | guest: request the sign-in gate, keep the request state Idle, read no network flag and call no feature<br>*Interface: Not needed* | — | — |
| 4. Show the gate | 1. Receive showSignInGate = true<br>2. Remember the screen to return to<br>3. Host the sign-in gate above its own content and keep the way to S07 reachable<br>*Incoming Interface: AiGenViewModel.uiState*<br>*Outgoing Interface: ReturnTargetStore.remember*<br>*Outgoing Interface: SignInGateDialog.host* | Receive the request to host the gate above S06<br>*Interface: SignInGateDialog.host* | Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | Keep script_ai and the sessionId<br>*Interface: ReturnTargetStore.remember* |
| 5. Gate displayed | — | Show Cần đăng nhập để dùng tính năng này with the buttons Đăng nhập and Để sau<br>*Interface: Not needed* | — | — | — |
| 6. The guest chooses Để sau | 1. Receive onDismiss<br>2. Send GateDismissed<br>*Incoming Interface: GateCallback.onDismiss*<br>*Outgoing Interface: AiGenViewModel.onEvent* | Report that the gate was closed<br>*Interface: GateCallback.onDismiss* | Clear the gate request and stay Idle<br>*Interface: AiGenViewModel.onEvent* | — | — |
| 7. Or the guest signs in through Đăng nhập | 1. Receive onSignedIn<br>2. Send GateSignedIn<br>*Incoming Interface: GateCallback.onSignedIn*<br>*Outgoing Interface: AiGenViewModel.onEvent* | Report the successful sign-in<br>*Interface: GateCallback.onSignedIn* | Clear the gate request, keep the tone and send no request<br>*Interface: AiGenViewModel.onEvent* | — | — |
| → Output State | S06 without the gate after Để sau or after the sign-in; the way to S07 stays reachable | Gate closed by Để sau or by the sign-in | Request state Idle, gate cleared | — | Target script_ai of the session kept |

###### 3.1.2.4.6.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_001_SQ_009

#### Sequence: LD_ScriptGeneration_UC_001_SQ_009 — Show the sign-in gate when a guest presses Tạo kịch bản AI   (Scenario: LD_ScriptGeneration_UC_001_SC_EXCEPTION_006)
Participants: P1=User · P2=AiGenScreen · P3=SignInGateDialog · P4=AiGenViewModel · P5=AuthRepository · P6=ReturnTargetStore
Input States: AiGenScreen = S06 displayed, tone selected; AiGenViewModel = Request state Idle; AuthRepository = Guest mode, no Auth session; SignInGateDialog = Not composed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value Guest: no Auth session, no JWT |
| 2.1.2 | AiGenViewModel | AiGenViewModel | guest: request the sign-in gate, keep the request state Idle, read no network flag and call no feature (internal) | — | self |  | Output: AiGenViewModel = Idle, gate requested; A-F03-120, A-F03-133; no call to AiScriptGenerator, NetworkMonitor, EntitlementRepository or ScriptGenClient |
| 2.1.2.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; showSignInGate = true |
| 2.1.2.1.1 | AiGenScreen | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("script_ai", sessionId) kept before the gate opens (A-F03-202); Output: ReturnTargetStore = Target script_ai of the session kept |
| 2.1.2.1.2 | AiGenScreen | SignInGateDialog | SignInGateDialog.host(returnTarget, callback) | NavTarget, GateCallback → Unit | sync |  | returnTarget = NavTarget("script_ai", sessionId); AiGenScreen hosts the dialog above its own content, keeps the way to S07 reachable and calls no feature and no generate-script while it shows (A-SP-33, A-SP-60) |
| 3 | User | SignInGateDialog | choose Để sau, or Đăng nhập and finish the sign-in on S02 | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | — | — | — | — | — | alt [the user chooses Để sau or back] |  |
| 3.1.1 | SignInGateDialog | AiGenScreen | GateCallback.onDismiss() | — → Unit | async |  | Để sau or back; the user stays a guest; thread=Main |
| 3.1.1.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GateDismissed |
| 3.1.1.1.1 | AiGenViewModel | AiGenViewModel | clear the gate request and keep the request state Idle (internal) | — | self |  | Output: AiGenViewModel = Idle, gate cleared; AiGenScreen = S06 without the gate, the way to S07 stays reachable; SignInGateDialog = Gate closed |
| 3.1.2 | — | — | — | — | — | else [the user chooses Đăng nhập and the sign-in on S02 succeeds] |  |
| 3.1.3 | SignInGateDialog | AiGenScreen | GateCallback.onSignedIn(target) | NavTarget → Unit | async |  | F01 opened S02, the sign-in succeeded and the app is back on script_ai of this session; thread=Main |
| 3.1.3.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GateSignedIn(target) |
| 3.1.3.1.1 | AiGenViewModel | AiGenViewModel | clear the gate request, keep the chosen tone and send no request (internal) | — | self |  | A-F03-120, A-F03-202; Output: AiGenViewModel = Idle, gate cleared; AiGenScreen = S06 without the gate, the way to S07 stays reachable; SignInGateDialog = Gate closed |
| 3.1.4 | — | — | — | — | — | end |  |

---

### 3.1.3 ScriptGeneration – Validate Output and Retry Once

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_002<br>
**Description:** The SW shall validate the structured output of the model against the JSON schema of Appendix C and the required blocks of the session type, shall call the model once more when the first output is invalid, and shall return AI_SCHEMA_ERROR without deducting quota when the output of the retry is also invalid.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Accept Schema-Valid Output

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_001<br>
**Description:** The model output of an admitted sales request is valid at the first attempt: it passes the schema and the required-block check and goes to the dictionary filter after exactly one model call. Trigger: System

| Step | generate-script | ModelGateway | OutputValidator | DictionaryFilter | AiProvider |
| --- | --- | --- | --- | --- | --- |
| Input State | Admitted, model attempts 0 | Idle | Idle | Idle | Ready |
| 1. Call the model once | Start the model step<br>*Interface: Not needed* | — | — | — | — |
| Call the model | Call the model<br>*Interface: ModelGateway.complete* | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| 2. Validate the output | Validate the model output<br>*Interface: OutputValidator.validate* | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — |
| 3. Hand the accepted output to the filter | 1. Filter the validated output<br>2. keep the model attempts at 1 and continue with the filtered blocks<br>*Interface: DictionaryFilter.apply* | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — |
| → Output State | Validated, model attempts 1 | One call made | Output valid | Receives the accepted output | Called once |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_001

#### Sequence: LD_ScriptGeneration_UC_002_SQ_001 — Accept schema-valid output   (Scenario: LD_ScriptGeneration_UC_002_SC_MAIN_001)
Participants: P1=System · P2=generate-script · P3=ModelGateway · P4=OutputValidator · P5=DictionaryFilter · P6=AiProvider
Input States: generate-script = Admitted, model attempts 0; ModelGateway = Idle; OutputValidator = Idle; DictionaryFilter = Idle; AiProvider = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.11 only: JWT, rate limit, plan, quota, rules and prompt |
| 2 | System | generate-script | the admitted request of a sales session with 2 products enters the model step | — | async |  | Trigger: System; JWT, rate limit and quota were already checked |
| 2.1 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1; the prompt of the request; model name = AI_MODEL; Output: ModelGateway = One call made |
| 2.1.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109); Output: AiProvider = Called once |
| 2.2 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | 8 allowed block_type values; each sentence at most 200 characters (one has exactly 200); required blocks hook, body SP1, body SP2, urgency, outro; product_pin SP1 or SP2 on body; optional panic of string arrays: Valid; Output: OutputValidator = Output valid |
| 2.3 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | the accepted output is handed over; no second model call; Output: DictionaryFilter = Receives the accepted output |
| 2.4 | generate-script | generate-script | keep the model attempts at 1 and continue with the filtered blocks (internal) | — | self |  | Output: generate-script = Validated, attempts 1 |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Retry Once After an Invalid Output

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_002<br>
**Description:** The first output violates the schema or lacks a required block; the function calls the model once more with the same prompt, accepts the valid second output, charges one script once and returns the blocks. Trigger: System

| Step | generate-script | GenerationDb | ModelGateway | OutputValidator | DictionaryFilter | AiProvider |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Admitted, model attempts 1 | ai_usage.units = 0 this week | Idle | Idle | Idle | Ready |
| 1. First attempt | Start the model step<br>*Interface: Not needed* | — | — | — | — | — |
| Call the model | Call the model<br>*Interface: ModelGateway.complete* | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| 2. First output is invalid | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — |
| 3. Retry once | 1. take the one allowed retry: same prompt, no change of the request; the retry is not charged<br>2. Call the model<br>*Interface: ModelGateway.complete* | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| 4. Validate the second output | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — |
| 5. Filter and charge | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — |
| Charge the quota | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — |
| 6. Answer | answer the validated and filtered blocks<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Succeeded, model attempts 2 | ai_usage.units = 4 (1 turn, once, not twice) | Two calls made | Second output valid | Filtered blocks | Called twice |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_002

#### Sequence: LD_ScriptGeneration_UC_002_SQ_002 — Retry once after an invalid output   (Scenario: LD_ScriptGeneration_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=ModelGateway · P5=OutputValidator · P6=DictionaryFilter · P7=AiProvider
Input States: generate-script = Admitted, model attempts 1; ModelGateway = Idle; OutputValidator = Idle; DictionaryFilter = Idle; GenerationDb = ai_usage.units: 0 this week; AiProvider = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.11 only: JWT, rate limit, plan, quota, rules and prompt |
| 2 | System | generate-script | the admitted request enters the model step | — | async |  | Trigger: System; the quota and the prompt come from the admission step |
| 2.1 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 2.1.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.2 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | Invalid: a sentence of 201 characters, or text that is not JSON, or a block_type outside the 8 values, or a missing required block |
| 2.3 | generate-script | generate-script | take the one allowed retry: same prompt, no change of the request; the retry is not charged (internal) | — | self |  | A-F03-121 |
| 2.4 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 2 with the same prompt; Output: ModelGateway = Two calls made |
| 2.4.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109); Output: AiProvider = Called twice |
| 2.5 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | second output Valid: same checks as the first; Output: OutputValidator = Second output valid |
| 2.6 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | validated blocks go to the filter; Output: DictionaryFilter = Filtered blocks |
| 2.7 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | one script charged once for the request: used + 4 <= 12; the retry adds nothing; Output: GenerationDb = ai_usage.units = 4 (1 turn, once, not twice) |
| 2.8 | generate-script | generate-script | answer the validated and filtered blocks (internal) | — | self |  | Output: generate-script = Succeeded, attempts 2 |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

##### 3.1.3.4.1 Return AI_SCHEMA_ERROR When the Retry Also Fails

###### 3.1.3.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_003<br>
**Description:** Both model outputs violate the schema; the function answers AI_SCHEMA_ERROR with no text and no charge, and S06 says that no valid script could be produced and that no quota was used. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent | — | — | — | — | — | — | — | Admitted, model attempts 2 at the end | ai_usage.units unchanged | — | — | Two calls | Both outputs invalid | — | — | — | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| First output is invalid | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — |
| Retry once | — | — | — | — | — | — | — | — | — | — | — | 1. take the one allowed retry with the same prompt<br>2. Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Second output is invalid | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code AI_SCHEMA_ERROR to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | — | answer AI_SCHEMA_ERROR with no script text; no charge: chargeUsage is not called<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Show that no valid script was produced | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_schema and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows that no valid script could be produced and that no quota was used | Request state ErrorShown | — | GenError SchemaError | — | — | — | — | — | — | — | Rejected AI_SCHEMA_ERROR, model attempts 2 | ai_usage.units unchanged | — | — | — | — | — | — | — | — |

###### 3.1.3.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_002_SQ_003

#### Sequence: LD_ScriptGeneration_UC_002_SQ_003 — Return AI_SCHEMA_ERROR when the retry also fails   (Scenario: LD_ScriptGeneration_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=generate-script · P14=GenerationDb · P15=DictServerDb · P16=PromptBuilder · P17=ModelGateway · P18=OutputValidator · P19=RuleResolver · P20=QuotaPolicy · P21=SupabaseAuth · P22=AiProvider
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent; generate-script = Admitted, model attempts 2 at the end; ModelGateway = Two calls; OutputValidator = Both outputs invalid; GenerationDb = ai_usage.units unchanged
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 4 units before the request; Output: GenerationDb = ai_usage.units unchanged |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; admitted |
| 2.1.4.9.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.1.4.9.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.1.4.9.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of the session and the mandatory phrases |
| 2.1.4.9.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | system prompt of app_config with the mandatory phrases, 6 prohibitions, session type, tone, platform, JSON only |
| 2.1.4.9.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 2.1.4.9.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.1.4.9.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | not JSON, or a block_type outside the 8 values, or a sentence of 201 characters |
| 2.1.4.9.3.14 | generate-script | generate-script | take the one allowed retry with the same prompt (internal) | — | self |  | A-F03-121 |
| 2.1.4.9.3.15 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 2 with the same prompt |
| 2.1.4.9.3.15.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 2.1.4.9.3.16 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | a required block is missing, or the same kind of violation again |
| 2.1.4.9.3.17 | generate-script | generate-script | answer AI_SCHEMA_ERROR with no script text; no charge: chargeUsage is not called (internal) | — | self |  | Output: generate-script = Rejected AI_SCHEMA_ERROR |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | map the code AI_SCHEMA_ERROR to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError SchemaError |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_schema and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; error message shown; generate control usable after the message is dismissed; Output: AiGenScreen = S06 shows that no valid script could be produced and that no quota was used |

---

### 3.1.4 ScriptGeneration – Instruct the Model With Compliance Rules

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_003<br>
**Description:** The SW shall build every model request so that the prompt requires the mandatory phrases of the session, forbids the non-compliant content listed in Appendix C, asks for JSON output only and calls the model configured on the server.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Require Mandatory Phrase and Forbid Non-Compliant Content

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_003_SQ_001<br>
**Description:** For a sales session with a TPBVSK product the function reads AI_MODEL and the prompt text, resolves the mandatory phrases and builds one prompt with the phrase, the six prohibitions, the session facts and the JSON-only instruction before it calls the model. Trigger: System

| Step | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | RuleResolver | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Admitted, model attempts 0 | AI_MODEL set (SRS app_config.ai_model); prompt text with version | Published dictionary with the TPBVSK mandatory phrase | Idle | Idle | Idle | Ready |
| 1. Read AI_MODEL and the prompt text | 1. Start the model step<br>2. Read the AI configuration<br>*Interface: GenerationDb.aiConfig* | Return the limits in units and the prompt text<br>*Interface: GenerationDb.aiConfig* | — | — | — | — | — |
| 2. Resolve the mandatory phrases | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — |
| 3. Build the prompt | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — |
| 4. Call the model named by AI_MODEL | 1. Call the model<br>2. count the model attempt: attempts = 1<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| → Output State | Model call made, model attempts 1 | — | — | Prompt with 1 instruction per mandatory phrase, 6 prohibitions, session type, tone and platform, JSON only | Called with model = AI_MODEL | Rules and mandatory phrases of the session | Receives the structured-output request with the schema of Appendix C |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_003_SQ_001

#### Sequence: LD_ScriptGeneration_UC_003_SQ_001 — Require the mandatory phrase and forbid non-compliant content   (Scenario: LD_ScriptGeneration_UC_003_SC_MAIN_001)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=DictServerDb · P5=PromptBuilder · P6=ModelGateway · P7=RuleResolver · P8=AiProvider
Input States: generate-script = Admitted, model attempts 0; GenerationDb = AI_MODEL set (SRS app_config.ai_model), prompt text with version; DictServerDb = Published dictionary with the TPBVSK mandatory phrase; RuleResolver = Idle; PromptBuilder = Idle; ModelGateway = Idle; AiProvider = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.7 only: JWT, rate limit, plan and quota |
| 2 | System | generate-script | the admitted sales request with a TPBVSK product reaches the model step | — | async |  | Trigger: System; session_type sales, platform tiktok, tone chosen on S06 |
| 2.1 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and its version, model name from AI_MODEL (prompt is data, not code) |
| 2.2 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 2.3 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 2.4 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | mandatory phrases of the session include the TPBVSK phrase of BR-008 verbatim, as the effective rules; Output: RuleResolver = Rules and mandatory phrases of the session |
| 2.5 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | 1 instruction per effective mandatory phrase with the phrase verbatim; the 6 prohibitions: absolute claims, treatment or cure claims, result time frames, competitor comparisons, off-platform redirection, invented reviews or figures; session type, tone and platform; JSON only; Output: PromptBuilder = Prompt with 1 instruction per mandatory phrase, 6 prohibitions, session type, tone and platform, JSON only |
| 2.6 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1; model = AI_MODEL; structured output with the JSON schema of Appendix C; Output: ModelGateway = Called with model = AI_MODEL |
| 2.6.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109); Output: AiProvider = Receives the structured-output request with the schema of Appendix C |
| 2.7 | generate-script | generate-script | count the model attempt: attempts = 1 (internal) | — | self |  | Output: generate-script = Model called, attempts 1 |

#### 3.1.4.2 Alternate Scenario

*None defined.*

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 ScriptGeneration – Filter Generated Script

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_004<br>
**Description:** The SW shall run the dictionary filter of the server over every sentence of the generated script with the same normalization and matching engine as the on-device matcher, shall replace each severity 3 phrase with its suggested replacement and shall flag the block with auto_replaced.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Replace Severity 3 Phrases and Flag the Block

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_001<br>
**Description:** The filter replaces the severity 3 phrase in a body sentence, also when it is written without diacritics, flags that block with auto_replaced, leaves the severity 2 phrase and filters the panic strings the same way. Trigger: System

| Step | generate-script | DictionaryFilter |
| --- | --- | --- |
| Input State | Validated, model attempts 1 | Idle, loaded rules: trị dứt điểm severity 3 replaced by hỗ trợ cải thiện, tốt nhất severity 2 |
| 1. Filter the validated output | Start the filter step<br>*Interface: Not needed* | — |
| Filter the output | Filter the validated output<br>*Interface: DictionaryFilter.apply* | 1. Replace severity 3 phrases and flag blocks<br>2. normalize each sentence without diacritics and match the entries of the effective rules (the same behaviour contract as BR-006)<br>3. replace each severity 3 match with its replacement hỗ trợ cải thiện and set auto_replaced on the body block only<br>4. leave the severity 2 phrase tốt nhất unchanged and set no flag on the urgency block<br>5. apply the same replacement to every string of the panic object; a panic string carries no flag<br>*Interface: DictionaryFilter.apply* |
| 2. Keep the filtered blocks | keep the filtered blocks for the answer<br>*Interface: Not needed* | — |
| → Output State | Filtered | Body block of SP1 with hỗ trợ cải thiện twice and the flag; urgency block unchanged and without the flag; panic string replaced |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_001

#### Sequence: LD_ScriptGeneration_UC_004_SQ_001 — Replace severity 3 phrases and flag the block   (Scenario: LD_ScriptGeneration_UC_004_SC_MAIN_001)
Participants: P1=System · P2=generate-script · P3=DictionaryFilter
Input States: generate-script = Validated, model attempts 1; DictionaryFilter = Idle, loaded rules: trị dứt điểm severity 3 replaced by hỗ trợ cải thiện, tốt nhất severity 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.13 only: admission, rules, prompt, model call and validation |
| 2 | System | generate-script | the schema-valid output with a severity 3 phrase, a severity 2 phrase and a panic string reaches the filter step | — | async |  | Trigger: System; the effective rules were resolved before the prompt |
| 2.1 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | body of SP1: two sentences with trị dứt điểm, one written tri dut diem; urgency: Đây là lựa chọn tốt nhất cho bạn; panic: one string with trị dứt điểm |
| 2.1.1 | DictionaryFilter | DictionaryFilter | normalize each sentence without diacritics and match the entries of the effective rules (the same behaviour contract as BR-006) (internal) | — | self |  | A-F03-111 |
| 2.1.2 | DictionaryFilter | DictionaryFilter | replace each severity 3 match with its replacement hỗ trợ cải thiện and set auto_replaced on the body block only (internal) | — | self |  |  |
| 2.1.3 | DictionaryFilter | DictionaryFilter | leave the severity 2 phrase tốt nhất unchanged and set no flag on the urgency block (internal) | — | self |  |  |
| 2.1.4 | DictionaryFilter | DictionaryFilter | apply the same replacement to every string of the panic object; a panic string carries no flag (internal) | — | self |  | Output: DictionaryFilter = Body block of SP1 with hỗ trợ cải thiện twice and the flag, urgency block unchanged and without the flag, panic string replaced |
| 2.2 | generate-script | generate-script | keep the filtered blocks for the answer (internal) | — | self |  | Output: generate-script = Filtered |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Leave an Allowlisted Phrase Unchanged

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_002<br>
**Description:** A sentence with the allowlist context không cam kết 100% stays unchanged, while a sentence with cam kết 100% alone is replaced and only its block is flagged. Trigger: System

| Step | generate-script | DictionaryFilter |
| --- | --- | --- |
| Input State | Validated | Idle, loaded rules: cam kết 100% severity 3 with replacement nhiều khách phản hồi tích cực, allowlist context không cam kết 100% |
| 1. Filter the validated output | Start the filter step<br>*Interface: Not needed* | — |
| Filter the output | Filter the validated output<br>*Interface: DictionaryFilter.apply* | 1. Replace severity 3 phrases and flag blocks<br>2. find the match cam kết 100% in the outro sentence and see that the allowlist context không cam kết 100% covers it: skip the replacement<br>3. replace cam kết 100% in the body sentence with nhiều khách phản hồi tích cực and flag only the body block<br>*Interface: DictionaryFilter.apply* |
| 2. Keep the filtered blocks | keep the filtered blocks for the answer<br>*Interface: Not needed* | — |
| → Output State | Filtered | Outro sentence unchanged and no flag; body sentence Shop nhiều khách phản hồi tích cực hài lòng and flag auto_replaced |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_002

#### Sequence: LD_ScriptGeneration_UC_004_SQ_002 — Leave an allowlisted phrase unchanged   (Scenario: LD_ScriptGeneration_UC_004_SC_ALTERNATE_001)
Participants: P1=System · P2=generate-script · P3=DictionaryFilter
Input States: generate-script = Validated; DictionaryFilter = Idle, loaded rules: cam kết 100% severity 3 with replacement nhiều khách phản hồi tích cực, allowlist context không cam kết 100%
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.13 only: admission, rules, prompt, model call and validation |
| 2 | System | generate-script | the schema-valid output with an allowlisted phrase and a plain severity 3 phrase reaches the filter step | — | async |  | Trigger: System |
| 2.1 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | outro: Chúng tôi không cam kết 100% kết quả giống nhau cho mọi người; body of SP1: Shop cam kết 100% hài lòng |
| 2.1.1 | DictionaryFilter | DictionaryFilter | find the match cam kết 100% in the outro sentence and see that the allowlist context không cam kết 100% covers it: skip the replacement (internal) | — | self |  | BR-007; A-F03-111 |
| 2.1.2 | DictionaryFilter | DictionaryFilter | replace cam kết 100% in the body sentence with nhiều khách phản hồi tích cực and flag only the body block (internal) | — | self |  | Output: DictionaryFilter = Outro sentence unchanged and no flag, body sentence Shop nhiều khách phản hồi tích cực hài lòng and flag auto_replaced |
| 2.2 | generate-script | generate-script | keep the filtered blocks for the answer (internal) | — | self |  | Output: generate-script = Filtered |

##### 3.1.5.2.2 Do Not Insert a Missing Mandatory Phrase on the Server

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_004_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_003<br>
**Description:** The output of a TPBVSK session lacks the mandatory phrase; the server adds nothing, treats the result as valid, charges one script and leaves the detection to the on-device pre-check. Trigger: System

| Step | generate-script | GenerationDb | DictionaryFilter |
| --- | --- | --- | --- |
| Input State | Validated, session with a TPBVSK product | ai_usage.units = 0 this week | Idle |
| 1. Filter the validated output | Start the filter step<br>*Interface: Not needed* | — | — |
| Filter the output | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* |
| Charge the quota | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 3. Answer without an inserted sentence | answer the 12 sentences unchanged as a valid result; the missing phrase is for the pre-check of the device (FR-PRE-003) to find<br>*Interface: Not needed* | — | — |
| → Output State | Succeeded with 12 sentences, 0 added | ai_usage.units = 4 (1 turn) | Blocks returned unchanged: 12 sentences |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_004_SQ_003

#### Sequence: LD_ScriptGeneration_UC_004_SQ_003 — Do not insert a missing mandatory phrase on the server   (Scenario: LD_ScriptGeneration_UC_004_SC_ALTERNATE_002)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=DictionaryFilter
Input States: generate-script = Validated, session with a TPBVSK product; DictionaryFilter = Idle; GenerationDb = ai_usage.units: 0 this week
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.13 only: admission, rules, prompt, model call and validation |
| 2 | System | generate-script | the schema-valid output of 5 blocks with 12 sentences and no mandatory phrase reaches the filter step | — | async |  | Trigger: System; none of the sentences holds the TPBVSK phrase |
| 2.1 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 match; the filter inserts no sentence and raises no error (A-F03-111); Output: DictionaryFilter = Blocks returned unchanged: 12 sentences |
| 2.2 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | a valid result: one script charged: used + 4 <= 12; Output: GenerationDb = ai_usage.units = 4 (1 turn) |
| 2.3 | generate-script | generate-script | answer the 12 sentences unchanged as a valid result; the missing phrase is for the pre-check of the device (FR-PRE-003) to find (internal) | — | self |  | Output: generate-script = Succeeded, 12 sentences, 0 added |

#### 3.1.5.3 Edge Scenario

*None defined.*

#### 3.1.5.4 Exception Scenario

*None defined.*

---

### 3.1.6 ScriptGeneration – Enforce AI Quota

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_005<br>
**Description:** The SW shall admit a generation request only when the remaining AI quota of the user covers its cost, shall write the usage atomically when a valid result is returned (the SRS names usage_quotas; here the server table ai_usage, column units, A-F03-207) and shall start a new quota period at the reset time of the plan.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Deduct One Script From the Free Weekly Quota

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_005_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_001<br>
**Description:** For a Free user the period of the request is the current week; after a valid script the function writes ai_usage.units from 0 to 4 (one turn) in one atomic statement and returns the script. Trigger: System

| Step | generate-script | GenerationDb | QuotaPolicy |
| --- | --- | --- | --- |
| Input State | Valid script produced for an admitted request | Row of the current week: ai_usage.units = 0 (limit 12 units per week) | Idle |
| 1. Fix the period | 1. Start the charge step<br>2. Read the plan of the user<br>3. Get the quota period of the request time<br>*Interface: GenerationDb.planOf*<br>*Interface: QuotaPolicy.periodOf* | Return Free or Pro from the subscription row<br>*Interface: GenerationDb.planOf* | Compute the week or month in UTC+7<br>*Interface: QuotaPolicy.periodOf* |
| 2. Charge one script atomically | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 3. Return the script | return the script to the client with the model name and the blocks<br>*Interface: Not needed* | — | — |
| → Output State | Succeeded | Row of the current week: ai_usage.units = 4 (1 turn) | Period = this week, Monday 00:00 UTC+7 |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_001

#### Sequence: LD_ScriptGeneration_UC_005_SQ_001 — Deduct one script from the Free weekly quota   (Scenario: LD_ScriptGeneration_UC_005_SC_MAIN_001)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=QuotaPolicy
Input States: generate-script = Valid script produced for an admitted request; QuotaPolicy = Idle; GenerationDb = Row of the current week: ai_usage.units: 0 (limit 12 units per week)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.14 only: all server steps before the charge |
| 2 | System | generate-script | a valid, filtered script of a Free user is ready to be charged | — | async |  | Trigger: System; the request time fixed the period when the function received the request |
| 2.1 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE: no active subscription row |
| 2.2 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | Free: the week that starts at 00:00 on Monday, UTC+7; Output: QuotaPolicy = Period = this week, Monday 00:00 UTC+7 |
| 2.3 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic upsert on (user, week): used 0 + 4 units <= 12: charged, one row of the week now holds 4 units (1 script); thread=Dispatchers.IO; Output: GenerationDb = Row of the current week: ai_usage.units = 4 (1 turn) |
| 2.4 | generate-script | generate-script | return the script to the client with the model name and the blocks (internal) | — | self |  | Output: generate-script = Succeeded |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Deduct One Script From the Pro Monthly Quota

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_005_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_002<br>
**Description:** For a Pro user with an active subscription the period is the calendar month in UTC+7; the same atomic statement raises ai_usage.units from 160 to 164 against the limit of 400 (turn 41 of 100). Trigger: System

| Step | generate-script | GenerationDb | QuotaPolicy |
| --- | --- | --- | --- |
| Input State | Valid script produced for an admitted request | Subscription active with expires_at in the future; month row: ai_usage.units = 160 (limit 400 units, 40 of 100 turns) | Idle |
| 1. Fix the period | 1. Start the charge step<br>2. Read the plan of the user<br>3. Get the quota period of the request time<br>*Interface: GenerationDb.planOf*<br>*Interface: QuotaPolicy.periodOf* | Return Free or Pro from the subscription row<br>*Interface: GenerationDb.planOf* | Compute the week or month in UTC+7<br>*Interface: QuotaPolicy.periodOf* |
| 2. Charge one script atomically | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 3. Return the script | return the script to the client<br>*Interface: Not needed* | — | — |
| → Output State | Succeeded | Month row: ai_usage.units = 164 (41 turns) | Period = this calendar month, day 1 00:00 UTC+7 |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_002

#### Sequence: LD_ScriptGeneration_UC_005_SQ_002 — Deduct one script from the Pro monthly quota   (Scenario: LD_ScriptGeneration_UC_005_SC_ALTERNATE_001)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=QuotaPolicy
Input States: generate-script = Valid script produced for an admitted request; QuotaPolicy = Idle; GenerationDb = Subscription active with expires_at in the future, month row: ai_usage.units: 160 (limit 400 units, 40 of 100 turns)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.14 only: all server steps before the charge |
| 2 | System | generate-script | a valid, filtered script of a Pro user is ready to be charged | — | async |  | Trigger: System |
| 2.1 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | PRO: subscription status active and expires_at in the future |
| 2.2 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | Pro (month or year plan): the calendar month in UTC+7, period_start = 00:00 on day 1; Output: QuotaPolicy = Period = this calendar month, day 1 00:00 UTC+7 |
| 2.3 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic upsert on (user, month): used 160 + 4 units <= 400: charged, the row now holds 164 units (41 scripts); thread=Dispatchers.IO; Output: GenerationDb = Month row: ai_usage.units = 164 (41 turns) |
| 2.4 | generate-script | generate-script | return the script to the client (internal) | — | self |  | Output: generate-script = Succeeded |

#### 3.1.6.3 Edge Scenario

##### 3.1.6.3.1 Start a New Free Week at 00:00 Monday Vietnam Time

###### 3.1.6.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_005_SC_EDGE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_003<br>
**Description:** A request at 23:59:59 on Sunday still belongs to the ended week and finds it used up; a request at 00:00:00 on Monday belongs to a new week with no usage and is charged there, leaving the ended week unchanged. Trigger: System

| Step | generate-script | GenerationDb | QuotaPolicy |
| --- | --- | --- | --- |
| Input State | Two requests of a Free user | Ended week: ai_usage.units = 12 (limit 12); no row for the new week | Idle |
| 1. Request before the week ends | 1. Start the quota check<br>2. Read the plan of the user<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>6. answer QUOTA_EXCEEDED; no model call<br>*Interface: GenerationDb.planOf*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.usageOf* | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* |
| 2. Request when the new week starts | 1. Start the quota check<br>2. Read the plan of the user<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.usageOf* | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* |
| 3. Charge the new week | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 4. Return the script | return the script to the client<br>*Interface: Not needed* | — | — |
| → Output State | First request rejected QUOTA_EXCEEDED, second succeeded | New row for the new week with ai_usage.units = 4 (1 turn); ended week unchanged at 3 | Old week, then the new week with period_start Monday 00:00 UTC+7 |

###### 3.1.6.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_003

#### Sequence: LD_ScriptGeneration_UC_005_SQ_003 — Start a new Free week at 00:00 Monday Vietnam time   (Scenario: LD_ScriptGeneration_UC_005_SC_EDGE_001)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=QuotaPolicy
Input States: generate-script = Two requests of a Free user; QuotaPolicy = Idle; GenerationDb = Ended week: ai_usage.units: 12 (limit 12), no row for the new week
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.2 only: JWT and rate limit of each request |
| 2 | System | generate-script | request received at 23:59:59 Sunday UTC+7 (16:59:59 UTC) from a Free user who used 3 scripts this week | — | async |  | Trigger: System; the time of receipt fixes the period |
| 2.1 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE |
| 2.2 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | 16:59:59 UTC is still the old week |
| 2.3 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 12 units (3 scripts) in the old week |
| 2.4 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; 12 + 4 > 12: refused |
| 2.5 | generate-script | generate-script | answer QUOTA_EXCEEDED; no model call (internal) | — | self |  | A-F03-113 |
| 3 | System | generate-script | request received at 00:00:00 Monday UTC+7 (17:00:00 Sunday UTC) from the same user | — | async |  | Trigger: System; the period boundary is inclusive for the new week |
| 3.1 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE |
| 3.2 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | 17:00:00 UTC is Monday 00:00:00 UTC+7: a new week with period_start Monday 00:00 |
| 3.3 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 0 units: no row for the new week yet |
| 3.4 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; 0 + 4 <= 12: admitted; Output: QuotaPolicy = Old week, then the new week with period_start Monday 00:00 UTC+7 |
| 3.5 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | after the valid script: insert the row of the new week with 4 units (1 script); the row of the ended week is not touched; Output: GenerationDb = New row for the new week with ai_usage.units = 4 (1 turn), ended week unchanged at 3 |
| 3.6 | generate-script | generate-script | return the script to the client (internal) | — | self |  | Output: generate-script = Succeeded |

##### 3.1.6.3.2 Admit Only One of Two Simultaneous Requests With One Script Left

###### 3.1.6.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_005_SC_EDGE_002<br>
**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_004<br>
**Description:** Two requests of the same Free user arrive in the same second while 1 script is left; both pass the early check, but the conditional atomic charge accepts only the first and the second gets QUOTA_EXCEEDED. Trigger: System

| Step | generate-script | GenerationDb | QuotaPolicy |
| --- | --- | --- | --- |
| Input State | Two requests received in the same second | Week row: ai_usage.units = 8 (2 turns, limit 12) | Idle |
| 1. Request A reaches the charge | 1. Start request A<br>2. Read the usage of the period<br>3. Decide whether the quota covers the cost<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | Return the used units of the period<br>*Interface: GenerationDb.usageOf* | Compare used plus cost with the limit<br>*Interface: QuotaPolicy.verdict* |
| 2. Charge request A | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 3. Return the script of A | return the script of request A<br>*Interface: Not needed* | — | — |
| 4. Request B reaches the charge | 1. Start request B<br>2. Read the usage of the period<br>3. Decide whether the quota covers the cost<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | Return the used units of the period<br>*Interface: GenerationDb.usageOf* | Compare used plus cost with the limit<br>*Interface: QuotaPolicy.verdict* |
| 5. Charge request B | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — |
| 6. Answer request B | discard the produced text and answer QUOTA_EXCEEDED with the error code only; the used units stay at 12<br>*Interface: Not needed* | — | — |
| → Output State | One request Succeeded, one Rejected QUOTA_EXCEEDED | Week row: ai_usage.units = 12 (3 turns), not 16 | — |

###### 3.1.6.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_004

#### Sequence: LD_ScriptGeneration_UC_005_SQ_004 — Admit only one of two simultaneous requests with one script left   (Scenario: LD_ScriptGeneration_UC_005_SC_EDGE_002)
Participants: P1=System · P2=generate-script · P3=GenerationDb · P4=QuotaPolicy
Input States: generate-script = Two requests received in the same second; QuotaPolicy = Idle; GenerationDb = Week row: ai_usage.units: 8 (2 turns, limit 12)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Rows 2.1.4.9.3.1 to 2.1.4.9.3.14 only: all server steps of each request before the charge |
| 2 | System | generate-script | request A of a Free user reaches the charge step with a valid script | — | async |  | Trigger: System; request A and request B arrive within the same second |
| 2.1 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 8 units (2 scripts) read at the early check |
| 2.2 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; 8 + 4 <= 12: admitted |
| 2.3 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | conditional atomic update: 8 + 4 <= 12 holds: Charged, the row now holds 12 units |
| 2.4 | generate-script | generate-script | return the script of request A (internal) | — | self |  | Output: generate-script = Succeeded (request A) |
| 3 | System | generate-script | request B of the same user reaches the charge step with a valid script | — | async |  | Trigger: System; B read the usage before A was charged |
| 3.1 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 8 units read at the early check, before A was charged |
| 3.2 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT; 8 + 4 <= 12: admitted on the stale value |
| 3.3 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | conditional atomic update: 12 + 4 > 12: Refused, nothing is written; Output: GenerationDb = Week row: ai_usage.units = 12 (3 turns), not 16 |
| 3.4 | generate-script | generate-script | discard the produced text and answer QUOTA_EXCEEDED with the error code only; the used units stay at 12 (internal) | — | self |  | Output: generate-script = Rejected QUOTA_EXCEEDED (request B); A-F03-122 |

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Reject When the Remaining Quota Is Below the Cost

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_005_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_005<br>
**Description:** The remaining quota of the period is below the cost of one script; the function answers QUOTA_EXCEEDED before any model call, and S06 says that the AI quota of the current period is used up while the manual and template editing stays reachable. Trigger: System

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | SessionRepository | ProductRepository | EntitlementRepository | AuthRepository | NetworkMonitor | AppDispatchers | AppStartGate | generate-script | GenerationDb | QuotaPolicy | SupabaseAuth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 waiting for the result | Request state Generating | Waiting | Request sent | — | — | Usage unknown to the client: allowed | — | — | — | — | Received | Free used 12 units, or Free used 11 units, or Pro used 400 units | — | — |
| 1. Press the control | 1. Receive the press<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — |
| 3. Prepare the request | — | Ask for one generated and stored script<br>*Interface: AiScriptGenerator.generate* | 1. Receive the generation request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Wait until the account and plan values are loaded<br>6. Read the owner id of the account<br>7. Ask whether another script may be saved<br>8. Ask whether an AI script may be requested<br>9. build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript<br>*Incoming Interface: AiScriptGenerator.generate*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: EntitlementRepository.canGenerateAi* | — | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | 1. Decide the Free save limit<br>2. Decide from the plan and the known usage<br>*Interface: EntitlementRepository.canSaveScript*<br>*Interface: EntitlementRepository.canGenerateAi* | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | Return when the values are loaded<br>*Interface: AppStartGate.await* | — | — | — | — |
| 4. Send the request | — | — | Send the generation request<br>*Interface: ScriptGenClient.generate* | 1. Receive the generation request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.generate*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code QUOTA_EXCEEDED to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | — | answer QUOTA_EXCEEDED; call no model, charge nothing and write no usage row<br>*Interface: Not needed* | — | — | — |
| 5. Tell the user that the quota is used up | Render the out-of-quota dialog with Nâng cấp and Đóng<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_quota and the dialog QUOTA_USED_UP, keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. The user chooses Nâng cấp | 1. Send UpgradeClicked<br>2. Open S13 on the Navigate effect<br>*Outgoing Interface: AiGenViewModel.onEvent*<br>*Incoming Interface: AiGenViewModel.effects* | Emit Navigate(plan)<br>*Incoming Interface: AiGenViewModel.onEvent*<br>*Outgoing Interface: AiGenViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Or the user chooses Đóng | Send ErrorDismissed<br>*Interface: AiGenViewModel.onEvent* | Close the dialog and set the request state to Idle<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the out-of-quota dialog with Nâng cấp and Đóng; the way to S07 stays reachable | ErrorShown with the dialog, then Idle after the choice | — | GenError QuotaExceeded | — | — | — | — | — | — | — | Rejected QUOTA_EXCEEDED | ai_usage.units unchanged in each case | — | — |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_005_SQ_005

#### Sequence: LD_ScriptGeneration_UC_005_SQ_005 — Reject when the remaining quota is below the cost   (Scenario: LD_ScriptGeneration_UC_005_SC_EXCEPTION_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=SessionRepository · P7=ProductRepository · P8=EntitlementRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=AppStartGate · P13=generate-script · P14=GenerationDb · P15=QuotaPolicy · P16=SupabaseAuth
Input States: AiGenScreen = S06 waiting for the result; AiGenViewModel = Request state Generating; AiScriptGenerator = Waiting; ScriptGenClient = Request sent; generate-script = Received; EntitlementRepository = Usage unknown to the client: allowed; GenerationDb = Free used 12 units, or Free used 11 units, or Pro used 400 units
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | User | AiGenScreen | press "Tạo kịch bản AI" on S06 | — | async |  | Trigger: Touch; S06; thread=Main |
| 2.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | GenerateClicked; thread=Main |
| 2.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 2.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 2.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.generate(sessionId, tone) | String, String → Result<GenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 2.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session (A-F03-200) |
| 2.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 2.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | SP1 and SP2 with pin codes, USPs, prices, gift and deal quantity |
| 2.1.4.4 | AiScriptGenerator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the app start has loaded the account and plan values (A-SP-51) |
| 2.1.4.5 | AiScriptGenerator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value userId |
| 2.1.4.6 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed: fewer than 3 saved scripts, or Pro |
| 2.1.4.7 | AiScriptGenerator | EntitlementRepository | EntitlementRepository.canGenerateAi() | — → QuotaDecision | sync |  | usage not known to F13: allowed, remaining null (server decides) |
| 2.1.4.8 | AiScriptGenerator | AiScriptGenerator | build the GenRequest with the four data items only: session, products, tone and session type; no audio and no transcript (internal) | — | self |  | A-F03-104 |
| 2.1.4.9 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.generate(request) | GenRequest → Result<GeneratedScript> | sync |  | main-safe; the call is cancelled after 60 s |
| 2.1.4.9.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 2.1.4.9.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.1.4.9.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type; thread=Dispatchers.IO |
| 2.1.4.9.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 2.1.4.9.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 2.1.4.9.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE or PRO (three data cases) |
| 2.1.4.9.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 2.1.4.9.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | current week for Free, current month for Pro |
| 2.1.4.9.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 12 units (Free, 3 scripts), or 11 units (Free, 2.75 scripts), or 400 units (Pro, 100 scripts); Output: GenerationDb = ai_usage.units unchanged in each case |
| 2.1.4.9.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind SCRIPT, cost 4 units: used + 4 > limit in each case: refused |
| 2.1.4.9.3.8 | generate-script | generate-script | answer QUOTA_EXCEEDED; call no model, charge nothing and write no usage row (internal) | — | self |  | Output: generate-script = Rejected QUOTA_EXCEEDED; the AI provider is not called |
| 2.1.4.9.4 | ScriptGenClient | ScriptGenClient | map the code QUOTA_EXCEEDED to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError QuotaExceeded |
| 2.1.4.10 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 2.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_quota, open the dialog QUOTA_USED_UP and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 2.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; out-of-quota dialog shown with Nâng cấp and Đóng; Output: AiGenScreen = S06 shows the out-of-quota dialog with Nâng cấp and Đóng, the way to S07 stays reachable |
| 3 | User | AiGenScreen | choose Nâng cấp or Đóng in the out-of-quota dialog | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | — | — | — | — | — | alt [Nâng cấp] |  |
| 3.1.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | UpgradeClicked |
| 3.1.1.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.effects() | — → Flow<AiGenUiEffect> | async |  | Navigate("plan", null) opens S13; never during LIVE (A-SP-53); thread=Main; Output: AiGenViewModel = Navigate(plan) emitted |
| 3.1.2 | — | — | — | — | — | else [Đóng or back] |  |
| 3.1.3 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | ErrorDismissed |
| 3.1.3.1 | AiGenViewModel | AiGenViewModel | close the dialog and set the request state to Idle (internal) | — | self |  | Output: AiGenViewModel = Idle, dialog closed |
| 3.1.4 | — | — | — | — | — | end |  |

---

### 3.1.7 ScriptGeneration – Regenerate One Block

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptGeneration_UC_006<br>
**Description:** The SW shall regenerate a single block of the AI script through the Edge Function, shall replace only that block, and shall charge 0.25 of a script to the AI quota of the user.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Regenerate One Block and Charge 0.25

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_006_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_001<br>
**Description:** The user regenerates the body block of SP1: one request with the selector goes to generate-script, 0.25 script is charged, and only that block is replaced and shown in its place. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptEditor | PreCheckService | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | AuthRepository | NetworkMonitor | AppDispatchers | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | DictionaryFilter | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 shows the AI script with 5 blocks | Request state Shown | Idle | — | Idle | — | Script with source ai and 5 blocks | — | — | SignedIn(userId) | Online | — | Idle | Free used 4 units (1.0 script) this week | — | — | — | — | — | — | — | — | — |
| 1. Choose to regenerate the body block of SP1 | 1. Receive the choice<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request for one block | — | Ask for one regenerated block<br>*Interface: AiScriptGenerator.regenerateBlock* | 1. Receive the regeneration request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Read the stored blocks of the script<br>6. build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25<br>*Incoming Interface: AiScriptGenerator.regenerateBlock*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: ScriptRepository.blocks* | — | — | — | Return the blocks<br>*Interface: ScriptRepository.blocks* | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | — | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the regeneration request<br>*Interface: ScriptGenClient.regenerateBlock* | — | — | 1. Receive the regeneration request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.regenerateBlock*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Validate the output | — | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — | — |
| Filter the output | — | — | — | — | — | — | — | — | — | — | — | — | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — | — | — | — |
| Charge the quota | — | — | take the sentences of the block as the new text, one sentence per line<br>*Interface: Not needed* | — | — | read the JSON answer into one GeneratedBlock<br>*Interface: Not needed* | — | — | — | — | — | — | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — | — | — | — | — | — |
| 5. Replace only this block | — | Receive the script with the new block<br>*Interface: ScriptRepository.observeScript* | Store the new text of one block<br>*Interface: ScriptEditor.saveBlock* | 1. Receive the block text<br>2. Update the text of one block<br>*Incoming Interface: ScriptEditor.saveBlock*<br>*Outgoing Interface: ScriptRepository.updateBlock* | 1. Receive the event and scan the stored block while S07 is open<br>2. Otherwise scan it at the next opening of S07<br>*Interface: ScriptRepository.savedEvents* | — | 1. Write the block text<br>2. update the text of the one script_blocks row and commit; the other 4 rows are not touched<br>3. Emit the saved event once<br>4. Re-emit the stored script<br>*Incoming Interface: ScriptRepository.updateBlock*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Show the new block | Render the new block<br>*Interface: AiGenViewModel.uiState* | 1. keep the request state Shown: the new block is in the same position and the other 4 blocks are unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the new body block of SP1 in the same place, the other 4 blocks unchanged | Request state Shown | — | — | Scanned once while S07 is open, else scanned at its next opening | — | script_blocks row of the body block of SP1 updated | — | — | — | — | — | Block returned, 0.25 charged | Used 5 units (1.25 script) | — | — | — | — | — | — | — | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_001

#### Sequence: LD_ScriptGeneration_UC_006_SQ_001 — Regenerate one block and charge 0.25   (Scenario: LD_ScriptGeneration_UC_006_SC_MAIN_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptEditor · P6=PreCheckService · P7=ScriptGenClient · P8=ScriptRepository · P9=SessionRepository · P10=ProductRepository · P11=AuthRepository · P12=NetworkMonitor · P13=AppDispatchers · P14=generate-script · P15=GenerationDb · P16=DictServerDb · P17=PromptBuilder · P18=ModelGateway · P19=OutputValidator · P20=DictionaryFilter · P21=RuleResolver · P22=QuotaPolicy · P23=SupabaseAuth · P24=AiProvider
Input States: AiGenScreen = S06 shows the AI script with 5 blocks; AiGenViewModel = Request state Shown; AiScriptGenerator = Idle; AuthRepository = SignedIn(userId); NetworkMonitor = Online; ScriptRepository = Script with source ai and 5 blocks; generate-script = Idle; GenerationDb = Free used 4 units (1.0 script) this week; PreCheckService = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Precondition: the script with source ai on S06 was generated and stored by this sequence |
| 3 | User | AiGenScreen | choose to regenerate the body block of SP1 on S06 | — | async |  | Trigger: Touch; S06 shows the AI script with 5 blocks; thread=Main |
| 3.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | RegenerateBlockClicked(blockId); thread=Main |
| 3.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 3.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 3.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 3.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.regenerateBlock(sessionId, blockId, tone) | String, String, String → Result<RegenerationDone> | sync |  | main-safe; the tone of the script; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 3.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session and the block (A-F03-200) |
| 3.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 3.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | first value: SP1 and SP2 with USPs, prices, gift |
| 3.1.4.4 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | find the block: block_type body and the pin code of its product (SP1) for the selector |
| 3.1.4.5 | AiScriptGenerator | AiScriptGenerator | build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25 (internal) | — | self |  | A-F03-123; Q-des-F03-01 |
| 3.1.4.6 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.regenerateBlock(request) | RegenRequest → Result<GeneratedBlock> | sync |  | main-safe; the call is cancelled after 60 s |
| 3.1.4.6.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 3.1.4.6.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 3.1.4.6.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type, block; thread=Dispatchers.IO; Output: generate-script = Block returned, 0.25 charged |
| 3.1.4.6.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 3.1.4.6.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 3.1.4.6.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 3.1.4.6.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 3.1.4.6.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 3.1.4.6.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 4 units before the request (1.0 script) |
| 3.1.4.6.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind BLOCK; admitted: 4 + 1 <= 12 |
| 3.1.4.6.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 3.1.4.6.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 3.1.4.6.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of the session and the mandatory phrases |
| 3.1.4.6.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | same prompt as for a script plus the selector: only one block of type body for the pin SP1 |
| 3.1.4.6.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 3.1.4.6.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 3.1.4.6.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | exactly 1 block with block_type body and product_pin SP1; sentences at most 200 characters; Valid |
| 3.1.4.6.3.14 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 phrase in this block: no flag |
| 3.1.4.6.3.15 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic: used + 1 unit <= 12 holds: charged 1 unit (0.25 script); Output: GenerationDb = Used 5 units (1.25 script) |
| 3.1.4.6.4 | ScriptGenClient | ScriptGenClient | read the JSON answer into one GeneratedBlock (internal) | — | self |  | the answer must hold exactly 1 block |
| 3.1.4.7 | AiScriptGenerator | AiScriptGenerator | take the sentences of the block as the new text, one sentence per line (internal) | — | self |  | A-F03-107 |
| 3.1.4.8 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | replaces the text of this block only |
| 3.1.4.8.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | main-safe; one Room update; thread=Dispatchers.IO |
| 3.1.4.8.1.1 | ScriptRepository | ScriptRepository | update the text of the one script_blocks row and commit; the other 4 rows are not touched (internal) | — | self |  |  |
| 3.1.4.8.1.2 | ScriptRepository | ScriptRepository | emit the saved event once after the commit (internal) | — | self |  | Trigger: System; thread=Dispatchers.IO; Output: ScriptRepository = script_blocks row of the body block of SP1 updated |
| 3.1.4.8.1.3 | — | — | — | — | — | alt [S07 is open, for example the user moved there while the request ran] |  |
| 3.1.4.8.1.3.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | PreCheckService collects the event of this block and scans it on the device; the pre-check is notified exactly once; thread=Dispatchers.IO; Output: PreCheckService = Scanned once while S07 is open, else scanned at its next opening |
| 3.1.4.8.1.3.2 | — | — | — | — | — | else [S07 is closed: no collector and no replay] |  |
| 3.1.4.8.1.3.3 | ScriptRepository | ScriptRepository | F04 scans the current script at the next opening of S07 (internal) | — | self |  | A-F03-210 |
| 3.1.4.8.1.3.4 | — | — | — | — | — | end |  |
| 3.1.4.8.1.4 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | Room invalidation re-emits the stored script; thread=Dispatchers.IO |
| 3.1.5 | AiGenViewModel | AiGenViewModel | keep the request state Shown: the new block is in the same position and the other 4 blocks are unchanged (internal) | — | self |  | Output: AiGenViewModel = Shown |
| 3.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; new body block of SP1 in the same place; Output: AiGenScreen = S06 shows the new body block of SP1 in the same place, the other 4 blocks unchanged |

#### 3.1.7.2 Alternate Scenario

*None defined.*

#### 3.1.7.3 Edge Scenario

##### 3.1.7.3.1 Allow a Regeneration That Uses the Last 0.25

###### 3.1.7.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_006_SC_EDGE_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_002<br>
**Description:** A Free user with exactly 0.25 script left regenerates one block; the remaining quota equals the cost, so the request is admitted, the block is replaced and the usage reaches 3.0. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptEditor | PreCheckService | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | AuthRepository | NetworkMonitor | AppDispatchers | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | DictionaryFilter | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 shows the AI script | Request state Shown | Idle | — | — | — | Script with source ai | — | — | SignedIn(userId) | Online | — | Idle | Free used 11 units (2.75 scripts, limit 12 units) | — | — | — | — | — | — | — | — | — |
| 1. Choose to regenerate the body block of SP1 | 1. Receive the choice<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request for one block | — | Ask for one regenerated block<br>*Interface: AiScriptGenerator.regenerateBlock* | 1. Receive the regeneration request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Read the stored blocks of the script<br>6. build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25<br>*Incoming Interface: AiScriptGenerator.regenerateBlock*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: ScriptRepository.blocks* | — | — | — | Return the blocks<br>*Interface: ScriptRepository.blocks* | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | — | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the regeneration request<br>*Interface: ScriptGenClient.regenerateBlock* | — | — | 1. Receive the regeneration request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.regenerateBlock*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Validate the output | — | — | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — | — |
| Filter the output | — | — | — | — | — | — | — | — | — | — | — | — | Filter the validated output<br>*Interface: DictionaryFilter.apply* | — | — | — | — | — | Replace severity 3 phrases and flag blocks<br>*Interface: DictionaryFilter.apply* | — | — | — | — |
| Charge the quota | — | — | take the sentences of the block as the new text, one sentence per line<br>*Interface: Not needed* | — | — | read the JSON answer into one GeneratedBlock<br>*Interface: Not needed* | — | — | — | — | — | — | Charge the usage in one atomic statement<br>*Interface: GenerationDb.chargeUsage* | Add the cost only if the limit holds<br>*Interface: GenerationDb.chargeUsage* | — | — | — | — | — | — | — | — | — |
| 5. Replace only this block | — | Receive the script with the new block<br>*Interface: ScriptRepository.observeScript* | Store the new text of one block<br>*Interface: ScriptEditor.saveBlock* | 1. Receive the block text<br>2. Update the text of one block<br>*Incoming Interface: ScriptEditor.saveBlock*<br>*Outgoing Interface: ScriptRepository.updateBlock* | 1. Receive the event and scan the stored block while S07 is open<br>2. Otherwise scan it at the next opening of S07<br>*Interface: ScriptRepository.savedEvents* | — | 1. Write the block text<br>2. update the text of the one script_blocks row and commit; the other 4 rows are not touched<br>3. Emit the saved event once<br>4. Re-emit the stored script<br>*Incoming Interface: ScriptRepository.updateBlock*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. Show the new block | Render the new block<br>*Interface: AiGenViewModel.uiState* | 1. keep the request state Shown: the new block is in the same position and the other 4 blocks are unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the new block | Request state Shown | — | — | Scanned once while S07 is open, else scanned at its next opening | — | script_blocks row of the selected block updated | — | — | — | — | — | Block returned | Used 12 units (3.0 scripts) | — | — | — | — | — | — | — | — | — |

###### 3.1.7.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_002

#### Sequence: LD_ScriptGeneration_UC_006_SQ_002 — Allow a regeneration that uses the last 0.25   (Scenario: LD_ScriptGeneration_UC_006_SC_EDGE_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptEditor · P6=PreCheckService · P7=ScriptGenClient · P8=ScriptRepository · P9=SessionRepository · P10=ProductRepository · P11=AuthRepository · P12=NetworkMonitor · P13=AppDispatchers · P14=generate-script · P15=GenerationDb · P16=DictServerDb · P17=PromptBuilder · P18=ModelGateway · P19=OutputValidator · P20=DictionaryFilter · P21=RuleResolver · P22=QuotaPolicy · P23=SupabaseAuth · P24=AiProvider
Input States: AiGenScreen = S06 shows the AI script; AiGenViewModel = Request state Shown; AiScriptGenerator = Idle; AuthRepository = SignedIn(userId); NetworkMonitor = Online; ScriptRepository = Script with source ai; generate-script = Idle; GenerationDb = Free used 11 units (2.75 scripts, limit 12 units)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Precondition: the script with source ai on S06 was generated and stored by this sequence |
| 3 | User | AiGenScreen | choose to regenerate the body block of SP1 on S06 | — | async |  | Trigger: Touch; S06 shows the AI script with 5 blocks; thread=Main |
| 3.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | RegenerateBlockClicked(blockId); thread=Main |
| 3.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 3.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 3.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 3.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.regenerateBlock(sessionId, blockId, tone) | String, String, String → Result<RegenerationDone> | sync |  | main-safe; the tone of the script; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 3.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session and the block (A-F03-200) |
| 3.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 3.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | first value: SP1 and SP2 with USPs, prices, gift |
| 3.1.4.4 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | find the block: block_type body and the pin code of its product (SP1) for the selector |
| 3.1.4.5 | AiScriptGenerator | AiScriptGenerator | build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25 (internal) | — | self |  | A-F03-123; Q-des-F03-01 |
| 3.1.4.6 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.regenerateBlock(request) | RegenRequest → Result<GeneratedBlock> | sync |  | main-safe; the call is cancelled after 60 s |
| 3.1.4.6.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 3.1.4.6.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 3.1.4.6.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type, block; thread=Dispatchers.IO; Output: generate-script = Block returned |
| 3.1.4.6.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 3.1.4.6.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 3.1.4.6.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 3.1.4.6.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 3.1.4.6.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 3.1.4.6.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 11 units before the request (2.75 scripts) |
| 3.1.4.6.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind BLOCK; admitted: 11 + 1 <= 12 (the remaining equals the cost) |
| 3.1.4.6.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 3.1.4.6.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 3.1.4.6.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of the session and the mandatory phrases |
| 3.1.4.6.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | same prompt as for a script plus the selector: only one block of type body for the pin SP1 |
| 3.1.4.6.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 3.1.4.6.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 3.1.4.6.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | exactly 1 block with block_type body and product_pin SP1; sentences at most 200 characters; Valid |
| 3.1.4.6.3.14 | generate-script | DictionaryFilter | DictionaryFilter.apply(output, rules) | ValidatedOutput, ServerRules → FilteredOutput | sync |  | no severity 3 phrase in this block: no flag |
| 3.1.4.6.3.15 | generate-script | GenerationDb | GenerationDb.chargeUsage(userId, period, costUnits, limitUnits) | String, UsagePeriod, Int, Int → ChargeResult | sync |  | atomic: used + 1 unit <= 12 holds: charged 1 unit (0.25 script); Output: GenerationDb = Used 12 units (3.0 scripts) |
| 3.1.4.6.4 | ScriptGenClient | ScriptGenClient | read the JSON answer into one GeneratedBlock (internal) | — | self |  | the answer must hold exactly 1 block |
| 3.1.4.7 | AiScriptGenerator | AiScriptGenerator | take the sentences of the block as the new text, one sentence per line (internal) | — | self |  | A-F03-107 |
| 3.1.4.8 | AiScriptGenerator | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | replaces the text of this block only |
| 3.1.4.8.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | main-safe; one Room update; thread=Dispatchers.IO |
| 3.1.4.8.1.1 | ScriptRepository | ScriptRepository | update the text of the one script_blocks row and commit; the other 4 rows are not touched (internal) | — | self |  |  |
| 3.1.4.8.1.2 | ScriptRepository | ScriptRepository | emit the saved event once after the commit (internal) | — | self |  | Trigger: System; thread=Dispatchers.IO; Output: ScriptRepository = script_blocks row of the selected block updated |
| 3.1.4.8.1.3 | — | — | — | — | — | alt [S07 is open, for example the user moved there while the request ran] |  |
| 3.1.4.8.1.3.1 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | PreCheckService collects the event of this block and scans it on the device; the pre-check is notified exactly once; thread=Dispatchers.IO; Output: PreCheckService = Scanned once while S07 is open, else scanned at its next opening |
| 3.1.4.8.1.3.2 | — | — | — | — | — | else [S07 is closed: no collector and no replay] |  |
| 3.1.4.8.1.3.3 | ScriptRepository | ScriptRepository | F04 scans the current script at the next opening of S07 (internal) | — | self |  | A-F03-210 |
| 3.1.4.8.1.3.4 | — | — | — | — | — | end |  |
| 3.1.4.8.1.4 | ScriptRepository | AiGenViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | Room invalidation re-emits the stored script; thread=Dispatchers.IO |
| 3.1.5 | AiGenViewModel | AiGenViewModel | keep the request state Shown: the new block is in the same position and the other 4 blocks are unchanged (internal) | — | self |  | Output: AiGenViewModel = Shown |
| 3.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; new block shown; usage now at the weekly limit; Output: AiGenScreen = S06 shows the new block |

#### 3.1.7.4 Exception Scenario

##### 3.1.7.4.1 Reject a Regeneration When No Quota Remains

###### 3.1.7.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_006_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_003<br>
**Description:** The remaining quota is below 0.25; the function answers QUOTA_EXCEEDED before any model call, S06 says that the quota is used up and the displayed block keeps its text. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | AuthRepository | NetworkMonitor | AppDispatchers | generate-script | GenerationDb | QuotaPolicy | SupabaseAuth |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 shows the AI script | Request state Shown | Idle | Idle | Script with source ai | — | — | — | — | — | Received | Free used 12 units, or Pro used 400 units | — | — |
| 1. Choose to regenerate the body block of SP1 | 1. Receive the choice<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 3. Prepare the request for one block | — | Ask for one regenerated block<br>*Interface: AiScriptGenerator.regenerateBlock* | 1. Receive the regeneration request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Read the stored blocks of the script<br>6. build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25<br>*Incoming Interface: AiScriptGenerator.regenerateBlock*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: ScriptRepository.blocks* | — | Return the blocks<br>*Interface: ScriptRepository.blocks* | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | — | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 4. Send the request | — | — | Send the regeneration request<br>*Interface: ScriptGenClient.regenerateBlock* | 1. Receive the regeneration request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.regenerateBlock*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code QUOTA_EXCEEDED to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | answer QUOTA_EXCEEDED; call no model and charge nothing<br>*Interface: Not needed* | — | — | — |
| 5. Tell the user that the quota is used up | Render the out-of-quota dialog with Nâng cấp and Đóng<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_quota and the dialog QUOTA_USED_UP, keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — |
| 6. The user chooses Nâng cấp | 1. Send UpgradeClicked<br>2. Open S13 on the Navigate effect<br>*Outgoing Interface: AiGenViewModel.onEvent*<br>*Incoming Interface: AiGenViewModel.effects* | Emit Navigate(plan)<br>*Incoming Interface: AiGenViewModel.onEvent*<br>*Outgoing Interface: AiGenViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Or the user chooses Đóng | Send ErrorDismissed<br>*Interface: AiGenViewModel.onEvent* | Close the dialog and set the request state to Idle<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows the out-of-quota dialog with Nâng cấp and Đóng; the way to S07 stays reachable | ErrorShown with the dialog, then Idle after the choice | — | GenError QuotaExceeded | script_blocks row unchanged | — | — | — | — | — | Rejected QUOTA_EXCEEDED | Unchanged in each case | — | — |

###### 3.1.7.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_003

#### Sequence: LD_ScriptGeneration_UC_006_SQ_003 — Reject a regeneration when no quota remains   (Scenario: LD_ScriptGeneration_UC_006_SC_EXCEPTION_001)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=ScriptRepository · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=generate-script · P13=GenerationDb · P14=QuotaPolicy · P15=SupabaseAuth
Input States: AiGenScreen = S06 shows the AI script; AiGenViewModel = Request state Shown; AiScriptGenerator = Idle; ScriptGenClient = Idle; generate-script = Received; GenerationDb = Free used 12 units, or Pro used 400 units; ScriptRepository = Script with source ai
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Precondition: the script with source ai on S06 was generated and stored by this sequence |
| 3 | User | AiGenScreen | choose to regenerate the body block of SP1 on S06 | — | async |  | Trigger: Touch; S06 shows the AI script with 5 blocks; thread=Main |
| 3.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | RegenerateBlockClicked(blockId); thread=Main |
| 3.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 3.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 3.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 3.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.regenerateBlock(sessionId, blockId, tone) | String, String, String → Result<RegenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 3.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session and the block (A-F03-200) |
| 3.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 3.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | first value: SP1 and SP2 with USPs, prices, gift |
| 3.1.4.4 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | find the block: block_type body and the pin code of its product (SP1) for the selector; Output: ScriptRepository = script_blocks row unchanged |
| 3.1.4.5 | AiScriptGenerator | AiScriptGenerator | build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25 (internal) | — | self |  | A-F03-123; Q-des-F03-01 |
| 3.1.4.6 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.regenerateBlock(request) | RegenRequest → Result<GeneratedBlock> | sync |  | main-safe; the call is cancelled after 60 s |
| 3.1.4.6.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 3.1.4.6.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 3.1.4.6.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type, block; thread=Dispatchers.IO |
| 3.1.4.6.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 3.1.4.6.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 3.1.4.6.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE or PRO (two data cases) |
| 3.1.4.6.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 3.1.4.6.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | current week for Free, current month for Pro |
| 3.1.4.6.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | 12 units (Free, 3.0 scripts) or 400 units (Pro, 100 scripts); Output: GenerationDb = Unchanged in each case |
| 3.1.4.6.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind BLOCK, cost 1 unit: used + 1 > limit in both cases: refused |
| 3.1.4.6.3.8 | generate-script | generate-script | answer QUOTA_EXCEEDED; call no model and charge nothing (internal) | — | self |  | Output: generate-script = Rejected QUOTA_EXCEEDED; the AI provider is not called |
| 3.1.4.6.4 | ScriptGenClient | ScriptGenClient | map the code QUOTA_EXCEEDED to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError QuotaExceeded |
| 3.1.4.7 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 3.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_quota, open the dialog QUOTA_USED_UP and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 3.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; out-of-quota dialog shown with Nâng cấp and Đóng; Output: AiGenScreen = S06 shows the out-of-quota dialog with Nâng cấp and Đóng, the way to S07 stays reachable |
| 4 | User | AiGenScreen | choose Nâng cấp or Đóng in the out-of-quota dialog | — | async |  | Trigger: Touch; thread=Main |
| 4.1 | — | — | — | — | — | alt [Nâng cấp] |  |
| 4.1.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | UpgradeClicked |
| 4.1.1.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.effects() | — → Flow<AiGenUiEffect> | async |  | Navigate("plan", null) opens S13; never during LIVE (A-SP-53); thread=Main; Output: AiGenViewModel = Navigate(plan) emitted |
| 4.1.2 | — | — | — | — | — | else [Đóng or back] |  |
| 4.1.3 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | ErrorDismissed |
| 4.1.3.1 | AiGenViewModel | AiGenViewModel | close the dialog and set the request state to Idle (internal) | — | self |  | Output: AiGenViewModel = Idle, dialog closed |
| 4.1.4 | — | — | — | — | — | end |  |

##### 3.1.7.4.2 Return AI_SCHEMA_ERROR for a Regeneration After the Retry

###### 3.1.7.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptGeneration_UC_006_SC_EXCEPTION_002<br>
**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_004<br>
**Description:** Both outputs of a block regeneration violate the rules; the function answers AI_SCHEMA_ERROR with no charge, S06 says that no valid block could be produced and that no quota was used, and the displayed block keeps its text. Trigger: Touch

| Step | AiGenScreen | AiGenViewModel | AiScriptGenerator | ScriptGenClient | ScriptRepository | SessionRepository | ProductRepository | AuthRepository | NetworkMonitor | AppDispatchers | generate-script | GenerationDb | DictServerDb | PromptBuilder | ModelGateway | OutputValidator | RuleResolver | QuotaPolicy | SupabaseAuth | AiProvider |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S06 shows the AI script | Request state Shown | Idle | Idle | Script with source ai | — | — | — | — | — | Admitted, model attempts 2 at the end | Free used 4 units | — | — | Two calls | Both outputs invalid | — | — | — | — |
| 1. Choose to regenerate the body block of SP1 | 1. Receive the choice<br>2. Send the user action as a UiEvent<br>*Interface: AiGenViewModel.onEvent* | Receive the UiEvent<br>*Interface: AiGenViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the account and the network | — | 1. Read the sign-in state<br>2. Read the network flag<br>3. set the request state to Generating and publish the progress<br>*Interface: AuthRepository.authState*<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the sign-in state<br>*Interface: AuthRepository.authState* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Prepare the request for one block | — | Ask for one regenerated block<br>*Interface: AiScriptGenerator.regenerateBlock* | 1. Receive the regeneration request<br>2. Run the whole request in the application scope<br>3. Read the session config<br>4. Read the full product data of the session<br>5. Read the stored blocks of the script<br>6. build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25<br>*Incoming Interface: AiScriptGenerator.regenerateBlock*<br>*Outgoing Interface: AppDispatchers.default*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: ScriptRepository.blocks* | — | Return the blocks<br>*Interface: ScriptRepository.blocks* | Return the session config<br>*Interface: SessionRepository.config* | Return the product details<br>*Interface: ProductRepository.observe* | — | — | Return the default dispatcher<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | — | — |
| 4. Send the request | — | — | Send the regeneration request<br>*Interface: ScriptGenClient.regenerateBlock* | 1. Receive the regeneration request<br>2. Ask for the JWT<br>3. Pick the IO dispatcher<br>4. Call the Edge Function with the JWT<br>*Incoming Interface: ScriptGenClient.regenerateBlock*<br>*Outgoing Interface: AuthRepository.accessToken*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: GenerateScriptFunction.invoke* | — | — | — | Return the access token<br>*Interface: AuthRepository.accessToken* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Receive the request<br>*Interface: GenerateScriptFunction.invoke* | — | — | — | — | — | — | — | — | — |
| Verify the JWT | — | — | — | — | — | — | — | — | — | — | Verify the JWT of the request<br>*Interface: SupabaseAuth.verifyJwt* | — | — | — | — | — | — | — | Check signature, expiry and issuer<br>*Interface: SupabaseAuth.verifyJwt* | — |
| Limit the rate | — | — | — | — | — | — | — | — | — | — | Count the request against 10 per 60 seconds<br>*Interface: GenerationDb.admitRequest* | Admit or limit the request<br>*Interface: GenerationDb.admitRequest* | — | — | — | — | — | — | — | — |
| Check the plan and the quota | — | — | — | — | — | — | — | — | — | — | 1. Read the plan of the user<br>2. Read the AI configuration<br>3. Get the quota period of the request time<br>4. Read the usage of the period<br>5. Decide whether the quota covers the cost<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: GenerationDb.usageOf*<br>*Interface: QuotaPolicy.verdict* | 1. Return Free or Pro from the subscription row<br>2. Return the limits in units and the prompt text<br>3. Return the used units of the period<br>*Interface: GenerationDb.planOf*<br>*Interface: GenerationDb.aiConfig*<br>*Interface: GenerationDb.usageOf* | — | — | — | — | — | 1. Compute the week or month in UTC+7<br>2. Compare used plus cost with the limit<br>*Interface: QuotaPolicy.periodOf*<br>*Interface: QuotaPolicy.verdict* | — | — |
| Resolve the rules | — | — | — | — | — | — | — | — | — | — | 1. Read the latest published version<br>2. Read the effective dictionary content<br>3. Resolve the effective rules of the session<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent*<br>*Interface: RuleResolver.resolve* | — | 1. Return the highest published version<br>2. Return the published content<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.effectiveContent* | — | — | — | Select the rules and mandatory phrases<br>*Interface: RuleResolver.resolve* | — | — | — |
| Build the prompt | — | — | — | — | — | — | — | — | — | — | Build the model prompt<br>*Interface: PromptBuilder.build* | — | — | Compose prompt, schema and instructions<br>*Interface: PromptBuilder.build* | — | — | — | — | — | — |
| Call the model | — | — | — | — | — | — | — | — | — | — | Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| First output is invalid | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — |
| Retry once | — | — | — | — | — | — | — | — | — | — | 1. take the one allowed retry with the same prompt<br>2. Call the model<br>*Interface: ModelGateway.complete* | — | — | — | 1. Send the prompt to the provider<br>2. Ask the model for structured JSON<br>*Incoming Interface: ModelGateway.complete*<br>*Outgoing Interface: AiProvider.generateContent* | — | — | — | — | Generate the structured output<br>*Interface: AiProvider.generateContent* |
| Second output is invalid | — | — | — | — | — | — | — | — | — | — | Validate the model output<br>*Interface: OutputValidator.validate* | — | — | — | — | Check schema and required blocks<br>*Interface: OutputValidator.validate* | — | — | — | — |
| Answer the error | — | — | return the failure to the caller; nothing is stored (internal data)<br>*Interface: Not needed* | map the code AI_SCHEMA_ERROR to a typed GenError and read no script text<br>*Interface: Not needed* | — | — | — | — | — | — | answer AI_SCHEMA_ERROR with the error code only; no charge: the increase is 0, not 0.25<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 5. Show that no valid block was produced | Render the error message<br>*Interface: AiGenViewModel.uiState* | 1. set the request state to ErrorShown with messageKey ai_error_schema_block and keep the stored script unchanged<br>2. Emit the screen state<br>*Interface: AiGenViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S06 shows that no valid block could be produced and that no quota was used; the displayed block keeps its text | Request state ErrorShown | — | GenError SchemaError | script_blocks row unchanged | — | — | — | — | — | Rejected AI_SCHEMA_ERROR | Used units unchanged | — | — | — | — | — | — | — | — |

###### 3.1.7.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptGeneration_UC_006_SQ_004

#### Sequence: LD_ScriptGeneration_UC_006_SQ_004 — Return AI_SCHEMA_ERROR for a regeneration after the retry   (Scenario: LD_ScriptGeneration_UC_006_SC_EXCEPTION_002)
Participants: P1=User · P2=AiGenScreen · P3=AiGenViewModel · P4=AiScriptGenerator · P5=ScriptGenClient · P6=ScriptRepository · P7=SessionRepository · P8=ProductRepository · P9=AuthRepository · P10=NetworkMonitor · P11=AppDispatchers · P12=generate-script · P13=GenerationDb · P14=DictServerDb · P15=PromptBuilder · P16=ModelGateway · P17=OutputValidator · P18=RuleResolver · P19=QuotaPolicy · P20=SupabaseAuth · P21=AiProvider
Input States: AiGenScreen = S06 shows the AI script; AiGenViewModel = Request state Shown; AiScriptGenerator = Idle; ScriptGenClient = Idle; generate-script = Admitted, model attempts 2 at the end; ModelGateway = Two calls; OutputValidator = Both outputs invalid; GenerationDb = Free used 4 units; ScriptRepository = Script with source ai
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_ScriptAI_INIT_SQ_001] | Step 1 only; S06 is open and the collectors of the initialization are registered |
| 2 | — | — | — | — | — | ref [LD_ScriptGeneration_UC_001_SQ_001] | Precondition: the script with source ai on S06 was generated and stored by this sequence |
| 3 | User | AiGenScreen | choose to regenerate the body block of SP1 on S06 | — | async |  | Trigger: Touch; S06 shows the AI script with 5 blocks; thread=Main |
| 3.1 | AiGenScreen | AiGenViewModel | AiGenViewModel.onEvent(event) | AiGenUiEvent → Unit | sync |  | RegenerateBlockClicked(blockId); thread=Main |
| 3.1.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value SignedIn(userId) |
| 3.1.2 | AiGenViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 3.1.3 | AiGenViewModel | AiGenViewModel | set the request state to Generating and publish the progress (internal) | — | self |  | Output: AiGenViewModel = Generating |
| 3.1.4 | AiGenViewModel | AiScriptGenerator | AiScriptGenerator.regenerateBlock(sessionId, blockId, tone) | String, String, String → Result<RegenerationDone> | sync |  | main-safe; runs in the application scope of AiScriptGenerator, so leaving S06 does not cancel it (A-F03-200) |
| 3.1.4.1 | AiScriptGenerator | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | the whole request runs in the application scope of the generator, keyed by the session and the block (A-F03-200) |
| 3.1.4.2 | AiScriptGenerator | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | type, platform, categories, planned minutes and sponsored |
| 3.1.4.3 | AiScriptGenerator | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | first value: SP1 and SP2 with USPs, prices, gift |
| 3.1.4.4 | AiScriptGenerator | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | find the block: block_type body and the pin code of its product (SP1) for the selector; Output: ScriptRepository = script_blocks row unchanged |
| 3.1.4.5 | AiScriptGenerator | AiScriptGenerator | build the RegenRequest: the four data items plus the selector body and SP1; no canGenerateAi check, as the port cannot express 0.25 (internal) | — | self |  | A-F03-123; Q-des-F03-01 |
| 3.1.4.6 | AiScriptGenerator | ScriptGenClient | ScriptGenClient.regenerateBlock(request) | RegenRequest → Result<GeneratedBlock> | sync |  | main-safe; the call is cancelled after 60 s |
| 3.1.4.6.1 | ScriptGenClient | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the signed-in user |
| 3.1.4.6.2 | ScriptGenClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 3.1.4.6.3 | ScriptGenClient | generate-script | GenerateScriptFunction.invoke(request) | GenerateScriptRequest → Result<GenerateScriptResponse> | sync |  | POST with Authorization Bearer JWT; body = session, products, tone, session_type, block; thread=Dispatchers.IO |
| 3.1.4.6.3.1 | generate-script | SupabaseAuth | SupabaseAuth.verifyJwt(jwt) | String → Result<AuthClaims> | sync |  | valid JWT: userId from the verified token |
| 3.1.4.6.3.2 | generate-script | GenerationDb | GenerationDb.admitRequest(userId, nowMs) | String, Long → RateDecision | sync |  | fewer than 10 admitted requests in the last 60 s: admitted and recorded |
| 3.1.4.6.3.3 | generate-script | GenerationDb | GenerationDb.planOf(userId, nowMs) | String, Long → Plan | sync |  | FREE (from the subscriptions row) |
| 3.1.4.6.3.4 | generate-script | GenerationDb | GenerationDb.aiConfig() | — → AiConfig | sync |  | app_config: quota limits in units, prompt text and version, model name from AI_MODEL |
| 3.1.4.6.3.5 | generate-script | QuotaPolicy | QuotaPolicy.periodOf(plan, nowMs) | Plan, Long → UsagePeriod | sync |  | week of the request time, Monday 00:00 UTC+7 |
| 3.1.4.6.3.6 | generate-script | GenerationDb | GenerationDb.usageOf(userId, period) | String, UsagePeriod → Int | sync |  | used 4 units before the request; Output: GenerationDb = Used units unchanged |
| 3.1.4.6.3.7 | generate-script | QuotaPolicy | QuotaPolicy.verdict(plan, config, kind, usedUnits) | Plan, AiConfig, RequestKind, Int → QuotaVerdict | sync |  | kind BLOCK; admitted: 4 + 1 <= 12 |
| 3.1.4.6.3.8 | generate-script | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version |
| 3.1.4.6.3.9 | generate-script | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | published entries, allowlist and mandatory phrases |
| 3.1.4.6.3.10 | generate-script | RuleResolver | RuleResolver.resolve(content, session) | DictContent, GenSession → ServerRules | sync |  | effective rules of the session and the mandatory phrases |
| 3.1.4.6.3.11 | generate-script | PromptBuilder | PromptBuilder.build(input) | PromptInput → ModelPrompt | sync |  | same prompt as for a script plus the selector body and SP1 |
| 3.1.4.6.3.12 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 1 |
| 3.1.4.6.3.12.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 3.1.4.6.3.13 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | Invalid: a sentence of 201 characters |
| 3.1.4.6.3.14 | generate-script | generate-script | take the one allowed retry with the same prompt (internal) | — | self |  | A-F03-121 |
| 3.1.4.6.3.15 | generate-script | ModelGateway | ModelGateway.complete(prompt, modelName) | ModelPrompt, String → Result<String> | sync |  | attempt 2 with the same prompt |
| 3.1.4.6.3.15.1 | ModelGateway | AiProvider | AiProvider.generateContent(request) | ProviderRequest → ProviderResponse | sync |  | structured output with the JSON schema of Appendix C; HTTPS; unverified API (A-F03-109) |
| 3.1.4.6.3.16 | generate-script | OutputValidator | OutputValidator.validate(raw, expectation) | String, Expectation → ValidationResult | sync |  | Invalid: 2 blocks instead of the 1 selected block |
| 3.1.4.6.3.17 | generate-script | generate-script | answer AI_SCHEMA_ERROR with the error code only; no charge: the increase is 0, not 0.25 (internal) | — | self |  | Output: generate-script = Rejected AI_SCHEMA_ERROR |
| 3.1.4.6.4 | ScriptGenClient | ScriptGenClient | map the code AI_SCHEMA_ERROR to a typed GenError and read no script text (internal) | — | self |  | Output: ScriptGenClient = GenError SchemaError |
| 3.1.4.7 | AiScriptGenerator | AiScriptGenerator | return the failure to the caller; nothing is stored (internal data) (internal) | — | self |  | A-F03-105 |
| 3.1.5 | AiGenViewModel | AiGenViewModel | set the request state to ErrorShown with messageKey ai_error_schema_block and keep the stored script unchanged (internal) | — | self |  | Output: AiGenViewModel = ErrorShown |
| 3.1.5.1 | AiGenViewModel | AiGenScreen | AiGenViewModel.uiState() | — → AiGenUiState | async |  | thread=Main; error message shown; generate control usable after the message is dismissed; Output: AiGenScreen = S06 shows that no valid block could be produced and that no quota was used, the displayed block keeps its text |


## 3.2 Software Modes

The modes follow `SM_SCRIPTAI_REQUEST` of the SRS (state of the request on S06). The session state itself stays DRAFT during the whole function and belongs to F10 and F02 (`SM_SCRIPTAI_MODES`, A-F03-101). A guest mode is added as a mode of the screen because it is a different behavior of the same control (PROP-01/A1).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| IDLE | No request is running; the generate control is usable when the session has no script | S06 opens without a script; the user dismisses an error; a signed-in user starts from the gate | The user presses `Tạo kịch bản AI` while signed in and online | The generate control is enabled in DRAFT while the session has no script (A-F03-130) and the sign-in state is loaded (A-F03-203); the manual and template editing (S07) is reachable |
| GENERATING | One request (script or block) is in flight | Signed in, online, quota and save limit not known to be exhausted, press accepted | A valid result is stored (SHOWN), a failure arrives (ERROR_SHOWN) or 60 seconds pass (ERROR_SHOWN) | The controls are disabled; one request at a time for a key; leaving S06 does not cancel the request (application scope, A-F03-200): the result is stored and shown when S06 is open again, and a press there joins the running request; the stored script is unchanged until the commit |
| SHOWN | A stored script is displayed | The script of the session is stored (after a generation, or a script that already exists) | The user regenerates one block (GENERATING) or leaves S06 | Blocks in the stored order; one regenerate control for each block of an AI script; the generate control is hidden or disabled |
| ERROR_SHOWN | One error message is displayed, or the out-of-quota dialog with `Nâng cấp` and `Đóng` | Offline, a failure code, a timeout, a lost connection, the Free save limit or a known exhausted quota | The user dismisses the message or closes the dialog (IDLE), or chooses `Nâng cấp` (S13 `plan`) | Exactly one message; the stored script and the displayed block are unchanged; the way to S07 stays reachable |
| GUEST_GATED | The sign-in gate is displayed above S06; S06 hosts it with `SignInGateDialog.host` | A guest presses `Tạo kịch bản AI` | `Để sau` or back closes the gate (`onDismiss`, `GateDismissed`); `Đăng nhập` opens S02 and after the sign-in F01 returns to `script_ai` of the same session (`NavTarget`) and the gate reports `onSignedIn` | No request, no network read, no quota read; `generate-script` is not called while the gate is shown; no request is sent after the sign-in (A-F03-120); the tone is kept while S06 stays in the back stack (A-F03-202) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. `AiScriptGenerator` and `ScriptGenClient` are main-safe suspend functions (A-F03-127); the work of `AiScriptGenerator` runs in its own application scope (A-F03-200). No network or Room call runs on the Main thread.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | AiGenScreen, AiGenViewModel | Compose and `viewModelScope` (platform Main dispatcher) | UI | One state update per press or flow emission | `AiGenUiState`, request state | StateFlow; one request at a time: a press while GENERATING is ignored |
| Default | AiScriptGenerator (whole request: building, waiting, mapping, storing) | Coroutine in the application scope of the generator (`SupervisorJob` + `AppDispatchers.default()`), one for each running key | Normal | One call per press; may outlive S06 | Map of the running requests | A mutex guards the map; the mapping is pure and works on copies |
| IO | ScriptGenClient, ScriptRepository, ProductRepository, SessionRepository | Dispatchers.IO (`AppDispatchers.io`) | Background | One HTTPS call per press (60-second limit); Room reads and one write transaction | HTTPS connection, Room database | `withTimeout` of 60 s cancels the call; Room serializes its own transactions |
| Server (Edge Function runtime) | generate-script and its modules | One request-scoped async handler per call | Not applicable | One handler per request; at most 2 model calls in sequence | Rate-limit and quota rows | The conditional atomic statements of `GenerationDb`; an advisory lock per user for the rate window |
| Server (Postgres) | GenerationDb, DictServerDb | Postgres | Not applicable | Per statement | `ai_usage`, `ai_request_log`, `subscriptions`, `app_config` | One conditional statement per charge; row-level atomicity |

## 3.4 Resource Usage

The SRS has no RAM or storage requirement for this function (SRS 4.5). The numbers below are estimates for the reference device (2019 mid-range phone with 3 GB RAM), recorded as A-F03-128 and not yet measured. The time budget of `LD_NFR_PERFORMANCE_131` (p90 at most 30 s from the press to the displayed script, retries included) is split as an estimate: client work before the request and after the answer at most 1 s together, server steps outside the model at most 1 s, and the rest for the model call or calls; the model latency is not controlled by the app.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | AiGenScreen, AiGenViewModel | 3 | 0 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F03-128) | One Compose list of at most about 10 blocks; alive only while S06 is open |
| 2 | Default | AiScriptGenerator | 1 | 0 | 3 | CPU steady ≤ 15 % (ASSUMPTION A-F03-128) | One request object and one draft of at most 10 blocks, kept until the request ends (at most 60 s of call after S06 is left) |
| 3 | IO | ScriptGenClient | 2 | 0 | 5 | CPU steady ≤ 15 % (ASSUMPTION A-F03-128) | One HTTPS body of a few KB each way; the connection is shared with the other Supabase calls |
| 4 | Total | All client components of the function | 6 | 0 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F03-128) | Steady values are summed; Peak values are not summed (the maximum is shown) because the tasks run one after another and never in the live path |
