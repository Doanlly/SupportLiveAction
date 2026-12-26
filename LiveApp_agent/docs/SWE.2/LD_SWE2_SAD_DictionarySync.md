Software Architectural Design

DictionarySync

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 5 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: update the boundary and the reference to shared_ports v1.1<br>Section 2: align with the shared decisions A-SP-27 and A-SP-41 (DictionaryStore.categories and cacheSizeBytes with their consumers, rationale and sessionTypes on BannedTermRow) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: update the boundary (gate through LiveStateHolder, no report lookup, no session-setup trigger)<br>Section 2: PROP-02 (A-SP-48, A-SP-49, A-SP-51): LiveActivityGate replaces LiveEngine as provider of the live flag, DictionaryStore readiness (`awaitLoaded`), real consumers of the store; review fixes: technical log through TechLogStore, `platform` on mandatory phrases, `DictPublishRequest` with selected entries and removals with reason and citation, snapshot published before the version, verifier layer Data<br>Section 3: 24-hour chain renewed at the end of the worker check, check job on the manager scope, `ref` rows with step limits, entry lifecycle triggers on the server | PROP-02 and review fixes (2026-12-21) | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Section 1: readers of `snapshot` include `TemplateFramePlanner` and `RepeatMilestoneService` (F06)<br>Section 2: consumers of 2.4 No. 1, 32 and 41 (`generate-script` of F03 reads the published dictionary); data rule for the disclosure phrase of a paid cooperation | Cross-SAD reconciliation | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 DictSync – Synchronize Dictionary Delta](#312-dictsync--synchronize-dictionary-delta)
    - [3.1.3 DictSync – Defer Dictionary Update While a Live Session Is in Progress](#313-dictsync--defer-dictionary-update-while-a-live-session-is-in-progress)
    - [3.1.4 DictAdmin – Maintain Draft Dictionary Entries](#314-dictadmin--maintain-draft-dictionary-entries)
    - [3.1.5 DictAdmin – Review Entry Against the Checklist](#315-dictadmin--review-entry-against-the-checklist)
    - [3.1.6 DictAdmin – Publish and Revise Dictionary Versions](#316-dictadmin--publish-and-revise-dictionary-versions)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction

## 1.1 Purpose
This SAD defines the architecture of the function DictionarySync (F12) of the Android app "Trợ lý Đạo diễn Livestream" (project code LD). It realizes the requirements of `LD_SWE1_DictionarySync_SRS.md` (FR-DICT-001, FR-DICT-002, FR-ADM-001, LD_NFR_SECURITY_004): the app keeps a local dictionary of banned terms and mandatory phrases, refreshes it silently from the server, and the server side is maintained through a review and publish flow.

The architecture follows these rules:
- The live path is offline: the dictionary is read from the local database, and a sync request is never sent while a session is LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK (C-1..C-4, BR-004, NFR-PERF-001 are not touched).
- The request to `dict-delta` carries only the local version: no user token, no personal data, so guests synchronize like signed-in users (A-SP-07).
- A delta is applied only after the SHA-256 checksum of the rebuilt dictionary matches; the apply is one transaction; any failure keeps the current version and shows nothing to the user.
- A new version is applied only while no session is LIVE, PAUSED_* or FALLBACK (the gate `LiveActivityGate.isLive`, re-read just before the write); a running session reads the snapshot once when it arms, so it does not change while it runs. The dictionary is a safety recommendation prepared by the team, not an official list of a platform (BR-005 is not weakened by this function).

## 1.2 Scope
The SAD covers 5 usecases and 29 scenarios: `LD_DictSync_UC_001` (synchronize the delta, 9 scenarios), `LD_DictSync_UC_002` (defer while live, 4 scenarios), `LD_DictAdmin_UC_001` (draft entries, 4 scenarios), `LD_DictAdmin_UC_002` (review, 7 scenarios) and `LD_DictAdmin_UC_003` (publish and revise, 5 scenarios). Target modules: `dict-store` and `sync` on the client, the Edge Function `dict-delta` and Postgres objects on the server. The function has no screen.

Components in scope (MAIN): DictionaryStore, DictDao, DictionaryVerifier, DictionarySyncManager, DictDeltaClient, DictSyncStateStore, DictSyncWorker (the technical log goes through TechLogStore of F01, A-F12-204). DictionaryStore and DictionarySyncManager own the shared port SP-07 and the Edge Function contract `dict-delta`.

Boundary with other functions and systems:
- `LiveActivityGate.isLive` (SP-02) is provided by `LiveStateHolder` (module `core`); only LiveEngine of LiveSessionLifecycle (F10) writes it through `LiveStateWriter`. DictionarySync only collects the gate and never injects LiveEngine (A-SP-48, A-F12-214). SessionSetup (F02) creates sessions and pins the version on its own session record; its `SessionRulesLoader` reads `DictionaryStore.snapshot()`, which carries the version; it does not call `sync` (A-F12-203). The `dict_version` of the live run (`live_sessions`) is written by LiveSessionLifecycle through `CheckpointStore.markStarted` (A-SP-27, A-F12-140); DictionarySync never writes that table.
- AccountPrivacy (F01) and SessionSetup (F02): the industry lists of S01, S04 and S05 and the storage screen read `DictionaryStore.categories()` and `DictionaryStore.cacheSizeBytes()` (A-SP-41, A-F12-138). Every published banned term carries a rationale and a source reference that reach the rules as `RuleEntry.rationale` and `RuleEntry.sourceRef` (A-F12-139).
- TextMatcher (F05) turns the snapshot into the effective rules; the real readers of `snapshot` are SessionRulesLoader (F02), RuleIndexHolder (F04), TemplateFramePlanner and RepeatMilestoneService (F06), GuardianEngine (F08) and DirectorClock (F09); PreCheckService (F04) reads single entries by id. The report (F11) does not read the dictionary: the replacement text is copied into `ViolationEvent.replacement` when the violation is written (A-SP-49, A-F12-215).
- The admin side (draft, review, publish) is Supabase Postgres plus Supabase Studio (EXT-STUDIO); there is no admin screen in the APK and no sixth Edge Function (A-F12-120).
- AccountPrivacy (F01) owns the sign-in; DictionarySync does not read the access token (A-F12-115).

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | dict_version | Integer version of the published dictionary; the baseline in the APK is version 1 |
| 2 | Delta | The published rows added or removed after a given version, as full rows |
| 3 | Baseline | The dictionary of version 1 bundled in the APK assets (`dictionary_baseline.json`) |
| 4 | Checksum | SHA-256 of the canonical text of the complete dictionary of a version, 64 lowercase hex characters |
| 5 | Pending marker | A persistent flag set when a check was skipped or aborted because a session is live; one catch-up check runs after the session ends |
| 6 | Live flag | `LiveActivityGate.isLive`: true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK |
| 7 | Removed entry | A row kept with `version_removed`; it is effective at version V when `version_added <= V` and `version_removed` is null or greater than V |
| 8 | Draft, reviewed, rejected, published | The lifecycle states of a dictionary entry on the server (DICTIONARY_RULES) |
| 9 | Tier 1 / tier 2 / tier 3 source | Legal text / official platform policy / unofficial source; tier 3 is never accepted |
| 10 | RLS | PostgreSQL row-level security; only the role `admin` may write the dictionary tables |
| 11 | EXT-STUDIO | Supabase Studio, the admin tool of the dictionary |
| 12 | SP-nn | Shared port nn of `shared_ports.md`, with a frozen signature |
| 13 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 14 | Single-flight | At most one sync check runs at a time; a request that arrives meanwhile returns `Skipped(IN_PROGRESS)` |
| 15 | TPBVSK | Thực phẩm bảo vệ sức khỏe (health supplement); its mandatory phrase is part of the baseline |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-DICT-001, FR-DICT-002, FR-ADM-001, NFR-SEC-002, BR-001, BR-003) |
| 2 | LD_SWE1_DictionarySync_SRS.md | 0.2 | SWE.1 requirements of this function: 5 usecases, 29 scenarios |
| 3 | DictionarySync_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as QA SWE.1 A-F12-nnn |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | DictionarySync_QA_Log.md | - | SWE.2 assumptions (A-F12-nnn) and open questions of this SAD |
| 7 | DICTIONARY_RULES.md | - | Rules of the dictionary: draft, reviewed, published; citations; tiers; checklist R1..R12 |
| 8 | Supabase documentation: Edge Functions, Row Level Security, Postgres functions | - | Server side of the contract (not verified in this SAD, A-F12-137) |
| 9 | Android Developers: WorkManager, Room, DataStore | - | Background work, transaction, preferences |
| 10 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, StateFlow, main-safe suspend functions |

## 1.5 Overview
Section 2 describes the static architecture: 7 MAIN components of the client, the related platform, backend and external components, the relationships and the interfaces with their data types. Section 3 describes the dynamic architecture: the initialization of the sync, one matrix and one T-SEQ for each of the 29 scenarios, the modes, the concurrency model and the resource usage. Decisions are recorded in `DictionarySync_QA_Log.md` as A-F12-101 and following (A-F12-201 and following for the 2026-12-21 fixes).

# 2 Static Architecture

## 2.1 Component Model

#### Component Model: CM-DictionarySync-01 — Dictionary sync, local dictionary and server-side dictionary maintenance

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-PRELIVEVM | PreLiveViewModel | Presentation | Hilt ViewModel | Hiển thị phiên bản từ điển trong checklist của S08 (F10) | CMP-DICT |
| CMP-UI-ONBVM | OnboardingViewModel | Presentation | Hilt ViewModel | Lấy danh sách ngành của S01 từ từ điển (F01) | CMP-DICT |
| CMP-UI-ACC-DATAVM | MyDataViewModel | Presentation | Hilt ViewModel | Đọc dung lượng bộ nhớ đệm từ điển cho màn Dung lượng (F01) | CMP-DICT |
| CMP-UI-SES-RULES | SessionRulesLoader | Domain | Kotlin use case (pure) | Đọc snapshot (kèm version) để tính luật hiệu lực và ghim dict_version vào bản ghi phiên (F02) | CMP-DICT |
| CMP-UI-SES-SESEDIT | SessionEditor | Domain | Kotlin use case (pure) | Lấy danh sách ngành của S04 từ từ điển (F02) | CMP-DICT |
| CMP-UI-SES-PRDEDIT | ProductEditor | Domain | Kotlin use case (pure) | Lấy danh sách ngành của S05 từ từ điển (F02) | CMP-DICT |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | Domain | Kotlin component (holds the rule index of the open session) | Đọc snapshot và activeVersion để dựng chỉ mục luật của phiên đang mở (F04) | CMP-DICT |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin service | Tra mục từ điển theo entryId để giải thích và gợi ý thay thế (F04) | CMP-DICT |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Kotlin engine (pure) | Đọc snapshot một lần khi arm (F08) | CMP-DICT |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin engine | Đọc snapshot để lấy câu bắt buộc (F09) | CMP-DICT |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine (writes LiveStateWriter, A-SP-48) | Ghim activeVersion vào lần chạy lúc bắt đầu (F10) | CMP-DICT |
| CMP-DICT | DictionaryStore | Data | Repository (Room) | Giữ từ điển cục bộ, phát activeVersion và snapshot, báo đã nạp xong, liệt kê ngành và dung lượng, nạp bản nền, áp delta đã xác minh trong một giao dịch | CMP-DICT-DCS-DAO, PLT-ASSETS, CMP-CORE-DISP |
| CMP-DICT-DCS-DAO | DictDao | Data | Room DAO | Đọc và ghi các bảng dict_banned_terms, dict_mandatory_phrases, dict_meta | — |
| CMP-DICT-DCS-VERIFY | DictionaryVerifier | Data | Kotlin component (pure) | Dựng lại bản đích từ delta, tính SHA-256 chuẩn tắc và so với checksum nhận được | — |
| CMP-SYNC-DICT | DictionarySyncManager | Data | Sync manager | Điều phối kiểm tra đồng bộ: cổng LIVE, mạng, mốc 24 giờ, tải delta, xác minh, áp dụng, gia hạn chuỗi 24 giờ | CMP-DICT-DCS-VERIFY, CMP-SYNC-DCS-CLIENT, CMP-DICT, CMP-SYNC-DCS-STATE, CMP-CORE-ACC-TECHLOG, CMP-CORE-ACT, CMP-CORE-NET, CMP-CORE-TIME, CMP-CORE-DISP, PLT-WORKMGR |
| CMP-SYNC-DCS-CLIENT | DictDeltaClient | Data | HTTPS client (Supabase Edge Function) | Gọi dict-delta với sinceVersion, không kèm JWT người dùng, đổi lỗi mạng thành DictSyncError | CMP-EF-DICT, CMP-CORE-DISP |
| CMP-SYNC-DCS-STATE | DictSyncStateStore | Data | Preferences DataStore wrapper | Lưu thời điểm bắt đầu lần kiểm tra gần nhất và cờ chờ (pending) trong tệp riêng của app | PLT-DATASTORE |
| CMP-SYNC-DCS-WORKER | DictSyncWorker | Data | CoroutineWorker adapter | Điểm vào của WorkManager mỗi 24 giờ, gọi sync(TIMER_24H) | CMP-SYNC-DICT |
| CMP-CORE-NET | NetworkMonitor | Data | Adapter (PLT-CONN) | Cho biết thiết bị có mạng hay không | — |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) | Giữ nhật ký kỹ thuật 30 ngày (F01); nhận sự kiện CHECKSUM_MISMATCH và APPLY_FAILED của đồng bộ | — |
| CMP-CORE-ACT | LiveActivityGate | Core | Kotlin interface (isLive flow) implemented by LiveStateHolder (A-SP-48) | Cho biết phiên đang LIVE (LIVE, PAUSED_*, FALLBACK) để hoãn hoặc hủy đồng bộ | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cung cấp giờ hiện tại | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cung cấp các dispatcher main, io, default | — |
| PLT-WORKMGR | WorkManager | Platform | Library API | Lập lịch kiểm tra 24 giờ, chạy nền theo ràng buộc mạng | CMP-SYNC-DCS-WORKER |
| PLT-DATASTORE | DataStore | Platform | Library API | Lưu cặp khóa-giá trị trong tệp riêng của app | — |
| PLT-ASSETS | AssetManager | Platform | Android framework API | Đọc tệp từ điển nền trong APK | — |
| CMP-EF-DICT | dict-delta | Backend | Supabase Edge Function | Trả delta mục published, version mới nhất và checksum cho người gọi ẩn danh | CMP-EF-DCS-DB |
| CMP-EF-DCS-DB | DictServerDb | Backend | Postgres tables, RLS and triggers | Lưu banned_terms, mandatory_phrases, dict_versions, dict_review_records; RLS chỉ admin ghi | — |
| CMP-EF-DCS-REVIEW | DictReviewFunction | Backend | Postgres function (RPC) | Chạy checklist R1 đến R12 và ghi kết quả duyệt | CMP-EF-DCS-DB |
| CMP-EF-DCS-PUBLISH | DictPublishFunction | Backend | Postgres function (RPC) | Phát hành toàn bộ mục reviewed thành version mới, tính checksum và changelog | CMP-EF-DCS-DB |
| EXT-STUDIO | SupabaseStudio | External | External System | Giao diện quản trị Supabase: nhập, sửa, xóa mục nháp và gọi hàm duyệt, phát hành | CMP-EF-DCS-DB, CMP-EF-DCS-REVIEW, CMP-EF-DCS-PUBLISH |

#### Component Relationships: CM-DictionarySync-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync | sync | Gọi sync(TIMER_24H) khi WorkManager chạy |
| R-02 | WorkManager | DictSyncWorker | DictSyncWorker.doWork | async | WorkManager chạy worker khi đến hạn 24 giờ |
| R-03 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork | sync | Đặt chuỗi 24 giờ (REPLACE sau khi kiểm tra xong ở TIMER_24H, REPLACE ở đầu kiểm tra ở APP_START và POST_LIVE, KEEP ở INIT) |
| R-04 | LiveActivityGate | DictionarySyncManager | LiveActivityGate.isLive | event | StateFlow cờ LIVE (do LiveStateHolder cài) để hoãn hoặc hủy đồng bộ |
| R-05 | NetworkMonitor | DictionarySyncManager | NetworkMonitor.isOnline | sync | Đọc trạng thái mạng trước khi gọi |
| R-06 | DictionarySyncManager | TimeSource | TimeSource.nowMs | sync | Đọc giờ để kiểm tra mốc 24 giờ |
| R-07 | DictionarySyncManager | AppDispatchers | AppDispatchers.default | sync | Chọn dispatcher Default cho phép băm |
| R-08 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta | sync | Tải delta từ dict-delta |
| R-09 | DictionarySyncManager | DictionaryVerifier | DictionaryVerifier.verify | sync | Xác minh checksum trước khi áp dụng |
| R-10 | DictionarySyncManager | DictionaryStore | DictionaryStore.applyDelta | sync | Đọc nội dung hiện tại, chờ kho nạp xong và áp delta đã xác minh |
| R-11 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted | sync | Ghi mốc bắt đầu và cờ chờ |
| R-12 | DictionarySyncManager | TechLogStore | TechLogStore.append | sync | Ghi nhật ký kỹ thuật khi checksum lệch hoặc ghi lỗi (A-SP-32) |
| R-13 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke | sync | Gọi Edge Function ẩn danh bằng khóa công khai |
| R-14 | DictDeltaClient | AppDispatchers | AppDispatchers.io | sync | Chạy HTTPS trên IO |
| R-15 | DictionaryStore | DictDao | DictDao.applyDelta | sync | Đọc và ghi bảng từ điển |
| R-16 | DictionaryStore | AssetManager | AssetManager.open | sync | Đọc từ điển nền trong APK |
| R-17 | DictionaryStore | AppDispatchers | AppDispatchers.io | sync | Chạy Room trên IO |
| R-18 | DictSyncStateStore | DataStore | DataStore.updateData | sync | Ghi mốc kiểm tra và cờ chờ |
| R-19 | DictionaryStore | PreLiveViewModel | DictionaryStore.activeVersion | event | StateFlow phiên bản đang hiệu lực |
| R-20 | DictionaryStore | LiveEngine | DictionaryStore.activeVersion | event | StateFlow phiên bản đang hiệu lực, ghim vào lần chạy |
| R-21 | DictionaryStore | RuleIndexHolder | DictionaryStore.activeVersion | event | StateFlow phiên bản đang hiệu lực, phát hiện bản mới |
| R-22 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot kèm version khi tạo hoặc lưu phiên |
| R-23 | RuleIndexHolder | DictionaryStore | DictionaryStore.snapshot | sync | Nạp snapshot để dựng chỉ mục luật |
| R-24 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot một lần khi arm |
| R-25 | DirectorClock | DictionaryStore | DictionaryStore.snapshot | sync | Đọc snapshot để lấy câu bắt buộc |
| R-26 | PreCheckService | DictionaryStore | DictionaryStore.entry | sync | Tra mục theo entryId |
| R-27 | SupabaseStudio | DictServerDb | DictServerDb.insertEntry | sync | Admin nhập, sửa, xóa mục nháp |
| R-28 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke | sync | Admin gọi hàm duyệt |
| R-29 | SupabaseStudio | DictPublishFunction | DictPublishFunction.invoke | sync | Admin gọi hàm phát hành |
| R-30 | DictReviewFunction | DictServerDb | DictServerDb.saveReview | sync | Đọc mục, tìm trùng và ghi kết quả duyệt |
| R-31 | DictPublishFunction | DictServerDb | DictServerDb.commitRelease | sync | Dựng nội dung hiệu lực và ghi version mới |
| R-32 | dict-delta | DictServerDb | DictServerDb.readDelta | sync | Đọc mục published sau sinceVersion |
| R-33 | OnboardingViewModel | DictionaryStore | DictionaryStore.categories | sync | Danh sách ngành của S01 |
| R-34 | SessionEditor | DictionaryStore | DictionaryStore.categories | sync | Danh sách ngành của S04 |
| R-35 | ProductEditor | DictionaryStore | DictionaryStore.categories | sync | Danh sách ngành của S05 |
| R-36 | MyDataViewModel | DictionaryStore | DictionaryStore.cacheSizeBytes | sync | Dung lượng từ điển cho màn Dung lượng |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 DictionaryStore

| Item | Value |
| --- | --- |
| Component ID | CMP-DICT |
| Layer | Data |
| Type | Repository (Room) |
| Package | app.livedirector.dict |

**Description:** Owner of the local dictionary (SP-07, SP-26). It keeps the active dict_version as a StateFlow (value 0 until the first load ended), serves the snapshot (type `DictionarySnapshot` of SP-07, which carries its `version`) and single entries to the rules consumers, tells when the first load ended (`awaitLoaded`, A-F12-207), lists the industry categories and the cache size for the screens of F01 and F02 (A-SP-41), seeds the bundled baseline when the database is empty and applies a verified delta in one transaction. Every banned term it serves is a `RuleEntry` with `rationale` and `sourceRef` filled from the published row (A-F12-139).

**Responsibilities:**
- Serve `snapshot`, `activeVersion`, `entry`, `categories`, `cacheSizeBytes` and `awaitLoaded` (a snapshot is cached in memory and rebuilt after an apply; `categories` reads it without I/O)
- Seed the bundled baseline dictionary (version 1) from the APK asset when the tables are empty
- Apply a `VerifiedDelta` in one Room transaction, then replace the snapshot cache and only afterwards publish the new `activeVersion`, so a reader that sees the new version always reads the new snapshot (A-F12-213); keep the old rows when the apply fails
- Readiness (A-F12-207): `awaitLoaded()` returns when the first load attempt (read or seed) ended, successfully or not; `snapshot()` and `entry()` wait for it; `categories()` returns an empty list before it, so a caller that needs the list awaits first; `activeVersion` = 0 means "no dictionary loaded" and a reader treats it as "index not ready" (never as an empty clean dictionary)

**Required Permissions:** N/A

---

#### 2.2.1.2 DictDao

| Item | Value |
| --- | --- |
| Component ID | CMP-DICT-DCS-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.dict |

**Description:** Room DAO of the local dictionary. It reads the two dictionary tables and the single-row version table and writes a delta in one `@Transaction`. It has no log table: the technical log of the sync goes to `TechLogStore` (A-F12-204).

**Responsibilities:**
- Read banned terms, mandatory phrases and the version row
- Write version row and rows of one delta in one transaction (upsert; removed rows keep `version_removed`)

**Required Permissions:** N/A

---

#### 2.2.1.3 DictionaryVerifier

| Item | Value |
| --- | --- |
| Component ID | CMP-DICT-DCS-VERIFY |
| Layer | Data |
| Type | Kotlin component (pure) |
| Package | app.livedirector.dict.verify |

**Description:** Pure Kotlin helper of module `dict-store` (no Android API); its only caller is `DictionarySyncManager`, so it sits in layer Data and the call is Data to Data (A-F12-208). It rebuilds the target dictionary from the current content and the delta, serializes it in the canonical form and compares its SHA-256 with the checksum received. It never writes anything.

**Responsibilities:**
- Merge the delta into the current rows and compute the effective content of the target version
- Compute the canonical SHA-256 (64 lowercase hex) with the JDK `MessageDigest`
- Return a `VerifiedDelta` only when the checksum is equal; otherwise return the error `ChecksumMismatch`

**Required Permissions:** N/A

---

#### 2.2.1.4 DictionarySyncManager

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-DICT |
| Layer | Data |
| Type | Sync manager |
| Package | app.livedirector.sync.dict |

**Description:** Owner of the sync check (SP-07). It decides whether a check may run (not live, online, due), runs it as one single-flight job on its own scope (not in the coroutine of the worker: `sync` launches the job and awaits it, so stopping the worker never cancels a running check; only entering LIVE cancels it, A-F12-201), keeps the pending marker for checks skipped while live and runs exactly one catch-up check after the session ends. It renews the 24-hour chain (see responsibilities) and writes the technical log through `TechLogStore.append("dictsync", "<EVENT> v<dictVersion>")` (A-F12-204).

**Responsibilities:**
- Gate each check: LIVE flag, network, 24-hour due time and throttle; skip silently with an outcome
- Run fetch, verify and apply in order and map every failure to `DictSyncError` without any user message
- Collect `isLive` (the gate `LiveActivityGate`, provider `LiveStateHolder`, A-SP-48) and the pending state: abort an in-flight job on LIVE, run one catch-up check after the session ends; clear the pending marker only after the live and network gates passed
- Renew the 24-hour chain (A-F12-201): for `APP_START` and `POST_LIVE` with REPLACE at the start of the check (the caller is on the manager scope); for `TIMER_24H` with REPLACE as the last act of the check, after the outcome is known, so the REPLACE only replaces the worker that is finishing; a `TIMER_24H` call that ends at the gate (LIVE, offline, not due) also renews the chain with a delay of 24 hours from now and keeps the pending marker; `Skipped(IN_PROGRESS)` does not (the running check renews it)
- Start: `start()` returns at once and runs the start-up on the application scope (IO): `initialize()` first, then the collectors, then the KEEP of the chain (A-F12-207)

**Required Permissions:** N/A

---

#### 2.2.1.5 DictDeltaClient

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-DCS-CLIENT |
| Layer | Data |
| Type | HTTPS client (Supabase Edge Function) |
| Package | app.livedirector.sync.dict |

**Description:** HTTPS client of the Edge Function `dict-delta`. It sends the local version and the public project key only (no user token) and returns the parsed response or a typed error.

**Responsibilities:**
- Build the request `{schemaVersion, sinceVersion}` and send it on the IO dispatcher
- Parse the response and reject a malformed body
- Map no connection, timeout, HTTP 401, 429 and 5xx to `DictSyncError` (no retry)

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android (normal) | Send one HTTPS request to the Edge Function dict-delta |

---

#### 2.2.1.6 DictSyncStateStore

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-DCS-STATE |
| Layer | Data |
| Type | Preferences DataStore wrapper |
| Package | app.livedirector.sync.dict |

**Description:** Small persistent state of the sync: the start time of the last check and the pending marker. It lives in a Preferences DataStore file in the private storage of the app.

**Responsibilities:**
- Persist and expose `DictSyncState(lastCheckStartMs, pending)` as a Flow
- Write the start time of a check before the request is sent
- Set and clear the pending marker

**Required Permissions:** N/A

---

#### 2.2.1.7 DictSyncWorker

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-DCS-WORKER |
| Layer | Data |
| Type | CoroutineWorker adapter |
| Package | app.livedirector.sync.dict |

**Description:** Thin `CoroutineWorker` adapter. WorkManager starts it 24 hours after the start of the previous check; it calls `sync(TIMER_24H)` and always reports success because a failed check is silent and is not retried before the next trigger. The manager renews the chain; the worker never calls WorkManager itself.

**Responsibilities:**
- Receive the WorkManager callback and call `DictionarySyncManager.sync(TIMER_24H)`
- Return success for every outcome (no WorkManager retry)

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in DictionarySync function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | PreLiveViewModel | CMP-UI-PRELIVEVM | Presentation | Reads `activeVersion` to show the dictionary version in the checklist of S08 (F10 owns the screen); consumer of SP-07 | LD_DictSync_UC_002: show the version used by the session |
| 2 | LiveEngine | CMP-LIVE-ENGINE | Domain | Reads `activeVersion` once at the start of a run and stores it with the run through `CheckpointStore.markStarted` (F10); it only writes the live state through `LiveStateWriter` and is not injected into DictionarySync (A-SP-48) | LD_DictSync_UC_002: show the version used by the run |
| 3 | LiveActivityGate | CMP-CORE-ACT | Core | Gives `isLive` (true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK) that DictionarySyncManager collects; the provider is `LiveStateHolder` (CMP-CORE-LSH), written only by LiveEngine through `LiveStateWriter` (A-SP-48, A-F12-214); RECOVERABLE is not live (A-F12-206) | LD_DictSync_UC_002: skip, abort and resume the check<br>LD_DictSync_UC_001: allow the check outside live |
| 4 | SessionRulesLoader | CMP-UI-SES-RULES | Domain | Reads `snapshot` (it carries `version`) when a session is created or saved and pins that version on the session record; it never calls `sync` (A-F12-203; F02 owns the use case) | LD_DictSync_UC_002: record the version of a new session |
| 5 | SessionEditor | CMP-UI-SES-SESEDIT | Domain | Reads `DictionaryStore.categories()` for the industry list of S04 (F02); consumer of SP-26 that appears in no sequence of this SAD | LD_DictSync_UC_001: keep the categories of the active version |
| 6 | ProductEditor | CMP-UI-SES-PRDEDIT | Domain | Reads `DictionaryStore.categories()` for the industry list of S05 (F02); consumer of SP-26 that appears in no sequence of this SAD | LD_DictSync_UC_001: keep the categories of the active version |
| 7 | RuleIndexHolder | CMP-LIVE-PRE-IDX | Domain | Collects `activeVersion` to detect a new version and reads `snapshot` to build the rule index of the open session (F04, A-SP-12); the index of a running session is not rebuilt in LIVE because no version is applied then | LD_DictSync_UC_002: keep the rules of the running session |
| 8 | PreCheckService | CMP-LIVE-PRE | Domain | Looks up one entry by `entryId` for the explanation and the suggested replacement (F04); the only consumer of `entry` (A-SP-49) | LD_DictSync_UC_001: keep removed rows |
| 9 | GuardianEngine | CMP-LIVE-GUARD | Domain | Reads `snapshot` once when it arms and keeps it for the whole run (F08); a new version cannot be applied while the run is live, so the snapshot never changes under it | LD_DictSync_UC_002: keep the rules of the running session |
| 10 | DirectorClock | CMP-LIVE-CLOCK | Domain | Reads `snapshot` for the mandatory phrases of the session (F09); same rule as GuardianEngine | LD_DictSync_UC_002: keep the rules of the running session |
| 11 | TechLogStore | CMP-CORE-ACC-TECHLOG | Data | Technical log kept 30 days (F01); receives `append("dictsync", "CHECKSUM_MISMATCH v14")` and `"APPLY_FAILED v14"` (event and version only, no dictionary content, A-SP-32, A-F12-204) | LD_DictSync_UC_001: log a rejected delta and a failed apply |
| 12 | NetworkMonitor | CMP-CORE-NET | Data | Gives the online flag; DictionarySyncManager sends no request when it is false | LD_DictSync_UC_001: offline start and failed request |
| 13 | TimeSource | CMP-CORE-TIME | Core | Gives `nowMs` for the 24-hour due check and the start time of a check | LD_DictSync_UC_001: 24-hour check<br>LD_DictSync_UC_002: pending check |
| 14 | AppDispatchers | CMP-CORE-DISP | Core | Gives IO for Room and HTTP work and Default for the checksum calculation | LD_DictSync_UC_001: all sync scenarios |
| 15 | WorkManager | PLT-WORKMGR | Platform | Runs the 24-hour check as a unique one-time work with a connected-network constraint; the chain is renewed by the manager (A-F12-201) | LD_DictSync_UC_001: start a check after 24 hours |
| 16 | DataStore | PLT-DATASTORE | Platform | Stores the check start time and the pending marker in a private file | LD_DictSync_UC_001: store the next 24-hour period<br>LD_DictSync_UC_002: pending marker |
| 17 | AssetManager | PLT-ASSETS | Platform | Opens `dictionary_baseline.json` in the APK assets for the first launch | LD_DictSync_UC_001: use the bundled baseline |
| 18 | dict-delta | CMP-EF-DICT | Backend | Edge Function that returns the published delta, the latest version and its checksum to an anonymous caller (EF-CONTRACT A-SP-07) | LD_DictSync_UC_001: all sync scenarios<br>LD_DictAdmin_UC_003: show that published rows are served |
| 19 | DictServerDb | CMP-EF-DCS-DB | Backend | Postgres tables, RLS policies and immutability triggers of the dictionary | LD_DictAdmin_UC_001: draft rows and RLS<br>LD_DictAdmin_UC_002: review records<br>LD_DictAdmin_UC_003: release |
| 20 | DictReviewFunction | CMP-EF-DCS-REVIEW | Backend | Postgres function that runs the checklist R1 to R12 on one entry and saves the result | LD_DictAdmin_UC_002: review an entry |
| 21 | DictPublishFunction | CMP-EF-DCS-PUBLISH | Backend | Postgres function that publishes all reviewed entries as one new version, all or nothing | LD_DictAdmin_UC_003: publish and revise versions |
| 22 | SupabaseStudio | EXT-STUDIO | External | The admin tool of the dictionary: table editor for drafts and SQL runner for the review and publish functions; no admin screen exists in the APK | LD_DictAdmin_UC_001: maintain drafts<br>LD_DictAdmin_UC_002: review<br>LD_DictAdmin_UC_003: publish |
| 23 | OnboardingViewModel | CMP-UI-ONBVM | Presentation | Reads `DictionaryStore.categories()` for the industry choice of S01 (F01 owns the screen); consumer of SP-26 that appears in no sequence of this SAD | LD_DictSync_UC_001: keep the categories of the active version |
| 24 | MyDataViewModel | CMP-UI-ACC-DATAVM | Presentation | Reads `DictionaryStore.cacheSizeBytes()` for the storage screen of F01; it sits in module `ui` because `core` never calls `dict-store` (A-SP-26, A-F12-138); consumer of SP-26 that appears in no sequence of this SAD | LD_DictSync_UC_001: report the size of the local dictionary |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | DictSyncWorker | DictionarySyncManager | Service Dependency | Worker adapter starts the 24-hour check | Data to Data |
| 2 | WorkManager | DictSyncWorker | Platform Callback | WorkManager starts the worker when the delay has elapsed | Platform to Data (ANDROID) |
| 3 | DictionarySyncManager | WorkManager | Platform Dependency | Manager schedules the next check (unique work; REPLACE at the start for APP_START and POST_LIVE, at the end for TIMER_24H, KEEP at INIT) | Data to Platform |
| 4 | LiveActivityGate | DictionarySyncManager | Flow Subscription | Manager collects the live flag to defer, abort and resume (provider LiveStateHolder, A-SP-48) | Core to Data (Flow, A-SP-02) |
| 5 | NetworkMonitor | DictionarySyncManager | Service Dependency | Manager skips the request when offline | Core service (SP-18) |
| 6 | DictionarySyncManager | TimeSource | Service Dependency | Manager stamps the start of a check | Data to Core |
| 7 | DictionarySyncManager | AppDispatchers | Service Dependency | Manager runs the verifier on Default | Data to Core |
| 8 | DictionarySyncManager | DictDeltaClient | Service Dependency | Manager requests the delta of the local version | Data to Data |
| 9 | DictionarySyncManager | DictionaryVerifier | Service Dependency | Manager verifies the rebuilt dictionary with the pure helper (A-F12-208) | Data to Data |
| 10 | DictionarySyncManager | DictionaryStore | Repository Dependency | Manager waits for the load, reads the content and applies the verified delta (A-F12-114) | Data to Data (module sync to dict-store) |
| 11 | DictionarySyncManager | DictSyncStateStore | Repository Dependency | Manager keeps the check start time and the pending marker | Data to Data |
| 12 | DictionarySyncManager | TechLogStore | Service Dependency | Manager logs technical failures (A-SP-32) | Data to Data (module sync to core) |
| 13 | DictDeltaClient | dict-delta | Backend Dependency | Client calls the Edge Function without a user token | Data to Backend (EF-CONTRACT) |
| 14 | DictDeltaClient | AppDispatchers | Service Dependency | Client moves the request to the IO dispatcher | Data to Core |
| 15 | DictionaryStore | DictDao | Persistence Dependency | Store reads rows and writes one transaction | Data to Data |
| 16 | DictionaryStore | AssetManager | Platform Dependency | Store seeds the baseline on first launch | Data to Platform (ANDROID) |
| 17 | DictionaryStore | AppDispatchers | Service Dependency | Store moves Room work to IO | Data to Core |
| 18 | DictSyncStateStore | DataStore | Platform Dependency | State store persists two preferences | Data to Platform (ANDROID) |
| 19 | DictionaryStore | PreLiveViewModel | Flow Subscription | PreLiveViewModel shows the version in the checklist (SP-07) | Data to Presentation |
| 20 | DictionaryStore | LiveEngine | Flow Subscription | LiveEngine reads the version to store it with the run (SP-07) | Data to Domain (Flow) |
| 21 | DictionaryStore | RuleIndexHolder | Flow Subscription | RuleIndexHolder detects a new version (SP-07) | Data to Domain (Flow) |
| 22 | SessionRulesLoader | DictionaryStore | Repository Dependency | SessionRulesLoader reads the snapshot with its version (SP-07) | Domain to Data |
| 23 | RuleIndexHolder | DictionaryStore | Repository Dependency | RuleIndexHolder loads the snapshot (SP-07) | Domain to Data |
| 24 | GuardianEngine | DictionaryStore | Repository Dependency | GuardianEngine reads the snapshot when it arms (SP-07) | Domain to Data |
| 25 | DirectorClock | DictionaryStore | Repository Dependency | DirectorClock reads the mandatory phrases from the snapshot (SP-07) | Domain to Data |
| 26 | PreCheckService | DictionaryStore | Repository Dependency | PreCheckService looks up an entry by id (SP-07) | Domain to Data |
| 27 | SupabaseStudio | DictServerDb | Backend Dependency | Admin edits draft rows under RLS | External to Backend |
| 28 | SupabaseStudio | DictReviewFunction | Backend Dependency | Admin runs the review checklist | External to Backend (EF-CONTRACT) |
| 29 | SupabaseStudio | DictPublishFunction | Backend Dependency | Admin publishes a release | External to Backend (EF-CONTRACT) |
| 30 | DictReviewFunction | DictServerDb | Backend Dependency | Review function reads and writes the review result | Backend to Backend |
| 31 | DictPublishFunction | DictServerDb | Backend Dependency | Publish function commits one release | Backend to Backend |
| 32 | dict-delta | DictServerDb | Backend Dependency | Edge Function reads only published rows | Backend to Backend |
| 33 | OnboardingViewModel | DictionaryStore | Repository Dependency | OnboardingViewModel lists the industries of the active version (SP-26, A-SP-41) | Presentation to Data |
| 34 | SessionEditor | DictionaryStore | Repository Dependency | SessionEditor lists the industries for S04 (SP-26, A-SP-41) | Domain to Data |
| 35 | ProductEditor | DictionaryStore | Repository Dependency | ProductEditor lists the industries for S05 (SP-26, A-SP-41) | Domain to Data |
| 36 | MyDataViewModel | DictionaryStore | Repository Dependency | MyDataViewModel reads the size of the local dictionary (SP-26, A-SP-41) | Presentation (module ui) to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | SessionRulesLoader, RuleIndexHolder, TemplateFramePlanner, RepeatMilestoneService, GuardianEngine, DirectorClock | Give the effective dictionary (rows, allowlist, mandatory phrases) of the active version, with its `version`; waits for the first load; every `RuleEntry` carries `rationale` and `sourceRef`, every `MandatoryRule` carries `platform` (A-SP-41, A-F12-202) | DESIGNED A-SP-07 |
| 2 | app.livedirector.dict | `DictionaryStore.activeVersion(): StateFlow<Int>` | DictionaryStore | PreLiveViewModel, LiveEngine, RuleIndexHolder, DictionarySyncManager | Publish the active dict_version (0 until the first load ended); emits again after an apply, only after the snapshot cache holds the new version (A-F12-213) | DESIGNED A-SP-07 |
| 3 | app.livedirector.dict | `suspend DictionaryStore.entry(entryId: String): RuleEntry?` | DictionaryStore | PreCheckService | Look up one entry by id, including an entry with `version_removed` | DESIGNED A-SP-07 |
| 4 | app.livedirector.sync.dict | `suspend DictionarySyncManager.sync(trigger: DictSyncTrigger): Result<DictSyncOutcome>` | DictionarySyncManager | DictSyncWorker, System | Run one sync check for a trigger (APP_START, TIMER_24H, POST_LIVE; MANUAL has no caller); failures come back as `Result.failure(DictSyncError)` and are never shown | DESIGNED A-SP-07 |
| 5 | supabase/functions/dict-delta | `DictDeltaFunction.invoke(request: DictDeltaRequest): Result<DictDeltaResponse>` | dict-delta | DictDeltaClient | Edge Function `POST /functions/v1/dict-delta`: published delta, latest version, checksum; anonymous read (section 2.4.1) | EF-CONTRACT A-SP-07 |
| 6 | app.livedirector.core.gate | `LiveActivityGate.isLive(): StateFlow<Boolean>` | LiveActivityGate | DictionarySyncManager | Collect the live flag to skip, abort and resume the check; the implementation is `LiveStateHolder`, written only by LiveEngine through `LiveStateWriter` (A-SP-48, A-F12-214) | DESIGNED A-SP-02 |
| 7 | app.livedirector.core.net | `NetworkMonitor.isOnline(): StateFlow<Boolean>` | NetworkMonitor | DictionarySyncManager | Skip the request when the device is offline | DESIGNED A-SP-18 |
| 8 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | DictionarySyncManager | Read the current time for the due check and the check start | DESIGNED A-SP-18 |
| 9 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | DictionaryStore, DictDeltaClient | Dispatcher for Room and HTTP work | DESIGNED A-SP-18 |
| 10 | app.livedirector.core.dispatch | `AppDispatchers.default(): CoroutineDispatcher` | AppDispatchers | DictionarySyncManager | Dispatcher for the checksum calculation | DESIGNED A-SP-18 |
| 11 | app.livedirector.dict | `suspend DictionaryStore.initialize(): Result<Int>` | DictionaryStore | DictionarySyncManager | Seed the bundled baseline when the tables are empty; return the active version (runs inside the start-up of `start()`) | DESIGNED A-F12-101 |
| 12 | app.livedirector.dict | `suspend DictionaryStore.content(): DictContent` | DictionaryStore | DictionarySyncManager | Read the complete local dictionary including removed rows, for the verifier | DESIGNED A-F12-101 |
| 13 | app.livedirector.dict | `suspend DictionaryStore.applyDelta(delta: VerifiedDelta): Result<Int>` | DictionaryStore | DictionarySyncManager | Apply a verified delta in one transaction; return the new active version | DESIGNED A-F12-101 |
| 14 | app.livedirector.dict | `suspend DictionaryStore.awaitLoaded(): Unit` | DictionaryStore | DictionarySyncManager | Return when the first load attempt (read or seed) ended, successfully or not; `snapshot()` and `entry()` wait for the same signal; the manager calls it before it reads `activeVersion` at a cold start (A-F12-207, A-SP-51) | DESIGNED A-F12-207 |
| 15 | app.livedirector.dict | `suspend DictDao.meta(): DictMetaEntity?` | DictDao | DictionaryStore | Read the single version row (version, checksum, applied time) | DESIGNED A-F12-102 |
| 16 | app.livedirector.dict | `suspend DictDao.bannedTerms(): List<BannedTermEntity>` | DictDao | DictionaryStore | Read all banned-term rows including removed rows | DESIGNED A-F12-102 |
| 17 | app.livedirector.dict | `suspend DictDao.mandatoryPhrases(): List<MandatoryPhraseEntity>` | DictDao | DictionaryStore | Read all mandatory-phrase rows including removed rows | DESIGNED A-F12-102 |
| 18 | app.livedirector.dict | `suspend DictDao.entryById(entryId: String): BannedTermEntity?` | DictDao | DictionaryStore | Read one banned-term row by id | DESIGNED A-F12-102 |
| 19 | app.livedirector.dict | `suspend DictDao.applyDelta(meta: DictMetaEntity, banned: List<BannedTermEntity>, mandatory: List<MandatoryPhraseEntity>): Unit` | DictDao | DictionaryStore | `@Transaction`: upsert the rows and the version row, all or nothing | DESIGNED A-F12-102 |
| 20 | app.livedirector.dict.verify | `DictionaryVerifier.verify(current: DictContent, delta: DictDeltaPayload, targetVersion: Int, expectedChecksum: String): Result<VerifiedDelta>` | DictionaryVerifier | DictionarySyncManager | Rebuild the target version, compute the canonical SHA-256 and compare; pure and CPU-bound | DESIGNED A-F12-103 |
| 21 | app.livedirector.sync.dict | `suspend DictDeltaClient.fetchDelta(sinceVersion: Int): Result<DictDeltaResponse>` | DictDeltaClient | DictionarySyncManager | Request the delta of the local version; typed error when the request fails | DESIGNED A-F12-104 |
| 22 | app.livedirector.sync.dict | `DictSyncStateStore.state(): Flow<DictSyncState>` | DictSyncStateStore | DictionarySyncManager | Stream the last check start time and the pending marker | DESIGNED A-F12-105 |
| 23 | app.livedirector.sync.dict | `suspend DictSyncStateStore.markCheckStarted(startMs: Long): Unit` | DictSyncStateStore | DictionarySyncManager | Store the start time of a check as the start of the next 24-hour period | DESIGNED A-F12-105 |
| 24 | app.livedirector.sync.dict | `suspend DictSyncStateStore.setPending(pending: Boolean): Unit` | DictSyncStateStore | DictionarySyncManager | Set or clear the pending marker | DESIGNED A-F12-105 |
| 25 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | DictionarySyncManager | Write one technical log entry: source `dictsync`, message `<EVENT> v<dictVersion>` with EVENT = CHECKSUM_MISMATCH or APPLY_FAILED; event and version only, no dictionary content (A-F12-204) | DESIGNED A-SP-32 |
| 26 | app.livedirector.sync.dict | `DictionarySyncManager.start(): Unit` | DictionarySyncManager | System | Return at once; launch on the application scope (IO) the start-up: initialize the store, register the live and state collectors, schedule the 24-hour chain with KEEP (called once at app start, A-F12-207) | DESIGNED A-F12-107 |
| 27 | app.livedirector.sync.dict | `suspend DictSyncWorker.doWork(): ListenableWorker.Result` | DictSyncWorker | WorkManager | WorkManager entry point of the 24-hour check (CoroutineWorker) | ANDROID |
| 28 | androidx.work | `WorkManager.enqueueUniqueWork(uniqueWorkName: String, existingWorkPolicy: ExistingWorkPolicy, request: OneTimeWorkRequest): Operation` | WorkManager | DictionarySyncManager | Schedule the next check; REPLACE renews the 24-hour chain (at the start of an APP_START or POST_LIVE check, at the end of a TIMER_24H check, A-F12-201) | ANDROID |
| 29 | androidx.datastore | `suspend DataStore.updateData(transform: PreferencesTransform): Preferences` | DataStore | DictSyncStateStore | Write the preferences atomically; `PreferencesTransform` stands for the lambda `suspend (Preferences) -> Preferences` | ANDROID |
| 30 | androidx.datastore | `DataStore.data(): Flow<Preferences>` | DataStore | DictSyncStateStore | Stream the preferences (the real API is the property `data`, see A-F12-109) | ANDROID |
| 31 | android.content.res | `AssetManager.open(fileName: String): InputStream` | AssetManager | DictionaryStore | Open `dictionary_baseline.json` from the APK assets | ANDROID |
| 32 | supabase (Postgres) | `DictServerDb.latestVersion(): DictVersionRecord?` | DictServerDb | dict-delta, generate-script | Read the highest published version and its checksum | DESIGNED A-F12-111 |
| 33 | supabase (Postgres) | `DictServerDb.readDelta(sinceVersion: Int): DictDeltaPayload` | DictServerDb | dict-delta | Read the published rows added or removed after the version | DESIGNED A-F12-111 |
| 34 | supabase (Postgres) | `DictServerDb.insertEntry(entry: DictEntryDraft): Result<DictEntryRef>` | DictServerDb | SupabaseStudio | Insert a draft row; RLS and constraints reject a non-admin caller or an invalid row | DESIGNED A-F12-111 |
| 35 | supabase (Postgres) | `DictServerDb.deleteDraft(ref: DictEntryRef): Result<Unit>` | DictServerDb | SupabaseStudio | Delete a row that is still a draft or was rejected; a reviewed or published row is refused (A-F12-212) | DESIGNED A-F12-111 |
| 36 | supabase (Postgres) | `DictServerDb.reviseAsDraft(ref: DictEntryRef): Result<DictEntryRef>` | DictServerDb | SupabaseStudio | Copy a published row into a new draft that supersedes it | DESIGNED A-F12-111 |
| 37 | supabase (Postgres) | `DictServerDb.loadEntry(ref: DictEntryRef): DictEntryRecord?` | DictServerDb | DictReviewFunction | Read one entry with its citation and status | DESIGNED A-F12-111 |
| 38 | supabase (Postgres) | `DictServerDb.activeDuplicates(entry: DictEntryRecord): List<DictEntryRecord>` | DictServerDb | DictReviewFunction | Find published or reviewed rows with the same normalized phrase | DESIGNED A-F12-111 |
| 39 | supabase (Postgres) | `DictServerDb.saveReview(record: DictReviewRecord): Result<Unit>` | DictServerDb | DictReviewFunction | Write the review record and set the entry to reviewed or rejected | DESIGNED A-F12-111 |
| 40 | supabase (Postgres) | `DictServerDb.selectedEntries(refs: List<DictEntryRef>): List<DictEntryRecord>` | DictServerDb | DictPublishFunction | Read the entries the Admin selected for the release with their current status (any status; the publish function refuses a status other than reviewed, A-F12-209) | DESIGNED A-F12-111 |
| 41 | supabase (Postgres) | `DictServerDb.effectiveContent(version: Int): DictContent` | DictServerDb | DictPublishFunction, generate-script | Read the published content effective at a version | DESIGNED A-F12-111 |
| 42 | supabase (Postgres) | `DictServerDb.commitRelease(release: DictRelease): Result<DictVersionRecord>` | DictServerDb | DictPublishFunction | One transaction: publish the entries, set removals, write version, checksum and changelog (one remove line carries the reason and the citation) | DESIGNED A-F12-111 |
| 43 | supabase (Postgres) | `DictReviewFunction.invoke(request: DictReviewRequest): Result<DictReviewResult>` | DictReviewFunction | SupabaseStudio | Run the checklist R1 to R12 on one entry (admin role only) | EF-CONTRACT A-F12-112 |
| 44 | supabase (Postgres) | `DictPublishFunction.invoke(request: DictPublishRequest): Result<DictPublishResult>` | DictPublishFunction | SupabaseStudio | Publish the selected entries and the listed removals (with reason and citation) as one version (admin role only) | EF-CONTRACT A-F12-113 |
| 45 | app.livedirector.dict | `DictionaryStore.categories(): List<String>` | DictionaryStore | OnboardingViewModel, SessionEditor, ProductEditor | Give the industry categories of the active version (distinct `category` of the effective rows, without the value `all`, sorted); read from the in-memory snapshot, no I/O | DESIGNED A-SP-41 |
| 46 | app.livedirector.dict | `suspend DictionaryStore.cacheSizeBytes(): Long` | DictionaryStore | MyDataViewModel | Give the size in bytes of the local dictionary tables (UTF-8 length of the stored rows, removed rows included) for the storage screen; main-safe, reads on IO | DESIGNED A-SP-41 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| DictSyncTrigger | enum APP_START, TIMER_24H, POST_LIVE, MANUAL (MANUAL is reserved: no caller, no scenario; SESSION_SETUP was dropped, A-F12-203) | DictionarySyncManager, DictSyncWorker |
| DictSyncOutcome | sealed: Applied(fromVersion: Int, toVersion: Int), UpToDate(version: Int), Skipped(reason: SkipReason) | DictionarySyncManager |
| SkipReason | enum LIVE, NOT_DUE, THROTTLED (only for MANUAL: one check per 15 minutes), IN_PROGRESS | DictionarySyncManager |
| DictSyncError | sealed (Throwable): Offline, RequestFailed(httpStatus: Int?), ChecksumMismatch(version: Int), StorageFailed(version: Int), Aborted | DictionarySyncManager, DictDeltaClient, DictionaryVerifier, DictionaryStore |
| DictDeltaRequest | schemaVersion: Int (=1), sinceVersion: Int | DictDeltaClient, dict-delta |
| DictDeltaResponse | schemaVersion: Int, version: Int, checksumSha256: String? (64 lowercase hex; null when version = 0), delta: DictDeltaPayload | DictDeltaClient, dict-delta |
| DictDeltaPayload | bannedTerms: List<BannedTermRow>, mandatoryPhrases: List<MandatoryPhraseRow> | DictDeltaClient, DictionaryVerifier, DictServerDb |
| BannedTermRow | entryId: String, phrase: String, variants: List<String>, platform: String, category: String, severity: Int (1..3), replacement: String?, matchMode: String, sessionTypes: List<String>? (null = every session type), allowlist: List<String>, rationale: String, sourceRef: String, versionAdded: Int, versionRemoved: Int? (`rationale` and `sourceRef` are never empty in a published row, A-F12-139) | DictionaryVerifier, DictionaryStore |
| MandatoryPhraseRow | phraseId: String, phrase: String, category: String, platform: String (`all` or one platform, A-F12-202), trigger: String, intervalMin: Int?, sessionTypes: List<String>, legalBasis: String, versionAdded: Int, versionRemoved: Int? | DictionaryVerifier, DictionaryStore |
| DictContent | version: Int, bannedTerms: List<BannedTermRow>, mandatoryPhrases: List<MandatoryPhraseRow> | DictionaryStore, DictionaryVerifier, DictServerDb |
| DictionarySnapshot | shared type of SP-07 (module `matcher`): version: Int, entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule>; `version` is the value `activeVersion` has at the moment the cache was built (A-F12-213) | DictionaryStore |
| VerifiedDelta | targetVersion: Int, checksumSha256: String, bannedTerms: List<BannedTermRow>, mandatoryPhrases: List<MandatoryPhraseRow> (only rows that change) | DictionaryVerifier, DictionaryStore |
| DictMetaEntity / BannedTermEntity / MandatoryPhraseEntity | Room entities of `dict_meta` (id = 1, version: Int, checksumSha256: String, appliedAtMs: Long), `dict_banned_terms` and `dict_mandatory_phrases` (fields of the rows above, `platform` included) | DictDao, DictionaryStore |
| DictSyncState | lastCheckStartMs: Long?, pending: Boolean | DictSyncStateStore, DictionarySyncManager |
| DictTable | enum BANNED_TERMS, MANDATORY_PHRASES | DictServerDb |
| DictEntryDraft / DictEntryRef | draft: table: DictTable, fields of the row, sourceRef (url, accessedAt, clause, tier) / ref: table: DictTable, entryId: String | DictServerDb, SupabaseStudio |
| DictEntryRecord | ref: DictEntryRef, status: String (DRAFT, REVIEWED, REJECTED, PUBLISHED), row: BannedTermRow or MandatoryPhraseRow, citation: DictCitation, supersedes: String? | DictServerDb, DictReviewFunction, DictPublishFunction |
| DictCitation | url: String, accessedAt: String (ISO date), clause: String, tier: Int (1 or 2), inForce: Boolean | DictEntryRecord |
| DictReviewRequest / DictReviewResult | request: ref: DictEntryRef, reviewerId: String / result: ref: DictEntryRef, status: String (REVIEWED or REJECTED), failedRules: List<String> (R1..R12) | DictReviewFunction |
| DictReviewRecord | ref: DictEntryRef, reviewerId: String, status: String, failedRules: List<String>, reviewedAt: String | DictServerDb |
| DictRemoval | ref: DictEntryRef, reason: String, citation: String (A-F12-210) | DictPublishFunction, DictRelease |
| DictPublishRequest / DictPublishResult | request: entries: List<DictEntryRef> (the entries the Admin selected for this release, may be empty for a removal-only release), removals: List<DictRemoval>, publishedBy: String / result: version: Int, checksumSha256: String, changelog: List<String> (A-F12-209) | DictPublishFunction |
| DictRelease | version: Int, entries: List<DictEntryRecord>, removals: List<DictRemoval>, checksumSha256: String, changelog: List<String> | DictServerDb, DictPublishFunction |
| DictVersionRecord | version: Int, publishedAt: String, checksumSha256: String | DictServerDb, dict-delta |

**UI messages.** None. The function has no screen and shows no dialog, banner, toast or progress indicator (SRS LD_DictSync_UC_001_SC_MAIN_001); there is no `UiState`, `UiEvent` or `UiEffect` (A-F12-132). The admin side is Supabase Studio (EXT-STUDIO), not the APK.

**Contract `dict-delta` (EF-CONTRACT A-SP-07, details A-F12-110).**

| Item | Value |
| --- | --- |
| Endpoint | `POST /functions/v1/dict-delta` (unverified, A-F12-137) |
| Request headers | `apikey: <public project key>`, `Content-Type: application/json`; no `Authorization` user token (guests and signed-in users send the same request); JWT verification is switched off for this function |
| Request body | `{"schema_version":1,"since_version":12}` (JSON names are the snake_case names of the shared contract and of the Postgres columns; the Kotlin fields are camelCase, A-F12-110) |
| Response 200 | `{"schema_version":1,"version":14,"checksum_sha256":"<64 hex>","delta":{"banned_terms":[...],"mandatory_phrases":[...]}}` |
| Delta content | Every published row with `version_added > since_version` or `version_removed > since_version`, as full rows (upsert); draft, reviewed and rejected rows and the review fields are never returned |
| Nothing published | `version` = 0, `checksum_sha256` = null, empty delta |
| Up to date | `version` = `since_version`, empty delta, checksum of that version |
| Errors | 400 malformed body; 429 over the limit (A-F12-119); 5xx server error; the client maps them to `RequestFailed` without retry |

**Canonical serialization of the checksum (A-F12-116).** The text is built from the rows effective at the target version V (`version_added <= V` and (`version_removed` is null or `> V`)): first the banned terms (prefix `B`), then the mandatory phrases (prefix `M`), each group sorted by id in byte order. One record = prefix, then the fields in the order of the row type joined by U+001F, list fields joined by U+001E, null as empty text, record ended by LF; `version_removed` is not part of the text. The checksum is the SHA-256 of the UTF-8 bytes as 64 lowercase hex characters. The Kotlin verifier and the Postgres publish function implement the same text and are pinned by shared test vectors. `platform` of a mandatory phrase is a field of the row type, placed after `category`, and so is part of the text (A-F12-202); the test vectors are recomputed with it.

**Server tables (DictServerDb, A-F12-111).** `banned_terms` and `mandatory_phrases` (the columns of the row types plus `status`, `source_url`, `accessed_at`, `clause`, `tier`, `in_force`, `supersedes`, `created_by`), `dict_versions(version, published_at, checksum, changelog jsonb)`, `dict_review_records(entry_id, reviewer_id, status, failed_rules, reviewed_at)`. Read and write policies: only the role `admin` (claim in `app_metadata`) may insert, update or delete; no policy exists for other roles, so every write of a signed-in non-admin user and of an anonymous caller is denied by RLS (LD_NFR_SECURITY_004). `dict-delta` reads with the service-role key held only in the function environment. Published rows are immutable: triggers refuse update and delete of a `PUBLISHED` row except through `DictPublishFunction` (A-F12-131). Entry lifecycle (A-F12-212): a `BEFORE UPDATE` trigger sets the status back to `DRAFT` and deletes the `dict_review_records` of the entry when a content column of a `REVIEWED` or `REJECTED` row changes (SRS lifecycle rows 3 and 4), so an edited entry cannot be published without a new review; `deleteDraft` accepts `DRAFT` and `REJECTED` rows (SRS lifecycle row 8); the publish function refuses every other status. `DictPublishFunction` reads the entries the Admin selected (`selectedEntries`), takes the entries named in `removals`, and adds the published entry that a selected entry `supersedes` as an automatic removal with the reason `replaced by <entryId>` and the citation url of the new entry when the Admin did not list it, so a corrected entry and its old row never stay effective together (A-F12-210).

**Review checklist (DictReviewFunction, A-F12-127, A-F12-128).** R1 url and accessed_at present; R2 clause present; R3 tier 1 source for severity 3 and for a mandatory phrase; R4 phrase standard (normalization, no duplicate); R5 match mode fits the syllable count; R6 replacement present when required; R7 rationale present; R8 source in force; R9 no contradiction with an active entry; R10 no tier 3 source; R11 no personal data; R12 changelog data present. For a mandatory phrase R5 to R7 do not apply and R4 requires the verbatim phrase. A tier 2 source alone allows severity 2 or lower only.

**Rule entries and the lists of SP-26 (A-SP-41, A-F12-138, A-F12-139).** `DictionaryStore.snapshot()` maps every effective `BannedTermRow` to a `RuleEntry` (type of F05) and copies `rationale` to `RuleEntry.rationale` and `sourceRef` to `RuleEntry.sourceRef`; both are filled for every entry because R1, R2 and R7 reject a draft without a citation or a rationale and `DictPublishFunction` checks them again, so the explanation popover of F04 and the report never meet an empty value. `snapshot()` also copies `sessionTypes`, `platform`, `category` and the version columns to the extra fields of `RuleEntry` that the SAD of F05 declares, and sets `MandatoryRule.sponsoredOnly = true` for a mandatory row whose `sessionTypes` is exactly review, which is the disclosure of a paid cooperation (A-F12-139). It copies `MandatoryPhraseRow.platform` to `MandatoryRule.platform`, the field F05 filters the mandatory phrases by (A-F12-202). After an apply the store replaces the snapshot cache first and publishes `activeVersion` second (A-F12-213). `categories()` returns the distinct `category` values of the effective rows of the active version (banned terms and mandatory phrases) without the value `all`, in ascending order; the result is rebuilt with the snapshot after an apply and is never empty because the baseline (version 1) holds rows. `cacheSizeBytes()` adds the UTF-8 byte length of every text and number field of the rows read from `dict_banned_terms` and `dict_mandatory_phrases` and of the row of `dict_meta`; the baseline asset is not counted. The bundled baseline `dictionary_baseline.json` and the server rows hold the disclosure sentence of a paid cooperation as a mandatory phrase whose `session_types` is exactly review, so that `sponsoredOnly` is set for it; this is data work of the dictionary content (A-F12-219).

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-DICT-DELTA | No. 5 (EF-CONTRACT), 21 (client), 32 to 33 (server reads) | Anonymous request with the local version; response with version, delta and checksum; the verifier compares the checksum |
| IF-DICT-RULES | No. 1, 2, 3, 14, 13, 45, 46 | Rules consumers read the active version only; a new version reaches a session only through a new `snapshot` (SP-07), published before `activeVersion`; readiness through `awaitLoaded`; the lists of industries and the cache size come from the same store (SP-26) |
| IF-LOCALDB | No. 15 to 19 | Room tables of the local dictionary, applied in one transaction |
| IF-DICTSYNC-TRIGGER | No. 4, 26, 27, 28 | Triggers APP_START, TIMER_24H, POST_LIVE (SESSION_SETUP is dropped, A-F12-203); the 24-hour chain is renewed at the start of an APP_START or POST_LIVE check and at the end of a TIMER_24H check (A-F12-201) |
| IF-DICTSYNC-SESSION-STATE | No. 6 | No request while LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK; abort on entering LIVE; one catch-up check after the end |
| IF-DICT-ADMIN-DB | No. 34 to 36 | Draft maintenance in Supabase Studio under RLS (role admin only) |
| IF-DICT-REVIEW | No. 43, 37, 38, 39 | Checklist R1 to R12; result reviewed or rejected with the failed rules |
| IF-DICT-PUBLISH | No. 44, 40, 41, 42 | All-or-nothing release: version = max + 1, checksum and changelog stored in `dict_versions` |

# 3 Dynamic Architecture
## 3.1 Scenario Realization

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_DictionarySync_INIT_SQ_001<br>
**Description:** At app start the sync is started once: `start()` returns at once and the start-up runs on the application scope; the store is initialized, the live and state collectors are registered and the 24-hour chain is scheduled. Trigger: System

| Step | DictionarySyncManager | DictionaryStore | DictDao | DictSyncStateStore | LiveActivityGate | AppDispatchers | WorkManager | DataStore | AssetManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not started | Not initialized (activeVersion = 0) | — | — | Flow available | — | Chain may exist | — | — |
| 1. Start the sync | Receive the start call and return at once; the start-up runs on the application scope<br>*Interface: DictionarySyncManager.start* | — | — | — | — | — | — | — | — |
| 2. Initialize the store | Initialize the local dictionary<br>*Interface: DictionaryStore.initialize* | 1. Load or seed the dictionary<br>2. Pick the IO dispatcher<br>3. Read the version row<br>4. check whether the version row exists<br>5. Open the bundled baseline<br>6. parse the baseline rows of version 1<br>7. Write the baseline rows and version 1<br>8. fill the snapshot cache, then publish activeVersion and release awaitLoaded<br>*Incoming Interface: DictionaryStore.initialize*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.meta*<br>*Outgoing Interface: AssetManager.open*<br>*Outgoing Interface: DictDao.applyDelta* | 1. Return the version row<br>2. Commit the baseline<br>*Interface: DictDao.meta*<br>*Interface: DictDao.applyDelta* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | Return the asset stream<br>*Interface: AssetManager.open* |
| 3. Register the collectors | 1. Collect the live flag<br>2. Collect the persisted state<br>*Interface: LiveActivityGate.isLive*<br>*Interface: DictSyncStateStore.state* | — | — | 1. Provide the state flow<br>2. Collect the preferences<br>*Incoming Interface: DictSyncStateStore.state*<br>*Outgoing Interface: DataStore.data* | Provide the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | Provide the preferences<br>*Interface: DataStore.data* | — |
| 4. Schedule the chain | Schedule the 24-hour chain once<br>*Interface: WorkManager.enqueueUniqueWork* | — | — | — | — | — | Keep or create the unique work<br>*Interface: WorkManager.enqueueUniqueWork* | — | — |
| 5. Exit | 1. Stop the sync<br>2. Cancel the live collector<br>3. Cancel the state collector<br>*Interface: Not needed* | — | — | Drop the collector<br>*Interface: Not needed* | Drop the collector<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Started; isLive and state collectors registered | Active version loaded (baseline 1 on first launch); awaitLoaded released | — | — | — | — | 24-hour chain kept or created | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictionarySync_INIT_SQ_001

#### Sequence: LD_DictionarySync_INIT_SQ_001 — App start: seed the baseline, register collectors, schedule the chain   (Scenario: INIT)
Participants: P1=System · P2=DictionarySyncManager · P3=DictionaryStore · P4=DictDao · P5=DictSyncStateStore · P6=AppDispatchers · P7=LiveActivityGate · P8=AssetManager · P9=DataStore · P10=WorkManager
Input States: DictionarySyncManager = Not started; DictionaryStore = Not initialized (activeVersion = 0); LiveActivityGate = Flow available; WorkManager = Chain may exist
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | DictionarySyncManager | DictionarySyncManager.start() | — → Unit | sync |  | Trigger: System; called once from the application class; main-safe: it launches the start-up on the application scope (IO) and returns at once |
| 1.1 | DictionarySyncManager | DictionaryStore | DictionaryStore.initialize() | — → Result<Int> | sync |  | thread=Dispatchers.IO; seed the baseline when the tables are empty; a failure keeps activeVersion = 0, which readers treat as "index not ready" (A-F12-207) |
| 1.1.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for Room and asset work |
| 1.1.2 | DictionaryStore | DictDao | DictDao.meta() | — → DictMetaEntity? | sync |  | thread=Dispatchers.IO; null on first launch |
| 1.1.3 | DictionaryStore | DictionaryStore | check whether the version row exists (internal) | — | self | alt [no version row: first launch] |  |
| 1.1.3.1 | DictionaryStore | AssetManager | AssetManager.open(fileName) | String → InputStream | sync |  | dictionary_baseline.json, dict_version 1 |
| 1.1.3.2 | DictionaryStore | DictionaryStore | parse the baseline rows of version 1 (internal) | — | self |  | each row carries source_ref or legal_basis |
| 1.1.3.3 | DictionaryStore | DictDao | DictDao.applyDelta(meta, banned, mandatory) | DictMetaEntity, List<BannedTermEntity>, List<MandatoryPhraseEntity> → Unit | sync |  | seed in one transaction; no network is used |
| 1.1.3.4 | — | — | — | — | — | else [version row exists] | keep the stored version; nothing is read from the assets |
| 1.1.3.5 | — | — | — | — | — | end |  |
| 1.1.4 | DictionaryStore | DictionaryStore | fill the snapshot cache, then publish activeVersion and release awaitLoaded (internal) | — | self |  | Output: DictionaryStore = active version loaded |
| 1.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription): abort on true, catch-up on true to false; the gate is implemented by LiveStateHolder (A-SP-48) |
| 1.3 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.state() | — → Flow<DictSyncState> | sync |  | collector registered (architectural subscription): pending marker and last start |
| 1.3.1 | DictSyncStateStore | DataStore | DataStore.data() | — → Flow<Preferences> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO |
| 1.4 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | KEEP: an existing 24-hour chain is not replaced |
| 2 | System | DictionarySyncManager | process ends or the scope is cancelled | — | async |  | exit sequence |
| 2.1 | DictionarySyncManager | LiveActivityGate | cancel the isLive collector | — | destroy |  | collector cancelled |
| 2.2 | DictionarySyncManager | DictSyncStateStore | cancel the state collector | — | destroy |  | collector cancelled |

---

### 3.1.2 DictSync – Synchronize Dictionary Delta

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DictSync_UC_001<br>
**Description:** The SW shall synchronize the local dictionary with the latest published dict_version by requesting a delta at app start and every 24 hours without requiring the user to sign in or to hold a user credential, shall verify the SHA-256 checksum before applying the delta, and shall keep the current dictionary or the bundled baseline dictionary when the sync cannot be completed.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Apply a Newer Dictionary Version at App Start

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_001<br>
**Description:** At a cold start the manager requests the delta of version 12, verifies the checksum of version 14, applies it in one transaction and shows nothing. Trigger: System

| Step | DictionarySyncManager | DictionaryStore | NetworkMonitor | DictSyncStateStore | DictDeltaClient | DictDao | DictionaryVerifier | LiveActivityGate | TimeSource | AppDispatchers | DataStore | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle | Active version 12 | Online | No check today | — | — | — | isLive = false | — | — | — | — | Latest published version 14 | Versions 13 and 14 published |
| 2. Cold start | 1. Receive the trigger APP_START<br>2. take the single-flight lock; no other check runs<br>3. wait until the store has loaded<br>*Interface: DictionarySyncManager.sync*<br>*Interface: DictionaryStore.awaitLoaded* | Signal that the first load ended<br>*Interface: DictionaryStore.awaitLoaded* | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Pass the gate | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — |
| 4. Start the check | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>4. Renew the 24-hour chain<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted*<br>*Interface: WorkManager.enqueueUniqueWork* | Return the active version<br>*Interface: DictionaryStore.activeVersion* | — | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — | Persist the preference<br>*Interface: DataStore.updateData* | Replace the pending work<br>*Interface: WorkManager.enqueueUniqueWork* | — | — |
| 5. Request the delta | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | — | — | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 6. Verify the checksum | 1. Read the local content<br>2. Pick the Default dispatcher<br>3. Verify the delta before any write<br>*Interface: DictionaryStore.content*<br>*Interface: AppDispatchers.default*<br>*Interface: DictionaryVerifier.verify* | 1. Return the complete local content<br>2. Pick the IO dispatcher<br>3. Read the banned-term rows<br>4. Read the mandatory-phrase rows<br>*Incoming Interface: DictionaryStore.content*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.bannedTerms*<br>*Outgoing Interface: DictDao.mandatoryPhrases* | — | — | — | Return the rows<br>*Interface: DictDao.bannedTerms*<br>*Interface: DictDao.mandatoryPhrases* | Rebuild the target version and compare the SHA-256<br>*Interface: DictionaryVerifier.verify* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io*<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 7. Apply the delta | 1. Re-check the live flag<br>2. Apply the verified delta<br>*Interface: LiveActivityGate.isLive*<br>*Interface: DictionaryStore.applyDelta* | 1. Receive the verified delta<br>2. Pick the IO dispatcher<br>3. Write the rows and the version row<br>4. replace the snapshot cache, then publish activeVersion = 14<br>*Incoming Interface: DictionaryStore.applyDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.applyDelta* | — | — | — | Commit one transaction<br>*Interface: DictDao.applyDelta* | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| 8. Finish | 1. map the result to Applied(12, 14); no dialog, banner, toast or progress indicator<br>2. Return the outcome<br>*Interface: Result.success* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Applied(12, 14); no message | Active version 14; 2 rows added | — | Last start = this check start | — | One transaction committed | — | — | — | — | — | Next check due in 24 h | Request served; no state kept | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_001

#### Sequence: LD_DictSync_UC_001_SQ_001 — Apply a newer dictionary version at app start   (Scenario: LD_DictSync_UC_001_SC_MAIN_001)
Participants: P1=System · P2=DictionarySyncManager · P3=DictionaryStore · P4=NetworkMonitor · P5=DictSyncStateStore · P6=DictDeltaClient · P7=DictDao · P8=DictionaryVerifier · P9=LiveActivityGate · P10=TimeSource · P11=AppDispatchers · P12=DataStore · P13=WorkManager · P14=dict-delta · P15=DictServerDb
Input States: DictionarySyncManager = Idle; DictionaryStore = Active version 12; DictSyncStateStore = No check today; LiveActivityGate = isLive = false; NetworkMonitor = Online; dict-delta = Latest published version 14; DictServerDb = Versions 13 and 14 published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DictionarySync_INIT_SQ_001] | Step 1 only; app started: version 12 loaded, collectors registered |
| 2 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; cold start, APP_START after INIT; main-safe |
| 2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 2.1.1 | DictionarySyncManager | DictionaryStore | DictionaryStore.awaitLoaded() | — → Unit | sync |  | waits until the first load attempt of the start-up ended; returns at once when the store is loaded (A-F12-207, A-SP-51) |
| 2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.4 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 12 |
| 2.5 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 2.6 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 2.6.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 2.7 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from this start |
| 2.8 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 2.8.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.8.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 2.8.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 2.8.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | published rows after 12: 2 banned terms (added at 13 and 14), no removal |
| 2.9 | DictionarySyncManager | DictionaryStore | DictionaryStore.content() | — → DictContent | sync |  | complete local dictionary including removed rows |
| 2.9.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for Room reads |
| 2.9.2 | DictionaryStore | DictDao | DictDao.bannedTerms() | — → List<BannedTermEntity> | sync |  | thread=Dispatchers.IO |
| 2.9.3 | DictionaryStore | DictDao | DictDao.mandatoryPhrases() | — → List<MandatoryPhraseEntity> | sync |  | thread=Dispatchers.IO |
| 2.10 | DictionarySyncManager | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | dispatcher for the checksum calculation |
| 2.11 | DictionarySyncManager | DictionaryVerifier | DictionaryVerifier.verify(current, delta, targetVersion, expectedChecksum) | DictContent, DictDeltaPayload, Int, String → Result<VerifiedDelta> | sync |  | thread=Dispatchers.Default; rebuilt version 14 has the received SHA-256 |
| 2.12 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: re-check before the write (A-F12-122) |
| 2.13 | DictionarySyncManager | DictionaryStore | DictionaryStore.applyDelta(delta) | VerifiedDelta → Result<Int> | sync |  | thread=Dispatchers.IO; 2 rows added, 0 removed |
| 2.13.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the transaction |
| 2.13.2 | DictionaryStore | DictDao | DictDao.applyDelta(meta, banned, mandatory) | DictMetaEntity, List<BannedTermEntity>, List<MandatoryPhraseEntity> → Unit | sync |  | one @Transaction |
| 2.13.3 | DictionaryStore | DictionaryStore | replace the snapshot cache, then publish activeVersion = 14 (internal) | — | self |  | Output: DictionaryStore = active version 14 |
| 2.14 | DictionarySyncManager | DictionarySyncManager | map the result to Applied(12, 14); no dialog, banner, toast or progress indicator (internal) | — | self |  | Output: DictionaryStore = active version 14 |
| 2.15 | DictionarySyncManager | System | Result.success(Applied(12, 14)) | — | return |  | nothing is shown to the user |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Start a Sync Check 24 Hours After the Previous Check

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_002<br>
**Description:** WorkManager starts the worker 24 hours after the previous check started; the manager passes the due check and applies the same delta. Trigger: System

| Step | DictSyncWorker | DictionarySyncManager | NetworkMonitor | DictSyncStateStore | DictionaryStore | LiveActivityGate | TimeSource | WorkManager | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Not running | Idle | — | Last start = T0 | Active version 12 | — | now = T0 + 24 h 0 min | Unique work due | — |
| 1. The 24-hour work is due | 1. Run the worker<br>2. Request the check<br>*Incoming Interface: DictSyncWorker.doWork*<br>*Outgoing Interface: DictionarySyncManager.sync* | 1. Receive the trigger TIMER_24H<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | Start the worker<br>*Interface: DictSyncWorker.doWork* | — |
| 2. Pass the gate | — | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 3. Pass the due check | — | 1. Read the last check start<br>2. Read the current time<br>3. compare now with the last start plus 24 hours: due<br>*Interface: DictSyncStateStore.state*<br>*Interface: TimeSource.nowMs* | — | Return the state<br>*Interface: DictSyncStateStore.state* | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — | — |
| 4. Start the check | — | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted* | — | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | Return the active version<br>*Interface: DictionaryStore.activeVersion* | — | Return the time<br>*Interface: TimeSource.nowMs* | — | Persist the preference<br>*Interface: DataStore.updateData* |
| 5. Request, verify and apply | — | Request the delta, verify the checksum and apply it as steps 5 to 7 of LD_DictSync_UC_001_SC_MAIN_001 (delta 12 to 14) | — | — | — | — | — | — | — |
| 6. Finish | 1. Receive the outcome<br>2. Report success<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: Result.success* | 1. map the result to Applied(12, 14); the next 24-hour period starts at this check start<br>2. Renew the 24-hour chain<br>3. Return the outcome<br>*Interface: Result.success*<br>*Interface: WorkManager.enqueueUniqueWork* | — | — | — | — | — | 1. Replace the pending work (only the worker that is finishing is replaced)<br>2. Mark the work finished<br>*Interface: WorkManager.enqueueUniqueWork*<br>*Interface: Result.success* | — |
| → Output State | Result.success | Applied(12, 14) | — | Last start = T0 + 24 h | Active version 14 | — | — | Next work due in 24 h | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_002

#### Sequence: LD_DictSync_UC_001_SQ_002 — Start a check 24 hours after the previous check started   (Scenario: LD_DictSync_UC_001_SC_ALTERNATE_001)
Participants: P1=DictSyncWorker · P2=DictionarySyncManager · P3=NetworkMonitor · P4=DictSyncStateStore · P5=DictionaryStore · P6=LiveActivityGate · P7=TimeSource · P8=WorkManager · P9=DataStore
Input States: WorkManager = Unique work due; DictSyncWorker = Not running; DictionarySyncManager = Idle; DictSyncStateStore = Last start = T0; DictionaryStore = Active version 12; TimeSource = now = T0 + 24 h 0 min
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | WorkManager | DictSyncWorker | DictSyncWorker.doWork() | — → ListenableWorker.Result | sync |  | Trigger: System; 24 hours after the previous start; thread=WorkManager executor |
| 1.1 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | TIMER_24H |
| 1.1.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 1.1.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 1.1.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 1.1.4 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.state() | — → Flow<DictSyncState> | sync |  | last start T0 |
| 1.1.5 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now = T0 + 24 h 0 min |
| 1.1.6 | DictionarySyncManager | DictionarySyncManager | compare now with the last start plus 24 hours: due (internal) | — | self |  | boundary: 23 h 59 min would return Skipped(NOT_DUE) unless the pending marker is set (catch-up, A-F12-217) |
| 1.1.7 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 12 |
| 1.1.8 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 1.1.9 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 1.1.9.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 1.1.10 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_001] | Steps 2.8 to 2.13 only: request, verify and apply as in the main sequence (its lock, gate, check start and chain renewal are not repeated); delta 12 to 14, the same 2 added banned terms |
| 1.1.11 | DictionarySyncManager | DictionarySyncManager | map the result to Applied(12, 14); the next 24-hour period starts at this check start (internal) | — | self |  | Output: DictionaryStore = active version 14 |
| 1.1.12 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from the check start; last act of the TIMER_24H check, so the REPLACE only replaces the worker that is finishing (A-F12-201) |
| 1.1.13 | DictionarySyncManager | DictSyncWorker | Result.success(Applied(12, 14)) | — | return |  | outcome returned to the worker |
| 1.2 | DictSyncWorker | WorkManager | Result.success() | — | return |  | always success: a failed check is not retried by WorkManager |

##### 3.1.2.2.2 Keep the Current Version When It Is Already the Latest

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_003<br>
**Description:** At a cold start the server reports the same version as the local one; nothing is read or written except the next 24-hour start time. Trigger: System

| Step | DictionarySyncManager | NetworkMonitor | DictionaryStore | DictSyncStateStore | DictDeltaClient | LiveActivityGate | TimeSource | AppDispatchers | DataStore | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle | Online | Active version 14 | — | — | isLive = false | — | — | — | — | Latest published version 14 | — |
| 2. Cold start | 1. Receive the trigger APP_START<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Pass the gate | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — |
| 4. Start the check | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>4. Renew the 24-hour chain<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted*<br>*Interface: WorkManager.enqueueUniqueWork* | — | Return the active version<br>*Interface: DictionaryStore.activeVersion* | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — | Persist the preference<br>*Interface: DataStore.updateData* | Replace the pending work<br>*Interface: WorkManager.enqueueUniqueWork* | — | — |
| 5. Request the delta | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | — | — | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 6. Keep the version | 1. response version 14 is not greater than the local version 14: UpToDate(14); the content is not read and nothing is written<br>2. Return the outcome<br>*Interface: Result.success* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | UpToDate(14) | — | Unchanged at 14 | Last start = this check start | — | — | — | — | — | — | Empty delta returned | — |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_003

#### Sequence: LD_DictSync_UC_001_SQ_003 — Keep the current version when it is already the latest   (Scenario: LD_DictSync_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=DictionarySyncManager · P3=NetworkMonitor · P4=DictionaryStore · P5=DictSyncStateStore · P6=DictDeltaClient · P7=LiveActivityGate · P8=TimeSource · P9=AppDispatchers · P10=DataStore · P11=WorkManager · P12=dict-delta · P13=DictServerDb
Input States: DictionarySyncManager = Idle; DictionaryStore = Active version 14; LiveActivityGate = isLive = false; NetworkMonitor = Online; dict-delta = Latest published version 14
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DictionarySync_INIT_SQ_001] | Step 1 only; app started: version 14 loaded, collectors registered |
| 2 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; cold start, APP_START |
| 2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.4 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 14 |
| 2.5 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 2.6 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 2.6.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 2.7 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from this start |
| 2.8 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 14 |
| 2.8.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.8.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 2.8.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 2.8.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | no published row after 14; latest version 14 with its checksum |
| 2.9 | DictionarySyncManager | DictionarySyncManager | response version 14 is not greater than the local version 14: UpToDate(14); the content is not read and nothing is written (internal) | — | self |  | Output: DictionaryStore = active version 14, unchanged; no message |
| 2.10 | DictionarySyncManager | System | Result.success(UpToDate(14)) | — | return |  | nothing is shown to the user |

##### 3.1.2.2.3 Exclude a Removed Entry From the Effective Rules

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_004<br>
**Description:** The delta removes the entry trị dứt điểm with version_removed 14; the row is kept and the effective snapshot excludes it. Trigger: System

| Step | PreCheckService | DictionarySyncManager | NetworkMonitor | DictionaryStore | DictSyncStateStore | DictDeltaClient | DictDao | DictionaryVerifier | LiveActivityGate | TimeSource | AppDispatchers | DataStore | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Idle | Online | Active version 12; row trị dứt điểm effective | — | — | — | — | isLive = false | — | — | — | — | Removal published at 14 | — |
| 2. Cold start | — | 1. Receive the trigger APP_START<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Pass the gate | — | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — |
| 4. Start the check | — | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>4. Renew the 24-hour chain<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted*<br>*Interface: WorkManager.enqueueUniqueWork* | — | Return the active version<br>*Interface: DictionaryStore.activeVersion* | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | — | — | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — | Persist the preference<br>*Interface: DataStore.updateData* | Replace the pending work<br>*Interface: WorkManager.enqueueUniqueWork* | — | — |
| 5. Request the delta | — | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | — | — | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 6. Verify the checksum | — | 1. Read the local content<br>2. Pick the Default dispatcher<br>3. Verify the delta before any write<br>*Interface: DictionaryStore.content*<br>*Interface: AppDispatchers.default*<br>*Interface: DictionaryVerifier.verify* | — | 1. Return the complete local content<br>2. Pick the IO dispatcher<br>3. Read the banned-term rows<br>4. Read the mandatory-phrase rows<br>*Incoming Interface: DictionaryStore.content*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.bannedTerms*<br>*Outgoing Interface: DictDao.mandatoryPhrases* | — | — | Return the rows<br>*Interface: DictDao.bannedTerms*<br>*Interface: DictDao.mandatoryPhrases* | Rebuild the target version and compare the SHA-256<br>*Interface: DictionaryVerifier.verify* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io*<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 7. Apply the delta | — | 1. Re-check the live flag<br>2. Apply the verified delta<br>*Interface: LiveActivityGate.isLive*<br>*Interface: DictionaryStore.applyDelta* | — | 1. Receive the verified delta<br>2. Pick the IO dispatcher<br>3. Write the rows and the version row<br>4. replace the snapshot cache, then publish activeVersion = 14<br>*Incoming Interface: DictionaryStore.applyDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.applyDelta* | — | — | Commit one transaction<br>*Interface: DictDao.applyDelta* | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| 8. Finish | — | map the result to Applied(12, 14)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 9. Look up the removed entry later | Look up the removed entry<br>*Interface: DictionaryStore.entry* | — | — | 1. Look up the entry by id<br>2. Read the row by id<br>3. the row resolves although it is no longer effective; snapshot() leaves it out of the effective entries<br>*Incoming Interface: DictionaryStore.entry*<br>*Outgoing Interface: DictDao.entryById* | — | — | Return the row<br>*Interface: DictDao.entryById* | — | — | — | — | — | — | — | — |
| → Output State | Lookup by id still resolves | Applied(12, 14) | — | Active version 14; row kept with version_removed = 14 | — | — | 0 rows deleted, 1 row updated | — | — | — | — | — | — | — | — |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_004

#### Sequence: LD_DictSync_UC_001_SQ_004 — Exclude a removed entry from the effective rules   (Scenario: LD_DictSync_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=PreCheckService · P3=DictionarySyncManager · P4=NetworkMonitor · P5=DictionaryStore · P6=DictSyncStateStore · P7=DictDeltaClient · P8=DictDao · P9=DictionaryVerifier · P10=LiveActivityGate · P11=TimeSource · P12=AppDispatchers · P13=DataStore · P14=WorkManager · P15=dict-delta · P16=DictServerDb
Input States: DictionarySyncManager = Idle; DictionaryStore = Active version 12, row trị dứt điểm effective; LiveActivityGate = isLive = false; NetworkMonitor = Online; dict-delta = Removal published at 14
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DictionarySync_INIT_SQ_001] | Step 1 only; app started: version 12 loaded, collectors registered |
| 2 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; cold start, APP_START |
| 2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.4 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 12 |
| 2.5 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 2.6 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 2.6.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 2.7 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from this start |
| 2.8 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 2.8.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.8.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 2.8.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 2.8.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | one published row with version_removed = 14 (trị dứt điểm, version_added 1) returned as a full row |
| 2.9 | DictionarySyncManager | DictionaryStore | DictionaryStore.content() | — → DictContent | sync |  | complete local dictionary including removed rows |
| 2.9.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for Room reads |
| 2.9.2 | DictionaryStore | DictDao | DictDao.bannedTerms() | — → List<BannedTermEntity> | sync |  | thread=Dispatchers.IO |
| 2.9.3 | DictionaryStore | DictDao | DictDao.mandatoryPhrases() | — → List<MandatoryPhraseEntity> | sync |  | thread=Dispatchers.IO |
| 2.10 | DictionarySyncManager | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | dispatcher for the checksum calculation |
| 2.11 | DictionarySyncManager | DictionaryVerifier | DictionaryVerifier.verify(current, delta, targetVersion, expectedChecksum) | DictContent, DictDeltaPayload, Int, String → Result<VerifiedDelta> | sync |  | thread=Dispatchers.Default; merge sets version_removed = 14 on the row; the effective content of 14 leaves it out; checksum equals |
| 2.12 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: re-check before the write (A-F12-122) |
| 2.13 | DictionarySyncManager | DictionaryStore | DictionaryStore.applyDelta(delta) | VerifiedDelta → Result<Int> | sync |  | thread=Dispatchers.IO; row kept with version_removed = 14; 0 rows deleted |
| 2.13.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the transaction |
| 2.13.2 | DictionaryStore | DictDao | DictDao.applyDelta(meta, banned, mandatory) | DictMetaEntity, List<BannedTermEntity>, List<MandatoryPhraseEntity> → Unit | sync |  | one @Transaction |
| 2.13.3 | DictionaryStore | DictionaryStore | replace the snapshot cache, then publish activeVersion = 14 (internal) | — | self |  | Output: DictionaryStore = active version 14 |
| 2.14 | DictionarySyncManager | DictionarySyncManager | map the result to Applied(12, 14) (internal) | — | self |  | Output: DictionaryStore = active version 14 |
| 3 | PreCheckService | DictionaryStore | DictionaryStore.entry(entryId) | String → RuleEntry? | sync |  | later lookup of the removed entry by id |
| 3.1 | DictionaryStore | DictDao | DictDao.entryById(entryId) | String → BannedTermEntity? | sync |  | thread=Dispatchers.IO; the row is found with version_removed = 14 |
| 3.2 | DictionaryStore | DictionaryStore | the row resolves although it is no longer effective; snapshot() leaves it out of the effective entries (internal) | — | self |  |  |

##### 3.1.2.2.4 Use the Bundled Baseline Dictionary When Offline

###### 3.1.2.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_005<br>
**Description:** At the first launch without a network the baseline of version 1 is seeded and made available to session creation; no request is sent and no error is shown. Trigger: System

| Step | SessionRulesLoader | DictionarySyncManager | NetworkMonitor | DictionaryStore | LiveActivityGate |
| --- | --- | --- | --- | --- | --- |
| Input State | Creating a session | Idle | Offline | Baseline seeded at INIT (version 1) | isLive = false |
| 2. Cold start | — | 1. Receive the trigger APP_START<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | — |
| 3. Stop at the gate | — | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* |
| 4. Stay on the baseline | — | 1. offline: no request is sent and no check start is stored; map to Failure(Offline)<br>2. Return the failure<br>*Interface: Result.failure* | — | — | — |
| 5. Create a session with the baseline | Request the dictionary for a new session<br>*Interface: DictionaryStore.snapshot* | — | — | 1. Provide the baseline snapshot<br>2. return the cached snapshot of version 1: 0 entries missing<br>*Interface: DictionaryStore.snapshot* | — |
| → Output State | Received the baseline snapshot | Failure(Offline), silent | — | Active version 1; baseline served | — |

###### 3.1.2.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_005

#### Sequence: LD_DictSync_UC_001_SQ_005 — Use the bundled baseline dictionary when offline   (Scenario: LD_DictSync_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=SessionRulesLoader · P3=DictionarySyncManager · P4=NetworkMonitor · P5=DictionaryStore · P6=LiveActivityGate
Input States: DictionarySyncManager = Idle; DictionaryStore = Baseline seeded at INIT (version 1); LiveActivityGate = isLive = false; NetworkMonitor = Offline; SessionRulesLoader = Loading the rules of a session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DictionarySync_INIT_SQ_001] | Step 1 only; first launch: the baseline of version 1 is read from the assets and seeded |
| 2 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; cold start, APP_START; device offline |
| 2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: offline |
| 2.4 | DictionarySyncManager | DictionarySyncManager | offline: no request is sent and no check start is stored; map to Failure(Offline) (internal) | — | self |  | silent; the 24-hour link created at INIT (KEEP) is still pending, so the next trigger is the next cold start or the 24-hour link |
| 2.5 | DictionarySyncManager | System | Result.failure(Offline) | — | return |  | nothing is shown to the user |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | baseline entries and the mandatory phrase of the category tpbvsk |
| 3.1 | DictionaryStore | DictionaryStore | return the cached snapshot of version 1: 0 entries missing (internal) | — | self |  | Output: DictionaryStore = baseline available |

##### 3.1.2.2.5 Synchronize the Dictionary in Guest Mode Without a User Credential

###### 3.1.2.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_006<br>
**Description:** A guest at cold start gets the same dictionary as a signed-in user; the request carries the version only and no sign-in prompt appears. Trigger: System

| Step | DictionarySyncManager | NetworkMonitor | DictionaryStore | DictSyncStateStore | DictDeltaClient | LiveActivityGate | TimeSource | AppDispatchers | DataStore | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle; account mode = guest | Online | Active version 12 | — | — | isLive = false | — | — | — | — | Latest published version 14 | — |
| 2. Cold start | 1. Receive the trigger APP_START<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Pass the gate | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — |
| 4. Start the check | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>4. Renew the 24-hour chain<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted*<br>*Interface: WorkManager.enqueueUniqueWork* | — | Return the active version<br>*Interface: DictionaryStore.activeVersion* | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | — | — | Return the time<br>*Interface: TimeSource.nowMs* | — | Persist the preference<br>*Interface: DataStore.updateData* | Replace the pending work<br>*Interface: WorkManager.enqueueUniqueWork* | — | — |
| 5. Request the delta without a credential | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | — | — | — | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 6. Verify and apply | Verify the checksum and apply the delta as steps 6 and 7 of LD_DictSync_UC_001_SC_MAIN_001 (delta 12 to 14) | — | — | — | — | — | — | — | — | — | — | — |
| 7. Finish | map the result to Applied(12, 14); no sign-in prompt, message or progress indicator<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Applied(12, 14); no sign-in prompt | — | Active version 14 | — | — | — | — | — | — | — | 0 credentials of a user account received | Read-only access; 0 writes |

###### 3.1.2.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_006

#### Sequence: LD_DictSync_UC_001_SQ_006 — Synchronize the dictionary in guest mode without a user credential   (Scenario: LD_DictSync_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=DictionarySyncManager · P3=NetworkMonitor · P4=DictionaryStore · P5=DictSyncStateStore · P6=DictDeltaClient · P7=LiveActivityGate · P8=TimeSource · P9=AppDispatchers · P10=DataStore · P11=WorkManager · P12=dict-delta · P13=DictServerDb
Input States: DictionarySyncManager = Idle, account mode = guest; DictionaryStore = Active version 12; LiveActivityGate = isLive = false; NetworkMonitor = Online; dict-delta = Latest published version 14
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_DictionarySync_INIT_SQ_001] | Step 1 only; app started in guest mode: no Supabase Auth session on the device |
| 2 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; cold start; the manager reads no account state |
| 2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online |
| 2.4 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 12 |
| 2.5 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 2.6 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 2.6.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 2.7 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from this start |
| 2.8 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 2.8.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 2.8.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 2.8.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 2.8.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | published rows only: 2 banned terms; read-only (0 writes) |
| 2.9 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_001] | Steps 2.9 to 2.13 only: verify and apply as in the main sequence (its lock, gate, check start and request are not repeated): same checksum, same dictionary as a signed-in user obtains |
| 2.10 | DictionarySyncManager | DictionarySyncManager | map the result to Applied(12, 14); no sign-in prompt, message or progress indicator (internal) | — | self |  | Output: DictionaryStore = active version 14 |

#### 3.1.2.3 Edge Scenario

*None defined.*

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Reject a Delta With a Checksum Mismatch

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_007<br>
**Description:** The verifier finds that the rebuilt version 14 differs from the received checksum; the delta is discarded, one log entry is written and nothing is shown. Trigger: System

| Step | DictSyncWorker | DictionarySyncManager | DictDeltaClient | DictionaryStore | DictDao | DictionaryVerifier | TechLogStore | AppDispatchers | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Idle, last check start T0 (due) | — | Active version 12 | — | Idle | — | — | — | Delta altered in transit | — |
| 1. The 24-hour work is due | 1. Run the worker<br>2. Request the check<br>*Incoming Interface: DictSyncWorker.doWork*<br>*Outgoing Interface: DictionarySyncManager.sync* | Receive the trigger TIMER_24H<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | — | Start the worker<br>*Interface: DictSyncWorker.doWork* | — | — |
| 2. Request the delta | — | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 3. Verify the checksum | — | 1. Read the local content<br>2. Pick the Default dispatcher<br>3. Verify the delta before any write<br>*Interface: DictionaryStore.content*<br>*Interface: AppDispatchers.default*<br>*Interface: DictionaryVerifier.verify* | — | 1. Return the complete local content<br>2. Pick the IO dispatcher<br>3. Read the banned-term rows<br>4. Read the mandatory-phrase rows<br>*Incoming Interface: DictionaryStore.content*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.bannedTerms*<br>*Outgoing Interface: DictDao.mandatoryPhrases* | Return the rows<br>*Interface: DictDao.bannedTerms*<br>*Interface: DictDao.mandatoryPhrases* | Rebuild the target version and compare the SHA-256<br>*Interface: DictionaryVerifier.verify* | — | Return the dispatcher<br>*Interface: AppDispatchers.io*<br>*Interface: AppDispatchers.default* | — | — | — |
| 4. Discard and log | 1. Receive the failure<br>2. Report success<br>*Incoming Interface: Result.failure*<br>*Outgoing Interface: Result.success* | 1. discard the delta; DictionaryStore.applyDelta is not called<br>2. Write one technical log entry<br>3. map to Failure(ChecksumMismatch(14)); no error is shown to the user<br>4. Renew the 24-hour chain<br>5. Return the failure<br>*Interface: TechLogStore.append*<br>*Interface: Result.failure*<br>*Interface: WorkManager.enqueueUniqueWork* | — | — | — | — | Store one technical log entry (source dictsync)<br>*Interface: TechLogStore.append* | — | 1. Replace the pending work (only the worker that is finishing is replaced)<br>2. Mark the work finished<br>*Interface: WorkManager.enqueueUniqueWork*<br>*Interface: Result.success* | — | — |
| → Output State | — | Failure(ChecksumMismatch(14)) | — | Unchanged at 12 | 0 dictionary rows written | — | 1 entry CHECKSUM_MISMATCH, version 14 | — | — | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_007

#### Sequence: LD_DictSync_UC_001_SQ_007 — Reject a delta with a checksum mismatch   (Scenario: LD_DictSync_UC_001_SC_EXCEPTION_001)
Participants: P1=DictSyncWorker · P2=DictionarySyncManager · P3=DictDeltaClient · P4=DictionaryStore · P5=DictDao · P6=DictionaryVerifier · P7=TechLogStore · P8=AppDispatchers · P9=WorkManager · P10=dict-delta · P11=DictServerDb
Input States: DictionarySyncManager = Idle, last check start T0 (due); DictionaryStore = Active version 12; DictionaryVerifier = Idle; dict-delta = Delta altered in transit
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | WorkManager | DictSyncWorker | DictSyncWorker.doWork() | — → ListenableWorker.Result | sync |  | Trigger: System; the 24-hour work is due; thread=WorkManager executor |
| 1.1 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | TIMER_24H |
| 1.1.1 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_002] | Steps 1.1.1 to 1.1.9 only: single-flight lock, gate, due check and check start as in the 24-hour scenario (its request, verify and chain renewal are not repeated) |
| 1.1.2 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 1.1.2.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.1.2.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 1.1.2.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 1.1.2.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | 2 banned terms; the body was altered in transit |
| 1.1.3 | DictionarySyncManager | DictionaryStore | DictionaryStore.content() | — → DictContent | sync |  | complete local dictionary including removed rows |
| 1.1.3.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for Room reads |
| 1.1.3.2 | DictionaryStore | DictDao | DictDao.bannedTerms() | — → List<BannedTermEntity> | sync |  | thread=Dispatchers.IO |
| 1.1.3.3 | DictionaryStore | DictDao | DictDao.mandatoryPhrases() | — → List<MandatoryPhraseEntity> | sync |  | thread=Dispatchers.IO |
| 1.1.4 | DictionarySyncManager | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | dispatcher for the checksum calculation |
| 1.1.5 | DictionarySyncManager | DictionaryVerifier | DictionaryVerifier.verify(current, delta, targetVersion, expectedChecksum) | DictContent, DictDeltaPayload, Int, String → Result<VerifiedDelta> | sync |  | thread=Dispatchers.Default; rebuilt SHA-256 differs from the received checksum: Result.failure(ChecksumMismatch(14)) |
| 1.1.6 | DictionarySyncManager | DictionarySyncManager | discard the delta; DictionaryStore.applyDelta is not called (internal) | — | self | alt [checksum mismatch] | local version stays 12 |
| 1.1.6.1 | DictionarySyncManager | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source dictsync, message CHECKSUM_MISMATCH v14; event and version only, no delta content; kept 30 days by TechLogStore (A-F12-204) |
| 1.1.6.2 | DictionarySyncManager | DictionarySyncManager | map to Failure(ChecksumMismatch(14)); no error is shown to the user (internal) | — | self |  | Output: DictionaryStore = active version 12 |
| 1.1.6.3 | — | — | — | — | — | end |  |
| 1.1.7 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from the check start; last act of the TIMER_24H check, so the REPLACE only replaces the worker that is finishing (A-F12-201) |
| 1.1.8 | DictionarySyncManager | DictSyncWorker | Result.failure(ChecksumMismatch(14)) | — | return |  | outcome returned to the worker |
| 1.2 | DictSyncWorker | WorkManager | Result.success() | — | return |  | always success: no WorkManager retry |

##### 3.1.2.4.2 Keep the Current Version When the Request Fails

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_008<br>
**Description:** The request to dict-delta fails (timeout, 401, 429 or 5xx); the client maps the error, the version stays 12 and nothing is retried or shown. Trigger: System

| Step | DictSyncWorker | DictionarySyncManager | DictDeltaClient | AppDispatchers | WorkManager | dict-delta |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Idle, last check start T0 (due) | Request in flight | — | — | No reply or error status |
| 1. The 24-hour work is due | 1. Run the worker<br>2. Request the check<br>*Incoming Interface: DictSyncWorker.doWork*<br>*Outgoing Interface: DictionarySyncManager.sync* | Receive the trigger TIMER_24H<br>*Interface: DictionarySyncManager.sync* | — | — | Start the worker<br>*Interface: DictSyncWorker.doWork* | — |
| 2. Request the delta | — | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request<br>4. dict-delta does not answer: the client cancels at the timeout and maps RequestFailed(null)<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | Receive the request<br>*Interface: DictDeltaFunction.invoke* |
| 3. Keep the current version | 1. Receive the failure<br>2. Report success<br>*Incoming Interface: Result.failure*<br>*Outgoing Interface: Result.success* | 1. map to Failure(RequestFailed): no error, no sign-in prompt, no retry; the next trigger is the next cold start or 24 hours after this start<br>2. Renew the 24-hour chain<br>3. Return the failure<br>*Interface: Result.failure*<br>*Interface: WorkManager.enqueueUniqueWork* | — | — | 1. Replace the pending work (only the worker that is finishing is replaced)<br>2. Mark the work finished<br>*Interface: WorkManager.enqueueUniqueWork*<br>*Interface: Result.success* | — |
| → Output State | — | Failure(RequestFailed), silent | No retry | — | — | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_008

#### Sequence: LD_DictSync_UC_001_SQ_008 — Keep the current version when the request fails   (Scenario: LD_DictSync_UC_001_SC_EXCEPTION_002)
Participants: P1=DictSyncWorker · P2=DictionarySyncManager · P3=DictDeltaClient · P4=AppDispatchers · P5=WorkManager · P6=dict-delta
Input States: DictionarySyncManager = Idle, last check start T0 (due); DictionaryStore = Active version 12; DictDeltaClient = Request in flight; dict-delta = No reply or error status
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | WorkManager | DictSyncWorker | DictSyncWorker.doWork() | — → ListenableWorker.Result | sync |  | Trigger: System; the 24-hour work is due; thread=WorkManager executor |
| 1.1 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | TIMER_24H; variant (a) offline stops at the gate, see LD_DictSync_UC_001_SQ_005 |
| 1.1.1 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_002] | Steps 1.1.1 to 1.1.9 only: single-flight lock, gate, due check and check start as in the 24-hour scenario (its request, verify and chain renewal are not repeated) |
| 1.1.2 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 1.1.2.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.1.2.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; thread=Dispatchers.IO |
| 1.1.2.3 | DictDeltaClient | DictDeltaClient | dict-delta does not answer: the client cancels at the timeout and maps RequestFailed(null) (internal) | — | self | alt [no reply before the timeout (b)] | no response arrives |
| 1.1.2.3.1 | — | — | — | — | — | else [HTTP 401, 429 or 5xx (c, d, e)] | the server answers with an error status; the client maps RequestFailed(status) |
| 1.1.2.3.2 | — | — | — | — | — | end |  |
| 1.1.3 | DictionarySyncManager | DictionarySyncManager | map to Failure(RequestFailed): no error, no sign-in prompt, no retry; the next trigger is the next cold start or 24 hours after this start (internal) | — | self |  | Output: DictionaryStore = active version 12; the chain is renewed next (A-F12-201) |
| 1.1.4 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from the check start; last act of the TIMER_24H check, so the REPLACE only replaces the worker that is finishing (A-F12-201) |
| 1.1.5 | DictionarySyncManager | DictSyncWorker | Result.failure(RequestFailed) | — | return |  | outcome returned to the worker |
| 1.2 | DictSyncWorker | WorkManager | Result.success() | — | return |  | always success: no WorkManager retry |

##### 3.1.2.4.3 Roll Back When the Local Database Cannot Be Written

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_DictSync_UC_001_SQ_009<br>
**Description:** The apply of the verified delta fails in Room; the transaction rolls back, the version stays 12, one log entry is recorded and nothing is shown. Trigger: System

| Step | DictSyncWorker | DictionarySyncManager | DictDeltaClient | DictionaryStore | DictDao | DictionaryVerifier | TechLogStore | AppDispatchers | LiveActivityGate | WorkManager | dict-delta | DictServerDb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Idle, last check start T0 (due) | — | Active version 12 | Database not writable | — | Idle | — | — | — | — | — |
| 1. The 24-hour work is due | 1. Run the worker<br>2. Request the check<br>*Incoming Interface: DictSyncWorker.doWork*<br>*Outgoing Interface: DictionarySyncManager.sync* | Receive the trigger TIMER_24H<br>*Interface: DictionarySyncManager.sync* | — | — | — | — | — | — | — | Start the worker<br>*Interface: DictSyncWorker.doWork* | — | — |
| 2. Request the delta | — | Request the delta<br>*Interface: DictDeltaClient.fetchDelta* | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Send the request with the local version only<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | — | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | 1. Receive the anonymous request<br>2. Read the latest published version<br>3. Read the published rows after the version<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.latestVersion*<br>*Outgoing Interface: DictServerDb.readDelta* | 1. Return version and checksum<br>2. Return the published delta rows<br>*Interface: DictServerDb.latestVersion*<br>*Interface: DictServerDb.readDelta* |
| 3. Verify the checksum | — | 1. Read the local content<br>2. Pick the Default dispatcher<br>3. Verify the delta before any write<br>*Interface: DictionaryStore.content*<br>*Interface: AppDispatchers.default*<br>*Interface: DictionaryVerifier.verify* | — | 1. Return the complete local content<br>2. Pick the IO dispatcher<br>3. Read the banned-term rows<br>4. Read the mandatory-phrase rows<br>*Incoming Interface: DictionaryStore.content*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.bannedTerms*<br>*Outgoing Interface: DictDao.mandatoryPhrases* | Return the rows<br>*Interface: DictDao.bannedTerms*<br>*Interface: DictDao.mandatoryPhrases* | Rebuild the target version and compare the SHA-256<br>*Interface: DictionaryVerifier.verify* | — | Return the dispatcher<br>*Interface: AppDispatchers.io*<br>*Interface: AppDispatchers.default* | — | — | — | — |
| 4. Apply the delta | — | 1. Re-check the live flag<br>2. Apply the verified delta<br>*Interface: LiveActivityGate.isLive*<br>*Interface: DictionaryStore.applyDelta* | — | 1. Receive the verified delta<br>2. Pick the IO dispatcher<br>3. Write the rows and the version row<br>4. return Result.failure(StorageFailed(14)); activeVersion and the snapshot cache are not changed<br>*Incoming Interface: DictionaryStore.applyDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDao.applyDelta* | Throw and roll back<br>*Interface: DictDao.applyDelta* | — | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 5. Roll back and log | 1. Receive the failure<br>2. Report success<br>*Incoming Interface: Result.failure*<br>*Outgoing Interface: Result.success* | 1. discard the verified delta and log the failure<br>2. Write one technical log entry<br>3. map to Failure(StorageFailed(14)); no error is shown to the user<br>4. Renew the 24-hour chain<br>5. Return the failure<br>*Interface: TechLogStore.append*<br>*Interface: Result.failure*<br>*Interface: WorkManager.enqueueUniqueWork* | — | — | — | — | Store one technical log entry (source dictsync); the write may fail too and the manager ignores that<br>*Interface: TechLogStore.append* | — | — | 1. Replace the pending work (only the worker that is finishing is replaced)<br>2. Mark the work finished<br>*Interface: WorkManager.enqueueUniqueWork*<br>*Interface: Result.success* | — | — |
| → Output State | — | Failure(StorageFailed(14)) | — | Unchanged at 12 | Transaction rolled back; 0 rows changed | — | Entry APPLY_FAILED, version 14 requested (kept by TechLogStore; may be lost when the storage is full) | — | — | — | — | — |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_001_SQ_009

#### Sequence: LD_DictSync_UC_001_SQ_009 — Roll back when the local database cannot be written   (Scenario: LD_DictSync_UC_001_SC_EXCEPTION_003)
Participants: P1=DictSyncWorker · P2=DictionarySyncManager · P3=DictDeltaClient · P4=DictionaryStore · P5=DictDao · P6=DictionaryVerifier · P7=TechLogStore · P8=AppDispatchers · P9=LiveActivityGate · P10=WorkManager · P11=dict-delta · P12=DictServerDb
Input States: DictionarySyncManager = Idle, last check start T0 (due); DictionaryStore = Active version 12; DictDao = Database not writable; TechLogStore = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | WorkManager | DictSyncWorker | DictSyncWorker.doWork() | — → ListenableWorker.Result | sync |  | Trigger: System; the 24-hour work is due; thread=WorkManager executor |
| 1.1 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | TIMER_24H |
| 1.1.1 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_002] | Steps 1.1.1 to 1.1.9 only: single-flight lock, gate, due check and check start as in the 24-hour scenario (its request, verify and chain renewal are not repeated) |
| 1.1.2 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12 |
| 1.1.2.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.1.2.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | POST with header apikey only; no user JWT, no user data; thread=Dispatchers.IO |
| 1.1.2.2.1 | dict-delta | DictServerDb | DictServerDb.latestVersion() | — → DictVersionRecord? | sync |  | highest published version and its checksum |
| 1.1.2.2.2 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | 2 banned terms; checksum correct |
| 1.1.3 | DictionarySyncManager | DictionaryStore | DictionaryStore.content() | — → DictContent | sync |  | complete local dictionary including removed rows |
| 1.1.3.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for Room reads |
| 1.1.3.2 | DictionaryStore | DictDao | DictDao.bannedTerms() | — → List<BannedTermEntity> | sync |  | thread=Dispatchers.IO |
| 1.1.3.3 | DictionaryStore | DictDao | DictDao.mandatoryPhrases() | — → List<MandatoryPhraseEntity> | sync |  | thread=Dispatchers.IO |
| 1.1.4 | DictionarySyncManager | AppDispatchers | AppDispatchers.default() | — → CoroutineDispatcher | sync |  | dispatcher for the checksum calculation |
| 1.1.5 | DictionarySyncManager | DictionaryVerifier | DictionaryVerifier.verify(current, delta, targetVersion, expectedChecksum) | DictContent, DictDeltaPayload, Int, String → Result<VerifiedDelta> | sync |  | thread=Dispatchers.Default; checksum equals: Result.success(VerifiedDelta) |
| 1.1.6 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: re-check before the write |
| 1.1.7 | DictionarySyncManager | DictionaryStore | DictionaryStore.applyDelta(delta) | VerifiedDelta → Result<Int> | sync |  | thread=Dispatchers.IO |
| 1.1.7.1 | DictionaryStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the transaction |
| 1.1.7.2 | DictionaryStore | DictDao | DictDao.applyDelta(meta, banned, mandatory) | DictMetaEntity, List<BannedTermEntity>, List<MandatoryPhraseEntity> → Unit | sync |  | storage full: the write throws and Room rolls back the transaction |
| 1.1.7.3 | DictionaryStore | DictionaryStore | return Result.failure(StorageFailed(14)); activeVersion and the snapshot cache are not changed (internal) | — | self |  | 0 rows changed |
| 1.1.8 | DictionarySyncManager | DictionarySyncManager | discard the verified delta and log the failure (internal) | — | self | alt [applyDelta returned StorageFailed] | local version stays 12 |
| 1.1.8.1 | DictionarySyncManager | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source dictsync, message APPLY_FAILED v14; event and version only; the write may fail too when the storage is full: append returns Unit, the manager ignores a failure and any in-memory buffering is the concern of TechLogStore (F01, A-F12-204) |
| 1.1.8.2 | DictionarySyncManager | DictionarySyncManager | map to Failure(StorageFailed(14)); no error is shown to the user (internal) | — | self |  | Output: DictionaryStore = active version 12 |
| 1.1.8.3 | — | — | — | — | — | end |  |
| 1.1.9 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from the check start; last act of the TIMER_24H check, so the REPLACE only replaces the worker that is finishing (A-F12-201) |
| 1.1.10 | DictionarySyncManager | DictSyncWorker | Result.failure(StorageFailed(14)) | — | return |  | outcome returned to the worker |
| 1.2 | DictSyncWorker | WorkManager | Result.success() | — | return |  | always success: no WorkManager retry |

---

### 3.1.3 DictSync – Defer Dictionary Update While a Live Session Is in Progress

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DictSync_UC_002<br>
**Description:** The SW shall not synchronize the dictionary while a live session is in progress, shall run the skipped sync check after the session leaves the live state, and shall apply a newer dictionary version from the next session onward.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Skip the Sync Check While a Live Session Is in Progress

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_DictSync_UC_002_SQ_001<br>
**Description:** The 24-hour work fires during LIVE; the manager sees the live flag, sends no request and sets the pending marker, so the running session keeps version 12. Trigger: System

| Step | DictSyncWorker | DictionarySyncManager | DictSyncStateStore | LiveActivityGate | WorkManager | DataStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Idle | pending = false | isLive = true (LIVE) | Unique work due | — |
| 1. The 24-hour work is due during LIVE | 1. Run the worker<br>2. Request the check<br>*Incoming Interface: DictSyncWorker.doWork*<br>*Outgoing Interface: DictionarySyncManager.sync* | 1. Receive the trigger TIMER_24H<br>2. take the single-flight lock; no other check runs<br>*Interface: DictionarySyncManager.sync* | — | — | Start the worker<br>*Interface: DictSyncWorker.doWork* | — |
| 2. Stop at the gate | — | Read the live flag<br>*Interface: LiveActivityGate.isLive* | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — |
| 3. Set the pending marker | — | 1. Set the pending marker<br>2. Renew the 24-hour chain<br>*Interface: DictSyncStateStore.setPending*<br>*Interface: WorkManager.enqueueUniqueWork* | 1. Receive the marker value<br>2. Write the marker<br>*Incoming Interface: DictSyncStateStore.setPending*<br>*Outgoing Interface: DataStore.updateData* | — | Replace the pending work (only the worker that is finishing is replaced)<br>*Interface: WorkManager.enqueueUniqueWork* | Persist the preference<br>*Interface: DataStore.updateData* |
| 4. Finish | 1. Receive the outcome<br>2. Report success<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: Result.success* | 1. return Skipped(LIVE): no request, the local version stays 12 and the rules of the running session are not touched<br>2. Return the outcome<br>*Interface: Result.success* | — | — | Mark the work finished<br>*Interface: Result.success* | — |
| → Output State | — | Skipped(LIVE) | pending = true | Session unchanged | — | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_002_SQ_001

#### Sequence: LD_DictSync_UC_002_SQ_001 — Skip the sync check while a live session is in progress   (Scenario: LD_DictSync_UC_002_SC_MAIN_001)
Participants: P1=DictSyncWorker · P2=DictionarySyncManager · P3=DictSyncStateStore · P4=LiveActivityGate · P5=WorkManager · P6=DataStore
Input States: WorkManager = Unique work due; DictionarySyncManager = Idle; LiveActivityGate = isLive = true (LIVE); DictionaryStore = Active version 12; DictSyncStateStore = pending = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | WorkManager | DictSyncWorker | DictSyncWorker.doWork() | — → ListenableWorker.Result | sync |  | Trigger: System; 24 hours after the previous start, session in LIVE; thread=WorkManager executor |
| 1.1 | DictSyncWorker | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | TIMER_24H |
| 1.1.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 1.1.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value true: LIVE, no request to dict-delta |
| 1.1.3 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.setPending(pending) | Boolean → Unit | sync |  | pending = true: one catch-up check after the session ends |
| 1.1.3.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key pending |
| 1.1.4 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay 24 h from now: no check started, so the chain is renewed here and the pending marker stays set (A-F12-201) |
| 1.1.5 | DictionarySyncManager | DictionarySyncManager | return Skipped(LIVE): no request, the local version stays 12 and the rules of the running session are not touched (internal) | — | self |  | the session keeps the rules index that PreCheckService loaded from version 12 |
| 1.1.6 | DictionarySyncManager | DictSyncWorker | Result.success(Skipped(LIVE)) | — | return |  | outcome returned to the worker |
| 1.2 | DictSyncWorker | WorkManager | Result.success() | — | return |  | always success |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Abort an In-Flight Sync When the Session Enters LIVE

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DictSync_UC_002_SQ_002<br>
**Description:** A check is downloading a delta in PRECHECK; when the live flag turns true the manager cancels the job, applies nothing and sets the pending marker. Trigger: System

| Step | DictionarySyncManager | DictDeltaClient | DictSyncStateStore | AppDispatchers | LiveActivityGate | DataStore | dict-delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Check running (downloading) | Request in flight | pending = false | — | isLive = false (PRECHECK) | — | — |
| 1. A check is downloading | 1. Receive the trigger APP_START<br>2. Request the delta<br>*Incoming Interface: DictionarySyncManager.sync*<br>*Outgoing Interface: DictDeltaClient.fetchDelta* | 1. Receive the request<br>2. Pick the IO dispatcher<br>3. Download the delta<br>*Incoming Interface: DictDeltaClient.fetchDelta*<br>*Outgoing Interface: AppDispatchers.io*<br>*Outgoing Interface: DictDeltaFunction.invoke* | — | Return the dispatcher<br>*Interface: AppDispatchers.io* | — | — | Stream the delta<br>*Interface: DictDeltaFunction.invoke* |
| 2. The session enters LIVE | 1. Receive true from the collector<br>2. Cancel the download<br>3. apply nothing: DictionaryStore.applyDelta is not called and the local version stays 12<br>*Interface: LiveActivityGate.isLive* | Drop the partial delta<br>*Interface: Not needed* | — | — | Emit true when LIVE starts<br>*Interface: LiveActivityGate.isLive* | — | — |
| 3. Set the pending marker | Set the pending marker<br>*Interface: DictSyncStateStore.setPending* | — | 1. Receive the marker value<br>2. Write the marker<br>*Incoming Interface: DictSyncStateStore.setPending*<br>*Outgoing Interface: DataStore.updateData* | — | — | Persist the preference<br>*Interface: DataStore.updateData* | — |
| 4. Finish | Return the failure<br>*Interface: Result.failure* | — | — | — | — | — | — |
| → Output State | Failure(Aborted) | Request cancelled | pending = true | — | — | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_002_SQ_002

#### Sequence: LD_DictSync_UC_002_SQ_002 — Abort an in-flight sync when the session enters LIVE   (Scenario: LD_DictSync_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=DictionarySyncManager · P3=DictDeltaClient · P4=DictSyncStateStore · P5=AppDispatchers · P6=LiveActivityGate · P7=DataStore · P8=dict-delta
Input States: DictionarySyncManager = Check running (downloading); DictDeltaClient = Request in flight; DictionaryStore = Active version 12; LiveActivityGate = isLive = false (PRECHECK); DictSyncStateStore = pending = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | DictionarySyncManager | DictionarySyncManager.sync(trigger) | DictSyncTrigger → Result<DictSyncOutcome> | sync |  | Trigger: System; a check started while the session was in PRECHECK |
| 1.1 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_001] | Steps 2.1 to 2.7 only: single-flight lock, gate and check start (APP_START renews the chain at the start) as in the main sequence; isLive = false in PRECHECK |
| 1.2 | DictionarySyncManager | DictDeltaClient | DictDeltaClient.fetchDelta(sinceVersion) | Int → Result<DictDeltaResponse> | sync |  | sinceVersion = 12; the delta is partly received |
| 1.2.1 | DictDeltaClient | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | dispatcher for the HTTPS call |
| 1.2.2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | download in progress; thread=Dispatchers.IO |
| 2 | LiveActivityGate | DictionarySyncManager | LiveActivityGate.isLive() | — → Boolean | async |  | Trigger: System; the user starts LIVE; collector emits true; thread=Dispatchers.Default |
| 2.1 | DictionarySyncManager | DictDeltaClient | cancel the in-flight request | — | destroy |  | coroutine cancelled; the partly received delta is discarded |
| 2.2 | DictionarySyncManager | DictionarySyncManager | apply nothing: DictionaryStore.applyDelta is not called and the local version stays 12 (internal) | — | self |  | Output: DictionaryStore = active version 12 |
| 2.3 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.setPending(pending) | Boolean → Unit | sync |  | pending = true: catch-up after the session ends |
| 2.3.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key pending |
| 3 | DictionarySyncManager | System | Result.failure(Aborted) | — | return |  | the first call ends as aborted; nothing is shown |

##### 3.1.3.2.2 Run the Pending Sync Check After the Session Ends

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DictSync_UC_002_SQ_003<br>
**Description:** When the live flag turns false with the pending marker set, the manager clears the marker once and runs exactly one POST_LIVE check that applies version 14. Trigger: System

| Step | DictionarySyncManager | DictSyncStateStore | NetworkMonitor | DictionaryStore | LiveActivityGate | TimeSource | DataStore | WorkManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Collector active | pending = true | — | Active version 12 | isLive = true, then false | — | — | — |
| 1. The session ends | Receive false from the collector<br>*Interface: LiveActivityGate.isLive* | — | — | — | Emit false when the session ends<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 2. Consume the marker once | Read the pending marker<br>*Interface: DictSyncStateStore.state* | Return the state<br>*Interface: DictSyncStateStore.state* | — | — | — | — | — | — |
| 3. Run one check | 1. start the catch-up check with the trigger POST_LIVE on the manager scope<br>2. take the single-flight lock; no other check runs<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. Pass the gate | 1. Read the live flag<br>2. Read the network flag<br>*Interface: LiveActivityGate.isLive*<br>*Interface: NetworkMonitor.isOnline* | — | Return the network flag<br>*Interface: NetworkMonitor.isOnline* | — | Return the live flag<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 5. Clear the marker | Clear the pending marker<br>*Interface: DictSyncStateStore.setPending* | 1. Receive the marker value<br>2. Write the marker<br>*Incoming Interface: DictSyncStateStore.setPending*<br>*Outgoing Interface: DataStore.updateData* | — | — | — | — | Persist the preference<br>*Interface: DataStore.updateData* | — |
| 6. Start the check | 1. Read the local version<br>2. Read the current time<br>3. Store the check start time<br>4. Renew the 24-hour chain<br>*Interface: DictionaryStore.activeVersion*<br>*Interface: TimeSource.nowMs*<br>*Interface: DictSyncStateStore.markCheckStarted*<br>*Interface: WorkManager.enqueueUniqueWork* | 1. Receive the start time and write it<br>2. Write the start time<br>*Incoming Interface: DictSyncStateStore.markCheckStarted*<br>*Outgoing Interface: DataStore.updateData* | — | Return the active version<br>*Interface: DictionaryStore.activeVersion* | — | Return the time<br>*Interface: TimeSource.nowMs* | Persist the preference<br>*Interface: DataStore.updateData* | Replace the pending work<br>*Interface: WorkManager.enqueueUniqueWork* |
| 7. Request, verify and apply | Request the delta, verify the checksum and apply it as steps 5 to 7 of LD_DictSync_UC_001_SC_MAIN_001 (delta 12 to 14) | — | — | — | — | — | — | — |
| 8. Finish | map the result to Applied(12, 14); the ended session record keeps dict_version 12 because this function never writes live_sessions<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Applied(12, 14); exactly one check | pending = false | — | Active version 14 | Session record keeps dict_version 12 (not written by this function) | — | — | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_002_SQ_003

#### Sequence: LD_DictSync_UC_002_SQ_003 — Run the pending sync check after the session ends   (Scenario: LD_DictSync_UC_002_SC_ALTERNATE_002)
Participants: P1=DictionarySyncManager · P2=DictSyncStateStore · P3=NetworkMonitor · P4=DictionaryStore · P5=LiveActivityGate · P6=TimeSource · P7=DataStore · P8=WorkManager
Input States: LiveActivityGate = isLive = true, then false; DictionarySyncManager = Collector active; DictSyncStateStore = pending = true; DictionaryStore = Active version 12; dict-delta = Latest published version 14
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | LiveActivityGate | DictionarySyncManager | LiveActivityGate.isLive() | — → Boolean | async |  | Trigger: System; the user ends the live session; collector emits false; thread=Dispatchers.Default |
| 1.1 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.state() | — → Flow<DictSyncState> | sync |  | first value: pending = true |
| 1.2 | DictionarySyncManager | DictionarySyncManager | start the catch-up check with the trigger POST_LIVE on the manager scope (internal) | — | self |  | single check; a second false emission finds pending = false and does nothing |
| 1.2.1 | DictionarySyncManager | DictionarySyncManager | take the single-flight lock; no other check runs (internal) | — | self |  | a second trigger would return Skipped(IN_PROGRESS) |
| 1.2.2 | DictionarySyncManager | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: not live |
| 1.2.3 | DictionarySyncManager | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: online; offline would end the call with Failure(Offline) with the marker still set, and the 24-hour link then acts as the catch-up (A-F12-217) |
| 1.2.4 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.setPending(pending) | Boolean → Unit | sync |  | pending = false: cleared after the live and network gates passed and before the check starts, so that exactly one catch-up check runs (A-F12-122); an offline end of the session would have kept the marker (A-F12-217) |
| 1.2.4.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key pending |
| 1.2.5 | DictionarySyncManager | DictionaryStore | DictionaryStore.activeVersion() | — → StateFlow<Int> | sync |  | value 12 |
| 1.2.6 | DictionarySyncManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | start time of this check |
| 1.2.7 | DictionarySyncManager | DictSyncStateStore | DictSyncStateStore.markCheckStarted(startMs) | Long → Unit | sync |  | stored before the request is sent: the next 24-hour period starts here |
| 1.2.7.1 | DictSyncStateStore | DataStore | DataStore.updateData(transform) | PreferencesTransform → Preferences | sync |  | thread=Dispatchers.IO; key lastCheckStartMs |
| 1.2.8 | DictionarySyncManager | WorkManager | WorkManager.enqueueUniqueWork(uniqueWorkName, existingWorkPolicy, request) | String, ExistingWorkPolicy, OneTimeWorkRequest → Operation | sync |  | REPLACE, constraint CONNECTED, delay due in 24 h from this start |
| 1.2.9 | — | — | — | — | — | ref [LD_DictSync_UC_001_SQ_001] | Steps 2.8 to 2.13 only: request, verify and apply as in the main sequence (its lock, gate, check start and chain renewal are not repeated): delta 12 to 14, same checksum |
| 1.2.10 | DictionarySyncManager | DictionarySyncManager | map the result to Applied(12, 14); the ended session record keeps dict_version 12 because this function never writes live_sessions (internal) | — | self |  | Output: DictionaryStore = active version 14 |

##### 3.1.3.2.3 Use the New Version for the Next Session

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_DictSync_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_DictSync_UC_002_SQ_004<br>
**Description:** When the user creates a new session the rules loader reads the snapshot of the active version 14 and the new session records that version; the earlier session keeps version 12. No sync is requested by this action (A-F12-203). Trigger: Touch

| Step | SessionRulesLoader | DictionaryStore |
| --- | --- | --- |
| Input State | Loading the rules of a new session | Active version 14 |
| 1. Create a session | Receive the create action of S04 (the F02 use case resolves the rules of the new session) | — |
| 2. Read the snapshot | Read the dictionary of the new session<br>*Interface: DictionaryStore.snapshot* | 1. Wait for the first load (already done)<br>2. Return the snapshot of version 14<br>*Interface: DictionaryStore.snapshot* |
| 3. Record the version | record dictVersion = 14 (the `version` of the snapshot) in the new session record; the earlier session keeps 12 and is not read or written<br>*Interface: Not needed* | — |
| → Output State | New session records dict_version 14; earlier session keeps 12 | Unchanged at 14 |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictSync_UC_002_SQ_004

#### Sequence: LD_DictSync_UC_002_SQ_004 — Use the new version for the next session   (Scenario: LD_DictSync_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=SessionRulesLoader · P3=DictionaryStore
Input States: SessionRulesLoader = Loading the rules of a new session; DictionaryStore = Active version 14
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SessionRulesLoader | tap the button that creates a session | — | async |  | Trigger: Touch; S04; the F02 use case resolves the rules of the new session and does not call sync |
| 1.1 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | version 14 rows, allowlist and mandatory phrases for the new session; the snapshot carries its version, so no second read of activeVersion is needed |
| 1.2 | SessionRulesLoader | SessionRulesLoader | record dictVersion = 14 (the version of the snapshot) in the new session record; the earlier session keeps 12 and is not read or written (internal) | — | self |  | Output: SessionRulesLoader = new session records dict_version 14 |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 DictAdmin – Maintain Draft Dictionary Entries

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DictAdmin_UC_001<br>
**Description:** The SW shall allow only an Admin with the role admin to create and delete draft banned terms and draft mandatory phrases, and shall deny every write to the dictionary tables by a caller without the role admin.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Create a Draft Banned Term

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_DictAdmin_UC_001_SQ_001<br>
**Description:** The admin saves a new banned term in Studio; it is stored as a draft with no version_added and is not returned by dict-delta. Trigger: Touch

| Step | DictDeltaClient | dict-delta | DictServerDb | SupabaseStudio |
| --- | --- | --- | --- | --- |
| Input State | — | — | Role admin signed in; entry new | Table editor of banned_terms open |
| 1. Save the draft | — | — | 1. Receive the insert<br>2. RLS policy: the caller holds the role admin, the write is allowed<br>3. set status DRAFT, assign the id, keep version_added and version_removed empty; check severity 1 to 3 and match_mode<br>4. Return the reference<br>*Incoming Interface: DictServerDb.insertEntry*<br>*Outgoing Interface: Result.success* | 1. Receive the admin action<br>2. Insert the row<br>3. Show the new row<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: DictServerDb.insertEntry* |
| 2. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | Return only published rows<br>*Interface: DictServerDb.readDelta* | — |
| → Output State | — | Draft row not returned | 1 new row, status DRAFT, version_added empty | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_001_SQ_001

#### Sequence: LD_DictAdmin_UC_001_SQ_001 — Create a draft banned term   (Scenario: LD_DictAdmin_UC_001_SC_MAIN_001)
Participants: P1=Admin · P2=DictDeltaClient · P3=dict-delta · P4=DictServerDb · P5=SupabaseStudio
Input States: SupabaseStudio = Table editor of banned_terms open; DictServerDb = Role admin signed in, entry new
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | save a new row in banned_terms | — | async |  | Trigger: Touch; Supabase Studio; phrase trị dứt điểm, severity 3, match_mode exact_syllable |
| 1.1 | SupabaseStudio | DictServerDb | DictServerDb.insertEntry(entry) | DictEntryDraft → Result<DictEntryRef> | sync |  | table BANNED_TERMS; fields as entered; source_ref text |
| 1.1.1 | DictServerDb | DictServerDb | RLS policy: the caller holds the role admin, the write is allowed (internal) | — | self |  | policy on the table itself (LD_NFR_SECURITY_004) |
| 1.1.2 | DictServerDb | DictServerDb | set status DRAFT, assign the id, keep version_added and version_removed empty; check severity 1 to 3 and match_mode (internal) | — | self |  | Output: DictServerDb = entry status DRAFT |
| 1.1.3 | DictServerDb | SupabaseStudio | Result.success(DictEntryRef) | — | return |  | the draft is identified by table and id |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | only rows with status PUBLISHED: the draft row is not in the delta |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Create a Draft Mandatory Phrase

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DictAdmin_UC_001_SQ_002<br>
**Description:** The admin saves a mandatory phrase; the text is stored exactly as entered, as a draft that dict-delta does not return. Trigger: Touch

| Step | DictDeltaClient | dict-delta | DictServerDb | SupabaseStudio |
| --- | --- | --- | --- | --- |
| Input State | — | — | Role admin signed in; entry new | Table editor of mandatory_phrases open |
| 1. Save the draft | — | — | 1. Receive the insert<br>2. RLS policy: the caller holds the role admin, the write is allowed<br>3. store the phrase text exactly as entered (no trim, no case or accent change) with its platform, status DRAFT, version columns empty<br>4. Return the reference<br>*Incoming Interface: DictServerDb.insertEntry*<br>*Outgoing Interface: Result.success* | 1. Receive the admin action<br>2. Insert the row<br>3. Show the new row<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: DictServerDb.insertEntry* |
| 2. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | Return only published rows<br>*Interface: DictServerDb.readDelta* | — |
| → Output State | — | Draft row not returned | 1 new row, status DRAFT, phrase unchanged, version columns empty | — |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_001_SQ_002

#### Sequence: LD_DictAdmin_UC_001_SQ_002 — Create a draft mandatory phrase   (Scenario: LD_DictAdmin_UC_001_SC_ALTERNATE_001)
Participants: P1=Admin · P2=DictDeltaClient · P3=dict-delta · P4=DictServerDb · P5=SupabaseStudio
Input States: SupabaseStudio = Table editor of mandatory_phrases open; DictServerDb = Role admin signed in, entry new
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | save a new row in mandatory_phrases | — | async |  | Trigger: Touch; Supabase Studio; category tpbvsk, platform all, trigger per_product, interval_min 15 |
| 1.1 | SupabaseStudio | DictServerDb | DictServerDb.insertEntry(entry) | DictEntryDraft → Result<DictEntryRef> | sync |  | table MANDATORY_PHRASES; phrase, platform and legal_basis as entered |
| 1.1.1 | DictServerDb | DictServerDb | RLS policy: the caller holds the role admin, the write is allowed (internal) | — | self |  | policy on the table itself (LD_NFR_SECURITY_004) |
| 1.1.2 | DictServerDb | DictServerDb | store the phrase text exactly as entered (no trim, no case or accent change), status DRAFT, version columns empty (internal) | — | self |  | Output: DictServerDb = entry status DRAFT |
| 1.1.3 | DictServerDb | SupabaseStudio | Result.success(DictEntryRef) | — | return |  | the draft is identified by table and id |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | only rows with status PUBLISHED: the draft phrase is not in the delta |

##### 3.1.4.2.2 Delete a Draft Entry

###### 3.1.4.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DictAdmin_UC_001_SQ_003<br>
**Description:** The admin deletes a draft row; only the draft disappears and every published row stays. Trigger: Touch

| Step | DictDeltaClient | dict-delta | DictServerDb | SupabaseStudio |
| --- | --- | --- | --- | --- |
| Input State | — | — | Draft row and at least 1 published row | Draft row selected |
| 1. Delete the draft | — | — | 1. Receive the delete<br>2. RLS policy: the caller holds the role admin, the write is allowed<br>3. the status is DRAFT: delete the row; a row with status PUBLISHED would be refused by the immutability trigger (A-F12-131)<br>4. Return success<br>*Incoming Interface: DictServerDb.deleteDraft*<br>*Outgoing Interface: Result.success* | 1. Receive the admin action<br>2. Delete the row<br>3. Show the row removed<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: DictServerDb.deleteDraft* |
| 2. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | Return only published rows<br>*Interface: DictServerDb.readDelta* | — |
| → Output State | — | Published rows still returned | Draft row deleted; published rows unchanged | — |

###### 3.1.4.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_001_SQ_003

#### Sequence: LD_DictAdmin_UC_001_SQ_003 — Delete a draft entry   (Scenario: LD_DictAdmin_UC_001_SC_ALTERNATE_002)
Participants: P1=Admin · P2=DictDeltaClient · P3=dict-delta · P4=DictServerDb · P5=SupabaseStudio
Input States: SupabaseStudio = Draft row selected; DictServerDb = Draft row and at least 1 published row
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | delete the draft row of banned_terms | — | async |  | Trigger: Touch; Supabase Studio; phrase trị dứt điểm, status draft |
| 1.1 | SupabaseStudio | DictServerDb | DictServerDb.deleteDraft(ref) | DictEntryRef → Result<Unit> | sync |  | table BANNED_TERMS; the id of the draft |
| 1.1.1 | DictServerDb | DictServerDb | RLS policy: the caller holds the role admin, the write is allowed (internal) | — | self |  | policy on the table itself (LD_NFR_SECURITY_004) |
| 1.1.2 | DictServerDb | DictServerDb | the status is DRAFT: delete the row; a row with status PUBLISHED would be refused by the immutability trigger (A-F12-131) (internal) | — | self |  | Output: DictServerDb = 1 row fewer |
| 1.1.3 | DictServerDb | SupabaseStudio | Result.success(Unit) | — | return |  | published rows unchanged |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | published rows are returned unchanged |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Deny a Dictionary Write by a Caller Without the Admin Role

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_DictAdmin_UC_001_SQ_004<br>
**Description:** A signed-in non-admin user or an anonymous caller tries a write through the REST API; RLS denies it and no row changes. Trigger: System

| Step | DictServerDb |
| --- | --- |
| Input State | RLS enabled on 3 tables; no policy for other roles |
| 1. Try to write | Receive the insert<br>*Interface: DictServerDb.insertEntry* |
| 2. RLS denies the write | RLS: no policy for the role authenticated without the admin claim: the insert is denied<br>*Interface: Not needed* |
| 3. Return the denial | Return the denial<br>*Interface: Result.failure* |
| → Output State | 0 rows inserted, updated or deleted; denial returned |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_001_SQ_004

#### Sequence: LD_DictAdmin_UC_001_SQ_004 — Deny a dictionary write by a caller without the admin role   (Scenario: LD_DictAdmin_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=DictServerDb
Input States: DictServerDb = RLS enabled on 3 tables, no policy for other roles
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | DictServerDb | DictServerDb.insertEntry(entry) | DictEntryDraft → Result<DictEntryRef> | sync |  | Trigger: System; REST call of a caller without the role admin; update and delete are denied the same way (9 operations) |
| 1.1 | DictServerDb | DictServerDb | RLS: no policy for the role authenticated without the admin claim: the insert is denied (internal) | — | self | alt [signed-in user without the role admin] | 0 rows changed |
| 1.1.1 | — | — | — | — | — | else [anonymous caller] | RLS: no policy for the role anon: the insert is denied |
| 1.1.2 | — | — | — | — | — | end |  |
| 1.2 | DictServerDb | System | Result.failure(PermissionDenied) | — | return |  | tables unchanged; denial returned to the caller |

---

### 3.1.5 DictAdmin – Review Entry Against the Checklist

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DictAdmin_UC_002<br>
**Description:** The SW shall run the review checklist R1 to R12 on a draft entry and shall set the status reviewed when every applicable check passes, or the status rejected with the failed checks recorded when a check fails.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Mark a Banned Term as Reviewed

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_001<br>
**Description:** The review function runs R1 to R12 on a draft banned term with a tier 1 citation and sets it to reviewed. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft with a tier 1 citation | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Check the citation | — | R1 to R3, R8, R10: url and accessed_at present, clause present, tier 1 in force, no tier 3 source<br>*Interface: Not needed* | — |
| 3. Check duplicates and content | 1. Return 0 duplicates<br>2. Save the record and set the status<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview* | 1. Search active duplicates<br>2. R4 to R7, R9, R11, R12: phrase standard, match mode, replacement, rationale, no contradiction, no personal data, changelog data (add, reason, citation)<br>3. Write the review record<br>4. Return the review result<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REVIEWED; review record R1 to R12 passed | Result REVIEWED | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_001

#### Sequence: LD_DictAdmin_UC_002_SQ_001 — Mark a banned term as reviewed   (Scenario: LD_DictAdmin_UC_002_SC_MAIN_001)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft with a tier 1 citation
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term trị dứt điểm |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft, severity 3, tier 1 source, accessed_at present |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R1 to R3, R8, R10: url and accessed_at present, clause present, tier 1 in force, no tier 3 source (internal) | — | self |  | all passed |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.activeDuplicates(entry) | DictEntryRecord → List<DictEntryRecord> | sync |  | no effective published or reviewed row with the same normalized phrase, platform and category |
| 1.1.5 | DictReviewFunction | DictReviewFunction | R4 to R7, R9, R11, R12: phrase standard, match mode, replacement, rationale, no contradiction, no personal data, changelog data (add, reason, citation) (internal) | — | self |  | 12 of 12 passed |
| 1.1.6 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REVIEWED; R1 to R12 = passed; review_notes empty; changelog data = add, reason, citation |
| 1.1.7 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REVIEWED; 12 of 12 passed |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Mark a Mandatory Phrase as Reviewed

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_002<br>
**Description:** For a mandatory phrase the function runs R1 to R4 and R8 to R12, marks R5 to R7 not applicable and checks the phrase against the legal text verbatim. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft mandatory phrase, tier 1 citation | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Check the citation and the verbatim text | — | R1 to R3, R8, R10 on the legal basis; R4: the phrase equals the legal text character for character<br>*Interface: Not needed* | — |
| 3. Check duplicates | 1. Return 0 duplicates<br>2. Save the record and set the status<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview* | 1. Search active duplicates<br>2. R9, R11, R12 checked; R5, R6 and R7 are marked not applicable for a mandatory phrase<br>3. Write the review record<br>4. Return the review result<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REVIEWED; 9 passed, 3 not applicable | Result REVIEWED | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_002

#### Sequence: LD_DictAdmin_UC_002_SQ_002 — Mark a mandatory phrase as reviewed   (Scenario: LD_DictAdmin_UC_002_SC_ALTERNATE_001)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft mandatory phrase, tier 1 citation
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft mandatory phrase of the category tpbvsk |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft mandatory phrase with legal_basis, tier 1 source |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R1 to R3, R8, R10 on the legal basis; R4: the phrase equals the legal text character for character (internal) | — | self |  | verbatim check, no normalization |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.activeDuplicates(entry) | DictEntryRecord → List<DictEntryRecord> | sync |  | no active mandatory phrase of the same category and platform |
| 1.1.5 | DictReviewFunction | DictReviewFunction | R9, R11, R12 checked; R5, R6 and R7 are marked not applicable for a mandatory phrase (internal) | — | self |  | 9 passed, 3 not applicable |
| 1.1.6 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REVIEWED; R1 to R4 and R8 to R12 passed; R5, R6, R7 not applicable |
| 1.1.7 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REVIEWED; 9 passed, 3 not applicable |

##### 3.1.5.2.2 Merge a Duplicate With the Effective Entry

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_003<br>
**Description:** A draft duplicates an effective published entry; the function merges them, keeps the highest severity, records it in review_notes and marks the published entry for removal. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft severity 3; effective published entry severity 2 | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Check the citation | — | R1 to R3, R8, R10 passed on the citation<br>*Interface: Not needed* | — |
| 3. Merge the duplicate | 1. Return 1 duplicate<br>2. Save the record and set the status<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview* | 1. Search active duplicates<br>2. merge into one draft: keep severity 3 (the higher of 2 and 3), set supersedes = the published entry id, write both severities in review_notes<br>3. Write the review record<br>4. Return the review result<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Merged draft REVIEWED with severity 3; published entry unchanged and linked for removal | Result REVIEWED with merge note | — |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_003

#### Sequence: LD_DictAdmin_UC_002_SQ_003 — Merge a duplicate with the effective entry   (Scenario: LD_DictAdmin_UC_002_SC_ALTERNATE_002)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft severity 3, effective published entry severity 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term thay thuốc |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft severity 3, tier 1 source |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R1 to R3, R8, R10 passed on the citation (internal) | — | self |  | all passed |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.activeDuplicates(entry) | DictEntryRecord → List<DictEntryRecord> | sync |  | 1 effective published entry: thay thuốc, severity 2, version_added 9 |
| 1.1.5 | DictReviewFunction | DictReviewFunction | merge into one draft: keep severity 3 (the higher of 2 and 3), set supersedes = the published entry id, write both severities in review_notes (internal) | — | self |  | BR-001: highest severity wins |
| 1.1.6 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REVIEWED; review_notes = merge with severities 2 and 3; the published row is not changed: the release that publishes the merged draft removes it |
| 1.1.7 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REVIEWED with merge note |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Accept a Severity 2 Entry Supported Only by a Tier 2 Source

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_004<br>
**Description:** A severity 2 draft with only a tier 2 source passes R1 to R12; the record keeps tier 2 and the maximum severity 2 allowed by the citation. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft severity 2; tier 2 source only | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Check the tier | 1. Return 0 duplicates<br>2. Save the record and set the status<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview* | 1. R3: severity 2 accepts a tier 2 source, so the rule is met; the maximum severity allowed by the citation is 2; R1, R2, R8, R10 passed<br>2. Search active duplicates<br>3. R4 to R7, R9, R11, R12 passed<br>4. Write the review record<br>5. Return the review result<br>*Interface: DictServerDb.activeDuplicates*<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REVIEWED; source tier 2; maximum severity 2 | Result REVIEWED | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_004

#### Sequence: LD_DictAdmin_UC_002_SQ_004 — Accept a severity 2 entry supported only by a tier 2 source   (Scenario: LD_DictAdmin_UC_002_SC_EDGE_001)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft severity 2, tier 2 source only
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term tốt nhất, severity 2 |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft severity 2, tier 2 source, no tier 1 source |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R3: severity 2 accepts a tier 2 source, so the rule is met; the maximum severity allowed by the citation is 2; R1, R2, R8, R10 passed (internal) | — | self |  | tier 2 only allows severity 2 or lower |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.activeDuplicates(entry) | DictEntryRecord → List<DictEntryRecord> | sync |  | no active duplicate |
| 1.1.5 | DictReviewFunction | DictReviewFunction | R4 to R7, R9, R11, R12 passed (internal) | — | self |  | 12 of 12 passed |
| 1.1.6 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REVIEWED; source tier 2; maximum severity allowed by the citation = 2 |
| 1.1.7 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REVIEWED; tier 2 |

#### 3.1.5.4 Exception Scenario

##### 3.1.5.4.1 Reject an Entry With a Missing, Unverifiable or Disallowed Citation

###### 3.1.5.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_005<br>
**Description:** The function rejects a draft whose citation is unusable and records the failed rule and UNKNOWN in review_notes. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft severity 2 with an unusable citation | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Find the failed rule | Save the record and set the status<br>*Interface: DictServerDb.saveReview* | 1. R1 fails: write R1 and UNKNOWN for the url in review_notes<br>2. Write the review record<br>3. Return the review result<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REJECTED; failed rule and UNKNOWN in review_notes; other drafts unchanged | Result REJECTED | — |

###### 3.1.5.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_005

#### Sequence: LD_DictAdmin_UC_002_SQ_005 — Reject an entry with a missing, unverifiable or disallowed citation   (Scenario: LD_DictAdmin_UC_002_SC_EXCEPTION_001)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft severity 2 with an unusable citation
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term with an unusable citation |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft severity 2; citation variants a to d |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R1 fails: write R1 and UNKNOWN for the url in review_notes (internal) | — | self | alt [(a) source_url missing or cannot be opened] | variant a |
| 1.1.3.1 | — | — | — | — | — | else [(b) source_clause missing] | R2 fails: write R2 and UNKNOWN for the clause |
| 1.1.3.2 | — | — | — | — | — | else [(c) two sources contradict each other] | R9 fails: write R9 and both sources |
| 1.1.3.3 | — | — | — | — | — | else [(d) the only source is tier 3 (blog or forum)] | R10 fails: write R10 and the source tier |
| 1.1.3.4 | — | — | — | — | — | end |  |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REJECTED; failed rule and UNKNOWN in review_notes; only this entry row changes |
| 1.1.5 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REJECTED; failed rule listed |

##### 3.1.5.4.2 Reject a Severity 3 Entry Without a Tier 1 Source in Force

###### 3.1.5.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_EXCEPTION_002<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_006<br>
**Description:** A severity 3 draft without a tier 1 source in force is rejected and review_notes states that severity 3 needs a tier 1 source in force. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft severity 3 without a tier 1 source in force | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Find the failed rule | Save the record and set the status<br>*Interface: DictServerDb.saveReview* | 1. R3 fails: severity 3 needs a tier 1 source in force; write R3 in review_notes<br>2. Write the review record<br>3. Return the review result<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REJECTED; failed rule R3 or R8 in review_notes | Result REJECTED | — |

###### 3.1.5.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_006

#### Sequence: LD_DictAdmin_UC_002_SQ_006 — Reject a severity 3 entry without a tier 1 source in force   (Scenario: LD_DictAdmin_UC_002_SC_EXCEPTION_002)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft severity 3 without a tier 1 source in force
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term trị dứt điểm, severity 3 |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft severity 3; citation variants a and b |
| 1.1.3 | DictReviewFunction | DictReviewFunction | R3 fails: severity 3 needs a tier 1 source in force; write R3 in review_notes (internal) | — | self | alt [(a) only a tier 2 citation] | variant a |
| 1.1.3.1 | — | — | — | — | — | else [(b) tier 1 source not yet in force or expired] | R8 fails: the effective date is later than the review date or the text expired; write R8 in review_notes |
| 1.1.3.2 | — | — | — | — | — | end |  |
| 1.1.4 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REJECTED; review_notes: severity 3 needs a tier 1 source in force; failed rule named |
| 1.1.5 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REJECTED; R3 or R8 |

##### 3.1.5.4.3 Reject an Entry With Invalid Content

###### 3.1.5.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_002_SC_EXCEPTION_003<br>
**Sequence ID:** LD_DictAdmin_UC_002_SQ_007<br>
**Description:** A draft with a wrong match mode, a forbidden replacement, an unsupported rationale or personal data is rejected with the failed rule recorded. Trigger: Touch

| Step | DictServerDb | DictReviewFunction | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Draft with a tier 1 citation and invalid content | Idle | SQL runner open |
| 1. Run the review | Return the entry<br>*Interface: DictServerDb.loadEntry* | 1. Receive the review request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>3. Read the draft and its citation<br>*Incoming Interface: DictReviewFunction.invoke*<br>*Outgoing Interface: DictServerDb.loadEntry* | 1. Receive the admin action<br>2. Call the review function<br>*Interface: DictReviewFunction.invoke* |
| 2. Check the content | Save the record and set the status<br>*Interface: DictServerDb.saveReview* | 1. citation rules R1 to R3, R8, R10 passed<br>2. R5 fails: fuzzy is allowed only from 4 syllables; write R5 in review_notes<br>3. Write the review record<br>4. Return the review result<br>*Interface: DictServerDb.saveReview*<br>*Interface: Result.success* | Show the result<br>*Interface: Result.success* |
| → Output State | Status REJECTED; failed rule R5, R6, R7 or R11 in review_notes | Result REJECTED | — |

###### 3.1.5.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_002_SQ_007

#### Sequence: LD_DictAdmin_UC_002_SQ_007 — Reject an entry with invalid content   (Scenario: LD_DictAdmin_UC_002_SC_EXCEPTION_003)
Participants: P1=Admin · P2=DictServerDb · P3=DictReviewFunction · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictReviewFunction = Idle; DictServerDb = Draft with a tier 1 citation and invalid content
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the review function for the draft | — | async |  | Trigger: Touch; Supabase Studio; draft banned term with invalid content |
| 1.1 | SupabaseStudio | DictReviewFunction | DictReviewFunction.invoke(request) | DictReviewRequest → Result<DictReviewResult> | sync |  | request = entry reference and reviewer id |
| 1.1.1 | DictReviewFunction | DictReviewFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictReviewFunction | DictServerDb | DictServerDb.loadEntry(ref) | DictEntryRef → DictEntryRecord? | sync |  | draft with a tier 1 citation; content variants a to e |
| 1.1.3 | DictReviewFunction | DictReviewFunction | citation rules R1 to R3, R8, R10 passed (internal) | — | self |  | the citation is usable |
| 1.1.4 | DictReviewFunction | DictReviewFunction | R5 fails: fuzzy is allowed only from 4 syllables; write R5 in review_notes (internal) | — | self | alt [(a, b) fuzzy mode on a phrase of fewer than 4 syllables] | BR-007 length rule |
| 1.1.4.1 | — | — | — | — | — | else [(c) replacement contains cam kết or đảm bảo] | R6 fails: write R6 in review_notes |
| 1.1.4.2 | — | — | — | — | — | else [(d) rationale claims a lawyer or an authority reviewed the entry] | R7 fails: the rationale goes beyond the source; write R7 |
| 1.1.4.3 | — | — | — | — | — | else [(e) rationale contains the personal phone number of a named person] | R11 fails: write R11 in review_notes |
| 1.1.4.4 | — | — | — | — | — | end |  |
| 1.1.5 | DictReviewFunction | DictServerDb | DictServerDb.saveReview(record) | DictReviewRecord → Result<Unit> | sync |  | status REJECTED; failed rule named in review_notes; other drafts unchanged |
| 1.1.6 | DictReviewFunction | SupabaseStudio | Result.success(DictReviewResult) | — | return |  | REJECTED; failed rule listed |

---

### 3.1.6 DictAdmin – Publish and Revise Dictionary Versions

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DictAdmin_UC_003<br>
**Description:** The SW shall publish a release of reviewed entries as a new dict_version with a checksum and a changelog, shall refuse a release that contains an entry without citation or an entry that is not reviewed, and shall remove or revise published entries only through a new release.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Publish a New Dictionary Version

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_DictAdmin_UC_003_SQ_001<br>
**Description:** The publish function turns 3 reviewed entries into version 14 with checksum and changelog in one transaction, and a later client request sees them. Trigger: Touch

| Step | DictDeltaClient | DictPublishFunction | DictServerDb | dict-delta | SupabaseStudio |
| --- | --- | --- | --- | --- | --- |
| Input State | — | Idle | Latest version 13; 3 reviewed entries | — | SQL runner open |
| 1. Publish the release | — | 1. Receive the publish request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>*Interface: DictPublishFunction.invoke* | — | — | 1. Receive the admin action<br>2. Call the publish function<br>*Interface: DictPublishFunction.invoke* |
| 2. Read the release | — | 1. Read the entries selected in the request<br>2. Read the published content<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | 1. Return the release entries<br>2. Return the content effective at the version<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | — | — |
| 3. Check the release | — | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source<br>*Interface: Not needed* | — | — | — |
| 4. Build the version | — | version = 13 + 1 = 14; merge the 3 entries into the content; canonical SHA-256 as 64 lowercase hex; changelog one line per entry<br>*Interface: Not needed* | — | — | — |
| 5. Commit the release | — | 1. Commit the release<br>2. Return the result<br>*Interface: DictServerDb.commitRelease*<br>*Interface: Result.success* | 1. Receive the release<br>2. take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row<br>*Interface: DictServerDb.commitRelease* | — | Show the new version<br>*Interface: Result.success* |
| 6. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | — | Return only published rows<br>*Interface: DictServerDb.readDelta* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | — |
| → Output State | — | — | Version 14 stored; 3 entries PUBLISHED with version_added 14 | Serves version 14 and its checksum | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_003_SQ_001

#### Sequence: LD_DictAdmin_UC_003_SQ_001 — Publish a new dictionary version   (Scenario: LD_DictAdmin_UC_003_SC_MAIN_001)
Participants: P1=Admin · P2=DictDeltaClient · P3=DictPublishFunction · P4=DictServerDb · P5=dict-delta · P6=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictPublishFunction = Idle; DictServerDb = Latest version 13, 3 reviewed entries
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the publish function for the release | — | async |  | Trigger: Touch; Supabase Studio; 3 reviewed entries, latest version 13 |
| 1.1 | SupabaseStudio | DictPublishFunction | DictPublishFunction.invoke(request) | DictPublishRequest → Result<DictPublishResult> | sync |  | request = the 3 selected entries, no removal, publisher id (A-F12-209) |
| 1.1.1 | DictPublishFunction | DictPublishFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictPublishFunction | DictServerDb | DictServerDb.selectedEntries(refs) | List<DictEntryRef> → List<DictEntryRecord> | sync |  | 3 selected entries in status reviewed: 2 banned terms and 1 mandatory phrase |
| 1.1.3 | DictPublishFunction | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | latest published version 13 |
| 1.1.4 | DictPublishFunction | DictPublishFunction | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source (internal) | — | self | alt [every entry is publishable] | A-F12-128 |
| 1.1.4.1 | DictPublishFunction | DictPublishFunction | version = 13 + 1 = 14; merge the 3 entries into the content; canonical SHA-256 as 64 lowercase hex; changelog one line per entry (internal) | — | self |  | A-F12-116, A-F12-130; A-F12-210: a selected entry with supersedes adds the old published entry to the removals (reason: replaced by the id of the new entry) |
| 1.1.4.2 | DictPublishFunction | DictServerDb | DictServerDb.commitRelease(release) | DictRelease → Result<DictVersionRecord> | sync |  | version 14; checksum of the complete dictionary; changelog 3 lines (add) |
| 1.1.4.2.1 | DictServerDb | DictServerDb | take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row (internal) | — | self |  | Output: DictServerDb = version 14, 3 entries published |
| 1.1.4.3 | — | — | — | — | — | end |  |
| 1.1.5 | DictPublishFunction | SupabaseStudio | Result.success(DictPublishResult) | — | return |  | version 14 with checksum and changelog |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | version 14 and the 3 published rows are returned |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Publish a Version That Removes a Published Entry

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DictAdmin_UC_003_SQ_002<br>
**Description:** A release removes the published entry trị dứt điểm: version 14 sets version_removed = 14, keeps the row and records a remove line in the changelog. Trigger: Touch

| Step | DictDeltaClient | DictPublishFunction | DictServerDb | dict-delta | SupabaseStudio |
| --- | --- | --- | --- | --- | --- |
| Input State | — | Idle | Latest version 13; entry trị dứt điểm published | — | SQL runner open |
| 1. Publish the release | — | 1. Receive the publish request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>*Interface: DictPublishFunction.invoke* | — | — | 1. Receive the admin action<br>2. Call the publish function<br>*Interface: DictPublishFunction.invoke* |
| 2. Read the release | — | 1. Read the entries selected in the request<br>2. Read the published content<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | 1. Return the release entries<br>2. Return the content effective at the version<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | — | — |
| 3. Check the release | — | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source<br>*Interface: Not needed* | — | — | — |
| 4. Build the version | — | version = 14; effective content of 14 leaves the entry out; canonical SHA-256; one remove line with reason and citation<br>*Interface: Not needed* | — | — | — |
| 5. Commit the release | — | 1. Commit the release<br>2. Return the result<br>*Interface: DictServerDb.commitRelease*<br>*Interface: Result.success* | 1. Receive the release<br>2. take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row<br>*Interface: DictServerDb.commitRelease* | — | Show the new version<br>*Interface: Result.success* |
| 6. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | — | Return only published rows<br>*Interface: DictServerDb.readDelta* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | — |
| → Output State | — | — | Version 14 stored; row kept with version_removed = 14; 0 rows deleted | Serves the removal as a full row | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_003_SQ_002

#### Sequence: LD_DictAdmin_UC_003_SQ_002 — Publish a version that removes a published entry   (Scenario: LD_DictAdmin_UC_003_SC_ALTERNATE_001)
Participants: P1=Admin · P2=DictDeltaClient · P3=DictPublishFunction · P4=DictServerDb · P5=dict-delta · P6=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictPublishFunction = Idle; DictServerDb = Latest version 13, entry trị dứt điểm published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the publish function with the removal of the published entry | — | async |  | Trigger: Touch; Supabase Studio; removals = trị dứt điểm; latest version 13 |
| 1.1 | SupabaseStudio | DictPublishFunction | DictPublishFunction.invoke(request) | DictPublishRequest → Result<DictPublishResult> | sync |  | request = no selected entry (empty list), 1 removal with reason "the cited source no longer supports the entry" and its citation, publisher id (A-F12-209, A-F12-210) |
| 1.1.1 | DictPublishFunction | DictPublishFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictPublishFunction | DictServerDb | DictServerDb.selectedEntries(refs) | List<DictEntryRef> → List<DictEntryRecord> | sync |  | empty list of refs: no selected entry; 1 removal in the request |
| 1.1.3 | DictPublishFunction | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | latest published version 13 |
| 1.1.4 | DictPublishFunction | DictPublishFunction | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source (internal) | — | self | alt [every entry is publishable] | A-F12-128 |
| 1.1.4.1 | DictPublishFunction | DictPublishFunction | version = 14; effective content of 14 leaves the entry out; canonical SHA-256; one remove line with reason and citation (internal) | — | self |  | A-F12-116, A-F12-130; reason and citation come from the DictRemoval of the request (A-F12-210) |
| 1.1.4.2 | DictPublishFunction | DictServerDb | DictServerDb.commitRelease(release) | DictRelease → Result<DictVersionRecord> | sync |  | version 14; 1 removal; changelog 1 line (remove, reason, citation) |
| 1.1.4.2.1 | DictServerDb | DictServerDb | take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row (internal) | — | self |  | Output: DictServerDb = row kept with version_removed 14 |
| 1.1.4.3 | — | — | — | — | — | end |  |
| 1.1.5 | DictPublishFunction | SupabaseStudio | Result.success(DictPublishResult) | — | return |  | version 14; changelog 1 line of type remove |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | the removed row is returned as a full row with version_removed = 14 |

##### 3.1.6.2.2 Publish the Initial Seed Version

###### 3.1.6.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DictAdmin_UC_003_SQ_003<br>
**Description:** With no published version the first release becomes version 1 with N add lines and the checksum that also protects the baseline. Trigger: Touch

| Step | DictDeltaClient | DictPublishFunction | DictServerDb | dict-delta | SupabaseStudio |
| --- | --- | --- | --- | --- | --- |
| Input State | — | Idle | dict_versions empty; N reviewed entries | — | SQL runner open |
| 1. Publish the release | — | 1. Receive the publish request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>*Interface: DictPublishFunction.invoke* | — | — | 1. Receive the admin action<br>2. Call the publish function<br>*Interface: DictPublishFunction.invoke* |
| 2. Read the release | — | 1. Read the entries selected in the request<br>2. Read the published content<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | 1. Return the release entries<br>2. Return the content effective at the version<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | — | — |
| 3. Check the release | — | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source<br>*Interface: Not needed* | — | — | — |
| 4. Build the version | — | version = max + 1 = 1 when no version exists; canonical SHA-256 of the complete dictionary; one add line per entry<br>*Interface: Not needed* | — | — | — |
| 5. Commit the release | — | 1. Commit the release<br>2. Return the result<br>*Interface: DictServerDb.commitRelease*<br>*Interface: Result.success* | 1. Receive the release<br>2. take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row<br>*Interface: DictServerDb.commitRelease* | — | Show the new version<br>*Interface: Result.success* |
| 6. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | — | Return only published rows<br>*Interface: DictServerDb.readDelta* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | — |
| → Output State | — | — | Version 1 stored; every release entry PUBLISHED with version_added 1 | Serves version 1 | — |

###### 3.1.6.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_003_SQ_003

#### Sequence: LD_DictAdmin_UC_003_SQ_003 — Publish the initial seed version   (Scenario: LD_DictAdmin_UC_003_SC_ALTERNATE_002)
Participants: P1=Admin · P2=DictDeltaClient · P3=DictPublishFunction · P4=DictServerDb · P5=dict-delta · P6=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictPublishFunction = Idle; DictServerDb = dict_versions empty, N reviewed entries
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the publish function for the first release | — | async |  | Trigger: Touch; Supabase Studio; N reviewed entries, no version published |
| 1.1 | SupabaseStudio | DictPublishFunction | DictPublishFunction.invoke(request) | DictPublishRequest → Result<DictPublishResult> | sync |  | request = the N selected entries, no removal, publisher id (A-F12-209) |
| 1.1.1 | DictPublishFunction | DictPublishFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictPublishFunction | DictServerDb | DictServerDb.selectedEntries(refs) | List<DictEntryRef> → List<DictEntryRecord> | sync |  | N selected entries in status reviewed, N of at least 300, including the TPBVSK mandatory phrase |
| 1.1.3 | DictPublishFunction | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | no version published: empty content at version 0 |
| 1.1.4 | DictPublishFunction | DictPublishFunction | check that every entry is publishable: status reviewed, source_ref or legal_basis not empty, severity 3 only with a tier 1 source (internal) | — | self | alt [every entry is publishable] | A-F12-128 |
| 1.1.4.1 | DictPublishFunction | DictPublishFunction | version = max + 1 = 1 when no version exists; canonical SHA-256 of the complete dictionary; one add line per entry (internal) | — | self |  | A-F12-116, A-F12-130 |
| 1.1.4.2 | DictPublishFunction | DictServerDb | DictServerDb.commitRelease(release) | DictRelease → Result<DictVersionRecord> | sync |  | version 1; changelog N lines (add) |
| 1.1.4.2.1 | DictServerDb | DictServerDb | take the advisory lock, check that the highest version is unchanged, then in one transaction publish the entries, set removals and insert the dict_versions row (internal) | — | self |  | Output: DictServerDb = version 1, N entries published |
| 1.1.4.3 | — | — | — | — | — | end |  |
| 1.1.5 | DictPublishFunction | SupabaseStudio | Result.success(DictPublishResult) | — | return |  | version 1 with checksum and N changelog lines |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | version 1 and its rows are returned |

##### 3.1.6.2.3 Edit a Published Entry as a New Draft

###### 3.1.6.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_003_SC_ALTERNATE_003<br>
**Sequence ID:** LD_DictAdmin_UC_003_SQ_004<br>
**Description:** Editing a published entry creates a new draft row that supersedes it; the published row stays unchanged and effective until a release removes it. Trigger: Touch

| Step | DictDeltaClient | dict-delta | DictServerDb | SupabaseStudio |
| --- | --- | --- | --- | --- |
| Input State | — | — | Published entry thay thuốc, severity 3 | Published entry selected |
| 1. Edit as a new draft | — | — | 1. Receive the request<br>2. RLS policy: the caller holds the role admin, the write is allowed<br>3. refuse an in-place update of a PUBLISHED row; copy the values into a new row with status DRAFT, severity 2, version_added empty and supersedes = the published id<br>4. Return the reference<br>*Incoming Interface: DictServerDb.reviseAsDraft*<br>*Outgoing Interface: Result.success* | 1. Receive the admin action<br>2. Request a draft copy<br>3. Show the new draft<br>*Incoming Interface: Result.success*<br>*Outgoing Interface: DictServerDb.reviseAsDraft* |
| 2. A client checks later | Send a later client request<br>*Interface: DictDeltaFunction.invoke* | 1. Receive the anonymous request<br>2. Read the published rows<br>*Incoming Interface: DictDeltaFunction.invoke*<br>*Outgoing Interface: DictServerDb.readDelta* | Return only published rows<br>*Interface: DictServerDb.readDelta* | — |
| → Output State | — | Still serves the published row | New draft with severity 2; published row unchanged | — |

###### 3.1.6.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_003_SQ_004

#### Sequence: LD_DictAdmin_UC_003_SQ_004 — Edit a published entry as a new draft   (Scenario: LD_DictAdmin_UC_003_SC_ALTERNATE_003)
Participants: P1=Admin · P2=DictDeltaClient · P3=dict-delta · P4=DictServerDb · P5=SupabaseStudio
Input States: SupabaseStudio = Published entry selected; DictServerDb = Published entry thay thuốc, severity 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | edit the severity of the published entry thay thuốc from 3 to 2 | — | async |  | Trigger: Touch; Supabase Studio; published row selected |
| 1.1 | SupabaseStudio | DictServerDb | DictServerDb.reviseAsDraft(ref) | DictEntryRef → Result<DictEntryRef> | sync |  | table BANNED_TERMS; the id of the published row |
| 1.1.1 | DictServerDb | DictServerDb | RLS policy: the caller holds the role admin, the write is allowed (internal) | — | self |  | policy on the table itself (LD_NFR_SECURITY_004) |
| 1.1.2 | DictServerDb | DictServerDb | refuse an in-place update of a PUBLISHED row; copy the values into a new row with status DRAFT, severity 2, version_added empty and supersedes = the published id (internal) | — | self |  | A-F12-131; Output: DictServerDb = new draft, published row unchanged |
| 1.1.3 | DictServerDb | SupabaseStudio | Result.success(DictEntryRef) | — | return |  | reference of the new draft |
| 2 | DictDeltaClient | dict-delta | DictDeltaFunction.invoke(request) | DictDeltaRequest → Result<DictDeltaResponse> | sync |  | Trigger: System; a later client check with the local version |
| 2.1 | dict-delta | DictServerDb | DictServerDb.readDelta(sinceVersion) | Int → DictDeltaPayload | sync |  | the published row is still returned with severity 3 |

#### 3.1.6.3 Edge Scenario

*None defined.*

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Refuse to Publish a Release That Contains an Entry That Cannot Be Published

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_DictAdmin_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_DictAdmin_UC_003_SQ_005<br>
**Description:** The publish function refuses the whole release when one entry violates a rule, writes nothing and reports the entry id and the rule. Trigger: Touch

| Step | DictPublishFunction | DictServerDb | SupabaseStudio |
| --- | --- | --- | --- |
| Input State | Idle | Latest version 13; release of 3 entries, 1 not publishable | SQL runner open |
| 1. Publish the release | 1. Receive the publish request<br>2. verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller<br>*Interface: DictPublishFunction.invoke* | — | 1. Receive the admin action<br>2. Call the publish function<br>*Interface: DictPublishFunction.invoke* |
| 2. Read the release | 1. Read the entries selected in the request<br>2. Read the published content<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | 1. Return the release entries<br>2. Return the content effective at the version<br>*Interface: DictServerDb.selectedEntries*<br>*Interface: DictServerDb.effectiveContent* | — |
| 3. Refuse the release | 1. refuse: report the entry id and the rule source citation required<br>2. Return the refusal<br>*Interface: Result.failure* | — | Show the entry id and the rule<br>*Interface: Result.failure* |
| → Output State | Result failure with entry id and rule | No row in dict_versions; 0 status changes | — |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DictAdmin_UC_003_SQ_005

#### Sequence: LD_DictAdmin_UC_003_SQ_005 — Refuse to publish a release that contains an entry that cannot be published   (Scenario: LD_DictAdmin_UC_003_SC_EXCEPTION_001)
Participants: P1=Admin · P2=DictPublishFunction · P3=DictServerDb · P4=SupabaseStudio
Input States: SupabaseStudio = SQL runner open; DictPublishFunction = Idle; DictServerDb = Latest version 13, release of 3 entries, 1 not publishable
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | Admin | SupabaseStudio | run the publish function for the release | — | async |  | Trigger: Touch; Supabase Studio; release of 3 entries; variants a to e of the invalid entry |
| 1.1 | SupabaseStudio | DictPublishFunction | DictPublishFunction.invoke(request) | DictPublishRequest → Result<DictPublishResult> | sync |  | request = the 3 selected entries (one of them may have any status), removals, publisher id (A-F12-209) |
| 1.1.1 | DictPublishFunction | DictPublishFunction | verify the caller: role admin claim in app_metadata, or the owner role of Studio; refuse any other caller (internal) | — | self |  | A-F12-118 |
| 1.1.2 | DictPublishFunction | DictServerDb | DictServerDb.selectedEntries(refs) | List<DictEntryRef> → List<DictEntryRecord> | sync |  | 3 selected entries, any status; 1 violates a rule |
| 1.1.3 | DictPublishFunction | DictServerDb | DictServerDb.effectiveContent(version) | Int → DictContent | sync |  | latest published version 13 |
| 1.1.4 | DictPublishFunction | DictPublishFunction | refuse: report the entry id and the rule source citation required (internal) | — | self | alt [(a, b) empty source_ref or empty legal_basis] | all or nothing |
| 1.1.4.1 | — | — | — | — | — | else [(c) severity 3 with a tier 2 source only] | refuse: report the entry id and the rule tier 1 source for severity 3 |
| 1.1.4.2 | — | — | — | — | — | else [(d, e) a selected entry has status draft or status rejected] | refuse: report the entry id and the rule only reviewed entries can be published |
| 1.1.4.3 | — | — | — | — | — | end |  |
| 1.1.5 | DictPublishFunction | SupabaseStudio | Result.failure(NotPublishable) | — | return |  | DictServerDb.commitRelease is not called: 0 rows in dict_versions, 0 status changes |


## 3.2 Software Modes

The modes follow the operating modes of the SRS (SM_DICTSYNC_MODES and SM_DICTADMIN_ENTRY). The client mode is derived from `LiveActivityGate.isLive` (provider `LiveStateHolder`, written only by LiveEngine of F10); DictionarySync never changes the session state (A-F12-122). RECOVERABLE (a run killed during LIVE) is not live: the cold-start check may apply a new version before the user picks "Tiếp tục phiên"; the resumed run then reads the version active at that moment and F10 stores it with the run at resume (A-F12-206). A running session never changes version: a version is applied only while no session is live, and the engines read the snapshot once when they arm (A-F12-205).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Sync allowed | No live session; checks may run | App start, or `isLive` becomes false | `isLive` becomes true | A check starts at cold start, 24 hours after the start of the previous check and after a session ends (when the pending marker is set; a `TIMER_24H` link also acts as the catch-up when the marker is still set because the first catch-up found no network); the result is never shown |
| Check in progress | One check runs as a single job | A check passes the gate: not live, online, due | The check ends (applied, up to date, failed) or is aborted | Further triggers return `Skipped(IN_PROGRESS)`; the job runs on the manager scope, so stopping the worker does not cancel it; on `isLive` = true the job is cancelled, nothing is applied and the pending marker is set |
| Sync deferred | A session is LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK | `isLive` becomes true | `isLive` becomes false | No request to `dict-delta`; a trigger returns `Skipped(LIVE)` and sets the pending marker; the local version does not change |
| Entry lifecycle (server) | One dictionary entry on the server: DRAFT, REVIEWED, REJECTED, PUBLISHED | Insert of a draft; review; publish | Publish makes the row immutable; a revision creates a new draft; an edit of a REVIEWED or REJECTED row returns it to DRAFT and clears its review record; a REJECTED row can be deleted (A-F12-212) | Only the role `admin` writes; published rows change only through a release; only PUBLISHED rows reach `dict-delta` |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The repositories are main-safe suspend functions (A-F12-121). No component of this function runs on the Main thread except the collectors that only read a flow value.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Default | DictionaryVerifier, DictionarySyncManager (collectors, gate logic) | Dispatchers.Default (`AppDispatchers.default`) | Normal | Once per check that has a newer version; collector emissions of `isLive` | The in-flight job handle, the current `DictContent` copy | One single-flight job guarded by a `Mutex` and launched on the manager scope (application scope, SupervisorJob, `AppDispatchers.default`); `sync` awaits it, so cancelling the caller (a stopped worker) does not cancel the job; the verifier is pure and holds no shared state; the job is cancelled when `isLive` becomes true (A-F12-201) |
| IO | DictionaryStore, DictDao, DictDeltaClient, DictSyncStateStore | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | One request and at most one transaction per check; the start-up (`initialize`) once per process | Room tables, DataStore file, in-memory snapshot cache | Room `@Transaction` for the apply; the snapshot cache is replaced after the transaction commits (atomic reference) and `activeVersion` is published after the cache; `awaitLoaded` completes after the first load attempt; DataStore serializes its own writes |
| WorkManager worker | DictSyncWorker | WorkManager executor (CoroutineWorker) | Background | Once, 24 hours after the start of the previous check (unique work) | None: the worker only awaits the single-flight job of the manager | Worker only calls `sync(TIMER_24H)`; the manager guard returns `Skipped(IN_PROGRESS)` or `Skipped(NOT_DUE)`; the manager renews the chain after the check (A-F12-201), so the REPLACE only replaces the worker that is finishing |
| Server (Edge Function and Postgres) | dict-delta, DictServerDb, DictReviewFunction, DictPublishFunction | Supabase runtime | Not applicable | One request per client check; one call per admin action | Postgres tables | RLS; one transaction per release with an advisory lock (A-F12-130) |

## 3.4 Resource Usage

The SRS has no performance or resource requirement for this function (SRS 4.1 and 4.5). The numbers below are estimates for the reference device (2019 mid-range phone with 3 GB RAM), recorded as A-F12-125 and not yet measured.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Default | DictionaryVerifier, DictionarySyncManager | 4 | 0 | 12 | CPU steady ≤ 15 % (ASSUMPTION A-F12-125) | Rebuild of at most 5,000 rows and one SHA-256; runs at most once per check; idle otherwise |
| 2 | IO | DictionaryStore, DictDao, DictDeltaClient, DictSyncStateStore | 6 | 0 | 10 | CPU steady ≤ 15 % (ASSUMPTION A-F12-125) | In-memory snapshot cache of the dictionary (at most 2 MB of text) plus one HTTP body of at most 1 MB; one transaction per check |
| 3 | WorkManager worker | DictSyncWorker | 1 | 0 | 1 | CPU steady ≤ 15 % (ASSUMPTION A-F12-125) | Wake-up once per 24 hours |
| 4 | Total | All client components of the function | 11 | 0 | 12 | CPU steady ≤ 15 % (ASSUMPTION A-F12-125) | Steady values are summed; Peak values are not summed (the maximum is shown) because a check runs one step at a time and never during a live session |
