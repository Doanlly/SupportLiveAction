Software Architectural Design

SessionSetup

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 9 usecases (42 scenarios), initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 2: align with the shared decisions A-SP-31, A-SP-38 and A-SP-41 (ScriptDraft and BlockDraft carry tone, modelName and autoReplaced; S07 frame hosts PreCheckPanel and PanicEditorPane; industry list from DictionaryStore.categories; sponsored flag in the rules query; Platform.OTHER)<br>Section 3: update the initialization and the scenarios that load the effective rules or copy the milestones | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: reference shared_ports v1.2; add the design rules for the app start gate and for the system operations of F01 (A-SP-51, A-SP-57)<br>Section 2: add the app start gate, AppNavHost navigation, the recovery offer of S03 (A-SP-62), the upgrade action of the Free-limit snackbar (A-SP-53), the unfinished-copy mechanism, column-wise session writes and the notice for a planned duration above 30 minutes; add 15 relationships and 10 interfaces; correct the owner of the script owner id, the consumers of updatePhase and the type of two relationships<br>Section 3: update the initialization and the scenarios that read the owner id, navigate, save a category, duplicate or delete; correct the Input States of 12 scenarios | PROP-02 and review fixes (A-F02-200..217) | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Section 2: entry "Lịch sử" on S03 to the report history (A-SP-68); `ScriptEditorScreen` applies `PreCheckPanel.markTransformation` (2.4 No. 105); a failed `scanText` shows "not checked"; `SessionConfig.sponsored`, `elapsedSec` and the package of `Platform` and `SessionType` (A-SP-66); `updatePhase` accepts PAUSED_MANUAL to PAUSED_INTERRUPTED | Cross-SAD reconciliation (A-SP-66, A-SP-68) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 SessionManagement – Create and Save Session](#312-sessionmanagement--create-and-save-session)
    - [3.1.3 SessionManagement – Apply Session Type Defaults](#313-sessionmanagement--apply-session-type-defaults)
    - [3.1.4 SessionManagement – Duplicate Session](#314-sessionmanagement--duplicate-session)
    - [3.1.5 ProductEntry – Save Product](#315-productentry--save-product)
    - [3.1.6 TemplateLibrary – Save and Edit Script](#316-templatelibrary--save-and-edit-script)
    - [3.1.7 TemplateLibrary – Delete Script](#317-templatelibrary--delete-script)
    - [3.1.8 TemplateLibrary – Reorder Product Blocks](#318-templatelibrary--reorder-product-blocks)
    - [3.1.9 TemplateLibrary – Start Script from Template](#319-templatelibrary--start-script-from-template)
    - [3.1.10 TemplateLibrary – Import Script from Pasted Text or File](#3110-templatelibrary--import-script-from-pasted-text-or-file)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F02 SessionSetup of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of SessionSetup: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 9 usecases and 42 scenarios of its SRS. SessionSetup lets the user prepare a live session before going live: create, edit and duplicate a session (screens S03 and S04), enter products (S05), and write, pick from a template or import a script (the editing frame of S07). The function works fully on the device and needs no network. It does not scan the script (PreCheck, F04), plan the timeline (TimelinePlanner, F06) or run the live session (F07 to F10).

Design rules that govern the implementation:
- Every change is written to the local database at the moment of the user action (offline-first, FR-ACC-001); a sync request follows the write and is a no-op for a guest, offline or in LIVE (SP-14).
- Sessions, products and scripts are edited only while the session phase is DRAFT or READY; from PRECHECK on the screens are read-only (SRS 2.3, A-F02-121).
- The phase of a session changes only through `SessionRepository.updatePhase` (A-SP-03). SessionSetup sets DRAFT only; READY is set by PreCheck and PRECHECK by LiveSessionLifecycle.
- The Free plan holds at most 3 saved scripts per owner (BR-003). One check, `EntitlementRepository.canSaveScript`, guards the manual, the template and the import route alike; a guest is counted as a Free owner (A-F02-135).
- A record is stamped with the owner id and the plan is read only after `AppStartGate.await()` returned: SessionRepository, ProductRepository, ScriptRepository, ScriptEditor, SessionDuplicator and SessionRulesLoader wait for the gate first (A-SP-51, A-F02-200). A text scan that fails with `IndexNotReady` is shown as "not checked", never as clean.
- The system operations on `live_sessions`, `products`, `scripts` and `script_blocks` (change owner, mark synced, apply a remote row, delete by owner) are done by `UserTableDao` of F01 in the same way for the four tables; the four table specs are `sync = true` with the standard columns, so F02 writes no code for them (A-SP-57, A-F02-216).
- The effective rules of a session are loaded when the session is saved, from the installed dictionary snapshot and without any network call (BR-001, A-F02-145).
- The hard constraints C-1..C-4 and BR-004 are not touched: the function calls no AI service, takes no payment, uses no microphone or audio and reads no data of other apps. The clipboard is read once per tap on "Dán văn bản" and the document picker is opened only by "Chọn tệp"; no storage permission is requested.
- SessionSetup only stores information and reminds; no text of the app states that a live session complies with a platform policy or with the law (BR-005).
- The SRS has no NFR for this function (SRS 4.1 to 4.6); NFR-PERF-001 belongs to LiveGuardian and is not touched because F02 does not run in LIVE (see section 3.4).

## 1.2 Scope
The SAD covers FR-SES-001 (create and save a session), FR-SES-002 (defaults of the session type, BR-002), FR-SES-003 (duplicate a session), FR-PRD-001 (product entry), FR-TPL-001 (save, edit, delete and import a script), FR-TPL-002 (reorder product blocks), FR-TPL-003 (script templates), AC-SES-001 and the loading part of BR-001, realized by the usecases LD_SessionManagement_UC_001..003, LD_ProductEntry_UC_001 and LD_TemplateLibrary_UC_001..005 (change PROP-01/C1 adds the import usecase). The target modules are `ui` and `core`; the screens are S03 (route `sessions`), S04 (route `session_edit`), S05 (route `products`) and the editing frame of S07 (route `script_edit`).

Components in scope (MAIN): SessionListScreen, SessionFormScreen, ProductScreen, ScriptEditorScreen and their four ViewModels; the Domain use cases SessionTypeCatalog, SessionRulesLoader, SessionEditor, SessionDuplicator, ProductEditor, ScriptEditor and ScriptImporter; SessionRepository, ProductRepository and ScriptRepository with SessionDao, ProductDao and ScriptDao; FileGateway and ClipboardGateway. SessionSetup is the owner of the shared ports SP-03 (the three repositories, with `ScriptRepository.savedEvents`), SP-19 (script editing and product observation, A-SP-31) and SP-18 (`FileGateway`, `ClipboardGateway`).

Boundary with other functions and systems:
- PreCheck (F04) owns the pre-check panel of S07 and the change of the phase to READY; it collects `ScriptRepository.savedEvents` and `PreCheckService.scanText` gives the inline hint of the editor (SP-12). The frame of S07 belongs to SessionSetup (A-F02-139); it hosts the pre-check layer `PreCheckPanel` of F04 and the panic text editor `PanicEditorPane` of F09, each by one Composable call with the session id (A-SP-38, A-F02-152).
- TextMatcher (F05) owns `EffectiveRulesResolver`, DictionarySync (F12) owns `DictionaryStore` and AppSettings (F14) owns `PersonalKeywordStore`; SessionSetup calls them only when it saves a session or a product category (SP-06, SP-07, SP-15) and, for `DictionaryStore.categories()`, when it opens S04 and S05 to read the industry list (SP-26, A-F02-153). The rules query carries the sponsored flag (`RulesQuery.sponsored`, A-SP-38, A-F02-154).
- BillingEntitlement (F13) owns the plan and the quota decision (SP-13); AccountPrivacy (F01) owns the owner id and the sync (SP-14). Time and dispatchers come from the core services (SP-18).
- TimelinePlanner (F06) owns the milestones; SessionSetup copies them with `TimelineRepository.copyItems` when it duplicates a session (SP-11); F06 maps the product id of each milestone to the new product by pin code (A-SP-38, A-F02-156).
- LiveSessionLifecycle (F10), TeleprompterEngine (F07), GuardianEngine (F08), DirectorClock (F09) and the report (F11) read the session, product and script records through SP-03 and appear in no sequence of this SAD.
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. The Android framework APIs used are the Storage Access Framework (document picker, `ContentResolver`) and `ClipboardManager`; neither needs a permission.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Session | One live that is prepared in the app: a `live_sessions` row with its products, script and milestones |
| 2 | Session type | Sales, Review or Knowledge ("Bán hàng", "Review", "Chia sẻ kiến thức"); each type gives a default block structure, timeline frame, panic set and rule set (FR-SES-002) |
| 3 | Category | A product group of the session (for example "mỹ phẩm", "tpbvsk", "thời trang"); a session has 1 to n categories |
| 4 | Effective rules | The dictionary entries that apply to a session: platform, category, session type, not removed at the dictionary version (BR-001); computed by `EffectiveRulesResolver`, never by F02 |
| 5 | Pinned dictionary version | `dict_version` of the installed snapshot, written on the session at every save |
| 6 | Pin code | The code SP1, SP2, … of a product inside a session (FR-PRD-001) |
| 7 | USP | Unique selling point of a product; each product has 2 to 3 |
| 8 | Block | One part of a script (hook, body, urgency, outro, …); a body block belongs to a product |
| 9 | Template | A built-in script of a session type; at least 2 per type (FR-TPL-003) |
| 10 | Script import | "Nhập kịch bản": create the script of a session from pasted text ("Dán văn bản") or from a chosen .md or .txt file ("Chọn tệp") (PROP-01/C1) |
| 11 | Sentence ceiling | An import is refused above 300 sentences or 1,048,576 bytes; the text is never cut (A-F02-128) |
| 12 | BOM | Byte order mark at the start of a UTF-8 file; removed on read |
| 13 | Owner of records | A signed-in account, or the guest; the Free limit is counted per owner |
| 14 | Free limit | At most 3 saved scripts per owner on the Free plan, across all sessions and sources (BR-003) |
| 15 | DRAFT / READY / PRECHECK | Session phases of SRS 5.2; SessionSetup edits in DRAFT and READY only |
| 16 | UiState / UiEvent / UiEffect | State exposed by a ViewModel as StateFlow / user action sent to the ViewModel by `onEvent` / one-shot effect delivered through `Channel(BUFFERED).receiveAsFlow()` |
| 17 | Single-flight | At most one write command runs at a time in a ViewModel; a write event that arrives meanwhile is dropped |
| 18 | Main-safe | A suspend function that can be called from the Main dispatcher because it moves blocking work to another dispatcher itself |
| 19 | SAF | Storage Access Framework, the Android document picker; it returns a content Uri and needs no storage permission |
| 20 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 21 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 22 | Soft delete | A row is marked with `deleted_at` and kept for the sync instead of being removed (A-SP-20) |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-SES-001..003, FR-PRD-001, FR-TPL-001..003, BR-001, BR-002, BR-003, BR-005) |
| 2 | LD_SWE1_SessionSetup_SRS.md | 0.2 | SWE.1 requirements of this function: 9 usecases, 42 scenarios |
| 3 | SessionSetup_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q32 and as QA SWE.1 A-F02-0nn |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | SharedPorts_QA_Log.md | - | Decisions A-SP-nn on the shared ports used by this SAD |
| 7 | SessionSetup_QA_Log.md | - | SWE.2 assumptions (A-F02-nnn) and open questions of this SAD |
| 8 | Android Developers: Room persistence library | - | Room DAO, transactions, Flow return type |
| 9 | Android Developers: ViewModel and StateFlow | - | ViewModel scope, StateFlow, one-shot effects |
| 10 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, main-safe suspend functions |
| 11 | Android Developers: Open files using the Storage Access Framework | - | Document picker through ActivityResultLauncher, ContentResolver.openInputStream |
| 12 | Android Developers: Copy and paste (ClipboardManager) | - | Reading the primary clip while the app is in the foreground |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F02-nnn` in `docs/SWE.2/QA/SessionSetup_QA_Log.md`, the shared ports carry the `A-SP-nn` of the shared ports log, and the Android interfaces are marked ANDROID.

Section 3 gives the dynamic architecture: for the initialization and for each of the 42 scenarios of the 9 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-SessionSetup-01 — Session setup, products and script library on screens S03, S04, S05 and S07

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-SES-LIST | SessionListScreen | UI | Compose Screen | Hiển thị danh sách phiên, nút tạo, mở và nhân bản của màn S03 | CMP-UI-SES-LISTVM, CMP-UI-NAV |
| CMP-UI-SES-LISTVM | SessionListViewModel | Presentation | Hilt ViewModel | Giữ UiState của S03, đổi UiEvent thành lệnh nhân bản và điều hướng | CMP-CORE-DISP, CMP-CORE-SESS, CMP-UI-SES-DUP, CMP-LIVE-ENGINE |
| CMP-UI-SES-FORM | SessionFormScreen | UI | Compose Screen | Hiển thị biểu mẫu tạo/sửa phiên, mặc định của loại phiên và lỗi trường của màn S04 | CMP-UI-SES-FORMVM, CMP-UI-NAV |
| CMP-UI-SES-FORMVM | SessionFormViewModel | Presentation | Hilt ViewModel | Giữ UiState của S04, áp mặc định loại phiên, đổi lỗi miền thành lỗi trường | CMP-UI-SES-SESEDIT, CMP-CORE-SESS, CMP-UI-SES-TYPES |
| CMP-UI-SES-PRODUCTS | ProductScreen | UI | Compose Screen | Hiển thị danh sách sản phẩm và biểu mẫu sản phẩm 2 đến 3 USP của màn S05 | CMP-UI-SES-PRODUCTSVM, CMP-UI-NAV |
| CMP-UI-SES-PRODUCTSVM | ProductViewModel | Presentation | Hilt ViewModel | Giữ UiState của S05, khóa sửa ngoài DRAFT và READY, đổi lỗi thành lỗi trường | CMP-CORE-SESS, CMP-UI-SES-PRDEDIT, CMP-CORE-PRODUCT |
| CMP-UI-SES-SCRIPT | ScriptEditorScreen | UI | Compose Screen | Khung biên tập kịch bản S07: khối, mẫu, nút "Nhập kịch bản", bộ chọn tệp; nhúng lớp tiền kiểm của F04 và trình soạn panic của F09 | CMP-UI-SES-SCRIPTVM, CMP-UI-PRECHECK, CMP-UI-CLK-PEDIT, PLT-SAF, CMP-UI-NAV |
| CMP-UI-SES-SCRIPTVM | ScriptEditorViewModel | Presentation | Hilt ViewModel | Giữ UiState của khung S07, gom gợi ý khi gõ và đổi UiEvent thành lệnh use case | CMP-CORE-SESS, CMP-UI-SES-SCREDIT, CMP-UI-SES-TYPES, CMP-CORE-SCRIPT, CMP-LIVE-PRE, CMP-UI-SES-IMPORT |
| CMP-UI-SES-TYPES | SessionTypeCatalog | Domain | Kotlin object (pure, compile-time constants) | Hằng số 3 loại phiên MVP: cấu trúc block, bộ panic, tùy chọn tài trợ, mẫu kịch bản | — |
| CMP-UI-SES-RULES | SessionRulesLoader | Domain | Kotlin use case (pure) | Nạp luật hiệu lực của phiên từ snapshot cài sẵn, không cần mạng, ghim dict_version | CMP-DICT, CMP-CORE-PKW, CMP-BILL-ENT, CMP-MATCH-RULES, CMP-CORE-ASG |
| CMP-UI-SES-SESEDIT | SessionEditor | Domain | Kotlin use case (pure) | Kiểm tra biểu mẫu phiên, lấy danh sách ngành cho ô chọn của S04, nạp luật, tạo hoặc sửa phiên và đưa READY về DRAFT khi cần | CMP-CORE-SESS, CMP-UI-SES-TYPES, CMP-DICT, CMP-UI-SES-RULES |
| CMP-UI-SES-DUP | SessionDuplicator | Domain | Kotlin use case (pure) | Nhân bản phiên cùng sản phẩm, kịch bản, mốc timeline; bỏ kịch bản khi Free đủ 3 | CMP-CORE-AUTH, CMP-CORE-SESS, CMP-UI-SES-RULES, CMP-CORE-PRODUCT, CMP-BILL-ENT, CMP-CORE-SCRIPT, CMP-CORE-TML, CMP-CORE-ASG |
| CMP-UI-SES-PRDEDIT | ProductEditor | Domain | Kotlin use case (pure) | Kiểm tra sản phẩm (2 đến 3 USP, giấy xác nhận quảng cáo), lưu, thêm ngành cho phiên và lấy danh sách ngành cho ô chọn của S05 | CMP-CORE-SESS, CMP-UI-SES-RULES, CMP-CORE-PRODUCT, CMP-DICT |
| CMP-UI-SES-SCREDIT | ScriptEditor | Domain | Kotlin use case (pure) | Đường ghi kịch bản duy nhất: kiểm giới hạn Free, lưu, sửa block, xóa, đổi thứ tự | CMP-CORE-AUTH, CMP-CORE-SESS, CMP-CORE-PRODUCT, CMP-UI-SES-TYPES, CMP-BILL-ENT, CMP-CORE-SCRIPT, CMP-CORE-ASG |
| CMP-UI-SES-IMPORT | ScriptImporter | Domain | Kotlin use case (pure) | Nhập kịch bản từ clipboard hoặc tệp .md/.txt: kiểm trần, tách khối theo dòng ## | CMP-CORE-DISP, CMP-UI-SES-SCREDIT, CMP-CORE-CLIP, CMP-CORE-FILE |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Ghi cục bộ trước, phát danh sách phiên và pha dạng Flow, kiểm bảng chuyển pha, yêu cầu đồng bộ | CMP-CORE-DISP, CMP-CORE-AUTH, CMP-CORE-SES-SESSIONDAO, CMP-CORE-SES-PRODUCTDAO, CMP-CORE-TIME, CMP-SYNC-ENGINE, CMP-CORE-ASG |
| CMP-CORE-PRODUCT | ProductRepository | Data | Repository (Room) | Cấp mã ghim kế tiếp, ghi và phát sản phẩm của phiên, sao chép sản phẩm khi nhân bản | CMP-CORE-AUTH, CMP-CORE-SES-PRODUCTDAO, CMP-CORE-TIME, CMP-SYNC-ENGINE, CMP-CORE-ASG |
| CMP-CORE-SCRIPT | ScriptRepository | Data | Repository (Room) | Ghi kịch bản và block cục bộ, phát ScriptSavedEvent sau khi lưu, đếm kịch bản đã lưu | CMP-CORE-SES-SCRIPTDAO, CMP-CORE-TIME, CMP-SYNC-ENGINE, CMP-CORE-AUTH, CMP-CORE-ASG |
| CMP-CORE-SES-SESSIONDAO | SessionDao | Data | Room DAO | Đọc, theo dõi và ghi các dòng live_sessions | — |
| CMP-CORE-SES-PRODUCTDAO | ProductDao | Data | Room DAO | Đọc, theo dõi và ghi các dòng products, cấp mã ghim trong một giao dịch | — |
| CMP-CORE-SES-SCRIPTDAO | ScriptDao | Data | Room DAO | Đọc, theo dõi và ghi các dòng scripts và script_blocks | — |
| CMP-CORE-FILE | FileGateway | Data | Adapter (PLT-SAF; read/write text through Uri) | Đọc tệp văn bản qua Uri như UTF-8 chặt, bỏ BOM, chuẩn hóa xuống dòng, có trần byte | PLT-SAF |
| CMP-CORE-CLIP | ClipboardGateway | Data | Adapter (PLT-CLIP) | Đọc văn bản clipboard khi app ở tiền cảnh; ghi văn bản có nhãn cho chức năng khác | PLT-CLIP |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Component of another function | Tính luật hiệu lực từ snapshot, từ khóa cá nhân và truy vấn luật (BR-001) | — |
| CMP-DICT | DictionaryStore | Data | Component of another function | Cung cấp snapshot từ điển đã cài và số phiên bản, dùng được offline | — |
| CMP-CORE-PKW | PersonalKeywordStore | Data | Component of another function | Cung cấp từ khóa cá nhân của chủ bản ghi để hợp nhất vào luật | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Component of another function | Cung cấp gói (Free/Pro) và quyết định còn được lưu thêm kịch bản hay không | CMP-CORE-SCRIPT |
| CMP-LIVE-PRE | PreCheckService | Domain | Component of another function | F04: nhận ScriptSavedEvent để quét kịch bản đã lưu, quét văn bản đang gõ | CMP-CORE-SCRIPT, CMP-CORE-SESS |
| CMP-UI-PRECHECK | PreCheckPanel | UI | Component of another function | F04: vẽ lớp tiền kiểm của S07 (đánh dấu, popover, cảnh báo câu bắt buộc, hộp xác nhận); ScriptEditorScreen nhúng bằng một lệnh gọi có sessionId | — |
| CMP-UI-CLK-PEDIT | PanicEditorPane | UI | Component of another function | F09: vẽ trình soạn văn bản panic của S07; ScriptEditorScreen nhúng bằng một lệnh gọi có sessionId | — |
| CMP-CORE-TML | TimelineRepository | Data | Component of another function | F06: sao chép các mốc timeline sang phiên nhân bản (SP-11) | CMP-CORE-PRODUCT |
| CMP-CORE-AUTH | AuthRepository | Data | Component of another function | Cung cấp owner id (user hoặc guest) cho mọi bản ghi cục bộ | — |
| CMP-SYNC-ENGINE | SyncEngine | Data | Component of another function | Nhận yêu cầu đồng bộ sau mỗi lần ghi cục bộ; không làm gì khi khách, offline hoặc LIVE | — |
| CMP-CORE-TIME | TimeSource | Core | Component of another function | Cung cấp thời gian hiện tại cho updated_at và deleted_at | — |
| CMP-CORE-DISP | AppDispatchers | Core | Component of another function | Cung cấp các dispatcher main, io, default | — |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Component of another function | F10: đọc phiên và đặt các pha live qua SessionRepository (không xuất hiện trong sequence F02) | CMP-CORE-SESS |
| CMP-CORE-ASG | AppStartGate | Core | Component of another function | Core singleton: tells the repositories when the owner id and the plan are loaded (returns at once when ready, at most 2 s) | — |
| CMP-UI-NAV | AppNavHost | UI | Component of another function | Compose NavHost that opens a screen by route and optional session id | — |
| CMP-LIVE-LSL-CKPTW | CheckpointWriter | Domain | Component of another function | F10 writer of the live checkpoint; also moves a session phase through SessionRepository.updatePhase | CMP-CORE-SESS |
| CMP-CORE-RPT | ReportRepository | Data | Component of another function | F11: đọc phiên và chuyển ENDED sang REPORTED qua updatePhase (không xuất hiện trong sequence F02) | CMP-CORE-SESS |
| CMP-LIVE-TPR | TeleprompterEngine | Domain | Component of another function | F07: đọc các block kịch bản khi vào LIVE (không xuất hiện trong sequence F02) | CMP-CORE-SCRIPT |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Component of another function | F09: đọc cấu hình phiên và sản phẩm khi vào LIVE (không xuất hiện trong sequence F02) | CMP-CORE-SESS, CMP-CORE-PRODUCT |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Component of another function | F08: đọc sản phẩm của phiên khi vào LIVE (không xuất hiện trong sequence F02) | CMP-CORE-PRODUCT |
| CMP-CORE-LOCALDATA | LocalDataManager | Data | Component of another function | F01: dùng FileGateway để sao lưu và xuất dữ liệu (không xuất hiện trong sequence F02) | CMP-CORE-FILE |
| PLT-CLIP | ClipboardManager | Platform | Platform API | API Android đọc clip chính của clipboard khi app ở tiền cảnh | — |
| PLT-SAF | Storage Access Framework (document picker) | Platform | Platform API | Bộ chọn tệp của Android và ContentResolver: trả Uri và luồng nội dung, không cần quyền lưu trữ | CMP-UI-SES-SCRIPT |

#### Component Relationships: CM-SessionSetup-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | SessionListViewModel | SessionListScreen | SessionListViewModel.uiState, SessionListViewModel.effects | event | StateFlow đẩy UiState của S03 về UI (cùng cặp: effects) |
| R-02 | SessionListViewModel | AppDispatchers | AppDispatchers.main | sync | Chọn dispatcher Main cho việc của ViewModel |
| R-03 | SessionRepository | SessionListViewModel | SessionRepository.observeSessions | event | Flow danh sách phiên của chủ bản ghi, phát lại khi dữ liệu đổi |
| R-04 | SessionRepository | AppDispatchers | AppDispatchers.io | sync | Chọn dispatcher IO cho việc Room và tệp |
| R-05 | AuthRepository | SessionRepository | AuthRepository.ownerId | event | Đọc owner id để đóng dấu bản ghi |
| R-06 | SessionDao | SessionRepository | SessionDao.observeAll, SessionDao.observePhase | event | Room phát lại các dòng phiên của chủ khi bảng đổi (cùng cặp: observePhase) |
| R-07 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState, SessionFormViewModel.effects | event | StateFlow đẩy UiState của S04 về UI (cùng cặp: effects) |
| R-08 | SessionFormViewModel | SessionEditor | SessionEditor.load, SessionEditor.save | sync | Nạp dữ liệu biểu mẫu của phiên mới hoặc phiên đang sửa (cùng cặp: save) |
| R-09 | SessionEditor | SessionRepository | SessionRepository.get, SessionRepository.create, SessionRepository.updatePhase, SessionRepository.update | sync | Đọc một bản ghi phiên (cùng cặp: create, updatePhase, update) |
| R-10 | SessionRepository | SessionDao | SessionDao.byId, SessionDao.upsert, SessionDao.setPhase, SessionDao.softDeleteTree, SessionDao.updateForm, SessionDao.appendCategory, SessionDao.clearCopyPending, SessionDao.discardUnfinishedCopies | sync | Đọc dòng phiên chưa bị xóa (cùng cặp: upsert, setPhase, softDeleteTree; ghi theo cột: updateForm, appendCategory; bản nhân bản: clearCopyPending, discardUnfinishedCopies) |
| R-11 | SessionEditor | SessionTypeCatalog | SessionTypeCatalog.types | sync | Liệt kê 3 loại phiên MVP |
| R-12 | SessionEditor | DictionaryStore | DictionaryStore.categories | sync | Đọc danh sách ngành của từ điển đã cài cho ô chọn ngành của S04 |
| R-13 | SessionRepository | SessionFormViewModel | SessionRepository.observePhase | event | Flow pha phiên để khóa sửa ngoài DRAFT và READY |
| R-14 | ProductViewModel | ProductScreen | ProductViewModel.uiState, ProductViewModel.effects | event | StateFlow đẩy UiState của S05 về UI (cùng cặp: effects) |
| R-15 | ProductViewModel | ProductEditor | ProductEditor.context, ProductEditor.save | sync | Cung cấp ngành của phiên và lựa chọn ngành cho biểu mẫu sản phẩm (cùng cặp: save) |
| R-16 | ProductEditor | SessionRepository | SessionRepository.get, SessionRepository.updatePhase, SessionRepository.addCategory | sync | Đọc một bản ghi phiên (cùng cặp: updatePhase đưa phiên READY về DRAFT trước khi ghi; addCategory thêm ngành và ghim lại dictVersion) |
| R-17 | ProductRepository | ProductViewModel | ProductRepository.observe | event | Flow sản phẩm của phiên, phát lại khi dữ liệu đổi |
| R-18 | ProductDao | ProductRepository | ProductDao.observe | event | Room phát lại các dòng sản phẩm khi bảng đổi |
| R-19 | SessionRepository | ProductViewModel | SessionRepository.observePhase | event | Flow pha phiên để khóa sửa ngoài DRAFT và READY |
| R-20 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState, ScriptEditorViewModel.effects | event | StateFlow đẩy UiState của khung S07 về UI (cùng cặp: effects) |
| R-21 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.context, ScriptEditor.saveNew, ScriptEditor.saveBlock, ScriptEditor.delete, ScriptEditor.reorder | sync | Cung cấp loại phiên, sản phẩm, block mặc định và mẫu cho S07 (cùng cặp: saveNew, saveBlock, delete, reorder) |
| R-22 | ScriptEditor | SessionRepository | SessionRepository.config, SessionRepository.get, SessionRepository.updatePhase | sync | Đọc cấu hình phiên kèm ảnh chụp nhẹ của sản phẩm (cùng cặp: get, updatePhase) |
| R-23 | SessionRepository | ProductDao | ProductDao.items | sync | Đọc các dòng sản phẩm chưa xóa của phiên |
| R-24 | ScriptEditor | ProductRepository | ProductRepository.products | sync | Đọc các bản ghi sản phẩm nhẹ của phiên |
| R-25 | ProductRepository | ProductDao | ProductDao.items, ProductDao.insertAll, ProductDao.insertWithNextPin | sync | Đọc các dòng sản phẩm chưa xóa của phiên (cùng cặp: insertAll, insertWithNextPin) |
| R-26 | ScriptEditor | SessionTypeCatalog | SessionTypeCatalog.templatesOf, SessionTypeCatalog.buildBlocks | sync | Liệt kê các mẫu kịch bản có sẵn của loại phiên (cùng cặp: buildBlocks) |
| R-27 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript | event | Flow kịch bản của phiên cùng các block |
| R-28 | ScriptDao | ScriptRepository | ScriptDao.observe | event | Room phát lại kịch bản cùng block khi bảng đổi |
| R-29 | SessionRepository | ScriptEditorViewModel | SessionRepository.observePhase | event | Flow pha phiên để khóa sửa ngoài DRAFT và READY |
| R-30 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents | event | SharedFlow báo cho tiền kiểm sau mỗi lần lưu kịch bản hoặc block |
| R-31 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent | sync | UI gửi thao tác của S04 (chọn loại, lưu) dưới dạng UiEvent |
| R-32 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load | sync | Nạp luật hiệu lực theo nền tảng, ngành, loại phiên, tài trợ |
| R-33 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot từ điển đã cài cùng số phiên bản |
| R-34 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current | sync | Đọc một lần giá trị hiện tại: từ khóa cá nhân của chủ bản ghi để hợp nhất, sau khi cổng khởi động sẵn sàng |
| R-35 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current | sync | Đọc một lần giá trị hiện tại: gói của chủ bản ghi cho RulesQuery.plan, sau khi cổng khởi động sẵn sàng |
| R-36 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Tính luật hiệu lực (BR-001) từ snapshot và từ khóa cá nhân |
| R-37 | SessionRepository | TimeSource | TimeSource.nowMs | sync | Đọc thời gian cho updated_at và deleted_at |
| R-38 | SessionRepository | SyncEngine | SyncEngine.requestSync | async | Yêu cầu đồng bộ sau mỗi lần ghi, qua interface SyncRequester của core (A-SP-14) |
| R-39 | SessionFormViewModel | SessionTypeCatalog | SessionTypeCatalog.defaultsOf | sync | Lấy mặc định của loại phiên: cấu trúc block, bộ panic, tùy chọn tài trợ |
| R-40 | SessionListScreen | SessionListViewModel | SessionListViewModel.onEvent | sync | UI gửi thao tác của S03 dưới dạng UiEvent |
| R-41 | SessionListViewModel | SessionDuplicator | SessionDuplicator.duplicate | sync | Nhân bản phiên cùng sản phẩm, kịch bản và mốc timeline |
| R-42 | SessionDuplicator | SessionRepository | SessionRepository.get, SessionRepository.create, SessionRepository.finishCopy, SessionRepository.discard | sync | Đọc một bản ghi phiên (cùng cặp: create bản chờ, finishCopy hoàn tất bản sao, discard) |
| R-43 | SessionDuplicator | SessionRulesLoader | SessionRulesLoader.load | sync | Nạp luật hiệu lực theo nền tảng, ngành, loại phiên, tài trợ |
| R-44 | SessionDuplicator | ProductRepository | ProductRepository.copyAll | sync | Sao chép sản phẩm sang phiên mới, trả bản đồ id cũ sang id mới |
| R-45 | AuthRepository | ProductRepository | AuthRepository.ownerId | event | Đọc owner id để đóng dấu bản ghi |
| R-46 | ProductRepository | TimeSource | TimeSource.nowMs | sync | Đọc thời gian cho updated_at và deleted_at |
| R-47 | ProductRepository | SyncEngine | SyncEngine.requestSync | async | Yêu cầu đồng bộ sau mỗi lần ghi, qua interface SyncRequester của core (A-SP-14) |
| R-48 | AuthRepository | SessionDuplicator | AuthRepository.ownerId | event | Đọc owner id để đóng dấu bản ghi |
| R-49 | SessionDuplicator | EntitlementRepository | EntitlementRepository.canSaveScript | sync | Hỏi còn được lưu thêm kịch bản không (Free: 3) |
| R-50 | SessionDuplicator | ScriptRepository | ScriptRepository.copyScript | sync | Sao chép kịch bản sang phiên khác, ánh xạ id sản phẩm |
| R-51 | ScriptRepository | ScriptDao | ScriptDao.scriptOf, ScriptDao.blocks, ScriptDao.insertScript, ScriptDao.countSaved, ScriptDao.updateBlockText, ScriptDao.softDeleteScript, ScriptDao.updateOrder | sync | Đọc dòng kịch bản chưa xóa của phiên (cùng cặp: blocks, insertScript, countSaved, updateBlockText, softDeleteScript, updateOrder) |
| R-52 | ScriptRepository | TimeSource | TimeSource.nowMs | sync | Đọc thời gian cho updated_at và deleted_at |
| R-53 | ScriptRepository | SyncEngine | SyncEngine.requestSync | async | Yêu cầu đồng bộ sau mỗi lần ghi, qua interface SyncRequester của core (A-SP-14) |
| R-54 | SessionDuplicator | TimelineRepository | TimelineRepository.copyItems | sync | Sao chép các mốc timeline sang phiên nhân bản (SP-11) |
| R-55 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved | sync | Đếm kịch bản đã lưu của chủ bản ghi cho giới hạn Free |
| R-56 | ProductScreen | ProductViewModel | ProductViewModel.onEvent | sync | UI gửi thao tác của S05 dưới dạng UiEvent |
| R-57 | ProductEditor | ProductRepository | ProductRepository.save | sync | Thêm sản phẩm với mã ghim kế tiếp hoặc sửa sản phẩm |
| R-58 | ProductEditor | SessionRulesLoader | SessionRulesLoader.load | sync | Nạp luật hiệu lực theo nền tảng, ngành, loại phiên, tài trợ |
| R-59 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent | sync | UI gửi thao tác của khung S07 dưới dạng UiEvent |
| R-60 | AuthRepository | ScriptEditor | AuthRepository.ownerId | event | Đọc owner id để đóng dấu bản ghi |
| R-61 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript | sync | Hỏi còn được lưu thêm kịch bản không (Free: 3) |
| R-62 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript, ScriptRepository.updateBlock, ScriptRepository.deleteScript, ScriptRepository.blocks, ScriptRepository.reorderBlocks | sync | Thêm kịch bản cùng block, phát ScriptSavedEvent, yêu cầu đồng bộ (cùng cặp: updateBlock, deleteScript, blocks, reorderBlocks) |
| R-63 | ScriptEditorViewModel | PreCheckService | PreCheckService.scanText | sync | Quét văn bản đang gõ để gợi ý trong dòng (không lưu gì) |
| R-64 | ScriptEditorViewModel | SessionTypeCatalog | SessionTypeCatalog.buildBlocks | sync | Dựng các block của kịch bản từ cấu trúc loại phiên, mẫu và sản phẩm |
| R-65 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importClipboard, ScriptImporter.importFile | sync | Nhập văn bản clipboard thành kịch bản mới (cùng cặp: importFile) |
| R-66 | ScriptImporter | ClipboardGateway | ClipboardGateway.readText | sync | Đọc văn bản clipboard khi người dùng chạm "Dán văn bản" |
| R-67 | ClipboardGateway | ClipboardManager | ClipboardManager.getPrimaryClip | sync | Đọc clip chính của clipboard khi app ở tiền cảnh |
| R-68 | ScriptImporter | AppDispatchers | AppDispatchers.default, AppDispatchers.io | sync | Chọn dispatcher Default cho tách khối và luật (cùng cặp: io) |
| R-69 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew | sync | Kiểm giới hạn Free rồi lưu kịch bản mới (soạn tay, mẫu, nhập) |
| R-70 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch, ActivityResultCallback.onActivityResult | event | Mở bộ chọn tệp của Android cho tệp .md và .txt (cùng cặp: onActivityResult) |
| R-71 | ScriptImporter | FileGateway | FileGateway.readText | sync | Đọc tệp UTF-8, bỏ BOM, chuẩn hóa CRLF thành LF, có trần byte |
| R-72 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream | sync | Mở luồng nội dung của tệp người dùng đã chọn, không cần quyền lưu trữ |
| R-73 | LiveEngine | SessionRepository | SessionRepository.get, SessionRepository.updatePhase | sync | Đọc một bản ghi phiên (cùng cặp: updatePhase) |
| R-74 | ReportRepository | SessionRepository | SessionRepository.get, SessionRepository.observePhase, SessionRepository.updatePhase | event | Đọc một bản ghi phiên (cùng cặp: updatePhase là lời gọi; observePhase là Flow) |
| R-75 | DirectorClock | SessionRepository | SessionRepository.config | sync | Đọc cấu hình phiên kèm ảnh chụp nhẹ của sản phẩm |
| R-76 | TeleprompterEngine | ScriptRepository | ScriptRepository.blocks | sync | Đọc các block của kịch bản của phiên |
| R-77 | TimelineRepository | ProductRepository | ProductRepository.products | sync | Đọc các bản ghi sản phẩm nhẹ của phiên |
| R-78 | DirectorClock | ProductRepository | ProductRepository.products | sync | Đọc các bản ghi sản phẩm nhẹ của phiên |
| R-79 | GuardianEngine | ProductRepository | ProductRepository.products | sync | Đọc các bản ghi sản phẩm nhẹ của phiên |
| R-80 | LocalDataManager | FileGateway | FileGateway.readText, FileGateway.writeText | sync | Đọc tệp UTF-8, bỏ BOM, chuẩn hóa CRLF thành LF, có trần byte (cùng cặp: writeText) |
| R-81 | ScriptEditorScreen | PreCheckPanel | PreCheckPanel.render, PreCheckPanel.markTransformation | sync | Khung S07 gọi Composable của lớp tiền kiểm (F04) |
| R-82 | ScriptEditorScreen | PanicEditorPane | PanicEditorPane.render | sync | Khung S07 gọi Composable của trình soạn panic (F09) |
| R-83 | ProductEditor | DictionaryStore | DictionaryStore.categories | sync | Đọc danh sách ngành của từ điển đã cài cho ô chọn ngành của S05 |
| R-84 | AuthRepository | ScriptRepository | AuthRepository.ownerId | event | Đọc owner id để đóng dấu dòng scripts và mọi dòng script_blocks (A-F02-201) |
| R-85 | SessionRepository | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc owner id (A-SP-51) |
| R-86 | ProductRepository | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc owner id (A-SP-51) |
| R-87 | ScriptRepository | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc owner id (A-SP-51) |
| R-88 | ScriptEditor | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc owner id và gói (A-SP-51) |
| R-89 | SessionDuplicator | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc owner id và gói (A-SP-51) |
| R-90 | SessionRulesLoader | AppStartGate | AppStartGate.await | sync | Chờ cổng khởi động sẵn sàng trước khi đọc gói và từ khóa cá nhân (A-SP-51) |
| R-91 | SessionListScreen | AppNavHost | AppNavHost.navigate | sync | Màn S03 theo hiệu ứng Navigate: tạo, mở, tiếp tục phiên (A-F02-203) |
| R-92 | SessionFormScreen | AppNavHost | AppNavHost.navigate | sync | Màn S04 theo hiệu ứng Navigate sang S05 (A-F02-203) |
| R-93 | ProductScreen | AppNavHost | AppNavHost.navigate | sync | Màn S05 theo hiệu ứng Navigate sang S07 (A-F02-203) |
| R-94 | ScriptEditorScreen | AppNavHost | AppNavHost.navigate | sync | Khung S07 theo hiệu ứng Navigate sang kế hoạch (nút Nâng cấp, A-SP-53) và sang timeline (A-F02-203) |
| R-95 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession, LiveEngine.declineResume | sync | Hỏi phiên LIVE có thể khôi phục khi S03 mở và gửi lựa chọn bỏ phiên (A-SP-62) |
| R-96 | PreCheckService | SessionRepository | SessionRepository.updatePhase | sync | Tiền kiểm đặt DRAFT sang READY qua cùng hàm đổi pha (A-SP-03) |
| R-97 | CheckpointWriter | SessionRepository | SessionRepository.updatePhase | sync | F10 ghi pha của phiên qua cùng hàm đổi pha (A-SP-03) |
| R-98 | SessionListViewModel | SessionRepository | SessionRepository.discardUnfinishedCopies | sync | Dọn bản nhân bản dang dở khi S03 mở (A-F02-214) |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 SessionListScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-LIST |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.setup.list |

**Description:** Session list screen S03 (route `sessions`). It lists the sessions of the current owner, offers create, edit and duplicate, and shows one-shot notices. It shows the recovery offer "Tiếp tục phiên" of a crashed live session and opens another screen through `AppNavHost.navigate` (A-SP-62, A-F02-203). Its top bar has the item "Lịch sử" (string not in the SRS, A-F02-221) that opens the report history (A-SP-68).

**Responsibilities:**
- Renders the session list from UiState
- Sends every user action to the ViewModel as UiEvent
- Shows one-shot notices from UiEffect
- Shows the recovery offer and follows Navigate effects through `AppNavHost.navigate` (create, open, resume, report history)
- Offers the top-bar item "Lịch sử" and sends it as the event `HistoryClicked`

**Required Permissions:** N/A

---

#### 2.2.1.2 SessionListViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-LISTVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.setup.list |

**Description:** Holds the UiState of S03. It collects the session list from the repository, turns a duplicate request into a call of SessionDuplicator and emits navigation and notices as UiEffect. When S03 opens it asks `LiveEngine.recoverableSession()` once per app start and puts the answer in UiState as the offer "Tiếp tục phiên" (A-SP-62, A-F02-205); it also removes the rows of a duplicate that was killed before its last step (A-F02-214). The first UiState has `loading = true`; the rows and the offer arrive together.

**Responsibilities:**
- Builds the session rows of UiState from the repository Flow
- Starts one duplicate command at a time
- Emits Navigate and notice effects
- On `HistoryClicked` it emits Navigate("report", null), the history of reports without a session id (A-SP-68)
- Shows the recovery offer and sends the choice: resume opens `prelive` with the session id; decline calls `LiveEngine.declineResume`
- Lowers the busy flag when a command returns with a failure, not only on a Room emission (A-F02-213)

**Required Permissions:** N/A

---

#### 2.2.1.3 SessionFormScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-FORM |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.setup.form |

**Description:** Create/edit session screen S04 (route `session_edit`). It shows the session form, the session type selector with the defaults of the chosen type and the field errors.

**Responsibilities:**
- Renders the form, the type defaults and field errors from UiState
- Sends every field change and the save tap as UiEvent
- Follows Navigate effects to S05 through `AppNavHost.navigate` (A-F02-203)

**Required Permissions:** N/A

---

#### 2.2.1.4 SessionFormViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-FORMVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.setup.form |

**Description:** Holds the UiState of S04. It keeps the form draft, applies the defaults of the chosen session type, maps domain errors to field errors and navigates to S05 after a save. The form starts read-only (`editable = false`) until the first phase arrives from `observePhase` (A-F02-212). After a save by a Free user who planned more than 30 minutes it first emits a non-blocking notice (A-F02-215).

**Responsibilities:**
- Keeps the form draft and applies session type defaults
- Maps SessionError to field errors of UiState
- Locks the form when the session phase is not DRAFT or READY

**Required Permissions:** N/A

---

#### 2.2.1.5 ProductScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-PRODUCTS |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.setup.products |

**Description:** Products screen S05 (route `products`). It lists the products of the session and shows the product form with 2 to 3 USP fields.

**Responsibilities:**
- Renders the product list and the product form from UiState
- Sends form changes and the save tap as UiEvent
- Disables the add-USP control at 3 USPs
- Follows Navigate effects to S07 through `AppNavHost.navigate` (A-F02-203)

**Required Permissions:** N/A

---

#### 2.2.1.6 ProductViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-PRODUCTSVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.setup.products |

**Description:** Holds the UiState of S05. It collects the products and the session phase, keeps the product form and maps product errors to field errors. The list starts read-only (`editable = false`) until the first phase arrives (A-F02-212); the button "Tiếp theo" emits Navigate to S07.

**Responsibilities:**
- Builds product rows and form state of UiState
- Starts one save command at a time
- Locks editing outside DRAFT and READY

**Required Permissions:** N/A

---

#### 2.2.1.7 ScriptEditorScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-SCRIPT |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.setup.script |

**Description:** Editing frame of the script editor screen S07 (route `script_edit`): block list with drag handles, template picker, the button "Nhập kịch bản" and its menu. The frame hosts two sections of other functions, each by one Composable call with the session id: the pre-check layer `PreCheckPanel` (F04) and the panic text editor `PanicEditorPane` (F09) (A-SP-38).

**Responsibilities:**
- Renders blocks, template picker and import menu from UiState and hosts the F04 and F09 sections
- Asks `PreCheckPanel.markTransformation(blockId)` for the marks of a block and applies them only while the text of the field equals the stored text of the block (A-F02-219)
- Launches the system file picker and returns its result
- Follows Navigate effects through `AppNavHost.navigate`: the action "Nâng cấp" of the Free-limit notice opens the plan screen (A-SP-53), the button "Tiếp tục" opens the timeline (A-F02-203)
- Sends edits, drops and menu taps as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.8 ScriptEditorViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-SCRIPTVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.setup.script |

**Description:** Holds the UiState of the S07 editing frame. It collects the script and the session phase, debounces typed text for the inline hint, and turns UiEvents into use case calls. The frame starts read-only until the first phase arrives (A-F02-212). The Free-limit notice carries the action "Nâng cấp": its tap is the event `UpgradeClicked`, answered by the effect Navigate("plan", null) (A-SP-53, A-F02-204).

**Responsibilities:**
- Builds block rows and menu state of UiState
- Starts one write command at a time
- Maps script and import errors to notices
- Handles the Result of `PreCheckService.scanText`: a failure sets the hint line to the "not checked" text of the key `precheck_not_checked`, never to a clean state (A-F02-220)

**Required Permissions:** N/A

---

#### 2.2.1.9 SessionTypeCatalog

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-TYPES |
| Layer | Domain |
| Type | Kotlin object (pure, compile-time constants) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Catalog of the 3 MVP session types: label, default block structure, panic set code, sponsored option, rule set and the built-in script templates (at least 2 per type).

**Responsibilities:**
- Lists the session types and their defaults
- Lists the built-in templates of a type
- Builds the blocks of a script from structure and products

**Required Permissions:** N/A

---

#### 2.2.1.10 SessionRulesLoader

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-RULES |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Resolves the effective rules of a session spec from the installed dictionary snapshot, the personal keywords and the plan, and passes the sponsored option to the resolver in the rules query. It first waits for `AppStartGate.await()` so that the plan and the personal keywords are loaded (A-SP-51, A-F02-200); both are read once, as the current value, not as a subscription. The summary also carries the plan used (A-F02-215).

**Responsibilities:**
- Resolves the effective rules without network access
- Passes the sponsored option in the rules query (RulesQuery.sponsored, A-SP-38)
- Returns the dictionary version to pin on the session

**Required Permissions:** N/A

---

#### 2.2.1.11 SessionEditor

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-SESEDIT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Validates the session form, loads the effective rules and creates or updates the session. It moves a READY session back to DRAFT when a rule input changes. It supplies the industry choices of S04 from `DictionaryStore.categories()`. When the owner plans more than 30 minutes on the Free plan it only flags a non-blocking notice in the result; the 30-minute limit itself is checked at LIVE (A-F02-215).

**Responsibilities:**
- Validates name, categories and planned duration
- Creates or updates the session with the pinned dictionary version
- Resets READY to DRAFT when platform, categories or type change

**Required Permissions:** N/A

---

#### 2.2.1.12 SessionDuplicator

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-DUP |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Creates a new DRAFT session from an earlier one: settings, products, script and timeline items, without execution data. The script is skipped when the Free limit is reached. The new session is hidden (copy_pending) until every step succeeded; then `SessionRepository.finishCopy` shows it and asks for one sync. A failure discards the copy and returns `StorageFailed` (A-F02-213, A-F02-214). It waits for the app start gate before it reads the owner id or the plan (A-SP-51).

**Responsibilities:**
- Copies session, products, script and milestones in order
- Applies the Free script limit to the copy
- Discards the half-built session when a step fails

**Required Permissions:** N/A

---

#### 2.2.1.13 ProductEditor

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-PRDEDIT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Validates a product (2 to 3 USPs, advertising approval for tpbvsk) and stores it. A category that the session does not have yet is added to the session and the rules are loaded again. It supplies the industry choices of S05 from `DictionaryStore.categories()`. For a new category the order is: read the session, move a READY session back to DRAFT with `updatePhase`, save the product, load the rules again, then add the category and pin the new dictionary version in one write; a failure of the last two steps returns `StorageFailed` and leaves the session DRAFT (A-F02-206).

**Responsibilities:**
- Validates the product form before any write
- Adds a new product category to the session
- Reloads the effective rules after a category change

**Required Permissions:** N/A

---

#### 2.2.1.14 ScriptEditor

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-SCREDIT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Single path for writing scripts: manual save, template and import share the Free limit check. It also edits a block, deletes the script and reorders product blocks. It waits for the app start gate before it reads the owner id or the plan (A-SP-51).

**Responsibilities:**
- Checks the Free limit before every new script
- Edits, deletes and reorders blocks
- Moves a READY session back to DRAFT when its script is deleted

**Required Permissions:** N/A

---

#### 2.2.1.15 ScriptImporter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SES-IMPORT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.setup.domain |

**Description:** Imports a script from the clipboard or from a chosen .md/.txt file: reads the text, checks size, encoding, emptiness and the 300-sentence ceiling, splits it into blocks at "## " lines and saves it as a script.

**Responsibilities:**
- Reads text from the clipboard or the file gateway
- Splits text into named blocks and counts sentences
- Hands the blocks to ScriptEditor to apply the Free limit and save

**Required Permissions:** N/A

---

#### 2.2.1.16 SessionRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SESS |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.session |

**Description:** Single access point to the session records and owner of the shared port SP-03 (session part). It stamps owner, time and dirty flag on every write, keeps the phase table of SRS 5.2 and requests a sync after a write. `updatePhase` accepts the transitions of the session state table of the SRS of LiveSessionLifecycle and, in addition, PAUSED_MANUAL to PAUSED_INTERRUPTED, used when the microphone is lost while the session is paused by hand (A-F02-222). It waits for the app start gate before it reads the owner id (A-SP-51), writes the form fields column by column (`updateForm`, `appendCategory`) so that phase, privacy mode and execution data are never overwritten (A-F02-206), keeps a duplicate hidden until `finishCopy` and removes unfinished duplicates with `discardUnfinishedCopies` (A-F02-214).

**Responsibilities:**
- Persists sessions locally before any sync
- Publishes the session list and the phase as Flow
- Validates phase transitions of updatePhase

**Required Permissions:** N/A

---

#### 2.2.1.17 ProductRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-PRODUCT |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.product |

**Description:** Single access point to the products of a session (SP-03 product part). It allocates the next pin code, stamps each write and copies the products of a session. It waits for the app start gate before it reads the owner id (A-SP-51).

**Responsibilities:**
- Persists products with the next free pin code
- Publishes the products of a session as Flow
- Copies the products to a new session with new ids

**Required Permissions:** N/A

---

#### 2.2.1.18 ScriptRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SCRIPT |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.core.script |

**Description:** Single access point to scripts and blocks (SP-03 script part). After every stored script or block it emits a ScriptSavedEvent for the pre-check and requests a sync. It reads the owner id itself, after the app start gate, and stamps it on the script row and on every block row (A-SP-51, A-F02-201). It requests no sync for a copy that is still pending (A-F02-214).

**Responsibilities:**
- Persists scripts and blocks locally before any sync
- Emits ScriptSavedEvent after each committed write
- Counts the saved scripts of an owner for the Free limit

**Required Permissions:** N/A

---

#### 2.2.1.19 SessionDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SES-SESSIONDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.session |

**Description:** Room access to the table `live_sessions`. The table carries `owner_id`, `updated_at`, `deleted_at` and `dirty` (A-SP-20). Besides reads, `upsert` for a new row and `setPhase`, it has column-wise updates (`updateForm`, `appendCategory`) and the copy operations `clearCopyPending` and `discardUnfinishedCopies` (A-F02-206, A-F02-214). The system operations on the table (change owner, mark synced, apply a remote row, delete by owner) are done by `UserTableDao` of F01; the table spec is `sync = true` with the standard columns (A-SP-57, A-F02-216).

**Responsibilities:**
- Reads and observes session rows
- Upserts rows and sets the phase
- Soft-deletes a session with its products and scripts in one transaction

**Required Permissions:** N/A

---

#### 2.2.1.20 ProductDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SES-PRODUCTDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.product |

**Description:** Room access to the table `products` with the same stamp columns. The system operations are done by `UserTableDao` of F01 (`sync = true`, standard columns; A-SP-57, A-F02-216).

**Responsibilities:**
- Reads and observes the products of a session
- Inserts a row with the next free pin code in one transaction
- Inserts several rows for a copy

**Required Permissions:** N/A

---

#### 2.2.1.21 ScriptDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SES-SCRIPTDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.script |

**Description:** Room access to the tables `scripts` and `script_blocks` with the same stamp columns. The system operations are done by `UserTableDao` of F01 (`sync = true`, standard columns; A-SP-57, A-F02-216).

**Responsibilities:**
- Reads and observes the script of a session with its blocks
- Inserts a script with its blocks in one transaction
- Updates a block, the block order and soft-deletes a script

**Required Permissions:** N/A

---

#### 2.2.1.22 FileGateway

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-FILE |
| Layer | Data |
| Type | Adapter (PLT-SAF; read/write text through Uri) |
| Package | app.livedirector.core.file |

**Description:** Reads a text file chosen by the user through its content Uri as strict UTF-8 text and writes text to a Uri. Owner of the SP-18 file port.

**Responsibilities:**
- Reads text up to a byte ceiling without a storage permission
- Strips the BOM and normalizes line breaks to LF
- Reports size and encoding errors as values

**Required Permissions:** N/A

---

#### 2.2.1.23 ClipboardGateway

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CLIP |
| Layer | Data |
| Type | Adapter (PLT-CLIP) |
| Package | app.livedirector.core.clip |

**Description:** Reads the text on the Android clipboard when the app is in the foreground and writes a labelled text to it. Owner of the SP-18 clipboard port.

**Responsibilities:**
- Reads the first clipboard text item
- Returns null when the clipboard holds no text
- Writes a labelled text for other functions

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in SessionSetup function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | EffectiveRulesResolver | CMP-MATCH-RULES | Domain | Builds the effective rules of a session from the snapshot, the personal keywords and the rules query (BR-001); called by SessionRulesLoader | LD_SessionManagement_UC_001: resolve the rules when a session is saved<br>LD_SessionManagement_UC_003: resolve the rules of the copy<br>LD_ProductEntry_UC_001: reload the rules after a category is added |
| 2 | DictionaryStore | CMP-DICT | Data | Gives the installed dictionary snapshot with its version (offline, bundled base version or later sync) and the industry list for the selectors of S04 and S05 (`categories()`, A-SP-41) | LD_SessionManagement_UC_001: read the snapshot and the industry list<br>LD_SessionManagement_UC_003: read the snapshot<br>LD_ProductEntry_UC_001: read the snapshot and the industry list |
| 3 | PersonalKeywordStore | CMP-CORE-PKW | Data | Gives the personal keywords of the current owner for the rules merge; local only | LD_SessionManagement_UC_001: merge personal keywords into the rules |
| 4 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the plan (a guest is always FREE) for the rules query and decides whether another script can be saved (Free: 3); counts saved scripts through ScriptRepository.countSaved | LD_TemplateLibrary_UC_001: check the Free limit<br>LD_TemplateLibrary_UC_004: check the Free limit<br>LD_TemplateLibrary_UC_005: check the Free limit<br>LD_SessionManagement_UC_003: check the Free limit of the copied script |
| 5 | PreCheckService | CMP-LIVE-PRE | Domain | F04 service: collects ScriptRepository.savedEvents to scan a stored script, scans typed text for the inline hint of S07 (a failed scan is "not checked", never clean; A-SP-51) and sets DRAFT to READY through SessionRepository.updatePhase | LD_TemplateLibrary_UC_001: scan typed text and stored scripts<br>LD_TemplateLibrary_UC_005: scan the imported script |
| 6 | TimelineRepository | CMP-CORE-TML | Data | F06 repository: copies the timeline items of a session to the duplicated session (SP-11) | LD_SessionManagement_UC_003: copy the timeline items |
| 7 | AuthRepository | CMP-CORE-AUTH | Data | Gives the owner id (user id or guest) that every local record carries | All use cases that write a record |
| 8 | SyncEngine | CMP-SYNC-ENGINE | Data | Receives a sync request after each local write (through the core-owned SyncRequester, A-SP-14); no-op for guest, offline or LIVE | All use cases that write a record |
| 9 | TimeSource | CMP-CORE-TIME | Core | Gives the current time for updated_at and deleted_at | All use cases that write a record |
| 10 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main, IO and Default dispatchers | All use cases |
| 11 | LiveEngine | CMP-LIVE-ENGINE | Domain | F10 engine: reads the session and sets the live phases through SessionRepository (consumer of SP-03); SessionListViewModel asks `recoverableSession()` when S03 opens (SP-31, A-SP-62) | Initialization: ask for the recovery offer of S03; none of the scenarios of this SRS: the live phases are outside F02 |
| 12 | ReportRepository | CMP-CORE-RPT | Data | F11 repository: reads the session and moves ENDED to REPORTED through SessionRepository.updatePhase; appears in no sequence of this SAD | None of this SRS |
| 13 | TeleprompterEngine | CMP-LIVE-TPR | Domain | F07 engine: reads the script blocks when LIVE starts (consumer of ScriptRepository.blocks); appears in no sequence of this SAD | None of this SRS |
| 14 | DirectorClock | CMP-LIVE-CLOCK | Domain | F09 engine: reads the session config and the products when LIVE starts; appears in no sequence of this SAD | None of this SRS |
| 15 | GuardianEngine | CMP-LIVE-GUARD | Domain | F08 engine: reads the products of the session when LIVE starts; appears in no sequence of this SAD | None of this SRS |
| 16 | LocalDataManager | CMP-CORE-LOCALDATA | Data | F01 service: uses FileGateway.writeText and FileGateway.readText for backup and export; appears in no sequence of this SAD | None of this SRS |
| 17 | ClipboardManager | PLT-CLIP | Platform | Android clipboard (android.content.ClipboardManager): ClipboardGateway reads the primary clip once per tap on "Dán văn bản" while the app is in the foreground | LD_TemplateLibrary_UC_005: read the pasted text |
| 18 | Storage Access Framework (document picker) | PLT-SAF | Platform | Android system document picker and ContentResolver: returns the Uri of the file the user chose and the stream of its content; no storage permission is held | LD_TemplateLibrary_UC_005: choose and read a .md or .txt file |
| 19 | PreCheckPanel | CMP-UI-PRECHECK | UI | F04 Composable: the pre-check layer of S07 (marks, popover, mandatory phrase warning, confirmation dialog); ScriptEditorScreen hosts it by one call with the session id (A-SP-38) and asks `markTransformation(blockId)` for the text field of a block (A-F02-219) | All use cases of the S07 frame: the layer is drawn when S07 opens (see Initialization) |
| 20 | PanicEditorPane | CMP-UI-CLK-PEDIT | UI | F09 Composable: the panic text editor section of S07; ScriptEditorScreen hosts it by one call with the session id (A-SP-38) | All use cases of the S07 frame: the section is drawn when S07 opens (see Initialization) |
| 21 | AppStartGate | CMP-CORE-ASG | Core | Core singleton (SP-29): `await()` returns at once when the app start has loaded the owner id and the plan, otherwise after at most 2 s; the repositories and use cases of F02 wait for it before they stamp an owner id or read the plan (A-SP-51, A-F02-200) | All use cases that write a record or load the rules |
| 22 | AppNavHost | CMP-UI-NAV | UI | Compose NavHost of the app: opens a screen by route and optional session id; the screens of F02 call `AppNavHost.navigate` when they follow a Navigate effect (A-F02-203) | LD_SessionManagement_UC_001: open S05 after the save<br>LD_TemplateLibrary_UC_001: open the plan screen from the Free-limit notice<br>LD_TemplateLibrary_UC_004: open the plan screen from the Free-limit notice<br>LD_TemplateLibrary_UC_005: open the plan screen from the Free-limit notice |
| 23 | CheckpointWriter | CMP-LIVE-LSL-CKPTW | Domain | F10 writer of the live checkpoint; also moves a session phase through SessionRepository.updatePhase (consumer of SP-03); appears in no sequence of this SAD | None of this SRS |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | SessionListViewModel | SessionListScreen | Flow Subscription | Expose the state of S03 | Presentation to UI (Flow, A-F02-101) |
| 2 | SessionListViewModel | AppDispatchers | UseCase Dependency | Dispatcher for ViewModel work | Presentation to Core (SP-18) |
| 3 | SessionRepository | SessionListViewModel | Flow Subscription | Stream the sessions of the current owner, re-emitted on every change | Data to Presentation (Flow, A-F02-112) |
| 4 | SessionRepository | AppDispatchers | UseCase Dependency | Dispatcher for Room and file work | Data to Core (SP-18) |
| 5 | AuthRepository | SessionRepository | Flow Subscription | Read the owner id (user id or guest) for the owner column | Data to Data (Flow, A-SP-14) |
| 6 | SessionDao | SessionRepository | Flow Subscription | Observe the not-deleted session rows of an owner | Data to Data (Flow, A-F02-115) |
| 7 | SessionFormViewModel | SessionFormScreen | Flow Subscription | Expose the state of S04 | Presentation to UI (Flow, A-F02-102) |
| 8 | SessionFormViewModel | SessionEditor | UseCase Dependency | Load the form data of a new or an existing session | Presentation to Domain (A-F02-107) |
| 9 | SessionEditor | SessionRepository | Repository Dependency | Read one session record | Domain to Data (SP-03) |
| 10 | SessionRepository | SessionDao | Persistence Dependency | Read one not-deleted session row; write the form columns; append a category; clear or discard a pending copy | Data to Data (A-F02-115, A-F02-206, A-F02-214) |
| 11 | SessionEditor | SessionTypeCatalog | UseCase Dependency | List the 3 MVP session types with their labels | Domain to Domain (A-F02-105) |
| 12 | SessionEditor | DictionaryStore | Repository Dependency | Read the industry list of the installed dictionary for the selector of S04 | Domain to Data (SP-26) |
| 13 | SessionRepository | SessionFormViewModel | Flow Subscription | Observe the phase of a session | Data to Presentation (Flow, A-SP-03) |
| 14 | ProductViewModel | ProductScreen | Flow Subscription | Expose the state of S05 | Presentation to UI (Flow, A-F02-103) |
| 15 | ProductViewModel | ProductEditor | UseCase Dependency | Provide the session categories and the category choices of the product form | Presentation to Domain (A-F02-109) |
| 16 | ProductEditor | SessionRepository | Repository Dependency | Read one session record; move a READY session back to DRAFT before a new category is written; add the category and pin the dictionary version | Domain to Data (SP-03, A-F02-206) |
| 17 | ProductRepository | ProductViewModel | Flow Subscription | Stream the products of a session, re-emitted on every change | Data to Presentation (Flow, A-F02-113) |
| 18 | ProductDao | ProductRepository | Flow Subscription | Observe the not-deleted product rows of a session | Data to Data (Flow, A-F02-116) |
| 19 | SessionRepository | ProductViewModel | Flow Subscription | Observe the phase of a session | Data to Presentation (Flow, A-SP-03) |
| 20 | ScriptEditorViewModel | ScriptEditorScreen | Flow Subscription | Expose the state of S07 frame | Presentation to UI (Flow, A-F02-104) |
| 21 | ScriptEditorViewModel | ScriptEditor | UseCase Dependency | Provide session type, products, default blocks and templates for S07 | Presentation to Domain (A-F02-110) |
| 22 | ScriptEditor | SessionRepository | Repository Dependency | Read the session config with the light product snapshot | Domain to Data (SP-03) |
| 23 | SessionRepository | ProductDao | Persistence Dependency | Read the not-deleted product rows of a session | Data to Data (A-F02-116) |
| 24 | ScriptEditor | ProductRepository | Repository Dependency | Read the light product records of a session | Domain to Data (SP-03) |
| 25 | ProductRepository | ProductDao | Persistence Dependency | Read the not-deleted product rows of a session | Data to Data (A-F02-116) |
| 26 | ScriptEditor | SessionTypeCatalog | UseCase Dependency | List the built-in templates of a type (at least 2) | Domain to Domain (A-F02-105) |
| 27 | ScriptRepository | ScriptEditorViewModel | Flow Subscription | Stream the script of a session with its blocks | Data to Presentation (Flow, A-F02-114) |
| 28 | ScriptDao | ScriptRepository | Flow Subscription | Observe the script row with its blocks | Data to Data (Flow, A-F02-117) |
| 29 | SessionRepository | ScriptEditorViewModel | Flow Subscription | Observe the phase of a session | Data to Presentation (Flow, A-SP-03) |
| 30 | ScriptRepository | PreCheckService | Flow Subscription | Emit an event after a script or block is stored; collectors never block it | Data to Domain (Flow, A-SP-03) |
| 31 | SessionFormScreen | SessionFormViewModel | Presentation Dependency | Receive one user action of S04 | UI to Presentation (A-F02-102) |
| 32 | SessionEditor | SessionRulesLoader | UseCase Dependency | Resolve the effective rules of a spec and return the dictionary version to pin | Domain to Domain (A-F02-106) |
| 33 | SessionRulesLoader | DictionaryStore | Repository Dependency | Read the installed dictionary snapshot with its version | Domain to Data (SP-07) |
| 34 | SessionRulesLoader | PersonalKeywordStore | Repository Dependency | Read the current personal keywords of the owner once, after the app start gate | Domain to Data (A-SP-15, A-SP-51) |
| 35 | SessionRulesLoader | EntitlementRepository | Repository Dependency | Read the current plan of the owner once for RulesQuery.plan, after the app start gate | Domain to Data (A-SP-13, A-SP-51) |
| 36 | SessionRulesLoader | EffectiveRulesResolver | UseCase Dependency | Build the effective rules (BR-001 plus personal keywords) | Domain to Domain (SP-06) |
| 37 | SessionRepository | TimeSource | UseCase Dependency | Read the current time for updated_at and deleted_at | Data to Core (SP-18) |
| 38 | SessionRepository | SyncEngine | Repository Dependency | Request a sync after a local write; no-op for guest, offline or LIVE | Data to Data (SP-14) |
| 39 | SessionFormViewModel | SessionTypeCatalog | UseCase Dependency | Block structure, panic set, sponsored option and rule set of a type | Presentation to Domain (A-F02-105) |
| 40 | SessionListScreen | SessionListViewModel | Presentation Dependency | Receive one user action of S03 | UI to Presentation (A-F02-101) |
| 41 | SessionListViewModel | SessionDuplicator | UseCase Dependency | Create a DRAFT session from an earlier one with products, script and milestones | Presentation to Domain (A-F02-108) |
| 42 | SessionDuplicator | SessionRepository | Repository Dependency | Read one session record; insert the pending copy; finish the copy; discard a half-built copy | Domain to Data (SP-03, A-F02-214) |
| 43 | SessionDuplicator | SessionRulesLoader | UseCase Dependency | Resolve the effective rules of a spec and return the dictionary version to pin | Domain to Domain (A-F02-106) |
| 44 | SessionDuplicator | ProductRepository | Repository Dependency | Copy the products with new ids and the same pin codes; returns old id to new id | Domain to Data (A-F02-113) |
| 45 | AuthRepository | ProductRepository | Flow Subscription | Read the owner id (user id or guest) for the owner column | Data to Data (Flow, A-SP-14) |
| 46 | ProductRepository | TimeSource | UseCase Dependency | Read the current time for updated_at and deleted_at | Data to Core (SP-18) |
| 47 | ProductRepository | SyncEngine | Repository Dependency | Request a sync after a local write; no-op for guest, offline or LIVE | Data to Data (SP-14) |
| 48 | AuthRepository | SessionDuplicator | Flow Subscription | Read the owner id (user id or guest) for the owner column | Data to Domain (Flow, A-SP-14) |
| 49 | SessionDuplicator | EntitlementRepository | Repository Dependency | Ask whether the owner may save another script (Free: 3) | Domain to Data (SP-13) |
| 50 | SessionDuplicator | ScriptRepository | Repository Dependency | Copy the script and blocks to another session, mapping product ids; false when none | Domain to Data (A-F02-114) |
| 51 | ScriptRepository | ScriptDao | Persistence Dependency | Read the not-deleted script row of a session | Data to Data (A-F02-117) |
| 52 | ScriptRepository | TimeSource | UseCase Dependency | Read the current time for updated_at and deleted_at | Data to Core (SP-18) |
| 53 | ScriptRepository | SyncEngine | Repository Dependency | Request a sync after a local write; no-op for guest, offline or LIVE | Data to Data (SP-14) |
| 54 | SessionDuplicator | TimelineRepository | Repository Dependency | Copy the milestones to the duplicated session; returns the number copied | Domain to Data (SP-11) |
| 55 | EntitlementRepository | ScriptRepository | Repository Dependency | Count the saved scripts of an owner (all sessions, all sources) for the Free limit | Data to Data (A-F02-114) |
| 56 | ProductScreen | ProductViewModel | Presentation Dependency | Receive one user action of S05 | UI to Presentation (A-F02-103) |
| 57 | ProductEditor | ProductRepository | Repository Dependency | Insert a product with the next free pin code or update one | Domain to Data (A-F02-113) |
| 58 | ProductEditor | SessionRulesLoader | UseCase Dependency | Resolve the effective rules of a spec and return the dictionary version to pin | Domain to Domain (A-F02-106) |
| 59 | ScriptEditorScreen | ScriptEditorViewModel | Presentation Dependency | Receive one user action of S07 frame | UI to Presentation (A-F02-104) |
| 60 | AuthRepository | ScriptEditor | Flow Subscription | Read the owner id (user id or guest) for the owner column | Data to Domain (Flow, A-SP-14) |
| 61 | ScriptEditor | EntitlementRepository | Repository Dependency | Ask whether the owner may save another script (Free: 3) | Domain to Data (SP-13) |
| 62 | ScriptEditor | ScriptRepository | Repository Dependency | Insert a script with its blocks, emit ScriptSavedEvent, request a sync | Domain to Data (A-F02-114) |
| 63 | ScriptEditorViewModel | PreCheckService | UseCase Dependency | Scan typed text of the editor for forbidden phrases (inline hint) | Presentation to Domain (SP-12) |
| 64 | ScriptEditorViewModel | SessionTypeCatalog | UseCase Dependency | Build the blocks of a script from the type structure, a template text and the products | Presentation to Domain (A-F02-105) |
| 65 | ScriptEditorViewModel | ScriptImporter | UseCase Dependency | Import the clipboard text as a new script | Presentation to Domain (A-F02-111) |
| 66 | ScriptImporter | ClipboardGateway | Repository Dependency | Read the first clipboard text item; null when no text | Domain to Data (SP-18) |
| 67 | ClipboardGateway | ClipboardManager | Platform API Dependency | Read the primary clip while the app is in the foreground | Data to Platform |
| 68 | ScriptImporter | AppDispatchers | UseCase Dependency | Dispatcher for the CPU-bound rules and text splitting | Domain to Core (SP-18) |
| 69 | ScriptImporter | ScriptEditor | UseCase Dependency | Check the Free limit and store a new script (manual, template or import) | Domain to Domain (A-F02-110) |
| 70 | ScriptEditorScreen | Storage Access Framework (document picker) | Callback Dependency | Open the system document picker for the given MIME types | UI to Platform |
| 71 | ScriptImporter | FileGateway | Repository Dependency | Read a text file as strict UTF-8, strip the BOM, normalize CRLF to LF (blocking I/O: caller uses AppDispatchers.io) | Domain to Data (SP-18) |
| 72 | FileGateway | Storage Access Framework (document picker) | Platform API Dependency | Open the content of the file chosen by the user; no storage permission | Data to Platform |
| 73 | LiveEngine | SessionRepository | Repository Dependency | Read one session record | Domain to Data (SP-03) |
| 74 | ReportRepository | SessionRepository | Flow Subscription | Read one session record | Data to Data (Flow for observePhase; get and updatePhase are plain calls, A-SP-03) |
| 75 | DirectorClock | SessionRepository | Repository Dependency | Read the session config with the light product snapshot | Domain to Data (SP-03) |
| 76 | TeleprompterEngine | ScriptRepository | Repository Dependency | Read the blocks of the script of a session | Domain to Data (SP-03) |
| 77 | TimelineRepository | ProductRepository | Repository Dependency | Read the light product records of a session | Data to Data (SP-03) |
| 78 | DirectorClock | ProductRepository | Repository Dependency | Read the light product records of a session | Domain to Data (SP-03) |
| 79 | GuardianEngine | ProductRepository | Repository Dependency | Read the light product records of a session | Domain to Data (SP-03) |
| 80 | LocalDataManager | FileGateway | Repository Dependency | Read a text file as strict UTF-8, strip the BOM, normalize CRLF to LF (blocking I/O: caller uses AppDispatchers.io) | Data to Data (SP-18) |
| 81 | ScriptEditorScreen | PreCheckPanel | Presentation Dependency | The editing frame of S07 invokes the pre-check layer Composable of F04 and asks its mark transformation for each block field (UI to UI) | UI to UI (A-SP-38) |
| 82 | ScriptEditorScreen | PanicEditorPane | Presentation Dependency | The editing frame of S07 invokes the panic editor section Composable of F09 (UI to UI) | UI to UI (A-SP-38) |
| 83 | ProductEditor | DictionaryStore | Repository Dependency | Read the industry list of the installed dictionary for the selector of S05 | Domain to Data (SP-26) |
| 84 | AuthRepository | ScriptRepository | Flow Subscription | Read the owner id (user id or guest) for the owner column of the scripts row and of every script_blocks row | Data to Data (Flow, A-SP-14, A-F02-201) |
| 85 | SessionRepository | AppStartGate | UseCase Dependency | Wait until the app start has loaded the owner id and the plan | Data to Core (SP-29, A-SP-51) |
| 86 | ProductRepository | AppStartGate | UseCase Dependency | Wait until the app start has loaded the owner id and the plan | Data to Core (SP-29, A-SP-51) |
| 87 | ScriptRepository | AppStartGate | UseCase Dependency | Wait until the app start has loaded the owner id and the plan | Data to Core (SP-29, A-SP-51) |
| 88 | ScriptEditor | AppStartGate | UseCase Dependency | Wait until the app start has loaded the owner id and the plan | Domain to Core (SP-29, A-SP-51) |
| 89 | SessionDuplicator | AppStartGate | UseCase Dependency | Wait until the app start has loaded the owner id and the plan | Domain to Core (SP-29, A-SP-51) |
| 90 | SessionRulesLoader | AppStartGate | UseCase Dependency | Wait until the app start has loaded the plan and the personal keywords | Domain to Core (SP-29, A-SP-51) |
| 91 | SessionListScreen | AppNavHost | Presentation Dependency | Follow a Navigate effect of S03: create, open or resume a session | UI to UI (A-SP-28, A-F02-203) |
| 92 | SessionFormScreen | AppNavHost | Presentation Dependency | Follow the Navigate effect of S04 to S05 after a save | UI to UI (A-SP-28, A-F02-203) |
| 93 | ProductScreen | AppNavHost | Presentation Dependency | Follow the Navigate effect of S05 to S07 | UI to UI (A-SP-28, A-F02-203) |
| 94 | ScriptEditorScreen | AppNavHost | Presentation Dependency | Follow a Navigate effect of the S07 frame: the plan screen from the Free-limit notice, the timeline from the continue button | UI to UI (A-SP-28, A-SP-53, A-F02-203) |
| 95 | SessionListViewModel | LiveEngine | UseCase Dependency | Ask for the recoverable live session when S03 opens; decline the offer | Presentation to Domain (SP-31, A-SP-62) |
| 96 | PreCheckService | SessionRepository | Repository Dependency | Set DRAFT to READY after a pre-check through the single phase function | Domain to Data (SP-03) |
| 97 | CheckpointWriter | SessionRepository | Repository Dependency | Write the session phase of the live session through the single phase function | Domain to Data (SP-03) |
| 98 | SessionListViewModel | SessionRepository | Repository Dependency | Remove the rows of a duplicate that was killed before its last step, when S03 opens | Presentation to Data (A-F02-214) |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.setup.list | `SessionListViewModel.onEvent(event: SessionListUiEvent): Unit` | SessionListViewModel | SessionListScreen | Receive one user action of S03 | DESIGNED A-F02-101 |
| 2 | app.livedirector.ui.setup.list | `SessionListViewModel.uiState(): StateFlow<SessionListUiState>` | SessionListViewModel | SessionListScreen | Expose the state of S03 | DESIGNED A-F02-101 |
| 3 | app.livedirector.ui.setup.list | `SessionListViewModel.effects(): Flow<SessionListUiEffect>` | SessionListViewModel | SessionListScreen | Stream one-shot effects (navigation, notices, file picker) | DESIGNED A-F02-101 |
| 4 | app.livedirector.ui.setup.form | `SessionFormViewModel.onEvent(event: SessionFormUiEvent): Unit` | SessionFormViewModel | SessionFormScreen | Receive one user action of S04 | DESIGNED A-F02-102 |
| 5 | app.livedirector.ui.setup.form | `SessionFormViewModel.uiState(): StateFlow<SessionFormUiState>` | SessionFormViewModel | SessionFormScreen | Expose the state of S04 | DESIGNED A-F02-102 |
| 6 | app.livedirector.ui.setup.form | `SessionFormViewModel.effects(): Flow<SessionFormUiEffect>` | SessionFormViewModel | SessionFormScreen | Stream one-shot effects (navigation, notices, file picker) | DESIGNED A-F02-102 |
| 7 | app.livedirector.ui.setup.products | `ProductViewModel.onEvent(event: ProductUiEvent): Unit` | ProductViewModel | ProductScreen | Receive one user action of S05 | DESIGNED A-F02-103 |
| 8 | app.livedirector.ui.setup.products | `ProductViewModel.uiState(): StateFlow<ProductUiState>` | ProductViewModel | ProductScreen | Expose the state of S05 | DESIGNED A-F02-103 |
| 9 | app.livedirector.ui.setup.products | `ProductViewModel.effects(): Flow<ProductUiEffect>` | ProductViewModel | ProductScreen | Stream one-shot effects (navigation, notices, file picker) | DESIGNED A-F02-103 |
| 10 | app.livedirector.ui.setup.script | `ScriptEditorViewModel.onEvent(event: ScriptEditorUiEvent): Unit` | ScriptEditorViewModel | ScriptEditorScreen | Receive one user action of S07 frame | DESIGNED A-F02-104 |
| 11 | app.livedirector.ui.setup.script | `ScriptEditorViewModel.uiState(): StateFlow<ScriptEditorUiState>` | ScriptEditorViewModel | ScriptEditorScreen | Expose the state of S07 frame | DESIGNED A-F02-104 |
| 12 | app.livedirector.ui.setup.script | `ScriptEditorViewModel.effects(): Flow<ScriptEditorUiEffect>` | ScriptEditorViewModel | ScriptEditorScreen | Stream one-shot effects (navigation, notices, file picker) | DESIGNED A-F02-104 |
| 13 | app.livedirector.ui.setup.domain | `SessionTypeCatalog.types(): List<SessionTypeInfo>` | SessionTypeCatalog | SessionEditor | List the 3 MVP session types with their labels | DESIGNED A-F02-105 |
| 14 | app.livedirector.ui.setup.domain | `SessionTypeCatalog.defaultsOf(type: SessionType): SessionTypeDefaults` | SessionTypeCatalog | SessionFormViewModel | Block structure, panic set, sponsored option and rule set of a type | DESIGNED A-F02-105 |
| 15 | app.livedirector.ui.setup.domain | `SessionTypeCatalog.templatesOf(type: SessionType): List<TemplateInfo>` | SessionTypeCatalog | ScriptEditor | List the built-in templates of a type (at least 2) | DESIGNED A-F02-105 |
| 16 | app.livedirector.ui.setup.domain | `SessionTypeCatalog.buildBlocks(type: SessionType, templateId: String?, products: List<ProductRecord>): List<BlockDraft>` | SessionTypeCatalog | ScriptEditor, ScriptEditorViewModel | Build the blocks of a script from the type structure, a template text and the products | DESIGNED A-F02-105 |
| 17 | app.livedirector.ui.setup.domain | `suspend SessionRulesLoader.load(spec: RulesSpec): Result<RulesSummary>` | SessionRulesLoader | SessionEditor, SessionDuplicator, ProductEditor | Resolve the effective rules of a spec and return the dictionary version to pin | DESIGNED A-F02-106 |
| 18 | app.livedirector.ui.setup.domain | `suspend SessionEditor.load(sessionId: String?): Result<SessionFormData>` | SessionEditor | SessionFormViewModel | Load the form data of a new or an existing session | DESIGNED A-F02-107 |
| 19 | app.livedirector.ui.setup.domain | `suspend SessionEditor.save(draft: SessionDraft): Result<SaveSessionResult>` | SessionEditor | SessionFormViewModel | Validate and store a new or edited session and load its rules | DESIGNED A-F02-107 |
| 20 | app.livedirector.ui.setup.domain | `suspend SessionDuplicator.duplicate(sourceSessionId: String): Result<DuplicateOutcome>` | SessionDuplicator | SessionListViewModel | Create a DRAFT session from an earlier one with products, script and milestones | DESIGNED A-F02-108 |
| 21 | app.livedirector.ui.setup.domain | `suspend ProductEditor.context(sessionId: String): Result<ProductFormContext>` | ProductEditor | ProductViewModel | Provide the session categories and the category choices of the product form | DESIGNED A-F02-109 |
| 22 | app.livedirector.ui.setup.domain | `suspend ProductEditor.save(sessionId: String, draft: ProductDraft): Result<SaveProductResult>` | ProductEditor | ProductViewModel | Validate and store one product (add or edit) and add its category to the session | DESIGNED A-F02-109 |
| 23 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.context(sessionId: String): Result<ScriptContext>` | ScriptEditor | ScriptEditorViewModel | Provide session type, products, default blocks and templates for S07 | DESIGNED A-F02-110 |
| 24 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.saveNew(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptEditor | ScriptEditorViewModel, ScriptImporter | Check the Free limit and store a new script (manual, template or import) | DESIGNED A-SP-31 |
| 25 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.saveBlock(sessionId: String, blockId: String, text: String): Result<Unit>` | ScriptEditor | ScriptEditorViewModel | Store the new text of one block | DESIGNED A-SP-31 |
| 26 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.delete(sessionId: String): Result<Unit>` | ScriptEditor | ScriptEditorViewModel | Delete the script of a session and move READY back to DRAFT | DESIGNED A-F02-110 |
| 27 | app.livedirector.ui.setup.domain | `suspend ScriptEditor.reorder(sessionId: String, blockId: String, toIndex: Int): Result<Unit>` | ScriptEditor | ScriptEditorViewModel | Move one product block inside the range of the product blocks | DESIGNED A-F02-110 |
| 28 | app.livedirector.ui.setup.domain | `suspend ScriptImporter.importClipboard(sessionId: String): Result<SavedScript>` | ScriptImporter | ScriptEditorViewModel | Import the clipboard text as a new script | DESIGNED A-F02-111 |
| 29 | app.livedirector.ui.setup.domain | `suspend ScriptImporter.importFile(sessionId: String, uri: String): Result<SavedScript>` | ScriptImporter | ScriptEditorViewModel | Import a chosen .md or .txt file as a new script | DESIGNED A-F02-111 |
| 30 | app.livedirector.core.session | `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | SessionEditor, ProductEditor, SessionDuplicator, ScriptEditor, LiveEngine, ReportRepository | Read one session record | DESIGNED A-SP-03 |
| 31 | app.livedirector.core.session | `SessionRepository.observePhase(sessionId: String): Flow<SessionPhase>` | SessionRepository | SessionFormViewModel, ProductViewModel, ScriptEditorViewModel, ReportRepository | Observe the phase of a session | DESIGNED A-SP-03 |
| 32 | app.livedirector.core.session | `suspend SessionRepository.updatePhase(sessionId: String, to: SessionPhase): Result<Unit>` | SessionRepository | SessionEditor, ScriptEditor, ProductEditor, PreCheckService, CheckpointWriter, LiveEngine, ReportRepository | Change the phase; rejects an illegal transition (SRS 5.2) | DESIGNED A-SP-03 |
| 33 | app.livedirector.core.session | `suspend SessionRepository.config(sessionId: String): SessionConfig` | SessionRepository | ScriptEditor, DirectorClock | Read the session config with the light product snapshot | DESIGNED A-SP-03 |
| 34 | app.livedirector.core.script | `suspend ScriptRepository.blocks(sessionId: String): List<ScriptBlock>` | ScriptRepository | ScriptEditor, TeleprompterEngine | Read the blocks of the script of a session | DESIGNED A-SP-03 |
| 35 | app.livedirector.core.script | `ScriptRepository.savedEvents(): SharedFlow<ScriptSavedEvent>` | ScriptRepository | PreCheckService | Emit an event after a script or block is stored; collectors never block it; no replay, so F04 reads the current script through `ScriptRepository.observeScript` when its panel opens (A-SP-31) | DESIGNED A-SP-03 |
| 36 | app.livedirector.core.product | `suspend ProductRepository.products(sessionId: String): List<ProductRecord>` | ProductRepository | ScriptEditor, TimelineRepository, DirectorClock, GuardianEngine | Read the light product records of a session | DESIGNED A-SP-03 |
| 37 | app.livedirector.core.session | `SessionRepository.observeSessions(): Flow<List<SessionSummary>>` | SessionRepository | SessionListViewModel | Stream the sessions of the current owner, re-emitted on every change | DESIGNED A-F02-112 |
| 38 | app.livedirector.core.session | `suspend SessionRepository.create(draft: SessionDraft, dictVersion: Int): Result<LiveSessionRecord>` | SessionRepository | SessionEditor, SessionDuplicator | Insert a DRAFT session with privacy mode ON and stamp owner, time and dirty flag; a draft with copyPending = true stays hidden and requests no sync (A-F02-214) | DESIGNED A-F02-112 |
| 39 | app.livedirector.core.session | `suspend SessionRepository.update(sessionId: String, draft: SessionDraft, dictVersion: Int): Result<LiveSessionRecord>` | SessionRepository | SessionEditor | Update the form fields of a session and its pinned dictionary version | DESIGNED A-F02-112 |
| 40 | app.livedirector.core.session | `suspend SessionRepository.addCategory(sessionId: String, category: String, dictVersion: Int): Result<Unit>` | SessionRepository | ProductEditor | Add one category to a session and pin the dictionary version of the reloaded rules in the same write (A-F02-146, A-F02-206) | DESIGNED A-F02-112 |
| 41 | app.livedirector.core.session | `suspend SessionRepository.discard(sessionId: String): Result<Unit>` | SessionRepository | SessionDuplicator | Soft-delete a half-built session with its products and scripts | DESIGNED A-F02-112 |
| 42 | app.livedirector.core.product | `ProductRepository.observe(sessionId: String): Flow<List<ProductDetail>>` | ProductRepository | ProductViewModel | Stream the products of a session, re-emitted on every change | DESIGNED A-SP-31 |
| 43 | app.livedirector.core.product | `suspend ProductRepository.save(sessionId: String, draft: ProductDraft): Result<ProductDetail>` | ProductRepository | ProductEditor | Insert a product with the next free pin code or update one | DESIGNED A-F02-113 |
| 44 | app.livedirector.core.product | `suspend ProductRepository.copyAll(fromSessionId: String, toSessionId: String): Result<Map<String, String>>` | ProductRepository | SessionDuplicator | Copy the products with new ids and the same pin codes; returns old id to new id | DESIGNED A-F02-113 |
| 45 | app.livedirector.core.script | `ScriptRepository.observeScript(sessionId: String): Flow<ScriptWithBlocks?>` | ScriptRepository | ScriptEditorViewModel | Stream the script of a session with its blocks (F04 also reads it when the pre-check panel opens) | DESIGNED A-SP-31 |
| 46 | app.livedirector.core.script | `suspend ScriptRepository.countSaved(ownerId: String): Int` | ScriptRepository | EntitlementRepository | Count the saved scripts of an owner (all sessions, all sources) for the Free limit | DESIGNED A-SP-31 |
| 47 | app.livedirector.core.script | `suspend ScriptRepository.saveScript(sessionId: String, draft: ScriptDraft): Result<SavedScript>` | ScriptRepository | ScriptEditor | Insert a script with its blocks, emit ScriptSavedEvent, request a sync | DESIGNED A-SP-31 |
| 48 | app.livedirector.core.script | `suspend ScriptRepository.updateBlock(blockId: String, text: String): Result<Unit>` | ScriptRepository | ScriptEditor | Update the text of one block and emit ScriptSavedEvent | DESIGNED A-SP-31 |
| 49 | app.livedirector.core.script | `suspend ScriptRepository.deleteScript(sessionId: String): Result<Unit>` | ScriptRepository | ScriptEditor | Soft-delete the script of a session with all its blocks | DESIGNED A-F02-114 |
| 50 | app.livedirector.core.script | `suspend ScriptRepository.reorderBlocks(sessionId: String, orderedBlockIds: List<String>): Result<Unit>` | ScriptRepository | ScriptEditor | Renumber order_idx of the blocks in the given order | DESIGNED A-F02-114 |
| 51 | app.livedirector.core.script | `suspend ScriptRepository.copyScript(fromSessionId: String, toSessionId: String, productIdMap: Map<String, String>): Result<Boolean>` | ScriptRepository | SessionDuplicator | Copy the script and blocks to another session, mapping product ids; false when none | DESIGNED A-F02-114 |
| 52 | app.livedirector.core.session | `suspend SessionDao.byId(sessionId: String): SessionEntity?` | SessionDao | SessionRepository | Read one not-deleted session row | DESIGNED A-F02-115 |
| 53 | app.livedirector.core.session | `SessionDao.observeAll(ownerId: String): Flow<List<SessionEntity>>` | SessionDao | SessionRepository | Observe the not-deleted session rows of an owner; rows with copy_pending = 1 are not listed (A-F02-214) | DESIGNED A-F02-115 |
| 54 | app.livedirector.core.session | `SessionDao.observePhase(sessionId: String): Flow<String>` | SessionDao | SessionRepository | Observe the phase column of a session | DESIGNED A-F02-115 |
| 55 | app.livedirector.core.session | `suspend SessionDao.upsert(entity: SessionEntity): Unit` | SessionDao | SessionRepository | Insert one new session row (a new session or a pending copy); an existing row is changed only by the column-wise updates below (A-F02-206) | DESIGNED A-F02-115 |
| 56 | app.livedirector.core.session | `suspend SessionDao.setPhase(sessionId: String, phase: String, nowMs: Long): Int` | SessionDao | SessionRepository | Set the phase column, stamp time and dirty; returns rows changed | DESIGNED A-F02-115 |
| 57 | app.livedirector.core.session | `suspend SessionDao.softDeleteTree(sessionId: String, nowMs: Long): Unit` | SessionDao | SessionRepository | Mark a session and its products, scripts and blocks deleted in one transaction | DESIGNED A-F02-115 |
| 58 | app.livedirector.core.product | `suspend ProductDao.items(sessionId: String): List<ProductEntity>` | ProductDao | SessionRepository, ProductRepository | Read the not-deleted product rows of a session | DESIGNED A-F02-116 |
| 59 | app.livedirector.core.product | `ProductDao.observe(sessionId: String): Flow<List<ProductEntity>>` | ProductDao | ProductRepository | Observe the not-deleted product rows of a session | DESIGNED A-F02-116 |
| 60 | app.livedirector.core.product | `suspend ProductDao.insertWithNextPin(entity: ProductEntity): ProductEntity` | ProductDao | ProductRepository | Insert a row with the next free pin code SPn in one transaction | DESIGNED A-F02-116 |
| 61 | app.livedirector.core.product | `suspend ProductDao.update(entity: ProductEntity): Unit` | ProductDao | — | Update one product row (edit path of a saved product; no SRS scenario edits a product, A-F02-116) | DESIGNED A-F02-116 |
| 62 | app.livedirector.core.product | `suspend ProductDao.insertAll(entities: List<ProductEntity>): Unit` | ProductDao | ProductRepository | Insert several rows in one transaction (used by the copy) | DESIGNED A-F02-116 |
| 63 | app.livedirector.core.script | `suspend ScriptDao.blocks(sessionId: String): List<ScriptBlockEntity>` | ScriptDao | ScriptRepository | Read the not-deleted block rows of the script of a session | DESIGNED A-F02-117 |
| 64 | app.livedirector.core.script | `ScriptDao.observe(sessionId: String): Flow<ScriptWithBlocksEntity?>` | ScriptDao | ScriptRepository | Observe the script row with its blocks | DESIGNED A-F02-117 |
| 65 | app.livedirector.core.script | `suspend ScriptDao.countSaved(ownerId: String): Int` | ScriptDao | ScriptRepository | Count the not-deleted script rows of an owner | DESIGNED A-F02-117 |
| 66 | app.livedirector.core.script | `suspend ScriptDao.scriptOf(sessionId: String): ScriptEntity?` | ScriptDao | ScriptRepository | Read the not-deleted script row of a session | DESIGNED A-F02-117 |
| 67 | app.livedirector.core.script | `suspend ScriptDao.insertScript(script: ScriptEntity, blocks: List<ScriptBlockEntity>): Unit` | ScriptDao | ScriptRepository | Insert a script row and its block rows in one transaction | DESIGNED A-F02-117 |
| 68 | app.livedirector.core.script | `suspend ScriptDao.updateBlockText(blockId: String, text: String, nowMs: Long): Int` | ScriptDao | ScriptRepository | Update the text of one block, stamp time and dirty; returns rows changed | DESIGNED A-F02-117 |
| 69 | app.livedirector.core.script | `suspend ScriptDao.softDeleteScript(sessionId: String, nowMs: Long): Int` | ScriptDao | ScriptRepository | Mark the script and all its blocks deleted in one transaction | DESIGNED A-F02-117 |
| 70 | app.livedirector.core.script | `suspend ScriptDao.updateOrder(sessionId: String, orderedBlockIds: List<String>, nowMs: Long): Unit` | ScriptDao | ScriptRepository | Set order_idx 0..n-1 of the blocks in the given order in one transaction | DESIGNED A-F02-117 |
| 71 | app.livedirector.core.file | `FileGateway.readText(uri: String, maxBytes: Long): Result<TextContent>` | FileGateway | ScriptImporter, LocalDataManager | Read a text file as strict UTF-8, strip the BOM, normalize CRLF to LF (blocking I/O: caller uses AppDispatchers.io) | DESIGNED A-SP-18 |
| 72 | app.livedirector.core.file | `FileGateway.writeText(uri: String, content: String): Result<Unit>` | FileGateway | LocalDataManager | Write text to a Uri (used by F01) | DESIGNED A-SP-18 |
| 73 | app.livedirector.core.clip | `ClipboardGateway.readText(): String?` | ClipboardGateway | ScriptImporter | Read the first clipboard text item; null when no text | DESIGNED A-SP-18 |
| 74 | app.livedirector.core.clip | `ClipboardGateway.writeText(label: String, text: String): Unit` | ClipboardGateway | — | Write a labelled text to the clipboard (used by F14) | DESIGNED A-SP-18 |
| 75 | android.content | `ContentResolver.openInputStream(uri: Uri): InputStream?` | Storage Access Framework (document picker) | FileGateway | Open the content of the file chosen by the user; no storage permission | ANDROID |
| 76 | android.content | `ClipboardManager.getPrimaryClip(): ClipData?` | ClipboardManager | ClipboardGateway | Read the primary clip while the app is in the foreground | ANDROID |
| 77 | androidx.activity.result | `ActivityResultLauncher.launch(input: Array<String>): Unit` | Storage Access Framework (document picker) | ScriptEditorScreen | Open the system document picker for the given MIME types | ANDROID |
| 78 | androidx.activity.result | `ActivityResultCallback.onActivityResult(result: Uri?): Unit` | ScriptEditorScreen | Storage Access Framework (document picker) | Receive the chosen Uri, or null when the user closes the picker | ANDROID |
| 79 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | SessionRulesLoader | Build the effective rules (BR-001 plus personal keywords) | DESIGNED A-SP-06 |
| 80 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | SessionRulesLoader | Read the installed dictionary snapshot with its version | DESIGNED A-SP-07 |
| 81 | app.livedirector.core.keywords | `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` | PersonalKeywordStore | SessionRulesLoader | Read the personal keywords of the current owner | DESIGNED A-SP-15 |
| 82 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | SessionRulesLoader | Read the plan of the owner for RulesQuery.plan | DESIGNED A-SP-13 |
| 83 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canSaveScript(ownerId: String): QuotaDecision` | EntitlementRepository | SessionDuplicator, ScriptEditor | Ask whether the owner may save another script (Free: 3) | DESIGNED A-SP-13 |
| 84 | app.livedirector.live.precheck | `suspend PreCheckService.scanText(sessionId: String, text: String): Result<List<MatchHit>>` | PreCheckService | ScriptEditorViewModel | Scan typed text of the editor for forbidden phrases (inline hint); a failure `IndexNotReady` after at most 3 s means "not checked": the hint line shows the text of the key `precheck_not_checked` of F04 ("Chưa kiểm tra được kịch bản.") and the text is never treated as clean (A-SP-51, A-F02-202, A-F02-220) | DESIGNED A-SP-51 |
| 85 | app.livedirector.core.timeline | `suspend TimelineRepository.copyItems(fromSessionId: String, toSessionId: String): Result<Int>` | TimelineRepository | SessionDuplicator | Copy the milestones to the duplicated session; returns the number copied | DESIGNED A-SP-11 |
| 86 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | SessionRepository, ProductRepository, ScriptRepository, SessionDuplicator, ScriptEditor | Read the owner id (user id or guest) for the owner column | DESIGNED A-SP-14 |
| 87 | app.livedirector.sync | `SyncEngine.requestSync(reason: SyncReason): Unit` | SyncEngine | SessionRepository, ProductRepository, ScriptRepository | Request a sync after a local write; no-op for guest, offline or LIVE | DESIGNED A-SP-14 |
| 88 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | SessionRepository, ProductRepository, ScriptRepository | Read the current time for updated_at and deleted_at | DESIGNED A-SP-18 |
| 89 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | SessionListViewModel | Dispatcher for ViewModel work | DESIGNED A-SP-18 |
| 90 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | SessionRepository, ScriptImporter | Dispatcher for Room and file work | DESIGNED A-SP-18 |
| 91 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | ScriptImporter | Dispatcher for the CPU-bound rules and text splitting | DESIGNED A-SP-18 |
| 92 | app.livedirector.dict | `DictionaryStore.categories(): List<String>` | DictionaryStore | SessionEditor, ProductEditor | Read the industry list of the installed dictionary for the selectors of S04 and S05 | DESIGNED A-SP-41 |
| 93 | app.livedirector.ui.precheck | `PreCheckPanel.render(sessionId: String): Unit` | PreCheckPanel | ScriptEditorScreen | Draw the pre-check layer of S07 (Composable hosted by the editing frame) | DESIGNED A-SP-38 |
| 94 | app.livedirector.ui.live.panic.editor | `PanicEditorPane.render(sessionId: String): Unit` | PanicEditorPane | ScriptEditorScreen | Draw the panic editor section of S07 (Composable hosted by the editing frame) | DESIGNED A-SP-38 |
| 95 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | SessionRepository, ProductRepository, ScriptRepository, ScriptEditor, SessionDuplicator, SessionRulesLoader | Wait until the app start has loaded the owner id and the plan; returns at once when ready, otherwise after at most 2 s (the defaults are then used) | DESIGNED A-SP-51 |
| 96 | app.livedirector.ui.nav | `AppNavHost.navigate(route: String, sessionId: String?): Unit` | AppNavHost | SessionListScreen, SessionFormScreen, ProductScreen, ScriptEditorScreen | Open a screen by route (sessions, session_edit, products, script_edit, timeline, prelive, plan, report) with an optional session id; a screen calls it when it follows a Navigate effect | DESIGNED A-SP-28 |
| 97 | app.livedirector.live | `suspend LiveEngine.recoverableSession(): RecoverableOffer?` | LiveEngine | SessionListViewModel | Ask whether a crashed live session can be resumed; the offer is returned after F10 restored the audio settings; null = no offer (SP-31) | DESIGNED A-SP-62 |
| 98 | app.livedirector.live | `suspend LiveEngine.declineResume(sessionId: String): Result<Unit>` | LiveEngine | SessionListViewModel | Decline the recovery offer of S03: the session is abandoned and its audio backup is deleted (F10 row of the offer; not a shared port) | DESIGNED A-F02-205 |
| 99 | app.livedirector.core.session | `suspend SessionRepository.discardUnfinishedCopies(): Result<Int>` | SessionRepository | SessionListViewModel | Soft-delete the rows of a duplicate that was killed before `finishCopy`; returns the number of sessions removed | DESIGNED A-F02-214 |
| 100 | app.livedirector.core.session | `suspend SessionRepository.finishCopy(sessionId: String): Result<Unit>` | SessionRepository | SessionDuplicator | Make a pending copy visible and mark its tree dirty, then request one sync for the whole tree | DESIGNED A-F02-214 |
| 101 | app.livedirector.core.session | `suspend SessionDao.discardUnfinishedCopies(ownerId: String, nowMs: Long): Int` | SessionDao | SessionRepository | Soft-delete the pending session rows of the owner with their products, scripts and blocks in one transaction; returns the number of sessions | DESIGNED A-F02-214 |
| 102 | app.livedirector.core.session | `suspend SessionDao.clearCopyPending(sessionId: String, nowMs: Long): Int` | SessionDao | SessionRepository | Set copy_pending = 0 and dirty = 1 on the session, its products, scripts and blocks in one transaction | DESIGNED A-F02-214 |
| 103 | app.livedirector.core.session | `suspend SessionDao.updateForm(sessionId: String, title: String, platform: String, sessionType: String, categories: String, plannedMinutes: Int, sponsored: Boolean, dictVersion: Int, nowMs: Long): Int` | SessionDao | SessionRepository | Update the form columns of one session row and set dirty = 1; phase, privacy mode and execution data are not written (A-F02-206) | DESIGNED A-F02-206 |
| 104 | app.livedirector.core.session | `suspend SessionDao.appendCategory(sessionId: String, category: String, dictVersion: Int, nowMs: Long): Int` | SessionDao | SessionRepository | One transaction: read the categories column, append the category when absent, set dict_version and dirty = 1 | DESIGNED A-F02-206 |
| 105 | app.livedirector.ui.precheck | `PreCheckPanel.markTransformation(blockId: String): VisualTransformation` | PreCheckPanel | ScriptEditorScreen | Give the text field of a block the marks of the report as styled ranges; the frame applies it only while the field text equals the stored text (A-F02-219) | DESIGNED A-F02-219 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| SessionDraft | sessionId: String? (null = new session), title: String, platform: Platform, sessionType: SessionType, categories: List<String>, plannedMinutes: Int, sponsored: Boolean, copyPending: Boolean = false (true only for the draft of a duplicate: the row stays hidden and requests no sync until finishCopy; A-F02-214) | SessionEditor.save, SessionRepository.create, SessionRepository.update |
| SessionSummary | sessionId: String, title: String, platform: Platform, sessionType: SessionType, phase: SessionPhase, plannedMinutes: Int, updatedAtMs: Long | SessionRepository.observeSessions |
| SessionTypeInfo | type: SessionType, label: String ("Bán hàng", "Review", "Chia sẻ kiến thức") | SessionTypeCatalog.types |
| SessionTypeDefaults | type: SessionType, blockStructure: List<BlockSlot>, panicSetCode: String, panicLabels: List<String> (a copy of the SRS labels for S04; F09 owns the button content and S04 and S10 must show the same labels: a SWE.4 check; A-F02-132), timelineFrameCode: String, sponsoredOption: Boolean, productsRequired: Boolean, ruleSet: RuleSetKind | SessionTypeCatalog.defaultsOf |
| BlockSlot | blockType: String, label: String, perProduct: Boolean, repeatable: Boolean | inner type of the other types |
| RuleSetKind | enum FULL, MEDICAL_CLAIMS_KEPT, DISCLOSURE_WHEN_SPONSORED | inner type of the other types |
| TemplateInfo | templateId: String, type: SessionType, title: String | SessionTypeCatalog.templatesOf |
| BlockDraft | blockType: String, name: String? (kept in flags), productId: String?, text: String, autoReplaced: Boolean = false (kept in flags as auto_replaced; set by F03 when the server filter replaced a phrase of the block; A-SP-31, A-F02-151) | SessionTypeCatalog.buildBlocks, ScriptDraft |
| RulesSpec | platform: Platform, categories: List<String>, sessionType: SessionType, sponsored: Boolean (copied into `RulesQuery.sponsored`, A-SP-38, A-F02-154) | SessionRulesLoader.load |
| RulesSummary | dictVersion: Int, entryCount: Int, mandatoryPhrases: List<String>, plan: Plan (the plan the query was built with, so that the caller does not read it again; A-F02-215) | SessionRulesLoader.load |
| SessionFormData | session: LiveSessionRecord?, types: List<SessionTypeInfo>, categoryChoices: List<String> (from `DictionaryStore.categories()`, A-F02-153), presetMinutes: List<Int> (30, 60, 90, 120), customMinRange: IntRange (10..240) | SessionEditor.load |
| SaveSessionResult | session: LiveSessionRecord, rules: RulesSummary, phaseReset: Boolean, liveLimitNotice: Boolean (true when the plan is Free and plannedMinutes is above 30: a non-blocking notice only, the limit is checked at LIVE; A-F02-215) | SessionEditor.save |
| DuplicateOutcome | newSessionId: String, productCount: Int, scriptCopied: Boolean, milestoneCount: Int | SessionDuplicator.duplicate |
| ProductFormContext | sessionCategories: List<String>, categoryChoices: List<String> (from `DictionaryStore.categories()`, A-F02-153), adApprovalRequiredFor: String ("tpbvsk") | ProductEditor.context |
| ProductDraft | productId: String? (null = new), name: String, category: String, listPrice: Long, livePrice: Long, gift: String, usps: List<String> (2 to 3), dealQty: Int?, hasAdApproval: Boolean? (null = unanswered) | ProductEditor.save, ProductRepository.save |
| ProductDetail | id: String, sessionId: String, pinCode: String, name: String, category: String, listPrice: Long, livePrice: Long, gift: String, usps: List<String>, dealQty: Int?, hasAdApproval: Boolean | ProductRepository.observe, ProductRepository.save |
| SaveProductResult | product: ProductDetail, categoryAdded: Boolean, rules: RulesSummary? | ProductEditor.save |
| ScriptContext | sessionId: String, sessionType: SessionType, products: List<ProductRecord>, defaultBlocks: List<BlockDraft>, templates: List<TemplateInfo>, hasScript: Boolean | ScriptEditor.context |
| ScriptDraft | source: ScriptSource, tone: String? = null, modelName: String? = null, blocks: List<BlockDraft> (tone and modelName are set by F03 for an AI script and stored in `scripts.tone` and `scripts.model_name`; manual, template and import scripts leave them null; A-SP-31, A-F02-151) | ScriptEditor.saveNew, ScriptRepository.saveScript |
| SavedScript | scriptId: String, sessionId: String, source: ScriptSource, blockCount: Int | ScriptEditor.saveNew, ScriptImporter.importClipboard, ScriptImporter.importFile, ScriptRepository.saveScript |
| ScriptWithBlocks | scriptId: String, sessionId: String, source: ScriptSource, tone: String?, modelName: String?, blocks: List<ScriptBlockDetail> | ScriptRepository.observeScript |
| ScriptBlockDetail | id: String, orderIdx: Int, blockType: String, name: String?, productId: String?, text: String, autoReplaced: Boolean | inner type of the other types |
| TextContent | text: String, byteCount: Int, hadBom: Boolean (shared type SP-18, owner F02) | FileGateway.readText |
| SessionEntity | sessionId: String, ownerId: String, title: String, platform: String, sessionType: String, categories: String (JSON array), plannedMinutes: Int, dictVersion: Int, phase: String, sponsored: Boolean, privacyMode: Boolean, startedAtMs: Long?, endedAtMs: Long?, actualSeconds: Int?, executionRate: Double?, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean, copyPending: Boolean (columns beyond SRS 7.1: A-F02-134, A-F02-138, A-F02-214) | SessionDao.byId, SessionDao.observeAll, SessionDao.upsert |
| ProductEntity | id: String, sessionId: String, ownerId: String, pinCode: String, name: String, category: String, listPrice: Long, livePrice: Long, gift: String, usps: String (JSON array), dealQty: Int?, hasAdApproval: Boolean, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean | ProductDao.items, ProductDao.observe, ProductDao.insertWithNextPin, ProductDao.update, ProductDao.insertAll |
| ScriptEntity | id: String, sessionId: String, ownerId: String, source: String, tone: String?, modelName: String?, createdAtMs: Long, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean | ScriptDao.scriptOf, ScriptDao.insertScript |
| ScriptBlockEntity | id: String, scriptId: String, ownerId: String, orderIdx: Int, blockType: String, productId: String?, text: String, flags: String (JSON, holds the block name and the auto_replaced flag: A-F02-134, A-F02-151), updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean | ScriptDao.blocks, ScriptDao.insertScript |
| ScriptWithBlocksEntity | script: ScriptEntity, blocks: List<ScriptBlockEntity> (Room relation, ordered by orderIdx) | ScriptDao.observe |
| SessionError | sealed: NameRequired, CategoryRequired, DurationOutOfRange(min: Int, max: Int), SponsoredNotAllowed, NotFound, StorageFailed(cause: String) | Result.failure of SessionEditor, SessionRepository |
| ProductError | sealed: NameRequired, UspMinTwo, UspMaxThree, AdApprovalRequired, PriceInvalid, NotFound, StorageFailed(cause: String) | Result.failure of ProductEditor, ProductRepository |
| ScriptError | sealed: FreeLimitReached, DropOutsideRange, NotFound, ReadOnlyPhase, StorageFailed(cause: String) | Result.failure of ScriptEditor, ScriptRepository |
| ImportError | sealed: ClipboardEmpty, EmptyFile, TooLarge, BadEncoding, FreeLimitReached, StorageFailed(cause: String) | Result.failure of ScriptImporter |
| FileReadError | sealed: TooLarge(maxBytes: Long), BadEncoding, Unreadable | Result.failure of FileGateway.readText |
| FilePickerKind | enum TEXT_MD_TXT (the document picker for .md and .txt files) | LaunchFilePicker effect |
| ScriptSource (shared) | enum AI, TEMPLATE, MANUAL, IMPORTED (SP-03; F02 stores an imported script as MANUAL, A-F02-126) | inner type of the other types |
| SessionListUiState | rows: List<SessionRowUi>, busy: Boolean, empty: Boolean, loading: Boolean (true until the first rows and the offer arrive), offer: RecoverableOffer? (the recovery offer "Tiếp tục phiên", null = none; A-SP-62, A-F02-205) | SessionListViewModel.uiState |
| SessionRowUi | sessionId: String, title: String, platform: Platform, typeLabel: String, phase: SessionPhase, plannedMinutes: Int | SessionListUiState |
| SessionListUiEvent | sealed: CreateClicked, OpenClicked(sessionId: String), DuplicateClicked(sessionId: String), ResumeOfferClicked(sessionId: String), DeclineOfferClicked(sessionId: String), HistoryClicked (top-bar item "Lịch sử"; A-SP-68) | SessionListViewModel.onEvent |
| SessionListUiEffect | sealed: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String) | SessionListViewModel.effects |
| SessionFormUiState | form: SessionDraft, types: List<SessionTypeInfo>, defaults: SessionTypeDefaults?, categoryChoices: List<String>, errors: Map<String, String> (field to messageKey), editable: Boolean (false until the first phase arrives from observePhase, A-F02-212), busy: Boolean | SessionFormViewModel.uiState |
| SessionFormUiEvent | sealed: TitleChanged(text: String), PlatformChanged(platform: Platform), TypeSelected(type: SessionType), CategoriesChanged(categories: List<String>), MinutesChanged(minutes: Int), SponsoredChanged(on: Boolean), SaveClicked | SessionFormViewModel.onEvent |
| SessionFormUiEffect | sealed: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String) | SessionFormViewModel.effects |
| ProductUiState | products: List<ProductDetail>, form: ProductFormState?, categoryChoices: List<String>, editable: Boolean (false until the first phase arrives, A-F02-212), busy: Boolean, addUspEnabled: Boolean | ProductViewModel.uiState |
| ProductFormState | draft: ProductDraft, errors: Map<String, String> (field to messageKey) | ProductUiState |
| ProductUiEvent | sealed: OpenAddForm, OpenEditForm(productId: String), FieldChanged(field: String, value: String), AddUspClicked, SaveProduct, DismissForm, NextClicked | ProductViewModel.onEvent |
| ProductUiEffect | sealed: ShowSnackbar(messageKey: String), Navigate(route: String, sessionId: String?) (script_edit after NextClicked) | ProductViewModel.effects |
| ScriptEditorUiState | script: ScriptWithBlocks?, blocks: List<BlockDraft> (editor rows), templates: List<TemplateInfo>, hint: String? (text of the hint line; null only after a completed scan without a hit; after a failed scan it is the text of the key `precheck_not_checked` of F04, A-F02-220), importMenuOpen: Boolean, showImportEntry: Boolean (true only when the session has no script), editable: Boolean (false until the first phase arrives, A-F02-212), busy: Boolean | ScriptEditorViewModel.uiState |
| ScriptEditorUiEvent | sealed: BlockTextChanged(blockId: String, text: String), SaveScript, SaveBlock(blockId: String, text: String), DeleteScript, BlockMoved(blockId: String, toIndex: Int), TemplateChosen(templateId: String), ImportMenuToggled, PasteClicked, ChooseFileClicked, FileChosen(uri: String), FilePickerClosed, UpgradeClicked (the action "Nâng cấp" of the Free-limit notice; A-SP-53), ContinueClicked | ScriptEditorViewModel.onEvent |
| ScriptEditorUiEffect | sealed: ShowSnackbar(messageKey: String), LaunchFilePicker(kind: FilePickerKind), Navigate(route: String, sessionId: String?) (plan, null after UpgradeClicked; timeline after ContinueClicked) | ScriptEditorViewModel.effects |
| Platform (shared type, owner F02; declared in package `app.livedirector.matcher.model`, A-SP-66) | enum TIKTOK, SHOPEE, FACEBOOK, OTHER (stored and shown as tiktok, shopee, facebook, khac); OTHER was added for Q-if-F05-03 and matches only the dictionary rows of platform all (A-F02-155) | LiveSessionRecord, SessionConfig, SessionDraft, SessionSummary, RulesSpec |
| RecoverableOffer (shared, owner F10, v1.2) | sessionId: String, title: String, elapsedSec: Int (SP-31) | SessionListUiState, LiveEngine.recoverableSession |
| Shared types used | (defined in `shared_ports.md` section 2): LiveSessionRecord, SessionConfig, ScriptBlock, ScriptSavedEvent, ProductRecord, ProductRef (owner F02, fields added by F02: LiveSessionRecord.sponsored, SessionConfig.sponsored, ScriptBlock.name and ScriptBlock.autoReplaced, A-F02-134, A-F02-151); SessionPhase (F10); SessionType (with Platform declared in `app.livedirector.matcher.model`, A-SP-66); DictionarySnapshot (F12); RulesQuery (F05, with the field sponsored, A-SP-38), EffectiveRules, PersonalKeyword (F05, F14); Entitlement, Plan, QuotaDecision (F13); SyncReason (F01); MatchHit (F05); NavTarget (route, sessionId?; the pair of arguments of AppNavHost.navigate) | The interfaces of 2.4 that carry a shared type |

UI messages quoted verbatim from the SRS (keys are the `messageKey` values; the texts belong to the UI resources, NFR-MAINT-001 of the SRS):

| Key | Text | Shown when |
| --- | --- | --- |
| free_limit_reached | Vượt giới hạn gói Free | A new script (manual, template or import) is refused because the owner of the records already holds 3 saved scripts on the Free plan (the same text for the 3 routes, A-F02-141) |
| import_clipboard_empty | Chưa có văn bản để dán | The clipboard holds no text or only whitespace when "Dán văn bản" is tapped |
| import_empty_file | Tệp trống | The file has 0 bytes, only whitespace or only heading lines (0 sentences) |
| import_too_large | Tệp quá lớn | The file or the pasted text is above 1,048,576 bytes or above 300 sentences (the text is never cut) |
| import_bad_encoding | Không đọc được tệp (sai mã hóa) | The file is not strict UTF-8 text (for example UTF-16 or a binary file named .txt) |
| name_required | (no SRS text; wording outside the SRS, A-F02-141) | The session name is empty |
| category_required | (no SRS text; wording outside the SRS, A-F02-141) | A session is saved with 0 categories |
| duration_out_of_range | (no SRS text; wording outside the SRS, A-F02-141) | A custom duration is outside 10 to 240 minutes |
| usp_min_two | (no SRS text; wording outside the SRS, A-F02-141) | A product is saved with fewer than 2 USPs |
| ad_approval_required | (no SRS text; wording outside the SRS, A-F02-141) | A tpbvsk product is saved with the advertising approval flag unanswered |
| script_not_copied_free_limit | (no SRS text; wording outside the SRS, A-F02-141) | A session is duplicated at the Free limit and its script is not copied |
| storage_failed | (no SRS text; wording outside the SRS, A-F02-141) | A write to the local database fails, including a duplicate or a delete that returns a failure |
| upgrade_action | Nâng cấp (string chưa có trong SRS, A-F02-217) | Action of the snackbar `free_limit_reached`; it opens the plan screen (A-SP-53) |
| free_live_limit_notice | (no SRS text; string chưa có trong SRS, wording outside the SRS, A-F02-217) | A Free user saves a session of more than 30 minutes: a non-blocking notice that the limit applies at LIVE (A-F02-215) |
| resume_offer_action | Tiếp tục phiên (text of F10; string chưa có trong SRS, A-F02-217) | Offer of S03 for a crashed live session (A-SP-62) |
| resume_offer_decline | Bỏ phiên (string chưa có trong SRS, A-F02-217) | Second action of the offer: decline it |
| products_next_action | Tiếp theo (string chưa có trong SRS, A-F02-217) | Button of S05 that opens S07 |
| script_continue_action | Tiếp tục (string chưa có trong SRS, A-F02-217) | Button of S07 that opens the timeline S08 |

UI labels quoted verbatim from the SRS:

| Label | Use |
| --- | --- |
| Nhập kịch bản | Button of S07 that opens the import menu |
| Dán văn bản | Menu choice that reads the clipboard |
| Chọn tệp | Menu choice that opens the document picker for .md and .txt files |
| Nội dung | Name of the default block of an imported script |
| Bán hàng / Review / Chia sẻ kiến thức | Labels of the 3 session types of the selector |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-UI-SETUP | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 93, 94, 96, 105 | Forms and lists of S03, S04, S05 and S07 go through onEvent, uiState and effects of the four ViewModels; the use cases behind them are rows of SessionEditor, SessionDuplicator, ProductEditor, ScriptEditor and ScriptImporter; the S07 frame hosts the pre-check layer (F04) and the panic editor (F09) by the render calls 93 and 94 (A-SP-38); a screen follows a Navigate effect through `AppNavHost.navigate` (96, A-F02-203) |
| IF-LOCALDB | 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 85, 95, 99, 100, 101, 102, 103, 104 | `live_sessions`, `products`, `scripts`, `script_blocks` are read and written through the repositories and DAOs of F02; `timeline_items` is copied through SP-11; `session_types` has no port: the 3 types and the templates are compile-time constants of SessionTypeCatalog (A-F02-131, as A-SP-23 does for the timeline frame); the owner id is stamped after `AppStartGate.await` (95, A-SP-51); a duplicate stays hidden until `finishCopy` (99, 100, 101, 102, A-F02-214); the form columns are written one by one (103, 104, A-F02-206) |
| IF-DICT-RULES | 80, 81, 92 | The installed snapshot and the personal keywords are read when a session is saved (BR-001); the industry list of the selectors of S04 and S05 comes from `DictionaryStore.categories` (A-SP-41); no network request is made (A-F02-145) |
| IF-EFFECTIVE-RULES | 17, 79, 82 | SessionRulesLoader calls the pure resolver of F05; the plan of the query comes from EntitlementRepository (A-SP-23) and the sponsored flag from the session (A-SP-38); F02 does not compute rules itself |
| IF-ENTITLEMENT | 46, 65, 82, 83 | The Free limit of 3 saved scripts is decided by EntitlementRepository.canSaveScript, which counts through ScriptRepository.countSaved (A-F02-135, Q-des-F02-04); a guest owner is counted alone |
| IF-SESSION-STATE | 30, 31, 32, 97, 98 | DRAFT and READY are read; DRAFT is written through updatePhase when a rule input changes, a new category is added or the script is deleted (A-F02-119, A-F02-118); S03 asks `LiveEngine.recoverableSession` for the recovery offer of a crashed live session (97, 98, A-SP-62) |
| IF-SYNC | 87 | F02 only asks for a sync after a local write; the sync itself belongs to F01 |
| IF-FILE-PICKER | 71, 72, 75, 77, 78 | The system document picker returns a Uri without a storage permission; FileGateway reads it as strict UTF-8 (A-F02-129, A-F02-130) |
| IF-CLIPBOARD | 73, 74, 76 | The clipboard is read once per tap of "Dán văn bản" while the app is in the foreground |
| IF-SCRIPT-SCAN | 35, 84 | Every stored script or block is announced to PreCheck after the commit (A-F02-124); scanText is the inline hint while typing (A-F02-144) |

# 3 Dynamic Architecture
## 3.1 Scenario Realization


### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_SessionSetup_INIT_SQ_001<br>
**Description:** The setup screens open, their ViewModels subscribe to the repositories and the editor frame leaves again. Trigger: System

| Step | SessionListScreen | SessionFormScreen | ProductScreen | ScriptEditorScreen | PreCheckPanel | PanicEditorPane | SessionListViewModel | SessionFormViewModel | ProductViewModel | ScriptEditorViewModel | SessionTypeCatalog | SessionEditor | ProductEditor | ScriptEditor | PreCheckService | LiveEngine | SessionRepository | ProductRepository | ScriptRepository | SessionDao | ProductDao | ScriptDao | DictionaryStore | AuthRepository | AppDispatchers | AppStartGate | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | not displayed | — | — | — | — | — | not created | — | — | — | — | — | — | — | not collecting | No recovery offer asked yet | no collector | no collector | no collector | — | — | — | — | — | — | Ready, or 2 s elapsed | — |
| 1. Open S03 | Collect the UiState of S03<br>*Interface: SessionListViewModel.uiState* | — | — | — | — | — | 1. Create the ViewModel and provide the UiState (loading, no rows, no offer)<br>2. Take the Main dispatcher<br>3. Ask for a crashed live session to offer<br>*Incoming Interface: SessionListViewModel.uiState*<br>*Outgoing Interface: AppDispatchers.main*<br>*Outgoing Interface: LiveEngine.recoverableSession* | — | — | — | — | — | — | — | — | Restore the audio settings first, then return the RECOVERABLE offer or null<br>*Interface: LiveEngine.recoverableSession* | — | — | — | — | — | — | — | — | Return the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — |
| ↳ | — | — | — | — | — | — | Ask the repository to discard the unfinished copies<br>*Interface: SessionRepository.discardUnfinishedCopies* | — | — | — | — | — | — | — | — | — | 1. Receive the request<br>2. Wait for the app start<br>3. Read the owner id<br>4. Read the current time<br>5. Soft-delete the rows with copy_pending = 1<br>*Incoming Interface: SessionRepository.discardUnfinishedCopies*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.discardUnfinishedCopies* | — | — | Soft-delete the unfinished copies of the owner<br>*Interface: SessionDao.discardUnfinishedCopies* | — | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* | Return the current time<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | — | — | 1. Collect the sessions of the owner<br>2. publish the first SessionListUiState with the rows and the offer: loading = false<br>*Outgoing Interface: SessionRepository.observeSessions* | — | — | — | — | — | — | — | — | — | 1. Provide the session summaries<br>2. Take the IO dispatcher<br>3. Wait for the app start<br>4. Collect the owner id (switch the rows when it changes)<br>5. Collect the session rows<br>6. Emit the first list<br>*Incoming Interface: SessionRepository.observeSessions*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: SessionDao.observeAll* | — | — | Provide the rows of the owner without the unfinished copies<br>*Interface: SessionDao.observeAll* | — | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* | — |
| ↳ | Collect the one-shot effects<br>*Interface: SessionListViewModel.effects* | — | — | — | — | — | Provide the effect stream<br>*Interface: SessionListViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Open S04 | — | Collect the UiState of S04<br>*Interface: SessionFormViewModel.uiState* | — | — | — | — | — | 1. Create the ViewModel and provide the UiState (editable = false until the first phase arrives)<br>2. Request the form data<br>3. Collect the phase<br>4. Receive the first phase and set editable<br>5. publish the first SessionFormUiState with the form data<br>*Incoming Interface: SessionFormViewModel.uiState*<br>*Outgoing Interface: SessionEditor.load*<br>*Outgoing Interface: SessionRepository.observePhase* | — | — | Return the 3 types<br>*Interface: SessionTypeCatalog.types* | 1. Receive the load request<br>2. Read the session to edit<br>3. Read the session types<br>4. Read the industry list<br>5. build the form data: platform choices, categories, durations 30, 60, 90, 120 and custom 10-240<br>*Incoming Interface: SessionEditor.load*<br>*Outgoing Interface: SessionRepository.get*<br>*Outgoing Interface: SessionTypeCatalog.types*<br>*Outgoing Interface: DictionaryStore.categories* | — | — | — | — | 1. Return the record or null<br>2. Read the session row<br>3. Provide the phase<br>4. Collect the phase column<br>5. Emit the first phase<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId*<br>*Incoming Interface: SessionRepository.observePhase*<br>*Outgoing Interface: SessionDao.observePhase* | — | — | 1. Return the row or null<br>2. Provide the phase column<br>*Interface: SessionDao.byId*<br>*Interface: SessionDao.observePhase* | — | — | Return the industry list of the installed dictionary<br>*Interface: DictionaryStore.categories* | — | — | — | — |
| ↳ | — | Collect the one-shot effects<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | Provide the effect stream<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Open S05 | — | — | Collect the UiState of S05<br>*Interface: ProductViewModel.uiState* | — | — | — | — | — | 1. Create the ViewModel and provide the UiState (editable = false until the first phase arrives)<br>2. Request the form context<br>3. Collect the products<br>4. Collect the phase<br>5. Receive the first phase and set editable<br>6. publish the first ProductUiState<br>*Incoming Interface: ProductViewModel.uiState*<br>*Outgoing Interface: ProductEditor.context*<br>*Outgoing Interface: ProductRepository.observe*<br>*Outgoing Interface: SessionRepository.observePhase* | — | — | — | 1. Receive the request<br>2. Read the session<br>3. Read the industry list<br>4. build the category choices of the product form<br>*Incoming Interface: ProductEditor.context*<br>*Outgoing Interface: SessionRepository.get*<br>*Outgoing Interface: DictionaryStore.categories* | — | — | — | 1. Return the record<br>2. Read the session row<br>3. Provide the phase<br>4. Emit the first phase<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId*<br>*Incoming Interface: SessionRepository.observePhase* | 1. Provide the product details<br>2. Collect the product rows<br>*Incoming Interface: ProductRepository.observe*<br>*Outgoing Interface: ProductDao.observe* | — | Return the row or null<br>*Interface: SessionDao.byId* | Provide the product rows<br>*Interface: ProductDao.observe* | — | Return the industry list of the installed dictionary<br>*Interface: DictionaryStore.categories* | — | — | — | — |
| ↳ | — | — | Collect the one-shot effects<br>*Interface: ProductViewModel.effects* | — | — | — | — | — | Provide the effect stream<br>*Interface: ProductViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Open S07 | — | — | — | Collect the UiState of S07<br>*Interface: ScriptEditorViewModel.uiState* | — | — | — | — | — | 1. Create the ViewModel and provide the UiState (editable = false until the first phase arrives)<br>2. Request the editor context<br>3. Collect the script<br>4. Collect the phase<br>5. Receive the first phase and set editable<br>6. publish the first ScriptEditorUiState<br>*Incoming Interface: ScriptEditorViewModel.uiState*<br>*Outgoing Interface: ScriptEditor.context*<br>*Outgoing Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: SessionRepository.observePhase* | 1. Return the templates<br>2. Return the default blocks<br>*Interface: SessionTypeCatalog.templatesOf*<br>*Interface: SessionTypeCatalog.buildBlocks* | — | — | 1. Receive the request<br>2. Read the session config<br>3. Read the products<br>4. Read the templates of the type<br>5. Request the empty default blocks<br>6. build the editor context: default blocks, templates, products<br>*Incoming Interface: ScriptEditor.context*<br>*Outgoing Interface: SessionRepository.config*<br>*Outgoing Interface: ProductRepository.products*<br>*Outgoing Interface: SessionTypeCatalog.templatesOf*<br>*Outgoing Interface: SessionTypeCatalog.buildBlocks* | — | — | 1. Return the SessionConfig<br>2. Read the session row<br>3. Read the product rows for the light snapshot<br>4. Provide the phase<br>5. Emit the first phase<br>*Incoming Interface: SessionRepository.config*<br>*Outgoing Interface: SessionDao.byId*<br>*Outgoing Interface: ProductDao.items*<br>*Incoming Interface: SessionRepository.observePhase* | 1. Return the products<br>2. Read the product rows<br>*Incoming Interface: ProductRepository.products*<br>*Outgoing Interface: ProductDao.items* | 1. Provide the script with blocks<br>2. Collect the script rows<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptDao.observe* | Return the row<br>*Interface: SessionDao.byId* | Return the rows<br>*Interface: ProductDao.items* | Provide the script rows<br>*Interface: ScriptDao.observe* | — | — | — | — | — |
| ↳ | — | — | — | Collect the one-shot effects<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | Provide the effect stream<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Host the pre-check layer of F04 and the panic editor section of F09, each with the session id<br>*Outgoing Interface: PreCheckPanel.render*<br>*Outgoing Interface: PanicEditorPane.render* | Draw the pre-check layer of S07 for the session<br>*Interface: PreCheckPanel.render* | Draw the panic text editor section of S07 for the session<br>*Interface: PanicEditorPane.render* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Pre-check listens | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Collect the saved-script events (started by the panel of F04, not by F02)<br>*Interface: ScriptRepository.savedEvents* | — | — | — | Emit the events after each commit<br>*Interface: ScriptRepository.savedEvents* | — | — | — | — | — | — | — | — |
| 6. Leave S07 | — | — | — | cancel the UiState and effect collectors (lifecycle)<br>*Interface: Not needed* | leave the composition; F04 closes its own collector<br>*Interface: Not needed* | — | — | — | — | 1. cancel the observeScript collector<br>2. cancel the observePhase collector<br>*Interface: Not needed* | — | — | — | — | stop collecting when F04 closes the panel<br>*Interface: Not needed* | — | — | — | cancel the observe collector<br>*Interface: Not needed* | cancel the observePhase collector<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 7. Leave S04 | — | cancel the UiState and effect collectors (lifecycle)<br>*Interface: Not needed* | — | — | — | — | — | cancel the observePhase collector<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | cancel the observePhase collector<br>*Interface: Not needed* | — | — | cancel the observePhase collector<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 8. Leave S05 | — | — | cancel the UiState and effect collectors (lifecycle)<br>*Interface: Not needed* | — | — | — | — | — | 1. cancel the observe collector<br>2. cancel the observePhase collector<br>*Interface: Not needed* | — | — | — | — | — | — | — | cancel the observePhase collector<br>*Interface: Not needed* | cancel the observe collector<br>*Interface: Not needed* | — | cancel the observePhase collector<br>*Interface: Not needed* | cancel the observe collector<br>*Interface: Not needed* | — | — | — | — | — | — |
| 9. Leave S03 | cancel the UiState and effect collectors (lifecycle)<br>*Interface: Not needed* | — | — | — | — | — | cancel the observeSessions collector<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | cancel the observeSessions collector<br>*Interface: Not needed* | — | — | cancel the observeAll collector<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | S03 displayed with the rows and the offer; Cleared after step 9 | S04 displayed | S05 displayed | S07 displayed with the hosted layers of F04 and F09 | — | — | Ready; Cleared | Ready; Cleared | Ready; Cleared | Ready; Cleared | — | — | — | — | collecting (started by F04) | offer returned or null | — | — | — | — | — | — | — | — | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionSetup_INIT_SQ_001

#### Sequence: LD_SessionSetup_INIT_SQ_001 — Open S03, S04, S05, S07, subscribe and clean up   (Scenario: INIT)
Participants: P1=User · P2=System · P3=SessionListScreen · P4=SessionFormScreen · P5=ProductScreen · P6=ScriptEditorScreen · P7=PreCheckPanel · P8=PanicEditorPane · P9=SessionListViewModel · P10=SessionFormViewModel · P11=ProductViewModel · P12=ScriptEditorViewModel · P13=SessionTypeCatalog · P14=SessionEditor · P15=ProductEditor · P16=ScriptEditor · P17=PreCheckService · P18=LiveEngine · P19=SessionRepository · P20=ProductRepository · P21=ScriptRepository · P22=SessionDao · P23=ProductDao · P24=ScriptDao · P25=DictionaryStore · P26=AuthRepository · P27=AppDispatchers · P28=AppStartGate · P29=TimeSource
Input States: SessionListScreen = not displayed; SessionListViewModel = not created; PreCheckService = not collecting; SessionRepository = no collector; ProductRepository = no collector; ScriptRepository = no collector; LiveEngine = no recovery offer asked yet; AppStartGate = ready or 2 s elapsed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionListScreen | navigate to route sessions (S03) | — | sync |  | Trigger: System; thread=Main; the forward Navigate effects of S03 (create, open, resume) are performed by AppNavHost.navigate (A-F02-203) |
| 1.1 | SessionListScreen | SessionListViewModel | SessionListViewModel.uiState() | — → StateFlow<SessionListUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; the first state is loading = true, no rows, no offer; thread=Main |
| 1.1.1 | SessionListViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 1.1.2 | SessionListViewModel | LiveEngine | LiveEngine.recoverableSession() | — → RecoverableOffer? | sync |  | main-safe; called once per app start before the list is shown; F10 restores the audio settings first and marks a crashed LIVE, PAUSED or FALLBACK session RECOVERABLE (SP-31, A-SP-62, A-F02-205); a null result means no offer; the session stays locked (A-F02-121) until the user chooses |
| 1.1.3 | SessionListViewModel | SessionRepository | SessionRepository.discardUnfinishedCopies() | — → Result<Int> | sync |  | main-safe; removes the rows of a duplicate that was killed before its last step (A-F02-214) |
| 1.1.3.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F02-200) |
| 1.1.3.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id of the unfinished rows |
| 1.1.3.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 1.1.3.4 | SessionRepository | SessionDao | SessionDao.discardUnfinishedCopies(ownerId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; soft-deletes the session rows with copy_pending = 1 of the owner with their products, scripts and blocks in one transaction; the rows were never dirty, so no sync request follows |
| 1.1.4 | SessionListViewModel | SessionRepository | SessionRepository.observeSessions() | — → Flow<List<SessionSummary>> | sync |  | collector registered (architectural subscription); sessions of the current owner |
| 1.1.4.1 | SessionRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 1.1.4.2 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id is read (A-SP-51, A-F02-200) |
| 1.1.4.3 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | collector registered (architectural subscription); the row Flow is switched with flatMapLatest when the owner id changes (sign-in, sign-out), so the list never keeps the old owner (A-F02-212) |
| 1.1.4.4 | SessionRepository | SessionDao | SessionDao.observeAll(ownerId) | String → Flow<List<SessionEntity>> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO; rows with copy_pending = 1 are not listed |
| 1.1.4.5 | SessionRepository | SessionListViewModel | SessionRepository.observeSessions() | — → Flow<List<SessionSummary>> | async |  | thread=Main (collector in viewModelScope); first emission: the rows of the owner |
| 1.1.5 | SessionListViewModel | SessionListViewModel | publish the first SessionListUiState with the rows and the offer: loading = false (internal) | — | self |  | Output: SessionListViewModel = Ready; Output: SessionListScreen = S03 displayed |
| 1.2 | SessionListScreen | SessionListViewModel | SessionListViewModel.effects() | — → Flow<SessionListUiEffect> | sync |  | collector registered (architectural subscription) |
| 2 | System | SessionFormScreen | navigate to route session_edit(sessionId?) (S04) | — | sync |  | Trigger: System; thread=Main |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.uiState() | — → StateFlow<SessionFormUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 2.1.1 | SessionFormViewModel | SessionEditor | SessionEditor.load(sessionId) | String? → Result<SessionFormData> | sync |  | main-safe |
| 2.1.1.1 | SessionEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | read only when a session is edited; null for a new session |
| 2.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | SessionEditor | SessionTypeCatalog | SessionTypeCatalog.types() | — → List<SessionTypeInfo> | sync |  | the 3 MVP types |
| 2.1.1.3 | SessionEditor | DictionaryStore | DictionaryStore.categories() | — → List<String> | sync |  | industry list for the selector of S04 (A-SP-41); read from the installed dictionary state, no network |
| 2.1.1.4 | SessionEditor | SessionEditor | build the form data: platform choices, categories, durations 30, 60, 90, 120 and custom 10-240 (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription); locks the form outside DRAFT and READY |
| 2.1.2.1 | SessionRepository | SessionDao | SessionDao.observePhase(sessionId) | String → Flow<String> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO |
| 2.1.2.2 | SessionRepository | SessionFormViewModel | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | async |  | thread=Main (collector in viewModelScope); first emission: the phase of the session; until it arrives the state has editable = false, then editable = true for DRAFT or READY (A-F02-121, A-F02-212) |
| 2.1.3 | SessionFormViewModel | SessionFormViewModel | publish the first SessionFormUiState with the form data (internal) | — | self |  | Output: SessionFormViewModel = Ready |
| 2.2 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.effects() | — → Flow<SessionFormUiEffect> | sync |  | collector registered (architectural subscription) |
| 3 | System | ProductScreen | navigate to route products(sessionId) (S05) | — | sync |  | Trigger: System; thread=Main |
| 3.1 | ProductScreen | ProductViewModel | ProductViewModel.uiState() | — → StateFlow<ProductUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 3.1.1 | ProductViewModel | ProductEditor | ProductEditor.context(sessionId) | String → Result<ProductFormContext> | sync |  | main-safe |
| 3.1.1.1 | ProductEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | categories of the session |
| 3.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 3.1.1.2 | ProductEditor | DictionaryStore | DictionaryStore.categories() | — → List<String> | sync |  | industry list for the selector of S05 (A-SP-41); read from the installed dictionary state, no network |
| 3.1.1.3 | ProductEditor | ProductEditor | build the category choices of the product form (internal) | — | self |  |  |
| 3.1.2 | ProductViewModel | ProductRepository | ProductRepository.observe(sessionId) | String → Flow<List<ProductDetail>> | sync |  | collector registered (architectural subscription); products of the session |
| 3.1.2.1 | ProductRepository | ProductDao | ProductDao.observe(sessionId) | String → Flow<List<ProductEntity>> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO |
| 3.1.3 | ProductViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription); locks editing outside DRAFT and READY |
| 3.1.3.1 | SessionRepository | ProductViewModel | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | async |  | thread=Main (collector in viewModelScope); first emission: the phase; editable = false until it arrives (A-F02-212) |
| 3.1.4 | ProductViewModel | ProductViewModel | publish the first ProductUiState (internal) | — | self |  | Output: ProductViewModel = Ready |
| 3.2 | ProductScreen | ProductViewModel | ProductViewModel.effects() | — → Flow<ProductUiEffect> | sync |  | collector registered (architectural subscription) |
| 4 | System | ScriptEditorScreen | navigate to route script_edit(sessionId) (S07 frame) | — | sync |  | Trigger: System; thread=Main |
| 4.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.uiState() | — → StateFlow<ScriptEditorUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel; thread=Main |
| 4.1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.context(sessionId) | String → Result<ScriptContext> | sync |  | main-safe |
| 4.1.1.1 | ScriptEditor | SessionRepository | SessionRepository.config(sessionId) | String → SessionConfig | sync |  | session type and planned minutes |
| 4.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 4.1.1.1.2 | SessionRepository | ProductDao | ProductDao.items(sessionId) | String → List<ProductEntity> | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 4.1.1.2 | ScriptEditor | ProductRepository | ProductRepository.products(sessionId) | String → List<ProductRecord> | sync |  | products for the product blocks |
| 4.1.1.2.1 | ProductRepository | ProductDao | ProductDao.items(sessionId) | String → List<ProductEntity> | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 4.1.1.3 | ScriptEditor | SessionTypeCatalog | SessionTypeCatalog.templatesOf(type) | SessionType → List<TemplateInfo> | sync |  | at least 2 templates per type |
| 4.1.1.4 | ScriptEditor | SessionTypeCatalog | SessionTypeCatalog.buildBlocks(type, templateId, products) | SessionType, String?, List<ProductRecord> → List<BlockDraft> | sync |  | templateId = null: the empty default blocks of the type |
| 4.1.1.5 | ScriptEditor | ScriptEditor | build the editor context: default blocks, templates, products (internal) | — | self |  |  |
| 4.1.2 | ScriptEditorViewModel | ScriptRepository | ScriptRepository.observeScript(sessionId) | String → Flow<ScriptWithBlocks?> | sync |  | collector registered (architectural subscription); script with blocks |
| 4.1.2.1 | ScriptRepository | ScriptDao | ScriptDao.observe(sessionId) | String → Flow<ScriptWithBlocksEntity?> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO |
| 4.1.3 | ScriptEditorViewModel | SessionRepository | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | sync |  | collector registered (architectural subscription); locks editing outside DRAFT and READY |
| 4.1.3.1 | SessionRepository | ScriptEditorViewModel | SessionRepository.observePhase(sessionId) | String → Flow<SessionPhase> | async |  | thread=Main (collector in viewModelScope); first emission: the phase; editable = false until it arrives (A-F02-212) |
| 4.1.4 | ScriptEditorViewModel | ScriptEditorViewModel | publish the first ScriptEditorUiState (internal) | — | self |  | Output: ScriptEditorViewModel = Ready |
| 4.2 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.effects() | — → Flow<ScriptEditorUiEffect> | sync |  | collector registered (architectural subscription) |
| 4.3 | ScriptEditorScreen | PreCheckPanel | PreCheckPanel.render(sessionId) | String → Unit | sync |  | thread=Main; the S07 frame hosts the pre-check layer of F04 with one call (A-SP-38) |
| 4.4 | ScriptEditorScreen | PanicEditorPane | PanicEditorPane.render(sessionId) | String → Unit | sync |  | thread=Main; the S07 frame hosts the panic text editor of F09 with one call (A-SP-38) |
| 5 | System | PreCheckService | start the pre-check panel of S07 (F04, outside F02) | — | sync |  | thread=Main; the only trigger is the panel of F04: its PreCheckViewModel calls PreCheckService.open when the panel is shown (INIT sequence of F04); F02 starts nothing here (A-F02-211) |
| 5.1 | PreCheckService | ScriptRepository | ScriptRepository.savedEvents() | — → SharedFlow<ScriptSavedEvent> | sync |  | collector registered (architectural subscription) by F04 through PreCheckService.open; every stored script or block is announced after the commit; the collector is cancelled by F04 through PreCheckService.close |
| 6 | User | ScriptEditorScreen | leave S07 (back) | — | async |  | Trigger: Touch; exit sequence |
| 6.1 | ScriptEditorScreen | ScriptEditorViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 6.1.1 | ScriptEditorViewModel | ScriptRepository | cancel the observeScript collector | — | destroy |  | collector cancelled |
| 6.1.1.1 | ScriptRepository | ScriptDao | cancel the observe collector | — | destroy |  | collector cancelled |
| 6.1.2 | ScriptEditorViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | collector cancelled; Output: ScriptEditorViewModel = Cleared |
| 6.1.2.1 | SessionRepository | SessionDao | cancel the observePhase collector | — | destroy |  | collector cancelled |
| 6.2 | ScriptEditorScreen | PreCheckPanel | leave the composition of the pre-check layer: F04 closes its own collector (PreCheckService.close in the F04 sequence) | — | destroy |  | F04 owns the collector of ScriptRepository.savedEvents; Output: PreCheckService = not collecting |
| 7 | User | SessionFormScreen | leave S04 (back) | — | async |  | Trigger: Touch; exit sequence |
| 7.1 | SessionFormScreen | SessionFormViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 7.1.1 | SessionFormViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | collector cancelled |
| 7.1.1.1 | SessionRepository | SessionDao | cancel the observePhase collector | — | destroy |  | collector cancelled; Output: SessionFormViewModel = Cleared |
| 8 | User | ProductScreen | leave S05 (back) | — | async |  | Trigger: Touch; exit sequence |
| 8.1 | ProductScreen | ProductViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 8.1.1 | ProductViewModel | ProductRepository | cancel the observe collector | — | destroy |  | collector cancelled |
| 8.1.1.1 | ProductRepository | ProductDao | cancel the observe collector | — | destroy |  | collector cancelled |
| 8.1.2 | ProductViewModel | SessionRepository | cancel the observePhase collector | — | destroy |  | collector cancelled |
| 8.1.2.1 | SessionRepository | SessionDao | cancel the observePhase collector | — | destroy |  | collector cancelled; Output: ProductViewModel = Cleared |
| 9 | User | SessionListScreen | leave S03 (back out of the app) | — | async |  | Trigger: Touch; exit sequence |
| 9.1 | SessionListScreen | SessionListViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 9.1.1 | SessionListViewModel | SessionRepository | cancel the observeSessions collector | — | destroy |  | collector cancelled |
| 9.1.1.1 | SessionRepository | SessionDao | cancel the observeAll collector | — | destroy |  | collector cancelled; Output: SessionListViewModel = Cleared |

---

### 3.1.2 SessionManagement – Create and Save Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_SessionManagement_UC_001<br>
**Description:** The SW shall create a live session from a session name, a platform, a session type, one or more categories and a planned duration, and shall load the effective rules of the session from the installed dictionary version.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Create TikTok TPBVSK Sales Session

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_001<br>
**Description:** The user saves a new session "Live bán TPBVSK tối 20h" (tiktok, sales, tpbvsk, 60 minutes); it is stored as DRAFT with its effective rules loaded and S05 opens. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft filled; not busy | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: tiktok, sales, {tpbvsk}, 60 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name not empty, 1 category or more, duration in 30, 60, 90, 120 or 10-240<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. keep the tpbvsk mandatory phrase and return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed for the new session | — | not busy; S05 requested | effective rules loaded, include the mandatory tpbvsk phrase | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_001

#### Sequence: LD_SessionManagement_UC_001_SQ_001 — Create a TikTok TPBVSK sales session   (Scenario: LD_SessionManagement_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft filled, not busy; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; title = "Live bán TPBVSK tối 20h"; tiktok; sales; {tpbvsk}; 60 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: tiktok, sales, {tpbvsk}, 60 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name not empty, 1 category or more, duration in 30, 60, 90, 120 or 10-240 (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = tiktok; categories = {tpbvsk}; type = sales; sponsored = false; Output: SessionRulesLoader = effective rules loaded, include the mandatory tpbvsk phrase |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with platform in {tiktok, all}, category in {tpbvsk, all}, type null or sales, not removed at version N; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | keep the tpbvsk mandatory phrase and return dictVersion N (internal) | — | self |  | mandatory phrase: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: status = DRAFT, dict_version = N, privacy_mode = ON, started_at, ended_at, actual_seconds, execution_rate = null; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); a non-blocking free_live_limit_notice snackbar precedes it only when the plan is Free and plannedMinutes is above 30 (A-F02-215); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed for the new session |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Create Session for Platform khac

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_002<br>
**Description:** The user saves a new session with platform khac and category "mỹ phẩm"; only the rule entries of platform all are loaded. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: khac, sales, {mỹ phẩm}, 60 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: khac, sales, {mỹ phẩm}, 60 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name, categories and duration; platform khac is a valid choice<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. rules hold 0 entries of tiktok, shopee or facebook; category in {mỹ phẩm, all}; return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed for the new session | — | not busy; S05 requested | effective rules loaded: platform all only | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_002

#### Sequence: LD_SessionManagement_UC_001_SQ_002 — Create a session for platform khac   (Scenario: LD_SessionManagement_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: khac, sales, {mỹ phẩm}, 60 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; platform = khac; {mỹ phẩm}; sales; 60 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: khac, sales, {mỹ phẩm}, 60 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories and duration; platform khac is a valid choice (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = khac passed unchanged; categories = {mỹ phẩm}; type = sales; Output: SessionRulesLoader = effective rules loaded: platform all only |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; banned_terms has no khac value, so only entries of platform all match (SRS Q6); query.sponsored = RulesSpec.sponsored of the draft (A-SP-38); Platform.OTHER (khac) matches only the rows of platform all (A-F02-155) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | rules hold 0 entries of tiktok, shopee or facebook; category in {mỹ phẩm, all}; return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: platform = khac, categories = {mỹ phẩm}, status = DRAFT, dict_version = N; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed for the new session |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

##### 3.1.2.2.2 Create Session with Multiple Categories

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_003<br>
**Description:** The user saves a new shopee sales session with categories "mỹ phẩm" and tpbvsk for 90 minutes; the rules cover both categories. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: shopee, sales, {mỹ phẩm, tpbvsk}, 90 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: shopee, sales, 2 categories, 90 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name, 2 categories selected, 90 min is a preset<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. keep the tpbvsk mandatory phrase; return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed for the new session | — | not busy; S05 requested | rules cover 2 categories and include the tpbvsk mandatory phrase | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_003

#### Sequence: LD_SessionManagement_UC_001_SQ_003 — Create a session with two categories   (Scenario: LD_SessionManagement_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: shopee, sales, {mỹ phẩm, tpbvsk}, 90 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; shopee; {mỹ phẩm, tpbvsk}; sales; 90 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: shopee, sales, 2 categories, 90 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, 2 categories selected, 90 min is a preset (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = shopee; categories = {mỹ phẩm, tpbvsk}; type = sales; Output: SessionRulesLoader = rules cover 2 categories and include the tpbvsk mandatory phrase |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with category in {mỹ phẩm, tpbvsk, all}; the highest severity wins when a phrase repeats; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | keep the tpbvsk mandatory phrase; return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: categories = {mỹ phẩm, tpbvsk}, planned_minutes = 90, status = DRAFT, dict_version = N; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed for the new session |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

##### 3.1.2.2.3 Create Session While Offline

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_004<br>
**Description:** The user saves a new facebook sales session with category "thời trang" for 30 minutes while the device is offline; nothing needs the network. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: facebook, sales, {thời trang}, 30 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | Device offline | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: facebook, sales, {thời trang}, 30 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name, categories and 30 min; no network check exists<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. rules equal the online result (0 differences); return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed; no network error message | — | not busy; S05 requested | effective rules loaded from Room (bundled base or last sync) | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_004

#### Sequence: LD_SessionManagement_UC_001_SQ_004 — Create a session while offline   (Scenario: LD_SessionManagement_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: facebook, sales, {thời trang}, 30 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro; SyncEngine = Device offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; facebook; {thời trang}; sales; 30 min; device offline |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: facebook, sales, {thời trang}, 30 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories and 30 min; no network check exists (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = facebook; categories = {thời trang}; type = sales; no network call; Output: SessionRulesLoader = effective rules loaded from Room (bundled base or last sync) |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; same filter as online: platform in {facebook, all}, category in {thời trang, all}; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | rules equal the online result (0 differences); return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row written locally: status = DRAFT, dict_version = N, updated_at = save time; 0 network requests; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; device offline: no-op now, the row stays dirty = true until connectivity returns |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed, no network error message |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

##### 3.1.2.2.4 Reload Effective Rules After Editing Platform

###### 3.1.2.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_005<br>
**Description:** The user changes the platform of a READY session from tiktok to shopee; the rules are resolved again and the session returns to DRAFT. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Editing session in READY; platform = tiktok | — | — | — | Session READY, 2 products, 1 script | live_sessions row phase = READY | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft with sessionId: shopee, sales, {tpbvsk}, 60 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name, categories and duration<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — |
| 2. Compare with the stored session | — | — | — | — | 1. Read the stored session<br>2. platform tiktok -> shopee is a rule input change on a READY session: DRAFT is required<br>*Interface: SessionRepository.get* | — | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — | — |
| 3. Load the effective rules again | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. tiktok, facebook and khac entries are dropped; return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Back to DRAFT | — | — | — | — | Move the session back to DRAFT<br>*Interface: SessionRepository.updatePhase* | — | 1. Check READY to DRAFT in the table of SRS 5.2<br>2. Read the current time for updated_at<br>3. Write the phase and stamp<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.setPhase*<br>*Outgoing Interface: SyncEngine.requestSync* | Update the phase column<br>*Interface: SessionDao.setPhase* | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 5. Store the change | — | — | — | — | Request the update of the form fields<br>*Interface: SessionRepository.update* | — | 1. Receive the update<br>2. Read the current time for updated_at<br>3. Write the changed form columns only<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.update*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.updateForm*<br>*Outgoing Interface: SyncEngine.requestSync* | Update the session row<br>*Interface: SessionDao.updateForm* | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed for the session | — | not busy; S05 requested | effective rules: shopee and all only | — | — | phase = DRAFT; platform = shopee; 2 products and 1 script kept | — | — | — | — | — | — | — |

###### 3.1.2.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_005

#### Sequence: LD_SessionManagement_UC_001_SQ_005 — Reload the effective rules after editing the platform   (Scenario: LD_SessionManagement_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=SyncEngine · P14=TimeSource · P15=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Editing session in READY, platform = tiktok; SessionRepository = Session READY, 2 products, 1 script; SessionDao = live_sessions row phase = READY; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; S04 opened for the saved session; platform tiktok -> shopee |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft with sessionId: shopee, sales, {tpbvsk}, 60 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories and duration (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | current record: phase = READY, platform = tiktok, {tpbvsk}, sales |
| 2.1.2.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.2.1.2 | SessionEditor | SessionEditor | platform tiktok -> shopee is a rule input change on a READY session: DRAFT is required (internal) | — | self |  | A-F02-119; SRS Q1 |
| 2.1.2.1.3 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = shopee; categories = {tpbvsk}; type = sales; Output: SessionRulesLoader = effective rules: shopee and all only |
| 2.1.2.1.3.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.3.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.3.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.3.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.3.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with platform in {shopee, all}, category in {tpbvsk, all}; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.3.6 | SessionRulesLoader | SessionRulesLoader | tiktok, facebook and khac entries are dropped; return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.4 | SessionEditor | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | to = SessionPhase.DRAFT; written before the update so a failure never leaves READY with new rules |
| 2.1.2.1.4.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.4.2 | SessionRepository | SessionDao | SessionDao.setPhase(sessionId, phase, nowMs) | String, String, Long → Int | sync |  | thread=Dispatchers.IO; dirty = true; Output: SessionRepository = phase = DRAFT |
| 2.1.2.1.4.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.5 | SessionEditor | SessionRepository | SessionRepository.update(sessionId, draft, dictVersion) | String, SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; products and script rows are not touched |
| 2.1.2.1.5.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.5.2 | SessionRepository | SessionDao | SessionDao.updateForm(sessionId, title, platform, sessionType, categories, plannedMinutes, sponsored, dictVersion, nowMs) | String, String, String, String, String, Int, Boolean, Int, Long → Int | sync |  | thread=Dispatchers.IO; one UPDATE of the form columns only (phase, privacy_mode, started_at, ended_at, actual_seconds and execution_rate are not written); platform = shopee, dict_version = N; dirty = true; Output: SessionRepository = platform = shopee, 2 products and 1 script kept (A-F02-206) |
| 2.1.2.1.5.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.6 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.7 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.8 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed for the session |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Save Session with Minimum Custom Duration of 10 Minutes

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_006<br>
**Description:** The user saves a new shopee sales session with category "thời trang" and a custom duration of 10 minutes; the lower bound is accepted. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: shopee, sales, {thời trang}, custom 10 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: custom 10 min, shopee, sales, {thời trang}; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. range check 10 <= minutes <= 240 passes at the lower bound 10<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed; 0 validation messages | — | not busy; S05 requested | effective rules loaded for shopee and thời trang | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_006

#### Sequence: LD_SessionManagement_UC_001_SQ_006 — Save a session with the minimum custom duration of 10 minutes   (Scenario: LD_SessionManagement_UC_001_SC_EDGE_001)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: shopee, sales, {thời trang}, custom 10 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; shopee; {thời trang}; sales; custom 10 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: custom 10 min, shopee, sales, {thời trang}; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | range check 10 <= minutes <= 240 passes at the lower bound 10 (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = shopee; categories = {thời trang}; type = sales; Output: SessionRulesLoader = effective rules loaded for shopee and thời trang |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with platform in {shopee, all}, category in {thời trang, all}; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: planned_minutes = 10, status = DRAFT, dict_version = N; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed, 0 validation messages |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

##### 3.1.2.3.2 Save Session with Maximum Custom Duration of 240 Minutes

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_007<br>
**Description:** The user saves a new tiktok sales session with category "mỹ phẩm" and a custom duration of 240 minutes; the upper bound is accepted for both plans. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: tiktok, sales, {mỹ phẩm}, custom 240 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: custom 240 min, tiktok, sales, {mỹ phẩm}; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. range check passes at the upper bound 240; the Free limit of 30 minutes is a live limit, not checked here (A-F02-125)<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | 1. Request the insert of the DRAFT session<br>2. Flag the non-blocking live-limit notice when the plan is Free and the duration is above 30 minutes<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Show the non-blocking live-limit notice when the effect asks for it<br>2. Follow the effect and show S05<br>3. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | 1. Emit the ShowSnackbar effect when liveLimitNotice is true<br>2. Emit the one-shot Navigate effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed; 0 validation messages | — | not busy; S05 requested | effective rules loaded for tiktok and mỹ phẩm | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_007

#### Sequence: LD_SessionManagement_UC_001_SQ_007 — Save a session with the maximum custom duration of 240 minutes   (Scenario: LD_SessionManagement_UC_001_SC_EDGE_002)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: tiktok, sales, {mỹ phẩm}, custom 240 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; tiktok; {mỹ phẩm}; sales; custom 240 min; plan is not checked |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: custom 240 min, tiktok, sales, {mỹ phẩm}; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | range check passes at the upper bound 240; the Free limit of 30 minutes is a live limit, not checked here (A-F02-125) (internal) | — | self | alt [valid] | the Free limit of 30 minutes is a live limit and is not checked here (A-F02-125); only a non-blocking notice is flagged below (A-F02-215) |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = tiktok; categories = {mỹ phẩm}; type = sales; RulesSummary carries the plan (A-F02-215); Output: SessionRulesLoader = effective rules loaded for tiktok and mỹ phẩm |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with platform in {tiktok, all}, category in {mỹ phẩm, all}; query.sponsored = RulesSpec.sponsored of the draft (A-SP-38) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | return dictVersion N (internal) | — | self |  |  |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned on the session |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: planned_minutes = 240, status = DRAFT, dict_version = N; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | SessionEditor | SessionEditor | plan is Free and plannedMinutes 240 is above 30: set liveLimitNotice = true in SaveSessionResult (internal) | — | self | alt [plan is Free and minutes > 30] | non-blocking; nothing is refused (A-F02-215) |
| 2.1.2.1.3.1 | — | — | — | — | — | end |  |
| 2.1.2.1.4 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.5 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.6 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async | alt [liveLimitNotice is true] | thread=Main; UiEffect ShowSnackbar(messageKey = free_live_limit_notice, string chưa có trong SRS, A-F02-217); shown before the Navigate effect, never blocks it |
| 2.1.3.1 | — | — | — | — | — | end |  |
| 2.1.4 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed, 0 validation messages |
| 2.1.4.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Reject Session without Category

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_008<br>
**Description:** The user saves a session with no category; the editor rejects it, S04 stays open and the category field is marked as required. Trigger: Touch

| Step | SessionFormScreen | SessionFormViewModel | SessionEditor |
| --- | --- | --- | --- |
| Input State | S04 open, form filled with categories = {} | Form draft: name, platform, type, duration set; categories = {} | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | 1. Receive the event<br>2. build the SessionDraft with 0 categories; set busy<br>*Interface: SessionFormViewModel.onEvent* | — |
| ↳ | — | Request the save<br>*Interface: SessionEditor.save* | 1. Receive the save request<br>2. check name, categories and duration: 0 categories is invalid<br>3. return Result.failure(SessionError.CategoryRequired)<br>*Interface: SessionEditor.save* |
| 2. Show the field error | Render the category field marked as required (no SRS text; wording outside the SRS: messageKey)<br>*Interface: SessionFormViewModel.uiState* | 1. map SessionError.CategoryRequired to the category field error and clear busy<br>2. Publish the new UiState<br>*Interface: SessionFormViewModel.uiState* | — |
| → Output State | S04 still displayed; category field marked; no session created | not busy; category field error | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_008

#### Sequence: LD_SessionManagement_UC_001_SQ_008 — Reject a session without a category   (Scenario: LD_SessionManagement_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=SessionFormScreen · P3=SessionFormViewModel · P4=SessionEditor
Input States: SessionFormScreen = S04 open, form filled with categories = {}; SessionFormViewModel = Form draft: name, platform, type, duration set, categories = {}
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; categories = {} |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft with 0 categories; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories and duration: 0 categories is invalid (internal) | — | self | alt [invalid] |  |
| 2.1.2.1.1 | SessionEditor | SessionEditor | return Result.failure(SessionError.CategoryRequired) (internal) | — | self |  | detected here before any write; 0 live_sessions rows; the rules are not resolved |
| 2.1.2.1.2 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormViewModel | map SessionError.CategoryRequired to the category field error and clear busy (internal) | — | self |  |  |
| 2.1.4 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState() | — → SessionFormUiState | async |  | thread=Main; Output: SessionFormViewModel = not busy, category field error; Output: SessionFormScreen = S04 still displayed, category field marked, no session created |

##### 3.1.2.4.2 Reject Custom Duration Outside 10 to 240 Minutes

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_SessionManagement_UC_001_SQ_009<br>
**Description:** The user saves a session with a custom duration of 241 minutes; the editor rejects it and the duration field is marked as outside the range 10 to 240 minutes. Trigger: Touch

| Step | SessionFormScreen | SessionFormViewModel | SessionEditor |
| --- | --- | --- | --- |
| Input State | S04 open, form filled with custom duration = 241 | Form draft: other fields set; custom duration = 241 | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | 1. Receive the event<br>2. build the SessionDraft with custom 241 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — |
| ↳ | — | Request the save<br>*Interface: SessionEditor.save* | 1. Receive the save request<br>2. check name, categories and duration: 241 is above 240 (9 is rejected the same way)<br>3. return Result.failure(SessionError.DurationOutOfRange)<br>*Interface: SessionEditor.save* |
| 2. Show the field error | Render the duration field marked as outside the range 10 to 240 minutes (messageKey)<br>*Interface: SessionFormViewModel.uiState* | 1. map SessionError.DurationOutOfRange to the duration field error and clear busy<br>2. Publish the new UiState<br>*Interface: SessionFormViewModel.uiState* | — |
| → Output State | S04 still displayed; duration field marked; no session created | not busy; duration field error | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_001_SQ_009

#### Sequence: LD_SessionManagement_UC_001_SQ_009 — Reject a custom duration outside 10 to 240 minutes   (Scenario: LD_SessionManagement_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=SessionFormScreen · P3=SessionFormViewModel · P4=SessionEditor
Input States: SessionFormScreen = S04 open, form filled with custom duration = 241; SessionFormViewModel = Form draft: other fields set, custom duration = 241
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; custom 241 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft with custom 241 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories and duration: 241 is above 240 (9 is rejected the same way) (internal) | — | self | alt [invalid] |  |
| 2.1.2.1.1 | SessionEditor | SessionEditor | return Result.failure(SessionError.DurationOutOfRange) (internal) | — | self |  | detected here before any write; 0 live_sessions rows; the rules are not resolved |
| 2.1.2.1.2 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormViewModel | map SessionError.DurationOutOfRange to the duration field error and clear busy (internal) | — | self |  |  |
| 2.1.4 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState() | — → SessionFormUiState | async |  | thread=Main; Output: SessionFormViewModel = not busy, duration field error; Output: SessionFormScreen = S04 still displayed, duration field marked, no session created |

---

### 3.1.3 SessionManagement – Apply Session Type Defaults

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_SessionManagement_UC_002<br>
**Description:** The SW shall apply to a session the defaults of its session type, which are the default block structure, the default timeline frame, the panic button set and the supplementary rule set, for the three MVP types sales, review and knowledge.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Select Sales Session Type

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_SessionManagement_UC_002_SQ_001<br>
**Description:** The user selects "Bán hàng" on S04; the form takes the sales defaults: block structure, panic set, timeline frame and full rule set. Trigger: Touch

| Step | SessionFormScreen | SessionFormViewModel | SessionTypeCatalog |
| --- | --- | --- | --- |
| Input State | S04 open for a new session, type not selected | New form, type not selected | Constants of 3 types |
| 1. Select the type | Capture the choice and send the TypeSelected event<br>*Interface: SessionFormViewModel.onEvent* | Receive the event<br>*Interface: SessionFormViewModel.onEvent* | — |
| 2. Read the defaults | — | Request the defaults of the type<br>*Interface: SessionTypeCatalog.defaultsOf* | Return the structure, panic set, frame and rule set<br>*Interface: SessionTypeCatalog.defaultsOf* |
| 3. Apply the defaults | — | set the form type to sales and keep the defaults: Hook, Body×SP, Urgency, Outro; 3 panic buttons; sales frame for 30, 60, 90, 120 min; full rule set<br>*Interface: Not needed* | — |
| 4. Show the defaults | Render "Bán hàng" selected with the default blocks and the panic set "Phòng vắng", "Khách chê đắt", "Giữ chân người mới"; no sponsored option<br>*Interface: SessionFormViewModel.uiState* | Publish the new UiState<br>*Interface: SessionFormViewModel.uiState* | — |
| → Output State | "Bán hàng" selected; sponsored option hidden | form type = sales | sales defaults returned (4 block types, 1 Body per product, panic set of 3, frame for 4 durations) |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_002_SQ_001

#### Sequence: LD_SessionManagement_UC_002_SQ_001 — Select the sales session type   (Scenario: LD_SessionManagement_UC_002_SC_MAIN_001)
Participants: P1=User · P2=SessionFormScreen · P3=SessionFormViewModel · P4=SessionTypeCatalog
Input States: SessionFormScreen = S04 open for a new session, type not selected; SessionFormViewModel = New form, type not selected; SessionTypeCatalog = Constants of 3 types
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open for a new session, collectors registered |
| 2 | User | SessionFormScreen | tap "Bán hàng" in the session type selector | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SessionType.SALES |
| 2.1.1 | SessionFormViewModel | SessionTypeCatalog | SessionTypeCatalog.defaultsOf(type) | SessionType → SessionTypeDefaults | sync |  | main-safe; pure constants, no I/O; sales: structure Hook, Body×SP, Urgency, Outro; panic set code sales; sponsored option hidden; rule set full; Output: SessionTypeCatalog = sales defaults returned (4 block types, 1 Body per product, panic set of 3, frame for 4 durations) |
| 2.1.2 | SessionFormViewModel | SessionFormViewModel | set the form type to sales and keep the defaults: Hook, Body×SP, Urgency, Outro; 3 panic buttons; sales frame for 30, 60, 90, 120 min; full rule set (internal) | — | self |  |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState() | — → SessionFormUiState | async |  | thread=Main; Output: SessionFormViewModel = form type = sales; Output: SessionFormScreen = "Bán hàng" selected, sponsored option hidden |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Select Review Session Type

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_SessionManagement_UC_002_SQ_002<br>
**Description:** The user selects "Review" on S04; the form takes the review defaults and shows the sponsored-content option. Trigger: Touch

| Step | SessionFormScreen | SessionFormViewModel | SessionTypeCatalog |
| --- | --- | --- | --- |
| Input State | S04 open for a new session, type not selected | New form, type not selected | Constants of 3 types |
| 1. Select the type | Capture the choice and send the TypeSelected event<br>*Interface: SessionFormViewModel.onEvent* | Receive the event<br>*Interface: SessionFormViewModel.onEvent* | — |
| 2. Read the defaults | — | Request the defaults of the type<br>*Interface: SessionTypeCatalog.defaultsOf* | Return the structure, panic set, frame and rule set<br>*Interface: SessionTypeCatalog.defaultsOf* |
| 3. Apply the defaults | — | set the form type to review and keep the defaults: Mở, Trải nghiệm, Ưu-nhược, Kết luận; 3 panic buttons; review frame; show the sponsored option<br>*Interface: Not needed* | — |
| 4. Show the defaults | Render "Review" selected with the default blocks, the panic set "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề" and the sponsored-content option<br>*Interface: SessionFormViewModel.uiState* | Publish the new UiState<br>*Interface: SessionFormViewModel.uiState* | — |
| → Output State | "Review" selected; sponsored option displayed | form type = review | review defaults returned (4 blocks, block_type hook, experience, body, verdict, sponsored option = true) |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_002_SQ_002

#### Sequence: LD_SessionManagement_UC_002_SQ_002 — Select the review session type   (Scenario: LD_SessionManagement_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=SessionFormScreen · P3=SessionFormViewModel · P4=SessionTypeCatalog
Input States: SessionFormScreen = S04 open for a new session, type not selected; SessionFormViewModel = New form, type not selected; SessionTypeCatalog = Constants of 3 types
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open for a new session, collectors registered |
| 2 | User | SessionFormScreen | tap "Review" in the session type selector | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SessionType.REVIEW |
| 2.1.1 | SessionFormViewModel | SessionTypeCatalog | SessionTypeCatalog.defaultsOf(type) | SessionType → SessionTypeDefaults | sync |  | main-safe; pure constants, no I/O; review: structure Mở, Trải nghiệm, Ưu-nhược, Kết luận; panic set code share (SRS Q11); sponsored option shown; Output: SessionTypeCatalog = review defaults returned (4 blocks, block_type hook, experience, body, verdict, sponsored option = true) |
| 2.1.2 | SessionFormViewModel | SessionFormViewModel | set the form type to review and keep the defaults: Mở, Trải nghiệm, Ưu-nhược, Kết luận; 3 panic buttons; review frame; show the sponsored option (internal) | — | self |  |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState() | — → SessionFormUiState | async |  | thread=Main; Output: SessionFormViewModel = form type = review; Output: SessionFormScreen = "Review" selected, sponsored option displayed |

##### 3.1.3.2.2 Apply Sponsored Review Disclosure Rule

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_SessionManagement_UC_002_SQ_003<br>
**Description:** The user saves a new tiktok review session with category "mỹ phẩm", sponsored option on; the disclosure phrase joins the effective rules. Trigger: Touch

| Step | SessionFormScreen | AppNavHost | SessionFormViewModel | SessionRulesLoader | SessionEditor | EffectiveRulesResolver | SessionRepository | SessionDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S04 open, form valid | — | Form draft: tiktok, review, {mỹ phẩm}, sponsored on, 60 min | — | — | — | Sessions = M | live_sessions = M rows | Snapshot version N installed (bundled base or later sync) | Personal keywords of the owner | Plan = Free or Pro | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveClicked event<br>*Interface: SessionFormViewModel.onEvent* | — | 1. Receive the event<br>2. build the SessionDraft: tiktok, review, {mỹ phẩm}, sponsored on, 60 min; set busy<br>*Interface: SessionFormViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save<br>*Interface: SessionEditor.save* | — | 1. Receive the save request<br>2. check name, categories, duration; the sponsored option is allowed only for review<br>*Interface: SessionEditor.save* | — | — | — | — | — | — | — | — | — | — |
| 2. Load the effective rules | — | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the session | — | — | — | — | Request the insert of the DRAFT session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the session row<br>6. Request a sync after the write<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the session row<br>*Interface: SessionDao.upsert* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Open S05 | 1. Follow the effect and show S05<br>2. Navigate to S05 with the route and the session id<br>*Interface: SessionFormViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route products for the session<br>*Interface: AppNavHost.navigate* | Emit the one-shot effect<br>*Interface: SessionFormViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S05 displayed for the new session | — | not busy; S05 requested | effective rules loaded, include the cooperation disclosure phrase | — | — | Sessions = M + 1; new session in DRAFT | — | — | — | — | — | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_002_SQ_003

#### Sequence: LD_SessionManagement_UC_002_SQ_003 — Save a sponsored review session   (Scenario: LD_SessionManagement_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=SessionFormScreen · P3=AppNavHost · P4=SessionFormViewModel · P5=SessionRulesLoader · P6=SessionEditor · P7=EffectiveRulesResolver · P8=SessionRepository · P9=SessionDao · P10=DictionaryStore · P11=PersonalKeywordStore · P12=EntitlementRepository · P13=AuthRepository · P14=SyncEngine · P15=TimeSource · P16=AppStartGate
Input States: SessionFormScreen = S04 open, form valid; SessionFormViewModel = Form draft: tiktok, review, {mỹ phẩm}, sponsored on, 60 min; SessionRepository = Sessions = M; SessionDao = live_sessions = M rows; DictionaryStore = Snapshot version N installed (bundled base or later sync); PersonalKeywordStore = Personal keywords of the owner; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open, collectors registered |
| 2 | User | SessionFormScreen | tap save on S04 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SaveClicked; tiktok; {mỹ phẩm}; review; sponsored = on; 60 min |
| 2.1.1 | SessionFormViewModel | SessionFormViewModel | build the SessionDraft: tiktok, review, {mỹ phẩm}, sponsored on, 60 min; set busy (internal) | — | self |  |  |
| 2.1.2 | SessionFormViewModel | SessionEditor | SessionEditor.save(draft) | SessionDraft → Result<SaveSessionResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | SessionEditor | SessionEditor | check name, categories, duration; the sponsored option is allowed only for review (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | SessionEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform = tiktok; categories = {mỹ phẩm}; type = review; sponsored = true; Output: SessionRulesLoader = effective rules loaded, include the cooperation disclosure phrase |
| 2.1.2.1.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with platform in {tiktok, all}, category in {mỹ phẩm, all}, type null or review; query.sponsored = true, so the resolver keeps the disclosure phrase only for type = review (A-SP-38, A-F02-154) |
| 2.1.2.1.1.6 | SessionRulesLoader | SessionRulesLoader | return dictVersion N (internal) | — | self |  | the disclosure phrase "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]." stays in the rules as in Appendix B; the resolver of F05 decides it from RulesQuery.sponsored (A-F02-154) |
| 2.1.2.1.2 | SessionEditor | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; dictVersion = N pinned, sponsored stored as on |
| 2.1.2.1.2.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.2.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id (user id or guest) for owner_id |
| 2.1.2.1.2.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; one row: session_type = review, sponsored = true, status = DRAFT, dict_version = N; Output: SessionRepository = Sessions = M + 1, new session in DRAFT |
| 2.1.2.1.2.5 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; dirty = true; pushed when online and signed in |
| 2.1.2.1.3 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.4 | SessionEditor | SessionEditor | return Result.failure(SessionError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.5 | — | — | — | — | — | end |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.effects() | — → SessionFormUiEffect | async |  | thread=Main; UiEffect Navigate(route = products, sessionId); Output: SessionFormViewModel = not busy, S05 requested; Output: SessionFormScreen = S05 displayed for the new session |
| 2.1.3.1 | SessionFormScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = products with the id of the saved session; the Compose NavHost opens S05 (A-F02-203) |

##### 3.1.3.2.3 Select Knowledge Session Type

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_SessionManagement_UC_002_SQ_004<br>
**Description:** The user selects "Chia sẻ kiến thức" on S04; the form takes the knowledge defaults, needs no product and keeps the medical-claim rules. Trigger: Touch

| Step | SessionFormScreen | SessionFormViewModel | SessionTypeCatalog |
| --- | --- | --- | --- |
| Input State | S04 open for a new session, type not selected | New form, type not selected | Constants of 3 types |
| 1. Select the type | Capture the choice and send the TypeSelected event<br>*Interface: SessionFormViewModel.onEvent* | Receive the event<br>*Interface: SessionFormViewModel.onEvent* | — |
| 2. Read the defaults | — | Request the defaults of the type<br>*Interface: SessionTypeCatalog.defaultsOf* | Return the structure, panic set, frame and rule set<br>*Interface: SessionTypeCatalog.defaultsOf* |
| 3. Apply the defaults | — | set the form type to knowledge: Mở, Kiến thức×N (N = 1), Q&A, Kết; 3 panic buttons; products required = 0; medical-claim rules kept<br>*Interface: Not needed* | — |
| 4. Show the defaults | Render "Chia sẻ kiến thức" selected with the default blocks and the panic set "Phòng vắng", "Câu hỏi khó", "Chuyển chủ đề"; no sponsored option<br>*Interface: SessionFormViewModel.uiState* | Publish the new UiState<br>*Interface: SessionFormViewModel.uiState* | — |
| → Output State | "Chia sẻ kiến thức" selected; no product required | form type = knowledge | knowledge defaults returned (block_type hook, knowledge, qa, outro; N = 1; products required = 0) |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_002_SQ_004

#### Sequence: LD_SessionManagement_UC_002_SQ_004 — Select the knowledge session type   (Scenario: LD_SessionManagement_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=SessionFormScreen · P3=SessionFormViewModel · P4=SessionTypeCatalog
Input States: SessionFormScreen = S04 open for a new session, type not selected; SessionFormViewModel = New form, type not selected; SessionTypeCatalog = Constants of 3 types
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S04 open for a new session, collectors registered |
| 2 | User | SessionFormScreen | tap "Chia sẻ kiến thức" in the session type selector | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionFormScreen | SessionFormViewModel | SessionFormViewModel.onEvent(event) | SessionFormUiEvent → Unit | sync |  | UiEvent SessionType.KNOWLEDGE |
| 2.1.1 | SessionFormViewModel | SessionTypeCatalog | SessionTypeCatalog.defaultsOf(type) | SessionType → SessionTypeDefaults | sync |  | main-safe; pure constants, no I/O; knowledge: structure Mở, Kiến thức×N, Q&A, Kết; N = 1; products required = 0; rule set keeps the medical-claim rules; Output: SessionTypeCatalog = knowledge defaults returned (block_type hook, knowledge, qa, outro, N = 1, products required = 0) |
| 2.1.2 | SessionFormViewModel | SessionFormViewModel | set the form type to knowledge: Mở, Kiến thức×N (N = 1), Q&A, Kết; 3 panic buttons; products required = 0; medical-claim rules kept (internal) | — | self |  |  |
| 2.1.3 | SessionFormViewModel | SessionFormScreen | SessionFormViewModel.uiState() | — → SessionFormUiState | async |  | thread=Main; Output: SessionFormViewModel = form type = knowledge; Output: SessionFormScreen = "Chia sẻ kiến thức" selected, no product required |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 SessionManagement – Duplicate Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_SessionManagement_UC_003<br>
**Description:** The SW shall create a new session in DRAFT state from an earlier session of the user by copying its settings, products, script and timeline items.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Duplicate Session with Products, Script and Timeline

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_SessionManagement_UC_003_SQ_001<br>
**Description:** A Pro user duplicates an earlier session from S03; the copy is a DRAFT with 2 products, 1 script of 5 blocks and 3 milestones, with rules from the installed version. Trigger: Touch

| Step | SessionListScreen | SessionListViewModel | SessionRulesLoader | SessionDuplicator | EffectiveRulesResolver | PreCheckService | SessionRepository | ProductRepository | ScriptRepository | SessionDao | ProductDao | ScriptDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | TimelineRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 lists the earlier session ENDED | Not busy | — | — | — | — | 1 earlier session: 2 products, 1 script, 3 milestones | Earlier session has 2 products SP1, SP2 | Earlier session has 1 script of 5 blocks | — | — | — | Installed dictionary version N2 (earlier session pinned N1) | — | Plan = Pro | Earlier session has 3 milestones | — | — | — | — |
| 1. Tap duplicate | Capture the tap and send the DuplicateClicked event<br>*Interface: SessionListViewModel.onEvent* | Receive the event and set busy<br>*Interface: SessionListViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the duplicate<br>*Interface: SessionDuplicator.duplicate* | — | Receive the duplicate request<br>*Interface: SessionDuplicator.duplicate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Read the earlier session | — | — | — | Read the earlier session<br>*Interface: SessionRepository.get* | — | — | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — | — | — | — | — | — |
| 3. Load the rules of the copy | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. return the installed dictVersion for the copy<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | 1. Request the insert of the new DRAFT session<br>2. check every copy step result; one failure discards the new session<br>*Interface: SessionRepository.create* | — | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the new session row (copy_pending = 1, hidden from the list)<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert* | — | — | Insert the new row<br>*Interface: SessionDao.upsert* | — | — | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Copy the products | — | — | — | Request the copy of the products<br>*Interface: ProductRepository.copyAll* | — | — | — | 1. Receive the copy request<br>2. Read the product rows<br>3. Wait until the app start is ready<br>4. Read the owner id<br>5. Read the current time for updated_at<br>6. Write the copied rows<br>*Incoming Interface: ProductRepository.copyAll*<br>*Outgoing Interface: ProductDao.items*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ProductDao.insertAll* | — | — | 1. Return the rows of the earlier session<br>2. Insert 2 product rows<br>*Interface: ProductDao.items*<br>*Interface: ProductDao.insertAll* | — | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Copy the script | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id<br>3. Ask whether another script may be saved<br>4. allowed: copy the script with its blocks, mapping the product ids<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — | — | — | — | — | — | — | Return allowed = true for Pro<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | Request the copy of the script<br>*Interface: ScriptRepository.copyScript* | — | Receive the event and scan the copy (F04)<br>*Interface: ScriptRepository.savedEvents* | — | — | 1. Receive the copy request<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the script row<br>5. Read the block rows<br>6. Read the current time for updated_at<br>7. Write the copied script<br>8. Emit one ScriptSavedEvent<br>*Incoming Interface: ScriptRepository.copyScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: ScriptDao.scriptOf*<br>*Outgoing Interface: ScriptDao.blocks*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents* | — | — | 1. Return the row<br>2. Return the 5 blocks<br>3. Insert the script and 5 blocks<br>*Interface: ScriptDao.scriptOf*<br>*Interface: ScriptDao.blocks*<br>*Interface: ScriptDao.insertScript* | — | — | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 6. Copy the milestones | — | — | — | 1. Request the copy of the milestones<br>2. Only when a copy step failed: discard the half-built session<br>*Interface: TimelineRepository.copyItems*<br>*Interface: SessionRepository.discard* | — | — | 1. Only after a failed step: soft-delete the session tree<br>2. Read the current time for deleted_at<br>3. Failure path: mark the session tree deleted<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.discard*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.softDeleteTree*<br>*Outgoing Interface: SyncEngine.requestSync* | — | — | Failure path: set deleted_at on the session, products and scripts<br>*Interface: SessionDao.softDeleteTree* | — | — | — | — | — | Copy the milestones with new ids and map each product id by pin code<br>*Interface: TimelineRepository.copyItems* | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 7. Finish the copy | — | — | — | Mark the copy complete after the last copy step<br>*Interface: SessionRepository.finishCopy* | — | — | 1. Receive the finish request<br>2. Read the current time<br>3. Clear the pending flag and mark the session tree dirty<br>4. Request one sync after the write<br>*Incoming Interface: SessionRepository.finishCopy*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.clearCopyPending*<br>*Outgoing Interface: SyncEngine.requestSync* | — | — | Clear copy_pending and set dirty on the session, products, scripts and blocks<br>*Interface: SessionDao.clearCopyPending* | — | — | — | — | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 8. Tell the user about a failed copy (only when a step failed) | Show 1 notice with the key storage_failed<br>*Interface: SessionListViewModel.effects* | 1. Map the failure to the storage notice and clear busy<br>2. Emit the one-shot effect<br>*Interface: SessionListViewModel.effects* | — | Return Result.failure(SessionError.StorageFailed) after the discard<br>*Interface: SessionDuplicator.duplicate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Show the list | Render the list: the new session in DRAFT next to the earlier session<br>*Interface: SessionListViewModel.uiState* | 1. Receive the summaries and build the rows<br>2. Publish the new UiState<br>*Incoming Interface: SessionRepository.observeSessions*<br>*Outgoing Interface: SessionListViewModel.uiState* | — | — | — | — | 1. Map the rows to session summaries<br>2. Emit the session summaries<br>*Incoming Interface: SessionDao.observeAll*<br>*Outgoing Interface: SessionRepository.observeSessions* | — | — | Re-emit the session rows<br>*Interface: SessionDao.observeAll* | — | — | — | — | — | — | — | — | — | — |
| → Output State | S03 lists the new DRAFT session next to the earlier one | not busy; 2 rows | rules resolved from the installed version | — | — | — | new session in DRAFT; earlier session unchanged | 2 products copied to the new session | 1 script with 5 blocks copied | — | — | — | — | — | — | 3 milestones copied | — | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_003_SQ_001

#### Sequence: LD_SessionManagement_UC_003_SQ_001 — Duplicate a session with products, script and milestones   (Scenario: LD_SessionManagement_UC_003_SC_MAIN_001)
Participants: P1=User · P2=SessionListScreen · P3=SessionListViewModel · P4=SessionRulesLoader · P5=SessionDuplicator · P6=EffectiveRulesResolver · P7=PreCheckService · P8=SessionRepository · P9=ProductRepository · P10=ScriptRepository · P11=SessionDao · P12=ProductDao · P13=ScriptDao · P14=DictionaryStore · P15=PersonalKeywordStore · P16=EntitlementRepository · P17=TimelineRepository · P18=AuthRepository · P19=SyncEngine · P20=TimeSource · P21=AppStartGate
Input States: SessionListScreen = S03 lists the earlier session ENDED; SessionListViewModel = Not busy; SessionRepository = 1 earlier session: 2 products, 1 script, 3 milestones; ProductRepository = Earlier session has 2 products SP1, SP2; ScriptRepository = Earlier session has 1 script of 5 blocks; DictionaryStore = Installed dictionary version N2 (earlier session pinned N1); EntitlementRepository = Plan = Pro; TimelineRepository = Earlier session has 3 milestones
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S03 open, collectors registered |
| 2 | User | SessionListScreen | tap duplicate on the earlier session of S03 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionListScreen | SessionListViewModel | SessionListViewModel.onEvent(event) | SessionListUiEvent → Unit | sync |  | UiEvent DuplicateClicked(sessionId); plan = Pro |
| 2.1.1 | SessionListViewModel | SessionDuplicator | SessionDuplicator.duplicate(sourceSessionId) | String → Result<DuplicateOutcome> | sync |  | main-safe; single-flight: a second tap while busy is dropped |
| 2.1.1.1 | SessionDuplicator | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | earlier session: title, platform, type, categories, minutes; phase ENDED is not copied |
| 2.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | SessionDuplicator | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform, categories and type of the earlier session; Output: SessionRulesLoader = rules resolved from the installed version |
| 2.1.1.2.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.1.2.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.1.2.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.1.2.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.1.2.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; filter as for a new session; query.sponsored = the sponsored flag of the stored session (A-SP-38) |
| 2.1.1.2.6 | SessionRulesLoader | SessionRulesLoader | return the installed dictVersion for the copy (internal) | — | self |  |  |
| 2.1.1.3 | SessionDuplicator | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; new id; same title, platform, type, categories, minutes; DRAFT; draft.copyPending = true: the row is hidden from the list and no sync is requested until finishCopy (A-F02-214) |
| 2.1.1.3.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.3.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id |
| 2.1.1.3.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.3.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; copy_pending = 1; started_at, ended_at, actual_seconds and execution_rate = null; privacy_mode = ON; Output: SessionRepository = new session in DRAFT, earlier session unchanged |
| 2.1.1.4 | SessionDuplicator | SessionDuplicator | check every copy step result; one failure discards the new session (internal) | — | self | alt [all steps succeeded] |  |
| 2.1.1.4.1 | SessionDuplicator | ProductRepository | ProductRepository.copyAll(fromSessionId, toSessionId) | String, String → Result<Map<String, String>> | sync |  | main-safe; new ids, same pin codes SP1 and SP2; returns old id to new id; no sync request: the copy is not synced before finishCopy (A-F02-214) |
| 2.1.1.4.1.1 | ProductRepository | ProductDao | ProductDao.items(sessionId) | String → List<ProductEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.1.4.1.2 | ProductRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.4.1.3 | ProductRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the copied rows |
| 2.1.1.4.1.4 | ProductRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.1.5 | ProductRepository | ProductDao | ProductDao.insertAll(entities) | List<ProductEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; dirty = true; Output: ProductRepository = 2 products copied to the new session |
| 2.1.1.4.2 | SessionDuplicator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.4.3 | SessionDuplicator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id to count the saved scripts |
| 2.1.1.4.4 | SessionDuplicator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Pro plan: no limit |
| 2.1.1.4.5 | SessionDuplicator | SessionDuplicator | allowed: copy the script with its blocks, mapping the product ids (internal) | — | self | alt [allowed] |  |
| 2.1.1.4.5.1 | SessionDuplicator | ScriptRepository | ScriptRepository.copyScript(fromSessionId, toSessionId, productIdMap) | String, String, Map<String, String> → Result<Boolean> | sync |  | main-safe; 1 script, 5 blocks, same order_idx; block product ids mapped; no sync request (A-F02-214) |
| 2.1.1.4.5.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.4.5.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 2.1.1.4.5.1.3 | ScriptRepository | ScriptDao | ScriptDao.scriptOf(sessionId) | String → ScriptEntity? | sync |  | thread=Dispatchers.IO |
| 2.1.1.4.5.1.4 | ScriptRepository | ScriptDao | ScriptDao.blocks(sessionId) | String → List<ScriptBlockEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.1.4.5.1.5 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.5.1.6 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source kept; dirty = true; Output: ScriptRepository = 1 script with 5 blocks copied |
| 2.1.1.4.5.1.7 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the copy is scanned like any stored script |
| 2.1.1.4.5.2 | — | — | — | — | — | else [not allowed] |  |
| 2.1.1.4.5.3 | SessionDuplicator | SessionDuplicator | skip the script and remember scriptCopied = false (internal) | — | self |  | see LD_SessionManagement_UC_003_SC_EXCEPTION_001 |
| 2.1.1.4.5.4 | — | — | — | — | — | end |  |
| 2.1.1.4.6 | SessionDuplicator | TimelineRepository | TimelineRepository.copyItems(fromSessionId, toSessionId) | String, String → Result<Int> | sync |  | SP-11; run after the products so that F06 can map the productId of each milestone by pinCode through ProductRepository.products (A-SP-38, A-F02-156); Output: TimelineRepository = 3 milestones copied |
| 2.1.1.4.7 | SessionDuplicator | SessionRepository | SessionRepository.finishCopy(sessionId) | String → Result<Unit> | sync |  | main-safe; every copy step succeeded: the session leaves the pending state and appears in the list; ONE sync request for the whole tree (A-F02-214) |
| 2.1.1.4.7.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.7.2 | SessionRepository | SessionDao | SessionDao.clearCopyPending(sessionId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; one transaction: copy_pending = 0 and dirty = true on the session, its products, scripts and blocks |
| 2.1.1.4.7.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.4.8 | — | — | — | — | — | else [a step failed] |  |
| 2.1.1.4.9 | SessionDuplicator | SessionRepository | SessionRepository.discard(sessionId) | String → Result<Unit> | sync |  | soft-deletes the half-built session with its products and scripts |
| 2.1.1.4.9.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.9.2 | SessionRepository | SessionDao | SessionDao.softDeleteTree(sessionId, nowMs) | String, Long → Unit | sync |  | thread=Dispatchers.IO; one transaction |
| 2.1.1.4.9.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.4.10 | SessionDuplicator | SessionDuplicator | return Result.failure(SessionError.StorageFailed) after the discard (internal) | — | self |  | A-F02-213; nothing of the half-built copy stays visible |
| 2.1.1.4.11 | — | — | — | — | — | end |  |
| 2.1.2 | SessionListViewModel | SessionListScreen | SessionListViewModel.effects() | — → SessionListUiEffect | async | alt [duplicate returned failure] | thread=Main; UiEffect ShowSnackbar(messageKey = storage_failed); busy is lowered when the command returns, not only on a Room emission (A-F02-213) |
| 2.1.2.1 | — | — | — | — | — | end |  |
| 3 | SessionDao | SessionRepository | SessionDao.observeAll(ownerId) | String → List<SessionEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | SessionRepository | SessionListViewModel | SessionRepository.observeSessions() | — → List<SessionSummary> | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | SessionListViewModel | SessionListScreen | SessionListViewModel.uiState() | — → SessionListUiState | async |  | thread=Main; Output: SessionListViewModel = not busy, 2 rows; Output: SessionListScreen = S03 lists the new DRAFT session next to the earlier one |

#### 3.1.4.2 Alternate Scenario

*None defined.*

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Duplicate Session without Script When Free Limit Is Reached

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_SessionManagement_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_SessionManagement_UC_003_SQ_002<br>
**Description:** A Free user with 3 saved scripts duplicates a session; the copy gets the products and milestones but no script, and one notice explains why. Trigger: Touch

| Step | SessionListScreen | SessionListViewModel | SessionRulesLoader | SessionDuplicator | EffectiveRulesResolver | SessionRepository | ProductRepository | ScriptRepository | SessionDao | ProductDao | ScriptDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | TimelineRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S03 lists the earlier session ENDED | Not busy | — | — | — | 1 earlier session: 2 products, 1 script, 3 milestones | Earlier session has 2 products | Owner holds 3 saved scripts | — | — | 3 script rows of the owner | Installed dictionary version N2 | — | Plan = Free | Earlier session has 3 milestones | — | — | — | — |
| 1. Tap duplicate | Capture the tap and send the DuplicateClicked event<br>*Interface: SessionListViewModel.onEvent* | Receive the event and set busy<br>*Interface: SessionListViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the duplicate<br>*Interface: SessionDuplicator.duplicate* | — | Receive the duplicate request<br>*Interface: SessionDuplicator.duplicate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Read the earlier session | — | — | — | Read the earlier session<br>*Interface: SessionRepository.get* | — | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — | — | — | — | — | — |
| 3. Load the rules of the copy | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. return the installed dictVersion for the copy<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | 1. Request the insert of the new DRAFT session<br>2. check every copy step result; one failure discards the new session<br>*Interface: SessionRepository.create* | — | 1. Receive the new session<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the new session row (copy_pending = 1, hidden from the list)<br>*Incoming Interface: SessionRepository.create*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.upsert* | — | — | Insert the new row<br>*Interface: SessionDao.upsert* | — | — | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Copy the products | — | — | — | Request the copy of the products<br>*Interface: ProductRepository.copyAll* | — | — | 1. Receive the copy request<br>2. Read the product rows<br>3. Wait until the app start is ready<br>4. Read the owner id<br>5. Read the current time for updated_at<br>6. Write the copied rows<br>*Incoming Interface: ProductRepository.copyAll*<br>*Outgoing Interface: ProductDao.items*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ProductDao.insertAll* | — | — | 1. Return the rows of the earlier session<br>2. Insert 2 product rows<br>*Interface: ProductDao.items*<br>*Interface: ProductDao.insertAll* | — | — | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Check the script limit | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id<br>3. Ask whether another script may be saved<br>4. script is not copied because the Free limit of 3 scripts is reached; remember scriptCopied = false<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | — | — | Return 3<br>*Interface: ScriptDao.countSaved* | — | — | 1. Count the saved scripts and compare with the Free limit of 3<br>2. Ask for the saved scripts<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 6. Copy the milestones | — | — | — | 1. Request the copy of the milestones<br>2. Only when a copy step failed: discard the half-built session<br>*Interface: TimelineRepository.copyItems*<br>*Interface: SessionRepository.discard* | — | 1. Only after a failed step: soft-delete the session tree<br>2. Read the current time for deleted_at<br>3. Failure path: mark the session tree deleted<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.discard*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.softDeleteTree*<br>*Outgoing Interface: SyncEngine.requestSync* | — | — | Failure path: set deleted_at on the session, products and scripts<br>*Interface: SessionDao.softDeleteTree* | — | — | — | — | — | Copy the milestones with new ids and map each product id by pin code<br>*Interface: TimelineRepository.copyItems* | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 7. Finish the copy | — | — | — | Mark the copy complete after the last copy step<br>*Interface: SessionRepository.finishCopy* | — | 1. Receive the finish request<br>2. Read the current time<br>3. Clear the pending flag and mark the session tree dirty<br>4. Request one sync after the write<br>*Incoming Interface: SessionRepository.finishCopy*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.clearCopyPending*<br>*Outgoing Interface: SyncEngine.requestSync* | — | — | Clear copy_pending and set dirty on the session, products, scripts and blocks<br>*Interface: SessionDao.clearCopyPending* | — | — | — | — | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 8. Tell the user about a failed copy (only when a step failed) | Show 1 notice with the key storage_failed<br>*Interface: SessionListViewModel.effects* | 1. Map the failure to the storage notice and clear busy<br>2. Emit the one-shot effect<br>*Interface: SessionListViewModel.effects* | — | Return Result.failure(SessionError.StorageFailed) after the discard<br>*Interface: SessionDuplicator.duplicate* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Tell the user | Show 1 notice that the script was not copied because the Free plan saves at most 3 scripts (no SRS text; wording outside the SRS)<br>*Interface: SessionListViewModel.effects* | Emit the one-shot effect<br>*Interface: SessionListViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 10. Show the list | Render the list: the new DRAFT session has 2 products, 3 milestones and no script<br>*Interface: SessionListViewModel.uiState* | 1. Receive the summaries and build the rows<br>2. Publish the new UiState<br>*Incoming Interface: SessionRepository.observeSessions*<br>*Outgoing Interface: SessionListViewModel.uiState* | — | — | — | 1. Map the rows to session summaries<br>2. Emit the session summaries<br>*Incoming Interface: SessionDao.observeAll*<br>*Outgoing Interface: SessionRepository.observeSessions* | — | — | Re-emit the session rows<br>*Interface: SessionDao.observeAll* | — | — | — | — | — | — | — | — | — | — |
| → Output State | 1 notice shown; S03 lists the new DRAFT session; 1 notice about the script limit | not busy | rules resolved from the installed version | — | — | new session in DRAFT; earlier session unchanged | 2 products copied to the new session | saved scripts of the owner = 3, 0 script rows written for the copy | — | — | script rows of the owner = 3, 0 rows written for the copy | — | — | — | 3 milestones copied | — | — | — | — |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_SessionManagement_UC_003_SQ_002

#### Sequence: LD_SessionManagement_UC_003_SQ_002 — Duplicate a session without its script at the Free limit   (Scenario: LD_SessionManagement_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=SessionListScreen · P3=SessionListViewModel · P4=SessionRulesLoader · P5=SessionDuplicator · P6=EffectiveRulesResolver · P7=SessionRepository · P8=ProductRepository · P9=ScriptRepository · P10=SessionDao · P11=ProductDao · P12=ScriptDao · P13=DictionaryStore · P14=PersonalKeywordStore · P15=EntitlementRepository · P16=TimelineRepository · P17=AuthRepository · P18=SyncEngine · P19=TimeSource · P20=AppStartGate
Input States: SessionListScreen = S03 lists the earlier session ENDED; SessionListViewModel = Not busy; SessionRepository = 1 earlier session: 2 products, 1 script, 3 milestones; ProductRepository = Earlier session has 2 products; ScriptRepository = Owner holds 3 saved scripts; ScriptDao = 3 script rows of the owner; DictionaryStore = Installed dictionary version N2; EntitlementRepository = Plan = Free; TimelineRepository = Earlier session has 3 milestones
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S03 open, collectors registered |
| 2 | User | SessionListScreen | tap duplicate on the earlier session of S03 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | SessionListScreen | SessionListViewModel | SessionListViewModel.onEvent(event) | SessionListUiEvent → Unit | sync |  | UiEvent DuplicateClicked(sessionId); plan = Free; 3 saved scripts |
| 2.1.1 | SessionListViewModel | SessionDuplicator | SessionDuplicator.duplicate(sourceSessionId) | String → Result<DuplicateOutcome> | sync |  | main-safe; single-flight: a second tap while busy is dropped |
| 2.1.1.1 | SessionDuplicator | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | earlier session: title, platform, type, categories, minutes; phase ENDED is not copied |
| 2.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | SessionDuplicator | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; platform, categories and type of the earlier session; Output: SessionRulesLoader = rules resolved from the installed version |
| 2.1.1.2.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.1.2.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.1.2.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.1.2.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.1.2.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; filter as for a new session; query.sponsored = the sponsored flag of the stored session (A-SP-38) |
| 2.1.1.2.6 | SessionRulesLoader | SessionRulesLoader | return the installed dictVersion for the copy (internal) | — | self |  |  |
| 2.1.1.3 | SessionDuplicator | SessionRepository | SessionRepository.create(draft, dictVersion) | SessionDraft, Int → Result<LiveSessionRecord> | sync |  | main-safe; new id; same title, platform, type, categories, minutes; DRAFT; draft.copyPending = true: the row is hidden from the list and no sync is requested until finishCopy (A-F02-214) |
| 2.1.1.3.1 | SessionRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.3.2 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id |
| 2.1.1.3.3 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.3.4 | SessionRepository | SessionDao | SessionDao.upsert(entity) | SessionEntity → Unit | sync |  | thread=Dispatchers.IO; copy_pending = 1; started_at, ended_at, actual_seconds and execution_rate = null; privacy_mode = ON; Output: SessionRepository = new session in DRAFT, earlier session unchanged |
| 2.1.1.4 | SessionDuplicator | SessionDuplicator | check every copy step result; one failure discards the new session (internal) | — | self | alt [all steps succeeded] |  |
| 2.1.1.4.1 | SessionDuplicator | ProductRepository | ProductRepository.copyAll(fromSessionId, toSessionId) | String, String → Result<Map<String, String>> | sync |  | main-safe; new ids, same pin codes SP1 and SP2; returns old id to new id; no sync request: the copy is not synced before finishCopy (A-F02-214) |
| 2.1.1.4.1.1 | ProductRepository | ProductDao | ProductDao.items(sessionId) | String → List<ProductEntity> | sync |  | thread=Dispatchers.IO |
| 2.1.1.4.1.2 | ProductRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.4.1.3 | ProductRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the copied rows |
| 2.1.1.4.1.4 | ProductRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.1.5 | ProductRepository | ProductDao | ProductDao.insertAll(entities) | List<ProductEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; dirty = true; Output: ProductRepository = 2 products copied to the new session |
| 2.1.1.4.2 | SessionDuplicator | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.4.3 | SessionDuplicator | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id to count the saved scripts |
| 2.1.1.4.4 | SessionDuplicator | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free plan, 3 saved scripts: QuotaDecision.allowed = false |
| 2.1.1.4.4.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | all sources and sessions of the owner = 3 |
| 2.1.1.4.4.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.1.4.5 | SessionDuplicator | SessionDuplicator | script is not copied because the Free limit of 3 scripts is reached; remember scriptCopied = false (internal) | — | self |  | A-F02-122: the session is still duplicated |
| 2.1.1.4.6 | SessionDuplicator | TimelineRepository | TimelineRepository.copyItems(fromSessionId, toSessionId) | String, String → Result<Int> | sync |  | SP-11; run after the products so that F06 can map the productId of each milestone by pinCode through ProductRepository.products (A-SP-38, A-F02-156); Output: TimelineRepository = 3 milestones copied |
| 2.1.1.4.7 | SessionDuplicator | SessionRepository | SessionRepository.finishCopy(sessionId) | String → Result<Unit> | sync |  | main-safe; every copy step succeeded: the session leaves the pending state and appears in the list; ONE sync request for the whole tree (A-F02-214) |
| 2.1.1.4.7.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.7.2 | SessionRepository | SessionDao | SessionDao.clearCopyPending(sessionId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; one transaction: copy_pending = 0 and dirty = true on the session, its products, scripts and blocks |
| 2.1.1.4.7.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.4.8 | — | — | — | — | — | else [a step failed] |  |
| 2.1.1.4.9 | SessionDuplicator | SessionRepository | SessionRepository.discard(sessionId) | String → Result<Unit> | sync |  | soft-deletes the half-built session with its products and scripts |
| 2.1.1.4.9.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.4.9.2 | SessionRepository | SessionDao | SessionDao.softDeleteTree(sessionId, nowMs) | String, Long → Unit | sync |  | thread=Dispatchers.IO; one transaction |
| 2.1.1.4.9.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.4.10 | SessionDuplicator | SessionDuplicator | return Result.failure(SessionError.StorageFailed) after the discard (internal) | — | self |  | A-F02-213; nothing of the half-built copy stays visible |
| 2.1.1.4.11 | — | — | — | — | — | end |  |
| 2.1.2 | SessionListViewModel | SessionListScreen | SessionListViewModel.effects() | — → SessionListUiEffect | async | alt [duplicate returned failure] | thread=Main; UiEffect ShowSnackbar(messageKey = storage_failed); busy is lowered when the command returns, not only on a Room emission (A-F02-213) |
| 2.1.2.1 | — | — | — | — | — | end |  |
| 3 | SessionListViewModel | SessionListScreen | SessionListViewModel.effects() | — → SessionListUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = script_not_copied_free_limit); the duplicate result has scriptCopied = false; Output: SessionListViewModel = not busy; Output: SessionListScreen = 1 notice shown |
| 4 | SessionDao | SessionRepository | SessionDao.observeAll(ownerId) | String → List<SessionEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | SessionRepository | SessionListViewModel | SessionRepository.observeSessions() | — → List<SessionSummary> | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | SessionListViewModel | SessionListScreen | SessionListViewModel.uiState() | — → SessionListUiState | async |  | thread=Main; Output: SessionListScreen = S03 lists the new DRAFT session, 1 notice about the script limit |

---

### 3.1.5 ProductEntry – Save Product

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ProductEntry_UC_001<br>
**Description:** The SW shall save a product of a session with its pin code, name, category, list price, live price, gift, two to three USPs, an optional deal quantity and an advertising approval flag, and shall block the save when the product has fewer than two USPs.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Save Product with Required Fields

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ProductEntry_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ProductEntry_UC_001_SQ_001<br>
**Description:** The user saves the first product "Serum dưỡng ẩm A" (category "mỹ phẩm", 2 USPs, deal quantity 100); it gets pin code SP1 and is listed on S05. Trigger: Touch

| Step | ProductScreen | ProductViewModel | ProductEditor | SessionRepository | ProductRepository | SessionDao | ProductDao | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S05 open, form filled | Editable (DRAFT), not busy | — | Session DRAFT | Products = P | — | products rows = P | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveProduct event<br>*Interface: ProductViewModel.onEvent* | 1. Receive the event<br>2. build the ProductDraft: 2 USPs, deal quantity 100, ad approval false; set busy<br>*Interface: ProductViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: ProductEditor.save* | 1. Receive the save request<br>2. check name, 2 to 3 non-empty USPs, non-negative whole prices; no ad flag needed for "mỹ phẩm"<br>*Interface: ProductEditor.save* | — | — | — | — | — | — | — | — |
| 2. Compare the category | — | — | 1. Read the session categories<br>2. category "mỹ phẩm" is already in the session categories: nothing to add, no rules reload<br>*Interface: SessionRepository.get* | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — |
| 3. Store the product | — | — | Request the insert of the product<br>*Interface: ProductRepository.save* | — | 1. Receive the product<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the row with the next free pin code<br>6. Request a sync after the write<br>*Incoming Interface: ProductRepository.save*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ProductDao.insertWithNextPin*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Insert the product row<br>*Interface: ProductDao.insertWithNextPin* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Show the list | Render the list with 1 product SP1 and close the form<br>*Interface: ProductViewModel.uiState* | 1. Receive the products and build the rows<br>2. Publish the new UiState<br>*Incoming Interface: ProductRepository.observe*<br>*Outgoing Interface: ProductViewModel.uiState* | — | — | 1. Map the rows to product details<br>2. Emit the product details<br>*Incoming Interface: ProductDao.observe*<br>*Outgoing Interface: ProductRepository.observe* | — | Re-emit the product rows<br>*Interface: ProductDao.observe* | — | — | — | — |
| → Output State | S05 lists 1 product with pin code SP1; session categories unchanged | not busy; 1 product row SP1 | — | — | 1 product stored with pin code SP1 | — | — | — | — | — | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ProductEntry_UC_001_SQ_001

#### Sequence: LD_ProductEntry_UC_001_SQ_001 — Save a product with the required fields   (Scenario: LD_ProductEntry_UC_001_SC_MAIN_001)
Participants: P1=User · P2=ProductScreen · P3=ProductViewModel · P4=ProductEditor · P5=SessionRepository · P6=ProductRepository · P7=SessionDao · P8=ProductDao · P9=AuthRepository · P10=SyncEngine · P11=TimeSource · P12=AppStartGate
Input States: ProductScreen = S05 open, form filled; ProductViewModel = Editable (DRAFT), not busy; SessionRepository = Session DRAFT; ProductRepository = Products = P; ProductDao = products rows = P
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S05 open, collectors registered |
| 2 | User | ProductScreen | tap save on S05 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ProductScreen | ProductViewModel | ProductViewModel.onEvent(event) | ProductUiEvent → Unit | sync |  | UiEvent SaveProduct; name = "Serum dưỡng ẩm A"; "mỹ phẩm"; 2 USPs; deal 100 |
| 2.1.1 | ProductViewModel | ProductViewModel | build the ProductDraft: 2 USPs, deal quantity 100, ad approval false; set busy (internal) | — | self |  |  |
| 2.1.2 | ProductViewModel | ProductEditor | ProductEditor.save(sessionId, draft) | String, ProductDraft → Result<SaveProductResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ProductEditor | ProductEditor | check name, 2 to 3 non-empty USPs, non-negative whole prices; no ad flag needed for "mỹ phẩm" (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | ProductEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | session categories = {mỹ phẩm} |
| 2.1.2.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.2.1.2 | ProductEditor | ProductEditor | category "mỹ phẩm" is already in the session categories: nothing to add, no rules reload (internal) | — | self |  |  |
| 2.1.2.1.3 | ProductEditor | ProductRepository | ProductRepository.save(sessionId, draft) | String, ProductDraft → Result<ProductDetail> | sync |  | main-safe; |
| 2.1.2.1.3.1 | ProductRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.3.2 | ProductRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id |
| 2.1.2.1.3.3 | ProductRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.3.4 | ProductRepository | ProductDao | ProductDao.insertWithNextPin(entity) | ProductEntity → ProductEntity | sync |  | thread=Dispatchers.IO; one transaction: next pin code = highest SPn + 1; one row: pin_code = SP1, name, category = mỹ phẩm, list_price = 450000, live_price = 390000, gift, 2 USPs, deal_qty = 100, has_ad_approval = false; Output: ProductRepository = 1 product stored with pin code SP1 |
| 2.1.2.1.3.5 | ProductRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.4 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.5 | ProductEditor | ProductEditor | return Result.failure(ProductError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.6 | — | — | — | — | — | end |  |
| 3 | ProductDao | ProductRepository | ProductDao.observe(sessionId) | String → List<ProductEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ProductRepository | ProductViewModel | ProductRepository.observe(sessionId) | String → List<ProductDetail> | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ProductViewModel | ProductScreen | ProductViewModel.uiState() | — → ProductUiState | async |  | thread=Main; Output: ProductViewModel = not busy, 1 product row SP1; Output: ProductScreen = S05 lists 1 product with pin code SP1, session categories unchanged |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Save TPBVSK Product and Load TPBVSK Rules

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ProductEntry_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ProductEntry_UC_001_SQ_002<br>
**Description:** The user saves a tpbvsk product with the advertising approval answered true; tpbvsk joins the session categories and the rules are loaded again. Trigger: Touch

| Step | ProductScreen | ProductViewModel | SessionRulesLoader | ProductEditor | EffectiveRulesResolver | SessionRepository | ProductRepository | SessionDao | ProductDao | DictionaryStore | PersonalKeywordStore | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S05 open, form filled | Editable (DRAFT), not busy | — | — | — | Session DRAFT | Products = P | — | products rows = P | — | — | — | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveProduct event<br>*Interface: ProductViewModel.onEvent* | 1. Receive the event<br>2. build the ProductDraft: tpbvsk, 3 USPs, ad approval true; set busy<br>*Interface: ProductViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: ProductEditor.save* | — | 1. Receive the save request<br>2. check name, 3 USPs and the answered ad flag (required for tpbvsk)<br>*Interface: ProductEditor.save* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Compare the category and the phase | — | — | — | Read the session categories and the phase<br>*Interface: SessionRepository.get* | — | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — | — | — | — |
| 3. Back to DRAFT first (READY only) | — | — | — | Move the session back to DRAFT before the product is written; skipped when the session is already DRAFT<br>*Interface: SessionRepository.updatePhase* | — | 1. Check READY to DRAFT in the table of SRS 5.2<br>2. Read the current time for updated_at<br>3. Write the phase and stamp<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.setPhase*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Update the phase column<br>*Interface: SessionDao.setPhase* | — | — | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 4. Store the product | — | — | — | Request the insert of the product<br>*Interface: ProductRepository.save* | — | — | 1. Receive the product<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the row with the next free pin code<br>6. Request a sync after the write<br>*Incoming Interface: ProductRepository.save*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ProductDao.insertWithNextPin*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Insert the product row<br>*Interface: ProductDao.insertWithNextPin* | — | — | — | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Load the rules again | — | — | 1. Receive the spec<br>2. Wait until the app start is ready<br>3. Read the snapshot<br>4. Read the personal keywords<br>5. Read the plan<br>6. Resolve the rules with the sponsored flag in the query<br>7. keep the tpbvsk mandatory phrase; return dictVersion N<br>*Incoming Interface: SessionRulesLoader.load*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: DictionaryStore.snapshot*<br>*Outgoing Interface: PersonalKeywordStore.current*<br>*Outgoing Interface: EntitlementRepository.current*<br>*Outgoing Interface: EffectiveRulesResolver.resolve* | Request the effective rules of the session spec (category tpbvsk is new)<br>*Interface: SessionRulesLoader.load* | Filter by platform, category, type, version and sponsored flag; merge personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | Return the snapshot and its version<br>*Interface: DictionaryStore.snapshot* | Return the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 6. Add the category and pin the version | — | — | — | 1. Request the new category with the dictVersion of the load<br>2. a failure of the load or of the category write: return Result.failure(ProductError.StorageFailed)<br>*Interface: SessionRepository.addCategory* | — | 1. Receive the category and the dict version<br>2. Read the current time for updated_at<br>3. Append the category and pin the version in one transaction<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.addCategory*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.appendCategory*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Append the category and set dict_version in one write<br>*Interface: SessionDao.appendCategory* | — | — | — | — | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — |
| 6. Show the list | Render the list with 2 products SP1 and SP2<br>*Interface: ProductViewModel.uiState* | 1. Receive the products and build the rows<br>2. Publish the new UiState<br>*Incoming Interface: ProductRepository.observe*<br>*Outgoing Interface: ProductViewModel.uiState* | — | — | — | — | 1. Map the rows to product details<br>2. Emit the product details<br>*Incoming Interface: ProductDao.observe*<br>*Outgoing Interface: ProductRepository.observe* | — | Re-emit the product rows<br>*Interface: ProductDao.observe* | — | — | — | — | — | — | — |
| → Output State | S05 lists 2 products; session has a TPBVSK product | not busy; 2 product rows | effective rules include the tpbvsk mandatory phrase | — | — | categories = {mỹ phẩm, tpbvsk} | 2 products, new one SP2 | — | — | — | — | — | — | — | — | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ProductEntry_UC_001_SQ_002

#### Sequence: LD_ProductEntry_UC_001_SQ_002 — Save a TPBVSK product and load the TPBVSK rules   (Scenario: LD_ProductEntry_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=ProductScreen · P3=ProductViewModel · P4=SessionRulesLoader · P5=ProductEditor · P6=EffectiveRulesResolver · P7=SessionRepository · P8=ProductRepository · P9=SessionDao · P10=ProductDao · P11=DictionaryStore · P12=PersonalKeywordStore · P13=EntitlementRepository · P14=AuthRepository · P15=SyncEngine · P16=TimeSource · P17=AppStartGate
Input States: ProductScreen = S05 open, form filled; ProductViewModel = Editable (DRAFT), not busy; SessionRepository = Session DRAFT; ProductRepository = Products = P; ProductDao = products rows = P
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S05 open, collectors registered |
| 2 | User | ProductScreen | tap save on S05 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ProductScreen | ProductViewModel | ProductViewModel.onEvent(event) | ProductUiEvent → Unit | sync |  | UiEvent SaveProduct; name = "Viên uống bổ sung canxi B"; tpbvsk; 3 USPs; ad approval = true |
| 2.1.1 | ProductViewModel | ProductViewModel | build the ProductDraft: tpbvsk, 3 USPs, ad approval true; set busy (internal) | — | self |  |  |
| 2.1.2 | ProductViewModel | ProductEditor | ProductEditor.save(sessionId, draft) | String, ProductDraft → Result<SaveProductResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ProductEditor | ProductEditor | check name, 3 USPs and the answered ad flag (required for tpbvsk) (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | ProductEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | session categories = {mỹ phẩm}; tpbvsk is not in it |
| 2.1.2.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.2.1.2 | ProductEditor | ProductEditor | category tpbvsk is new for the session and the session is READY: it goes back to DRAFT before anything is written (internal) | — | self | alt [category is new and session is READY] | A-F02-119, A-F02-206; the session of this scenario is DRAFT, so this branch is skipped here |
| 2.1.2.1.2.1 | ProductEditor | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | to = SessionPhase.DRAFT; written first so a kill never leaves READY with the old rules |
| 2.1.2.1.2.1.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.2.1.2 | SessionRepository | SessionDao | SessionDao.setPhase(sessionId, phase, nowMs) | String, String, Long → Int | sync |  | thread=Dispatchers.IO; dirty = true |
| 2.1.2.1.2.1.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.2.2 | — | — | — | — | — | end |  |
| 2.1.2.1.3 | ProductEditor | ProductRepository | ProductRepository.save(sessionId, draft) | String, ProductDraft → Result<ProductDetail> | sync |  | main-safe; the product row is written after the phase (A-F02-206) |
| 2.1.2.1.3.1 | ProductRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.3.2 | ProductRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id |
| 2.1.2.1.3.3 | ProductRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.3.4 | ProductRepository | ProductDao | ProductDao.insertWithNextPin(entity) | ProductEntity → ProductEntity | sync |  | thread=Dispatchers.IO; one transaction: next pin code = highest SPn + 1; one row: pin_code = SP2, category = tpbvsk, has_ad_approval = true; Output: ProductRepository = 2 products, new one SP2 |
| 2.1.2.1.3.5 | ProductRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.4 | ProductEditor | ProductEditor | category tpbvsk is new for the session: load the rules again, then add the category and pin the dictionary version (internal) | — | self | alt [category is new] |  |
| 2.1.2.1.4.1 | ProductEditor | SessionRulesLoader | SessionRulesLoader.load(spec) | RulesSpec → Result<RulesSummary> | sync |  | main-safe; categories = {mỹ phẩm, tpbvsk}; platform and type of the session; Output: SessionRulesLoader = effective rules include the tpbvsk mandatory phrase |
| 2.1.2.1.4.1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the plan and the personal keywords is read (A-SP-51, A-F02-200) |
| 2.1.2.1.4.1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | installed snapshot from Room; no network; thread=Dispatchers.IO |
| 2.1.2.1.4.1.3 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value of the StateFlow is the personal keyword list of the owner |
| 2.1.2.1.4.1.4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan for RulesQuery.plan (A-SP-23); a guest is FREE |
| 2.1.2.1.4.1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | thread=Dispatchers.Default; pure; keep entries with category in {mỹ phẩm, tpbvsk, all}; query.sponsored = the sponsored flag of the stored session (A-SP-38) |
| 2.1.2.1.4.1.6 | SessionRulesLoader | SessionRulesLoader | keep the tpbvsk mandatory phrase; return dictVersion N (internal) | — | self |  | mandatory phrase: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" |
| 2.1.2.1.4.2 | ProductEditor | SessionRepository | SessionRepository.addCategory(sessionId, category, dictVersion) | String, String, Int → Result<Unit> | sync |  | main-safe; dictVersion = N from the load above; appends the category and pins the version in one write (A-F02-146, A-F02-206) |
| 2.1.2.1.4.2.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.4.2.2 | SessionRepository | SessionDao | SessionDao.appendCategory(sessionId, category, dictVersion, nowMs) | String, String, Int, Long → Int | sync |  | thread=Dispatchers.IO; one transaction: read the categories column, append "tpbvsk" when absent, set dict_version = N, dirty = true; Output: SessionRepository = categories = {mỹ phẩm, tpbvsk} |
| 2.1.2.1.4.2.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.4.3 | ProductEditor | ProductEditor | the load or the category write returned a failure: return Result.failure(ProductError.StorageFailed); the product row stays and the session is already DRAFT (internal) | — | self | alt [load or category write failed] | A-F02-206 |
| 2.1.2.1.4.3.1 | — | — | — | — | — | end |  |
| 2.1.2.1.4.4 | — | — | — | — | — | end |  |
| 2.1.2.1.5 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.6 | ProductEditor | ProductEditor | return Result.failure(ProductError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.7 | — | — | — | — | — | end |  |
| 3 | ProductDao | ProductRepository | ProductDao.observe(sessionId) | String → List<ProductEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ProductRepository | ProductViewModel | ProductRepository.observe(sessionId) | String → List<ProductDetail> | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ProductViewModel | ProductScreen | ProductViewModel.uiState() | — → ProductUiState | async |  | thread=Main; Output: ProductViewModel = not busy, 2 product rows; Output: ProductScreen = S05 lists 2 products, session has a TPBVSK product |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Save Product with Maximum 3 USPs

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ProductEntry_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_ProductEntry_UC_001_SQ_003<br>
**Description:** The user saves "Kem chống nắng C" with 3 USPs and no deal quantity; the add-USP control is disabled while 3 USPs are entered. Trigger: Touch

| Step | ProductScreen | ProductViewModel | ProductEditor | SessionRepository | ProductRepository | SessionDao | ProductDao | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S05 open, form filled | Editable (DRAFT), not busy | — | Session DRAFT | Products = P | — | products rows = P | — | — | — | — |
| 1. Tap save | Capture the tap and send the SaveProduct event<br>*Interface: ProductViewModel.onEvent* | 1. Receive the event<br>2. build the ProductDraft: 3 USPs, deal quantity null; the add-USP control stays disabled at 3 USPs; set busy<br>*Interface: ProductViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save<br>*Interface: ProductEditor.save* | 1. Receive the save request<br>2. check name, 3 non-empty USPs (upper bound of 2 to 3); an empty deal quantity is allowed<br>*Interface: ProductEditor.save* | — | — | — | — | — | — | — | — |
| 2. Compare the category | — | — | 1. Read the session categories<br>2. category "mỹ phẩm" is already in the session categories: nothing to add<br>*Interface: SessionRepository.get* | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — | — | — |
| 3. Store the product | — | — | Request the insert of the product<br>*Interface: ProductRepository.save* | — | 1. Receive the product<br>2. Wait until the app start is ready<br>3. Read the owner id<br>4. Read the current time for updated_at<br>5. Write the row with the next free pin code<br>6. Request a sync after the write<br>*Incoming Interface: ProductRepository.save*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ProductDao.insertWithNextPin*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Insert the product row<br>*Interface: ProductDao.insertWithNextPin* | Return the owner id<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Show the list | Render the list with 1 product SP1; the add-USP control = Disabled<br>*Interface: ProductViewModel.uiState* | 1. Receive the products and build the rows<br>2. Publish the new UiState<br>*Incoming Interface: ProductRepository.observe*<br>*Outgoing Interface: ProductViewModel.uiState* | — | — | 1. Map the rows to product details<br>2. Emit the product details<br>*Incoming Interface: ProductDao.observe*<br>*Outgoing Interface: ProductRepository.observe* | — | Re-emit the product rows<br>*Interface: ProductDao.observe* | — | — | — | — |
| → Output State | S05 lists 1 product SP1; add-USP control disabled | not busy; addUspEnabled = false | — | — | 1 product stored with 3 USPs and no deal quantity | — | — | — | — | — | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ProductEntry_UC_001_SQ_003

#### Sequence: LD_ProductEntry_UC_001_SQ_003 — Save a product with the maximum 3 USPs   (Scenario: LD_ProductEntry_UC_001_SC_EDGE_001)
Participants: P1=User · P2=ProductScreen · P3=ProductViewModel · P4=ProductEditor · P5=SessionRepository · P6=ProductRepository · P7=SessionDao · P8=ProductDao · P9=AuthRepository · P10=SyncEngine · P11=TimeSource · P12=AppStartGate
Input States: ProductScreen = S05 open, form filled; ProductViewModel = Editable (DRAFT), not busy; SessionRepository = Session DRAFT; ProductRepository = Products = P; ProductDao = products rows = P
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S05 open, collectors registered |
| 2 | User | ProductScreen | tap save on S05 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ProductScreen | ProductViewModel | ProductViewModel.onEvent(event) | ProductUiEvent → Unit | sync |  | UiEvent SaveProduct; name = "Kem chống nắng C"; "mỹ phẩm"; 3 USPs; deal quantity empty |
| 2.1.1 | ProductViewModel | ProductViewModel | build the ProductDraft: 3 USPs, deal quantity null; the add-USP control stays disabled at 3 USPs; set busy (internal) | — | self |  |  |
| 2.1.2 | ProductViewModel | ProductEditor | ProductEditor.save(sessionId, draft) | String, ProductDraft → Result<SaveProductResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ProductEditor | ProductEditor | check name, 3 non-empty USPs (upper bound of 2 to 3); an empty deal quantity is allowed (internal) | — | self | alt [valid] |  |
| 2.1.2.1.1 | ProductEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | session categories = {mỹ phẩm} |
| 2.1.2.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.2.1.2 | ProductEditor | ProductEditor | category "mỹ phẩm" is already in the session categories: nothing to add (internal) | — | self |  |  |
| 2.1.2.1.3 | ProductEditor | ProductRepository | ProductRepository.save(sessionId, draft) | String, ProductDraft → Result<ProductDetail> | sync |  | main-safe; |
| 2.1.2.1.3.1 | ProductRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.1.3.2 | ProductRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id |
| 2.1.2.1.3.3 | ProductRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.1.3.4 | ProductRepository | ProductDao | ProductDao.insertWithNextPin(entity) | ProductEntity → ProductEntity | sync |  | thread=Dispatchers.IO; one transaction: next pin code = highest SPn + 1; one row: pin_code = SP1, 3 USPs, deal_qty = null; Output: ProductRepository = 1 product stored with 3 USPs and no deal quantity |
| 2.1.2.1.3.5 | ProductRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.1.4 | — | — | — | — | — | else [invalid] |  |
| 2.1.2.1.5 | ProductEditor | ProductEditor | return Result.failure(ProductError) for an invalid form (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.1.6 | — | — | — | — | — | end |  |
| 3 | ProductDao | ProductRepository | ProductDao.observe(sessionId) | String → List<ProductEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ProductRepository | ProductViewModel | ProductRepository.observe(sessionId) | String → List<ProductDetail> | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ProductViewModel | ProductScreen | ProductViewModel.uiState() | — → ProductUiState | async |  | thread=Main; Output: ProductViewModel = not busy, addUspEnabled = false; Output: ProductScreen = S05 lists 1 product SP1, add-USP control disabled |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Block Save with Fewer Than 2 USPs

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ProductEntry_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ProductEntry_UC_001_SQ_004<br>
**Description:** The user saves a product with 1 USP; the editor refuses it, S05 keeps the entered values and the USP field is marked as requiring at least 2 USPs. Trigger: Touch

| Step | ProductScreen | ProductViewModel | ProductEditor |
| --- | --- | --- | --- |
| Input State | S05 open, form filled | Editable (DRAFT), not busy | — |
| 1. Tap save | Capture the tap and send the SaveProduct event<br>*Interface: ProductViewModel.onEvent* | 1. Receive the event<br>2. build the ProductDraft with 1 USP; set busy<br>*Interface: ProductViewModel.onEvent* | — |
| ↳ | — | Request the save<br>*Interface: ProductEditor.save* | 1. Receive the save request<br>2. check name, USP count 2 to 3 (1 is below the minimum)<br>3. return Result.failure(ProductError.UspMinTwo)<br>*Interface: ProductEditor.save* |
| 2. Show the field error | Render the USP field marked as requiring at least 2 USPs (no SRS text; wording outside the SRS: messageKey)<br>*Interface: ProductViewModel.uiState* | 1. map ProductError.UspMinTwo to the USP field error, keep all values and clear busy<br>2. Publish the new UiState<br>*Interface: ProductViewModel.uiState* | — |
| → Output State | S05 still displayed; USP field marked; no product row written | not busy; USP field error; values kept | — |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ProductEntry_UC_001_SQ_004

#### Sequence: LD_ProductEntry_UC_001_SQ_004 — Block the save with fewer than 2 USPs   (Scenario: LD_ProductEntry_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=ProductScreen · P3=ProductViewModel · P4=ProductEditor
Input States: ProductScreen = S05 open, form filled; ProductViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S05 open, collectors registered |
| 2 | User | ProductScreen | tap save on S05 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ProductScreen | ProductViewModel | ProductViewModel.onEvent(event) | ProductUiEvent → Unit | sync |  | UiEvent SaveProduct; 1 USP entered |
| 2.1.1 | ProductViewModel | ProductViewModel | build the ProductDraft with 1 USP; set busy (internal) | — | self |  |  |
| 2.1.2 | ProductViewModel | ProductEditor | ProductEditor.save(sessionId, draft) | String, ProductDraft → Result<SaveProductResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ProductEditor | ProductEditor | check name, USP count 2 to 3 (1 is below the minimum) (internal) | — | self | alt [invalid] |  |
| 2.1.2.1.1 | ProductEditor | ProductEditor | return Result.failure(ProductError.UspMinTwo) (internal) | — | self |  | detected here before any write; the entered values are kept |
| 2.1.2.1.2 | — | — | — | — | — | end |  |
| 2.1.3 | ProductViewModel | ProductViewModel | map ProductError.UspMinTwo to the USP field error, keep all values and clear busy (internal) | — | self |  |  |
| 2.1.4 | ProductViewModel | ProductScreen | ProductViewModel.uiState() | — → ProductUiState | async |  | thread=Main; Output: ProductViewModel = not busy, USP field error, values kept; Output: ProductScreen = S05 still displayed, USP field marked, no product row written |

##### 3.1.5.4.2 Block Save of TPBVSK Product without Advertising Approval Answer

###### 3.1.5.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_ProductEntry_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_ProductEntry_UC_001_SQ_005<br>
**Description:** The user saves a tpbvsk product with the advertising approval flag unanswered; the editor refuses it and S05 marks the flag as required. Trigger: Touch

| Step | ProductScreen | ProductViewModel | ProductEditor |
| --- | --- | --- | --- |
| Input State | S05 open, form filled | Editable (DRAFT), not busy | — |
| 1. Tap save | Capture the tap and send the SaveProduct event<br>*Interface: ProductViewModel.onEvent* | 1. Receive the event<br>2. build the ProductDraft with category tpbvsk and hasAdApproval = null; set busy<br>*Interface: ProductViewModel.onEvent* | — |
| ↳ | — | Request the save<br>*Interface: ProductEditor.save* | 1. Receive the save request<br>2. check name and USPs; tpbvsk needs a yes or no answer of the ad flag (an answer false is accepted, SRS Q20)<br>3. return Result.failure(ProductError.AdApprovalRequired)<br>*Interface: ProductEditor.save* |
| 2. Show the field error | Render the advertising approval flag marked as required (no SRS text; wording outside the SRS: messageKey)<br>*Interface: ProductViewModel.uiState* | 1. map ProductError.AdApprovalRequired to the advertising approval field error, keep all values and clear busy<br>2. Publish the new UiState<br>*Interface: ProductViewModel.uiState* | — |
| → Output State | S05 still displayed; advertising approval flag marked; no product row written | not busy; advertising approval flag error; values kept | — |

###### 3.1.5.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ProductEntry_UC_001_SQ_005

#### Sequence: LD_ProductEntry_UC_001_SQ_005 — Block the save of a TPBVSK product without an advertising approval answer   (Scenario: LD_ProductEntry_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=ProductScreen · P3=ProductViewModel · P4=ProductEditor
Input States: ProductScreen = S05 open, form filled; ProductViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S05 open, collectors registered |
| 2 | User | ProductScreen | tap save on S05 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ProductScreen | ProductViewModel | ProductViewModel.onEvent(event) | ProductUiEvent → Unit | sync |  | UiEvent SaveProduct; category tpbvsk; has_ad_approval unanswered |
| 2.1.1 | ProductViewModel | ProductViewModel | build the ProductDraft with category tpbvsk and hasAdApproval = null; set busy (internal) | — | self |  |  |
| 2.1.2 | ProductViewModel | ProductEditor | ProductEditor.save(sessionId, draft) | String, ProductDraft → Result<SaveProductResult> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ProductEditor | ProductEditor | check name and USPs; tpbvsk needs a yes or no answer of the ad flag (an answer false is accepted, SRS Q20) (internal) | — | self | alt [invalid] |  |
| 2.1.2.1.1 | ProductEditor | ProductEditor | return Result.failure(ProductError.AdApprovalRequired) (internal) | — | self |  | detected here before any write; the entered values are kept |
| 2.1.2.1.2 | — | — | — | — | — | end |  |
| 2.1.3 | ProductViewModel | ProductViewModel | map ProductError.AdApprovalRequired to the advertising approval field error, keep all values and clear busy (internal) | — | self |  |  |
| 2.1.4 | ProductViewModel | ProductScreen | ProductViewModel.uiState() | — → ProductUiState | async |  | thread=Main; Output: ProductViewModel = not busy, advertising approval flag error, values kept; Output: ProductScreen = S05 still displayed, advertising approval flag marked, no product row written |

---

### 3.1.6 TemplateLibrary – Save and Edit Script

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TemplateLibrary_UC_001<br>
**Description:** The SW shall save a manual script of a session with its blocks, shall let the user edit the text of each block, and shall limit the Free plan to 3 saved scripts.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Save Manual Script with Default Blocks

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_001<br>
**Description:** The user types the text of the 5 default sales blocks and saves; one manual script with 5 blocks is written and shown. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | — | Scripts of the session = 0 | script rows of the owner = 0 | Plan = Free or Pro | — | — | — | — |
| 1. Tap save script | Capture the tap and send the SaveScript event<br>*Interface: ScriptEditorViewModel.onEvent* | 1. Receive the event<br>2. build the ScriptDraft: source MANUAL, 5 blocks with the entered text, product ids of SP1 and SP2; set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — |
| 2. Check the Free limit | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the script | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual, tone = null, model_name = null) and 5 script_blocks rows: order_idx 0 to 4, hook, body, body, urgency, outro<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Show the script | Render the saved script with 5 blocks and clear busy<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — |
| → Output State | S07 shows the saved script with 5 blocks | not busy; 5 blocks shown | — | — | script of the session = 1 | — | — | — | — | — | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_001

#### Sequence: LD_TemplateLibrary_UC_001_SQ_001 — Save a manual script with the default blocks   (Scenario: LD_TemplateLibrary_UC_001_SC_MAIN_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=PreCheckService · P6=ScriptRepository · P7=ScriptDao · P8=EntitlementRepository · P9=AuthRepository · P10=SyncEngine · P11=TimeSource · P12=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | tap save script on S07 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent SaveScript; 5 blocks: hook, body SP1, body SP2, urgency, outro |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source MANUAL, 5 blocks with the entered text, product ids of SP1 and SP2; set busy (internal) | — | self |  |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.2.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 0 of 3 used, allowed = true |
| 2.1.2.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 2.1.2.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.2.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 2.1.2.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; tone and model_name = null; no network access needed |
| 2.1.2.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 2.1.2.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1 |
| 2.1.2.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 2.1.2.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.4.2 | — | — | — | — | — | else [limit reached] |  |
| 2.1.2.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.4.4 | — | — | — | — | — | end |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, 5 blocks shown; Output: ScriptEditorScreen = S07 shows the saved script with 5 blocks |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Edit Text of One Block

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_002<br>
**Description:** The user edits the body block of SP2 (hint while typing) and saves; only that block row changes and the script count stays 1. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScriptRepository | ScriptDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | — | Scripts of the session = 1 (5 blocks) | script rows of the owner = 1 | — | — |
| 1. Type in the block | Send the BlockTextChanged event for each edit<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and restart the 300 ms debounce<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Request an inline scan of the typed text<br>*Interface: PreCheckService.scanText* | — | Scan the text against the effective rules and return the hits (F04)<br>*Interface: PreCheckService.scanText* | — | — | — | — |
| ↳ | — | show the first hit as an inline hint under the block, or none<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Tap save | Capture the tap and send the SaveBlock event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Request the save of the block<br>*Interface: ScriptEditor.saveBlock* | Receive the save request<br>*Interface: ScriptEditor.saveBlock* | — | — | — | — | — |
| 3. Store the block | — | — | Request the update of the block text<br>*Interface: ScriptRepository.updateBlock* | Receive the event and rescan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new text<br>2. Read the current time for updated_at<br>3. Write the new text and stamp<br>4. Emit one ScriptSavedEvent<br>5. Request a sync after the write<br>*Incoming Interface: ScriptRepository.updateBlock*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.updateBlockText*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Update the block row<br>*Interface: ScriptDao.updateBlockText* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Show the block | Render the updated block text and clear busy<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — |
| → Output State | S07 shows the updated block; 5 blocks, 1 script | not busy; block of SP2 shows the new text | — | — | block of SP2 updated, 4 other blocks and scripts row unchanged | — | — | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_002

#### Sequence: LD_TemplateLibrary_UC_001_SQ_002 — Edit the text of one block   (Scenario: LD_TemplateLibrary_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=PreCheckService · P6=ScriptRepository · P7=ScriptDao · P8=SyncEngine · P9=TimeSource
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 1 (5 blocks); ScriptDao = script rows of the owner = 1
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | type in the body block of SP2 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent BlockTextChanged(blockId, text); text kept in UiState |
| 2.1.1 | ScriptEditorViewModel | PreCheckService | PreCheckService.scanText(sessionId, text) | String, String → Result<List<MatchHit>> | sync |  | thread=Dispatchers.Default; after a 300 ms pause; inline hint only, nothing is stored; a failure (IndexNotReady after at most 3 s) means "not checked": the hint line shows the text of the key precheck_not_checked and the text is never treated as clean (A-SP-51, A-F02-202, A-F02-220) |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | show the first hit as an inline hint under the block, or none (internal) | — | self |  |  |
| 3 | User | ScriptEditorScreen | tap save on the edited block | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 3.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent SaveBlock(blockId, text) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveBlock(sessionId, blockId, text) | String, String, String → Result<Unit> | sync |  | main-safe; busy flag set; the phase is not changed here (A-F02-120) |
| 3.1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.updateBlock(blockId, text) | String, String → Result<Unit> | sync |  | main-safe; one block row only |
| 3.1.1.1.1 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.2 | ScriptRepository | ScriptDao | ScriptDao.updateBlockText(blockId, text, nowMs) | String, String, Long → Int | sync |  | thread=Dispatchers.IO; dirty = true; the other 4 block rows are not touched; Output: ScriptRepository = block of SP2 updated, 4 other blocks and scripts row unchanged |
| 3.1.1.1.3 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; source MANUAL; F04 rescans and decides the phase |
| 3.1.1.1.4 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, block of SP2 shows the new text; Output: ScriptEditorScreen = S07 shows the updated block, 5 blocks, 1 script |

#### 3.1.6.3 Edge Scenario

##### 3.1.6.3.1 Save Third Script on Free Plan

###### 3.1.6.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_003<br>
**Description:** A Free user who holds 2 saved scripts saves a new manual script; the count 2 is below the limit, so it is written and the total becomes 3. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | PreCheckService | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | — | Scripts of the session = 0, saved scripts of the owner = 2 | script rows of the owner = 2 | Plan = Free (signed in) | — | — | — | — |
| 1. Tap save script | Capture the tap and send the SaveScript event<br>*Interface: ScriptEditorViewModel.onEvent* | 1. Receive the event<br>2. build the ScriptDraft: source MANUAL, blocks with the entered text; set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — |
| 2. Check the Free limit | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Store the script | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and its script_blocks rows<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Show the script | Render the saved script and clear busy; 0 limit notices<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — |
| → Output State | S07 shows the saved script; 0 limit notices | not busy; 0 notices | — | — | saved scripts of the owner = 3 | script rows of the owner = 3 | — | — | — | — | — |

###### 3.1.6.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_003

#### Sequence: LD_TemplateLibrary_UC_001_SQ_003 — Save the third script on the Free plan   (Scenario: LD_TemplateLibrary_UC_001_SC_EDGE_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=PreCheckService · P6=ScriptRepository · P7=ScriptDao · P8=EntitlementRepository · P9=AuthRepository · P10=SyncEngine · P11=TimeSource · P12=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0, saved scripts of the owner = 2; ScriptDao = script rows of the owner = 2; EntitlementRepository = Plan = Free (signed in)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | tap save script on S07 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent SaveScript; plan Free; 2 saved scripts |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source MANUAL, blocks with the entered text; set busy (internal) | — | self |  |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.2.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 2 of 3 used, allowed = true, remaining = 1 |
| 2.1.2.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 2 saved scripts |
| 2.1.2.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.2.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 2.1.2.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; the third script reaches the limit but does not exceed it |
| 2.1.2.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 2.1.2.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.2.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = saved scripts of the owner = 3 |
| 2.1.2.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 2.1.2.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2.4.2 | — | — | — | — | — | else [limit reached] |  |
| 2.1.2.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.2.4.4 | — | — | — | — | — | end |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, 0 notices; Output: ScriptEditorScreen = S07 shows the saved script, 0 limit notices |

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Refuse Fourth Script on Free Plan

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_004<br>
**Description:** A Free user who holds 3 saved scripts saves a new manual script; the editor refuses, shows one notice and keeps the entered text. Trigger: Touch

| Step | ScriptEditorScreen | AppNavHost | ScriptEditorViewModel | ScriptEditor | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | — | Editable (DRAFT), not busy | — | Scripts of the session = 0, saved scripts of the owner = 3 | script rows of the owner = 3 | Plan = Free (signed in) | — | — |
| 1. Tap save script | Capture the tap and send the SaveScript event<br>*Interface: ScriptEditorViewModel.onEvent* | — | 1. Receive the event<br>2. build the ScriptDraft: source MANUAL, blocks with the entered text; set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — |
| 2. Check the Free limit | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may not save another script: write nothing<br>5. return Result.failure(ScriptError.FreeLimitReached)<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Tell the user | Show the notice "Vượt giới hạn gói Free" (BR-003)<br>*Interface: ScriptEditorViewModel.effects* | — | 1. map ScriptError.FreeLimitReached to the limit notice, keep the entered block text and clear busy<br>2. Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — |
| 4. Tap the upgrade action (optional) | 1. Capture the tap and send the UpgradeClicked event<br>2. Follow the effect and open the plan screen<br>*Interface: ScriptEditorViewModel.onEvent*<br>*Interface: ScriptEditorViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route plan without a session id<br>*Interface: AppNavHost.navigate* | 1. Receive the event<br>2. Emit the one-shot Navigate effect for the route plan<br>*Incoming Interface: ScriptEditorViewModel.onEvent*<br>*Outgoing Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — |
| → Output State | S07 still displayed; 1 limit notice; entered text kept | — | not busy; entered text kept | — | saved scripts of the owner = 3, 0 rows written | script rows of the owner = 3, 0 rows written | — | — | — |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_004

#### Sequence: LD_TemplateLibrary_UC_001_SQ_004 — Refuse the fourth script on the Free plan   (Scenario: LD_TemplateLibrary_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=AppNavHost · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=ScriptRepository · P7=ScriptDao · P8=EntitlementRepository · P9=AuthRepository · P10=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0, saved scripts of the owner = 3; ScriptDao = script rows of the owner = 3; EntitlementRepository = Plan = Free (signed in)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | tap save script on S07 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent SaveScript; plan Free; 3 saved scripts |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source MANUAL, blocks with the entered text; set busy (internal) | — | self |  |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.2.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 3 of 3 used, allowed = false, reasonCode = FREE_SCRIPT_LIMIT |
| 2.1.2.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 3 saved scripts |
| 2.1.2.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.2.4 | ScriptEditor | ScriptEditor | the owner may not save another script: write nothing (internal) | — | self | alt [limit reached] |  |
| 2.1.2.4.1 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | detected here before any write; 0 scripts rows and 0 script_blocks rows |
| 2.1.2.4.2 | — | — | — | — | — | end |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditorViewModel | map ScriptError.FreeLimitReached to the limit notice, keep the entered block text and clear busy (internal) | — | self |  |  |
| 2.1.4 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = free_limit_reached); Output: ScriptEditorViewModel = not busy, entered text kept; Output: ScriptEditorScreen = S07 still displayed, 1 limit notice, entered text kept |
| 3 | User | ScriptEditorScreen | tap "Nâng cấp" on the snackbar | — | async | alt [user taps "Nâng cấp"] | Trigger: Touch; thread=Main; optional; the snackbar offers the action "Nâng cấp" (key upgrade_action, string chưa có trong SRS; A-SP-53, A-F02-204) |
| 3.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent UpgradeClicked |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect Navigate(route = plan, sessionId = null); the entered text stays in the ViewModel |
| 3.1.1.1 | ScriptEditorScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null; the Compose NavHost opens S13 (A-SP-53, A-F02-204); Output: ScriptEditorScreen = S13 displayed |
| 3.2 | — | — | — | — | — | end |  |

##### 3.1.6.4.2 Refuse Fourth Script in Guest Mode on Free Plan

###### 3.1.6.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_005<br>
**Description:** A guest who holds 3 saved scripts saves a new manual script; only the scripts of the guest owner are counted (3, not 5), so the save is refused. Trigger: Touch

| Step | ScriptEditorScreen | AppNavHost | ScriptEditorViewModel | ScriptEditor | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | — | Editable (DRAFT), not busy | — | Scripts of the session = 0, saved scripts of the guest = 3, saved scripts owned by an account = 2 | script rows of the guest owner = 3, script rows of the account owner = 2 | Plan = Free (guest) | — | — |
| 1. Tap save script | Capture the tap and send the SaveScript event<br>*Interface: ScriptEditorViewModel.onEvent* | — | 1. Receive the event<br>2. build the ScriptDraft: source MANUAL, blocks with the entered text; set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — |
| 2. Check the Free limit | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may not save another script: write nothing<br>5. return Result.failure(ScriptError.FreeLimitReached)<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 3. Tell the user | Show the notice "Vượt giới hạn gói Free" (BR-003, guest owner)<br>*Interface: ScriptEditorViewModel.effects* | — | 1. map ScriptError.FreeLimitReached to the limit notice, keep the entered block text and clear busy<br>2. Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — |
| 4. Tap the upgrade action (optional) | 1. Capture the tap and send the UpgradeClicked event<br>2. Follow the effect and open the plan screen<br>*Interface: ScriptEditorViewModel.onEvent*<br>*Interface: ScriptEditorViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route plan without a session id<br>*Interface: AppNavHost.navigate* | 1. Receive the event<br>2. Emit the one-shot Navigate effect for the route plan<br>*Incoming Interface: ScriptEditorViewModel.onEvent*<br>*Outgoing Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — |
| → Output State | S07 still displayed; 1 limit notice; entered text kept | — | not busy; entered text kept | — | saved scripts of the guest = 3, saved scripts of the account = 2, 0 rows written | script rows of the guest owner = 3, script rows of the account owner = 2, 0 rows written | — | — | — |

###### 3.1.6.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_001_SQ_005

#### Sequence: LD_TemplateLibrary_UC_001_SQ_005 — Refuse the fourth script in guest mode on the Free plan   (Scenario: LD_TemplateLibrary_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=ScriptEditorScreen · P3=AppNavHost · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=ScriptRepository · P7=ScriptDao · P8=EntitlementRepository · P9=AuthRepository · P10=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0, saved scripts of the guest = 3, saved scripts owned by an account = 2; ScriptDao = script rows of the guest owner = 3, script rows of the account owner = 2; EntitlementRepository = Plan = Free (guest)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | tap save script on S07 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent SaveScript; guest mode; no network request |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source MANUAL, blocks with the entered text; set busy (internal) | — | self |  |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.2.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.2.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | returns the constant guest (no signed-in account) |
| 2.1.2.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | a guest is always Free: 3 of 3 used, allowed = false |
| 2.1.2.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner_id = guest: 3 scripts; the 2 scripts of an account are not counted |
| 2.1.2.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.2.4 | ScriptEditor | ScriptEditor | the owner may not save another script: write nothing (internal) | — | self | alt [limit reached] |  |
| 2.1.2.4.1 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | detected here before any write; 0 scripts rows and 0 script_blocks rows |
| 2.1.2.4.2 | — | — | — | — | — | end |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditorViewModel | map ScriptError.FreeLimitReached to the limit notice, keep the entered block text and clear busy (internal) | — | self |  |  |
| 2.1.4 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = free_limit_reached); Output: ScriptEditorViewModel = not busy, entered text kept; Output: ScriptEditorScreen = S07 still displayed, 1 limit notice, entered text kept |
| 3 | User | ScriptEditorScreen | tap "Nâng cấp" on the snackbar | — | async | alt [user taps "Nâng cấp"] | Trigger: Touch; thread=Main; optional; the snackbar offers the action "Nâng cấp" (key upgrade_action, string chưa có trong SRS; A-SP-53, A-F02-204) |
| 3.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent UpgradeClicked |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect Navigate(route = plan, sessionId = null); the entered text stays in the ViewModel |
| 3.1.1.1 | ScriptEditorScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null; the Compose NavHost opens S13 (A-SP-53, A-F02-204); Output: ScriptEditorScreen = S13 displayed |
| 3.2 | — | — | — | — | — | end |  |

---

### 3.1.7 TemplateLibrary – Delete Script

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TemplateLibrary_UC_002<br>
**Description:** The SW shall delete a saved script of a session together with all of its blocks.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Delete Saved Script of a READY Session

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_002_SQ_001<br>
**Description:** A Free user deletes the script of a READY session; the script and its 5 blocks go, the session returns to DRAFT and the saved count drops from 3 to 2. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | SessionRepository | ScriptRepository | SessionDao | ScriptDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (READY), not busy | — | Session READY, 2 products, 3 milestones | Scripts of the session = 1 (5 blocks), saved scripts of the owner = 3 | — | script rows of the owner = 3 (1 of them in this session) | — | — |
| 1. Tap delete script | Capture the tap and send the DeleteScript event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Request the deletion<br>*Interface: ScriptEditor.delete* | Receive the delete request<br>*Interface: ScriptEditor.delete* | — | — | — | — | — | — |
| 2. Check the phase | — | — | 1. Read the phase of the session<br>2. the session is READY and will have no script: DRAFT is required<br>*Interface: SessionRepository.get* | 1. Return the record<br>2. Read the session row<br>*Incoming Interface: SessionRepository.get*<br>*Outgoing Interface: SessionDao.byId* | — | Return the row or null<br>*Interface: SessionDao.byId* | — | — | — |
| 3. Back to DRAFT | — | — | 1. Move the session back to DRAFT<br>2. a failure: return Result.failure(ScriptError.StorageFailed) and delete nothing<br>*Interface: SessionRepository.updatePhase* | 1. Check READY to DRAFT in the table of SRS 5.2<br>2. Read the current time for updated_at<br>3. Write the phase and stamp<br>4. Request a sync after the write<br>*Incoming Interface: SessionRepository.updatePhase*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: SessionDao.setPhase*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Update the phase column<br>*Interface: SessionDao.setPhase* | — | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Delete the script | — | — | Request the deletion of the script<br>*Interface: ScriptRepository.deleteScript* | — | 1. Receive the delete request<br>2. Read the current time for deleted_at<br>3. Mark the script and its blocks deleted<br>4. Request a sync after the write<br>*Incoming Interface: ScriptRepository.deleteScript*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.softDeleteScript*<br>*Outgoing Interface: SyncEngine.requestSync* | — | Set deleted_at on 1 script and 5 blocks<br>*Interface: ScriptDao.softDeleteScript* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 5. Show no script | Render the editor with no script; the template and import buttons come back<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive no script and rebuild the editor<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | 1. Map to null: no script<br>2. Emit null<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | — | Re-emit the script row<br>*Interface: ScriptDao.observe* | — | — |
| ↳ | — | Receive the phase<br>*Interface: SessionRepository.observePhase* | — | 1. Map the column to SessionPhase<br>2. Emit DRAFT<br>*Incoming Interface: SessionDao.observePhase*<br>*Outgoing Interface: SessionRepository.observePhase* | — | Re-emit the phase column<br>*Interface: SessionDao.observePhase* | — | — | — |
| 6. Tell the user about a failed delete (only when the phase write failed) | Show 1 notice with the key storage_failed<br>*Interface: ScriptEditorViewModel.effects* | 1. Map the failure to the storage notice and clear busy<br>2. Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | Return Result.failure(ScriptError.StorageFailed)<br>*Interface: ScriptEditor.delete* | — | — | — | — | — | — |
| → Output State | S07 shows no script | not busy; no script; phase DRAFT; editable | — | phase = DRAFT | script and 5 blocks deleted; saved scripts of the owner = 2 | — | script rows of the owner = 2 | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_002_SQ_001

#### Sequence: LD_TemplateLibrary_UC_002_SQ_001 — Delete the saved script of a READY session   (Scenario: LD_TemplateLibrary_UC_002_SC_MAIN_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=SessionRepository · P6=ScriptRepository · P7=SessionDao · P8=ScriptDao · P9=SyncEngine · P10=TimeSource
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (READY), not busy; SessionRepository = Session READY, 2 products, 3 milestones; ScriptRepository = Scripts of the session = 1 (5 blocks), saved scripts of the owner = 3; ScriptDao = script rows of the owner = 3 (1 of them in this session)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | tap delete script on S07 | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent DeleteScript; no confirmation step (A-F02-118) |
| 2.1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.delete(sessionId) | String → Result<Unit> | sync |  | main-safe; busy flag set |
| 2.1.1.1 | ScriptEditor | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | phase = READY |
| 2.1.1.1.1 | SessionRepository | SessionDao | SessionDao.byId(sessionId) | String → SessionEntity? | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | ScriptEditor | ScriptEditor | the session is READY and will have no script: DRAFT is required (internal) | — | self | alt [phase is READY] |  |
| 2.1.1.2.1 | ScriptEditor | SessionRepository | SessionRepository.updatePhase(sessionId, to) | String, SessionPhase → Result<Unit> | sync |  | to = SessionPhase.DRAFT; written before the delete so a failure never leaves READY without a script |
| 2.1.1.2.1.1 | SessionRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.2.1.2 | SessionRepository | SessionDao | SessionDao.setPhase(sessionId, phase, nowMs) | String, String, Long → Int | sync |  | thread=Dispatchers.IO; dirty = true; Output: SessionRepository = phase = DRAFT |
| 2.1.1.2.1.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.2.2 | ScriptEditor | ScriptEditor | updatePhase returned a failure: return Result.failure(ScriptError.StorageFailed) and delete nothing (internal) | — | self | alt [updatePhase failed] | A-F02-213; the script stays, the session keeps its phase |
| 2.1.1.2.2.1 | — | — | — | — | — | end |  |
| 2.1.1.2.3 | — | — | — | — | — | end |  |
| 2.1.1.3 | ScriptEditor | ScriptRepository | ScriptRepository.deleteScript(sessionId) | String → Result<Unit> | sync |  | main-safe; products and milestones are not touched; runs only when the phase write succeeded or the session was already DRAFT |
| 2.1.1.3.1 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.3.2 | ScriptRepository | ScriptDao | ScriptDao.softDeleteScript(sessionId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; one transaction: script row and 5 block rows get deleted_at; dirty = true; Output: ScriptRepository = script and 5 blocks deleted, saved scripts of the owner = 2 |
| 2.1.1.3.3 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async | alt [delete returned failure] | thread=Main; UiEffect ShowSnackbar(messageKey = storage_failed); busy is lowered when the command returns (A-F02-213) |
| 2.1.2.1 | — | — | — | — | — | end |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, no script; Output: ScriptEditorScreen = S07 shows no script |
| 4 | SessionDao | SessionRepository | SessionDao.observePhase(sessionId) | String → String | async |  | thread=Dispatchers.IO |
| 4.1 | SessionRepository | ScriptEditorViewModel | SessionRepository.observePhase(sessionId) | String → SessionPhase | async |  | thread=Main (collector in viewModelScope); Output: ScriptEditorViewModel = phase DRAFT, editable |

#### 3.1.7.2 Alternate Scenario

*None defined.*

#### 3.1.7.3 Edge Scenario

*None defined.*

#### 3.1.7.4 Exception Scenario

*None defined.*

---

### 3.1.8 TemplateLibrary – Reorder Product Blocks

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TemplateLibrary_UC_003<br>
**Description:** The SW shall let the user change the order of the product blocks of a script by drag and drop.

#### 3.1.8.1 Main Scenario

##### 3.1.8.1.1 Drag Product Block to a New Position

###### 3.1.8.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_003_SQ_001<br>
**Description:** The user drags the SP2 block above the SP1 block; the order becomes hook, SP2, SP1, urgency, outro and survives a reopening. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptRepository | ScriptDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | Scripts of the session = 1 (5 blocks: hook, SP1, SP2, urgency, outro) | script rows of the owner = 1 | — | — |
| 1. Drag the block | Capture the drop and send the BlockMoved event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | Request the move of the block<br>*Interface: ScriptEditor.reorder* | Receive the move request<br>*Interface: ScriptEditor.reorder* | — | — | — | — |
| 2. Check the drop | — | — | 1. Read the blocks of the script<br>2. drop index 1 is inside the range of the product blocks (index 1 to 2)<br>3. build the new order: hook, SP2, SP1, urgency, outro; the pin codes are not touched<br>*Interface: ScriptRepository.blocks* | 1. Return the 5 blocks<br>2. Read the block rows<br>*Incoming Interface: ScriptRepository.blocks*<br>*Outgoing Interface: ScriptDao.blocks* | Return the rows<br>*Interface: ScriptDao.blocks* | — | — |
| 3. Store the order | — | — | Request the new order<br>*Interface: ScriptRepository.reorderBlocks* | 1. Receive the ordered block ids<br>2. Read the current time for updated_at<br>3. Write order_idx 0 to 4 and stamp<br>4. Request a sync after the write<br>*Incoming Interface: ScriptRepository.reorderBlocks*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.updateOrder*<br>*Outgoing Interface: SyncEngine.requestSync* | Update 5 block rows<br>*Interface: ScriptDao.updateOrder* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* |
| 4. Show the new order | Render the blocks in the new order and clear busy<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — |
| → Output State | S07 shows the blocks in the new order | not busy; order hook, SP2, SP1, urgency, outro | — | order = hook, SP2, SP1, urgency, outro | — | — | — |

###### 3.1.8.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_003_SQ_001

#### Sequence: LD_TemplateLibrary_UC_003_SQ_001 — Drag a product block to a new position   (Scenario: LD_TemplateLibrary_UC_003_SC_MAIN_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptRepository · P6=ScriptDao · P7=SyncEngine · P8=TimeSource
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 1 (5 blocks: hook, SP1, SP2, urgency, outro); ScriptDao = script rows of the owner = 1
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | drag the SP2 block above the SP1 block | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent BlockMoved(blockId, toIndex = 1); drag handle drop |
| 2.1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.reorder(sessionId, blockId, toIndex) | String, String, Int → Result<Unit> | sync |  | main-safe; busy flag set |
| 2.1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | current order and block types |
| 2.1.1.1.1 | ScriptRepository | ScriptDao | ScriptDao.blocks(sessionId) | String → List<ScriptBlockEntity> | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | ScriptEditor | ScriptEditor | drop index 1 is inside the range of the product blocks (index 1 to 2) (internal) | — | self | alt [inside the product block range] |  |
| 2.1.1.2.1 | ScriptEditor | ScriptEditor | build the new order: hook, SP2, SP1, urgency, outro; the pin codes are not touched (internal) | — | self |  |  |
| 2.1.1.2.2 | ScriptEditor | ScriptRepository | ScriptRepository.reorderBlocks(sessionId, orderedBlockIds) | String, List<String> → Result<Unit> | sync |  | main-safe; not announced to PreCheck: the text is unchanged (A-F02-123) |
| 2.1.1.2.2.1 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.2.2.2 | ScriptRepository | ScriptDao | ScriptDao.updateOrder(sessionId, orderedBlockIds, nowMs) | String, List<String>, Long → Unit | sync |  | thread=Dispatchers.IO; one transaction: order_idx hook 0, SP2 1, SP1 2, urgency 3, outro 4; dirty = true; Output: ScriptRepository = order = hook, SP2, SP1, urgency, outro |
| 2.1.1.2.2.3 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.2.3 | — | — | — | — | — | else [outside the range] |  |
| 2.1.1.2.4 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.DropOutsideRange) (internal) | — | self |  | see the EXCEPTION scenario of this use case |
| 2.1.1.2.5 | — | — | — | — | — | end |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, order hook, SP2, SP1, urgency, outro; Output: ScriptEditorScreen = S07 shows the blocks in the new order |

#### 3.1.8.2 Alternate Scenario

*None defined.*

#### 3.1.8.3 Edge Scenario

*None defined.*

#### 3.1.8.4 Exception Scenario

##### 3.1.8.4.1 Reject Drop Outside the Product Block Range

###### 3.1.8.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_003_SQ_002<br>
**Description:** The user drops the SP1 block after the outro block; the editor rejects it, writes nothing and the block returns to its place. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptRepository | ScriptDao |
| --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | Scripts of the session = 1 (5 blocks: hook, SP1, SP2, urgency, outro) | script rows of the owner = 1 |
| 1. Drop the block | Capture the drop and send the BlockMoved event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — |
| ↳ | — | Request the move of the block<br>*Interface: ScriptEditor.reorder* | Receive the move request<br>*Interface: ScriptEditor.reorder* | — | — |
| 2. Check the drop | — | — | 1. Read the blocks of the script<br>2. drop index 4 is outside the range of the product blocks (index 1 to 2)<br>3. return Result.failure(ScriptError.DropOutsideRange)<br>*Interface: ScriptRepository.blocks* | 1. Return the 5 blocks<br>2. Read the block rows<br>*Incoming Interface: ScriptRepository.blocks*<br>*Outgoing Interface: ScriptDao.blocks* | Return the rows<br>*Interface: ScriptDao.blocks* |
| 3. Return the block | Render the blocks in the original order hook, SP1, SP2, urgency, outro<br>*Interface: ScriptEditorViewModel.uiState* | 1. keep the original order in UiState and clear busy; the dragged block returns to its place<br>2. Publish the new UiState<br>*Interface: ScriptEditorViewModel.uiState* | — | — | — |
| → Output State | S07 shows the original order; SP1 block back at index 1 | not busy; original order | — | — | — |

###### 3.1.8.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_003_SQ_002

#### Sequence: LD_TemplateLibrary_UC_003_SQ_002 — Reject a drop outside the product block range   (Scenario: LD_TemplateLibrary_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptRepository · P6=ScriptDao
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 1 (5 blocks: hook, SP1, SP2, urgency, outro); ScriptDao = script rows of the owner = 1
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | drop the SP1 block after the outro block | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent BlockMoved(blockId, toIndex = 4); drop target after the outro |
| 2.1.1 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.reorder(sessionId, blockId, toIndex) | String, String, Int → Result<Unit> | sync |  | main-safe; busy flag set |
| 2.1.1.1 | ScriptEditor | ScriptRepository | ScriptRepository.blocks(sessionId) | String → List<ScriptBlock> | sync |  | current order and block types |
| 2.1.1.1.1 | ScriptRepository | ScriptDao | ScriptDao.blocks(sessionId) | String → List<ScriptBlockEntity> | sync |  | thread=Dispatchers.IO; sessionId = the argument |
| 2.1.1.2 | ScriptEditor | ScriptEditor | drop index 4 is outside the range of the product blocks (index 1 to 2) (internal) | — | self | alt [outside the product block range] |  |
| 2.1.1.2.1 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.DropOutsideRange) (internal) | — | self |  | detected here before any write; 0 script_blocks rows change |
| 2.1.1.2.2 | — | — | — | — | — | end |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | keep the original order in UiState and clear busy; the dragged block returns to its place (internal) | — | self |  |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, original order; Output: ScriptEditorScreen = S07 shows the original order, SP1 block back at index 1 |

---

### 3.1.9 TemplateLibrary – Start Script from Template

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TemplateLibrary_UC_004<br>
**Description:** The SW shall offer a built-in library of at least 2 templates for each MVP session type and shall create a script from the template chosen by the user, so that a beginner can start without writing a script.

#### 3.1.9.1 Main Scenario

##### 3.1.9.1.1 Create Script from Sales Template

###### 3.1.9.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_004_SQ_001<br>
**Description:** The user picks a built-in sales template; one template script with 5 blocks (one body per product) is written without network access. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | SessionTypeCatalog | ScriptEditor | PreCheckService | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | Plan = Free or Pro | — | — | — | — |
| 1. Choose a template | Capture the choice and send the TemplateChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 2. Build the blocks | — | Request the blocks of the chosen template<br>*Interface: SessionTypeCatalog.buildBlocks* | Build hook, body per product, urgency, outro with the template text<br>*Interface: SessionTypeCatalog.buildBlocks* | — | — | — | — | — | — | — | — | — |
| ↳ | — | build the ScriptDraft: source TEMPLATE, the blocks of the template; set busy<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — |
| 3. Check the Free limit | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Store the script | — | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write the 5 template blocks<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | Render the new script with 5 blocks and clear busy<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — |
| → Output State | S07 shows the new script with 5 blocks | not busy; 5 blocks | blocks hook, body SP1, body SP2, urgency, outro with the template text | — | — | script of the session = 1 (source template) | — | — | — | — | — | — |

###### 3.1.9.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_004_SQ_001

#### Sequence: LD_TemplateLibrary_UC_004_SQ_001 — Create a script from a sales template   (Scenario: LD_TemplateLibrary_UC_004_SC_MAIN_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=SessionTypeCatalog · P5=ScriptEditor · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=EntitlementRepository · P10=AuthRepository · P11=SyncEngine · P12=TimeSource · P13=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | choose a template in the library | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent TemplateChosen(templateId); sales template; products SP1 and SP2 |
| 2.1.1 | ScriptEditorViewModel | SessionTypeCatalog | SessionTypeCatalog.buildBlocks(type, templateId, products) | SessionType, String?, List<ProductRecord> → List<BlockDraft> | sync |  | pure constants; the template text of the type with one body block per product; Output: SessionTypeCatalog = blocks hook, body SP1, body SP2, urgency, outro with the template text |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source TEMPLATE, the blocks of the template; set busy (internal) | — | self |  |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 0 of 3 used, allowed = true |
| 2.1.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 2.1.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 2.1.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source TEMPLATE; tone and model_name = null; no network access needed |
| 2.1.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 2.1.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source TEMPLATE; dirty = true; Output: ScriptRepository = script of the session = 1 (source template) |
| 2.1.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source TEMPLATE |
| 2.1.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 2.1.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 2.1.3.4.4 | — | — | — | — | — | end |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, 5 blocks; Output: ScriptEditorScreen = S07 shows the new script with 5 blocks |

#### 3.1.9.2 Alternate Scenario

*None defined.*

#### 3.1.9.3 Edge Scenario

*None defined.*

#### 3.1.9.4 Exception Scenario

##### 3.1.9.4.1 Refuse Template Script on Free Plan at Limit

###### 3.1.9.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_004_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_004_SQ_002<br>
**Description:** A Free user with 3 saved scripts picks a template; the editor refuses and shows one notice. Trigger: Touch

| Step | ScriptEditorScreen | AppNavHost | ScriptEditorViewModel | SessionTypeCatalog | ScriptEditor | ScriptRepository | ScriptDao | EntitlementRepository | AuthRepository | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open | — | Editable (DRAFT), not busy | — | — | Scripts of the session = 0, saved scripts of the owner = 3 | script rows of the owner = 3 | Plan = Free (signed in) | — | — |
| 1. Choose a template | Capture the choice and send the TemplateChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | — | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — |
| 2. Build the blocks | — | — | Request the blocks of the chosen template<br>*Interface: SessionTypeCatalog.buildBlocks* | Build hook, body per product, urgency, outro with the template text<br>*Interface: SessionTypeCatalog.buildBlocks* | — | — | — | — | — | — |
| ↳ | — | — | build the ScriptDraft: source TEMPLATE, the blocks of the template; set busy<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Request the save of a new script<br>*Interface: ScriptEditor.saveNew* | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — |
| 3. Check the Free limit | — | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may not save another script: write nothing<br>5. return Result.failure(ScriptError.FreeLimitReached)<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Tell the user | Show the notice "Vượt giới hạn gói Free" (BR-003)<br>*Interface: ScriptEditorViewModel.effects* | — | 1. map ScriptError.FreeLimitReached to the limit notice and clear busy<br>2. Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — |
| 4. Tap the upgrade action (optional) | 1. Capture the tap and send the UpgradeClicked event<br>2. Follow the effect and open the plan screen<br>*Interface: ScriptEditorViewModel.onEvent*<br>*Interface: ScriptEditorViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route plan without a session id<br>*Interface: AppNavHost.navigate* | 1. Receive the event<br>2. Emit the one-shot Navigate effect for the route plan<br>*Incoming Interface: ScriptEditorViewModel.onEvent*<br>*Outgoing Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | S07 still displayed; 1 limit notice; library open | — | not busy; no script | — | — | saved scripts of the owner = 3, 0 rows written | script rows of the owner = 3, 0 rows written | — | — | — |

###### 3.1.9.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_004_SQ_002

#### Sequence: LD_TemplateLibrary_UC_004_SQ_002 — Refuse a template script on the Free plan at the limit   (Scenario: LD_TemplateLibrary_UC_004_SC_EXCEPTION_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=AppNavHost · P4=ScriptEditorViewModel · P5=SessionTypeCatalog · P6=ScriptEditor · P7=ScriptRepository · P8=ScriptDao · P9=EntitlementRepository · P10=AuthRepository · P11=AppStartGate
Input States: ScriptEditorScreen = S07 open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0, saved scripts of the owner = 3; ScriptDao = script rows of the owner = 3; EntitlementRepository = Plan = Free (signed in)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, collectors registered |
| 2 | User | ScriptEditorScreen | choose a template in the library | — | async |  | Trigger: Touch; thread=Main; 1 s budget starts |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent TemplateChosen(templateId); plan Free; 3 saved scripts |
| 2.1.1 | ScriptEditorViewModel | SessionTypeCatalog | SessionTypeCatalog.buildBlocks(type, templateId, products) | SessionType, String?, List<ProductRecord> → List<BlockDraft> | sync |  | pure constants; the template text of the type with one body block per product |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | build the ScriptDraft: source TEMPLATE, the blocks of the template; set busy (internal) | — | self |  |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; busy flag set |
| 2.1.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 3 of 3 used, allowed = false, reasonCode = FREE_SCRIPT_LIMIT |
| 2.1.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 3 saved scripts |
| 2.1.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.3.4 | ScriptEditor | ScriptEditor | the owner may not save another script: write nothing (internal) | — | self | alt [limit reached] |  |
| 2.1.3.4.1 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | detected here before any write; 0 scripts rows and 0 script_blocks rows |
| 2.1.3.4.2 | — | — | — | — | — | end |  |
| 2.1.4 | ScriptEditorViewModel | ScriptEditorViewModel | map ScriptError.FreeLimitReached to the limit notice and clear busy (internal) | — | self |  |  |
| 2.1.5 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = free_limit_reached); Output: ScriptEditorViewModel = not busy, no script; Output: ScriptEditorScreen = S07 still displayed, 1 limit notice, library open |
| 3 | User | ScriptEditorScreen | tap "Nâng cấp" on the snackbar | — | async | alt [user taps "Nâng cấp"] | Trigger: Touch; thread=Main; optional; the snackbar offers the action "Nâng cấp" (key upgrade_action, string chưa có trong SRS; A-SP-53, A-F02-204) |
| 3.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent UpgradeClicked |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect Navigate(route = plan, sessionId = null); the entered text stays in the ViewModel |
| 3.1.1.1 | ScriptEditorScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null; the Compose NavHost opens S13 (A-SP-53, A-F02-204); Output: ScriptEditorScreen = S13 displayed |
| 3.2 | — | — | — | — | — | end |  |

---

### 3.1.10 TemplateLibrary – Import Script from Pasted Text or File

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TemplateLibrary_UC_005<br>
**Description:** The SW shall let the user import a script into a session on S07 by pasting text or by choosing a .md or .txt file, shall split the text into blocks, shall refuse an import that is empty, too large, not readable as UTF-8 text or over the Free limit, and shall pass every imported script to the pre-check like a typed script.

#### 3.1.10.1 Main Scenario

##### 3.1.10.1.1 Import Script by Pasting Text

###### 3.1.10.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_MAIN_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_001<br>
**Description:** The user taps "Dán văn bản"; the clipboard text of 12 sentences becomes one script with one block named "Nội dung" and the pre-check is notified. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | ClipboardGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | ClipboardManager | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Dán văn bản" | Capture the tap and send the PasteClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event, close the menu and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importClipboard* | — | Receive the import request<br>*Interface: ScriptImporter.importClipboard* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | 1. Request the clipboard text<br>2. normalize line breaks to LF; bytes <= 1,048,576; not empty; 12 sentences <= 300<br>*Interface: ClipboardGateway.readText* | — | — | — | 1. Return the first text item<br>2. Read the primary clip<br>*Incoming Interface: ClipboardGateway.readText*<br>*Outgoing Interface: ClipboardManager.getPrimaryClip* | — | — | — | — | — | Return the clipboard text<br>*Interface: ClipboardManager.getPrimaryClip* | — |
| 2. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. no line starts with "## ": one block named "Nội dung" holds the whole text (SRS Q27)<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 3. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual, tone = null, model_name = null) and 1 script_blocks row: order_idx 0, block_type body, product_id null, flags name "Nội dung"<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 4. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 1 block named "Nội dung"<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 1 block "Nội dung" | not busy; script shown | — | 1 block "Nội dung", 12 sentences | — | script of the session = 1, 1 block | — | — | — | — | — | — | — | — | — |

###### 3.1.10.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_001

#### Sequence: LD_TemplateLibrary_UC_005_SQ_001 — Import a script by pasting text   (Scenario: LD_TemplateLibrary_UC_005_SC_MAIN_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=ClipboardGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=ClipboardManager · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Dán văn bản" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main; the app is in the foreground |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent PasteClicked; clipboard = 12 sentences on 4 lines, 0 lines that start with "## " |
| 2.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importClipboard(sessionId) | String → Result<SavedScript> | sync |  | main-safe; busy flag set; no network access needed |
| 2.1.1.1 | ScriptImporter | ClipboardGateway | ClipboardGateway.readText() | — → String? | sync |  | thread=Main; one read per tap; text is present |
| 2.1.1.1.1 | ClipboardGateway | ClipboardManager | ClipboardManager.getPrimaryClip() | — → ClipData? | sync |  | thread=Main; only while the app is in the foreground |
| 2.1.1.2 | ScriptImporter | ScriptImporter | normalize line breaks to LF; bytes <= 1,048,576; not empty; 12 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 2.1.1.2.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 2.1.1.2.2 | ScriptImporter | ScriptImporter | no line starts with "## ": one block named "Nội dung" holds the whole text (SRS Q27) (internal) | — | self |  | Output: ScriptImporter = 1 block "Nội dung", 12 sentences |
| 2.1.1.2.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 2.1.1.2.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.2.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 2.1.1.2.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 2.1.1.2.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 2.1.1.2.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 2.1.1.2.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 2.1.1.2.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 2.1.1.2.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 2.1.1.2.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 2.1.1.2.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 2.1.1.2.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 1 block |
| 2.1.1.2.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 2.1.1.2.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 2.1.1.2.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 2.1.1.2.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 2.1.1.2.3.4.4 | — | — | — | — | — | end |  |
| 2.1.1.2.4 | — | — | — | — | — | else [invalid] |  |
| 2.1.1.2.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for an invalid text (internal) | — | self |  | see the EXCEPTION and EDGE scenarios of this use case |
| 2.1.1.2.6 | — | — | — | — | — | end |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 3 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 3.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 3.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 1 block "Nội dung" |

#### 3.1.10.2 Alternate Scenario

##### 3.1.10.2.1 Import Markdown File with Headings into Named Blocks

###### 3.1.10.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_002<br>
**Description:** The user chooses "kich-ban.md" with 3 "## " headings; the file becomes one script with 3 blocks named by the headings and the pre-check is notified. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 12 sentences <= 300<br>*Interface: FileGateway.readText* | — | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | — | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. each line that starts with "## " opens a block named by the heading; the heading line is not in the text<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and 3 script_blocks rows: order_idx 0, 1, 2, block_type body, product_id null, names in flags<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 3 blocks named "Mở đầu", "Giới thiệu sản phẩm" and "Chốt đơn"<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 3 named blocks | not busy; script shown | — | 3 blocks "Mở đầu", "Giới thiệu sản phẩm", "Chốt đơn", 4 sentences each | — | script of the session = 1, 3 blocks | — | — | — | — | — | — | — | — | — |

###### 3.1.10.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_002

#### Sequence: LD_TemplateLibrary_UC_005_SQ_002 — Import a Markdown file with headings into named blocks   (Scenario: LD_TemplateLibrary_UC_005_SC_ALTERNATE_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=Storage Access Framework (document picker) · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban.md" in the picker (3 headings, 12 sentences) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; no storage permission, no network access needed |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; file "kich-ban.md" in UTF-8 |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 12 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | each line that starts with "## " opens a block named by the heading; the heading line is not in the text (internal) | — | self |  | Output: ScriptImporter = 3 blocks "Mở đầu", "Giới thiệu sản phẩm", "Chốt đơn", 4 sentences each |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 3.1.1.1.3.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 3.1.1.1.3.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.3.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 3 blocks |
| 3.1.1.1.3.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 3.1.1.1.3.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 3.1.1.1.3.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 3.1.1.1.3.3.4.4 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 3 named blocks |

##### 3.1.10.2.2 Import Plain Text File into One Default Block

###### 3.1.10.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_ALTERNATE_002<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_003<br>
**Description:** The user chooses "kich-ban.txt" with 8 sentences and no heading; the text becomes one block named "Nội dung". Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 8 sentences <= 300<br>*Interface: FileGateway.readText* | — | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | — | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. no line starts with "## ": one block named "Nội dung" holds the 8 sentences in file order<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and 1 script_blocks row: order_idx 0, block_type body, product_id null, name "Nội dung" in flags<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 1 block named "Nội dung"<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 1 block "Nội dung" | not busy; script shown | — | 1 block "Nội dung", 8 sentences | — | script of the session = 1, 1 block | — | — | — | — | — | — | — | — | — |

###### 3.1.10.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_003

#### Sequence: LD_TemplateLibrary_UC_005_SQ_003 — Import a plain text file into one default block   (Scenario: LD_TemplateLibrary_UC_005_SC_ALTERNATE_002)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=Storage Access Framework (document picker) · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban.txt" in the picker (8 sentences on 8 lines, no heading) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; no storage permission, no network access needed |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; file "kich-ban.txt" in UTF-8 |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 8 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | no line starts with "## ": one block named "Nội dung" holds the 8 sentences in file order (internal) | — | self |  | Output: ScriptImporter = 1 block "Nội dung", 8 sentences |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 3.1.1.1.3.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 3.1.1.1.3.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.3.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 1 block |
| 3.1.1.1.3.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 3.1.1.1.3.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 3.1.1.1.3.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 3.1.1.1.3.3.4.4 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 1 block "Nội dung" |

##### 3.1.10.2.3 Import Markdown File with Text before the First Heading

###### 3.1.10.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_ALTERNATE_003<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_004<br>
**Description:** The user chooses a .md file that has 2 sentences before its first heading; they form a first block "Nội dung", then one block per heading. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 7 sentences <= 300<br>*Interface: FileGateway.readText* | — | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | — | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. text before the first "## " line becomes the block "Nội dung"; each heading then opens its own block; no empty block is created<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and 3 script_blocks rows: order_idx 0, 1, 2, block_type body, product_id null, names in flags<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 3 blocks named "Nội dung", "Giới thiệu sản phẩm" and "Chốt đơn"<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 3 blocks | not busy; script shown | — | 3 blocks "Nội dung" (2 sentences), "Giới thiệu sản phẩm" (3), "Chốt đơn" (2) | — | script of the session = 1, 3 blocks | — | — | — | — | — | — | — | — | — |

###### 3.1.10.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_004

#### Sequence: LD_TemplateLibrary_UC_005_SQ_004 — Import a Markdown file with text before the first heading   (Scenario: LD_TemplateLibrary_UC_005_SC_ALTERNATE_003)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=Storage Access Framework (document picker) · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban-co-mo-dau.md" in the picker (2 sentences, then 2 headings) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; no storage permission, no network access needed |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; file "kich-ban-co-mo-dau.md" in UTF-8 |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 7 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | text before the first "## " line becomes the block "Nội dung"; each heading then opens its own block; no empty block is created (internal) | — | self |  | Output: ScriptImporter = 3 blocks "Nội dung" (2 sentences), "Giới thiệu sản phẩm" (3), "Chốt đơn" (2) |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 3.1.1.1.3.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 3.1.1.1.3.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.3.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 3 blocks |
| 3.1.1.1.3.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 3.1.1.1.3.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 3.1.1.1.3.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 3.1.1.1.3.3.4.4 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 3 blocks |

##### 3.1.10.2.4 Cancel the File Picker without Choosing a File

###### 3.1.10.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_ALTERNATE_004<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_005<br>
**Description:** The user closes the picker without choosing a file; the callback returns no Uri, nothing is written and no notice is shown. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | Storage Access Framework (document picker) |
| --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — |
| 1. Close the picker | Receive no Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | Hand over a null result<br>*Interface: ActivityResultCallback.onActivityResult* |
| ↳ | Send the FilePickerClosed event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event<br>*Interface: ScriptEditorViewModel.onEvent* | — |
| 2. Return to S07 | — | keep UiState as before the import: 0 notices, no busy flag, no call to the importer<br>*Interface: Not needed* | — |
| → Output State | — | unchanged; 0 notices | — |

###### 3.1.10.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_005

#### Sequence: LD_TemplateLibrary_UC_005_SQ_005 — Cancel the file picker without choosing a file   (Scenario: LD_TemplateLibrary_UC_005_SC_ALTERNATE_004)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=Storage Access Framework (document picker)
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, picker opened by "Chọn tệp", collectors registered |
| 2 | User | Storage Access Framework (document picker) | close the picker without choosing a file | — | async |  | outside the app; Trigger: Touch |
| 2.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; result = null |
| 2.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FilePickerClosed |
| 2.1.1.1 | ScriptEditorViewModel | ScriptEditorViewModel | keep UiState as before the import: 0 notices, no busy flag, no call to the importer (internal) | — | self |  | Output: ScriptEditorViewModel = unchanged, 0 notices |

#### 3.1.10.3 Edge Scenario

##### 3.1.10.3.1 Paste with an Empty Clipboard

###### 3.1.10.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EDGE_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_006<br>
**Description:** The user taps "Dán văn bản" while the clipboard holds no text or only whitespace; nothing is written and the notice "Chưa có văn bản để dán" is shown. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptImporter | ClipboardGateway | ClipboardManager |
| --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — |
| 1. Tap "Dán văn bản" | Capture the tap and send the PasteClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event, close the menu and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importClipboard* | Receive the import request<br>*Interface: ScriptImporter.importClipboard* | — | — |
| ↳ | — | — | 1. Request the clipboard text<br>2. text is null or only whitespace: stop before any split or write<br>3. return Result.failure(ImportError.ClipboardEmpty)<br>*Interface: ClipboardGateway.readText* | 1. Return the first text item<br>2. Read the primary clip<br>*Incoming Interface: ClipboardGateway.readText*<br>*Outgoing Interface: ClipboardManager.getPrimaryClip* | Return no clip: the gateway returns null<br>*Interface: ClipboardManager.getPrimaryClip* |
| 2. Tell the user | — | map ImportError.ClipboardEmpty to the notice and clear busy<br>*Interface: Not needed* | — | — | — |
| ↳ | Show the notice "Chưa có văn bản để dán"<br>*Interface: ScriptEditorViewModel.effects* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — |
| → Output State | S07 displayed with 1 notice "Chưa có văn bản để dán" | not busy; S07 as before | — | — | — |

###### 3.1.10.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_006

#### Sequence: LD_TemplateLibrary_UC_005_SQ_006 — Paste with an empty clipboard   (Scenario: LD_TemplateLibrary_UC_005_SC_EDGE_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptImporter · P5=ClipboardGateway · P6=ClipboardManager
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Dán văn bản" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main; the app is in the foreground |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent PasteClicked; clipboard has no text or only whitespace |
| 2.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importClipboard(sessionId) | String → Result<SavedScript> | sync |  | main-safe; busy flag set; nothing is written |
| 2.1.1.1 | ScriptImporter | ClipboardGateway | ClipboardGateway.readText() | — → String? | sync |  | thread=Main; one read per tap; no text item |
| 2.1.1.1.1 | ClipboardGateway | ClipboardManager | ClipboardManager.getPrimaryClip() | — → ClipData? | sync |  | thread=Main; only while the app is in the foreground |
| 2.1.1.2 | ScriptImporter | ScriptImporter | text is null or only whitespace: stop before any split or write (internal) | — | self | alt [no text] |  |
| 2.1.1.2.1 | ScriptImporter | ScriptImporter | return Result.failure(ImportError.ClipboardEmpty) (internal) | — | self |  | detected here; 0 scripts rows; 0 pre-check events; the same for whitespace-only text |
| 2.1.1.2.2 | — | — | — | — | — | end |  |
| 2.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | map ImportError.ClipboardEmpty to the notice and clear busy (internal) | — | self |  |  |
| 2.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = import_clipboard_empty); Output: ScriptEditorViewModel = not busy, S07 as before; Output: ScriptEditorScreen = S07 displayed with 1 notice "Chưa có văn bản để dán" |

##### 3.1.10.3.2 Import Exactly 300 Sentences

###### 3.1.10.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EDGE_002<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_007<br>
**Description:** The user chooses "kich-ban-300-cau.txt" with exactly 300 sentences; the ceiling is not exceeded, so all 300 sentences are kept in one block. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 300 sentences <= 300 (boundary)<br>*Interface: FileGateway.readText* | — | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | — | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. no heading: one block named "Nội dung" holds all 300 sentences; nothing is cut<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and 1 script_blocks row: order_idx 0, block_type body, product_id null, text of 300 sentences<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 1 block named "Nội dung"; 0 notices<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 1 block and 0 notices | not busy; script shown | — | 1 block "Nội dung", 300 sentences | — | script of the session = 1, 1 block | — | — | — | — | — | — | — | — | — |

###### 3.1.10.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_007

#### Sequence: LD_TemplateLibrary_UC_005_SQ_007 — Import exactly 300 sentences   (Scenario: LD_TemplateLibrary_UC_005_SC_EDGE_002)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=Storage Access Framework (document picker) · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban-300-cau.txt" in the picker (300 sentences, one per line) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; no storage permission, no network access needed |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; file below the 1,048,576 byte ceiling |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 300 sentences <= 300 (boundary) (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | no heading: one block named "Nội dung" holds all 300 sentences; nothing is cut (internal) | — | self |  | Output: ScriptImporter = 1 block "Nội dung", 300 sentences |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 3.1.1.1.3.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 3.1.1.1.3.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.3.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 1 block |
| 3.1.1.1.3.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 3.1.1.1.3.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 3.1.1.1.3.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 3.1.1.1.3.3.4.4 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 1 block and 0 notices |

##### 3.1.10.3.3 Import File with a Byte Order Mark and CRLF Line Breaks

###### 3.1.10.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EDGE_003<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_008<br>
**Description:** The user chooses "kich-ban-bom.md" saved as UTF-8 with a byte order mark and CRLF; the gateway strips the mark and the line breaks, so the first heading is recognized. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditor | ScriptImporter | PreCheckService | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | SyncEngine | TimeSource | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | Scripts of the session = 0 | script rows of the owner = 0 | — | Plan = Free or Pro | — | — | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 4 sentences <= 300<br>*Interface: FileGateway.readText* | — | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | — | — | Return the stream; the first 3 bytes are EF BB BF<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | 1. Take the Default dispatcher<br>2. the first line "## Mở đầu" is a heading because the BOM is already stripped; names and texts hold 0 carriage returns<br>*Interface: AppDispatchers.default* | — | — | — | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Store the script | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may save another script: write the script and its blocks<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | Request the insert of the script with its blocks<br>*Interface: ScriptRepository.saveScript* | — | Receive the event and scan the stored script (F04)<br>*Interface: ScriptRepository.savedEvents* | 1. Receive the new script<br>2. Wait until the app start is ready<br>3. Read the owner id for the rows<br>4. Read the current time for created_at and updated_at<br>5. Write one scripts row (source = manual) and 2 script_blocks rows: order_idx 0, 1, block_type body, product_id null, names in flags<br>6. Emit one ScriptSavedEvent after the commit<br>7. Request a sync after the write<br>*Incoming Interface: ScriptRepository.saveScript*<br>*Outgoing Interface: AppStartGate.await*<br>*Outgoing Interface: AuthRepository.ownerId*<br>*Outgoing Interface: TimeSource.nowMs*<br>*Outgoing Interface: ScriptDao.insertScript*<br>*Outgoing Interface: ScriptRepository.savedEvents*<br>*Outgoing Interface: SyncEngine.requestSync* | Insert the script row and its block rows<br>*Interface: ScriptDao.insertScript* | — | — | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | Schedule a sync; no-op for guest, offline or LIVE<br>*Interface: SyncEngine.requestSync* | Return the current time<br>*Interface: TimeSource.nowMs* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Show the script | — | clear busy after the import result<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the script with 2 blocks named "Mở đầu" and "Chốt đơn"<br>*Interface: ScriptEditorViewModel.uiState* | 1. Receive the script and build the block rows<br>2. Publish the new UiState<br>*Incoming Interface: ScriptRepository.observeScript*<br>*Outgoing Interface: ScriptEditorViewModel.uiState* | — | — | — | 1. Map the entities to ScriptWithBlocks<br>2. Emit the script with its blocks<br>*Incoming Interface: ScriptDao.observe*<br>*Outgoing Interface: ScriptRepository.observeScript* | Re-emit the script row with its blocks<br>*Interface: ScriptDao.observe* | — | — | — | — | — | — | — | — |
| → Output State | S07 shows the new script with 2 named blocks | not busy; script shown | — | 2 blocks "Mở đầu" and "Chốt đơn", 2 sentences each | — | script of the session = 1, 2 blocks | — | — | — | — | — | — | — | — | — |

###### 3.1.10.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_008

#### Sequence: LD_TemplateLibrary_UC_005_SQ_008 — Import a file with a byte order mark and CRLF line breaks   (Scenario: LD_TemplateLibrary_UC_005_SC_EDGE_003)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptEditor · P5=ScriptImporter · P6=PreCheckService · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=SyncEngine · P13=TimeSource · P14=AppDispatchers · P15=Storage Access Framework (document picker) · P16=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0; ScriptDao = script rows of the owner = 0; EntitlementRepository = Plan = Free or Pro
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban-bom.md" in the picker (UTF-8 with BOM EF BB BF, CRLF) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; no storage permission, no network access needed |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; TextContent.hadBom = true; CRLF turned into LF |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 4 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | the first line "## Mở đầu" is a heading because the BOM is already stripped; names and texts hold 0 carriage returns (internal) | — | self |  | Output: ScriptImporter = 2 blocks "Mở đầu" and "Chốt đơn", 2 sentences each |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; source MANUAL; block names in flags |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest) |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | allowed = true |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 0 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may save another script: write the script and its blocks (internal) | — | self | alt [allowed] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptRepository | ScriptRepository.saveScript(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; imported script is stored as manual, tone and model_name = null (A-F02-126) |
| 3.1.1.1.3.3.4.1.1 | ScriptRepository | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.4.1.2 | ScriptRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for owner_id of the scripts row and of every script_blocks row (A-F02-201) |
| 3.1.1.1.3.3.4.1.3 | ScriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  |  |
| 3.1.1.1.3.3.4.1.4 | ScriptRepository | ScriptDao | ScriptDao.insertScript(script, blocks) | ScriptEntity, List<ScriptBlockEntity> → Unit | sync |  | thread=Dispatchers.IO; one transaction; source MANUAL; dirty = true; Output: ScriptRepository = script of the session = 1, 2 blocks |
| 3.1.1.1.3.3.4.1.5 | ScriptRepository | PreCheckService | ScriptRepository.savedEvents() | — → ScriptSavedEvent | async |  | emit on SharedFlow after commit; the collector never blocks the writer; source MANUAL |
| 3.1.1.1.3.3.4.1.6 | ScriptRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | SyncReason.LOCAL_WRITE; no-op for guest, offline or LIVE |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | else [limit reached] |  |
| 3.1.1.1.3.3.4.3 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | see LD_TemplateLibrary_UC_005_SC_EXCEPTION_004 |
| 3.1.1.1.3.3.4.4 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the EXCEPTION scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | clear busy after the import result (internal) | — | self |  |  |
| 4 | ScriptDao | ScriptRepository | ScriptDao.observe(sessionId) | String → ScriptWithBlocksEntity? | async |  | thread=Dispatchers.IO; Room invalidation re-emits to the collector registered in INIT |
| 4.1 | ScriptRepository | ScriptEditorViewModel | ScriptRepository.observeScript(sessionId) | String → ScriptWithBlocks? | async |  | thread=Main (collector in viewModelScope) |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.uiState() | — → ScriptEditorUiState | async |  | thread=Main; Output: ScriptEditorViewModel = not busy, script shown; Output: ScriptEditorScreen = S07 shows the new script with 2 named blocks |

#### 3.1.10.4 Exception Scenario

##### 3.1.10.4.1 Refuse an Empty File

###### 3.1.10.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EXCEPTION_001<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_009<br>
**Description:** The user chooses "trong.txt" of 0 bytes; the importer finds 0 sentences, writes nothing and shows the notice "Tệp trống". Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptImporter | FileGateway | AppDispatchers | Storage Access Framework (document picker) |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — |
| ↳ | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | 1. Request the text of the file<br>2. the text has 0 sentences (also for whitespace only or heading lines only): stop before the split<br>3. return Result.failure(ImportError.EmptyFile)<br>*Interface: FileGateway.readText* | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* |
| 3. Tell the user | — | map the import error to the notice and clear busy<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Show the notice "Tệp trống"<br>*Interface: ScriptEditorViewModel.effects* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — |
| → Output State | S07 displayed with 1 notice "Tệp trống" | not busy; S07 as before | — | — | — | — |

###### 3.1.10.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_009

#### Sequence: LD_TemplateLibrary_UC_005_SQ_009 — Refuse an empty file   (Scenario: LD_TemplateLibrary_UC_005_SC_EXCEPTION_001)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptImporter · P5=FileGateway · P6=AppDispatchers · P7=Storage Access Framework (document picker)
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "trong.txt" in the picker (0 bytes) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; nothing is written |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; 0 bytes read |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | the text has 0 sentences (also for whitespace only or heading lines only): stop before the split (internal) | — | self | alt [no sentence] |  |
| 3.1.1.1.3.1 | ScriptImporter | ScriptImporter | return Result.failure(ImportError.EmptyFile) (internal) | — | self |  | detected here, after the size and encoding checks; 0 scripts rows; 0 pre-check events |
| 3.1.1.1.3.2 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | map the import error to the notice and clear busy (internal) | — | self |  |  |
| 3.1.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = import_empty_file); Output: ScriptEditorViewModel = not busy, S07 as before; Output: ScriptEditorScreen = S07 displayed with 1 notice "Tệp trống" |

##### 3.1.10.4.2 Refuse a File over the Size Ceiling

###### 3.1.10.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EXCEPTION_002<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_010<br>
**Description:** The user chooses "kich-ban-301-cau.txt" with 301 sentences; the importer refuses the whole text, cuts nothing and shows the notice "Tệp quá lớn". Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptImporter | FileGateway | AppDispatchers | Storage Access Framework (document picker) |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — |
| ↳ | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | 1. Request the text of the file<br>2. count 301 sentences: above the ceiling of 300 (a file above 1,048,576 bytes and a pasted text of 301 sentences end the same way)<br>3. return Result.failure(ImportError.TooLarge)<br>*Interface: FileGateway.readText* | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* |
| 3. Tell the user | — | map the import error to the notice and clear busy<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Show the notice "Tệp quá lớn"<br>*Interface: ScriptEditorViewModel.effects* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — |
| → Output State | S07 displayed with 1 notice "Tệp quá lớn" | not busy; S07 as before | — | — | — | — |

###### 3.1.10.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_010

#### Sequence: LD_TemplateLibrary_UC_005_SQ_010 — Refuse a file over the ceiling   (Scenario: LD_TemplateLibrary_UC_005_SC_EXCEPTION_002)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptImporter · P5=FileGateway · P6=AppDispatchers · P7=Storage Access Framework (document picker)
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban-301-cau.txt" in the picker (301 sentences, below 1,048,576 bytes) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; nothing is written |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; size is below the byte ceiling, so the read succeeds |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | count 301 sentences: above the ceiling of 300 (a file above 1,048,576 bytes and a pasted text of 301 sentences end the same way) (internal) | — | self | alt [over 300 sentences] |  |
| 3.1.1.1.3.1 | ScriptImporter | ScriptImporter | return Result.failure(ImportError.TooLarge) (internal) | — | self |  | detected here; the text is not cut to 300; 0 scripts rows; 0 pre-check events |
| 3.1.1.1.3.2 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | map the import error to the notice and clear busy (internal) | — | self |  |  |
| 3.1.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = import_too_large); Output: ScriptEditorViewModel = not busy, S07 as before; Output: ScriptEditorScreen = S07 displayed with 1 notice "Tệp quá lớn" |

##### 3.1.10.4.3 Refuse a File That Is Not Valid UTF-8 Text

###### 3.1.10.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EXCEPTION_003<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_011<br>
**Description:** The user chooses "kich-ban-utf16.txt" saved as UTF-16; the gateway fails the strict decoding and the notice "Không đọc được tệp (sai mã hóa)" is shown. Trigger: Touch

| Step | ScriptEditorScreen | ScriptEditorViewModel | ScriptImporter | FileGateway | AppDispatchers | Storage Access Framework (document picker) |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | Editable (DRAFT), not busy | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — |
| ↳ | — | Request the import<br>*Interface: ScriptImporter.importFile* | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — |
| ↳ | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | 1. Request the text of the file<br>2. the read failed: stop; no split, no save<br>3. return Result.failure(ImportError.BadEncoding)<br>*Interface: FileGateway.readText* | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* |
| 3. Tell the user | — | map the import error to the notice and clear busy<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Show the notice "Không đọc được tệp (sai mã hóa)"<br>*Interface: ScriptEditorViewModel.effects* | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — |
| → Output State | S07 displayed with 1 notice "Không đọc được tệp (sai mã hóa)" | not busy; S07 as before | — | Result.failure(FileReadError.BadEncoding): no replacement character is written | — | — |

###### 3.1.10.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_011

#### Sequence: LD_TemplateLibrary_UC_005_SQ_011 — Refuse a file that is not valid UTF-8 text   (Scenario: LD_TemplateLibrary_UC_005_SC_EXCEPTION_003)
Participants: P1=User · P2=ScriptEditorScreen · P3=ScriptEditorViewModel · P4=ScriptImporter · P5=FileGateway · P6=AppDispatchers · P7=Storage Access Framework (document picker)
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban-utf16.txt" in the picker (UTF-16 with BOM FF FE) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; nothing is written |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; strict UTF-8 decoding fails on the bytes FF FE (also for a binary file named .txt); Output: FileGateway = Result.failure(FileReadError.BadEncoding): no replacement character is written |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | the read failed: stop; no split, no save (internal) | — | self | alt [read failed] |  |
| 3.1.1.1.3.1 | ScriptImporter | ScriptImporter | return Result.failure(ImportError.BadEncoding) (internal) | — | self |  | error mapped from the gateway; 0 scripts rows; 0 pre-check events |
| 3.1.1.1.3.2 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | map the import error to the notice and clear busy (internal) | — | self |  |  |
| 3.1.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = import_bad_encoding); Output: ScriptEditorViewModel = not busy, S07 as before; Output: ScriptEditorScreen = S07 displayed with 1 notice "Không đọc được tệp (sai mã hóa)" |

##### 3.1.10.4.4 Refuse an Import over the Free Limit

###### 3.1.10.4.4.1 Scenario-Components mapping

**Scenario ID:** LD_TemplateLibrary_UC_005_SC_EXCEPTION_004<br>
**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_012<br>
**Description:** A Free owner with 3 saved scripts imports a valid 8-sentence file; every content check passes, then the limit refuses it with "Vượt giới hạn gói Free". Trigger: Touch

| Step | ScriptEditorScreen | AppNavHost | ScriptEditorViewModel | ScriptEditor | ScriptImporter | ScriptRepository | ScriptDao | FileGateway | EntitlementRepository | AuthRepository | AppDispatchers | Storage Access Framework (document picker) | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S07 open, import menu open | — | Editable (DRAFT), not busy | — | — | Scripts of the session = 0, saved scripts of the current owner = 3 | script rows of the current owner = 3 | — | Plan = Free | — | — | — | — |
| 1. Tap "Chọn tệp" | Capture the tap and send the ChooseFileClicked event<br>*Interface: ScriptEditorViewModel.onEvent* | — | Receive the event and close the menu<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | 1. Receive the effect and open the document picker<br>2. Open the picker for .md and .txt files<br>*Incoming Interface: ScriptEditorViewModel.effects*<br>*Outgoing Interface: ActivityResultLauncher.launch* | — | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | Show the system picker<br>*Interface: ActivityResultLauncher.launch* | — |
| 2. Choose the file | Receive the Uri<br>*Interface: ActivityResultCallback.onActivityResult* | — | — | — | — | — | — | — | — | — | — | Hand over the Uri of the chosen file<br>*Interface: ActivityResultCallback.onActivityResult* | — |
| ↳ | Send the FileChosen event<br>*Interface: ScriptEditorViewModel.onEvent* | — | Receive the event and set busy<br>*Interface: ScriptEditorViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the import<br>*Interface: ScriptImporter.importFile* | — | Receive the import request<br>*Interface: ScriptImporter.importFile* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Take the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Return the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | 1. Request the text of the file<br>2. bytes <= 1,048,576; not empty; 8 sentences <= 300<br>*Interface: FileGateway.readText* | — | — | 1. Read as strict UTF-8, strip the BOM, normalize line breaks to LF<br>2. Open the content stream<br>*Incoming Interface: FileGateway.readText*<br>*Outgoing Interface: ContentResolver.openInputStream* | — | — | — | Return the content stream<br>*Interface: ContentResolver.openInputStream* | — |
| 3. Split into blocks | — | — | — | — | 1. Take the Default dispatcher<br>2. no heading: one block named "Nội dung" holds the 8 sentences<br>*Interface: AppDispatchers.default* | — | — | — | — | — | Return the Default dispatcher<br>*Interface: AppDispatchers.default* | — | — |
| 4. Check the Free limit | — | — | — | Receive the save request<br>*Interface: ScriptEditor.saveNew* | Request the save of the new script<br>*Interface: ScriptEditor.saveNew* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | 1. Wait until the app start is ready<br>2. Read the owner id of the current user<br>3. Ask whether the owner may save another script<br>4. the owner may not save another script: write nothing<br>5. return Result.failure(ScriptError.FreeLimitReached)<br>*Interface: AppStartGate.await*<br>*Interface: AuthRepository.ownerId*<br>*Interface: EntitlementRepository.canSaveScript* | — | 1. Count the scripts of the owner<br>2. Count the not-deleted scripts of the owner<br>*Incoming Interface: ScriptRepository.countSaved*<br>*Outgoing Interface: ScriptDao.countSaved* | Return the count<br>*Interface: ScriptDao.countSaved* | — | 1. Compare the saved count with the Free limit of 3<br>2. Ask for the saved scripts of the owner<br>*Incoming Interface: EntitlementRepository.canSaveScript*<br>*Outgoing Interface: ScriptRepository.countSaved* | Return the owner id (user id or guest)<br>*Interface: AuthRepository.ownerId* | — | — | Return at once when the app start is ready<br>*Interface: AppStartGate.await* |
| 5. Tell the user | — | — | map ScriptError.FreeLimitReached to the notice and clear busy<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Show the notice "Vượt giới hạn gói Free"<br>*Interface: ScriptEditorViewModel.effects* | — | Emit the one-shot effect<br>*Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 4. Tap the upgrade action (optional) | 1. Capture the tap and send the UpgradeClicked event<br>2. Follow the effect and open the plan screen<br>*Interface: ScriptEditorViewModel.onEvent*<br>*Interface: ScriptEditorViewModel.effects*<br>*Interface: AppNavHost.navigate* | Switch to the route plan without a session id<br>*Interface: AppNavHost.navigate* | 1. Receive the event<br>2. Emit the one-shot Navigate effect for the route plan<br>*Incoming Interface: ScriptEditorViewModel.onEvent*<br>*Outgoing Interface: ScriptEditorViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| → Output State | S07 displayed with 1 notice "Vượt giới hạn gói Free" | — | not busy; S07 as before | — | — | saved scripts of the current owner = 3, 0 rows written | script rows of the current owner = 3, 0 rows written | — | — | — | — | — | — |

###### 3.1.10.4.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_TemplateLibrary_UC_005_SQ_012

#### Sequence: LD_TemplateLibrary_UC_005_SQ_012 — Refuse an import over the Free limit   (Scenario: LD_TemplateLibrary_UC_005_SC_EXCEPTION_004)
Participants: P1=User · P2=ScriptEditorScreen · P3=AppNavHost · P4=ScriptEditorViewModel · P5=ScriptEditor · P6=ScriptImporter · P7=ScriptRepository · P8=ScriptDao · P9=FileGateway · P10=EntitlementRepository · P11=AuthRepository · P12=AppDispatchers · P13=Storage Access Framework (document picker) · P14=AppStartGate
Input States: ScriptEditorScreen = S07 open, import menu open; ScriptEditorViewModel = Editable (DRAFT), not busy; ScriptRepository = Scripts of the session = 0, saved scripts of the current owner = 3; ScriptDao = script rows of the current owner = 3; EntitlementRepository = Plan = Free
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_SessionSetup_INIT_SQ_001] | Steps 1 to 5 only; S07 open, import menu open, collectors registered |
| 2 | User | ScriptEditorScreen | tap "Chọn tệp" in the import menu of "Nhập kịch bản" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent ChooseFileClicked |
| 2.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect LaunchFilePicker(kind = TEXT_MD_TXT) |
| 2.1.1.1 | ScriptEditorScreen | Storage Access Framework (document picker) | ActivityResultLauncher.launch(input) | Array<String> → Unit | async |  | thread=Main; MIME types text/markdown, text/plain and text/*; the picker filter is the only type check and content that is not strict UTF-8 text is refused later as a bad encoding (A-F02-130, SRS Q30); no storage permission |
| 3 | User | Storage Access Framework (document picker) | choose file "kich-ban.txt" in the picker (8 sentences, valid UTF-8) | — | async |  | outside the app; the app holds 0 storage permissions |
| 3.1 | Storage Access Framework (document picker) | ScriptEditorScreen | ActivityResultCallback.onActivityResult(result) | Uri? → Unit | async |  | thread=Main; the Uri of the chosen file |
| 3.1.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent FileChosen(uri) |
| 3.1.1.1 | ScriptEditorViewModel | ScriptImporter | ScriptImporter.importFile(sessionId, uri) | String, String → Result<SavedScript> | sync |  | main-safe; busy flag set; nothing is written |
| 3.1.1.1.1 | ScriptImporter | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | blocking file read runs on the IO dispatcher |
| 3.1.1.1.2 | ScriptImporter | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | thread=Dispatchers.IO; maxBytes = 1,048,576; valid UTF-8 text |
| 3.1.1.1.2.1 | FileGateway | Storage Access Framework (document picker) | ContentResolver.openInputStream(uri) | Uri → InputStream? | sync |  | thread=Dispatchers.IO; no storage permission |
| 3.1.1.1.3 | ScriptImporter | ScriptImporter | bytes <= 1,048,576; not empty; 8 sentences <= 300 (internal) | — | self | alt [content valid] |  |
| 3.1.1.1.3.1 | ScriptImporter | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | CPU-bound split runs on the Default dispatcher |
| 3.1.1.1.3.2 | ScriptImporter | ScriptImporter | no heading: one block named "Nội dung" holds the 8 sentences (internal) | — | self |  |  |
| 3.1.1.1.3.3 | ScriptImporter | ScriptEditor | ScriptEditor.saveNew(sessionId, draft) | String, ScriptDraft → Result<SavedScript> | sync |  | main-safe; the Free limit is the last check (A-F02-128) |
| 3.1.1.1.3.3.1 | ScriptEditor | AppStartGate | AppStartGate.await() | — → Unit | sync |  | waits until the app start is ready (returns at once when it is; at most 2 s, then the defaults are used) before the owner id or the plan is read (A-SP-51, A-F02-200) |
| 3.1.1.1.3.3.2 | ScriptEditor | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | owner id for the count (user id or guest); the same for a guest and a signed-in account |
| 3.1.1.1.3.3.3 | ScriptEditor | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | Free: 3 of 3 used, allowed = false, reasonCode = FREE_SCRIPT_LIMIT |
| 3.1.1.1.3.3.3.1 | EntitlementRepository | ScriptRepository | ScriptRepository.countSaved(ownerId) | String → Int | sync |  | owner holds 3 saved scripts |
| 3.1.1.1.3.3.3.1.1 | ScriptRepository | ScriptDao | ScriptDao.countSaved(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; owner_id = ownerId and deleted_at is null |
| 3.1.1.1.3.3.4 | ScriptEditor | ScriptEditor | the owner may not save another script: write nothing (internal) | — | self | alt [limit reached] |  |
| 3.1.1.1.3.3.4.1 | ScriptEditor | ScriptEditor | return Result.failure(ScriptError.FreeLimitReached) (internal) | — | self |  | detected here before any write; 0 scripts rows and 0 script_blocks rows; 0 pre-check events |
| 3.1.1.1.3.3.4.2 | — | — | — | — | — | end |  |
| 3.1.1.1.3.4 | — | — | — | — | — | else [invalid] |  |
| 3.1.1.1.3.5 | ScriptImporter | ScriptImporter | return Result.failure(ImportError) for invalid content (internal) | — | self |  | see the other scenarios of this use case |
| 3.1.1.1.3.6 | — | — | — | — | — | end |  |
| 3.1.1.2 | ScriptEditorViewModel | ScriptEditorViewModel | map ScriptError.FreeLimitReached to the notice and clear busy (internal) | — | self |  |  |
| 3.1.1.3 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect ShowSnackbar(messageKey = free_limit_reached); Output: ScriptEditorViewModel = not busy, S07 as before; Output: ScriptEditorScreen = S07 displayed with 1 notice "Vượt giới hạn gói Free" |
| 4 | User | ScriptEditorScreen | tap "Nâng cấp" on the snackbar | — | async | alt [user taps "Nâng cấp"] | Trigger: Touch; thread=Main; optional; the snackbar offers the action "Nâng cấp" (key upgrade_action, string chưa có trong SRS; A-SP-53, A-F02-204) |
| 4.1 | ScriptEditorScreen | ScriptEditorViewModel | ScriptEditorViewModel.onEvent(event) | ScriptEditorUiEvent → Unit | sync |  | UiEvent UpgradeClicked |
| 4.1.1 | ScriptEditorViewModel | ScriptEditorScreen | ScriptEditorViewModel.effects() | — → ScriptEditorUiEffect | async |  | thread=Main; UiEffect Navigate(route = plan, sessionId = null); the entered text stays in the ViewModel |
| 4.1.1.1 | ScriptEditorScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null; the Compose NavHost opens S13 (A-SP-53, A-F02-204); Output: ScriptEditorScreen = S13 displayed |
| 4.2 | — | — | — | — | — | end |  |


## 3.2 Software Modes

The modes follow the session phases of the SRS operating modes (SRS 2.3; the phase machine is owned by LiveSessionLifecycle, F10). SessionSetup reads the phase through `SessionRepository.observePhase` and writes only DRAFT, through `SessionRepository.updatePhase` (A-F02-119, A-F02-121). The plan and the network state add independent modes (A-F02-150).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Draft | The session is being prepared and its script has not passed the pre-check | A session is created or duplicated; or SessionSetup moves a READY session back because a rule input changed or its script was deleted | PreCheck (F04) sets READY; SessionSetup never sets READY | All events are accepted: edit the session, add and edit products, write, import, edit, reorder and delete the script; each change is written to the local database first and a sync request follows |
| Ready | Script and pre-check are done | PreCheck sets READY through `updatePhase` | The user changes the platform, the categories, the type or the sponsored option, adds a category with a product, or deletes the script (SessionSetup sets DRAFT before the write); or LiveSessionLifecycle sets PRECHECK when the user taps "Bắt đầu" | Same events as in Draft. The listed changes call `updatePhase(DRAFT)` first, then write: ProductEditor does it before the product is saved when the category is new, so a kill never leaves READY with the old rules (A-F02-119, A-F02-118, A-F02-206). Editing the text of a block or reordering blocks does not change the phase (A-F02-120); the pre-check decides again when it receives the saved event |
| Locked | The session is read-only | S04, S05 or S07 is opened while the phase is PRECHECK or later, or the phase leaves DRAFT and READY while a screen is open | The phase returns to DRAFT or READY (not expected for the same session in the MVP) | The lists are shown; the ViewModels start with `editable = false` and set it from the first phase that arrives (A-F02-212); every write event is dropped and the buttons that start a write are disabled; S03 can still duplicate the session because the copy only reads the source and starts in DRAFT (A-F02-121) |
| Free plan | The owner is on the Free plan, or is the guest (a guest is always Free) | `EntitlementRepository.canSaveScript` answers not allowed (the owner already holds 3 saved scripts) | The owner buys Pro (F13) or deletes a script | A new script by hand, by template or by import is refused with "Vượt giới hạn gói Free" and nothing is written; a duplicate is saved without its script and a notice says so (A-F02-122); the planned duration is not limited by the plan, only a non-blocking notice is shown above 30 minutes and the limit is checked at LIVE (A-F02-125, A-F02-215) |
| Pro plan | The owner has a verified Pro plan | `EntitlementRepository.canSaveScript` answers allowed | The plan expires (F13) | No script limit; all other behavior is the same as in the Free plan mode |
| Offline | The device has no network, or the owner is the guest | No connectivity, or guest mode | Connectivity returns and the owner is signed in (the sync then belongs to F01) | Every scenario behaves as online: the rules come from the installed snapshot, all writes are local, the sync request is a no-op (A-F02-145) |
| Command in progress | One write command runs in a ViewModel (single-flight) | A write event is accepted in Draft or Ready mode | The command ends with success or failure | Further write events are dropped; the busy flag is lowered when the Room Flow emits the new rows or, for a failure, when the command returns; a failure shows a notice (`storage_failed`) or a field error and keeps the form open (A-F02-149, A-F02-213) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`; the use cases and repositories are main-safe suspend functions, so a ViewModel can call them from Main (A-F02-129, A-F02-149).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | SessionListScreen, SessionFormScreen, ProductScreen, ScriptEditorScreen, the four ViewModels, SessionTypeCatalog, the validation steps of SessionEditor, ProductEditor and ScriptEditor, SessionDuplicator (orchestration only), ClipboardGateway | Main dispatcher (`AppDispatchers.main`) | UI | Each UiEvent, each Flow emission, the result callback of the file picker, each tap on "Dán văn bản" | UiState, effect channels, busy flag, the clipboard (read once per tap while the app is in the foreground) | StateFlow with the ViewModel as single writer; the busy flag drops overlapping write events; effects through `Channel(BUFFERED).receiveAsFlow()`; no shared mutable state elsewhere |
| Default | SessionRulesLoader (the call of `EffectiveRulesResolver.resolve`), ScriptImporter (sentence count and block split), the scan of `PreCheckService.scanText` | Dispatchers.Default (`AppDispatchers.default`) | Normal | Session save, product category added, duplicate, import, and each typing pause of 300 ms in the block editor | Copies of the snapshot, of the personal keyword list and of the imported text (read-only inputs) | No shared mutable state: pure functions of their inputs; the typing hint restarts on each edit and the earlier scan is cancelled (latest only) |
| IO | SessionRepository, ProductRepository, ScriptRepository, SessionDao, ProductDao, ScriptDao, FileGateway | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | Each write; each Room invalidation of `live_sessions`, `products`, `scripts` or `script_blocks`; each file read after a pick | Room tables of F02; the file stream of the chosen document | Room `@Transaction` for `insertWithNextPin`, `insertAll`, `insertScript`, `updateOrder`, `softDeleteScript` and `softDeleteTree`; every write passes through a repository; a duplicate is a sequence of repository calls on a hidden row (copy_pending); `finishCopy` shows it, and a failed step or a kill discards it (`discard`, `discardUnfinishedCopies`; A-F02-136, A-F02-214) |
| Event | ScriptRepository (emitter), PreCheckService (collector, outside F02) | `MutableSharedFlow<ScriptSavedEvent>` (replay 0, extra buffer 64) | Background | After each commit of a stored script, a block edit or a copied script; not after a reorder (A-F02-123, A-F02-124) | The event stream | The emit uses `tryEmit` after the commit and never suspends; a collector never blocks the writer; the collector reads the stored rows from the database; because the event has no replay, F04 reads the current script through `ScriptRepository.observeScript` when its panel opens (A-SP-31, A-F02-157) |

## 3.4 Resource Usage

The SRS has no performance or resource requirement for this function (SRS 4.1 to 4.6). NFR-PERF-001 (Guardian latency) is not touched because SessionSetup does not run in LIVE. The numbers below are estimates, recorded as A-F02-140 and not yet measured; the reference device is a 2019 mid-range phone with 3 GB RAM. Other resources: network 0 bytes (F02 sends no request); battery: no microphone, no wake lock, no foreground service and no background task of F02; storage: one session row and each product row are about 1 KB, one script is at most 1,048,576 bytes (typically below 20 KB), so a Free owner stores at most 3 scripts (about 3 MB in the worst case).

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | The four screens, the four ViewModels, SessionTypeCatalog, the validation of the use cases, ClipboardGateway | 6 | 1 | 10 | CPU steady ≤ 15 % (ASSUMPTION A-F02-140); tap to updated screen ≤ 1 s (test parameter, ASSUMPTION A-F02-140) | ASSUMPTION A-F02-140: at most 200 session rows, one script of at most 300 sentences held as UiState rows, and the form state |
| 2 | Default | SessionRulesLoader, ScriptImporter, PreCheckService.scanText | 5 | 0 | 25 | CPU steady ≤ 15 % (ASSUMPTION A-F02-140) | One-shot work: the import of a 1,048,576-byte text holds the text and its split copy (about 4 MB); the rules resolve runs once per save; idle otherwise |
| 3 | IO | The three repositories, the three DAOs, FileGateway | 4 | 1 | 8 | CPU steady ≤ 15 % (ASSUMPTION A-F02-140) | Largest transaction: the copy of a session (at most 50 products, 1 script with 300 blocks); the file read holds one buffer of at most 1,048,576 bytes |
| 4 | Total | All components of the function | 15 | 2 | 25 | CPU steady ≤ 15 % (ASSUMPTION A-F02-140) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together |
