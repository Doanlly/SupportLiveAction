Software Architectural Design

AccountPrivacy

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction (purpose, scope, terms, references, overview)<br>Section 2: Add component model of 56 components, component descriptions, relationships, 150 interfaces, data types and SWE.1 interface traceability (parts A and B)<br>Section 3: Add the initialization sequence and the scenario realization of 20 usecases and 89 scenarios, software modes, concurrency model and resource usage (parts A and B) | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: update the retention rule (device only), the table lists, the counts (59 components, 154 interfaces) and the boundary with F08, F11 and F12<br>Section 2: align with the shared decisions A-SP-33, A-SP-40, A-SP-41 and A-SP-42 (SignInGateDialog.host, OnboardingScreen.Content(replay), synced and local-only tables, ReportRepository.purgeViolationSnapshots, industries and cache size from DictionaryStore; StartupService.industries removed)<br>Section 3: update the scenarios of the sign-in gate, the onboarding, the sync of sessions, the 12-month retention and the storage report | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 17-Dec-2026 | 1.0.2 | Section 1: state the cutoff of the 12-month retention<br>Section 2: align with the shared decision A-SP-45 (the cutoff is now minus 12 months compared with the time of the event and with endedAtMs of the session; a session without endedAtMs is not purged; relationships R-57, R-102, R-133 and interfaces 72, 137, 154)<br>Section 3: update LD_UserDataSync_UC_002_SC_MAIN_001; remove the sync step from LD_LocalData_UC_004_SC_ALTERNATE_001 and LD_LocalData_UC_004_SC_EDGE_001 because the cleaned tables are local-only (A-SP-40) | Alignment with decision A-SP-45 | AI agent (SWE.2) | Owner | - |
| 4 | 21-Dec-2026 | 1.0.3 | Section 1: update the counts (66 components, 173 interfaces), the design rules and the boundary with the shared ports of version 1.2<br>Section 2: apply PROP-02 (A-SP-48, A-SP-51, A-SP-57..A-SP-61): LiveStateHolder replaces LiveActivityGate as the provider of `isLive`; ReturnTargetStore and NavTarget; Google credential through the Screen; TableSpec and `UserTableDao` as the only system writer; `markSynced(upTo)`, `cancelAndJoin` and the durable wipe marker; consent rows of the guest stay out of the merge; AppStartGate and the `awaitLoaded` calls; RetentionScheduler; PrivateFileStore; TelemetryEventName; fixes of the 25 review findings<br>Section 3: update the initialization sequence and the scenarios of sign-in, return target, account deletion, sign-out, merge, consent, sync, telemetry, retention, export and storage cleaning | 2026-12-21 PROP-02 and review fixes | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Section 2: `SignInGateDialog.host(returnTarget: NavTarget, callback)` (A-SP-60); the two Presentation to Data exceptions are stated as accepted; `AppNavHost` returns to a target in the back stack after a sign-in (A-SP-69); owner of `timeline_items` is F06; the server tables `ai_usage` and `ai_request_log` are added to RLS and account deletion (A-SP-65, A-F01-227)<br>Section 3: notes of the two sign-in sequences (A-SP-69) | Cross-SAD reconciliation (A-SP-65, A-SP-69) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 AccountAuth – Sign In](#312-accountauth--sign-in)
    - [3.1.3 AccountAuth – Use Downloaded Sessions Offline](#313-accountauth--use-downloaded-sessions-offline)
    - [3.1.4 AccountAuth – Delete Account and All Data](#314-accountauth--delete-account-and-all-data)
    - [3.1.5 AccountAuth – Use the App in Guest Mode](#315-accountauth--use-the-app-in-guest-mode)
    - [3.1.6 AccountAuth – Merge Local Data Into the Account After Sign-In](#316-accountauth--merge-local-data-into-the-account-after-sign-in)
    - [3.1.7 AccountAuth – Sign Out](#317-accountauth--sign-out)
    - [3.1.8 AccountAuth – View the Account Section in S12](#318-accountauth--view-the-account-section-in-s12)
    - [3.1.9 AccountAuth – Open the Web Page to Request Account Deletion](#319-accountauth--open-the-web-page-to-request-account-deletion)
    - [3.1.10 ConsentPrivacy – Record Consent Choices](#3110-consentprivacy--record-consent-choices)
    - [3.1.11 ConsentPrivacy – Withdraw a Consent Item](#3111-consentprivacy--withdraw-a-consent-item)
    - [3.1.12 ConsentPrivacy – Apply Privacy Mode to Live Data](#3112-consentprivacy--apply-privacy-mode-to-live-data)
    - [3.1.13 ConsentPrivacy – View Data-Processing Notice](#3113-consentprivacy--view-data-processing-notice)
    - [3.1.14 Onboarding – Complete the Onboarding](#3114-onboarding--complete-the-onboarding)
    - [3.1.15 UserDataSync – Synchronize User Data Offline-First](#3115-userdatasync--synchronize-user-data-offline-first)
    - [3.1.16 UserDataSync – Apply Retention Periods](#3116-userdatasync--apply-retention-periods)
    - [3.1.17 UserDataSync – Record and Upload Anonymous Telemetry](#3117-userdatasync--record-and-upload-anonymous-telemetry)
    - [3.1.18 LocalData – Back Up the Data to a JSON File](#3118-localdata--back-up-the-data-to-a-json-file)
    - [3.1.19 LocalData – Restore the Data From a JSON File](#3119-localdata--restore-the-data-from-a-json-file)
    - [3.1.20 LocalData – Export the Personal Data](#3120-localdata--export-the-personal-data)
    - [3.1.21 LocalData – View the Storage Size and Clean Old Data](#3121-localdata--view-the-storage-size-and-clean-old-data)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F01 AccountPrivacy of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of AccountPrivacy: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 20 usecases and 89 scenarios of its SRS, together with the initialization sequence. AccountPrivacy owns the first-run screen S01 (onboarding) and the sign-in screen S02 with its separate consent step and the data-processing notice; the sections "Tài khoản", "Quyền riêng tư" and "Dữ liệu của tôi" of S12, which AppSettings only places; the account state (email code and Google sign-in, guest mode, sign-out, account deletion, merge of the local data); the consent decisions (a), (b), (c) and the privacy mode; the offline-first synchronization of the user data, the retention periods and the anonymous telemetry; and the local data tools (backup, restore, export, storage size and cleaning). It owns the shared ports SP-14 (AuthRepository, SyncEngine, ConsentStore, TelemetryQueue), SP-20 (TechLogStore.append, SignInGateDialog.host, OnboardingScreen.Content) and SP-30 (ReturnTargetStore).

Design rules that govern the implementation:
- Guest mode is the default and a complete mode: the owner of a record is the constant `guest`, no Auth session exists, no record is marked for upload and no request reaches the user tables (A-F01-114, A-F01-123).
- Every change is written to Room first with `owner_id`, `updated_at`, `deleted_at` and `dirty`; the synchronization is a later step that the user does not wait for, and the later `updated_at` wins a conflict (A-F01-123, A-F01-152).
- F01 uses no network and starts no heavy work while `LiveActivityGate.isLive` (published by `LiveStateHolder`; no component of F01 injects `LiveEngine`, A-F01-200) is true: no sync run, no telemetry upload, no retention pass, no token refresh; sign-out, account deletion and the 4 entries of "Dữ liệu của tôi" are disabled; the only call from the live path is `TelemetryQueue.record`, which returns at once (A-F01-121, A-F01-161).
- Anonymous telemetry exists only while consent (c) is granted, has exactly 5 fields and no user identifier; personal keywords and the violation events produced by them never leave the device, in guest mode and when signed in (A-F01-121, A-F01-124, Q-des-F01-06).
- BR-004: no audio is stored in any form. A transcript is stored only on the device, only while the privacy mode is off and consent (b) is granted, and for at most 30 days (A-F01-120, A-F01-127).
- The account is deleted through the Edge Function `delete-account` first and the device is wiped only after the backend accepted the request; a request can also be made on a web page of the project owner (A-F01-116, A-F01-117, A-F01-134).
- Retention: violation events 12 months after the time of the event and the violation snapshots of the reports 12 months after the end of the session (a session without endedAtMs is never purged), transcripts and technical logs 30 days, enforced on the device only by a daily WorkManager pass; the server never receives these data, so no server job exists (A-F01-127, A-F01-154, A-F01-168, A-F01-174).
- Table lists: every user table has one `TableSpec` (name, owner column, updated column, deleted column, dirty column, sync flag; 2.4.1) and `UserTableDao` is the only code that changes owner, marks synced, applies remote rows and deletes by owner (A-F01-204, A-SP-57). `SyncEngine` handles only the synced tables (sessions, products, scripts, script blocks, timeline items, panic templates and consent records). `personal_keywords`, `session_reports`, `violation_events`, `mandatory_events`, `milestone_results`, `live_runs` and `tech_log` are not synced and never uploaded, but `LocalDataManager` deletes them with the data of the owner and exports and backs up the ones the SRS names (A-F01-167, A-SP-40).
- Start-up: `AuthState` is `Authenticating`, the consent state denies (a), (b), (c) and the privacy mode is on until the stored values are read; `AppStartInitializer` waits for `awaitLoaded()` of `AuthRepository` and `ConsentStore` (at most 2 s) and then makes `AppStartGate` ready, and the components that stamp the owner id or read the consent wait on `AppStartGate.await()` (A-F01-211, A-SP-51).
- Sign-out with wipe and account deletion write a durable marker first, cancel the running sync pass and wait for it, delete the data of the owner (tables, `users` row, private files) and only then clear the session and the marker; a restart finishes an unfinished wipe (A-F01-206, A-F01-207, A-F01-208, A-SP-58).
- The screen to return to after a sign-in is a `NavTarget(route, sessionId?)` held in `ReturnTargetStore`; every sign-in path opens it, and leaving S02 without a sign-in clears it (A-F01-201, A-SP-60). The Google identity is requested by the Screen with its Activity, never by a ViewModel or a repository (A-F01-203, A-SP-61).
- The consent rows of the guest are never moved to an account: after "Thêm" and after "Không thêm" they stay without an owner and are hidden, and the decision of the account wins; nothing of the guest is deleted at the merge (A-F01-209, A-SP-59).
- The screens follow the shared pattern of one ViewModel per screen with `UiState`, `UiEvent` and `UiEffect`; the use cases are pure Kotlin and main-safe (A-F01-101, A-F01-103).
- The hard constraints C-1..C-4 and BR-004 are not touched: the function calls no AI service, takes no payment, records no audio and reads no data of other apps.
- The SRS gives no time or resource budget for this function; the estimates of section 3.4 are assumptions that are not yet measured (A-F01-165).

## 1.2 Scope
The SAD covers the five Features of the SRS: AccountAuth (8 usecases, 36 scenarios: sign-in, offline use of downloaded sessions, account deletion, guest mode, merge of local data, sign-out, the Account section of S12, the web page to request deletion), ConsentPrivacy (4 usecases, 14 scenarios), Onboarding (1 usecase, 6 scenarios), UserDataSync (3 usecases, 16 scenarios) and LocalData (4 usecases, 17 scenarios, release P2). The NFR blocks of the function are realized as follows: LD_NFR_SECURITY_002 (row-level security `user_id = auth.uid()` on every user table) by the JWT on every request of `SyncEngine` and by the server policies, LD_NFR_PRIVACY_001 (separate consent, withdrawal, deletion, notice) by `ConsentService`, `DeleteAccountService` and the notice screen, LD_NFR_PRIVACY_002 (no voiceprint, no speaker identity) by the fact that no audio or speaker data is read or stored, and LD_NFR_PRIVACY_111 (privacy mode) by `TranscriptRepository` and the privacy switch. The target modules are `ui` (screens, ViewModels and use cases, package `app.livedirector.ui.account`), `core` (stores, DAOs, telemetry, local data, retention) and `sync` (the sync engine); the screens are S01, S02 and the three sections of S12.

Components in scope (MAIN, 35): OnboardingScreen, LoginScreen, SignInGateDialog, MergeDialogHost, AccountSection, PrivacySection, MyDataSection (UI); OnboardingViewModel, LoginViewModel, SignInGateViewModel, MergeDialogViewModel, AccountViewModel, PrivacyViewModel, MyDataViewModel (Presentation); StartupService, SignInService, ConsentService, MergeService, SignOutService, DeleteAccountService, MyDataService (Domain); AuthRepository, ConsentStore, TelemetryQueue, LocalDataManager, SyncEngine, TranscriptRepository, TechLogStore, AccountPrefs, AccountDao, UserTableDao, RetentionWorker, RetentionScheduler and PrivateFileStore (Data); ReturnTargetStore (Core). Section 2.1 lists 66 components in all, with 31 RELATED components of other functions, of the Core or of the platform. The function exposes 173 interfaces in section 2.4, of which 9 belong to SP-14, 3 to SP-20 and 3 to SP-30.

Boundary with other functions and systems:
- AppSettings (F14) owns S12 and places the three sections of F01 through `AccountSectionSlot`; F01 reads the settings through `AppSettingsStore` (SP-15) for the backup and restore of the settings. The default values that the restore compares with are requested from F14 (Q-des-F01-09).
- LiveSessionLifecycle (F10) owns the session state and writes it through `LiveStateWriter.publish` into `LiveStateHolder` (Core, A-SP-48), which publishes `LiveActivityGate.isLive`; LiveEngine calls `TelemetryQueue.record`, reads `ConsentStore.state` and `AuthRepository.ownerId`, and starts `AsrEngine` only after consent (a). Live Mode never calls the network through F01 (FR-ACC-001).
- SessionSetup (F02) and the other repositories that own synchronized tables write the rows with the four standard columns (A-SP-20) and call `SyncEngine.requestSync`; F01 holds the `TableSpec` list with the synced and the non-synced tables (A-F01-204, A-F01-167, Q-des-F01-07). BillingEntitlement (F13) provides `EntitlementRepository`; F01 reads the plan and the script limit and clears the Pro cache at sign-out.
- DictionarySync (F12) owns the dictionary: S01 reads the industries from `DictionaryStore.categories()` and the storage screen reads `DictionaryStore.cacheSizeBytes()` (A-SP-41, A-F01-171, A-F01-172). LiveGuardian (F08) owns `ViolationRepository`, from which F01 deletes events older than 12 months. PostLiveReport (F11) owns `ReportRepository`, whose `purgeViolationSnapshots` F01 calls in the same 12-month pass (A-SP-40, A-F01-168).
- External systems: Supabase (Auth for the email code and the Google ID token, Postgres tables under RLS, the insert-only telemetry table), the Edge Function `delete-account`, the Credential Manager of Android, the SMTP service behind Supabase Auth, WorkManager and the static web page to request deletion. No AI provider and no Google Play service is used by F01.
- The Android APIs relied on are Room, DataStore with the Android Keystore, WorkManager, the Credential Manager, the Android file picker (no storage permission) and the connectivity callbacks. The only permission is `INTERNET`, a normal permission (A-F01-138).

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | S01 / S02 / S03 / S10 / S12 | Onboarding / Sign-in (Đăng nhập) / Session list / Live Mode / Settings (Cài đặt) screens of the registry |
| 2 | Guest mode | The use of the app without an account: no Auth session, owner `guest`, no upload of records (PROP-01/A1) |
| 3 | Owner | The account or the guest that a stored row belongs to (`owner_id`); the constant `guest` marks the records without an account |
| 4 | Dirty / pending upload | The mark `dirty = true` on a row that was written locally and is not yet accepted by the server |
| 5 | `updated_at`, `deleted_at` | Standard columns of a synchronized row: write time (the later one wins a conflict) and the time of a soft delete (tombstone) |
| 6 | Last write wins (LWW) | Conflict rule: the version with the later `updated_at` is kept; a tie keeps the server row |
| 7 | SyncState | IDLE, SYNCING, OFFLINE, FAILED, SUSPENDED_LIVE; mapped to the SRS states SYNC_IDLE, SYNC_RUNNING and SYNC_PENDING (A-F01-151) |
| 8 | Consent items (a), (b), (c) | (a) microphone and speech recognition, (b) transcript storage, (c) anonymous telemetry; each is off by default and withdrawn separately |
| 9 | Privacy mode | A switch (on by default) that stops the storage of transcripts of the live session |
| 10 | Anonymous telemetry | Events of 5 fields (name, time, dict version, ASR engine, install id) sent only with consent (c) to an insert-only table |
| 11 | Install id | The random anonymous identifier of one installation, created at the first telemetry event and deleted when (c) is withdrawn |
| 12 | Retention | The rule that deletes violation events 12 months after their time and the violation snapshots of the reports 12 months after the end of the session, and transcripts and technical logs after 30 days |
| 13 | isLive | `LiveActivityGate.isLive`: true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK (SP-02); published by `LiveStateHolder` (SP-28) |
| 14 | Merge | The move of the ownerless records of the guest to the account after a sign-in, with the choice "Thêm" or "Không thêm" |
| 15 | Backup file / export file | JSON files written to a place chosen by the user; the backup holds the 5 data groups and can be restored, the export lists what the app holds about the owner |
| 16 | formatVersion | The integer in a backup or export file; version 1 is supported and a larger one is refused as made by a newer app |
| 17 | JWT | The access token of the signed-in user, sent as the Authorization header of every request to Supabase |
| 18 | RLS | Row-level security of Postgres: a user reads and writes only the rows with `user_id = auth.uid()` |
| 19 | Edge Function | A server function of Supabase; F01 uses `delete-account` to delete the Auth user and the server rows |
| 20 | OTP / email code | The one-time code sent by email to sign in without a password |
| 21 | Credential Manager | The Android API that returns the Google identity used for "Đăng nhập bằng Google" |
| 22 | Non-synced (local-only) table | A table that never leaves the device: `personal_keywords`, `session_reports`, `violation_events`, `mandatory_events`, `milestone_results`, `live_runs`, `tech_log` (A-SP-40, A-SP-57); `LocalDataManager` still deletes its rows with the owner data and exports or backs up the ones the SRS names |
| 23 | UiState / UiEvent / UiEffect | State exposed by a ViewModel as StateFlow / user action sent to `onEvent` / one-shot effect delivered through `Channel(BUFFERED).receiveAsFlow()` |
| 24 | Main-safe | A suspend function that can be called from the Main dispatcher because it moves blocking work to another dispatcher itself |
| 25 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 26 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 27 | NavTarget | `NavTarget(route: String, sessionId: String?)`: the screen to open after a sign-in, with the session it needs (SP-30, A-SP-60) |
| 28 | TableSpec | The description of one user table: name, owner column, updated column, deleted column, dirty column and the sync flag (A-SP-57) |
| 29 | Wipe marker | The durable value `wipe_pending = ownerId` in AccountPrefs, written before a wipe and deleted after it (A-SP-58) |
| 30 | AppStartGate | The Core gate that is ready when the stored session and the consent rows are read (SP-29, A-SP-51) |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-ACC-001..003, FR-SET-002, BR-004, BR-005, NFR-PRIV-001, NFR-PRIV-002, NFR-SEC-002, §7.1, §7.2, §12) |
| 2 | LD_SWE1_AccountPrivacy_SRS.md | 0.3 | SWE.1 requirements of this function: 20 usecases, 89 scenarios, with the PROP-01 package applied |
| 3 | AccountPrivacy_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q42; its assumptions carry the numbers of the SWE.1 series (below 100) |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types; SP-14, SP-20 and SP-30 are owned by F01 |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | AccountPrivacy_QA_Log.md | - | SWE.2 assumptions (A-F01-101 and later) and open questions of this SAD |
| 7 | SharedPorts_QA_Log.md | - | Assumptions of the shared ports (A-SP-nn), among them A-SP-14, A-SP-20 and A-SP-48..A-SP-64 (PROP-02) |
| 8 | LD_SWE2_SAD_AppSettings.md | 1.0.0 | SAD of F14: owner of SP-15 (AppSettingsStore) and of the place of the F01 sections in S12 |
| 9 | Android Developers: Room and DataStore | - | Local database, transactions, key-value store (details not yet checked against the pages) |
| 10 | Android Developers: WorkManager unique periodic work | - | Daily retention work (not yet checked, see Q-if-F01-02) |
| 11 | Android Developers: Credential Manager and Sign in with Google | - | Google identity for the sign-in (not yet checked, see Q-if-F01-02) |
| 12 | Android Developers: Android Keystore and the Storage Access Framework (file picker) | - | Encrypted session key; file chosen by the user without a storage permission (not yet checked) |
| 13 | Supabase documentation: Auth (email OTP, Google ID token), Row Level Security, Edge Functions | - | Server side of the sign-in, the sync tables and `delete-account` (not yet checked, see Q-if-F01-02) |
| 14 | Android Developers: ViewModel and StateFlow; Kotlin coroutines on Android | - | ViewModel scope, StateFlow, dispatchers, main-safe suspend functions |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F01-nnn` in `docs/SWE.2/QA/AccountPrivacy_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 89 scenarios of the 20 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).
# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-AccountPrivacy-01 — Account, consent, sync and local data (S01, S02, S12 sections)

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-ONB | OnboardingScreen | UI | Compose Screen | Hiển thị 3 bước giới thiệu, tuyên bố miễn trừ ở bước 3 và màn chọn ngành của S01; cổng vào `Content(replay)`: replay không ghi lại dấu hoàn tất | CMP-UI-ONBVM |
| CMP-UI-LOGIN | LoginScreen | UI | Compose Screen | Hiển thị S02: nhập email, nhập mã OTP, nút Google, nút khách và màn hình đồng ý riêng; giữ Activity và gọi Credential Manager khi ViewModel phát `LaunchGoogleCredential` | CMP-UI-LOGINVM, PLT-CREDMGR |
| CMP-UI-ACC-GATE | SignInGateDialog | UI | Compose Dialog | Hiển thị cổng đăng nhập cho khách khi mở tính năng cần tài khoản; màn hình tính năng nhúng bằng `host(returnTarget, callback)`; báo `GateCallback.onSignedIn` hoặc `onDismiss` cho màn hình nhúng | CMP-UI-ACC-GATEVM, CMP-UI-AIGEN, CMP-UI-PLAN |
| CMP-UI-ACC-MERGE | MergeDialogHost | UI | Compose Dialog host (app root) | Hiển thị hộp thoại gộp dữ liệu phủ lên màn hình đích sau đăng nhập | CMP-UI-ACC-MERGEVM |
| CMP-UI-ACC-SECTION | AccountSection | UI | Compose section of S12 | Hiển thị mục Tài khoản của S12 (email, gói, 4 mục hoặc chế độ khách) và các hộp thoại đăng xuất, xóa tài khoản | CMP-UI-ACC-VM |
| CMP-UI-ACC-PRIV | PrivacySection | UI | Compose section of S12 | Hiển thị công tắc đồng ý (a)(b)(c), chế độ riêng tư và màn hình thông báo xử lý dữ liệu | CMP-UI-ACC-PRIVVM |
| CMP-UI-ACC-DATA | MyDataSection | UI | Compose section of S12 | Hiển thị mục Dữ liệu của tôi: sao lưu, khôi phục, xuất dữ liệu, dung lượng và dọn dữ liệu | CMP-UI-ACC-DATAVM |
| CMP-UI-ONBVM | OnboardingViewModel | Presentation | Hilt ViewModel | Giữ UiState của S01 (bước hiện tại, danh sách ngành đọc từ DictionaryStore, ngành đã chọn) và gọi use case hoàn tất onboarding | CMP-UI-ACC-STARTUP, CMP-DICT |
| CMP-UI-LOGINVM | LoginViewModel | Presentation | Hilt ViewModel | Giữ UiState của S02, điều phối đăng nhập (email và Google qua `idToken` do Screen gửi), bước đồng ý, vào chế độ khách; lấy hoặc xóa NavTarget để mở màn hình tiếp theo | CMP-UI-ACC-SIGNIN, CMP-UI-ACC-CONSENT, CMP-UI-ACC-MERGESVC, CMP-CORE-DISP, CMP-CORE-RTS |
| CMP-UI-ACC-GATEVM | SignInGateViewModel | Presentation | Hilt ViewModel | Xử lý nút của cổng đăng nhập: nhớ NavTarget quay lại và chuyển tới S02, hoặc đóng cổng và báo `onDismiss` | CMP-CORE-RTS |
| CMP-UI-ACC-MERGEVM | MergeDialogViewModel | Presentation | Hilt ViewModel (activity scope) | Giữ UiState của hộp thoại gộp và gọi MergeService khi người dùng chọn Thêm hoặc Không thêm | CMP-UI-ACC-MERGESVC |
| CMP-UI-ACC-VM | AccountViewModel | Presentation | Hilt ViewModel | Giữ UiState mục Tài khoản: danh tính, gói, trạng thái khóa khi LIVE; điều phối đăng xuất, xóa tài khoản, mở trang web xóa; nhớ NavTarget("settings") khi khách bấm Đăng nhập | CMP-CORE-RTS, CMP-UI-ACC-SIGNOUT, CMP-UI-ACC-DELETE, CMP-CORE-AUTH, CMP-CORE-LSH, CMP-CORE-NET, CMP-CORE-LAUNCH, CMP-BILL-ENT, CMP-CORE-DISP |
| CMP-UI-ACC-PRIVVM | PrivacyViewModel | Presentation | Hilt ViewModel | Giữ UiState quyền riêng tư: trạng thái đồng ý, chế độ riêng tư, mục Xóa tài khoản chỉ khi đã đăng nhập | CMP-UI-ACC-CONSENT, CMP-CORE-AUTH, CMP-CORE-CONSENT |
| CMP-UI-ACC-DATAVM | MyDataViewModel | Presentation | Hilt ViewModel | Giữ UiState Dữ liệu của tôi; yêu cầu mở bộ chọn tệp, gọi sao lưu, khôi phục, xuất, dọn dữ liệu và đọc kích thước bộ nhớ đệm từ điển | CMP-UI-ACC-MYDATASVC, CMP-CORE-AUTH, CMP-CORE-LOCALDATA, CMP-DICT, CMP-CORE-ACT, CMP-CORE-DISP |
| CMP-UI-ACC-STARTUP | StartupService | Domain | Kotlin use case (pure) | Chọn màn hình đầu của ứng dụng và ghi nhận hoàn tất onboarding cùng ngành mặc định | CMP-CORE-AUTH, CMP-CORE-CONSENT, CMP-CORE-ACC-PREFS, CMP-CORE-ASG |
| CMP-UI-ACC-SIGNIN | SignInService | Domain | Kotlin use case (pure) | Điều phối đăng nhập OTP/Google (nhận `idToken` từ Screen), chế độ khách; quyết định bước tiếp theo; không giữ trạng thái RAM | CMP-CORE-AUTH, CMP-CORE-CONSENT, CMP-SYNC-ENGINE, CMP-CORE-NET |
| CMP-UI-ACC-CONSENT | ConsentService | Domain | Kotlin use case (pure) | Lưu lựa chọn đồng ý, rút lại từng mục kèm tác dụng phụ và đặt chế độ riêng tư | CMP-CORE-AUTH, CMP-CORE-CONSENT, CMP-CORE-TELEM, CMP-SYNC-ENGINE, CMP-CORE-ACC-TRANSCRIPT, CMP-CORE-ASG |
| CMP-UI-ACC-MERGESVC | MergeService | Domain | Kotlin use case (@Singleton; giữ lời nhắc gộp trong RAM) | Quyết định có hỏi gộp dữ liệu không và chuyển chủ bản ghi không chủ sang tài khoản (không gồm đồng ý của khách); bỏ qua thì xóa đồng ý của khách | CMP-CORE-AUTH, CMP-SYNC-ENGINE, CMP-CORE-LOCALDATA |
| CMP-UI-ACC-SIGNOUT | SignOutService | Domain | Kotlin use case (pure) | Đăng xuất: đếm thay đổi chưa đồng bộ, đặt dấu xóa bền, hủy đồng bộ, xóa dữ liệu của tài khoản (nếu chọn), thu hồi phiên, xóa bộ nhớ đệm Pro; làm tiếp việc xóa dở khi khởi động | CMP-CORE-AUTH, CMP-CORE-LOCALDATA, CMP-CORE-LSH, CMP-BILL-ENT, CMP-SYNC-ENGINE, CMP-CORE-ACC-PREFS |
| CMP-UI-ACC-DELETE | DeleteAccountService | Domain | Kotlin use case (pure) | Xóa tài khoản: đặt dấu thử xóa, máy chủ trước, rồi hủy đồng bộ và xóa toàn bộ dữ liệu cục bộ của tài khoản (kể cả email, tệp riêng) và về trạng thái lần chạy đầu | CMP-CORE-AUTH, CMP-CORE-TELEM, CMP-CORE-LOCALDATA, CMP-CORE-ACC-TECHLOG, CMP-CORE-ACC-PREFS, CMP-CORE-NET, CMP-BILL-ENT, CMP-SYNC-ENGINE |
| CMP-UI-ACC-MYDATASVC | MyDataService | Domain | Kotlin use case (pure) | Điều phối khôi phục (kiểm hạn mức kịch bản Free) và xuất dữ liệu (đồng bộ trước khi đăng nhập) | CMP-CORE-AUTH, CMP-SYNC-ENGINE, CMP-CORE-LOCALDATA, CMP-BILL-ENT |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth); guest mode | Giữ trạng thái đăng nhập/khách và owner id (Authenticating cho tới khi đọc xong phiên); đăng nhập OTP/Google từ `idToken`, đăng xuất, xóa tài khoản, cấp JWT | CMP-CORE-ACC-PREFS, CMP-CORE-ACC-DAO, EXT-SUPABASE, CMP-EF-ACCDEL, CMP-CORE-LSH, CMP-CORE-NET, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-CORE-CONSENT | ConsentStore | Data | Store (Room, owner-scoped) | Lưu quyết định đồng ý (a)(b)(c) và chế độ riêng tư theo chủ bản ghi; phát ConsentState của chủ hiện tại (mặc định từ chối hết cho tới khi nạp xong) | CMP-CORE-AUTH, CMP-CORE-ACC-DAO, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-CORE-TELEM | TelemetryQueue | Data | Queue (local; consent-gated) | Nhận sự kiện telemetry ẩn danh (5 tên cho phép) chỉ khi đồng ý (c), giữ hàng đợi cục bộ và tải lên khi có mạng và không LIVE | CMP-CORE-CONSENT, CMP-CORE-ACC-PREFS, CMP-CORE-ACC-DAO, EXT-SUPABASE, CMP-CORE-LSH, CMP-CORE-NET, CMP-CORE-TIME, CMP-CORE-DISP |
| CMP-CORE-LOCALDATA | LocalDataManager | Data | Backup, restore, export, wipe | Sao lưu, khôi phục, xuất dữ liệu (kể cả bảng chỉ ở máy); dung lượng, dọn báo cáo; gộp, xóa dữ liệu theo chủ (kể cả hàng users và tệp riêng); áp dụng thời hạn lưu giữ (kể cả bản chụp số liệu vi phạm của F11) | CMP-SYNC-ENGINE, CMP-CORE-ACC-TECHLOG, CMP-CORE-ACC-DAO, CMP-CORE-ACC-TABLES, CMP-CORE-FILE, CMP-CORE-VIOL, CMP-CORE-RPT, CMP-CORE-SET, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-ACC-FILES |
| CMP-SYNC-ENGINE | SyncEngine | Data | Sync manager (offline-first, last-write-wins) | Đồng bộ offline-first các bảng đồng bộ (theo TableSpec): tải lên bản ghi chờ, tải về bản mới hơn (last-write-wins), tạm dừng khi LIVE hoặc mất mạng; hủy và chờ lượt đang chạy khi đăng xuất hoặc xóa (ownerEpoch) | CMP-CORE-AUTH, CMP-CORE-ACC-TECHLOG, CMP-CORE-ACC-TABLES, EXT-SUPABASE, CMP-CORE-LSH, CMP-CORE-NET, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-CORE-ACC-TRANSCRIPT | TranscriptRepository | Data | Repository (Room; device only) | Lưu transcript trên thiết bị chỉ khi chế độ riêng tư TẮT và (b) đã đồng ý; xóa theo yêu cầu hoặc theo thời hạn | CMP-CORE-CONSENT, CMP-CORE-ACC-DAO, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-CORE-ACC-TECHLOG | TechLogStore | Data | Store (Room) | Ghi log kỹ thuật (lỗi đồng bộ) và xóa log quá 30 ngày hoặc khi xóa tài khoản | CMP-CORE-ACC-DAO, CMP-CORE-TIME |
| CMP-CORE-ACC-PREFS | AccountPrefs | Data | Store (DataStore; session encrypted) | Giữ phiên đăng nhập đã mã hóa, cờ khách, dấu hoàn tất onboarding, ngành mặc định, mã định danh cài đặt ẩn danh và hai dấu bền (đang xóa dữ liệu, đã thử xóa tài khoản) | — |
| CMP-CORE-ACC-DAO | AccountDao | Data | Room DAO | Đọc và ghi các bảng của F01: users, consent_records, transcripts, telemetry_events, tech_logs (kể cả xóa hàng users) | — |
| CMP-CORE-ACC-TABLES | UserTableDao | Data | Room DAO (raw queries driven by a TableSpec per table) | Nơi DUY NHẤT thực hiện 4 thao tác hệ thống (đổi chủ, đánh dấu đã đồng bộ, áp dữ liệu từ xa, xóa theo chủ) trên mọi bảng người dùng theo bảng TableSpec; ghi nghiệp vụ vẫn thuộc repository chủ bảng | — |
| CMP-CORE-ACC-RETENTION | RetentionWorker | Data | WorkManager worker | Chạy định kỳ hằng ngày (do WorkManager gọi) để xóa dữ liệu quá hạn lưu giữ; không tự lên lịch | CMP-CORE-LOCALDATA, CMP-CORE-LSH |
| CMP-CORE-RTS | ReturnTargetStore | Core | Singleton holder (RAM) | Giữ NavTarget (route, sessionId?) để quay lại sau đăng nhập: bên chặn khách ghi, LoginViewModel đọc rồi xóa; xóa khi rời S02 mà chưa đăng nhập | — |
| CMP-CORE-ACC-RETSCHED | RetentionScheduler | Data | WorkManager scheduler | Lên lịch một lần công việc dọn dữ liệu hằng ngày khi ứng dụng khởi động; chỉ lên lịch, không dọn | PLT-WORKMGR |
| CMP-CORE-ACC-FILES | PrivateFileStore | Data | Adapter (app-private files) | Xóa các tệp riêng của ứng dụng trong thư mục dữ liệu người dùng khi xóa dữ liệu theo chủ (không đụng tệp cơ sở dữ liệu Room) | — |
| CMP-UI-NAV | AppNavHost | UI | Compose NavHost | Hỏi StartupService màn hình đầu, đặt MergeDialogHost ở gốc, mở OnboardingScreen (kể cả tuyến replay) và điều hướng theo UiEffect; sau đăng nhập, đích đã có trong back stack thì popBackStack về đó (giữ trạng thái màn), không thì mở mới (A-SP-69) | CMP-UI-ACC-STARTUP, CMP-UI-ACC-MERGE, CMP-UI-ONB |
| CMP-UI-SETTINGS | SettingsScreen | UI | Compose Screen | Màn S12 của F14, nhúng ba mục AccountSection, PrivacySection, MyDataSection | CMP-UI-ACC-SECTION, CMP-UI-ACC-PRIV, CMP-UI-ACC-DATA |
| CMP-UI-AIGEN | AiGenScreen | UI | Compose Screen | Màn S06 của F03, nhúng SignInGateDialog cho khách | CMP-UI-ACC-GATE |
| CMP-UI-AIGENVM | AiGenViewModel | Presentation | Hilt ViewModel | ViewModel S06 của F03, đọc authState và yêu cầu cổng đăng nhập cho khách | CMP-CORE-AUTH |
| CMP-UI-PLAN | PlanScreen | UI | Compose Screen | Màn S13 của F13, nhúng SignInGateDialog cho khách | CMP-UI-ACC-GATE |
| CMP-UI-PRELIVEVM | PreLiveViewModel | Presentation | Hilt ViewModel | ViewModel S09 của F10, hỏi đã có quyết định đồng ý chưa trước lần dùng micro đầu; chưa có thì nhớ NavTarget("prelive", sessionId) rồi mở S02 | CMP-CORE-CONSENT, CMP-CORE-RTS |
| CMP-LIVE-ENGINE | LiveEngine | Domain | Session state machine | Máy trạng thái phiên Live của F10, ghi trạng thái qua LiveStateWriter, đọc ConsentState, bắt đầu ASR, chuyển văn bản final cho TranscriptRepository | CMP-CORE-CONSENT, CMP-CORE-TELEM, CMP-CORE-ACC-TRANSCRIPT, CMP-CORE-SESS, CMP-ASR, CMP-CORE-LSH |
| CMP-ASR | AsrEngine | Data | Kotlin interface + adapters | Engine ASR của F10, chỉ bắt đầu khi (a) đã đồng ý, phát văn bản final | — |
| CMP-LIVE-LOG | ViolationLogger | Data | Async writer | Bộ ghi sự kiện vi phạm của F08 (chỉ từ khóa, thời điểm, mức) | CMP-CORE-VIOL |
| CMP-CORE-VIOL | ViolationRepository | Data | Repository (Room) | Repository sự kiện vi phạm của F08; F01 gọi purgeOlderThan | — |
| CMP-CORE-RPT | ReportRepository | Data | Repository (Room) | Repository báo cáo sau live của F11; F01 gọi purgeViolationSnapshots cho lần dọn 12 tháng | — |
| CMP-CORE-SESS | SessionRepository | Data | Repository (Room) | Repository phiên của F02; LiveEngine đọc phiên đã tải về | CMP-CORE-AUTH, CMP-SYNC-ENGINE |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Nguồn gói Free/Pro của F13; F01 đọc gói, xóa bộ nhớ đệm, hỏi hạn mức kịch bản | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room); implements RawRulesSource | Kho từ điển của F12; F01 đọc danh sách ngành của S01 và kích thước bộ nhớ đệm | — |
| CMP-CORE-NET | NetworkMonitor | Data | Adapter (ConnectivityManager) | Adapter trạng thái mạng của Core | — |
| CMP-CORE-SET | AppSettingsStore | Data | Store (DataStore) | Kho cài đặt ứng dụng của F14; F01 đọc bốn nhóm cài đặt cho tệp sao lưu và áp dụng cài đặt của tệp khôi phục | — |
| CMP-CORE-FILE | FileGateway | Data | Adapter (SAF) | Adapter đọc/ghi tệp văn bản qua bộ chọn tệp của Core | — |
| CMP-CORE-LAUNCH | ExternalLauncher | Data | Adapter (browser) | Adapter mở địa chỉ web trong trình duyệt (F14) | EXT-DELETION-WEB |
| CMP-CORE-LSH | LiveStateHolder | Core | Singleton; implements LiveStateReader, LiveStateWriter, LiveActivityGate | Giữ trạng thái LIVE duy nhất của Core (một chủ ghi là LiveEngine); F01 chỉ đọc `LiveActivityGate.isLive` từ đây và không tiêm LiveEngine | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cổng của Core: chỉ sẵn sàng khi các kho đã nạp xong; bên đóng dấu ownerId hoặc đọc đồng ý chờ ở đây | — |
| CMP-APP-INIT | AppStartInitializer | Core | Application start task | Khi khởi động: làm tiếp việc xóa dở, chờ `awaitLoaded` của AuthRepository và ConsentStore (tối đa 2 giây), đặt AppStartGate sẵn sàng và lên lịch dọn dữ liệu | CMP-UI-ACC-SIGNOUT, CMP-CORE-AUTH, CMP-CORE-CONSENT, CMP-CORE-ASG, CMP-CORE-ACC-RETSCHED |
| CMP-UI-SETTINGSVM | SettingsViewModel | Presentation | Hilt ViewModel | ViewModel S12 của F14; đọc `SyncEngine.state` (SP-14) và nhớ NavTarget("settings") cho các mục của F14 cần tài khoản | CMP-SYNC-ENGINE |
| CMP-LIVE-PRE | PreCheckService | Domain | Kotlin service | Dịch vụ kiểm tra trước live của F04; ghi dòng log kỹ thuật qua `TechLogStore.append` | CMP-CORE-ACC-TECHLOG |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Đồng hồ của Core | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Bộ dispatcher của Core | — |
| PLT-CREDMGR | Credential Manager (Google sign-in) | Platform | Library API | Credential Manager của Android cho đăng nhập Google | EXT-SUPABASE |
| PLT-WORKMGR | WorkManager | Platform | Library API | WorkManager chạy công việc dọn dữ liệu quá hạn hằng ngày | CMP-CORE-ACC-RETENTION |
| EXT-SUPABASE | Supabase | External | External System | Supabase Auth, Postgres RLS dùng cho đăng nhập, đồng bộ, telemetry | EXT-SMTP |
| EXT-SMTP | Email OTP sender (SMTP behind Supabase Auth) | External | External System | Dịch vụ SMTP gửi mã OTP phía sau Supabase Auth | — |
| EXT-DELETION-WEB | Account-deletion request web page (static) | External | External System | Trang web công khai xin xóa tài khoản, nằm ngoài app | — |
| CMP-EF-ACCDEL | delete-account | Backend | Supabase Edge Function | Edge Function xóa tài khoản và dữ liệu máy chủ | EXT-SUPABASE |

#### Component Relationships: CM-AccountPrivacy-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent, OnboardingViewModel.uiState, OnboardingViewModel.effects | sync | Receive one user action as a UiEvent |
| R-02 | LoginScreen | LoginViewModel | LoginViewModel.onEvent, LoginViewModel.uiState, LoginViewModel.effects | sync | Receive one user action as a UiEvent |
| R-03 | SignInGateDialog | SignInGateViewModel | SignInGateViewModel.onEvent, SignInGateViewModel.effects | sync | Receive one user action as a UiEvent |
| R-04 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.onEvent, MergeDialogViewModel.uiState, MergeDialogViewModel.effects | sync | Receive one user action as a UiEvent |
| R-05 | AccountSection | AccountViewModel | AccountViewModel.onEvent, AccountViewModel.uiState, AccountViewModel.effects | sync | Receive one user action as a UiEvent |
| R-06 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent, PrivacyViewModel.uiState, PrivacyViewModel.effects | sync | Receive one user action as a UiEvent |
| R-07 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent, MyDataViewModel.uiState, MyDataViewModel.effects | sync | Receive one user action as a UiEvent |
| R-08 | AppNavHost | StartupService | StartupService.startDestination | sync | Choose the first screen at app start from onboarding marker, auth state, guest flag and consent decision |
| R-09 | OnboardingViewModel | StartupService | StartupService.completeOnboarding | sync | Store the default industries and the onboarding-completed marker together |
| R-10 | LoginViewModel | SignInService | SignInService.requestEmailCode, SignInService.verifyEmailCode, SignInService.signInWithGoogle (+1 more) | sync | Request one email one-time code (online only) |
| R-11 | SignInGateViewModel | ReturnTargetStore | ReturnTargetStore.remember | sync | Keep the NavTarget to return to after sign-in in memory |
| R-12 | AccountViewModel | ReturnTargetStore | ReturnTargetStore.remember | sync | Keep the NavTarget to return to after sign-in in memory |
| R-13 | LoginViewModel | ConsentService | ConsentService.confirm | sync | Save the three consent choices of the current owner |
| R-14 | PrivacyViewModel | ConsentService | ConsentService.withdraw, ConsentService.setPrivacyMode | sync | Withdraw one item and stop the processing it allowed |
| R-15 | LoginViewModel | MergeService | MergeService.armPrompt | sync | Publish the merge prompt when records without an owner exist (after the consent step) |
| R-16 | MergeDialogViewModel | MergeService | MergeService.prompt, MergeService.merge, MergeService.decline | sync | Expose the pending merge prompt |
| R-17 | AccountViewModel | SignOutService | SignOutService.pendingChanges, SignOutService.signOut | sync | Count the records of the account pending upload |
| R-18 | AccountViewModel | DeleteAccountService | DeleteAccountService.deleteAccount | sync | Delete the account on the server first, then the data on the device |
| R-19 | MyDataViewModel | MyDataService | MyDataService.restore, MyDataService.export | sync | Restore a backup file into the data of the current owner |
| R-20 | AccountViewModel | AuthRepository | AuthRepository.authState | event | Observe guest or signed-in state |
| R-21 | AiGenViewModel | AuthRepository | AuthRepository.authState | event | Observe guest or signed-in state |
| R-22 | StartupService | AuthRepository | AuthRepository.authState | event | Observe guest or signed-in state |
| R-23 | PrivacyViewModel | AuthRepository | AuthRepository.authState | event | Observe guest or signed-in state |
| R-24 | ConsentStore | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-25 | SyncEngine | AuthRepository | AuthRepository.ownerId, AuthRepository.accessToken | sync | Read the owner id: user id or the constant `guest` |
| R-26 | SignOutService | AuthRepository | AuthRepository.ownerId, AuthRepository.signOut | sync | Read the owner id: user id or the constant `guest` |
| R-27 | DeleteAccountService | AuthRepository | AuthRepository.ownerId, AuthRepository.deleteAccount | sync | Read the owner id: user id or the constant `guest` |
| R-28 | MyDataViewModel | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-29 | MyDataService | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-30 | ConsentService | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-31 | MergeService | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-32 | SessionRepository | AuthRepository | AuthRepository.ownerId | event | Read the owner id: user id or the constant `guest` |
| R-33 | SignInService | AuthRepository | AuthRepository.requestEmailCode, AuthRepository.verifyEmailCode, AuthRepository.signInWithGoogle (+1 more) | sync | Ask Supabase Auth to send one one-time code |
| R-34 | LiveEngine | ConsentStore | ConsentStore.state | event | Observe the consent state and the privacy mode of the current owner |
| R-35 | TranscriptRepository | ConsentStore | ConsentStore.state | event | Observe the consent state and the privacy mode of the current owner |
| R-36 | TelemetryQueue | ConsentStore | ConsentStore.state | event | Observe the consent state and the privacy mode of the current owner |
| R-37 | PrivacyViewModel | ConsentStore | ConsentStore.state | event | Observe the consent state and the privacy mode of the current owner |
| R-38 | PreLiveViewModel | ConsentStore | ConsentStore.decided | event | Tell whether the current owner has a stored consent decision |
| R-39 | StartupService | ConsentStore | ConsentStore.decided | event | Tell whether the current owner has a stored consent decision |
| R-40 | SignInService | ConsentStore | ConsentStore.hasDecision | sync | Tell whether a given owner has a stored decision on the device |
| R-41 | ConsentService | ConsentStore | ConsentStore.save, ConsentStore.withdraw, ConsentStore.setPrivacyMode | sync | Store the three decisions with their times; mark them pending upload for an account |
| R-42 | LiveEngine | TelemetryQueue | TelemetryQueue.record | async | Queue an anonymous telemetry event; dropped unless consent (c) is on |
| R-43 | ConsentService | TelemetryQueue | TelemetryQueue.discardAll | sync | Discard the queued events and delete the anonymous install id |
| R-44 | DeleteAccountService | TelemetryQueue | TelemetryQueue.discardAll | sync | Discard the queued events and delete the anonymous install id |
| R-45 | ConsentService | SyncEngine | SyncEngine.requestSync | async | Request a sync pass; no-op in guest mode, offline or LIVE |
| R-46 | MergeService | SyncEngine | SyncEngine.requestSync | async | Request a sync pass; no-op in guest mode, offline or LIVE |
| R-47 | SignInService | SyncEngine | SyncEngine.requestSync, SyncEngine.restoreConsent | async | Request a sync pass; no-op in guest mode, offline or LIVE |
| R-48 | SessionRepository | SyncEngine | SyncEngine.requestSync | async | Request a sync pass; no-op in guest mode, offline or LIVE |
| R-49 | LocalDataManager | SyncEngine | SyncEngine.requestSync | async | Request a sync pass; no-op in guest mode, offline or LIVE |
| R-50 | SettingsViewModel | SyncEngine | SyncEngine.state | event | Observe the sync state (SP-14; the Account section of F01 shows no sync indicator) |
| R-51 | MyDataService | SyncEngine | SyncEngine.syncNow | sync | Run one sync pass and wait for it (export before the file is written) |
| R-52 | MergeService | LocalDataManager | LocalDataManager.countOwnerless, LocalDataManager.reassignOwnerless | sync | Count the records without an owner (owner `guest`) and move them to the account |
| R-53 | SignOutService | LocalDataManager | LocalDataManager.pendingChangeCount, LocalDataManager.deleteOwnerData | sync | Count the records of an owner pending upload |
| R-54 | DeleteAccountService | LocalDataManager | LocalDataManager.deleteOwnerData | sync | Delete every record of one owner on the device (records, consent, transcripts) |
| R-55 | MyDataViewModel | LocalDataManager | LocalDataManager.backupTo, LocalDataManager.storageReport, LocalDataManager.cleanReports (+1 more) | sync | Write the backup JSON file of one owner |
| R-56 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom, LocalDataManager.exportTo | sync | Add the records of a backup file to one owner; null slots means no script limit |
| R-57 | RetentionWorker | LocalDataManager | LocalDataManager.applyRetention | sync | Delete violation events older than 12 months (event time) and violation snapshots of sessions that ended more than 12 months ago, transcripts and log lines older than 30 days |
| R-58 | WorkManager | RetentionWorker | RetentionWorker.doWork | sync | Run one retention pass unless a session is LIVE (implements CoroutineWorker.doWork) |
| R-59 | LiveEngine | TranscriptRepository | TranscriptRepository.record | sync | Store a final text only when privacy mode is OFF and consent (b) is granted; true when stored |
| R-60 | ConsentService | TranscriptRepository | TranscriptRepository.deleteAll | sync | Delete every stored transcript (withdrawal of consent (b)) |
| R-61 | SyncEngine | TechLogStore | TechLogStore.append | sync | Append one technical log line |
| R-62 | LocalDataManager | TechLogStore | TechLogStore.purgeOlderThan | sync | Delete log lines older than the cutoff |
| R-63 | DeleteAccountService | TechLogStore | TechLogStore.clear | sync | Delete every log line (account deletion) |
| R-64 | AuthRepository | AccountPrefs | AccountPrefs.readSession, AccountPrefs.writeSession, AccountPrefs.clearSession (+2 more) | sync | Read the encrypted Auth session |
| R-65 | StartupService | AccountPrefs | AccountPrefs.guestChosen, AccountPrefs.onboardingCompleted, AccountPrefs.completeOnboarding | sync | Observe whether the user chose guest mode |
| R-66 | DeleteAccountService | AccountPrefs | AccountPrefs.resetOnboarding, AccountPrefs.setDeleteAttempt, AccountPrefs.clearDeleteAttempt | sync | Delete the marker and the default industries (back to first launch); keep the delete-attempt and wipe markers |
| R-67 | TelemetryQueue | AccountPrefs | AccountPrefs.installId, AccountPrefs.deleteInstallId | sync | Read the anonymous install id, creating it at first use |
| R-68 | AuthRepository | AccountDao | AccountDao.upsertUser | sync | Ensure the `users` row of the account |
| R-69 | ConsentStore | AccountDao | AccountDao.observeConsent, AccountDao.consentRows, AccountDao.upsertConsent | sync | Observe the consent rows of an owner |
| R-70 | TranscriptRepository | AccountDao | AccountDao.insertTranscript, AccountDao.deleteTranscripts | sync | Insert one transcript line |
| R-71 | LocalDataManager | AccountDao | AccountDao.deleteTranscripts, AccountDao.deleteTranscriptsOlderThan, AccountDao.userOf (+2 more) | sync | Delete the transcripts of one owner, or all when null |
| R-72 | TelemetryQueue | AccountDao | AccountDao.insertTelemetry, AccountDao.pendingTelemetry, AccountDao.deleteTelemetry (+1 more) | sync | Insert one queued telemetry event |
| R-73 | TechLogStore | AccountDao | AccountDao.insertLog, AccountDao.deleteLogsOlderThan, AccountDao.clearLogs | sync | Insert one log line |
| R-74 | LocalDataManager | UserTableDao | UserTableDao.countOwnerless, UserTableDao.reassignOwnerless, UserTableDao.countDirty (+6 more) | sync | Count the rows with owner `guest` in the synced tables |
| R-75 | SyncEngine | UserTableDao | UserTableDao.dirtyRows, UserTableDao.markSynced, UserTableDao.applyRemote | sync | Read the rows pending upload from the synced tables (the rows of personal keywords are never returned; violation events are not in a synced table) |
| R-76 | AuthRepository | Supabase | SupabaseAuthApi.sendEmailOtp, SupabaseAuthApi.verifyEmailOtp, SupabaseAuthApi.signInWithGoogleIdToken (+2 more) | sync | Ask Supabase Auth to mail one one-time code |
| R-77 | Supabase | Email OTP sender (SMTP behind Supabase Auth) | SmtpService.sendOtpMail | sync | Mail the one-time code; refuses at the hourly send limit (configuration of Supabase Auth, not code of the app) |
| R-78 | SyncEngine | Supabase | SupabaseRestApi.pushRows, SupabaseRestApi.pullRows | sync | Upsert rows into a Postgres table under row-level security |
| R-79 | TelemetryQueue | Supabase | SupabaseRestApi.insertTelemetry | sync | Insert a batch into the insert-only table `telemetry_events` |
| R-80 | AuthRepository | delete-account | DeleteAccountFunction.invoke | sync | Delete the Auth user and the server data of the caller (JWT in the Authorization header) |
| R-81 | LoginScreen | Credential Manager (Google sign-in) | CredentialManager.getCredential | sync | The Screen holds the Activity: it shows the system account picker and returns the Google identity (A-SP-61) |
| R-82 | RetentionScheduler | WorkManager | WorkManager.enqueueUniquePeriodicWork | sync | Schedule the daily retention work once |
| R-83 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-84 | TelemetryQueue | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-85 | AuthRepository | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-86 | RetentionWorker | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-87 | AccountViewModel | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-88 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-89 | SignOutService | LiveStateHolder | LiveActivityGate.isLive | event | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) |
| R-90 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-91 | TelemetryQueue | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-92 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-93 | SignInService | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-94 | DeleteAccountService | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-95 | AccountViewModel | NetworkMonitor | NetworkMonitor.isOnline | event | Observe network connectivity |
| R-96 | LocalDataManager | FileGateway | FileGateway.readText, FileGateway.writeText | sync | Read a backup file chosen by the user |
| R-97 | AccountViewModel | ExternalLauncher | ExternalLauncher.openUrl | sync | Open ACCOUNT_DELETION_URL in the browser |
| R-98 | AccountViewModel | EntitlementRepository | EntitlementRepository.current | event | Read the plan shown in the Account section |
| R-99 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache | sync | Delete the cached Pro entitlement on sign-out and account deletion |
| R-100 | DeleteAccountService | EntitlementRepository | EntitlementRepository.clearCache | sync | Delete the cached Pro entitlement on sign-out and account deletion |
| R-101 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript | sync | Ask how many scripts the owner may still save (Free: 3) |
| R-102 | LocalDataManager | ViolationRepository | ViolationRepository.purgeOlderThan | sync | Delete violation events whose time is before the cutoff (12 months) |
| R-103 | ViolationLogger | ViolationRepository | ViolationRepository.insert | sync | Store one violation event (term id, time, severity only) |
| R-104 | LocalDataManager | AppSettingsStore | AppSettingsStore.display, AppSettingsStore.feedback, AppSettingsStore.theme (+2 more) | sync | Read the display settings for the settings group of a backup file |
| R-105 | AuthRepository | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-106 | ConsentStore | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-107 | TranscriptRepository | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-108 | TelemetryQueue | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-109 | TechLogStore | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-110 | SyncEngine | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-111 | LocalDataManager | TimeSource | TimeSource.nowMs | sync | Read the current time for stamps and cutoffs |
| R-112 | LoginViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher of ViewModel work |
| R-113 | AccountViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher of ViewModel work |
| R-114 | MyDataViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher of ViewModel work |
| R-115 | AuthRepository | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-116 | ConsentStore | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-117 | TelemetryQueue | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-118 | LocalDataManager | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-119 | SyncEngine | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-120 | TranscriptRepository | AppDispatchers | AppDispatchers.io | sync | Dispatcher of Room, file and network work |
| R-121 | LiveEngine | SessionRepository | SessionRepository.get | sync | Read the downloaded session when Live Mode starts offline |
| R-122 | LiveEngine | AsrEngine | AsrEngine.start, AsrEngine.finals | sync | Start ASR (only after consent (a)) |
| R-123 | AppNavHost | MergeDialogHost | MergeDialogHost (hosted at the app root) | sync | AppNavHost places the dialog host at its root so that it appears over any destination screen |
| R-124 | SettingsScreen | AccountSection | AccountSection (hosted section) | sync | S12 of F14 hosts the Account section as its first section |
| R-125 | SettingsScreen | PrivacySection | PrivacySection (hosted section) | sync | S12 of F14 hosts the privacy section |
| R-126 | SettingsScreen | MyDataSection | MyDataSection (hosted section) | sync | S12 of F14 hosts the My-data section |
| R-127 | AiGenScreen | SignInGateDialog | SignInGateDialog.host | sync | S06 hosts the gate for a guest instead of calling the feature |
| R-128 | ExternalLauncher | Account-deletion request web page (static) | ExternalLauncher.openUrl | sync | The browser opens ACCOUNT_DELETION_URL; the page is a product outside the app |
| R-129 | delete-account | Supabase | DeleteAccountFunction.invoke | sync | The Edge Function deletes the Auth user and the server rows of the caller |
| R-130 | AppStartInitializer | SignOutService | SignOutService.resumePendingWipe | sync | At app start, finish a data wipe that was interrupted (durable marker) |
| R-131 | OnboardingViewModel | DictionaryStore | DictionaryStore.categories | sync | List the industries offered by S01 from the active dictionary version |
| R-132 | MyDataViewModel | DictionaryStore | DictionaryStore.cacheSizeBytes | sync | Read the size of the dictionary cache for the storage screen |
| R-133 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots | sync | Delete the violation figures of the report snapshots of sessions that ended before the cutoff (12 months, endedAtMs; a session without endedAtMs is kept) |
| R-134 | AppNavHost | OnboardingScreen | OnboardingScreen.Content | sync | Show S01 for the first launch and for the replay from S12 (replay does not rewrite the completed marker) |
| R-135 | PlanScreen | SignInGateDialog | SignInGateDialog.host | sync | S13 hosts the gate for a guest instead of calling the purchase or the restore |
| R-136 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take, ReturnTargetStore.clear | sync | Open the screen where the sign-in started, or clear the target when S02 is left without a sign-in |
| R-137 | PreLiveViewModel | ReturnTargetStore | ReturnTargetStore.remember | sync | Keep NavTarget(prelive, sessionId) before S09 opens the consent step |
| R-138 | AppStartInitializer | AuthRepository | AuthRepository.awaitLoaded | sync | Wait until the stored session is read |
| R-139 | AppStartInitializer | ConsentStore | ConsentStore.awaitLoaded | sync | Wait until the consent rows are read |
| R-140 | AppStartInitializer | RetentionScheduler | RetentionScheduler.schedule | sync | Schedule the daily retention work once at app start |
| R-141 | StartupService | AppStartGate | AppStartGate.await | sync | Wait for the load gate before the first screen is chosen |
| R-142 | ConsentService | AppStartGate | AppStartGate.await | sync | Wait for the load gate before a decision is stamped with the owner id |
| R-143 | SyncEngine | AppStartGate | AppStartGate.await | sync | Wait for the load gate before the first sync pass |
| R-144 | TranscriptRepository | AppStartGate | AppStartGate.await | sync | Wait for the load gate before a line is stamped with the owner id |
| R-145 | SignOutService | SyncEngine | SyncEngine.cancelAndJoin | sync | Cancel the running sync pass and wait for it before a wipe |
| R-146 | DeleteAccountService | SyncEngine | SyncEngine.cancelAndJoin | sync | Cancel the running sync pass and wait for it before a wipe |
| R-147 | SignOutService | AccountPrefs | AccountPrefs.setWipePending, AccountPrefs.wipePending, AccountPrefs.clearWipePending (+2 more) | sync | Keep the durable marker of an unfinished wipe |
| R-148 | LocalDataManager | PrivateFileStore | PrivateFileStore.deleteAll | sync | Delete the app-private files of the owner |
| R-149 | SignInGateDialog | AiGenScreen | GateCallback.onSignedIn, GateCallback.onDismiss | async | Tell the hosting screen how the gate ended |
| R-150 | SignInGateDialog | PlanScreen | GateCallback.onSignedIn, GateCallback.onDismiss | async | Tell the hosting screen how the gate ended |
| R-151 | LiveEngine | LiveStateHolder | LiveStateWriter.publish | sync | Publish the session state; the only writer (A-SP-48) |
| R-152 | PreCheckService | TechLogStore | TechLogStore.append | sync | Append one technical log line (A-SP-32) |
| R-153 | AppNavHost | AppStartGate | AppStartGate.ready | event | Show the start screen only after the gate is ready |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 OnboardingScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ONB |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.onboarding |

**Description:** The Onboarding screen S01 (route `onboarding`). It shows the 3 steps with the step indicator, the disclaimer of BR-005 on step 3 and the industry selection. Its entry point is `OnboardingScreen.Content(replay)`: AppNavHost passes `replay = false` on the first launch and `replay = true` when S12 opens the quick guide again (route `onboarding?replay=true`); a replay shows the same steps and never writes the completed marker again (A-SP-42, A-F01-170).

**Responsibilities:**
- Renders the 3 steps, the disclaimer text exactly as written in the SRS and the industry selection from UiState
- Sends every user action to the ViewModel as UiEvent
- Offers `Content(replay)`; a replay never rewrites the completed marker

**Required Permissions:** N/A

---

#### 2.2.1.2 LoginScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-LOGIN |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.login |

**Description:** The sign-in screen S02 (route `login`). It hosts the email entry, the one-time code entry, the Google button, the guest button and the separate consent screen with the data-processing notice entry.

**Responsibilities:**
- Renders the sign-in step or the consent step from UiState
- Sends every user action to the ViewModel as UiEvent
- Shows messages and navigation effects from UiEffect

**Required Permissions:** N/A

---

#### 2.2.1.3 SignInGateDialog

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-GATE |
| Layer | UI |
| Type | Compose Dialog |
| Package | app.livedirector.ui.account.gate |

**Description:** The sign-in gate dialog "Cần đăng nhập để dùng tính năng này" with the buttons "Đăng nhập" and "Để sau". Screens of features that need an account (S06, S13) host it over their own content through `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)` and call nothing of the feature while it shows (A-SP-33, A-SP-60, A-F01-170).

**Responsibilities:**
- Renders the gate message and its two buttons when a screen calls `host`
- Sends the button choice to the gate ViewModel
- Passes the route of the host screen as the screen to return to

**Required Permissions:** N/A

---

#### 2.2.1.4 MergeDialogHost

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-MERGE |
| Layer | UI |
| Type | Compose Dialog host (app root) |
| Package | app.livedirector.ui.account.merge |

**Description:** The merge dialog "Thêm dữ liệu trên máy vào tài khoản này?" with the buttons "Thêm" and "Không thêm". AppNavHost places it at the root so that it appears over any destination screen.

**Responsibilities:**
- Renders the merge dialog when a prompt is pending
- Sends the button choice to the merge ViewModel
- Shows the error message and keeps the dialog open on failure

**Required Permissions:** N/A

---

#### 2.2.1.5 AccountSection

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-SECTION |
| Layer | UI |
| Type | Compose section of S12 |
| Package | app.livedirector.ui.account |

**Description:** The section "Tài khoản" of S12, hosted by the Settings screen of F14. It shows the identity and plan or the guest text, the account entries, the sign-out dialog and the delete-account dialog.

**Responsibilities:**
- Renders the signed-in or the guest layout from UiState
- Shows the sign-out dialog and the delete confirmation
- Sends every user action to the ViewModel as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.6 PrivacySection

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-PRIV |
| Layer | UI |
| Type | Compose section of S12 |
| Package | app.livedirector.ui.privacy |

**Description:** The consent and privacy part of S12 and the data-processing notice screen. Each consent item has its own switch; the privacy mode has a switch; the notice entry opens a static text screen.

**Responsibilities:**
- Renders the three consent switches and the privacy mode switch
- Shows the notice screen and the delete entry for a signed-in user
- Sends every switch change to the ViewModel as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.7 MyDataSection

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-DATA |
| Layer | UI |
| Type | Compose section of S12 |
| Package | app.livedirector.ui.mydata |

**Description:** The section "Dữ liệu của tôi" of S12 (release P2): backup, restore, personal-data export and the storage screen with the clean action.

**Responsibilities:**
- Renders the four entries and the storage report
- Launches the file picker on request of the ViewModel
- Disables the entries while a session is LIVE

**Required Permissions:** N/A

---

#### 2.2.1.8 OnboardingViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ONBVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.onboarding |

**Description:** Holds the UiState of S01: current step, the industries offered, the selected industries and the state of the confirm control. It reads the industries from `DictionaryStore.categories()` and turns the other UiEvents into calls of StartupService (A-SP-41, A-F01-171).

**Responsibilities:**
- Tracks the step, the industries read from DictionaryStore and the selected industries
- Disables the confirmation while no industry is selected
- Calls StartupService to complete and then navigates to S02

**Required Permissions:** N/A

---

#### 2.2.1.9 LoginViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-LOGINVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.login |

**Description:** Holds the UiState of S02 (email entry, code entry, consent step, busy flag, error key). It calls the sign-in, consent and merge services and decides the next screen. For the Google button it only emits `LaunchGoogleCredential(requestId)`; LoginScreen calls Credential Manager with its Activity and sends back `GoogleCredentialReceived(idToken)` or `GoogleCredentialFailed(code)` (A-F01-203). After a sign-in it takes the NavTarget from ReturnTargetStore and opens it, else S03; it clears the target when the user enters guest mode or leaves S02 without a sign-in (A-F01-201).

**Responsibilities:**
- Runs one sign-in or consent command at a time
- Chooses the next step: consent screen or destination screen (the NavTarget, else S03)
- Arms the merge prompt and navigates to the destination
- Clears the NavTarget on guest entry and when S02 is left unsigned

**Required Permissions:** N/A

---

#### 2.2.1.10 SignInGateViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-GATEVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.account.gate |

**Description:** Handles the two buttons of the gate. "Đăng nhập" stores the NavTarget given to `host` in ReturnTargetStore and opens S02; "Để sau" closes the gate and reports `GateCallback.onDismiss` to the hosting screen. It never calls the feature behind the gate.

**Responsibilities:**
- Stores the NavTarget (route and session id) before opening S02
- Closes the gate without calling the feature and reports the dismissal
- Emits navigation and dismiss effects

**Required Permissions:** N/A

---

#### 2.2.1.11 MergeDialogViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-MERGEVM |
| Layer | Presentation |
| Type | Hilt ViewModel (activity scope) |
| Package | app.livedirector.ui.account.merge |

**Description:** Collects the pending merge prompt, calls MergeService for "Thêm" and "Không thêm" and keeps the dialog open when the merge fails.

**Responsibilities:**
- Publishes the dialog state from the pending prompt
- Starts one merge at a time
- Closes the dialog after success or after "Không thêm"

**Required Permissions:** N/A

---

#### 2.2.1.12 AccountViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-VM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.account |

**Description:** Holds the UiState of the Account section. It collects the auth state, the plan and the LIVE flag, and calls the sign-out and delete services or opens the deletion web page. It calls `ExternalLauncher.openUrl` itself, an exception to the rule that a ViewModel reaches the data layer through a use case that the SWE.2 coordinator accepts (A-F01-214).

**Responsibilities:**
- Builds the section state from auth state, plan and LIVE flag
- Starts sign-out, account deletion and the web page opening
- Remembers S12 as the screen to return to before sign-in, with `ReturnTargetStore.remember(NavTarget("settings", null))` (A-F01-201)

**Required Permissions:** N/A

---

#### 2.2.1.13 PrivacyViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-PRIVVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.privacy |

**Description:** Holds the UiState of the privacy part of S12. It collects the consent state and the auth state and calls ConsentService when a switch changes.

**Responsibilities:**
- Publishes the consent state and the privacy mode
- Applies one switch change through ConsentService
- Shows the delete-account entry only to a signed-in user

**Required Permissions:** N/A

---

#### 2.2.1.14 MyDataViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-DATAVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.mydata |

**Description:** Holds the UiState of the My-data section. It asks the UI to open the file picker, calls the backup, restore, export and clean operations, reads the size of the dictionary cache from `DictionaryStore.cacheSizeBytes()` for the storage screen and locks the entries while LIVE. It reads the storage report and runs the cleaning through `LocalDataManager` directly, an exception to the rule that a ViewModel reaches the data layer through a use case that the SWE.2 coordinator accepts (A-F01-214).

**Responsibilities:**
- Publishes the entries state and the storage report (the group DICTIONARY_CACHE comes from DictionaryStore, A-F01-172)
- Requests the file picker and runs the chosen operation
- Locks every entry while a session is LIVE

**Required Permissions:** N/A

---

#### 2.2.1.15 StartupService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-STARTUP |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Decides the first screen of the app from the onboarding marker, the auth state, the guest choice and the consent decision. It completes the onboarding; the list of industries is not its task any more (A-F01-171).

**Responsibilities:**
- Chooses the start destination at app start
- Stores the default industries and the completed marker

**Required Permissions:** N/A

---

#### 2.2.1.16 SignInService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-SIGNIN |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Orchestrates the sign-in commands: it checks the network, calls AuthRepository, then decides between the consent step and the destination screen. It holds no state in memory: the screen to return to is kept by ReturnTargetStore (A-F01-201, A-F01-202), and the Google ID token comes from the Screen (A-F01-203).

**Responsibilities:**
- Blocks sign-in while the device is offline
- Passes the Google ID token to AuthRepository
- Decides the next step after a successful sign-in

**Required Permissions:** N/A

---

#### 2.2.1.17 ConsentService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-CONSENT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Records the consent choices and applies the effect of each withdrawal: withdrawing (b) deletes the transcripts, withdrawing (c) discards the queue and the install id, withdrawing (a) only changes the state.

**Responsibilities:**
- Saves the three consent choices of the current owner
- Applies the effect of withdrawing one item
- Sets the privacy mode

**Required Permissions:** N/A

---

#### 2.2.1.18 MergeService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-MERGESVC |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Decides whether the merge prompt is shown and moves the records without an owner to the signed-in account in one all-or-nothing change. It is a `@Singleton` because LoginViewModel arms the prompt and MergeDialogViewModel (activity scope) reads it (A-F01-202). The consent rows of the guest are never moved: after "Thêm" and after "Không thêm" they stay without an owner and are hidden, and the decision of the account wins (A-F01-209).

**Responsibilities:**
- Publishes the merge prompt when records without an owner exist (consent rows not counted)
- Moves the records to the account and requests an upload
- Drops the prompt and changes no record when the user keeps the records without an owner

**Required Permissions:** N/A

---

#### 2.2.1.19 SignOutService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-SIGNOUT |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Runs the sign-out: counts the changes pending upload, signs out (revocation is best effort), clears the Pro entitlement cache and keeps or deletes the records of the account. It refuses while a session is LIVE. With "Xóa dữ liệu trên máy" it writes the durable wipe marker first, cancels and joins the running sync pass, deletes the data and only then clears the session and the marker; `resumePendingWipe` finishes an interrupted wipe at app start (A-F01-206, A-F01-207).

**Responsibilities:**
- Counts the records pending upload for the warning (synced tables only)
- Writes the wipe marker, stops the sync pass and deletes the account records on the device when asked
- Signs out, clears the Pro entitlement cache and finishes an interrupted wipe at app start

**Required Permissions:** N/A

---

#### 2.2.1.20 DeleteAccountService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-DELETE |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Deletes the account in the fixed order: backend first, then the data of the account on the device. When the backend request cannot be completed nothing is deleted. A durable delete-attempt marker is written before the request; a `401 invalid_jwt` answer while the marker exists means that an earlier request had deleted the user, so the local wipe goes on (A-F01-208).

**Responsibilities:**
- Requires a network connection before the request
- Deletes the local data (after stopping the sync pass) only after the backend accepted or reported the user as already deleted
- Resets onboarding and clears the entitlement cache

**Required Permissions:** N/A

---

#### 2.2.1.21 MyDataService

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-ACC-MYDATASVC |
| Layer | Domain |
| Type | Kotlin use case (pure) |
| Package | app.livedirector.ui.account.domain |

**Description:** Orchestrates the two My-data operations that cross modules: restore (asks the Free limit before adding scripts) and export (synchronizes first when signed in).

**Responsibilities:**
- Computes the free script slots for a restore
- Synchronizes before the export when signed in
- Passes the owner and the chosen file to the manager

**Required Permissions:** N/A

---

#### 2.2.1.22 AuthRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-AUTH |
| Layer | Data |
| Type | Repository (Supabase Auth + Credential Manager); guest mode |
| Package | app.livedirector.core.auth |

**Description:** Owns the auth state, the owner id and the session kept on the device. It signs in by email one-time code or by a Google ID token that the Screen obtained (it never calls Credential Manager and receives no Context, A-F01-203), signs out, deletes the account through the Edge Function and provides the JWT. The auth state is `Authenticating` until the stored session is read; `awaitLoaded()` returns after that (A-F01-211).

**Responsibilities:**
- Publishes the auth state and the owner id (user id or guest)
- Signs in, signs out and deletes the account
- Keeps the session on the device and defers the refresh offline and in LIVE

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android | Reach Supabase over HTTPS (normal permission, declared in the manifest) |

---

#### 2.2.1.23 ConsentStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CONSENT |
| Layer | Data |
| Type | Store (Room, owner-scoped) |
| Package | app.livedirector.core.consent |

**Description:** Stores the three consent items and the privacy mode per owner with the decision time of each item. It publishes the state of the current owner and tells whether the owner has decided. Until the rows are read the state denies (a), (b), (c) and keeps the privacy mode on, and `decided` is false; `awaitLoaded()` returns after the read (A-F01-211).

**Responsibilities:**
- Publishes the consent state of the current owner
- Saves a decision and marks it pending upload for an account
- Records a withdrawal and the privacy mode

**Required Permissions:** N/A

---

#### 2.2.1.24 TelemetryQueue

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-TELEM |
| Layer | Data |
| Type | Queue (local; consent-gated) |
| Package | app.livedirector.core.telemetry |

**Description:** Records anonymous telemetry events of 5 fields only while consent (c) is granted, keeps them in a local queue and uploads batches (50 events or 24 hours) when online and not LIVE. The event name is one of the 5 values of `TelemetryEventName` (`session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`, A-F01-213); the upload goes to the telemetry endpoint of the project and the server keeps 90 days (A-F01-224).

**Responsibilities:**
- Drops every event while consent (c) is not granted
- Adds the anonymous install id and queues the event
- Uploads a batch when online and not LIVE, and discards on withdrawal

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android | Reach Supabase over HTTPS (normal permission, declared in the manifest) |

---

#### 2.2.1.25 LocalDataManager

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-LOCALDATA |
| Layer | Data |
| Type | Backup, restore, export, wipe |
| Package | app.livedirector.core.localdata |

**Description:** Works on the local data of one owner: reassigns, counts and deletes records by owner (synced and local-only tables), writes and reads the backup and export files (the local-only report tables included), reports the storage of sessions and reports, cleans old reports and applies the retention periods, including the violation snapshots of F11 (A-SP-40, A-F01-167, A-F01-168). `deleteOwnerData` also deletes the `users` row and the app-private files and covers every table of the `TableSpec` list (A-F01-205); the manual cleaning also removes the violation snapshots of the old reports (A-F01-221).

**Responsibilities:**
- Reassigns, counts and deletes records by owner, local-only tables included
- Writes and reads the backup and export JSON files
- Reports the storage, cleans reports and applies retention (events, snapshots, transcripts, log lines)

**Required Permissions:** N/A

---

#### 2.2.1.26 SyncEngine

| Item | Value |
| --- | --- |
| Component ID | CMP-SYNC-ENGINE |
| Layer | Data |
| Type | Sync manager (offline-first, last-write-wins) |
| Package | app.livedirector.sync |

**Description:** Uploads the pending records and downloads the newer ones for a signed-in owner, last write wins by `updated_at`. It runs only when online and not LIVE and sends nothing in guest mode. It loops over the synced tables of the `TableSpec` list only; the non-synced tables are never read by it (A-SP-40, A-F01-167, A-F01-204). A pass takes the owner epoch at its start and drops its results when the epoch changed; `cancelAndJoin` bumps the epoch and waits for the pass (A-F01-206). A pass waits on `AppStartGate.await()` before its first run, uploads in batches of 200 rows and stops at the next batch boundary when a session turns LIVE (A-F01-218, A-F01-219).

**Responsibilities:**
- Runs a sync pass on each trigger when its conditions hold
- Keeps failed or rejected records pending and writes a technical log
- Stops and joins the running pass on request and restores the consent records of an account after sign-in

**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.INTERNET | Android | Reach Supabase over HTTPS (normal permission, declared in the manifest) |

---

#### 2.2.1.27 TranscriptRepository

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-TRANSCRIPT |
| Layer | Data |
| Type | Repository (Room; device only) |
| Package | app.livedirector.core.transcript |

**Description:** Receives the ASR final texts of a LIVE session and stores one only when the privacy mode is OFF and consent (b) is granted. Transcripts stay on the device and are never uploaded. It waits on `AppStartGate.await()` before it stamps a line with the owner id (A-F01-211).

**Responsibilities:**
- Applies the two storage conditions to every final text
- Stores the transcript line on the device only
- Deletes transcripts on withdrawal, by owner or by age

**Required Permissions:** N/A

---

#### 2.2.1.28 TechLogStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-TECHLOG |
| Layer | Data |
| Type | Store (Room) |
| Package | app.livedirector.core.techlog |

**Description:** Keeps short technical log lines, for example a failed sync pass, for 30 days. A log line holds no user content.

**Responsibilities:**
- Appends one technical log line
- Purges log lines older than a cutoff
- Clears all log lines on account deletion

**Required Permissions:** N/A

---

#### 2.2.1.29 AccountPrefs

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-PREFS |
| Layer | Data |
| Type | Store (DataStore; session encrypted) |
| Package | app.livedirector.core.account |

**Description:** Key-value store on the device. The Auth session is encrypted with a key from the Android Keystore. It also keeps the guest flag, the onboarding marker with the default industries, the anonymous install id and two durable markers: `wipe_pending = ownerId` (a wipe is unfinished) and the delete-attempt marker (a delete-account request was sent), A-F01-207, A-F01-208.

**Responsibilities:**
- Reads, writes and clears the encrypted Auth session
- Keeps the guest flag, the onboarding state and the two durable markers
- Creates and deletes the anonymous install id

**Required Permissions:** N/A

---

#### 2.2.1.30 AccountDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-DAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.account |

**Description:** Room access to the tables owned by F01. Each user table carries `owner_id`, `updated_at`, `deleted_at` and `dirty` (A-SP-20).

**Responsibilities:**
- Reads, observes and upserts the consent rows of an owner
- Inserts and deletes transcripts, telemetry events and log lines
- Upserts and deletes the `users` row of an account

**Required Permissions:** N/A

---

#### 2.2.1.31 UserTableDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-TABLES |
| Layer | Data |
| Type | Room DAO (raw queries over the synced and local-only tables) |
| Package | app.livedirector.core.account |

**Description:** Generic Room access to the user tables, driven by one `TableSpec` per table (name, owner column, updated column, deleted column, dirty column, sync flag; 2.4.1, A-F01-204, A-SP-57). It is the only code that performs the four system operations (change of owner, marking synced, applying remote rows, deleting by owner); the business writes stay with the repository that owns the table, which must not assume that it is the only writer. It never uses the DAO of another function.

**Responsibilities:**
- Counts, reassigns and deletes rows by owner in one transaction, per TableSpec
- Reads the rows pending upload and marks them synced only up to the uploaded `updated_at`
- Applies remote rows by last-write-wins and adds backup rows

**Required Permissions:** N/A

---

#### 2.2.1.32 RetentionWorker

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-RETENTION |
| Layer | Data |
| Type | WorkManager worker |
| Package | app.livedirector.core.localdata |

**Description:** Periodic background work that asks LocalDataManager to apply the retention periods. It does nothing while a session is LIVE. WorkManager creates the worker, so the worker cannot schedule itself: RetentionScheduler schedules it (A-F01-212).

**Responsibilities:**
- Runs `doWork` once a day when WorkManager starts it
- Skips the run while a session is LIVE
- Calls LocalDataManager to delete data past its retention

**Required Permissions:** N/A — WorkManager needs no permission for a periodic work without a foreground service

---

#### 2.2.1.33 ReturnTargetStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-RTS |
| Layer | Core |
| Type | Singleton holder (RAM) |
| Package | app.livedirector.core.auth |

**Description:** Holds the `NavTarget(route, sessionId?)` of the screen to open after a sign-in (SP-30, A-SP-60). The component that blocks a guest (SignInGateViewModel for S06 and S13, PreLiveViewModel for S09, AccountViewModel for S12) calls `remember`; LoginViewModel calls `take` after a successful sign-in and `clear` when the user enters guest mode or leaves S02 without a sign-in. The value lives only in memory and is lost with the process (A-F01-201).

**Responsibilities:**
- Keeps one NavTarget at a time; a new `remember` replaces the old one
- Returns the NavTarget once and forgets it (`take`)
- Forgets the NavTarget on `clear`

**Required Permissions:** N/A

---

#### 2.2.1.34 RetentionScheduler

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-RETSCHED |
| Layer | Data |
| Type | WorkManager scheduler |
| Package | app.livedirector.core.localdata |

**Description:** Schedules the unique periodic work `retention` (period 1 day) once at app start; a repeat call keeps the existing work. AppStartInitializer calls it. It holds no retention logic (A-F01-212).

**Responsibilities:**
- Enqueues the unique periodic work with the policy "keep"
- Leaves the retention pass to RetentionWorker

**Required Permissions:** N/A — WorkManager needs no permission for a periodic work without a foreground service

---

#### 2.2.1.35 PrivateFileStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-ACC-FILES |
| Layer | Data |
| Type | Adapter (app-private files) |
| Package | app.livedirector.core.localdata |

**Description:** Deletes the files that the app keeps in its private user-data folder (staging copies of backup and export files, the log folder of `GuardianTechLog` and other private files of the owner). It never touches the Room database files, which are emptied through the DAOs (A-F01-205).

**Responsibilities:**
- Deletes the files of the user-data folder and reports how many were deleted
- Leaves the database files and the DataStore files alone

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in AccountPrivacy function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | AppNavHost | CMP-UI-NAV | UI | Compose NavHost of the app (coordinator). It shows the first screen only when `AppStartGate.ready` is true, asks StartupService for it, hosts MergeDialogHost at its root, shows S01 through `OnboardingScreen.Content(replay)` (also for the route `onboarding?replay=true` from S12, A-SP-34, A-SP-42) and navigates on every `UiEffect.Navigate`. After a sign-in, when the route of the `NavTarget` is already in the back stack it calls `popBackStack` to it, so that the screen keeps its state; otherwise it navigates to it as a new destination (A-SP-69). | LD_Onboarding_UC_001: choose S01, S02 or S03 at launch<br>LD_AccountAuth_UC_005: host the merge dialog over the destination screen |
| 2 | SettingsScreen | CMP-UI-SETTINGS | UI | S12 container owned by F14. It hosts AccountSection, PrivacySection and MyDataSection as its sections. | LD_AccountAuth_UC_007: show the Account section first<br>LD_ConsentPrivacy_UC_002: show the privacy switches |
| 3 | AiGenScreen | CMP-UI-AIGEN | UI | S06 AI script screen owned by F03. For a guest it hosts SignInGateDialog through `SignInGateDialog.host(returnTarget, callback)` instead of calling the feature and implements `GateCallback.onSignedIn` and `onDismiss`. | LD_AccountAuth_UC_004: host the sign-in gate for a guest |
| 4 | AiGenViewModel | CMP-UI-AIGENVM | Presentation | S06 ViewModel owned by F03. It reads the auth state; for a guest it shows the gate and makes no `generate-script` call. | LD_AccountAuth_UC_004: detect a guest and request the gate |
| 5 | PreLiveViewModel | CMP-UI-PRELIVEVM | Presentation | S09 ViewModel owned by F10. Before the first use of the microphone it reads whether the owner has decided on consent; when not, it calls `ReturnTargetStore.remember(NavTarget("prelive", sessionId))` and opens the consent screen. | LD_ConsentPrivacy_UC_001: open the consent screen for a guest before the first microphone use |
| 6 | LiveEngine | CMP-LIVE-ENGINE | Domain | Live session state machine owned by F10; it writes the state through `LiveStateWriter.publish` into LiveStateHolder and is injected by no component of F01. It reads the consent state before starting ASR and hands the ASR final texts to TranscriptRepository. | LD_AccountAuth_UC_002: enter LIVE offline without a sign-in prompt<br>LD_ConsentPrivacy_UC_003: hand each ASR final text to the transcript policy |
| 7 | AsrEngine | CMP-ASR | Data | Speech recognition owned by F10. It is started only after consent (a) is granted and delivers the final texts that the transcript policy may store. | LD_AccountAuth_UC_002: start ASR offline<br>LD_ConsentPrivacy_UC_003: deliver a final text |
| 8 | ViolationLogger | CMP-LIVE-LOG | Data | F08 writer of violation events. It stores only the term, the time and the severity (BR-004) through ViolationRepository. | LD_ConsentPrivacy_UC_003: store a violation event while the privacy mode is ON |
| 9 | ViolationRepository | CMP-CORE-VIOL | Data | F08 repository of violation events. F01 calls `purgeOlderThan` for the 12-month retention; ViolationLogger inserts events. | LD_ConsentPrivacy_UC_003: store a violation event<br>LD_UserDataSync_UC_002: purge events older than 12 months |
| 10 | SessionRepository | CMP-CORE-SESS | Data | F02 repository of sessions. LiveEngine reads the downloaded session from it when Live Mode starts without network. | LD_AccountAuth_UC_002: read the downloaded session offline |
| 11 | EntitlementRepository | CMP-BILL-ENT | Data | F13 source of the plan (a guest is always FREE). F01 reads the plan for the Account section, clears its cache on sign-out and account deletion, and asks the script quota for a restore. | LD_AccountAuth_UC_006: clear the Pro entitlement cache<br>LD_AccountAuth_UC_007: show the current plan<br>LD_LocalData_UC_002: ask the Free script limit |
| 12 | NetworkMonitor | CMP-CORE-NET | Data | Core adapter of ConnectivityManager. F01 reads the online flag to allow sign-in, deletion and sync, and to refuse them offline. | LD_AccountAuth_UC_001: block sign-in offline<br>LD_AccountAuth_UC_003: require a connection for deletion |
| 13 | LiveStateHolder | CMP-CORE-LSH | Core | Core singleton (SP-28, A-SP-48) that implements LiveStateReader, LiveStateWriter and `LiveActivityGate`; its one writer is LiveEngine. Sync, telemetry upload, retention, token refresh, sign-out and the My-data entries stop while `isLive` is true. | LD_AccountAuth_UC_006: disable sign-out while LIVE<br>LD_UserDataSync_UC_001: defer synchronization while LIVE |
| 14 | AppSettingsStore | CMP-CORE-SET | Data | F14 store of the app settings (display, feedback, theme, language). LocalDataManager reads the four settings objects for the backup file and applies a setting of a restored file through it. | LD_LocalData_UC_001: read the settings for the backup file<br>LD_LocalData_UC_002: apply a setting of the file that the owner has not changed |
| 15 | FileGateway | CMP-CORE-FILE | Data | Core adapter of the Storage Access Framework. LocalDataManager reads and writes the backup and export files through it. | LD_LocalData_UC_001: write the backup file<br>LD_LocalData_UC_002: read the backup file |
| 16 | ExternalLauncher | CMP-CORE-LAUNCH | Data | F14 adapter of Custom Tabs / ACTION_VIEW. AccountViewModel opens ACCOUNT_DELETION_URL through it. | LD_AccountAuth_UC_008: open the deletion-request web page |
| 17 | TimeSource | CMP-CORE-TIME | Core | Core clock. Gives the current time for `updated_at`, decision times and retention cutoffs. | LD_ConsentPrivacy_UC_001: stamp the decision time<br>LD_UserDataSync_UC_002: compute the retention cutoff |
| 18 | AppDispatchers | CMP-CORE-DISP | Core | Core dispatcher provider. F01 uses the Main dispatcher in ViewModels and the IO dispatcher for Room, files and network. | LD_AccountAuth_UC_001: pick the IO dispatcher for the network call |
| 19 | delete-account | CMP-EF-ACCDEL | Backend | Supabase Edge Function (5th function, A-SP-19). It checks the JWT, deletes the Auth user and the server data of the account and answers with the result. Contract in 2.4.1. | LD_AccountAuth_UC_003: delete the account and its server data |
| 20 | Supabase | EXT-SUPABASE | External | Backend of the app: Auth (email one-time code, Google ID token, refresh, revoke), Postgres tables under row-level security for sync and telemetry. API not yet verified (A-028 of SWE.1). | LD_AccountAuth_UC_001: send the one-time code and create the session<br>LD_UserDataSync_UC_001: store the synchronized records |
| 21 | Email OTP sender (SMTP behind Supabase Auth) | EXT-SMTP | External | SMTP service of the project that Supabase Auth uses to mail the one-time code; the hourly send limit is UNKNOWN. | LD_AccountAuth_UC_001: mail the one-time code or refuse at the send limit |
| 22 | Account-deletion request web page (static) | EXT-DELETION-WEB | External | Public static web page outside the app at ACCOUNT_DELETION_URL. It states the app name, how to request deletion, the deleted data, the 30-day removal and the email verification. | LD_AccountAuth_UC_008: show the deletion-request instructions |
| 23 | Credential Manager (Google sign-in) | PLT-CREDMGR | Platform | Android Credential Manager (`androidx.credentials`). It shows the system Google account picker and returns the Google identity to LoginScreen, which calls it with its Activity (A-SP-61); it needs Google Play services and a Google account on the device. | LD_AccountAuth_UC_001: obtain the Google identity |
| 24 | WorkManager | PLT-WORKMGR | Platform | Jetpack WorkManager (`androidx.work`). It runs the daily retention work that RetentionScheduler schedules. | LD_UserDataSync_UC_002: schedule and run the retention work |
| 25 | DictionaryStore | CMP-DICT | Data | F12 repository of the dictionary (not a new component). `categories()` gives the industries of S01 and `cacheSizeBytes()` the size of the dictionary cache for the storage screen (A-SP-41). | LD_Onboarding_UC_001: list the industries on step 3<br>LD_LocalData_UC_004: read the size of the dictionary cache |
| 26 | ReportRepository | CMP-CORE-RPT | Data | F11 repository of the post-live report (not a new component). Its table `session_reports` is local-only; F01 calls `purgeViolationSnapshots` in the 12-month retention (A-SP-40). | LD_UserDataSync_UC_002: purge the violation snapshots older than 12 months |
| 27 | PlanScreen | CMP-UI-PLAN | UI | S13 plan screen owned by F13 (not a new component). For a guest it hosts SignInGateDialog through `SignInGateDialog.host(NavTarget("plan", null), callback)` instead of calling the purchase or the restore (A-SP-33, A-SP-53, A-SP-60) and implements `GateCallback`. | LD_AccountAuth_UC_004: host the sign-in gate for a guest |
| 28 | AppStartGate | CMP-CORE-ASG | Core | Core gate (SP-29, A-SP-51), ready when the stored session and the consent rows are read. StartupService, ConsentService, SyncEngine and TranscriptRepository wait on `await()` before they stamp an owner id or read the consent; AppNavHost observes `ready`. | LD_Onboarding_UC_001: gate the first screen |
| 29 | AppStartInitializer | CMP-APP-INIT | Core | Application start task of the `app` module (A-SP-51). It finishes an interrupted wipe, waits for `awaitLoaded` of AuthRepository and ConsentStore (at most 2 s), makes AppStartGate ready and calls RetentionScheduler. | LD_Onboarding_UC_001: start-up order<br>LD_AccountAuth_UC_006: finish an interrupted wipe |
| 30 | SettingsViewModel | CMP-UI-SETTINGSVM | Presentation | S12 ViewModel owned by F14. It reads `SyncEngine.state` (SP-14); F01 adds no sync indicator to its own section (A-F01-215). | LD_AccountAuth_UC_007: reads the sync state for S12 |
| 31 | PreCheckService | CMP-LIVE-PRE | Domain | F04 service (not a new component). It appends technical log lines through `TechLogStore.append` (A-SP-32). | LD_UserDataSync_UC_002: its log lines are purged after 30 days |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | OnboardingScreen | OnboardingViewModel | Presentation Dependency | OnboardingScreen uses 3 interfaces of OnboardingViewModel, for example OnboardingViewModel.onEvent | UI to Presentation |
| 2 | LoginScreen | LoginViewModel | Presentation Dependency | LoginScreen uses 3 interfaces of LoginViewModel, for example LoginViewModel.onEvent | UI to Presentation |
| 3 | SignInGateDialog | SignInGateViewModel | Presentation Dependency | SignInGateDialog uses 2 interfaces of SignInGateViewModel, for example SignInGateViewModel.onEvent | UI to Presentation |
| 4 | MergeDialogHost | MergeDialogViewModel | Presentation Dependency | MergeDialogHost uses 3 interfaces of MergeDialogViewModel, for example MergeDialogViewModel.onEvent | UI to Presentation |
| 5 | AccountSection | AccountViewModel | Presentation Dependency | AccountSection uses 3 interfaces of AccountViewModel, for example AccountViewModel.onEvent | UI to Presentation |
| 6 | PrivacySection | PrivacyViewModel | Presentation Dependency | PrivacySection uses 3 interfaces of PrivacyViewModel, for example PrivacyViewModel.onEvent | UI to Presentation |
| 7 | MyDataSection | MyDataViewModel | Presentation Dependency | MyDataSection uses 3 interfaces of MyDataViewModel, for example MyDataViewModel.onEvent | UI to Presentation |
| 8 | AppNavHost | StartupService | UseCase Dependency | Choose the first screen at app start from onboarding marker, auth state, guest flag and consent decision | UI to Domain |
| 9 | OnboardingViewModel | StartupService | UseCase Dependency | Store the default industries and the onboarding-completed marker together | Presentation to Domain |
| 10 | LoginViewModel | SignInService | UseCase Dependency | LoginViewModel uses 4 interfaces of SignInService, for example SignInService.requestEmailCode | Presentation to Domain |
| 11 | SignInGateViewModel | ReturnTargetStore | UseCase Dependency | Keep the NavTarget to return to after sign-in in memory | Presentation to Core |
| 12 | AccountViewModel | ReturnTargetStore | UseCase Dependency | Keep the NavTarget to return to after sign-in in memory | Presentation to Core |
| 13 | LoginViewModel | ConsentService | UseCase Dependency | Save the three consent choices of the current owner | Presentation to Domain |
| 14 | PrivacyViewModel | ConsentService | UseCase Dependency | PrivacyViewModel uses 2 interfaces of ConsentService, for example ConsentService.withdraw | Presentation to Domain |
| 15 | LoginViewModel | MergeService | UseCase Dependency | Publish the merge prompt when records without an owner exist (after the consent step) | Presentation to Domain |
| 16 | MergeDialogViewModel | MergeService | UseCase Dependency | MergeDialogViewModel uses 3 interfaces of MergeService, for example MergeService.prompt | Presentation to Domain |
| 17 | AccountViewModel | SignOutService | UseCase Dependency | AccountViewModel uses 2 interfaces of SignOutService, for example SignOutService.pendingChanges | Presentation to Domain |
| 18 | AccountViewModel | DeleteAccountService | UseCase Dependency | Delete the account on the server first, then the data on the device | Presentation to Domain |
| 19 | MyDataViewModel | MyDataService | UseCase Dependency | MyDataViewModel uses 2 interfaces of MyDataService, for example MyDataService.restore | Presentation to Domain |
| 20 | AccountViewModel | AuthRepository | Flow Subscription | Observe guest or signed-in state | Presentation to Data |
| 21 | AiGenViewModel | AuthRepository | Flow Subscription | Observe guest or signed-in state | Presentation to Data |
| 22 | StartupService | AuthRepository | Flow Subscription | Observe guest or signed-in state | Domain to Data |
| 23 | PrivacyViewModel | AuthRepository | Flow Subscription | Observe guest or signed-in state | Presentation to Data |
| 24 | ConsentStore | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Data to Data |
| 25 | SyncEngine | AuthRepository | Repository Dependency | SyncEngine uses 2 interfaces of AuthRepository, for example AuthRepository.ownerId | Data to Data |
| 26 | SignOutService | AuthRepository | Repository Dependency | SignOutService uses 2 interfaces of AuthRepository, for example AuthRepository.ownerId | Domain to Data |
| 27 | DeleteAccountService | AuthRepository | Repository Dependency | DeleteAccountService uses 2 interfaces of AuthRepository, for example AuthRepository.ownerId | Domain to Data |
| 28 | MyDataViewModel | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Presentation to Data |
| 29 | MyDataService | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Domain to Data |
| 30 | ConsentService | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Domain to Data |
| 31 | MergeService | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Domain to Data |
| 32 | SessionRepository | AuthRepository | Flow Subscription | Read the owner id: user id or the constant `guest` | Data to Data |
| 33 | SignInService | AuthRepository | Repository Dependency | SignInService uses 4 interfaces of AuthRepository, for example AuthRepository.requestEmailCode | Domain to Data |
| 34 | LiveEngine | ConsentStore | Flow Subscription | Observe the consent state and the privacy mode of the current owner | Domain to Data |
| 35 | TranscriptRepository | ConsentStore | Flow Subscription | Observe the consent state and the privacy mode of the current owner | Data to Data |
| 36 | TelemetryQueue | ConsentStore | Flow Subscription | Observe the consent state and the privacy mode of the current owner | Data to Data |
| 37 | PrivacyViewModel | ConsentStore | Flow Subscription | Observe the consent state and the privacy mode of the current owner | Presentation to Data |
| 38 | PreLiveViewModel | ConsentStore | Flow Subscription | Tell whether the current owner has a stored consent decision | Presentation to Data |
| 39 | StartupService | ConsentStore | Flow Subscription | Tell whether the current owner has a stored consent decision | Domain to Data |
| 40 | SignInService | ConsentStore | Repository Dependency | Tell whether a given owner has a stored decision on the device | Domain to Data |
| 41 | ConsentService | ConsentStore | Repository Dependency | ConsentService uses 3 interfaces of ConsentStore, for example ConsentStore.save | Domain to Data |
| 42 | LiveEngine | TelemetryQueue | Repository Dependency | Queue an anonymous telemetry event; dropped unless consent (c) is on | Domain to Data |
| 43 | ConsentService | TelemetryQueue | Repository Dependency | Discard the queued events and delete the anonymous install id | Domain to Data |
| 44 | DeleteAccountService | TelemetryQueue | Repository Dependency | Discard the queued events and delete the anonymous install id | Domain to Data |
| 45 | ConsentService | SyncEngine | Repository Dependency | Request a sync pass; no-op in guest mode, offline or LIVE | Domain to Data |
| 46 | MergeService | SyncEngine | Repository Dependency | Request a sync pass; no-op in guest mode, offline or LIVE | Domain to Data |
| 47 | SignInService | SyncEngine | Repository Dependency | SignInService uses 2 interfaces of SyncEngine, for example SyncEngine.requestSync | Domain to Data |
| 48 | SessionRepository | SyncEngine | Repository Dependency | Request a sync pass; no-op in guest mode, offline or LIVE | Data to Data |
| 49 | LocalDataManager | SyncEngine | Repository Dependency | Request a sync pass; no-op in guest mode, offline or LIVE | Data to Data |
| 50 | SettingsViewModel | SyncEngine | Flow Subscription | Observe the sync state (SP-14; the Account section of F01 shows no sync indicator) | Presentation to Data |
| 51 | MyDataService | SyncEngine | Repository Dependency | Run one sync pass and wait for it (export before the file is written) | Domain to Data |
| 52 | MergeService | LocalDataManager | Repository Dependency | MergeService uses 2 interfaces of LocalDataManager, for example LocalDataManager.countOwnerless | Domain to Data |
| 53 | SignOutService | LocalDataManager | Repository Dependency | SignOutService uses 2 interfaces of LocalDataManager, for example LocalDataManager.pendingChangeCount | Domain to Data |
| 54 | DeleteAccountService | LocalDataManager | Repository Dependency | Delete every record of one owner on the device (records, consent, transcripts) | Domain to Data |
| 55 | MyDataViewModel | LocalDataManager | Repository Dependency | MyDataViewModel uses 4 interfaces of LocalDataManager, for example LocalDataManager.backupTo | Presentation to Data |
| 56 | MyDataService | LocalDataManager | Repository Dependency | MyDataService uses 2 interfaces of LocalDataManager, for example LocalDataManager.restoreFrom | Domain to Data |
| 57 | RetentionWorker | LocalDataManager | Repository Dependency | Delete violation events older than 12 months (event time) and violation snapshots of sessions that ended more than 12 months ago, transcripts and log lines older than 30 days | Data to Data |
| 58 | WorkManager | RetentionWorker | Callback Dependency | Run one retention pass unless a session is LIVE (implements CoroutineWorker.doWork) | Platform to Data |
| 59 | LiveEngine | TranscriptRepository | Repository Dependency | Store a final text only when privacy mode is OFF and consent (b) is granted; true when stored | Domain to Data |
| 60 | ConsentService | TranscriptRepository | Repository Dependency | Delete every stored transcript (withdrawal of consent (b)) | Domain to Data |
| 61 | SyncEngine | TechLogStore | Repository Dependency | Append one technical log line | Data to Data |
| 62 | LocalDataManager | TechLogStore | Repository Dependency | Delete log lines older than the cutoff | Data to Data |
| 63 | DeleteAccountService | TechLogStore | Repository Dependency | Delete every log line (account deletion) | Domain to Data |
| 64 | AuthRepository | AccountPrefs | Repository Dependency | AuthRepository uses 5 interfaces of AccountPrefs, for example AccountPrefs.readSession | Data to Data |
| 65 | StartupService | AccountPrefs | Repository Dependency | StartupService uses 3 interfaces of AccountPrefs, for example AccountPrefs.guestChosen | Domain to Data |
| 66 | DeleteAccountService | AccountPrefs | Repository Dependency | DeleteAccountService uses 3 interfaces of AccountPrefs, for example AccountPrefs.resetOnboarding | Domain to Data |
| 67 | TelemetryQueue | AccountPrefs | Repository Dependency | TelemetryQueue uses 2 interfaces of AccountPrefs, for example AccountPrefs.installId | Data to Data |
| 68 | AuthRepository | AccountDao | Persistence Dependency | Ensure the `users` row of the account | Data to Data |
| 69 | ConsentStore | AccountDao | Persistence Dependency | ConsentStore uses 3 interfaces of AccountDao, for example AccountDao.observeConsent | Data to Data |
| 70 | TranscriptRepository | AccountDao | Persistence Dependency | TranscriptRepository uses 2 interfaces of AccountDao, for example AccountDao.insertTranscript | Data to Data |
| 71 | LocalDataManager | AccountDao | Persistence Dependency | LocalDataManager uses 5 interfaces of AccountDao, for example AccountDao.deleteTranscripts | Data to Data |
| 72 | TelemetryQueue | AccountDao | Persistence Dependency | TelemetryQueue uses 4 interfaces of AccountDao, for example AccountDao.insertTelemetry | Data to Data |
| 73 | TechLogStore | AccountDao | Persistence Dependency | TechLogStore uses 3 interfaces of AccountDao, for example AccountDao.insertLog | Data to Data |
| 74 | LocalDataManager | UserTableDao | Persistence Dependency | LocalDataManager uses 9 interfaces of UserTableDao, for example UserTableDao.countOwnerless | Data to Data |
| 75 | SyncEngine | UserTableDao | Persistence Dependency | SyncEngine uses 3 interfaces of UserTableDao, for example UserTableDao.dirtyRows | Data to Data |
| 76 | AuthRepository | Supabase | External Dependency | AuthRepository uses 5 interfaces of Supabase, for example SupabaseAuthApi.sendEmailOtp | Data to External |
| 77 | Supabase | Email OTP sender (SMTP behind Supabase Auth) | External Dependency | Mail the one-time code; refuses at the hourly send limit (configuration of Supabase Auth, not code of the app) | External to External |
| 78 | SyncEngine | Supabase | External Dependency | SyncEngine uses 2 interfaces of Supabase, for example SupabaseRestApi.pushRows | Data to External |
| 79 | TelemetryQueue | Supabase | External Dependency | Insert a batch into the insert-only table `telemetry_events` | Data to External |
| 80 | AuthRepository | delete-account | Backend API Dependency | Delete the Auth user and the server data of the caller (JWT in the Authorization header) | Data to Backend |
| 81 | LoginScreen | Credential Manager (Google sign-in) | Platform API Dependency | The Screen shows the system account picker with the Activity and returns the Google identity | UI to Platform |
| 82 | RetentionScheduler | WorkManager | Platform API Dependency | RetentionScheduler schedules the daily retention work once | Data to Platform |
| 83 | SyncEngine | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Data to Core |
| 84 | TelemetryQueue | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Data to Core |
| 85 | AuthRepository | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Data to Core |
| 86 | RetentionWorker | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Data to Core |
| 87 | AccountViewModel | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Presentation to Core |
| 88 | MyDataViewModel | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Presentation to Core |
| 89 | SignOutService | LiveStateHolder | Flow Subscription | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | Domain to Core |
| 90 | SyncEngine | NetworkMonitor | Flow Subscription | Observe network connectivity | Data to Data |
| 91 | TelemetryQueue | NetworkMonitor | Flow Subscription | Observe network connectivity | Data to Data |
| 92 | AuthRepository | NetworkMonitor | Flow Subscription | Observe network connectivity | Data to Data |
| 93 | SignInService | NetworkMonitor | Flow Subscription | Observe network connectivity | Domain to Data |
| 94 | DeleteAccountService | NetworkMonitor | Flow Subscription | Observe network connectivity | Domain to Data |
| 95 | AccountViewModel | NetworkMonitor | Flow Subscription | Observe network connectivity | Presentation to Data |
| 96 | LocalDataManager | FileGateway | Repository Dependency | LocalDataManager uses 2 interfaces of FileGateway, for example FileGateway.readText | Data to Data |
| 97 | AccountViewModel | ExternalLauncher | Repository Dependency | Open ACCOUNT_DELETION_URL in the browser | Presentation to Data |
| 98 | AccountViewModel | EntitlementRepository | Flow Subscription | Read the plan shown in the Account section | Presentation to Data |
| 99 | SignOutService | EntitlementRepository | Repository Dependency | Delete the cached Pro entitlement on sign-out and account deletion | Domain to Data |
| 100 | DeleteAccountService | EntitlementRepository | Repository Dependency | Delete the cached Pro entitlement on sign-out and account deletion | Domain to Data |
| 101 | MyDataService | EntitlementRepository | Repository Dependency | Ask how many scripts the owner may still save (Free: 3) | Domain to Data |
| 102 | LocalDataManager | ViolationRepository | Repository Dependency | Delete violation events whose time is before the cutoff (12 months) | Data to Data |
| 103 | ViolationLogger | ViolationRepository | Repository Dependency | Store one violation event (term id, time, severity only) | Data to Data |
| 104 | LocalDataManager | AppSettingsStore | Repository Dependency | LocalDataManager uses 5 interfaces of AppSettingsStore, for example AppSettingsStore.display | Data to Data |
| 105 | AuthRepository | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 106 | ConsentStore | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 107 | TranscriptRepository | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 108 | TelemetryQueue | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 109 | TechLogStore | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 110 | SyncEngine | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 111 | LocalDataManager | TimeSource | UseCase Dependency | Read the current time for stamps and cutoffs | Data to Core |
| 112 | LoginViewModel | AppDispatchers | UseCase Dependency | Dispatcher of ViewModel work | Presentation to Core |
| 113 | AccountViewModel | AppDispatchers | UseCase Dependency | Dispatcher of ViewModel work | Presentation to Core |
| 114 | MyDataViewModel | AppDispatchers | UseCase Dependency | Dispatcher of ViewModel work | Presentation to Core |
| 115 | AuthRepository | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 116 | ConsentStore | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 117 | TelemetryQueue | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 118 | LocalDataManager | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 119 | SyncEngine | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 120 | TranscriptRepository | AppDispatchers | UseCase Dependency | Dispatcher of Room, file and network work | Data to Core |
| 121 | LiveEngine | SessionRepository | Repository Dependency | Read the downloaded session when Live Mode starts offline | Domain to Data |
| 122 | LiveEngine | AsrEngine | Repository Dependency | LiveEngine uses 2 interfaces of AsrEngine, for example AsrEngine.start | Domain to Data |
| 123 | AppNavHost | MergeDialogHost | Presentation Dependency | AppNavHost hosts the merge dialog over the destination screen | UI to UI |
| 124 | SettingsScreen | AccountSection | Presentation Dependency | S12 hosts the Account section | UI to UI |
| 125 | SettingsScreen | PrivacySection | Presentation Dependency | S12 hosts the privacy section | UI to UI |
| 126 | SettingsScreen | MyDataSection | Presentation Dependency | S12 hosts the My-data section | UI to UI |
| 127 | AiGenScreen | SignInGateDialog | Presentation Dependency | S06 hosts the sign-in gate for a guest through SignInGateDialog.host | UI to UI |
| 128 | ExternalLauncher | Account-deletion request web page (static) | External Dependency | ExternalLauncher opens the deletion-request page | Data to External |
| 129 | delete-account | Supabase | Backend API Dependency | The Edge Function works on the Auth users and the user tables | Backend to External |
| 130 | AppStartInitializer | SignOutService | UseCase Dependency | At app start, finish a data wipe that was interrupted | Core to Domain |
| 131 | OnboardingViewModel | DictionaryStore | Repository Dependency | List the industries offered by S01 from the active dictionary version | Presentation to Data |
| 132 | MyDataViewModel | DictionaryStore | Repository Dependency | Read the size of the dictionary cache for the storage screen | Presentation to Data |
| 133 | LocalDataManager | ReportRepository | Repository Dependency | Delete the violation figures of the report snapshots of sessions that ended before the cutoff (12 months, endedAtMs; a session without endedAtMs is kept) | Data to Data |
| 134 | AppNavHost | OnboardingScreen | Presentation Dependency | AppNavHost shows S01 through OnboardingScreen.Content(replay), for the first launch and for the replay from S12 | UI to UI |
| 135 | PlanScreen | SignInGateDialog | Presentation Dependency | S13 hosts the sign-in gate for a guest through SignInGateDialog.host | UI to UI |
| 136 | LoginViewModel | ReturnTargetStore | UseCase Dependency | LoginViewModel uses 2 interfaces of ReturnTargetStore, for example ReturnTargetStore.take | Presentation to Core |
| 137 | PreLiveViewModel | ReturnTargetStore | UseCase Dependency | Keep NavTarget(prelive, sessionId) before S09 opens the consent step | Presentation to Core |
| 138 | AppStartInitializer | AuthRepository | Repository Dependency | Wait until the stored session is read | Core to Data |
| 139 | AppStartInitializer | ConsentStore | Repository Dependency | Wait until the consent rows are read | Core to Data |
| 140 | AppStartInitializer | RetentionScheduler | UseCase Dependency | Schedule the daily retention work once at app start | Core to Data |
| 141 | StartupService | AppStartGate | UseCase Dependency | Wait for the load gate before the first screen is chosen | Domain to Core |
| 142 | ConsentService | AppStartGate | UseCase Dependency | Wait for the load gate before a decision is stamped with the owner id | Domain to Core |
| 143 | SyncEngine | AppStartGate | UseCase Dependency | Wait for the load gate before the first sync pass | Data to Core |
| 144 | TranscriptRepository | AppStartGate | UseCase Dependency | Wait for the load gate before a line is stamped with the owner id | Data to Core |
| 145 | SignOutService | SyncEngine | Repository Dependency | Cancel the running sync pass and wait for it before a wipe | Domain to Data |
| 146 | DeleteAccountService | SyncEngine | Repository Dependency | Cancel the running sync pass and wait for it before a wipe | Domain to Data |
| 147 | SignOutService | AccountPrefs | Repository Dependency | SignOutService uses 5 interfaces of AccountPrefs, for example AccountPrefs.setWipePending | Domain to Data |
| 148 | LocalDataManager | PrivateFileStore | Repository Dependency | Delete the app-private files of the owner | Data to Data |
| 149 | SignInGateDialog | AiGenScreen | Callback Dependency | SignInGateDialog uses 2 interfaces of AiGenScreen, for example GateCallback.onSignedIn | UI to UI |
| 150 | SignInGateDialog | PlanScreen | Callback Dependency | SignInGateDialog uses 2 interfaces of PlanScreen, for example GateCallback.onSignedIn | UI to UI |
| 151 | LiveEngine | LiveStateHolder | UseCase Dependency | Publish the session state; the only writer (A-SP-48) | Domain to Core |
| 152 | PreCheckService | TechLogStore | Repository Dependency | Append one technical log line (A-SP-32) | Domain to Data |
| 153 | AppNavHost | AppStartGate | Flow Subscription | Show the start screen only after the gate is ready | UI to Core |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.onboarding | `OnboardingViewModel.onEvent(event: OnboardingUiEvent): Unit` | OnboardingViewModel | OnboardingScreen | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 2 | app.livedirector.ui.onboarding | `OnboardingViewModel.uiState(): StateFlow<OnboardingUiState>` | OnboardingViewModel | OnboardingScreen | Expose the screen state | DESIGNED A-F01-101 |
| 3 | app.livedirector.ui.onboarding | `OnboardingViewModel.effects(): Flow<OnboardingUiEffect>` | OnboardingViewModel | OnboardingScreen | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 4 | app.livedirector.ui.login | `LoginViewModel.onEvent(event: LoginUiEvent): Unit` | LoginViewModel | LoginScreen | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 5 | app.livedirector.ui.login | `LoginViewModel.uiState(): StateFlow<LoginUiState>` | LoginViewModel | LoginScreen | Expose the screen state | DESIGNED A-F01-101 |
| 6 | app.livedirector.ui.login | `LoginViewModel.effects(): Flow<LoginUiEffect>` | LoginViewModel | LoginScreen | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 7 | app.livedirector.ui.account.gate | `SignInGateViewModel.onEvent(event: SignInGateUiEvent): Unit` | SignInGateViewModel | SignInGateDialog | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 8 | app.livedirector.ui.account.gate | `SignInGateViewModel.effects(): Flow<SignInGateUiEffect>` | SignInGateViewModel | SignInGateDialog | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 9 | app.livedirector.ui.account.merge | `MergeDialogViewModel.onEvent(event: MergeUiEvent): Unit` | MergeDialogViewModel | MergeDialogHost | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 10 | app.livedirector.ui.account.merge | `MergeDialogViewModel.uiState(): StateFlow<MergeUiState>` | MergeDialogViewModel | MergeDialogHost | Expose the screen state | DESIGNED A-F01-101 |
| 11 | app.livedirector.ui.account.merge | `MergeDialogViewModel.effects(): Flow<MergeUiEffect>` | MergeDialogViewModel | MergeDialogHost | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 12 | app.livedirector.ui.account | `AccountViewModel.onEvent(event: AccountUiEvent): Unit` | AccountViewModel | AccountSection | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 13 | app.livedirector.ui.account | `AccountViewModel.uiState(): StateFlow<AccountUiState>` | AccountViewModel | AccountSection | Expose the screen state | DESIGNED A-F01-101 |
| 14 | app.livedirector.ui.account | `AccountViewModel.effects(): Flow<AccountUiEffect>` | AccountViewModel | AccountSection | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 15 | app.livedirector.ui.privacy | `PrivacyViewModel.onEvent(event: PrivacyUiEvent): Unit` | PrivacyViewModel | PrivacySection | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 16 | app.livedirector.ui.privacy | `PrivacyViewModel.uiState(): StateFlow<PrivacyUiState>` | PrivacyViewModel | PrivacySection | Expose the screen state | DESIGNED A-F01-101 |
| 17 | app.livedirector.ui.privacy | `PrivacyViewModel.effects(): Flow<PrivacyUiEffect>` | PrivacyViewModel | PrivacySection | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 18 | app.livedirector.ui.mydata | `MyDataViewModel.onEvent(event: MyDataUiEvent): Unit` | MyDataViewModel | MyDataSection | Receive one user action as a UiEvent | DESIGNED A-F01-101 |
| 19 | app.livedirector.ui.mydata | `MyDataViewModel.uiState(): StateFlow<MyDataUiState>` | MyDataViewModel | MyDataSection | Expose the screen state | DESIGNED A-F01-101 |
| 20 | app.livedirector.ui.mydata | `MyDataViewModel.effects(): Flow<MyDataUiEffect>` | MyDataViewModel | MyDataSection | Stream one-shot effects (navigation, messages, file picker) | DESIGNED A-F01-101 |
| 21 | app.livedirector.ui.account.domain | `suspend StartupService.startDestination(): StartDestination` | StartupService | AppNavHost | Choose the first screen at app start from onboarding marker, auth state, guest flag and consent decision | DESIGNED A-F01-104 |
| 22 | app.livedirector.ui.account.domain | `suspend StartupService.completeOnboarding(industries: List<String>): Result<Unit>` | StartupService | OnboardingViewModel | Store the default industries and the onboarding-completed marker together | DESIGNED A-F01-131 |
| 23 | app.livedirector.ui.account.domain | `suspend SignInService.requestEmailCode(email: String): Result<Unit>` | SignInService | LoginViewModel | Request one email one-time code (online only) | DESIGNED A-F01-105 |
| 24 | app.livedirector.ui.account.domain | `suspend SignInService.verifyEmailCode(email: String, code: String): Result<SignInOutcome>` | SignInService | LoginViewModel | Sign in with the code and decide the next step | DESIGNED A-F01-105 |
| 25 | app.livedirector.ui.account.domain | `suspend SignInService.signInWithGoogle(idToken: String): Result<SignInOutcome>` | SignInService | LoginViewModel | Sign in with the Google ID token that LoginScreen obtained from Credential Manager and decide the next step | DESIGNED A-F01-203 |
| 26 | app.livedirector.ui.account.domain | `suspend SignInService.enterGuestMode(): Result<Unit>` | SignInService | LoginViewModel | Enter guest mode: no Auth session, no request | DESIGNED A-F01-105 |
| 27 | app.livedirector.core.auth | `ReturnTargetStore.remember(target: NavTarget): Unit` | ReturnTargetStore | SignInGateViewModel, AccountViewModel, PreLiveViewModel | Keep the route and the session id to return to after sign-in in memory | DESIGNED A-SP-60 |
| 28 | app.livedirector.core.auth | `ReturnTargetStore.take(): NavTarget?` | ReturnTargetStore | LoginViewModel | Read and clear the target to return to (null: show S03) | DESIGNED A-SP-60 |
| 29 | app.livedirector.ui.account.domain | `suspend ConsentService.confirm(choice: ConsentChoice): Result<Unit>` | ConsentService | LoginViewModel | Save the three consent choices of the current owner | DESIGNED A-F01-119 |
| 30 | app.livedirector.ui.account.domain | `suspend ConsentService.withdraw(item: ConsentItem): Result<Unit>` | ConsentService | PrivacyViewModel | Withdraw one item and stop the processing it allowed | DESIGNED A-F01-119 |
| 31 | app.livedirector.ui.account.domain | `suspend ConsentService.setPrivacyMode(on: Boolean): Result<Unit>` | ConsentService | PrivacyViewModel | Turn the privacy mode on or off | DESIGNED A-F01-119 |
| 32 | app.livedirector.ui.account.domain | `suspend MergeService.armPrompt(): Unit` | MergeService | LoginViewModel | Publish the merge prompt when records without an owner exist (after the consent step) | DESIGNED A-F01-108 |
| 33 | app.livedirector.ui.account.domain | `MergeService.prompt(): StateFlow<MergePrompt?>` | MergeService | MergeDialogViewModel | Expose the pending merge prompt | DESIGNED A-F01-108 |
| 34 | app.livedirector.ui.account.domain | `suspend MergeService.merge(): Result<MergeSummary>` | MergeService | MergeDialogViewModel | Move the records without an owner to the account (all or nothing) | DESIGNED A-F01-109 |
| 35 | app.livedirector.ui.account.domain | `MergeService.decline(): Unit` | MergeService | MergeDialogViewModel | Keep the records without an owner and drop the prompt | DESIGNED A-F01-109 |
| 36 | app.livedirector.ui.account.domain | `suspend SignOutService.pendingChanges(): Int` | SignOutService | AccountViewModel | Count the records of the account pending upload | DESIGNED A-F01-115 |
| 37 | app.livedirector.ui.account.domain | `suspend SignOutService.signOut(deleteLocalData: Boolean): Result<SignOutResult>` | SignOutService | AccountViewModel | Sign out; keep or delete the account records on the device | DESIGNED A-F01-115 |
| 38 | app.livedirector.ui.account.domain | `suspend DeleteAccountService.deleteAccount(): Result<Unit>` | DeleteAccountService | AccountViewModel | Delete the account on the server first, then the data on the device | DESIGNED A-F01-116 |
| 39 | app.livedirector.ui.account.domain | `suspend MyDataService.restore(uri: String): Result<RestoreSummary>` | MyDataService | MyDataViewModel | Restore a backup file into the data of the current owner | DESIGNED A-F01-129 |
| 40 | app.livedirector.ui.account.domain | `suspend MyDataService.export(uri: String): Result<ExportSummary>` | MyDataService | MyDataViewModel | Export the personal data after a sync when signed in | DESIGNED A-F01-129 |
| 41 | app.livedirector.core.auth | `AuthRepository.authState(): StateFlow<AuthState>` | AuthRepository | AccountViewModel, AiGenViewModel, StartupService, PrivacyViewModel | Observe guest or signed-in state; the first value is Authenticating until the stored session is read (A-F01-211) | DESIGNED A-SP-14 |
| 42 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | ConsentStore, SyncEngine, SignOutService, DeleteAccountService, MyDataViewModel, MyDataService, ConsentService, MergeService, SessionRepository | Read the owner id: user id or the constant `guest`; the first value is `guest` and is not used to stamp a row until AppStartGate is ready (A-F01-211) | DESIGNED A-SP-14 |
| 43 | app.livedirector.core.auth | `suspend AuthRepository.accessToken(): String?` | AuthRepository | SyncEngine | Read the JWT, refreshed when online and not LIVE; null for guest | DESIGNED A-SP-14 |
| 44 | app.livedirector.core.auth | `suspend AuthRepository.requestEmailCode(email: String): Result<Unit>` | AuthRepository | SignInService | Ask Supabase Auth to send one one-time code | DESIGNED A-F01-110 |
| 45 | app.livedirector.core.auth | `suspend AuthRepository.verifyEmailCode(email: String, code: String): Result<SignedInUser>` | AuthRepository | SignInService | Verify the code, create and store the session, ensure the `users` row | DESIGNED A-F01-110 |
| 46 | app.livedirector.core.auth | `suspend AuthRepository.signInWithGoogle(idToken: String): Result<SignedInUser>` | AuthRepository | SignInService | Exchange the Google ID token for a session and ensure the `users` row; no Context is passed (A-SP-61) | DESIGNED A-F01-203 |
| 47 | app.livedirector.core.auth | `suspend AuthRepository.enterGuestMode(): Result<Unit>` | AuthRepository | SignInService | Set the guest flag; create no Auth session | DESIGNED A-F01-114 |
| 48 | app.livedirector.core.auth | `suspend AuthRepository.signOut(): Result<SignOutResult>` | AuthRepository | SignOutService | Revoke the session when online (best effort) and always clear it on the device | DESIGNED A-F01-115 |
| 49 | app.livedirector.core.auth | `suspend AuthRepository.deleteAccount(): Result<Unit>` | AuthRepository | DeleteAccountService | Call the `delete-account` Edge Function with the JWT; clear the session on success, also when a 401 `invalid_jwt` answer meets the delete-attempt marker of this owner (A-F01-208) | DESIGNED A-F01-116 |
| 50 | app.livedirector.core.consent | `ConsentStore.state(): StateFlow<ConsentState>` | ConsentStore | LiveEngine, TranscriptRepository, TelemetryQueue, PrivacyViewModel | Observe the consent state and the privacy mode of the current owner; the first value denies (a), (b), (c) and turns the privacy mode on until the rows are read (A-F01-211) | DESIGNED A-SP-14 |
| 51 | app.livedirector.core.consent | `ConsentStore.decided(): StateFlow<Boolean>` | ConsentStore | PreLiveViewModel, StartupService | Tell whether the current owner has a stored consent decision; false until the rows are read (A-F01-211) | DESIGNED A-F01-118 |
| 52 | app.livedirector.core.consent | `suspend ConsentStore.hasDecision(ownerId: String): Boolean` | ConsentStore | SignInService | Tell whether a given owner has a stored decision on the device | DESIGNED A-F01-118 |
| 53 | app.livedirector.core.consent | `suspend ConsentStore.save(ownerId: String, choice: ConsentChoice): Result<Unit>` | ConsentStore | ConsentService | Store the three decisions with their times; mark them pending upload for an account | DESIGNED A-F01-118 |
| 54 | app.livedirector.core.consent | `suspend ConsentStore.withdraw(item: ConsentItem): Result<Unit>` | ConsentStore | ConsentService | Record one item as not granted with the time | DESIGNED A-F01-118 |
| 55 | app.livedirector.core.consent | `suspend ConsentStore.setPrivacyMode(on: Boolean): Result<Unit>` | ConsentStore | ConsentService | Store the privacy mode of the current owner | DESIGNED A-F01-118 |
| 56 | app.livedirector.core.telemetry | `TelemetryQueue.record(event: TelemetryEvent): Unit` | TelemetryQueue | LiveEngine | Queue an anonymous telemetry event; dropped unless consent (c) is on; the name is one of the 5 values of TelemetryEventName (A-F01-213) | DESIGNED A-SP-14 |
| 57 | app.livedirector.core.telemetry | `suspend TelemetryQueue.discardAll(): Int` | TelemetryQueue | ConsentService, DeleteAccountService | Discard the queued events and delete the anonymous install id | DESIGNED A-F01-121 |
| 58 | app.livedirector.sync | `SyncEngine.requestSync(reason: SyncReason): Unit` | SyncEngine | ConsentService, MergeService, SignInService, SessionRepository, LocalDataManager | Request a sync pass; no-op in guest mode, offline or LIVE | DESIGNED A-SP-14 |
| 59 | app.livedirector.sync | `SyncEngine.state(): StateFlow<SyncState>` | SyncEngine | SettingsViewModel | Observe the sync state (SP-14); the Account section of F01 does not collect it (A-F01-215) | DESIGNED A-SP-14 |
| 60 | app.livedirector.sync | `suspend SyncEngine.syncNow(): Result<SyncReport>` | SyncEngine | MyDataService | Run one sync pass and wait for it, at most 10 s; a timeout is a failure of the pass and the export is written from the device (A-F01-220) | DESIGNED A-F01-123 |
| 61 | app.livedirector.sync | `suspend SyncEngine.restoreConsent(ownerId: String): Result<Boolean>` | SyncEngine | SignInService | Download the consent rows of the account after sign-in; true when a decision exists | DESIGNED A-F01-123 |
| 62 | app.livedirector.core.localdata | `suspend LocalDataManager.countOwnerless(): Int` | LocalDataManager | MergeService | Count the records without an owner (owner `guest`) in the synced tables except `consent_records` | DESIGNED A-F01-124 |
| 63 | app.livedirector.core.localdata | `suspend LocalDataManager.reassignOwnerless(toOwnerId: String): Result<Int>` | LocalDataManager | MergeService | Change the owner of the records without an owner in one transaction (not the consent records of the guest); mark them pending upload | DESIGNED A-F01-209 |
| 64 | app.livedirector.core.localdata | `suspend LocalDataManager.pendingChangeCount(ownerId: String): Int` | LocalDataManager | SignOutService | Count the records of an owner pending upload | DESIGNED A-F01-124 |
| 65 | app.livedirector.core.localdata | `suspend LocalDataManager.deleteOwnerData(ownerId: String): Result<Int>` | LocalDataManager | SignOutService, DeleteAccountService | Delete every record of one owner on the device: all tables of the TableSpec list (also `tech_log` and `live_runs`), consent, transcripts, the `users` row and the app-private files | DESIGNED A-F01-205 |
| 66 | app.livedirector.core.localdata | `suspend LocalDataManager.backupTo(uri: String, ownerId: String): Result<BackupSummary>` | LocalDataManager | MyDataViewModel | Write the backup JSON file of one owner | DESIGNED A-F01-128 |
| 67 | app.livedirector.core.localdata | `suspend LocalDataManager.restoreFrom(uri: String, ownerId: String, scriptSlots: Int?): Result<RestoreSummary>` | LocalDataManager | MyDataService | Add the records of a backup file to one owner; null slots means no script limit | DESIGNED A-F01-128 |
| 68 | app.livedirector.core.localdata | `suspend LocalDataManager.exportTo(uri: String, ownerId: String, localOnly: Boolean): Result<ExportSummary>` | LocalDataManager | MyDataService | Write the personal-data JSON file of one owner; `localOnly` is copied into the ExportSummary | DESIGNED A-F01-220 |
| 69 | app.livedirector.core.localdata | `suspend LocalDataManager.storageReport(ownerId: String): StorageReport` | LocalDataManager | MyDataViewModel | Report the size of the groups SESSIONS and REPORTS; the group DICTIONARY_CACHE is added by MyDataViewModel from `DictionaryStore.cacheSizeBytes()` (core cannot call dict-store, A-F01-172) | DESIGNED A-F01-128 |
| 70 | app.livedirector.core.localdata | `suspend LocalDataManager.cleanReports(ownerId: String, olderThanDays: Int): Result<CleanResult>` | LocalDataManager | MyDataViewModel | Delete the reports older than the threshold: violation events and the violation snapshots of `session_reports` (age equal to the threshold is kept) | DESIGNED A-F01-221 |
| 71 | app.livedirector.core.localdata | `suspend LocalDataManager.previewClean(ownerId: String, olderThanDays: Int): ReportCount` | LocalDataManager | MyDataViewModel | Count the reports and the bytes that a cleaning with the threshold would delete; changes nothing | DESIGNED A-F01-160 |
| 72 | app.livedirector.core.localdata | `suspend LocalDataManager.applyRetention(): RetentionReport` | LocalDataManager | RetentionWorker | Delete violation events older than 12 months (event time) and violation snapshots of sessions that ended more than 12 months ago (a session without endedAtMs is kept), transcripts and log lines older than 30 days; stop at the next table when a session turns LIVE | DESIGNED A-F01-127 |
| 73 | app.livedirector.core.localdata | `suspend RetentionWorker.doWork(): WorkOutcome` | RetentionWorker | WorkManager | Run one retention pass unless a session is LIVE (implements CoroutineWorker.doWork; scheduled by RetentionScheduler) | DESIGNED A-F01-127 |
| 74 | app.livedirector.core.transcript | `suspend TranscriptRepository.record(sessionId: String, text: String, atMs: Long): Boolean` | TranscriptRepository | LiveEngine | Store a final text only when privacy mode is OFF and consent (b) is granted; true when stored | DESIGNED A-F01-120 |
| 75 | app.livedirector.core.transcript | `suspend TranscriptRepository.deleteAll(): Int` | TranscriptRepository | ConsentService | Delete every stored transcript (withdrawal of consent (b)) | DESIGNED A-F01-120 |
| 76 | app.livedirector.core.techlog | `suspend TechLogStore.append(source: String, message: String): Unit` | TechLogStore | SyncEngine, PreCheckService | Append one technical log line | DESIGNED A-SP-32 |
| 77 | app.livedirector.core.techlog | `suspend TechLogStore.purgeOlderThan(cutoffMs: Long): Int` | TechLogStore | LocalDataManager | Delete log lines older than the cutoff | DESIGNED A-F01-126 |
| 78 | app.livedirector.core.techlog | `suspend TechLogStore.clear(): Int` | TechLogStore | DeleteAccountService | Delete every log line (account deletion) | DESIGNED A-F01-126 |
| 79 | app.livedirector.core.account | `suspend AccountPrefs.readSession(): StoredSession?` | AccountPrefs | AuthRepository | Read the encrypted Auth session | DESIGNED A-F01-113 |
| 80 | app.livedirector.core.account | `suspend AccountPrefs.writeSession(session: StoredSession): Result<Unit>` | AccountPrefs | AuthRepository | Encrypt and store the Auth session | DESIGNED A-F01-113 |
| 81 | app.livedirector.core.account | `suspend AccountPrefs.clearSession(): Unit` | AccountPrefs | AuthRepository | Delete the Auth session | DESIGNED A-F01-113 |
| 82 | app.livedirector.core.account | `AccountPrefs.guestChosen(): StateFlow<Boolean>` | AccountPrefs | StartupService | Observe whether the user chose guest mode | DESIGNED A-F01-114 |
| 83 | app.livedirector.core.account | `suspend AccountPrefs.setGuestChosen(chosen: Boolean): Unit` | AccountPrefs | AuthRepository | Set or clear the guest flag | DESIGNED A-F01-114 |
| 84 | app.livedirector.core.account | `AccountPrefs.onboardingCompleted(): StateFlow<Boolean>` | AccountPrefs | StartupService | Observe the onboarding-completed marker | DESIGNED A-F01-131 |
| 85 | app.livedirector.core.account | `suspend AccountPrefs.completeOnboarding(industries: List<String>): Result<Unit>` | AccountPrefs | StartupService | Store the default industries and the marker in one write | DESIGNED A-F01-131 |
| 86 | app.livedirector.core.account | `suspend AccountPrefs.resetOnboarding(): Unit` | AccountPrefs | DeleteAccountService | Delete the marker and the default industries (back to first launch) | DESIGNED A-F01-116 |
| 87 | app.livedirector.core.account | `suspend AccountPrefs.installId(): String` | AccountPrefs | TelemetryQueue | Read the anonymous install id, creating it at first use | DESIGNED A-F01-121 |
| 88 | app.livedirector.core.account | `suspend AccountPrefs.deleteInstallId(): Unit` | AccountPrefs | TelemetryQueue | Delete the anonymous install id | DESIGNED A-F01-121 |
| 89 | app.livedirector.core.account | `suspend AccountDao.upsertUser(entity: UserEntity): Unit` | AccountDao | AuthRepository | Ensure the `users` row of the account | DESIGNED A-F01-125 |
| 90 | app.livedirector.core.account | `AccountDao.observeConsent(ownerId: String): Flow<List<ConsentEntity>>` | AccountDao | ConsentStore | Observe the consent rows of an owner | DESIGNED A-F01-125 |
| 91 | app.livedirector.core.account | `suspend AccountDao.consentRows(ownerId: String): List<ConsentEntity>` | AccountDao | ConsentStore | Read the consent rows of an owner | DESIGNED A-F01-125 |
| 92 | app.livedirector.core.account | `suspend AccountDao.upsertConsent(rows: List<ConsentEntity>): Unit` | AccountDao | ConsentStore | Insert or update consent rows | DESIGNED A-F01-125 |
| 93 | app.livedirector.core.account | `suspend AccountDao.insertTranscript(entity: TranscriptEntity): Unit` | AccountDao | TranscriptRepository | Insert one transcript line | DESIGNED A-F01-125 |
| 94 | app.livedirector.core.account | `suspend AccountDao.deleteTranscripts(ownerId: String?): Int` | AccountDao | TranscriptRepository, LocalDataManager | Delete the transcripts of one owner, or all when null | DESIGNED A-F01-125 |
| 95 | app.livedirector.core.account | `suspend AccountDao.deleteTranscriptsOlderThan(cutoffMs: Long): Int` | AccountDao | LocalDataManager | Delete the transcript lines older than the cutoff | DESIGNED A-F01-125 |
| 96 | app.livedirector.core.account | `suspend AccountDao.userOf(ownerId: String): UserEntity?` | AccountDao | LocalDataManager | Read the `users` row of an account (null for the owner guest) | DESIGNED A-F01-158 |
| 97 | app.livedirector.core.account | `suspend AccountDao.transcriptsOf(ownerId: String): List<TranscriptEntity>` | AccountDao | LocalDataManager | Read the stored transcript lines of an owner for the export file | DESIGNED A-F01-158 |
| 98 | app.livedirector.core.account | `suspend AccountDao.insertTelemetry(entity: TelemetryEntity): Unit` | AccountDao | TelemetryQueue | Insert one queued telemetry event | DESIGNED A-F01-125 |
| 99 | app.livedirector.core.account | `suspend AccountDao.pendingTelemetry(limit: Int): List<TelemetryEntity>` | AccountDao | TelemetryQueue | Read the oldest queued events | DESIGNED A-F01-125 |
| 100 | app.livedirector.core.account | `suspend AccountDao.deleteTelemetry(ids: List<Long>): Int` | AccountDao | TelemetryQueue | Delete the uploaded events | DESIGNED A-F01-125 |
| 101 | app.livedirector.core.account | `suspend AccountDao.clearTelemetry(): Int` | AccountDao | TelemetryQueue | Delete every queued event | DESIGNED A-F01-125 |
| 102 | app.livedirector.core.account | `suspend AccountDao.insertLog(entity: TechLogEntity): Unit` | AccountDao | TechLogStore | Insert one log line | DESIGNED A-F01-125 |
| 103 | app.livedirector.core.account | `suspend AccountDao.deleteLogsOlderThan(cutoffMs: Long): Int` | AccountDao | TechLogStore | Delete the log lines older than the cutoff | DESIGNED A-F01-125 |
| 104 | app.livedirector.core.account | `suspend AccountDao.clearLogs(): Int` | AccountDao | TechLogStore | Delete every log line | DESIGNED A-F01-125 |
| 105 | app.livedirector.core.account | `suspend UserTableDao.countOwnerless(): Int` | UserTableDao | LocalDataManager | Count the rows with owner `guest` in the synced tables, `consent_records` excluded (the rows of non-synced tables follow their sessions and are not counted) | DESIGNED A-F01-209 |
| 106 | app.livedirector.core.account | `suspend UserTableDao.reassignOwnerless(toOwnerId: String, nowMs: Long): Int` | UserTableDao | LocalDataManager | Set the owner, `updated_at` and `dirty` of those rows of the synced tables in one transaction, `consent_records` excluded; the rows of the non-synced tables change owner only (TableSpec, A-F01-204) | DESIGNED A-F01-209 |
| 107 | app.livedirector.core.account | `suspend UserTableDao.countDirty(ownerId: String): Int` | UserTableDao | LocalDataManager | Count the rows of an owner with dirty = true in the synced tables only (TableSpec.sync = true) | DESIGNED A-F01-204 |
| 108 | app.livedirector.core.account | `suspend UserTableDao.deleteOwnedBy(ownerId: String): Int` | UserTableDao | LocalDataManager | Delete the rows of one owner from every table of the TableSpec list; a table without owner column (`tech_log`, `milestone_results`) is cleared through its sessions or whole | DESIGNED A-F01-205 |
| 109 | app.livedirector.core.account | `suspend UserTableDao.dirtyRows(table: String, ownerId: String, limit: Int): List<SyncRow>` | UserTableDao | SyncEngine | Read the rows pending upload from one synced table in batches of 200 (non-synced tables are never returned; the children of a live_sessions row with copy_pending = 1 are left out until the copy is finished) | DESIGNED A-F01-204 |
| 110 | app.livedirector.core.account | `suspend UserTableDao.markSynced(table: String, ids: List<String>, upTo: Long): Unit` | UserTableDao | SyncEngine | Clear the dirty flag of uploaded rows only when `updated_at` is not later than `upTo`, the value read when the batch was uploaded | DESIGNED A-F01-206 |
| 111 | app.livedirector.core.account | `suspend UserTableDao.applyRemote(table: String, rows: List<SyncRow>): Int` | UserTableDao | SyncEngine | Apply downloaded rows by last-write-wins on `updated_at` (tie: server wins); the pass drops them when the owner epoch changed | DESIGNED A-F01-206 |
| 112 | app.livedirector.core.account | `suspend UserTableDao.rowsOf(ownerId: String, tables: List<String>): Map<String, List<SyncRow>>` | UserTableDao | LocalDataManager | Read the rows of an owner for a backup or export file (synced and local-only tables) | DESIGNED A-F01-124 |
| 113 | app.livedirector.core.account | `suspend UserTableDao.addRows(ownerId: String, rows: Map<String, List<SyncRow>>, scriptSlots: Int?): AddResult` | UserTableDao | LocalDataManager | Add backup rows as new rows of the owner in one transaction; skip scripts over the slots | DESIGNED A-F01-124 |
| 114 | app.livedirector.core.account | `suspend UserTableDao.sizeOf(ownerId: String): Map<String, Long>` | UserTableDao | LocalDataManager | Estimate the bytes of the groups SESSIONS and REPORTS of an owner (the dictionary cache is read from DictionaryStore) | DESIGNED A-F01-124 |
| 115 | app.livedirector.core.account | `suspend UserTableDao.reportsEndedBefore(ownerId: String, cutoffMs: Long): ReportCount` | UserTableDao | LocalDataManager | Count the reports and the bytes of the sessions that ended before the cutoff | DESIGNED A-F01-160 |
| 116 | app.livedirector.core.account | `suspend UserTableDao.deleteReportsEndedBefore(ownerId: String, cutoffMs: Long): Int` | UserTableDao | LocalDataManager | Delete the report data of sessions that ended before the cutoff | DESIGNED A-F01-124 |
| 117 | app.livedirector.core.auth.remote | `suspend SupabaseAuthApi.sendEmailOtp(email: String): Result<Unit>` | Supabase | AuthRepository | Ask Supabase Auth to mail one one-time code | DESIGNED A-F01-111 |
| 118 | app.livedirector.core.auth.remote | `suspend SupabaseAuthApi.verifyEmailOtp(email: String, code: String): Result<AuthTokens>` | Supabase | AuthRepository | Verify the code and return the session tokens | DESIGNED A-F01-111 |
| 119 | app.livedirector.core.auth.remote | `suspend SupabaseAuthApi.signInWithGoogleIdToken(idToken: String): Result<AuthTokens>` | Supabase | AuthRepository | Exchange the Google ID token for a session | DESIGNED A-F01-111 |
| 120 | app.livedirector.core.auth.remote | `suspend SupabaseAuthApi.refreshSession(refreshToken: String): Result<AuthTokens>` | Supabase | AuthRepository | Refresh the session | DESIGNED A-F01-111 |
| 121 | app.livedirector.core.auth.remote | `suspend SupabaseAuthApi.revokeSession(accessToken: String): Result<Unit>` | Supabase | AuthRepository | Revoke the session on the server | DESIGNED A-F01-111 |
| 122 | smtp (configuration of Supabase Auth) | `SmtpService.sendOtpMail(to: String, code: String): Result<Unit>` | Email OTP sender (SMTP behind Supabase Auth) | Supabase | Mail the one-time code; refuses at the hourly send limit (configuration of Supabase Auth, not code of the app) | DESIGNED A-F01-137 |
| 123 | app.livedirector.core.remote | `suspend SupabaseRestApi.pushRows(table: String, rows: List<SyncRow>): Result<Int>` | Supabase | SyncEngine | Upsert rows into a Postgres table under row-level security | DESIGNED A-F01-123 |
| 124 | app.livedirector.core.remote | `suspend SupabaseRestApi.pullRows(table: String, ownerId: String, sinceMs: Long): Result<List<SyncRow>>` | Supabase | SyncEngine | Read the rows changed after a time | DESIGNED A-F01-123 |
| 125 | app.livedirector.core.remote | `suspend SupabaseRestApi.insertTelemetry(batch: List<TelemetryEntity>): Result<Int>` | Supabase | TelemetryQueue | Send a batch (50 events or 24 h, whichever comes first) to the telemetry endpoint of the project (Edge Function that inserts into the table without owner column) | DESIGNED A-F01-224 |
| 126 | supabase/functions/delete-account | `suspend DeleteAccountFunction.invoke(request: DeleteAccountRequest): Result<DeleteAccountResponse>` | delete-account | AuthRepository | Delete the Auth user and the server data of the caller (JWT in the Authorization header) | EF-CONTRACT A-F01-117 |
| 127 | androidx.credentials | `suspend CredentialManager.getCredential(context: Context, request: GetCredentialRequest): GetCredentialResponse` | Credential Manager (Google sign-in) | LoginScreen | Show the system account picker with the Activity of the Screen and return the Google identity | ANDROID |
| 128 | androidx.work | `WorkManager.enqueueUniquePeriodicWork(uniqueWorkName: String, existingPeriodicWorkPolicy: ExistingPeriodicWorkPolicy, request: PeriodicWorkRequest): Operation` | WorkManager | RetentionScheduler | Schedule the daily retention work once | ANDROID |
| 129 | app.livedirector.core.gate | `LiveActivityGate.isLive(): StateFlow<Boolean>` | LiveStateHolder | SyncEngine, TelemetryQueue, AuthRepository, RetentionWorker, AccountViewModel, MyDataViewModel, SignOutService | Observe whether a session is LIVE (true in LIVE, PAUSED_*, FALLBACK) | DESIGNED A-SP-48 |
| 130 | app.livedirector.core.net | `NetworkMonitor.isOnline(): StateFlow<Boolean>` | NetworkMonitor | SyncEngine, TelemetryQueue, AuthRepository, SignInService, DeleteAccountService, AccountViewModel | Observe network connectivity | DESIGNED A-SP-18 |
| 131 | app.livedirector.core.file | `FileGateway.readText(uri: String, maxBytes: Long): Result<TextContent>` | FileGateway | LocalDataManager | Read a backup file chosen by the user | DESIGNED A-SP-18 |
| 132 | app.livedirector.core.file | `FileGateway.writeText(uri: String, content: String): Result<Unit>` | FileGateway | LocalDataManager | Write the backup or export file | DESIGNED A-SP-18 |
| 133 | app.livedirector.core.launch | `ExternalLauncher.openUrl(url: String): Result<Unit>` | ExternalLauncher | AccountViewModel | Open ACCOUNT_DELETION_URL in the browser | DESIGNED A-SP-15 |
| 134 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | AccountViewModel | Read the plan shown in the Account section | DESIGNED A-SP-13 |
| 135 | app.livedirector.billing.entitlement | `EntitlementRepository.clearCache(): Unit` | EntitlementRepository | SignOutService, DeleteAccountService | Delete the cached Pro entitlement on sign-out and account deletion | DESIGNED A-SP-13 |
| 136 | app.livedirector.billing.entitlement | `suspend EntitlementRepository.canSaveScript(ownerId: String): QuotaDecision` | EntitlementRepository | MyDataService | Ask how many scripts the owner may still save (Free: 3) | DESIGNED A-SP-13 |
| 137 | app.livedirector.core.violation | `suspend ViolationRepository.purgeOlderThan(cutoffMs: Long): Int` | ViolationRepository | LocalDataManager | Delete violation events whose time is before the cutoff (12 months) | DESIGNED A-SP-08 |
| 138 | app.livedirector.core.violation | `suspend ViolationRepository.insert(event: ViolationEvent): Unit` | ViolationRepository | ViolationLogger | Store one violation event (term id, time, severity only) | DESIGNED A-SP-08 |
| 139 | app.livedirector.core.settings | `AppSettingsStore.display(): StateFlow<DisplaySettings>` | AppSettingsStore | LocalDataManager | Read the display settings for the settings group of a backup file | DESIGNED A-SP-15 |
| 140 | app.livedirector.core.settings | `AppSettingsStore.feedback(): StateFlow<FeedbackSettings>` | AppSettingsStore | LocalDataManager | Read the vibration and Ting settings for the settings group of a backup file | DESIGNED A-SP-15 |
| 141 | app.livedirector.core.settings | `AppSettingsStore.theme(): StateFlow<ThemeSettings>` | AppSettingsStore | LocalDataManager | Read the theme settings for the settings group of a backup file | DESIGNED A-SP-15 |
| 142 | app.livedirector.core.settings | `AppSettingsStore.locale(): StateFlow<LocaleSetting>` | AppSettingsStore | LocalDataManager | Read the language setting for the settings group of a backup file | DESIGNED A-SP-15 |
| 143 | app.livedirector.core.settings | `suspend AppSettingsStore.update(change: SettingsChange): Result<Unit>` | AppSettingsStore | LocalDataManager | Apply a setting of a backup file that the owner has not changed | DESIGNED A-SP-15 |
| 144 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | AuthRepository, ConsentStore, TranscriptRepository, TelemetryQueue, TechLogStore, SyncEngine, LocalDataManager | Read the current time for stamps and cutoffs | DESIGNED A-SP-18 |
| 145 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | LoginViewModel, AccountViewModel, MyDataViewModel | Dispatcher of ViewModel work | DESIGNED A-SP-18 |
| 146 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | AuthRepository, ConsentStore, TelemetryQueue, LocalDataManager, SyncEngine, TranscriptRepository | Dispatcher of Room, file and network work | DESIGNED A-SP-18 |
| 147 | app.livedirector.core.session | `suspend SessionRepository.get(sessionId: String): LiveSessionRecord?` | SessionRepository | LiveEngine | Read the downloaded session when Live Mode starts offline | DESIGNED A-SP-03 |
| 148 | app.livedirector.asr | `suspend AsrEngine.start(config: AsrConfig): Result<Unit>` | AsrEngine | LiveEngine | Start ASR (only after consent (a)) | DESIGNED A-SP-01 |
| 149 | app.livedirector.asr | `AsrEngine.finals(): Flow<AsrFinal>` | AsrEngine | LiveEngine | Stream the final texts of the session | DESIGNED A-SP-01 |
| 150 | app.livedirector.ui.account.gate | `SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback): Unit` | SignInGateDialog | AiGenScreen, PlanScreen | Host the sign-in gate over the screen of a feature that needs an account; the screen calls nothing of the feature while the gate shows and the NavTarget is kept to return after sign-in | DESIGNED A-SP-60 |
| 151 | app.livedirector.ui.onboarding | `OnboardingScreen.Content(replay: Boolean): Unit` | OnboardingScreen | AppNavHost | Show S01; `replay = true` opens the quick guide again from S12 (route `onboarding?replay=true`) and never rewrites the completed marker | DESIGNED A-SP-42 |
| 152 | app.livedirector.dict | `DictionaryStore.categories(): List<String>` | DictionaryStore | OnboardingViewModel | List the industries offered by the industry selection of S01 (read from the active dictionary version) | DESIGNED A-SP-41 |
| 153 | app.livedirector.dict | `suspend DictionaryStore.cacheSizeBytes(): Long` | DictionaryStore | MyDataViewModel | Read the size in bytes of the local dictionary tables for the group DICTIONARY_CACHE of the storage screen | DESIGNED A-SP-41 |
| 154 | app.livedirector.core.report | `suspend ReportRepository.purgeViolationSnapshots(cutoffMs: Long): Int` | ReportRepository | LocalDataManager | Delete the violation figures kept in the report snapshots of sessions whose endedAtMs is before the cutoff (12 months, same cutoff value as for the violation events); a session without endedAtMs is kept (A-SP-45) | DESIGNED A-SP-40 |
| 155 | app.livedirector.core.auth | `ReturnTargetStore.clear(): Unit` | ReturnTargetStore | LoginViewModel | Forget the target when S02 is left without a sign-in | DESIGNED A-SP-60 |
| 156 | app.livedirector.ui.account.gate | `GateCallback.onSignedIn(target: NavTarget): Unit` | AiGenScreen, PlanScreen | SignInGateDialog | Tell the hosting screen that the user signed in and where to go | DESIGNED A-SP-60 |
| 157 | app.livedirector.ui.account.gate | `GateCallback.onDismiss(): Unit` | AiGenScreen, PlanScreen | SignInGateDialog | Tell the hosting screen that the gate was closed (Để sau): the user stays a guest where the gate was opened | DESIGNED A-SP-60 |
| 158 | app.livedirector.core.gate | `LiveStateWriter.publish(state: LiveSessionState): Unit` | LiveStateHolder | LiveEngine | Publish the session state; the only writer, visible to the live-engine module | DESIGNED A-SP-48 |
| 159 | app.livedirector.core.auth | `suspend AuthRepository.awaitLoaded(): Unit` | AuthRepository | AppStartInitializer | Return when the stored session is read and the auth state is no longer Authenticating | DESIGNED A-SP-51 |
| 160 | app.livedirector.core.consent | `suspend ConsentStore.awaitLoaded(): Unit` | ConsentStore | AppStartInitializer | Return when the consent rows of the current owner are read | DESIGNED A-SP-51 |
| 161 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | StartupService, ConsentService, SyncEngine, TranscriptRepository | Return at once when the gate is ready; AppStartInitializer makes it ready after the awaitLoaded calls or after 2 s | DESIGNED A-SP-51 |
| 162 | app.livedirector.core.start | `AppStartGate.ready(): StateFlow<Boolean>` | AppStartGate | AppNavHost | Observe whether the stores are loaded | DESIGNED A-SP-51 |
| 163 | app.livedirector.ui.account.domain | `suspend SignOutService.resumePendingWipe(): Result<Boolean>` | SignOutService | AppStartInitializer | Finish a wipe that was interrupted: true when a durable marker was found and the wipe completed | DESIGNED A-F01-207 |
| 164 | app.livedirector.sync | `suspend SyncEngine.cancelAndJoin(): Unit` | SyncEngine | SignOutService, DeleteAccountService | Bump the owner epoch, cancel the running pass and wait until it has stopped | DESIGNED A-F01-206 |
| 165 | app.livedirector.core.account | `suspend AccountPrefs.setWipePending(ownerId: String): Unit` | AccountPrefs | SignOutService | Write the durable marker `wipe_pending = ownerId` before any data is deleted | DESIGNED A-F01-207 |
| 166 | app.livedirector.core.account | `suspend AccountPrefs.wipePending(): String?` | AccountPrefs | SignOutService | Read the owner id of an unfinished wipe, or null | DESIGNED A-F01-207 |
| 167 | app.livedirector.core.account | `suspend AccountPrefs.clearWipePending(): Unit` | AccountPrefs | SignOutService | Delete the marker after the wipe is complete | DESIGNED A-F01-207 |
| 168 | app.livedirector.core.account | `suspend AccountPrefs.setDeleteAttempt(ownerId: String): Unit` | AccountPrefs | DeleteAccountService | Write the durable marker that a delete-account request is about to be sent | DESIGNED A-F01-208 |
| 169 | app.livedirector.core.account | `suspend AccountPrefs.deleteAttempt(): String?` | AccountPrefs | AuthRepository, SignOutService | Read the owner id of an earlier delete-account request, or null (AuthRepository: a 401 answer with the marker of this owner counts as accepted; SignOutService: finish an interrupted deletion at start) | DESIGNED A-F01-208 |
| 170 | app.livedirector.core.account | `suspend AccountPrefs.clearDeleteAttempt(): Unit` | AccountPrefs | DeleteAccountService, SignOutService | Delete the marker when the wipe after the deletion is complete | DESIGNED A-F01-208 |
| 171 | app.livedirector.core.account | `suspend AccountDao.deleteUser(ownerId: String): Int` | AccountDao | LocalDataManager | Delete the `users` row (email, name) of an owner | DESIGNED A-F01-205 |
| 172 | app.livedirector.core.localdata | `suspend PrivateFileStore.deleteAll(): Result<Int>` | PrivateFileStore | LocalDataManager | Delete the app-private files of the user-data folder; the Room files are not touched | DESIGNED A-F01-205 |
| 173 | app.livedirector.core.localdata | `RetentionScheduler.schedule(): Unit` | RetentionScheduler | AppStartInitializer | Schedule the daily retention work once; a repeat call keeps the existing work | DESIGNED A-F01-212 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| AuthState, ConsentState, SyncReason, SyncState, TelemetryEvent (SP-14, owner F01) | AuthState: sealed Guest, SignedIn(userId: String, email: String?), Authenticating (the first value, until the stored session is read, A-F01-211) · ConsentState(micAndSpeech: Boolean, transcriptStorage: Boolean, telemetry: Boolean, privacyMode: Boolean) (the first value is false, false, false, true until the rows are read) · SyncReason: APP_START, LOCAL_WRITE, CONNECTIVITY, MANUAL, SIGN_IN · SyncState: IDLE, SYNCING, OFFLINE, FAILED, SUSPENDED_LIVE · TelemetryEvent(name: TelemetryEventName, dictVersion: Int, asrEngine: String) · TelemetryEventName: enum session_started, violation, milestone_done, asr_error, fallback_entered (the 5 names of the SRS, A-F01-213) | Rows of SP-14 in 2.4 (AuthRepository, ConsentStore, SyncEngine, TelemetryQueue) |
| Shared types used | Entitlement, QuotaDecision (F13) · LiveSessionRecord (F02) · ViolationEvent (F08) · AsrConfig, AsrFinal (F10) · TextContent (F02): defined in `shared_ports.md` section 2 | Rows of SP-01, SP-02, SP-03, SP-08, SP-13, SP-18 in 2.4 |
| SignedInUser | userId: String, email: String?, provider: AuthProvider | AuthRepository.verifyEmailCode, AuthRepository.signInWithGoogle |
| AuthProvider | enum EMAIL_OTP, GOOGLE | SignedInUser, StoredSession |
| AuthTokens | accessToken: String, refreshToken: String, expiresAtMs: Long, userId: String, email: String? | SupabaseAuthApi.verifyEmailOtp, signInWithGoogleIdToken, refreshSession |
| StoredSession | accessToken: String, refreshToken: String, expiresAtMs: Long, userId: String, email: String?, provider: AuthProvider (encrypted at rest, A-F01-113) | AccountPrefs.readSession, AccountPrefs.writeSession |
| AuthError | sealed: Offline, InvalidCode, SendLimitReached, NoGoogleAccount (from GoogleFailureCode NO_ACCOUNT), Cancelled (from CANCELLED), Unauthorized, RateLimited, ServerError(cause: String), LiveLocked | Result.failure of SignInService, AuthRepository, DeleteAccountService, SignOutService |
| SignInOutcome, NextStep | SignInOutcome(nextStep: NextStep, user: SignedInUser) · NextStep: CONSENT (account has no decision), DESTINATION (decision restored) | SignInService.verifyEmailCode, SignInService.signInWithGoogle |
| StartDestination | enum ONBOARDING, LOGIN, CONSENT, SESSIONS | StartupService.startDestination |
| ConsentChoice, ConsentItem | ConsentChoice(micAndSpeech: Boolean, transcriptStorage: Boolean, telemetry: Boolean) · ConsentItem: VOICE_PROCESSING (a), TRANSCRIPT_STORAGE (b), TELEMETRY (c) | ConsentService.confirm, ConsentService.withdraw, ConsentStore.save, ConsentStore.withdraw |
| MergePrompt, MergeSummary | MergePrompt(recordCount: Int) · MergeSummary(movedCount: Int) | MergeService.prompt, MergeService.merge |
| SignOutResult | revoked: Boolean (true when the server confirmed the revocation; the sign-out is complete on the device either way) | AuthRepository.signOut, SignOutService.signOut |
| UserEntity (table `users`) | id: String, email: String, displayName: String?, locale: String ("vi"), createdAtMs: Long, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (columns beyond SRS 7.1: A-F01-125) | AccountDao.upsertUser |
| ConsentEntity (table `consent_records`) | ownerId: String, item: String (VOICE_PROCESSING, TRANSCRIPT_STORAGE, TELEMETRY, PRIVACY_MODE), granted: Boolean, decidedAtMs: Long, updatedAtMs: Long, deletedAtMs: Long?, dirty: Boolean (A-F01-118, A-F01-125) | AccountDao.observeConsent, consentRows, upsertConsent |
| TranscriptEntity (table `transcripts`, device only) | id: Long, sessionId: String, ownerId: String, text: String, atMs: Long, createdAtMs: Long (never uploaded: not in the synced table list) | AccountDao.insertTranscript |
| TelemetryEntity (table `telemetry_events`) | id: Long, name: TelemetryEventName (stored as text), atMs: Long, dictVersion: Int, asrEngine: String, installId: String (the 5 fields of the event plus a local row id; no owner column) | AccountDao.insertTelemetry, pendingTelemetry, SupabaseRestApi.insertTelemetry |
| TechLogEntity (table `tech_logs`) | id: Long, source: String, message: String, atMs: Long (no user content) | AccountDao.insertLog |
| SyncRow | table: String, id: String, ownerId: String, updatedAtMs: Long, deletedAtMs: Long?, payload: String (JSON of the other columns of the row) | UserTableDao.dirtyRows, applyRemote, rowsOf, addRows; SupabaseRestApi.pushRows, pullRows |
| SyncReport | uploaded: Int, downloaded: Int, failed: Int (rows that stay pending because the server refused them or did not answer; a refusal is a failure of the table, never a loss of the row, A-F01-218) | SyncEngine.syncNow |
| DeleteAccountRequest, DeleteAccountResponse | DeleteAccountRequest(confirm: Boolean) · DeleteAccountResponse(deleted: Boolean, serverRecordsRemaining: Int, residualRemovalDays: Int) — REST mapping below | DeleteAccountFunction.invoke |
| BackupSummary, RestoreSummary, AddResult, ExportSummary | BackupSummary(sessions: Int, products: Int, scripts: Int, violationEvents: Int, formatVersion: Int) · RestoreSummary(sessions: Int, products: Int, scripts: Int, violationEvents: Int, skippedOverLimit: Int) · AddResult(sessions: Int, products: Int, scripts: Int, violationEvents: Int, skippedOverLimit: Int) · ExportSummary(recordsPerGroup: Map<String, Int>, formatVersion: Int, localOnly: Boolean) (A-F01-157) | LocalDataManager.backupTo, restoreFrom, exportTo; UserTableDao.addRows; MyDataService |
| StorageReport, StorageGroup, CleanResult, ReportCount | StorageReport(groups: List<StorageGroup>) · StorageGroup(name: String (SESSIONS, REPORTS, DICTIONARY_CACHE), bytes: Long) · CleanResult(deletedReports: Int, freedBytes: Long) · ReportCount(reports: Int, bytes: Long) — one report is the set of violation events of one ended session (A-F01-160); `LocalDataManager.storageReport` returns the groups SESSIONS and REPORTS and `MyDataViewModel` appends DICTIONARY_CACHE from `DictionaryStore.cacheSizeBytes()` (A-F01-172) | LocalDataManager.storageReport, cleanReports, previewClean; UserTableDao.reportsEndedBefore |
| RetentionReport, WorkOutcome | RetentionReport(violationEventsDeleted: Int, reportSnapshotsPurged: Int, transcriptsDeleted: Int, logLinesDeleted: Int) · WorkOutcome: SUCCESS, RETRY, SKIPPED_LIVE | LocalDataManager.applyRetention, RetentionWorker.doWork |
| OnboardingUiState, OnboardingUiEvent, OnboardingUiEffect | State(step: Int (1..3), showIndustries: Boolean, industries: List<String>, selected: Set<String>, confirmEnabled: Boolean, disclaimerVisible: Boolean, busy: Boolean) · Event: Next, Back, ToggleIndustry(name: String), Confirm · Effect: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String) | OnboardingViewModel.onEvent, uiState, effects |
| LoginUiState, LoginUiEvent, LoginUiEffect | State(step: LoginStep (EMAIL_ENTRY, CODE_ENTRY, CONSENT), email: String, busy: Boolean, errorKey: String?, consent: ConsentChoice) · Event: SubmitEmail(email: String), SubmitCode(code: String), SelectGoogle, GoogleCredentialReceived(requestId: String, idToken: String), GoogleCredentialFailed(requestId: String, code: GoogleFailureCode), SelectGuest, SetConsent(item: ConsentItem, on: Boolean), ConfirmConsent, OpenNotice, LeaveScreen (back or close of S02 without a sign-in) · GoogleFailureCode: CANCELLED, NO_ACCOUNT, OTHER · Effect: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String), LaunchGoogleCredential(requestId: String) (LoginScreen calls Credential Manager with its Activity and answers with GoogleCredentialReceived or GoogleCredentialFailed; an answer with another requestId is ignored, A-F01-203) | LoginViewModel.onEvent, uiState, effects |
| GateCallback (SP-20, owner F01) | interface implemented by the hosting screen with `onSignedIn(target: NavTarget): Unit`, called after a sign-in that started at this gate, and `onDismiss(): Unit`, called when the user taps `Để sau` or the gate closes; the user then stays a guest on the screen where the gate was opened (A-SP-33, A-SP-60, A-F01-170, A-F01-201) | SignInGateDialog.host; GateCallback.onSignedIn, onDismiss |
| NavTarget (SP-30, owner F01) | NavTarget(route: String, sessionId: String?): the screen to open after a sign-in; the same pair as `UiEffect.Navigate(route, sessionId?)` (A-SP-60, A-F01-201) | SignInGateDialog.host, ReturnTargetStore.remember, take, GateCallback.onSignedIn |
| TableSpec (owner F01, A-SP-57) | TableSpec(name: String, ownerCol: String?, updatedCol: String?, deletedCol: String?, dirtyCol: String?, sync: Boolean): one entry per user table; the list is in the table below (A-F01-204) | UserTableDao (all rows) |
| Durable markers (AccountPrefs, A-SP-58) | `wipe_pending`: String? (the owner id of an unfinished wipe) · `delete_attempt`: String? (the owner id of a delete-account request that was sent) | AccountPrefs.setWipePending, wipePending, clearWipePending, setDeleteAttempt, deleteAttempt, clearDeleteAttempt |
| SignInGateUiEvent, SignInGateUiEffect | Event: SelectSignIn(returnTarget: NavTarget), SelectLater · Effect: Navigate(route: String, sessionId: String?), Dismiss | SignInGateViewModel.onEvent, effects |
| MergeUiState, MergeUiEvent, MergeUiEffect | State(visible: Boolean, recordCount: Int, busy: Boolean, errorKey: String?) · Event: SelectAdd, SelectSkip · Effect: ShowSnackbar(messageKey: String) | MergeDialogViewModel.onEvent, uiState, effects |
| AccountUiState, AccountUiEvent, AccountUiEffect | State(signedIn: Boolean, identityText: String?, plan: Plan, signOutEnabled: Boolean, signOutDialog: SignOutDialogState?, deleteDialogVisible: Boolean, busy: Boolean) · SignOutDialogState(deleteLocal: Boolean, pendingWarning: Int?) · Event: OpenSignOut, SetDeleteLocal(on: Boolean), ConfirmSignOut, ConfirmSignOutWarning, CancelSignOut, OpenDeleteAccount, ConfirmDeleteAccount, CancelDeleteAccount, OpenDeletionWeb, SelectSignIn (stores NavTarget("settings", null) in ReturnTargetStore before opening S02, A-F01-201) · Effect: Navigate(route: String, sessionId: String?), ShowSnackbar(messageKey: String), OpenExternal(url: String) | AccountViewModel.onEvent, uiState, effects |
| PrivacyUiState, PrivacyUiEvent, PrivacyUiEffect | State(consent: ConsentState, signedIn: Boolean, noticeVisible: Boolean, busy: Boolean) · Event: ToggleConsent(item: ConsentItem, on: Boolean), TogglePrivacyMode(on: Boolean), OpenNotice, CloseNotice · Effect: ShowSnackbar(messageKey: String) | PrivacyViewModel.onEvent, uiState, effects |
| MyDataUiState, MyDataUiEvent, MyDataUiEffect | State(entriesEnabled: Boolean, storage: StorageReport?, cleanDialog: CleanDialogState?, busy: Boolean) · CleanDialogState(days: Int (30, 90 or 180), preview: ReportCount) · FilePickerKind: BACKUP, RESTORE, EXPORT · Event: SelectBackup, SelectRestore, SelectExport, OpenStorage, SelectCleanThreshold(days: Int), ConfirmClean, CancelClean, FilePicked(kind: FilePickerKind, uri: String?) (uri null: the picker was left without a choice) · Effect: LaunchFilePicker(kind: FilePickerKind), ShowSnackbar(messageKey: String, counts: List<Int>) (A-F01-157) | MyDataViewModel.onEvent, uiState, effects |

Edge Function contract `delete-account` (Origin `EF-CONTRACT A-F01-117`; Kotlin name `DeleteAccountFunction.invoke(request: DeleteAccountRequest): Result<DeleteAccountResponse>`, row of section 2.4):

| Item | Value |
| --- | --- |
| Edge Function | `delete-account` (CMP-EF-ACCDEL), the 5th function (A-SP-19); implements `DeleteAccountFunction.invoke` |
| Method / Path | `POST /functions/v1/delete-account` |
| Headers | `Authorization: Bearer <JWT of the signed-in user>`; `Content-Type: application/json`; no secret and no service key in the app (C-1) |
| Request body | `{"schemaVersion": 1, "confirm": true}` — `confirm` must be true; the user is taken from the JWT, never from the body |
| Response 200 | `{"schemaVersion": 1, "deleted": true, "serverRecordsRemaining": 0, "residualRemovalDays": 30}` — the Auth user and every row of the user tables with `user_id = auth.uid()` are deleted before the answer; backups and logs are removed within 30 days |
| Error 400 | `{"error": "confirm_required"}` — body missing or `confirm` not true |
| Error 401 | `{"error": "invalid_jwt"}` — JWT missing, expired or already deleted user; the client maps it to `AuthError.Unauthorized`, except when the delete-attempt marker of this owner exists: then the earlier request is taken to have deleted the user (answer lost) and the client continues with the local wipe (A-F01-208) |
| Error 429 | `{"error": "rate_limited"}` — more than 10 requests per minute for one user (NFR-SEC-003); the client maps it to `AuthError.RateLimited` |
| Error 500 / 503 | `{"error": "server_error"}` — nothing is reported as deleted; the client maps it to `AuthError.ServerError` |
| Client rules | Called only when online, after the delete-attempt marker is written; on any error other than the case of the 401 row `Result.failure` is returned, the marker stays and the app deletes nothing on the device (A-F01-116); a timeout counts as an error and the user can try again; the server deletes the user at once and a daily `pg_cron` sweep removes what remains (Q-spec-F01-24) |
| Server-side key | The service-role key is read from the function environment only; it is never sent to the client (A-F01-117) |

**Server user tables: RLS and account deletion (A-F01-226).** Row-Level Security is enabled on the 13 user tables of LD_NFR_SECURITY_002 and `delete-account` removes the rows of the user from them: `users` (by `id`); `subscriptions`, `usage_quotas`, `live_sessions`, `term_reports` and the consent records (by `user_id`); `panic_templates` (by `owner`); and `products`, `scripts`, `script_blocks`, `timeline_items`, `violation_events`, `mandatory_events` (through the parent session row). Both rules also cover the server table `ai_usage` (by `user_id`) in which F03 stores the AI quota (A-SP-65), a user reads only the own `ai_usage` rows and only the Edge Functions write them. The rate-window table `ai_request_log` of F03 (by `user_id`) is covered the same way, with Row-Level Security enabled and no client policy, so there are 15 user tables.

Tables of F01 and the columns they carry (A-SP-20): every synced user table has `owner_id`, `updated_at`, `deleted_at` and `dirty`. F01 owns `users`, `consent_records`, `transcripts`, `telemetry_events` and `tech_logs` (columns above, A-F01-125); the DAO of F01 (`AccountDao`) works on these. `UserTableDao` works on the tables of the other functions through one `TableSpec` per table (A-F01-204, A-SP-57); the code of the system operations (change of owner, marking synced, applying remote rows, deleting by owner) exists only there and covers the tables of F02, F06, F09, F10 and F14 as well as those of F08 (A-F01-225), and the business writes stay with the repository that owns the table, which therefore must not assume that it is the only writer. The names of the columns are those of the QA Logs of the owner functions and are confirmed in SWE.3 (the name of the session table differs between F02 and F10).

| Table | Owner function | Owner / updated / deleted / dirty columns | sync | Handling by the system operations |
| --- | --- | --- | --- | --- |
| `live_sessions` | F02 | `owner_id`, `updated_at`, `deleted_at`, `dirty`; plus `copy_pending` (F02) | true | owner change, mark synced, apply remote, delete by owner; the upload skips the children (`products`, `scripts`, `script_blocks`, `timeline_items`) of a session with `copy_pending = 1` until the copy is finished (A-F01-225) |
| `products` | F02 | the four standard columns | true | same |
| `scripts` | F02 | the four standard columns | true | same |
| `script_blocks` | F02 | the four standard columns | true | same |
| `timeline_items` | F06 | the four standard columns | true | same |
| `panic_templates` | F14 | the four standard columns (A-SP-57 renames the F14 columns) | true | same |
| `consent_records` | F01 | the four standard columns | true | synced; not moved at the merge: the guest rows stay without an owner and hidden after either choice (A-F01-209) |
| `personal_keywords` | F14 | `owner_id` and `updated_at`; no `dirty`, no `deleted_at` | false | system operations by `UserTableDao`: owner change when the user chooses Thêm at the merge (the rows stay without an owner and hidden after Không thêm) and delete by owner; skipped by `countDirty`; never uploaded; in the export file, not in the backup file (A-F01-225) |
| `session_reports` | F11 | `owner_id` only | false | owner change, delete by owner; violation snapshots purged by retention |
| `violation_events` | F08 | `owner_id` only | false | system operations by `UserTableDao`: owner change, delete by owner |
| `mandatory_events` | F08 | `owner_id` only | false | system operations by `UserTableDao`: owner change, delete by owner |
| `milestone_results` | F09 | no owner column; reached through the sessions of the owner | false | follows the sessions of the owner |
| `live_runs` | F10 | the four standard columns, not used for sync | false | delete by owner |
| `tech_log` | F10 | no owner column | false | cleared whole when the data of an owner is deleted (and purged after 30 days); the log folder of `GuardianTechLog` (F08) is removed by `PrivateFileStore.deleteAll` in the same step (A-F01-225) |

`countOwnerless` and `countDirty` count the synced tables only, and `countOwnerless` leaves `consent_records` out, so the number of the merge prompt and of the sign-out warning counts what the user sees and what waits for upload (A-F01-209, A-F01-210). `markSynced(table, ids, upTo)` clears `dirty` of a row only when its `updated_at` is not later than `upTo`, the value read together with the row for the upload (A-F01-206). `deleteOwnedBy` covers every table of the list above; `LocalDataManager.deleteOwnerData` adds the `users` row (`AccountDao.deleteUser`), the transcripts, the telemetry queue and the private files (A-F01-205). The backup file holds 9 tables: `live_sessions`, `timeline_items`, `products`, `scripts`, `script_blocks`, `violation_events`, `session_reports`, `mandatory_events` and `milestone_results`; the events with `source = PERSONAL` are left out of the backup file and `personal_keywords` are not in it (SRS LocalData UC_001, A-F01-223); the export file adds `consent_records`, `personal_keywords` and `panic_templates`; `BackupSummary` and `RestoreSummary` count the four groups of the SRS only (A-F01-169). `UserTableDao.sizeOf` reads the groups SESSIONS and REPORTS; the size of the dictionary cache comes from `DictionaryStore.cacheSizeBytes()` (A-F01-172).

UI messages quoted verbatim from the SRS (keys are the `messageKey` values; the texts themselves belong to the UI resources, NFR-MAINT-001 of the SRS):

| Key | Text | Shown when |
| --- | --- | --- |
| guest_button | Dùng thử không cần đăng nhập | Button on S02 that enters guest mode |
| gate_message | Cần đăng nhập để dùng tính năng này | Sign-in gate over the screen of a feature that needs an account |
| gate_sign_in | Đăng nhập | Gate button that opens S02; also the button of the guest layout in the Account section |
| gate_later | Để sau | Gate button that closes the gate |
| merge_title | Thêm dữ liệu trên máy vào tài khoản này? | Merge dialog when records without an owner exist after sign-in |
| merge_add | Thêm | Merge dialog button: move the records to the account |
| merge_skip | Không thêm | Merge dialog button: keep the records without an owner |
| signout_title | Đăng xuất? | Sign-out dialog of the Account section |
| signout_keep | Giữ dữ liệu trên máy | Sign-out dialog option, selected by default |
| signout_delete | Xóa dữ liệu trên máy | Sign-out dialog option |
| signout_confirm | Đăng xuất | Sign-out dialog button; also the button of the pending-changes warning |
| signout_cancel | Hủy | Sign-out dialog button; also the button of the pending-changes warning |
| pending_warning | Có N thay đổi chưa đồng bộ sẽ bị mất | Warning after "Đăng xuất" with the option "Xóa dữ liệu trên máy" while N records are pending upload (N = the number of records) |
| account_section | Tài khoản | Title of the first section of S12 |
| guest_text | Bạn đang dùng chế độ khách | Guest layout of the Account section |
| delete_account | Xóa tài khoản | Entry of the Account section (signed-in users only) |
| deletion_web | Xin xóa tài khoản qua web | Entry of the Account section (signed-in users only) |
| consent_voice | Xử lý giọng nói trên thiết bị | Consent item (a) |
| consent_transcript | Lưu transcript | Consent item (b) |
| consent_telemetry | Telemetry ẩn danh | Consent item (c) |
| mydata_backup | Sao lưu dữ liệu | Entry of the My-data section |
| mydata_restore | Khôi phục dữ liệu | Entry of the My-data section |
| mydata_export | Xuất dữ liệu cá nhân | Entry of the My-data section |
| mydata_storage | Dung lượng và dọn dữ liệu | Entry of the My-data section |
| disclaimer | Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật. | Step 3 of the onboarding (BR-005), exactly as written |
| offline_sign_in | (no SRS text; wording outside the SRS, see A-F01-130) | Sign-in requested while the device is offline: a network connection is required |
| code_invalid | (no SRS text; wording outside the SRS, see A-F01-130) | The one-time code is incorrect or expired |
| send_limit | (no SRS text; wording outside the SRS, see A-F01-130) | The one-time code send limit is reached: try again later |
| no_google | (no SRS text; wording outside the SRS, see A-F01-130) | No Google account is available on the device |
| delete_failed | (no SRS text; wording outside the SRS, see A-F01-130) | The account was not deleted (offline or the backend failed) |
| signout_failed | (no SRS text; wording outside the SRS, see A-F01-130 and A-F01-207) | The data of the account on the device could not be deleted, so the sign-out was not completed; the session is kept and the wipe is repeated at the next start |
| merge_failed | (no SRS text; wording outside the SRS, see A-F01-130) | The data on the device was not added to the account |
| web_not_opened | (no SRS text; wording outside the SRS, see A-F01-130) | The web page cannot be opened; suggests trying again with a network connection |
| backup_saved | (no SRS text; wording outside the SRS, see A-F01-130) | Backup file written; counts = sessions, products, scripts, violation events |
| backup_failed | (no SRS text; wording outside the SRS, see A-F01-130) | The backup file was not saved; suggests choosing another place |
| restore_done | (no SRS text; wording outside the SRS, see A-F01-130) | Restore complete; counts = sessions, products, scripts, violation events added |
| restore_skipped | (no SRS text; wording outside the SRS, see A-F01-130) | Restore complete with scripts skipped because of the Free limit; counts = added groups and scripts skipped |
| restore_invalid | (no SRS text; wording outside the SRS, see A-F01-130) | The file is not a valid backup file; nothing was changed |
| restore_newer | (no SRS text; wording outside the SRS, see A-F01-130) | The file was made by a newer version of the app; suggests updating the app; nothing was changed |
| restore_failed | (no SRS text; wording outside the SRS, see A-F01-130) | The restore was not completed and nothing was added |
| export_saved | (no SRS text; wording outside the SRS, see A-F01-130) | Export file written; counts = records per data group |
| export_local_only | (no SRS text; wording outside the SRS, see A-F01-130) | Export file written from the data on the device only; it may lack newer data of the server |
| export_failed | (no SRS text; wording outside the SRS, see A-F01-130) | The export file was not saved; suggests choosing another place |
| clean_done | (no SRS text; wording outside the SRS, see A-F01-130) | Reports cleaned; counts = reports deleted and kilobytes freed |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-AUTH | 23, 24, 25, 26, 27, 28, 37, 41, 42, 43, 44, 45, 46, 47, 48, 117, 118, 119, 120, 121, 127, 155, 156, 157, 159, 163 | Sign-in by email code or Google, guest mode, session refresh and revoke, sign-out; the session is kept encrypted by AccountPrefs (rows of AccountPrefs session) |
| IF-SYNC | 34, 58, 59, 60, 61, 63, 110, 111, 123, 124, 164 | Offline-first upload and download of the user tables under RLS with the JWT; the merge marks the moved rows pending upload |
| IF-LOCALDB | 71, 82, 84, 85, 86, 87, 88, 89, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 137, 138, 139, 140, 141, 142, 143, 147, 154 | Room tables of F01, the generic owner operations over the synced tables, and the small key-value store; other functions' tables are reached through their repositories or the constant table list (A-F01-124) |
| IF-ACCOUNT-DELETE | 38, 49, 126 | Edge Function `delete-account`, REST contract in 2.4.1 (EF-CONTRACT A-F01-117) |
| IF-CONSENT-STATE | 29, 30, 31, 50, 51, 52, 53, 54, 55, 74, 75, 160, 172, 173 | State of (a), (b), (c) and privacy mode for ASR start, transcript storage and telemetry; transcripts are stored only when the privacy mode is OFF and (b) is granted |
| IF-ASR-TEXT | 74, 149 | The final texts reach TranscriptRepository through LiveEngine (Q-des-F01-04) |
| IF-ASR-CONTROL | 50, 148 | LiveEngine starts ASR only after `ConsentState.micAndSpeech` is true |
| IF-SYNC-SESSION-STATE | 129, 158 | Sync, telemetry upload, retention, token refresh, sign-out and My-data entries stop while the flow is true |
| IF-NETWORK-STATE | 130 | Online flag for sign-in, account deletion, sync, telemetry upload and the deletion web page |
| IF-TELEMETRY-EVENT | 56, 57 | Events of 5 fields queued only while (c) is granted; withdrawal discards the queue and the install id |
| IF-TELEMETRY | 125 | Batch upload to the insert-only table `telemetry_events` (A-F01-122, Q-if-F01-01) |
| IF-CREDENTIAL-MANAGER | 127 | Google account picker and identity, called by LoginScreen with its Activity (A-SP-61; unverified exchange, A-F01-112) |
| IF-SMTP | 122 | Behind Supabase Auth; the hourly send limit makes `requestEmailCode` fail with `SendLimitReached` |
| IF-BROWSER | 133 | ACCOUNT_DELETION_URL opened in the browser by AccountViewModel |
| IF-DELETION-WEB | 133 | External web page, no software interface of its own; its content is checked by inspection in LD_AccountAuth_UC_008_SC_ALTERNATE_001 |
| IF-FILE-PICKER | 20, 66, 67, 68, 131, 132 | The ViewModel emits `LaunchFilePicker`, the picker returns only a Uri; LocalDataManager reads and writes the file through FileGateway |


# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the usecases of this function, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_AccountPrivacy_INIT_SQ_001<br>
**Description:** App start: finish an interrupted wipe, load the stored session and the consent rows and make the start gate ready, schedule the retention work, choose the first screen, start the collectors of the account, consent, sync and telemetry components and host the merge dialog; release them at process end. Trigger: System

| Step | AppNavHost | MergeDialogHost | MergeDialogViewModel | StartupService | MergeService | SignOutService | AccountPrefs | AuthRepository | NetworkMonitor | ConsentStore | AccountDao | LocalDataManager | EntitlementRepository | SyncEngine | TelemetryQueue | RetentionScheduler | AppStartInitializer | AppStartGate | LiveStateHolder | AppDispatchers | WorkManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | App process started, no screen composed | — | Not created | No start destination chosen | — | A wipe marker may exist from an earlier run | — | No collector, stored session not read | — | No collector | — | — | — | Not started | Not started | Retention work not scheduled | Not started | Not ready | — | — | — |
| 1. Finish an interrupted wipe and load the stores | — | — | — | — | — | Look for the wipe markers and finish the wipe of the owner they name<br>*Interface: SignOutService.resumePendingWipe* | — | — | — | — | — | — | — | — | — | — | Finish a wipe that was interrupted<br>*Interface: SignOutService.resumePendingWipe* | — | — | — | — |
| ↳ | — | — | — | — | — | Read the marker of an unfinished sign-out wipe<br>*Interface: AccountPrefs.wipePending* | Return the owner id of an unfinished wipe, or null<br>*Interface: AccountPrefs.wipePending* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the marker of an unfinished account deletion<br>*Interface: AccountPrefs.deleteAttempt* | Return the owner id of an earlier delete request, or null<br>*Interface: AccountPrefs.deleteAttempt* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Read the current owner<br>*Interface: AuthRepository.ownerId* | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | finish the wipe of the owner named by a marker, as in the sign-out with deletion (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Return after the session is read; the state is Authenticating before<br>*Interface: AuthRepository.awaitLoaded* | — | — | — | — | — | — | — | — | Wait until the stored session is read<br>*Interface: AuthRepository.awaitLoaded* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Return the decrypted session, or null<br>*Interface: AccountPrefs.readSession* | Read the stored session<br>*Interface: AccountPrefs.readSession* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Return after the rows of the current owner are read<br>*Interface: ConsentStore.awaitLoaded* | — | — | — | — | — | — | Wait until the consent rows are read<br>*Interface: ConsentStore.awaitLoaded* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Read the consent rows of the owner<br>*Interface: AccountDao.consentRows* | Return the consent rows<br>*Interface: AccountDao.consentRows* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | set the gate ready after both calls returned, or after 2 s with the default values (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Schedule the unique periodic work once<br>*Interface: RetentionScheduler.schedule* | Schedule the daily retention work<br>*Interface: RetentionScheduler.schedule* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Schedule the daily retention work<br>*Interface: WorkManager.enqueueUniquePeriodicWork* | — | — | — | — | Keep one unique periodic work<br>*Interface: WorkManager.enqueueUniquePeriodicWork* |
| 2. Launch the app and choose the first screen | Ask which screen to open first<br>*Interface: StartupService.startDestination* | — | — | Choose the start destination from the stored onboarding, guest and session facts<br>*Interface: StartupService.startDestination* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Show the first screen only when the stores are loaded<br>*Interface: AppStartGate.ready* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Publish whether the stores are loaded<br>*Interface: AppStartGate.ready* | — | — | — |
| ↳ | — | — | — | Wait for the load gate before the destination is chosen<br>*Interface: AppStartGate.await* | — | — | — | — | — | — | — | — | — | — | — | — | — | Return at once when the gate is ready<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | — | — | — | Collect the onboarding marker<br>*Interface: AccountPrefs.onboardingCompleted* | — | — | Publish whether the onboarding is complete<br>*Interface: AccountPrefs.onboardingCompleted* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the guest marker<br>*Interface: AccountPrefs.guestChosen* | — | — | Publish whether guest mode was chosen<br>*Interface: AccountPrefs.guestChosen* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | — | — | — | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Return the decrypted session, or null<br>*Interface: AccountPrefs.readSession* | Read the stored session<br>*Interface: AccountPrefs.readSession* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | Ask whether the owner has decided on consent<br>*Interface: ConsentStore.decided* | — | — | — | — | — | Publish true when the owner has any consent row<br>*Interface: ConsentStore.decided* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | — | — | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Observe the consent rows of the owner<br>*Interface: AccountDao.observeConsent* | Publish the rows of the owner after every change<br>*Interface: AccountDao.observeConsent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | choose ONBOARDING, LOGIN, CONSENT or SESSIONS from the stored facts (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Start the sync and telemetry collectors | — | — | — | — | — | — | — | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Wait for the load gate before the first pass<br>*Interface: AppStartGate.await* | — | — | — | Return at once when the gate is ready<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | — | — | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | — | — | — | — | — | — |
| 4. Host the merge dialog at the root | — | Collect the UiState and render it<br>*Interface: MergeDialogViewModel.uiState* | Publish the UiState<br>*Interface: MergeDialogViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Collect the pending merge prompt<br>*Interface: MergeService.prompt* | — | Publish the pending prompt, or null when there is none<br>*Interface: MergeService.prompt* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the one-shot effects<br>*Interface: MergeDialogViewModel.effects* | Provide the effect stream<br>*Interface: MergeDialogViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Leave the app and cancel the collectors | — | cancel the UiState and effect collectors (lifecycle) (internal)<br>*Interface: Not needed* | Stop work after the cancellation (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | cancel the prompt collector (internal)<br>*Interface: Not needed* | — | Stop work after the cancellation (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | the process ends: the application scope cancels the collectors of the sync, telemetry, consent and account components (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the running pass to stop and wait<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — | — | — | Stop the pass and wait<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask to delete every record of the owner<br>*Interface: LocalDataManager.deleteOwnerData* | — | — | — | — | — | Delete every record of the owner<br>*Interface: LocalDataManager.deleteOwnerData* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask to sign out<br>*Interface: AuthRepository.signOut* | — | Clear the session<br>*Interface: AuthRepository.signOut* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask to clear the Pro cache<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | — | — | Clear the Pro cache<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask to delete the marker<br>*Interface: AccountPrefs.clearWipePending* | Delete the marker<br>*Interface: AccountPrefs.clearWipePending* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask to delete the delete-attempt marker<br>*Interface: AccountPrefs.clearDeleteAttempt* | Delete the delete-attempt marker<br>*Interface: AccountPrefs.clearDeleteAttempt* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | — | Ready, collecting the merge prompt, after exit Cleared | Start destination chosen | — | No unfinished wipe | — | Auth state derived from the stored session, collectors of the online and LIVE flags active | — | Collecting the consent rows of the current owner | — | — | — | Collectors registered, no run pending, after exit cancelled | Collectors registered, queue idle | Daily work scheduled | — | Ready when the stores are loaded or after 2 s | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountPrivacy_INIT_SQ_001

#### Sequence: LD_AccountPrivacy_INIT_SQ_001 — Start the app, register the collectors and clean up   (Scenario: INIT)
Participants: P1=System · P2=AppNavHost · P3=MergeDialogHost · P4=MergeDialogViewModel · P5=StartupService · P6=MergeService · P7=SignOutService · P8=AccountPrefs · P9=AuthRepository · P10=NetworkMonitor · P11=ConsentStore · P12=AccountDao · P13=LocalDataManager · P14=EntitlementRepository · P15=SyncEngine · P16=TelemetryQueue · P17=RetentionScheduler · P18=AppStartInitializer · P19=AppStartGate · P20=LiveStateHolder · P21=AppDispatchers · P22=WorkManager
Input States: AppNavHost = App process started, no screen composed; StartupService = No start destination chosen; AuthRepository = No collector, stored session not read; ConsentStore = No collector; SyncEngine = Not started; TelemetryQueue = Not started; RetentionScheduler = Retention work not scheduled; AppStartGate = Not ready; SignOutService = A wipe marker may exist from an earlier run; MergeDialogViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AppStartInitializer | Application.onCreate starts AppStartInitializer | — | async |  | Trigger: System; thread=Main; start-up work of the app module (A-SP-51) |
| 1.1 | AppStartInitializer | SignOutService | SignOutService.resumePendingWipe() | — → Result<Boolean> | sync |  | thread=Dispatchers.IO; finishes a wipe that an earlier run did not complete (A-F01-207) |
| 1.1.1 | SignOutService | AccountPrefs | AccountPrefs.wipePending() | — → String? | sync |  | the marker of an unfinished sign-out wipe, or null |
| 1.1.2 | SignOutService | AccountPrefs | AccountPrefs.deleteAttempt() | — → String? | sync |  | the marker of an unfinished account deletion, or null |
| 1.1.3 | SignOutService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | a delete-attempt marker counts only when the session is already cleared (owner guest) |
| 1.1.4 | SignOutService | SignOutService | a marker names an owner whose data remains: the wipe of that owner is finished (internal) | — | self | alt [a marker names an owner whose data remains] | A-F01-207, A-F01-208 |
| 1.1.4.1 | SignOutService | SyncEngine | SyncEngine.cancelAndJoin() | — → Unit | sync |  | thread=Dispatchers.IO; no sync pass runs while the data of the owner is deleted (A-F01-206) |
| 1.1.4.2 | SignOutService | LocalDataManager | LocalDataManager.deleteOwnerData(ownerId) | String → Result<Int> | sync |  | the owner named by the marker; the same deletion as in LD_AccountAuth_UC_006_SC_ALTERNATE_002 (tables, users row, transcripts, private files); a failed Result keeps the marker and the session, the next start repeats the wipe (A-F01-207) |
| 1.1.4.3 | SignOutService | AuthRepository | AuthRepository.signOut() | — → Result<SignOutResult> | sync |  | the session is cleared; after a deleted account the session is already gone |
| 1.1.4.4 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | the cached Pro entitlement of the owner |
| 1.1.4.5 | SignOutService | AccountPrefs | AccountPrefs.clearWipePending() | — → Unit | sync |  | the wipe is complete, the markers are deleted; Output: AccountPrefs = No wipe marker |
| 1.1.4.6 | SignOutService | AccountPrefs | AccountPrefs.clearDeleteAttempt() | — → Unit | sync |  | the delete-attempt marker, when it exists, is deleted too; Output: AccountPrefs = No delete marker |
| 1.1.4.7 | — | — | — | — | — | else [no marker] | nothing to finish; Output: SignOutService = No unfinished wipe |
| 1.1.4.8 | — | — | — | — | — | end |  |
| 1.2 | AppStartInitializer | AuthRepository | AuthRepository.awaitLoaded() | — → Unit | sync |  | returns when the stored session is read; the auth state is Authenticating until then (A-F01-211) |
| 1.2.1 | AuthRepository | AccountPrefs | AccountPrefs.readSession() | — → StoredSession? | sync |  | decrypts the stored session; no network needed |
| 1.3 | AppStartInitializer | ConsentStore | ConsentStore.awaitLoaded() | — → Unit | sync |  | returns when the consent rows of the current owner are read; the state denies everything until then (A-F01-211) |
| 1.3.1 | ConsentStore | AccountDao | AccountDao.consentRows(ownerId) | String → List<ConsentEntity> | sync |  | thread=Dispatchers.IO; first read of the consent rows |
| 1.4 | AppStartInitializer | AppStartInitializer | set AppStartGate ready after both calls returned, or after 2 s with the default values (internal) | — | self |  | Output: AppStartGate = Ready |
| 1.5 | AppStartInitializer | RetentionScheduler | RetentionScheduler.schedule() | — → Unit | sync |  | thread=Dispatchers.IO; A-F01-212 |
| 1.5.1 | RetentionScheduler | WorkManager | WorkManager.enqueueUniquePeriodicWork(uniqueWorkName, existingPeriodicWorkPolicy, request) | String, ExistingPeriodicWorkPolicy, PeriodicWorkRequest → Operation | sync |  | unique periodic work, period 1 day (A-F01-127); a repeat start keeps the existing work; Output: RetentionScheduler = Daily work scheduled |
| 2 | System | AppNavHost | launch the app (MainActivity sets the content) | — | async |  | Trigger: System; thread=Main |
| 2.1 | AppNavHost | AppStartGate | AppStartGate.ready() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); the first screen is shown only when true |
| 2.2 | AppNavHost | StartupService | StartupService.startDestination() | — → StartDestination | sync |  | read once at launch; thread=Main |
| 2.2.1 | StartupService | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once when the gate is ready; the destination is chosen from loaded values only (A-F01-211) |
| 2.2.2 | StartupService | AccountPrefs | AccountPrefs.onboardingCompleted() | — → StateFlow<Boolean> | sync |  | first value read |
| 2.2.3 | StartupService | AccountPrefs | AccountPrefs.guestChosen() | — → StateFlow<Boolean> | sync |  | first value read |
| 2.2.4 | StartupService | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | first value read; the repository creates its own collectors |
| 2.2.4.1 | AuthRepository | AccountPrefs | AccountPrefs.readSession() | — → StoredSession? | sync |  | decrypts the stored session; no network needed |
| 2.2.4.2 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); used for token refresh |
| 2.2.4.3 | AuthRepository | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); refresh stops while LIVE; Output: AuthRepository = Auth state derived from the stored session, collectors of the online and LIVE flags active |
| 2.2.5 | StartupService | ConsentStore | ConsentStore.decided() | — → StateFlow<Boolean> | sync |  | first value read; the store creates its own collectors |
| 2.2.5.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.2.5.2 | ConsentStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | collector registered (architectural subscription) |
| 2.2.5.3 | ConsentStore | AccountDao | AccountDao.observeConsent(ownerId) | String → Flow<List<ConsentEntity>> | sync |  | thread=Dispatchers.IO; collector registered (architectural subscription); Output: ConsentStore = Collecting the consent rows of the current owner |
| 2.2.6 | StartupService | StartupService | choose ONBOARDING, LOGIN, CONSENT or SESSIONS from the stored facts (internal) | — | self |  | Output: StartupService = Start destination chosen |
| 3 | System | SyncEngine | Application.onCreate creates the sync singleton | — | async |  | thread=Main |
| 3.1 | SyncEngine | AppStartGate | AppStartGate.await() | — → Unit | sync |  | the first sync pass waits for the gate (A-F01-211) |
| 3.2 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); a run starts when the device comes online |
| 3.3 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); runs are suspended while LIVE |
| 3.4 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | collector registered (architectural subscription); a guest owner means no run |
| 4 | System | TelemetryQueue | Application.onCreate creates the telemetry singleton | — | async |  | thread=Main |
| 4.1 | TelemetryQueue | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); batches go out only online |
| 4.2 | TelemetryQueue | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); no upload while LIVE |
| 4.3 | TelemetryQueue | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | collector registered (architectural subscription); events are queued only while (c) is granted; Output: TelemetryQueue = Collectors registered, queue idle |
| 5 | System | MergeDialogHost | AppNavHost composes MergeDialogHost at the root of the navigation graph | — | async |  | thread=Main |
| 5.1 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.uiState() | — → StateFlow<MergeUiState> | sync |  | collector registered (architectural subscription) |
| 5.1.1 | MergeDialogViewModel | MergeService | MergeService.prompt() | — → StateFlow<MergePrompt?> | sync |  | collector registered (architectural subscription) |
| 5.2 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.effects() | — → Flow<MergeUiEffect> | sync |  | collector registered (architectural subscription) |
| 6 | System | MergeDialogHost | MainActivity is destroyed (lifecycle) | — | async |  | thread=Main; exit sequence |
| 6.1 | MergeDialogHost | MergeDialogViewModel | cancel the UiState and effect collectors (lifecycle) | — | destroy |  | viewModelScope is cleared |
| 6.1.1 | MergeDialogViewModel | MergeService | cancel the prompt collector | — | destroy |  | collector cancelled; Output: MergeDialogViewModel = Ready, collecting the merge prompt, after exit Cleared |
| 7 | System | SyncEngine | the process ends: the application scope cancels the collectors of the sync, telemetry, consent and account components | — | destroy |  | collectors cancelled; Output: SyncEngine = Collectors registered, no run pending, after exit cancelled |

---

### 3.1.2 AccountAuth – Sign In

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_001<br>
**Description:** The SW shall let the user sign in on S02, as an option next to guest mode, with an email one-time password sent through the project's own SMTP service or with a Google account chosen in the Android Credential Manager, through Supabase Auth, and shall keep the Supabase Auth session on the device.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Request an Email One-Time Code

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_001<br>
**Description:** The user submits an email address on S02, one one-time code is requested from Supabase Auth and the code entry is shown. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor | AuthRepository | AppDispatchers | Supabase | Email OTP sender (SMTP behind Supabase Auth) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Email entry displayed with an address typed | Step EMAIL_ENTRY, not busy | — | Online | Signed out, no stored session | — | — | — |
| 1. Submit the email address | Capture the submit and send the SubmitEmail event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — |
| 2. Set busy | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Check the network | — | Ask to send a one-time code to the typed address<br>*Interface: SignInService.requestEmailCode* | Check the network, then ask the repository to send the code<br>*Interface: SignInService.requestEmailCode* | — | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| ↳ | — | — | continue only while the device is online (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Ask Supabase Auth to send the code | — | — | Ask to send the one-time code<br>*Interface: AuthRepository.requestEmailCode* | — | Ask Supabase Auth to send one code<br>*Interface: AuthRepository.requestEmailCode* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | Request one one-time code for the email<br>*Interface: SupabaseAuthApi.sendEmailOtp* | — | Create the code and hand it to the mail service<br>*Interface: SupabaseAuthApi.sendEmailOtp* | — |
| 5. Mail the code | — | — | — | — | — | — | Hand the one-time code to the mail service<br>*Interface: SmtpService.sendOtpMail* | Mail the code to the address<br>*Interface: SmtpService.sendOtpMail* |
| 6. Show the code entry | — | set step = CODE_ENTRY, keep the email and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the one-time code entry<br>*Interface: LoginViewModel.uiState* | Publish the UiState with step CODE_ENTRY<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Shows the one-time code entry | Step CODE_ENTRY, not busy | — | — | Signed out, waiting for the one-time code, no session stored | — | One code created and mailed to the address | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_001

#### Sequence: LD_AccountAuth_UC_001_SQ_001 — Request an email one-time code   (Scenario: LD_AccountAuth_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor · P6=AuthRepository · P7=AppDispatchers · P8=Supabase · P9=Email OTP sender (SMTP behind Supabase Auth)
Input States: LoginScreen = Email entry displayed with an address typed; LoginViewModel = Step EMAIL_ENTRY, not busy; AuthRepository = Signed out, no stored session; NetworkMonitor = Online
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the typed email address on the email entry | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitEmail |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.requestEmailCode(email) | String → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | SignInService | continue only while the device is online (internal) | — | self | alt [online] |  |
| 2.1.2.2.1 | SignInService | AuthRepository | AuthRepository.requestEmailCode(email) | String → Result<Unit> | sync |  |  |
| 2.1.2.2.1.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.1.2 | AuthRepository | Supabase | SupabaseAuthApi.sendEmailOtp(email) | String → Result<Unit> | sync |  | one request; thread=Dispatchers.IO; Output: AuthRepository = Signed out, waiting for the one-time code, no session stored |
| 2.1.2.2.1.2.1 | Supabase | Email OTP sender (SMTP behind Supabase Auth) | SmtpService.sendOtpMail(to, code) | String, String → Result<Unit> | sync |  | the code is created and mailed by Supabase Auth, the app never sees it; Output: Supabase = One code created and mailed to the address |
| 2.1.2.2.2 | — | — | — | — | — | else [offline] | a failed Result with AuthError.Offline, no request; see LD_AccountAuth_UC_001_SC_EXCEPTION_002 |
| 2.1.2.2.3 | — | — | — | — | — | end |  |
| 2.1.3 | LoginViewModel | LoginViewModel | set step = CODE_ENTRY, keep the email and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Shows the one-time code entry; Output: LoginViewModel = Step CODE_ENTRY, not busy |

##### 3.1.2.1.2 Sign In With the Email One-Time Code

###### 3.1.2.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_MAIN_002<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_002<br>
**Description:** The user submits the correct one-time code; a Supabase Auth session is stored on the device, the users row exists and S02 closes. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | MergeService | NetworkMonitor | AuthRepository | AccountPrefs | AccountDao | ConsentStore | SyncEngine | ReturnTargetStore | AppDispatchers | TimeSource | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Code entry displayed with the code typed | Step CODE_ENTRY, not busy | — | — | Online | Signed out, waiting for the one-time code | — | — | Decision of the account stored on the device | — | — | — | — | — |
| 1. Submit the code | Capture the submit and send the SubmitCode event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the network | — | Submit the email address and the typed code<br>*Interface: SignInService.verifyEmailCode* | Check the network, verify the code and decide the next step<br>*Interface: SignInService.verifyEmailCode* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — |
| 3. Verify the code with Supabase Auth | — | — | Ask to verify the one-time code<br>*Interface: AuthRepository.verifyEmailCode* | — | — | Verify the code and store the new session<br>*Interface: AuthRepository.verifyEmailCode* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | — | Submit the email and the code<br>*Interface: SupabaseAuthApi.verifyEmailOtp* | — | — | — | — | — | — | — | Check the code and return the session tokens<br>*Interface: SupabaseAuthApi.verifyEmailOtp* |
| 4. Store the session and the users row | — | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | — | Store the session encrypted<br>*Interface: AccountPrefs.writeSession* | Encrypt the tokens with the Keystore key and write them<br>*Interface: AccountPrefs.writeSession* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Set or clear the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | Write the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Insert or update the users row<br>*Interface: AccountDao.upsertUser* | — | Write the row<br>*Interface: AccountDao.upsertUser* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | publish AuthState.SignedIn(userId, email) and the user id as owner (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 5. Decide the next step | — | — | Ask whether the account has a local consent decision<br>*Interface: ConsentStore.hasDecision* | — | — | — | — | — | Check the consent rows of the account on the device<br>*Interface: ConsentStore.hasDecision* | — | — | — | — | — |
| ↳ | — | — | NextStep = DESTINATION when a decision is stored (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — | — | — |
| 6. Close S02 | — | Ask for the screen to return to<br>*Interface: ReturnTargetStore.take* | — | — | — | — | — | — | — | — | Return the kept NavTarget once and forget it<br>*Interface: ReturnTargetStore.take* | — | — | — |
| ↳ | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | — | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Close S02 and navigate to the target or S03<br>*Interface: LoginViewModel.effects* | Emit Navigate(sessions)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S02 closed, S03 displayed | Navigated away, not busy | — | — | — | Signed in, session stored encrypted | Session stored, guest marker cleared | One users row for the email | — | — | — | — | — | — |

###### 3.1.2.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_002

#### Sequence: LD_AccountAuth_UC_001_SQ_002 — Sign in with the email one-time code   (Scenario: LD_AccountAuth_UC_001_SC_MAIN_002)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=MergeService · P6=NetworkMonitor · P7=AuthRepository · P8=AccountPrefs · P9=AccountDao · P10=ConsentStore · P11=SyncEngine · P12=ReturnTargetStore · P13=AppDispatchers · P14=TimeSource · P15=Supabase
Input States: LoginScreen = Code entry displayed with the code typed; LoginViewModel = Step CODE_ENTRY, not busy; AuthRepository = Signed out, waiting for the one-time code; NetworkMonitor = Online; ConsentStore = Decision of the account stored on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | type the received code and submit it | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitCode |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.verifyEmailCode(email, code) | String, String → Result<SignInOutcome> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.verifyEmailCode(email, code) | String, String → Result<SignedInUser> | sync |  |  |
| 2.1.2.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.2 | AuthRepository | Supabase | SupabaseAuthApi.verifyEmailOtp(email, code) | String, String → Result<AuthTokens> | sync |  | the code is correct: access token, refresh token and expiry are returned |
| 2.1.2.2.3 | AuthRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stamps updated_at of the users row |
| 2.1.2.2.4 | AuthRepository | AccountPrefs | AccountPrefs.writeSession(session) | StoredSession → Result<Unit> | sync |  | tokens stored encrypted with a Keystore key, so the user stays signed in after a restart |
| 2.1.2.2.5 | AuthRepository | AccountPrefs | AccountPrefs.setGuestChosen(chosen) | Boolean → Unit | sync |  | chosen = false, a sign-in clears the guest marker; Output: AccountPrefs = Session stored, guest marker cleared |
| 2.1.2.2.6 | AuthRepository | AccountDao | AccountDao.upsertUser(entity) | UserEntity → Unit | sync |  | thread=Dispatchers.IO; inserts the users row when the email is new, else updates it; locale vi; Output: AccountDao = One users row for the email |
| 2.1.2.2.7 | AuthRepository | AuthRepository | publish AuthState.SignedIn(userId, email) and the user id as owner (internal) | — | self |  | Output: AuthRepository = Signed in, session stored encrypted |
| 2.1.2.3 | SignInService | ConsentStore | ConsentStore.hasDecision(ownerId) | String → Boolean | sync |  | true: the account already has a decision on this device |
| 2.1.2.4 | SignInService | SignInService | NextStep = DESTINATION when a decision is stored (internal) | — | self | alt [decision stored on the device] |  |
| 2.1.2.4.1 | SignInService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.SIGN_IN; the first upload and download start when online and not LIVE |
| 2.1.2.4.2 | — | — | — | — | — | else [no stored decision] | NextStep = CONSENT or the decision is restored; see LD_ConsentPrivacy_UC_001_SC_MAIN_001 and LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 |
| 2.1.2.4.3 | — | — | — | — | — | end |  |
| 2.1.3 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take() | — → NavTarget? | sync |  | null: the sign-in was not started from a gate, the Account section or S09; the target holds the route and the session id (A-F01-201) |
| 2.1.4 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe; arms the merge prompt after the consent decision; see LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| 2.1.5 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; S02 closes; the Auth session stays stored on the device; a target that is already in the back stack is reached with popBackStack and keeps its state (A-SP-69); Output: LoginScreen = S02 closed, the target or S03 displayed; Output: LoginViewModel = Navigated away, not busy |

##### 3.1.2.1.3 Sign In With a Google Account

###### 3.1.2.1.3.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_MAIN_003<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_003<br>
**Description:** The user picks a Google account in the Credential Manager; the Google identity is exchanged for a Supabase session, the users row exists and S02 closes. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | MergeService | NetworkMonitor | AuthRepository | AccountPrefs | AccountDao | ConsentStore | SyncEngine | ReturnTargetStore | AppDispatchers | TimeSource | Credential Manager (Google sign-in) | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S02 displayed with the Google button | Step EMAIL_ENTRY, not busy | — | — | Online | Signed out, no stored session | — | — | Decision of the account stored on the device | — | — | — | — | A Google account exists on the device | — |
| 1. Tap the Google button | Capture the action and send the SelectGoogle event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy, clear the error key and create the requestId of this attempt (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Show the account picker | Receive the effect and open the picker with the Activity<br>*Interface: LoginViewModel.effects* | Emit LaunchGoogleCredential(requestId)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Ask the account picker for a Google identity<br>*Interface: CredentialManager.getCredential* | — | — | — | — | — | — | — | — | — | — | — | — | Show the picker and return the chosen identity<br>*Interface: CredentialManager.getCredential* | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | the account picker lists the Google accounts and the user selects one (Touch, system UI) (internal)<br>*Interface: Not needed* | — |
| 3. Send the Google ID token | Send the GoogleCredentialReceived event with the ID token<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and ignore an answer with another requestId<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 4. Check the network and sign in | — | Ask to sign in with the Google ID token<br>*Interface: SignInService.signInWithGoogle* | Check the network, sign in and decide the next step<br>*Interface: SignInService.signInWithGoogle* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — |
| 5. Exchange the Google ID token | — | — | Ask to sign in with the Google ID token<br>*Interface: AuthRepository.signInWithGoogle* | — | — | Exchange the Google ID token for a session<br>*Interface: AuthRepository.signInWithGoogle* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| 6. Create the session | — | — | — | — | — | Submit the Google ID token<br>*Interface: SupabaseAuthApi.signInWithGoogleIdToken* | — | — | — | — | — | — | — | — | Check the token and return the session tokens<br>*Interface: SupabaseAuthApi.signInWithGoogleIdToken* |
| ↳ | — | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | — | — | — | — | Store the session encrypted<br>*Interface: AccountPrefs.writeSession* | Encrypt the tokens with the Keystore key and write them<br>*Interface: AccountPrefs.writeSession* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Set or clear the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | Write the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Insert or update the users row<br>*Interface: AccountDao.upsertUser* | — | Write the row<br>*Interface: AccountDao.upsertUser* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | publish AuthState.SignedIn(userId, email) and the user id as owner (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 7. Decide the next step | — | — | Ask whether the account has a local consent decision<br>*Interface: ConsentStore.hasDecision* | — | — | — | — | — | Check the consent rows of the account on the device<br>*Interface: ConsentStore.hasDecision* | — | — | — | — | — | — |
| ↳ | — | — | NextStep = DESTINATION when a decision is stored (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — | — | — | — |
| 8. Close S02 | — | Ask for the screen to return to<br>*Interface: ReturnTargetStore.take* | — | — | — | — | — | — | — | — | Return the kept NavTarget once and forget it<br>*Interface: ReturnTargetStore.take* | — | — | — | — |
| ↳ | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | — | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Close S02 and navigate to the target or S03<br>*Interface: LoginViewModel.effects* | Emit Navigate(sessions)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S02 closed, S03 displayed | — | — | — | — | Signed in with the Google account, session stored encrypted | Session stored, guest marker cleared | One users row for the Google email | — | — | — | — | — | — | — |

###### 3.1.2.1.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_003

#### Sequence: LD_AccountAuth_UC_001_SQ_003 — Sign in with a Google account   (Scenario: LD_AccountAuth_UC_001_SC_MAIN_003)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=MergeService · P6=NetworkMonitor · P7=AuthRepository · P8=AccountPrefs · P9=AccountDao · P10=ConsentStore · P11=SyncEngine · P12=ReturnTargetStore · P13=AppDispatchers · P14=TimeSource · P15=Credential Manager (Google sign-in) · P16=Supabase
Input States: LoginScreen = S02 displayed with the Google button; LoginViewModel = Step EMAIL_ENTRY, not busy; AuthRepository = Signed out, no stored session; NetworkMonitor = Online; Credential Manager (Google sign-in) = A Google account exists on the device; ConsentStore = Decision of the account stored on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | tap the Google button | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SelectGoogle |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy, clear the error key and create the requestId of this attempt (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; UiEffect LaunchGoogleCredential(requestId): the Screen holds the Activity, the ViewModel never calls Credential Manager (A-F01-203) |
| 3.1 | LoginScreen | Credential Manager (Google sign-in) | CredentialManager.getCredential(context, request) | Context, GetCredentialRequest → GetCredentialResponse | sync |  | context = the Activity of the Screen; requests a Google ID credential; the picker lists the Google accounts of the device |
| 3.1.1 | Credential Manager (Google sign-in) | Credential Manager (Google sign-in) | the account picker lists the Google accounts and the user selects one (Touch, system UI) (internal) | — | self |  |  |
| 4 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent GoogleCredentialReceived(requestId, idToken); an answer whose requestId is not the open one is ignored; thread=Main |
| 4.1 | LoginViewModel | SignInService | SignInService.signInWithGoogle(idToken) | String → Result<SignInOutcome> | sync |  | main-safe |
| 4.1.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 4.1.2 | SignInService | AuthRepository | AuthRepository.signInWithGoogle(idToken) | String → Result<SignedInUser> | sync |  | the Google ID token is exchanged for a session; no Context is passed (A-SP-61) |
| 4.1.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 4.1.2.2 | AuthRepository | Supabase | SupabaseAuthApi.signInWithGoogleIdToken(idToken) | String → Result<AuthTokens> | sync |  | the Google ID token is exchanged for access and refresh tokens |
| 4.1.2.3 | AuthRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | stamps updated_at of the users row |
| 4.1.2.4 | AuthRepository | AccountPrefs | AccountPrefs.writeSession(session) | StoredSession → Result<Unit> | sync |  | tokens stored encrypted with a Keystore key, so the user stays signed in after a restart |
| 4.1.2.5 | AuthRepository | AccountPrefs | AccountPrefs.setGuestChosen(chosen) | Boolean → Unit | sync |  | chosen = false; Output: AccountPrefs = Session stored, guest marker cleared |
| 4.1.2.6 | AuthRepository | AccountDao | AccountDao.upsertUser(entity) | UserEntity → Unit | sync |  | thread=Dispatchers.IO; inserts the users row for the Google email, else updates it; Output: AccountDao = One users row for the Google email |
| 4.1.2.7 | AuthRepository | AuthRepository | publish AuthState.SignedIn(userId, email) and the user id as owner (internal) | — | self |  | Output: AuthRepository = Signed in with the Google account, session stored encrypted |
| 4.1.3 | SignInService | ConsentStore | ConsentStore.hasDecision(ownerId) | String → Boolean | sync |  | true: the account already has a decision on this device |
| 4.1.4 | SignInService | SignInService | NextStep = DESTINATION when a decision is stored (internal) | — | self | alt [decision stored on the device] |  |
| 4.1.4.1 | SignInService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.SIGN_IN |
| 4.1.4.2 | — | — | — | — | — | else [no stored decision] | NextStep = CONSENT or the decision is restored; see LD_ConsentPrivacy_UC_001_SC_MAIN_001 and LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 |
| 4.1.4.3 | — | — | — | — | — | end |  |
| 4.2 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take() | — → NavTarget? | sync |  | null: the sign-in was not started from a gate, the Account section or S09; the target holds the route and the session id (A-F01-201) |
| 4.3 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe; see LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| 4.4 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal) | — | self |  |  |
| 5 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; UiEffect Navigate(route, sessionId); S02 closes; the Auth session stays stored on the device; a target that is already in the back stack is reached with popBackStack and keeps its state (A-SP-69); Output: LoginScreen = S02 closed, the target or S03 displayed |

#### 3.1.2.2 Alternate Scenario

*None defined.*

#### 3.1.2.3 Edge Scenario

*None defined.*

#### 3.1.2.4 Exception Scenario

##### 3.1.2.4.1 Reject an Incorrect or Expired One-Time Code

###### 3.1.2.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_004<br>
**Description:** The user submits a wrong or expired code; no session is created, an error is shown and the code entry stays. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor | AuthRepository | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Code entry displayed | Step CODE_ENTRY, not busy | — | Online | Signed out, waiting for the one-time code | — | — |
| 1. Submit the code | Capture the submit and send the SubmitCode event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Verify the code | — | Submit the email address and the typed code<br>*Interface: SignInService.verifyEmailCode* | Check the network, verify the code and decide the next step<br>*Interface: SignInService.verifyEmailCode* | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| ↳ | — | — | Ask to verify the one-time code<br>*Interface: AuthRepository.verifyEmailCode* | — | Verify the code and store the new session<br>*Interface: AuthRepository.verifyEmailCode* | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Submit the email and the code<br>*Interface: SupabaseAuthApi.verifyEmailOtp* | — | Refuse the code and answer with an error<br>*Interface: SupabaseAuthApi.verifyEmailOtp* |
| ↳ | — | — | — | — | map the refusal to a failed Result with AuthError.InvalidCode, store nothing (internal)<br>*Interface: Not needed* | — | — |
| 3. Show the error | — | set errorKey = code_invalid, keep step = CODE_ENTRY and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the error and keep the code entry<br>*Interface: LoginViewModel.uiState* | Publish the UiState with errorKey code_invalid<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — |
| → Output State | Code entry still displayed with the invalid-code message | Step CODE_ENTRY, errorKey code_invalid | — | — | Signed out, waiting for the one-time code, no session created | — | — |

###### 3.1.2.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_004

#### Sequence: LD_AccountAuth_UC_001_SQ_004 — Reject an incorrect or expired code   (Scenario: LD_AccountAuth_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor · P6=AuthRepository · P7=AppDispatchers · P8=Supabase
Input States: LoginScreen = Code entry displayed; LoginViewModel = Step CODE_ENTRY, not busy; AuthRepository = Signed out, waiting for the one-time code; NetworkMonitor = Online
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | type a wrong or expired code and submit it | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitCode |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.verifyEmailCode(email, code) | String, String → Result<SignInOutcome> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.verifyEmailCode(email, code) | String, String → Result<SignedInUser> | sync |  |  |
| 2.1.2.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.2 | AuthRepository | Supabase | SupabaseAuthApi.verifyEmailOtp(email, code) | String, String → Result<AuthTokens> | sync |  | the code is incorrect or expired: no tokens are returned |
| 2.1.2.2.3 | AuthRepository | AuthRepository | map the refusal to a failed Result with AuthError.InvalidCode, store nothing (internal) | — | self |  | Output: AuthRepository = Signed out, waiting for the one-time code, no session created |
| 2.1.3 | LoginViewModel | LoginViewModel | set errorKey = code_invalid, keep step = CODE_ENTRY and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Code entry still displayed with the invalid-code message; Output: LoginViewModel = Step CODE_ENTRY, errorKey code_invalid |

##### 3.1.2.4.2 Block Sign-In While the Device Is Offline

###### 3.1.2.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_EXCEPTION_002<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_005<br>
**Description:** The user requests sign-in with no network; no request is sent, no session is created and a message says a connection is needed. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor |
| --- | --- | --- | --- | --- |
| Input State | S02 displayed | Step EMAIL_ENTRY, not busy | — | Offline |
| 1. Submit the email address | Capture the action and send the SubmitEmail event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — |
| 2. Check the network | — | Ask to send a one-time code to the typed address<br>*Interface: SignInService.requestEmailCode* | Check the network, then ask the repository to send the code<br>*Interface: SignInService.requestEmailCode* | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* |
| ↳ | — | — | refuse while the device is offline (internal)<br>*Interface: Not needed* | — |
| 3. Refuse without a request | — | — | return a failed Result with AuthError.Offline, no call to AuthRepository, no request to any server (internal)<br>*Interface: Not needed* | — |
| 4. Show the message | — | set errorKey = offline_sign_in, keep the step and clear busy (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Render the message that a network connection is required<br>*Interface: LoginViewModel.uiState* | Publish the UiState with errorKey offline_sign_in<br>*Interface: LoginViewModel.uiState* | — | — |
| → Output State | S02 still displayed with the connection-required message | Step EMAIL_ENTRY, errorKey offline_sign_in | No request sent, signed out | — |

###### 3.1.2.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_005

#### Sequence: LD_AccountAuth_UC_001_SQ_005 — Block sign-in while the device is offline   (Scenario: LD_AccountAuth_UC_001_SC_EXCEPTION_002)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor
Input States: LoginScreen = S02 displayed; LoginViewModel = Step EMAIL_ENTRY, not busy; NetworkMonitor = Offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the typed email address | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitEmail |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.requestEmailCode(email) | String → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false |
| 2.1.2.2 | SignInService | SignInService | refuse while the device is offline (internal) | — | self | alt [offline] |  |
| 2.1.2.2.1 | SignInService | SignInService | return a failed Result with AuthError.Offline, no call to AuthRepository, no request to any server (internal) | — | self |  | Output: SignInService = No request sent, signed out |
| 2.1.2.2.2 | — | — | — | — | — | else [online] | see LD_AccountAuth_UC_001_SC_MAIN_001 |
| 2.1.2.2.3 | — | — | — | — | — | end |  |
| 2.1.3 | LoginViewModel | LoginViewModel | set errorKey = offline_sign_in, keep the step and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = S02 still displayed with the connection-required message; Output: LoginViewModel = Step EMAIL_ENTRY, errorKey offline_sign_in |

##### 3.1.2.4.3 Refuse to Send an Email One-Time Code When the Send Limit Is Reached

###### 3.1.2.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_EXCEPTION_003<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_006<br>
**Description:** The hourly send limit is reached; the request is refused, no session is created and the email entry stays with a try-again-later message. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor | AuthRepository | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Email entry displayed | Step EMAIL_ENTRY, not busy | — | Online | Signed out, no stored session | — | Hourly send limit reached |
| 1. Submit the email address | Capture the action and send the SubmitEmail event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Check the network | — | Ask to send a one-time code to the typed address<br>*Interface: SignInService.requestEmailCode* | Check the network, then ask the repository to send the code<br>*Interface: SignInService.requestEmailCode* | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — |
| 3. Ask Supabase Auth to send the code | — | — | Ask to send the one-time code<br>*Interface: AuthRepository.requestEmailCode* | — | Ask Supabase Auth to send one code<br>*Interface: AuthRepository.requestEmailCode* | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Request one one-time code for the email<br>*Interface: SupabaseAuthApi.sendEmailOtp* | — | Refuse the request because the hourly send limit is reached<br>*Interface: SupabaseAuthApi.sendEmailOtp* |
| ↳ | — | — | — | — | map the refusal to a failed Result with AuthError.SendLimitReached (internal)<br>*Interface: Not needed* | — | — |
| 4. Show the message | — | set errorKey = send_limit, keep step = EMAIL_ENTRY and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the try-again-later message and keep the email entry<br>*Interface: LoginViewModel.uiState* | Publish the UiState with errorKey send_limit<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — |
| → Output State | Email entry displayed, code entry not shown | Step EMAIL_ENTRY, errorKey send_limit | — | — | Signed out, no session created | — | — |

###### 3.1.2.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_006

#### Sequence: LD_AccountAuth_UC_001_SQ_006 — Refuse a code when the send limit is reached   (Scenario: LD_AccountAuth_UC_001_SC_EXCEPTION_003)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor · P6=AuthRepository · P7=AppDispatchers · P8=Supabase
Input States: LoginScreen = Email entry displayed; LoginViewModel = Step EMAIL_ENTRY, not busy; AuthRepository = Signed out, no stored session; NetworkMonitor = Online; Supabase = Hourly send limit reached
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the typed email address | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitEmail |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.requestEmailCode(email) | String → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.requestEmailCode(email) | String → Result<Unit> | sync |  |  |
| 2.1.2.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.2 | AuthRepository | Supabase | SupabaseAuthApi.sendEmailOtp(email) | String → Result<Unit> | sync |  | rate limit of the project; no mail is handed to the SMTP service |
| 2.1.2.2.3 | AuthRepository | AuthRepository | map the refusal to a failed Result with AuthError.SendLimitReached (internal) | — | self |  | Output: AuthRepository = Signed out, no session created |
| 2.1.3 | LoginViewModel | LoginViewModel | set errorKey = send_limit, keep step = EMAIL_ENTRY and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Email entry displayed, code entry not shown; Output: LoginViewModel = Step EMAIL_ENTRY, errorKey send_limit |

##### 3.1.2.4.4 Offer the Other Options When No Google Account Is Available

###### 3.1.2.4.4.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_001_SC_EXCEPTION_004<br>
**Sequence ID:** LD_AccountAuth_UC_001_SQ_007<br>
**Description:** The user taps Google but the device has no Google account; no session is created and S02 keeps the email sign-in and the guest button. Trigger: Touch

| Step | LoginScreen | LoginViewModel | Credential Manager (Google sign-in) |
| --- | --- | --- | --- |
| Input State | S02 displayed with the Google button | Step EMAIL_ENTRY, not busy | No Google account available |
| 1. Tap the Google button | Capture the action and send the SelectGoogle event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — |
| ↳ | — | set busy, clear the error key and create the requestId of this attempt (internal)<br>*Interface: Not needed* | — |
| 2. Ask for the Google identity | Receive the effect and open the picker with the Activity<br>*Interface: LoginViewModel.effects* | Emit LaunchGoogleCredential(requestId)<br>*Interface: LoginViewModel.effects* | — |
| ↳ | Ask the account picker for a Google identity<br>*Interface: CredentialManager.getCredential* | — | Find no Google account and raise NoCredentialException<br>*Interface: CredentialManager.getCredential* |
| ↳ | map the exception to GoogleCredentialFailed(requestId, NO_ACCOUNT) (internal)<br>*Interface: Not needed* | — | — |
| 3. Report the failure | Send the GoogleCredentialFailed event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent<br>*Interface: LoginViewModel.onEvent* | — |
| ↳ | — | set errorKey = no_google, keep the sign-in options and clear busy (internal)<br>*Interface: Not needed* | — |
| 4. Show the message and keep the options | Render the no-Google-account message with the email sign-in and the guest button<br>*Interface: LoginViewModel.uiState* | Publish the UiState with errorKey no_google<br>*Interface: LoginViewModel.uiState* | — |
| → Output State | S02 displayed with the message, email sign-in and the guest button available | Step EMAIL_ENTRY, errorKey no_google | — |

###### 3.1.2.4.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_001_SQ_007

#### Sequence: LD_AccountAuth_UC_001_SQ_007 — Offer the other options when no Google account exists   (Scenario: LD_AccountAuth_UC_001_SC_EXCEPTION_004)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=Credential Manager (Google sign-in)
Input States: LoginScreen = S02 displayed with the Google button; LoginViewModel = Step EMAIL_ENTRY, not busy; Credential Manager (Google sign-in) = No Google account available
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | tap the Google button | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SelectGoogle |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy, clear the error key and create the requestId of this attempt (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; UiEffect LaunchGoogleCredential(requestId) (A-F01-203) |
| 3.1 | LoginScreen | Credential Manager (Google sign-in) | CredentialManager.getCredential(context, request) | Context, GetCredentialRequest → GetCredentialResponse | sync |  | context = the Activity of the Screen; no Google account on the device or no Google Play services; the call ends with an exception |
| 3.2 | LoginScreen | LoginScreen | map the exception to GoogleCredentialFailed(requestId, NO_ACCOUNT) (internal) | — | self |  |  |
| 4 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent GoogleCredentialFailed(requestId, NO_ACCOUNT); no request is sent to Supabase; thread=Main |
| 4.1 | LoginViewModel | LoginViewModel | set errorKey = no_google (AuthError.NoGoogleAccount), keep the sign-in options and clear busy (internal) | — | self |  | Output: AuthRepository none; no session is created |
| 5 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = S02 displayed with the message, email sign-in and the guest button available; Output: LoginViewModel = Step EMAIL_ENTRY, errorKey no_google |

---

### 3.1.3 AccountAuth – Use Downloaded Sessions Offline

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_002<br>
**Description:** The SW shall let a signed-in user or a guest start Live Mode for a downloaded or locally created session with the network turned off, with the teleprompter and the Guardian fully working and without any sign-in prompt or network request.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Run a Downloaded Session in Live Mode Without Network

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_002_SQ_001<br>
**Description:** A signed-in user starts Live Mode for a downloaded session with the network off; LIVE is entered with no request and no sign-in prompt. Trigger: Touch

| Step | LiveEngine | SessionRepository | ConsentStore | AsrEngine | SyncEngine | NetworkMonitor | AuthRepository | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | PRECHECK, downloaded session selected | Downloaded session stored | Consent (a) granted | — | Idle | Offline | Signed in | — |
| 1. Read the downloaded session from Room | Read the downloaded session<br>*Interface: SessionRepository.get* | Return the session record from Room<br>*Interface: SessionRepository.get* | — | — | — | — | — | — |
| 2. Check consent (a) | Read the consent state before starting ASR<br>*Interface: ConsentStore.state* | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — | — |
| 3. Start the ASR engine | start ASR only when micAndSpeech is true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Start the ASR engine<br>*Interface: AsrEngine.start* | — | — | Start recognition<br>*Interface: AsrEngine.start* | — | — | — | — |
| 4. Enter LIVE | enter LIVE; the teleprompter and the Guardian run on the session script and the ASR text, with no sign-in prompt (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 5. Suspend the network work while LIVE | — | — | — | — | Receive true and re-check the run conditions<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — |
| ↳ | — | — | — | — | no run: the device is offline and a session is LIVE, state OFFLINE, no request is sent (internal)<br>*Interface: Not needed* | — | — | — |
| 6. Keep the session without a refresh | — | — | — | — | — | — | Receive true and keep the stored session<br>*Interface: LiveActivityGate.isLive* | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | — | — | — | — | — | no token refresh and no sign-in prompt while LIVE; the session stays signed in (internal)<br>*Interface: Not needed* | — |
| → Output State | LIVE | — | — | — | Suspended, no request sent | — | Signed in, session unchanged | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_002_SQ_001

#### Sequence: LD_AccountAuth_UC_002_SQ_001 — Run a downloaded session in Live Mode without network   (Scenario: LD_AccountAuth_UC_002_SC_MAIN_001)
Participants: P1=User · P2=System · P3=LiveEngine · P4=SessionRepository · P5=ConsentStore · P6=AsrEngine · P7=SyncEngine · P8=NetworkMonitor · P9=AuthRepository · P10=LiveStateHolder
Input States: LiveEngine = PRECHECK, downloaded session selected; SessionRepository = Downloaded session stored; ConsentStore = Consent (a) granted; AuthRepository = Signed in; NetworkMonitor = Offline; SyncEngine = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the downloaded session is stored in Room |
| 2 | User | LiveEngine | start Live Mode for the downloaded session (PRECHECK to LIVE, owned by F10) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | local read, no network request |
| 2.2 | LiveEngine | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | micAndSpeech = true |
| 2.3 | LiveEngine | LiveEngine | start ASR only when micAndSpeech is true (internal) | — | self | alt [micAndSpeech granted] |  |
| 2.3.1 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | on-device recognition, no network |
| 2.3.2 | — | — | — | — | — | else [micAndSpeech not granted] | no ASR start; see LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002 |
| 2.3.3 | — | — | — | — | — | end |  |
| 2.4 | LiveEngine | LiveEngine | enter LIVE; the teleprompter and the Guardian run on the session script and the ASR text, with no sign-in prompt (internal) | — | self |  | Output: LiveEngine = LIVE |
| 3 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish (internal of F10) | — | async |  | thread=Main |
| 3.1 | LiveStateHolder | SyncEngine | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO |
| 3.1.1 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false |
| 3.1.2 | SyncEngine | SyncEngine | no run: the device is offline and a session is LIVE, state OFFLINE, no request is sent (internal) | — | self |  | Output: SyncEngine = Suspended, no request sent |
| 3.2 | LiveStateHolder | AuthRepository | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO |
| 3.2.1 | AuthRepository | AuthRepository | no token refresh and no sign-in prompt while LIVE; the session stays signed in (internal) | — | self |  | Output: AuthRepository = Signed in, session unchanged |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Run a Downloaded Session After the Access Token Expired

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_002_SQ_002<br>
**Description:** The access token expired while the device is offline; Live Mode starts with no request and no sign-in prompt and the stored session is kept. Trigger: Touch

| Step | LiveEngine | SessionRepository | ConsentStore | AsrEngine | AuthRepository | NetworkMonitor | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | PRECHECK, downloaded session selected | — | Consent (a) granted | — | Signed in, access token expired | Offline | — |
| 1. Start Live Mode | Read the downloaded session<br>*Interface: SessionRepository.get* | Return the session record from Room<br>*Interface: SessionRepository.get* | — | — | — | — | — |
| 2. Start ASR and enter LIVE | Read the consent state before starting ASR<br>*Interface: ConsentStore.state* | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — |
| ↳ | Start the ASR engine<br>*Interface: AsrEngine.start* | — | — | Start recognition<br>*Interface: AsrEngine.start* | — | — | — |
| ↳ | enter LIVE without an Auth check: no sign-in prompt, no network request (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Defer the token refresh | — | — | — | — | Receive true and re-check whether a refresh is possible<br>*Interface: LiveActivityGate.isLive* | — | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — |
| ↳ | — | — | — | — | access token expired: the refresh is deferred until the device is online and no session is LIVE; the stored session stays (internal)<br>*Interface: Not needed* | — | — |
| → Output State | LIVE | — | — | — | Signed in, token refresh deferred until the network is available | — | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_002_SQ_002

#### Sequence: LD_AccountAuth_UC_002_SQ_002 — Run a downloaded session after the access token expired   (Scenario: LD_AccountAuth_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=LiveEngine · P4=SessionRepository · P5=ConsentStore · P6=AsrEngine · P7=AuthRepository · P8=NetworkMonitor · P9=LiveStateHolder
Input States: LiveEngine = PRECHECK, downloaded session selected; AuthRepository = Signed in, access token expired; ConsentStore = Consent (a) granted; NetworkMonitor = Offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the downloaded session is stored in Room |
| 2 | User | LiveEngine | start Live Mode for the downloaded session (PRECHECK to LIVE, owned by F10) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | local read, no network request |
| 2.2 | LiveEngine | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | micAndSpeech = true |
| 2.3 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | on-device recognition, no network |
| 2.4 | LiveEngine | LiveEngine | enter LIVE without an Auth check: no sign-in prompt, no network request (internal) | — | self |  | Output: LiveEngine = LIVE |
| 3 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish (internal of F10) | — | async |  | thread=Main |
| 3.1 | LiveStateHolder | AuthRepository | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO |
| 3.1.1 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false |
| 3.1.2 | AuthRepository | AuthRepository | access token expired: the refresh is deferred until the device is online and no session is LIVE; the stored session stays (internal) | — | self |  | Output: AuthRepository = Signed in, token refresh deferred until the network is available |

##### 3.1.3.2.2 Run a Session Created in Guest Mode in Live Mode Without Network

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AccountAuth_UC_002_SQ_003<br>
**Description:** A guest starts Live Mode for a session created in guest mode with the network off; no request is sent and no sign-in prompt is shown. Trigger: Touch

| Step | LiveEngine | SessionRepository | ConsentStore | AsrEngine | SyncEngine | NetworkMonitor | AuthRepository | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | PRECHECK, guest session selected | — | Consent (a) granted by the guest | — | — | Offline | Guest mode, no Auth session | — |
| 1. Start Live Mode | Read the session created in guest mode<br>*Interface: SessionRepository.get* | Return the session record from Room<br>*Interface: SessionRepository.get* | — | — | — | — | — | — |
| 2. Start ASR and enter LIVE | Read the consent state before starting ASR<br>*Interface: ConsentStore.state* | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — | — |
| ↳ | Start the ASR engine<br>*Interface: AsrEngine.start* | — | — | Start recognition<br>*Interface: AsrEngine.start* | — | — | — | — |
| ↳ | enter LIVE: the teleprompter and the Guardian run on local data, no sign-in prompt (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 3. Keep the guest without any request | — | — | — | — | Receive true and re-check the run conditions<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — |
| ↳ | — | — | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — |
| ↳ | — | — | — | — | guest owner: no sync run, no request to any server (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | LIVE | — | — | — | — | — | Guest mode, no Auth session | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_002_SQ_003

#### Sequence: LD_AccountAuth_UC_002_SQ_003 — Run a guest session in Live Mode without network   (Scenario: LD_AccountAuth_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=LiveEngine · P4=SessionRepository · P5=ConsentStore · P6=AsrEngine · P7=SyncEngine · P8=NetworkMonitor · P9=AuthRepository · P10=LiveStateHolder
Input States: LiveEngine = PRECHECK, guest session selected; AuthRepository = Guest mode, no Auth session; ConsentStore = Consent (a) granted by the guest; NetworkMonitor = Offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the session created in guest mode is stored in Room |
| 2 | User | LiveEngine | start Live Mode for the guest session (PRECHECK to LIVE, owned by F10) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LiveEngine | SessionRepository | SessionRepository.get(sessionId) | String → LiveSessionRecord? | sync |  | local read, no network request |
| 2.2 | LiveEngine | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | the guest decision: micAndSpeech = true |
| 2.3 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | on-device recognition, no network |
| 2.4 | LiveEngine | LiveEngine | enter LIVE: the teleprompter and the Guardian run on local data, no sign-in prompt (internal) | — | self |  | Output: LiveEngine = LIVE |
| 3 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish (internal of F10) | — | async |  | thread=Main |
| 3.1 | LiveStateHolder | SyncEngine | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO |
| 3.1.1 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false |
| 3.1.2 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest; Output: AuthRepository = Guest mode, no Auth session |
| 3.1.3 | SyncEngine | SyncEngine | guest owner: no sync run, no request to any server (internal) | — | self |  |  |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 AccountAuth – Delete Account and All Data

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_003<br>
**Description:** The SW shall delete the account and all its data from the device immediately and from the server (no record of the user returned after the deletion operation, residual data removed within 30 days) when the user confirms "Xóa tài khoản" in S12.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Delete the Account and All Data After Confirmation

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_003_SQ_001<br>
**Description:** The user confirms Xóa tài khoản; the server deletes the account first, then the device is wiped and S01 is shown as on a first launch. Trigger: Touch

| Step | AccountSection | AppNavHost | AccountViewModel | DeleteAccountService | NetworkMonitor | AuthRepository | AccountPrefs | LocalDataManager | UserTableDao | SyncEngine | PrivateFileStore | AccountDao | TelemetryQueue | TechLogStore | EntitlementRepository | AppDispatchers | delete-account |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Delete confirmation dialog displayed | — | Signed in, dialog open, not busy | — | Online | Signed in | — | 3 sessions of the account on the device | — | — | — | — | — | — | — | — | — |
| 1. Confirm the deletion | Capture the action and send the ConfirmDeleteAccount event<br>*Interface: AccountViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | set busy and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Check the connection | — | — | Ask to delete the account and all its data<br>*Interface: DeleteAccountService.deleteAccount* | Delete on the server first, then wipe the device<br>*Interface: DeleteAccountService.deleteAccount* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | continue only while the device is online (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Read the owner id before the session goes | — | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Write the durable delete-attempt marker before the request<br>*Interface: AccountPrefs.setDeleteAttempt* | — | — | Store delete_attempt = the owner id in DataStore<br>*Interface: AccountPrefs.setDeleteAttempt* | — | — | — | — | — | — | — | — | — | — |
| 4. Delete the account on the server | — | — | — | Ask to delete the account on the server<br>*Interface: AuthRepository.deleteAccount* | — | Call the delete-account function with the JWT<br>*Interface: AuthRepository.deleteAccount* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Stop the running sync pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — | Bump the owner epoch, cancel the running pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | — | Send the deletion request with the JWT in the Authorization header<br>*Interface: DeleteAccountFunction.invoke* | — | — | — | — | — | — | — | — | — | — | Delete the Auth user and the server rows, then answer deleted = true<br>*Interface: DeleteAccountFunction.invoke* |
| 5. Clear the session on the device | — | — | — | — | — | Delete the stored session<br>*Interface: AccountPrefs.clearSession* | Remove the encrypted session<br>*Interface: AccountPrefs.clearSession* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | publish AuthState.Guest and the owner id guest (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 6. Delete the records of the account on the device | — | — | — | Ask to delete the records of one owner<br>*Interface: LocalDataManager.deleteOwnerData* | — | — | — | Delete every row of that owner and keep the other owners<br>*Interface: LocalDataManager.deleteOwnerData* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Delete the rows of one owner<br>*Interface: UserTableDao.deleteOwnedBy* | Delete the rows of that owner in every synced and local-only table<br>*Interface: UserTableDao.deleteOwnedBy* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Delete the transcript rows<br>*Interface: AccountDao.deleteTranscripts* | — | — | — | Delete the rows of the owner, or all rows when null<br>*Interface: AccountDao.deleteTranscripts* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Delete the users row of the owner<br>*Interface: AccountDao.deleteUser* | — | — | — | Delete the row with the email and the name<br>*Interface: AccountDao.deleteUser* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | Delete the app-private files of the owner<br>*Interface: PrivateFileStore.deleteAll* | — | — | Delete the files of the user-data folder and count them<br>*Interface: PrivateFileStore.deleteAll* | — | — | — | — | — | — |
| 7. Clear the queue, logs, markers and cache | — | — | — | Ask to discard the queued events<br>*Interface: TelemetryQueue.discardAll* | — | — | — | — | — | — | — | — | Delete the queue and the anonymous install id<br>*Interface: TelemetryQueue.discardAll* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Delete all telemetry rows<br>*Interface: AccountDao.clearTelemetry* | Delete every queued event<br>*Interface: AccountDao.clearTelemetry* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Remove the stored id<br>*Interface: AccountPrefs.deleteInstallId* | — | — | — | — | — | Delete the anonymous install id<br>*Interface: AccountPrefs.deleteInstallId* | — | — | — | — |
| ↳ | — | — | — | Ask to clear every log line<br>*Interface: TechLogStore.clear* | — | — | — | — | — | — | — | — | — | Delete all technical log lines<br>*Interface: TechLogStore.clear* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Delete all rows<br>*Interface: AccountDao.clearLogs* | — | Delete every log row<br>*Interface: AccountDao.clearLogs* | — | — | — |
| ↳ | — | — | — | Clear the onboarding marker and the default industries<br>*Interface: AccountPrefs.resetOnboarding* | — | — | Remove both values<br>*Interface: AccountPrefs.resetOnboarding* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Delete the delete-attempt marker<br>*Interface: AccountPrefs.clearDeleteAttempt* | — | — | Delete delete_attempt<br>*Interface: AccountPrefs.clearDeleteAttempt* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Delete the cached Pro entitlement<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | — | — | — | — | — | — | Clear the cache of the account<br>*Interface: EntitlementRepository.clearCache* | — | — |
| 8. Show S01 as on a first launch | — | — | clear busy and build Navigate(route = onboarding) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Navigate to S01<br>*Interface: AccountViewModel.effects* | — | Emit Navigate(onboarding)<br>*Interface: AccountViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | replace the back stack with S01, shown as on a first launch (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | — | — | Navigated to S01, not busy | — | — | Signed out, account deleted | Session and onboarding marker cleared | Records of the account deleted, other owners kept | — | — | — | — | — | — | — | — | Auth user and server rows deleted |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_003_SQ_001

#### Sequence: LD_AccountAuth_UC_003_SQ_001 — Delete the account and all data after confirmation   (Scenario: LD_AccountAuth_UC_003_SC_MAIN_001)
Participants: P1=User · P2=System · P3=AccountSection · P4=AppNavHost · P5=AccountViewModel · P6=DeleteAccountService · P7=NetworkMonitor · P8=AuthRepository · P9=AccountPrefs · P10=LocalDataManager · P11=UserTableDao · P12=SyncEngine · P13=PrivateFileStore · P14=AccountDao · P15=TelemetryQueue · P16=TechLogStore · P17=EntitlementRepository · P18=AppDispatchers · P19=delete-account
Input States: AccountSection = Delete confirmation dialog displayed; AccountViewModel = Signed in, dialog open, not busy; AuthRepository = Signed in; NetworkMonitor = Online; LocalDataManager = 3 sessions of the account on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the delete confirmation dialog is displayed |
| 2 | User | AccountSection | confirm Xóa tài khoản in the delete dialog | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmDeleteAccount |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy and close the dialog (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | DeleteAccountService | DeleteAccountService.deleteAccount() | — → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | DeleteAccountService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | DeleteAccountService | DeleteAccountService | continue only while the device is online (internal) | — | self | alt [online] |  |
| 2.1.2.2.1 | DeleteAccountService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | user id of the account to wipe on the device |
| 2.1.2.2.2 | DeleteAccountService | AccountPrefs | AccountPrefs.setDeleteAttempt(ownerId) | String → Unit | sync |  | durable marker written before the request is sent: if the answer is lost, the next try or the next start finishes the deletion (A-F01-208); Output: AccountPrefs = Delete-attempt marker set |
| 2.1.2.2.3 | DeleteAccountService | AuthRepository | AuthRepository.deleteAccount() | — → Result<Unit> | sync |  |  |
| 2.1.2.2.3.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.3.2 | AuthRepository | delete-account | DeleteAccountFunction.invoke(request) | DeleteAccountRequest → Result<DeleteAccountResponse> | sync |  | confirm = true; answer: deleted true, serverRecordsRemaining 0, residualRemovalDays 30; Output: delete-account = Auth user and server rows deleted |
| 2.1.2.2.3.3 | AuthRepository | AccountPrefs | AccountPrefs.clearSession() | — → Unit | sync |  | the stored session is deleted |
| 2.1.2.2.3.4 | AuthRepository | AuthRepository | publish AuthState.Guest and the owner id guest (internal) | — | self |  | Output: AuthRepository = Signed out, account deleted |
| 2.1.2.2.4 | DeleteAccountService | SyncEngine | SyncEngine.cancelAndJoin() | — → Unit | sync |  | thread=Dispatchers.IO; the backend accepted: the running pass stops before the tables are deleted, so it cannot write the rows back (A-F01-206); Output: SyncEngine = No pass running |
| 2.1.2.2.5 | DeleteAccountService | LocalDataManager | LocalDataManager.deleteOwnerData(ownerId) | String → Result<Int> | sync |  | records of this account only; ownerless records and other accounts stay |
| 2.1.2.2.5.1 | LocalDataManager | UserTableDao | UserTableDao.deleteOwnedBy(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; every table of the TableSpec list: the synced tables, the non-synced tables (personal keywords, reports, violation and mandatory events, milestone results, live runs) and `tech_log` of F10, consent rows included, of the account (A-F01-204, A-F01-205) |
| 2.1.2.2.5.2 | LocalDataManager | AccountDao | AccountDao.deleteTranscripts(ownerId) | String? → Int | sync |  | thread=Dispatchers.IO; transcripts of the account; Output: LocalDataManager = Records of the account deleted, other owners kept |
| 2.1.2.2.5.3 | LocalDataManager | AccountDao | AccountDao.deleteUser(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; the users row with the email of the account (A-F01-205) |
| 2.1.2.2.5.4 | LocalDataManager | PrivateFileStore | PrivateFileStore.deleteAll() | — → Result<Int> | sync |  | thread=Dispatchers.IO; the files of the user-data folder; the Room files stay; Output: PrivateFileStore = App-private files deleted |
| 2.1.2.2.6 | DeleteAccountService | TelemetryQueue | TelemetryQueue.discardAll() | — → Int | sync |  | queued events and the anonymous install id |
| 2.1.2.2.6.1 | TelemetryQueue | AccountDao | AccountDao.clearTelemetry() | — → Int | sync |  | thread=Dispatchers.IO |
| 2.1.2.2.6.2 | TelemetryQueue | AccountPrefs | AccountPrefs.deleteInstallId() | — → Unit | sync |  |  |
| 2.1.2.2.7 | DeleteAccountService | TechLogStore | TechLogStore.clear() | — → Int | sync |  |  |
| 2.1.2.2.7.1 | TechLogStore | AccountDao | AccountDao.clearLogs() | — → Int | sync |  | thread=Dispatchers.IO |
| 2.1.2.2.8 | DeleteAccountService | AccountPrefs | AccountPrefs.resetOnboarding() | — → Unit | sync |  | the onboarding marker and the default industries; Output: AccountPrefs = Session and onboarding marker cleared |
| 2.1.2.2.9 | DeleteAccountService | AccountPrefs | AccountPrefs.clearDeleteAttempt() | — → Unit | sync |  | the wipe is complete, the marker is deleted (A-F01-208); Output: AccountPrefs = Delete-attempt marker cleared |
| 2.1.2.2.10 | DeleteAccountService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | the cached Pro entitlement; the Google Play subscription itself is not cancelled |
| 2.1.2.2.11 | — | — | — | — | — | else [offline] | a failed Result with AuthError.Offline, nothing deleted; see LD_AccountAuth_UC_003_SC_EXCEPTION_001 |
| 2.1.2.2.12 | — | — | — | — | — | end |  |
| 2.1.3 | AccountViewModel | AccountViewModel | clear busy and build Navigate(route = onboarding) (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; the first-launch destination; Output: AccountViewModel = Navigated to S01, not busy |
| 4 | System | AppNavHost | the Navigate effect is handled: navigate to route onboarding (S01) | — | async |  | thread=Main; S01 shows as on a first launch |
| 4.1 | AppNavHost | AppNavHost | replace the back stack with S01, shown as on a first launch (internal) | — | self |  |  |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Cancel the Account Deletion

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_003_SQ_002<br>
**Description:** The user cancels the delete confirmation; the dialog closes, no request is sent and all data stays. Trigger: Touch

| Step | AccountSection | AccountViewModel |
| --- | --- | --- |
| Input State | Delete confirmation dialog displayed | Signed in, dialog open |
| 1. Cancel the deletion | Capture the action and send the CancelDeleteAccount event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* |
| 2. Close the dialog | — | set deleteDialogVisible = false; DeleteAccountService is not called, no request is sent (internal)<br>*Interface: Not needed* |
| 3. Show the Account section | Render the Account section without the dialog<br>*Interface: AccountViewModel.uiState* | Publish the UiState with the dialog closed<br>*Interface: AccountViewModel.uiState* |
| → Output State | Dialog closed, account entries shown | Signed in, dialog closed, account active |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_003_SQ_002

#### Sequence: LD_AccountAuth_UC_003_SQ_002 — Cancel the account deletion   (Scenario: LD_AccountAuth_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel
Input States: AccountSection = Delete confirmation dialog displayed; AccountViewModel = Signed in, dialog open
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the delete confirmation dialog is displayed |
| 2 | User | AccountSection | select Hủy in the delete dialog | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent CancelDeleteAccount |
| 2.1.1 | AccountViewModel | AccountViewModel | set deleteDialogVisible = false; DeleteAccountService is not called, no request is sent (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; Output: AccountSection = Dialog closed, account entries shown; Output: AccountViewModel = Signed in, dialog closed, account active |

#### 3.1.4.3 Edge Scenario

*None defined.*

#### 3.1.4.4 Exception Scenario

##### 3.1.4.4.1 Keep All Data When the Deletion Request Cannot Be Completed

###### 3.1.4.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AccountAuth_UC_003_SQ_003<br>
**Description:** The deletion request fails; nothing is deleted on the device, the user stays signed in and an error message is shown. Trigger: Touch

| Step | AccountSection | AccountViewModel | DeleteAccountService | NetworkMonitor | AuthRepository | AccountPrefs | AppDispatchers | delete-account |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Delete confirmation dialog displayed | Signed in, dialog open | — | Online | Signed in | — | — | Unavailable |
| 1. Confirm the deletion | Capture the action and send the ConfirmDeleteAccount event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | set busy and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Check the connection | — | Ask to delete the account and all its data<br>*Interface: DeleteAccountService.deleteAccount* | Delete on the server first, then wipe the device<br>*Interface: DeleteAccountService.deleteAccount* | — | — | — | — | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| ↳ | — | — | continue only while the device is online (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — |
| ↳ | — | — | Write the durable delete-attempt marker before the request<br>*Interface: AccountPrefs.setDeleteAttempt* | — | — | Store delete_attempt = the owner id in DataStore<br>*Interface: AccountPrefs.setDeleteAttempt* | — | — |
| 3. Request the deletion on the server | — | — | Ask to delete the account on the server<br>*Interface: AuthRepository.deleteAccount* | — | Call the delete-account function with the JWT<br>*Interface: AuthRepository.deleteAccount* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Send the deletion request with the JWT<br>*Interface: DeleteAccountFunction.invoke* | — | — | Fail with a server error and report nothing as deleted<br>*Interface: DeleteAccountFunction.invoke* |
| ↳ | — | — | — | — | Ask whether an earlier delete request was sent<br>*Interface: AccountPrefs.deleteAttempt* | Return the owner id of the marker, or null<br>*Interface: AccountPrefs.deleteAttempt* | — | — |
| ↳ | — | — | — | — | Take the earlier request as accepted (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | — | keep the stored session and return a failed Result (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | return a failed Result and call no other component: nothing is deleted on the device (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Show the error | — | set busy = false and ShowSnackbar(messageKey = delete_failed) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Show the message that the account was not deleted<br>*Interface: AccountViewModel.effects* | Emit ShowSnackbar(delete_failed)<br>*Interface: AccountViewModel.effects* | — | — | — | — | — | — |
| → Output State | Error message shown, user still signed in | Signed in, not busy, account active | — | — | Signed in, session kept | — | — | — |

###### 3.1.4.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_003_SQ_003

#### Sequence: LD_AccountAuth_UC_003_SQ_003 — Keep all data when the deletion cannot be completed   (Scenario: LD_AccountAuth_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=DeleteAccountService · P5=NetworkMonitor · P6=AuthRepository · P7=AccountPrefs · P8=AppDispatchers · P9=delete-account
Input States: AccountSection = Delete confirmation dialog displayed; AccountViewModel = Signed in, dialog open; AuthRepository = Signed in; NetworkMonitor = Online; delete-account = Unavailable
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the delete confirmation dialog is displayed |
| 2 | User | AccountSection | confirm Xóa tài khoản in the delete dialog | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmDeleteAccount |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy and close the dialog (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | DeleteAccountService | DeleteAccountService.deleteAccount() | — → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | DeleteAccountService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | DeleteAccountService | DeleteAccountService | continue only while the device is online (internal) | — | self | alt [online] |  |
| 2.1.2.2.1 | DeleteAccountService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | user id of the account |
| 2.1.2.2.2 | DeleteAccountService | AccountPrefs | AccountPrefs.setDeleteAttempt(ownerId) | String → Unit | sync |  | durable marker written before the request is sent (A-F01-208); Output: AccountPrefs = Delete-attempt marker set |
| 2.1.2.2.3 | DeleteAccountService | AuthRepository | AuthRepository.deleteAccount() | — → Result<Unit> | sync |  |  |
| 2.1.2.2.3.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.3.2 | AuthRepository | delete-account | DeleteAccountFunction.invoke(request) | DeleteAccountRequest → Result<DeleteAccountResponse> | sync |  | error 500 or 503 or a timeout: a failed Result with AuthError.ServerError |
| 2.1.2.2.3.3 | AuthRepository | AccountPrefs | AccountPrefs.deleteAttempt() | — → String? | sync |  | read after a 401 answer: the marker shows whether an earlier request of this owner was sent |
| 2.1.2.2.3.4 | AuthRepository | AuthRepository | a 401 invalid_jwt answer with the marker naming this owner means that the earlier request had deleted the user: clear the session and return success (internal) | — | self | alt [401 invalid_jwt and the marker names this owner] | A-F01-208 |
| 2.1.2.2.3.4.1 | — | — | — | — | — | ref [LD_AccountAuth_UC_003_SQ_001] | Steps 2.1.2.2.4 to 2.1.2.2.10 only: the deletion goes on as in the main scenario (stop the sync pass, delete the data of the account on the device) |
| 2.1.2.2.3.4.2 | — | — | — | — | — | else [any other error: 500, 503 or a timeout] | the session is kept and nothing is deleted; the marker stays so that the user can try again |
| 2.1.2.2.3.4.3 | AuthRepository | AuthRepository | keep the stored session and return a failed Result (internal) | — | self |  | Output: AuthRepository = Signed in, session kept |
| 2.1.2.2.3.4.4 | — | — | — | — | — | end |  |
| 2.1.2.2.4 | DeleteAccountService | DeleteAccountService | on a failed Result return it and call no other component: nothing is deleted on the device (internal) | — | self |  |  |
| 2.1.2.2.5 | — | — | — | — | — | else [offline] | a failed Result with AuthError.Offline, no request, nothing deleted |
| 2.1.2.2.6 | — | — | — | — | — | end |  |
| 2.1.3 | AccountViewModel | AccountViewModel | set busy = false and ShowSnackbar(messageKey = delete_failed) (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = Error message shown, user still signed in; Output: AccountViewModel = Signed in, not busy, account active |

---

### 3.1.5 AccountAuth – Use the App in Guest Mode

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_004<br>
**Description:** The SW shall let the user use the app without an account by choosing "Dùng thử không cần đăng nhập" on S02, shall keep every guest record on the device only, and shall show the sign-in gate when a guest opens a feature that needs an account.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Enter Guest Mode From the Sign-In Screen

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_004_SQ_001<br>
**Description:** The user selects Dùng thử không cần đăng nhập; the guest marker is set with no session and no request, and S03 opens. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | ReturnTargetStore | AuthRepository | AccountPrefs | ConsentStore | SyncEngine |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S02 displayed | Step EMAIL_ENTRY, not busy | — | — | Signed out | Onboarding marker stored, no guest marker | — | — |
| 1. Select the guest button | Capture the action and send the SelectGuest event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Enter guest mode | — | Ask to enter guest mode<br>*Interface: SignInService.enterGuestMode* | Set the guest marker without any session or request<br>*Interface: SignInService.enterGuestMode* | — | — | — | — | — |
| ↳ | — | — | Ask to set guest mode<br>*Interface: AuthRepository.enterGuestMode* | — | Store the guest marker; no session, no request<br>*Interface: AuthRepository.enterGuestMode* | — | — | — |
| 3. Store the guest marker | — | — | — | — | Set or clear the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | Write the guest marker<br>*Interface: AccountPrefs.setGuestChosen* | — | — |
| 4. Publish the guest state | — | — | — | — | publish AuthState.Guest and the owner id guest (internal)<br>*Interface: Not needed* | — | — | — |
| 5. Open S03 | — | clear busy and build Navigate(route = sessions) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Publish the new owner id guest<br>*Interface: AuthRepository.ownerId* | — | Receive the owner guest and switch to its consent rows<br>*Interface: AuthRepository.ownerId* | — |
| ↳ | — | — | — | — | — | — | switch the consent state to the rows of the owner guest (internal) (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | — | — | Publish the new owner id guest<br>*Interface: AuthRepository.ownerId* | — | — | Receive the owner guest and stop the sync runs<br>*Interface: AuthRepository.ownerId* |
| ↳ | — | — | — | — | — | — | — | guest owner: no sync run, no request to any server (internal) (internal)<br>*Interface: Not needed* |
| ↳ | Navigate to S03<br>*Interface: LoginViewModel.effects* | Emit Navigate(sessions)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — |
| ↳ | — | Ask to forget the target<br>*Interface: ReturnTargetStore.clear* | — | Forget the kept target<br>*Interface: ReturnTargetStore.clear* | — | — | — | — |
| → Output State | S03 displayed | — | — | — | Guest mode, plan Free, no Auth session | Guest marker stored | Consent rows of the owner guest | No run for the guest |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_004_SQ_001

#### Sequence: LD_AccountAuth_UC_004_SQ_001 — Enter guest mode from the sign-in screen   (Scenario: LD_AccountAuth_UC_004_SC_MAIN_001)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=ReturnTargetStore · P6=AuthRepository · P7=AccountPrefs · P8=ConsentStore · P9=SyncEngine
Input States: LoginScreen = S02 displayed; LoginViewModel = Step EMAIL_ENTRY, not busy; AuthRepository = Signed out; AccountPrefs = Onboarding marker stored, no guest marker
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | select the button Dùng thử không cần đăng nhập | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SelectGuest |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.enterGuestMode() | — → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | SignInService | AuthRepository | AuthRepository.enterGuestMode() | — → Result<Unit> | sync |  |  |
| 2.1.2.1.1 | AuthRepository | AccountPrefs | AccountPrefs.setGuestChosen(chosen) | Boolean → Unit | sync |  | chosen = true; no Auth session is created and no request is sent; Output: AccountPrefs = Guest marker stored |
| 2.1.2.1.2 | AuthRepository | AuthRepository | publish AuthState.Guest and the owner id guest (internal) | — | self |  | Output: AuthRepository = Guest mode, plan Free, no Auth session |
| 2.1.3 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.clear() | — → Unit | sync |  | the guest enters S03 and not a screen of a gate: a target kept by an earlier attempt is forgotten (A-F01-201) |
| 2.1.4 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = sessions) (internal) | — | self |  |  |
| 3 | AuthRepository | ConsentStore | AuthRepository.ownerId() | — → String | async |  | thread=Dispatchers.IO; collector registered by INIT |
| 3.1 | ConsentStore | ConsentStore | switch the consent state to the rows of the owner guest (internal) (internal) | — | self |  | Output: ConsentStore = Consent rows of the owner guest |
| 4 | AuthRepository | SyncEngine | AuthRepository.ownerId() | — → String | async |  | thread=Dispatchers.IO; collector registered by INIT |
| 4.1 | SyncEngine | SyncEngine | guest owner: no sync run, no request to any server (internal) (internal) | — | self |  | Output: SyncEngine = No run for the guest |
| 5 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; S03 lists only the records without an owner; Output: LoginScreen = S03 displayed, no return target kept |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Show the Sign-In Gate When a Guest Opens a Feature That Needs an Account

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_004_SQ_002<br>
**Description:** A guest opens the AI script feature; the sign-in gate appears over the screen and the feature is not called. Trigger: Touch

| Step | AiGenScreen | SignInGateDialog | AiGenViewModel | SignInGateViewModel | AuthRepository |
| --- | --- | --- | --- | --- | --- |
| Input State | S06 displayed for a guest | — | — | — | Guest mode, no Auth session |
| 1. Read the authentication state | — | — | Read the authentication state before calling the feature<br>*Interface: AuthRepository.authState* | — | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* |
| 2. Request the gate instead of the call | — | — | guest: request the sign-in gate and make no generate-script call (internal)<br>*Interface: Not needed* | — | — |
| 3. Host the gate | Host the gate above its own content with the route script_ai and leave the feature uncalled<br>*Interface: SignInGateDialog.host* | Receive the host call and compose the gate over the screen<br>*Interface: SignInGateDialog.host* | — | — | — |
| ↳ | — | Collect the one-shot effects of the gate<br>*Interface: SignInGateViewModel.effects* | — | Provide the effect stream<br>*Interface: SignInGateViewModel.effects* | — |
| ↳ | — | render gate_message with the buttons gate_sign_in and gate_later over the screen of the feature (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | — | Gate displayed over S06, buttons Đăng nhập and Để sau | Guest, feature not called | — | Guest mode, no Auth session |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_004_SQ_002

#### Sequence: LD_AccountAuth_UC_004_SQ_002 — Show the sign-in gate for a guest   (Scenario: LD_AccountAuth_UC_004_SC_ALTERNATE_001)
Participants: P1=User · P2=AiGenScreen · P3=SignInGateDialog · P4=AiGenViewModel · P5=SignInGateViewModel · P6=AuthRepository
Input States: AiGenScreen = S06 displayed for a guest; AuthRepository = Guest mode, no Auth session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S06 is open for a guest and the collectors of the initialization sequence are registered |
| 2 | User | AiGenViewModel | select the AI script generation entry (the UiEvent of S06 reaches AiGenViewModel, F03) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AiGenViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.Guest; Output: AuthRepository = Guest mode, no Auth session |
| 2.2 | AiGenViewModel | AiGenViewModel | guest: request the sign-in gate and make no generate-script call (internal) | — | self |  | Output: AiGenViewModel = Guest, feature not called |
| 3 | AiGenScreen | SignInGateDialog | SignInGateDialog.host(returnTarget, callback) | NavTarget, GateCallback → Unit | sync |  | thread=Main; returnTarget = NavTarget("script_ai", sessionId) (a plan screen passes NavTarget("plan", null)); the gate is composed above the content of S06 and the feature is left uncalled while it shows (A-SP-33) |
| 3.1 | SignInGateDialog | SignInGateViewModel | SignInGateViewModel.effects() | — → Flow<SignInGateUiEffect> | sync |  | collector registered (architectural subscription) |
| 3.2 | SignInGateDialog | SignInGateDialog | render gate_message with the buttons gate_sign_in and gate_later over the screen of the feature (internal) | — | self |  | Output: SignInGateDialog = Gate displayed over S06, buttons Đăng nhập and Để sau |

##### 3.1.5.2.2 Dismiss the Sign-In Gate With "Để sau"

###### 3.1.5.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_004_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AccountAuth_UC_004_SQ_003<br>
**Description:** The guest selects Để sau; the gate closes, the guest stays on the screen and the feature is not called. Trigger: Touch

| Step | SignInGateDialog | AiGenScreen | SignInGateViewModel |
| --- | --- | --- | --- |
| Input State | Gate displayed over S06 | S06 displayed behind the gate | Gate open |
| 1. Select Để sau | Capture the tap and send the SelectLater event<br>*Interface: SignInGateViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: SignInGateViewModel.onEvent* |
| 2. Close the gate | — | — | emit Dismiss and call nothing: neither the feature nor any service (internal)<br>*Interface: Not needed* |
| 3. Close the gate on screen | Close the gate<br>*Interface: SignInGateViewModel.effects* | — | Emit Dismiss<br>*Interface: SignInGateViewModel.effects* |
| ↳ | Tell the hosting screen that the gate was closed<br>*Interface: GateCallback.onDismiss* | Receive the callback and keep S06 as it was<br>*Interface: GateCallback.onDismiss* | — |
| 4. Stay on the screen of the feature | — | the gate leaves the composition: S06 stays as it was and the feature is not called (internal)<br>*Interface: Not needed* | — |
| → Output State | Gate closed | S06 displayed, feature not called | Gate closed, nothing called |

###### 3.1.5.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_004_SQ_003

#### Sequence: LD_AccountAuth_UC_004_SQ_003 — Dismiss the sign-in gate with Để sau   (Scenario: LD_AccountAuth_UC_004_SC_ALTERNATE_002)
Participants: P1=User · P2=SignInGateDialog · P3=AiGenScreen · P4=SignInGateViewModel
Input States: SignInGateDialog = Gate displayed over S06; SignInGateViewModel = Gate open; AiGenScreen = S06 displayed behind the gate
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the gate is displayed over S06 for a guest |
| 2 | User | SignInGateDialog | select the button Để sau | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SignInGateDialog | SignInGateViewModel | SignInGateViewModel.onEvent(event) | SignInGateUiEvent → Unit | sync |  | UiEvent SelectLater |
| 2.1.1 | SignInGateViewModel | SignInGateViewModel | emit Dismiss and call nothing: neither the feature nor any service (internal) | — | self |  |  |
| 3 | SignInGateViewModel | SignInGateDialog | SignInGateViewModel.effects() | — → SignInGateUiEffect | async |  | thread=Main; the feature behind the gate is not called; Output: SignInGateDialog = Gate closed; Output: SignInGateViewModel = Gate closed, nothing called |
| 4 | SignInGateDialog | AiGenScreen | GateCallback.onDismiss() | — → Unit | async |  | thread=Main; the hosting screen learns that the gate was closed with Để sau; the user stays a guest (A-F01-201) |
| 4.1 | AiGenScreen | AiGenScreen | the gate leaves the composition: S06 stays as it was and the feature is not called (internal) | — | self |  | Output: AiGenScreen = S06 displayed, feature not called |

##### 3.1.5.2.3 Go to Sign-In From the Gate and Remember the Screen to Return To

###### 3.1.5.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_004_SC_ALTERNATE_003<br>
**Sequence ID:** LD_AccountAuth_UC_004_SQ_004<br>
**Description:** The guest selects Đăng nhập on the gate; the screen to return to is kept in memory and S02 opens with no Auth session created. Trigger: Touch

| Step | SignInGateDialog | AppNavHost | SignInGateViewModel | ReturnTargetStore |
| --- | --- | --- | --- | --- |
| Input State | Gate displayed over S06 | — | Gate open | No return target kept |
| 1. Select Đăng nhập | Capture the action and send the SelectSignIn event<br>*Interface: SignInGateViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: SignInGateViewModel.onEvent* | — |
| 2. Keep the target to return to | — | — | Hand over the target to return to after sign-in<br>*Interface: ReturnTargetStore.remember* | Keep the target in memory, not persisted<br>*Interface: ReturnTargetStore.remember* |
| ↳ | — | — | build Navigate(route = login) (internal)<br>*Interface: Not needed* | — |
| 3. Open S02 | Navigate to S02<br>*Interface: SignInGateViewModel.effects* | — | Emit Navigate(login)<br>*Interface: SignInGateViewModel.effects* | — |
| ↳ | — | navigate to route login and show S02 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | S02 displayed | — | Navigation requested | Target script_ai kept in memory |

###### 3.1.5.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_004_SQ_004

#### Sequence: LD_AccountAuth_UC_004_SQ_004 — Go to sign-in from the gate and remember the screen   (Scenario: LD_AccountAuth_UC_004_SC_ALTERNATE_003)
Participants: P1=User · P2=System · P3=SignInGateDialog · P4=AppNavHost · P5=SignInGateViewModel · P6=ReturnTargetStore
Input States: SignInGateDialog = Gate displayed over S06; SignInGateViewModel = Gate open; ReturnTargetStore = No return target kept
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the gate is displayed over S06 for a guest |
| 2 | User | SignInGateDialog | select the button Đăng nhập | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SignInGateDialog | SignInGateViewModel | SignInGateViewModel.onEvent(event) | SignInGateUiEvent → Unit | sync |  | UiEvent SelectSignIn(returnTarget = NavTarget("script_ai", sessionId)) |
| 2.1.1 | SignInGateViewModel | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("script_ai", sessionId) kept in memory only, not persisted (A-F01-201); Output: ReturnTargetStore = Target script_ai kept in memory |
| 2.1.2 | SignInGateViewModel | SignInGateViewModel | build Navigate(route = login) (internal) | — | self |  |  |
| 3 | SignInGateViewModel | SignInGateDialog | SignInGateViewModel.effects() | — → SignInGateUiEffect | async |  | thread=Main; no Auth session is created before a sign-in succeeds; Output: SignInGateDialog = S02 displayed; Output: SignInGateViewModel = Navigation requested |
| 4 | System | AppNavHost | the Navigate effect is handled: navigate to route login (S02) | — | async |  | thread=Main |
| 4.1 | AppNavHost | AppNavHost | navigate to route login and show S02 (internal) | — | self |  |  |

#### 3.1.5.3 Edge Scenario

*None defined.*

#### 3.1.5.4 Exception Scenario

*None defined.*

---

### 3.1.6 AccountAuth – Merge Local Data Into the Account After Sign-In

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_005<br>
**Description:** The SW shall ask a guest who signs in whether to add the records without an owner on the device to the account and, if the user agrees, shall move those records to the account without overwriting any record the account already holds.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Move the Records Without an Owner to the Account

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_001<br>
**Description:** The user selects Thêm; every ownerless record is moved to the account in one transaction and marked pending upload. Trigger: Touch

| Step | MergeDialogHost | MergeDialogViewModel | MergeService | AuthRepository | LocalDataManager | UserTableDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Merge dialog displayed | visible, 4 records, not busy | — | — | 4 ownerless records, the account holds its own records | Owner guest on 4 rows | — | — |
| 1. Select Thêm | Capture the action and send the SelectAdd event<br>*Interface: MergeDialogViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MergeDialogViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | set busy; the dialog stays open while the move runs (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the owner of the account | — | Ask to move the ownerless records to the account<br>*Interface: MergeService.merge* | Move the records in one transaction and request a sync<br>*Interface: MergeService.merge* | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| 3. Move the records in one transaction | — | — | Ask to move the ownerless records to the account<br>*Interface: LocalDataManager.reassignOwnerless* | — | Reassign every ownerless row in one transaction<br>*Interface: LocalDataManager.reassignOwnerless* | — | — | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | Reassign the ownerless rows to the account<br>*Interface: UserTableDao.reassignOwnerless* | Update owner, updated_at and dirty in every synced table except consent_records; the local-only tables change owner only<br>*Interface: UserTableDao.reassignOwnerless* | — | — |
| 4. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — |
| ↳ | — | — | clear the pending prompt and return MergeSummary(movedCount) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 5. Close the dialog | — | Receive null and hide the dialog<br>*Interface: MergeService.prompt* | Publish null: no prompt is pending<br>*Interface: MergeService.prompt* | — | — | — | — | — |
| ↳ | — | set visible = false (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Close the dialog; the destination screen lists the moved records<br>*Interface: MergeDialogViewModel.uiState* | Publish the UiState with visible false<br>*Interface: MergeDialogViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Dialog closed, destination screen lists the moved records | visible false, not busy | Prompt cleared | — | — | Moved rows owned by the account, dirty = true, records of the account unchanged | — | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_001

#### Sequence: LD_AccountAuth_UC_005_SQ_001 — Move the ownerless records to the account   (Scenario: LD_AccountAuth_UC_005_SC_MAIN_001)
Participants: P1=User · P2=MergeDialogHost · P3=MergeDialogViewModel · P4=MergeService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=SyncEngine · P9=TimeSource
Input States: MergeDialogHost = Merge dialog displayed; MergeDialogViewModel = visible, 4 records, not busy; LocalDataManager = 4 ownerless records, the account holds its own records; UserTableDao = Owner guest on 4 rows
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the merge dialog is displayed over the destination screen |
| 2 | User | MergeDialogHost | select the button Thêm | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.onEvent(event) | MergeUiEvent → Unit | sync |  | UiEvent SelectAdd |
| 2.1.1 | MergeDialogViewModel | MergeDialogViewModel | set busy; the dialog stays open while the move runs (internal) | — | self |  |  |
| 2.1.2 | MergeDialogViewModel | MergeService | MergeService.merge() | — → Result<MergeSummary> | sync |  | main-safe |
| 2.1.2.1 | MergeService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the signed-in account |
| 2.1.2.2 | MergeService | LocalDataManager | LocalDataManager.reassignOwnerless(toOwnerId) | String → Result<Int> | sync |  |  |
| 2.1.2.2.1 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at for every moved row |
| 2.1.2.2.2 | LocalDataManager | UserTableDao | UserTableDao.reassignOwnerless(toOwnerId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; one Room transaction, all or nothing: owner = account, updated_at = now, dirty = true; a duplicate stays a separate row; transcripts and the consent rows stay with the guest owner and stay hidden (A-F01-209); the rows of the local-only tables (events and report snapshots of the moved sessions) change owner only, with updated_at and dirty untouched; Output: UserTableDao = Moved rows owned by the account, dirty = true, records of the account unchanged |
| 2.1.2.3 | MergeService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; the moved rows are pending upload; no run when offline or LIVE |
| 2.1.2.4 | MergeService | MergeService | clear the pending prompt and return MergeSummary(movedCount) (internal) | — | self |  |  |
| 2.1.3 | MergeDialogViewModel | MergeDialogViewModel | clear busy (internal) | — | self |  |  |
| 3 | MergeService | MergeDialogViewModel | MergeService.prompt() | — → MergePrompt? | async |  | thread=Main; Output: MergeService = Prompt cleared |
| 3.1 | MergeDialogViewModel | MergeDialogViewModel | set visible = false (internal) | — | self |  |  |
| 3.2 | MergeDialogViewModel | MergeDialogHost | MergeDialogViewModel.uiState() | — → MergeUiState | async |  | thread=Main; Output: MergeDialogHost = Dialog closed, destination screen lists the moved records; Output: MergeDialogViewModel = visible false, not busy |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Offer to Add the Data on the Device to the Account After Sign-In

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_002<br>
**Description:** After a successful sign-in the device holds ownerless records; the merge dialog opens over the destination screen and nothing is changed yet. Trigger: System

| Step | MergeDialogHost | LoginViewModel | MergeDialogViewModel | MergeService | AuthRepository | LocalDataManager | UserTableDao |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | No dialog shown | Signed in, consent decision known, destination chosen | No prompt pending | — | — | 4 ownerless records on the device | — |
| 1. Arm the prompt after the sign-in | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | — | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — |
| 2. Count the records without an owner | — | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | — | — | Ask how many ownerless records the device holds<br>*Interface: LocalDataManager.countOwnerless* | — | Count the rows whose owner is the guest owner<br>*Interface: LocalDataManager.countOwnerless* | — |
| ↳ | — | — | — | — | — | Count the ownerless rows<br>*Interface: UserTableDao.countOwnerless* | Count the rows of the guest owner in every synced table<br>*Interface: UserTableDao.countOwnerless* |
| 3. Publish the prompt | — | — | — | records exist: publish the prompt (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | publish MergePrompt(recordCount = 4) and change no record (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Show the dialog over the destination screen | — | — | Receive the pending prompt<br>*Interface: MergeService.prompt* | Publish MergePrompt(recordCount = 4)<br>*Interface: MergeService.prompt* | — | — | — |
| ↳ | — | — | build MergeUiState(visible = true, recordCount = 4, busy = false) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render merge_title with the buttons merge_add and merge_skip over the destination screen<br>*Interface: MergeDialogViewModel.uiState* | — | Publish the UiState with visible true<br>*Interface: MergeDialogViewModel.uiState* | — | — | — | — |
| → Output State | Dialog Thêm dữ liệu trên máy vào tài khoản này? shown over the destination screen | — | — | Prompt published: 4 records | — | — | No row changed |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_002

#### Sequence: LD_AccountAuth_UC_005_SQ_002 — Offer to add the data on the device after sign-in   (Scenario: LD_AccountAuth_UC_005_SC_ALTERNATE_001)
Participants: P1=System · P2=MergeDialogHost · P3=LoginViewModel · P4=MergeDialogViewModel · P5=MergeService · P6=AuthRepository · P7=LocalDataManager · P8=UserTableDao
Input States: LoginViewModel = Signed in, consent decision known, destination chosen; LocalDataManager = 4 ownerless records on the device; MergeDialogViewModel = No prompt pending; MergeDialogHost = No dialog shown
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered, MergeDialogHost is placed at the root |
| 2 | System | LoginViewModel | the sign-in ended with the consent decision known (see LD_ConsentPrivacy_UC_001) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe |
| 2.1.1 | MergeService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the signed-in account |
| 2.1.2 | MergeService | LocalDataManager | LocalDataManager.countOwnerless() | — → Int | sync |  |  |
| 2.1.2.1 | LocalDataManager | UserTableDao | UserTableDao.countOwnerless() | — → Int | sync |  | thread=Dispatchers.IO; rows with owner guest in every synced table except consent_records (A-F01-209): 4; Output: UserTableDao = No row changed |
| 2.1.3 | MergeService | MergeService | records exist: publish the prompt (internal) | — | self | alt [count > 0] |  |
| 2.1.3.1 | MergeService | MergeService | publish MergePrompt(recordCount = 4) and change no record (internal) | — | self |  |  |
| 2.1.3.2 | — | — | — | — | — | else [count = 0] | no prompt; see LD_AccountAuth_UC_005_SC_ALTERNATE_003 |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 3 | MergeService | MergeDialogViewModel | MergeService.prompt() | — → MergePrompt? | async |  | thread=Main; Output: MergeService = Prompt published: 4 records |
| 3.1 | MergeDialogViewModel | MergeDialogViewModel | build MergeUiState(visible = true, recordCount = 4, busy = false) (internal) | — | self |  |  |
| 3.2 | MergeDialogViewModel | MergeDialogHost | MergeDialogViewModel.uiState() | — → MergeUiState | async |  | thread=Main; no record is changed and no request is sent before the user answers; Output: MergeDialogHost = Dialog Thêm dữ liệu trên máy vào tài khoản này? shown over the destination screen |

##### 3.1.6.2.2 Keep the Records Without an Owner When the User Selects "Không thêm"

###### 3.1.6.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_003<br>
**Description:** The user selects Không thêm; no record is changed, nothing is marked for upload and the dialog closes. Trigger: Touch

| Step | MergeDialogHost | MergeDialogViewModel | MergeService |
| --- | --- | --- | --- |
| Input State | Merge dialog displayed | visible, 4 records, not busy | — |
| 1. Select Không thêm | Capture the action and send the SelectSkip event<br>*Interface: MergeDialogViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MergeDialogViewModel.onEvent* | — |
| 2. Keep the records | — | Ask to keep the records without an owner<br>*Interface: MergeService.decline* | Close the prompt and change no record<br>*Interface: MergeService.decline* |
| ↳ | — | — | clear the pending prompt: no owner, no dirty flag and no request changes (internal)<br>*Interface: Not needed* |
| 3. Close the dialog | — | Receive null and hide the dialog<br>*Interface: MergeService.prompt* | Publish null: no prompt is pending<br>*Interface: MergeService.prompt* |
| ↳ | — | set visible = false (internal)<br>*Interface: Not needed* | — |
| ↳ | Close the dialog; the destination screen shows only the records of the account<br>*Interface: MergeDialogViewModel.uiState* | Publish the UiState with visible false<br>*Interface: MergeDialogViewModel.uiState* | — |
| → Output State | Dialog closed, only the records of the account listed | visible false | Prompt cleared, ownerless rows unchanged |

###### 3.1.6.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_003

#### Sequence: LD_AccountAuth_UC_005_SQ_003 — Keep the records without an owner   (Scenario: LD_AccountAuth_UC_005_SC_ALTERNATE_002)
Participants: P1=User · P2=MergeDialogHost · P3=MergeDialogViewModel · P4=MergeService
Input States: MergeDialogHost = Merge dialog displayed; MergeDialogViewModel = visible, 4 records, not busy
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the merge dialog is displayed over the destination screen |
| 2 | User | MergeDialogHost | select the button Không thêm | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.onEvent(event) | MergeUiEvent → Unit | sync |  | UiEvent SelectSkip |
| 2.1.1 | MergeDialogViewModel | MergeService | MergeService.decline() | — → Unit | sync |  |  |
| 2.1.1.1 | MergeService | MergeService | clear the pending prompt: no owner, no dirty flag and no request changes (internal) | — | self |  |  |
| 3 | MergeService | MergeDialogViewModel | MergeService.prompt() | — → MergePrompt? | async |  | thread=Main; Output: MergeService = Prompt cleared, ownerless rows unchanged |
| 3.1 | MergeDialogViewModel | MergeDialogViewModel | set visible = false (internal) | — | self |  |  |
| 3.2 | MergeDialogViewModel | MergeDialogHost | MergeDialogViewModel.uiState() | — → MergeUiState | async |  | thread=Main; Output: MergeDialogHost = Dialog closed, only the records of the account listed; Output: MergeDialogViewModel = visible false |

##### 3.1.6.2.3 Show No Merge Dialog When the Device Holds No Records Without an Owner

###### 3.1.6.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_ALTERNATE_003<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_004<br>
**Description:** After sign-in the device holds no ownerless record; no prompt is published and the destination screen stays as it is. Trigger: System

| Step | LoginScreen | LoginViewModel | MergeService | AuthRepository | LocalDataManager | UserTableDao |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Signed in, destination chosen | — | — | No ownerless record on the device | — |
| 1. Arm the prompt after the sign-in | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — |
| 2. Count the records without an owner | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | — | Ask how many ownerless records the device holds<br>*Interface: LocalDataManager.countOwnerless* | — | Count the rows whose owner is the guest owner<br>*Interface: LocalDataManager.countOwnerless* | — |
| ↳ | — | — | — | — | Count the ownerless rows<br>*Interface: UserTableDao.countOwnerless* | Count the rows of the guest owner in every synced table<br>*Interface: UserTableDao.countOwnerless* |
| 3. Publish no prompt | — | — | no record exists: publish no prompt (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | keep the prompt null: MergeDialogViewModel is not notified (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Show the destination screen | — | build Navigate(route = sessions) with no extra step (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Navigate to the destination screen<br>*Interface: LoginViewModel.effects* | Emit Navigate(sessions)<br>*Interface: LoginViewModel.effects* | — | — | — | — |
| → Output State | Destination screen displayed with no merge dialog | — | No prompt | — | — | No row changed |

###### 3.1.6.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_004

#### Sequence: LD_AccountAuth_UC_005_SQ_004 — Show no merge dialog when no ownerless record exists   (Scenario: LD_AccountAuth_UC_005_SC_ALTERNATE_003)
Participants: P1=System · P2=LoginScreen · P3=LoginViewModel · P4=MergeService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao
Input States: LoginViewModel = Signed in, destination chosen; LocalDataManager = No ownerless record on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered, MergeDialogHost is placed at the root |
| 2 | System | LoginViewModel | the sign-in ended with the consent decision known (see LD_ConsentPrivacy_UC_001) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe |
| 2.1.1 | MergeService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the signed-in account |
| 2.1.2 | MergeService | LocalDataManager | LocalDataManager.countOwnerless() | — → Int | sync |  |  |
| 2.1.2.1 | LocalDataManager | UserTableDao | UserTableDao.countOwnerless() | — → Int | sync |  | thread=Dispatchers.IO; rows with owner guest in every synced table except consent_records (A-F01-209): 0; Output: UserTableDao = No row changed |
| 2.1.3 | MergeService | MergeService | no record exists: publish no prompt (internal) | — | self | alt [count = 0] |  |
| 2.1.3.1 | MergeService | MergeService | keep the prompt null: MergeDialogViewModel is not notified (internal) | — | self |  | Output: MergeService = No prompt |
| 2.1.3.2 | — | — | — | — | — | else [count > 0] | the prompt is published; see LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 2.2 | LoginViewModel | LoginViewModel | build Navigate(route = sessions) with no extra step (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; no merge dialog is displayed; Output: LoginScreen = Destination screen displayed with no merge dialog |

##### 3.1.6.2.4 Show Only the Records of the Signed-In Account on a Shared Device

###### 3.1.6.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_ALTERNATE_004<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_005<br>
**Description:** Account B is signed in on a device that holds records of account A and ownerless records; S03 lists only the rows of account B. Trigger: Touch

| Step | SessionRepository | AuthRepository |
| --- | --- | --- |
| Input State | Rows of account A, account B and the owner guest on the device | Signed in as account B |
| 1. Read the owner of the list | Read the owner id that filters every query<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* |
| 2. Filter the rows by owner | list only the sessions with owner_id = account B (internal)<br>*Interface: Not needed* | — |
| 3. Leave the other rows unchanged | rows of account A and rows of the owner guest are not listed and stay unchanged on the device (internal)<br>*Interface: Not needed* | — |
| → Output State | Only the sessions of account B listed, other rows unchanged | Signed in as account B |

###### 3.1.6.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_005

#### Sequence: LD_AccountAuth_UC_005_SQ_005 — Show only the records of the signed-in account on a shared device   (Scenario: LD_AccountAuth_UC_005_SC_ALTERNATE_004)
Participants: P1=User · P2=SessionRepository · P3=AuthRepository
Input States: SessionRepository = Rows of account A, account B and the owner guest on the device; AuthRepository = Signed in as account B
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; account B is signed in and the collectors are registered |
| 2 | User | SessionRepository | open S03, the session list of F02 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value: id of account B; Output: AuthRepository = Signed in as account B |
| 2.2 | SessionRepository | SessionRepository | list only the sessions with owner_id = account B (internal) | — | self |  |  |
| 2.3 | SessionRepository | SessionRepository | rows of account A and rows of the owner guest are not listed and stay unchanged on the device (internal) | — | self |  | Output: SessionRepository = Only the sessions of account B listed, other rows unchanged |

#### 3.1.6.3 Edge Scenario

##### 3.1.6.3.1 Keep All Records When the Merge Exceeds the Free Limit of Saved Scripts

###### 3.1.6.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_EDGE_001<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_006<br>
**Description:** The merge adds 3 scripts to the 2 of a Free account; all 5 are kept, the limit is not applied to the move. Trigger: Touch

| Step | MergeDialogHost | MergeDialogViewModel | MergeService | AuthRepository | LocalDataManager | UserTableDao | SyncEngine | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Merge dialog displayed | — | — | — | Plan Free, 2 saved scripts of the account, 3 scripts without an owner | Owner guest on 3 scripts | — | — |
| 1. Select Thêm | Capture the action and send the SelectAdd event<br>*Interface: MergeDialogViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MergeDialogViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | set busy; the dialog stays open while the move runs (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Ask to move the ownerless records to the account<br>*Interface: MergeService.merge* | Move the records in one transaction and request a sync<br>*Interface: MergeService.merge* | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| 2. Move all records without a limit check | — | — | Ask to move the ownerless records to the account<br>*Interface: LocalDataManager.reassignOwnerless* | — | Reassign every ownerless row in one transaction<br>*Interface: LocalDataManager.reassignOwnerless* | — | — | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | Reassign the ownerless rows to the account<br>*Interface: UserTableDao.reassignOwnerless* | Update owner, updated_at and dirty in every synced table except consent_records; the local-only tables change owner only<br>*Interface: UserTableDao.reassignOwnerless* | — | — |
| 3. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — |
| ↳ | — | — | clear the pending prompt and return MergeSummary(movedCount) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Close the dialog | — | Receive null and hide the dialog<br>*Interface: MergeService.prompt* | Publish null: no prompt is pending<br>*Interface: MergeService.prompt* | — | — | — | — | — |
| ↳ | — | set visible = false (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Close the dialog; the destination screen lists all 5 scripts<br>*Interface: MergeDialogViewModel.uiState* | Publish the UiState with visible false<br>*Interface: MergeDialogViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Dialog closed | — | Prompt cleared, no script refused | — | — | 5 saved scripts owned by the account | — | — |

###### 3.1.6.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_006

#### Sequence: LD_AccountAuth_UC_005_SQ_006 — Keep all records when the merge exceeds the Free limit   (Scenario: LD_AccountAuth_UC_005_SC_EDGE_001)
Participants: P1=User · P2=MergeDialogHost · P3=MergeDialogViewModel · P4=MergeService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=SyncEngine · P9=TimeSource
Input States: MergeDialogHost = Merge dialog displayed; LocalDataManager = Plan Free, 2 saved scripts of the account, 3 scripts without an owner; UserTableDao = Owner guest on 3 scripts
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the merge dialog is displayed over the destination screen |
| 2 | User | MergeDialogHost | select the button Thêm | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.onEvent(event) | MergeUiEvent → Unit | sync |  | UiEvent SelectAdd |
| 2.1.1 | MergeDialogViewModel | MergeDialogViewModel | set busy; the dialog stays open while the move runs (internal) | — | self |  |  |
| 2.1.2 | MergeDialogViewModel | MergeService | MergeService.merge() | — → Result<MergeSummary> | sync |  | main-safe |
| 2.1.2.1 | MergeService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the Free account |
| 2.1.2.2 | MergeService | LocalDataManager | LocalDataManager.reassignOwnerless(toOwnerId) | String → Result<Int> | sync |  |  |
| 2.1.2.2.1 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at for every moved row |
| 2.1.2.2.2 | LocalDataManager | UserTableDao | UserTableDao.reassignOwnerless(toOwnerId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; all 3 ownerless scripts move with every other table; the Free limit of 3 saved scripts is not checked here; Output: UserTableDao = 5 saved scripts owned by the account |
| 2.1.2.3 | MergeService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE |
| 2.1.2.4 | MergeService | MergeService | clear the pending prompt and return MergeSummary(movedCount) (internal) | — | self |  |  |
| 2.1.3 | MergeDialogViewModel | MergeDialogViewModel | clear busy (internal) | — | self |  |  |
| 3 | MergeService | MergeDialogViewModel | MergeService.prompt() | — → MergePrompt? | async |  | thread=Main; Output: MergeService = Prompt cleared, no script refused |
| 3.1 | MergeDialogViewModel | MergeDialogViewModel | set visible = false (internal) | — | self |  |  |
| 3.2 | MergeDialogViewModel | MergeDialogHost | MergeDialogViewModel.uiState() | — → MergeUiState | async |  | thread=Main; a new script is refused while the account holds 3 or more saved scripts; that check belongs to F02 (LD_TemplateLibrary_UC_001_SC_EXCEPTION_001); Output: MergeDialogHost = Dialog closed |

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Change No Record When the Merge Cannot Be Completed

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_005_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AccountAuth_UC_005_SQ_007<br>
**Description:** The move fails; the transaction is rolled back, no record changes owner and the dialog stays open with an error message. Trigger: Touch

| Step | MergeDialogHost | MergeDialogViewModel | MergeService | AuthRepository | LocalDataManager | UserTableDao | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Merge dialog displayed | visible, 4 records, not busy | — | — | — | Owner guest on 4 rows | — |
| 1. Select Thêm | Capture the action and send the SelectAdd event<br>*Interface: MergeDialogViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MergeDialogViewModel.onEvent* | — | — | — | — | — |
| ↳ | — | set busy; the dialog stays open while the move runs (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Ask to move the ownerless records to the account<br>*Interface: MergeService.merge* | Move the records in one transaction and request a sync<br>*Interface: MergeService.merge* | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — |
| 2. Try the move | — | — | Ask to move the ownerless records to the account<br>*Interface: LocalDataManager.reassignOwnerless* | — | Reassign every ownerless row in one transaction<br>*Interface: LocalDataManager.reassignOwnerless* | — | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | Reassign the ownerless rows to the account<br>*Interface: UserTableDao.reassignOwnerless* | Update owner, updated_at and dirty in every synced table; the local-only tables change owner only<br>*Interface: UserTableDao.reassignOwnerless* | — |
| ↳ | — | — | return a failed Result and keep the pending prompt and the request queue as they were (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Show the error and keep the dialog | — | set errorKey = merge_failed, keep visible and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the error and keep both buttons so the user can retry or select Không thêm<br>*Interface: MergeDialogViewModel.uiState* | Publish the UiState with errorKey merge_failed<br>*Interface: MergeDialogViewModel.uiState* | — | — | — | — | — |
| → Output State | Dialog still displayed with the not-added message | visible, errorKey merge_failed, not busy | — | — | — | No row changed (rolled back) | — |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_005_SQ_007

#### Sequence: LD_AccountAuth_UC_005_SQ_007 — Change no record when the merge cannot be completed   (Scenario: LD_AccountAuth_UC_005_SC_EXCEPTION_001)
Participants: P1=User · P2=MergeDialogHost · P3=MergeDialogViewModel · P4=MergeService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=TimeSource
Input States: MergeDialogHost = Merge dialog displayed; MergeDialogViewModel = visible, 4 records, not busy; UserTableDao = Owner guest on 4 rows
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the merge dialog is displayed over the destination screen |
| 2 | User | MergeDialogHost | select the button Thêm | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MergeDialogHost | MergeDialogViewModel | MergeDialogViewModel.onEvent(event) | MergeUiEvent → Unit | sync |  | UiEvent SelectAdd |
| 2.1.1 | MergeDialogViewModel | MergeDialogViewModel | set busy; the dialog stays open while the move runs (internal) | — | self |  |  |
| 2.1.2 | MergeDialogViewModel | MergeService | MergeService.merge() | — → Result<MergeSummary> | sync |  | main-safe |
| 2.1.2.1 | MergeService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the signed-in account |
| 2.1.2.2 | MergeService | LocalDataManager | LocalDataManager.reassignOwnerless(toOwnerId) | String → Result<Int> | sync |  |  |
| 2.1.2.2.1 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 2.1.2.2.2 | LocalDataManager | UserTableDao | UserTableDao.reassignOwnerless(toOwnerId, nowMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; the Room transaction fails and is rolled back: no row changed; LocalDataManager returns a failed Result; Output: UserTableDao = No row changed (rolled back) |
| 2.1.2.3 | MergeService | MergeService | return a failed Result and keep the pending prompt and the request queue as they were (internal) | — | self |  |  |
| 2.1.3 | MergeDialogViewModel | MergeDialogViewModel | set errorKey = merge_failed, keep visible and clear busy (internal) | — | self |  |  |
| 3 | MergeDialogViewModel | MergeDialogHost | MergeDialogViewModel.uiState() | — → MergeUiState | async |  | thread=Main; Output: MergeDialogHost = Dialog still displayed with the not-added message; Output: MergeDialogViewModel = visible, errorKey merge_failed, not busy |

---

### 3.1.7 AccountAuth – Sign Out

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_006<br>
**Description:** The SW shall let a signed-in user sign out from the "Tài khoản" section of S12 after a confirmation, shall always complete the sign-out on the device even when the server cannot be reached, and shall keep or delete the records of the account on the device as the user chooses.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Sign Out and Keep the Data on the Device

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_001<br>
**Description:** The user signs out with Giữ dữ liệu trên máy; the session is revoked and deleted, the Pro cache is cleared and S02 opens. Trigger: Touch

| Step | AccountSection | AccountViewModel | SignOutService | AuthRepository | NetworkMonitor | AccountPrefs | SyncEngine | EntitlementRepository | LiveStateHolder | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Sign-out dialog displayed, option Giữ dữ liệu trên máy | Signed in, dialog open, not busy | — | Signed in | Online | — | — | — | No session LIVE | — | — |
| 1. Select Đăng xuất | Capture the action and send the ConfirmSignOut event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Check that no session is LIVE | — | Ask to sign out and keep the data on the device<br>*Interface: SignOutService.signOut* | Revoke the session, clear the caches and delete the local data when asked<br>*Interface: SignOutService.signOut* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Stop the running sync pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | Bump the owner epoch, cancel the running pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — |
| ↳ | — | — | continue only when no session is LIVE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 3. Revoke the session when online | — | — | Ask to sign out of the device<br>*Interface: AuthRepository.signOut* | Revoke when online, always delete the local session<br>*Interface: AuthRepository.signOut* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the revocation of the session<br>*Interface: SupabaseAuthApi.revokeSession* | — | — | — | — | — | — | Revoke the session on the server<br>*Interface: SupabaseAuthApi.revokeSession* |
| 4. Delete the session on the device | — | — | — | Delete the stored session<br>*Interface: AccountPrefs.clearSession* | — | Remove the encrypted session<br>*Interface: AccountPrefs.clearSession* | — | — | — | — | — |
| ↳ | — | — | — | publish AuthState.Guest and the owner id guest, return SignOutResult(revoked = true) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 5. Delete the cached Pro entitlement | — | — | Delete the cached Pro entitlement<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | Clear the cache of the account<br>*Interface: EntitlementRepository.clearCache* | — | — | — |
| 6. Show S02 | — | clear busy and build Navigate(route = login) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Navigate to S02<br>*Interface: AccountViewModel.effects* | Emit Navigate(login)<br>*Interface: AccountViewModel.effects* | — | — | — | — | — | — | — | — | — |
| → Output State | S02 displayed | Navigated to S02, not busy | — | Signed out, no session on the device | — | Session deleted | — | Pro cache of the account deleted | — | — | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_001

#### Sequence: LD_AccountAuth_UC_006_SQ_001 — Sign out and keep the data on the device   (Scenario: LD_AccountAuth_UC_006_SC_MAIN_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=SignOutService · P5=AuthRepository · P6=NetworkMonitor · P7=AccountPrefs · P8=SyncEngine · P9=EntitlementRepository · P10=LiveStateHolder · P11=AppDispatchers · P12=Supabase
Input States: AccountSection = Sign-out dialog displayed, option Giữ dữ liệu trên máy; AccountViewModel = Signed in, dialog open, not busy; AuthRepository = Signed in; NetworkMonitor = Online; LiveStateHolder = No session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the sign-out dialog Đăng xuất? is displayed |
| 2 | User | AccountSection | select Đăng xuất with the option Giữ dữ liệu trên máy | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmSignOut |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy and close the dialog (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | SignOutService | SignOutService.signOut(deleteLocalData) | Boolean → Result<SignOutResult> | sync |  | main-safe |
| 2.1.2.1 | SignOutService | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false |
| 2.1.2.2 | SignOutService | SignOutService | continue only when no session is LIVE (internal) | — | self | alt [not LIVE] |  |
| 2.1.2.2.1 | SignOutService | SyncEngine | SyncEngine.cancelAndJoin() | — → Unit | sync |  | thread=Dispatchers.IO; the owner epoch changes and the running pass stops, so no row of the account is written after the sign-out (A-F01-206); Output: SyncEngine = No pass running |
| 2.1.2.2.2 | SignOutService | AuthRepository | AuthRepository.signOut() | — → Result<SignOutResult> | sync |  |  |
| 2.1.2.2.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.2.2.2 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2.2.3 | AuthRepository | Supabase | SupabaseAuthApi.revokeSession(refreshToken) | String → Result<Unit> | sync |  | one request; the server confirms: revoked = true |
| 2.1.2.2.2.4 | AuthRepository | AccountPrefs | AccountPrefs.clearSession() | — → Unit | sync |  | the stored session is deleted, whatever the server answered; Output: AccountPrefs = Session deleted |
| 2.1.2.2.2.5 | AuthRepository | AuthRepository | publish AuthState.Guest and the owner id guest, return SignOutResult(revoked = true) (internal) | — | self |  | Output: AuthRepository = Signed out, no session on the device |
| 2.1.2.2.3 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | the records of the account stay on the device and are hidden until the same account signs in again; Output: EntitlementRepository = Pro cache of the account deleted |
| 2.1.2.2.4 | — | — | — | — | — | else [a session is LIVE] | a failed Result with AuthError.LiveLocked; see LD_AccountAuth_UC_006_SC_EDGE_002 |
| 2.1.2.2.5 | — | — | — | — | — | end |  |
| 2.1.3 | AccountViewModel | AccountViewModel | clear busy and build Navigate(route = login) (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = S02 displayed; Output: AccountViewModel = Navigated to S02, not busy |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Sign Out and Delete the Data of the Account on the Device

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_002<br>
**Description:** The user signs out with Xóa dữ liệu trên máy and nothing is pending; the records of the account are deleted on the device only. Trigger: Touch

| Step | AccountSection | AccountViewModel | SignOutService | AuthRepository | LocalDataManager | UserTableDao | NetworkMonitor | AccountPrefs | AccountDao | SyncEngine | PrivateFileStore | EntitlementRepository | LiveStateHolder | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Sign-out dialog displayed, option Xóa dữ liệu trên máy | Signed in, dialog open | — | Signed in | Records of the account, of the owner guest and of another account on the device | — | — | — | — | — | — | — | — | — | — |
| 1. Select Đăng xuất | Capture the action and send the ConfirmSignOut event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Count the pending changes | — | Ask how many changes are not yet uploaded<br>*Interface: SignOutService.pendingChanges* | Count the dirty rows of the current owner<br>*Interface: SignOutService.pendingChanges* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Write the durable wipe marker before any deletion<br>*Interface: AccountPrefs.setWipePending* | — | — | — | — | Store wipe_pending = the owner id in DataStore<br>*Interface: AccountPrefs.setWipePending* | — | — | — | — | — | — | — |
| ↳ | — | — | Stop the running sync pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — | — | Bump the owner epoch, cancel the running pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — | — |
| ↳ | — | — | Ask how many changes are pending upload<br>*Interface: LocalDataManager.pendingChangeCount* | — | Count the dirty rows of the owner<br>*Interface: LocalDataManager.pendingChangeCount* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Count the rows pending upload<br>*Interface: UserTableDao.countDirty* | Count the dirty rows of the owner<br>*Interface: UserTableDao.countDirty* | — | — | — | — | — | — | — | — | — |
| ↳ | — | no change is pending: continue with the sign-out (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Sign out and delete the records of the account | — | Ask to sign out and delete the account data on the device<br>*Interface: SignOutService.signOut* | Revoke the session, clear the caches and delete the local data when asked<br>*Interface: SignOutService.signOut* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask to sign out of the device<br>*Interface: AuthRepository.signOut* | Revoke when online, always delete the local session<br>*Interface: AuthRepository.signOut* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the revocation of the session<br>*Interface: SupabaseAuthApi.revokeSession* | — | — | — | — | — | — | — | — | — | — | Revoke the session on the server<br>*Interface: SupabaseAuthApi.revokeSession* |
| ↳ | — | — | — | Delete the stored session<br>*Interface: AccountPrefs.clearSession* | — | — | — | Remove the encrypted session<br>*Interface: AccountPrefs.clearSession* | — | — | — | — | — | — | — |
| ↳ | — | — | — | publish AuthState.Guest and the owner id guest (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask to delete the records of one owner<br>*Interface: LocalDataManager.deleteOwnerData* | — | Delete every row of that owner and keep the other owners<br>*Interface: LocalDataManager.deleteOwnerData* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Delete the rows of one owner<br>*Interface: UserTableDao.deleteOwnedBy* | Delete the rows of that owner in every synced and local-only table<br>*Interface: UserTableDao.deleteOwnedBy* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Delete the transcript rows<br>*Interface: AccountDao.deleteTranscripts* | — | — | — | Delete the rows of the owner, or all rows when null<br>*Interface: AccountDao.deleteTranscripts* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Delete the users row of the owner<br>*Interface: AccountDao.deleteUser* | — | — | — | Delete the row with the email and the name<br>*Interface: AccountDao.deleteUser* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Delete the app-private files of the owner<br>*Interface: PrivateFileStore.deleteAll* | — | — | — | — | — | Delete the files of the user-data folder and count them<br>*Interface: PrivateFileStore.deleteAll* | — | — | — | — |
| ↳ | — | — | Delete the cached Pro entitlement<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | — | — | — | — | Clear the cache of the account<br>*Interface: EntitlementRepository.clearCache* | — | — | — |
| ↳ | — | — | Delete the wipe marker<br>*Interface: AccountPrefs.clearWipePending* | — | — | — | — | Delete wipe_pending<br>*Interface: AccountPrefs.clearWipePending* | — | — | — | — | — | — | — |
| 4. Show S02 | — | clear busy and build Navigate(route = login) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Navigate to S02<br>*Interface: AccountViewModel.effects* | Emit Navigate(login)<br>*Interface: AccountViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Keep the marker and the session after a failed wipe (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | S02 displayed | — | — | Signed out | Records of the account deleted, other owners kept | — | — | — | — | — | — | Pro cache of the account deleted | — | — | — |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_002

#### Sequence: LD_AccountAuth_UC_006_SQ_002 — Sign out and delete the data of the account on the device   (Scenario: LD_AccountAuth_UC_006_SC_ALTERNATE_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=SignOutService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=NetworkMonitor · P9=AccountPrefs · P10=AccountDao · P11=SyncEngine · P12=PrivateFileStore · P13=EntitlementRepository · P14=LiveStateHolder · P15=AppDispatchers · P16=Supabase
Input States: AccountSection = Sign-out dialog displayed, option Xóa dữ liệu trên máy; AccountViewModel = Signed in, dialog open; AuthRepository = Signed in; LocalDataManager = Records of the account, of the owner guest and of another account on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the sign-out dialog Đăng xuất? is displayed |
| 2 | User | AccountSection | select Đăng xuất with the option Xóa dữ liệu trên máy | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmSignOut |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy and close the dialog (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | SignOutService | SignOutService.pendingChanges() | — → Int | sync |  | main-safe |
| 2.1.2.1 | SignOutService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the account |
| 2.1.2.2 | SignOutService | LocalDataManager | LocalDataManager.pendingChangeCount(ownerId) | String → Int | sync |  |  |
| 2.1.2.2.1 | LocalDataManager | UserTableDao | UserTableDao.countDirty(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; value 0: nothing is pending upload |
| 2.1.3 | AccountViewModel | AccountViewModel | no change is pending: continue with the sign-out (internal) | — | self | alt [pending = 0] |  |
| 2.1.3.1 | AccountViewModel | SignOutService | SignOutService.signOut(deleteLocalData) | Boolean → Result<SignOutResult> | sync |  | main-safe |
| 2.1.3.1.1 | SignOutService | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false |
| 2.1.3.1.2 | SignOutService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id read before the session is cleared |
| 2.1.3.1.3 | SignOutService | AccountPrefs | AccountPrefs.setWipePending(ownerId) | String → Unit | sync |  | the durable marker `wipe_pending = ownerId` is written before any data is deleted; a restart finishes the wipe (A-F01-207); Output: AccountPrefs = Wipe marker set |
| 2.1.3.1.4 | SignOutService | SyncEngine | SyncEngine.cancelAndJoin() | — → Unit | sync |  | thread=Dispatchers.IO; the owner epoch changes and the running pass stops before the tables are deleted (A-F01-206); Output: SyncEngine = No pass running |
| 2.1.3.1.5 | SignOutService | LocalDataManager | LocalDataManager.deleteOwnerData(ownerId) | String → Result<Int> | sync |  | every record of the account; ownerless records and records of other accounts stay |
| 2.1.3.1.5.1 | LocalDataManager | UserTableDao | UserTableDao.deleteOwnedBy(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; synced and local-only tables, consent rows included, of the account |
| 2.1.3.1.5.2 | LocalDataManager | AccountDao | AccountDao.deleteTranscripts(ownerId) | String? → Int | sync |  | thread=Dispatchers.IO; transcripts of the account; Output: LocalDataManager = Records of the account deleted, other owners kept |
| 2.1.3.1.5.3 | LocalDataManager | AccountDao | AccountDao.deleteUser(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; the users row with the email of the account (A-F01-205) |
| 2.1.3.1.5.4 | LocalDataManager | PrivateFileStore | PrivateFileStore.deleteAll() | — → Result<Int> | sync |  | thread=Dispatchers.IO; the files of the user-data folder; the Room files stay; Output: PrivateFileStore = App-private files deleted |
| 2.1.3.1.6 | SignOutService | SignOutService | the wipe failed: return a failed Result, keep the wipe marker and the session; the wipe is repeated at the next start (internal) | — | self | alt [deleteOwnerData returned a failure] | AccountViewModel shows `signout_failed` and stays on S12 (A-F01-207) |
| 2.1.3.1.6.1 | — | — | — | — | — | else [the wipe completed] |  |
| 2.1.3.1.6.2 | SignOutService | AuthRepository | AuthRepository.signOut() | — → Result<SignOutResult> | sync |  |  |
| 2.1.3.1.6.2.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.3.1.6.2.2 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.3.1.6.2.3 | AuthRepository | Supabase | SupabaseAuthApi.revokeSession(refreshToken) | String → Result<Unit> | sync |  | one request; the data of the account on the server is not touched |
| 2.1.3.1.6.2.4 | AuthRepository | AccountPrefs | AccountPrefs.clearSession() | — → Unit | sync |  |  |
| 2.1.3.1.6.2.5 | AuthRepository | AuthRepository | publish AuthState.Guest and the owner id guest (internal) | — | self |  | Output: AuthRepository = Signed out |
| 2.1.3.1.6.3 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | the cached Pro entitlement of the account; Output: EntitlementRepository = Pro cache of the account deleted |
| 2.1.3.1.6.4 | SignOutService | AccountPrefs | AccountPrefs.clearWipePending() | — → Unit | sync |  | the wipe is complete, the marker is deleted; Output: AccountPrefs = Wipe marker cleared |
| 2.1.3.1.6.5 | — | — | — | — | — | end |  |
| 2.1.3.2 | — | — | — | — | — | else [pending > 0] | the warning is shown first; see LD_AccountAuth_UC_006_SC_EDGE_001 |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 2.1.4 | AccountViewModel | AccountViewModel | clear busy; on success build Navigate(route = login), on a failed Result show signout_failed and stay on S12 (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = S02 displayed |

##### 3.1.7.2.2 Cancel the Sign-Out

###### 3.1.7.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_003<br>
**Description:** The user selects Hủy; the dialog closes, the user stays signed in and nothing is revoked or deleted. Trigger: Touch

| Step | AccountSection | AccountViewModel |
| --- | --- | --- |
| Input State | Sign-out dialog displayed | Signed in, dialog open |
| 1. Select Hủy | Capture the action and send the CancelSignOut event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* |
| 2. Close the dialog | — | set signOutDialog = null; SignOutService and AuthRepository are not called (internal)<br>*Interface: Not needed* |
| 3. Show the Account section | Render the Account section without the dialog<br>*Interface: AccountViewModel.uiState* | Publish the UiState with the dialog closed<br>*Interface: AccountViewModel.uiState* |
| → Output State | Dialog closed, user still signed in | Signed in, dialog closed |

###### 3.1.7.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_003

#### Sequence: LD_AccountAuth_UC_006_SQ_003 — Cancel the sign-out   (Scenario: LD_AccountAuth_UC_006_SC_ALTERNATE_002)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel
Input States: AccountSection = Sign-out dialog displayed; AccountViewModel = Signed in, dialog open
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the sign-out dialog Đăng xuất? is displayed |
| 2 | User | AccountSection | select Hủy in the sign-out dialog | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent CancelSignOut |
| 2.1.1 | AccountViewModel | AccountViewModel | set signOutDialog = null; SignOutService and AuthRepository are not called (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; Output: AccountSection = Dialog closed, user still signed in; Output: AccountViewModel = Signed in, dialog closed |

#### 3.1.7.3 Edge Scenario

##### 3.1.7.3.1 Warn About Unsynchronized Changes Before Deleting the Data on the Device

###### 3.1.7.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_EDGE_001<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_004<br>
**Description:** The user signs out with Xóa dữ liệu trên máy while changes are pending; a warning with the count is shown and nothing is deleted or revoked. Trigger: Touch

| Step | AccountSection | AccountViewModel | SignOutService | AuthRepository | LocalDataManager | UserTableDao |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Sign-out dialog displayed, option Xóa dữ liệu trên máy | Signed in, dialog open | — | — | — | 1 row pending upload |
| 1. Select Đăng xuất | Capture the action and send the ConfirmSignOut event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — |
| 2. Count the pending changes | — | Ask how many changes are not yet uploaded<br>*Interface: SignOutService.pendingChanges* | Count the dirty rows of the current owner<br>*Interface: SignOutService.pendingChanges* | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — |
| ↳ | — | — | Ask how many changes are pending upload<br>*Interface: LocalDataManager.pendingChangeCount* | — | Count the dirty rows of the owner<br>*Interface: LocalDataManager.pendingChangeCount* | — |
| ↳ | — | — | — | — | Count the rows pending upload<br>*Interface: UserTableDao.countDirty* | Count the dirty rows of the owner<br>*Interface: UserTableDao.countDirty* |
| 3. Show the warning | — | changes are pending: keep the dialog data and set pendingWarning = 1; signOut is not called (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render the warning Có 1 thay đổi chưa đồng bộ sẽ bị mất with the buttons Đăng xuất and Hủy<br>*Interface: AccountViewModel.uiState* | Publish the UiState with pendingWarning 1<br>*Interface: AccountViewModel.uiState* | — | — | — | — |
| → Output State | Warning shown with Đăng xuất and Hủy | Signed in, pendingWarning 1, not busy | — | — | — | 1 row still pending, nothing deleted |

###### 3.1.7.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_004

#### Sequence: LD_AccountAuth_UC_006_SQ_004 — Warn about unsynchronized changes before deleting the data   (Scenario: LD_AccountAuth_UC_006_SC_EDGE_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=SignOutService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao
Input States: AccountSection = Sign-out dialog displayed, option Xóa dữ liệu trên máy; AccountViewModel = Signed in, dialog open; UserTableDao = 1 row pending upload
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the sign-out dialog Đăng xuất? is displayed |
| 2 | User | AccountSection | select Đăng xuất with the option Xóa dữ liệu trên máy | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmSignOut |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | SignOutService | SignOutService.pendingChanges() | — → Int | sync |  | main-safe |
| 2.1.2.1 | SignOutService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the account |
| 2.1.2.2 | SignOutService | LocalDataManager | LocalDataManager.pendingChangeCount(ownerId) | String → Int | sync |  |  |
| 2.1.2.2.1 | LocalDataManager | UserTableDao | UserTableDao.countDirty(ownerId) | String → Int | sync |  | thread=Dispatchers.IO; value 1: one record is pending upload; Output: UserTableDao = 1 row still pending, nothing deleted |
| 2.1.3 | AccountViewModel | AccountViewModel | changes are pending: keep the dialog data and set pendingWarning = 1; signOut is not called (internal) | — | self | alt [pending > 0] |  |
| 2.1.3.1 | — | — | — | — | — | else [pending = 0] | the sign-out runs; see LD_AccountAuth_UC_006_SC_ALTERNATE_001 |
| 2.1.3.2 | — | — | — | — | — | end |  |
| 2.1.4 | AccountViewModel | AccountViewModel | clear busy (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; no record is deleted and no session is revoked until the user selects Đăng xuất in the warning; Output: AccountSection = Warning shown with Đăng xuất and Hủy; Output: AccountViewModel = Signed in, pendingWarning 1, not busy |

##### 3.1.7.3.2 Disable the Sign-Out While a Session Is in LIVE State

###### 3.1.7.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_EDGE_002<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_005<br>
**Description:** A session enters LIVE; the sign-out entry of the Account section is disabled and the Auth session is unchanged. Trigger: System

| Step | AccountSection | AccountViewModel | AuthRepository | LiveStateHolder |
| --- | --- | --- | --- | --- |
| Input State | Sign-out entry enabled | Signed in, signOutEnabled true | Signed in | No session LIVE |
| 1. A session enters LIVE | — | Receive true and disable the sign-out entry<br>*Interface: LiveActivityGate.isLive* | — | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| 2. Disable the sign-out entry | — | set signOutEnabled = false and keep signedIn = true (internal)<br>*Interface: Not needed* | — | — |
| 3. Show the disabled entry | Render the sign-out entry as disabled<br>*Interface: AccountViewModel.uiState* | Publish the UiState with signOutEnabled false<br>*Interface: AccountViewModel.uiState* | — | — |
| 4. Keep the session unchanged | — | — | Receive true and pause the token refresh<br>*Interface: LiveActivityGate.isLive* | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | — | pause the token refresh; the stored session is unchanged (internal)<br>*Interface: Not needed* | — |
| → Output State | Sign-out entry disabled | signOutEnabled false | Signed in, session unchanged | isLive true |

###### 3.1.7.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_005

#### Sequence: LD_AccountAuth_UC_006_SQ_005 — Disable the sign-out while a session is LIVE   (Scenario: LD_AccountAuth_UC_006_SC_EDGE_002)
Participants: P1=System · P2=AccountSection · P3=AccountViewModel · P4=AuthRepository · P5=LiveStateHolder
Input States: AccountSection = Sign-out entry enabled; AccountViewModel = Signed in, signOutEnabled true; AuthRepository = Signed in; LiveStateHolder = No session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is not open during LIVE; the Account section collects the LIVE flag |
| 2 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish (internal of F10) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LiveStateHolder | AccountViewModel | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main |
| 2.1.1 | AccountViewModel | AccountViewModel | set signOutEnabled = false and keep signedIn = true (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; Output: AccountSection = Sign-out entry disabled; Output: AccountViewModel = signOutEnabled false |
| 2.2 | LiveStateHolder | AuthRepository | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO; Output: LiveStateHolder = isLive true |
| 2.2.1 | AuthRepository | AuthRepository | pause the token refresh; the stored session is unchanged (internal) | — | self |  | Output: AuthRepository = Signed in, session unchanged |

#### 3.1.7.4 Exception Scenario

##### 3.1.7.4.1 Complete the Sign-Out on the Device When the Session Cannot Be Revoked

###### 3.1.7.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_006_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AccountAuth_UC_006_SQ_006<br>
**Description:** The revocation request fails; the session and the Pro cache are still deleted on the device, the records stay hidden and S02 opens. Trigger: Touch

| Step | AccountSection | AccountViewModel | SignOutService | AuthRepository | NetworkMonitor | AccountPrefs | SyncEngine | EntitlementRepository | LiveStateHolder | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Sign-out dialog displayed, option Giữ dữ liệu trên máy | — | — | Signed in | Online | — | — | — | — | — | Revocation request fails |
| 1. Select Đăng xuất | Capture the action and send the ConfirmSignOut event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy and close the dialog (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Check that no session is LIVE | — | Ask to sign out and keep the data on the device<br>*Interface: SignOutService.signOut* | Revoke the session, clear the caches and delete the local data when asked<br>*Interface: SignOutService.signOut* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Stop the running sync pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | Bump the owner epoch, cancel the running pass and wait for it<br>*Interface: SyncEngine.cancelAndJoin* | — | — | — | — |
| 3. Try to revoke the session | — | — | Ask to sign out of the device<br>*Interface: AuthRepository.signOut* | Revoke when online, always delete the local session<br>*Interface: AuthRepository.signOut* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the revocation of the session<br>*Interface: SupabaseAuthApi.revokeSession* | — | — | — | — | — | — | Fail with a server error or a timeout<br>*Interface: SupabaseAuthApi.revokeSession* |
| 4. Delete the session on the device anyway | — | — | — | Delete the stored session<br>*Interface: AccountPrefs.clearSession* | — | Remove the encrypted session<br>*Interface: AccountPrefs.clearSession* | — | — | — | — | — |
| ↳ | — | — | — | publish AuthState.Guest and the owner id guest, return SignOutResult(revoked = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Delete the cached Pro entitlement<br>*Interface: EntitlementRepository.clearCache* | — | — | — | — | Clear the cache of the account<br>*Interface: EntitlementRepository.clearCache* | — | — | — |
| 5. Show S02 | — | clear busy and build Navigate(route = login); the user is not kept signed in (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Navigate to S02<br>*Interface: AccountViewModel.effects* | Emit Navigate(login)<br>*Interface: AccountViewModel.effects* | — | — | — | — | — | — | — | — | — |
| → Output State | S02 displayed | — | — | Signed out, no session on the device | — | Session deleted | — | Pro cache of the account deleted | — | — | — |

###### 3.1.7.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_006_SQ_006

#### Sequence: LD_AccountAuth_UC_006_SQ_006 — Complete the sign-out on the device when the session cannot be revoked   (Scenario: LD_AccountAuth_UC_006_SC_EXCEPTION_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=SignOutService · P5=AuthRepository · P6=NetworkMonitor · P7=AccountPrefs · P8=SyncEngine · P9=EntitlementRepository · P10=LiveStateHolder · P11=AppDispatchers · P12=Supabase
Input States: AccountSection = Sign-out dialog displayed, option Giữ dữ liệu trên máy; AuthRepository = Signed in; NetworkMonitor = Online; Supabase = Revocation request fails
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open and the sign-out dialog Đăng xuất? is displayed |
| 2 | User | AccountSection | select Đăng xuất with the option Giữ dữ liệu trên máy | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent ConfirmSignOut |
| 2.1.1 | AccountViewModel | AccountViewModel | set busy and close the dialog (internal) | — | self |  |  |
| 2.1.2 | AccountViewModel | SignOutService | SignOutService.signOut(deleteLocalData) | Boolean → Result<SignOutResult> | sync |  | main-safe |
| 2.1.2.1 | SignOutService | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false |
| 2.1.2.2 | SignOutService | SyncEngine | SyncEngine.cancelAndJoin() | — → Unit | sync |  | thread=Dispatchers.IO; the running pass stops before the session is cleared (A-F01-206) |
| 2.1.2.3 | SignOutService | AuthRepository | AuthRepository.signOut() | — → Result<SignOutResult> | sync |  |  |
| 2.1.2.3.1 | AuthRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the network call |
| 2.1.2.3.2 | AuthRepository | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.3.3 | AuthRepository | Supabase | SupabaseAuthApi.revokeSession(refreshToken) | String → Result<Unit> | sync |  | the revocation cannot be completed: a failed Result, best effort only |
| 2.1.2.3.4 | AuthRepository | AccountPrefs | AccountPrefs.clearSession() | — → Unit | sync |  | the session is deleted although the revocation failed; Output: AccountPrefs = Session deleted |
| 2.1.2.3.5 | AuthRepository | AuthRepository | publish AuthState.Guest and the owner id guest, return SignOutResult(revoked = false) (internal) | — | self |  | Output: AuthRepository = Signed out, no session on the device |
| 2.1.2.4 | SignOutService | EntitlementRepository | EntitlementRepository.clearCache() | — → Unit | sync |  | the records of the account stay on the device and are hidden; Output: EntitlementRepository = Pro cache of the account deleted |
| 2.1.3 | AccountViewModel | AccountViewModel | clear busy and build Navigate(route = login); the user is not kept signed in (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = S02 displayed |

---

### 3.1.8 AccountAuth – View the Account Section in S12

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_007<br>
**Description:** The SW shall show the "Tài khoản" section as the first section of S12 with the email address or the sign-in method, the current plan and the account entries to a signed-in user, and the text "Bạn đang dùng chế độ khách" with the button "Đăng nhập" to a guest.

#### 3.1.8.1 Main Scenario

##### 3.1.8.1.1 Show the Account Section to a Signed-In User

###### 3.1.8.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_007_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_007_SQ_001<br>
**Description:** A signed-in user opens S12; the section Tài khoản comes first with the email or sign-in method, the plan and 4 entries. Trigger: Touch

| Step | SettingsScreen | AccountSection | AccountViewModel | AuthRepository | EntitlementRepository | AppDispatchers | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | — | Not created | Signed in | Plan Free or Pro | — | No session LIVE |
| 1. Open S12 | compose AccountSection as the first section, then PrivacySection and MyDataSection (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Collect the section state | — | Collect the UiState and render the section<br>*Interface: AccountViewModel.uiState* | Publish the UiState<br>*Interface: AccountViewModel.uiState* | — | — | — | — |
| ↳ | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| 3. Read the account facts | — | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — | — | — |
| ↳ | — | — | Collect the current plan<br>*Interface: EntitlementRepository.current* | — | Publish the plan: Free or Pro<br>*Interface: EntitlementRepository.current* | — | — |
| ↳ | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | Collect the one-shot effects<br>*Interface: AccountViewModel.effects* | Provide the effect stream<br>*Interface: AccountViewModel.effects* | — | — | — | — |
| 4. Build the state | — | — | build AccountUiState: email or sign-in method, plan, signOutEnabled = true, 4 entries (internal)<br>*Interface: Not needed* | — | — | — | — |
| 5. Show the section | — | Render the section Tài khoản first with the email or sign-in method, the plan and the 4 entries<br>*Interface: AccountViewModel.uiState* | Publish the AccountUiState of a signed-in user<br>*Interface: AccountViewModel.uiState* | — | — | — | — |
| → Output State | S12 displayed, section Tài khoản first | Shows sign out, Xóa tài khoản, Xin xóa tài khoản qua web and the consent entry | Signed-in state: identity, plan, 4 entries, sign-out enabled | — | — | — | — |

###### 3.1.8.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_007_SQ_001

#### Sequence: LD_AccountAuth_UC_007_SQ_001 — Show the Account section to a signed-in user   (Scenario: LD_AccountAuth_UC_007_SC_MAIN_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=AccountSection · P5=AccountViewModel · P6=AuthRepository · P7=EntitlementRepository · P8=AppDispatchers · P9=LiveStateHolder
Input States: SettingsScreen = S12 not displayed; AccountViewModel = Not created; AuthRepository = Signed in; EntitlementRepository = Plan Free or Pro; LiveStateHolder = No session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered by the initialization sequence |
| 2 | User | SettingsScreen | open S12 (Settings, owned by F14) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsScreen | compose AccountSection as the first section, then PrivacySection and MyDataSection (internal) | — | self |  | Output: SettingsScreen = S12 displayed, section Tài khoản first |
| 3 | System | AccountSection | AccountSection enters the composition | — | async |  | thread=Main |
| 3.1 | AccountSection | AccountViewModel | AccountViewModel.uiState() | — → StateFlow<AccountUiState> | sync |  |  |
| 3.1.1 | AccountViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the UiState |
| 3.1.2 | AccountViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.SignedIn(userId, email) |
| 3.1.3 | AccountViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | Plan.FREE or Plan.PRO |
| 3.1.4 | AccountViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false |
| 3.2 | AccountSection | AccountViewModel | AccountViewModel.effects() | — → Flow<AccountUiEffect> | sync |  | collector registered (architectural subscription) |
| 4 | AccountViewModel | AccountViewModel | build AccountUiState: email or sign-in method, plan, signOutEnabled = true, 4 entries (internal) | — | self |  |  |
| 5 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; Output: AccountViewModel = Signed-in state: identity, plan, 4 entries, sign-out enabled; Output: AccountSection = Shows sign out, Xóa tài khoản, Xin xóa tài khoản qua web and the consent entry |

#### 3.1.8.2 Alternate Scenario

##### 3.1.8.2.1 Show the Guest Section in S12

###### 3.1.8.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_007_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_007_SQ_002<br>
**Description:** A guest opens S12; the section Tài khoản shows Bạn đang dùng chế độ khách with the button Đăng nhập, the plan Free and no account entry. Trigger: Touch

| Step | SettingsScreen | AccountSection | AccountViewModel | AuthRepository | EntitlementRepository | AppDispatchers | LiveStateHolder |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | — | Not created | Guest mode, no Auth session | Plan Free | — | — |
| 1. Open S12 | compose AccountSection as the first section, then PrivacySection and MyDataSection (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Collect the section state | — | Collect the UiState and render the section<br>*Interface: AccountViewModel.uiState* | Publish the UiState<br>*Interface: AccountViewModel.uiState* | — | — | — | — |
| ↳ | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| 3. Read the account facts | — | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — | — | — |
| ↳ | — | — | Collect the current plan<br>*Interface: EntitlementRepository.current* | — | Publish the plan: Free or Pro<br>*Interface: EntitlementRepository.current* | — | — |
| ↳ | — | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | Collect the one-shot effects<br>*Interface: AccountViewModel.effects* | Provide the effect stream<br>*Interface: AccountViewModel.effects* | — | — | — | — |
| 4. Build the guest state | — | — | build AccountUiState for a guest: guest text, button Đăng nhập, plan Free, no sign-out, delete or web entry (internal)<br>*Interface: Not needed* | — | — | — | — |
| 5. Show the section | — | Render the section with the text Bạn đang dùng chế độ khách and the button Đăng nhập<br>*Interface: AccountViewModel.uiState* | Publish the AccountUiState of a guest<br>*Interface: AccountViewModel.uiState* | — | — | — | — |
| → Output State | S12 displayed, section Tài khoản first | Shows no sign-out, no Xóa tài khoản and no Xin xóa tài khoản qua web | Guest state: guest text, button Đăng nhập, plan Free | — | — | — | — |

###### 3.1.8.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_007_SQ_002

#### Sequence: LD_AccountAuth_UC_007_SQ_002 — Show the guest section in S12   (Scenario: LD_AccountAuth_UC_007_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=AccountSection · P5=AccountViewModel · P6=AuthRepository · P7=EntitlementRepository · P8=AppDispatchers · P9=LiveStateHolder
Input States: SettingsScreen = S12 not displayed; AccountViewModel = Not created; AuthRepository = Guest mode, no Auth session; EntitlementRepository = Plan Free
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered by the initialization sequence |
| 2 | User | SettingsScreen | open S12 (Settings, owned by F14) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsScreen | compose AccountSection as the first section, then PrivacySection and MyDataSection (internal) | — | self |  | Output: SettingsScreen = S12 displayed, section Tài khoản first |
| 3 | System | AccountSection | AccountSection enters the composition | — | async |  | thread=Main |
| 3.1 | AccountSection | AccountViewModel | AccountViewModel.uiState() | — → StateFlow<AccountUiState> | sync |  |  |
| 3.1.1 | AccountViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the UiState |
| 3.1.2 | AccountViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.Guest |
| 3.1.3 | AccountViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | Plan.FREE for a guest |
| 3.1.4 | AccountViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false |
| 3.2 | AccountSection | AccountViewModel | AccountViewModel.effects() | — → Flow<AccountUiEffect> | sync |  | collector registered (architectural subscription) |
| 4 | AccountViewModel | AccountViewModel | build AccountUiState for a guest: guest text, button Đăng nhập, plan Free, no sign-out, delete or web entry (internal) | — | self |  |  |
| 5 | AccountViewModel | AccountSection | AccountViewModel.uiState() | — → AccountUiState | async |  | thread=Main; Output: AccountViewModel = Guest state: guest text, button Đăng nhập, plan Free; Output: AccountSection = Shows no sign-out, no Xóa tài khoản and no Xin xóa tài khoản qua web |

##### 3.1.8.2.2 Go to Sign-In From the Guest Section and Remember S12 to Return To

###### 3.1.8.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_007_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AccountAuth_UC_007_SQ_003<br>
**Description:** The guest selects Đăng nhập in the section Tài khoản; S12 is kept in memory as the screen to return to and S02 opens. Trigger: Touch

| Step | AccountSection | AppNavHost | AccountViewModel | ReturnTargetStore |
| --- | --- | --- | --- | --- |
| Input State | Guest layout displayed | — | Guest state | No return target kept |
| 1. Select Đăng nhập | Capture the action and send the SelectSignIn event<br>*Interface: AccountViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — |
| 2. Keep S12 as the screen to return to | — | — | Hand over the target to return to after sign-in<br>*Interface: ReturnTargetStore.remember* | Keep the target in memory, not persisted<br>*Interface: ReturnTargetStore.remember* |
| ↳ | — | — | build Navigate(route = login) (internal)<br>*Interface: Not needed* | — |
| 3. Open S02 | Navigate to S02<br>*Interface: AccountViewModel.effects* | — | Emit Navigate(login)<br>*Interface: AccountViewModel.effects* | — |
| ↳ | — | navigate to route login and show S02 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | S02 displayed | — | Navigation requested, still a guest | Target settings kept in memory |

###### 3.1.8.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_007_SQ_003

#### Sequence: LD_AccountAuth_UC_007_SQ_003 — Go to sign-in from the guest section and remember S12   (Scenario: LD_AccountAuth_UC_007_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=AccountSection · P4=AppNavHost · P5=AccountViewModel · P6=ReturnTargetStore
Input States: AccountSection = Guest layout displayed; AccountViewModel = Guest state; ReturnTargetStore = No return target kept
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the guest layout of the Account section is displayed |
| 2 | User | AccountSection | select the button Đăng nhập in the section Tài khoản | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent SelectSignIn |
| 2.1.1 | AccountViewModel | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("settings", null) kept in memory only, not persisted (A-F01-201); Output: ReturnTargetStore = Target settings kept in memory |
| 2.1.2 | AccountViewModel | AccountViewModel | build Navigate(route = login) (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = S02 displayed; Output: AccountViewModel = Navigation requested, still a guest |
| 4 | System | AppNavHost | the Navigate effect is handled: navigate to route login (S02) | — | async |  | thread=Main |
| 4.1 | AppNavHost | AppNavHost | navigate to route login and show S02 (internal) | — | self |  |  |

#### 3.1.8.3 Edge Scenario

*None defined.*

#### 3.1.8.4 Exception Scenario

*None defined.*

---

### 3.1.9 AccountAuth – Open the Web Page to Request Account Deletion

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AccountAuth_UC_008<br>
**Description:** The SW shall open the web page to request account deletion at the address ACCOUNT_DELETION_URL in the browser of the device when the user selects "Xin xóa tài khoản qua web", and shall state the content that the page must provide.

#### 3.1.9.1 Main Scenario

##### 3.1.9.1.1 Open the Deletion-Request Web Page in the Browser

###### 3.1.9.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_008_SC_MAIN_001<br>
**Sequence ID:** LD_AccountAuth_UC_008_SQ_001<br>
**Description:** The user selects Xin xóa tài khoản qua web; ACCOUNT_DELETION_URL opens in the browser and the app sends no deletion request itself. Trigger: Touch

| Step | AccountSection | AccountViewModel | NetworkMonitor | ExternalLauncher | Account-deletion request web page (static) |
| --- | --- | --- | --- | --- | --- |
| Input State | Account section displayed | Signed in | Online | — | — |
| 1. Select the entry | Capture the action and send the OpenDeletionWeb event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — | — |
| 2. Check the network | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — |
| ↳ | — | open the page only while the device is online (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Open the page in the browser | — | Ask to open the address in the browser<br>*Interface: ExternalLauncher.openUrl* | — | Open the address in the browser<br>*Interface: ExternalLauncher.openUrl* | — |
| 4. Keep the app as it is | — | send no deletion request, keep the user signed in and keep every record of the account (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | — | serve the static deletion-request page, a product outside the app (internal)<br>*Interface: Not needed* |
| → Output State | — | Signed in, account active, S12 displayed behind the browser | — | Address opened in the browser | Page displayed |

###### 3.1.9.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_008_SQ_001

#### Sequence: LD_AccountAuth_UC_008_SQ_001 — Open the deletion-request web page in the browser   (Scenario: LD_AccountAuth_UC_008_SC_MAIN_001)
Participants: P1=User · P2=System · P3=AccountSection · P4=AccountViewModel · P5=NetworkMonitor · P6=ExternalLauncher · P7=Account-deletion request web page (static)
Input States: AccountSection = Account section displayed; AccountViewModel = Signed in; NetworkMonitor = Online
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the Account section of S12 is displayed for a signed-in user |
| 2 | User | AccountSection | select the entry Xin xóa tài khoản qua web | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent OpenDeletionWeb |
| 2.1.1 | AccountViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2 | AccountViewModel | AccountViewModel | open the page only while the device is online (internal) | — | self | alt [online] |  |
| 2.1.2.1 | AccountViewModel | ExternalLauncher | ExternalLauncher.openUrl(url) | String → Result<Unit> | sync |  | ACCOUNT_DELETION_URL, a build parameter from the project owner; the call succeeds; Output: ExternalLauncher = Address opened in the browser |
| 2.1.2.2 | — | — | — | — | — | else [offline] | ShowSnackbar(web_not_opened) and no launcher call; see LD_AccountAuth_UC_008_SC_EXCEPTION_001 |
| 2.1.2.3 | — | — | — | — | — | end |  |
| 2.1.3 | AccountViewModel | AccountViewModel | send no deletion request, keep the user signed in and keep every record of the account (internal) | — | self |  | Output: AccountViewModel = Signed in, account active, S12 displayed behind the browser |
| 3 | System | Account-deletion request web page (static) | the browser loads the page at ACCOUNT_DELETION_URL | — | async |  | thread=Main |
| 3.1 | Account-deletion request web page (static) | Account-deletion request web page (static) | serve the static deletion-request page, a product outside the app (internal) | — | self |  | Output: Account-deletion request web page (static) = Page displayed |

#### 3.1.9.2 Alternate Scenario

##### 3.1.9.2.1 Check the Content of the Deletion-Request Web Page

###### 3.1.9.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_008_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AccountAuth_UC_008_SQ_002<br>
**Description:** A reviewer opens the page at ACCOUNT_DELETION_URL without signing in to the app and inspects the five required statements. Trigger: Touch

| Step | Account-deletion request web page (static) |
| --- | --- |
| Input State | Page published |
| 1. Open the page without the app | state the name of the app (internal)<br>*Interface: Not needed* |
| 2. Explain how to request the deletion | explain how to request the deletion of the account (internal)<br>*Interface: Not needed* |
| 3. List the deleted data | list the data that is deleted (internal)<br>*Interface: Not needed* |
| 4. State the removal period | state that the data of the account on the server is removed within 30 days after the request (internal)<br>*Interface: Not needed* |
| 5. Explain the verification | explain that the request is verified by email through the mailbox DELETION_REQUEST_EMAIL (internal)<br>*Interface: Not needed* |
| → Output State | Page published, five statements present |

###### 3.1.9.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_008_SQ_002

#### Sequence: LD_AccountAuth_UC_008_SQ_002 — Check the content of the deletion-request web page   (Scenario: LD_AccountAuth_UC_008_SC_ALTERNATE_001)
Participants: P1=User · P2=Account-deletion request web page (static)
Input States: Account-deletion request web page (static) = Page published
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | Account-deletion request web page (static) | open ACCOUNT_DELETION_URL in a browser, without signing in to the app | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | Account-deletion request web page (static) | Account-deletion request web page (static) | state the name of the app (internal) | — | self |  |  |
| 1.2 | Account-deletion request web page (static) | Account-deletion request web page (static) | explain how to request the deletion of the account (internal) | — | self |  |  |
| 1.3 | Account-deletion request web page (static) | Account-deletion request web page (static) | list the data that is deleted (internal) | — | self |  |  |
| 1.4 | Account-deletion request web page (static) | Account-deletion request web page (static) | state that the data of the account on the server is removed within 30 days after the request (internal) | — | self |  |  |
| 1.5 | Account-deletion request web page (static) | Account-deletion request web page (static) | explain that the request is verified by email through the mailbox DELETION_REQUEST_EMAIL (internal) | — | self |  | Output: Account-deletion request web page (static) = Page published, five statements present |

#### 3.1.9.3 Edge Scenario

*None defined.*

#### 3.1.9.4 Exception Scenario

##### 3.1.9.4.1 Report That the Web Page Cannot Be Opened

###### 3.1.9.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AccountAuth_UC_008_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AccountAuth_UC_008_SQ_003<br>
**Description:** No browser can open the address; one message suggests trying again with a connection and the app keeps running on S12. Trigger: Touch

| Step | AccountSection | AccountViewModel | NetworkMonitor | ExternalLauncher |
| --- | --- | --- | --- | --- |
| Input State | Account section displayed | Signed in | Online | No application can open the address |
| 1. Select the entry | Capture the action and send the OpenDeletionWeb event<br>*Interface: AccountViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: AccountViewModel.onEvent* | — | — |
| 2. Check the network | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — |
| ↳ | — | try to open the page while the device is online (internal)<br>*Interface: Not needed* | — | — |
| 3. Try to open the page | — | Ask to open the address in the browser<br>*Interface: ExternalLauncher.openUrl* | — | Fail because no application can open the address<br>*Interface: ExternalLauncher.openUrl* |
| 4. Show the message | — | build ShowSnackbar(messageKey = web_not_opened); the user stays signed in and the data is kept (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Show the message that the page cannot be opened and suggest trying again with a connection<br>*Interface: AccountViewModel.effects* | Emit ShowSnackbar(web_not_opened)<br>*Interface: AccountViewModel.effects* | — | — |
| → Output State | Message shown, S12 still displayed | Signed in, account active | — | — |

###### 3.1.9.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AccountAuth_UC_008_SQ_003

#### Sequence: LD_AccountAuth_UC_008_SQ_003 — Report that the web page cannot be opened   (Scenario: LD_AccountAuth_UC_008_SC_EXCEPTION_001)
Participants: P1=User · P2=AccountSection · P3=AccountViewModel · P4=NetworkMonitor · P5=ExternalLauncher
Input States: AccountSection = Account section displayed; AccountViewModel = Signed in; NetworkMonitor = Online; ExternalLauncher = No application can open the address
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the Account section of S12 is displayed for a signed-in user |
| 2 | User | AccountSection | select the entry Xin xóa tài khoản qua web | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | AccountSection | AccountViewModel | AccountViewModel.onEvent(event) | AccountUiEvent → Unit | sync |  | UiEvent OpenDeletionWeb |
| 2.1.1 | AccountViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2 | AccountViewModel | AccountViewModel | try to open the page while the device is online (internal) | — | self | alt [online] |  |
| 2.1.2.1 | AccountViewModel | ExternalLauncher | ExternalLauncher.openUrl(url) | String → Result<Unit> | sync |  | a failed Result |
| 2.1.2.2 | — | — | — | — | — | else [offline] | the same message without a launcher call |
| 2.1.2.3 | — | — | — | — | — | end |  |
| 2.1.3 | AccountViewModel | AccountViewModel | build ShowSnackbar(messageKey = web_not_opened); the user stays signed in and the data is kept (internal) | — | self |  |  |
| 3 | AccountViewModel | AccountSection | AccountViewModel.effects() | — → AccountUiEffect | async |  | thread=Main; Output: AccountSection = Message shown, S12 still displayed; Output: AccountViewModel = Signed in, account active |

---

### 3.1.10 ConsentPrivacy – Record Consent Choices

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ConsentPrivacy_UC_001<br>
**Description:** The SW shall show a separate consent screen with the three consent items (a), (b) and (c) after sign-in, or to a guest before the first use of the microphone, and shall record the user's choice for each item independently.

#### 3.1.10.1 Main Scenario

##### 3.1.10.1.1 Show the Separate Consent Screen After Sign-In

###### 3.1.10.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_001<br>
**Description:** A new account signs in with no stored decision; the consent step of S02 shows the three items, all not granted, and S03 waits. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor | AuthRepository | ConsentStore | AccountDao | SyncEngine | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Code entry displayed | Step CODE_ENTRY | — | — | Signed out | No decision for the account | — | — | No consent rows for the account |
| 1. Submit the code | Capture the submit and send the SubmitCode event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Send the code to the service | — | Submit the email address and the typed code<br>*Interface: SignInService.verifyEmailCode* | Check the network, verify the code and decide the next step<br>*Interface: SignInService.verifyEmailCode* | — | — | — | — | — | — |
| 3. Check the network | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 4. Verify the code | — | — | Ask to verify the one-time code<br>*Interface: AuthRepository.verifyEmailCode* | — | Verify the code and store the new session<br>*Interface: AuthRepository.verifyEmailCode* | — | — | — | — |
| 5. Look for a stored decision on the device | — | — | Ask whether the account has a local consent decision<br>*Interface: ConsentStore.hasDecision* | — | — | Check the consent rows of the account on the device<br>*Interface: ConsentStore.hasDecision* | — | — | — |
| ↳ | — | — | — | — | — | Read the consent rows of the owner<br>*Interface: AccountDao.consentRows* | Return the rows of the owner<br>*Interface: AccountDao.consentRows* | — | — |
| 6. Ask the server for a stored decision | — | — | Ask to restore the consent decision of the account<br>*Interface: SyncEngine.restoreConsent* | — | — | — | — | Pull the consent rows of the account from the server<br>*Interface: SyncEngine.restoreConsent* | — |
| ↳ | — | — | — | — | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | — |
| ↳ | — | — | — | — | — | — | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | — | — | — | — | — | — | no row came back: return a successful Result with false (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | no decision on the device or on the server: NextStep = CONSENT (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 7. Show the consent step | — | set step = CONSENT with the three switches not granted and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Render the consent screen, separate from the general terms, with 3 switches, the notice entry and no S03<br>*Interface: LoginViewModel.uiState* | Publish the UiState with step CONSENT<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | Consent screen displayed, 3 switches not granted, S03 not displayed | Step CONSENT, mode CONSENT_PENDING | — | — | Signed in | No consent row for the account | — | — | — |

###### 3.1.10.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_001

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_001 — Show the separate consent screen after sign-in   (Scenario: LD_ConsentPrivacy_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor · P6=AuthRepository · P7=ConsentStore · P8=AccountDao · P9=SyncEngine · P10=Supabase
Input States: LoginScreen = Code entry displayed; LoginViewModel = Step CODE_ENTRY; AuthRepository = Signed out; ConsentStore = No decision for the account; Supabase = No consent rows for the account
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open on the code entry and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the correct one-time code | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitCode |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.verifyEmailCode(email, code) | String, String → Result<SignInOutcome> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.verifyEmailCode(email, code) | String, String → Result<SignedInUser> | sync |  | the session is stored as in LD_AccountAuth_UC_001_SC_MAIN_002 |
| 2.1.2.3 | SignInService | ConsentStore | ConsentStore.hasDecision(ownerId) | String → Boolean | sync |  | value false: the account has no decision on this device |
| 2.1.2.3.1 | ConsentStore | AccountDao | AccountDao.consentRows(ownerId) | String → List<ConsentEntity> | sync |  | thread=Dispatchers.IO; no consent row for this account on the device; Output: ConsentStore = No consent row for the account |
| 2.1.2.4 | SignInService | SyncEngine | SyncEngine.restoreConsent(ownerId) | String → Result<Boolean> | sync |  |  |
| 2.1.2.4.1 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the new session; Output: AuthRepository = Signed in |
| 2.1.2.4.2 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | consent rows of the account: none on the server |
| 2.1.2.4.3 | SyncEngine | SyncEngine | no row came back: return a successful Result with false (internal) | — | self |  |  |
| 2.1.2.5 | SignInService | SignInService | no decision on the device or on the server: NextStep = CONSENT (internal) | — | self |  |  |
| 2.1.3 | LoginViewModel | LoginViewModel | set step = CONSENT with the three switches not granted and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Consent screen displayed, 3 switches not granted, S03 not displayed; Output: LoginViewModel = Step CONSENT, mode CONSENT_PENDING |

##### 3.1.10.1.2 Record the Consent Choices

###### 3.1.10.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_MAIN_002<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_002<br>
**Description:** The user turns on only item (a) and confirms; one row per item is saved with its decision time and the flow continues to S03. Trigger: Touch

| Step | LoginScreen | LoginViewModel | ConsentService | MergeService | AuthRepository | ConsentStore | AccountDao | SyncEngine | ReturnTargetStore | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Consent screen displayed, all switches not granted | Step CONSENT, mode CONSENT_PENDING | — | — | Signed in | No decision for the account | — | — | — | — | — |
| 1. Turn on switch (a) | Capture the action and send the SetConsent event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set consent.micAndSpeech = true; (b) and (c) stay off (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Render switch (a) on<br>*Interface: LoginViewModel.uiState* | Publish the UiState with (a) on<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — | — | — | — | — |
| 2. Confirm the choices | Capture the action and send the ConfirmConsent event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Submit the three consent choices<br>*Interface: ConsentService.confirm* | Save the decision of the current owner and request a sync<br>*Interface: ConsentService.confirm* | — | — | — | — | — | — | — | — |
| 3. Read the owner | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| 4. Save one row per item | — | — | Save the three consent choices<br>*Interface: ConsentStore.save* | — | — | Write one row per item with the decision time<br>*Interface: ConsentStore.save* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | — | Write the consent rows<br>*Interface: AccountDao.upsertConsent* | Insert or update the rows, dirty = true for an account owner<br>*Interface: AccountDao.upsertConsent* | — | — | — | — |
| 5. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — | — |
| 6. Leave the consent step | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | — | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — | — | — | — | — |
| ↳ | — | Ask for the target to return to<br>*Interface: ReturnTargetStore.take* | — | — | — | — | — | — | Return the kept NavTarget once and forget it<br>*Interface: ReturnTargetStore.take* | — | — |
| ↳ | — | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| ↳ | Close S02 and show S03 or the screen the sign-in started from<br>*Interface: LoginViewModel.effects* | Emit Navigate(route)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — | — |
| → Output State | S03 or the screen of the sign-in displayed | Mode SIGNED_IN, navigated away | — | — | — | Decision saved: (a) granted, (b) and (c) not granted | 3 consent rows (+ privacy mode) with decision times | — | — | — | — |

###### 3.1.10.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_002

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_002 — Record the consent choices   (Scenario: LD_ConsentPrivacy_UC_001_SC_MAIN_002)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=ConsentService · P5=MergeService · P6=AuthRepository · P7=ConsentStore · P8=AccountDao · P9=SyncEngine · P10=ReturnTargetStore · P11=AppDispatchers · P12=TimeSource
Input States: LoginScreen = Consent screen displayed, all switches not granted; LoginViewModel = Step CONSENT, mode CONSENT_PENDING; ConsentStore = No decision for the account; AuthRepository = Signed in
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the consent step of S02 is displayed with the three switches not granted |
| 2 | User | LoginScreen | turn on the switch of item (a) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SetConsent(VOICE_PROCESSING, true) |
| 2.1.1 | LoginViewModel | LoginViewModel | set consent.micAndSpeech = true; (b) and (c) stay off (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main |
| 4 | User | LoginScreen | confirm the consent choices | — | async |  | thread=Main |
| 4.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent ConfirmConsent |
| 4.1.1 | LoginViewModel | LoginViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | LoginViewModel | ConsentService | ConsentService.confirm(choice) | ConsentChoice → Result<Unit> | sync |  | main-safe |
| 4.1.2.1 | ConsentService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | id of the signed-in account |
| 4.1.2.2 | ConsentService | ConsentStore | ConsentStore.save(ownerId, choice) | String, ConsentChoice → Result<Unit> | sync |  |  |
| 4.1.2.2.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 4.1.2.2.2 | ConsentStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | decision time of each item |
| 4.1.2.2.3 | ConsentStore | AccountDao | AccountDao.upsertConsent(rows) | List<ConsentEntity> → Unit | sync |  | thread=Dispatchers.IO; rows: (a) granted, (b) not granted, (c) not granted, privacy mode ON; dirty = true for an account owner; Output: ConsentStore = Decision saved: (a) granted, (b) and (c) not granted; Output: AccountDao = 3 consent rows (+ privacy mode) with decision times |
| 4.1.2.3 | ConsentService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; the consent rows go to the server when online and not LIVE |
| 4.1.3 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe; the merge prompt comes after the consent decision; see LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| 4.1.4 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take() | — → NavTarget? | sync |  | null: the sign-in was not started from a gate, the Account section or S09; the target holds the route and the session id (A-F01-201) |
| 4.1.5 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal) | — | self |  |  |
| 5 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; Output: LoginScreen = S03 or the screen of the sign-in displayed; Output: LoginViewModel = Mode SIGNED_IN, navigated away |

#### 3.1.10.2 Alternate Scenario

##### 3.1.10.2.1 Restore the Stored Consent Decision

###### 3.1.10.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_003<br>
**Description:** The account already has a decision on the server; it is downloaded to the device, the consent screen is skipped and S03 opens. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | MergeService | NetworkMonitor | AuthRepository | ConsentStore | AccountDao | SyncEngine | ReturnTargetStore | UserTableDao | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Code entry displayed | — | — | — | — | Signed out | No decision on the device | — | — | — | — | 3 consent rows of the account |
| 1. Submit the code | Capture the submit and send the SubmitCode event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 2. Send the code to the service | — | Submit the email address and the typed code<br>*Interface: SignInService.verifyEmailCode* | Check the network, verify the code and decide the next step<br>*Interface: SignInService.verifyEmailCode* | — | — | — | — | — | — | — | — | — |
| 3. Check the network | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — |
| 4. Verify the code | — | — | Ask to verify the one-time code<br>*Interface: AuthRepository.verifyEmailCode* | — | — | Verify the code and store the new session<br>*Interface: AuthRepository.verifyEmailCode* | — | — | — | — | — | — |
| 5. Look for a stored decision on the device | — | — | Ask whether the account has a local consent decision<br>*Interface: ConsentStore.hasDecision* | — | — | — | Check the consent rows of the account on the device<br>*Interface: ConsentStore.hasDecision* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the consent rows of the owner<br>*Interface: AccountDao.consentRows* | Return the rows of the owner<br>*Interface: AccountDao.consentRows* | — | — | — | — |
| 6. Ask the server for a stored decision | — | — | Ask to restore the consent decision of the account<br>*Interface: SyncEngine.restoreConsent* | — | — | — | — | — | Pull the consent rows of the account from the server<br>*Interface: SyncEngine.restoreConsent* | — | — | — |
| ↳ | — | — | — | — | — | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | — | — | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | — | — | — | — | — | — | — | Apply the downloaded rows<br>*Interface: UserTableDao.applyRemote* | — | Write the rows that are newer than the local copy<br>*Interface: UserTableDao.applyRemote* | — |
| ↳ | — | — | — | — | — | — | — | — | rows were applied: return a successful Result with true (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | a decision was restored: NextStep = DESTINATION (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 7. Leave S02 | — | Arm the merge prompt after the consent step<br>*Interface: MergeService.armPrompt* | — | Count the ownerless records and show the prompt when there are some<br>*Interface: MergeService.armPrompt* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask for the target to return to<br>*Interface: ReturnTargetStore.take* | — | — | — | — | — | — | — | Return the kept NavTarget once and forget it<br>*Interface: ReturnTargetStore.take* | — | — |
| ↳ | — | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Close S02 without the consent screen and show S03 or the screen the sign-in started from<br>*Interface: LoginViewModel.effects* | Emit Navigate(route)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 8. Apply the restored values | — | — | — | — | — | — | Receive the restored rows of the owner<br>*Interface: AccountDao.observeConsent* | Re-emit the consent rows after the write<br>*Interface: AccountDao.observeConsent* | — | — | — | — |
| ↳ | — | — | — | — | — | — | map the rows to ConsentState: the stored value of each of the 3 items is restored (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | S03 or the screen of the sign-in displayed, no consent screen | Mode SIGNED_IN | — | — | — | — | Stored values of (a), (b) and (c) restored on the device | — | — | — | Consent rows of the account written | — |

###### 3.1.10.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_003

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_003 — Restore the stored consent decision   (Scenario: LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=MergeService · P6=NetworkMonitor · P7=AuthRepository · P8=ConsentStore · P9=AccountDao · P10=SyncEngine · P11=ReturnTargetStore · P12=UserTableDao · P13=Supabase
Input States: LoginScreen = Code entry displayed; AuthRepository = Signed out; ConsentStore = No decision on the device; Supabase = 3 consent rows of the account
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open on the code entry and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the correct one-time code | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitCode |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.verifyEmailCode(email, code) | String, String → Result<SignInOutcome> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.verifyEmailCode(email, code) | String, String → Result<SignedInUser> | sync |  | the session is stored as in LD_AccountAuth_UC_001_SC_MAIN_002 |
| 2.1.2.3 | SignInService | ConsentStore | ConsentStore.hasDecision(ownerId) | String → Boolean | sync |  | value false: the account has no decision on this device |
| 2.1.2.3.1 | ConsentStore | AccountDao | AccountDao.consentRows(ownerId) | String → List<ConsentEntity> | sync |  | thread=Dispatchers.IO; no consent row for this account on this device yet |
| 2.1.2.4 | SignInService | SyncEngine | SyncEngine.restoreConsent(ownerId) | String → Result<Boolean> | sync |  |  |
| 2.1.2.4.1 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the new session |
| 2.1.2.4.2 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | 3 consent rows of the account come back |
| 2.1.2.4.3 | SyncEngine | UserTableDao | UserTableDao.applyRemote(table, rows) | String, List<SyncRow> → Int | sync |  | thread=Dispatchers.IO; the rows of consent_records are written to the device; Output: UserTableDao = Consent rows of the account written |
| 2.1.2.4.4 | SyncEngine | SyncEngine | rows were applied: return a successful Result with true (internal) | — | self |  |  |
| 2.1.2.5 | SignInService | SignInService | a decision was restored: NextStep = DESTINATION (internal) | — | self |  |  |
| 2.1.3 | LoginViewModel | MergeService | MergeService.armPrompt() | — → Unit | sync |  | main-safe; see LD_AccountAuth_UC_005_SC_ALTERNATE_001 |
| 2.1.4 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take() | — → NavTarget? | sync |  | null: the sign-in was not started from a gate, the Account section or S09; the target holds the route and the session id (A-F01-201) |
| 2.1.5 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = target.route, sessionId = target.sessionId), or Navigate(route = sessions) when the target is null (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; Output: LoginScreen = S03 or the screen of the sign-in displayed, no consent screen; Output: LoginViewModel = Mode SIGNED_IN |
| 4 | AccountDao | ConsentStore | AccountDao.observeConsent(ownerId) | String → List<ConsentEntity> | async |  | thread=Dispatchers.IO |
| 4.1 | ConsentStore | ConsentStore | map the rows to ConsentState: the stored value of each of the 3 items is restored (internal) | — | self |  | Output: ConsentStore = Stored values of (a), (b) and (c) restored on the device |

##### 3.1.10.2.2 Show the Consent Screen to a Guest Before the First Use of the Microphone

###### 3.1.10.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_004<br>
**Description:** A guest with no decision starts a feature that needs the microphone; the consent screen opens and neither the microphone nor ASR starts. Trigger: Touch

| Step | AppNavHost | LoginScreen | PreLiveViewModel | LoginViewModel | ConsentStore | ReturnTargetStore | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | — | Not displayed | S09 for a guest, microphone not yet used | — | No decision for the owner guest | — | — |
| 1. Start the microphone feature | — | — | Ask whether the owner has decided on consent<br>*Interface: ConsentStore.decided* | — | Publish true when the owner has any consent row<br>*Interface: ConsentStore.decided* | — | — |
| 2. Hold back the microphone and ASR | — | — | no decision yet: do not request the microphone permission and do not start ASR (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | build Navigate(route = login?step=consent) (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Open the consent screen | show S02 on the consent step (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Collect the UiState and render it<br>*Interface: LoginViewModel.uiState* | — | Publish the UiState<br>*Interface: LoginViewModel.uiState* | — | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* |
| 4. Build the initial consent state | — | — | — | initial UiState: step = CONSENT, switches (a), (b) and (c) not granted (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Collect the one-shot effects<br>*Interface: LoginViewModel.effects* | — | Provide the effect stream<br>*Interface: LoginViewModel.effects* | — | — | — |
| 5. Show the consent screen | — | Render the consent screen with 3 switches not granted; the microphone is not on and ASR is not started<br>*Interface: LoginViewModel.uiState* | — | Publish the UiState with step CONSENT<br>*Interface: LoginViewModel.uiState* | — | — | — |
| ↳ | — | — | Hand over the target to return to after the consent step<br>*Interface: ReturnTargetStore.remember* | — | — | Keep the target in memory, not persisted<br>*Interface: ReturnTargetStore.remember* | — |
| → Output State | S02 on the consent step | Consent screen displayed, 3 switches not granted | Waiting for the decision, microphone and ASR not started | — | — | — | — |

###### 3.1.10.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_004

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_004 — Show the consent screen to a guest before the first microphone use   (Scenario: LD_ConsentPrivacy_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=AppNavHost · P4=LoginScreen · P5=PreLiveViewModel · P6=LoginViewModel · P7=ConsentStore · P8=ReturnTargetStore · P9=AppDispatchers
Input States: PreLiveViewModel = S09 for a guest, microphone not yet used; ConsentStore = No decision for the owner guest; LoginScreen = Not displayed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S09 is open for a guest and the collectors of the initialization sequence are registered |
| 2 | User | PreLiveViewModel | start the precheck that needs the microphone (S09, owned by F10) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PreLiveViewModel | ConsentStore | ConsentStore.decided() | — → StateFlow<Boolean> | sync |  | value false: the owner guest has no consent row |
| 2.2 | PreLiveViewModel | PreLiveViewModel | no decision yet: do not request the microphone permission and do not start ASR (internal) | — | self | alt [not decided] |  |
| 2.2.1 | PreLiveViewModel | ReturnTargetStore | ReturnTargetStore.remember(target) | NavTarget → Unit | sync |  | NavTarget("prelive", sessionId) kept in memory only: after the consent step S02 opens S09 again (A-F01-201); Output: ReturnTargetStore = Target prelive kept in memory |
| 2.2.2 | PreLiveViewModel | PreLiveViewModel | build Navigate(route = login?step=consent) (internal) | — | self |  | Output: PreLiveViewModel = Waiting for the decision, microphone and ASR not started |
| 2.2.3 | — | — | — | — | — | else [decided] | the precheck continues; see LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002 |
| 2.2.4 | — | — | — | — | — | end |  |
| 3 | System | AppNavHost | the Navigate effect is handled: navigate to route login?step=consent | — | async |  | thread=Main |
| 3.1 | AppNavHost | AppNavHost | show S02 on the consent step (internal) | — | self |  | Output: AppNavHost = S02 on the consent step |
| 4 | System | LoginScreen | S02 enters the composition on the consent step | — | async |  | thread=Main |
| 4.1 | LoginScreen | LoginViewModel | LoginViewModel.uiState() | — → StateFlow<LoginUiState> | sync |  |  |
| 4.1.1 | LoginViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for the UiState |
| 4.1.2 | LoginViewModel | LoginViewModel | initial UiState: step = CONSENT, switches (a), (b) and (c) not granted (internal) | — | self |  |  |
| 4.2 | LoginScreen | LoginViewModel | LoginViewModel.effects() | — → Flow<LoginUiEffect> | sync |  | collector registered (architectural subscription) |
| 5 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Consent screen displayed, 3 switches not granted |

##### 3.1.10.2.3 Record the Consent Choices of a Guest on the Device Only

###### 3.1.10.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_005<br>
**Description:** The guest confirms with only item (a) on; the rows stay on the device with the owner guest and nothing is sent. Trigger: Touch

| Step | LoginScreen | LoginViewModel | ConsentService | AuthRepository | ConsentStore | AccountDao | SyncEngine | ReturnTargetStore | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Consent screen displayed, item (a) on | Step CONSENT, mode GUEST | — | Guest mode | No decision for the owner guest | — | — | — | — | — |
| 1. Confirm the choices | Capture the action and send the ConfirmConsent event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Submit the three consent choices<br>*Interface: ConsentService.confirm* | Save the decision of the current owner and request a sync<br>*Interface: ConsentService.confirm* | — | — | — | — | — | — | — |
| 2. Read the owner | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| 3. Save the rows on the device | — | — | Save the three consent choices<br>*Interface: ConsentStore.save* | — | Write one row per item with the decision time<br>*Interface: ConsentStore.save* | — | — | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | Write the consent rows<br>*Interface: AccountDao.upsertConsent* | Insert or update the rows, dirty = true for an account owner<br>*Interface: AccountDao.upsertConsent* | — | — | — | — |
| 4. Send nothing | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — | — |
| 5. Continue with the waiting feature | — | Ask for the target to return to<br>*Interface: ReturnTargetStore.take* | — | — | — | — | — | Return the kept NavTarget once and forget it<br>*Interface: ReturnTargetStore.take* | — | — |
| ↳ | — | clear busy and build Navigate(route = the waiting feature) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Close the consent screen and continue with the waiting feature<br>*Interface: LoginViewModel.effects* | Emit Navigate(prelive)<br>*Interface: LoginViewModel.effects* | — | — | — | — | — | — | — | — |
| → Output State | Waiting feature displayed | Mode GUEST | — | — | Guest decision saved: (a) granted, (b) and (c) not granted | Consent rows with owner guest, not marked pending upload | No request sent | — | — | — |

###### 3.1.10.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_005

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_005 — Record the consent choices of a guest on the device only   (Scenario: LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=ConsentService · P5=AuthRepository · P6=ConsentStore · P7=AccountDao · P8=SyncEngine · P9=ReturnTargetStore · P10=AppDispatchers · P11=TimeSource
Input States: LoginScreen = Consent screen displayed, item (a) on; LoginViewModel = Step CONSENT, mode GUEST; AuthRepository = Guest mode; ConsentStore = No decision for the owner guest
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the consent screen is displayed for a guest, item (a) is on |
| 2 | User | LoginScreen | confirm the consent choices | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent ConfirmConsent |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | ConsentService | ConsentService.confirm(choice) | ConsentChoice → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | ConsentService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest |
| 2.1.2.2 | ConsentService | ConsentStore | ConsentStore.save(ownerId, choice) | String, ConsentChoice → Result<Unit> | sync |  |  |
| 2.1.2.2.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.1.2.2.2 | ConsentStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | decision time of each item |
| 2.1.2.2.3 | ConsentStore | AccountDao | AccountDao.upsertConsent(rows) | List<ConsentEntity> → Unit | sync |  | thread=Dispatchers.IO; rows with owner guest: (a) granted, (b) and (c) not granted; dirty = false, no account owner; Output: ConsentStore = Guest decision saved: (a) granted, (b) and (c) not granted; Output: AccountDao = Consent rows with owner guest, not marked pending upload |
| 2.1.2.3 | ConsentService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; no-op for the owner guest: no request and no pending-upload mark; Output: SyncEngine = No request sent |
| 2.1.3 | LoginViewModel | ReturnTargetStore | ReturnTargetStore.take() | — → NavTarget? | sync |  | NavTarget("prelive", sessionId): the feature that was waiting for the decision (A-F01-201) |
| 2.1.4 | LoginViewModel | LoginViewModel | clear busy and build Navigate(route = the waiting feature) (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.effects() | — → LoginUiEffect | async |  | thread=Main; Output: LoginScreen = Waiting feature displayed; Output: LoginViewModel = Mode GUEST |

##### 3.1.10.2.4 Show the Account Consent Screen Without Carrying Over the Decision of the Guest

###### 3.1.10.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_006<br>
**Description:** The account has no decision but the guest has one; the account consent screen shows all switches not granted and the guest rows stay untouched. Trigger: Touch

| Step | LoginScreen | LoginViewModel | SignInService | NetworkMonitor | AuthRepository | ConsentStore | AccountDao | SyncEngine | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Code entry displayed | — | — | — | Signed out | Account: no decision. Guest: decision stored | Consent rows of the owner guest stored | — | — |
| 1. Submit the code | Capture the submit and send the SubmitCode event<br>*Interface: LoginViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: LoginViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy and clear the error key (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Send the code to the service | — | Submit the email address and the typed code<br>*Interface: SignInService.verifyEmailCode* | Check the network, verify the code and decide the next step<br>*Interface: SignInService.verifyEmailCode* | — | — | — | — | — | — |
| 3. Check the network | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 4. Verify the code | — | — | Ask to verify the one-time code<br>*Interface: AuthRepository.verifyEmailCode* | — | Verify the code and store the new session<br>*Interface: AuthRepository.verifyEmailCode* | — | — | — | — |
| 5. Look for a stored decision on the device | — | — | Ask whether the account has a local consent decision<br>*Interface: ConsentStore.hasDecision* | — | — | Check the consent rows of the account on the device<br>*Interface: ConsentStore.hasDecision* | — | — | — |
| ↳ | — | — | — | — | — | Read the consent rows of the owner<br>*Interface: AccountDao.consentRows* | Return the rows of the owner<br>*Interface: AccountDao.consentRows* | — | — |
| 6. Ask the server for a stored decision | — | — | Ask to restore the consent decision of the account<br>*Interface: SyncEngine.restoreConsent* | — | — | — | — | Pull the consent rows of the account from the server<br>*Interface: SyncEngine.restoreConsent* | — |
| ↳ | — | — | — | — | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | — |
| ↳ | — | — | — | — | — | — | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | — | — | — | — | — | — | no row came back: return a successful Result with false (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | the account has no decision: NextStep = CONSENT; the guest decision is not used (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 7. Show the account consent step | — | set step = CONSENT with all three switches not granted, never copied from the guest rows, and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Render the consent screen of the account with 3 switches not granted<br>*Interface: LoginViewModel.uiState* | Publish the UiState with step CONSENT<br>*Interface: LoginViewModel.uiState* | — | — | — | — | — | — | — |
| → Output State | Consent screen displayed, 3 switches not granted | Step CONSENT, mode CONSENT_PENDING | — | — | — | No decision for the account until confirmed | Guest rows unchanged, no row of the account created | — | — |

###### 3.1.10.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_001_SQ_006

#### Sequence: LD_ConsentPrivacy_UC_001_SQ_006 — Show the account consent screen without carrying over the guest decision   (Scenario: LD_ConsentPrivacy_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=LoginScreen · P3=LoginViewModel · P4=SignInService · P5=NetworkMonitor · P6=AuthRepository · P7=ConsentStore · P8=AccountDao · P9=SyncEngine · P10=Supabase
Input States: LoginScreen = Code entry displayed; ConsentStore = Account: no decision. Guest: decision stored; AccountDao = Consent rows of the owner guest stored; AuthRepository = Signed out
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S02 is open on the code entry and the collectors of the initialization sequence are registered |
| 2 | User | LoginScreen | submit the correct one-time code | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | LoginScreen | LoginViewModel | LoginViewModel.onEvent(event) | LoginUiEvent → Unit | sync |  | UiEvent SubmitCode |
| 2.1.1 | LoginViewModel | LoginViewModel | set busy and clear the error key (internal) | — | self |  |  |
| 2.1.2 | LoginViewModel | SignInService | SignInService.verifyEmailCode(email, code) | String, String → Result<SignInOutcome> | sync |  | main-safe |
| 2.1.2.1 | SignInService | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true |
| 2.1.2.2 | SignInService | AuthRepository | AuthRepository.verifyEmailCode(email, code) | String, String → Result<SignedInUser> | sync |  | the session is stored as in LD_AccountAuth_UC_001_SC_MAIN_002 |
| 2.1.2.3 | SignInService | ConsentStore | ConsentStore.hasDecision(ownerId) | String → Boolean | sync |  | value false: the account has no decision on this device |
| 2.1.2.3.1 | ConsentStore | AccountDao | AccountDao.consentRows(ownerId) | String → List<ConsentEntity> | sync |  | thread=Dispatchers.IO; only rows of the account are read: the rows of the owner guest are not read and stay unchanged; Output: AccountDao = Guest rows unchanged, no row of the account created; Output: ConsentStore = No decision for the account until confirmed |
| 2.1.2.4 | SignInService | SyncEngine | SyncEngine.restoreConsent(ownerId) | String → Result<Boolean> | sync |  |  |
| 2.1.2.4.1 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the new session |
| 2.1.2.4.2 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | consent rows of the account: none on the server |
| 2.1.2.4.3 | SyncEngine | SyncEngine | no row came back: return a successful Result with false (internal) | — | self |  |  |
| 2.1.2.5 | SignInService | SignInService | the account has no decision: NextStep = CONSENT; the guest decision is not used (internal) | — | self |  |  |
| 2.1.3 | LoginViewModel | LoginViewModel | set step = CONSENT with all three switches not granted, never copied from the guest rows, and clear busy (internal) | — | self |  |  |
| 3 | LoginViewModel | LoginScreen | LoginViewModel.uiState() | — → LoginUiState | async |  | thread=Main; Output: LoginScreen = Consent screen displayed, 3 switches not granted; Output: LoginViewModel = Step CONSENT, mode CONSENT_PENDING |

#### 3.1.10.3 Edge Scenario

*None defined.*

#### 3.1.10.4 Exception Scenario

*None defined.*

---

### 3.1.11 ConsentPrivacy – Withdraw a Consent Item

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ConsentPrivacy_UC_002<br>
**Description:** The SW shall let the user withdraw each consent item separately in S12 and shall stop the processing that the item allowed.

#### 3.1.11.1 Main Scenario

##### 3.1.11.1.1 Withdraw the Transcript Storage Consent

###### 3.1.11.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_001<br>
**Description:** The user turns off item (b); the decision is recorded, every stored transcript is deleted and no later session stores one. Trigger: Touch

| Step | PrivacySection | PrivacyViewModel | ConsentService | ConsentStore | AccountDao | TranscriptRepository | SyncEngine | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Switch (b) on | Consent (b) granted, not busy | — | (b) granted | — | Transcripts stored on the device | — | — | — |
| 1. Turn off switch (b) | Capture the action and send the ToggleConsent event<br>*Interface: PrivacyViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: PrivacyViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Ask to withdraw one consent item<br>*Interface: ConsentService.withdraw* | Record the withdrawal and stop what the item allowed<br>*Interface: ConsentService.withdraw* | — | — | — | — | — | — |
| 2. Record the withdrawal | — | — | Record the withdrawal of one item<br>*Interface: ConsentStore.withdraw* | Write the item as not granted with the decision time<br>*Interface: ConsentStore.withdraw* | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Write the consent rows<br>*Interface: AccountDao.upsertConsent* | Insert or update the rows, dirty = true for an account owner<br>*Interface: AccountDao.upsertConsent* | — | — | — | — |
| 3. Delete the stored transcripts | — | — | Ask to delete every stored transcript<br>*Interface: TranscriptRepository.deleteAll* | — | — | Delete the transcript rows of the device<br>*Interface: TranscriptRepository.deleteAll* | — | — | — |
| ↳ | — | — | — | — | Delete the rows of the owner, or all rows when null<br>*Interface: AccountDao.deleteTranscripts* | Delete the transcript rows<br>*Interface: AccountDao.deleteTranscripts* | — | — | — |
| 4. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 5. Show the new state | — | Receive the new consent state<br>*Interface: ConsentStore.state* | — | Publish the ConsentState with transcriptStorage false<br>*Interface: ConsentStore.state* | — | — | — | — | — |
| ↳ | Render switch (b) off<br>*Interface: PrivacyViewModel.uiState* | Publish the UiState with (b) off<br>*Interface: PrivacyViewModel.uiState* | — | — | — | — | — | — | — |
| 6. Store no transcript later | — | — | — | — | — | later final texts are refused because transcriptStorage is false: record returns false (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Switch (b) off | (b) not granted, not busy | — | (b) not granted | — | No transcript on the device, none stored later | — | — | — |

###### 3.1.11.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_001

#### Sequence: LD_ConsentPrivacy_UC_002_SQ_001 — Withdraw the transcript storage consent   (Scenario: LD_ConsentPrivacy_UC_002_SC_MAIN_001)
Participants: P1=User · P2=PrivacySection · P3=PrivacyViewModel · P4=ConsentService · P5=ConsentStore · P6=AccountDao · P7=TranscriptRepository · P8=SyncEngine · P9=AppDispatchers · P10=TimeSource
Input States: PrivacySection = Switch (b) on; PrivacyViewModel = Consent (b) granted, not busy; TranscriptRepository = Transcripts stored on the device; ConsentStore = (b) granted
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open with the privacy section displayed |
| 2 | User | PrivacySection | turn off the switch of item (b) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent(event) | PrivacyUiEvent → Unit | sync |  | UiEvent ToggleConsent(TRANSCRIPT_STORAGE, false) |
| 2.1.1 | PrivacyViewModel | PrivacyViewModel | set busy (internal) | — | self |  |  |
| 2.1.2 | PrivacyViewModel | ConsentService | ConsentService.withdraw(item) | ConsentItem → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | ConsentService | ConsentStore | ConsentStore.withdraw(item) | ConsentItem → Result<Unit> | sync |  |  |
| 2.1.2.1.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.1.2.1.2 | ConsentStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | decision time of the item |
| 2.1.2.1.3 | ConsentStore | AccountDao | AccountDao.upsertConsent(rows) | List<ConsentEntity> → Unit | sync |  | thread=Dispatchers.IO; the row of the item becomes not granted with the new decision time; dirty = true for an account owner |
| 2.1.2.2 | ConsentService | TranscriptRepository | TranscriptRepository.deleteAll() | — → Int | sync |  |  |
| 2.1.2.2.1 | TranscriptRepository | AccountDao | AccountDao.deleteTranscripts(ownerId) | String? → Int | sync |  | thread=Dispatchers.IO; ownerId = null: every transcript row on the device; the violation events are kept |
| 2.1.2.3 | ConsentService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; no-op for a guest, offline or LIVE |
| 2.1.3 | PrivacyViewModel | PrivacyViewModel | clear busy (internal) | — | self |  |  |
| 3 | ConsentStore | PrivacyViewModel | ConsentStore.state() | — → ConsentState | async |  | thread=Main; Output: ConsentStore = (b) not granted |
| 3.1 | PrivacyViewModel | PrivacySection | PrivacyViewModel.uiState() | — → PrivacyUiState | async |  | thread=Main; Output: PrivacySection = Switch (b) off; Output: PrivacyViewModel = (b) not granted, not busy |
| 4 | TranscriptRepository | TranscriptRepository | later final texts are refused because transcriptStorage is false: record returns false (internal) | — | self |  | Output: TranscriptRepository = No transcript on the device, none stored later |

#### 3.1.11.2 Alternate Scenario

##### 3.1.11.2.1 Withdraw the Anonymous Telemetry Consent

###### 3.1.11.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_002<br>
**Description:** The user turns off item (c); the decision is recorded, the queued events and the install id are discarded and nothing is sent later. Trigger: Touch

| Step | PrivacySection | PrivacyViewModel | ConsentService | ConsentStore | AccountDao | TelemetryQueue | AccountPrefs | SyncEngine | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Switch (c) on | Consent (c) granted | — | (c) granted | — | Queued events and an install id exist | — | — | — | — |
| 1. Turn off switch (c) | Capture the action and send the ToggleConsent event<br>*Interface: PrivacyViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: PrivacyViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask to withdraw one consent item<br>*Interface: ConsentService.withdraw* | Record the withdrawal and stop what the item allowed<br>*Interface: ConsentService.withdraw* | — | — | — | — | — | — | — |
| 2. Record the withdrawal | — | — | Record the withdrawal of one item<br>*Interface: ConsentStore.withdraw* | Write the item as not granted with the decision time<br>*Interface: ConsentStore.withdraw* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Write the consent rows<br>*Interface: AccountDao.upsertConsent* | Insert or update the rows, dirty = true for an account owner<br>*Interface: AccountDao.upsertConsent* | — | — | — | — | — |
| 3. Discard the queue and the install id | — | — | Ask to discard the queued events<br>*Interface: TelemetryQueue.discardAll* | — | — | Delete the queue and the anonymous install id<br>*Interface: TelemetryQueue.discardAll* | — | — | — | — |
| ↳ | — | — | — | — | Delete all telemetry rows<br>*Interface: AccountDao.clearTelemetry* | Delete every queued event<br>*Interface: AccountDao.clearTelemetry* | — | — | — | — |
| ↳ | — | — | — | — | — | Delete the anonymous install id<br>*Interface: AccountPrefs.deleteInstallId* | Remove the stored id<br>*Interface: AccountPrefs.deleteInstallId* | — | — | — |
| 4. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 5. Stop queueing events | — | — | — | Publish the ConsentState with telemetry false<br>*Interface: ConsentStore.state* | — | Receive the new consent state<br>*Interface: ConsentStore.state* | — | — | — | — |
| ↳ | — | — | — | — | — | (c) is not granted: record drops every event, nothing is queued or sent (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Receive the new consent state<br>*Interface: ConsentStore.state* | — | Publish the ConsentState with telemetry false<br>*Interface: ConsentStore.state* | — | — | — | — | — | — |
| ↳ | Render switch (c) off<br>*Interface: PrivacyViewModel.uiState* | Publish the UiState with (c) off<br>*Interface: PrivacyViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | Switch (c) off | (c) not granted | — | (c) not granted | — | Queue empty, install id deleted, no event queued | — | — | — | — |

###### 3.1.11.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_002

#### Sequence: LD_ConsentPrivacy_UC_002_SQ_002 — Withdraw the anonymous telemetry consent   (Scenario: LD_ConsentPrivacy_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=PrivacySection · P3=PrivacyViewModel · P4=ConsentService · P5=ConsentStore · P6=AccountDao · P7=TelemetryQueue · P8=AccountPrefs · P9=SyncEngine · P10=AppDispatchers · P11=TimeSource
Input States: PrivacySection = Switch (c) on; PrivacyViewModel = Consent (c) granted; TelemetryQueue = Queued events and an install id exist; ConsentStore = (c) granted
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open with the privacy section displayed |
| 2 | User | PrivacySection | turn off the switch of item (c) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent(event) | PrivacyUiEvent → Unit | sync |  | UiEvent ToggleConsent(TELEMETRY, false) |
| 2.1.1 | PrivacyViewModel | PrivacyViewModel | set busy (internal) | — | self |  |  |
| 2.1.2 | PrivacyViewModel | ConsentService | ConsentService.withdraw(item) | ConsentItem → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | ConsentService | ConsentStore | ConsentStore.withdraw(item) | ConsentItem → Result<Unit> | sync |  |  |
| 2.1.2.1.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.1.2.1.2 | ConsentStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | decision time of the item |
| 2.1.2.1.3 | ConsentStore | AccountDao | AccountDao.upsertConsent(rows) | List<ConsentEntity> → Unit | sync |  | thread=Dispatchers.IO; the row of the item becomes not granted with the new decision time; dirty = true for an account owner |
| 2.1.2.2 | ConsentService | TelemetryQueue | TelemetryQueue.discardAll() | — → Int | sync |  |  |
| 2.1.2.2.1 | TelemetryQueue | AccountDao | AccountDao.clearTelemetry() | — → Int | sync |  | thread=Dispatchers.IO; every queued event is deleted |
| 2.1.2.2.2 | TelemetryQueue | AccountPrefs | AccountPrefs.deleteInstallId() | — → Unit | sync |  | the anonymous install id is deleted |
| 2.1.2.3 | ConsentService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; no-op for a guest, offline or LIVE |
| 2.1.3 | PrivacyViewModel | PrivacyViewModel | clear busy (internal) | — | self |  |  |
| 3 | ConsentStore | TelemetryQueue | ConsentStore.state() | — → ConsentState | async |  | thread=Dispatchers.IO; collector registered by the initialization sequence |
| 3.1 | TelemetryQueue | TelemetryQueue | (c) is not granted: record drops every event, nothing is queued or sent (internal) | — | self |  | Output: TelemetryQueue = Queue empty, install id deleted, no event queued |
| 4 | ConsentStore | PrivacyViewModel | ConsentStore.state() | — → ConsentState | async |  | thread=Main; Output: ConsentStore = (c) not granted |
| 4.1 | PrivacyViewModel | PrivacySection | PrivacyViewModel.uiState() | — → PrivacyUiState | async |  | thread=Main; Output: PrivacySection = Switch (c) off; Output: PrivacyViewModel = (c) not granted |

##### 3.1.11.2.2 Withdraw the Voice Processing Consent

###### 3.1.11.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_003<br>
**Description:** The user turns off item (a); only the decision is recorded, data is kept and ASR is not started in later sessions. Trigger: Touch

| Step | PrivacySection | PrivacyViewModel | ConsentService | LiveEngine | ConsentStore | AccountDao | SyncEngine | AsrEngine | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Switch (a) on | Consent (a) granted | — | No session LIVE | (a) granted | — | — | — | — | — |
| 1. Turn off switch (a) | Capture the action and send the ToggleConsent event<br>*Interface: PrivacyViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: PrivacyViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask to withdraw one consent item<br>*Interface: ConsentService.withdraw* | Record the withdrawal and stop what the item allowed<br>*Interface: ConsentService.withdraw* | — | — | — | — | — | — | — |
| 2. Record the withdrawal | — | — | Record the withdrawal of one item<br>*Interface: ConsentStore.withdraw* | — | Write the item as not granted with the decision time<br>*Interface: ConsentStore.withdraw* | — | — | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | — | Write the consent rows<br>*Interface: AccountDao.upsertConsent* | Insert or update the rows, dirty = true for an account owner<br>*Interface: AccountDao.upsertConsent* | — | — | — | — |
| 3. Request the upload | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — | — |
| ↳ | — | clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 4. Show the new state | — | Receive the new consent state<br>*Interface: ConsentStore.state* | — | — | Publish the ConsentState with micAndSpeech false<br>*Interface: ConsentStore.state* | — | — | — | — | — |
| ↳ | Render switch (a) off<br>*Interface: PrivacyViewModel.uiState* | Publish the UiState with (a) off<br>*Interface: PrivacyViewModel.uiState* | — | — | — | — | — | — | — | — |
| 5. Start no ASR in a later session | — | — | — | Read the consent state before starting ASR<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — | — |
| ↳ | — | — | — | start ASR only when micAndSpeech is true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | Start the ASR engine<br>*Interface: AsrEngine.start* | — | — | — | Start recognition<br>*Interface: AsrEngine.start* | — | — |
| ↳ | — | — | — | do not start ASR (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Switch (a) off | (a) not granted | — | ASR not started | (a) not granted | — | — | — | — | — |

###### 3.1.11.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_002_SQ_003

#### Sequence: LD_ConsentPrivacy_UC_002_SQ_003 — Withdraw the voice processing consent   (Scenario: LD_ConsentPrivacy_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=PrivacySection · P4=PrivacyViewModel · P5=ConsentService · P6=LiveEngine · P7=ConsentStore · P8=AccountDao · P9=SyncEngine · P10=AsrEngine · P11=AppDispatchers · P12=TimeSource
Input States: PrivacySection = Switch (a) on; PrivacyViewModel = Consent (a) granted; ConsentStore = (a) granted; LiveEngine = No session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open with the privacy section displayed |
| 2 | User | PrivacySection | turn off the switch of item (a) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent(event) | PrivacyUiEvent → Unit | sync |  | UiEvent ToggleConsent(VOICE_PROCESSING, false) |
| 2.1.1 | PrivacyViewModel | PrivacyViewModel | set busy (internal) | — | self |  |  |
| 2.1.2 | PrivacyViewModel | ConsentService | ConsentService.withdraw(item) | ConsentItem → Result<Unit> | sync |  | main-safe |
| 2.1.2.1 | ConsentService | ConsentStore | ConsentStore.withdraw(item) | ConsentItem → Result<Unit> | sync |  |  |
| 2.1.2.1.1 | ConsentStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.1.2.1.2 | ConsentStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | decision time of the item |
| 2.1.2.1.3 | ConsentStore | AccountDao | AccountDao.upsertConsent(rows) | List<ConsentEntity> → Unit | sync |  | thread=Dispatchers.IO; the row of the item becomes not granted with the new decision time; dirty = true for an account owner |
| 2.1.2.2 | ConsentService | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; no-op for a guest, offline or LIVE |
| 2.1.3 | PrivacyViewModel | PrivacyViewModel | clear busy (internal) | — | self |  |  |
| 3 | ConsentStore | PrivacyViewModel | ConsentStore.state() | — → ConsentState | async |  | thread=Main |
| 3.1 | PrivacyViewModel | PrivacySection | PrivacyViewModel.uiState() | — → PrivacyUiState | async |  | thread=Main; Output: PrivacySection = Switch (a) off; Output: PrivacyViewModel = (a) not granted |
| 4 | System | LiveEngine | a later session is prepared (F10) | — | async |  | thread=Main |
| 4.1 | LiveEngine | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | micAndSpeech = false; Output: ConsentStore = (a) not granted |
| 4.2 | LiveEngine | LiveEngine | start ASR only when micAndSpeech is true (internal) | — | self | alt [micAndSpeech granted] |  |
| 4.2.1 | LiveEngine | AsrEngine | AsrEngine.start(config) | AsrConfig → Result<Unit> | sync |  | not taken: (a) is withdrawn |
| 4.2.2 | — | — | — | — | — | else [micAndSpeech withdrawn] | no ASR start; the sessions, scripts and other data of the owner are kept |
| 4.2.3 | LiveEngine | LiveEngine | do not start ASR (internal) | — | self |  | Output: LiveEngine = ASR not started |
| 4.2.4 | — | — | — | — | — | end |  |

#### 3.1.11.3 Edge Scenario

*None defined.*

#### 3.1.11.4 Exception Scenario

*None defined.*

---

### 3.1.12 ConsentPrivacy – Apply Privacy Mode to Live Data

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ConsentPrivacy_UC_003<br>
**Description:** The SW shall apply the privacy mode (default ON) and the consent for transcript storage to the data of a LIVE session so that no audio is ever stored and a transcript is stored only on the device when both conditions allow it.

#### 3.1.12.1 Main Scenario

##### 3.1.12.1.1 Store Only Violation Events While the Privacy Mode Is ON

###### 3.1.12.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_001<br>
**Description:** The live engine reports a violation of trị dứt điểm; one violation event is stored, no audio and no transcript. Trigger: System

| Step | LiveEngine | AsrEngine | TranscriptRepository | ConsentStore | ViolationLogger | ViolationRepository |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | LIVE, privacy mode ON | — | No transcript of the session | privacyMode = true | — | No event of the term |
| 1. Deliver the final text | Receive the final text and hand it to the transcript policy<br>*Interface: AsrEngine.finals* | Publish one final text<br>*Interface: AsrEngine.finals* | — | — | — | — |
| 2. Offer the text to the transcript policy | Offer the final text for storage<br>*Interface: TranscriptRepository.record* | — | Store the text only when the privacy mode is OFF and (b) is granted<br>*Interface: TranscriptRepository.record* | — | — | — |
| ↳ | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — |
| ↳ | — | — | the privacy mode is ON: store nothing and return false (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Store the violation event | — | — | — | — | Store one violation event<br>*Interface: ViolationRepository.insert* | Write the event: term, time, severity<br>*Interface: ViolationRepository.insert* |
| → Output State | LIVE, privacy mode ON | — | No transcript stored | — | — | One violation event: term, time, severity 3 |

###### 3.1.12.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_001

#### Sequence: LD_ConsentPrivacy_UC_003_SQ_001 — Store only violation events while the privacy mode is ON   (Scenario: LD_ConsentPrivacy_UC_003_SC_MAIN_001)
Participants: P1=System · P2=LiveEngine · P3=AsrEngine · P4=TranscriptRepository · P5=ConsentStore · P6=ViolationLogger · P7=ViolationRepository
Input States: LiveEngine = LIVE, privacy mode ON; TranscriptRepository = No transcript of the session; ConsentStore = privacyMode = true; ViolationRepository = No event of the term
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; a session is LIVE and the ASR engine is running |
| 2 | System | AsrEngine | the recognizer produces a final text containing trị dứt điểm | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 2.1 | AsrEngine | LiveEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=Dispatchers.IO |
| 2.1.1 | LiveEngine | TranscriptRepository | TranscriptRepository.record(sessionId, text, atMs) | String, String, Long → Boolean | sync |  | called for every final text, off the hot path of the Guardian; Output: LiveEngine = LIVE, privacy mode ON |
| 2.1.1.1 | TranscriptRepository | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | privacyMode = true |
| 2.1.1.2 | TranscriptRepository | TranscriptRepository | the privacy mode is ON: store nothing and return false (internal) | — | self | alt [privacy mode ON] | Output: TranscriptRepository = No transcript stored |
| 2.1.1.2.1 | — | — | — | — | — | else [privacy mode OFF] | see LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001 |
| 2.1.1.2.2 | — | — | — | — | — | end |  |
| 3 | System | ViolationLogger | LiveEngine reports the term trị dứt điểm to the violation logger (F08) | — | async |  | thread=Dispatchers.IO |
| 3.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | term, time in seconds and severity 3 only; no audio and no transcript; Output: ViolationRepository = One violation event: term, time, severity 3 |

#### 3.1.12.2 Alternate Scenario

##### 3.1.12.2.1 Store the Transcript on the Device When the Privacy Mode Is OFF and Consent (b) Is Granted

###### 3.1.12.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_002<br>
**Description:** A final text arrives with the privacy mode OFF and (b) granted; it is stored in the transcript of the session on the device only. Trigger: System

| Step | LiveEngine | AsrEngine | TranscriptRepository | ConsentStore | AccountDao | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | LIVE, privacy mode OFF | — | No transcript of the session yet | privacyMode = false, transcriptStorage = true | — | — | — |
| 1. Deliver the final text | Receive the final text and hand it to the transcript policy<br>*Interface: AsrEngine.finals* | Publish one final text<br>*Interface: AsrEngine.finals* | — | — | — | — | — |
| 2. Offer the text to the transcript policy | Offer the final text for storage<br>*Interface: TranscriptRepository.record* | — | Store the text only when the privacy mode is OFF and (b) is granted<br>*Interface: TranscriptRepository.record* | — | — | — | — |
| ↳ | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — |
| ↳ | — | — | both conditions allow storage: build the transcript row (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Write the row on the device | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | Insert one transcript row<br>*Interface: AccountDao.insertTranscript* | — | Write the row<br>*Interface: AccountDao.insertTranscript* | — | — |
| → Output State | LIVE, privacy mode OFF | — | Transcript row stored on the device only | — | One transcript row, no audio | — | — |

###### 3.1.12.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_002

#### Sequence: LD_ConsentPrivacy_UC_003_SQ_002 — Store the transcript on the device when the privacy mode is OFF and (b) is granted   (Scenario: LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveEngine · P3=AsrEngine · P4=TranscriptRepository · P5=ConsentStore · P6=AccountDao · P7=TimeSource · P8=AppDispatchers
Input States: LiveEngine = LIVE, privacy mode OFF; ConsentStore = privacyMode = false, transcriptStorage = true; TranscriptRepository = No transcript of the session yet
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; a session is LIVE and the ASR engine is running |
| 2 | System | AsrEngine | the recognizer produces a final text | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 2.1 | AsrEngine | LiveEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=Dispatchers.IO |
| 2.1.1 | LiveEngine | TranscriptRepository | TranscriptRepository.record(sessionId, text, atMs) | String, String, Long → Boolean | sync |  | called for every final text, off the hot path of the Guardian; Output: LiveEngine = LIVE, privacy mode OFF |
| 2.1.1.1 | TranscriptRepository | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | privacyMode = false and transcriptStorage = true |
| 2.1.1.2 | TranscriptRepository | TranscriptRepository | both conditions allow storage: build the transcript row (internal) | — | self | alt [privacy mode OFF and (b) granted] |  |
| 2.1.1.2.1 | TranscriptRepository | TimeSource | TimeSource.nowMs() | — → Long | sync |  | createdAt of the row |
| 2.1.1.2.2 | TranscriptRepository | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for Room work |
| 2.1.1.2.3 | TranscriptRepository | AccountDao | AccountDao.insertTranscript(entity) | TranscriptEntity → Unit | sync |  | thread=Dispatchers.IO; device only: the table is not in the synced list, so no transcript text goes to the server; no audio is stored; Output: TranscriptRepository = Transcript row stored on the device only; Output: AccountDao = One transcript row, no audio |
| 2.1.1.2.4 | — | — | — | — | — | else [a condition is missing] | store nothing; see LD_ConsentPrivacy_UC_003_SC_EDGE_001 |
| 2.1.1.2.5 | — | — | — | — | — | end |  |

#### 3.1.12.3 Edge Scenario

##### 3.1.12.3.1 Store No Transcript When the Privacy Mode Is OFF Without Consent (b)

###### 3.1.12.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_003_SC_EDGE_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_003<br>
**Description:** A final text arrives with the privacy mode OFF but (b) not granted; nothing is stored. Trigger: System

| Step | LiveEngine | AsrEngine | TranscriptRepository | ConsentStore |
| --- | --- | --- | --- | --- |
| Input State | LIVE, privacy mode OFF | — | No transcript of the session | privacyMode = false, transcriptStorage = false |
| 1. Deliver the final text | Receive the final text and hand it to the transcript policy<br>*Interface: AsrEngine.finals* | Publish one final text<br>*Interface: AsrEngine.finals* | — | — |
| 2. Offer the text to the transcript policy | Offer the final text for storage<br>*Interface: TranscriptRepository.record* | — | Store the text only when the privacy mode is OFF and (b) is granted<br>*Interface: TranscriptRepository.record* | — |
| ↳ | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* |
| ↳ | — | — | both conditions allow storage (internal)<br>*Interface: Not needed* | — |
| 3. Store nothing | — | — | store no transcript and no audio, return false; nothing is sent to the server (internal)<br>*Interface: Not needed* | — |
| → Output State | LIVE, privacy mode OFF | — | No transcript stored | — |

###### 3.1.12.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_003_SQ_003

#### Sequence: LD_ConsentPrivacy_UC_003_SQ_003 — Store no transcript when the privacy mode is OFF without consent (b)   (Scenario: LD_ConsentPrivacy_UC_003_SC_EDGE_001)
Participants: P1=System · P2=LiveEngine · P3=AsrEngine · P4=TranscriptRepository · P5=ConsentStore
Input States: LiveEngine = LIVE, privacy mode OFF; ConsentStore = privacyMode = false, transcriptStorage = false; TranscriptRepository = No transcript of the session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; a session is LIVE and the ASR engine is running |
| 2 | System | AsrEngine | the recognizer produces a final text | — | async |  | Trigger: System; thread=Dispatchers.IO |
| 2.1 | AsrEngine | LiveEngine | AsrEngine.finals() | — → AsrFinal | async |  | thread=Dispatchers.IO |
| 2.1.1 | LiveEngine | TranscriptRepository | TranscriptRepository.record(sessionId, text, atMs) | String, String, Long → Boolean | sync |  | called for every final text, off the hot path of the Guardian; Output: LiveEngine = LIVE, privacy mode OFF |
| 2.1.1.1 | TranscriptRepository | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | privacyMode = false and transcriptStorage = false |
| 2.1.1.2 | TranscriptRepository | TranscriptRepository | both conditions allow storage (internal) | — | self | alt [privacy mode OFF and (b) granted] |  |
| 2.1.1.2.1 | — | — | — | — | — | else [(b) not granted] | the privacy mode OFF alone is not enough: store nothing |
| 2.1.1.2.2 | TranscriptRepository | TranscriptRepository | store no transcript and no audio, return false; nothing is sent to the server (internal) | — | self |  | Output: TranscriptRepository = No transcript stored |
| 2.1.1.2.3 | — | — | — | — | — | end |  |

#### 3.1.12.4 Exception Scenario

*None defined.*

---

### 3.1.13 ConsentPrivacy – View Data-Processing Notice

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ConsentPrivacy_UC_004<br>
**Description:** The SW shall provide a data-processing notice screen reachable from S12 and the consent screen, together with separate switches to withdraw each consent item and, for a signed-in user, an entry to delete the account.

#### 3.1.13.1 Main Scenario

##### 3.1.13.1.1 Show the Data-Processing Notice From the Privacy Settings

###### 3.1.13.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_004_SQ_001<br>
**Description:** A signed-in user opens the notice; the screen is static text, the 3 switches and the entry Xóa tài khoản stay available. Trigger: Touch

| Step | PrivacySection | AccountSection | PrivacyViewModel | AuthRepository | ConsentStore |
| --- | --- | --- | --- | --- | --- |
| Input State | Privacy section displayed | — | Notice closed | Signed in | — |
| 1. Select the notice entry | Capture the action and send the OpenNotice event<br>*Interface: PrivacyViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: PrivacyViewModel.onEvent* | — | — |
| 2. Read the facts of the screen | — | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — |
| ↳ | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* |
| 3. Open the notice | — | — | set noticeVisible = true; the notice is static text packaged in the app, no network call (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Render the data-processing notice screen with no statement that the processing was legally reviewed or complies with the law; the 3 switches stay available<br>*Interface: PrivacyViewModel.uiState* | — | Publish the UiState with noticeVisible true<br>*Interface: PrivacyViewModel.uiState* | — | — |
| 4. Keep the Account section | — | keep the entry Xóa tài khoản available (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Notice screen displayed, 3 switches available | Entry Xóa tài khoản available | noticeVisible true | — | — |

###### 3.1.13.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_004_SQ_001

#### Sequence: LD_ConsentPrivacy_UC_004_SQ_001 — Show the data-processing notice from the privacy settings   (Scenario: LD_ConsentPrivacy_UC_004_SC_MAIN_001)
Participants: P1=User · P2=PrivacySection · P3=AccountSection · P4=PrivacyViewModel · P5=AuthRepository · P6=ConsentStore
Input States: PrivacySection = Privacy section displayed; PrivacyViewModel = Notice closed; AuthRepository = Signed in
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open with the privacy section displayed for a signed-in user |
| 2 | User | PrivacySection | select the entry that opens the data-processing notice | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent(event) | PrivacyUiEvent → Unit | sync |  | UiEvent OpenNotice |
| 2.1.1 | PrivacyViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.SignedIn: signedIn = true |
| 2.1.2 | PrivacyViewModel | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | the 3 switches keep their values; nothing is changed |
| 2.1.3 | PrivacyViewModel | PrivacyViewModel | set noticeVisible = true; the notice is static text packaged in the app, no network call (internal) | — | self |  |  |
| 3 | PrivacyViewModel | PrivacySection | PrivacyViewModel.uiState() | — → PrivacyUiState | async |  | thread=Main; Output: PrivacySection = Notice screen displayed, 3 switches available; Output: PrivacyViewModel = noticeVisible true |
| 4 | AccountSection | AccountSection | keep the entry Xóa tài khoản available (internal) | — | self |  | Output: AccountSection = Entry Xóa tài khoản available |

#### 3.1.13.2 Alternate Scenario

##### 3.1.13.2.1 Show the Data-Processing Notice to a Guest

###### 3.1.13.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ConsentPrivacy_UC_004_SQ_002<br>
**Description:** A guest opens the notice; the screen and the 3 switches are the same, and S12 offers no Xóa tài khoản entry. Trigger: Touch

| Step | PrivacySection | AccountSection | PrivacyViewModel | AuthRepository | ConsentStore |
| --- | --- | --- | --- | --- | --- |
| Input State | Privacy section displayed | — | Notice closed | Guest mode, no Auth session | — |
| 1. Select the notice entry | Capture the action and send the OpenNotice event<br>*Interface: PrivacyViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: PrivacyViewModel.onEvent* | — | — |
| 2. Read the facts of the screen | — | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — |
| ↳ | — | — | Collect the consent state<br>*Interface: ConsentStore.state* | — | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* |
| 3. Open the notice | — | — | set noticeVisible = true; the notice is static text packaged in the app, no network call (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Render the data-processing notice screen with no statement that the processing was legally reviewed or complies with the law; the 3 switches stay available<br>*Interface: PrivacyViewModel.uiState* | — | Publish the UiState with noticeVisible true<br>*Interface: PrivacyViewModel.uiState* | — | — |
| 4. Keep the Account section | — | show no entry Xóa tài khoản for a guest (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Notice screen displayed, 3 switches available | No entry Xóa tài khoản | noticeVisible true | — | — |

###### 3.1.13.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ConsentPrivacy_UC_004_SQ_002

#### Sequence: LD_ConsentPrivacy_UC_004_SQ_002 — Show the data-processing notice to a guest   (Scenario: LD_ConsentPrivacy_UC_004_SC_ALTERNATE_001)
Participants: P1=User · P2=PrivacySection · P3=AccountSection · P4=PrivacyViewModel · P5=AuthRepository · P6=ConsentStore
Input States: PrivacySection = Privacy section displayed; PrivacyViewModel = Notice closed; AuthRepository = Guest mode, no Auth session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 is open with the privacy section displayed for a guest |
| 2 | User | PrivacySection | select the entry that opens the data-processing notice | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | PrivacySection | PrivacyViewModel | PrivacyViewModel.onEvent(event) | PrivacyUiEvent → Unit | sync |  | UiEvent OpenNotice |
| 2.1.1 | PrivacyViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.Guest: signedIn = false |
| 2.1.2 | PrivacyViewModel | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | the 3 switches keep their values; nothing is changed |
| 2.1.3 | PrivacyViewModel | PrivacyViewModel | set noticeVisible = true; the notice is static text packaged in the app, no network call (internal) | — | self |  |  |
| 3 | PrivacyViewModel | PrivacySection | PrivacyViewModel.uiState() | — → PrivacyUiState | async |  | thread=Main; Output: PrivacySection = Notice screen displayed, 3 switches available; Output: PrivacyViewModel = noticeVisible true |
| 4 | AccountSection | AccountSection | show no entry Xóa tài khoản for a guest (internal) | — | self |  | Output: AccountSection = No entry Xóa tài khoản |

#### 3.1.13.3 Edge Scenario

*None defined.*

#### 3.1.13.4 Exception Scenario

*None defined.*

---

### 3.1.14 Onboarding – Complete the Onboarding

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_Onboarding_UC_001<br>
**Description:** The SW shall show the 3-step onboarding with the disclaimer of BR-005 and the industry selection on the first launch, and shall not show it again once it is completed.

#### 3.1.14.1 Main Scenario

##### 3.1.14.1.1 Start the Onboarding on the First Launch

###### 3.1.14.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_001<br>
**Description:** The first launch finds no onboarding marker; S01 opens at step 1 of 3 with the indicator 1/3 and S02 is not shown. Trigger: Touch

| Step | AppNavHost | OnboardingScreen | OnboardingViewModel | StartupService | AccountPrefs |
| --- | --- | --- | --- | --- | --- |
| Input State | App process started, no screen composed | Not displayed | Not created | No start destination chosen | Onboarding marker absent, 0 default industries |
| 1. Choose the start destination | Ask which screen to open first<br>*Interface: StartupService.startDestination* | — | — | Choose the start destination from the stored onboarding, guest and session facts<br>*Interface: StartupService.startDestination* | — |
| ↳ | — | — | — | Collect the onboarding marker<br>*Interface: AccountPrefs.onboardingCompleted* | Publish whether the onboarding is complete<br>*Interface: AccountPrefs.onboardingCompleted* |
| ↳ | — | — | — | no marker: return ONBOARDING; the guest flag, the session and the consent rows are not needed (internal)<br>*Interface: Not needed* | — |
| 2. Open S01 | Show S01 with replay = false on the route onboarding; S02 is not composed<br>*Interface: OnboardingScreen.Content* | Compose S01 and start collecting its state<br>*Interface: OnboardingScreen.Content* | — | — | — |
| 3. Collect the S01 state | — | Collect the UiState and render the screen<br>*Interface: OnboardingViewModel.uiState* | Publish the UiState<br>*Interface: OnboardingViewModel.uiState* | — | — |
| ↳ | — | — | initial UiState: step = 1, showIndustries = false, disclaimerVisible = false, 0 industries stored (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | Collect the one-shot effects<br>*Interface: OnboardingViewModel.effects* | Provide the effect stream<br>*Interface: OnboardingViewModel.effects* | — | — |
| 4. Show step 1 | — | Render S01 at step 1 of 3 with the indicator 1/3 and the Next control<br>*Interface: OnboardingViewModel.uiState* | Publish the UiState with step 1<br>*Interface: OnboardingViewModel.uiState* | — | — |
| → Output State | S01 displayed, S02 not displayed | S01 at step 1 of 3, indicator 1/3 | Step 1, no industry selection | ONBOARDING returned | Marker absent, 0 default industries, 0 Auth sessions |

###### 3.1.14.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_001

#### Sequence: LD_Onboarding_UC_001_SQ_001 — Show S01 at step 1 on the first launch   (Scenario: LD_Onboarding_UC_001_SC_MAIN_001)
Participants: P1=User · P2=AppNavHost · P3=OnboardingScreen · P4=OnboardingViewModel · P5=StartupService · P6=AccountPrefs
Input States: AppNavHost = App process started, no screen composed; StartupService = No start destination chosen; AccountPrefs = Onboarding marker absent, 0 default industries; OnboardingScreen = Not displayed; OnboardingViewModel = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | AppNavHost | launch the app (MainActivity sets the content) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | AppNavHost | StartupService | StartupService.startDestination() | — → StartDestination | sync |  | read once at launch; main-safe |
| 1.1.1 | StartupService | AccountPrefs | AccountPrefs.onboardingCompleted() | — → StateFlow<Boolean> | sync |  | value false: the marker is absent; Output: AccountPrefs = Marker absent, 0 default industries, 0 Auth sessions |
| 1.1.2 | StartupService | StartupService | no marker: return ONBOARDING; the guest flag, the session and the consent rows are not needed (internal) | — | self |  | Output: StartupService = ONBOARDING returned |
| 1.2 | AppNavHost | OnboardingScreen | OnboardingScreen.Content(replay) | Boolean → Unit | sync |  | thread=Main; route onboarding with replay = false (first launch): S01 is composed and S02 is not (A-SP-42); Output: AppNavHost = S01 displayed, S02 not displayed |
| 1.2.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.uiState() | — → StateFlow<OnboardingUiState> | sync |  |  |
| 1.2.1.1 | OnboardingViewModel | OnboardingViewModel | initial UiState: step = 1, showIndustries = false, disclaimerVisible = false, 0 industries stored (internal) | — | self |  |  |
| 1.2.2 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.effects() | — → Flow<OnboardingUiEffect> | sync |  | collector registered (architectural subscription) |
| 2 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main; Output: OnboardingScreen = S01 at step 1 of 3, indicator 1/3; Output: OnboardingViewModel = Step 1, no industry selection |

##### 3.1.14.1.2 Show the Disclaimer on the Last Step

###### 3.1.14.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_MAIN_002<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_002<br>
**Description:** The user moves from step 2 to step 3; S01 shows the disclaimer of BR-005 exactly as written and one control to continue. Trigger: Touch

| Step | OnboardingScreen | OnboardingViewModel |
| --- | --- | --- |
| Input State | S01 displayed at step 2 | Step 2, disclaimer hidden |
| 1. Move to step 3 | Capture the action and send the Next event<br>*Interface: OnboardingViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* |
| ↳ | — | set step = 3 (internal)<br>*Interface: Not needed* |
| 2. Prepare the disclaimer | — | set disclaimerVisible = true; the text is the BR-005 constant, 1 string, shown without change (internal)<br>*Interface: Not needed* |
| 3. Show step 3 | Render step 3 of 3 with the indicator 3/3, the disclaimer exactly as written and 1 control to continue<br>*Interface: OnboardingViewModel.uiState* | Publish the UiState with step 3 and disclaimerVisible true<br>*Interface: OnboardingViewModel.uiState* |
| → Output State | S01 at step 3 of 3, indicator 3/3, the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." shown 1 time, no compliance guarantee, 1 control to continue | Step 3, disclaimerVisible true, onboarding not completed |

###### 3.1.14.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_002

#### Sequence: LD_Onboarding_UC_001_SQ_002 — Show the disclaimer on step 3   (Scenario: LD_Onboarding_UC_001_SC_MAIN_002)
Participants: P1=User · P2=OnboardingScreen · P3=OnboardingViewModel
Input States: OnboardingScreen = S01 displayed at step 2; OnboardingViewModel = Step 2, disclaimer hidden
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S01 is displayed at step 2 of 3 and the collectors of the initialization sequence are registered |
| 2 | User | OnboardingScreen | select Next on step 2 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent Next |
| 2.1.1 | OnboardingViewModel | OnboardingViewModel | set step = 3 (internal) | — | self |  |  |
| 2.1.2 | OnboardingViewModel | OnboardingViewModel | set disclaimerVisible = true; the text is the BR-005 constant, 1 string, shown without change (internal) | — | self |  |  |
| 3 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main; Output: OnboardingScreen = S01 at step 3 of 3, indicator 3/3, the disclaimer "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." shown 1 time, no compliance guarantee, 1 control to continue; Output: OnboardingViewModel = Step 3, disclaimerVisible true, onboarding not completed |

##### 3.1.14.1.3 Complete the Onboarding With the Industry Selection

###### 3.1.14.1.3.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_MAIN_003<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_003<br>
**Description:** The user selects mỹ phẩm and TPBVSK and confirms; the 2 industries and the completion marker are stored together and S02 opens. Trigger: Touch

| Step | OnboardingScreen | AppNavHost | OnboardingViewModel | StartupService | AccountPrefs | DictionaryStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S01 displayed at step 3 | S01 displayed | Step 3, onboarding not completed | Idle | Marker absent, 0 default industries | Active version loaded in memory |
| 1. Open the industry selection | Capture the action and send the Next event<br>*Interface: OnboardingViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* | — | — | — |
| ↳ | — | — | Ask for the industries offered on step 3<br>*Interface: DictionaryStore.categories* | — | — | Return the industries of the active dictionary version<br>*Interface: DictionaryStore.categories* |
| ↳ | — | — | set showIndustries = true, selected = empty and confirmEnabled = false (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the industry selection with the 3 industries and the confirm control disabled<br>*Interface: OnboardingViewModel.uiState* | — | Publish the UiState with showIndustries true<br>*Interface: OnboardingViewModel.uiState* | — | — | — |
| 2. Select two industries | Capture the action and send the ToggleIndustry event<br>*Interface: OnboardingViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* | — | — | — |
| ↳ | — | — | selected = mỹ phẩm, TPBVSK; confirmEnabled = true (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the 2 industries selected and the confirm control enabled<br>*Interface: OnboardingViewModel.uiState* | — | Publish the UiState with 2 industries selected<br>*Interface: OnboardingViewModel.uiState* | — | — | — |
| 3. Confirm the selection | Capture the action and send the Confirm event<br>*Interface: OnboardingViewModel.onEvent* | — | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* | — | — | — |
| ↳ | — | — | set busy (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Ask to complete the onboarding with the 2 chosen industries<br>*Interface: StartupService.completeOnboarding* | Store the industries and the completion marker in one write<br>*Interface: StartupService.completeOnboarding* | — | — |
| ↳ | — | — | — | Store the industries and the completion marker<br>*Interface: AccountPrefs.completeOnboarding* | Write both values in one edit<br>*Interface: AccountPrefs.completeOnboarding* | — |
| ↳ | — | — | the marker is stored: clear busy and build Navigate(route = login) (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Open S02 | Close S01 and show S02<br>*Interface: OnboardingViewModel.effects* | — | Emit Navigate(login)<br>*Interface: OnboardingViewModel.effects* | — | — | — |
| ↳ | — | navigate to route login and show S02 (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | S01 closed | S02 displayed, mode SIGNED_OUT | Navigate(login) emitted, onboarding completed | Onboarding completed | 2 default industries and the completion marker stored | Snapshot unchanged, 0 rows written |

###### 3.1.14.1.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_003

#### Sequence: LD_Onboarding_UC_001_SQ_003 — Complete the onboarding with the industry selection   (Scenario: LD_Onboarding_UC_001_SC_MAIN_003)
Participants: P1=User · P2=System · P3=OnboardingScreen · P4=AppNavHost · P5=OnboardingViewModel · P6=StartupService · P7=AccountPrefs · P8=DictionaryStore
Input States: OnboardingScreen = S01 displayed at step 3; OnboardingViewModel = Step 3, onboarding not completed; AccountPrefs = Marker absent, 0 default industries; StartupService = Idle; AppNavHost = S01 displayed; DictionaryStore = Active version loaded in memory
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S01 is displayed at step 3 of 3 with the disclaimer and the collectors of the initialization sequence are registered |
| 2 | User | OnboardingScreen | select the control to continue to the industry selection | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent Next |
| 2.1.1 | OnboardingViewModel | DictionaryStore | DictionaryStore.categories() | — → List<String> | sync |  | read from the in-memory snapshot of the active version: mỹ phẩm, TPBVSK, thời trang (the industries of the seed dictionary, A-F01-171); Output: DictionaryStore = Snapshot unchanged, 0 rows written |
| 2.1.2 | OnboardingViewModel | OnboardingViewModel | set showIndustries = true, selected = empty and confirmEnabled = false (internal) | — | self |  |  |
| 3 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main |
| 4 | User | OnboardingScreen | select the industries "mỹ phẩm" and "TPBVSK" | — | async |  | thread=Main |
| 4.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent ToggleIndustry(name), twice |
| 4.1.1 | OnboardingViewModel | OnboardingViewModel | selected = mỹ phẩm, TPBVSK; confirmEnabled = true (internal) | — | self |  |  |
| 5 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main |
| 6 | User | OnboardingScreen | confirm the selection | — | async |  | thread=Main |
| 6.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent Confirm |
| 6.1.1 | OnboardingViewModel | OnboardingViewModel | set busy (internal) | — | self |  |  |
| 6.1.2 | OnboardingViewModel | StartupService | StartupService.completeOnboarding(industries) | List<String> → Result<Unit> | sync |  | main-safe |
| 6.1.2.1 | StartupService | AccountPrefs | AccountPrefs.completeOnboarding(industries) | List<String> → Result<Unit> | sync |  | one write: 2 default industries and the completion marker; the write ends before S02 shows; Output: AccountPrefs = 2 default industries and the completion marker stored; Output: StartupService = Onboarding completed |
| 6.1.3 | OnboardingViewModel | OnboardingViewModel | the marker is stored: clear busy and build Navigate(route = login) (internal) | — | self |  |  |
| 7 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.effects() | — → OnboardingUiEffect | async |  | thread=Main; Output: OnboardingScreen = S01 closed; Output: OnboardingViewModel = Navigate(login) emitted, onboarding completed |
| 8 | System | AppNavHost | the Navigate effect is handled: navigate to route login (S02) | — | async |  | thread=Main |
| 8.1 | AppNavHost | AppNavHost | navigate to route login and show S02 (internal) | — | self |  | Output: AppNavHost = S02 displayed, mode SIGNED_OUT |

#### 3.1.14.2 Alternate Scenario

##### 3.1.14.2.1 Skip the Onboarding on Later Launches

###### 3.1.14.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_004<br>
**Description:** The marker is stored, a session exists and the account has a consent decision; the app opens S03 with no S01, no sign-in prompt and no network request. Trigger: Touch

| Step | AppNavHost | StartupService | AccountPrefs | AuthRepository | ConsentStore |
| --- | --- | --- | --- | --- | --- |
| Input State | App process started | No start destination chosen | Marker stored, guest flag not set, 2 default industries | Signed in, 1 Auth session | 3 consent rows of the account |
| 1. Launch the app | Ask which screen to open first<br>*Interface: StartupService.startDestination* | Choose the start destination from the stored onboarding, guest and session facts<br>*Interface: StartupService.startDestination* | — | — | — |
| 2. Read the stored facts | — | Collect the onboarding marker<br>*Interface: AccountPrefs.onboardingCompleted* | Publish whether the onboarding is complete<br>*Interface: AccountPrefs.onboardingCompleted* | — | — |
| ↳ | — | Collect the guest marker<br>*Interface: AccountPrefs.guestChosen* | Publish whether guest mode was chosen<br>*Interface: AccountPrefs.guestChosen* | — | — |
| ↳ | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | — | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — |
| ↳ | — | Ask whether the owner has decided on consent<br>*Interface: ConsentStore.decided* | — | — | Publish true when the owner has any consent row<br>*Interface: ConsentStore.decided* |
| 3. Decide the destination | — | marker stored, signed in and decided: return SESSIONS (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Open S03 | navigate to route sessions and show S03; S01, S02 and the consent screen are not composed; no request is made (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | S03 displayed, S01 shown 0 times | SESSIONS returned | Marker and default industries unchanged | Signed in, no request sent | Decision unchanged |

###### 3.1.14.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_004

#### Sequence: LD_Onboarding_UC_001_SQ_004 — Open S03 on a later launch of a signed-in user   (Scenario: LD_Onboarding_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=AppNavHost · P3=StartupService · P4=AccountPrefs · P5=AuthRepository · P6=ConsentStore
Input States: AppNavHost = App process started; StartupService = No start destination chosen; AccountPrefs = Marker stored, guest flag not set, 2 default industries; AuthRepository = Signed in, 1 Auth session; ConsentStore = 3 consent rows of the account
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | AppNavHost | launch the app (MainActivity sets the content) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | AppNavHost | StartupService | StartupService.startDestination() | — → StartDestination | sync |  | read once at launch; main-safe; local reads only |
| 1.1.1 | StartupService | AccountPrefs | AccountPrefs.onboardingCompleted() | — → StateFlow<Boolean> | sync |  | value true: the marker is stored |
| 1.1.2 | StartupService | AccountPrefs | AccountPrefs.guestChosen() | — → StateFlow<Boolean> | sync |  | value false; Output: AccountPrefs = Marker and default industries unchanged |
| 1.1.3 | StartupService | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.SignedIn: derived from the stored session, no network; Output: AuthRepository = Signed in, no request sent |
| 1.1.4 | StartupService | ConsentStore | ConsentStore.decided() | — → StateFlow<Boolean> | sync |  | value true: the 3 consent rows of the account are on the device; Output: ConsentStore = Decision unchanged |
| 1.1.5 | StartupService | StartupService | marker stored, signed in and decided: return SESSIONS (internal) | — | self |  | Output: StartupService = SESSIONS returned |
| 1.2 | AppNavHost | AppNavHost | navigate to route sessions and show S03; S01, S02 and the consent screen are not composed; no request is made (internal) | — | self |  | Output: AppNavHost = S03 displayed, S01 shown 0 times |

##### 3.1.14.2.2 Skip the Onboarding and Open S03 for a Guest on Later Launches

###### 3.1.14.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_005<br>
**Description:** The marker is stored and the guest flag is set with no Auth session; the app opens S03 showing only the sessions without an owner, with no request. Trigger: Touch

| Step | AppNavHost | StartupService | AccountPrefs | AuthRepository | SessionRepository |
| --- | --- | --- | --- | --- | --- |
| Input State | App process started | No start destination chosen | Marker stored, guest flag set | Guest mode, 0 Auth sessions | Records without an owner on the device |
| 1. Launch the app | Ask which screen to open first<br>*Interface: StartupService.startDestination* | Choose the start destination from the stored onboarding, guest and session facts<br>*Interface: StartupService.startDestination* | — | — | — |
| 2. Read the stored facts | — | Collect the onboarding marker<br>*Interface: AccountPrefs.onboardingCompleted* | Publish whether the onboarding is complete<br>*Interface: AccountPrefs.onboardingCompleted* | — | — |
| ↳ | — | Collect the guest marker<br>*Interface: AccountPrefs.guestChosen* | Publish whether guest mode was chosen<br>*Interface: AccountPrefs.guestChosen* | — | — |
| ↳ | — | Collect the authentication state<br>*Interface: AuthRepository.authState* | — | Publish the state derived from the stored session<br>*Interface: AuthRepository.authState* | — |
| 3. Decide the destination | — | guest flag set and no session: return SESSIONS without reading the consent decision (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Open S03 | navigate to route sessions and show S03; S01 and S02 are not composed; no request is made (internal)<br>*Interface: Not needed* | — | — | — | — |
| 5. List the records without an owner | — | — | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | Read the owner id that filters every query<br>*Interface: AuthRepository.ownerId* |
| ↳ | — | — | — | — | list only the sessions whose owner is guest, the records without an owner (internal)<br>*Interface: Not needed* |
| → Output State | S03 displayed, S01 and S02 shown 0 times | SESSIONS returned | Marker and default industries unchanged | Still a guest, 0 Auth sessions created, 0 requests sent | Only the sessions of the owner guest listed |

###### 3.1.14.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_005

#### Sequence: LD_Onboarding_UC_001_SQ_005 — Open S03 for a guest on a later launch   (Scenario: LD_Onboarding_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=AppNavHost · P4=StartupService · P5=AccountPrefs · P6=AuthRepository · P7=SessionRepository
Input States: AppNavHost = App process started; StartupService = No start destination chosen; AccountPrefs = Marker stored, guest flag set; AuthRepository = Guest mode, 0 Auth sessions; SessionRepository = Records without an owner on the device
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | AppNavHost | launch the app (MainActivity sets the content) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | AppNavHost | StartupService | StartupService.startDestination() | — → StartDestination | sync |  | read once at launch; main-safe; local reads only |
| 1.1.1 | StartupService | AccountPrefs | AccountPrefs.onboardingCompleted() | — → StateFlow<Boolean> | sync |  | value true: the marker is stored |
| 1.1.2 | StartupService | AccountPrefs | AccountPrefs.guestChosen() | — → StateFlow<Boolean> | sync |  | value true: guest mode was chosen; Output: AccountPrefs = Marker and default industries unchanged |
| 1.1.3 | StartupService | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | AuthState.Guest: 0 Auth sessions |
| 1.1.4 | StartupService | StartupService | guest flag set and no session: return SESSIONS without reading the consent decision (internal) | — | self |  | Output: StartupService = SESSIONS returned |
| 1.2 | AppNavHost | AppNavHost | navigate to route sessions and show S03; S01 and S02 are not composed; no request is made (internal) | — | self |  | Output: AppNavHost = S03 displayed, S01 and S02 shown 0 times |
| 2 | System | SessionRepository | S03, the session list of F02, collects the sessions of the current owner | — | async |  | thread=Main |
| 2.1 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest; Output: AuthRepository = Still a guest, 0 Auth sessions created, 0 requests sent |
| 2.2 | SessionRepository | SessionRepository | list only the sessions whose owner is guest, the records without an owner (internal) | — | self |  | Output: SessionRepository = Only the sessions of the owner guest listed |

#### 3.1.14.3 Edge Scenario

##### 3.1.14.3.1 Disable the Confirmation When the Last Industry Is Deselected

###### 3.1.14.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_Onboarding_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_Onboarding_UC_001_SQ_006<br>
**Description:** The user deselects the only selected industry; the confirm control is disabled and nothing is stored, then enabled again by a new selection. Trigger: Touch

| Step | OnboardingScreen | OnboardingViewModel |
| --- | --- | --- |
| Input State | Industry selection displayed, 1 industry selected | 1 industry selected, confirm enabled |
| 1. Deselect the only industry | Capture the action and send the ToggleIndustry event<br>*Interface: OnboardingViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* |
| ↳ | — | selected = empty; confirmEnabled = false; no industry and no marker is written (internal)<br>*Interface: Not needed* |
| 2. Show the disabled control | Render 0 industries selected and the confirm control disabled<br>*Interface: OnboardingViewModel.uiState* | Publish the UiState with confirmEnabled false<br>*Interface: OnboardingViewModel.uiState* |
| 3. Select an industry again | Capture the action and send the ToggleIndustry event<br>*Interface: OnboardingViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: OnboardingViewModel.onEvent* |
| ↳ | — | selected = thời trang; confirmEnabled = true (internal)<br>*Interface: Not needed* |
| 4. Show the enabled control | Render 1 industry selected and the confirm control enabled<br>*Interface: OnboardingViewModel.uiState* | Publish the UiState with confirmEnabled true<br>*Interface: OnboardingViewModel.uiState* |
| → Output State | Confirm control enabled again with 1 industry selected | Onboarding not completed, 0 default industries and 0 markers stored |

###### 3.1.14.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_Onboarding_UC_001_SQ_006

#### Sequence: LD_Onboarding_UC_001_SQ_006 — Disable the confirmation when the last industry is deselected   (Scenario: LD_Onboarding_UC_001_SC_EDGE_001)
Participants: P1=User · P2=OnboardingScreen · P3=OnboardingViewModel
Input States: OnboardingScreen = Industry selection displayed, 1 industry selected; OnboardingViewModel = 1 industry selected, confirm enabled
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S01 shows the industry selection with 1 industry selected, mỹ phẩm, and the collectors are registered |
| 2 | User | OnboardingScreen | deselect the industry "mỹ phẩm" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent ToggleIndustry(name) |
| 2.1.1 | OnboardingViewModel | OnboardingViewModel | selected = empty; confirmEnabled = false; no industry and no marker is written (internal) | — | self |  |  |
| 3 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main |
| 4 | User | OnboardingScreen | select the industry "thời trang" | — | async |  | thread=Main |
| 4.1 | OnboardingScreen | OnboardingViewModel | OnboardingViewModel.onEvent(event) | OnboardingUiEvent → Unit | sync |  | UiEvent ToggleIndustry(name) |
| 4.1.1 | OnboardingViewModel | OnboardingViewModel | selected = thời trang; confirmEnabled = true (internal) | — | self |  |  |
| 5 | OnboardingViewModel | OnboardingScreen | OnboardingViewModel.uiState() | — → OnboardingUiState | async |  | thread=Main; Output: OnboardingScreen = Confirm control enabled again with 1 industry selected; Output: OnboardingViewModel = Onboarding not completed, 0 default industries and 0 markers stored |

#### 3.1.14.4 Exception Scenario

*None defined.*

---

### 3.1.15 UserDataSync – Synchronize User Data Offline-First

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_UserDataSync_UC_001<br>
**Description:** The SW shall save every change of user data to the local database first and shall synchronize it with the server when the network is available and no session is in LIVE state, resolving conflicts by the later `updated_at`.

#### 3.1.15.1 Main Scenario

##### 3.1.15.1.1 Save a Change Locally and Mark It Pending

###### 3.1.15.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_001<br>
**Description:** A signed-in user saves a session title offline; the row is written to Room as pending upload, the sync engine stays in OFFLINE and sends no request. Trigger: Touch

| Step | SessionRepository | AuthRepository | SyncEngine | NetworkMonitor |
| --- | --- | --- | --- | --- |
| Input State | Row title Live sáng, 0 dirty rows | Signed in, owner = the user id | Idle, collectors registered | Offline |
| 1. Save the change locally | Read the owner id of the new row<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — |
| 2. Write the row with the pending mark | write the row to Room: title "Live tối", owner = the user id, updated_at = the write time, dirty = true (internal)<br>*Interface: Not needed* | — | — | — |
| 3. Request the sync run | Ask for a sync run after the local write<br>*Interface: SyncEngine.requestSync* | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — |
| 4. Check the run conditions | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | — |
| ↳ | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* |
| 5. Stop while offline | — | — | no run: set state = OFFLINE, keep the row dirty and send 0 requests; the user sees no network-error message (internal)<br>*Interface: Not needed* | — |
| → Output State | Row title "Live tối", updated_at = write time, 1 row dirty | Signed in | State OFFLINE, 0 requests sent | Offline |

###### 3.1.15.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_001

#### Sequence: LD_UserDataSync_UC_001_SQ_001 — Save a change locally and mark it pending while offline   (Scenario: LD_UserDataSync_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SessionRepository · P3=AuthRepository · P4=SyncEngine · P5=NetworkMonitor
Input States: SessionRepository = Row title Live sáng, 0 dirty rows; AuthRepository = Signed in, owner = the user id; SyncEngine = Idle, collectors registered; NetworkMonitor = Offline
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in and the device is offline |
| 2 | User | SessionRepository | save the change of the session title from "Live sáng" to "Live tối" on S04 (SessionSetup, F02) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.2 | SessionRepository | SessionRepository | write the row to Room: title "Live tối", owner = the user id, updated_at = the write time, dirty = true (internal) | — | self |  | thread=Dispatchers.IO |
| 2.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; the save does not wait for the run; Output: SessionRepository = Row title "Live tối", updated_at = write time, 1 row dirty |
| 2.3.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id, not guest; Output: AuthRepository = Signed in |
| 2.3.2 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: the device is offline; Output: NetworkMonitor = Offline |
| 2.3.3 | SyncEngine | SyncEngine | no run: set state = OFFLINE, keep the row dirty and send 0 requests; the user sees no network-error message (internal) | — | self |  | Output: SyncEngine = State OFFLINE, 0 requests sent |

#### 3.1.15.2 Alternate Scenario

##### 3.1.15.2.1 Synchronize Pending Changes When the Network Is Available

###### 3.1.15.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_002<br>
**Description:** The network returns while a row is pending and no session is LIVE; the engine uploads it with the JWT, downloads newer rows and clears the pending mark. Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | UserTableDao | LiveStateHolder | AppDispatchers | TimeSource | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | State OFFLINE, 1 pending row | Signed in, JWT valid | 1 dirty row, title Live tối | No session LIVE | — | — | Row Live sáng with an older updated_at |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | Request the IO dispatcher for the run<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | Read the start time of the run<br>*Interface: TimeSource.nowMs* | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| 3. Get the token | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | — | — | — |
| 4. Upload and download each table | — | walk the constant list of synced tables (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Read the dirty rows of one table<br>*Interface: UserTableDao.dirtyRows* | — | Return the rows pending upload<br>*Interface: UserTableDao.dirtyRows* | — | — | — | — |
| ↳ | — | Upload the dirty rows with the JWT<br>*Interface: SupabaseRestApi.pushRows* | — | — | — | — | — | Store the rows under row-level security<br>*Interface: SupabaseRestApi.pushRows* |
| ↳ | — | Mark the uploaded rows as synchronized<br>*Interface: UserTableDao.markSynced* | — | Clear the dirty flag of the rows not changed since the upload<br>*Interface: UserTableDao.markSynced* | — | — | — | — |
| ↳ | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | — | — | — | — | — | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | Apply the downloaded rows<br>*Interface: UserTableDao.applyRemote* | — | Write the rows that are newer than the local copy<br>*Interface: UserTableDao.applyRemote* | — | — | — | — |
| 5. Finish the run | — | all tables done: set state = IDLE and keep the start time as the next sinceMs (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Online | State IDLE, JWT sent with every request | — | 0 dirty rows | No session LIVE | — | Start time of the run read | Server row title "Live tối", user_id = the user id |

###### 3.1.15.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_002

#### Sequence: LD_UserDataSync_UC_001_SQ_002 — Synchronize the pending rows when the network returns   (Scenario: LD_UserDataSync_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=UserTableDao · P6=LiveStateHolder · P7=AppDispatchers · P8=TimeSource · P9=Supabase
Input States: NetworkMonitor = Offline, then online; SyncEngine = State OFFLINE, 1 pending row; AuthRepository = Signed in, JWT valid; LiveStateHolder = No session LIVE; UserTableDao = 1 dirty row, title Live tối; Supabase = Row Live sáng with an older updated_at
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in; 1 row is pending upload |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE |
| 2.1.3 | SyncEngine | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the whole run is launched on the IO dispatcher |
| 2.1.4 | SyncEngine | TimeSource | TimeSource.nowMs() | — → Long | sync |  | kept as the next sinceMs only when the run succeeds; Output: TimeSource = Start time of the run read |
| 2.1.5 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user, sent as the Authorization header of every request |
| 2.1.6 | SyncEngine | SyncEngine | walk the constant list of synced tables (internal) | — | self | loop [for each synced table and for each batch of 200 dirty rows] |  |
| 2.1.6.1 | SyncEngine | UserTableDao | UserTableDao.dirtyRows(table, ownerId, limit) | String, String, Int → List<SyncRow> | sync |  | thread=Dispatchers.IO; live_sessions: 1 row with title Live tối; the other tables: 0 rows |
| 2.1.6.2 | SyncEngine | Supabase | SupabaseRestApi.pushRows(table, rows) | String, List<SyncRow> → Result<Int> | sync |  | Bearer JWT; RLS user_id = auth.uid(); the server stores the row |
| 2.1.6.3 | SyncEngine | UserTableDao | UserTableDao.markSynced(table, ids, upTo) | String, List<String>, Long → Unit | sync |  | thread=Dispatchers.IO; upTo = the largest updated_at read together with the batch: a row changed during the upload keeps dirty = true and goes in the next batch (A-F01-206); the accepted row: dirty = false |
| 2.1.6.4 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | rows of the owner changed since sinceMs; Output: Supabase = Server row title "Live tối", user_id = the user id |
| 2.1.6.5 | SyncEngine | UserTableDao | UserTableDao.applyRemote(table, rows) | String, List<SyncRow> → Int | sync |  | thread=Dispatchers.IO; writes only the rows later than the local copy: 0 rows written; Output: UserTableDao = 0 dirty rows |
| 2.1.6.6 | — | — | — | — | — | end |  |
| 2.1.7 | SyncEngine | SyncEngine | all tables done: set state = IDLE and keep the start time as the next sinceMs (internal) | — | self |  | Output: SyncEngine = State IDLE, JWT sent with every request |

##### 3.1.15.2.2 Keep the Newer Version on Conflict

###### 3.1.15.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_003<br>
**Description:** The server holds version B of a pending record with a later updated_at; the older upload does not replace it and the local copy is replaced by B. Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | UserTableDao | LiveStateHolder | Supabase |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | State OFFLINE, 1 pending row | Signed in | Row title "A", updated_at 10:00, dirty | No session LIVE | Row title "B", updated_at 10:05 |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| 3. Get the token | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | — |
| 4. Upload the pending row | — | Read the dirty rows of one table<br>*Interface: UserTableDao.dirtyRows* | — | Return the rows pending upload<br>*Interface: UserTableDao.dirtyRows* | — | — |
| ↳ | — | Upload the dirty rows with the JWT<br>*Interface: SupabaseRestApi.pushRows* | — | — | — | Keep the row with the later updated_at<br>*Interface: SupabaseRestApi.pushRows* |
| ↳ | — | Mark the uploaded rows as synchronized<br>*Interface: UserTableDao.markSynced* | — | Clear the dirty flag of the rows not changed since the upload<br>*Interface: UserTableDao.markSynced* | — | — |
| 5. Download the newer version | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | — | — | — | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | Apply the downloaded rows<br>*Interface: UserTableDao.applyRemote* | — | Replace the local row with the later server row<br>*Interface: UserTableDao.applyRemote* | — | — |
| 6. Finish the run | — | set state = IDLE; the whole record B is kept, no field is mixed (a tie keeps the server row) (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Online | State IDLE | Signed in | Local title "B", 0 dirty rows | No session LIVE | Server title "B", 1 version of the record |

###### 3.1.15.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_003

#### Sequence: LD_UserDataSync_UC_001_SQ_003 — Keep the newer version on a conflict   (Scenario: LD_UserDataSync_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=UserTableDao · P6=LiveStateHolder · P7=Supabase
Input States: SyncEngine = State OFFLINE, 1 pending row; UserTableDao = Row title "A", updated_at 10:00, dirty; Supabase = Row title "B", updated_at 10:05; AuthRepository = Signed in; LiveStateHolder = No session LIVE; NetworkMonitor = Offline, then online
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in; local row A (10:00) is pending; the server holds row B (10:05) |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE |
| 2.1.3 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user, sent as the Authorization header of every request; Output: AuthRepository = Signed in |
| 2.1.4 | SyncEngine | UserTableDao | UserTableDao.dirtyRows(table, ownerId, limit) | String, String, Int → List<SyncRow> | sync |  | thread=Dispatchers.IO; live_sessions: 1 row, title A, updated_at 10:00 |
| 2.1.5 | SyncEngine | Supabase | SupabaseRestApi.pushRows(table, rows) | String, List<SyncRow> → Result<Int> | sync |  | the server keeps the row with the later updated_at: its row B (10:05) stays |
| 2.1.6 | SyncEngine | UserTableDao | UserTableDao.markSynced(table, ids, upTo) | String, List<String>, Long → Unit | sync |  | thread=Dispatchers.IO; upTo = the largest updated_at read together with the batch: a row changed during the upload keeps dirty = true and goes in the next batch (A-F01-206); the push call succeeded: dirty = false for the batch; the local change of A is dropped by the next step |
| 2.1.7 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | returns row B, title B, updated_at 10:05; Output: Supabase = Server title "B", 1 version of the record |
| 2.1.8 | SyncEngine | UserTableDao | UserTableDao.applyRemote(table, rows) | String, List<SyncRow> → Int | sync |  | thread=Dispatchers.IO; B is later than the local A (10:00): the local row is replaced by B; Output: UserTableDao = Local title "B", 0 dirty rows |
| 2.1.9 | SyncEngine | SyncEngine | set state = IDLE; the whole record B is kept, no field is mixed (a tie keeps the server row) (internal) | — | self |  | Output: SyncEngine = State IDLE |

##### 3.1.15.2.3 Defer Synchronization While a Session Is LIVE

###### 3.1.15.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_004<br>
**Description:** The network returns during a LIVE session; no upload and no download start and the row stays pending until LIVE ends, then the deferred run starts. Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | LiveStateHolder |
| --- | --- | --- | --- | --- |
| Input State | Offline, then online during LIVE | State OFFLINE, 1 pending row | Signed in | isLive true, a session is LIVE |
| 1. Regain the network during LIVE | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | finish the batch that is being sent (its markSynced runs when the server accepted it), start no further batch, set state = SUSPENDED_LIVE and keep the other rows dirty (internal)<br>*Interface: Not needed* | — | — |
| 3. Suspend the run | — | no run: set state = SUSPENDED_LIVE, keep the row dirty and send 0 requests; the screen S10 shows no sync message (internal)<br>*Interface: Not needed* | — | — |
| 4. Leave LIVE | — | Receive false and re-check the run conditions<br>*Interface: LiveActivityGate.isLive* | — | Publish false because no session is LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | — | — |
| 5. Start the deferred run | — | all conditions are met: set state = SYNCING and start the deferred run (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* |
| → Output State | Online | 0 requests during LIVE, then state SYNCING | Signed in | isLive false, LIVE ended |

###### 3.1.15.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_004

#### Sequence: LD_UserDataSync_UC_001_SQ_004 — Defer the synchronization while a session is LIVE   (Scenario: LD_UserDataSync_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=LiveStateHolder
Input States: NetworkMonitor = Offline, then online during LIVE; SyncEngine = State OFFLINE, 1 pending row; AuthRepository = Signed in; LiveStateHolder = isLive true, a session is LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; a session is LIVE; the user is signed in; 1 row is pending upload |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id, not guest; Output: AuthRepository = Signed in |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value true: a session is LIVE |
| 2.1.3 | SyncEngine | SyncEngine | no run: set state = SUSPENDED_LIVE, keep the row dirty and send 0 requests; the screen S10 shows no sync message (internal) | — | self |  |  |
| 3 | System | LiveStateHolder | LiveEngine publishes isLive = false through LiveStateWriter.publish (internal of F10) | — | async |  | thread=Main |
| 3.1 | LiveStateHolder | SyncEngine | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO; Output: LiveStateHolder = isLive false, LIVE ended |
| 3.1.1 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: the device is online; Output: NetworkMonitor = Online |
| 3.1.2 | SyncEngine | SyncEngine | all conditions are met: set state = SYNCING and start the deferred run (internal) | — | self |  | Output: SyncEngine = 0 requests during LIVE, then state SYNCING |
| 4 | — | — | — | — | — | ref [LD_UserDataSync_UC_001_SQ_002] | the run continues as in LD_UserDataSync_UC_001_SQ_002 from the token request |
| 5 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish while the run of step 4 is between two batches (internal of F10) | — | async |  | Trigger: System; thread=Main; a pass that is running when a session starts is not killed in the middle of a request (A-F01-219) |
| 5.1 | LiveStateHolder | SyncEngine | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Dispatchers.IO; Output: LiveStateHolder = isLive true |
| 5.1.1 | SyncEngine | SyncEngine | finish the batch that is being sent (its markSynced runs when the server accepted it), start no further batch, set state = SUSPENDED_LIVE and keep the other rows dirty (internal) | — | self |  | a batch not answered when the flag changes gets no markSynced; the pass restarts after LIVE as in step 3 (A-F01-219); Output: SyncEngine = State SUSPENDED_LIVE, no request after the batch in flight |

##### 3.1.15.2.4 Exclude Audio and Transcript From the Upload

###### 3.1.15.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_005<br>
**Description:** A pending row is uploaded while 2 transcripts are stored; the payload holds 0 transcript segments and 0 audio files and the transcripts stay on the device. Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | UserTableDao | LiveStateHolder | Supabase |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | State OFFLINE, 1 pending row | Signed in | 1 dirty row, the transcript table holds 2 rows | No session LIVE | 0 transcript rows |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| 3. Get the token | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | — |
| 4. Select the tables to upload | — | build the payload only from the constant table list: transcripts, audio, telemetry and technical logs are not in it and are never read (internal)<br>*Interface: Not needed* | — | — | — | — |
| 5. Upload and download each table | — | walk the constant list of synced tables (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Read the dirty rows of one table<br>*Interface: UserTableDao.dirtyRows* | — | Return the rows pending upload<br>*Interface: UserTableDao.dirtyRows* | — | — |
| ↳ | — | Upload the dirty rows with the JWT<br>*Interface: SupabaseRestApi.pushRows* | — | — | — | Store the rows under row-level security<br>*Interface: SupabaseRestApi.pushRows* |
| ↳ | — | Mark the uploaded rows as synchronized<br>*Interface: UserTableDao.markSynced* | — | Clear the dirty flag of the rows not changed since the upload<br>*Interface: UserTableDao.markSynced* | — | — |
| ↳ | — | Download the rows changed since the last sync<br>*Interface: SupabaseRestApi.pullRows* | — | — | — | Return the rows of the owner<br>*Interface: SupabaseRestApi.pullRows* |
| ↳ | — | Apply the downloaded rows<br>*Interface: UserTableDao.applyRemote* | — | Write the rows that are newer than the local copy<br>*Interface: UserTableDao.applyRemote* | — | — |
| ↳ | — | set state = IDLE; the 2 transcripts are untouched on the device and 0 transcript rows exist on the server (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Online | State IDLE, 0 transcript segments and 0 audio files sent | Signed in | 0 dirty rows, 2 of 2 transcripts kept | No session LIVE | 1 session row stored, 0 transcript rows |

###### 3.1.15.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_005

#### Sequence: LD_UserDataSync_UC_001_SQ_005 — Exclude audio and transcripts from the upload   (Scenario: LD_UserDataSync_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=UserTableDao · P6=LiveStateHolder · P7=Supabase
Input States: NetworkMonitor = Offline, then online; SyncEngine = State OFFLINE, 1 pending row; AuthRepository = Signed in; LiveStateHolder = No session LIVE; UserTableDao = 1 dirty row, the transcript table holds 2 rows; Supabase = 0 transcript rows
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in; 1 row is pending; 2 transcripts are stored on the device |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE |
| 2.1.3 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user, sent as the Authorization header of every request; Output: AuthRepository = Signed in |
| 2.1.4 | SyncEngine | SyncEngine | build the payload only from the constant table list: transcripts, audio, telemetry and technical logs are not in it and are never read (internal) | — | self |  |  |
| 2.1.5 | SyncEngine | SyncEngine | walk the constant list of synced tables (internal) | — | self | loop [for each synced table and for each batch of 200 dirty rows] |  |
| 2.1.5.1 | SyncEngine | UserTableDao | UserTableDao.dirtyRows(table, ownerId, limit) | String, String, Int → List<SyncRow> | sync |  | thread=Dispatchers.IO; live_sessions: 1 row; the other tables: 0 rows |
| 2.1.5.2 | SyncEngine | Supabase | SupabaseRestApi.pushRows(table, rows) | String, List<SyncRow> → Result<Int> | sync |  | payload: 1 session row, 0 transcript segments, 0 audio files |
| 2.1.5.3 | SyncEngine | UserTableDao | UserTableDao.markSynced(table, ids, upTo) | String, List<String>, Long → Unit | sync |  | thread=Dispatchers.IO; upTo = the largest updated_at read together with the batch: a row changed during the upload keeps dirty = true and goes in the next batch (A-F01-206); the accepted row: dirty = false |
| 2.1.5.4 | SyncEngine | Supabase | SupabaseRestApi.pullRows(table, ownerId, sinceMs) | String, String, Long → Result<List<SyncRow>> | sync |  | rows of the owner changed since sinceMs; Output: Supabase = 1 session row stored, 0 transcript rows |
| 2.1.5.5 | SyncEngine | UserTableDao | UserTableDao.applyRemote(table, rows) | String, List<SyncRow> → Int | sync |  | thread=Dispatchers.IO; 0 rows written; Output: UserTableDao = 0 dirty rows, 2 of 2 transcripts kept |
| 2.1.5.6 | — | — | — | — | — | end |  |
| 2.1.6 | SyncEngine | SyncEngine | set state = IDLE; the 2 transcripts are untouched on the device and 0 transcript rows exist on the server (internal) | — | self |  | Output: SyncEngine = State IDLE, 0 transcript segments and 0 audio files sent |

##### 3.1.15.2.5 Exclude Personal Keywords and Their Violation Events From the Upload

###### 3.1.15.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_006<br>
**Description:** A session with 3 violation events is uploaded; the personal keyword never leaves the device and neither do the 3 violation events, because violation_events is a local-only table that no sync pass reads (A-SP-40). Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | UserTableDao | LiveStateHolder | Supabase |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | State OFFLINE, rows pending | Signed in | 1 session row, 3 violation events, 1 personal keyword | No session LIVE | 0 rows of this session |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| 3. Get the token | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | — |
| 4. Upload the session row | — | Read the dirty rows of one table<br>*Interface: UserTableDao.dirtyRows* | — | Return the rows pending upload<br>*Interface: UserTableDao.dirtyRows* | — | — |
| ↳ | — | Upload the dirty rows with the JWT<br>*Interface: SupabaseRestApi.pushRows* | — | — | — | Store the rows under row-level security<br>*Interface: SupabaseRestApi.pushRows* |
| ↳ | — | Mark the uploaded rows as synchronized<br>*Interface: UserTableDao.markSynced* | — | Clear the dirty flag of the rows not changed since the upload<br>*Interface: UserTableDao.markSynced* | — | — |
| 5. Leave out the local-only tables | — | the constant list of synced tables has no personal_keywords, violation_events or session_reports (TableSpec.sync = false): no read and no pushRows call for them; personal_keywords has no dirty column and countDirty skips it (internal) (internal)<br>*Interface: Not needed* | — | — | — | — |
| 6. Finish the run | — | set state = IDLE; the personal keyword and the 3 violation events stay on the device: violation_events is local-only and not in the loop, and the server holds 0 rows with the local code (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Online | State IDLE | Signed in | Device still holds 1 personal keyword and 3 violation events | No session LIVE | 1 session row, 0 violation events, 0 personal keywords |

###### 3.1.15.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_006

#### Sequence: LD_UserDataSync_UC_001_SQ_006 — Exclude personal keywords and their violation events from the upload   (Scenario: LD_UserDataSync_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=UserTableDao · P6=LiveStateHolder · P7=Supabase
Input States: NetworkMonitor = Offline, then online; SyncEngine = State OFFLINE, rows pending; AuthRepository = Signed in; LiveStateHolder = No session LIVE; UserTableDao = 1 session row, 3 violation events, 1 personal keyword; Supabase = 0 rows of this session
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in; 1 session row is pending with 3 violation events (local-only), 1 produced by the personal keyword shop đối thủ |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE |
| 2.1.3 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user, sent as the Authorization header of every request; Output: AuthRepository = Signed in |
| 2.1.4 | SyncEngine | UserTableDao | UserTableDao.dirtyRows(table, ownerId, limit) | String, String, Int → List<SyncRow> | sync |  | thread=Dispatchers.IO; live_sessions: 1 row |
| 2.1.5 | SyncEngine | Supabase | SupabaseRestApi.pushRows(table, rows) | String, List<SyncRow> → Result<Int> | sync |  | payload: 1 session row |
| 2.1.6 | SyncEngine | UserTableDao | UserTableDao.markSynced(table, ids, upTo) | String, List<String>, Long → Unit | sync |  | thread=Dispatchers.IO; upTo = the largest updated_at read together with the batch: a row changed during the upload keeps dirty = true and goes in the next batch (A-F01-206); the accepted row: dirty = false |
| 2.1.7 | SyncEngine | SyncEngine | the constant list of synced tables has no personal_keywords, violation_events or session_reports (TableSpec.sync = false): no read and no pushRows call for them; personal_keywords has no dirty column and countDirty skips it (internal) | — | self |  | A-F01-210; Output: UserTableDao = Device still holds 1 personal keyword and 3 violation events |
| 2.1.8 | SyncEngine | SyncEngine | set state = IDLE; the 3 violation events stay on the device because violation_events is local-only and not in the loop, and the server holds 0 rows with the local code (internal) | — | self |  | Output: SyncEngine = State IDLE; Output: Supabase = 1 session row, 0 violation events, 0 personal keywords |

#### 3.1.15.3 Edge Scenario

##### 3.1.15.3.1 Send No User Record to the Server in Guest Mode

###### 3.1.15.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_007<br>
**Description:** A guest saves a session title while online; the row is written with the owner guest, is not marked pending and no request reaches the user tables. Trigger: Touch

| Step | SessionRepository | AuthRepository | SyncEngine |
| --- | --- | --- | --- |
| Input State | Row title Live sáng, owner guest | Guest mode, 0 Auth sessions | Idle, collectors registered |
| 1. Save the change locally | Read the owner id of the new row<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — |
| 2. Write the row without the pending mark | write the row to Room: title "Live tối", owner = guest, updated_at = the write time, dirty = false (internal)<br>*Interface: Not needed* | — | — |
| 3. Request the sync run | Ask for a sync run after the local write<br>*Interface: SyncEngine.requestSync* | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* |
| 4. Check the owner | — | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* |
| 5. Stop for the guest | — | — | guest owner: no run, state IDLE; no token is read and 0 requests are sent to the user tables (internal)<br>*Interface: Not needed* |
| → Output State | Row title "Live tối", owner guest, 0 rows pending upload | Guest mode, 0 Auth sessions | State IDLE, 0 requests sent |

###### 3.1.15.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_007

#### Sequence: LD_UserDataSync_UC_001_SQ_007 — Send no user record to the server in guest mode   (Scenario: LD_UserDataSync_UC_001_SC_EDGE_001)
Participants: P1=User · P2=SessionRepository · P3=AuthRepository · P4=SyncEngine
Input States: SessionRepository = Row title Live sáng, owner guest; AuthRepository = Guest mode, 0 Auth sessions; SyncEngine = Idle, collectors registered
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the device is in guest mode and online, 0 Auth sessions |
| 2 | User | SessionRepository | save the change of the session title from "Live sáng" to "Live tối" on S04 (SessionSetup, F02) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SessionRepository | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest |
| 2.2 | SessionRepository | SessionRepository | write the row to Room: title "Live tối", owner = guest, updated_at = the write time, dirty = false (internal) | — | self |  | thread=Dispatchers.IO |
| 2.3 | SessionRepository | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; Output: SessionRepository = Row title "Live tối", owner guest, 0 rows pending upload |
| 2.3.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest; Output: AuthRepository = Guest mode, 0 Auth sessions |
| 2.3.2 | SyncEngine | SyncEngine | guest owner: no run, state IDLE; no token is read and 0 requests are sent to the user tables (internal) | — | self |  | Output: SyncEngine = State IDLE, 0 requests sent |

#### 3.1.15.4 Exception Scenario

##### 3.1.15.4.1 Keep Changes Pending When the Synchronization Fails

###### 3.1.15.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_UserDataSync_UC_001_SQ_008<br>
**Description:** The server does not answer the upload; the 2 rows stay pending, one technical log line is written and the next trigger retries, with no blocking error. Trigger: System

| Step | NetworkMonitor | SyncEngine | AuthRepository | UserTableDao | TechLogStore | AccountDao | LiveStateHolder | TimeSource | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | State SYNCING, 2 pending rows | Signed in | 2 dirty rows | 0 new log lines | tech_logs: n rows | No session LIVE | — | No answer |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the run conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — |
| 2. Check the run conditions | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| 3. Get the token | — | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | — | — | — | — | — | — |
| ↳ | — | keep the refused rows dirty, never drop them, count them in SyncReport.failed, mark the table as FAILED and continue with the next table (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | send the same batch once more with the new JWT; a second 401 or no token ends the pass as FAILED and the rows stay dirty (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. Upload the pending rows | — | Read the dirty rows of one table<br>*Interface: UserTableDao.dirtyRows* | — | Return the rows pending upload<br>*Interface: UserTableDao.dirtyRows* | — | — | — | — | — |
| ↳ | — | Upload the dirty rows with the JWT<br>*Interface: SupabaseRestApi.pushRows* | — | — | — | — | — | — | No answer from the server<br>*Interface: SupabaseRestApi.pushRows* |
| 5. Keep the rows pending | — | the push failed: do not call markSynced, keep all local data unchanged, set state = FAILED (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 6. Write the technical log line | — | Append one technical log line<br>*Interface: TechLogStore.append* | — | — | Store the line without user content<br>*Interface: TechLogStore.append* | — | — | — | — |
| ↳ | — | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | — | — | — | Insert one log row<br>*Interface: AccountDao.insertLog* | Write the row<br>*Interface: AccountDao.insertLog* | — | — | — |
| 7. Wait for the next trigger | — | stop the run and show nothing; the retry waits for the next trigger: CONNECTIVITY, APP_START, LOCAL_WRITE or MANUAL; no timer and no polling (A-F01-218) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Ask again for the access token<br>*Interface: AuthRepository.accessToken* | Refresh the session and return the new token<br>*Interface: AuthRepository.accessToken* | — | — | — | — | — | — |
| → Output State | Online | State FAILED, retry at the next trigger, no error shown | Signed in | 2 of 2 rows still dirty, local data unchanged | 1 log line appended | tech_logs: n + 1 rows | No session LIVE | Time of the log line read | No row stored |

###### 3.1.15.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_001_SQ_008

#### Sequence: LD_UserDataSync_UC_001_SQ_008 — Keep the changes pending when the synchronization fails   (Scenario: LD_UserDataSync_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=NetworkMonitor · P3=SyncEngine · P4=AuthRepository · P5=UserTableDao · P6=TechLogStore · P7=AccountDao · P8=LiveStateHolder · P9=TimeSource · P10=Supabase
Input States: NetworkMonitor = Offline, then online; SyncEngine = State SYNCING, 2 pending rows; AuthRepository = Signed in; LiveStateHolder = No session LIVE; UserTableDao = 2 dirty rows; Supabase = No answer; TechLogStore = 0 new log lines; AccountDao = tech_logs: n rows
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the user is signed in; 2 rows are pending upload |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | SyncEngine | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | SyncEngine | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account |
| 2.1.2 | SyncEngine | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE |
| 2.1.3 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user, sent as the Authorization header of every request; Output: AuthRepository = Signed in |
| 2.1.4 | SyncEngine | UserTableDao | UserTableDao.dirtyRows(table, ownerId, limit) | String, String, Int → List<SyncRow> | sync |  | thread=Dispatchers.IO; live_sessions: 2 dirty rows; Output: UserTableDao = 2 of 2 rows still dirty, local data unchanged |
| 2.1.5 | SyncEngine | Supabase | SupabaseRestApi.pushRows(table, rows) | String, List<SyncRow> → Result<Int> | sync |  | no answer: the call times out and returns a failed result; Output: Supabase = No row stored |
| 2.1.6 | SyncEngine | SyncEngine | no answer, timeout or a 5xx answer: do not call markSynced, keep all local data unchanged, set state = FAILED (internal) | — | self | alt [no answer, timeout or 5xx answer] |  |
| 2.1.6.1 | — | — | — | — | — | else [401 Unauthorized: the JWT has expired] | the token is refreshed once (A-F01-218) |
| 2.1.6.2 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | second call after the 401: the repository refreshes the session and returns the new JWT; null when it cannot be refreshed |
| 2.1.6.3 | SyncEngine | SyncEngine | send the same batch once more with the new JWT; a second 401 or no token ends the pass as FAILED and the rows stay dirty (internal) | — | self |  |  |
| 2.1.6.4 | — | — | — | — | — | else [400-level answer: the server refuses the batch] | RLS or validation refuses the rows (A-F01-218) |
| 2.1.6.5 | SyncEngine | SyncEngine | keep the refused rows dirty, never drop them, count them in SyncReport.failed, mark the table as FAILED and continue with the next table (internal) | — | self |  | the same rows are sent again at the next trigger; no row is lost |
| 2.1.6.6 | — | — | — | — | — | end |  |
| 2.1.7 | SyncEngine | TechLogStore | TechLogStore.append(source, message) | String, String → Unit | sync |  | source sync; one short line without user content |
| 2.1.7.1 | TechLogStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | time of the log line; Output: TimeSource = Time of the log line read |
| 2.1.7.2 | TechLogStore | AccountDao | AccountDao.insertLog(entity) | TechLogEntity → Unit | sync |  | thread=Dispatchers.IO; 1 row added to tech_logs; Output: TechLogStore = 1 log line appended; Output: AccountDao = tech_logs: n + 1 rows |
| 2.1.8 | SyncEngine | SyncEngine | stop the run and show nothing; the retry waits for the next trigger: CONNECTIVITY, APP_START, LOCAL_WRITE or MANUAL; no timer and no polling (A-F01-218) (internal) | — | self |  | Output: SyncEngine = State FAILED, retry at the next trigger, no error shown |

---

### 3.1.16 UserDataSync – Apply Retention Periods

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_UserDataSync_UC_002<br>
**Description:** The SW shall delete violation events older than 12 months and transcripts and technical logs older than 30 days, and shall never store audio.

#### 3.1.16.1 Main Scenario

##### 3.1.16.1.1 Delete Violation Events Older Than 12 Months

###### 3.1.16.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_UserDataSync_UC_002_SQ_001<br>
**Description:** At the daily run with no LIVE session, the event of 13 months ago and the report snapshot of a session that ended 13 months ago are deleted from the device, the 2-month-old ones and the snapshot of a session without endedAtMs stay (A-SP-45); nothing is purged on the server because the server never receives these data (A-SP-40). Trigger: System

| Step | RetentionWorker | LocalDataManager | ViolationRepository | ReportRepository | AccountDao | TechLogStore | LiveStateHolder | AppDispatchers | TimeSource | WorkManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle | Idle | 2 violation events: event time 13 months ago (1), 2 months ago (1) | 3 report snapshots with violation figures: session ended 13 months ago (1), ended 2 months ago (1), without endedAtMs (1) | No transcript older than 30 days | No log line older than 30 days | No session LIVE | — | — | Daily work scheduled |
| 1. Start the daily work | Run the pass unless a session is LIVE<br>*Interface: RetentionWorker.doWork* | — | — | — | — | — | — | — | — | Run one retention pass<br>*Interface: RetentionWorker.doWork* |
| 2. Check the LIVE flag | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 3. Apply the retention | Ask to apply the retention periods<br>*Interface: LocalDataManager.applyRetention* | Delete the expired events, snapshots, transcripts and log lines<br>*Interface: LocalDataManager.applyRetention* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| 4. Delete the old violation events | — | Delete the violation events older than the cutoff<br>*Interface: ViolationRepository.purgeOlderThan* | Delete the expired events<br>*Interface: ViolationRepository.purgeOlderThan* | — | — | — | — | — | — | — |
| ↳ | — | Ask to delete the violation snapshots of the reports older than the cutoff<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | Delete the violation figures of the expired snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — | — | — | — | — |
| ↳ | — | Delete the transcript rows older than the cutoff<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | — | — | — |
| ↳ | — | Ask to delete the log lines older than the cutoff<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | Delete the expired log lines<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | — |
| ↳ | — | — | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteLogsOlderThan* | Delete the log rows older than the cutoff<br>*Interface: AccountDao.deleteLogsOlderThan* | — | — | — | — |
| ↳ | — | return the report: 1 violation event, 1 report snapshot, 0 transcripts and 0 log lines deleted; no audio is stored by any component, so none is deleted (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 5. Return the outcome | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Outcome SUCCESS | Report: 1 violation event deleted, 1 report snapshot purged, 0 audio files exist | 1 violation event kept, the 2-month event | 1 snapshot purged, the 2-month snapshot and the snapshot without endedAtMs kept | 0 rows deleted | 0 log lines deleted | No session LIVE | — | — | Next run in 1 day |

###### 3.1.16.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_002_SQ_001

#### Sequence: LD_UserDataSync_UC_002_SQ_001 — Delete the violation events older than 12 months   (Scenario: LD_UserDataSync_UC_002_SC_MAIN_001)
Participants: P1=System · P2=RetentionWorker · P3=LocalDataManager · P4=ViolationRepository · P5=ReportRepository · P6=AccountDao · P7=TechLogStore · P8=LiveStateHolder · P9=AppDispatchers · P10=TimeSource · P11=WorkManager
Input States: WorkManager = Daily work scheduled; RetentionWorker = Idle; LiveStateHolder = No session LIVE; LocalDataManager = Idle; ViolationRepository = 2 violation events: event time 13 months ago (1), 2 months ago (1); ReportRepository = 3 report snapshots with violation figures: session ended 13 months ago (1), ended 2 months ago (1), without endedAtMs (1); AccountDao = No transcript older than 30 days; TechLogStore = No log line older than 30 days
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the daily work is scheduled; no session is LIVE; 2 violation events and 2 report snapshots are stored |
| 2 | System | WorkManager | WorkManager starts the daily retention work (the first run follows the app start) | — | async |  | Trigger: System; thread=WorkManager worker; the work was scheduled by RetentionScheduler.schedule at the app start (A-F01-212); RetentionWorker only runs doWork |
| 2.1 | WorkManager | RetentionWorker | RetentionWorker.doWork() | — → WorkOutcome | sync |  | Output: WorkManager = Next run in 1 day |
| 2.1.1 | RetentionWorker | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE; the purge is made of short steps; when a session becomes LIVE during the pass the remaining steps are skipped and the next daily run does them (A-F01-219) |
| 2.1.2 | RetentionWorker | LocalDataManager | LocalDataManager.applyRetention() | — → RetentionReport | sync |  |  |
| 2.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the purge runs on the IO dispatcher |
| 2.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now; the cutoffs are 12 calendar months and 30 days before now |
| 2.1.2.3 | LocalDataManager | ViolationRepository | ViolationRepository.purgeOlderThan(cutoffMs) | Long → Int | sync |  | cutoff = now minus 12 months, compared with the time of the event: the 13-month event is deleted, the 2-month event stays; Output: ViolationRepository = 1 violation event kept, the 2-month event |
| 2.1.2.4 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | cutoff = now minus 12 months, compared with endedAtMs of the session: the violation figures of the snapshot ended 13 months ago are purged, the 2-month snapshot and the snapshot without endedAtMs stay; Output: ReportRepository = 1 snapshot purged, the 2-month snapshot and the snapshot without endedAtMs kept |
| 2.1.2.5 | LocalDataManager | AccountDao | AccountDao.deleteTranscriptsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; cutoff = now minus 30 days: 0 transcripts deleted |
| 2.1.2.6 | LocalDataManager | TechLogStore | TechLogStore.purgeOlderThan(cutoffMs) | Long → Int | sync |  | cutoff = now minus 30 days: 0 log lines deleted |
| 2.1.2.6.1 | TechLogStore | AccountDao | AccountDao.deleteLogsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; 0 rows deleted; Output: AccountDao = 0 rows deleted; Output: TechLogStore = 0 log lines deleted |
| 2.1.2.7 | LocalDataManager | LocalDataManager | return the report: 1 violation event, 1 report snapshot, 0 transcripts and 0 log lines deleted; no audio is stored by any component, so none is deleted (internal) | — | self |  | Output: LocalDataManager = Report: 1 violation event deleted, 1 report snapshot purged, 0 audio files exist |
| 2.1.3 | RetentionWorker | RetentionWorker | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal) | — | self |  | Output: RetentionWorker = Outcome SUCCESS |

#### 3.1.16.2 Alternate Scenario

##### 3.1.16.2.1 Delete Transcripts and Technical Logs Older Than 30 Days

###### 3.1.16.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_UserDataSync_UC_002_SQ_002<br>
**Description:** At the daily run, the transcript and the 2 log lines older than 30 days are deleted, and the 5-day transcript and the 3 recent log lines are kept. Trigger: System

| Step | RetentionWorker | LocalDataManager | ViolationRepository | ReportRepository | AccountDao | TechLogStore | LiveStateHolder | AppDispatchers | TimeSource | WorkManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle | Idle | No event older than 12 months | No snapshot older than 12 months | 2 transcripts (31 days, 5 days) | 5 log lines (2 of 31 days, 3 of 2 days) | No session LIVE | — | — | Daily work scheduled |
| 1. Start the daily work | Run the pass unless a session is LIVE<br>*Interface: RetentionWorker.doWork* | — | — | — | — | — | — | — | — | Run one retention pass<br>*Interface: RetentionWorker.doWork* |
| 2. Check the LIVE flag | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 3. Apply the retention | Ask to apply the retention periods<br>*Interface: LocalDataManager.applyRetention* | Delete the expired events, snapshots, transcripts and log lines<br>*Interface: LocalDataManager.applyRetention* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Delete the violation events older than the cutoff<br>*Interface: ViolationRepository.purgeOlderThan* | Delete the expired events<br>*Interface: ViolationRepository.purgeOlderThan* | — | — | — | — | — | — | — |
| ↳ | — | Ask to delete the violation snapshots of the reports older than the cutoff<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | Delete the violation figures of the expired snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — | — | — | — | — |
| 4. Delete the old transcripts | — | Delete the transcript rows older than the cutoff<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | — | — | — |
| 5. Delete the old log lines | — | Ask to delete the log lines older than the cutoff<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | Delete the expired log lines<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | — |
| ↳ | — | — | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteLogsOlderThan* | Delete the log rows older than the cutoff<br>*Interface: AccountDao.deleteLogsOlderThan* | — | — | — | — |
| ↳ | — | return the report: 0 violation events, 0 report snapshots, 1 transcript and 2 log lines deleted (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Return the outcome | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Outcome SUCCESS | Report: 1 transcript and 2 log lines deleted | 0 events deleted | 0 snapshots purged | 1 transcript (5 days) and 3 log lines kept, 0 older than 30 days | 3 log lines kept | No session LIVE | — | — | Next run in 1 day |

###### 3.1.16.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_002_SQ_002

#### Sequence: LD_UserDataSync_UC_002_SQ_002 — Delete the transcripts and log lines older than 30 days   (Scenario: LD_UserDataSync_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=RetentionWorker · P3=LocalDataManager · P4=ViolationRepository · P5=ReportRepository · P6=AccountDao · P7=TechLogStore · P8=LiveStateHolder · P9=AppDispatchers · P10=TimeSource · P11=WorkManager
Input States: WorkManager = Daily work scheduled; RetentionWorker = Idle; LiveStateHolder = No session LIVE; LocalDataManager = Idle; ViolationRepository = No event older than 12 months; ReportRepository = No snapshot older than 12 months; AccountDao = 2 transcripts (31 days, 5 days); TechLogStore = 5 log lines (2 of 31 days, 3 of 2 days)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the daily work is scheduled; no session is LIVE; 2 transcripts and 5 log lines are stored |
| 2 | System | WorkManager | WorkManager starts the daily retention work (the first run follows the app start) | — | async |  | Trigger: System; thread=WorkManager worker; the work was scheduled by RetentionScheduler.schedule at the app start (A-F01-212); RetentionWorker only runs doWork |
| 2.1 | WorkManager | RetentionWorker | RetentionWorker.doWork() | — → WorkOutcome | sync |  | Output: WorkManager = Next run in 1 day |
| 2.1.1 | RetentionWorker | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE; the purge is made of short steps; when a session becomes LIVE during the pass the remaining steps are skipped and the next daily run does them (A-F01-219) |
| 2.1.2 | RetentionWorker | LocalDataManager | LocalDataManager.applyRetention() | — → RetentionReport | sync |  |  |
| 2.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the purge runs on the IO dispatcher |
| 2.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now; the cutoff of transcripts and log lines is now minus 30 days |
| 2.1.2.3 | LocalDataManager | ViolationRepository | ViolationRepository.purgeOlderThan(cutoffMs) | Long → Int | sync |  | cutoff = now minus 12 months: 0 violation events deleted; Output: ViolationRepository = 0 events deleted |
| 2.1.2.4 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | cutoff = now minus 12 months: 0 snapshots purged; Output: ReportRepository = 0 snapshots purged |
| 2.1.2.5 | LocalDataManager | AccountDao | AccountDao.deleteTranscriptsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; the 31-day transcript is deleted, the 5-day transcript stays: returns 1 |
| 2.1.2.6 | LocalDataManager | TechLogStore | TechLogStore.purgeOlderThan(cutoffMs) | Long → Int | sync |  | cutoff = now minus 30 days |
| 2.1.2.6.1 | TechLogStore | AccountDao | AccountDao.deleteLogsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; the 2 lines of 31 days are deleted, the 3 lines of 2 days stay: returns 2; Output: AccountDao = 1 transcript (5 days) and 3 log lines kept, 0 older than 30 days; Output: TechLogStore = 3 log lines kept |
| 2.1.2.7 | LocalDataManager | LocalDataManager | return the report: 0 violation events, 0 report snapshots, 1 transcript and 2 log lines deleted (internal) | — | self |  | Output: LocalDataManager = Report: 1 transcript and 2 log lines deleted |
| 2.1.3 | RetentionWorker | RetentionWorker | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal) | — | self |  | Output: RetentionWorker = Outcome SUCCESS |

#### 3.1.16.3 Edge Scenario

##### 3.1.16.3.1 Keep a Transcript Exactly 30 Days Old

###### 3.1.16.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_UserDataSync_UC_002_SQ_003<br>
**Description:** The cutoff comparison is strict: the transcript aged exactly 30 days is kept and the transcript aged 30 days and 1 minute is deleted. Trigger: System

| Step | RetentionWorker | LocalDataManager | ViolationRepository | ReportRepository | AccountDao | TechLogStore | LiveStateHolder | AppDispatchers | TimeSource | WorkManager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Idle | Idle | No event older than 12 months | No snapshot older than 12 months | 2 transcripts: aged exactly 30 days, aged 30 days and 1 minute | No log line older than 30 days | No session LIVE | — | — | Daily work scheduled |
| 1. Start the daily work | Run the pass unless a session is LIVE<br>*Interface: RetentionWorker.doWork* | — | — | — | — | — | — | — | — | Run one retention pass<br>*Interface: RetentionWorker.doWork* |
| 2. Check the LIVE flag | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 3. Apply the retention | Ask to apply the retention periods<br>*Interface: LocalDataManager.applyRetention* | Delete the expired events, snapshots, transcripts and log lines<br>*Interface: LocalDataManager.applyRetention* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Delete the violation events older than the cutoff<br>*Interface: ViolationRepository.purgeOlderThan* | Delete the expired events<br>*Interface: ViolationRepository.purgeOlderThan* | — | — | — | — | — | — | — |
| ↳ | — | Ask to delete the violation snapshots of the reports older than the cutoff<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | Delete the violation figures of the expired snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — | — | — | — | — |
| 4. Compare the age with the cutoff | — | Delete the transcript rows older than the cutoff<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteTranscriptsOlderThan* | — | — | — | — | — |
| ↳ | — | — | — | — | delete the rows with created_at before the cutoff; a row at exactly the cutoff is kept (equal is kept) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Ask to delete the log lines older than the cutoff<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | Delete the expired log lines<br>*Interface: TechLogStore.purgeOlderThan* | — | — | — | — |
| ↳ | — | — | — | — | Delete the expired rows<br>*Interface: AccountDao.deleteLogsOlderThan* | Delete the log rows older than the cutoff<br>*Interface: AccountDao.deleteLogsOlderThan* | — | — | — | — |
| ↳ | — | return the report: 0 violation events, 0 report snapshots, 1 transcript and 0 log lines deleted (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 5. Return the outcome | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Outcome SUCCESS | Report: 1 transcript deleted | 0 events deleted | 0 snapshots purged | 1 transcript kept, the one aged exactly 30 days, 0 older than 30 days | 0 log lines deleted | No session LIVE | — | — | Next run in 1 day |

###### 3.1.16.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_002_SQ_003

#### Sequence: LD_UserDataSync_UC_002_SQ_003 — Keep a transcript exactly 30 days old   (Scenario: LD_UserDataSync_UC_002_SC_EDGE_001)
Participants: P1=System · P2=RetentionWorker · P3=LocalDataManager · P4=ViolationRepository · P5=ReportRepository · P6=AccountDao · P7=TechLogStore · P8=LiveStateHolder · P9=AppDispatchers · P10=TimeSource · P11=WorkManager
Input States: WorkManager = Daily work scheduled; RetentionWorker = Idle; LiveStateHolder = No session LIVE; LocalDataManager = Idle; ViolationRepository = No event older than 12 months; ReportRepository = No snapshot older than 12 months; AccountDao = 2 transcripts: aged exactly 30 days, aged 30 days and 1 minute; TechLogStore = No log line older than 30 days
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; the daily work is scheduled; no session is LIVE; 2 transcripts are stored |
| 2 | System | WorkManager | WorkManager starts the daily retention work (the first run follows the app start) | — | async |  | Trigger: System; thread=WorkManager worker; the work was scheduled by RetentionScheduler.schedule at the app start (A-F01-212); RetentionWorker only runs doWork |
| 2.1 | WorkManager | RetentionWorker | RetentionWorker.doWork() | — → WorkOutcome | sync |  | Output: WorkManager = Next run in 1 day |
| 2.1.1 | RetentionWorker | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE; the purge is made of short steps; when a session becomes LIVE during the pass the remaining steps are skipped and the next daily run does them (A-F01-219) |
| 2.1.2 | RetentionWorker | LocalDataManager | LocalDataManager.applyRetention() | — → RetentionReport | sync |  |  |
| 2.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the purge runs on the IO dispatcher |
| 2.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | now = T; the cutoff of transcripts and log lines is T minus 30 days |
| 2.1.2.3 | LocalDataManager | ViolationRepository | ViolationRepository.purgeOlderThan(cutoffMs) | Long → Int | sync |  | 0 violation events deleted; Output: ViolationRepository = 0 events deleted |
| 2.1.2.4 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | 0 snapshots purged; Output: ReportRepository = 0 snapshots purged |
| 2.1.2.5 | LocalDataManager | AccountDao | AccountDao.deleteTranscriptsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; returns 1: only the transcript aged 30 days and 1 minute is deleted |
| 2.1.2.5.1 | AccountDao | AccountDao | delete the rows with created_at before the cutoff; a row at exactly the cutoff is kept (equal is kept) (internal) | — | self |  |  |
| 2.1.2.6 | LocalDataManager | TechLogStore | TechLogStore.purgeOlderThan(cutoffMs) | Long → Int | sync |  | 0 log lines deleted |
| 2.1.2.6.1 | TechLogStore | AccountDao | AccountDao.deleteLogsOlderThan(cutoffMs) | Long → Int | sync |  | thread=Dispatchers.IO; 0 rows deleted; Output: AccountDao = 1 transcript kept, the one aged exactly 30 days, 0 older than 30 days; Output: TechLogStore = 0 log lines deleted |
| 2.1.2.7 | LocalDataManager | LocalDataManager | return the report: 0 violation events, 0 report snapshots, 1 transcript and 0 log lines deleted (internal) | — | self |  | Output: LocalDataManager = Report: 1 transcript deleted |
| 2.1.3 | RetentionWorker | RetentionWorker | return the outcome SUCCESS and let WorkManager schedule the next run in 1 day (internal) | — | self |  | Output: RetentionWorker = Outcome SUCCESS |

#### 3.1.16.4 Exception Scenario

*None defined.*

---

### 3.1.17 UserDataSync – Record and Upload Anonymous Telemetry

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_UserDataSync_UC_003<br>
**Description:** The SW shall record the anonymous telemetry events of the §12 list only when consent item (c) is granted, and shall upload them when the network is available and no session is in LIVE state.

#### 3.1.17.1 Main Scenario

##### 3.1.17.1.1 Queue an Anonymous Telemetry Event With Consent

###### 3.1.17.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_UserDataSync_UC_003_SQ_001<br>
**Description:** A violation reaches the live engine while consent (c) is granted; one event with 5 fields is queued in Room and the live path does not wait. Trigger: System

| Step | LiveEngine | TelemetryQueue | ConsentStore | AccountPrefs | AccountDao | TimeSource | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | LIVE, 1 violation reported | Collectors registered, queue empty | Consent (c) granted | Install id absent or stored | 0 queued events | — | — |
| 1. Report the violation | Offer the event violation without waiting<br>*Interface: TelemetryQueue.record* | Queue the event only while consent (c) is granted<br>*Interface: TelemetryQueue.record* | — | — | — | — | — |
| 2. Check consent (c) | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — |
| 3. Complete the event | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* | — |
| ↳ | — | Read the anonymous install id<br>*Interface: AccountPrefs.installId* | — | Return the stored id, created at first use<br>*Interface: AccountPrefs.installId* | — | — | — |
| 4. Store the event | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | Insert one telemetry row<br>*Interface: AccountDao.insertTelemetry* | — | — | Write the row<br>*Interface: AccountDao.insertTelemetry* | — | — |
| → Output State | LIVE, not blocked by the telemetry | 1 event queued | Consent (c) granted | 1 anonymous install id stored | Telemetry queue +1 event with exactly 5 fields | Event time read | — |

###### 3.1.17.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_003_SQ_001

#### Sequence: LD_UserDataSync_UC_003_SQ_001 — Queue an anonymous telemetry event with consent   (Scenario: LD_UserDataSync_UC_003_SC_MAIN_001)
Participants: P1=System · P2=LiveEngine · P3=TelemetryQueue · P4=ConsentStore · P5=AccountPrefs · P6=AccountDao · P7=TimeSource · P8=AppDispatchers
Input States: LiveEngine = LIVE, 1 violation reported; TelemetryQueue = Collectors registered, queue empty; ConsentStore = Consent (c) granted; AccountPrefs = Install id absent or stored; AccountDao = 0 queued events
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; a session is LIVE; consent (c) is granted |
| 2 | System | LiveEngine | the Guardian reports the violation of a dictionary term to LiveEngine | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 2.1 | LiveEngine | TelemetryQueue | TelemetryQueue.record(event) | TelemetryEvent → Unit | async |  | thread=Dispatchers.IO; TelemetryEvent(violation, dictVersion = 3, asrEngine = sherpa-onnx); example values; Output: LiveEngine = LIVE, not blocked by the telemetry; the name is a value of TelemetryEventName: session_started, violation, milestone_done, asr_error or fallback_entered (A-F01-213) |
| 2.1.1 | TelemetryQueue | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | telemetry = true; Output: ConsentStore = Consent (c) granted |
| 2.1.2 | TelemetryQueue | TimeSource | TimeSource.nowMs() | — → Long | sync |  | the event time; Output: TimeSource = Event time read |
| 2.1.3 | TelemetryQueue | AccountPrefs | AccountPrefs.installId() | — → String | sync |  | anonymous install id, created at the first use and kept; Output: AccountPrefs = 1 anonymous install id stored |
| 2.1.4 | TelemetryQueue | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the write runs off the live path |
| 2.1.5 | TelemetryQueue | AccountDao | AccountDao.insertTelemetry(entity) | TelemetryEntity → Unit | sync |  | thread=Dispatchers.IO; 1 row with exactly 5 fields: name, time, dict_version, asr_engine, install id; 0 user ids, 0 emails, 0 transcript or matched texts; Output: TelemetryQueue = 1 event queued; Output: AccountDao = Telemetry queue +1 event with exactly 5 fields |

#### 3.1.17.2 Alternate Scenario

##### 3.1.17.2.1 Queue No Telemetry Event Without Consent

###### 3.1.17.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_UserDataSync_UC_003_SQ_002<br>
**Description:** A violation reaches the live engine while consent (c) is not granted; the event is dropped with no install id, no row and no request. Trigger: System

| Step | LiveEngine | TelemetryQueue | ConsentStore |
| --- | --- | --- | --- |
| Input State | LIVE, 1 violation reported | Collectors registered, queue empty | Consent (c) not granted |
| 1. Report the violation | Offer the event violation without waiting<br>*Interface: TelemetryQueue.record* | Queue the event only while consent (c) is granted<br>*Interface: TelemetryQueue.record* | — |
| 2. Check consent (c) | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* |
| 3. Drop the event | — | drop the event: create no install id, write no row, send no request; the live path is not affected (internal)<br>*Interface: Not needed* | — |
| → Output State | LIVE, not blocked | Queue = 0 events, 0 install ids, 0 telemetry requests sent | Consent (c) not granted |

###### 3.1.17.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_003_SQ_002

#### Sequence: LD_UserDataSync_UC_003_SQ_002 — Queue no telemetry event without consent   (Scenario: LD_UserDataSync_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=LiveEngine · P3=TelemetryQueue · P4=ConsentStore
Input States: LiveEngine = LIVE, 1 violation reported; TelemetryQueue = Collectors registered, queue empty; ConsentStore = Consent (c) not granted
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; a session is LIVE; consent (c) is not granted (default) |
| 2 | System | LiveEngine | the Guardian reports the violation of a dictionary term to LiveEngine | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 2.1 | LiveEngine | TelemetryQueue | TelemetryQueue.record(event) | TelemetryEvent → Unit | async |  | thread=Dispatchers.IO; TelemetryEvent(violation, dictVersion = 3, asrEngine = sherpa-onnx); example values; Output: LiveEngine = LIVE, not blocked |
| 2.1.1 | TelemetryQueue | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | telemetry = false: consent (c) is off by default; Output: ConsentStore = Consent (c) not granted |
| 2.1.2 | TelemetryQueue | TelemetryQueue | drop the event: create no install id, write no row, send no request; the live path is not affected (internal) | — | self |  | Output: TelemetryQueue = Queue = 0 events, 0 install ids, 0 telemetry requests sent |

##### 3.1.17.2.2 Upload Queued Telemetry When the Network Is Available

###### 3.1.17.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_003_SC_ALTERNATE_002<br>
**Sequence ID:** LD_UserDataSync_UC_003_SQ_003<br>
**Description:** The network returns with consent (c) granted and no LIVE session; the 5 queued events go out in one insert-only request and are removed from the queue. Trigger: System

| Step | NetworkMonitor | TelemetryQueue | ConsentStore | AccountDao | LiveStateHolder | AppDispatchers | Supabase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | 5 events queued | Consent (c) granted | 5 queued events with 5 fields | No session LIVE | — | Insert-only table empty of these events |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the upload conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — |
| 2. Check the upload conditions | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — | — |
| 3. Read the batch | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | Read the next batch of queued events<br>*Interface: AccountDao.pendingTelemetry* | — | Return up to the limit of rows<br>*Interface: AccountDao.pendingTelemetry* | — | — | — |
| 4. Upload the batch | — | Upload the batch of 5 events<br>*Interface: SupabaseRestApi.insertTelemetry* | — | — | — | — | Insert the batch into the insert-only table<br>*Interface: SupabaseRestApi.insertTelemetry* |
| 5. Remove the uploaded events | — | Delete the uploaded events<br>*Interface: AccountDao.deleteTelemetry* | — | Delete the rows by id<br>*Interface: AccountDao.deleteTelemetry* | — | — | — |
| → Output State | Online | Queue = 0 events, 1 batch sent | Consent (c) granted | 0 queued events | No session LIVE | — | 5 events in 1 batch, 0 user identifiers |

###### 3.1.17.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_003_SQ_003

#### Sequence: LD_UserDataSync_UC_003_SQ_003 — Upload the queued telemetry in one batch   (Scenario: LD_UserDataSync_UC_003_SC_ALTERNATE_002)
Participants: P1=System · P2=NetworkMonitor · P3=TelemetryQueue · P4=ConsentStore · P5=AccountDao · P6=LiveStateHolder · P7=AppDispatchers · P8=Supabase
Input States: NetworkMonitor = Offline, then online; TelemetryQueue = 5 events queued, the oldest one 24 h old; LiveStateHolder = No session LIVE; ConsentStore = Consent (c) granted; AccountDao = 5 queued events with 5 fields; Supabase = Insert-only table empty of these events
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; consent (c) is granted; 5 events are queued; no session is LIVE |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | TelemetryQueue | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | TelemetryQueue | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE; a session that becomes LIVE during the upload stops the pass after the batch in flight; the events of an unanswered batch stay queued (A-F01-219) |
| 2.1.2 | TelemetryQueue | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | telemetry = true; Output: ConsentStore = Consent (c) granted |
| 2.1.3 | TelemetryQueue | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | the upload runs on the IO dispatcher |
| 2.1.4 | TelemetryQueue | AccountDao | AccountDao.pendingTelemetry(limit) | Int → List<TelemetryEntity> | sync |  | thread=Dispatchers.IO; the 5 oldest events, limit 50 per batch; a pass starts when 50 events are queued or the oldest event is 24 h old, and the device is online (A-F01-224) |
| 2.1.5 | TelemetryQueue | Supabase | SupabaseRestApi.insertTelemetry(batch) | List<TelemetryEntity> → Result<Int> | sync |  | 1 request with 5 events, insert-only; no JWT and no user identifier; Output: Supabase = 5 events in 1 batch, 0 user identifiers; the endpoint is the Edge Function of the project that inserts into telemetry_events; the table has no owner column (A-F01-224) |
| 2.1.6 | TelemetryQueue | AccountDao | AccountDao.deleteTelemetry(ids) | List<Long> → Int | sync |  | thread=Dispatchers.IO; the 5 accepted events are deleted; the queue holds 0 events; Output: TelemetryQueue = Queue = 0 events, 1 batch sent; Output: AccountDao = 0 queued events |

##### 3.1.17.2.3 Queue No Violation Telemetry Event for a Personal Keyword

###### 3.1.17.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_003_SC_ALTERNATE_003<br>
**Sequence ID:** LD_UserDataSync_UC_003_SQ_004<br>
**Description:** A violation of the personal keyword shop đối thủ reaches the live engine; no telemetry call is made and the event stays in the local database only. Trigger: System

| Step | LiveEngine | ViolationLogger | ViolationRepository |
| --- | --- | --- | --- |
| Input State | LIVE, 1 personal keyword matched | Idle | 0 events of the personal keyword |
| 1. Report the personal match | read the source label of the match: PERSONAL, the entry added by the user (internal)<br>*Interface: Not needed* | — | — |
| 2. Skip the telemetry call | call TelemetryQueue.record 0 times, so no event and no local term id enter the queue (internal)<br>*Interface: Not needed* | — | — |
| 3. Keep the event on the device | — | Store one violation event<br>*Interface: ViolationRepository.insert* | Write the event: term, time, severity<br>*Interface: ViolationRepository.insert* |
| → Output State | LIVE, 0 telemetry calls, 0 events queued | Event handed over | 1 violation event of the personal keyword, local only |

###### 3.1.17.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_003_SQ_004

#### Sequence: LD_UserDataSync_UC_003_SQ_004 — Queue no violation event for a personal keyword   (Scenario: LD_UserDataSync_UC_003_SC_ALTERNATE_003)
Participants: P1=System · P2=LiveEngine · P3=ViolationLogger · P4=ViolationRepository
Input States: LiveEngine = LIVE, 1 personal keyword matched; ViolationLogger = Idle; ViolationRepository = 0 events of the personal keyword
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; a session is LIVE; consent (c) is granted; the user holds the personal keyword shop đối thủ |
| 2 | System | LiveEngine | the Guardian reports the match of the personal keyword "shop đối thủ" to LiveEngine | — | async |  | Trigger: System; thread=Dispatchers.Default |
| 2.1 | LiveEngine | LiveEngine | read the source label of the match: PERSONAL, the entry added by the user (internal) | — | self |  |  |
| 2.2 | LiveEngine | LiveEngine | call TelemetryQueue.record 0 times, so no event and no local term id enter the queue (internal) | — | self |  | Output: LiveEngine = LIVE, 0 telemetry calls, 0 events queued |
| 3 | System | ViolationLogger | LiveEngine hands the same match to the violation logger (F08) | — | async |  | thread=Dispatchers.IO |
| 3.1 | ViolationLogger | ViolationRepository | ViolationRepository.insert(event) | ViolationEvent → Unit | sync |  | event row with the local term code; stored in the local database only; Output: ViolationLogger = Event handed over; Output: ViolationRepository = 1 violation event of the personal keyword, local only |

#### 3.1.17.3 Edge Scenario

*None defined.*

#### 3.1.17.4 Exception Scenario

##### 3.1.17.4.1 Keep Queued Telemetry When the Upload Fails

###### 3.1.17.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_UserDataSync_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_UserDataSync_UC_003_SQ_005<br>
**Description:** The sink does not answer the batch; the 5 events stay in the queue, no error is shown and the next trigger retries. Trigger: System

| Step | NetworkMonitor | TelemetryQueue | ConsentStore | AccountDao | LiveStateHolder | Supabase |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Offline, then online | 5 events queued | Consent (c) granted | 5 queued events | No session LIVE | No answer |
| 1. Regain the network | Publish true because the device is online<br>*Interface: NetworkMonitor.isOnline* | Receive true and re-check the upload conditions<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — |
| 2. Check the upload conditions | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | Collect the consent state<br>*Interface: ConsentStore.state* | Publish the consent state of the current owner<br>*Interface: ConsentStore.state* | — | — | — |
| 3. Read the batch | — | Read the next batch of queued events<br>*Interface: AccountDao.pendingTelemetry* | — | Return up to the limit of rows<br>*Interface: AccountDao.pendingTelemetry* | — | — |
| 4. Upload the batch | — | Upload the batch of 5 events<br>*Interface: SupabaseRestApi.insertTelemetry* | — | — | — | No answer from the sink<br>*Interface: SupabaseRestApi.insertTelemetry* |
| 5. Keep the queue | — | the upload failed: delete no row and show no error; the next trigger retries (online true, LIVE false or a new event) (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Online | Queue = 5 of 5 events kept, no error shown, retry at the next trigger | Consent (c) granted | 5 queued events kept | No session LIVE | 0 events stored |

###### 3.1.17.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_UserDataSync_UC_003_SQ_005

#### Sequence: LD_UserDataSync_UC_003_SQ_005 — Keep the queued telemetry when the upload fails   (Scenario: LD_UserDataSync_UC_003_SC_EXCEPTION_001)
Participants: P1=System · P2=NetworkMonitor · P3=TelemetryQueue · P4=ConsentStore · P5=AccountDao · P6=LiveStateHolder · P7=Supabase
Input States: NetworkMonitor = Offline, then online; TelemetryQueue = 5 events queued, the oldest one 24 h old; LiveStateHolder = No session LIVE; ConsentStore = Consent (c) granted; AccountDao = 5 queued events; Supabase = No answer
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; collectors registered; consent (c) is granted; 5 events are queued; no session is LIVE |
| 2 | System | NetworkMonitor | the device regains network connectivity: NetworkMonitor sets isOnline = true | — | async |  | Trigger: System; thread=Main |
| 2.1 | NetworkMonitor | TelemetryQueue | NetworkMonitor.isOnline() | — → Boolean | async |  | thread=Dispatchers.IO; Output: NetworkMonitor = Online |
| 2.1.1 | TelemetryQueue | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: no session is LIVE; Output: LiveStateHolder = No session LIVE; a session that becomes LIVE during the upload stops the pass after the batch in flight; the events of an unanswered batch stay queued (A-F01-219) |
| 2.1.2 | TelemetryQueue | ConsentStore | ConsentStore.state() | — → StateFlow<ConsentState> | sync |  | telemetry = true; Output: ConsentStore = Consent (c) granted |
| 2.1.3 | TelemetryQueue | AccountDao | AccountDao.pendingTelemetry(limit) | Int → List<TelemetryEntity> | sync |  | thread=Dispatchers.IO; the 5 oldest events, limit 50 per batch; Output: AccountDao = 5 queued events kept; a pass starts when 50 events are queued or the oldest event is 24 h old, and the device is online (A-F01-224) |
| 2.1.4 | TelemetryQueue | Supabase | SupabaseRestApi.insertTelemetry(batch) | List<TelemetryEntity> → Result<Int> | sync |  | no answer: the call returns a failed result; Output: Supabase = 0 events stored; the endpoint is the Edge Function of the project that inserts into telemetry_events; the table has no owner column (A-F01-224) |
| 2.1.5 | TelemetryQueue | TelemetryQueue | the upload failed: delete no row and show no error; the next trigger retries (online true, LIVE false or a new event) (internal) | — | self |  | Output: TelemetryQueue = Queue = 5 of 5 events kept, no error shown, retry at the next trigger |

---

### 3.1.18 LocalData – Back Up the Data to a JSON File

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LocalData_UC_001<br>
**Description:** The SW shall write the data of the current owner (sessions, products, scripts, reports and settings) to one JSON file at a place chosen by the user in the file picker of Android when the user selects "Sao lưu dữ liệu", and shall write no audio, no transcript, no sign-in token and no secret into the file.

#### 3.1.18.1 Main Scenario

##### 3.1.18.1.1 Write the Backup File With the Data of the Current Owner

###### 3.1.18.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LocalData_UC_001_SQ_001<br>
**Description:** The user selects Sao lưu dữ liệu and chooses a place; one JSON file is written with the 5 groups of the current owner and a message states the 4 counts. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu | Idle, entries enabled | Signed in | Idle | The owner holds 3 sessions, 5 products, 2 scripts, 12 violation events | Settings of the owner | Backup file not written | No session LIVE | — |
| 1. Select the entry Sao lưu dữ liệu | Capture the action and send the SelectBackup event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = BACKUP) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(BACKUP)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| 4. Write the backup file | — | Ask to write the backup file of the owner<br>*Interface: LocalDataManager.backupTo* | — | Build the backup JSON of the owner and write it through the file gateway<br>*Interface: LocalDataManager.backupTo* | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. Read the data and the settings | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — |
| ↳ | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 6. Write the file | — | — | — | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | return BackupSummary(3, 5, 2, 12, formatVersion = 1); no record is changed on the device (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(backup_saved, counts = sessions, products, scripts and violation events) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 7. Show the result | Show the message that the backup was saved with the 4 counts<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(backup_saved, 3, 5, 2, 12)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | Message: backup saved, 3 sessions, 5 products, 2 scripts, 12 violation events | Idle, entries enabled | Signed in | BackupSummary returned | 0 rows changed | 0 settings changed | 1 JSON file written at the chosen place | No session LIVE | — |

###### 3.1.18.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_001_SQ_001

#### Sequence: LD_LocalData_UC_001_SQ_001 — Write the backup file with the data of the current owner   (Scenario: LD_LocalData_UC_001_SC_MAIN_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=AppSettingsStore · P8=FileGateway · P9=LiveStateHolder · P10=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; LocalDataManager = Idle; UserTableDao = The owner holds 3 sessions, 5 products, 2 scripts, 12 violation events; AppSettingsStore = Settings of the owner; FileGateway = Backup file not written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Sao lưu dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectBackup |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = BACKUP) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(BACKUP, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.3 | MyDataViewModel | LocalDataManager | LocalDataManager.backupTo(uri, ownerId) | String, String → Result<BackupSummary> | sync |  | main-safe |
| 4.1.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables live_sessions, timeline_items, products, scripts, script_blocks, violation_events, session_reports, mandatory_events and milestone_results (the last 3 are local-only, A-SP-40); consent, personal keywords and transcripts are not requested; example: 3 sessions, 5 products, 2 scripts, 12 violation events; Output: UserTableDao = 0 rows changed |
| 4.1.3.3 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.3.4 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.3.7 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal) | — | self |  |  |
| 4.1.3.8 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | 1 file at the chosen place; no network request; Output: FileGateway = 1 JSON file written at the chosen place |
| 4.1.3.9 | LocalDataManager | LocalDataManager | return BackupSummary(3, 5, 2, 12, formatVersion = 1); no record is changed on the device (internal) | — | self |  | Output: LocalDataManager = BackupSummary returned |
| 4.1.4 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(backup_saved, counts = sessions, products, scripts and violation events) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: backup saved, 3 sessions, 5 products, 2 scripts, 12 violation events; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.18.2 Alternate Scenario

##### 3.1.18.2.1 Cancel the Backup in the File Picker

###### 3.1.18.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LocalData_UC_001_SQ_002<br>
**Description:** The user leaves the file picker without choosing a place; no file is written, no message is shown and nothing changes. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | LiveStateHolder |
| --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, picker closed | Idle, entries enabled | No session LIVE |
| 1. Select the entry Sao lưu dữ liệu | Capture the action and send the SelectBackup event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | build LaunchFilePicker(kind = BACKUP) (internal)<br>*Interface: Not needed* | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(BACKUP)<br>*Interface: MyDataViewModel.effects* | — |
| 3. Leave the picker without a choice | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — |
| ↳ | — | uri is null: call no component, emit no message and keep S12 displayed (internal)<br>*Interface: Not needed* | — |
| → Output State | S12 displayed, picker closed, 0 messages | Idle, 0 files written, 0 records changed | No session LIVE |

###### 3.1.18.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_001_SQ_002

#### Sequence: LD_LocalData_UC_001_SQ_002 — Cancel the backup in the file picker   (Scenario: LD_LocalData_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=LiveStateHolder
Input States: MyDataSection = S12 section Dữ liệu của tôi, picker closed; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Sao lưu dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectBackup |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = BACKUP) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | leave the file picker of Android without choosing a place | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(BACKUP, uri = null); Output: MyDataSection = S12 displayed, picker closed, 0 messages |
| 4.1.1 | MyDataViewModel | MyDataViewModel | uri is null: call no component, emit no message and keep S12 displayed (internal) | — | self |  | Output: MyDataViewModel = Idle, 0 files written, 0 records changed |

#### 3.1.18.3 Edge Scenario

##### 3.1.18.3.1 Write a Valid File When the Current Owner Holds No Data

###### 3.1.18.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_LocalData_UC_001_SQ_003<br>
**Description:** A guest with no records chooses a place; a valid file is written with the settings and 4 empty groups and the message states 0 for each count. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu | Idle, entries enabled | Guest mode | Idle | The guest holds 0 sessions, 0 products, 0 scripts, 0 violation events | Settings of the owner | Backup file not written | No session LIVE | — |
| 1. Select the entry Sao lưu dữ liệu | Capture the action and send the SelectBackup event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = BACKUP) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(BACKUP)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| 4. Write the backup file | — | Ask to write the backup file of the owner<br>*Interface: LocalDataManager.backupTo* | — | Build the backup JSON of the owner and write it through the file gateway<br>*Interface: LocalDataManager.backupTo* | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. Read the data and the settings | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — |
| ↳ | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 6. Write the file | — | — | — | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | return BackupSummary(0, 0, 0, 0, formatVersion = 1); the file holds the settings and 4 empty groups (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(backup_saved, counts = 0, 0, 0, 0) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 7. Show the result | Show the message that the backup was saved with the 4 counts equal to 0<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(backup_saved, 0, 0, 0, 0)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | Message: backup saved, 4 counts equal to 0 | Idle, entries enabled | Guest mode | BackupSummary(0, 0, 0, 0) returned | 0 rows changed | 0 settings changed | 1 valid JSON file with 0 records in the 4 groups | No session LIVE | — |

###### 3.1.18.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_001_SQ_003

#### Sequence: LD_LocalData_UC_001_SQ_003 — Write a valid backup file when the owner holds no data   (Scenario: LD_LocalData_UC_001_SC_EDGE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=AppSettingsStore · P8=FileGateway · P9=LiveStateHolder · P10=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Guest mode; LocalDataManager = Idle; UserTableDao = The guest holds 0 sessions, 0 products, 0 scripts, 0 violation events; AppSettingsStore = Settings of the owner; FileGateway = Backup file not written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Sao lưu dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectBackup |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = BACKUP) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(BACKUP, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest: the current owner is the guest; Output: AuthRepository = Guest mode |
| 4.1.3 | MyDataViewModel | LocalDataManager | LocalDataManager.backupTo(uri, ownerId) | String, String → Result<BackupSummary> | sync |  | main-safe |
| 4.1.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables live_sessions, timeline_items, products, scripts, script_blocks, violation_events, session_reports, mandatory_events and milestone_results (the last 3 are local-only, A-SP-40); consent, personal keywords and transcripts are not requested; 0 rows returned in every group; Output: UserTableDao = 0 rows changed |
| 4.1.3.3 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.3.4 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.3.7 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal) | — | self |  |  |
| 4.1.3.8 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | 1 file at the chosen place; no network request; Output: FileGateway = 1 valid JSON file with 0 records in the 4 groups |
| 4.1.3.9 | LocalDataManager | LocalDataManager | return BackupSummary(0, 0, 0, 0, formatVersion = 1); the file holds the settings and 4 empty groups (internal) | — | self |  | Output: LocalDataManager = BackupSummary(0, 0, 0, 0) returned |
| 4.1.4 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(backup_saved, counts = 0, 0, 0, 0) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: backup saved, 4 counts equal to 0; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.18.4 Exception Scenario

##### 3.1.18.4.1 Report That the Backup File Cannot Be Written

###### 3.1.18.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LocalData_UC_001_SQ_004<br>
**Description:** The chosen place refuses the file; the message says the backup was not saved and suggests another place, and no success message appears. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu | Idle, entries enabled | Signed in | Idle | The owner holds data | Settings of the owner | The chosen place refuses the file | No session LIVE | — |
| 1. Select the entry Sao lưu dữ liệu | Capture the action and send the SelectBackup event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = BACKUP) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(BACKUP)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| 4. Write the backup file | — | Ask to write the backup file of the owner<br>*Interface: LocalDataManager.backupTo* | — | Build the backup JSON of the owner and write it through the file gateway<br>*Interface: LocalDataManager.backupTo* | — | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 5. Read the data and the settings | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — |
| ↳ | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 6. Write the file | — | — | — | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | return a failed result: no file is reported as saved and no record is changed (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | the backup failed: build ShowSnackbar(backup_failed, counts = none) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 7. Show the result | Show the message that the backup was not saved and suggest another place<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(backup_failed)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | Message: backup not saved, choose another place; no success message | Idle, S12 displayed | Signed in | Failed result returned | 0 rows changed | 0 settings changed | 0 files reported as saved | No session LIVE | — |

###### 3.1.18.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_001_SQ_004

#### Sequence: LD_LocalData_UC_001_SQ_004 — Report that the backup file cannot be written   (Scenario: LD_LocalData_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=AppSettingsStore · P8=FileGateway · P9=LiveStateHolder · P10=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Sao lưu dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; LocalDataManager = Idle; UserTableDao = The owner holds data; AppSettingsStore = Settings of the owner; FileGateway = The chosen place refuses the file
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Sao lưu dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectBackup |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = BACKUP) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(BACKUP, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.3 | MyDataViewModel | LocalDataManager | LocalDataManager.backupTo(uri, ownerId) | String, String → Result<BackupSummary> | sync |  | main-safe |
| 4.1.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables live_sessions, timeline_items, products, scripts, script_blocks, violation_events, session_reports, mandatory_events and milestone_results (the last 3 are local-only, A-SP-40); consent, personal keywords and transcripts are not requested; example: 3 sessions, 5 products, 2 scripts, 12 violation events; Output: UserTableDao = 0 rows changed |
| 4.1.3.3 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.3.4 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.3.7 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and the 5 groups; no audio, transcript, token, secret, consent decision, account id or personal keyword (internal) | — | self |  |  |
| 4.1.3.8 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | the place refuses the file or has no free space: the call returns a failed result; Output: FileGateway = 0 files reported as saved |
| 4.1.3.9 | LocalDataManager | LocalDataManager | return a failed result: no file is reported as saved and no record is changed (internal) | — | self |  | Output: LocalDataManager = Failed result returned |
| 4.1.4 | MyDataViewModel | MyDataViewModel | the backup failed: build ShowSnackbar(backup_failed, counts = none) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: backup not saved, choose another place; no success message; Output: MyDataViewModel = Idle, S12 displayed |

---

### 3.1.19 LocalData – Restore the Data From a JSON File

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LocalData_UC_002<br>
**Description:** The SW shall add the records of a backup file chosen by the user in the file picker of Android to the data of the current owner when the user selects "Khôi phục dữ liệu", shall overwrite no existing record, and shall change nothing when the file is not valid, was made by a newer format version or cannot be applied completely.

#### 3.1.19.1 Main Scenario

##### 3.1.19.1.1 Add the Records of the Backup File to the Data of the Current Owner

###### 3.1.19.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_LocalData_UC_002_SQ_001<br>
**Description:** The user restores a valid file; every record is added to the signed-in owner without overwriting, an unchanged setting is applied and a message states the 4 counts. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | EntitlementRepository | LocalDataManager | FileGateway | UserTableDao | AppSettingsStore | SyncEngine | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu | Idle, entries enabled | — | Signed in | Plan Pro, no script limit | Idle | Backup file readable | The owner may already hold records | Settings of the owner | Idle | No session LIVE | — |
| 1. Select the entry Khôi phục dữ liệu | Capture the action and send the SelectRestore event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = RESTORE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(RESTORE)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 3. Choose the file | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 4. Read the owner and the script limit | — | Ask to restore the chosen file<br>*Interface: MyDataService.restore* | Compute the free script slots and add the records from the file<br>*Interface: MyDataService.restore* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for the Free script limit of the owner<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the decision for one more script<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — | — | — | — |
| 5. Read and check the file | — | — | Ask to restore from the file<br>*Interface: LocalDataManager.restoreFrom* | — | — | Validate the file and add the records without overwriting<br>*Interface: LocalDataManager.restoreFrom* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the chosen file as text<br>*Interface: FileGateway.readText* | Return the text of the file<br>*Interface: FileGateway.readText* | — | — | — | — | — |
| ↳ | — | — | — | — | — | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 6. Add the records | — | — | — | — | — | Add the rows from the file<br>*Interface: UserTableDao.addRows* | — | Insert the rows as new records, never overwriting<br>*Interface: UserTableDao.addRows* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | insert every record in one transaction with a new local id, the current owner and dirty = true; overwrite and delete no existing row (internal)<br>*Interface: Not needed* | — | — | — | — |
| 7. Apply the settings | — | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| ↳ | — | — | — | — | — | Apply one setting of the file<br>*Interface: AppSettingsStore.update* | — | — | Write the setting and publish the new value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — |
| ↳ | — | — | — | — | — | return RestoreSummary(3, 5, 2, 12, skippedOverLimit = 0) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(restore_done, counts = sessions, products, scripts and violation events) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 8. Show the result | Show the message that the restore is complete with the 4 counts<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(restore_done, 3, 5, 2, 12)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Message: restore complete, 3 sessions, 5 products, 2 scripts, 12 violation events added | Idle, entries enabled | — | Signed in | Plan Pro, unchanged | RestoreSummary returned | File read, unchanged | Records added, 0 existing records overwritten or deleted, 0 consent decisions changed | 1 setting applied, the others kept | Run requested, no request sent during the restore | No session LIVE | — |

###### 3.1.19.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_002_SQ_001

#### Sequence: LD_LocalData_UC_002_SQ_001 — Add the records of the backup file to the current owner   (Scenario: LD_LocalData_UC_002_SC_MAIN_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=EntitlementRepository · P7=LocalDataManager · P8=FileGateway · P9=UserTableDao · P10=AppSettingsStore · P11=SyncEngine · P12=LiveStateHolder · P13=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; EntitlementRepository = Plan Pro, no script limit; LocalDataManager = Idle; FileGateway = Backup file readable; UserTableDao = The owner may already hold records; AppSettingsStore = Settings of the owner; SyncEngine = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; a valid backup file exists |
| 2 | User | MyDataSection | select the entry "Khôi phục dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectRestore |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = RESTORE) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the file "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(RESTORE, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.restore(uri) | String → Result<RestoreSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.2.2 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | QuotaDecision(allowed, remaining = null): the owner has no script limit; Output: EntitlementRepository = Plan Pro, unchanged |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom(uri, ownerId, scriptSlots) | String, String, Int? → Result<RestoreSummary> | sync |  | scriptSlots = QuotaDecision.remaining; null means no script limit |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | maxBytes = 16 MiB; Output: FileGateway = File read, unchanged |
| 4.1.2.3.3 | LocalDataManager | LocalDataManager | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal) | — | self |  |  |
| 4.1.2.3.4 | LocalDataManager | UserTableDao | UserTableDao.addRows(ownerId, rows, scriptSlots) | String, Map<String, List<SyncRow>>, Int? → AddResult | sync |  | thread=Dispatchers.IO; 1 transaction: 3 sessions, 5 products, 2 scripts, 12 violation events added; 0 existing rows changed; example values |
| 4.1.2.3.4.1 | UserTableDao | UserTableDao | insert every record in one transaction with a new local id, the current owner and dirty = true; overwrite and delete no existing row (internal) | — | self |  | Output: UserTableDao = Records added, 0 existing records overwritten or deleted, 0 consent decisions changed |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  |  |
| 4.1.2.3.9 | LocalDataManager | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | applied only for a setting whose current value is still the default: 1 setting applied; 0 consent decisions are touched; Output: AppSettingsStore = 1 setting applied, the others kept; "still the default" is tested against the constants of `DefaultSettings` published by F14; a failed Result with `SettingsError.InvalidValue` skips that setting, the others and the data tables are still restored (A-F01-225, Q-des-F01-09) |
| 4.1.2.3.10 | LocalDataManager | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; the added rows are pending upload; no request is sent during the restore; Output: SyncEngine = Run requested, no request sent during the restore |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return RestoreSummary(3, 5, 2, 12, skippedOverLimit = 0) (internal) | — | self |  | Output: LocalDataManager = RestoreSummary returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(restore_done, counts = sessions, products, scripts and violation events) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: restore complete, 3 sessions, 5 products, 2 scripts, 12 violation events added; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.19.2 Alternate Scenario

##### 3.1.19.2.1 Skip the Scripts Over the Free Limit and Count Them

###### 3.1.19.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LocalData_UC_002_SQ_002<br>
**Description:** A Free owner holds 2 of 3 saved scripts and the file has 3; 1 script is added, 2 are skipped, the other records are added and the message counts the skipped scripts. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | EntitlementRepository | LocalDataManager | FileGateway | UserTableDao | AppSettingsStore | SyncEngine | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu | Idle, entries enabled | — | Signed in | Plan Free, 2 of 3 saved scripts | Idle | Backup file readable | The owner may already hold records | Settings of the owner | Idle | No session LIVE | — |
| 1. Select the entry Khôi phục dữ liệu | Capture the action and send the SelectRestore event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = RESTORE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(RESTORE)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| 3. Choose the file | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 4. Read the owner and the script limit | — | Ask to restore the chosen file<br>*Interface: MyDataService.restore* | Compute the free script slots and add the records from the file<br>*Interface: MyDataService.restore* | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for the Free script limit of the owner<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the decision for one more script<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — | — | — | — |
| 5. Read and check the file | — | — | Ask to restore from the file<br>*Interface: LocalDataManager.restoreFrom* | — | — | Validate the file and add the records without overwriting<br>*Interface: LocalDataManager.restoreFrom* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the chosen file as text<br>*Interface: FileGateway.readText* | Return the text of the file<br>*Interface: FileGateway.readText* | — | — | — | — | — |
| ↳ | — | — | — | — | — | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 6. Add the records | — | — | — | — | — | Add the rows from the file<br>*Interface: UserTableDao.addRows* | — | Insert the rows as new records, never overwriting<br>*Interface: UserTableDao.addRows* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | insert every record in one transaction with a new local id, the current owner and dirty = true; overwrite and delete no existing row (internal)<br>*Interface: Not needed* | — | — | — | — |
| 7. Apply the settings | — | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| ↳ | — | — | — | — | — | Apply one setting of the file<br>*Interface: AppSettingsStore.update* | — | — | Write the setting and publish the new value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | — | Request a sync run<br>*Interface: SyncEngine.requestSync* | — | — | — | Run the sync only when signed in, online and not LIVE<br>*Interface: SyncEngine.requestSync* | — | — |
| ↳ | — | — | — | — | — | return RestoreSummary(3, 5, 1, 12, skippedOverLimit = 2) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(restore_skipped, counts = added counts and 2 scripts skipped) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 8. Show the result | Show the message that the restore is complete and 2 scripts were skipped because of the Free limit<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(restore_skipped, 3, 5, 1, 12, 2)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — |
| → Output State | Message: restore complete, 2 scripts skipped because of the Free limit | Idle, entries enabled | — | Signed in | Plan Free, unchanged | RestoreSummary with skippedOverLimit = 2 | File read, unchanged | 1 script added, 2 skipped, sessions, products and violation events added, 0 existing records overwritten | Settings applied when unchanged by the owner | Run requested | No session LIVE | — |

###### 3.1.19.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_002_SQ_002

#### Sequence: LD_LocalData_UC_002_SQ_002 — Skip the scripts over the Free limit and count them   (Scenario: LD_LocalData_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=EntitlementRepository · P7=LocalDataManager · P8=FileGateway · P9=UserTableDao · P10=AppSettingsStore · P11=SyncEngine · P12=LiveStateHolder · P13=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; EntitlementRepository = Plan Free, 2 of 3 saved scripts; LocalDataManager = Idle; FileGateway = Backup file readable; UserTableDao = The owner may already hold records; AppSettingsStore = Settings of the owner; SyncEngine = Idle
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; a valid backup file exists |
| 2 | User | MyDataSection | select the entry "Khôi phục dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectRestore |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = RESTORE) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the file "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(RESTORE, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.restore(uri) | String → Result<RestoreSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.2.2 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | QuotaDecision(allowed, remaining = 1): the owner holds 2 of the 3 saved scripts of the Free limit; Output: EntitlementRepository = Plan Free, unchanged |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom(uri, ownerId, scriptSlots) | String, String, Int? → Result<RestoreSummary> | sync |  | scriptSlots = QuotaDecision.remaining; null means no script limit |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | maxBytes = 16 MiB; Output: FileGateway = File read, unchanged |
| 4.1.2.3.3 | LocalDataManager | LocalDataManager | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal) | — | self |  |  |
| 4.1.2.3.4 | LocalDataManager | UserTableDao | UserTableDao.addRows(ownerId, rows, scriptSlots) | String, Map<String, List<SyncRow>>, Int? → AddResult | sync |  | thread=Dispatchers.IO; scriptSlots = 1: the first script of the file is added, 2 are skipped; all sessions, products and violation events are added |
| 4.1.2.3.4.1 | UserTableDao | UserTableDao | insert every record in one transaction with a new local id, the current owner and dirty = true; overwrite and delete no existing row (internal) | — | self |  | Output: UserTableDao = 1 script added, 2 skipped, sessions, products and violation events added, 0 existing records overwritten |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  |  |
| 4.1.2.3.9 | LocalDataManager | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | applied only for a setting whose current value is still the default; Output: AppSettingsStore = Settings applied when unchanged by the owner; "still the default" is tested against the constants of `DefaultSettings` published by F14; a failed Result with `SettingsError.InvalidValue` skips that setting, the others and the data tables are still restored (A-F01-225, Q-des-F01-09) |
| 4.1.2.3.10 | LocalDataManager | SyncEngine | SyncEngine.requestSync(reason) | SyncReason → Unit | async |  | thread=Dispatchers.IO; SyncReason.LOCAL_WRITE; the added rows are pending upload; Output: SyncEngine = Run requested |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return RestoreSummary(3, 5, 1, 12, skippedOverLimit = 2) (internal) | — | self |  | Output: LocalDataManager = RestoreSummary with skippedOverLimit = 2 |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(restore_skipped, counts = added counts and 2 scripts skipped) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: restore complete, 2 scripts skipped because of the Free limit; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.19.3 Edge Scenario

*None defined.*

#### 3.1.19.4 Exception Scenario

##### 3.1.19.4.1 Reject a File That Is Not a Valid Backup File

###### 3.1.19.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LocalData_UC_002_SQ_003<br>
**Description:** The chosen file lacks a required group and the format version; nothing is added or changed and the message says the file is not a valid backup file. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | EntitlementRepository | LocalDataManager | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu | Idle, entries enabled | — | Signed in | Plan Pro | Idle | A file that is not a valid backup file | No session LIVE | — |
| 1. Select the entry Khôi phục dữ liệu | Capture the action and send the SelectRestore event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = RESTORE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(RESTORE)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| 3. Choose the file | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. Read the owner and the script limit | — | Ask to restore the chosen file<br>*Interface: MyDataService.restore* | Compute the free script slots and add the records from the file<br>*Interface: MyDataService.restore* | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| ↳ | — | — | Ask for the Free script limit of the owner<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the decision for one more script<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — |
| 5. Read and check the file | — | — | Ask to restore from the file<br>*Interface: LocalDataManager.restoreFrom* | — | — | Validate the file and add the records without overwriting<br>*Interface: LocalDataManager.restoreFrom* | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the chosen file as text<br>*Interface: FileGateway.readText* | Return the text of the file<br>*Interface: FileGateway.readText* | — | — |
| ↳ | — | — | — | — | — | the file fails the check: not readable as JSON, a required group or field is missing or formatVersion is absent (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | — | — | return a failed result invalid file before any change: 0 records added, 0 settings changed, no request (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | build ShowSnackbar(restore_invalid, counts = none) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 6. Show the result | Show the message that the file is not a valid backup file<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(restore_invalid)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | Message: the file is not a valid backup file | Idle, S12 displayed | — | Signed in | Plan Pro, unchanged | Failed result returned, 0 records added, 0 settings changed | File read, unchanged | No session LIVE | — |

###### 3.1.19.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_002_SQ_003

#### Sequence: LD_LocalData_UC_002_SQ_003 — Reject a file that is not a valid backup file   (Scenario: LD_LocalData_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=EntitlementRepository · P7=LocalDataManager · P8=FileGateway · P9=LiveStateHolder · P10=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; EntitlementRepository = Plan Pro; LocalDataManager = Idle; FileGateway = A file that is not a valid backup file
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; a valid backup file exists |
| 2 | User | MyDataSection | select the entry "Khôi phục dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectRestore |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = RESTORE) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the file "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(RESTORE, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.restore(uri) | String → Result<RestoreSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.2.2 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | QuotaDecision(allowed, remaining = null): the owner has no script limit; Output: EntitlementRepository = Plan Pro, unchanged |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom(uri, ownerId, scriptSlots) | String, String, Int? → Result<RestoreSummary> | sync |  | scriptSlots = QuotaDecision.remaining; null means no script limit |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | maxBytes = 16 MiB; Output: FileGateway = File read, unchanged |
| 4.1.2.3.3 | LocalDataManager | LocalDataManager | the file fails the check: not readable as JSON, a required group or field is missing or formatVersion is absent (internal) | — | self |  |  |
| 4.1.2.3.4 | LocalDataManager | LocalDataManager | return a failed result invalid file before any change: 0 records added, 0 settings changed, no request (internal) | — | self |  | Output: LocalDataManager = Failed result returned, 0 records added, 0 settings changed |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(restore_invalid, counts = none) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: the file is not a valid backup file; Output: MyDataViewModel = Idle, S12 displayed |

##### 3.1.19.4.2 Reject a Backup File Made by a Newer Version of the App

###### 3.1.19.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_002_SC_EXCEPTION_002<br>
**Sequence ID:** LD_LocalData_UC_002_SQ_004<br>
**Description:** The file has formatVersion 2 while the app supports 1; nothing is added or changed and the message suggests updating the app. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | EntitlementRepository | LocalDataManager | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu | Idle, entries enabled | — | Signed in | Plan Pro | Idle | Readable file with formatVersion 2 | No session LIVE | — |
| 1. Select the entry Khôi phục dữ liệu | Capture the action and send the SelectRestore event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = RESTORE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(RESTORE)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| 3. Choose the file | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. Read the owner and the script limit | — | Ask to restore the chosen file<br>*Interface: MyDataService.restore* | Compute the free script slots and add the records from the file<br>*Interface: MyDataService.restore* | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| ↳ | — | — | Ask for the Free script limit of the owner<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the decision for one more script<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — |
| 5. Read and check the file | — | — | Ask to restore from the file<br>*Interface: LocalDataManager.restoreFrom* | — | — | Validate the file and add the records without overwriting<br>*Interface: LocalDataManager.restoreFrom* | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the chosen file as text<br>*Interface: FileGateway.readText* | Return the text of the file<br>*Interface: FileGateway.readText* | — | — |
| ↳ | — | — | — | — | — | the file is readable but formatVersion = 2 is greater than the supported 1 (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | — | — | — | return a failed result newer version before any change: 0 records added, 0 settings changed, no request (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | build ShowSnackbar(restore_newer, counts = none) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 6. Show the result | Show the message that the file was made by a newer version of the app and suggest updating<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(restore_newer)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — |
| → Output State | Message: file made by a newer version of the app, update the app | Idle, S12 displayed | — | Signed in | Plan Pro, unchanged | Failed result returned, 0 records added, 0 settings changed | File read, unchanged | No session LIVE | — |

###### 3.1.19.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_002_SQ_004

#### Sequence: LD_LocalData_UC_002_SQ_004 — Reject a backup file made by a newer version of the app   (Scenario: LD_LocalData_UC_002_SC_EXCEPTION_002)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=EntitlementRepository · P7=LocalDataManager · P8=FileGateway · P9=LiveStateHolder · P10=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; EntitlementRepository = Plan Pro; LocalDataManager = Idle; FileGateway = Readable file with formatVersion 2
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; a valid backup file exists |
| 2 | User | MyDataSection | select the entry "Khôi phục dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectRestore |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = RESTORE) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the file "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(RESTORE, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.restore(uri) | String → Result<RestoreSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.2.2 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | QuotaDecision(allowed, remaining = null): the owner has no script limit; Output: EntitlementRepository = Plan Pro, unchanged |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom(uri, ownerId, scriptSlots) | String, String, Int? → Result<RestoreSummary> | sync |  | scriptSlots = QuotaDecision.remaining; null means no script limit |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | maxBytes = 16 MiB; Output: FileGateway = File read, unchanged |
| 4.1.2.3.3 | LocalDataManager | LocalDataManager | the file is readable but formatVersion = 2 is greater than the supported 1 (internal) | — | self |  |  |
| 4.1.2.3.4 | LocalDataManager | LocalDataManager | return a failed result newer version before any change: 0 records added, 0 settings changed, no request (internal) | — | self |  | Output: LocalDataManager = Failed result returned, 0 records added, 0 settings changed |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(restore_newer, counts = none) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: file made by a newer version of the app, update the app; Output: MyDataViewModel = Idle, S12 displayed |

##### 3.1.19.4.3 Add Nothing When the Restore Cannot Be Completed

###### 3.1.19.4.3.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_002_SC_EXCEPTION_003<br>
**Sequence ID:** LD_LocalData_UC_002_SQ_005<br>
**Description:** The local database cannot add every record because the storage is full; the whole addition is rolled back and the message says nothing was added. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | EntitlementRepository | LocalDataManager | FileGateway | UserTableDao | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu | Idle, entries enabled | — | Signed in | Plan Pro | Idle | Valid backup file | The owner holds n records, the storage is full | No session LIVE | — |
| 1. Select the entry Khôi phục dữ liệu | Capture the action and send the SelectRestore event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = RESTORE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(RESTORE)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — |
| 3. Choose the file | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 4. Read the owner and the script limit | — | Ask to restore the chosen file<br>*Interface: MyDataService.restore* | Compute the free script slots and add the records from the file<br>*Interface: MyDataService.restore* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — |
| ↳ | — | — | Ask for the Free script limit of the owner<br>*Interface: EntitlementRepository.canSaveScript* | — | Return the decision for one more script<br>*Interface: EntitlementRepository.canSaveScript* | — | — | — | — | — |
| 5. Read and check the file | — | — | Ask to restore from the file<br>*Interface: LocalDataManager.restoreFrom* | — | — | Validate the file and add the records without overwriting<br>*Interface: LocalDataManager.restoreFrom* | — | — | — | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| ↳ | — | — | — | — | — | Read the chosen file as text<br>*Interface: FileGateway.readText* | Return the text of the file<br>*Interface: FileGateway.readText* | — | — | — |
| ↳ | — | — | — | — | — | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal)<br>*Interface: Not needed* | — | — | — | — |
| 6. Add the records | — | — | — | — | — | Add the rows from the file<br>*Interface: UserTableDao.addRows* | — | Insert the rows as new records, never overwriting<br>*Interface: UserTableDao.addRows* | — | — |
| ↳ | — | — | — | — | — | — | — | roll back every addition of this restore: the owner holds exactly the records held before (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | — | — | catch the failure and return a failed result: apply no setting, request no sync run and send no request (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | build ShowSnackbar(restore_failed, counts = none) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 7. Show the result | Show the message that the restore was not completed and nothing was added<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(restore_failed)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — |
| → Output State | Message: restore not completed, nothing was added | Idle, S12 displayed | — | Signed in | Plan Pro, unchanged | Failed result returned | File read, unchanged | 0 records added, the owner holds the same n records | No session LIVE | — |

###### 3.1.19.4.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_002_SQ_005

#### Sequence: LD_LocalData_UC_002_SQ_005 — Add nothing when the restore cannot be completed   (Scenario: LD_LocalData_UC_002_SC_EXCEPTION_003)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=EntitlementRepository · P7=LocalDataManager · P8=FileGateway · P9=UserTableDao · P10=LiveStateHolder · P11=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Khôi phục dữ liệu; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in; EntitlementRepository = Plan Pro; LocalDataManager = Idle; FileGateway = Valid backup file; UserTableDao = The owner holds n records, the storage is full
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; a valid backup file exists |
| 2 | User | MyDataSection | select the entry "Khôi phục dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectRestore |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = RESTORE) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the file "livedirector-backup.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(RESTORE, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.restore(uri) | String → Result<RestoreSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in |
| 4.1.2.2 | MyDataService | EntitlementRepository | EntitlementRepository.canSaveScript(ownerId) | String → QuotaDecision | sync |  | QuotaDecision(allowed, remaining = null): the owner has no script limit; Output: EntitlementRepository = Plan Pro, unchanged |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.restoreFrom(uri, ownerId, scriptSlots) | String, String, Int? → Result<RestoreSummary> | sync |  | scriptSlots = QuotaDecision.remaining; null means no script limit |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | FileGateway | FileGateway.readText(uri, maxBytes) | String, Long → Result<TextContent> | sync |  | maxBytes = 16 MiB; Output: FileGateway = File read, unchanged |
| 4.1.2.3.3 | LocalDataManager | LocalDataManager | check before any change: JSON readable, the 5 groups and the fields present, formatVersion = 1 not newer than the app supports (internal) | — | self |  |  |
| 4.1.2.3.4 | LocalDataManager | UserTableDao | UserTableDao.addRows(ownerId, rows, scriptSlots) | String, Map<String, List<SyncRow>>, Int? → AddResult | sync |  | thread=Dispatchers.IO; the storage is full: the transaction throws and is rolled back, 0 rows added |
| 4.1.2.3.4.1 | UserTableDao | UserTableDao | roll back every addition of this restore: the owner holds exactly the records held before (internal) | — | self |  | Output: UserTableDao = 0 records added, the owner holds the same n records |
| 4.1.2.3.5 | LocalDataManager | LocalDataManager | catch the failure and return a failed result: apply no setting, request no sync run and send no request (internal) | — | self |  | Output: LocalDataManager = Failed result returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(restore_failed, counts = none) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: restore not completed, nothing was added; Output: MyDataViewModel = Idle, S12 displayed |

---

### 3.1.20 LocalData – Export the Personal Data

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LocalData_UC_003<br>
**Description:** The SW shall write one JSON file that lists the data the app holds about the current user to a place chosen by the user in the file picker of Android when the user selects "Xuất dữ liệu cá nhân", and shall write no audio, no sign-in token and no secret into the file.

#### 3.1.20.1 Main Scenario

##### 3.1.20.1.1 Export the Personal Data of a Guest From the Device

###### 3.1.20.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_LocalData_UC_003_SQ_001<br>
**Description:** A guest selects Xuất dữ liệu cá nhân and chooses a place; no sync runs and one JSON file lists the data groups held on the device, with no account details. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | LocalDataManager | UserTableDao | AccountDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân | Idle, entries enabled | Idle | Guest mode, no Auth session | Idle | Records of the guest on the device, no account | No users row, 2 stored transcripts | Settings of the guest | Export file not written | No session LIVE | — |
| 1. Select the entry Xuất dữ liệu cá nhân | Capture the action and send the SelectExport event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = EXPORT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(EXPORT)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 4. Read the owner | — | Ask to export the personal data<br>*Interface: MyDataService.export* | Synchronize first when signed in, then write the export file<br>*Interface: MyDataService.export* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — |
| 5. Decide whether to synchronize first | — | — | owner is guest: run no sync pass and send no request (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Write the export file | — | — | Ask to write the personal-data file of the owner<br>*Interface: LocalDataManager.exportTo* | — | Build the export JSON and write it through the file gateway<br>*Interface: LocalDataManager.exportTo* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 7. Read the data of the owner | — | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — | — |
| ↳ | — | — | — | — | Read the account details of the owner<br>*Interface: AccountDao.userOf* | — | Return the users row, or null for the guest<br>*Interface: AccountDao.userOf* | — | — | — | — |
| ↳ | — | — | — | — | Read the stored transcripts of the owner<br>*Interface: AccountDao.transcriptsOf* | — | Return the transcript rows of the owner<br>*Interface: AccountDao.transcriptsOf* | — | — | — | — |
| ↳ | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 8. Write the file | — | — | — | — | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | — | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(export_saved, counts = records per data group, 8 groups) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 9. Show the result | Show the message that the file was saved with the number of records per data group<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(export_saved, 3, 3, 5, 2, 12, 4, 1, 2)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — |
| → Output State | Message: file saved, records per data group | Idle, entries enabled | ExportSummary returned, no sync run | Guest mode | ExportSummary returned | 0 rows changed | 0 rows changed | 0 settings changed | 1 JSON file written, 0 account details, 0 tokens, 0 secrets | No session LIVE | — |

###### 3.1.20.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_003_SQ_001

#### Sequence: LD_LocalData_UC_003_SQ_001 — Export the personal data of a guest from the device   (Scenario: LD_LocalData_UC_003_SC_MAIN_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=AccountDao · P9=AppSettingsStore · P10=FileGateway · P11=LiveStateHolder · P12=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Guest mode, no Auth session; MyDataService = Idle; LocalDataManager = Idle; UserTableDao = Records of the guest on the device, no account; AccountDao = No users row, 2 stored transcripts; AppSettingsStore = Settings of the guest; FileGateway = Export file not written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Xuất dữ liệu cá nhân" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectExport |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = EXPORT) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-export.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(EXPORT, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.export(uri) | String → Result<ExportSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest: the current owner is the guest; Output: AuthRepository = Guest mode |
| 4.1.2.2 | MyDataService | MyDataService | owner is guest: run no sync pass and send no request (internal) | — | self | alt [owner is guest] |  |
| 4.1.2.2.1 | — | — | — | — | — | else [owner is signed in] | one sync pass first, see LD_LocalData_UC_003_SQ_002 |
| 4.1.2.2.2 | — | — | — | — | — | end |  |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.exportTo(uri, ownerId, localOnly) | String, String, Boolean → Result<ExportSummary> | sync |  | localOnly = false: the guest has no data on a server; Output: MyDataService = ExportSummary returned, no sync run (A-F01-220) |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables plus consent_records, personal_keywords and panic_templates, rows of the owner only; Output: UserTableDao = 0 rows changed |
| 4.1.2.3.3 | LocalDataManager | AccountDao | AccountDao.userOf(ownerId) | String → UserEntity? | sync |  | thread=Dispatchers.IO; returns null: the guest has no account details |
| 4.1.2.3.4 | LocalDataManager | AccountDao | AccountDao.transcriptsOf(ownerId) | String → List<TranscriptEntity> | sync |  | thread=Dispatchers.IO; the transcripts stored on the device, only while they are stored; Output: AccountDao = 0 rows changed |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.2.3.9 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal) | — | self |  |  |
| 4.1.2.3.10 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | 1 file at the chosen place; no network request; Output: FileGateway = 1 JSON file written, 0 account details, 0 tokens, 0 secrets |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = false) (internal) | — | self |  | Output: LocalDataManager = ExportSummary returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(export_saved, counts = records per data group, 8 groups) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: file saved, records per data group; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.20.2 Alternate Scenario

##### 3.1.20.2.1 Export the Data of the Account After a Synchronization

###### 3.1.20.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LocalData_UC_003_SQ_002<br>
**Description:** A signed-in user online selects the export; one sync pass runs first, then one JSON file lists the account details and the data groups after that sync. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | SyncEngine | NetworkMonitor | LocalDataManager | UserTableDao | AccountDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân | Idle, entries enabled | Idle | Signed in, 1 Auth session | Idle, pending local changes may exist | Online | Idle | Records of the account on the device | Users row of the account | Settings of the owner | Export file not written | No session LIVE | — |
| 1. Select the entry Xuất dữ liệu cá nhân | Capture the action and send the SelectExport event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = EXPORT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(EXPORT)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Read the owner | — | Ask to export the personal data<br>*Interface: MyDataService.export* | Synchronize first when signed in, then write the export file<br>*Interface: MyDataService.export* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — |
| 5. Decide whether to synchronize first | — | — | owner is signed in: run one sync pass before the file is written (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for one sync pass and wait for the result<br>*Interface: SyncEngine.syncNow* | — | Upload and download the user tables and return the report<br>*Interface: SyncEngine.syncNow* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Return the token, or null for a guest<br>*Interface: AuthRepository.accessToken* | Ask for the current access token<br>*Interface: AuthRepository.accessToken* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | upload the dirty rows and download the newer rows of every table (LD_UserDataSync_UC_001_SQ_002) and wait for the end (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | return SyncReport(uploaded, downloaded, failed = 0); state IDLE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Write the export file | — | — | Ask to write the personal-data file of the owner<br>*Interface: LocalDataManager.exportTo* | — | — | — | Build the export JSON and write it through the file gateway<br>*Interface: LocalDataManager.exportTo* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 7. Read the data of the owner | — | — | — | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the account details of the owner<br>*Interface: AccountDao.userOf* | — | Return the users row, or null for the guest<br>*Interface: AccountDao.userOf* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the stored transcripts of the owner<br>*Interface: AccountDao.transcriptsOf* | — | Return the transcript rows of the owner<br>*Interface: AccountDao.transcriptsOf* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 8. Write the file | — | — | — | — | — | — | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | — | — | — | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(export_saved, counts = records per data group) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 9. Show the result | Show the message that the file was saved with the number of records per data group<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(export_saved, 3, 3, 5, 2, 12, 4, 1, 2)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Message: file saved, records per data group | Idle, entries enabled | ExportSummary returned after 1 sync run | Signed in | 1 sync run done, state IDLE | Online | ExportSummary returned | Rows of the account up to date | 0 rows changed | 0 settings changed | 1 JSON file written with the account details and the groups, 0 audio items, 0 tokens, 0 secrets | No session LIVE | — |

###### 3.1.20.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_003_SQ_002

#### Sequence: LD_LocalData_UC_003_SQ_002 — Export the data of the account after a synchronization   (Scenario: LD_LocalData_UC_003_SC_ALTERNATE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=SyncEngine · P7=NetworkMonitor · P8=LocalDataManager · P9=UserTableDao · P10=AccountDao · P11=AppSettingsStore · P12=FileGateway · P13=LiveStateHolder · P14=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in, 1 Auth session; MyDataService = Idle; SyncEngine = Idle, pending local changes may exist; NetworkMonitor = Online; LocalDataManager = Idle; UserTableDao = Records of the account on the device; AccountDao = Users row of the account; AppSettingsStore = Settings of the owner; FileGateway = Export file not written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Xuất dữ liệu cá nhân" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectExport |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = EXPORT) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-export.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(EXPORT, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.export(uri) | String → Result<ExportSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner |
| 4.1.2.2 | MyDataService | MyDataService | owner is signed in: run one sync pass before the file is written (internal) | — | self | alt [owner is signed in] |  |
| 4.1.2.2.1 | MyDataService | SyncEngine | SyncEngine.syncNow() | — → Result<SyncReport> | sync |  | the export waits for the end of the pass; the export waits at most 10 s; a timeout counts as a failed pass (A-F01-220) |
| 4.1.2.2.1.1 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value true: the device is online; Output: NetworkMonitor = Online |
| 4.1.2.2.1.2 | SyncEngine | AuthRepository | AuthRepository.accessToken() | — → String? | sync |  | JWT of the user; Output: AuthRepository = Signed in |
| 4.1.2.2.1.3 | SyncEngine | SyncEngine | upload the dirty rows and download the newer rows of every table (LD_UserDataSync_UC_001_SQ_002) and wait for the end (internal) | — | self |  |  |
| 4.1.2.2.1.4 | SyncEngine | SyncEngine | return SyncReport(uploaded, downloaded, failed = 0); state IDLE (internal) | — | self |  | Output: SyncEngine = 1 sync run done, state IDLE |
| 4.1.2.2.2 | — | — | — | — | — | else [owner is guest] | no sync pass, see LD_LocalData_UC_003_SQ_001 |
| 4.1.2.2.3 | — | — | — | — | — | end |  |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.exportTo(uri, ownerId, localOnly) | String, String, Boolean → Result<ExportSummary> | sync |  | localOnly = false: the pass of syncNow finished; Output: MyDataService = ExportSummary returned after 1 sync run (A-F01-220) |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables plus consent_records, personal_keywords and panic_templates, rows of the owner only; Output: UserTableDao = Rows of the account up to date |
| 4.1.2.3.3 | LocalDataManager | AccountDao | AccountDao.userOf(ownerId) | String → UserEntity? | sync |  | thread=Dispatchers.IO; returns the users row: the email or the sign-in method |
| 4.1.2.3.4 | LocalDataManager | AccountDao | AccountDao.transcriptsOf(ownerId) | String → List<TranscriptEntity> | sync |  | thread=Dispatchers.IO; the transcripts stored on the device, only while they are stored; Output: AccountDao = 0 rows changed |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.2.3.9 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal) | — | self |  |  |
| 4.1.2.3.10 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | 1 file at the chosen place; Output: FileGateway = 1 JSON file written with the account details and the groups, 0 audio items, 0 tokens, 0 secrets |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = false) (internal) | — | self |  | Output: LocalDataManager = ExportSummary returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(export_saved, counts = records per data group) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: file saved, records per data group; Output: MyDataViewModel = Idle, entries enabled |

#### 3.1.20.3 Edge Scenario

*None defined.*

#### 3.1.20.4 Exception Scenario

##### 3.1.20.4.1 Export the Data on the Device When the Synchronization Cannot Be Completed

###### 3.1.20.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_003_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LocalData_UC_003_SQ_003<br>
**Description:** The sync before the export fails because the device is offline; the file is written from the device and the message says it may lack newer server data. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | SyncEngine | NetworkMonitor | LocalDataManager | UserTableDao | AccountDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân | Idle, entries enabled | Idle | Signed in, 1 Auth session | Idle | Offline | Idle | Records of the account on the device | Users row of the account | Settings of the owner | Export file not written | No session LIVE | — |
| 1. Select the entry Xuất dữ liệu cá nhân | Capture the action and send the SelectExport event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = EXPORT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(EXPORT)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 4. Read the owner | — | Ask to export the personal data<br>*Interface: MyDataService.export* | Synchronize first when signed in, then write the export file<br>*Interface: MyDataService.export* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — | — |
| 5. Decide whether to synchronize first | — | — | owner is signed in: run one sync pass before the file is written (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | Ask for one sync pass and wait for the result<br>*Interface: SyncEngine.syncNow* | — | Upload and download the user tables and return the report<br>*Interface: SyncEngine.syncNow* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Read the online flag<br>*Interface: NetworkMonitor.isOnline* | Publish whether the device is online<br>*Interface: NetworkMonitor.isOnline* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | no run: return a failed result without a request; state OFFLINE (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | the sync failed: keep the user signed in, continue with the data on the device and mark the summary localOnly = true (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| 6. Write the export file | — | — | Ask to write the personal-data file of the owner<br>*Interface: LocalDataManager.exportTo* | — | — | — | Build the export JSON and write it through the file gateway<br>*Interface: LocalDataManager.exportTo* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 7. Read the data of the owner | — | — | — | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the account details of the owner<br>*Interface: AccountDao.userOf* | — | Return the users row, or null for the guest<br>*Interface: AccountDao.userOf* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the stored transcripts of the owner<br>*Interface: AccountDao.transcriptsOf* | — | Return the transcript rows of the owner<br>*Interface: AccountDao.transcriptsOf* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 8. Write the file | — | — | — | — | — | — | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | — | — | — | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = true) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | build ShowSnackbar(export_local_only, counts = records per data group) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| 9. Show the result | Show the message that the file has only the data on the device and may lack newer data of the server<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(export_local_only, 3, 3, 5, 2, 12, 4, 1, 2)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — |
| → Output State | Message: the file contains only the data on the device | Idle, entries enabled | ExportSummary with localOnly = true | Signed in, 0 sign-outs | Failed result returned, state OFFLINE | Offline | ExportSummary returned | 0 rows changed | 0 rows changed | 0 settings changed | 1 JSON file written from the data on the device | No session LIVE | — |

###### 3.1.20.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_003_SQ_003

#### Sequence: LD_LocalData_UC_003_SQ_003 — Export the data on the device when the synchronization cannot be completed   (Scenario: LD_LocalData_UC_003_SC_EXCEPTION_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=SyncEngine · P7=NetworkMonitor · P8=LocalDataManager · P9=UserTableDao · P10=AccountDao · P11=AppSettingsStore · P12=FileGateway · P13=LiveStateHolder · P14=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in, 1 Auth session; MyDataService = Idle; SyncEngine = Idle; NetworkMonitor = Offline; LocalDataManager = Idle; UserTableDao = Records of the account on the device; AccountDao = Users row of the account; AppSettingsStore = Settings of the owner; FileGateway = Export file not written
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Xuất dữ liệu cá nhân" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectExport |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = EXPORT) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-export.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(EXPORT, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.export(uri) | String → Result<ExportSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the user id of the signed-in account: the current owner; Output: AuthRepository = Signed in, 0 sign-outs |
| 4.1.2.2 | MyDataService | MyDataService | owner is signed in: run one sync pass before the file is written (internal) | — | self | alt [owner is signed in] |  |
| 4.1.2.2.1 | MyDataService | SyncEngine | SyncEngine.syncNow() | — → Result<SyncReport> | sync |  | the export waits for the end of the pass; the export waits at most 10 s; a timeout counts as a failed pass (A-F01-220) |
| 4.1.2.2.1.1 | SyncEngine | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value false: the device is offline; Output: NetworkMonitor = Offline |
| 4.1.2.2.1.2 | SyncEngine | SyncEngine | no run: return a failed result without a request; state OFFLINE (internal) | — | self |  | Output: SyncEngine = Failed result returned, state OFFLINE |
| 4.1.2.2.2 | MyDataService | MyDataService | the sync failed or ran over 10 s: keep the user signed in, continue with the data on the device and mark the summary localOnly = true (internal) | — | self |  |  |
| 4.1.2.2.3 | — | — | — | — | — | else [owner is guest] | no sync pass, see LD_LocalData_UC_003_SQ_001 |
| 4.1.2.2.4 | — | — | — | — | — | end |  |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.exportTo(uri, ownerId, localOnly) | String, String, Boolean → Result<ExportSummary> | sync |  | localOnly = true: the sync pass failed or ran over 10 s, the file holds the data of the device; Output: MyDataService = ExportSummary with localOnly = true (A-F01-220) |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables plus consent_records, personal_keywords and panic_templates, rows of the owner only; Output: UserTableDao = 0 rows changed |
| 4.1.2.3.3 | LocalDataManager | AccountDao | AccountDao.userOf(ownerId) | String → UserEntity? | sync |  | thread=Dispatchers.IO; returns the users row: the email or the sign-in method |
| 4.1.2.3.4 | LocalDataManager | AccountDao | AccountDao.transcriptsOf(ownerId) | String → List<TranscriptEntity> | sync |  | thread=Dispatchers.IO; the transcripts stored on the device, only while they are stored; Output: AccountDao = 0 rows changed |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.2.3.9 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal) | — | self |  |  |
| 4.1.2.3.10 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | 1 file at the chosen place; Output: FileGateway = 1 JSON file written from the data on the device |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = true) (internal) | — | self |  | Output: LocalDataManager = ExportSummary returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | build ShowSnackbar(export_local_only, counts = records per data group) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: the file contains only the data on the device; Output: MyDataViewModel = Idle, entries enabled |

##### 3.1.20.4.2 Report That the Export File Cannot Be Written

###### 3.1.20.4.2.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_003_SC_EXCEPTION_002<br>
**Sequence ID:** LD_LocalData_UC_003_SQ_004<br>
**Description:** The chosen place refuses the file; the message says the file was not saved and suggests another place, and no success message appears. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | MyDataService | AuthRepository | LocalDataManager | UserTableDao | AccountDao | AppSettingsStore | FileGateway | LiveStateHolder | AppDispatchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân | Idle, entries enabled | Idle | Guest mode | Idle | Records of the guest on the device | No users row | Settings of the guest | The chosen place refuses the file | No session LIVE | — |
| 1. Select the entry Xuất dữ liệu cá nhân | Capture the action and send the SelectExport event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | build LaunchFilePicker(kind = EXPORT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Open the file picker | Open the file picker of Android<br>*Interface: MyDataViewModel.effects* | Emit LaunchFilePicker(EXPORT)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — |
| 3. Choose the place and the name | Capture the action and send the FilePicked event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — | — | — | — |
| ↳ | — | set busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 4. Read the owner | — | Ask to export the personal data<br>*Interface: MyDataService.export* | Synchronize first when signed in, then write the export file<br>*Interface: MyDataService.export* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — |
| 5. Decide whether to synchronize first | — | — | owner is guest: run no sync pass and send no request (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Write the export file | — | — | Ask to write the personal-data file of the owner<br>*Interface: LocalDataManager.exportTo* | — | Build the export JSON and write it through the file gateway<br>*Interface: LocalDataManager.exportTo* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* |
| 7. Read the data of the owner | — | — | — | — | Read the rows of the owner<br>*Interface: UserTableDao.rowsOf* | Return the rows of the listed tables<br>*Interface: UserTableDao.rowsOf* | — | — | — | — | — |
| ↳ | — | — | — | — | Read the account details of the owner<br>*Interface: AccountDao.userOf* | — | Return the users row, or null for the guest<br>*Interface: AccountDao.userOf* | — | — | — | — |
| ↳ | — | — | — | — | Read the stored transcripts of the owner<br>*Interface: AccountDao.transcriptsOf* | — | Return the transcript rows of the owner<br>*Interface: AccountDao.transcriptsOf* | — | — | — | — |
| ↳ | — | — | — | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | — | Provide the display settings from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | — | — | Read the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | Provide the feedback settings from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | Read the theme settings<br>*Interface: AppSettingsStore.theme* | — | — | Provide the theme settings from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | — | Read the language setting<br>*Interface: AppSettingsStore.locale* | — | — | Provide the language setting from memory<br>*Interface: AppSettingsStore.locale* | — | — | — |
| 8. Write the file | — | — | — | — | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | — | — | Write the text to the chosen file<br>*Interface: FileGateway.writeText* | — | — | — | Write the file<br>*Interface: FileGateway.writeText* | — | — |
| ↳ | — | — | — | — | return a failed result: no file is reported as saved and no record is changed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | the export failed: build ShowSnackbar(export_failed, counts = none) and clear busy (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 9. Show the result | Show the message that the file was not saved and suggest another place<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(export_failed)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — | — | — | — |
| → Output State | Message: file not saved, choose another place; no success message | Idle, S12 displayed | Failed result returned | Guest mode | Failed result returned | 0 rows changed | 0 rows changed | 0 settings changed | 0 files reported as saved | No session LIVE | — |

###### 3.1.20.4.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_003_SQ_004

#### Sequence: LD_LocalData_UC_003_SQ_004 — Report that the export file cannot be written   (Scenario: LD_LocalData_UC_003_SC_EXCEPTION_002)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=MyDataService · P5=AuthRepository · P6=LocalDataManager · P7=UserTableDao · P8=AccountDao · P9=AppSettingsStore · P10=FileGateway · P11=LiveStateHolder · P12=AppDispatchers
Input States: MyDataSection = S12 section Dữ liệu của tôi, entry Xuất dữ liệu cá nhân; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Guest mode; MyDataService = Idle; LocalDataManager = Idle; UserTableDao = Records of the guest on the device; AccountDao = No users row; AppSettingsStore = Settings of the guest; FileGateway = The chosen place refuses the file
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Xuất dữ liệu cá nhân" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectExport |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | MyDataViewModel | build LaunchFilePicker(kind = EXPORT) (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; the picker returns a Uri chosen by the user; no storage permission is needed |
| 4 | User | MyDataSection | choose the place and the name "livedirector-export.json" in the file picker of Android | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent FilePicked(EXPORT, uri); the result of the system picker |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set busy (internal) | — | self |  |  |
| 4.1.2 | MyDataViewModel | MyDataService | MyDataService.export(uri) | String → Result<ExportSummary> | sync |  | main-safe |
| 4.1.2.1 | MyDataService | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value guest: the current owner is the guest; Output: AuthRepository = Guest mode |
| 4.1.2.2 | MyDataService | MyDataService | owner is guest: run no sync pass and send no request (internal) | — | self | alt [owner is guest] |  |
| 4.1.2.2.1 | — | — | — | — | — | else [owner is signed in] | one sync pass first, see LD_LocalData_UC_003_SQ_002 |
| 4.1.2.2.2 | — | — | — | — | — | end |  |
| 4.1.2.3 | MyDataService | LocalDataManager | LocalDataManager.exportTo(uri, ownerId, localOnly) | String, String, Boolean → Result<ExportSummary> | sync |  | localOnly = false: no sync pass failed; Output: MyDataService = Failed result returned (A-F01-220) |
| 4.1.2.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room and file work run on the IO dispatcher |
| 4.1.2.3.2 | LocalDataManager | UserTableDao | UserTableDao.rowsOf(ownerId, tables) | String, List<String> → Map<String, List<SyncRow>> | sync |  | thread=Dispatchers.IO; tables: the 9 backup tables plus consent_records, personal_keywords and panic_templates, rows of the owner only; Output: UserTableDao = 0 rows changed |
| 4.1.2.3.3 | LocalDataManager | AccountDao | AccountDao.userOf(ownerId) | String → UserEntity? | sync |  | thread=Dispatchers.IO; returns null: the guest has no account details |
| 4.1.2.3.4 | LocalDataManager | AccountDao | AccountDao.transcriptsOf(ownerId) | String → List<TranscriptEntity> | sync |  | thread=Dispatchers.IO; the transcripts stored on the device, only while they are stored; Output: AccountDao = 0 rows changed |
| 4.1.2.3.5 | LocalDataManager | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  |  |
| 4.1.2.3.6 | LocalDataManager | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  |  |
| 4.1.2.3.7 | LocalDataManager | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  |  |
| 4.1.2.3.8 | LocalDataManager | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | Output: AppSettingsStore = 0 settings changed |
| 4.1.2.3.9 | LocalDataManager | LocalDataManager | build the JSON text: formatVersion = 1 and every group the app holds about the owner; no audio, sign-in token or secret (internal) | — | self |  |  |
| 4.1.2.3.10 | LocalDataManager | FileGateway | FileGateway.writeText(uri, content) | String, String → Result<Unit> | sync |  | the place refuses the file or has no free space: the call returns a failed result; Output: FileGateway = 0 files reported as saved |
| 4.1.2.3.11 | LocalDataManager | LocalDataManager | return a failed result: no file is reported as saved and no record is changed (internal) | — | self |  | Output: LocalDataManager = Failed result returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | the export failed: build ShowSnackbar(export_failed, counts = none) and clear busy (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: file not saved, choose another place; no success message; Output: MyDataViewModel = Idle, S12 displayed |

---

### 3.1.21 LocalData – View the Storage Size and Clean Old Data

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_LocalData_UC_004<br>
**Description:** The SW shall display the storage size of the data groups sessions, reports and dictionary cache when the user selects "Dung lượng và dọn dữ liệu", shall delete the reports older than a threshold chosen by the user after the user confirms, and shall delete no script and no session in that cleaning.

#### 3.1.21.1 Main Scenario

##### 3.1.21.1.1 Show the Storage Size of Each Data Group

###### 3.1.21.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_LocalData_UC_004_SQ_001<br>
**Description:** The user selects Dung lượng và dọn dữ liệu; the screen shows the 3 sizes of sessions, reports and dictionary cache and one cleaning action for reports. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | LiveStateHolder | AppDispatchers | DictionaryStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 section Dữ liệu của tôi, storage screen not displayed | Idle, entries enabled | Signed in or guest | Idle | Local data of the owner and the dictionary cache | No session LIVE | — | Active version with its tables stored |
| 1. Open the storage screen | Capture the action and send the OpenStorage event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Collect the LIVE flag<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish true while a session is running<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| 2. Read the sizes | — | Ask for the size of each data group<br>*Interface: LocalDataManager.storageReport* | — | Sum the sizes of the groups of the owner<br>*Interface: LocalDataManager.storageReport* | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the sizes of the owner data<br>*Interface: UserTableDao.sizeOf* | Return the byte size per table<br>*Interface: UserTableDao.sizeOf* | — | — | — |
| ↳ | — | — | — | return StorageReport with 2 groups: SESSIONS and REPORTS, each with its size in bytes (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Ask for the size of the dictionary cache<br>*Interface: DictionaryStore.cacheSizeBytes* | — | — | — | — | — | Return the size in bytes of the local dictionary tables<br>*Interface: DictionaryStore.cacheSizeBytes* |
| 3. Build the screen state | — | set storage = the 2 groups of the report plus the group DICTIONARY_CACHE from the cache size, 3 groups in all, and offer 1 action to clean reports; offer no action for sessions, scripts or the dictionary cache (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 4. Show the sizes | Render the screen with 3 groups, each size in KB or MB, and the cleaning action for reports<br>*Interface: MyDataViewModel.uiState* | Publish the UiState with the storage report<br>*Interface: MyDataViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Storage screen shows 3 groups with their sizes and the cleaning action for reports | Storage report set, 0 records changed | Current owner unchanged | StorageReport with the groups SESSIONS and REPORTS returned | 2 sizes computed, 0 records changed, 0 network requests | No session LIVE | — | Size returned, 0 records changed |

###### 3.1.21.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_004_SQ_001

#### Sequence: LD_LocalData_UC_004_SQ_001 — Show the storage size of each data group   (Scenario: LD_LocalData_UC_004_SC_MAIN_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=LiveStateHolder · P8=AppDispatchers · P9=DictionaryStore
Input States: MyDataSection = S12 section Dữ liệu của tôi, storage screen not displayed; MyDataViewModel = Idle, entries enabled; LiveStateHolder = No session LIVE; AuthRepository = Signed in or guest; LocalDataManager = Idle; UserTableDao = Local data of the owner and the dictionary cache; DictionaryStore = Active version with its tables stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE |
| 2 | User | MyDataSection | select the entry "Dung lượng và dọn dữ liệu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent OpenStorage |
| 2.1.1 | MyDataViewModel | LiveStateHolder | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value false: the entry is available; Output: LiveStateHolder = No session LIVE |
| 2.1.2 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the current owner; Output: AuthRepository = Current owner unchanged |
| 2.1.3 | MyDataViewModel | LocalDataManager | LocalDataManager.storageReport(ownerId) | String → StorageReport | sync |  | main-safe |
| 2.1.3.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room work runs on the IO dispatcher |
| 2.1.3.2 | LocalDataManager | UserTableDao | UserTableDao.sizeOf(ownerId) | String → Map<String, Long> | sync |  | thread=Dispatchers.IO; bytes of the sessions with products, scripts and timeline items and of the violation events; Output: UserTableDao = 2 sizes computed, 0 records changed, 0 network requests |
| 2.1.3.3 | LocalDataManager | LocalDataManager | return StorageReport with 2 groups: SESSIONS and REPORTS, each with its size in bytes (internal) | — | self |  | Output: LocalDataManager = StorageReport returned |
| 2.1.4 | MyDataViewModel | DictionaryStore | DictionaryStore.cacheSizeBytes() | — → Long | sync |  | main-safe; the size in bytes of the local dictionary tables, read on the IO dispatcher; Output: DictionaryStore = Size returned, 0 records changed |
| 2.1.5 | MyDataViewModel | MyDataViewModel | set storage = the 2 groups of the report plus the group DICTIONARY_CACHE from the cache size, 3 groups in all, and offer 1 action to clean reports; offer no action for sessions, scripts or the dictionary cache (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.uiState() | — → MyDataUiState | async |  | thread=Main; Output: MyDataSection = Storage screen shows 3 groups with their sizes and the cleaning action for reports; Output: MyDataViewModel = Storage report set, 0 records changed |

#### 3.1.21.2 Alternate Scenario

##### 3.1.21.2.1 Clean the Reports Older Than the Chosen Threshold After Confirmation

###### 3.1.21.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LocalData_UC_004_SQ_002<br>
**Description:** The user picks 90 days; the dialog states the count and the size to free, and after confirmation the old reports are deleted and the sizes are refreshed. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | ReportRepository | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Storage screen displayed with 3 sizes | Idle, storage report set | Signed in | Idle | 4 reports older than 90 days, sessions and scripts present | — | — | Clock |
| 1. Choose the threshold | Capture the action and send the SelectCleanThreshold event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| 2. Preview the cleaning | — | Ask how many reports a threshold would delete<br>*Interface: LocalDataManager.previewClean* | — | Count the reports and the bytes to free, and change nothing<br>*Interface: LocalDataManager.previewClean* | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Count the reports that ended before the cutoff<br>*Interface: UserTableDao.reportsEndedBefore* | Count the reports and the bytes of the ended sessions<br>*Interface: UserTableDao.reportsEndedBefore* | — | — | — |
| ↳ | — | build cleanDialog(days = 90, preview): reports to delete, size to free, no undo; nothing is deleted yet (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Show the confirmation dialog | Render the dialog with the number of reports, the size to free and that the deletion cannot be undone<br>*Interface: MyDataViewModel.uiState* | Publish the UiState with the clean dialog<br>*Interface: MyDataViewModel.uiState* | — | — | — | — | — | — |
| 4. Confirm the cleaning | Capture the action and send the ConfirmClean event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| 5. Delete the old reports | — | Ask to delete the reports older than the threshold<br>*Interface: LocalDataManager.cleanReports* | — | Delete the reports that ended before the threshold<br>*Interface: LocalDataManager.cleanReports* | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Delete the reports that ended before the cutoff<br>*Interface: UserTableDao.deleteReportsEndedBefore* | Delete the old report rows<br>*Interface: UserTableDao.deleteReportsEndedBefore* | — | — | — |
| ↳ | — | — | — | return CleanResult(deletedReports = 4, freedBytes = 36 KB); sessions, products and scripts are not touched (internal)<br>*Interface: Not needed* | — | — | — | — |
| 6. Refresh the sizes | — | Ask for the refreshed sizes<br>*Interface: LocalDataManager.storageReport* | — | Sum the sizes of the groups of the owner<br>*Interface: LocalDataManager.storageReport* | — | — | — | — |
| ↳ | — | — | — | Read the sizes of the owner data<br>*Interface: UserTableDao.sizeOf* | Return the byte size per table<br>*Interface: UserTableDao.sizeOf* | — | — | — |
| ↳ | — | close the dialog, set the refreshed storage (the DICTIONARY_CACHE size of the earlier reading is kept: cleaning reports does not change it) and build ShowSnackbar(clean_done, counts = reports deleted and KB freed) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 7. Show the result | Show the message with the number of reports deleted and the size freed<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(clean_done, 4, 36)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — |
| ↳ | — | — | — | Ask to purge the violation figures of the snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | Remove the violation figures of the snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — |
| → Output State | Message: 4 reports deleted, 36 KB freed; 3 sizes refreshed | Idle, dialog closed, storage refreshed | Signed in | CleanResult returned | 0 violation events of sessions ended more than 90 days ago, 0 sessions and 0 scripts deleted | — | — | Cutoff computed |

###### 3.1.21.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_004_SQ_002

#### Sequence: LD_LocalData_UC_004_SQ_002 — Clean the reports older than the chosen threshold after confirmation   (Scenario: LD_LocalData_UC_004_SC_ALTERNATE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=ReportRepository · P8=AppDispatchers · P9=TimeSource
Input States: MyDataSection = Storage screen displayed with 3 sizes; MyDataViewModel = Idle, storage report set; AuthRepository = Signed in; LocalDataManager = Idle; UserTableDao = 4 reports older than 90 days, sessions and scripts present; TimeSource = Clock
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the storage screen Dung lượng và dọn dữ liệu is displayed with 3 sizes and the cleaning action for reports; no session is LIVE; the owner is signed in and holds reports of sessions ended more than 90 days ago |
| 2 | User | MyDataSection | choose the threshold of 90 days and select the cleaning of reports | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectCleanThreshold(days = 90) |
| 2.1.1 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the current owner |
| 2.1.2 | MyDataViewModel | LocalDataManager | LocalDataManager.previewClean(ownerId, olderThanDays) | String, Int → ReportCount | sync |  | main-safe |
| 2.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room work runs on the IO dispatcher |
| 2.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | cutoff = now minus 90 x 86 400 000 ms |
| 2.1.2.3 | LocalDataManager | UserTableDao | UserTableDao.reportsEndedBefore(ownerId, cutoffMs) | String, Long → ReportCount | sync |  | thread=Dispatchers.IO; the sessions that ended before the cutoff: 4 reports, 36 KB (example values) |
| 2.1.3 | MyDataViewModel | MyDataViewModel | build cleanDialog(days = 90, preview): reports to delete, size to free, no undo; nothing is deleted yet (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.uiState() | — → MyDataUiState | async |  | thread=Main |
| 4 | User | MyDataSection | confirm the cleaning in the confirmation dialog | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent ConfirmClean |
| 4.1.1 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the current owner; Output: AuthRepository = Signed in |
| 4.1.2 | MyDataViewModel | LocalDataManager | LocalDataManager.cleanReports(ownerId, olderThanDays) | String, Int → Result<CleanResult> | sync |  | main-safe |
| 4.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room work runs on the IO dispatcher |
| 4.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | cutoff = now minus 90 x 86 400 000 ms; Output: TimeSource = Cutoff computed |
| 4.1.2.3 | LocalDataManager | UserTableDao | UserTableDao.deleteReportsEndedBefore(ownerId, cutoffMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; delete the violation events of the sessions that ended before the cutoff (local-only table: removed at once, no tombstone and no upload, A-SP-40); returns 4 |
| 4.1.2.4 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | cutoff = now minus the chosen threshold: the violation figures kept in the report snapshots of the same sessions are removed too (A-F01-221, Q-des-F01-11) |
| 4.1.2.5 | LocalDataManager | LocalDataManager | return CleanResult(deletedReports = 4, freedBytes = 36 KB); sessions, products and scripts are not touched (internal) | — | self |  |  |
| 4.1.3 | MyDataViewModel | LocalDataManager | LocalDataManager.storageReport(ownerId) | String → StorageReport | sync |  | main-safe |
| 4.1.3.1 | LocalDataManager | UserTableDao | UserTableDao.sizeOf(ownerId) | String → Map<String, Long> | sync |  | thread=Dispatchers.IO; the REPORTS group is smaller; the other groups are unchanged; Output: LocalDataManager = CleanResult returned; Output: UserTableDao = 0 violation events of sessions ended more than 90 days ago, 0 sessions and 0 scripts deleted |
| 4.1.4 | MyDataViewModel | MyDataViewModel | close the dialog, set the refreshed storage (the DICTIONARY_CACHE size of the earlier reading is kept: cleaning reports does not change it) and build ShowSnackbar(clean_done, counts = reports deleted and KB freed) (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: 4 reports deleted, 36 KB freed; 3 sizes refreshed; Output: MyDataViewModel = Idle, dialog closed, storage refreshed |

#### 3.1.21.3 Edge Scenario

##### 3.1.21.3.1 Keep the Report Whose Age Equals the Threshold

###### 3.1.21.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_004_SC_EDGE_001<br>
**Sequence ID:** LD_LocalData_UC_004_SQ_003<br>
**Description:** With the threshold 90 days a guest holds a report of a session that ended 90 days ago and one that ended 91 days ago; only the 91-day report is deleted. Trigger: Touch

| Step | MyDataSection | MyDataViewModel | AuthRepository | LocalDataManager | UserTableDao | ReportRepository | AppDispatchers | TimeSource |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Storage screen displayed | Idle, storage report set | Guest mode | Idle | 2 reports: a session ended 90 days ago and one ended 91 days ago | — | — | Clock |
| 1. Choose the threshold | Capture the action and send the SelectCleanThreshold event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| 2. Preview the cleaning | — | Ask how many reports a threshold would delete<br>*Interface: LocalDataManager.previewClean* | — | Count the reports and the bytes to free, and change nothing<br>*Interface: LocalDataManager.previewClean* | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Count the reports that ended before the cutoff<br>*Interface: UserTableDao.reportsEndedBefore* | Count the reports and the bytes of the ended sessions<br>*Interface: UserTableDao.reportsEndedBefore* | — | — | — |
| ↳ | — | — | — | — | count the sessions with ended_at before the cutoff; the session that ended exactly 90 days ago is kept (equal is kept) (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | build cleanDialog(days = 90, preview): reports to delete, size to free, no undo; nothing is deleted yet (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Show the confirmation dialog | Render the dialog with 1 report to delete and the text that the deletion cannot be undone<br>*Interface: MyDataViewModel.uiState* | Publish the UiState with the clean dialog<br>*Interface: MyDataViewModel.uiState* | — | — | — | — | — | — |
| 4. Confirm the cleaning | Capture the action and send the ConfirmClean event<br>*Interface: MyDataViewModel.onEvent* | Receive the UiEvent and update the state<br>*Interface: MyDataViewModel.onEvent* | — | — | — | — | — | — |
| ↳ | — | Read the id of the current owner<br>*Interface: AuthRepository.ownerId* | Return the account id or the guest owner<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — |
| 5. Delete the old reports | — | Ask to delete the reports older than the threshold<br>*Interface: LocalDataManager.cleanReports* | — | Delete the reports that ended before the threshold<br>*Interface: LocalDataManager.cleanReports* | — | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the current time in milliseconds<br>*Interface: TimeSource.nowMs* |
| ↳ | — | — | — | Delete the reports that ended before the cutoff<br>*Interface: UserTableDao.deleteReportsEndedBefore* | Delete the old report rows<br>*Interface: UserTableDao.deleteReportsEndedBefore* | — | — | — |
| ↳ | — | — | — | return CleanResult(deletedReports = 1, freedBytes); no session and no script is deleted (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | close the dialog and build ShowSnackbar(clean_done, counts = 1 report deleted and the KB freed) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 6. Show the result | Show the message that 1 report was deleted<br>*Interface: MyDataViewModel.effects* | Emit ShowSnackbar(clean_done, 1)<br>*Interface: MyDataViewModel.effects* | — | — | — | — | — | — |
| ↳ | — | — | — | Ask to purge the violation figures of the snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | Remove the violation figures of the snapshots<br>*Interface: ReportRepository.purgeViolationSnapshots* | — | — |
| → Output State | Message: 1 report deleted | Idle, dialog closed | Guest mode | CleanResult(1) returned | 1 report deleted (91 days), 1 report kept (90 days), 0 sessions and 0 scripts deleted | — | — | Cutoff computed |

###### 3.1.21.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_004_SQ_003

#### Sequence: LD_LocalData_UC_004_SQ_003 — Keep the report whose age equals the threshold   (Scenario: LD_LocalData_UC_004_SC_EDGE_001)
Participants: P1=User · P2=MyDataSection · P3=MyDataViewModel · P4=AuthRepository · P5=LocalDataManager · P6=UserTableDao · P7=ReportRepository · P8=AppDispatchers · P9=TimeSource
Input States: MyDataSection = Storage screen displayed; MyDataViewModel = Idle, storage report set; AuthRepository = Guest mode; LocalDataManager = Idle; UserTableDao = 2 reports: a session ended 90 days ago and one ended 91 days ago; TimeSource = Clock
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; the storage screen Dung lượng và dọn dữ liệu is displayed with 3 sizes and the cleaning action for reports; no session is LIVE; the guest holds the reports of a session ended 90 days ago and of a session ended 91 days ago |
| 2 | User | MyDataSection | choose the threshold of 90 days and select the cleaning of reports | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent SelectCleanThreshold(days = 90) |
| 2.1.1 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the current owner |
| 2.1.2 | MyDataViewModel | LocalDataManager | LocalDataManager.previewClean(ownerId, olderThanDays) | String, Int → ReportCount | sync |  | main-safe |
| 2.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room work runs on the IO dispatcher |
| 2.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | cutoff = now minus 90 x 86 400 000 ms |
| 2.1.2.3 | LocalDataManager | UserTableDao | UserTableDao.reportsEndedBefore(ownerId, cutoffMs) | String, Long → ReportCount | sync |  | thread=Dispatchers.IO; 1 report, the session ended 91 days ago |
| 2.1.2.3.1 | UserTableDao | UserTableDao | count the sessions with ended_at before the cutoff; the session that ended exactly 90 days ago is kept (equal is kept) (internal) | — | self |  |  |
| 2.1.3 | MyDataViewModel | MyDataViewModel | build cleanDialog(days = 90, preview): reports to delete, size to free, no undo; nothing is deleted yet (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.uiState() | — → MyDataUiState | async |  | thread=Main |
| 4 | User | MyDataSection | confirm the cleaning in the confirmation dialog | — | async |  | thread=Main |
| 4.1 | MyDataSection | MyDataViewModel | MyDataViewModel.onEvent(event) | MyDataUiEvent → Unit | sync |  | UiEvent ConfirmClean |
| 4.1.1 | MyDataViewModel | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value = the current owner |
| 4.1.2 | MyDataViewModel | LocalDataManager | LocalDataManager.cleanReports(ownerId, olderThanDays) | String, Int → Result<CleanResult> | sync |  | main-safe |
| 4.1.2.1 | LocalDataManager | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | Room work runs on the IO dispatcher |
| 4.1.2.2 | LocalDataManager | TimeSource | TimeSource.nowMs() | — → Long | sync |  | cutoff = now minus 90 x 86 400 000 ms; Output: TimeSource = Cutoff computed |
| 4.1.2.3 | LocalDataManager | UserTableDao | UserTableDao.deleteReportsEndedBefore(ownerId, cutoffMs) | String, Long → Int | sync |  | thread=Dispatchers.IO; delete the violation events of the session ended 91 days ago (local-only table, no upload, A-SP-40); the 90-day session stays; returns 1; Output: UserTableDao = 1 report deleted (91 days), 1 report kept (90 days), 0 sessions and 0 scripts deleted |
| 4.1.2.4 | LocalDataManager | ReportRepository | ReportRepository.purgeViolationSnapshots(cutoffMs) | Long → Int | sync |  | cutoff = now minus the chosen threshold: the violation figures kept in the report snapshots of the same sessions are removed too (A-F01-221, Q-des-F01-11) |
| 4.1.2.5 | LocalDataManager | LocalDataManager | return CleanResult(deletedReports = 1, freedBytes); no session and no script is deleted (internal) | — | self |  | Output: LocalDataManager = CleanResult(1) returned |
| 4.1.3 | MyDataViewModel | MyDataViewModel | close the dialog and build ShowSnackbar(clean_done, counts = 1 report deleted and the KB freed) (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.effects() | — → MyDataUiEffect | async |  | thread=Main; Output: MyDataSection = Message: 1 report deleted; Output: MyDataViewModel = Idle, dialog closed |

##### 3.1.21.3.2 Disable the Data Entries While a Session Is in LIVE State

###### 3.1.21.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_LocalData_UC_004_SC_EDGE_002<br>
**Sequence ID:** LD_LocalData_UC_004_SQ_004<br>
**Description:** When a session enters LIVE the 4 entries of Dữ liệu của tôi become unavailable so no backup, restore, export or cleaning can start; they return after LIVE ends. Trigger: System

| Step | MyDataSection | MyDataViewModel | LiveStateHolder |
| --- | --- | --- | --- |
| Input State | 4 entries available | entriesEnabled true | isLive false, session in PRECHECK |
| 1. Enter LIVE | — | Receive true and disable the 4 entries<br>*Interface: LiveActivityGate.isLive* | Publish true because a session entered LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | set entriesEnabled = false: the 4 entries are unavailable and no backup, restore, export or cleaning can start (internal)<br>*Interface: Not needed* | — |
| 2. Show the entries as unavailable | Render the 4 entries of the section Dữ liệu của tôi as unavailable<br>*Interface: MyDataViewModel.uiState* | Publish the UiState with entriesEnabled false<br>*Interface: MyDataViewModel.uiState* | — |
| 3. Leave LIVE | — | Receive false and enable the 4 entries<br>*Interface: LiveActivityGate.isLive* | Publish false because no session is LIVE<br>*Interface: LiveActivityGate.isLive* |
| ↳ | — | set entriesEnabled = true: the 4 entries are available again (internal)<br>*Interface: Not needed* | — |
| 4. Show the entries as available | Render the 4 entries as available<br>*Interface: MyDataViewModel.uiState* | Publish the UiState with entriesEnabled true<br>*Interface: MyDataViewModel.uiState* | — |
| → Output State | 4 entries available again, they were unavailable during LIVE | entriesEnabled true, 0 backups, 0 restores, 0 exports and 0 cleanings started during LIVE | isLive false after LIVE ended |

###### 3.1.21.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_LocalData_UC_004_SQ_004

#### Sequence: LD_LocalData_UC_004_SQ_004 — Disable the data entries while a session is LIVE   (Scenario: LD_LocalData_UC_004_SC_EDGE_002)
Participants: P1=System · P2=MyDataSection · P3=MyDataViewModel · P4=LiveStateHolder
Input States: LiveStateHolder = isLive false, session in PRECHECK; MyDataViewModel = entriesEnabled true; MyDataSection = 4 entries available
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] | Steps 1 to 5 only; S12 shows the section Dữ liệu của tôi with the 4 entries available; the collectors of MyDataSection are registered; no session is LIVE; the session is in PRECHECK |
| 2 | System | LiveStateHolder | LiveEngine publishes isLive = true through LiveStateWriter.publish (internal of F10) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LiveStateHolder | MyDataViewModel | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main |
| 2.1.1 | MyDataViewModel | MyDataViewModel | set entriesEnabled = false: the 4 entries are unavailable and no backup, restore, export or cleaning can start (internal) | — | self |  |  |
| 3 | MyDataViewModel | MyDataSection | MyDataViewModel.uiState() | — → MyDataUiState | async |  | thread=Main |
| 4 | System | LiveStateHolder | LiveEngine publishes isLive = false through LiveStateWriter.publish (internal of F10) | — | async |  | thread=Main |
| 4.1 | LiveStateHolder | MyDataViewModel | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; Output: LiveStateHolder = isLive false after LIVE ended |
| 4.1.1 | MyDataViewModel | MyDataViewModel | set entriesEnabled = true: the 4 entries are available again (internal) | — | self |  |  |
| 5 | MyDataViewModel | MyDataSection | MyDataViewModel.uiState() | — → MyDataUiState | async |  | thread=Main; Output: MyDataViewModel = entriesEnabled true, 0 backups, 0 restores, 0 exports and 0 cleanings started during LIVE; Output: MyDataSection = 4 entries available again, they were unavailable during LIVE |

#### 3.1.21.4 Exception Scenario

*None defined.*


## 3.2 Software Modes

The modes follow the state machines `SM_ACCOUNTPRIVACY_MODES` and `SM_ACCOUNTPRIVACY_SYNC` of the SRS and the session flag `LiveActivityGate.isLive`, provided by `LiveStateHolder` (A-F01-200). F01 stores no mode variable: the account mode is derived at each use from four stored facts (the onboarding marker, the guest flag, `AuthRepository.authState` and `ConsentStore.decided`), as `StartupService.startDestination` does at launch (A-F01-104, A-F01-163). F01 never changes the session state, which belongs to F10. F01 tells only "LIVE" from "not LIVE", and its LIVE test is `isLive`, which is also true in PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK (Q-beh-F01-25). The five sync states of `SyncState` map to the three SRS states as in A-F01-151: IDLE is SYNC_IDLE, SYNCING is SYNC_RUNNING, and OFFLINE, FAILED and SUSPENDED_LIVE are SYNC_PENDING when dirty rows exist. Until the stored session and the consent rows are read, the auth state is Authenticating and the consent state denies everything; `AppStartGate` opens after both are loaded, or after 2 s with these safe values (A-F01-211). A sign-out with deletion writes the durable marker `wipe_pending` before it deletes and clears it at the end, and the next start finishes an interrupted wipe (A-F01-207).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| FIRST_LAUNCH | The onboarding marker is not stored and S01 is shown | The first start of the app, or the wipe after a deleted account that calls `AccountPrefs.resetOnboarding` (A-F01-116) | `StartupService.completeOnboarding` stores at least 1 default industry and the marker, which gives SIGNED_OUT | `StartupService.startDestination` returns ONBOARDING; S01 shows steps 1 to 3 with the BR-005 disclaimer at step 3 and then the industry selection, and S02 is not composed before the selection is confirmed; no request is sent and no Auth session exists; the retention work still runs on the local data (A-F01-162) |
| SIGNED_OUT | The onboarding is done, no Auth session exists, the guest flag is not set and S02 is shown | `completeOnboarding` succeeds; a sign-out ends; the server rejects the refresh of the stored session while the device is online | A sign-in succeeds, which gives CONSENT_PENDING or SIGNED_IN; the button "Dùng thử không cần đăng nhập" is selected, which gives GUEST | The current owner is `guest`; S02 offers the email code, Google and the guest button; a sign-in needs the network (offline: `AuthError.Offline` and 0 requests, A-F01-105); the records of a former account stay on the device and are hidden from the guest views; no sync run starts (A-F01-114) |
| CONSENT_PENDING | An Auth session exists but the account has no consent decision yet | A sign-in succeeds and the account has no decision after `SyncEngine.restoreConsent`; the app restarts before the decision is confirmed | `ConsentService.confirm` stores the 4 consent rows, which gives SIGNED_IN | S02 shows the consent step with the 3 switches off and not copied from the decision of the guest; the microphone and the ASR stay off; telemetry stays off; the first sync run is requested only after the decision is stored (A-F01-118, A-F01-135) |
| SIGNED_IN | A valid Auth session exists and the account has a decision | A sign-in succeeds and the account already has a decision; the consent is confirmed; a restart finds the stored session | A sign-out ends, which gives SIGNED_OUT; the account deletion is accepted by the backend, which gives FIRST_LAUNCH; the server rejects the refresh, which gives SIGNED_OUT | `AuthRepository.ownerId` is the user id; every write sets `dirty = true`; `SyncEngine` runs when the device is online and no session is LIVE; the features that need an account are available; telemetry follows consent (c); sign-out and account deletion are disabled while `isLive` is true (A-F01-115, A-F01-116) |
| GUEST | The app is used without an account; the guest flag is set and no Auth session exists | The button "Dùng thử không cần đăng nhập" is selected and `SignInService.enterGuestMode` succeeds; a restart finds the guest flag | A sign-in succeeds, which gives CONSENT_PENDING or SIGNED_IN, followed by the merge dialog when ownerless rows exist | The current owner is `guest`; every write sets `dirty = false`; 0 requests go to the user tables and 0 Auth sessions are created; S03 lists only the rows of the owner `guest`; the consent decision is stored locally and asked at the first microphone use; a feature that needs an account opens `SignInGateDialog` and is not called (A-F01-114, A-F01-107) |
| SYNC_IDLE | `SyncState.IDLE`: no run is active and no dirty row waits | The app starts with 0 dirty rows; a run ends and every table is done | A local write sets a dirty row and requests a run (LOCAL_WRITE); another trigger arrives with dirty rows | No request is sent and nothing is displayed; the next pull uses the in-memory `sinceMs` of the owner (A-F01-152) |
| SYNC_RUNNING | `SyncState.SYNCING`: a run walks the synced tables | All guards pass: the owner is not `guest`, the device is online and `isLive` is false | All tables are done (IDLE); a request fails (FAILED); `isLive` becomes true (SUSPENDED_LIVE) | The run holds a `Mutex`, uses the JWT of the user, and for each table of the constant list uploads the dirty rows in batches of 200, marks each batch synced with `markSynced(table, ids, upTo)` and downloads the newer rows; the children of a `live_sessions` row with `copy_pending = 1` are not uploaded (A-F01-206, A-F01-218, A-F01-225); a later `updated_at` wins and a tie keeps the server row (A-F01-123, A-F01-152) |
| SYNC_PENDING (OFFLINE) | `SyncState.OFFLINE`: dirty rows wait because the device is offline | A run is requested while `isOnline` is false | `isOnline` becomes true and the other guards pass, which starts a run | The rows stay dirty; 0 requests are sent; no network-error message is shown, so every function stays usable offline (A-F01-151) |
| SYNC_PENDING (SUSPENDED_LIVE) | `SyncState.SUSPENDED_LIVE`: the run is held back while a session is live | A run is requested while `isLive` is true, or `isLive` becomes true during a run | `isLive` becomes false and the other guards pass, which starts the deferred run | 0 requests are sent from the start of the live period; a run in progress stops at the next batch boundary: the batch being sent is finished, no further batch starts, an unanswered batch gets no `markSynced` and its rows stay dirty; S10 shows no sync message (A-F01-152, A-F01-219) |
| SYNC_PENDING (FAILED) | `SyncState.FAILED`: the last run failed and the rows wait | A push or a pull returns a failed result, or does not answer | The next trigger starts a new run: CONNECTIVITY, APP_START, LOCAL_WRITE or MANUAL; no timer and no polling | The rows stay dirty and the local data is unchanged; a 401 answer refreshes the token once, and a second 401 or a 4xx refusal keeps the rows dirty and goes on with the next table; `TechLogStore.append` writes 1 log line; no blocking error is shown (A-F01-123, A-F01-126, A-F01-218) |
| LIVE lock | A session is live (`isLive` is true) and F01 keeps off the network, the CPU and the storage that the live path needs | `LiveActivityGate.isLive` becomes true | `LiveActivityGate.isLive` becomes false | No sync run, no telemetry upload, no retention pass and no token refresh start, and one that is running stops at its next step or batch boundary (A-F01-219); the entries sign-out, "Xóa tài khoản" and the 4 entries of "Dữ liệu của tôi" are disabled; `TelemetryQueue.record` still accepts an event and writes 1 local row without blocking the live path (A-F01-136, A-F01-161) |
| Offline | The device has no network connection | `NetworkMonitor.isOnline` becomes false | `NetworkMonitor.isOnline` becomes true | A sign-in and an account deletion answer `AuthError.Offline` with 0 requests; a sign-out works locally; backup, restore, cleaning and retention work on the device; an export is written from the device data with the message `export_local_only`; telemetry stays queued (A-F01-105, A-F01-116, A-F01-157) |
| Privacy mode ON | The privacy mode is on, which is the default | The default of a new owner; the switch is turned on | The switch is turned off | `TranscriptRepository.record` stores nothing and returns false; the live data of the session is not kept as transcripts; the other consent items are not changed (A-F01-118, A-F01-120) |
| Telemetry collecting | Consent item (c) is granted | `ConsentService.confirm` or the restore of a decision stores (c) as granted | `ConsentService.withdraw` for (c) | `TelemetryQueue.record` queues events of 5 fields with the anonymous install id; batches go out online and not LIVE; on withdrawal the queue and the install id are deleted (A-F01-119, A-F01-121, A-F01-156) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The seven use cases and the data components are main-safe suspend functions, so a ViewModel on Main never blocks on Room, on DataStore or on the network, and each data component switches to `AppDispatchers.io` itself (A-F01-103, A-F01-164). F01 owns no thread on the hot path of Live Mode: the only call from the live path is `TelemetryQueue.record`, which returns at once and does its write on IO (A-F01-121). The server job in the last row is not a thread of the app; it is listed because the retention rule of 12 months is completed there (A-F01-155).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | OnboardingScreen, LoginScreen, SignInGateDialog, MergeDialogHost, AccountSection, PrivacySection, MyDataSection, OnboardingViewModel, LoginViewModel, SignInGateViewModel, MergeDialogViewModel, AccountViewModel, PrivacyViewModel, MyDataViewModel, StartupService, SignInService, ConsentService, MergeService, SignOutService, DeleteAccountService, MyDataService | Main dispatcher (`AppDispatchers.main`); a use case runs on the dispatcher of its caller | UI | Each UiEvent; each Flow emission of the state holders and of the gate; each result of the Android file picker | The `UiState` of each ViewModel; the effect channel of each ViewModel; the `NavTarget` kept in memory by `ReturnTargetStore`; the merge prompt held by `MergeService` | Each ViewModel is the single writer of its `StateFlow`; effects go through `Channel(BUFFERED).receiveAsFlow()` (A-F01-101); the `NavTarget` is written from Main by the ViewModels and read once by `LoginViewModel`, and the merge prompt is written from Main only (A-F01-201, A-F01-202); a busy flag in the UiState blocks a second action while one runs |
| App start | AppStartInitializer (app module), AppStartGate | Coroutine on `AppDispatchers.io` in the application scope, started by `Application.onCreate` | Background | The start of the process | The markers `wipe_pending` and `delete_attempt` in `AccountPrefs`; the stored session; the consent rows | `SignOutService.resumePendingWipe` runs first; `AppStartGate` opens when `AuthRepository.awaitLoaded` and `ConsentStore.awaitLoaded` returned, or after 2 s with the safe default values; the first screen and the first sync run wait for it (A-F01-207, A-F01-211) |
| IO | AuthRepository, ConsentStore, TranscriptRepository, TechLogStore, AccountPrefs, AccountDao, UserTableDao, LocalDataManager | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | Each suspend call of a use case into a data component; each emission of the owner, online, LIVE and consent flows; the file work of a backup, a restore and an export | Room tables of F01 and the user tables; the DataStore file of `AccountPrefs` with the encrypted session; the file chosen by the user | Room runs each statement in a transaction and `UserTableDao.addRows` and `reassignOwnerless` run in one transaction each (A-F01-109, A-F01-159); a DataStore `edit` is atomic; `AuthRepository` is the single writer of `authState` and `ownerId` and refreshes the session under a `Mutex` so that one refresh is in flight; the settings change of a restore goes through `AppSettingsStore.update` only (A-F01-158) |
| Sync run | SyncEngine | Coroutine on `AppDispatchers.io` in the application scope; one run at a time | Background | `requestSync` with APP_START, LOCAL_WRITE, CONNECTIVITY, MANUAL or SIGN_IN; `syncNow` of the export; a change of `isOnline`, `isLive` or `ownerId`; no timer and no polling (A-F01-123) | The dirty rows of the synced tables; the in-memory `sinceMs` per owner; the `SyncState` flow; the HTTP connection to Supabase | A `Mutex` allows one run; requests arrive through a `Channel(CONFLATED)` so that many triggers give one run; `SyncState` has `SyncEngine` as the only writer; `isLive` true stops the run at the next batch boundary, and `markSynced(table, ids, upTo)` runs only after a push returns and clears only the rows not changed since `upTo`, so a batch without an answer is sent again and the upsert by primary key makes the repeat harmless; `SyncEngine.cancelAndJoin()` stops the run and waits for it before `SignOutService` and `DeleteAccountService` delete, and the owner epoch makes a pass of a former owner drop its answers (A-F01-152, A-F01-206, A-F01-219) |
| Telemetry writer and uploader | TelemetryQueue | Coroutines on `AppDispatchers.io` in the application scope | Background | Each `record` call from the live engine; a change of `isOnline`, `isLive` or of consent (c); no timer and no polling | The table `telemetry_events`; the anonymous install id in `AccountPrefs` | `record` copies the event and returns, and a launched IO coroutine writes the row, so the live thread never waits; one upload batch at a time under a `Mutex`; the rows of a batch are deleted by id after the sink accepted them, so an event written during the upload is kept (A-F01-121, A-F01-156) |
| WorkManager worker | RetentionScheduler (schedules at the app start), RetentionWorker | `CoroutineWorker` on the default worker dispatcher, which switches to `AppDispatchers.io` inside `LocalDataManager.applyRetention` | Background | The unique periodic work of 1 day, whose first run follows the app start; no exact alarm (A-F01-127) | The tables `violation_events`, `session_reports` (through F11), `transcripts` and `tech_logs` | The worker returns SKIPPED_LIVE when `isLive` is true and stops before its next purge step when a session becomes LIVE during the pass (A-F01-212, A-F01-219); each delete is a Room statement with a cutoff, so a row written later is never removed; `enqueueUniquePeriodicWork` keeps one instance (A-F01-154) |
| File picker callback | MyDataSection | `ActivityResultContracts` callback on Main | UI | The Uri chosen by the user, or a cancel | The Uri of the file; the `busy` flag of `MyDataViewModel` | The callback sends one `FilePicked` event and the ViewModel moves the file work to IO; a second picker request is not offered while `busy` is true (A-F01-157) |

## 3.4 Resource Usage

The SRS gives no resource budget for this function (section 4.5 of the SRS: no applicable requirement). The constraints that bind it come from other functions: NFR-PERF-001 (the alert latency of the Guardian) and NFR-BAT-001 and NFR-THERM-001 (the live session), which F01 serves by doing no sync, no telemetry upload, no retention and no token refresh while `isLive` is true. The numbers below are estimates, recorded as A-F01-165 and not yet measured; they assume a reference device that is a mid-range phone with 4 GB RAM and Android 12 or newer. The network volume is a batch of at most 200 rows per table for a sync run and at most 50 events per telemetry request (A-F01-152, A-F01-156). The storage of F01 is the Room tables of the owner plus the telemetry queue; there is no audio file (BR-004).

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | OnboardingScreen, LoginScreen, SignInGateDialog, MergeDialogHost, AccountSection, PrivacySection, MyDataSection, the 7 ViewModels and the 7 use cases | 3 | 0 | 8 | CPU steady at most 5 % outside LIVE and 0 % of F01 work on the live path (ASSUMPTION A-F01-165) | ASSUMPTION A-F01-165: 7 small UiStates; the peak is one recomposition when S01, S02 or a section of S12 opens |
| 2 | IO | AuthRepository, ConsentStore, TranscriptRepository, TechLogStore, AccountPrefs, AccountDao, UserTableDao, LocalDataManager | 4 | 0 | 10 | No call from F01 on the hot path of Live Mode (NFR-PERF-001, owned by LiveGuardian); no request while `isLive` is true | ASSUMPTION A-F01-165: one Room connection shared with the other functions; the peak is one transaction such as the merge of ownerless rows or the wipe of an owner |
| 3 | Sync run | SyncEngine | 5 | 0 | 15 | 0 sync requests while `isLive` is true (LD_UserDataSync_UC_001_SC_ALTERNATE_003); the battery and heat of the live session are served by the pause (NFR-BAT-001, NFR-THERM-001) | ASSUMPTION A-F01-165: one batch of 200 rows per table in memory, about 1 MB of JSON; the peak is the JSON encoding and decoding of one batch |
| 4 | Telemetry writer and uploader | TelemetryQueue | 1 | 0 | 3 | `record` never blocks the live thread (NFR-PERF-001); 0 telemetry requests while `isLive` is true | ASSUMPTION A-F01-165: one event is about 100 bytes; one batch is at most 50 events; the peak is one Room insert or one batch upload |
| 5 | WorkManager worker | RetentionScheduler, RetentionWorker, LocalDataManager | 2 | 0 | 8 | The pass is skipped while `isLive` is true (LD_UserDataSync_UC_001_SC_ALTERNATE_003) | ASSUMPTION A-F01-165: 3 delete statements with a cutoff once a day; the peak is the delete of the expired rows |
| 6 | File work (backup, restore, export, cleaning) | LocalDataManager, MyDataService | 12 | 0 | 25 | The 4 entries are unavailable while `isLive` is true (LD_LocalData_UC_004_SC_EDGE_002); the file size limit is 16 MiB (A-F01-159) | ASSUMPTION A-F01-165: a typical backup is under 2 MB and is built in memory as text; a file of 16 MiB read and parsed takes about 40 MB at the peak; the work runs only when the user starts it |
| 7 | Total | All components of the function | 27 | 0 | 25 | CPU steady at most 5 % outside LIVE (ASSUMPTION A-F01-165) | Steady RAM is summed; the peaks are not summed (the maximum is shown) because the tasks do not run together; the RAM of row 6 applies only while a file task runs |
