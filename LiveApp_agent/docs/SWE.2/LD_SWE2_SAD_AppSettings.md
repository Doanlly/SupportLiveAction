Software Architectural Design

AppSettings

**Project Code: LD**

| Version | 1.0.5 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 12 usecases and 53 scenarios, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 1: record that AppNavHost refuses the route settings while a session is live<br>Section 2: align with the shared decisions A-SP-34, A-SP-37 and A-SP-42 (live lock and replay route owned by AppNavHost, ReleaseTier constant, live display contract, theme change by the system) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | Section 1: app start gate, acyclic Hilt graph, table spec of the personal keywords, row "Gói của tôi"<br>Section 2: apply A-SP-48, A-SP-51, A-SP-53, A-SP-57 (LiveStateHolder, AppStartInitializer and AppStartGate, row to S13, `sync = false`); UI no longer calls Domain or Data directly; atomic keyword write; flash schedule in microseconds; `AppInfoProvider.appInfo` main-safe; AudioCuePlayer load and release; InvalidValue and defaults; wallpaper source of the first state<br>Section 3: INIT rewritten (start task, wallpaper collectors, sound load and release), step limits on every `ref` to INIT (A-SP-50), error branches for a settings write, a keyword write and an open URL, Output lines of the three sequences that had none | 2026-12-21 PROP-02 and review fixes | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 cross-SAD reconciliation<br>Sections 2 and 3: the F04 reader of `PersonalKeywordStore.current()` is `RuleIndexHolder` (CMP-LIVE-PRE-IDX), not `PreCheckService` | Cross-SAD reconciliation | AI agent (SWE.2) | Owner | - |
| 5 | 24-Dec-2026 | 1.0.5 | 24-Dec-2026 PROP-03<br>U1: `DisplaySettings.fontSizeSp` becomes `Int?` (null = not chosen; 40 sp portrait, 48 sp landscape), add the realization of LD_DisplaySettings_UC_001_SC_ALTERNATE_002 (LD_DisplaySettings_UC_001_SQ_005)<br>U3: S10 draws no line already read | PROP-03 (approved by the project owner) | AI agent (SWE.2) | Owner | - |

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
    - [3.1.2 DisplaySettings – Adjust Teleprompter Text Size](#312-displaysettings--adjust-teleprompter-text-size)
    - [3.1.3 DisplaySettings – Configure Live Screen Options](#313-displaysettings--configure-live-screen-options)
    - [3.1.4 DisplaySettings – Apply Live Display Standards](#314-displaysettings--apply-live-display-standards)
    - [3.1.5 DisplaySettings – Show the S12 Sections in the Fixed Order](#315-displaysettings--show-the-s12-sections-in-the-fixed-order)
    - [3.1.6 DisplaySettings – Choose the Teleprompter Text Color and Line Spacing](#316-displaysettings--choose-the-teleprompter-text-color-and-line-spacing)
    - [3.1.7 AppTheme – Choose the App Theme](#317-apptheme--choose-the-app-theme)
    - [3.1.8 AppTheme – Choose a Color Palette](#318-apptheme--choose-a-color-palette)
    - [3.1.9 AboutSupport – View App Information and Legal Documents](#319-aboutsupport--view-app-information-and-legal-documents)
    - [3.1.10 AboutSupport – Send Feedback by Email](#3110-aboutsupport--send-feedback-by-email)
    - [3.1.11 AlertFeedback – Set the Vibration and the Ting Sound](#3111-alertfeedback--set-the-vibration-and-the-ting-sound)
    - [3.1.12 AppLanguage – Choose the App Language](#3112-applanguage--choose-the-app-language)
    - [3.1.13 PersonalKeywords – Manage the Personal Keywords](#3113-personalkeywords--manage-the-personal-keywords)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F14 AppSettings of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of AppSettings: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 12 usecases and 54 scenarios of its SRS. AppSettings owns screen S12 (Cài đặt) for the settings that belong to the app itself: the display of Live Mode (text size, orientation, mirror, Live brightness, text color, line spacing), the app theme and color palette, the alert feedback (vibration and the Ting sound), the app language, the personal keywords and the About section with the feedback channel. It also owns the Pure Black display standards of Live Mode and the app-wide limit of 3 flashes per second, and it owns the shared port SP-15 (the settings store, the personal keyword store, the vibration player, the sound cue player and the external launcher). The function works fully on the device; only opening a legal web page needs a network.

Design rules that govern the implementation:
- Every setting is stored on the device, per device and not per account, in a local key-value store; no setting and no personal keyword is sent over the network, in guest mode and when signed in.
- The hot path (Live Mode, the alert dispatcher, the director clock) reads the settings from the in-memory `StateFlow.value` of `AppSettingsStore`: no I/O and no lock (A-SP-15, NFR-PERF-001). A value is valid only after `AppStartGate` is ready: `AppStartInitializer` (module `app`) waits for `AppSettingsStore.awaitLoaded` and `PersonalKeywordStore.awaitLoaded` (at most 2 s for all stores, then it goes on with the defaults and a `TechLogStore` entry), and the first frame stays behind the splash screen until `AppStartGate.ready()` is true (A-SP-51, A-F14-202, A-F14-203). The 2-second budget is a design budget, not a measurement.
- A default is never written: an absent key means the default value (A-F14-123).
- S12 cannot be opened from Live (`AppNavHost` refuses the route `settings` while `LiveActivityGate.isLive()` is true, A-SP-34, A-F14-154); a write while the session is live is rejected with `LiveLocked` as a safety net (A-F14-133).
- S10 and S14 use the fixed Pure Black tokens whatever the app theme is (A-F14-128); every flashing effect asks one function that limits it to 3 flashes per second (A-F14-129).
- Personal keywords belong to the current owner (guest or account), stay in a local table that is never synchronised and never leave the device (A-F14-134). Their `TableSpec` for `UserTableDao` of F01 has `sync = false`; the system operations on the table (change of owner, wipe by owner) are done only by `UserTableDao`, the business writes only by `PersonalKeywordStore` (A-SP-57, A-F14-224).
- The injection graph of F14 is acyclic: `AppSettingsStore`, `PersonalKeywordStore`, `AppearanceViewModel` and `LiveWindowController` inject only the interface `LiveActivityGate`, which `LiveStateHolder` implements; no component of F14 injects `LiveEngine` (A-SP-48, A-F14-201).
- The hard constraints C-1..C-4 and BR-004 are not touched: the function calls no AI service, takes no payment, records no audio and reads no data of other apps; it sends nothing by itself, so the feedback email is only prepared and the user sends it.
- The SRS has a time limit only for the repaint of the themed screens after a choice (1 second, test parameter); see section 3.4.

## 1.2 Scope
The SAD covers FR-SET-001 (display settings of Live Mode) and the PROP-01 features of the SRS: DisplaySettings (5 usecases: text size, Live screen options, Live display standards, S12 section order, text color and line spacing), AppTheme (2 usecases: app theme, color palette), AboutSupport (2 usecases: application information and legal documents, feedback by email), AlertFeedback (1 usecase), AppLanguage (1 usecase) and PersonalKeywords (1 usecase). The NFR blocks of the function are realized as follows: LD_NFR_ACCESSIBILITY_001 (contrast of 7:1 or more in Live) by the Pure Black tokens, LD_NFR_ACCESSIBILITY_242 (3 flashes per second at most) by the flash schedule, LD_NFR_ACCESSIBILITY_243 (contrast of 4.5:1 or more outside Live) by the palette catalog and the palette check, and LD_NFR_MAINTAINABILITY_243 (UI strings in resource files) by the string resources with Vietnamese as the default set. The usability and the TalkBack requirements are tested on the screens and add no component. The target module is `ui` for the screen and its logic and `core` for the stores and the device players; the screen is S12 (route `settings`).

Components in scope (MAIN, 18): SettingsScreen, SettingsViewModel, AppThemeHost, AppearanceViewModel, LiveWindowController, SettingsSectionPlanner, PalettePolicy, PersonalKeywordEditor, LiveDisplayStandards, AppInfoProvider, AppearanceAdapter, LiveWindowAdapter, AppSettingsStore, PersonalKeywordStore, PersonalKeywordDao, HapticPlayer, AudioCuePlayer and ExternalLauncher. AppSettingsStore, PersonalKeywordStore, HapticPlayer, AudioCuePlayer and ExternalLauncher are the owner side of SP-15.

Boundary with other functions and systems:
- AccountPrivacy (F01) owns the content of the sections "Tài khoản", "Dữ liệu của tôi" and "Quyền riêng tư" and the onboarding screen S01; AppSettings only places these sections and passes the sign-in state and the plan to them as read-only inputs (SP-14, SP-13). It reads the owner id from `AuthRepository` for the personal keywords. The replay of the quick guide uses the route `onboarding?replay=true`, which F01 must accept (Q-des-F14-05, Q-if-F14-06). The row "Gói của tôi" that S12 draws below the account section opens S13 (route `plan`, owner F13) with `Navigate("plan", null)` (A-SP-53, A-F14-206).
- LiveTeleprompter (F07) reads `display()` to draw the text of S10; LiveSessionLifecycle (F10) owns the session state (SP-02, read through `LiveActivityGate`, which `LiveStateHolder` implements, A-SP-48) and the screens S10 and S14, which wrap their content in `PureBlackTheme`; LiveGuardian (F08) and LiveDirectorClock (F09) read `feedback()` and play the pulses and the Ting sound through `HapticPlayer` and `AudioCuePlayer`, and F08 (through `GuardianPresenter`, not through the Composable) asks `LiveDisplayStandards.flashSchedule` for every flashing effect.
- PreCheck (F04), TextMatcher (F05) and the setup screen of F02 read the personal keywords through `PersonalKeywordStore.current` (SP-15, SP-06) after `AppStartGate` is ready; merging them into the effective rules belongs to F05.
- The core services give the network state, the clipboard, the dispatchers and the time (SP-18). `AppStartInitializer` and `AppStartGate` (SP-29) belong to the coordinator; F14 only supplies the two `awaitLoaded` calls.
- No Edge Function, no Supabase call, no Google Play and no AI provider is used. The legal pages are web pages of the project owner opened in the browser of the device; the app loads no web content. The Android APIs relied on are DataStore, Room, Vibrator, SoundPool, Custom Tabs, the email intent, the per-app language, the window attributes and the activity orientation. The only permission is `VIBRATE`, a normal permission.

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | S10 / S12 / S14 | Live Mode screen / Settings screen (Cài đặt) / Rehearsal screen of the registry |
| 2 | Live Mode | Screen S10 while the session is LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED or FALLBACK |
| 3 | isLive | `LiveActivityGate.isLive`: true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK (SP-02) |
| 4 | Pure Black theme | The fixed color tokens of S10 and S14: background `#000000`, text `#FFFFFF`, accent `#FBBF24`, information `#60A5FA`, token `read` `#9CA3AF` (S10 draws no line already read, PROP-03/U3), danger text `#FF6B6B`; `#DC2626` only for borders, stripes and fills without text |
| 5 | Token | One color role with its fixed color code, held by `LiveDisplayStandards` |
| 6 | Live brightness | The brightness of the app window while the session is live; the system brightness is not changed |
| 7 | Mirror mode | Horizontal flip of the teleprompter text for a teleprompter glass |
| 8 | App theme | The choice "Theo hệ thống", "Sáng" or "Tối" for every screen except S10 and S14 |
| 9 | Palette | A set of colors of the themed screens: the default one, 4 preset ones or the colors of the wallpaper (Android 12 or newer) |
| 10 | Wallpaper colors (dynamic color) | A palette derived by Android from the wallpaper; hidden below Android 12 |
| 11 | Per-app language | The Android mechanism that sets the language of one app; the app language is `vi` by default |
| 12 | Personal keyword | A phrase to avoid, added by the user, with a level 1 to 3 (default 2); stored on the device for one owner and never sent |
| 13 | Owner | The guest or the signed-in account that a stored row belongs to (`owner id`) |
| 14 | ReleaseTier | Compile-time constant MVP or P2 that selects the sections of S12 (4 or 8) |
| 15 | Slot | `AccountSectionSlot`: the place of S12 where F01 draws the content of its own sections |
| 16 | Hot path | The code that runs while the session is live and must not do I/O: reading the display and feedback settings from memory |
| 17 | DataStore | Jetpack key-value store used for the settings; every write is one atomic transaction |
| 18 | UiState / UiEvent / UiEffect | State exposed by the ViewModel as StateFlow / user action sent to the ViewModel by `onEvent` / one-shot effect delivered through `Channel(BUFFERED).receiveAsFlow()` |
| 19 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 20 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 21 | Main-safe | A suspend function that can be called from the Main dispatcher because it moves blocking work to another dispatcher itself |
| 22 | Flash | One light-dark cycle of a visual effect; at most 3 per second in the whole app |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (FR-SET-001, NFR-A11Y-001, NFR-USE-001, NFR-MAINT-001, BR-004) |
| 2 | LD_SWE1_AppSettings_SRS.md | 0.3 | SWE.1 requirements of this function: 12 usecases, 54 scenarios, with the PROP-01 and PROP-03 packages applied |
| 3 | AppSettings_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q32 |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types (v1.2 amendments A-SP-48..A-SP-64) |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | AppSettings_QA_Log.md | - | SWE.2 assumptions (A-F14-nnn) and open questions of this SAD |
| 7 | Android Developers: DataStore (Preferences) | - | Key-value store, `data` Flow and atomic `edit` |
| 8 | Android Developers: ViewModel and StateFlow | - | ViewModel scope, StateFlow, one-shot effects |
| 9 | Android Developers: Kotlin coroutines on Android | - | Dispatchers, main-safe suspend functions |
| 10 | Android Developers: Room persistence library | - | Room DAO, Flow return type, transactions |
| 11 | Android Developers: Vibrator and VibrationEffect, SoundPool | - | One-shot vibration and the Ting sample (details not yet checked against the pages, see Q-if-F14-05) |
| 12 | Android Developers: Custom Tabs and the email intent (ACTION_SENDTO) | - | Opening a web page and a prefilled message |
| 13 | Android Developers: per-app language preferences and Material dynamic color | - | Not yet checked against the official pages (Q-if-F14-01, Q-if-F14-02) |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F14-nnn` in `docs/SWE.2/QA/AppSettings_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 54 scenarios of the 12 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-AppSettings-01 — Settings, appearance and device feedback on S12

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-SETTINGS | SettingsScreen | UI | Compose Screen | Hiển thị màn S12 theo thứ tự mục cố định, chứa chỗ gắn các mục của F01 và gửi mọi thao tác thành UiEvent | CMP-UI-SETTINGSVM, CMP-UI-NAV, CMP-UI-STG-ACCSLOT |
| CMP-UI-STG-THEME | AppThemeHost | UI | Compose theme host | Phủ bảng màu sáng/tối cho 12 màn theo chủ đề và giữ S10, S14 ở giao diện Pure Black (token lấy từ AppearanceState, không gọi Domain) | CMP-UI-STG-APPEARVM |
| CMP-UI-SETTINGSVM | SettingsViewModel | Presentation | Hilt ViewModel | Giữ UiState của S12, đổi UiEvent thành thay đổi cài đặt, sửa từ khóa hoặc mở ứng dụng ngoài và phát UiEffect | CMP-UI-STG-SECTIONS, CMP-UI-STG-PALETTE, CMP-UI-STG-KWEDIT, CMP-UI-STG-APPINFO, CMP-UI-STG-APPEARADAPT, CMP-CORE-SET, CMP-CORE-PKW, CMP-CORE-HAPTIC, CMP-CORE-CUE, CMP-CORE-LAUNCH, CMP-BILL-ENT, CMP-CORE-AUTH, CMP-CORE-NET, CMP-CORE-CLIP, CMP-CORE-DISP |
| CMP-UI-STG-APPEARVM | AppearanceViewModel | Presentation | Hilt ViewModel (activity scoped) | Tính AppearanceState từ chủ đề đã lưu, chế độ sáng/tối của hệ thống, màu hình nền và token Pure Black; giữ thay đổi khi đang LIVE | CMP-UI-STG-PALETTE, CMP-UI-STG-LIVESTD, CMP-UI-STG-APPEARADAPT, CMP-CORE-SET, CMP-CORE-ACT, CMP-CORE-DISP |
| CMP-UI-STG-WINCTRL | LiveWindowController | Presentation | Activity-scoped controller | Theo dõi trạng thái LIVE và cài đặt hiển thị để khóa hướng, áp độ sáng Live và trả lại giá trị cũ của cửa sổ | CMP-UI-STG-WINADAPT, CMP-CORE-SET, CMP-CORE-ACT, CMP-CORE-DISP |
| CMP-UI-STG-SECTIONS | SettingsSectionPlanner | Domain | Kotlin use case (pure, no Android dependency) | Chọn các mục S12 theo bản phát hành đã cài và giữ thứ tự cố định của 8 mục | — |
| CMP-UI-STG-PALETTE | PalettePolicy | Domain | Kotlin use case (pure, no Android dependency) | Giữ danh mục bảng màu, tính tỷ lệ tương phản WCAG và quay về bảng mặc định khi có cặp dưới 4,5:1 | — |
| CMP-UI-STG-KWEDIT | PersonalKeywordEditor | Domain | Kotlin use case (pure, no Android dependency) | Kiểm tra từ khóa riêng (rỗng, dài, trùng, trần 100) rồi thêm, sửa, xóa qua PersonalKeywordStore | CMP-CORE-PKW |
| CMP-UI-STG-LIVESTD | LiveDisplayStandards | Domain | Kotlin object (pure, no Android dependency) | Giữ bảng token Pure Black, quy tắc font, vùng chạm 64 dp và giới hạn nhấp nháy 3 lần/giây | — |
| CMP-UI-STG-APPINFO | AppInfoProvider | Data | Adapter (PackageManager, raw resources) | Cấp phiên bản app, phiên bản Android, kiểu máy, các liên kết cấu hình và danh sách giấy phép đóng gói sẵn | CMP-CORE-DISP, PLT-STG-PKG, PLT-STG-RES |
| CMP-UI-STG-APPEARADAPT | AppearanceAdapter | Data | Adapter (SystemTheme, AppCompatDelegate) | Bọc các dịch vụ giao diện của hệ điều hành: chế độ sáng/tối, màu hình nền Android 12+ và ngôn ngữ riêng từng app | PLT-THEME, PLT-LOCALE |
| CMP-UI-STG-WINADAPT | LiveWindowAdapter | Data | Adapter (Activity, Window) | Bọc cửa sổ app: đặt hướng màn hình, đặt và trả lại độ sáng cửa sổ, không đổi độ sáng hệ thống | PLT-WINDOW, PLT-STG-ACT |
| CMP-CORE-SET | AppSettingsStore | Data | Store (DataStore) | Lưu cài đặt cục bộ bằng DataStore, phát StateFlow đọc từ bộ nhớ (đúng sau khi AppStartGate sẵn sàng) và từ chối ghi khi đang LIVE | CMP-CORE-ACT, CMP-CORE-DISP, PLT-DATASTORE |
| CMP-CORE-PKW | PersonalKeywordStore | Data | Store (Room; local only, owner-scoped) | Lưu từ khóa riêng theo chủ trong Room, chỉ trên máy; không yêu cầu đồng bộ, không gọi mạng; chờ AppStartGate trước khi đóng dấu chủ | CMP-CORE-STG-PKWDAO, CMP-CORE-ACT, CMP-CORE-AUTH, CMP-CORE-TIME, CMP-CORE-DISP, CMP-CORE-ASG |
| CMP-CORE-STG-PKWDAO | PersonalKeywordDao | Data | Room DAO | Truy cập bảng personal_keywords của Room, mọi truy vấn đều lọc theo owner_id; chèn có kiểm trần và khóa trùng trong một giao dịch | — |
| CMP-CORE-HAPTIC | HapticPlayer | Data | Adapter (Vibrator) | Rung một xung 100/200/400 ms theo mức và cho biết máy có bộ rung hay không | PLT-VIB |
| CMP-CORE-CUE | AudioCuePlayer | Data | Adapter (SoundPool) | Nạp mẫu Ting một lần lúc khởi động, phát một lần trên luồng thông báo (không dùng STREAM_SYSTEM) và giải phóng SoundPool khi bị thu hồi | PLT-SOUND |
| CMP-CORE-LAUNCH | ExternalLauncher | Data | Adapter (browser, email) | Nhờ trình duyệt mở trang và mở thư email soạn sẵn; trả lỗi khi không có ứng dụng xử lý | CMP-CORE-DISP, PLT-BROWSER, PLT-EMAIL |
| CMP-UI-NAV | AppNavHost | UI | Compose NavHost | Chứa các route S01–S14, giữ khung hình đầu sau splash tới khi AppStartGate sẵn sàng, bọc màn theo chủ đề bằng AppTheme, khởi động bộ theo dõi khi mở app và điều hướng theo UiEffect | CMP-UI-STG-THEME, CMP-UI-STG-WINCTRL, CMP-UI-ONB, CMP-CORE-ASG |
| CMP-UI-LIVE | LiveScreen | UI | Compose Screen | Màn S10 của F10; bọc nội dung trong PureBlackTheme và vẽ teleprompter theo cài đặt đã lưu | CMP-UI-STG-THEME |
| CMP-UI-REHEARSE | RehearsalScreen | UI | Compose Screen | Màn S14 của F10; bọc nội dung trong PureBlackTheme như S10 | CMP-UI-STG-THEME |
| CMP-UI-ONB | OnboardingScreen | UI | Compose Screen | Màn S01 của F01; phát lại 3 bước giải thích theo yêu cầu, không chọn ngành, không ghi trạng thái | — |
| CMP-UI-STG-ACCSLOT | AccountSectionSlot | UI | Composable slot (content owned by F01) | Nội dung các mục Tài khoản, Dữ liệu của tôi, Quyền riêng tư do F01 sở hữu; S12 chỉ giữ chỗ và truyền đầu vào chỉ đọc | — |
| CMP-UI-TPRPRES | TeleprompterPresenter | Presentation | Presenter (pane state reducer) | Presenter pane teleprompter (F07); đọc display() để vẽ chữ theo cỡ, màu, giãn dòng và lật gương | CMP-UI-STG-LIVESTD, CMP-CORE-SET |
| CMP-UI-ALERTPRES | GuardianPresenter | Presentation | Presenter | Presenter pane cảnh báo (F08); hỏi LiveDisplayStandards.flashSchedule rồi đưa lịch nháy vào AlertUiState để giữ giới hạn 3 lần nháy mỗi giây | CMP-UI-STG-LIVESTD |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | Domain | Kotlin component | Giữ chỉ mục luật của phiên đang mở (F04); đọc PersonalKeywordStore.current() để hợp nhất từ khóa riêng vào luật hiệu lực | CMP-CORE-PKW |
| CMP-LIVE-CLOCK | DirectorClock | Domain | Kotlin engine | Đồng hồ đạo diễn (F09); đọc feedback() để quyết định phát âm Ting hay rung khi đến mốc | CMP-CORE-SET, CMP-CORE-HAPTIC, CMP-CORE-CUE |
| CMP-LIVE-ALERT | AlertDispatcher | Data | Adapter (implements AlertSink) | Bộ phát cảnh báo (F08); đọc feedback() để quyết định có rung và rung mức nào | CMP-CORE-SET, CMP-CORE-HAPTIC |
| CMP-CORE-NET | NetworkMonitor | Data | Adapter (ConnectivityManager) | Cho biết máy có mạng không, S12 kiểm tra trước khi nhờ trình duyệt mở trang | — |
| CMP-CORE-CLIP | ClipboardGateway | Data | Adapter (ClipboardManager) | Chép địa chỉ phản hồi vào bộ nhớ tạm khi máy không có ứng dụng email | — |
| CMP-CORE-AUTH | AuthRepository | Data | Repository (Supabase Auth; guest mode) | Cấp trạng thái đăng nhập (truyền chỉ đọc cho mục Tài khoản) và owner id để lọc từ khóa riêng | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Cấp gói của chủ để truyền chỉ đọc cho mục Tài khoản của F01 | — |
| CMP-CORE-DISP | AppDispatchers | Core | Kotlin object | Cấp dispatcher Main và IO cho ViewModel, store và adapter | — |
| CMP-CORE-TIME | TimeSource | Core | Kotlin interface | Cấp thời gian hiện tại cho cột updated_at của từ khóa riêng | — |
| CMP-CORE-ACT | LiveActivityGate | Core | Kotlin interface (isLive flow) | Cho biết phiên đang LIVE (do LiveStateHolder cài đặt, A-SP-48); quyết định lúc áp cài đặt cửa sổ Live và lúc từ chối ghi cài đặt | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cổng khởi động app (SP-29): báo đã nạp xong cài đặt và từ khóa riêng; nơi đóng dấu chủ chờ cổng này | — |
| CMP-APP-INIT | AppStartInitializer | Core | Application start task | Tác vụ khởi động (module app): chờ AppSettingsStore, PersonalKeywordStore (và ba kho của F01, F13) nạp xong tối đa 2 giây rồi đặt AppStartGate sẵn sàng; nạp mẫu Ting và giải phóng SoundPool | CMP-CORE-SET, CMP-CORE-PKW, CMP-CORE-ASG, CMP-CORE-CUE |
| PLT-DATASTORE | DataStore | Platform | Library API (Jetpack DataStore) | Lưu tệp tùy chọn của cài đặt; AppSettingsStore đọc luồng data và ghi bằng edit | — |
| PLT-VIB | Vibrator | Platform | Android framework API | Rung máy và cho biết máy có bộ rung; HapticPlayer gọi | — |
| PLT-SOUND | SoundPool | Platform | Android framework API | Phát mẫu âm Ting; AudioCuePlayer gọi | — |
| PLT-BROWSER | CustomTabsIntent | Platform | Library API (androidx.browser) | Mở trang trong trình duyệt của máy; ExternalLauncher gọi, không tải nội dung trong app | — |
| PLT-EMAIL | Context | Platform | Android framework API | Mở ứng dụng email bằng intent mailto qua Context.startActivity; ExternalLauncher gọi | — |
| PLT-THEME | SystemTheme | Platform | Android framework API (representative) | Đại diện cho các dữ kiện giao diện của hệ thống: uiMode, dynamic color và màu hình nền (chưa kiểm chứng) | — |
| PLT-LOCALE | AppCompatDelegate | Platform | Library API (androidx.appcompat) | Áp và nhớ ngôn ngữ riêng từng app | — |
| PLT-WINDOW | Window | Platform | Android framework API | Cửa sổ của activity; LiveWindowAdapter đọc và đặt độ sáng cửa sổ | — |
| PLT-STG-ACT | Activity | Platform | Android framework API | Activity duy nhất; LiveWindowAdapter đặt hướng màn hình yêu cầu | — |
| PLT-STG-PKG | PackageManager | Platform | Android framework API | Cấp thông tin gói (tên phiên bản app) | — |
| PLT-STG-RES | Resources | Platform | Android framework API | Cấp tài nguyên raw chứa danh sách giấy phép mã nguồn mở | — |

#### Component Relationships: CM-AppSettings-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState | event | StateFlow đẩy UiState của S12 về màn hình |
| R-02 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent | sync | Màn hình gửi mọi thao tác dưới dạng UiEvent |
| R-03 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects | event | Kênh UiEffect một lần cho snackbar và điều hướng |
| R-04 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance | event | Phát AppearanceState cho AppThemeHost |
| R-05 | AppNavHost | AppThemeHost | AppThemeHost.AppTheme | sync | Bọc 12 màn theo chủ đề trong bảng màu đã chọn |
| R-06 | LiveScreen | AppThemeHost | AppThemeHost.PureBlackTheme | sync | Bọc S10 và S14 trong giao diện Pure Black |
| R-07 | RehearsalScreen | AppThemeHost | AppThemeHost.PureBlackTheme | sync | Bọc S10 và S14 trong giao diện Pure Black |
| R-08 | AppNavHost | LiveWindowController | LiveWindowController.start | sync | Bắt đầu theo dõi trạng thái LIVE và cài đặt hiển thị |
| R-09 | AppNavHost | LiveWindowController | LiveWindowController.stop | sync | Dừng theo dõi và trả lại cửa sổ |
| R-10 | SettingsScreen | AppNavHost | AppNavHost.navigate | sync | Thực hiện UiEffect.Navigate của S12 tới một route |
| R-11 | AppNavHost | OnboardingScreen | OnboardingScreen.Content | sync | F01 nhận cờ replay của route onboarding; cổng SP-20 của F01 (A-SP-42) |
| R-12 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content | sync | F01 vẽ nội dung mục của mình; S12 chỉ giữ chỗ và truyền đầu vào chỉ đọc |
| R-13 | AppearanceViewModel | LiveDisplayStandards | LiveDisplayStandards.tokens | sync | Cấp bảng token Pure Black, font và vùng chạm cho AppearanceState (A-F14-205) |
| R-14 | GuardianPresenter | LiveDisplayStandards | LiveDisplayStandards.flashSchedule | sync | Giới hạn nhấp nháy ≤3 lần/giây và trả lịch nháy |
| R-15 | TeleprompterPresenter | LiveDisplayStandards | LiveDisplayStandards.maxLineChars | sync | Cho số ký tự tối đa mỗi dòng teleprompter (32 ở 48 sp ngang) |
| R-16 | SettingsViewModel | SettingsSectionPlanner | SettingsSectionPlanner.sections | sync | Trả các mục S12 của bản phát hành theo thứ tự cố định |
| R-17 | SettingsViewModel | PalettePolicy | PalettePolicy.catalog | sync | Liệt kê lựa chọn bảng màu, ẩn 'Màu theo hình nền' khi máy không hỗ trợ |
| R-18 | SettingsViewModel | PalettePolicy | PalettePolicy.resolve | sync | Trả màu cần vẽ, quay về mặc định khi có cặp dưới 4,5:1 |
| R-19 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve | sync | Trả màu cần vẽ, quay về mặc định khi có cặp dưới 4,5:1 |
| R-20 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.add | sync | Kiểm tra rồi thêm từ khóa, mức rỗng là mức 2 |
| R-21 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.edit | sync | Kiểm tra rồi sửa cụm và mức của từ khóa |
| R-22 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.delete | sync | Xóa từ khóa của chủ hiện tại, không cần xác nhận |
| R-23 | SettingsViewModel | AppInfoProvider | AppInfoProvider.appInfo | sync | Cấp phiên bản app, phiên bản Android và kiểu máy |
| R-24 | SettingsViewModel | AppInfoProvider | AppInfoProvider.links | sync | Cấp ba tham số cấu hình: chính sách, điều khoản, email phản hồi |
| R-25 | SettingsViewModel | AppInfoProvider | AppInfoProvider.licences | sync | Đọc danh sách giấy phép đóng gói sẵn, ngoại tuyến |
| R-26 | AppearanceAdapter | AppearanceViewModel | AppearanceAdapter.nightMode | event | Phát chế độ sáng/tối hiện tại của hệ thống |
| R-27 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable | sync | Cho biết hệ thống có cấp màu hình nền (Android 12+) hay không |
| R-28 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable | sync | Cho biết hệ thống có cấp màu hình nền (Android 12+) hay không |
| R-29 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette | sync | Tạo bảng màu từ hình nền cho chủ đề sáng/tối |
| R-30 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette | sync | Tạo bảng màu từ hình nền cho chủ đề sáng/tối |
| R-31 | AppearanceAdapter | AppearanceViewModel | AppearanceAdapter.wallpaperChanges | event | Phát khi hình nền (và màu từ hình nền) đổi |
| R-32 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.applyLocale | sync | Áp ngôn ngữ riêng của app (vi hoặc en) |
| R-33 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.apply | sync | Đặt hướng màn hình và độ sáng cửa sổ Live, nhớ độ sáng trước đó |
| R-34 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.restore | sync | Trả hướng và độ sáng cửa sổ đã lưu trước khi áp |
| R-35 | AppSettingsStore | TeleprompterPresenter | AppSettingsStore.display | event | Cấp cài đặt hiển thị từ bộ nhớ, không I/O |
| R-36 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display | event | Cấp cài đặt hiển thị từ bộ nhớ, không I/O |
| R-37 | AppSettingsStore | LiveWindowController | AppSettingsStore.display | event | Cấp cài đặt hiển thị từ bộ nhớ, không I/O |
| R-38 | AppSettingsStore | AlertDispatcher | AppSettingsStore.feedback | event | Cấp cài đặt rung và âm Ting từ bộ nhớ |
| R-39 | AppSettingsStore | DirectorClock | AppSettingsStore.feedback | event | Cấp cài đặt rung và âm Ting từ bộ nhớ |
| R-40 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback | event | Cấp cài đặt rung và âm Ting từ bộ nhớ |
| R-41 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme | event | Cấp chủ đề và bảng màu từ bộ nhớ |
| R-42 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme | event | Cấp chủ đề và bảng màu từ bộ nhớ |
| R-43 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.locale | event | Cấp ngôn ngữ app từ bộ nhớ |
| R-44 | AppSettingsStore | SettingsViewModel | AppSettingsStore.locale | event | Cấp ngôn ngữ app từ bộ nhớ |
| R-45 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update | sync | Ghi một cài đặt; từ chối khi đang LIVE |
| R-46 | AppStartInitializer | AppSettingsStore | AppSettingsStore.awaitLoaded | sync | Chờ nạp cài đặt đã lưu vào bộ nhớ (tối đa 2 giây) trước khi AppStartGate sẵn sàng |
| R-47 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current | event | Cấp từ khóa riêng của chủ hiện tại, chỉ trên máy |
| R-48 | PersonalKeywordStore | PersonalKeywordEditor | PersonalKeywordStore.current | event | Cấp từ khóa riêng của chủ hiện tại, chỉ trên máy |
| R-49 | PersonalKeywordStore | RuleIndexHolder | PersonalKeywordStore.current | event | Cấp từ khóa riêng của chủ hiện tại, chỉ trên máy |
| R-50 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.add | sync | Thêm từ khóa cho chủ hiện tại, đóng dấu chủ và thời gian |
| R-51 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.update | sync | Thay cụm và mức của từ khóa của chủ hiện tại |
| R-52 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.remove | sync | Xóa từ khóa của chủ hiện tại |
| R-53 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe | event | Theo dõi các dòng của một chủ theo thứ tự thêm |
| R-54 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.insert | sync | Thêm một dòng |
| R-55 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.update | sync | Cập nhật một dòng của một chủ |
| R-56 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.delete | sync | Xóa một dòng của một chủ |
| R-57 | SettingsViewModel | HapticPlayer | HapticPlayer.pulse | sync | Rung một xung theo mức |
| R-58 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse | sync | Rung một xung theo mức |
| R-59 | DirectorClock | HapticPlayer | HapticPlayer.pulse | sync | Rung một xung theo mức |
| R-60 | SettingsViewModel | HapticPlayer | HapticPlayer.isAvailable | sync | Cho biết máy có bộ rung |
| R-61 | SettingsViewModel | AudioCuePlayer | AudioCuePlayer.playTing | sync | Phát âm Ting một lần, không dùng STREAM_SYSTEM |
| R-62 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing | sync | Phát âm Ting một lần, không dùng STREAM_SYSTEM |
| R-63 | SettingsViewModel | ExternalLauncher | ExternalLauncher.openUrl | sync | Nhờ trình duyệt mở trang; lỗi khi không có trình duyệt |
| R-64 | SettingsViewModel | ExternalLauncher | ExternalLauncher.composeEmail | sync | Mở thư mới soạn sẵn; lỗi khi không có ứng dụng email |
| R-65 | LiveActivityGate | AppSettingsStore | LiveActivityGate.isLive | event | Cho biết phiên đang ở các trạng thái Live |
| R-66 | LiveActivityGate | PersonalKeywordStore | LiveActivityGate.isLive | event | Cho biết phiên đang ở các trạng thái Live |
| R-67 | LiveActivityGate | AppearanceViewModel | LiveActivityGate.isLive | event | Cho biết phiên đang ở các trạng thái Live |
| R-68 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive | event | Cho biết phiên đang ở các trạng thái Live |
| R-69 | EntitlementRepository | SettingsViewModel | EntitlementRepository.current | event | Đọc gói của chủ để chuyển cho mục Tài khoản |
| R-70 | AuthRepository | SettingsViewModel | AuthRepository.authState | event | Đọc trạng thái đăng nhập để chuyển cho mục Tài khoản |
| R-71 | AuthRepository | PersonalKeywordStore | AuthRepository.ownerId | event | Đọc owner id hiện tại để lọc từ khóa riêng |
| R-72 | NetworkMonitor | SettingsViewModel | NetworkMonitor.isOnline | event | Đọc trạng thái mạng trước khi mở trang web |
| R-73 | SettingsViewModel | ClipboardGateway | ClipboardGateway.writeText | sync | Chép địa chỉ phản hồi vào bộ nhớ tạm |
| R-74 | PersonalKeywordStore | TimeSource | TimeSource.nowMs | sync | Đọc thời gian hiện tại cho cột updated_at |
| R-75 | SettingsViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho ViewModel, controller và launcher |
| R-76 | AppearanceViewModel | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho ViewModel, controller và launcher |
| R-77 | LiveWindowController | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho ViewModel, controller và launcher |
| R-78 | ExternalLauncher | AppDispatchers | AppDispatchers.main | sync | Dispatcher Main cho ViewModel, controller và launcher |
| R-79 | SettingsViewModel | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho DataStore, Room và đọc tài nguyên |
| R-80 | AppSettingsStore | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho DataStore, Room và đọc tài nguyên |
| R-81 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho DataStore, Room và đọc tài nguyên |
| R-82 | AppInfoProvider | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho DataStore, Room và đọc tài nguyên |
| R-83 | ExternalLauncher | AppDispatchers | AppDispatchers.io | sync | Dispatcher IO cho DataStore, Room và đọc tài nguyên |
| R-84 | DataStore | AppSettingsStore | DataStore.data | event | Luồng nội dung tệp tùy chọn đã lưu |
| R-85 | AppSettingsStore | DataStore | DataStore.edit | sync | Ghi nguyên tử một hoặc nhiều khóa |
| R-86 | HapticPlayer | Vibrator | Vibrator.vibrate | sync | Rung một lần theo thời lượng |
| R-87 | HapticPlayer | Vibrator | Vibrator.hasVibrator | sync | Cho biết máy có bộ rung |
| R-88 | AudioCuePlayer | SoundPool | SoundPool.play | sync | Phát mẫu Ting đã nạp một lần |
| R-89 | ExternalLauncher | CustomTabsIntent | CustomTabsIntent.launchUrl | sync | Mở trang trong trình duyệt của máy |
| R-90 | ExternalLauncher | Context | Context.startActivity | sync | Mở ứng dụng email bằng intent mailto |
| R-91 | LiveWindowAdapter | Window | Window.getAttributes | sync | Đọc thuộc tính cửa sổ (độ sáng) |
| R-92 | LiveWindowAdapter | Window | Window.setAttributes | sync | Đặt độ sáng chỉ cho cửa sổ của app |
| R-93 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation | sync | Khóa hoặc nhả hướng của activity |
| R-94 | AppInfoProvider | PackageManager | PackageManager.getPackageInfo | sync | Đọc tên phiên bản của app |
| R-95 | AppInfoProvider | Resources | Resources.openRawResource | sync | Mở tệp giấy phép đóng gói sẵn |
| R-96 | SystemTheme | AppearanceAdapter | SystemTheme.nightMode | event | Luồng chế độ sáng/tối của cấu hình hệ thống |
| R-97 | AppearanceAdapter | SystemTheme | SystemTheme.dynamicColorAvailable | sync | Hệ thống có cấp dynamic color (Android 12+) không |
| R-98 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme | sync | Đọc màu lấy từ hình nền cho sáng/tối |
| R-99 | SystemTheme | AppearanceAdapter | SystemTheme.colorChanges | event | Luồng tín hiệu khi màu hình nền đổi |
| R-100 | AppearanceAdapter | AppCompatDelegate | AppCompatDelegate.setApplicationLocales | sync | Áp và nhớ ngôn ngữ riêng của app |
| R-101 | AppStartInitializer | PersonalKeywordStore | PersonalKeywordStore.awaitLoaded | sync | Chờ nạp từ khóa riêng của chủ hiện tại (tối đa 2 giây) |
| R-102 | AppStartGate | AppNavHost | AppStartGate.ready | event | Phát cờ sẵn sàng; NavHost giữ khung hình đầu sau splash tới khi cờ là true |
| R-103 | PersonalKeywordStore | AppStartGate | AppStartGate.await | sync | Chờ cổng sẵn sàng trước khi đóng dấu chủ lên từ khóa mới |
| R-104 | AppStartInitializer | AudioCuePlayer | AudioCuePlayer.prepare | sync | Nạp mẫu Ting ngoài luồng Main lúc khởi động |
| R-105 | AppStartInitializer | AudioCuePlayer | AudioCuePlayer.release | sync | Giải phóng SoundPool khi tiến trình bị thu hồi |
| R-106 | AudioCuePlayer | SoundPool | SoundPool.load | sync | Nạp mẫu Ting từ tài nguyên raw |
| R-107 | SoundPool | AudioCuePlayer | SoundPool.setOnLoadCompleteListener | event | Báo mẫu đã nạp xong để đặt cờ loaded |
| R-108 | AudioCuePlayer | SoundPool | SoundPool.release | sync | Giải phóng bộ nhớ của SoundPool |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 SettingsScreen

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SETTINGS |
| Layer | UI |
| Type | Compose Screen |
| Package | app.livedirector.ui.settings |

**Description:** The Settings screen S12 (route `settings`). It renders the sections in the fixed order from the UiState, hosts the content slot of the sections owned by AccountPrivacy (F01), draws the row "Gói của tôi" below the account section (it opens S13, A-SP-53) and sends every user action to the ViewModel as a UiEvent.

**Responsibilities:**
- Renders the sections, controls and messages from UiState
- Hosts the F01 sections in their slots
- Draws the row "Gói của tôi" (not a section: the 8 sections and their order stay as in the SRS) and sends `OpenPlan`
- Sends every user action as UiEvent

**Required Permissions:** N/A

---

#### 2.2.1.2 AppThemeHost

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-THEME |
| Layer | UI |
| Type | Compose theme host |
| Package | app.livedirector.ui.theme |

**Description:** The root theme composables. `AppTheme` paints the 12 themed screens with the light or the dark palette of the current AppearanceState; `PureBlackTheme` paints S10 and S14 with the Pure Black tokens (`AppearanceState.liveTokens`) whatever the app theme is. It reads only the state of `AppearanceViewModel`: a Composable never calls the Domain object `LiveDisplayStandards` itself (A-F14-205).

**Responsibilities:**
- Applies the resolved palette to the 12 themed screens
- Provides the Pure Black theme to S10 and S14
- Recomposes at once when the appearance changes

**Required Permissions:** N/A

---

#### 2.2.1.3 SettingsViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-SETTINGSVM |
| Layer | Presentation |
| Type | Hilt ViewModel |
| Package | app.livedirector.ui.settings |

**Description:** Holds the UiState of S12. It combines the stored settings, the keyword list, the account inputs and the device facts, turns each UiEvent into one setting change, keyword edit or external launch, and emits one-shot effects.

**Responsibilities:**
- Builds the S12 UiState from the stores and device facts
- Turns each UiEvent into one change or launch
- Emits snackbar and navigation effects

**Required Permissions:** N/A

---

#### 2.2.1.4 AppearanceViewModel

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-APPEARVM |
| Layer | Presentation |
| Type | Hilt ViewModel (activity scoped) |
| Package | app.livedirector.ui.theme |

**Description:** Computes the AppearanceState of the app (dark or light, resolved palette, Pure Black tokens) from the stored theme, the system night mode and the wallpaper colors, applies the stored language, and holds appearance changes while a session is live. At creation it reads the wallpaper palette when the stored palette is `wallpaper` and registers the collector of the wallpaper changes (A-F14-218); it takes the tokens from `LiveDisplayStandards` so that the Composables never call the Domain.

**Responsibilities:**
- Resolves the palette for the theme and the night mode
- Reads the wallpaper palette at start and collects the wallpaper changes
- Publishes the Pure Black tokens in the AppearanceState
- Applies the stored language to the app
- Holds appearance changes while the session is live

**Required Permissions:** N/A

---

#### 2.2.1.5 LiveWindowController

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-WINCTRL |
| Layer | Presentation |
| Type | Activity-scoped controller |
| Package | app.livedirector.ui.settings.window |

**Description:** Watches the live state and the display settings and decides when the app window takes the Live orientation lock and the Live brightness, and when it gets the previous window values back.

**Responsibilities:**
- Applies orientation lock and Live brightness while live
- Restores the previous window values when the session ends
- Applies nothing outside the live states

**Required Permissions:** N/A

---

#### 2.2.1.6 SettingsSectionPlanner

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-SECTIONS |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.settings.domain |

**Description:** Decides which of the 8 sections of S12 are shown for the installed release and keeps their fixed order. The release tier is a compile-time constant that also hides the controls of a later release inside a shown section (A-F14-130, Q-spec-F14-26, Q-des-F14-02). Like the other use cases of F14 it lives in module `ui` (A-F14-120).

**Responsibilities:**
- Keeps the fixed top-to-bottom order of the 8 sections
- Hides the sections of a later release without a placeholder
- Marks the sections owned by F01 as hosted slots

**Required Permissions:** N/A

---

#### 2.2.1.7 PalettePolicy

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-PALETTE |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.settings.domain |

**Description:** Holds the catalog of the color palettes ("Mặc định", four presets and, from Android 12, "Màu theo hình nền") and resolves the colors to render. It calculates the WCAG contrast ratio of every text pair and falls back to the default palette when a pair is below 4.5:1.

**Responsibilities:**
- Lists the palette choices offered on the device
- Resolves the palette colors for light or dark
- Falls back to the default when a pair is below 4.5:1

**Required Permissions:** N/A

---

#### 2.2.1.8 PersonalKeywordEditor

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-KWEDIT |
| Layer | Domain |
| Type | Kotlin use case (pure, no Android dependency) |
| Package | app.livedirector.ui.settings.domain |

**Description:** Validates a personal keyword (not empty, 1 to 50 characters after trim, no duplicate ignoring case, at most 100 per owner for an add only, counted for each owner separately, Q-beh-F14-13) and then stores, changes or removes it through PersonalKeywordStore. The check of the editor gives the message at once; the store repeats the duplicate and cap checks in one Room transaction, so two quick taps cannot create a duplicate or a 101st row (A-F14-208). An edit never meets the cap, because it does not change the number of rows (A-F14-219). It lives in module `ui` because it is used only by S12 (A-F14-131).

**Responsibilities:**
- Validates phrase length, duplicate and (for an add) the cap
- Adds, edits and deletes keywords of the current owner
- Returns a typed error for each rejected input

**Required Permissions:** N/A

---

#### 2.2.1.9 LiveDisplayStandards

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-LIVESTD |
| Layer | Domain |
| Type | Kotlin object (pure, no Android dependency) |
| Package | app.livedirector.ui.settings.domain |

**Description:** Holds the fixed Pure Black color tokens, the font family and touch-target rules of Live Mode and the app-wide flash limit of 3 flashes per second, as plain data and pure functions. The callers are Presentation classes (`AppearanceViewModel`, `GuardianPresenter`, `TeleprompterPresenter`); a Composable reads the result from its UiState. The flash period is given in microseconds and rounded up, so that no 1-second window holds more than 3 flashes (A-F14-215).

**Responsibilities:**
- Provides the Pure Black tokens, the font and the 64 dp target
- Limits any flash request to 3 per second
- Has no mutable state and no Android type

**Required Permissions:** N/A

---

#### 2.2.1.10 AppInfoProvider

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-APPINFO |
| Layer | Data |
| Type | Adapter (PackageManager, raw resources) |
| Package | app.livedirector.ui.settings.platform |

**Description:** Gives the app version, the Android version and the device model, the three configured links (privacy policy, terms of use, feedback address) and the packaged open-source licence list. It reads local data only and never uses the network. `appInfo()` and `licences()` are `suspend` and main-safe: the first call moves the lookup to the IO dispatcher inside the provider and the result is cached (A-F14-220).

**Responsibilities:**
- Reads app version, Android version and device model
- Provides the configured links of the project
- Loads the licence list from a resource packaged in the app

**Required Permissions:** N/A

---

#### 2.2.1.11 AppearanceAdapter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-APPEARADAPT |
| Layer | Data |
| Type | Adapter (SystemTheme, AppCompatDelegate) |
| Package | app.livedirector.ui.settings.platform |

**Description:** Adapter of the system appearance services: the system night mode, the wallpaper colors of Android 12 or newer, and the per-app language. It wraps the representative `SystemTheme`, which stands for `Configuration.uiMode`, `WallpaperManager.getWallpaperColors` and `WallpaperManager.OnColorsChangedListener` (A-F14-212); the per-app language needs an `AppCompatActivity` (A-F14-211).

**Responsibilities:**
- Publishes the system night mode as a Flow
- Derives the wallpaper palette and publishes its changes
- Applies the per-app language

**Required Permissions:** N/A

---

#### 2.2.1.12 LiveWindowAdapter

| Item | Value |
| --- | --- |
| Component ID | CMP-UI-STG-WINADAPT |
| Layer | Data |
| Type | Adapter (Activity, Window) |
| Package | app.livedirector.ui.settings.platform |

**Description:** Adapter of the app window: sets the requested orientation and the window brightness, and remembers the previous window brightness so that it can be restored. It never touches the system brightness.

**Responsibilities:**
- Sets the orientation lock of the activity
- Sets the window brightness and keeps the previous one
- Restores the previous window brightness

**Required Permissions:** N/A

---

#### 2.2.1.13 AppSettingsStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-SET |
| Layer | Data |
| Type | Store (DataStore) |
| Package | app.livedirector.core.settings |

**Description:** Owner of the shared port SP-15 for settings. It keeps one in-memory StateFlow per setting group, fed by DataStore, so the hot path reads a value without I/O. It is the only writer of the settings and rejects every write while a session is live (A-F14-133). The settings belong to the device, not to the account, and are never synchronised (A-F14-147). It injects only the interface `LiveActivityGate` (implemented by `LiveStateHolder`), never `LiveEngine` (A-F14-201). The preference file is opened with `ReplaceFileCorruptionHandler { emptyPreferences() }` and the `data` flow catches an `IOException` and emits empty preferences, so `awaitLoaded` always completes (A-F14-203). `update` refuses a value outside the table of keys with `SettingsError.InvalidValue`; the defaults are published as `DefaultSettings` and `LocalDataManager` (F01) reads them when it restores a backup (A-F14-214).

**Responsibilities:**
- Persists each setting locally, offline
- Serves the settings as in-memory StateFlows
- Rejects writes while the session is live

**Required Permissions:** N/A

---

#### 2.2.1.14 PersonalKeywordStore

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-PKW |
| Layer | Data |
| Type | Store (Room; local only, owner-scoped) |
| Package | app.livedirector.core.keywords |

**Description:** Owner of the personal keyword list of the current owner (guest or signed-in account). The list never leaves the device: it makes no sync request and no network call (A-F14-134). The guest rows are hidden while an account is signed in; F14 itself never moves them (Q-des-F14-01, A-F14-224). The store shares one Room collector for the life of the process (`SharingStarted.Eagerly` in the application scope); `awaitLoaded` returns after the first emission for the current owner; when the owner changes the store first publishes an empty list and then the rows of the new owner, never the list of the previous owner (A-F14-204). `add` waits for `AppStartGate.await()` before it stamps the owner id (A-SP-51). The store injects only `LiveActivityGate` (A-F14-201).

**Responsibilities:**
- Lists the keywords of the current owner as a Flow shared for the process
- Adds, changes and removes keywords with owner and time
- Never sends a keyword over the network

**Required Permissions:** N/A

---

#### 2.2.1.15 PersonalKeywordDao

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-STG-PKWDAO |
| Layer | Data |
| Type | Room DAO |
| Package | app.livedirector.core.keywords |

**Description:** Room access to the table `personal_keywords` (id, owner_id, phrase, phrase_key, severity, created and updated time) with a unique index on (owner_id, phrase_key), where `phrase_key` is the trimmed phrase in lower case. Every query filters by owner_id. The insert counts the rows of the owner, checks the key and writes the row in one transaction. The table has no `dirty` and no `deleted_at` column: its `TableSpec` in `UserTableDao` is `sync = false` (A-SP-57, A-F14-224).

**Responsibilities:**
- Observes the rows of one owner
- Inserts (with the cap and the key check in one transaction), updates and deletes one row
- Counts the rows of one owner inside the insert transaction

**Required Permissions:** N/A

---

#### 2.2.1.16 HapticPlayer

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-HAPTIC |
| Layer | Data |
| Type | Adapter (Vibrator) |
| Package | app.livedirector.core.feedback |

**Description:** Owner of the shared port SP-15 for vibration. It plays one pulse of 100, 200 or 400 ms and tells whether the device has a vibration motor.

**Responsibilities:**
- Plays one pulse of the chosen level
- Reports whether a vibration motor exists
- Does nothing on a device without a motor

**Required Permissions:**

| Permission | Protection level | Purpose |
| --- | --- | --- |
| `android.permission.VIBRATE` | normal (manifest only, no runtime prompt) | Play the preview pulse and the alert pulse |

---

#### 2.2.1.17 AudioCuePlayer

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-CUE |
| Layer | Data |
| Type | Adapter (SoundPool) |
| Package | app.livedirector.core.feedback |

**Description:** Owner of the shared port SP-15 for the Ting sound. It plays the short Ting cue once on the notification audio usage and never on `STREAM_SYSTEM`. `prepare()` builds the `SoundPool`, loads the raw sample and sets the load-complete listener that raises the `loaded` flag; `release()` frees the pool when the process is trimmed (A-F14-210).

**Responsibilities:**
- Plays the Ting cue once
- Uses the notification audio usage, not the system stream
- Loads the cue sample once at app start (`prepare`) and keeps it
- Releases the pool when the process is trimmed (`release`)

**Required Permissions:** N/A

---

#### 2.2.1.18 ExternalLauncher

| Item | Value |
| --- | --- |
| Component ID | CMP-CORE-LAUNCH |
| Layer | Data |
| Type | Adapter (browser, email) |
| Package | app.livedirector.core.launch |

**Description:** Owner of the shared port SP-15 for external apps. It asks the device browser to open a page and opens a new email message in the email app. It loads no web content and sends no message.

**Responsibilities:**
- Opens a page in the browser of the device
- Opens a prefilled email message
- Returns a failure when no app can handle the request

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in AppSettings function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | AppNavHost | CMP-UI-NAV | UI | Hosts the routes S01-S14. For F14 it does exactly five things (A-F14-207; the list is requested as an addition to A-SP-34): (1) collects `AppStartGate.ready()` and keeps the first frame behind the splash screen until it is true; `StartupService.startDestination()` is asked only after the gate is ready, so the first route already uses the stored language and theme; (2) wraps the 12 themed screens in `AppTheme`; (3) starts `LiveWindowController` at app start and stops it when the activity is destroyed; (4) performs the `Navigate` effects of S12 (`plan`, `onboarding?replay=true`); (5) refuses the route `settings` while `isLive` is true. It does not call `AppSettingsStore` or `LiveDisplayStandards`. | LD_AppTheme_UC_001: wrap the themed screens<br>LD_AboutSupport_UC_001: navigate to the quick guide |
| 2 | LiveScreen | CMP-UI-LIVE | UI | S10 Live Mode screen of F10; it wraps its content in `PureBlackTheme` and shows the teleprompter at the stored settings. | LD_DisplaySettings_UC_003: render Live Mode in Pure Black<br>LD_AppTheme_UC_001: keep S10 in Pure Black |
| 3 | RehearsalScreen | CMP-UI-REHEARSE | UI | S14 Rehearsal screen of F10; it wraps its content in `PureBlackTheme` like S10. | LD_AppTheme_UC_001: keep S14 in Pure Black |
| 4 | GuardianPresenter | CMP-UI-ALERTPRES | Presentation | Pane presenter of the F08 Guardian pane; it asks `LiveDisplayStandards.flashSchedule` for the flash timing and puts the schedule in the `AlertUiState` that `AlertOverlay` draws, so that the 3-per-second limit applies without a Composable calling the Domain (A-F14-205). | LD_DisplaySettings_UC_003: limit a flashing effect |
| 5 | OnboardingScreen | CMP-UI-ONB | UI | S01 Onboarding of F01; it replays the 3 explanation steps on request, without the industry choice and without writing any state. | LD_AboutSupport_UC_001: replay the quick guide |
| 6 | AccountSectionSlot | CMP-UI-STG-ACCSLOT | UI | Content of the sections "Tài khoản", "Dữ liệu của tôi" and "Quyền riêng tư", owned by F01; S12 only reserves their place and passes them read-only inputs. | LD_DisplaySettings_UC_005: host the account section |
| 7 | TeleprompterPresenter | CMP-UI-TPRPRES | Presentation | F07 pane presenter of S10; it reads `AppSettingsStore.display()` to draw the teleprompter text at the stored size, color, line spacing and mirror. | LD_DisplaySettings_UC_001: render the text size<br>LD_DisplaySettings_UC_002: mirror the text<br>LD_DisplaySettings_UC_004: render color and spacing |
| 8 | RuleIndexHolder | CMP-LIVE-PRE-IDX | Domain | F04 component that holds the rule index of the open session and reads `PersonalKeywordStore.current()` to merge the personal keywords into the effective rules, after `AppStartGate` is ready. The other readers of the same signature (GuardianEngine and SessionRulesLoader, named in other SADs) are listed in section 2.4 and are not components of this SAD (A-F14-209). | LD_PersonalKeywords_UC_001: provide the list to the next sessions |
| 9 | DirectorClock | CMP-LIVE-CLOCK | Domain | F09 engine; it reads `AppSettingsStore.feedback()` to decide whether a timeline cue plays the Ting sound or a pulse. | LD_AlertFeedback_UC_001: obey the Ting and vibration settings |
| 10 | AlertDispatcher | CMP-LIVE-ALERT | Data | F08 adapter; it reads `AppSettingsStore.feedback()` to decide whether an alert vibrates and at which level. | LD_AlertFeedback_UC_001: obey the vibration setting |
| 11 | NetworkMonitor | CMP-CORE-NET | Data | Tells whether the device is online; S12 checks it before it asks the browser to open a page. | LD_AboutSupport_UC_001: open a page only when online |
| 12 | ClipboardGateway | CMP-CORE-CLIP | Data | Writes the feedback address to the clipboard when the device has no email app. | LD_AboutSupport_UC_002: copy the feedback address |
| 13 | AuthRepository | CMP-CORE-AUTH | Data | Gives the auth state (passed read-only to the account section) and the owner id (guest or user id) that scopes the personal keywords. | LD_DisplaySettings_UC_005: pass the auth state to the account section<br>LD_PersonalKeywords_UC_001: scope the keywords by owner |
| 14 | EntitlementRepository | CMP-BILL-ENT | Data | Gives the plan of the owner; S12 passes it read-only to the account section of F01. | LD_DisplaySettings_UC_005: pass the plan to the account section |
| 15 | AppDispatchers | CMP-CORE-DISP | Core | Gives the Main and IO dispatchers to the ViewModels, the stores and the adapters. | LD_DisplaySettings_UC_001: pick the dispatcher of a write<br>LD_PersonalKeywords_UC_001: pick the dispatcher of a Room write |
| 16 | TimeSource | CMP-CORE-TIME | Core | Gives the current time for the `updated_at` column of a personal keyword. | LD_PersonalKeywords_UC_001: stamp a keyword write |
| 17 | LiveActivityGate | CMP-CORE-ACT | Core | Gives `isLive` (true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK), implemented by `LiveStateHolder` (CMP-CORE-LSH, A-SP-48), which only `LiveEngine` writes through `LiveStateWriter`. F14 injects this interface only and never `LiveEngine`. It decides when the Live window values apply and when writes are rejected. | LD_DisplaySettings_UC_002: apply and restore the Live brightness<br>LD_AppTheme_UC_001: keep a LIVE session running |
| 18 | DataStore | PLT-DATASTORE | Platform | Persists the preference file of the settings; AppSettingsStore reads its `data` Flow and writes with `edit`. | LD_DisplaySettings_UC_001: persist the text size<br>LD_AppTheme_UC_001: persist the theme |
| 19 | Vibrator | PLT-VIB | Platform | Vibrates the device and tells whether a vibration motor exists; HapticPlayer calls it. | LD_AlertFeedback_UC_001: preview a pulse |
| 20 | SoundPool | PLT-SOUND | Platform | Loads and plays the Ting sample and releases its memory; AudioCuePlayer calls `load`, `play` and `release` and receives the load-complete callback. | LD_AlertFeedback_UC_001: preview the Ting sound |
| 21 | CustomTabsIntent | PLT-BROWSER | Platform | Opens a page in the browser of the device; ExternalLauncher calls it. It loads no content inside the app. | LD_AboutSupport_UC_001: open the privacy policy and the terms of use |
| 22 | Context | PLT-EMAIL | Platform | Starts the email app with an `ACTION_SENDTO` `mailto:` intent through `Context.startActivity`; ExternalLauncher calls it. The registry name of this component is "ACTION_SENDTO email intent". | LD_AboutSupport_UC_002: open a prefilled message |
| 23 | SystemTheme | PLT-THEME | Platform | Representative of the system appearance facts. Mapping to real Android APIs (A-F14-212, not yet checked against the official pages): `nightMode` = `Configuration.uiMode` masked with `UI_MODE_NIGHT_MASK`, delivered by `onConfigurationChanged` of the activity (manifest `configChanges`) and removed with the callback; `wallpaperScheme` = `WallpaperManager.getWallpaperColors(FLAG_SYSTEM)` (API 27); `colorChanges` = `WallpaperManager.OnColorsChangedListener` registered with `addOnColorsChangedListener` and removed with `removeOnColorsChangedListener`; `dynamicColorAvailable` = API level 31 or newer. Its rows stay DESIGNED because the class itself does not exist (A-F14-140). | LD_AppTheme_UC_001: follow the system night mode<br>LD_AppTheme_UC_002: derive the wallpaper palette |
| 24 | AppCompatDelegate | PLT-LOCALE | Platform | Applies and remembers the per-app language (Android 13 or newer through the system, older versions through the AppCompat backport). | LD_AppLanguage_UC_001: switch the language |
| 25 | Window | PLT-WINDOW | Platform | The window of the activity; LiveWindowAdapter reads and sets its attributes (screen brightness). | LD_DisplaySettings_UC_002: apply and restore the Live brightness |
| 26 | Activity | PLT-STG-ACT | Platform | The single activity; LiveWindowAdapter sets its requested orientation. The platform names have no slash so that they can be participants (A-F14-143). | LD_DisplaySettings_UC_002: lock the orientation of Live Mode |
| 27 | PackageManager | PLT-STG-PKG | Platform | Gives the package information (version name) of the app. | LD_AboutSupport_UC_001: show the app version |
| 28 | Resources | PLT-STG-RES | Platform | Gives the packaged raw resource that holds the open-source licence list. | LD_AboutSupport_UC_001: show the licences offline |
| 29 | AppStartInitializer | CMP-APP-INIT | Core | Application start task of module `app` (SP-29, owner: coordinator). It waits for `AppSettingsStore.awaitLoaded` and `PersonalKeywordStore.awaitLoaded` (and the three loaded gates of F01 and F13), at most 2 s in all (a design budget, not measured), then makes `AppStartGate` ready; a store that did not finish keeps its defaults and a `TechLogStore` entry is written. It also calls `AudioCuePlayer.prepare` at start and `AudioCuePlayer.release` when the process is trimmed. | LD_AppSettings_INIT: load the settings, the keywords and the Ting sample |
| 30 | AppStartGate | CMP-CORE-ASG | Core | Singleton gate (SP-29): `ready()` is false until `AppStartInitializer` has finished; `await()` returns at once when ready. `AppNavHost` holds the first frame behind the splash screen while it is false; `PersonalKeywordStore.add` waits for it before it stamps the owner id. | LD_AppSettings_INIT: first frame after the stores are loaded<br>LD_PersonalKeywords_UC_001: stamp the owner after the gate |

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | SettingsViewModel | SettingsScreen | Flow Subscription | Expose the state of S12: sections, controls, list and messages | Presentation to UI |
| 2 | SettingsScreen | SettingsViewModel | Presentation Dependency | Receive one user action of S12 as a UiEvent | UI to Presentation |
| 3 | AppearanceViewModel | AppThemeHost | Flow Subscription | Expose the dark flag and the resolved palette of the app | Presentation to UI |
| 4 | AppNavHost | AppThemeHost | Presentation Dependency | Wrap the 12 themed screens in the resolved light or dark palette | UI to UI |
| 5 | LiveScreen | AppThemeHost | Presentation Dependency | Wrap S10 and S14 in the Pure Black tokens, independent of the app theme | UI to UI |
| 6 | RehearsalScreen | AppThemeHost | Presentation Dependency | Wrap S10 and S14 in the Pure Black tokens, independent of the app theme | UI to UI |
| 7 | AppNavHost | LiveWindowController | Presentation Dependency | Start watching the live state and the display settings (app start) | UI to Presentation |
| 8 | SettingsScreen | AppNavHost | Presentation Dependency | Perform the Navigate effect of S12: go to a route of section 5 of the registry | UI to UI |
| 9 | AppNavHost | OnboardingScreen | Presentation Dependency | Show S01 for the route onboarding?replay=true: the 3 explanation steps in order, no industry step, no write (owner F01) | UI to UI |
| 10 | SettingsScreen | AccountSectionSlot | Presentation Dependency | Draw the content of a section owned by F01 inside its slot of S12, from read-only inputs | UI to UI |
| 11 | AppearanceViewModel | LiveDisplayStandards | UseCase Dependency | Provide the Pure Black color tokens, the font family and the touch target size of Live Mode for the AppearanceState | Presentation to Domain |
| 12 | GuardianPresenter | LiveDisplayStandards | UseCase Dependency | Limit a flashing effect to 3 flashes per second and return its timing | Presentation to Domain |
| 13 | TeleprompterPresenter | LiveDisplayStandards | UseCase Dependency | Give the maximum characters per teleprompter line: 32 at 48 sp in landscape, scaled by size; null in portrait | Presentation to Domain |
| 14 | SettingsViewModel | SettingsSectionPlanner | UseCase Dependency | Return the sections of the installed release in the fixed order | Presentation to Domain |
| 15 | SettingsViewModel | PalettePolicy | UseCase Dependency | List the palette choices; the wallpaper choice only when the system offers it | Presentation to Domain |
| 16 | AppearanceViewModel | PalettePolicy | UseCase Dependency | Return the colors to render; fall back to the default palette when a text pair is below 4.5:1 | Presentation to Domain |
| 17 | SettingsViewModel | PersonalKeywordEditor | UseCase Dependency | Validate and store a new keyword; severity null means the default level 2 | Presentation to Domain |
| 18 | SettingsViewModel | AppInfoProvider | Repository Dependency | Give the app version, the Android version and the device model | Presentation to Data |
| 19 | AppearanceAdapter | AppearanceViewModel | Flow Subscription | Publish the system night mode (true = dark) | Data to Presentation |
| 20 | SettingsViewModel | AppearanceAdapter | Repository Dependency | Tell whether the system gives wallpaper colors (Android 12 or newer) | Presentation to Data |
| 21 | AppearanceViewModel | AppearanceAdapter | Repository Dependency | Tell whether the system gives wallpaper colors (Android 12 or newer) | Presentation to Data |
| 22 | LiveWindowController | LiveWindowAdapter | Repository Dependency | Set the requested orientation and the window brightness of Live Mode; keep the previous brightness | Presentation to Data |
| 23 | AppSettingsStore | TeleprompterPresenter | Flow Subscription | Serve the display settings from memory (hot path, no I/O) | Data to Presentation |
| 24 | AppSettingsStore | SettingsViewModel | Flow Subscription | Serve the display settings from memory (hot path, no I/O) | Data to Presentation |
| 25 | AppSettingsStore | LiveWindowController | Flow Subscription | Serve the display settings from memory (hot path, no I/O) | Data to Presentation |
| 26 | AppSettingsStore | AlertDispatcher | Flow Subscription | Serve the vibration and Ting settings from memory | Data to Data |
| 27 | AppSettingsStore | DirectorClock | Flow Subscription | Serve the vibration and Ting settings from memory | Data to Domain |
| 28 | AppSettingsStore | AppearanceViewModel | Flow Subscription | Serve the theme mode and the palette choice from memory | Data to Presentation |
| 29 | SettingsViewModel | AppSettingsStore | Repository Dependency | Write one setting; rejected with LiveLocked while the session is live | Presentation to Data |
| 30 | AppStartInitializer | AppSettingsStore | Repository Dependency | Wait until the stored settings are in memory (at most 2 s) so the first frame uses them | Core to Data |
| 31 | PersonalKeywordStore | SettingsViewModel | Flow Subscription | Serve the keywords of the current owner only; the list never leaves the device | Data to Presentation |
| 32 | PersonalKeywordStore | PersonalKeywordEditor | Flow Subscription | Serve the keywords of the current owner only; the list never leaves the device | Data to Domain |
| 33 | PersonalKeywordStore | RuleIndexHolder | Flow Subscription | Serve the keywords of the current owner only; the list never leaves the device | Data to Domain |
| 34 | PersonalKeywordEditor | PersonalKeywordStore | Repository Dependency | Insert a keyword for the current owner with owner and time stamps | Domain to Data |
| 35 | PersonalKeywordDao | PersonalKeywordStore | Flow Subscription | Observe the rows of one owner, oldest first | Data to Data |
| 36 | PersonalKeywordStore | PersonalKeywordDao | Persistence Dependency | Insert one row | Data to Data |
| 37 | SettingsViewModel | HapticPlayer | Repository Dependency | Play one pulse: LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms | Presentation to Data |
| 38 | AlertDispatcher | HapticPlayer | Repository Dependency | Play one pulse: LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms | Data to Data |
| 39 | DirectorClock | HapticPlayer | Repository Dependency | Play one pulse: LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms | Domain to Data |
| 40 | SettingsViewModel | AudioCuePlayer | Repository Dependency | Play the Ting cue once on the notification usage, never on the system stream | Presentation to Data |
| 41 | DirectorClock | AudioCuePlayer | Repository Dependency | Play the Ting cue once on the notification usage, never on the system stream | Domain to Data |
| 42 | SettingsViewModel | ExternalLauncher | Repository Dependency | Ask the browser of the device to open a page; failure when no browser handles it | Presentation to Data |
| 43 | LiveActivityGate | AppSettingsStore | Flow Subscription | Tell whether the session is live (LIVE, PAUSED_*, FALLBACK) | Core to Data |
| 44 | LiveActivityGate | PersonalKeywordStore | Flow Subscription | Tell whether the session is live (LIVE, PAUSED_*, FALLBACK) | Core to Data |
| 45 | LiveActivityGate | AppearanceViewModel | Flow Subscription | Tell whether the session is live (LIVE, PAUSED_*, FALLBACK) | Core to Presentation |
| 46 | LiveActivityGate | LiveWindowController | Flow Subscription | Tell whether the session is live (LIVE, PAUSED_*, FALLBACK) | Core to Presentation |
| 47 | EntitlementRepository | SettingsViewModel | Flow Subscription | Read the plan of the owner to pass it to the account section | Data to Presentation |
| 48 | AuthRepository | SettingsViewModel | Flow Subscription | Read the sign-in state to pass it to the account section | Data to Presentation |
| 49 | AuthRepository | PersonalKeywordStore | Flow Subscription | Read the current owner id (user id or guest) for the owner column | Data to Data |
| 50 | NetworkMonitor | SettingsViewModel | Flow Subscription | Read the connectivity state before opening a web page | Data to Presentation |
| 51 | SettingsViewModel | ClipboardGateway | Repository Dependency | Copy the feedback address to the clipboard | Presentation to Data |
| 52 | PersonalKeywordStore | TimeSource | UseCase Dependency | Read the current time for the updated_at column | Data to Core |
| 53 | SettingsViewModel | AppDispatchers | UseCase Dependency | Dispatcher of the ViewModel, controller and launcher work | Presentation to Core |
| 54 | AppearanceViewModel | AppDispatchers | UseCase Dependency | Dispatcher of the ViewModel, controller and launcher work | Presentation to Core |
| 55 | LiveWindowController | AppDispatchers | UseCase Dependency | Dispatcher of the ViewModel, controller and launcher work | Presentation to Core |
| 56 | ExternalLauncher | AppDispatchers | UseCase Dependency | Dispatcher of the ViewModel, controller and launcher work | Data to Core |
| 57 | AppSettingsStore | AppDispatchers | UseCase Dependency | Dispatcher of the DataStore, Room and resource work | Data to Core |
| 58 | PersonalKeywordStore | AppDispatchers | UseCase Dependency | Dispatcher of the DataStore, Room and resource work | Data to Core |
| 59 | AppInfoProvider | AppDispatchers | UseCase Dependency | Dispatcher of the DataStore, Room and resource work | Data to Core |
| 60 | DataStore | AppSettingsStore | Flow Subscription | Stream the stored preference file; first emission loads the settings | Platform to Data |
| 61 | AppSettingsStore | DataStore | Platform API Dependency | Write one or more preference keys in one atomic transaction | Data to Platform |
| 62 | HapticPlayer | Vibrator | Platform API Dependency | Vibrate once for the requested duration | Data to Platform |
| 63 | AudioCuePlayer | SoundPool | Platform API Dependency | Load the Ting sample once, play the loaded sample once and release the pool | Data to Platform |
| 64 | ExternalLauncher | CustomTabsIntent | Platform API Dependency | Open a page in the browser; throws ActivityNotFoundException when no browser exists | Data to Platform |
| 65 | ExternalLauncher | Context | Platform API Dependency | Start the email app with an ACTION_SENDTO mailto intent; throws ActivityNotFoundException when none exists | Data to Platform |
| 66 | LiveWindowAdapter | Window | Platform API Dependency | Read the current window attributes (screen brightness) | Data to Platform |
| 67 | LiveWindowAdapter | Activity | Platform API Dependency | Lock or release the orientation of the activity | Data to Platform |
| 68 | AppInfoProvider | PackageManager | Platform API Dependency | Read the version name of the app | Data to Platform |
| 69 | AppInfoProvider | Resources | Platform API Dependency | Open the packaged licence list | Data to Platform |
| 70 | SystemTheme | AppearanceAdapter | Flow Subscription | Stream the night mode of the configuration (uiMode) without recreating the activity | Platform to Data |
| 71 | AppearanceAdapter | SystemTheme | Platform API Dependency | Tell whether the system offers dynamic color (Android 12 or newer) | Data to Platform |
| 72 | AppearanceAdapter | AppCompatDelegate | Platform API Dependency | Apply and persist the per-app language list | Data to Platform |
| 73 | AppStartInitializer | PersonalKeywordStore | Repository Dependency | Wait until the keywords of the current owner are in memory (at most 2 s) | Core to Data |
| 74 | AppStartGate | AppNavHost | Flow Subscription | Publish the ready flag; the NavHost keeps the first frame behind the splash screen while it is false | Core to UI |
| 75 | PersonalKeywordStore | AppStartGate | UseCase Dependency | Wait for the gate before the owner id is stamped on a new keyword | Data to Core |
| 76 | AppStartInitializer | AudioCuePlayer | Repository Dependency | Load the Ting sample at app start and release the pool when the process is trimmed | Core to Data |
| 77 | SoundPool | AudioCuePlayer | Flow Subscription | Callback of the load-complete listener: the sample can be played | Platform to Data |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.ui.settings | `SettingsViewModel.uiState(): StateFlow<SettingsUiState>` | SettingsViewModel | SettingsScreen | Expose the state of S12: sections, controls, list and messages | DESIGNED A-F14-101 |
| 2 | app.livedirector.ui.settings | `SettingsViewModel.onEvent(event: SettingsUiEvent): Unit` | SettingsViewModel | SettingsScreen | Receive one user action of S12 as a UiEvent | DESIGNED A-F14-101 |
| 3 | app.livedirector.ui.settings | `SettingsViewModel.effects(): Flow<SettingsUiEffect>` | SettingsViewModel | SettingsScreen | Stream one-shot effects: snackbar message, navigation, open external | DESIGNED A-F14-101 |
| 4 | app.livedirector.ui.theme | `AppearanceViewModel.appearance(): StateFlow<AppearanceState>` | AppearanceViewModel | AppThemeHost | Expose the dark flag and the resolved palette of the app | DESIGNED A-F14-102 |
| 5 | app.livedirector.ui.theme | `AppThemeHost.AppTheme(content: UiContent): Unit` | AppThemeHost | AppNavHost | Wrap the 12 themed screens in the resolved light or dark palette | DESIGNED A-F14-103 |
| 6 | app.livedirector.ui.theme | `AppThemeHost.PureBlackTheme(content: UiContent): Unit` | AppThemeHost | LiveScreen, RehearsalScreen | Wrap S10 and S14 in the Pure Black tokens, independent of the app theme | DESIGNED A-F14-103 |
| 7 | app.livedirector.ui.settings.window | `LiveWindowController.start(): Unit` | LiveWindowController | AppNavHost | Start watching the live state and the display settings (app start) | DESIGNED A-F14-104 |
| 8 | app.livedirector.ui.settings.window | `LiveWindowController.stop(): Unit` | LiveWindowController | AppNavHost | Stop watching and restore the window (activity destroyed) | DESIGNED A-F14-104 |
| 9 | app.livedirector.ui.nav | `AppNavHost.navigate(route: String, sessionId: String?): Unit` | AppNavHost | SettingsScreen | Perform the Navigate effect of S12: go to a route of section 5 of the registry (`onboarding?replay=true`, `plan` for the row "Gói của tôi", A-SP-53) | DESIGNED A-F14-117 |
| 10 | app.livedirector.ui.onboarding | `OnboardingScreen.Content(replay: Boolean): Unit` | OnboardingScreen | AppNavHost | Show S01 for the route onboarding?replay=true: the 3 explanation steps in order, no industry step, no write (owner F01) | DESIGNED A-SP-42 |
| 11 | app.livedirector.ui.settings | `AccountSectionSlot.Content(section: SectionId, input: AccountSectionInput): Unit` | AccountSectionSlot | SettingsScreen | Draw the content of a section owned by F01 inside its slot of S12, from read-only inputs | DESIGNED A-F14-118 |
| 12 | app.livedirector.ui.settings.domain | `LiveDisplayStandards.tokens(): LiveTokens` | LiveDisplayStandards | AppearanceViewModel | Provide the Pure Black color tokens, the font family and the touch target size of Live Mode; AppThemeHost reads them from `AppearanceState.liveTokens` | DESIGNED A-F14-106 |
| 13 | app.livedirector.ui.settings.domain | `LiveDisplayStandards.flashSchedule(requestedPerSecond: Int, durationMs: Long): FlashSchedule` | LiveDisplayStandards | GuardianPresenter | Limit a flashing effect to 3 flashes per second and return its timing (period in microseconds, rounded up, A-F14-215) | DESIGNED A-F14-106 |
| 14 | app.livedirector.ui.settings.domain | `LiveDisplayStandards.maxLineChars(fontSizeSp: Int, landscape: Boolean): Int?` | LiveDisplayStandards | TeleprompterPresenter | Give the maximum characters per teleprompter line: 32 at 48 sp in landscape, scaled by size; null in portrait | DESIGNED A-F14-106 |
| 15 | app.livedirector.ui.settings.domain | `SettingsSectionPlanner.sections(release: ReleaseTier): List<SettingsSection>` | SettingsSectionPlanner | SettingsViewModel | Return the sections of the installed release in the fixed order | DESIGNED A-F14-107 |
| 16 | app.livedirector.ui.settings.domain | `PalettePolicy.catalog(dynamicAvailable: Boolean): List<PaletteChoice>` | PalettePolicy | SettingsViewModel | List the palette choices; the wallpaper choice only when the system offers it | DESIGNED A-F14-108 |
| 17 | app.livedirector.ui.settings.domain | `PalettePolicy.resolve(paletteId: String, dark: Boolean, wallpaper: PaletteColors?): PaletteResolution` | PalettePolicy | SettingsViewModel, AppearanceViewModel | Return the colors to render; fall back to the default palette when a text pair is below 4.5:1 | DESIGNED A-F14-108 |
| 18 | app.livedirector.ui.settings.domain | `suspend PersonalKeywordEditor.add(phrase: String, severity: Int?): Result<PersonalKeyword>` | PersonalKeywordEditor | SettingsViewModel | Validate and store a new keyword; severity null means the default level 2 | DESIGNED A-F14-109 |
| 19 | app.livedirector.ui.settings.domain | `suspend PersonalKeywordEditor.edit(id: String, phrase: String, severity: Int): Result<PersonalKeyword>` | PersonalKeywordEditor | SettingsViewModel | Validate and replace the phrase and the level of a stored keyword | DESIGNED A-F14-109 |
| 20 | app.livedirector.ui.settings.domain | `suspend PersonalKeywordEditor.delete(id: String): Result<Unit>` | PersonalKeywordEditor | SettingsViewModel | Delete a stored keyword of the current owner without confirmation | DESIGNED A-F14-109 |
| 21 | app.livedirector.ui.settings.platform | `suspend AppInfoProvider.appInfo(): AppInfo` | AppInfoProvider | SettingsViewModel | Give the app version, the Android version and the device model; main-safe, the first call reads on the IO dispatcher and caches (A-F14-220) | DESIGNED A-F14-110 |
| 22 | app.livedirector.ui.settings.platform | `AppInfoProvider.links(): AppLinks` | AppInfoProvider | SettingsViewModel | Give PRIVACY_POLICY_URL, TERMS_URL and FEEDBACK_EMAIL from the build configuration | DESIGNED A-F14-110 |
| 23 | app.livedirector.ui.settings.platform | `suspend AppInfoProvider.licences(): List<LicenceEntry>` | AppInfoProvider | SettingsViewModel | Load the open-source licence list packaged in the app, offline | DESIGNED A-F14-110 |
| 24 | app.livedirector.ui.settings.platform | `AppearanceAdapter.nightMode(): StateFlow<Boolean>` | AppearanceAdapter | AppearanceViewModel | Publish the system night mode (true = dark) | DESIGNED A-F14-111 |
| 25 | app.livedirector.ui.settings.platform | `AppearanceAdapter.dynamicColorAvailable(): Boolean` | AppearanceAdapter | SettingsViewModel, AppearanceViewModel | Tell whether the system gives wallpaper colors (Android 12 or newer) | DESIGNED A-F14-111 |
| 26 | app.livedirector.ui.settings.platform | `AppearanceAdapter.wallpaperPalette(dark: Boolean): PaletteColors?` | AppearanceAdapter | SettingsViewModel, AppearanceViewModel | Derive the palette colors from the wallpaper for the light or dark theme; null below Android 12 | DESIGNED A-F14-111 |
| 27 | app.livedirector.ui.settings.platform | `AppearanceAdapter.wallpaperChanges(): Flow<Unit>` | AppearanceAdapter | AppearanceViewModel | Emit when the user changes the wallpaper colors of the device; collected from app start (INIT) and held while the session is live (A-F14-218) | DESIGNED A-F14-111 |
| 28 | app.livedirector.ui.settings.platform | `AppearanceAdapter.applyLocale(tag: String): Result<Unit>` | AppearanceAdapter | AppearanceViewModel | Apply the per-app language tag (vi or en) to the app | DESIGNED A-F14-111 |
| 29 | app.livedirector.ui.settings.platform | `LiveWindowAdapter.apply(spec: LiveWindowSpec): Unit` | LiveWindowAdapter | LiveWindowController | Set the requested orientation and the window brightness of Live Mode; keep the previous brightness | DESIGNED A-F14-105 |
| 30 | app.livedirector.ui.settings.platform | `LiveWindowAdapter.restore(): Unit` | LiveWindowAdapter | LiveWindowController | Give back the orientation (unspecified) and the window brightness saved by apply | DESIGNED A-F14-105 |
| 31 | app.livedirector.core.settings | `AppSettingsStore.display(): StateFlow<DisplaySettings>` | AppSettingsStore | TeleprompterPresenter, SettingsViewModel, LiveWindowController | Serve the display settings from memory (hot path, no I/O) | DESIGNED A-SP-15 |
| 32 | app.livedirector.core.settings | `AppSettingsStore.feedback(): StateFlow<FeedbackSettings>` | AppSettingsStore | AlertDispatcher, DirectorClock, SettingsViewModel | Serve the vibration and Ting settings from memory | DESIGNED A-SP-15 |
| 33 | app.livedirector.core.settings | `AppSettingsStore.theme(): StateFlow<ThemeSettings>` | AppSettingsStore | AppearanceViewModel, SettingsViewModel | Serve the theme mode and the palette choice from memory | DESIGNED A-SP-15 |
| 34 | app.livedirector.core.settings | `AppSettingsStore.locale(): StateFlow<LocaleSetting>` | AppSettingsStore | AppearanceViewModel, SettingsViewModel | Serve the app language from memory | DESIGNED A-SP-15 |
| 35 | app.livedirector.core.settings | `suspend AppSettingsStore.update(change: SettingsChange): Result<Unit>` | AppSettingsStore | SettingsViewModel | Write one setting; rejected with LiveLocked while the session is live | DESIGNED A-SP-15 |
| 36 | app.livedirector.core.settings | `suspend AppSettingsStore.awaitLoaded(): Unit` | AppSettingsStore | AppStartInitializer | Wait until the stored settings are in memory; always completes: a read error or a corrupt file gives the defaults (A-F14-203); called by `AppStartInitializer`, not by a Composable (A-F14-202) | DESIGNED A-F14-112 |
| 37 | app.livedirector.core.keywords | `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` | PersonalKeywordStore | SettingsViewModel, PersonalKeywordEditor, RuleIndexHolder | Serve the keywords of the current owner only; the list never leaves the device | DESIGNED A-SP-15 |
| 38 | app.livedirector.core.keywords | `suspend PersonalKeywordStore.add(phrase: String, severity: Int): Result<PersonalKeyword>` | PersonalKeywordStore | PersonalKeywordEditor | Insert a keyword for the current owner with owner and time stamps | DESIGNED A-F14-113 |
| 39 | app.livedirector.core.keywords | `suspend PersonalKeywordStore.update(id: String, phrase: String, severity: Int): Result<PersonalKeyword>` | PersonalKeywordStore | PersonalKeywordEditor | Replace the phrase and the level of a keyword of the current owner | DESIGNED A-F14-113 |
| 40 | app.livedirector.core.keywords | `suspend PersonalKeywordStore.remove(id: String): Result<Unit>` | PersonalKeywordStore | PersonalKeywordEditor | Remove a keyword of the current owner | DESIGNED A-F14-113 |
| 41 | app.livedirector.core.keywords | `PersonalKeywordDao.observe(ownerId: String): Flow<List<PersonalKeywordEntity>>` | PersonalKeywordDao | PersonalKeywordStore | Observe the rows of one owner, oldest first | DESIGNED A-F14-114 |
| 42 | app.livedirector.core.keywords | `suspend PersonalKeywordDao.insert(entity: PersonalKeywordEntity, cap: Int): InsertOutcome` | PersonalKeywordDao | PersonalKeywordStore | Insert one row in one Room transaction: DUPLICATE when the key (owner, lower-cased phrase) exists, CAP_REACHED when the owner already holds `cap` rows, else INSERTED (A-F14-208) | DESIGNED A-F14-114 |
| 43 | app.livedirector.core.keywords | `suspend PersonalKeywordDao.update(entity: PersonalKeywordEntity): Int` | PersonalKeywordDao | PersonalKeywordStore | Update one row of an owner; returns the number of rows changed; a key already taken by another row raises the unique-index error that the store maps to Duplicate; no cap applies (A-F14-208, A-F14-219) | DESIGNED A-F14-114 |
| 44 | app.livedirector.core.keywords | `suspend PersonalKeywordDao.delete(ownerId: String, id: String): Int` | PersonalKeywordDao | PersonalKeywordStore | Delete one row of an owner; returns the number of rows deleted | DESIGNED A-F14-114 |
| 45 | app.livedirector.core.feedback | `HapticPlayer.pulse(level: HapticLevel): Unit` | HapticPlayer | SettingsViewModel, AlertDispatcher, DirectorClock | Play one pulse: LIGHT 100 ms, MEDIUM 200 ms, STRONG 400 ms | DESIGNED A-SP-15 |
| 46 | app.livedirector.core.feedback | `HapticPlayer.isAvailable(): Boolean` | HapticPlayer | SettingsViewModel | Tell whether the device has a vibration motor | DESIGNED A-SP-15 |
| 47 | app.livedirector.core.feedback | `AudioCuePlayer.playTing(): Unit` | AudioCuePlayer | SettingsViewModel, DirectorClock | Play the Ting cue once on the notification usage, never on the system stream | DESIGNED A-SP-15 |
| 48 | app.livedirector.core.launch | `ExternalLauncher.openUrl(url: String): Result<Unit>` | ExternalLauncher | SettingsViewModel | Ask the browser of the device to open a page; failure when no browser handles it | DESIGNED A-SP-15 |
| 49 | app.livedirector.core.launch | `ExternalLauncher.composeEmail(to: String, subject: String, body: String): Result<Unit>` | ExternalLauncher | SettingsViewModel | Open a new email message with prefilled address, subject and body; failure when no email app | DESIGNED A-SP-15 |
| 50 | app.livedirector.core.gate | `LiveActivityGate.isLive(): StateFlow<Boolean>` | LiveActivityGate | AppSettingsStore, PersonalKeywordStore, AppearanceViewModel, LiveWindowController | Tell whether the session is live (LIVE, PAUSED_*, FALLBACK); the implementation is `LiveStateHolder`, so the graph has no cycle (A-SP-48, A-F14-201) | DESIGNED A-SP-02 |
| 51 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | SettingsViewModel | Read the plan of the owner to pass it to the account section | DESIGNED A-SP-13 |
| 52 | app.livedirector.core.auth | `AuthRepository.authState(): StateFlow<AuthState>` | AuthRepository | SettingsViewModel | Read the sign-in state to pass it to the account section | DESIGNED A-SP-14 |
| 53 | app.livedirector.core.auth | `AuthRepository.ownerId(): StateFlow<String>` | AuthRepository | PersonalKeywordStore | Read the current owner id (user id or guest) for the owner column | DESIGNED A-SP-14 |
| 54 | app.livedirector.core.net | `NetworkMonitor.isOnline(): StateFlow<Boolean>` | NetworkMonitor | SettingsViewModel | Read the connectivity state before opening a web page | DESIGNED A-SP-18 |
| 55 | app.livedirector.core.clip | `ClipboardGateway.writeText(label: String, text: String): Unit` | ClipboardGateway | SettingsViewModel | Copy the feedback address to the clipboard | DESIGNED A-SP-18 |
| 56 | app.livedirector.core.time | `TimeSource.nowMs(): Long` | TimeSource | PersonalKeywordStore | Read the current time for the updated_at column | DESIGNED A-SP-18 |
| 57 | app.livedirector.core.dispatch | `AppDispatchers.main(): CoroutineDispatcher` | AppDispatchers | SettingsViewModel, AppearanceViewModel, LiveWindowController, ExternalLauncher | Dispatcher of the ViewModel, controller and launcher work | DESIGNED A-SP-18 |
| 58 | app.livedirector.core.dispatch | `AppDispatchers.io(): CoroutineDispatcher` | AppDispatchers | SettingsViewModel, AppSettingsStore, PersonalKeywordStore, AppInfoProvider, ExternalLauncher | Dispatcher of the DataStore, Room and resource work | DESIGNED A-SP-18 |
| 59 | androidx.datastore.core | `DataStore.data(): Flow<Preferences>` | DataStore | AppSettingsStore | Stream the stored preference file; first emission loads the settings | ANDROID |
| 60 | androidx.datastore.preferences.core | `suspend DataStore.edit(transform: PrefsEdit): Preferences` | DataStore | AppSettingsStore | Write one or more preference keys in one atomic transaction | ANDROID |
| 61 | android.os | `Vibrator.vibrate(vibrationEffect: VibrationEffect): Unit` | Vibrator | HapticPlayer | Vibrate once for the requested duration | ANDROID |
| 62 | android.os | `Vibrator.hasVibrator(): Boolean` | Vibrator | HapticPlayer | Tell whether the device has a vibration motor | ANDROID |
| 63 | android.media | `SoundPool.play(soundID: Int, leftVolume: Float, rightVolume: Float, priority: Int, loop: Int, rate: Float): Int` | SoundPool | AudioCuePlayer | Play the loaded Ting sample once | ANDROID |
| 64 | androidx.browser.customtabs | `CustomTabsIntent.launchUrl(context: Context, url: Uri): Unit` | CustomTabsIntent | ExternalLauncher | Open a page in the browser; throws ActivityNotFoundException when no browser exists | ANDROID |
| 65 | android.content | `Context.startActivity(intent: Intent): Unit` | Context | ExternalLauncher | Start the email app with an ACTION_SENDTO mailto intent; throws ActivityNotFoundException when none exists | ANDROID |
| 66 | android.view | `Window.getAttributes(): WindowManager.LayoutParams` | Window | LiveWindowAdapter | Read the current window attributes (screen brightness) | ANDROID |
| 67 | android.view | `Window.setAttributes(params: WindowManager.LayoutParams): Unit` | Window | LiveWindowAdapter | Set the window brightness (screenBrightness) for this window only | ANDROID |
| 68 | android.app | `Activity.setRequestedOrientation(requestedOrientation: Int): Unit` | Activity | LiveWindowAdapter | Lock or release the orientation of the activity | ANDROID |
| 69 | android.content.pm | `PackageManager.getPackageInfo(packageName: String, flags: Int): PackageInfo` | PackageManager | AppInfoProvider | Read the version name of the app; from API 33 the provider calls the overload `getPackageInfo(String, PackageManager.PackageInfoFlags)` with `PackageInfoFlags.of(0)`, below API 33 this one (deprecated from API 33, A-F14-217) | ANDROID |
| 70 | android.content.res | `Resources.openRawResource(id: Int): InputStream` | Resources | AppInfoProvider | Open the packaged licence list | ANDROID |
| 71 | android.content.res | `SystemTheme.nightMode(): Flow<Boolean>` | SystemTheme | AppearanceAdapter | Stream the night mode read from `Configuration.uiMode`; the activity handles `uiMode` and the other configuration changes itself, so it is not recreated (A-F14-211, A-F14-212) | DESIGNED A-F14-115 |
| 72 | android.content.res | `SystemTheme.dynamicColorAvailable(): Boolean` | SystemTheme | AppearanceAdapter | Tell whether the system offers dynamic color (Android 12 or newer) | DESIGNED A-F14-115 |
| 73 | android.content.res | `SystemTheme.wallpaperScheme(dark: Boolean): PaletteColors?` | SystemTheme | AppearanceAdapter | Read the colors derived from `WallpaperManager.getWallpaperColors` (API 27) for light or dark; null below Android 12 (A-F14-212) | DESIGNED A-F14-115 |
| 74 | android.content.res | `SystemTheme.colorChanges(): Flow<Unit>` | SystemTheme | AppearanceAdapter | Stream a signal when the wallpaper colors change (`WallpaperManager.OnColorsChangedListener`, removed when the collector ends, A-F14-212) | DESIGNED A-F14-115 |
| 75 | androidx.appcompat.app | `AppCompatDelegate.setApplicationLocales(locales: LocaleListCompat): Unit` | AppCompatDelegate | AppearanceAdapter | Apply and persist the per-app language list; the main activity is an `AppCompatActivity` and the manifest declares the locale storage service for API 28 to 32 (A-F14-211) | DESIGNED A-F14-116 |
| 76 | app.livedirector.core.keywords | `suspend PersonalKeywordStore.awaitLoaded(): Unit` | PersonalKeywordStore | AppStartInitializer | Wait for the first emission of the rows of the current owner; always completes | DESIGNED A-SP-51 |
| 77 | app.livedirector.core.start | `AppStartGate.ready(): StateFlow<Boolean>` | AppStartGate | AppNavHost | False until the start task has finished (stores loaded or 2 s over); the NavHost keeps the first frame behind the splash screen while it is false | DESIGNED A-SP-51 |
| 78 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | PersonalKeywordStore | Return at once when the gate is ready; the store calls it before it stamps the owner id on a new keyword | DESIGNED A-SP-51 |
| 79 | app.livedirector.core.feedback | `suspend AudioCuePlayer.prepare(): Unit` | AudioCuePlayer | AppStartInitializer | Build the `SoundPool`, load the Ting sample and set the load-complete listener, off the Main thread; idempotent | DESIGNED A-F14-210 |
| 80 | app.livedirector.core.feedback | `AudioCuePlayer.release(): Unit` | AudioCuePlayer | AppStartInitializer | Release the `SoundPool` when the process is trimmed; a later `playTing` is skipped until `prepare` runs again | DESIGNED A-F14-210 |
| 81 | android.media | `SoundPool.load(context: Context, resId: Int, priority: Int): Int` | SoundPool | AudioCuePlayer | Load the raw Ting sample and return its sound id | ANDROID |
| 82 | android.media | `SoundPool.setOnLoadCompleteListener(listener: SoundPool.OnLoadCompleteListener): Unit` | SoundPool | AudioCuePlayer | Report that the sample is loaded so that the `loaded` flag becomes true | ANDROID |
| 83 | android.media | `SoundPool.release(): Unit` | SoundPool | AudioCuePlayer | Release the memory of the pool | ANDROID |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| DisplaySettings (SP-15, owner F14) | fontSizeSp: Int? (24..64 step 4; null = the user has not chosen a size, which is the default: the text is then drawn at `DEFAULT_TEXT_SIZE_PORTRAIT_SP` = 40 sp in portrait and `DEFAULT_TEXT_SIZE_LANDSCAPE_SP` = 48 sp in landscape, two constants of this type; a chosen size applies to both orientations, PROP-03/U1, A-F14-229), orientation: Orientation (default AUTO), mirror: Boolean (default false), liveBrightness: Float? (0.1..1.0 step 0.1, default 0.5; null = keep the window brightness, never emitted by the store), teleprompterTextColor: Int? (ARGB; null = default `#FFFFFF`), lineSpacing: Float (1.0, 1.3, 1.6; default 1.3), volumeKeysControl: Boolean (default true; no S12 control in this SRS, A-F14-141, Q-spec-F14-25) | AppSettingsStore.display, TeleprompterPresenter, LiveWindowController, SettingsViewModel |
| Orientation | enum LANDSCAPE, PORTRAIT, AUTO | DisplaySettings, SettingsChange |
| FeedbackSettings (SP-15, owner F14) | vibrateOn: Boolean (default true), vibrateLevel: HapticLevel (default MEDIUM), tingOn: Boolean (default true) | AppSettingsStore.feedback, AlertDispatcher, DirectorClock, SettingsViewModel |
| HapticLevel (SP-15) | enum LIGHT (100 ms, label "Nhẹ"), MEDIUM (200 ms, "Vừa"), STRONG (400 ms, "Mạnh") | FeedbackSettings, HapticPlayer.pulse |
| ThemeSettings (SP-15, owner F14) | mode: ThemeMode (default SYSTEM), paletteId: String (`default`, `blue`, `green`, `orange`, `purple`, `wallpaper`; default `default`), dynamicColor: Boolean (true exactly when paletteId = `wallpaper`) | AppSettingsStore.theme, AppearanceViewModel, SettingsViewModel |
| ThemeMode | enum SYSTEM (label "Theo hệ thống"), LIGHT ("Sáng"), DARK ("Tối") | ThemeSettings |
| LocaleSetting (SP-15, owner F14) | tag: String (`vi` default, or `en`) | AppSettingsStore.locale, AppearanceViewModel, SettingsViewModel |
| SettingsChange (SP-15, owner F14) | sealed, one subclass per setting: TextSize(sp: Int), SetOrientation(value: Orientation), Mirror(on: Boolean), LiveBrightness(fraction: Float), TeleprompterColor(argb: Int), LineSpacing(value: Float), Theme(mode: ThemeMode), Palette(paletteId: String), VibrateOn(on: Boolean), VibrateLevel(level: HapticLevel), TingOn(on: Boolean), Locale(tag: String) | AppSettingsStore.update, SettingsViewModel |
| SettingsError | sealed: LiveLocked, StorageFailed(cause: String), InvalidValue(key: String), NoHandler, NoNetwork | Result.failure of AppSettingsStore.update (LiveLocked, StorageFailed, InvalidValue: a value outside the table of keys below is refused and nothing is written, A-F14-214) and ExternalLauncher (NoHandler); NoNetwork is raised by SettingsViewModel before it launches |
| DefaultSettings (constants, owner F14) | fontSizeSp null (not chosen: 40 sp in portrait, 48 sp in landscape), orientation AUTO, mirror false, liveBrightness 0.5, teleprompterTextColor null (= `#FFFFFF`), lineSpacing 1.3, theme mode SYSTEM, paletteId `default`, vibrateOn true, vibrateLevel MEDIUM, tingOn true, locale `vi` (the column "Default" of the table of keys) | AppSettingsStore (absent key means default), AppSettingsStore.update (domain check), LocalDataManager of F01 (restore applies a setting only while the current value equals these defaults, A-F14-214) |
| PrefsEdit | typealias: suspend (MutablePreferences) -> Unit | DataStore.edit |
| PersonalKeyword (SP-15, owner F14) | id: String, phrase: String, severity: Int? (always 1..3 when stored), ownerId: String | PersonalKeywordStore.current, PersonalKeywordEditor, RuleIndexHolder |
| PersonalKeywordEntity | id: String (UUID), ownerId: String (column `owner_id`), phrase: String (as typed, trimmed), phraseKey: String (trimmed phrase in lower case; unique index on (`owner_id`, `phrase_key`), A-F14-208), severity: Int (1..3), createdAtMs: Long, updatedAtMs: Long (column `updated_at_ms`). No `dirty` and no `deleted_at`: the table is never synchronised, so the `TableSpec` of `UserTableDao` is `("personal_keywords", ownerCol = "owner_id", updatedCol = "updated_at_ms", deletedCol = none, dirtyCol = none, sync = false)`; `countDirty` skips it; delete by owner, export, backup and the change of owner are done only by `UserTableDao` (A-SP-57, A-F14-224) | PersonalKeywordDao |
| InsertOutcome | enum INSERTED, DUPLICATE, CAP_REACHED | PersonalKeywordDao.insert, PersonalKeywordStore.add (maps DUPLICATE to KeywordError.Duplicate and CAP_REACHED to KeywordError.CapReached) |
| KeywordError | sealed: Empty, TooLong(max: Int = 50), Duplicate, CapReached(max: Int = 100), NotFound, LiveLocked, StorageFailed(cause: String) | Result.failure of PersonalKeywordEditor and PersonalKeywordStore |
| ReleaseTier | enum MVP, P2; the selector `ReleaseTier.current` is a Kotlin constant in module `app` (A-SP-42, A-F14-130, A-F14-155) | SettingsSectionPlanner.sections |
| SettingsSection | id: SectionId, title: String, owner: SectionOwner (F14 or F01), hosted: Boolean (true when the content is a slot of F01) | SettingsSectionPlanner.sections, SettingsUiState |
| SectionId | enum ACCOUNT, APPEARANCE, ALERT_FEEDBACK, LANGUAGE, PERSONAL_KEYWORDS, MY_DATA, PRIVACY, ABOUT (the fixed order of the SRS table of section 2.2) | SettingsSection |
| PaletteChoice | id: String, label: String ("Mặc định", "Xanh dương", "Xanh lá", "Cam", "Tím", "Màu theo hình nền") | PalettePolicy.catalog, SettingsUiState |
| PaletteColors | surface: Int, onSurface: Int, primary: Int, onPrimary: Int (ARGB; the severity colors of FR-PRE-002 are fixed tokens outside every palette) | PalettePolicy.resolve, AppearanceAdapter.wallpaperPalette, SystemTheme.wallpaperScheme, AppearanceState |
| PaletteResolution | colors: PaletteColors, appliedId: String, fellBack: Boolean (true when a text pair was below 4.5:1 and `default` was used) | PalettePolicy.resolve |
| AppearanceState | dark: Boolean, paletteId: String, palette: PaletteColors, fellBack: Boolean, liveTokens: LiveTokens (from `LiveDisplayStandards.tokens`, A-F14-205) | AppearanceViewModel.appearance, AppThemeHost |
| LiveTokens | bg: Int (`#000000`), text: Int (`#FFFFFF`), accent: Int (`#FBBF24`), info: Int (`#60A5FA`), read: Int (`#9CA3AF`), dangerText: Int (`#FF6B6B`), dangerFill: Int (`#DC2626`, borders, stripes and fills without text only), fontFamily: String (bold sans-serif with Vietnamese diacritics, for example Be Vietnam Pro), minTouchDp: Int (64) | LiveDisplayStandards.tokens, AppearanceViewModel, AppThemeHost (through AppearanceState) |
| FlashSchedule | flashesPerSecond: Int (min of the request and 3; whole rates only, the SRS limit is a whole 3), periodMicros: Long (1000000 divided by flashesPerSecond, rounded UP: 333334 for 3, so that 3 periods last more than 1 second and no half-open 1-second window holds 4 flashes), count: Int (floor of flashesPerSecond x durationMs / 1000: 9 for 3 per second over 3000 ms; the k-th flash starts at k x periodMicros, so the last of 9 starts at 2666672 microseconds, inside the 3 seconds). A flash is one light-dark cycle that starts at its onset (A-F14-215) | LiveDisplayStandards.flashSchedule, GuardianPresenter (puts it in AlertUiState for AlertOverlay) |
| LiveWindowSpec | orientation: OrientationLock, brightness: Float? (null = keep the window value) | LiveWindowAdapter.apply, LiveWindowController |
| OrientationLock (mapping A-F14-125) | enum SENSOR_LANDSCAPE (`SCREEN_ORIENTATION_SENSOR_LANDSCAPE`), SENSOR_PORTRAIT (`SCREEN_ORIENTATION_SENSOR_PORTRAIT`), USER (`SCREEN_ORIENTATION_USER`, follows the device rotation and the system rotation lock), UNSPECIFIED (`SCREEN_ORIENTATION_UNSPECIFIED`, release) | LiveWindowSpec, LiveWindowAdapter |
| AppInfo | appVersion: String, androidVersion: String, deviceModel: String | AppInfoProvider.appInfo, SettingsUiState |
| AppLinks | privacyPolicyUrl: String (`PRIVACY_POLICY_URL`), termsUrl: String (`TERMS_URL`), feedbackEmail: String (`FEEDBACK_EMAIL`); values come from the build configuration, supplied by the owner before release | AppInfoProvider.links |
| LicenceEntry | component: String, licence: String | AppInfoProvider.licences, SettingsUiState |
| AccountSectionInput | authState: AuthState, entitlement: Entitlement (read-only inputs for the F01 slot, A-F14-142) | SettingsUiState, AccountSectionSlot |
| UiContent | typealias: @Composable () -> Unit | AppThemeHost.AppTheme, AppThemeHost.PureBlackTheme |
| Live display contract (owner F14, A-SP-37, A-F14-156, A-F14-209) | `LiveDisplayStandards.tokens/flashSchedule/maxLineChars` (rows 12 to 14), `AppThemeHost.PureBlackTheme` (row 6), `AppSettingsStore.awaitLoaded` (row 36) and `PersonalKeywordStore.add/update/remove` (rows 38 to 40) are documented in `shared_ports.md` section 4; the signatures of this section are the reference for F07 (`maxLineChars`), F08 (`flashSchedule`, called by `GuardianPresenter`), F10 and the owner of S14 (`PureBlackTheme`); those SADs do not name these calls yet (see the coordination list in the FIX_LOG) | LiveDisplayStandards, AppThemeHost, AppSettingsStore, PersonalKeywordStore |
| SettingsUiState | sections: List<SettingsSection>, planRow: PlanRow (label "Gói của tôi", the plan label read from `account.entitlement`; drawn below the account section, A-F14-206), display: DisplaySettings (while `fontSizeSp` is null, `SettingsScreen` shows the default of the current orientation, both steps are enabled, and a step sends `SetTextSize` with that default plus or minus 4, PROP-03/U1), canDecreaseTextSize: Boolean (A-F14-148), canIncreaseTextSize: Boolean, theme: ThemeSettings, paletteChoices: List<PaletteChoice>, feedback: FeedbackSettings, vibrationAvailable: Boolean, locale: LocaleSetting, keywords: List<PersonalKeyword>, keywordForm: KeywordFormState?, about: AboutState, account: AccountSectionInput | SettingsViewModel.uiState |
| KeywordFormState | editingId: String? (null = add), phrase: String, severity: Int? (null = not chosen, default level 2), error: String? (messageKey) | SettingsUiState |
| AboutState | appVersion: String, entries: List<String> (the 5 entries in order), licences: List<LicenceEntry>? (null until the entry is opened) | SettingsUiState |
| SettingsUiEvent | sealed: OpenSection(id: SectionId), SetTextSize(sp: Int), StepTextSize(delta: Int), SetOrientation(value: Orientation), SetMirror(on: Boolean), SetLiveBrightness(fraction: Float), SetTextColor(argb: Int), SetLineSpacing(value: Float), SetTheme(mode: ThemeMode), SetPalette(paletteId: String), SetVibration(on: Boolean), SetVibrationLevel(level: HapticLevel), SetTing(on: Boolean), SetLanguage(tag: String), OpenAddKeyword, OpenEditKeyword(id: String), SaveKeyword(phrase: String, severity: Int?), DeleteKeyword(id: String), DismissKeywordForm, OpenPrivacyPolicy, OpenTerms, OpenLicences, ReplayQuickGuide, SendFeedback, OpenPlan | SettingsViewModel.onEvent |
| SettingsUiEffect | sealed: ShowSnackbar(messageKey: String), Navigate(route: String, sessionId: String?) (common effects of `shared_ports.md` section 3; S12 emits `Navigate("onboarding?replay=true", null)` and `Navigate("plan", null)`) | SettingsViewModel.effects |
| Shared types used | AuthState, Entitlement (SP-13, SP-14), CoroutineDispatcher: defined in `shared_ports.md` section 2 (owners F01, F13) and Kotlin coroutines | The rows of the consumed ports in section 2.4 |

Stored preference keys of the DataStore file `app_settings` (A-F14-123: a key that is absent means the default; the store never writes a default by itself):

| Key | Type | Default | Allowed values |
| --- | --- | --- | --- |
| font_size_sp | Int | no key (not chosen: 40 sp portrait, 48 sp landscape) | 24, 28, ..., 64 |
| orientation | String | AUTO | LANDSCAPE, PORTRAIT, AUTO |
| mirror | Boolean | false | true, false |
| live_brightness | Float | 0.5 | 0.1, 0.2, ..., 1.0 |
| text_color | Int | (absent = `#FFFFFF`) | `#FFFFFF`, `#FFF59D`, `#A5D6A7` |
| line_spacing | Float | 1.3 | 1.0, 1.3, 1.6 |
| theme_mode | String | SYSTEM | SYSTEM, LIGHT, DARK |
| palette_id | String | default | default, blue, green, orange, purple, wallpaper |
| vibrate_on | Boolean | true | true, false |
| vibrate_level | String | MEDIUM | LIGHT, MEDIUM, STRONG |
| ting_on | Boolean | true | true, false |
| locale_tag | String | vi | vi, en |

Palette catalog and contrast check (A-F14-132; WCAG relative luminance, threshold 4.5:1 for regular text; the severity colors of FR-PRE-002 stay outside the palettes: white `#FFFFFF` on `#DC2626` 4.83:1, black `#000000` on `#FBBF24` 12.58:1). The palette `wallpaper` has no fixed colors: they are derived on the device and checked by `PalettePolicy.resolve` before use.

| Palette id | Label | Mode | Text pairs (foreground on background = ratio) | Lowest ratio |
| --- | --- | --- | --- | --- |
| default | Mặc định | light | onSurface/surface #1F2937 on #FFFFFF = 14.68:1, onPrimary/primary #FFFFFF on #1D4ED8 = 6.70:1, primary/surface #1D4ED8 on #FFFFFF = 6.70:1 | 6.70:1 |
| default | Mặc định | dark | onSurface/surface #F3F4F6 on #111827 = 16.12:1, onPrimary/primary #0B1B3A on #93C5FD = 9.45:1, primary/surface #93C5FD on #111827 = 9.84:1 | 9.45:1 |
| blue | Xanh dương | light | onSurface/surface #10233F on #F8FAFF = 15.07:1, onPrimary/primary #FFFFFF on #0D47A1 = 8.63:1, primary/surface #0D47A1 on #F8FAFF = 8.27:1 | 8.27:1 |
| blue | Xanh dương | dark | onSurface/surface #E6EEF9 on #0E1A2B = 14.95:1, onPrimary/primary #0A2540 on #90CAF9 = 8.88:1, primary/surface #90CAF9 on #0E1A2B = 9.99:1 | 8.88:1 |
| green | Xanh lá | light | onSurface/surface #14271A on #F6FBF6 = 15.02:1, onPrimary/primary #FFFFFF on #1B5E20 = 7.87:1, primary/surface #1B5E20 on #F6FBF6 = 7.51:1 | 7.51:1 |
| green | Xanh lá | dark | onSurface/surface #E4F2E5 on #0F1D12 = 15.05:1, onPrimary/primary #0F2A13 on #A5D6A7 = 9.39:1, primary/surface #A5D6A7 on #0F1D12 = 10.60:1 | 9.39:1 |
| orange | Cam | light | onSurface/surface #2B1708 on #FFFAF5 = 16.48:1, onPrimary/primary #FFFFFF on #9A3412 = 7.31:1, primary/surface #9A3412 on #FFFAF5 = 7.04:1 | 7.04:1 |
| orange | Cam | dark | onSurface/surface #FBEBDD on #1F140B = 15.50:1, onPrimary/primary #3B1A05 on #FDBA74 = 9.32:1, primary/surface #FDBA74 on #1F140B = 10.71:1 | 9.32:1 |
| purple | Tím | light | onSurface/surface #231638 on #FBF8FF = 16.06:1, onPrimary/primary #FFFFFF on #6D28D9 = 7.10:1, primary/surface #6D28D9 on #FBF8FF = 6.76:1 | 6.76:1 |
| purple | Tím | dark | onSurface/surface #EFE9FA on #17101F = 15.66:1, onPrimary/primary #2A1458 on #C4B5FD = 8.49:1, primary/surface #C4B5FD on #17101F = 10.06:1 | 8.49:1 |

Pure Black tokens (SRS section 1.3, PROP-01/B0), ratio on `#000000` by the same formula: `#FFFFFF` 21.00:1, `#FBBF24` 12.58:1, `#60A5FA` 8.26:1, `#9CA3AF` 8.27:1, `#FF6B6B` 7.57:1 (each at least 7:1); `#DC2626` 4.35:1 is used only for borders, stripes and fills that contain no text (at least 3:1).

UI messages quoted verbatim from the SRS (A-F14-149; keys are the `messageKey` values; the texts themselves belong to the UI resources, NFR-MAINT-001 of the SRS). The email subject is "Phản hồi về Trợ lý Đạo diễn Livestream"; the email body holds the app version, the Android version and the device model (A-F14-137).

| Key | Text | Shown when |
| --- | --- | --- |
| palette_low_contrast | Bảng màu này không đủ độ tương phản nên app dùng bảng màu mặc định. | The wallpaper palette has a text pair below 4.5:1 and the default palette is used |
| no_network | Không có kết nối mạng. Hãy thử lại sau. | The user opens a web page while `NetworkMonitor.isOnline` is false |
| no_email_app | Không tìm thấy ứng dụng email. Địa chỉ phản hồi đã được chép vào bộ nhớ tạm. | `ExternalLauncher.composeEmail` fails with NoHandler |
| no_vibrator | Máy này không có bộ rung. | The section "Phản hồi cảnh báo" is shown on a device without a vibration motor (note under the disabled switch) |
| kw_duplicate | Từ khóa này đã có trong danh sách | The phrase equals a saved keyword ignoring spaces at both ends and letter case |
| kw_empty | Hãy nhập từ khóa | The phrase is empty after trimming |
| kw_too_long | Từ khóa tối đa 50 ký tự | The phrase is longer than 50 characters |
| kw_cap | Đã đủ 100 từ khóa. Hãy xóa bớt trước khi thêm | The owner already holds 100 keywords |
| settings_save_failed | Không lưu được cài đặt. Hãy thử lại. (string chưa có trong SRS, A-F14-221) | A write to the local storage fails (the control keeps the old value) |
| settings_locked_live | Không đổi được cài đặt khi đang Live. (string chưa có trong SRS, A-F14-221) | A write is rejected because the session is live (S12 cannot be opened in LIVE, so this is a safety net) |
| kw_storage_failed | Không lưu được từ khóa. Hãy thử lại. (string chưa có trong SRS, A-F14-221) | A write of a personal keyword fails; the list keeps its content and the form stays open |
| no_browser_app | Không tìm thấy trình duyệt để mở trang này. (string chưa có trong SRS, A-F14-221) | `ExternalLauncher.openUrl` fails with NoHandler |
| plan_row_label | Gói của tôi (text of A-SP-53; not in the SRS table of S12, SRS-CR in the FIX_LOG) | Label of the row below the account section that opens S13 |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-SETTINGS-STORE | 1 to 3, 31 to 36, 59, 60 | The S12 controls write through `SettingsViewModel.onEvent` and `AppSettingsStore.update`; the values come back as StateFlows from memory; DataStore keeps them offline (A-F14-121, A-F14-122) |
| IF-DISPLAY-SETTINGS | 6, 12, 14, 31 | TeleprompterPresenter (F07) reads text size, color, line spacing and mirror from `display()`; S10 and S14 take the Pure Black tokens through `PureBlackTheme` |
| IF-DISPLAY-OS | 7, 8, 29, 30, 66 to 68 | The orientation lock and the window brightness are applied to the app window only, while the session is live (A-F14-124, A-F14-126) |
| IF-DISPLAY-SESSION-STATE | 50 | `isLive` is true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK; it drives apply, restore and the write lock (SM_APPSETTINGS_MODES) |
| IF-UI-ALERT | 13 | Every flashing effect asks `flashSchedule`, which never returns more than 3 flashes per second (A-F14-129); the owner of the effect is F08 |
| IF-APP-THEME | 4 to 6, 16, 17, 33 | The stored theme and palette are resolved into AppearanceState; `AppTheme` paints the 12 themed screens, `PureBlackTheme` keeps S10 and S14 black |
| IF-THEME-OS | 24, 71 | The system night mode reaches AppearanceViewModel as a Flow; the activity handles the configuration itself so S10 is not recreated: the manifest of module `app` declares `configChanges` for `uiMode`, `orientation`, `screenSize`, `screenLayout` and `smallestScreenSize` (A-SP-34 mentions `uiMode`; the extra values are requested as an addition, A-F14-211) |
| IF-SETTINGS-SECTIONS | 9, 11, 15, 51, 52 | The planner gives the sections and their order; the auth state and the plan are passed read-only to the F01 slot; the row "Gói của tôi" opens S13 through `AppNavHost.navigate("plan", null)` (A-SP-53) |
| IF-APP-INFO | 21 to 23, 69, 70 | Version, Android version, device model, the 3 configured links and the packaged licence list; no network (A-F14-137) |
| IF-BROWSER | 48, 64 | The browser of the device opens `PRIVACY_POLICY_URL` or `TERMS_URL`; the app loads no web content |
| IF-EMAIL-CLIENT | 49, 65 | A new message to `FEEDBACK_EMAIL` is opened with the subject and the body prefilled; the user sends it |
| IF-CLIPBOARD | 55 | The feedback address is copied when no email app handles the request (A-F14-138) |
| IF-ONBOARDING-REPLAY | 3, 9, 10 | The port is `OnboardingScreen.Content(replay)` of F01 (SP-20, A-SP-42): S12 emits `Navigate("onboarding?replay=true", null)`; AppNavHost performs the route and F01 accepts the flag without rewriting the completed flag (A-F14-152, A-F14-154) |
| IF-NETWORK-STATE | 54 | Read before a web page is opened; offline gives the message `no_network` and the browser is not called |
| IF-DYNAMIC-COLOR | 25 to 27, 72 to 74 | The wallpaper palette exists on Android 12 or newer only; below it the choice is hidden; `SystemTheme` stands for `WallpaperManager.getWallpaperColors` and its color listener (A-F14-140, A-F14-212) |
| IF-APP-LOCALE | 28, 34, 75 | The stored tag is applied as the per-app language; default `vi`; a string missing in English falls back to the default Vietnamese resource (A-F14-136, Q-if-F14-01) |
| IF-ALERT-FEEDBACK | 32 | AlertDispatcher (F08) and DirectorClock (F09) read the vibration and Ting settings from memory |
| IF-HAPTIC | 45, 46, 61, 62 | One preview pulse of 100, 200 or 400 ms in S12; the availability decides whether the switch "Rung" is offered |
| IF-AUDIO-CUE | 47, 63, 79 to 83 | One preview of the Ting sound in S12; the sample is loaded once at app start and the pool is released when the process is trimmed (A-F14-146, A-F14-210) |
| IF-PERSONAL-KEYWORDS | 18 to 20, 37, 76 | The list of the current owner is served to RuleIndexHolder (and through it to the rules of the pre-check) after `AppStartGate` is ready; it never leaves the device |
| IF-LOCALDB | 38 to 44, 53, 56 | Keywords are written and read by owner in the Room table `personal_keywords` (A-F14-134) |

The Consumer column of 2.4 lists the real callers inside F14. Where they differ from the Consumers column of `shared_ports.md` the signatures are unchanged (Q-if-F14-07, A-F14-209). The other callers of the same signatures are: `PersonalKeywordStore.current` and `awaitLoaded` (rows 37 and 76) also, as the other SADs declare, by GuardianEngine and SessionRulesLoader; `AppSettingsStore.display` also by LiveViewModel and LocalDataManager; `feedback`, `theme`, `locale` and `update` also by LocalDataManager of F01 (restore of the settings, with `DefaultSettings`, A-F14-214); `theme` and `locale` are read in F14 by `AppearanceViewModel`, not by `AppNavHost` (the registry lists `AppNavHost`). These callers are not components of this SAD. F14 owns SP-15 and adds `AppSettingsStore.awaitLoaded` (row 36), `PersonalKeywordStore.awaitLoaded` (row 76, SP-15 of v1.2) and the three write methods of `PersonalKeywordStore` (rows 38 to 40) to it (Q-if-F14-08).

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 12 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow.

Conventions of this section (A-F14-222, A-F14-223, A-F14-221):

- `Output:` in a T-SEQ note is written only for a state that the scenario changes or that an observer can see; a state that stays as it was at the start (for example `LiveActivityGate = isLive = false`) is listed in the "→ Output State" row of the matrix only.
- Every `ref [LD_AppSettings_INIT_SQ_001]` row names the steps of the initialization it needs in its Note: `Step 1 only` (settings and keywords loaded, the sound pool prepared), `Steps 1 to 2 only` (and the app-level collectors of the activity are registered) or `Steps 1 to 3 only` (and S12 is open). The leave and destroy steps (4 to 6) are never part of a `ref`.
- The write of a setting, the write of a personal keyword and the opening of a web page each have one failure branch that is drawn once, in `LD_DisplaySettings_UC_001_SQ_001` (write of a setting: `StorageFailed`, snackbar `settings_save_failed`, the control keeps the stored value), `LD_PersonalKeywords_UC_001_SQ_001` (keyword write: `StorageFailed`, `Duplicate` or `CapReached`, the form stays open) and `LD_AboutSupport_UC_001_SQ_002` (`NoHandler`, snackbar `no_browser_app`). The other sequences of the same kind use the same branch and do not repeat it.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_AppSettings_INIT_SQ_001<br>
**Description:** The app start task loads the stored settings and the personal keywords and the Ting sample, the gate opens the first frame, the app-level collectors register (theme, language, night mode, wallpaper colors, live state), S12 subscribes to the stores when it opens and releases them when it is left, and the sound pool is released when the process is trimmed. Trigger: System

| Step | SettingsScreen | AppThemeHost | AppNavHost | SettingsViewModel | AppearanceViewModel | LiveWindowController | SettingsSectionPlanner | PalettePolicy | LiveDisplayStandards | AppearanceAdapter | LiveWindowAdapter | AppSettingsStore | PersonalKeywordStore | PersonalKeywordDao | AudioCuePlayer | AuthRepository | EntitlementRepository | AppStartInitializer | AppStartGate | AppDispatchers | LiveActivityGate | DataStore | SystemTheme | SoundPool |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | — | — | Not created | Not created | Not started | — | — | — | — | — | Not loaded, no collector | Not loaded, no collector | — | Not prepared, loaded = false | — | — | Not started | Not ready | — | — | — | — | — |
| 1. Start the app task and load the stores | — | — | — | — | — | — | — | — | — | — | — | Load the preference file once and fill the four StateFlows; a read error or a corrupt file gives the defaults<br>*Interface: AppSettingsStore.awaitLoaded* | — | — | — | — | — | Start the task and wait for the stored settings<br>*Interface: AppSettingsStore.awaitLoaded* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Collect the preference file as a Flow<br>*Interface: DataStore.data* | — | — | — | — | — | — | — | — | — | Provide the Flow of the stored preferences<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | Receive the first emission of the preference file<br>*Interface: DataStore.data* | — | — | — | — | — | — | — | — | — | Emit the stored preferences (absent keys stay absent; empty preferences after a read error)<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | fill the display, feedback, theme and locale StateFlows with defaults for absent keys, 0 writes (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | Collect the owner id and the rows once, shared for the whole process<br>*Interface: PersonalKeywordStore.awaitLoaded* | — | — | — | — | Wait for the keywords of the current owner<br>*Interface: PersonalKeywordStore.awaitLoaded* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | Collect the current owner id<br>*Interface: AuthRepository.ownerId* | — | — | Provide the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | Observe the keyword rows of the owner<br>*Interface: PersonalKeywordDao.observe* | Provide the Flow of the rows (first emission, then every change)<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | map the rows to PersonalKeyword and fill the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Build the SoundPool and start loading the sample<br>*Interface: AudioCuePlayer.prepare* | — | — | Prepare the Ting sample<br>*Interface: AudioCuePlayer.prepare* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Set the load-complete listener before the load<br>*Interface: SoundPool.setOnLoadCompleteListener* | — | — | — | — | — | — | — | — | Keep the listener<br>*Interface: SoundPool.setOnLoadCompleteListener* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Load the raw Ting sample<br>*Interface: SoundPool.load* | — | — | — | — | — | — | — | — | Load the sample and return its sound id<br>*Interface: SoundPool.load* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Set the loaded flag when the callback arrives; a call before it is skipped<br>*Interface: SoundPool.setOnLoadCompleteListener* | — | — | — | — | — | — | — | — | Report that the sample is loaded<br>*Interface: SoundPool.setOnLoadCompleteListener* |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | mark AppStartGate ready after the gates of all stores returned or after 2 s, with a TechLogStore entry for a store that did not finish (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Show the first frame and register the appearance collectors | — | — | Hold the first frame behind the splash screen until the gate is ready<br>*Interface: AppStartGate.ready* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Publish ready = true when the start task has finished<br>*Interface: AppStartGate.ready* | — | — | — | — | — |
| ↳ | — | Start the root theme and collect the appearance<br>*Interface: AppThemeHost.AppTheme* | Wrap the themed screens in the app theme<br>*Interface: AppThemeHost.AppTheme* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Collect the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Create the ViewModel and provide the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Collect the stored theme and palette<br>*Interface: AppSettingsStore.theme* | — | — | — | — | — | — | Provide the theme StateFlow<br>*Interface: AppSettingsStore.theme* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Collect the stored language<br>*Interface: AppSettingsStore.locale* | — | — | — | — | — | — | Provide the locale StateFlow<br>*Interface: AppSettingsStore.locale* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Collect the system night mode<br>*Interface: AppearanceAdapter.nightMode* | — | — | — | — | Provide the night mode StateFlow<br>*Interface: AppearanceAdapter.nightMode* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Collect the night mode of the configuration<br>*Interface: SystemTheme.nightMode* | — | — | — | — | — | — | — | — | — | — | — | — | Provide the Flow of the night mode<br>*Interface: SystemTheme.nightMode* | — |
| ↳ | — | — | — | — | Collect the live state to hold appearance changes while live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Provide the isLive StateFlow<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | — | Ask for the Pure Black tokens of the first state<br>*Interface: LiveDisplayStandards.tokens* | — | — | — | Return the tokens (constants, no I/O)<br>*Interface: LiveDisplayStandards.tokens* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Ask whether the system gives wallpaper colors<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | — | — | Return true on Android 12 or newer<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Ask the system whether dynamic color exists<br>*Interface: SystemTheme.dynamicColorAvailable* | — | — | — | — | — | — | — | — | — | — | — | — | Answer from the API level<br>*Interface: SystemTheme.dynamicColorAvailable* | — |
| ↳ | — | — | — | — | Read the wallpaper palette when the stored palette is wallpaper<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | Return the palette colors or null<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Read the colors derived from the wallpaper<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | — | — | — | — | — | — | — | — | Return the wallpaper colors for light or dark<br>*Interface: SystemTheme.wallpaperScheme* | — |
| ↳ | — | — | — | — | Collect the wallpaper changes (applied at once outside LIVE, held while live)<br>*Interface: AppearanceAdapter.wallpaperChanges* | — | — | — | — | Provide the Flow of wallpaper changes<br>*Interface: AppearanceAdapter.wallpaperChanges* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | Collect the color changes of the system<br>*Interface: SystemTheme.colorChanges* | — | — | — | — | — | — | — | — | — | — | — | — | Emit when the wallpaper colors change (listener added, removed with the collector)<br>*Interface: SystemTheme.colorChanges* | — |
| ↳ | — | — | — | — | Apply the stored or default language tag<br>*Interface: AppearanceAdapter.applyLocale* | — | — | — | — | Set the per-app language when it differs<br>*Interface: AppearanceAdapter.applyLocale* | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Resolve the palette for the stored theme, the night mode and the wallpaper colors<br>*Interface: PalettePolicy.resolve* | — | — | Return the colors to render and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Receive the first AppearanceState and paint the themed screens<br>*Interface: AppearanceViewModel.appearance* | — | — | Publish the first AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 3. Start the Live window controller | — | — | Start the Live window controller<br>*Interface: LiveWindowController.start* | — | — | Start watching the live state and the display settings<br>*Interface: LiveWindowController.start* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Collect the display settings<br>*Interface: AppSettingsStore.display* | — | — | — | — | — | Provide the display StateFlow<br>*Interface: AppSettingsStore.display* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Collect the live state<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Provide the isLive StateFlow<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| 4. Open S12 and collect its state | Collect the UiState of S12<br>*Interface: SettingsViewModel.uiState* | — | — | Create the ViewModel and provide the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — | — | — | — |
| ↳ | — | — | — | Collect the sign-in state for the account section<br>*Interface: AuthRepository.authState* | — | — | — | — | — | — | — | — | — | — | — | Provide the AuthState StateFlow<br>*Interface: AuthRepository.authState* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the plan for the account section<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | — | — | — | — | — | — | Provide the Entitlement StateFlow<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the display settings<br>*Interface: AppSettingsStore.display* | — | — | — | — | — | — | — | Provide the display StateFlow<br>*Interface: AppSettingsStore.display* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the vibration and Ting settings<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — | — | — | Provide the feedback StateFlow<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the theme and palette<br>*Interface: AppSettingsStore.theme* | — | — | — | — | — | — | — | Provide the theme StateFlow<br>*Interface: AppSettingsStore.theme* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the language<br>*Interface: AppSettingsStore.locale* | — | — | — | — | — | — | — | Provide the locale StateFlow<br>*Interface: AppSettingsStore.locale* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Collect the keyword list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — | — | — | Provide the keyword StateFlow, already filled at step 1<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Ask for the sections of the installed release<br>*Interface: SettingsSectionPlanner.sections* | — | — | Return the sections in the fixed order<br>*Interface: SettingsSectionPlanner.sections* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | build the first SettingsUiState from the latest values (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the sections from the first UiState<br>*Interface: SettingsViewModel.uiState* | — | — | Publish the first UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | Collect the one-shot effects<br>*Interface: SettingsViewModel.effects* | — | — | Provide the effect stream<br>*Interface: SettingsViewModel.effects* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 5. Leave S12 | cancel the uiState and effects collectors (lifecycle)<br>*Interface: Not needed* | — | — | cancel the uiState and effects collectors (lifecycle)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | cancel the display, feedback, theme and locale collectors<br>*Interface: Not needed* | — | — | — | — | — | — | — | cancel the display, feedback, theme and locale collectors<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | cancel the keyword collector<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | cancel the keyword collector<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | cancel the authState and entitlement collectors<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | cancel the authState and entitlement collectors<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 6. Stop the app | — | — | Stop the Live window controller<br>*Interface: LiveWindowController.stop* | — | — | Cancel the collectors and give the window back<br>*Interface: LiveWindowController.stop* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Restore the orientation and the brightness<br>*Interface: LiveWindowAdapter.restore* | — | — | — | — | Give back the values saved by apply, if any<br>*Interface: LiveWindowAdapter.restore* | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | leave the composition (theme host disposed)<br>*Interface: Not needed* | leave the composition (theme host disposed)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | cancel the theme, locale, night mode, wallpaper and live collectors, remove the color listener (ViewModel cleared)<br>*Interface: Not needed* | — | — | cancel the theme, locale, night mode, wallpaper and live collectors, remove the color listener (ViewModel cleared)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — | — |
| 7. Release the sound pool | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Release the SoundPool and clear the loaded flag<br>*Interface: AudioCuePlayer.release* | — | — | Release the pool when the process is trimmed<br>*Interface: AudioCuePlayer.release* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | — | — | — | — | — | — | — | — | — | Free the memory of the pool<br>*Interface: SoundPool.release* | — | — | — | — | — | — | — | — | Release the pool<br>*Interface: SoundPool.release* |
| → Output State | Closed after step 5 | — | — | Ready, after exit Cleared | Ready, after exit Cleared | Watching, after exit Stopped | — | — | — | — | — | In-memory StateFlows loaded, collectors of S12 cancelled | Rows loaded for the process; collector of S12 cancelled | — | Ting loaded, after exit released | — | — | Done | Ready | — | — | — | — | — |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppSettings_INIT_SQ_001

#### Sequence: LD_AppSettings_INIT_SQ_001 — App start, open S12, leave S12, stop   (Scenario: INIT)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=AppThemeHost · P5=AppNavHost · P6=SettingsViewModel · P7=AppearanceViewModel · P8=LiveWindowController · P9=SettingsSectionPlanner · P10=PalettePolicy · P11=LiveDisplayStandards · P12=AppearanceAdapter · P13=LiveWindowAdapter · P14=AppSettingsStore · P15=PersonalKeywordStore · P16=PersonalKeywordDao · P17=AudioCuePlayer · P18=AuthRepository · P19=EntitlementRepository · P20=AppStartInitializer · P21=AppStartGate · P22=AppDispatchers · P23=LiveActivityGate · P24=DataStore · P25=SystemTheme · P26=SoundPool
Input States: SettingsScreen = S12 not displayed; SettingsViewModel = Not created; AppearanceViewModel = Not created; LiveWindowController = Not started; AppSettingsStore = Not loaded, no collector; PersonalKeywordStore = Not loaded, no collector; AppStartInitializer = Not started; AppStartGate = Not ready; AudioCuePlayer = Not prepared, loaded = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | AppStartInitializer | Application.onCreate starts the app start task | — | async |  | Trigger: System; thread=Main |
| 1.1 | AppStartInitializer | AppSettingsStore | AppSettingsStore.awaitLoaded() | — → Unit | sync |  | waits for the stored settings; main-safe; the loaded gates of all stores share a budget of 2 s (a design budget, not a measurement; A-SP-51) |
| 1.1.1 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore work |
| 1.1.2 | AppSettingsStore | DataStore | DataStore.data() | — → Flow<Preferences> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO; the file is opened with a corruption handler that replaces a corrupt file by empty preferences and the flow catches an IOException and emits empty preferences, so the first emission always comes (A-F14-203) |
| 1.1.2.1 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; first emission |
| 1.1.3 | AppSettingsStore | AppSettingsStore | fill the display, feedback, theme and locale StateFlows with defaults for absent keys, 0 writes (internal) | — | self |  | Output: AppSettingsStore = loaded |
| 1.2 | AppStartInitializer | PersonalKeywordStore | PersonalKeywordStore.awaitLoaded() | — → Unit | sync |  | waits for the first rows of the current owner; main-safe |
| 1.2.1 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | collector registered (architectural subscription); the rows are filtered by this owner id |
| 1.2.2 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.observe(ownerId) | String → Flow<List<PersonalKeywordEntity>> | sync |  | collector registered (architectural subscription); thread=Dispatchers.IO; one collector for the whole process (SharingStarted.Eagerly, A-F14-204); the rows of the current owner, oldest first |
| 1.2.2.1 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; first emission |
| 1.2.3 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and fill the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = loaded |
| 1.3 | AppStartInitializer | AudioCuePlayer | AudioCuePlayer.prepare() | — → Unit | sync |  | main-safe; the sample is loaded off the Main thread |
| 1.3.1 | AudioCuePlayer | SoundPool | SoundPool.setOnLoadCompleteListener(listener) | SoundPool.OnLoadCompleteListener → Unit | sync |  | collector registered (architectural subscription); set before the load |
| 1.3.2 | AudioCuePlayer | SoundPool | SoundPool.load(context, resId, priority) | Context, Int, Int → Int | sync |  | thread=Dispatchers.IO; the raw Ting sample (design size at most 1 MB) is queued; the pool has the notification audio usage |
| 1.3.2.1 | SoundPool | AudioCuePlayer | SoundPool.setOnLoadCompleteListener(listener) | SoundPool.OnLoadCompleteListener → Unit | async |  | thread=SoundPool callback: onLoadComplete(soundPool, sampleId, status = 0), the sample is loaded |
| 1.3.2.1.1 | AudioCuePlayer | AudioCuePlayer | set the loaded flag; a playTing call made before this flag is skipped without a crash (internal) | — | self |  | Output: AudioCuePlayer = Ting loaded |
| 1.4 | AppStartInitializer | AppStartInitializer | mark AppStartGate ready after the gates of all stores returned, or after 2 s with the defaults of a store that did not finish and a TechLogStore entry (internal) | — | self |  | Output: AppStartInitializer = Done |
| 2 | System | AppNavHost | MainActivity installs the splash screen and sets the content (NavHost) | — | async |  | Trigger: System; thread=Main |
| 2.1 | AppNavHost | AppStartGate | AppStartGate.ready() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); the splash screen is kept on while the value is false (setKeepOnScreenCondition), so the first frame is not drawn with a wrong theme (A-F14-202) |
| 2.1.1 | AppStartGate | AppNavHost | AppStartGate.ready() | — → Boolean | async |  | thread=Main; value true: the first frame uses the stored theme and language; then StartupService asks for the start destination; Output: AppStartGate = ready |
| 2.2 | AppNavHost | AppThemeHost | AppThemeHost.AppTheme(content) | UiContent → Unit | sync |  | wraps the 12 themed screens |
| 2.2.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 2.2.1.1 | AppearanceViewModel | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  | collector registered (architectural subscription) |
| 2.2.1.2 | AppearanceViewModel | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | collector registered (architectural subscription) |
| 2.2.1.3 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.nightMode() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription) |
| 2.2.1.3.1 | AppearanceAdapter | SystemTheme | SystemTheme.nightMode() | — → Flow<Boolean> | sync |  | collector registered (architectural subscription); thread=Main; Configuration.uiMode, delivered by the activity (configChanges) |
| 2.2.1.4 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); the gate is implemented by LiveStateHolder (A-SP-48) |
| 2.2.1.5 | AppearanceViewModel | LiveDisplayStandards | LiveDisplayStandards.tokens() | — → LiveTokens | sync |  | pure function, no I/O; the tokens go into the first AppearanceState (A-F14-205) |
| 2.2.1.6 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable() | — → Boolean | sync |  | read once; true on Android 12 or newer |
| 2.2.1.6.1 | AppearanceAdapter | SystemTheme | SystemTheme.dynamicColorAvailable() | — → Boolean | sync |  | API level 31 or newer (A-F14-212) |
| 2.2.1.7 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | read only when the stored palette is wallpaper; null (below Android 12, or no colors) gives the default palette without writing palette_id (A-F14-150, A-F14-218); main-safe |
| 2.2.1.7.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | WallpaperManager.getWallpaperColors, API 27 or newer (A-F14-212) |
| 2.2.1.8 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperChanges() | — → Flow<Unit> | sync |  | collector registered (architectural subscription); a change is applied at once outside LIVE and held while isLive is true (A-F14-150, A-F14-218) |
| 2.2.1.8.1 | AppearanceAdapter | SystemTheme | SystemTheme.colorChanges() | — → Flow<Unit> | sync |  | collector registered (architectural subscription); thread=Main; the color listener is added with addOnColorsChangedListener and removed when the collector ends |
| 2.2.1.9 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.applyLocale(tag) | String → Result<Unit> | sync |  | stored tag, or `vi` when none is stored; applied only if it differs from the current per-app language; the activity is an AppCompatActivity (A-F14-211) |
| 2.2.1.10 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | first AppearanceState: stored palette, dark flag from the night mode, wallpaper colors read at 2.2.1.7 (null for any other palette) |
| 2.2.1.11 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = Ready |
| 2.3 | AppNavHost | LiveWindowController | LiveWindowController.start() | — → Unit | sync |  | Activity-scoped; bound to the single activity |
| 2.3.1 | LiveWindowController | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | collector registered (architectural subscription) |
| 2.3.2 | LiveWindowController | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | collector registered (architectural subscription); Output: LiveWindowController = Watching |
| 3 | User | SettingsScreen | open Cài đặt (S12) from the navigation (route settings) | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.uiState() | — → StateFlow<SettingsUiState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 3.1.1 | SettingsViewModel | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | Main dispatcher for ViewModel work |
| 3.1.2 | SettingsViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | collector registered (architectural subscription); read-only input of the F01 slot |
| 3.1.3 | SettingsViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | collector registered (architectural subscription); read-only input of the F01 slot and of the row "Gói của tôi" |
| 3.1.4 | SettingsViewModel | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | collector registered (architectural subscription) |
| 3.1.5 | SettingsViewModel | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | collector registered (architectural subscription) |
| 3.1.6 | SettingsViewModel | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  | collector registered (architectural subscription) |
| 3.1.7 | SettingsViewModel | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | collector registered (architectural subscription) |
| 3.1.8 | SettingsViewModel | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | collector registered (architectural subscription); keywords of the current owner only; the shared StateFlow already holds the rows loaded at step 1.2 |
| 3.1.9 | SettingsViewModel | SettingsSectionPlanner | SettingsSectionPlanner.sections(release) | ReleaseTier → List<SettingsSection> | sync |  | ReleaseTier is a compile-time constant (A-F14-130) |
| 3.1.10 | SettingsViewModel | SettingsViewModel | build the first SettingsUiState from the latest values (internal) | — | self |  | Output: SettingsViewModel = Ready |
| 3.1.11 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 3.2 | SettingsScreen | SettingsViewModel | SettingsViewModel.effects() | — → Flow<SettingsUiEffect> | sync |  | collector registered (architectural subscription) |
| 4 | User | SettingsScreen | leave S12 (back) | — | async |  | Trigger: Touch; exit sequence; thread=Main |
| 4.1 | SettingsScreen | SettingsViewModel | cancel the uiState and effects collectors (lifecycle) | — | destroy |  | viewModelScope is cleared; Output: SettingsViewModel = Cleared |
| 4.1.1 | SettingsViewModel | AppSettingsStore | cancel the display, feedback, theme and locale collectors | — | destroy |  | collector cancelled |
| 4.1.2 | SettingsViewModel | PersonalKeywordStore | cancel the keyword collector | — | destroy |  | collector cancelled; the store keeps its own collector of the rows for the process (no stop when the last subscriber leaves) |
| 4.1.3 | SettingsViewModel | AuthRepository | cancel the authState and entitlement collectors | — | destroy |  | collector cancelled |
| 5 | System | AppNavHost | activity destroyed (process ends) | — | async |  | exit sequence |
| 5.1 | AppNavHost | LiveWindowController | LiveWindowController.stop() | — → Unit | sync |  | collectors cancelled |
| 5.1.1 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.restore() | — → Unit | sync |  | no-op when nothing was applied |
| 5.2 | AppNavHost | AppThemeHost | leave the composition (theme host disposed) | — | destroy |  | composition disposed |
| 5.2.1 | AppThemeHost | AppearanceViewModel | cancel the theme, locale, night mode, wallpaper and live collectors (ViewModel cleared) | — | destroy |  | collector cancelled; the wallpaper color listener is removed |
| 6 | System | AppStartInitializer | the process is trimmed (TRIM_MEMORY_COMPLETE) or ends | — | async |  | exit sequence |
| 6.1 | AppStartInitializer | AudioCuePlayer | AudioCuePlayer.release() | — → Unit | sync |  | the pool is freed; a later playTing is skipped until prepare runs again |
| 6.1.1 | AudioCuePlayer | SoundPool | SoundPool.release() | — → Unit | sync |  | Output: AudioCuePlayer = released |

---

### 3.1.2 DisplaySettings – Adjust Teleprompter Text Size

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DisplaySettings_UC_001<br>
**Description:** The SW shall let the user set the teleprompter text size from 24 sp to 64 sp in steps of 4 sp and shall render the teleprompter text of Live Mode at the chosen size. While the user has not chosen a size, the SW shall use 40 sp in portrait and 48 sp in landscape; a chosen size applies to both orientations.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Set the Text Size to 40 sp

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_DisplaySettings_UC_001_SQ_001<br>
**Description:** The user sets the text size to 40 sp; it is stored and S10 draws the teleprompter text at 40 sp the next time it is displayed. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Text size control shows 48 sp | Text size 48 sp, S12 open | S10 not displayed | display.fontSizeSp = 48 | — | — | — |
| 1. Choose 40 sp | Capture the choice of 40 sp and send the SetTextSize event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store the value | — | map the event to SettingsChange.TextSize(40) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the text size 40 sp<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| ↳ | — | — | — | If the write throws IOException: return Result.failure(StorageFailed); the stored value is unchanged (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Show the message once; the control shows the stored value again<br>*Interface: SettingsViewModel.effects* | Read the Result: on a failure emit ShowSnackbar(settings_save_failed) and keep the stored value<br>*Interface: SettingsViewModel.effects* | — | — | — | — | — |
| 3. Show the stored value in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: text size 40 sp, decrease and increase both enabled (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 4. Draw S10 the next time it is displayed | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds 40 sp<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | draw the teleprompter text of S10 at 40 sp (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Control shows 40 sp, both steps enabled | Text size 40 sp | Draws the text at 40 sp | display.fontSizeSp = 40, kept after restart | — | — | — |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_001_SQ_001

#### Sequence: LD_DisplaySettings_UC_001_SQ_001 — Set the text size to 40 sp   (Scenario: LD_DisplaySettings_UC_001_SC_MAIN_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore
Input States: SettingsScreen = Text size control shows 48 sp; SettingsViewModel = Text size 48 sp, S12 open; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.fontSizeSp = 48
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose 40 sp on the text size control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTextSize(sp = 40) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TextSize(40) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TextSize(40); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key font_size_sp = 40; kept after a restart (reloaded by INIT); when the write throws IOException the store returns Result.failure(StorageFailed) and nothing is committed (branch below, A-F14-221) |
| 2.1.3 | SettingsViewModel | SettingsViewModel | read the Result of update (internal) | — | self | alt [Result.failure(StorageFailed)] | branch not taken in this scenario: the same branch applies to every write of a setting in this section (A-F14-221) |
| 2.1.3.1 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; ShowSnackbar("settings_save_failed") = "Không lưu được cài đặt. Hãy thử lại."; the control is drawn again with the stored value (48 sp) |
| 2.1.3.1.1 | SettingsScreen | SettingsScreen | show the message once; the control shows the stored value 48 sp (internal) | — | self |  | Output: SettingsScreen = message shown 1 time, control shows 48 sp |
| 2.1.3.2 | — | — | — | — | — | else [Result.success] | see the steps below |
| 2.1.3.3 | — | — | — | — | — | end |  |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.fontSizeSp 40 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: text size 40 sp, decrease and increase both enabled (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = control shows 40 sp, both steps enabled |
| 4 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time (new session) | — | async |  | thread=Main |
| 4.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: the value is read from memory, no I/O; fontSizeSp = 40 |
| 4.2 | TeleprompterPresenter | TeleprompterPresenter | draw the teleprompter text of S10 at 40 sp (internal) | — | self |  | Output: TeleprompterPresenter = text size 40 sp |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Set the Text Size to 48 sp With Lines of About 32 Characters in Landscape

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_001_SQ_002<br>
**Description:** The user sets 48 sp while the orientation is Landscape; S10 draws the text at 48 sp and wraps each line at about 32 characters. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | LiveDisplayStandards | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Text size control shows 40 sp | Text size 40 sp, orientation Landscape | S10 not displayed | — | display.fontSizeSp = 40, orientation LANDSCAPE | — | — | — |
| 1. Choose 48 sp | Capture the choice of 48 sp and send the SetTextSize event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the value | — | map the event to SettingsChange.TextSize(48) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Request the write of the text size 48 sp<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the stored value in S12 | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: text size 48 sp, both steps enabled (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 4. Wrap the lines of S10 | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | — | Return the StateFlow whose value holds 48 sp and Landscape<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | Ask for the maximum characters per line at 48 sp in landscape<br>*Interface: LiveDisplayStandards.maxLineChars* | Return 32 characters (the line limit of section 6)<br>*Interface: LiveDisplayStandards.maxLineChars* | — | — | — | — |
| ↳ | — | — | draw the text at 48 sp and wrap each line at 32 characters, at most 34 with the tolerance (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Control shows 48 sp | Text size 48 sp | Draws 48 sp, lines of about 32 characters | maxLineChars(48, landscape) = 32 | display.fontSizeSp = 48 | — | — | — |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_001_SQ_002

#### Sequence: LD_DisplaySettings_UC_001_SQ_002 — Set 48 sp with lines of about 32 characters in landscape   (Scenario: LD_DisplaySettings_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=LiveDisplayStandards · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore
Input States: SettingsScreen = Text size control shows 40 sp; SettingsViewModel = Text size 40 sp, orientation Landscape; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.fontSizeSp = 40, orientation LANDSCAPE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose 48 sp on the text size control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTextSize(sp = 48) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TextSize(48) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TextSize(48); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key font_size_sp = 48; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.fontSizeSp 48 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: text size 48 sp, both steps enabled (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = control shows 48 sp |
| 4 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time in landscape | — | async |  | thread=Main |
| 4.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: value read from memory; fontSizeSp = 48, orientation = LANDSCAPE |
| 4.2 | TeleprompterPresenter | LiveDisplayStandards | LiveDisplayStandards.maxLineChars(fontSizeSp, landscape) | Int, Boolean → Int? | sync |  | pure function; returns 32 for 48 sp in landscape |
| 4.3 | TeleprompterPresenter | TeleprompterPresenter | draw the text at 48 sp and wrap each line at 32 characters, at most 34 with the tolerance (internal) | — | self |  | Output: TeleprompterPresenter = lines of at most 34 characters |

##### 3.1.2.2.2 Use the Default Text Size of the Screen Orientation

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DisplaySettings_UC_001_SQ_005<br>
**Description:** No text size has been chosen; S10 draws the text at 40 sp in portrait and at 48 sp after a turn to landscape, and writes no value. Trigger: System

| Step | TeleprompterPresenter | AppSettingsStore |
| --- | --- | --- |
| Input State | S10 not displayed, device in portrait | display.fontSizeSp = null (no key stored) |
| 1. Read the setting | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds no text size<br>*Interface: AppSettingsStore.display* |
| 2. Draw with the default of the orientation | draw at 40 sp while the device is in portrait (`DEFAULT_TEXT_SIZE_PORTRAIT_SP`) (internal)<br>*Interface: Not needed* | — |
| 3. Follow a turn to landscape | draw at 48 sp while the device is in landscape (`DEFAULT_TEXT_SIZE_LANDSCAPE_SP`), within 1 second of the turn, and write no value (internal)<br>*Interface: Not needed* | — |
| → Output State | Draws 40 sp in portrait and 48 sp in landscape | display.fontSizeSp = null, 0 writes |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_001_SQ_005

#### Sequence: LD_DisplaySettings_UC_001_SQ_005 — Use the default text size of the screen orientation   (Scenario: LD_DisplaySettings_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=TeleprompterPresenter · P3=AppSettingsStore
Input States: TeleprompterPresenter = S10 not displayed, device in portrait; AppSettingsStore = display.fontSizeSp = null (no key stored)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterPresenter | Live Mode (S10) is displayed in portrait | — | async |  | Trigger: System; thread=Main |
| 1.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: value read from memory; fontSizeSp = null (not chosen) |
| 1.2 | TeleprompterPresenter | TeleprompterPresenter | draw the text at 40 sp, the default of portrait (internal) | — | self |  | Output: TeleprompterPresenter = text at 40 sp; constant DEFAULT_TEXT_SIZE_PORTRAIT_SP (PROP-03/U1) |
| 2 | System | TeleprompterPresenter | the device turns to landscape | — | async |  | thread=Main; the pane is drawn again |
| 2.1 | TeleprompterPresenter | TeleprompterPresenter | draw the text at 48 sp, the default of landscape, and write no value (internal) | — | self |  | Output: TeleprompterPresenter = text at 48 sp within 1 second of the turn (design budget); AppSettingsStore = 0 writes |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Set the Text Size to the Minimum of 24 sp

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_001_SQ_003<br>
**Description:** The user steps the text size down from 28 sp to 24 sp; the value is stored and the decrease step is disabled. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Control shows 28 sp, both steps enabled | Text size 28 sp | display.fontSizeSp = 28 | — | — | — |
| 1. Step the size down | Capture the tap on the decrease step and send the StepTextSize event<br>*Interface: SettingsViewModel.onEvent* | Receive the event and compute 28 - 4 = 24 sp, inside the range 24 to 64<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — |
| 2. Store the value | — | map the event to SettingsChange.TextSize(24) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Request the write of the text size 24 sp<br>*Interface: AppSettingsStore.update* | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Disable the decrease step | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: canDecreaseTextSize = false because 24 is the minimum, canIncreaseTextSize = true (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| → Output State | Control shows 24 sp, decrease Disabled, increase Enabled | Text size 24 sp, canDecrease = false | display.fontSizeSp = 24 | — | — | — |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_001_SQ_003

#### Sequence: LD_DisplaySettings_UC_001_SQ_003 — Set the minimum of 24 sp   (Scenario: LD_DisplaySettings_UC_001_SC_EDGE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppSettingsStore · P5=AppDispatchers · P6=LiveActivityGate · P7=DataStore
Input States: SettingsScreen = Control shows 28 sp, both steps enabled; SettingsViewModel = Text size 28 sp; AppSettingsStore = display.fontSizeSp = 28
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | tap the decrease step of the text size control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent StepTextSize(delta = -1) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TextSize(24) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TextSize(24); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key font_size_sp = 24; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.fontSizeSp 24 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: canDecreaseTextSize = false because 24 is the minimum, canIncreaseTextSize = true (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = control shows 24 sp, decrease Disabled, increase Enabled |

##### 3.1.2.3.2 Set the Text Size to the Maximum of 64 sp

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_DisplaySettings_UC_001_SQ_004<br>
**Description:** The user steps the text size up from 60 sp to 64 sp; the value is stored and the increase step is disabled. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Control shows 60 sp, both steps enabled | Text size 60 sp | display.fontSizeSp = 60 | — | — | — |
| 1. Step the size up | Capture the tap on the increase step and send the StepTextSize event<br>*Interface: SettingsViewModel.onEvent* | Receive the event and compute 60 + 4 = 64 sp, inside the range 24 to 64<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — |
| 2. Store the value | — | map the event to SettingsChange.TextSize(64) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Request the write of the text size 64 sp<br>*Interface: AppSettingsStore.update* | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Disable the increase step | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: canIncreaseTextSize = false because 64 is the maximum, canDecreaseTextSize = true (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| → Output State | Control shows 64 sp, increase Disabled, decrease Enabled | Text size 64 sp, canIncrease = false | display.fontSizeSp = 64 | — | — | — |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_001_SQ_004

#### Sequence: LD_DisplaySettings_UC_001_SQ_004 — Set the maximum of 64 sp   (Scenario: LD_DisplaySettings_UC_001_SC_EDGE_002)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppSettingsStore · P5=AppDispatchers · P6=LiveActivityGate · P7=DataStore
Input States: SettingsScreen = Control shows 60 sp, both steps enabled; SettingsViewModel = Text size 60 sp; AppSettingsStore = display.fontSizeSp = 60
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | tap the increase step of the text size control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent StepTextSize(delta = +1) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TextSize(64) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TextSize(64); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key font_size_sp = 64; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.fontSizeSp 64 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: canIncreaseTextSize = false because 64 is the maximum, canDecreaseTextSize = true (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = control shows 64 sp, increase Disabled, decrease Enabled |

#### 3.1.2.4 Exception Scenario

*None defined.*

---

### 3.1.3 DisplaySettings – Configure Live Screen Options

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DisplaySettings_UC_002<br>
**Description:** The SW shall let the user choose the Live Mode orientation (landscape, portrait or automatic), turn mirror mode on or off for the teleprompter glass, and set a Live-only brightness that applies while the session is in Live Mode.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Lock Live Mode to Landscape

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_001<br>
**Description:** The user chooses Landscape; the choice is stored and, when the session enters LIVE, the window is locked to landscape. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | LiveWindowController | LiveWindowAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | Window | Activity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Orientation control shows Auto | Orientation Auto | Not live, window unlocked | — | display.orientation = AUTO | — | isLive = false | — | — | — |
| 1. Choose Landscape | Capture the choice Landscape and send the SetOrientation event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Store the choice | — | map the event to SettingsChange.SetOrientation(LANDSCAPE) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the write of the orientation Landscape<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — | — |
| 3. Show the choice and tell the window controller | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | rebuild the UiState: orientation control shows Landscape (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Receive the new display settings<br>*Interface: AppSettingsStore.display* | — | Publish the new display settings<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | — | keep Landscape in the latest display settings; not live, so the window is not touched (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. The session enters LIVE: lock the window | — | — | Receive the live state<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish isLive = true<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | build LiveWindowSpec(SENSOR_LANDSCAPE, brightness 0.5) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Apply the orientation lock and the Live brightness<br>*Interface: LiveWindowAdapter.apply* | Set the orientation and the window brightness, keep the previous brightness<br>*Interface: LiveWindowAdapter.apply* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the orientation SENSOR_LANDSCAPE<br>*Interface: Activity.setRequestedOrientation* | — | — | — | — | — | Lock or follow the rotation as requested<br>*Interface: Activity.setRequestedOrientation* |
| ↳ | — | — | — | Read the window attributes to remember the previous brightness<br>*Interface: Window.getAttributes* | — | — | — | — | Return the current attributes<br>*Interface: Window.getAttributes* | — |
| ↳ | — | — | — | Set the window brightness to 0.5 (default Live brightness)<br>*Interface: Window.setAttributes* | — | — | — | — | Change the brightness of the app window only<br>*Interface: Window.setAttributes* | — |
| → Output State | Orientation control shows Landscape | Orientation Landscape | Live, spec applied | — | display.orientation = LANDSCAPE, kept after restart | — | isLive = true | — | — | Requested orientation = SENSOR_LANDSCAPE |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_001

#### Sequence: LD_DisplaySettings_UC_002_SQ_001 — Lock Live Mode to landscape   (Scenario: LD_DisplaySettings_UC_002_SC_MAIN_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=LiveWindowController · P6=LiveWindowAdapter · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore · P11=Window · P12=Activity
Input States: SettingsScreen = Orientation control shows Auto; SettingsViewModel = Orientation Auto; LiveWindowController = Not live, window unlocked; AppSettingsStore = display.orientation = AUTO; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose Landscape on the orientation control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetOrientation(LANDSCAPE) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.SetOrientation(LANDSCAPE) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.SetOrientation(LANDSCAPE); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key orientation = LANDSCAPE; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.orientation LANDSCAPE |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: orientation control shows Landscape (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Orientation control shows Landscape |
| 3.3 | AppSettingsStore | LiveWindowController | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.3.1 | LiveWindowController | LiveWindowController | keep Landscape in the latest display settings; not live, so the window is not touched (internal) | — | self |  | Output: LiveWindowController = holds Landscape, window unlocked |
| 4 | System | LiveActivityGate | the session state changes to LIVE (checklist OK, owned by F10) | — | async |  | thread=Main |
| 4.1 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value true: the session is live |
| 4.1.1 | LiveWindowController | LiveWindowController | build LiveWindowSpec(SENSOR_LANDSCAPE, brightness 0.5) (internal) | — | self |  | uses the latest display settings received before (INIT collector) |
| 4.1.2 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.apply(spec) | LiveWindowSpec → Unit | sync |  | thread=Main |
| 4.1.2.1 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation(requestedOrientation) | Int → Unit | sync |  | SCREEN_ORIENTATION_SENSOR_LANDSCAPE: S10 stays landscape for every device rotation; F09 docks the panic buttons to the right edge by the window orientation |
| 4.1.2.2 | LiveWindowAdapter | Window | Window.getAttributes() | — → WindowManager.LayoutParams | sync |  | saves the previous screenBrightness (-1.0 = follow the system) once per session |
| 4.1.2.3 | LiveWindowAdapter | Window | Window.setAttributes(params) | WindowManager.LayoutParams → Unit | sync |  | screenBrightness = 0.5 (default Live brightness) for this window only; the system brightness setting is not touched |

##### 3.1.3.1.2 Turn Mirror Mode On

###### 3.1.3.1.2.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_MAIN_002<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_002<br>
**Description:** The user turns mirror mode on; it is stored and S10 flips only the teleprompter text horizontally the next time it is displayed. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Mirror control shows OFF | Mirror OFF | S10 not displayed | display.mirror = false | — | — | — |
| 1. Turn mirror on | Capture the switch and send the SetMirror event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store the choice | — | map the event to SettingsChange.Mirror(true) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of mirror mode ON<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the choice in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: mirror control shows ON (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 4. Flip the teleprompter text of S10 | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds mirror ON<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | flip the teleprompter text region left to right; banners, cards and panic buttons stay unflipped (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Mirror control shows ON | Mirror ON | Teleprompter text mirrored, other components not | display.mirror = true, kept after restart | — | — | — |

###### 3.1.3.1.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_002

#### Sequence: LD_DisplaySettings_UC_002_SQ_002 — Turn mirror mode on   (Scenario: LD_DisplaySettings_UC_002_SC_MAIN_002)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore
Input States: SettingsScreen = Mirror control shows OFF; SettingsViewModel = Mirror OFF; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.mirror = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | turn the mirror switch on | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetMirror(on = true) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Mirror(true) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Mirror(true); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key mirror = true; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.mirror true |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: mirror control shows ON (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Mirror control shows ON |
| 4 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time | — | async |  | thread=Main |
| 4.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: value read from memory, no I/O; mirror = true |
| 4.2 | TeleprompterPresenter | TeleprompterPresenter | flip the teleprompter text region left to right; banners, cards and panic buttons stay unflipped (internal) | — | self |  | Output: TeleprompterPresenter = text mirrored on 1 axis, 0 other components mirrored (SRS Q5) |

##### 3.1.3.1.3 Set the Live Brightness to 30%

###### 3.1.3.1.3.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_MAIN_003<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_003<br>
**Description:** The user sets the Live brightness to 30%; it is stored and no window or system brightness changes outside Live Mode. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | LiveWindowController | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Live brightness control shows 50% | Live brightness 50% | Not live, window brightness untouched | display.liveBrightness = 0.5 | — | isLive = false | — |
| 1. Choose 30% | Capture the choice of 30% and send the SetLiveBrightness event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store the value | — | map the event to SettingsChange.LiveBrightness(0.3) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the Live brightness 30%<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the value and keep the window untouched | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: Live brightness control shows 30% (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| ↳ | — | — | Receive the new display settings<br>*Interface: AppSettingsStore.display* | Publish the new display settings<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | keep 30% in the latest display settings; not live, so 0 window or device brightness is changed (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Live brightness control shows 30%, other screens unchanged | Live brightness 30% | Holds 0.3, no window change | display.liveBrightness = 0.3, kept after restart | — | — | — |

###### 3.1.3.1.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_003

#### Sequence: LD_DisplaySettings_UC_002_SQ_003 — Set the Live brightness to 30%   (Scenario: LD_DisplaySettings_UC_002_SC_MAIN_003)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=LiveWindowController · P5=AppSettingsStore · P6=AppDispatchers · P7=LiveActivityGate · P8=DataStore
Input States: SettingsScreen = Live brightness control shows 50%; SettingsViewModel = Live brightness 50%; LiveWindowController = Not live, window brightness untouched; AppSettingsStore = display.liveBrightness = 0.5; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose 30% on the Live brightness control (10% to 100%, step 10%) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetLiveBrightness(fraction = 0.3) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.LiveBrightness(0.3) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.LiveBrightness(0.3); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key live_brightness = 0.3; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.liveBrightness 0.3 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Live brightness control shows 30% (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = control shows 30% |
| 3.3 | AppSettingsStore | LiveWindowController | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.3.1 | LiveWindowController | LiveWindowController | keep 30% in the latest display settings; not live, so 0 window or device brightness is changed (internal) | — | self |  | Output: LiveWindowController = holds 0.3, window brightness unchanged |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Lock Live Mode to Portrait

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_004<br>
**Description:** The user changes Landscape to Portrait; the window is locked to portrait when the session enters LIVE. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | LiveWindowController | LiveWindowAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | Window | Activity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Orientation control shows Landscape | Orientation Landscape | Not live, window unlocked | — | display.orientation = LANDSCAPE | — | isLive = false | — | — | — |
| 1. Choose Portrait | Capture the choice Portrait and send the SetOrientation event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Store the choice | — | map the event to SettingsChange.SetOrientation(PORTRAIT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the write of the orientation Portrait<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — | — |
| 3. Show the choice and tell the window controller | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | rebuild the UiState: orientation control shows Portrait (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Receive the new display settings<br>*Interface: AppSettingsStore.display* | — | Publish the new display settings<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | — | keep Portrait in the latest display settings; not live, so the window is not touched (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. The session enters LIVE: lock the window | — | — | Receive the live state<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish isLive = true<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | build LiveWindowSpec(SENSOR_PORTRAIT, brightness 0.5) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Apply the orientation lock and the Live brightness<br>*Interface: LiveWindowAdapter.apply* | Set the orientation and the window brightness, keep the previous brightness<br>*Interface: LiveWindowAdapter.apply* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the orientation SENSOR_PORTRAIT<br>*Interface: Activity.setRequestedOrientation* | — | — | — | — | — | Lock or follow the rotation as requested<br>*Interface: Activity.setRequestedOrientation* |
| ↳ | — | — | — | Read the window attributes to remember the previous brightness<br>*Interface: Window.getAttributes* | — | — | — | — | Return the current attributes<br>*Interface: Window.getAttributes* | — |
| ↳ | — | — | — | Set the window brightness to 0.5 (default Live brightness)<br>*Interface: Window.setAttributes* | — | — | — | — | Change the brightness of the app window only<br>*Interface: Window.setAttributes* | — |
| → Output State | Orientation control shows Portrait | Orientation Portrait | Live, spec applied | — | display.orientation = PORTRAIT | — | — | — | — | Requested orientation = SENSOR_PORTRAIT |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_004

#### Sequence: LD_DisplaySettings_UC_002_SQ_004 — Lock Live Mode to portrait   (Scenario: LD_DisplaySettings_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=LiveWindowController · P6=LiveWindowAdapter · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore · P11=Window · P12=Activity
Input States: SettingsScreen = Orientation control shows Landscape; SettingsViewModel = Orientation Landscape; LiveWindowController = Not live, window unlocked; AppSettingsStore = display.orientation = LANDSCAPE; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose Portrait on the orientation control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetOrientation(PORTRAIT) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.SetOrientation(PORTRAIT) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.SetOrientation(PORTRAIT); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key orientation = PORTRAIT; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.orientation PORTRAIT |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: orientation control shows Portrait (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Orientation control shows Portrait |
| 3.3 | AppSettingsStore | LiveWindowController | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.3.1 | LiveWindowController | LiveWindowController | keep Portrait in the latest display settings; not live, so the window is not touched (internal) | — | self |  | Output: LiveWindowController = holds Portrait |
| 4 | System | LiveActivityGate | the session state changes to LIVE (owned by F10) | — | async |  | thread=Main |
| 4.1 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value true: the session is live |
| 4.1.1 | LiveWindowController | LiveWindowController | build LiveWindowSpec(SENSOR_PORTRAIT, brightness 0.5) (internal) | — | self |  | uses the latest display settings received before (INIT collector) |
| 4.1.2 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.apply(spec) | LiveWindowSpec → Unit | sync |  | thread=Main |
| 4.1.2.1 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation(requestedOrientation) | Int → Unit | sync |  | SCREEN_ORIENTATION_SENSOR_PORTRAIT: S10 stays portrait; F09 docks the panic buttons to the bottom edge by the window orientation |
| 4.1.2.2 | LiveWindowAdapter | Window | Window.getAttributes() | — → WindowManager.LayoutParams | sync |  | saves the previous screenBrightness (-1.0 = follow the system) once per session |
| 4.1.2.3 | LiveWindowAdapter | Window | Window.setAttributes(params) | WindowManager.LayoutParams → Unit | sync |  | screenBrightness = 0.5 (default Live brightness) for this window only; the system brightness setting is not touched |

##### 3.1.3.2.2 Let Live Mode Follow the Device Rotation

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_005<br>
**Description:** The user chooses Auto; when the session enters LIVE the window follows the device rotation and the system rotation lock. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | LiveWindowController | LiveWindowAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | Window | Activity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Orientation control shows Landscape | Orientation Landscape | Not live, window unlocked | — | display.orientation = LANDSCAPE | — | isLive = false | — | — | — |
| 1. Choose Auto | Capture the choice Auto and send the SetOrientation event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Store the choice | — | map the event to SettingsChange.SetOrientation(AUTO) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Request the write of the orientation Auto<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — | — |
| 3. Show the choice and tell the window controller | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | rebuild the UiState: orientation control shows Auto (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Receive the new display settings<br>*Interface: AppSettingsStore.display* | — | Publish the new display settings<br>*Interface: AppSettingsStore.display* | — | — | — | — | — |
| ↳ | — | — | keep Auto in the latest display settings; not live, so the window is not touched (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| 4. The session enters LIVE: follow the rotation | — | — | Receive the live state<br>*Interface: LiveActivityGate.isLive* | — | — | — | Publish isLive = true<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | build LiveWindowSpec(USER, brightness 0.5) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Apply the orientation lock and the Live brightness<br>*Interface: LiveWindowAdapter.apply* | Set the orientation and the window brightness, keep the previous brightness<br>*Interface: LiveWindowAdapter.apply* | — | — | — | — | — | — |
| ↳ | — | — | — | Request the orientation USER<br>*Interface: Activity.setRequestedOrientation* | — | — | — | — | — | Lock or follow the rotation as requested<br>*Interface: Activity.setRequestedOrientation* |
| ↳ | — | — | — | Read the window attributes to remember the previous brightness<br>*Interface: Window.getAttributes* | — | — | — | — | Return the current attributes<br>*Interface: Window.getAttributes* | — |
| ↳ | — | — | — | Set the window brightness to 0.5 (default Live brightness)<br>*Interface: Window.setAttributes* | — | — | — | — | Change the brightness of the app window only<br>*Interface: Window.setAttributes* | — |
| → Output State | Orientation control shows Auto | Orientation Auto | Live, spec applied | — | display.orientation = AUTO | — | — | — | — | Requested orientation = USER |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_005

#### Sequence: LD_DisplaySettings_UC_002_SQ_005 — Let Live Mode follow the device rotation   (Scenario: LD_DisplaySettings_UC_002_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=LiveWindowController · P6=LiveWindowAdapter · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore · P11=Window · P12=Activity
Input States: SettingsScreen = Orientation control shows Landscape; SettingsViewModel = Orientation Landscape; LiveWindowController = Not live, window unlocked; AppSettingsStore = display.orientation = LANDSCAPE; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose Auto on the orientation control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetOrientation(AUTO) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.SetOrientation(AUTO) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.SetOrientation(AUTO); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key orientation = AUTO; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.orientation AUTO |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: orientation control shows Auto (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Orientation control shows Auto |
| 3.3 | AppSettingsStore | LiveWindowController | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.3.1 | LiveWindowController | LiveWindowController | keep Auto in the latest display settings; not live, so the window is not touched (internal) | — | self |  | Output: LiveWindowController = holds Auto |
| 4 | System | LiveActivityGate | the session state changes to LIVE (owned by F10) | — | async |  | thread=Main |
| 4.1 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value true: the session is live |
| 4.1.1 | LiveWindowController | LiveWindowController | build LiveWindowSpec(USER, brightness 0.5) (internal) | — | self |  | uses the latest display settings received before (INIT collector) |
| 4.1.2 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.apply(spec) | LiveWindowSpec → Unit | sync |  | thread=Main |
| 4.1.2.1 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation(requestedOrientation) | Int → Unit | sync |  | SCREEN_ORIENTATION_USER: S10 follows the device rotation and obeys the system rotation lock (SRS Q7); F09 docks the panic buttons by the current window orientation |
| 4.1.2.2 | LiveWindowAdapter | Window | Window.getAttributes() | — → WindowManager.LayoutParams | sync |  | saves the previous screenBrightness (-1.0 = follow the system) once per session |
| 4.1.2.3 | LiveWindowAdapter | Window | Window.setAttributes(params) | WindowManager.LayoutParams → Unit | sync |  | screenBrightness = 0.5 (default Live brightness) for this window only; the system brightness setting is not touched |

##### 3.1.3.2.3 Turn Mirror Mode Off

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_ALTERNATE_003<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_006<br>
**Description:** The user turns mirror mode off; it is stored and S10 draws the teleprompter text unmirrored the next time it is displayed. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Mirror control shows ON | Mirror ON | S10 not displayed | display.mirror = true | — | — | — |
| 1. Turn mirror off | Capture the switch and send the SetMirror event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store the choice | — | map the event to SettingsChange.Mirror(false) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of mirror mode OFF<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the choice in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: mirror control shows OFF (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 4. Draw the text unmirrored | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds mirror OFF<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | draw the teleprompter text without the horizontal flip (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Mirror control shows OFF | Mirror OFF | Teleprompter text unmirrored | display.mirror = false | — | — | — |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_006

#### Sequence: LD_DisplaySettings_UC_002_SQ_006 — Turn mirror mode off   (Scenario: LD_DisplaySettings_UC_002_SC_ALTERNATE_003)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore
Input States: SettingsScreen = Mirror control shows ON; SettingsViewModel = Mirror ON; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.mirror = true
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | turn the mirror switch off | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetMirror(on = false) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Mirror(false) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Mirror(false); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key mirror = false; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.mirror false |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: mirror control shows OFF (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Mirror control shows OFF |
| 4 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time | — | async |  | thread=Main |
| 4.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: value read from memory, no I/O; mirror = false |
| 4.2 | TeleprompterPresenter | TeleprompterPresenter | draw the teleprompter text without the horizontal flip (internal) | — | self |  | Output: TeleprompterPresenter = text unmirrored |

##### 3.1.3.2.4 Apply the Live Brightness When the Session Enters LIVE

###### 3.1.3.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_ALTERNATE_004<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_007<br>
**Description:** The session changes from PRECHECK to LIVE; the controller applies the stored 30% to the app window and keeps the device brightness setting. Trigger: System

| Step | LiveWindowController | LiveWindowAdapter | LiveActivityGate | Window | Activity |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Holds display settings with Live brightness 0.3, window untouched | — | isLive = false (PRECHECK) | screenBrightness = -1.0 (follow the system) | — |
| 1. The session enters LIVE | Receive the live state<br>*Interface: LiveActivityGate.isLive* | — | Publish isLive = true<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | build LiveWindowSpec(USER, brightness 0.3) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Apply the orientation lock and the Live brightness<br>*Interface: LiveWindowAdapter.apply* | Set the orientation and the window brightness, keep the previous brightness<br>*Interface: LiveWindowAdapter.apply* | — | — | — |
| ↳ | — | Request the orientation USER (orientation Auto)<br>*Interface: Activity.setRequestedOrientation* | — | — | Lock or follow the rotation as requested<br>*Interface: Activity.setRequestedOrientation* |
| ↳ | — | Read the window attributes to remember the previous brightness<br>*Interface: Window.getAttributes* | — | Return the current attributes<br>*Interface: Window.getAttributes* | — |
| ↳ | — | Set the window brightness to 0.3 (30%)<br>*Interface: Window.setAttributes* | — | Change the brightness of the app window only<br>*Interface: Window.setAttributes* | — |
| → Output State | Live, spec applied | Previous brightness -1.0 saved | isLive = true | screenBrightness = 0.3 for the app window only, device brightness setting unchanged | Requested orientation = USER |

###### 3.1.3.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_007

#### Sequence: LD_DisplaySettings_UC_002_SQ_007 — Apply the Live brightness when the session enters LIVE   (Scenario: LD_DisplaySettings_UC_002_SC_ALTERNATE_004)
Participants: P1=System · P2=LiveWindowController · P3=LiveWindowAdapter · P4=LiveActivityGate · P5=Window · P6=Activity
Input States: LiveWindowController = Holds display settings with Live brightness 0.3, window untouched; LiveActivityGate = isLive = false (PRECHECK); Window = screenBrightness = -1.0 (follow the system)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: the app-level collectors of INIT are registered; S12 was opened earlier and plays no part here |
| 2 | System | LiveActivityGate | the session state changes from PRECHECK to LIVE (checklist OK or override, owned by F10) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value true: the session is live; Output: LiveActivityGate = isLive = true |
| 2.1.1 | LiveWindowController | LiveWindowController | build LiveWindowSpec(USER, brightness 0.3) (internal) | — | self |  | uses the latest display settings received before (INIT collector); Output: LiveWindowController = Live, spec applied |
| 2.1.2 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.apply(spec) | LiveWindowSpec → Unit | sync |  | thread=Main |
| 2.1.2.1 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation(requestedOrientation) | Int → Unit | sync |  | lock = USER (orientation Auto); Output: Activity = Requested orientation = USER |
| 2.1.2.2 | LiveWindowAdapter | Window | Window.getAttributes() | — → WindowManager.LayoutParams | sync |  | saves the previous screenBrightness = -1.0 (follow the system) to restore it at ENDED; Output: LiveWindowAdapter = Previous brightness -1.0 saved |
| 2.1.2.3 | LiveWindowAdapter | Window | Window.setAttributes(params) | WindowManager.LayoutParams → Unit | sync |  | screenBrightness = 0.3 (30%) for this window only; the system brightness setting is not touched; Output: Window = screenBrightness 0.3 for the app window only, device brightness setting unchanged |

##### 3.1.3.2.5 Restore the Brightness When the Session Ends

###### 3.1.3.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_002_SC_ALTERNATE_005<br>
**Sequence ID:** LD_DisplaySettings_UC_002_SQ_008<br>
**Description:** The session changes from LIVE to ENDED; the controller restores the window brightness that applied before Live Mode. Trigger: System

| Step | LiveWindowController | LiveWindowAdapter | LiveActivityGate | Window | Activity |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Live, spec applied | Previous brightness -1.0 saved | isLive = true (LIVE) | screenBrightness = 0.3 | — |
| 1. The session ends | Receive the live state<br>*Interface: LiveActivityGate.isLive* | — | Publish isLive = false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | build the release: orientation UNSPECIFIED, brightness back to the saved value (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Restore the orientation and the window brightness<br>*Interface: LiveWindowAdapter.restore* | Give back the values saved by apply<br>*Interface: LiveWindowAdapter.restore* | — | — | — |
| ↳ | — | Release the orientation lock<br>*Interface: Activity.setRequestedOrientation* | — | — | Follow the device again<br>*Interface: Activity.setRequestedOrientation* |
| ↳ | — | Set the window brightness back to -1.0 (follow the system)<br>*Interface: Window.setAttributes* | — | Restore the brightness of the app window<br>*Interface: Window.setAttributes* | — |
| → Output State | Not live, window released | Saved brightness consumed | isLive = false | screenBrightness = -1.0, the value before Live Mode | Requested orientation = UNSPECIFIED |

###### 3.1.3.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_002_SQ_008

#### Sequence: LD_DisplaySettings_UC_002_SQ_008 — Restore the brightness when the session ends   (Scenario: LD_DisplaySettings_UC_002_SC_ALTERNATE_005)
Participants: P1=System · P2=LiveWindowController · P3=LiveWindowAdapter · P4=LiveActivityGate · P5=Window · P6=Activity
Input States: LiveWindowController = Live, spec applied; LiveWindowAdapter = Previous brightness -1.0 saved; LiveActivityGate = isLive = true (LIVE); Window = screenBrightness = 0.3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: the app-level collectors of INIT are registered; S12 was opened earlier and plays no part here |
| 2 | System | LiveActivityGate | the session state changes from LIVE to ENDED (end of session or Free limit of 30 minutes, owned by F10) | — | async |  | Trigger: System; thread=Main |
| 2.1 | LiveActivityGate | LiveWindowController | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value false: the session ended; Output: LiveActivityGate = isLive = false |
| 2.1.1 | LiveWindowController | LiveWindowController | build the release: orientation UNSPECIFIED, brightness back to the saved value (internal) | — | self |  | Output: LiveWindowController = Not live, window released |
| 2.1.2 | LiveWindowController | LiveWindowAdapter | LiveWindowAdapter.restore() | — → Unit | sync |  | thread=Main |
| 2.1.2.1 | LiveWindowAdapter | Activity | Activity.setRequestedOrientation(requestedOrientation) | Int → Unit | sync |  | lock = UNSPECIFIED (released); Output: Activity = Requested orientation = UNSPECIFIED |
| 2.1.2.2 | LiveWindowAdapter | Window | Window.setAttributes(params) | WindowManager.LayoutParams → Unit | sync |  | screenBrightness = -1.0 (follow the system) (saved by apply); Output: Window = screenBrightness -1.0, the value before Live Mode; LiveWindowAdapter = Saved brightness consumed |

#### 3.1.3.3 Edge Scenario

*None defined.*

#### 3.1.3.4 Exception Scenario

*None defined.*

---

### 3.1.4 DisplaySettings – Apply Live Display Standards

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DisplaySettings_UC_003<br>
**Description:** The SW shall render Live Mode in the Pure Black theme with the required colors, font, touch targets and no large white component, and shall limit every flashing visual effect of the app to 3 flashes per second or fewer.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Render Live Mode in the Pure Black Theme

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_DisplaySettings_UC_003_SQ_001<br>
**Description:** S10 is wrapped in the Pure Black theme; the tokens come from one place, so the background, the text roles, the font and the touch targets follow the standard. Trigger: System

| Step | AppThemeHost | LiveScreen | AppearanceViewModel | LiveDisplayStandards |
| --- | --- | --- | --- | --- | --- |
| Input State | Root theme active (app theme of the other screens) | Session LIVE, S10 about to be drawn | — | Constants, no state |
| 1. Wrap S10 in the Pure Black theme | Open the Pure Black theme for the content of S10<br>*Interface: AppThemeHost.PureBlackTheme* | Wrap the content of S10 in the Pure Black theme<br>*Interface: AppThemeHost.PureBlackTheme* | — | — |
| 2. Read the tokens | Ask for the Pure Black tokens of the current AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Return the AppearanceState; its liveTokens are the constants of the Domain object<br>*Interface: AppearanceViewModel.appearance* | — |
| ↳ | — | — | Ask for the tokens when the state is built (constants, no I/O)<br>*Interface: LiveDisplayStandards.tokens* | Return the colors, the font family and the touch target size<br>*Interface: LiveDisplayStandards.tokens* |
| ↳ | provide the tokens to the content of S10: background #000000, primary text #FFFFFF, read token #9CA3AF (no line already read is drawn on S10, PROP-03/U3), accent #FBBF24, danger text #FF6B6B, information #60A5FA; #DC2626 only for borders, stripes and fills without text; bold sans-serif font with Vietnamese diacritics; touch target 64 dp; no component with a #FFFFFF fill (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Pure Black active for S10 | S10 drawn with the Pure Black tokens, touch targets of 64 dp or more | AppearanceState unchanged, liveTokens present | Tokens returned, unchanged |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_003_SQ_001

#### Sequence: LD_DisplaySettings_UC_003_SQ_001 — Render Live Mode in the Pure Black theme   (Scenario: LD_DisplaySettings_UC_003_SC_MAIN_001)
Participants: P1=System · P2=AppThemeHost · P3=LiveScreen · P4=AppearanceViewModel · P5=LiveDisplayStandards
Input States: AppThemeHost = Root theme active (app theme of the other screens); LiveScreen = Session LIVE, S10 about to be drawn; LiveDisplayStandards = Constants, no state; AppearanceViewModel = Ready, AppearanceState holds liveTokens
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveScreen | Live Mode (S10) is displayed while the session is LIVE | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveScreen | AppThemeHost | AppThemeHost.PureBlackTheme(content) | UiContent → Unit | sync |  | thread=Main; the light or dark app theme and the chosen palette are not used for S10 (A-F14-128) |
| 1.1.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | only the field liveTokens is read: the dark flag and the palette of the app theme are not used (A-F14-128, A-F14-205); no I/O |
| 1.1.1.1 | AppearanceViewModel | LiveDisplayStandards | LiveDisplayStandards.tokens() | — → LiveTokens | sync |  | pure function over constants, no I/O; evaluated when the AppearanceState is built (INIT 2.2.1.5) and for each new state |
| 1.1.2 | AppThemeHost | AppThemeHost | provide the tokens to the content of S10: background #000000, primary text #FFFFFF, read token #9CA3AF (no line already read is drawn on S10, PROP-03/U3), accent #FBBF24, danger text #FF6B6B, information #60A5FA; #DC2626 only for borders, stripes and fills without text; bold sans-serif font with Vietnamese diacritics; touch target 64 dp; no component with a #FFFFFF fill (internal) | — | self |  | Output: AppThemeHost = Pure Black active; the contrast ratios are 21.00, 8.27, 12.58, 7.57 and 8.26 against #000000 (7:1 or more), and 4.35 for #DC2626 (borders and fills without text, 3:1) |

#### 3.1.4.2 Alternate Scenario

##### 3.1.4.2.1 Limit Any Flashing Effect to 3 Flashes per Second

###### 3.1.4.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_003_SQ_002<br>
**Description:** A feature asks for a flashing effect at a rate above the limit; the single schedule function returns at most 3 flashes per second and the effect uses it. Trigger: System

| Step | GuardianPresenter | LiveDisplayStandards |
| --- | --- | --- | --- |
| Input State | Pane state without a flash schedule | Limit = 3 flashes per second, constant |
| 1. Ask for the flash schedule | Ask for the schedule of 5 flashes per second over 3000 ms<br>*Interface: LiveDisplayStandards.flashSchedule* | Return the schedule limited to 3 flashes per second<br>*Interface: LiveDisplayStandards.flashSchedule* |
| 2. Limit the rate | — | compare the requested rate 5 with the limit 3 (internal)<br>*Interface: Not needed* |
| ↳ | — | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9): the period is 1000000 / 3 rounded up (internal)<br>*Interface: Not needed* |
| ↳ | — | return the requested rate unchanged (internal)<br>*Interface: Not needed* |
| 3. Put the schedule in the pane state | put the schedule in the AlertUiState; AlertOverlay draws 9 flashes in 3 seconds, 1 flash every 333.334 ms; never more than 3 flashes in any 1-second window (internal)<br>*Interface: Not needed* | — |
| → Output State | AlertUiState holds 9 flashes in 3 s, 3 flashes per second | Schedule limited to 3 per second |

###### 3.1.4.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_003_SQ_002

#### Sequence: LD_DisplaySettings_UC_003_SQ_002 — Limit any flashing effect to 3 flashes per second   (Scenario: LD_DisplaySettings_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=GuardianPresenter · P3=LiveDisplayStandards
Input States: LiveDisplayStandards = Limit = 3 flashes per second, constant; GuardianPresenter = Pane state without a flash schedule
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianPresenter | a feature starts a flashing effect (for example the red border of a severity 3 alert) requested at 5 flashes per second for 3 seconds (the presenter of the Guardian pane builds the red border state) | — | async |  | Trigger: System; thread=Main |
| 1.1 | GuardianPresenter | LiveDisplayStandards | LiveDisplayStandards.flashSchedule(requestedPerSecond, durationMs) | Int, Long → FlashSchedule | sync |  | requestedPerSecond = 5, durationMs = 3000; pure function, no I/O (A-F14-129) |
| 1.1.1 | LiveDisplayStandards | LiveDisplayStandards | compare the requested rate 5 with the limit 3 (internal) | — | self | alt [requested rate is greater than 3] |  |
| 1.1.1.1 | LiveDisplayStandards | LiveDisplayStandards | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9) (internal) | — | self |  | min(5, 3) = 3 flashes per second; periodMicros = ceil(1000000 / 3) so that 3 periods last more than 1 second (A-F14-215) |
| 1.1.1.2 | — | — | — | — | — | else [requested rate is 3 or fewer] | see EDGE_001 |
| 1.1.1.3 | LiveDisplayStandards | LiveDisplayStandards | return the requested rate unchanged (internal) | — | self |  |  |
| 1.1.1.4 | — | — | — | — | — | end |  |
| 1.2 | GuardianPresenter | GuardianPresenter | put the schedule in the AlertUiState: AlertOverlay draws 9 flashes in 3 seconds, 1 flash every 333.334 ms; never more than 3 flashes in any 1-second window (internal) | — | self |  | Output: GuardianPresenter = 9 flashes in 3 s, 3 flashes per second in the AlertUiState; every other flashing effect of S01 to S14 asks the same function (Q-des-F14-04) |

#### 3.1.4.3 Edge Scenario

##### 3.1.4.3.1 Keep a Flashing Effect at Exactly 3 Flashes per Second

###### 3.1.4.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_003_SC_EDGE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_003_SQ_003<br>
**Description:** A feature asks for exactly 3 flashes per second for 3 seconds; the schedule keeps the rate and gives 9 flashes. Trigger: System

| Step | GuardianPresenter | LiveDisplayStandards |
| --- | --- | --- | --- |
| Input State | Pane state without a flash schedule | Limit = 3 flashes per second, constant |
| 1. Ask for the flash schedule | Ask for the schedule of 3 flashes per second over 3000 ms<br>*Interface: LiveDisplayStandards.flashSchedule* | Return the schedule; 3 is the upper limit and is allowed<br>*Interface: LiveDisplayStandards.flashSchedule* |
| 2. Keep the rate | — | compare the requested rate 3 with the limit 3 (internal)<br>*Interface: Not needed* |
| ↳ | — | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9) (internal)<br>*Interface: Not needed* |
| ↳ | — | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9): the rate is not reduced (internal)<br>*Interface: Not needed* |
| 3. Put the schedule in the pane state | put the schedule in the AlertUiState; AlertOverlay draws 9 flashes in 3 seconds, exactly 3 in every 1-second window (internal)<br>*Interface: Not needed* | — |
| → Output State | AlertUiState holds 9 flashes in 3 s, 3 per second | Rate kept at 3 per second |

###### 3.1.4.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_003_SQ_003

#### Sequence: LD_DisplaySettings_UC_003_SQ_003 — Keep a flashing effect at exactly 3 flashes per second   (Scenario: LD_DisplaySettings_UC_003_SC_EDGE_001)
Participants: P1=System · P2=GuardianPresenter · P3=LiveDisplayStandards
Input States: GuardianPresenter = Pane state without a flash schedule; LiveDisplayStandards = Limit = 3 flashes per second, constant
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianPresenter | a feature starts a flashing effect on S10 requested at 3 flashes per second for 3 seconds | — | async |  | Trigger: System; thread=Main |
| 1.1 | GuardianPresenter | LiveDisplayStandards | LiveDisplayStandards.flashSchedule(requestedPerSecond, durationMs) | Int, Long → FlashSchedule | sync |  | requestedPerSecond = 3, durationMs = 3000; pure function, no I/O |
| 1.1.1 | LiveDisplayStandards | LiveDisplayStandards | compare the requested rate 3 with the limit 3 (internal) | — | self | alt [requested rate is greater than 3] |  |
| 1.1.1.1 | LiveDisplayStandards | LiveDisplayStandards | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9) (internal) | — | self |  |  |
| 1.1.1.2 | — | — | — | — | — | else [requested rate is 3 or fewer] | taken: 3 is not above the limit |
| 1.1.1.3 | LiveDisplayStandards | LiveDisplayStandards | return FlashSchedule(flashesPerSecond = 3, periodMicros = 333334, count = 9): the rate is not reduced (internal) | — | self |  | 9 flashes = 3 flashes per second x 3 seconds |
| 1.1.1.4 | — | — | — | — | — | end |  |
| 1.2 | GuardianPresenter | GuardianPresenter | put the schedule in the AlertUiState: AlertOverlay draws 9 flashes in 3 seconds, exactly 3 in every 1-second window (internal) | — | self |  | Output: GuardianPresenter = 9 flashes in 3 s in the AlertUiState |

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 DisplaySettings – Show the S12 Sections in the Fixed Order

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DisplaySettings_UC_005<br>
**Description:** The SW shall display the sections of S12 in the fixed top-to-bottom order "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng", showing only the sections that the installed release provides.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Display the Sections of the MVP Release in the Fixed Order

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_005_SC_MAIN_001<br>
**Sequence ID:** LD_DisplaySettings_UC_005_SQ_001<br>
**Description:** S12 shows "Tài khoản", "Giao diện", "Quyền riêng tư" and "Về ứng dụng" in this order; the account content comes from F01. Trigger: Touch

| Step | SettingsScreen | AccountSectionSlot | AppNavHost | SettingsViewModel | SettingsSectionPlanner | AuthRepository | EntitlementRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | F01 content available | — | Not created | Release = MVP | — | — |
| 1. Open S12 | Collect the UiState of S12<br>*Interface: SettingsViewModel.uiState* | — | — | Create the ViewModel and provide the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | — | — | — | Ask for the sections of the installed release<br>*Interface: SettingsSectionPlanner.sections* | Return the sections of the release in the fixed order<br>*Interface: SettingsSectionPlanner.sections* | — | — |
| ↳ | — | — | — | — | keep, from the 8 rows of the fixed table, the rows of the release: "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng" (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | Read the sign-in state for the account section<br>*Interface: AuthRepository.authState* | — | Return the AuthState StateFlow<br>*Interface: AuthRepository.authState* | — |
| ↳ | — | — | — | Read the plan for the account section<br>*Interface: EntitlementRepository.current* | — | — | Return the Entitlement StateFlow<br>*Interface: EntitlementRepository.current* |
| ↳ | — | — | — | build the SettingsUiState with the sections in the order of the planner the AccountSectionInput and the plan row "Gói của tôi" with the plan label of the Entitlement (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | Publish the UiState with the ordered sections<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| 2. Draw the headings and the hosted contents | draw the headings top to bottom in the order of the UiState; no heading and no placeholder for a section of a later release (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Draw the section "Tài khoản" inside its slot<br>*Interface: AccountSectionSlot.Content* | Draw the content of the section "Tài khoản" from the read-only inputs<br>*Interface: AccountSectionSlot.Content* | — | — | — | — | — |
| ↳ | Draw the section "Quyền riêng tư" inside its slot<br>*Interface: AccountSectionSlot.Content* | Draw the content of the section "Quyền riêng tư" from the read-only inputs<br>*Interface: AccountSectionSlot.Content* | — | — | — | — | — |
| ↳ | draw the row "Gói của tôi" below the account section with the plan label of the Entitlement; the row is not a section and has no heading (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Open the plan screen from the row "Gói của tôi" | Capture the choice of the row and send the OpenPlan event<br>*Interface: SettingsViewModel.onEvent* | — | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| ↳ | — | — | — | build the effect Navigate("plan", null); no read and no write of the plan (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive the effect<br>*Interface: SettingsViewModel.effects* | — | — | Emit the Navigate effect<br>*Interface: SettingsViewModel.effects* | — | — | — |
| ↳ | Perform the Navigate effect<br>*Interface: AppNavHost.navigate* | — | Go to the route of S13 (plan)<br>*Interface: AppNavHost.navigate* | — | — | — | — |
| ↳ | — | — | show S13 (plan): S12 stays below it on the back stack (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | 4 headings in the fixed order, "Tài khoản" first, 0 placeholders; the row "Gói của tôi" below the account section | Draws the 2 hosted sections | S13 (plan) shown after the choice of the row | Ready, 4 sections | Returned 4 sections of the MVP | — | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_005_SQ_001

#### Sequence: LD_DisplaySettings_UC_005_SQ_001 — Show the 4 sections of the MVP release   (Scenario: LD_DisplaySettings_UC_005_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=AccountSectionSlot · P4=AppNavHost · P5=SettingsViewModel · P6=SettingsSectionPlanner · P7=AuthRepository · P8=EntitlementRepository
Input States: SettingsScreen = S12 not displayed; AccountSectionSlot = F01 content available; SettingsViewModel = Not created; SettingsSectionPlanner = Release = MVP; AppNavHost = Showing S12 once opened
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: app started, appearance collectors registered |
| 2 | User | SettingsScreen | open Cài đặt (S12) from the app navigation | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.uiState() | — → StateFlow<SettingsUiState> | sync |  | collector registered (architectural subscription); the ViewModel of S12 is created |
| 2.1.1 | SettingsViewModel | SettingsSectionPlanner | SettingsSectionPlanner.sections(release) | ReleaseTier → List<SettingsSection> | sync |  | ReleaseTier.MVP, a compile-time constant (A-F14-130) |
| 2.1.1.1 | SettingsSectionPlanner | SettingsSectionPlanner | keep, from the 8 rows of the fixed table, the rows of the release: "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng" (internal) | — | self |  | Output: SettingsSectionPlanner = "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng" |
| 2.1.2 | SettingsViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value read for the account section; read-only input for F01 |
| 2.1.3 | SettingsViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | value read for the account section; read-only input for F01 |
| 2.1.4 | SettingsViewModel | SettingsViewModel | build the SettingsUiState with the sections in the order of the planner the AccountSectionInput and the plan row "Gói của tôi" with the plan label of the Entitlement (internal) | — | self |  | Output: SettingsViewModel = Ready |
| 2.1.5 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.5.1 | SettingsScreen | SettingsScreen | draw the headings top to bottom in the order of the UiState; no heading and no placeholder for a section of a later release (internal) | — | self |  | Output: SettingsScreen = "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng" |
| 2.1.5.2 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content(section, input) | SectionId, AccountSectionInput → Unit | sync |  | first heading (position 1 of 4); content owned by F01 |
| 2.1.5.3 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content(section, input) | SectionId, AccountSectionInput → Unit | sync |  | third heading; content owned by F01 |
| 2.1.5.4 | SettingsScreen | SettingsScreen | draw the row "Gói của tôi" below the account section with the plan label of the Entitlement; the row is not a section and has no heading (internal) | — | self |  | A-F14-206, A-SP-53; Output: SettingsScreen = row "Gói của tôi" shown below the account section |
| 3 | User | SettingsScreen | choose the row "Gói của tôi" | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenPlan |
| 3.1.1 | SettingsViewModel | SettingsViewModel | build the effect Navigate("plan", null); no read and no write of the plan (internal) | — | self |  | A-F14-206 |
| 3.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; Navigate(route = "plan", sessionId = null) |
| 3.1.2.1 | SettingsScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null (route of section 5 of the registry, A-SP-53) |
| 3.1.2.1.1 | AppNavHost | AppNavHost | show S13 (plan): S12 stays below it on the back stack (internal) | — | self |  | Output: AppNavHost = S13 shown, S12 on the back stack |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Display the Eight Sections in the Fixed Order (Release P2)

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_005_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_005_SQ_002<br>
**Description:** S12 shows the 8 sections in the fixed order, "Tài khoản" first and "Về ứng dụng" last. Trigger: Touch

| Step | SettingsScreen | AccountSectionSlot | AppNavHost | SettingsViewModel | SettingsSectionPlanner | AuthRepository | EntitlementRepository |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | F01 content available | — | Not created | Release = P2 | — | — |
| 1. Open S12 | Collect the UiState of S12<br>*Interface: SettingsViewModel.uiState* | — | — | Create the ViewModel and provide the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | — | — | — | Ask for the sections of the installed release<br>*Interface: SettingsSectionPlanner.sections* | Return the sections of the release in the fixed order<br>*Interface: SettingsSectionPlanner.sections* | — | — |
| ↳ | — | — | — | — | keep, from the 8 rows of the fixed table, the rows of the release: "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng" (internal)<br>*Interface: Not needed* | — | — |
| ↳ | — | — | — | Read the sign-in state for the account section<br>*Interface: AuthRepository.authState* | — | Return the AuthState StateFlow<br>*Interface: AuthRepository.authState* | — |
| ↳ | — | — | — | Read the plan for the account section<br>*Interface: EntitlementRepository.current* | — | — | Return the Entitlement StateFlow<br>*Interface: EntitlementRepository.current* |
| ↳ | — | — | — | build the SettingsUiState with the sections in the order of the planner the AccountSectionInput and the plan row "Gói của tôi" with the plan label of the Entitlement (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | Publish the UiState with the ordered sections<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| 2. Draw the headings and the hosted contents | draw the headings top to bottom in the order of the UiState; no heading and no placeholder for a section of a later release (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Draw the section "Tài khoản" inside its slot<br>*Interface: AccountSectionSlot.Content* | Draw the content of the section "Tài khoản" from the read-only inputs<br>*Interface: AccountSectionSlot.Content* | — | — | — | — | — |
| ↳ | Draw the section "Dữ liệu của tôi" inside its slot<br>*Interface: AccountSectionSlot.Content* | Draw the content of the section "Dữ liệu của tôi" from the read-only inputs<br>*Interface: AccountSectionSlot.Content* | — | — | — | — | — |
| ↳ | Draw the section "Quyền riêng tư" inside its slot<br>*Interface: AccountSectionSlot.Content* | Draw the content of the section "Quyền riêng tư" from the read-only inputs<br>*Interface: AccountSectionSlot.Content* | — | — | — | — | — |
| ↳ | draw the row "Gói của tôi" below the account section with the plan label of the Entitlement; the row is not a section and has no heading (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 3. Open the plan screen from the row "Gói của tôi" | Capture the choice of the row and send the OpenPlan event<br>*Interface: SettingsViewModel.onEvent* | — | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| ↳ | — | — | — | build the effect Navigate("plan", null); no read and no write of the plan (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Receive the effect<br>*Interface: SettingsViewModel.effects* | — | — | Emit the Navigate effect<br>*Interface: SettingsViewModel.effects* | — | — | — |
| ↳ | Perform the Navigate effect<br>*Interface: AppNavHost.navigate* | — | Go to the route of S13 (plan)<br>*Interface: AppNavHost.navigate* | — | — | — | — |
| ↳ | — | — | show S13 (plan): S12 stays below it on the back stack (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | 8 headings in the fixed order, "Tài khoản" first and "Về ứng dụng" last; the row "Gói của tôi" below the account section | Draws the 3 hosted sections | S13 (plan) shown after the choice of the row | Ready, 8 sections | Returned 8 sections of P2 | — | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_005_SQ_002

#### Sequence: LD_DisplaySettings_UC_005_SQ_002 — Show the 8 sections of the P2 release   (Scenario: LD_DisplaySettings_UC_005_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=AccountSectionSlot · P4=AppNavHost · P5=SettingsViewModel · P6=SettingsSectionPlanner · P7=AuthRepository · P8=EntitlementRepository
Input States: SettingsScreen = S12 not displayed; AccountSectionSlot = F01 content available; SettingsViewModel = Not created; SettingsSectionPlanner = Release = P2; AppNavHost = Showing S12 once opened
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: app started, appearance collectors registered |
| 2 | User | SettingsScreen | open Cài đặt (S12) from the app navigation | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.uiState() | — → StateFlow<SettingsUiState> | sync |  | collector registered (architectural subscription); the ViewModel of S12 is created |
| 2.1.1 | SettingsViewModel | SettingsSectionPlanner | SettingsSectionPlanner.sections(release) | ReleaseTier → List<SettingsSection> | sync |  | ReleaseTier.P2, a compile-time constant (A-F14-130) |
| 2.1.1.1 | SettingsSectionPlanner | SettingsSectionPlanner | keep, from the 8 rows of the fixed table, the rows of the release: "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng" (internal) | — | self |  | Output: SettingsSectionPlanner = "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng" |
| 2.1.2 | SettingsViewModel | AuthRepository | AuthRepository.authState() | — → StateFlow<AuthState> | sync |  | value read for the account section; read-only input for F01 |
| 2.1.3 | SettingsViewModel | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | value read for the account section; read-only input for F01 |
| 2.1.4 | SettingsViewModel | SettingsViewModel | build the SettingsUiState with the sections in the order of the planner the AccountSectionInput and the plan row "Gói của tôi" with the plan label of the Entitlement (internal) | — | self |  | Output: SettingsViewModel = Ready |
| 2.1.5 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.5.1 | SettingsScreen | SettingsScreen | draw the headings top to bottom in the order of the UiState; no heading and no placeholder for a section of a later release (internal) | — | self |  | Output: SettingsScreen = "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng" |
| 2.1.5.2 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content(section, input) | SectionId, AccountSectionInput → Unit | sync |  | first heading (position 1 of 8); content owned by F01 |
| 2.1.5.3 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content(section, input) | SectionId, AccountSectionInput → Unit | sync |  | sixth heading; content owned by F01 |
| 2.1.5.4 | SettingsScreen | AccountSectionSlot | AccountSectionSlot.Content(section, input) | SectionId, AccountSectionInput → Unit | sync |  | seventh heading; content owned by F01 |
| 2.1.5.5 | SettingsScreen | SettingsScreen | draw the row "Gói của tôi" below the account section with the plan label of the Entitlement; the row is not a section and has no heading (internal) | — | self |  | A-F14-206, A-SP-53; Output: SettingsScreen = row "Gói của tôi" shown below the account section |
| 3 | User | SettingsScreen | choose the row "Gói của tôi" | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenPlan |
| 3.1.1 | SettingsViewModel | SettingsViewModel | build the effect Navigate("plan", null); no read and no write of the plan (internal) | — | self |  | A-F14-206 |
| 3.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; Navigate(route = "plan", sessionId = null) |
| 3.1.2.1 | SettingsScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = plan, sessionId = null (route of section 5 of the registry, A-SP-53) |
| 3.1.2.1.1 | AppNavHost | AppNavHost | show S13 (plan): S12 stays below it on the back stack (internal) | — | self |  | Output: AppNavHost = S13 shown, S12 on the back stack |

#### 3.1.5.3 Edge Scenario

*None defined.*

#### 3.1.5.4 Exception Scenario

*None defined.*

---

### 3.1.6 DisplaySettings – Choose the Teleprompter Text Color and Line Spacing

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_DisplaySettings_UC_004<br>
**Description:** The SW shall let the user choose the main text color of the teleprompter ("Trắng", "Vàng nhạt" or "Xanh lá nhạt") and the line spacing ("Gọn", "Vừa" or "Rộng") in the section "Giao diện" of S12, and shall apply them to Live Mode (S10) from its next display with the sentences already read staying dimmer than the main text.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Choose a Pale Yellow Main Text Color and a Wide Line Spacing

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_004_SC_MAIN_001<br>
**Sequence ID:** LD_DisplaySettings_UC_004_SQ_001<br>
**Description:** The user chooses "Vàng nhạt" and "Rộng"; both are stored on the device and S10 uses them from its next display. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Controls show Trắng and Vừa | Color Trắng, spacing Vừa | S10 not displayed | display.teleprompterTextColor = null (default #FFFFFF), lineSpacing = 1.3 | — | — | — |
| 1. Choose "Vàng nhạt" (#FFF59D) | Capture the choice Vàng nhạt and send the SetTextColor event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store "Vàng nhạt" (#FFF59D) | — | map the event to SettingsChange.TeleprompterColor(#FFF59D) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the color #FFF59D<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show "Vàng nhạt" (#FFF59D) in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: color Vàng nhạt selected (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 4. Choose "Rộng" (1.6) | Capture the choice Rộng and send the SetLineSpacing event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 5. Store "Rộng" (1.6) | — | map the event to SettingsChange.LineSpacing(1.6) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the line spacing 1.6<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 6. Show "Rộng" (1.6) in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: line spacing Rộng selected (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 7. Draw S10 the next time it is displayed | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds the color and the line spacing<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | draw the script in #FFF59D with the line spacing 1.6; the lines already read are scrolled out of view (PROP-03/U3) (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Controls show Vàng nhạt and Rộng | Color Vàng nhạt, spacing Rộng | Draws #FFF59D with spacing 1.6, no read line shown | display.teleprompterTextColor = #FFF59D, lineSpacing = 1.6, both on the device only, kept after restart | — | — | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_004_SQ_001

#### Sequence: LD_DisplaySettings_UC_004_SQ_001 — Choose a pale yellow text color and a wide line spacing   (Scenario: LD_DisplaySettings_UC_004_SC_MAIN_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore
Input States: SettingsScreen = Controls show Trắng and Vừa; SettingsViewModel = Color Trắng, spacing Vừa; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.teleprompterTextColor = null (default #FFFFFF), lineSpacing = 1.3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Vàng nhạt" (#FFF59D) in the section "Giao diện" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTextColor(argb = #FFF59D) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TeleprompterColor(#FFF59D) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TeleprompterColor(#FFF59D); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key text_color = #FFF59D; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.teleprompterTextColor #FFF59D |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: color Vàng nhạt selected (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Vàng nhạt selected |
| 4 | User | SettingsScreen | choose "Rộng" (1.6) in the section "Giao diện" | — | async |  | thread=Main |
| 4.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetLineSpacing(value = 1.6) |
| 4.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.LineSpacing(1.6) (internal) | — | self |  |  |
| 4.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.LineSpacing(1.6); main-safe |
| 4.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 4.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 4.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key line_spacing = 1.6; kept after a restart (reloaded by INIT) |
| 5 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 5.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.lineSpacing 1.6 |
| 5.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 5.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: line spacing Rộng selected (internal) | — | self |  |  |
| 5.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Rộng selected |
| 6 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time (new session) | — | async |  | thread=Main |
| 6.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: the value is read from memory, no I/O; color #FFF59D, line spacing 1.6 |
| 6.2 | TeleprompterPresenter | TeleprompterPresenter | draw the script in #FFF59D with the line spacing 1.6; the lines already read are scrolled out of view (PROP-03/U3) (internal) | — | self |  | Output: TeleprompterPresenter = #FFF59D, line spacing 1.6 |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Choose a Pale Green Main Text Color and a Tight Line Spacing

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_004_SC_ALTERNATE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_004_SQ_002<br>
**Description:** The user chooses "Xanh lá nhạt" and "Gọn"; both are stored and S10 uses them from its next display. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Controls show Trắng and Vừa | Color Trắng, spacing Vừa | S10 not displayed | display.teleprompterTextColor = null (default #FFFFFF), lineSpacing = 1.3 | — | — | — |
| 1. Choose "Xanh lá nhạt" (#A5D6A7) | Capture the choice Xanh lá nhạt and send the SetTextColor event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Store "Xanh lá nhạt" (#A5D6A7) | — | map the event to SettingsChange.TeleprompterColor(#A5D6A7) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the color #A5D6A7<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show "Xanh lá nhạt" (#A5D6A7) in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: color Xanh lá nhạt selected (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 4. Choose "Gọn" (1.0) | Capture the choice Gọn and send the SetLineSpacing event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 5. Store "Gọn" (1.0) | — | map the event to SettingsChange.LineSpacing(1.0) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the write of the line spacing 1.0<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 6. Show "Gọn" (1.0) in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.display* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | rebuild the UiState: line spacing Gọn selected (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — |
| 7. Draw S10 the next time it is displayed | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds the color and the line spacing<br>*Interface: AppSettingsStore.display* | — | — | — |
| ↳ | — | — | draw the script in #A5D6A7 with the line spacing 1.0; the lines already read are scrolled out of view (PROP-03/U3) (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Controls show Xanh lá nhạt and Gọn | Color Xanh lá nhạt, spacing Gọn | Draws #A5D6A7 with spacing 1.0, no read line shown | display.teleprompterTextColor = #A5D6A7, lineSpacing = 1.0, kept after restart | — | — | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_004_SQ_002

#### Sequence: LD_DisplaySettings_UC_004_SQ_002 — Choose a pale green text color and a tight line spacing   (Scenario: LD_DisplaySettings_UC_004_SC_ALTERNATE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore
Input States: SettingsScreen = Controls show Trắng and Vừa; SettingsViewModel = Color Trắng, spacing Vừa; TeleprompterPresenter = S10 not displayed; AppSettingsStore = display.teleprompterTextColor = null (default #FFFFFF), lineSpacing = 1.3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Xanh lá nhạt" (#A5D6A7) in the section "Giao diện" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTextColor(argb = #A5D6A7) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TeleprompterColor(#A5D6A7) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TeleprompterColor(#A5D6A7); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key text_color = #A5D6A7; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.teleprompterTextColor #A5D6A7 |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: color Xanh lá nhạt selected (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Xanh lá nhạt selected |
| 4 | User | SettingsScreen | choose "Gọn" (1.0) in the section "Giao diện" | — | async |  | thread=Main |
| 4.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetLineSpacing(value = 1.0) |
| 4.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.LineSpacing(1.0) (internal) | — | self |  |  |
| 4.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.LineSpacing(1.0); main-safe |
| 4.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 4.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 4.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key line_spacing = 1.0; kept after a restart (reloaded by INIT) |
| 5 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 5.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = display.lineSpacing 1.0 |
| 5.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.display() | — → DisplaySettings | async |  | thread=Main |
| 5.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: line spacing Gọn selected (internal) | — | self |  |  |
| 5.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Gọn selected |
| 6 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time (new session) | — | async |  | thread=Main |
| 6.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: the value is read from memory, no I/O; color #A5D6A7, line spacing 1.0 |
| 6.2 | TeleprompterPresenter | TeleprompterPresenter | draw the script in #A5D6A7 with the line spacing 1.0; the lines already read are scrolled out of view (PROP-03/U3) (internal) | — | self |  | Output: TeleprompterPresenter = #A5D6A7, line spacing 1.0 |

#### 3.1.6.3 Edge Scenario

##### 3.1.6.3.1 Use the White Text Color and the Medium Line Spacing When Nothing Is Chosen

###### 3.1.6.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_DisplaySettings_UC_004_SC_EDGE_001<br>
**Sequence ID:** LD_DisplaySettings_UC_004_SQ_003<br>
**Description:** The user opens the section "Giao diện" with no stored value; S12 shows Trắng and Vừa, S10 receives the defaults and nothing is written. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | TeleprompterPresenter | AppSettingsStore |
| --- | --- | --- | --- | --- | --- |
| Input State | S12 displayed, section not opened | Ready | S10 not displayed | text_color and line_spacing absent |
| 1. Open the section "Giao diện" | Send the OpenSection event<br>*Interface: SettingsViewModel.onEvent* | Receive the event; no SettingsChange is created<br>*Interface: SettingsViewModel.onEvent* | — | — |
| ↳ | — | Read the display settings<br>*Interface: AppSettingsStore.display* | — | Return the StateFlow whose value holds the defaults<br>*Interface: AppSettingsStore.display* |
| ↳ | — | rebuild the UiState: selected color Trắng (#FFFFFF), selected line spacing Vừa (1.3), exactly 1 of each selected (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Render the controls from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the defaults<br>*Interface: SettingsViewModel.uiState* | — | — |
| ↳ | show Trắng and Vừa selected (internal)<br>*Interface: Not needed* | — | — | — |
| 2. Draw S10 the next time it is displayed | — | — | Read the display settings of S10<br>*Interface: AppSettingsStore.display* | Return the StateFlow whose value holds the color and the line spacing<br>*Interface: AppSettingsStore.display* |
| ↳ | — | — | draw the script in #FFFFFF with the line spacing 1.3; the lines already read are scrolled out of view (PROP-03/U3) (internal)<br>*Interface: Not needed* | — |
| → Output State | Trắng and Vừa selected, 1 of each | Defaults shown | Draws #FFFFFF with spacing 1.3 | 0 values written, keys still absent |

###### 3.1.6.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_DisplaySettings_UC_004_SQ_003

#### Sequence: LD_DisplaySettings_UC_004_SQ_003 — Use the defaults when nothing is chosen   (Scenario: LD_DisplaySettings_UC_004_SC_EDGE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=TeleprompterPresenter · P6=AppSettingsStore
Input States: SettingsScreen = S12 displayed, section not opened; SettingsViewModel = Ready; TeleprompterPresenter = S10 not displayed; AppSettingsStore = text_color and line_spacing absent
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | open the section "Giao diện" of S12 | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenSection(APPEARANCE) |
| 2.1.1 | SettingsViewModel | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | value read from memory: absent keys give the defaults, color null (#FFFFFF) and line spacing 1.3; 0 calls to update, so 0 values are written (A-F14-123) |
| 2.1.2 | SettingsViewModel | SettingsViewModel | rebuild the UiState: selected color Trắng (#FFFFFF), selected line spacing Vừa (1.3), exactly 1 of each selected (internal) | — | self |  | Output: SettingsViewModel = defaults shown |
| 2.1.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.3.1 | SettingsScreen | SettingsScreen | show Trắng and Vừa selected (internal) | — | self |  | Output: SettingsScreen = Trắng and Vừa selected |
| 3 | System | TeleprompterPresenter | Live Mode (S10) is displayed the next time (new session) | — | async |  | thread=Main |
| 3.1 | TeleprompterPresenter | AppSettingsStore | AppSettingsStore.display() | — → StateFlow<DisplaySettings> | sync |  | hot path: the value is read from memory, no I/O; color #FFFFFF, line spacing 1.3 |
| 3.2 | TeleprompterPresenter | TeleprompterPresenter | draw the script in #FFFFFF with the line spacing 1.3; the lines already read are scrolled out of view (PROP-03/U3) (internal) | — | self |  | Output: TeleprompterPresenter = #FFFFFF, line spacing 1.3 |

#### 3.1.6.4 Exception Scenario

*None defined.*

---

### 3.1.7 AppTheme – Choose the App Theme

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AppTheme_UC_001<br>
**Description:** The SW shall let the user choose the app theme "Theo hệ thống", "Sáng" or "Tối" in S12, shall apply it at once to every screen except S10 and S14, and shall keep S10 and S14 in the Pure Black theme.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Choose the Light Theme

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_001<br>
**Description:** The user chooses "Sáng"; the 12 themed screens repaint at once in the light palette, S10 and S14 stay Pure Black and the theme is kept after a restart. Trigger: Touch

| Step | SettingsScreen | AppThemeHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Theme control shows Theo hệ thống | Painting with the system palette | Theme SYSTEM | Ready, dark follows the system | — | theme.mode = SYSTEM, palette default | — | isLive = false | — |
| 1. Choose "Sáng" | Capture the choice "Sáng" and send the SetTheme event<br>*Interface: SettingsViewModel.onEvent* | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the theme | — | — | map the event to SettingsChange.Theme(LIGHT) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | Request the write of the theme "Sáng"<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the choice in S12 | — | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive the new value<br>*Interface: AppSettingsStore.theme* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | rebuild the UiState: theme control shows Sáng (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | — | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 4. Repaint the themed screens | — | — | — | Receive the new theme and palette<br>*Interface: AppSettingsStore.theme* | — | Publish the new theme and palette from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — |
| ↳ | — | — | — | build AppearanceState(dark = false, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — |
| ↳ | — | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Theme control shows Sáng | Light palette on 12 screens within 1 s, S10 and S14 unchanged | Theme LIGHT | AppearanceState dark = false | — | theme.mode = LIGHT, on the device only, kept after restart | — | isLive = false | — |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_001

#### Sequence: LD_AppTheme_UC_001_SQ_001 — Choose the light theme   (Scenario: LD_AppTheme_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=AppThemeHost · P4=SettingsViewModel · P5=AppearanceViewModel · P6=PalettePolicy · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore
Input States: SettingsScreen = Theme control shows Theo hệ thống; AppThemeHost = Painting with the system palette; SettingsViewModel = Theme SYSTEM; AppearanceViewModel = Ready, dark follows the system; AppSettingsStore = theme.mode = SYSTEM, palette default; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Sáng" on the theme control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTheme(LIGHT) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Theme(LIGHT) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Theme(LIGHT); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key theme_mode = LIGHT; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = theme.mode LIGHT |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: theme control shows Sáng (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = theme control shows Sáng |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main; the collector registered in INIT receives the new theme |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now, not held (A-F14-150) |
| 3.3.2 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = false; the colors come from the fixed catalog |
| 3.3.3 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = false, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 3.3.4 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = state published |
| 3.3.4.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = light palette on 12 screens, 0 colors changed on S10 and S14; 1 s budget ends |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Choose the Dark Theme

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_002<br>
**Description:** The user changes Sáng to "Tối"; the 12 themed screens repaint at once in the dark palette and S10 and S14 stay Pure Black. Trigger: Touch

| Step | SettingsScreen | AppThemeHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Theme control shows Sáng | Painting with the light palette | Theme LIGHT | Ready, dark = false | — | theme.mode = LIGHT, palette default | — | isLive = false | — |
| 1. Choose "Tối" | Capture the choice "Tối" and send the SetTheme event<br>*Interface: SettingsViewModel.onEvent* | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the theme | — | — | map the event to SettingsChange.Theme(DARK) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | Request the write of the theme "Tối"<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the choice in S12 | — | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive the new value<br>*Interface: AppSettingsStore.theme* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | rebuild the UiState: theme control shows Tối (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | — | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 4. Repaint the themed screens | — | — | — | Receive the new theme and palette<br>*Interface: AppSettingsStore.theme* | — | Publish the new theme and palette from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — |
| ↳ | — | — | — | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — |
| ↳ | — | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the dark default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Theme control shows Tối | Dark palette on 12 screens within 1 s, S10 and S14 unchanged | Theme DARK | AppearanceState dark = true | — | theme.mode = DARK, kept after restart | — | isLive = false | — |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_002

#### Sequence: LD_AppTheme_UC_001_SQ_002 — Choose the dark theme   (Scenario: LD_AppTheme_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=AppThemeHost · P4=SettingsViewModel · P5=AppearanceViewModel · P6=PalettePolicy · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore
Input States: SettingsScreen = Theme control shows Sáng; AppThemeHost = Painting with the light palette; SettingsViewModel = Theme LIGHT; AppearanceViewModel = Ready, dark = false; AppSettingsStore = theme.mode = LIGHT, palette default; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Tối" on the theme control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTheme(DARK) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Theme(DARK) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Theme(DARK); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key theme_mode = DARK; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = theme.mode DARK |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: theme control shows Tối (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = theme control shows Tối |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main; the collector registered in INIT receives the new theme |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now, not held (A-F14-150) |
| 3.3.2 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = true; the colors come from the fixed catalog |
| 3.3.3 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 3.3.4 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = state published |
| 3.3.4.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the dark default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = dark palette on 12 screens, 0 colors changed on S10 and S14; 1 s budget ends |

##### 3.1.7.2.2 Follow the Dark Mode of the System

###### 3.1.7.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_003<br>
**Description:** The theme is "Theo hệ thống" and the user turns the Android dark mode on; the themed screens go dark without a restart and nothing is written. Trigger: System

| Step | AppThemeHost | AppearanceViewModel | PalettePolicy | AppearanceAdapter | AppSettingsStore | LiveActivityGate | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Painting with the light palette | Ready, dark = false | — | Night mode OFF | theme.mode = SYSTEM, palette default | isLive = false | Configuration uiMode night = no |
| 1. The system night mode becomes ON | — | — | — | Receive the night mode true<br>*Interface: SystemTheme.nightMode* | — | — | Emit the new night mode of the configuration<br>*Interface: SystemTheme.nightMode* |
| ↳ | — | — | — | set the night mode StateFlow to true (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the night mode true<br>*Interface: AppearanceAdapter.nightMode* | — | Publish the night mode true<br>*Interface: AppearanceAdapter.nightMode* | — | — | — |
| 2. Resolve and repaint | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | Read the stored theme<br>*Interface: AppSettingsStore.theme* | — | — | Return the theme StateFlow<br>*Interface: AppSettingsStore.theme* | — | — |
| ↳ | — | Resolve the colors for the dark variant<br>*Interface: PalettePolicy.resolve* | Return the dark colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — |
| ↳ | — | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — |
| ↳ | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the dark palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Dark palette on 12 screens, S10 and S14 unchanged | AppearanceState dark = true | — | Night mode ON | theme.mode = SYSTEM unchanged, 0 writes | isLive = false | Night mode yes |

###### 3.1.7.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_003

#### Sequence: LD_AppTheme_UC_001_SQ_003 — Follow the dark mode of the system   (Scenario: LD_AppTheme_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=AppThemeHost · P3=AppearanceViewModel · P4=PalettePolicy · P5=AppearanceAdapter · P6=AppSettingsStore · P7=LiveActivityGate · P8=SystemTheme
Input States: AppThemeHost = Painting with the light palette; AppearanceViewModel = Ready, dark = false; AppearanceAdapter = Night mode OFF; AppSettingsStore = theme.mode = SYSTEM, palette default; LiveActivityGate = isLive = false; SystemTheme = Configuration uiMode night = no
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: app-level collectors registered (night mode, wallpaper colors, isLive), first AppearanceState built |
| 2 | System | SystemTheme | the user turns the Android dark mode on (uiMode changes; the activity handles the change itself and is not recreated, A-F14-127) | — | async |  | Trigger: System; thread=Main |
| 2.1 | SystemTheme | AppearanceAdapter | SystemTheme.nightMode() | — → Boolean | async |  | thread=Main; value true |
| 2.1.1 | AppearanceAdapter | AppearanceAdapter | set the night mode StateFlow to true (internal) | — | self |  |  |
| 2.1.2 | AppearanceAdapter | AppearanceViewModel | AppearanceAdapter.nightMode() | — → Boolean | async |  | thread=Main |
| 2.1.2.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: apply now, not held (A-F14-150) |
| 2.1.2.2 | AppearanceViewModel | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  | value read from memory: mode = SYSTEM, so dark follows the system; 0 writes, the stored theme stays Theo hệ thống |
| 2.1.2.3 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = true; the colors come from the fixed catalog |
| 2.1.2.4 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 2.1.2.5 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main |
| 2.1.2.5.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the dark palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = dark palette within 1 s; turning the system dark mode off repeats these rows with dark = false and gives the light palette within 1 s |

##### 3.1.7.2.3 Keep Live Mode and Rehearsal in Pure Black With the Light Theme

###### 3.1.7.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_004<br>
**Description:** While the theme is "Sáng", S10 and S14 take only the Pure Black tokens; the themed screens keep the light palette. Trigger: System

| Step | AppThemeHost | LiveScreen | RehearsalScreen | AppearanceViewModel | LiveDisplayStandards |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | Light palette on 12 screens (AppSettingsStore: theme.mode = LIGHT) (AppearanceViewModel: Ready, dark = false) | S10 about to be drawn | S14 about to be drawn | — | Constants, no state |
| 1. Draw S10 with the light theme stored | Open the Pure Black theme for the content<br>*Interface: AppThemeHost.PureBlackTheme* | Wrap the content of S10 in the Pure Black theme<br>*Interface: AppThemeHost.PureBlackTheme* | — | — | — |
| ↳ | Ask for the Pure Black tokens of the current AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Return the AppearanceState; its liveTokens are the constants of the Domain object<br>*Interface: AppearanceViewModel.appearance* | — |
| ↳ | — | — | — | Ask for the tokens when the state is built (constants, no I/O)<br>*Interface: LiveDisplayStandards.tokens* | Return the colors, the font family and the touch target size<br>*Interface: LiveDisplayStandards.tokens* |
| ↳ | provide only the Pure Black tokens to S10: background #000000, no color of the light palette (internal)<br>*Interface: Not needed* | — | — | — | — |
| 2. Draw S14 with the light theme stored | Open the Pure Black theme for the content<br>*Interface: AppThemeHost.PureBlackTheme* | — | Wrap the content of S14 in the Pure Black theme<br>*Interface: AppThemeHost.PureBlackTheme* | — | — |
| ↳ | Ask for the Pure Black tokens of the current AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Return the AppearanceState; its liveTokens are the constants of the Domain object<br>*Interface: AppearanceViewModel.appearance* | — |
| ↳ | — | — | — | Ask for the tokens when the state is built (constants, no I/O)<br>*Interface: LiveDisplayStandards.tokens* | Return the colors, the font family and the touch target size<br>*Interface: LiveDisplayStandards.tokens* |
| ↳ | provide only the Pure Black tokens to S14: background #000000, no color of the light palette (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Light palette on 12 screens, Pure Black for S10 and S14 (AppSettingsStore: theme.mode = LIGHT unchanged) (AppearanceViewModel: dark = false unchanged) | Background #000000, 0 light elements | Background #000000, 0 light elements | AppearanceState unchanged, liveTokens present | Tokens returned |

###### 3.1.7.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_004

#### Sequence: LD_AppTheme_UC_001_SQ_004 — Keep Live Mode and Rehearsal in Pure Black with the light theme   (Scenario: LD_AppTheme_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=AppThemeHost · P3=LiveScreen · P4=RehearsalScreen · P5=AppearanceViewModel · P6=LiveDisplayStandards
Input States: AppThemeHost = Light palette on 12 screens (AppSettingsStore: theme.mode = LIGHT) (AppearanceViewModel: Ready, dark = false); LiveScreen = S10 about to be drawn; RehearsalScreen = S14 about to be drawn; LiveDisplayStandards = Constants, no state; AppearanceViewModel = Ready, AppearanceState holds liveTokens
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | LiveScreen | Live Mode (S10) is displayed while the app theme is Sáng | — | async |  | Trigger: System; thread=Main |
| 1.1 | LiveScreen | AppThemeHost | AppThemeHost.PureBlackTheme(content) | UiContent → Unit | sync |  | thread=Main; the dark flag and the palette of the AppearanceState (light) are not read for this content; only liveTokens is |
| 1.1.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | only the field liveTokens is read: the dark flag and the palette of the app theme are not used (A-F14-128, A-F14-205); no I/O |
| 1.1.1.1 | AppearanceViewModel | LiveDisplayStandards | LiveDisplayStandards.tokens() | — → LiveTokens | sync |  | pure function over constants, no I/O; evaluated when the AppearanceState is built (INIT 2.2.1.5) and for each new state |
| 1.1.2 | AppThemeHost | AppThemeHost | provide only the Pure Black tokens to S10: background #000000, no color of the light palette (internal) | — | self |  | Output: LiveScreen = background #000000, 0 elements of the light palette |
| 2 | System | RehearsalScreen | Rehearsal (S14) is displayed while the app theme is Sáng | — | async |  | thread=Main |
| 2.1 | RehearsalScreen | AppThemeHost | AppThemeHost.PureBlackTheme(content) | UiContent → Unit | sync |  | thread=Main; same wrapper as S10 (A-F14-128, Q-spec-F14-23) |
| 2.1.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | only the field liveTokens is read: the dark flag and the palette of the app theme are not used (A-F14-128, A-F14-205); no I/O |
| 2.1.1.1 | AppearanceViewModel | LiveDisplayStandards | LiveDisplayStandards.tokens() | — → LiveTokens | sync |  | pure function over constants, no I/O; evaluated when the AppearanceState is built (INIT 2.2.1.5) and for each new state |
| 2.1.2 | AppThemeHost | AppThemeHost | provide only the Pure Black tokens to S14: background #000000, no color of the light palette (internal) | — | self |  | Output: RehearsalScreen = background #000000; the 12 themed screens keep the light palette |

#### 3.1.7.3 Edge Scenario

##### 3.1.7.3.1 Use the Follow System Theme When No Theme Is Stored

###### 3.1.7.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_005<br>
**Description:** The app starts with no stored theme and the system night mode ON; the themed screens are dark, S12 shows "Theo hệ thống" and nothing is written. Trigger: System

| Step | SettingsScreen | AppThemeHost | AppNavHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppearanceAdapter | AppSettingsStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | Not drawn | — | Not created | Not created (LiveActivityGate: isLive = false) | — | Night mode ON | theme.mode absent (default SYSTEM), 0 values stored |
| 1. Paint the first themed screen | — | Start the root theme and collect the appearance<br>*Interface: AppThemeHost.AppTheme* | Wrap the themed screens in the app theme<br>*Interface: AppThemeHost.AppTheme* | — | — | — | — | — |
| ↳ | — | Collect the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Create the ViewModel and provide the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — |
| ↳ | — | — | — | — | Read the stored theme<br>*Interface: AppSettingsStore.theme* | — | — | Return the theme StateFlow holding the defaults<br>*Interface: AppSettingsStore.theme* |
| ↳ | — | — | — | — | Read the system night mode<br>*Interface: AppearanceAdapter.nightMode* | — | Return the night mode StateFlow whose value is true<br>*Interface: AppearanceAdapter.nightMode* | — |
| ↳ | — | — | — | — | Resolve the colors for the dark variant<br>*Interface: PalettePolicy.resolve* | Return the dark colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — |
| ↳ | — | — | — | — | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | Receive the first AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Publish the first AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — |
| ↳ | — | paint the first screen and the other themed screens with the dark palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Open S12 and show the default | Collect the UiState of S12<br>*Interface: SettingsViewModel.uiState* | — | — | Create the ViewModel and provide the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| ↳ | — | — | — | Read the theme<br>*Interface: AppSettingsStore.theme* | — | — | — | Return the theme StateFlow holding the default<br>*Interface: AppSettingsStore.theme* |
| ↳ | — | — | — | build the UiState: theme control shows Theo hệ thống selected, exactly 1 of 3 options selected (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render the theme control from the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | Publish the UiState with the default theme<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| ↳ | show Theo hệ thống selected (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Theo hệ thống selected | Dark palette on the first screen | — | Theme SYSTEM | AppearanceState dark = true (LiveActivityGate: isLive = false) | — | Night mode ON | theme.mode absent, 0 values written at launch |

###### 3.1.7.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_005

#### Sequence: LD_AppTheme_UC_001_SQ_005 — Use the system theme when no theme is stored   (Scenario: LD_AppTheme_UC_001_SC_EDGE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=AppThemeHost · P5=AppNavHost · P6=SettingsViewModel · P7=AppearanceViewModel · P8=PalettePolicy · P9=AppearanceAdapter · P10=AppSettingsStore
Input States: SettingsScreen = S12 not displayed; AppThemeHost = Not drawn; SettingsViewModel = Not created; AppearanceViewModel = Not created (LiveActivityGate: isLive = false); AppearanceAdapter = Night mode ON; AppSettingsStore = theme.mode absent (default SYSTEM), 0 values stored
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Step 1 only: app process started, settings loaded with no stored theme (AppStartInitializer done); the rows below create the themed screen |
| 2 | System | AppNavHost | the user launches the app; the first themed screen is composed | — | async |  | Trigger: System; thread=Main |
| 2.1 | AppNavHost | AppThemeHost | AppThemeHost.AppTheme(content) | UiContent → Unit | sync |  | wraps the 12 themed screens |
| 2.1.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 2.1.1.1 | AppearanceViewModel | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  | value read from memory: no stored theme, so mode = SYSTEM and paletteId = default; 0 values written (A-F14-123) |
| 2.1.1.2 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.nightMode() | — → StateFlow<Boolean> | sync |  | value read: true (system night mode ON) |
| 2.1.1.3 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = true |
| 2.1.1.4 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 2.1.1.5 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main |
| 2.1.1.5.1 | AppThemeHost | AppThemeHost | paint the first screen and the other themed screens with the dark palette (internal) | — | self |  | Output: AppThemeHost = dark palette |
| 3 | User | SettingsScreen | open Cài đặt (S12) from the navigation | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.uiState() | — → StateFlow<SettingsUiState> | sync |  | collector registered (architectural subscription); the ViewModel of S12 is created |
| 3.1.1 | SettingsViewModel | AppSettingsStore | AppSettingsStore.theme() | — → StateFlow<ThemeSettings> | sync |  | value read from memory: mode = SYSTEM (default) |
| 3.1.2 | SettingsViewModel | SettingsViewModel | build the UiState: theme control shows Theo hệ thống selected, exactly 1 of 3 options selected (internal) | — | self |  |  |
| 3.1.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 3.1.3.1 | SettingsScreen | SettingsScreen | show Theo hệ thống selected (internal) | — | self |  | Output: SettingsScreen = Theo hệ thống selected |

##### 3.1.7.3.2 Keep a LIVE Session Running When the System Night Mode Changes

###### 3.1.7.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_AppTheme_UC_001_SQ_006<br>
**Description:** The night mode changes during LIVE; the activity is not recreated, the session and S10 are untouched and the new palette is applied when the session is no longer live. Trigger: System

| Step | AppThemeHost | AppearanceViewModel | PalettePolicy | AppearanceAdapter | LiveActivityGate | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Light palette on 12 screens | Ready, dark = false (AppSettingsStore: theme.mode = SYSTEM) | — | Night mode OFF | isLive = true (LIVE) | Configuration uiMode night = no |
| 1. The system night mode changes during LIVE | — | — | — | Receive the night mode true<br>*Interface: SystemTheme.nightMode* | — | Emit the new night mode of the configuration<br>*Interface: SystemTheme.nightMode* |
| ↳ | — | Receive the night mode true<br>*Interface: AppearanceAdapter.nightMode* | — | Publish the night mode true<br>*Interface: AppearanceAdapter.nightMode* | — | — |
| ↳ | — | Check whether the session is live<br>*Interface: LiveActivityGate.isLive* | — | — | Return the isLive StateFlow whose value is true<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | hold the new night mode; no AppearanceState is published and no write is made (internal)<br>*Interface: Not needed* | — | — | — | — |
| 2. The session is no longer live | — | Receive the live state and release the held change<br>*Interface: LiveActivityGate.isLive* | — | — | Publish isLive = false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | Resolve the colors for the dark variant<br>*Interface: PalettePolicy.resolve* | Return the dark colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — |
| ↳ | — | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — |
| ↳ | paint the themed screens with the dark palette the next time one of them is displayed (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Dark palette from the next display | Held during LIVE, then dark = true (AppSettingsStore: theme.mode = SYSTEM unchanged) | — | Night mode ON | isLive = false after the session ends | Night mode yes |

###### 3.1.7.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_001_SQ_006

#### Sequence: LD_AppTheme_UC_001_SQ_006 — Keep a LIVE session running when the system night mode changes   (Scenario: LD_AppTheme_UC_001_SC_EDGE_002)
Participants: P1=System · P2=AppThemeHost · P3=AppearanceViewModel · P4=PalettePolicy · P5=AppearanceAdapter · P6=LiveActivityGate · P7=SystemTheme
Input States: AppThemeHost = Light palette on 12 screens; AppearanceViewModel = Ready, dark = false (AppSettingsStore: theme.mode = SYSTEM); AppearanceAdapter = Night mode OFF; LiveActivityGate = isLive = true (LIVE); SystemTheme = Configuration uiMode night = no
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: app-level collectors registered (night mode, wallpaper colors, isLive), first AppearanceState built |
| 2 | System | SystemTheme | the user switches the Android dark mode from the system panel while the session is LIVE | — | async |  | Trigger: System; thread=Main |
| 2.1 | SystemTheme | AppearanceAdapter | SystemTheme.nightMode() | — → Boolean | async |  | thread=Main; the activity handles uiMode itself, so S10, the ASR and the teleprompter position are not recreated or reset (A-F14-127) |
| 2.1.1 | AppearanceAdapter | AppearanceViewModel | AppearanceAdapter.nightMode() | — → Boolean | async |  | thread=Main |
| 2.1.1.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is true: the change is held (A-F14-150) |
| 2.1.1.2 | AppearanceViewModel | AppearanceViewModel | hold the new night mode; no AppearanceState is published and no write is made (internal) | — | self |  | Output: AppearanceViewModel = Holding; LIVE state, ASR and S10 unchanged, 0 session state changes |
| 3 | System | LiveActivityGate | the session leaves LIVE (ended) | — | async |  | thread=Main |
| 3.1 | LiveActivityGate | AppearanceViewModel | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value false: release the held change |
| 3.1.1 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = true (held night mode) |
| 3.1.2 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = true, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 3.1.3 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main |
| 3.1.3.1 | AppThemeHost | AppThemeHost | paint the themed screens with the dark palette the next time one of them is displayed (internal) | — | self |  | Output: AppThemeHost = dark palette from the next display |

#### 3.1.7.4 Exception Scenario

*None defined.*

---

### 3.1.8 AppTheme – Choose a Color Palette

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AppTheme_UC_002<br>
**Description:** The SW shall let the user choose "Màu theo hình nền" (on Android 12 or newer) or one of 4 preset color palettes in the section "Giao diện" of S12 for the 12 themed screens, shall use the default palette when a palette has a text and background pair below 4.5:1, and shall keep S10 and S14 in the Pure Black theme.

#### 3.1.8.1 Main Scenario

##### 3.1.8.1.1 Choose a Preset Color Palette

###### 3.1.8.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_AppTheme_UC_002_SQ_001<br>
**Description:** The user chooses "Xanh dương"; the 12 themed screens repaint at once with it, S10 and S14 stay Pure Black and the choice is kept after a restart. Trigger: Touch

| Step | SettingsScreen | AppThemeHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Palette control shows Mặc định | Painting with the default palette | Palette default | Ready, dark = false | — | theme.paletteId = default, mode = LIGHT | — | isLive = false | — |
| 1. Choose "Xanh dương" | Capture the choice Xanh dương and send the SetPalette event<br>*Interface: SettingsViewModel.onEvent* | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the palette | — | — | map the event to SettingsChange.Palette(blue); the preset colors are constants of the catalog and passed 4.5:1 when the catalog was built (A-F14-132) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | — | Request the write of the palette blue<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — |
| ↳ | — | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the choice in S12 | — | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Receive the new value<br>*Interface: AppSettingsStore.theme* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | rebuild the UiState: palette control shows Xanh dương (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | — | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 4. Repaint the themed screens | — | — | — | Receive the new theme and palette<br>*Interface: AppSettingsStore.theme* | — | Publish the new theme and palette from memory<br>*Interface: AppSettingsStore.theme* | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — |
| ↳ | — | — | — | build AppearanceState(dark = false, paletteId = blue, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — |
| ↳ | — | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light blue palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Palette control shows Xanh dương | Blue palette on 12 screens within 1 s, S10 and S14 unchanged | Palette blue | AppearanceState palette blue | — | theme.paletteId = blue, on the device only, kept after restart | — | isLive = false | — |

###### 3.1.8.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_002_SQ_001

#### Sequence: LD_AppTheme_UC_002_SQ_001 — Choose a preset color palette   (Scenario: LD_AppTheme_UC_002_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=AppThemeHost · P4=SettingsViewModel · P5=AppearanceViewModel · P6=PalettePolicy · P7=AppSettingsStore · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore
Input States: SettingsScreen = Palette control shows Mặc định; AppThemeHost = Painting with the default palette; SettingsViewModel = Palette default; AppearanceViewModel = Ready, dark = false; AppSettingsStore = theme.paletteId = default, mode = LIGHT; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Xanh dương" in the palette control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetPalette(paletteId = blue) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Palette(blue); the preset colors are constants of the catalog and passed 4.5:1 when the catalog was built (A-F14-132) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Palette(blue); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key palette_id = blue; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = theme.paletteId blue |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: palette control shows Xanh dương (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = palette control shows Xanh dương |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main; the collector registered in INIT receives the new theme |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now, not held (A-F14-150) |
| 3.3.2 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = blue, dark = false; fixed catalog colors, lowest pair 8.27:1 (all pairs 4.5:1 or more in both variants) |
| 3.3.3 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = false, paletteId = blue, fellBack = false) (internal) | — | self |  |  |
| 3.3.4 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = state published |
| 3.3.4.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light blue palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = light palette on 12 screens, 0 colors changed on S10 and S14; 1 s budget ends |

#### 3.1.8.2 Alternate Scenario

##### 3.1.8.2.1 Choose the Colors of the Wallpaper on Android 12 or Newer

###### 3.1.8.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AppTheme_UC_002_SQ_002<br>
**Description:** The user chooses "Màu theo hình nền"; both variants pass 4.5:1, the choice is stored and the themed screens use colors derived from the wallpaper. Trigger: Touch

| Step | SettingsScreen | AppThemeHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppearanceAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Palette control shows Mặc định, the wallpaper choice is shown | Painting with the default palette | Palette default | Ready, dark = false | — | Dynamic color available | theme.paletteId = default, mode = LIGHT | — | isLive = false | — | Android 12 or newer |
| 1. Choose "Màu theo hình nền" | Capture the choice Màu theo hình nền and send the SetPalette event<br>*Interface: SettingsViewModel.onEvent* | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Check the contrast of the wallpaper colors | — | — | Check that the system gives wallpaper colors<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | Return true<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system whether dynamic color exists<br>*Interface: SystemTheme.dynamicColorAvailable* | — | — | — | — | Return true on Android 12 or newer<br>*Interface: SystemTheme.dynamicColorAvailable* |
| ↳ | — | — | Ask for the wallpaper colors of the light variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | Return the wallpaper colors of the light variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | Return the wallpaper scheme of the light variant<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | — | Check the contrast of the light variant (WCAG ratio of each text pair)<br>*Interface: PalettePolicy.resolve* | — | Return the light resolution with the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| ↳ | — | — | Ask for the wallpaper colors of the dark variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | Return the wallpaper colors of the dark variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | Return the wallpaper scheme of the dark variant<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | — | Check the contrast of the dark variant (WCAG ratio of each text pair)<br>*Interface: PalettePolicy.resolve* | — | Return the dark resolution with the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| 3. Store the palette | — | — | both variants passed: map the event to SettingsChange.Palette(wallpaper) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the write of the palette wallpaper<br>*Interface: AppSettingsStore.update* | — | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — |
| 4. Show the choice in S12 | — | — | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — |
| ↳ | — | — | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | Receive the new value<br>*Interface: AppSettingsStore.theme* | — | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.theme* | — | — | — | — |
| ↳ | — | — | rebuild the UiState: palette control shows Màu theo hình nền (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | — | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| 5. Repaint the themed screens | — | — | — | Receive the new theme and palette<br>*Interface: AppSettingsStore.theme* | — | — | Publish the new theme and palette from memory<br>*Interface: AppSettingsStore.theme* | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | Ask for the colors derived from the wallpaper<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | Return the wallpaper colors of the requested variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | Return the wallpaper scheme of the variant<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | — | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| ↳ | — | — | — | build AppearanceState(dark = false, paletteId = wallpaper, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — | — | — |
| ↳ | — | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light wallpaper palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Palette control shows Màu theo hình nền | Wallpaper colors on 12 screens within 1 s, S10 and S14 unchanged | Palette wallpaper | AppearanceState palette wallpaper, fellBack = false | — | Wallpaper colors read, nothing cached | theme.paletteId = wallpaper, kept after restart | — | — | — | Wallpaper scheme returned |

###### 3.1.8.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_002_SQ_002

#### Sequence: LD_AppTheme_UC_002_SQ_002 — Choose the colors of the wallpaper on Android 12 or newer   (Scenario: LD_AppTheme_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=AppThemeHost · P4=SettingsViewModel · P5=AppearanceViewModel · P6=PalettePolicy · P7=AppearanceAdapter · P8=AppSettingsStore · P9=AppDispatchers · P10=LiveActivityGate · P11=DataStore · P12=SystemTheme
Input States: SettingsScreen = Palette control shows Mặc định, the wallpaper choice is shown; AppThemeHost = Painting with the default palette; SettingsViewModel = Palette default; AppearanceViewModel = Ready, dark = false; AppearanceAdapter = Dynamic color available; AppSettingsStore = theme.paletteId = default, mode = LIGHT; LiveActivityGate = isLive = false; SystemTheme = Android 12 or newer
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Màu theo hình nền" in the palette control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetPalette(paletteId = wallpaper) |
| 2.1.1 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable() | — → Boolean | sync |  | value true: Android 12 or newer (a hidden choice cannot be selected below it) |
| 2.1.1.1 | AppearanceAdapter | SystemTheme | SystemTheme.dynamicColorAvailable() | — → Boolean | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.2 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = false; the palette must pass in the light and the dark variant because the theme can change later (A-F14-135) |
| 2.1.2.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.3 | SettingsViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | id = wallpaper, dark = false; every pair is 4.5:1 or more: fellBack = false |
| 2.1.4 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = true; the palette must pass in the light and the dark variant because the theme can change later (A-F14-135) |
| 2.1.4.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.5 | SettingsViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | id = wallpaper, dark = true; every pair is 4.5:1 or more: fellBack = false |
| 2.1.6 | SettingsViewModel | SettingsViewModel | both variants passed: map the event to SettingsChange.Palette(wallpaper) (internal) | — | self |  |  |
| 2.1.7 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Palette(wallpaper); main-safe |
| 2.1.7.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.7.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.7.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key palette_id = wallpaper (dynamicColor is derived: true); kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = theme.paletteId wallpaper |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: palette control shows Màu theo hình nền (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = palette control shows Màu theo hình nền |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main; the collector registered in INIT receives the new theme |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now, not held (A-F14-150) |
| 3.3.2 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = false; colors derived from the wallpaper |
| 3.3.2.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 3.3.3 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = wallpaper, dark = false, colors from the wallpaper; every pair 4.5:1 or more, so the palette is used |
| 3.3.4 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = false, paletteId = wallpaper, fellBack = false) (internal) | — | self |  |  |
| 3.3.5 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = state published |
| 3.3.5.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light wallpaper palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = light palette on 12 screens, 0 colors changed on S10 and S14; 1 s budget ends |

#### 3.1.8.3 Edge Scenario

##### 3.1.8.3.1 Hide the Wallpaper Colors Choice Below Android 12

###### 3.1.8.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_AppTheme_UC_002_SQ_003<br>
**Description:** On a device older than Android 12 the section shows the 5 fixed palettes and neither the wallpaper choice nor a disabled placeholder; nothing is written. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PalettePolicy | AppearanceAdapter | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 displayed, section not opened | Ready (AppSettingsStore: theme.paletteId = default) | — | Dynamic color not available | Android older than 12 |
| 1. Open the section "Giao diện" | Send the OpenSection event<br>*Interface: SettingsViewModel.onEvent* | Receive the event; no SettingsChange is created<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| ↳ | — | Check that the system gives wallpaper colors<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | Return false<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — |
| ↳ | — | — | — | Ask the system whether dynamic color exists<br>*Interface: SystemTheme.dynamicColorAvailable* | Return false below Android 12<br>*Interface: SystemTheme.dynamicColorAvailable* |
| ↳ | — | Ask for the palette choices without the wallpaper choice<br>*Interface: PalettePolicy.catalog* | Return the 5 fixed palette choices<br>*Interface: PalettePolicy.catalog* | — | — |
| ↳ | — | build the UiState with 5 palette choices; 0 values written (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the palette control from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the 5 choices<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | show exactly 5 palette choices, all selectable, 0 wallpaper choices and 0 disabled placeholders (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | 5 palette choices, no wallpaper choice, no placeholder | 5 choices (AppSettingsStore: 0 palette values written) | — | Dynamic color not available | Dynamic color false |

###### 3.1.8.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_002_SQ_003

#### Sequence: LD_AppTheme_UC_002_SQ_003 — Hide the wallpaper colors choice below Android 12   (Scenario: LD_AppTheme_UC_002_SC_EDGE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PalettePolicy · P5=AppearanceAdapter · P6=SystemTheme
Input States: SettingsScreen = S12 displayed, section not opened; SettingsViewModel = Ready (AppSettingsStore: theme.paletteId = default); AppearanceAdapter = Dynamic color not available; SystemTheme = Android older than 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | open the section "Giao diện" of S12 | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenSection(APPEARANCE) |
| 2.1.1 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable() | — → Boolean | sync |  | value false: the system gives no wallpaper colors |
| 2.1.1.1 | AppearanceAdapter | SystemTheme | SystemTheme.dynamicColorAvailable() | — → Boolean | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.2 | SettingsViewModel | PalettePolicy | PalettePolicy.catalog(dynamicAvailable) | Boolean → List<PaletteChoice> | sync |  | dynamicAvailable = false: 5 choices, Mặc định, Xanh dương, Xanh lá, Cam, Tím; no wallpaper choice |
| 2.1.3 | SettingsViewModel | SettingsViewModel | build the UiState with 5 palette choices; 0 values written (internal) | — | self |  | Output: SettingsViewModel = 5 choices |
| 2.1.4 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.4.1 | SettingsScreen | SettingsScreen | show exactly 5 palette choices, all selectable, 0 wallpaper choices and 0 disabled placeholders (internal) | — | self |  | Output: SettingsScreen = 5 choices |

##### 3.1.8.3.2 Keep a LIVE Session Running When the Wallpaper Colors Change

###### 3.1.8.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_002_SC_EDGE_002<br>
**Sequence ID:** LD_AppTheme_UC_002_SQ_004<br>
**Description:** The wallpaper changes during LIVE; the session and S10 are untouched and the new colors are applied when the session is no longer live. Trigger: System

| Step | AppThemeHost | AppearanceViewModel | PalettePolicy | AppearanceAdapter | LiveActivityGate | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Wallpaper colors on 12 screens | Ready, wallpaper palette applied (AppSettingsStore: theme.paletteId = wallpaper) | — | Dynamic color available | isLive = true (LIVE) | Android 12 or newer |
| 1. The wallpaper changes during LIVE | — | — | — | Receive the change event<br>*Interface: SystemTheme.colorChanges* | — | Emit the wallpaper color change<br>*Interface: SystemTheme.colorChanges* |
| ↳ | — | Receive the change event<br>*Interface: AppearanceAdapter.wallpaperChanges* | — | Publish the wallpaper color change<br>*Interface: AppearanceAdapter.wallpaperChanges* | — | — |
| ↳ | — | Check whether the session is live<br>*Interface: LiveActivityGate.isLive* | — | — | Return the isLive StateFlow whose value is true<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | hold the change; no AppearanceState is published and no write is made (internal)<br>*Interface: Not needed* | — | — | — | — |
| 2. The session is no longer live | — | Receive the live state and release the held change<br>*Interface: LiveActivityGate.isLive* | — | — | Publish isLive = false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | Ask for the new wallpaper colors<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | Return the wallpaper colors of the variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — |
| ↳ | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | Return the new wallpaper scheme<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — |
| ↳ | — | build AppearanceState(dark = false, paletteId = wallpaper, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — |
| ↳ | paint the themed screens with the new wallpaper colors the next time one of them is displayed (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | New colors from the next display | Held during LIVE, then the new colors (AppSettingsStore: theme.paletteId = wallpaper unchanged) | — | Change published once | isLive = false after the session ends | New wallpaper scheme |

###### 3.1.8.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_002_SQ_004

#### Sequence: LD_AppTheme_UC_002_SQ_004 — Keep a LIVE session running when the wallpaper colors change   (Scenario: LD_AppTheme_UC_002_SC_EDGE_002)
Participants: P1=System · P2=AppThemeHost · P3=AppearanceViewModel · P4=PalettePolicy · P5=AppearanceAdapter · P6=LiveActivityGate · P7=SystemTheme
Input States: AppThemeHost = Wallpaper colors on 12 screens; AppearanceViewModel = Ready, wallpaper palette applied (AppSettingsStore: theme.paletteId = wallpaper); AppearanceAdapter = Dynamic color available; LiveActivityGate = isLive = true (LIVE); SystemTheme = Android 12 or newer
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 2 only: app-level collectors registered (night mode, wallpaper colors, isLive), first AppearanceState built |
| 2 | System | SystemTheme | the user changes the wallpaper from the system while the session is LIVE | — | async |  | Trigger: System; thread=Main |
| 2.1 | SystemTheme | AppearanceAdapter | SystemTheme.colorChanges() | — → Unit | async |  | thread=Main; no activity recreation, so S10, the ASR and the teleprompter position are untouched (A-F14-127) |
| 2.1.1 | AppearanceAdapter | AppearanceViewModel | AppearanceAdapter.wallpaperChanges() | — → Unit | async |  | thread=Main |
| 2.1.1.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is true: the change is held (A-F14-150); outside LIVE the same collector applies the new colors at once (A-F14-218) |
| 2.1.1.2 | AppearanceViewModel | AppearanceViewModel | hold the change; no AppearanceState is published and no write is made (internal) | — | self |  | Output: AppearanceViewModel = Holding; LIVE state, ASR and S10 unchanged, 0 session state changes |
| 3 | System | LiveActivityGate | the session leaves LIVE (ended) | — | async |  | thread=Main |
| 3.1 | LiveActivityGate | AppearanceViewModel | LiveActivityGate.isLive() | — → Boolean | async |  | thread=Main; value false: release the held change |
| 3.1.1 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = false; the new wallpaper colors |
| 3.1.1.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 3.1.2 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = wallpaper, dark = false, new colors; if a pair is below 4.5:1 the default palette is rendered without a write (A-F14-150, Q-beh-F14-10) |
| 3.1.3 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = false, paletteId = wallpaper, fellBack = false) (internal) | — | self |  |  |
| 3.1.4 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main |
| 3.1.4.1 | AppThemeHost | AppThemeHost | paint the themed screens with the new wallpaper colors the next time one of them is displayed (internal) | — | self |  | Output: AppThemeHost = new colors from the next display |

#### 3.1.8.4 Exception Scenario

##### 3.1.8.4.1 Use the Default Palette When a Palette Has a Pair Below 4.5:1

###### 3.1.8.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppTheme_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AppTheme_UC_002_SQ_005<br>
**Description:** The user chooses "Màu theo hình nền" but one text pair of the light variant is 3.9:1; the default palette is stored, the message is shown once and the screens use the default palette. Trigger: Touch

| Step | SettingsScreen | AppThemeHost | SettingsViewModel | AppearanceViewModel | PalettePolicy | AppearanceAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | SystemTheme |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Palette control shows Xanh dương | Painting with the blue palette | Palette blue | Ready, dark = false | — | Dynamic color available | theme.paletteId = blue | — | isLive = false | — | Android 12 or newer, wallpaper with a pair of 3.9:1 |
| 1. Choose "Màu theo hình nền" | Capture the choice Màu theo hình nền and send the SetPalette event<br>*Interface: SettingsViewModel.onEvent* | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Check the contrast of the wallpaper colors | — | — | Check that the system gives wallpaper colors<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | Return true<br>*Interface: AppearanceAdapter.dynamicColorAvailable* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system whether dynamic color exists<br>*Interface: SystemTheme.dynamicColorAvailable* | — | — | — | — | Return true on Android 12 or newer<br>*Interface: SystemTheme.dynamicColorAvailable* |
| ↳ | — | — | Ask for the wallpaper colors of the light variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | Return the wallpaper colors of the light variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | Return the wallpaper scheme of the light variant<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | — | Check the contrast of the light variant (WCAG ratio of each text pair)<br>*Interface: PalettePolicy.resolve* | — | Return the light resolution with the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| ↳ | — | — | Ask for the wallpaper colors of the dark variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | Return the wallpaper colors of the dark variant<br>*Interface: AppearanceAdapter.wallpaperPalette* | — | — | — | — | — |
| ↳ | — | — | — | — | — | Ask the system for the wallpaper color scheme<br>*Interface: SystemTheme.wallpaperScheme* | — | — | — | — | Return the wallpaper scheme of the dark variant<br>*Interface: SystemTheme.wallpaperScheme* |
| ↳ | — | — | Check the contrast of the dark variant (WCAG ratio of each text pair)<br>*Interface: PalettePolicy.resolve* | — | Return the dark resolution with the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| 3. Fall back to the default palette and store it | — | — | read PaletteResolution.fellBack of the two variants (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | replace the choice with SettingsChange.Palette(default) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Request the write of the default palette instead of the wallpaper palette<br>*Interface: AppSettingsStore.update* | — | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — |
| ↳ | Receive the effect and show the message once<br>*Interface: SettingsViewModel.effects* | — | Emit the effect with the message palette_low_contrast<br>*Interface: SettingsViewModel.effects* | — | — | — | — | — | — | — | — |
| 4. Show the default in S12 | — | — | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — |
| ↳ | — | — | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | — | Receive the new value<br>*Interface: AppSettingsStore.theme* | — | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.theme* | — | — | — | — |
| ↳ | — | — | rebuild the UiState: palette control shows Mặc định (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | — | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| 5. Repaint the themed screens | — | — | — | Receive the new theme and palette<br>*Interface: AppSettingsStore.theme* | — | — | Publish the new theme and palette from memory<br>*Interface: AppSettingsStore.theme* | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | Resolve the colors to render<br>*Interface: PalettePolicy.resolve* | Return the colors, the applied palette and the fallback flag<br>*Interface: PalettePolicy.resolve* | — | — | — | — | — | — |
| ↳ | — | — | — | build AppearanceState(dark = false, paletteId = default, fellBack = false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Receive the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | Publish the new AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — | — | — | — | — |
| ↳ | — | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| → Output State | Mặc định selected, message shown 1 time | Default palette on 12 screens, S10 and S14 unchanged | Palette default | AppearanceState palette default, fellBack = false | — | Wallpaper colors read for both variants | theme.paletteId = default, 0 server records | — | isLive = false | — | Wallpaper scheme returned for both variants |

###### 3.1.8.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppTheme_UC_002_SQ_005

#### Sequence: LD_AppTheme_UC_002_SQ_005 — Use the default palette when a palette has a pair below 4.5:1   (Scenario: LD_AppTheme_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen · P3=AppThemeHost · P4=SettingsViewModel · P5=AppearanceViewModel · P6=PalettePolicy · P7=AppearanceAdapter · P8=AppSettingsStore · P9=AppDispatchers · P10=LiveActivityGate · P11=DataStore · P12=SystemTheme
Input States: SettingsScreen = Palette control shows Xanh dương; AppThemeHost = Painting with the blue palette; SettingsViewModel = Palette blue; AppearanceViewModel = Ready, dark = false; AppearanceAdapter = Dynamic color available; AppSettingsStore = theme.paletteId = blue; LiveActivityGate = isLive = false; SystemTheme = Android 12 or newer, wallpaper with a pair of 3.9:1
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Màu theo hình nền" in the palette control | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetPalette(paletteId = wallpaper) |
| 2.1.1 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.dynamicColorAvailable() | — → Boolean | sync |  | value true: Android 12 or newer (a hidden choice cannot be selected below it) |
| 2.1.1.1 | AppearanceAdapter | SystemTheme | SystemTheme.dynamicColorAvailable() | — → Boolean | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.2 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = false; the palette must pass in the light and the dark variant because the theme can change later (A-F14-135) |
| 2.1.2.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.3 | SettingsViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | id = wallpaper, dark = false; a text pair is 3.9:1, below 4.5:1: fellBack = true |
| 2.1.4 | SettingsViewModel | AppearanceAdapter | AppearanceAdapter.wallpaperPalette(dark) | Boolean → PaletteColors? | sync |  | dark = true; the palette must pass in the light and the dark variant because the theme can change later (A-F14-135) |
| 2.1.4.1 | AppearanceAdapter | SystemTheme | SystemTheme.wallpaperScheme(dark) | Boolean → PaletteColors? | sync |  | representative platform call, signature not verified (A-F14-140, Q-if-F14-02) |
| 2.1.5 | SettingsViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | id = wallpaper, dark = true; every pair is 4.5:1 or more: fellBack = false |
| 2.1.6 | SettingsViewModel | SettingsViewModel | read PaletteResolution.fellBack of the two variants (internal) | — | self | alt [fellBack = true in at least one variant] | the wallpaper palette is not applied (A-F14-135) |
| 2.1.6.1 | SettingsViewModel | SettingsViewModel | replace the choice with SettingsChange.Palette(default) (internal) | — | self |  |  |
| 2.1.6.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Palette(default); main-safe |
| 2.1.6.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.6.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.6.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key palette_id = default; kept after a restart (reloaded by INIT) |
| 2.1.6.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; ShowSnackbar("palette_low_contrast") = "Bảng màu này không đủ độ tương phản nên app dùng bảng màu mặc định."; shown 1 time |
| 2.1.6.4 | — | — | — | — | — | else [fellBack = false in both variants] | see ALTERNATE_001 |
| 2.1.6.5 | — | — | — | — | — | end |  |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = theme.paletteId default |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: palette control shows Mặc định (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Mặc định selected and the message displayed |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.theme() | — → ThemeSettings | async |  | thread=Main; the collector registered in INIT receives the new theme |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now, not held (A-F14-150) |
| 3.3.2 | AppearanceViewModel | PalettePolicy | PalettePolicy.resolve(paletteId, dark, wallpaper) | String, Boolean, PaletteColors? → PaletteResolution | sync |  | paletteId = default, dark = false; the default palette keeps every pair at 4.5:1 or more (lowest 6.70:1) |
| 3.3.3 | AppearanceViewModel | AppearanceViewModel | build AppearanceState(dark = false, paletteId = default, fellBack = false) (internal) | — | self |  |  |
| 3.3.4 | AppearanceViewModel | AppThemeHost | AppearanceViewModel.appearance() | — → AppearanceState | async |  | thread=Main; Output: AppearanceViewModel = state published |
| 3.3.4.1 | AppThemeHost | AppThemeHost | repaint the 12 themed screens (S01 to S09 and S11 to S13) with the light default palette at once, with no restart; S10 and S14 stay under PureBlackTheme and read no color of the palette; the severity colors #FBBF24 and #DC2626 are fixed tokens outside the palette (internal) | — | self |  | Output: AppThemeHost = light palette on 12 screens, 0 colors changed on S10 and S14; 1 s budget ends |

---

### 3.1.9 AboutSupport – View App Information and Legal Documents

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AboutSupport_UC_001<br>
**Description:** The SW shall display the section "Về ứng dụng" of S12 with the app version and the entries "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh" and "Gửi phản hồi", and shall open the privacy policy and the terms in the system browser, the licence list inside the app without a network, and the quick guide as a replay of S01.

#### 3.1.9.1 Main Scenario

##### 3.1.9.1.1 Display the About Section With the Version and the Five Entries

###### 3.1.9.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_001<br>
**Description:** The user opens "Về ứng dụng"; S12 shows the app version and the 5 entries in order and sends no network request. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | AppDispatchers | PackageManager |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 displayed, section not opened | Ready | Not read yet | — | — |
| 1. Open the section | Capture the opening of the section and send the OpenSection event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| ↳ | — | Ask for the app version, the Android version and the device model<br>*Interface: AppInfoProvider.appInfo* | Return the 3 data items (main-safe: the first read runs on the IO dispatcher inside the provider, later calls use the cache)<br>*Interface: AppInfoProvider.appInfo* | — | — |
| ↳ | — | — | Request the IO dispatcher for the first read<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | Read the version name of the installed app<br>*Interface: PackageManager.getPackageInfo* | — | Return the package information<br>*Interface: PackageManager.getPackageInfo* |
| 3. Show the version and the 5 entries | — | build AboutState: appVersion, the 5 entries in order, licences = null until opened (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the section from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the About state<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | draw the line "Phiên bản" with the version name, then the 5 entries in order: "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh", "Gửi phản hồi" (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Version and 5 entries displayed | About state built | appInfo cached, 0 network requests | — | — |

###### 3.1.9.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_001

#### Sequence: LD_AboutSupport_UC_001_SQ_001 — Display the About section with the version and the five entries   (Scenario: LD_AboutSupport_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=AppDispatchers · P6=PackageManager
Input States: SettingsScreen = S12 displayed, section not opened; SettingsViewModel = Ready; AppInfoProvider = Not read yet
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | open the section "Về ứng dụng" of S12 | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenSection(ABOUT) |
| 2.1.1 | SettingsViewModel | AppInfoProvider | AppInfoProvider.appInfo() | — → AppInfo | sync |  | main-safe suspend call: the first call reads on the IO dispatcher inside the provider and caches the result for the process (A-F14-220) |
| 2.1.1.1 | AppInfoProvider | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the first read only |
| 2.1.1.2 | AppInfoProvider | PackageManager | PackageManager.getPackageInfo(packageName, flags) | String, Int → PackageInfo | sync |  | thread=Dispatchers.IO; the version name of the installed app is read; PackageInfoFlags on API 33 and later, the Int overload before (A-F14-217); no network (A-F14-137) |
| 2.1.2 | SettingsViewModel | SettingsViewModel | build AboutState: appVersion, the 5 entries in order, licences = null until opened (internal) | — | self |  | Output: SettingsViewModel = About state built |
| 2.1.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.3.1 | SettingsScreen | SettingsScreen | draw the line "Phiên bản" with the version name, then the 5 entries in order: "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh", "Gửi phản hồi" (internal) | — | self |  | Output: SettingsScreen = 1 version value and 5 entries; 0 network requests |

#### 3.1.9.2 Alternate Scenario

##### 3.1.9.2.1 Open the Privacy Policy in the System Browser

###### 3.1.9.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_002<br>
**Description:** The user chooses "Chính sách riêng tư" with a connection; the browser of the device is asked to open `PRIVACY_POLICY_URL` and the app loads no web content. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | ExternalLauncher | NetworkMonitor | AppDispatchers | CustomTabsIntent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready | links from the build configuration | Idle | isOnline = true | — | Not launched |
| 1. Choose "Chính sách riêng tư" | Capture the choice Chính sách riêng tư and send the OpenPrivacyPolicy event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Check the connection | — | Read the connectivity state<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the StateFlow whose value is true<br>*Interface: NetworkMonitor.isOnline* | — | — |
| 3. Read the address and ask the browser | — | Ask for the configured links<br>*Interface: AppInfoProvider.links* | Return the 3 configured links<br>*Interface: AppInfoProvider.links* | — | — | — | — |
| ↳ | — | Ask the browser to open the page of PRIVACY_POLICY_URL<br>*Interface: ExternalLauncher.openUrl* | — | Open exactly 1 address and return the result<br>*Interface: ExternalLauncher.openUrl* | — | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| ↳ | — | — | — | Launch the address in the browser of the device<br>*Interface: CustomTabsIntent.launchUrl* | — | — | Show the page in the browser<br>*Interface: CustomTabsIntent.launchUrl* |
| ↳ | — | Result.success: no message, the UiState is unchanged (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | Show the message once and stay on the section<br>*Interface: SettingsViewModel.effects* | If openUrl returns Result.failure(NoHandler): emit ShowSnackbar(no_browser_app); no page is opened<br>*Interface: SettingsViewModel.effects* | — | — | — | — | — |
| 4. Return from the browser | S12 is shown again on the section "Về ứng dụng" with the same UiState (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Section displayed again after the return | UiState unchanged | Links returned | 1 address opened | isOnline = true | — | 1 page launched in the browser |

###### 3.1.9.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_002

#### Sequence: LD_AboutSupport_UC_001_SQ_002 — Open the privacy policy in the system browser   (Scenario: LD_AboutSupport_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=ExternalLauncher · P6=NetworkMonitor · P7=AppDispatchers · P8=CustomTabsIntent
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready; AppInfoProvider = links from the build configuration; ExternalLauncher = Idle; NetworkMonitor = isOnline = true; CustomTabsIntent = Not launched
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Chính sách riêng tư" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenPrivacyPolicy |
| 2.1.1 | SettingsViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value read from the StateFlow: true (the check comes before the browser is asked, A-F14-137) |
| 2.1.2 | SettingsViewModel | AppInfoProvider | AppInfoProvider.links() | — → AppLinks | sync |  | PRIVACY_POLICY_URL from the build configuration, supplied by the owner before release (Q-if-F14-04) |
| 2.1.3 | SettingsViewModel | ExternalLauncher | ExternalLauncher.openUrl(url) | String → Result<Unit> | sync |  | url = PRIVACY_POLICY_URL |
| 2.1.3.1 | ExternalLauncher | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | the page is launched on Main with the activity context |
| 2.1.3.2 | ExternalLauncher | CustomTabsIntent | CustomTabsIntent.launchUrl(context, url) | Context, Uri → Unit | sync |  | thread=Main; the browser shows the page, the app has 0 web views and loads 0 web pages |
| 2.1.4 | SettingsViewModel | SettingsViewModel | read the Result of openUrl (internal) | — | self | alt [Result.success] | Result.success: no message, the UiState is unchanged |
| 2.1.4.1 | — | — | — | — | — | else [Result.failure(NoHandler)] | branch not taken in this scenario: ExternalLauncher.openUrl returns Result.failure(SettingsError.NoHandler) when CustomTabsIntent.launchUrl throws ActivityNotFoundException because no browser app exists (A-F14-221); the same branch applies to the terms of use (LD_AboutSupport_UC_001_SQ_003) |
| 2.1.4.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; ShowSnackbar("no_browser_app") = "Không tìm thấy trình duyệt để mở trang này."; 1 message per choice |
| 2.1.4.2.1 | SettingsScreen | SettingsScreen | show the message once; S12 stays on the section "Về ứng dụng" (internal) | — | self |  | Output: SettingsScreen = message shown 1 time |
| 2.1.4.3 | — | — | — | — | — | end |  |
| 3 | User | SettingsScreen | return from the browser with Back | — | async |  | thread=Main |
| 3.1 | SettingsScreen | SettingsScreen | S12 is shown again on the section "Về ứng dụng" with the same UiState (internal) | — | self |  | Output: SettingsScreen = section displayed again |

##### 3.1.9.2.2 Open the Terms of Use in the System Browser

###### 3.1.9.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_003<br>
**Description:** The user chooses "Điều khoản sử dụng" with a connection; the browser of the device is asked to open `TERMS_URL` and the app loads no web content. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | ExternalLauncher | NetworkMonitor | AppDispatchers | CustomTabsIntent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready | links from the build configuration | Idle | isOnline = true | — | Not launched |
| 1. Choose "Điều khoản sử dụng" | Capture the choice Điều khoản sử dụng and send the OpenTerms event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Check the connection | — | Read the connectivity state<br>*Interface: NetworkMonitor.isOnline* | — | — | Return the StateFlow whose value is true<br>*Interface: NetworkMonitor.isOnline* | — | — |
| 3. Read the address and ask the browser | — | Ask for the configured links<br>*Interface: AppInfoProvider.links* | Return the 3 configured links<br>*Interface: AppInfoProvider.links* | — | — | — | — |
| ↳ | — | Ask the browser to open the page of TERMS_URL<br>*Interface: ExternalLauncher.openUrl* | — | Open exactly 1 address and return the result<br>*Interface: ExternalLauncher.openUrl* | — | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| ↳ | — | — | — | Launch the address in the browser of the device<br>*Interface: CustomTabsIntent.launchUrl* | — | — | Show the page in the browser<br>*Interface: CustomTabsIntent.launchUrl* |
| ↳ | — | Result.success: no message, the UiState is unchanged (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return from the browser | S12 is shown again on the section "Về ứng dụng" with the same UiState (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Section displayed again after the return | UiState unchanged | Links returned | 1 address opened | isOnline = true | — | 1 page launched in the browser |

###### 3.1.9.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_003

#### Sequence: LD_AboutSupport_UC_001_SQ_003 — Open the terms of use in the system browser   (Scenario: LD_AboutSupport_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=ExternalLauncher · P6=NetworkMonitor · P7=AppDispatchers · P8=CustomTabsIntent
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready; AppInfoProvider = links from the build configuration; ExternalLauncher = Idle; NetworkMonitor = isOnline = true; CustomTabsIntent = Not launched
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Điều khoản sử dụng" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenTerms |
| 2.1.1 | SettingsViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value read from the StateFlow: true (the check comes before the browser is asked, A-F14-137) |
| 2.1.2 | SettingsViewModel | AppInfoProvider | AppInfoProvider.links() | — → AppLinks | sync |  | TERMS_URL from the build configuration, supplied by the owner before release (Q-if-F14-04) |
| 2.1.3 | SettingsViewModel | ExternalLauncher | ExternalLauncher.openUrl(url) | String → Result<Unit> | sync |  | url = TERMS_URL |
| 2.1.3.1 | ExternalLauncher | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | the page is launched on Main with the activity context |
| 2.1.3.2 | ExternalLauncher | CustomTabsIntent | CustomTabsIntent.launchUrl(context, url) | Context, Uri → Unit | sync |  | thread=Main; the browser shows the page, the app has 0 web views and loads 0 web pages |
| 2.1.4 | SettingsViewModel | SettingsViewModel | Result.success: no message, the UiState is unchanged (internal) | — | self |  |  |
| 3 | User | SettingsScreen | return from the browser with Back | — | async |  | thread=Main |
| 3.1 | SettingsScreen | SettingsScreen | S12 is shown again on the section "Về ứng dụng" with the same UiState (internal) | — | self |  | Output: SettingsScreen = section displayed again |

##### 3.1.9.2.3 Show the Open-Source Licences Without a Network

###### 3.1.9.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_004<br>
**Description:** The user chooses "Giấy phép mã nguồn mở" with no connection; the list comes from the packaged resource and no network request is made. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | AppDispatchers | Resources |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready, device has no network connection | Licence list not loaded | — | Raw licence resource packaged in the app |
| 1. Choose "Giấy phép mã nguồn mở" | Capture the choice and send the OpenLicences event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| 2. Load the packaged list | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | Ask for the licence list<br>*Interface: AppInfoProvider.licences* | Load the packaged list and return the entries<br>*Interface: AppInfoProvider.licences* | — | — |
| ↳ | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — |
| ↳ | — | — | Open the packaged licence list<br>*Interface: Resources.openRawResource* | — | Return the stream of the list<br>*Interface: Resources.openRawResource* |
| ↳ | — | — | parse 1 entry per bundled open-source component: component name and licence name (internal)<br>*Interface: Not needed* | — | — |
| 3. Show the list | — | build AboutState with the licences (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the list from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the licence list<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | show the list: component name and licence name of each entry (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Licence list displayed | About state holds the licences | List parsed from the resource | — | Stream opened and closed |

###### 3.1.9.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_004

#### Sequence: LD_AboutSupport_UC_001_SQ_004 — Show the open-source licences without a network   (Scenario: LD_AboutSupport_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=AppDispatchers · P6=Resources
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready, device has no network connection; AppInfoProvider = Licence list not loaded; Resources = Raw licence resource packaged in the app
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Giấy phép mã nguồn mở" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenLicences |
| 2.1.1 | SettingsViewModel | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the resource read |
| 2.1.2 | SettingsViewModel | AppInfoProvider | AppInfoProvider.licences() | — → List<LicenceEntry> | sync |  | the network state is not read: the list is local (A-F14-137, A-F14-153); main-safe |
| 2.1.2.1 | AppInfoProvider | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | withContext(io) inside the provider |
| 2.1.2.2 | AppInfoProvider | Resources | Resources.openRawResource(id) | Int → InputStream | sync |  | thread=Dispatchers.IO; the raw resource is generated at build time; 0 network requests |
| 2.1.2.3 | AppInfoProvider | AppInfoProvider | parse 1 entry per bundled open-source component: component name and licence name (internal) | — | self |  |  |
| 2.1.3 | SettingsViewModel | SettingsViewModel | build AboutState with the licences (internal) | — | self |  |  |
| 2.1.4 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.4.1 | SettingsScreen | SettingsScreen | show the list: component name and licence name of each entry (internal) | — | self |  | Output: SettingsScreen = licence list shown, 0 network requests |

##### 3.1.9.2.4 Replay the Quick Guide Without Choosing the Industry

###### 3.1.9.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_005<br>
**Description:** The user chooses "Xem lại hướng dẫn nhanh"; S12 emits a Navigate effect, S01 shows the 3 steps and nothing is written. Trigger: Touch

| Step | SettingsScreen | AppNavHost | OnboardingScreen | SettingsViewModel |
| --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Showing S12 | Not displayed | Ready, onboarding completed |
| 1. Choose "Xem lại hướng dẫn nhanh" | Capture the choice and send the ReplayQuickGuide event<br>*Interface: SettingsViewModel.onEvent* | — | — | Receive the event<br>*Interface: SettingsViewModel.onEvent* |
| 2. Emit the navigation effect | — | — | — | build the effect Navigate("onboarding?replay=true", null); no write, no read of the industries, the onboarding marker or the account state (internal)<br>*Interface: Not needed* |
| ↳ | Receive the effect<br>*Interface: SettingsViewModel.effects* | — | — | Emit the Navigate effect<br>*Interface: SettingsViewModel.effects* |
| ↳ | Perform the Navigate effect<br>*Interface: AppNavHost.navigate* | Go to the route of S01 with the replay flag<br>*Interface: AppNavHost.navigate* | — | — |
| 3. Show the 3 steps | — | Show S01 in replay mode<br>*Interface: OnboardingScreen.Content* | Show the 3 explanation steps in order<br>*Interface: OnboardingScreen.Content* | — |
| ↳ | — | — | show steps 1, 2 and 3 in order, with no industry step; 0 changes to the stored industries, the onboarding marker and the account state (internal)<br>*Interface: Not needed* | — |
| 4. Leave the replay | — | pop the back stack: S12 is displayed again on the section "Về ứng dụng" (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Section displayed again after the replay | S12 on the About section | 3 steps shown, 0 writes | UiState unchanged |

###### 3.1.9.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_005

#### Sequence: LD_AboutSupport_UC_001_SQ_005 — Replay the quick guide without choosing the industry   (Scenario: LD_AboutSupport_UC_001_SC_ALTERNATE_004)
Participants: P1=User · P2=SettingsScreen · P3=AppNavHost · P4=OnboardingScreen · P5=SettingsViewModel
Input States: SettingsScreen = The section "Về ứng dụng" displayed; AppNavHost = Showing S12; OnboardingScreen = Not displayed; SettingsViewModel = Ready, onboarding completed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Xem lại hướng dẫn nhanh" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent ReplayQuickGuide |
| 2.1.1 | SettingsViewModel | SettingsViewModel | build the effect Navigate("onboarding?replay=true", null); no write, no read of the industries, the onboarding marker or the account state (internal) | — | self |  | A-F14-152 |
| 2.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; Navigate(route = "onboarding?replay=true", sessionId = null) |
| 2.1.2.1 | SettingsScreen | AppNavHost | AppNavHost.navigate(route, sessionId) | String, String? → Unit | sync |  | route = onboarding?replay=true, sessionId = null |
| 2.1.2.1.1 | AppNavHost | OnboardingScreen | OnboardingScreen.Content(replay) | Boolean → Unit | sync |  | owned by F01 (SP-20, A-SP-42); replay = true |
| 2.1.2.1.1.1 | OnboardingScreen | OnboardingScreen | show steps 1, 2 and 3 in order, with no industry step; 0 changes to the stored industries, the onboarding marker and the account state (internal) | — | self |  | Output: OnboardingScreen = 3 steps, 0 industry screens |
| 3 | User | AppNavHost | leave the replay with Back | — | async |  | thread=Main |
| 3.1 | AppNavHost | AppNavHost | pop the back stack: S12 is displayed again on the section "Về ứng dụng" (internal) | — | self |  | Output: AppNavHost = S12 on the About section |

#### 3.1.9.3 Edge Scenario

*None defined.*

#### 3.1.9.4 Exception Scenario

##### 3.1.9.4.1 Show a Message When the Page Cannot Be Opened Without a Connection

###### 3.1.9.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AboutSupport_UC_001_SQ_006<br>
**Description:** The user chooses "Chính sách riêng tư" with no connection; the message is shown once, the browser is not called and S12 stays on the section. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | NetworkMonitor |
| --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready (CustomTabsIntent: Not launched) (ExternalLauncher: Idle) | isOnline = false |
| 1. Choose "Chính sách riêng tư" | Capture the choice Chính sách riêng tư and send the OpenPrivacyPolicy event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — |
| 2. Check the connection | — | Read the connectivity state<br>*Interface: NetworkMonitor.isOnline* | Return the StateFlow whose value is false<br>*Interface: NetworkMonitor.isOnline* |
| 3. Show the message and stay | — | evaluate the connectivity value (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive the effect<br>*Interface: SettingsViewModel.effects* | Emit the effect with the message no_network<br>*Interface: SettingsViewModel.effects* | — |
| ↳ | show the message once; S12 stays on the section "Về ứng dụng" and the app keeps running (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Message shown 1 time, section still displayed | UiState unchanged (CustomTabsIntent: Not launched) (ExternalLauncher: 0 open requests) | isOnline = false |

###### 3.1.9.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_001_SQ_006

#### Sequence: LD_AboutSupport_UC_001_SQ_006 — Show a message when the page cannot be opened without a connection   (Scenario: LD_AboutSupport_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=NetworkMonitor
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready (CustomTabsIntent: Not launched) (ExternalLauncher: Idle); NetworkMonitor = isOnline = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Chính sách riêng tư" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenPrivacyPolicy |
| 2.1.1 | SettingsViewModel | NetworkMonitor | NetworkMonitor.isOnline() | — → StateFlow<Boolean> | sync |  | value read from the StateFlow: false (the check comes before the browser is asked, A-F14-137) |
| 2.1.2 | SettingsViewModel | SettingsViewModel | evaluate the connectivity value (internal) | — | self | alt [isOnline = false] | the address is not read and the browser is not asked |
| 2.1.2.1 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; ShowSnackbar("no_network") = "Không có kết nối mạng. Hãy thử lại sau."; 1 message per choice; the same for "Điều khoản sử dụng" |
| 2.1.2.1.1 | SettingsScreen | SettingsScreen | show the message once; S12 stays on the section "Về ứng dụng" and the app keeps running (internal) | — | self |  | Output: SettingsScreen = message shown |
| 2.1.2.2 | — | — | — | — | — | else [isOnline = true] | see ALTERNATE_001 and ALTERNATE_002 |
| 2.1.2.3 | — | — | — | — | — | end |  |

---

### 3.1.10 AboutSupport – Send Feedback by Email

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AboutSupport_UC_002<br>
**Description:** The SW shall open the email app of the device with a message addressed to the feedback address, with the subject and the body prefilled and the sending left to the user, and shall tell the user and copy the address when the device has no email app.

#### 3.1.10.1 Main Scenario

##### 3.1.10.1.1 Open a Prefilled Email to the Feedback Address

###### 3.1.10.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_AboutSupport_UC_002_SQ_001<br>
**Description:** The user chooses "Gửi phản hồi"; the email app opens a new message with the address, the subject and the body prefilled and the user sends it. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | ExternalLauncher | AppDispatchers | Context |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready | links and appInfo available | Idle | — | An email app is installed |
| 1. Choose "Gửi phản hồi" | Capture the choice and send the SendFeedback event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — |
| 2. Build the message | — | Ask for the configured links<br>*Interface: AppInfoProvider.links* | Return the 3 configured links<br>*Interface: AppInfoProvider.links* | — | — | — |
| ↳ | — | Ask for the app version, the Android version and the device model<br>*Interface: AppInfoProvider.appInfo* | Return the 3 data items (main-safe, cached after the first read)<br>*Interface: AppInfoProvider.appInfo* | — | — | — |
| ↳ | — | build the subject "Phản hồi về Trợ lý Đạo diễn Livestream" and a body of 3 data items: app version, Android version, device model; no account id, no sign-in email, no log, no script content (internal)<br>*Interface: Not needed* | — | — | — | — |
| 3. Open the email app | — | Ask for a new message to the feedback address with the subject and the body<br>*Interface: ExternalLauncher.composeEmail* | — | Open the email app and return the result<br>*Interface: ExternalLauncher.composeEmail* | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| ↳ | — | — | — | Start the email app with the new message<br>*Interface: Context.startActivity* | — | Open the email app on a message that is not sent<br>*Interface: Context.startActivity* |
| ↳ | — | Result.success: nothing more to do, S12 stays on the section (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Section displayed | Message handed to the email app | Links and 3 data items returned | 1 email intent started | — | Email app on 1 new message with 1 recipient |

###### 3.1.10.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_002_SQ_001

#### Sequence: LD_AboutSupport_UC_002_SQ_001 — Open a prefilled email to the feedback address   (Scenario: LD_AboutSupport_UC_002_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=ExternalLauncher · P6=AppDispatchers · P7=Context
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready; AppInfoProvider = links and appInfo available; ExternalLauncher = Idle; Context = An email app is installed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Gửi phản hồi" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SendFeedback |
| 2.1.1 | SettingsViewModel | AppInfoProvider | AppInfoProvider.links() | — → AppLinks | sync |  | FEEDBACK_EMAIL from the build configuration, supplied by the owner before release (Q-if-F14-04) |
| 2.1.2 | SettingsViewModel | AppInfoProvider | AppInfoProvider.appInfo() | — → AppInfo | sync |  | main-safe suspend call: cached after the first read (the first read runs on the IO dispatcher inside the provider, see LD_AboutSupport_UC_001_SQ_001) |
| 2.1.3 | SettingsViewModel | SettingsViewModel | build the subject "Phản hồi về Trợ lý Đạo diễn Livestream" and a body of 3 data items: app version, Android version, device model; no account id, no sign-in email, no log, no script content (internal) | — | self |  | A-F14-137; BR-004: the app sends nothing by itself |
| 2.1.4 | SettingsViewModel | ExternalLauncher | ExternalLauncher.composeEmail(to, subject, body) | String, String, String → Result<Unit> | sync |  | to = FEEDBACK_EMAIL; subject and body prefilled; no attachment |
| 2.1.4.1 | ExternalLauncher | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | the intent is started on Main with the activity context |
| 2.1.4.2 | ExternalLauncher | Context | Context.startActivity(intent) | Intent → Unit | sync |  | thread=Main; ACTION_SENDTO with a mailto: address, EXTRA_SUBJECT and EXTRA_TEXT; no EXTRA_STREAM; the user edits and sends the message |
| 2.1.5 | SettingsViewModel | SettingsViewModel | Result.success: nothing more to do, S12 stays on the section (internal) | — | self |  | Output: Context = email app on 1 unsent message, 0 attachments, 0 messages sent by the app |

#### 3.1.10.2 Alternate Scenario

*None defined.*

#### 3.1.10.3 Edge Scenario

*None defined.*

#### 3.1.10.4 Exception Scenario

##### 3.1.10.4.1 Show a Message and Copy the Address When No Email App Exists

###### 3.1.10.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AboutSupport_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AboutSupport_UC_002_SQ_002<br>
**Description:** The user chooses "Gửi phản hồi" on a device without an email app; the message is shown once, the address is copied and S12 stays on the section. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppInfoProvider | ExternalLauncher | ClipboardGateway | AppDispatchers | Context |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | The section "Về ứng dụng" displayed | Ready | links and appInfo available | Idle | Clipboard holds other text | — | No email app installed |
| 1. Choose "Gửi phản hồi" | Capture the choice and send the SendFeedback event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — |
| 2. Build the message | — | Ask for the configured links<br>*Interface: AppInfoProvider.links* | Return the 3 configured links<br>*Interface: AppInfoProvider.links* | — | — | — | — |
| ↳ | — | Ask for the app version, the Android version and the device model<br>*Interface: AppInfoProvider.appInfo* | Return the 3 data items (main-safe, cached after the first read)<br>*Interface: AppInfoProvider.appInfo* | — | — | — | — |
| ↳ | — | build the subject "Phản hồi về Trợ lý Đạo diễn Livestream" and a body of 3 data items: app version, Android version, device model; no account id, no sign-in email, no log, no script content (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 3. Open the email app | — | Ask for a new message to the feedback address with the subject and the body<br>*Interface: ExternalLauncher.composeEmail* | — | Open the email app and return the result<br>*Interface: ExternalLauncher.composeEmail* | — | — | — |
| ↳ | — | — | — | Request the Main dispatcher<br>*Interface: AppDispatchers.main* | — | Provide the Main dispatcher<br>*Interface: AppDispatchers.main* | — |
| ↳ | — | — | — | Start the email app with the new message<br>*Interface: Context.startActivity* | — | — | Fail: no app handles the intent<br>*Interface: Context.startActivity* |
| ↳ | — | — | — | catch ActivityNotFoundException and return Result.failure(SettingsError.NoHandler) (internal)<br>*Interface: Not needed* | — | — | — |
| 4. Copy the address and tell the user | — | read the Result of composeEmail (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Copy the feedback address to the clipboard<br>*Interface: ClipboardGateway.writeText* | — | — | Put the text on the clipboard<br>*Interface: ClipboardGateway.writeText* | — | — |
| ↳ | Receive the effect<br>*Interface: SettingsViewModel.effects* | Emit the effect with the message no_email_app<br>*Interface: SettingsViewModel.effects* | — | — | — | — | — |
| ↳ | show the message once; S12 stays on the section "Về ứng dụng" and the app keeps running (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Message shown 1 time, section still displayed | No email app handled | — | Result.failure(NoHandler) | Clipboard holds FEEDBACK_EMAIL | — | No app started |

###### 3.1.10.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AboutSupport_UC_002_SQ_002

#### Sequence: LD_AboutSupport_UC_002_SQ_002 — Show a message and copy the address when no email app exists   (Scenario: LD_AboutSupport_UC_002_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppInfoProvider · P5=ExternalLauncher · P6=ClipboardGateway · P7=AppDispatchers · P8=Context
Input States: SettingsScreen = The section "Về ứng dụng" displayed; SettingsViewModel = Ready; AppInfoProvider = links and appInfo available; ExternalLauncher = Idle; ClipboardGateway = Clipboard holds other text; Context = No email app installed
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Gửi phản hồi" in the section "Về ứng dụng" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SendFeedback |
| 2.1.1 | SettingsViewModel | AppInfoProvider | AppInfoProvider.links() | — → AppLinks | sync |  | FEEDBACK_EMAIL from the build configuration, supplied by the owner before release (Q-if-F14-04) |
| 2.1.2 | SettingsViewModel | AppInfoProvider | AppInfoProvider.appInfo() | — → AppInfo | sync |  | main-safe suspend call: cached after the first read (the first read runs on the IO dispatcher inside the provider, see LD_AboutSupport_UC_001_SQ_001) |
| 2.1.3 | SettingsViewModel | SettingsViewModel | build the subject "Phản hồi về Trợ lý Đạo diễn Livestream" and a body of 3 data items: app version, Android version, device model; no account id, no sign-in email, no log, no script content (internal) | — | self |  | A-F14-137; BR-004: the app sends nothing by itself |
| 2.1.4 | SettingsViewModel | ExternalLauncher | ExternalLauncher.composeEmail(to, subject, body) | String, String, String → Result<Unit> | sync |  | to = FEEDBACK_EMAIL; subject and body prefilled; no attachment |
| 2.1.4.1 | ExternalLauncher | AppDispatchers | AppDispatchers.main() | — → CoroutineDispatcher | sync |  | the intent is started on Main with the activity context |
| 2.1.4.2 | ExternalLauncher | Context | Context.startActivity(intent) | Intent → Unit | sync |  | thread=Main; throws ActivityNotFoundException because no app handles ACTION_SENDTO |
| 2.1.4.3 | ExternalLauncher | ExternalLauncher | catch ActivityNotFoundException and return Result.failure(SettingsError.NoHandler) (internal) | — | self |  | A-F14-138 |
| 2.1.5 | SettingsViewModel | SettingsViewModel | read the Result of composeEmail (internal) | — | self | alt [Result.failure(NoHandler)] |  |
| 2.1.5.1 | SettingsViewModel | ClipboardGateway | ClipboardGateway.writeText(label, text) | String, String → Unit | sync |  | label = feedback address, text = the value of FEEDBACK_EMAIL; exactly 1 text |
| 2.1.5.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.effects() | — → SettingsUiEffect | async |  | thread=Main; ShowSnackbar("no_email_app") = "Không tìm thấy ứng dụng email. Địa chỉ phản hồi đã được chép vào bộ nhớ tạm."; 1 message per choice |
| 2.1.5.2.1 | SettingsScreen | SettingsScreen | show the message once; S12 stays on the section "Về ứng dụng" and the app keeps running (internal) | — | self |  | Output: SettingsScreen = message shown |
| 2.1.5.3 | — | — | — | — | — | else [Result.success] | see MAIN_001 |
| 2.1.5.4 | — | — | — | — | — | end |  |

---

### 3.1.11 AlertFeedback – Set the Vibration and the Ting Sound

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AlertFeedback_UC_001<br>
**Description:** The SW shall let the user turn the vibration and the "Âm Ting" sound on or off and choose the vibration level "Nhẹ", "Vừa" or "Mạnh" in the section "Phản hồi cảnh báo" of S12, shall keep the alert border, the alert banner and the flash limit always on, and shall use the current behavior as the default (vibration on at the level "Vừa", Ting on).

#### 3.1.11.1 Main Scenario

##### 3.1.11.1.1 Turn Off the Vibration and the Ting Sound

###### 3.1.11.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AlertFeedback_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_AlertFeedback_UC_001_SQ_001<br>
**Description:** The user turns off "Rung" and "Âm Ting"; both are stored on the device, the level is remembered and the next LIVE session produces no pulse and no Ting. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | DirectorClock | AppSettingsStore | AlertDispatcher | AppDispatchers | LiveActivityGate | DataStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Rung ON at Vừa, Âm Ting ON | Feedback defaults | No cue pending | feedback.vibrateOn = true, vibrateLevel = MEDIUM, tingOn = true | No alert pending | — | isLive = false | — |
| 1. Turn "Rung" off | Capture the switch and send the SetVibration event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the setting | — | map the event to SettingsChange.VibrateOn(false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Request the write of "Rung" off<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 3. Show the setting in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.feedback* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — | — |
| ↳ | — | rebuild the UiState: Rung OFF, the level control disabled but the level Vừa remembered (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 4. Turn "Âm Ting" off | Capture the switch and send the SetTing event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 5. Store the setting | — | map the event to SettingsChange.TingOn(false) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Request the write of "Âm Ting" off<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | — | Commit the preference file<br>*Interface: DataStore.edit* |
| 6. Show the setting in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | — | Emit the committed preference file<br>*Interface: DataStore.data* |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.feedback* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — | — |
| ↳ | — | rebuild the UiState: Âm Ting OFF (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| 7. The next LIVE session reads the settings | — | — | — | Return the StateFlow whose value holds the setting<br>*Interface: AppSettingsStore.feedback* | Read the vibration setting<br>*Interface: AppSettingsStore.feedback* | — | — | — |
| ↳ | — | — | — | — | vibration is OFF: HapticPlayer.pulse is not called, 0 pulses; the border, the banner and the flash limit of 3 per second stay on (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | — | — | Read the Ting setting<br>*Interface: AppSettingsStore.feedback* | Return the StateFlow whose value holds the setting<br>*Interface: AppSettingsStore.feedback* | — | — | — | — |
| ↳ | — | — | the Ting sound is OFF: AudioCuePlayer.playTing is not called, 0 Ting sounds (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Rung OFF, Âm Ting OFF, no switch for the border, the banner or the flash | Both OFF, level MEDIUM remembered | 0 Ting sounds | feedback.vibrateOn = false, tingOn = false, vibrateLevel = MEDIUM, kept after restart, 0 network requests | 0 pulses | — | isLive = false | — |

###### 3.1.11.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AlertFeedback_UC_001_SQ_001

#### Sequence: LD_AlertFeedback_UC_001_SQ_001 — Turn off the vibration and the Ting sound   (Scenario: LD_AlertFeedback_UC_001_SC_MAIN_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=DirectorClock · P6=AppSettingsStore · P7=AlertDispatcher · P8=AppDispatchers · P9=LiveActivityGate · P10=DataStore
Input States: SettingsScreen = Rung ON at Vừa, Âm Ting ON; SettingsViewModel = Feedback defaults; DirectorClock = No cue pending; AppSettingsStore = feedback.vibrateOn = true, vibrateLevel = MEDIUM, tingOn = true; AlertDispatcher = No alert pending; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | turn "Rung" off | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetVibration(on = false) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.VibrateOn(false) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.VibrateOn(false); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key vibrate_on = false; vibrate_level stays MEDIUM; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = feedback.vibrateOn false |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback() | — → FeedbackSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Rung OFF, the level control disabled but the level Vừa remembered (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Rung OFF, level control disabled |
| 4 | User | SettingsScreen | turn "Âm Ting" off | — | async |  | thread=Main |
| 4.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTing(on = false) |
| 4.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TingOn(false) (internal) | — | self |  |  |
| 4.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TingOn(false); main-safe |
| 4.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 4.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 4.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key ting_on = false; kept after a restart (reloaded by INIT) |
| 5 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 5.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = feedback.tingOn false |
| 5.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback() | — → FeedbackSettings | async |  | thread=Main |
| 5.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Âm Ting OFF (internal) | — | self |  |  |
| 5.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Âm Ting OFF |
| 6 | System | AlertDispatcher | an alert is raised in the next LIVE session | — | async |  | thread=Main |
| 6.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | hot path: the value is read from memory, no I/O; vibrateOn = false |
| 6.2 | AlertDispatcher | AlertDispatcher | vibration is OFF: HapticPlayer.pulse is not called, 0 pulses; the border, the banner and the flash limit of 3 per second stay on (internal) | — | self |  | Output: AlertDispatcher = 0 pulses |
| 7 | System | DirectorClock | a timeline cue is due in the next LIVE session | — | async |  | thread=Main |
| 7.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | hot path: the value is read from memory, no I/O; tingOn = false |
| 7.2 | DirectorClock | DirectorClock | the Ting sound is OFF: AudioCuePlayer.playTing is not called, 0 Ting sounds (internal) | — | self |  | Output: DirectorClock = 0 Ting sounds |

#### 3.1.11.2 Alternate Scenario

##### 3.1.11.2.1 Choose the Strong Vibration Level With a Preview

###### 3.1.11.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AlertFeedback_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AlertFeedback_UC_001_SQ_002<br>
**Description:** The user chooses "Mạnh"; the level is stored and the device vibrates once for 400 ms as a preview. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppSettingsStore | HapticPlayer | AppDispatchers | LiveActivityGate | DataStore | Vibrator |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Rung ON at Vừa, Âm Ting ON | Feedback defaults | feedback.vibrateOn = true, vibrateLevel = MEDIUM, tingOn = true | — | — | isLive = false | — | — |
| 1. Turn the level "Mạnh" on | Capture the switch and send the SetVibrationLevel event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — |
| 2. Store the setting | — | map the event to SettingsChange.VibrateLevel(STRONG) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Request the write of the level "Mạnh" on<br>*Interface: AppSettingsStore.update* | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — |
| ↳ | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — |
| 3. Play the preview | — | Play one preview pulse at the level STRONG<br>*Interface: HapticPlayer.pulse* | — | Vibrate once for 400 ms<br>*Interface: HapticPlayer.pulse* | — | — | — | — |
| ↳ | — | — | — | Vibrate for 400 ms<br>*Interface: Vibrator.vibrate* | — | — | — | Run the motor once<br>*Interface: Vibrator.vibrate* |
| 4. Show the setting in S12 | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — |
| ↳ | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.feedback* | Publish the new value from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — |
| ↳ | — | rebuild the UiState: level Mạnh selected, Rung and Âm Ting still ON (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — |
| → Output State | Level control shows Mạnh, Rung and Âm Ting ON | Level STRONG | feedback.vibrateLevel = STRONG, kept after restart | 1 preview pulse of 400 ms | — | isLive = false | — | 1 one-shot effect of 400 ms |

###### 3.1.11.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AlertFeedback_UC_001_SQ_002

#### Sequence: LD_AlertFeedback_UC_001_SQ_002 — Choose the strong vibration level with a preview   (Scenario: LD_AlertFeedback_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppSettingsStore · P5=HapticPlayer · P6=AppDispatchers · P7=LiveActivityGate · P8=DataStore · P9=Vibrator
Input States: SettingsScreen = Rung ON at Vừa, Âm Ting ON; SettingsViewModel = Feedback defaults; AppSettingsStore = feedback.vibrateOn = true, vibrateLevel = MEDIUM, tingOn = true; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | turn the level "Mạnh" on | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetVibrationLevel(STRONG) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.VibrateLevel(STRONG) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.VibrateLevel(STRONG); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key vibrate_level = STRONG; kept after a restart (reloaded by INIT) |
| 2.1.3 | SettingsViewModel | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | preview, level STRONG: 1 pulse of 400 ms; the preview runs in the ViewModel only and writes nothing (A-F14-151) |
| 2.1.3.1 | HapticPlayer | Vibrator | Vibrator.vibrate(vibrationEffect) | VibrationEffect → Unit | sync |  | one-shot effect of 400 ms |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = feedback.vibrateLevel STRONG |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback() | — → FeedbackSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: level Mạnh selected, Rung and Âm Ting still ON (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = level control shows Mạnh |

##### 3.1.11.2.2 Turn the Vibration and the Ting Sound Back On

###### 3.1.11.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_AlertFeedback_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_AlertFeedback_UC_001_SQ_003<br>
**Description:** The user turns "Rung" and "Âm Ting" on; the last level is restored, each switch plays one preview and the next LIVE session uses both settings. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | DirectorClock | AppSettingsStore | HapticPlayer | AudioCuePlayer | AlertDispatcher | AppDispatchers | LiveActivityGate | DataStore | Vibrator | SoundPool |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Rung OFF, Âm Ting OFF | Both OFF, level MEDIUM remembered | No cue pending | feedback.vibrateOn = false, tingOn = false, vibrateLevel = MEDIUM | — | — | No alert pending | — | isLive = false | — | — | — |
| 1. Turn "Rung" on | Capture the switch and send the SetVibration event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 2. Store the setting | — | map the event to SettingsChange.VibrateOn(true) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the write of "Rung" on<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | — | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — | — |
| 3. Play the preview | — | Play one preview pulse at the level MEDIUM<br>*Interface: HapticPlayer.pulse* | — | — | Vibrate once for 200 ms<br>*Interface: HapticPlayer.pulse* | — | — | — | — | — | — | — |
| ↳ | — | — | — | — | Vibrate for 200 ms<br>*Interface: Vibrator.vibrate* | — | — | — | — | — | Run the motor once<br>*Interface: Vibrator.vibrate* | — |
| 4. Show the setting in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | — | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.feedback* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: Rung ON at the level Vừa, level control available (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| 5. Turn "Âm Ting" on | Capture the switch and send the SetTing event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — | — | — |
| 6. Store the setting | — | map the event to SettingsChange.TingOn(true) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | — | Request the write of "Âm Ting" on<br>*Interface: AppSettingsStore.update* | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — | — |
| ↳ | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | — | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — | — |
| 7. Play the preview | — | Play the Ting sound once as a preview<br>*Interface: AudioCuePlayer.playTing* | — | — | — | Play the loaded sample once<br>*Interface: AudioCuePlayer.playTing* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Play the Ting sample once<br>*Interface: SoundPool.play* | — | — | — | — | — | Play the sample on the notification stream<br>*Interface: SoundPool.play* |
| 8. Show the setting in S12 | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | — | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — | — |
| ↳ | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.feedback* | — | Publish the new value from memory<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: Âm Ting ON (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — | — | — |
| 9. The next LIVE session reads the settings | — | — | — | Return the StateFlow whose value holds the setting<br>*Interface: AppSettingsStore.feedback* | — | — | Read the vibration setting<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — |
| ↳ | — | — | — | — | Vibrate once for 200 ms<br>*Interface: HapticPlayer.pulse* | — | Play one pulse at the stored level<br>*Interface: HapticPlayer.pulse* | — | — | — | — | — |
| ↳ | — | — | — | — | Vibrate for 200 ms<br>*Interface: Vibrator.vibrate* | — | — | — | — | — | Run the motor once<br>*Interface: Vibrator.vibrate* | — |
| ↳ | — | — | Read the Ting setting<br>*Interface: AppSettingsStore.feedback* | Return the StateFlow whose value holds the setting<br>*Interface: AppSettingsStore.feedback* | — | — | — | — | — | — | — | — |
| ↳ | — | — | Play the Ting sound for the cue<br>*Interface: AudioCuePlayer.playTing* | — | — | Play the loaded sample once<br>*Interface: AudioCuePlayer.playTing* | — | — | — | — | — | — |
| ↳ | — | — | — | — | — | Play the Ting sample once<br>*Interface: SoundPool.play* | — | — | — | — | — | Play the sample on the notification stream<br>*Interface: SoundPool.play* |
| → Output State | Rung ON at Vừa, Âm Ting ON | Both ON, level MEDIUM | 1 Ting sound | feedback.vibrateOn = true, tingOn = true, vibrateLevel = MEDIUM, kept after restart | 1 preview pulse of 200 ms, then 1 alert pulse | 1 preview Ting, then 1 cue Ting | 1 pulse | — | isLive = false | — | 2 one-shot effects of 200 ms | 2 plays of the Ting sample |

###### 3.1.11.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_AlertFeedback_UC_001_SQ_003

#### Sequence: LD_AlertFeedback_UC_001_SQ_003 — Turn the vibration and the Ting sound back on   (Scenario: LD_AlertFeedback_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=SettingsViewModel · P5=DirectorClock · P6=AppSettingsStore · P7=HapticPlayer · P8=AudioCuePlayer · P9=AlertDispatcher · P10=AppDispatchers · P11=LiveActivityGate · P12=DataStore · P13=Vibrator · P14=SoundPool
Input States: SettingsScreen = Rung OFF, Âm Ting OFF; SettingsViewModel = Both OFF, level MEDIUM remembered; DirectorClock = No cue pending; AppSettingsStore = feedback.vibrateOn = false, tingOn = false, vibrateLevel = MEDIUM; AlertDispatcher = No alert pending; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | turn "Rung" on | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetVibration(on = true) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.VibrateOn(true) (internal) | — | self |  | Output: SettingsViewModel = Rung ON, level MEDIUM |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.VibrateOn(true); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133); Output: LiveActivityGate = isLive = false |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key vibrate_on = true; vibrate_level stays MEDIUM; kept after a restart (reloaded by INIT) |
| 2.1.3 | SettingsViewModel | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | preview, level MEDIUM: 1 pulse of 200 ms; the preview runs in the ViewModel only and writes nothing (A-F14-151) |
| 2.1.3.1 | HapticPlayer | Vibrator | Vibrator.vibrate(vibrationEffect) | VibrationEffect → Unit | sync |  | one-shot effect of 200 ms; Output: Vibrator = 1 one-shot effect of 200 ms (preview); HapticPlayer = 1 preview pulse of 200 ms |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = feedback.vibrateOn true |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback() | — → FeedbackSettings | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Rung ON at the level Vừa, level control available (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Rung ON, level control available |
| 4 | User | SettingsScreen | turn "Âm Ting" on | — | async |  | thread=Main |
| 4.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetTing(on = true) |
| 4.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.TingOn(true) (internal) | — | self |  |  |
| 4.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.TingOn(true); main-safe |
| 4.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 4.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 4.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key ting_on = true; kept after a restart (reloaded by INIT) |
| 4.1.3 | SettingsViewModel | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | preview: the Ting sample plays once on the notification usage; the preview writes nothing (A-F14-146, A-F14-151); Output: AudioCuePlayer = 1 preview Ting |
| 4.1.3.1 | AudioCuePlayer | SoundPool | SoundPool.play(soundID, leftVolume, rightVolume, priority, loop, rate) | Int, Float, Float, Int, Int, Float → Int | sync |  | loop = 0, rate = 1.0; the pool was configured for the notification usage (Q-if-F14-05); Output: SoundPool = 1 play of the Ting sample (preview) |
| 5 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 5.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = feedback.tingOn true |
| 5.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.feedback() | — → FeedbackSettings | async |  | thread=Main |
| 5.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Âm Ting ON (internal) | — | self |  |  |
| 5.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = Âm Ting ON |
| 6 | System | AlertDispatcher | an alert is raised in the next LIVE session | — | async |  | thread=Main |
| 6.1 | AlertDispatcher | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | hot path: the value is read from memory, no I/O; vibrateOn = true, vibrateLevel = MEDIUM |
| 6.2 | AlertDispatcher | HapticPlayer | HapticPlayer.pulse(level) | HapticLevel → Unit | sync |  | level MEDIUM: 1 pulse of 200 ms; Output: AlertDispatcher = 1 pulse |
| 6.2.1 | HapticPlayer | Vibrator | Vibrator.vibrate(vibrationEffect) | VibrationEffect → Unit | sync |  | one-shot effect of 200 ms; Output: Vibrator = 2 one-shot effects of 200 ms in total |
| 7 | System | DirectorClock | a timeline cue is due in the next LIVE session | — | async |  | thread=Main |
| 7.1 | DirectorClock | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | hot path: the value is read from memory, no I/O; tingOn = true; Output: AppSettingsStore = feedback.vibrateOn true, tingOn true, vibrateLevel MEDIUM, kept after restart |
| 7.2 | DirectorClock | AudioCuePlayer | AudioCuePlayer.playTing() | — → Unit | sync |  | 1 Ting sound for the cue; Output: DirectorClock = 1 Ting sound; AudioCuePlayer = 1 cue Ting |
| 7.2.1 | AudioCuePlayer | SoundPool | SoundPool.play(soundID, leftVolume, rightVolume, priority, loop, rate) | Int, Float, Float, Int, Int, Float → Int | sync |  | loop = 0, rate = 1.0; Output: SoundPool = 2 plays of the Ting sample in total |

#### 3.1.11.3 Edge Scenario

##### 3.1.11.3.1 Use the Defaults When No Alert Feedback Setting Is Stored

###### 3.1.11.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AlertFeedback_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_AlertFeedback_UC_001_SQ_004<br>
**Description:** The user opens "Phản hồi cảnh báo" with nothing stored; S12 shows Rung ON at Vừa and Âm Ting ON and writes nothing. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppSettingsStore | HapticPlayer | Vibrator |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 displayed, section not opened | Ready | vibrate_on, vibrate_level and ting_on absent | Vibration motor present | — |
| 1. Open the section | Send the OpenSection event<br>*Interface: SettingsViewModel.onEvent* | Receive the event; no SettingsChange is created<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| 2. Read the defaults | — | Read the alert feedback settings<br>*Interface: AppSettingsStore.feedback* | Return the StateFlow whose value holds the defaults<br>*Interface: AppSettingsStore.feedback* | — | — |
| ↳ | — | Ask whether the device can vibrate<br>*Interface: HapticPlayer.isAvailable* | — | Return true<br>*Interface: HapticPlayer.isAvailable* | — |
| ↳ | — | — | — | Ask the system for a vibration motor<br>*Interface: Vibrator.hasVibrator* | Return true<br>*Interface: Vibrator.hasVibrator* |
| 3. Show the defaults | — | rebuild the UiState: Rung ON, level Vừa selected (exactly 1 level), Âm Ting ON, vibrationAvailable = true (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the section from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the defaults<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | show Rung ON with the level Vừa selected and Âm Ting ON; no switch for the border, the banner or the flash (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Rung ON, level Vừa, Âm Ting ON | Defaults shown | 0 values written, keys still absent | Available | 1 vibration motor |

###### 3.1.11.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AlertFeedback_UC_001_SQ_004

#### Sequence: LD_AlertFeedback_UC_001_SQ_004 — Use the defaults when no alert feedback setting is stored   (Scenario: LD_AlertFeedback_UC_001_SC_EDGE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppSettingsStore · P5=HapticPlayer · P6=Vibrator
Input States: SettingsScreen = S12 displayed, section not opened; SettingsViewModel = Ready; AppSettingsStore = vibrate_on, vibrate_level and ting_on absent; HapticPlayer = Vibration motor present
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | open the section "Phản hồi cảnh báo" of S12 | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenSection(ALERT_FEEDBACK) |
| 2.1.1 | SettingsViewModel | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | value read from memory: absent keys give the defaults vibrateOn = true, vibrateLevel = MEDIUM, tingOn = true; 0 calls to update, so 0 values written (A-F14-123) |
| 2.1.2 | SettingsViewModel | HapticPlayer | HapticPlayer.isAvailable() | — → Boolean | sync |  | value true: the device has a vibration motor |
| 2.1.2.1 | HapticPlayer | Vibrator | Vibrator.hasVibrator() | — → Boolean | sync |  | the system reports 1 vibration motor |
| 2.1.3 | SettingsViewModel | SettingsViewModel | rebuild the UiState: Rung ON, level Vừa selected (exactly 1 level), Âm Ting ON, vibrationAvailable = true (internal) | — | self |  | Output: SettingsViewModel = defaults shown |
| 2.1.4 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.4.1 | SettingsScreen | SettingsScreen | show Rung ON with the level Vừa selected and Âm Ting ON; no switch for the border, the banner or the flash (internal) | — | self |  | Output: SettingsScreen = Rung ON, Vừa, Âm Ting ON |

#### 3.1.11.4 Exception Scenario

##### 3.1.11.4.1 Show the Vibration Control as Unavailable When the Device Has No Vibration Motor

###### 3.1.11.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AlertFeedback_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AlertFeedback_UC_001_SQ_005<br>
**Description:** The user opens "Phản hồi cảnh báo" on a device without a vibration motor; "Rung" is OFF and disabled with the note, "Âm Ting" stays available and nothing is written. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppSettingsStore | HapticPlayer | Vibrator |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 displayed, section not opened | Ready | feedback stored or default | No vibration motor | 0 vibration motors |
| 1. Open the section | Send the OpenSection event<br>*Interface: SettingsViewModel.onEvent* | Receive the event; no SettingsChange is created<br>*Interface: SettingsViewModel.onEvent* | — | — | — |
| 2. Ask whether the device can vibrate | — | Read the alert feedback settings<br>*Interface: AppSettingsStore.feedback* | Return the StateFlow whose value holds the setting<br>*Interface: AppSettingsStore.feedback* | — | — |
| ↳ | — | Ask whether the device can vibrate<br>*Interface: HapticPlayer.isAvailable* | — | Return false<br>*Interface: HapticPlayer.isAvailable* | — |
| ↳ | — | — | — | Ask the system for a vibration motor<br>*Interface: Vibrator.hasVibrator* | Return false<br>*Interface: Vibrator.hasVibrator* |
| 3. Show the unavailable control | — | rebuild the UiState: vibrationAvailable = false, so Rung is shown OFF and disabled with no selectable level, the note no_vibrator, Âm Ting available (internal)<br>*Interface: Not needed* | — | — | — |
| ↳ | Render the section from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the unavailable vibration<br>*Interface: SettingsViewModel.uiState* | — | — | — |
| ↳ | show Rung OFF and disabled with the note "Máy này không có bộ rung." once, Âm Ting available, border and banner unchanged (internal)<br>*Interface: Not needed* | — | — | — | — |
| → Output State | Rung OFF and disabled with the note, Âm Ting available | vibrationAvailable = false | 0 values written | Reports not available | No vibration motor |

###### 3.1.11.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AlertFeedback_UC_001_SQ_005

#### Sequence: LD_AlertFeedback_UC_001_SQ_005 — Show the vibration control as unavailable when the device has no vibration motor   (Scenario: LD_AlertFeedback_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppSettingsStore · P5=HapticPlayer · P6=Vibrator
Input States: SettingsScreen = S12 displayed, section not opened; SettingsViewModel = Ready; AppSettingsStore = feedback stored or default; HapticPlayer = No vibration motor; Vibrator = 0 vibration motors
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | open the section "Phản hồi cảnh báo" of S12 | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenSection(ALERT_FEEDBACK) |
| 2.1.1 | SettingsViewModel | AppSettingsStore | AppSettingsStore.feedback() | — → StateFlow<FeedbackSettings> | sync |  | value read from memory; 0 values written |
| 2.1.2 | SettingsViewModel | HapticPlayer | HapticPlayer.isAvailable() | — → Boolean | sync |  | value false: the device has no vibration motor (A-F14-139) |
| 2.1.2.1 | HapticPlayer | Vibrator | Vibrator.hasVibrator() | — → Boolean | sync |  | the system reports 0 vibration motors |
| 2.1.3 | SettingsViewModel | SettingsViewModel | rebuild the UiState: vibrationAvailable = false, so Rung is shown OFF and disabled with no selectable level, the note no_vibrator, Âm Ting available (internal) | — | self |  | Output: SettingsViewModel = vibration unavailable |
| 2.1.4 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.4.1 | SettingsScreen | SettingsScreen | show Rung OFF and disabled with the note "Máy này không có bộ rung." once, Âm Ting available, border and banner unchanged (internal) | — | self |  | Output: SettingsScreen = Rung disabled with the note, Âm Ting available; 0 pulses, 0 values written |

---

### 3.1.12 AppLanguage – Choose the App Language

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_AppLanguage_UC_001<br>
**Description:** The SW shall let the user choose the app language "Tiếng Việt" or "English" in the section "Ngôn ngữ" of S12, shall switch every user-visible UI string to the chosen language at once, and shall keep the dictionary, the script text and the speech recognition in Vietnamese.

#### 3.1.12.1 Main Scenario

##### 3.1.12.1.1 Switch the App to English

###### 3.1.12.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppLanguage_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_AppLanguage_UC_001_SQ_001<br>
**Description:** The user chooses "English"; the language is stored, applied at once as the per-app language and kept after a restart; the dictionary, the script and the ASR stay Vietnamese. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppearanceViewModel | AppearanceAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | AppCompatDelegate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Language control shows Tiếng Việt | Language vi | Ready | Per-app language vi | locale.tag = vi | — | isLive = false | — | — |
| 1. Choose "English" | Capture the choice "English" and send the SetLanguage event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — |
| 2. Store the language | — | map the event to SettingsChange.Locale(en) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Request the write of the language "English"<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — |
| 3. Show the choice in S12 | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.locale* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.locale* | — | — | — | — |
| ↳ | — | rebuild the UiState: language control shows "English" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — |
| 4. Apply the language to the app | — | — | Receive the new language<br>*Interface: AppSettingsStore.locale* | — | Publish the new language from memory<br>*Interface: AppSettingsStore.locale* | — | — | — | — |
| ↳ | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Apply the language English<br>*Interface: AppearanceAdapter.applyLocale* | Set the per-app language en<br>*Interface: AppearanceAdapter.applyLocale* | — | — | — | — | — |
| ↳ | — | — | — | Set the application locale list to en<br>*Interface: AppCompatDelegate.setApplicationLocales* | — | — | — | — | Store the list and recreate the activity with the English resource set<br>*Interface: AppCompatDelegate.setApplicationLocales* |
| ↳ | — | — | — | — | — | — | — | — | the activity is recreated with the English resource set; every user-visible string is read from it at once, with no manual restart (internal)<br>*Interface: Not needed* |
| → Output State | Language control shows English, names Tiếng Việt and English not translated | Language en | Applied en | Per-app language en | locale.tag = en, on the device only, kept after restart | — | isLive = false | — | Locale list [en] |

###### 3.1.12.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppLanguage_UC_001_SQ_001

#### Sequence: LD_AppLanguage_UC_001_SQ_001 — Switch the app to English   (Scenario: LD_AppLanguage_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppearanceViewModel · P5=AppearanceAdapter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore · P10=AppCompatDelegate
Input States: SettingsScreen = Language control shows Tiếng Việt; SettingsViewModel = Language vi; AppearanceViewModel = Ready; AppearanceAdapter = Per-app language vi; AppSettingsStore = locale.tag = vi; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "English" in the section "Ngôn ngữ" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetLanguage(tag = en) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Locale(en) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Locale(en); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key locale_tag = en; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = locale.tag en |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.locale() | — → LocaleSetting | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: language control shows "English" (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = language control shows "English" |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.locale() | — → LocaleSetting | async |  | thread=Main; the collector registered in INIT receives the new language |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now (S12 cannot be opened in LIVE, A-F14-150) |
| 3.3.2 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.applyLocale(tag) | String → Result<Unit> | sync |  | tag = en; applied because it differs from the current per-app language |
| 3.3.2.1 | AppearanceAdapter | AppCompatDelegate | AppCompatDelegate.setApplicationLocales(locales) | LocaleListCompat → Unit | sync |  | thread=Main; locale list = [en]; the per-app language API of Android 13 or newer, the AppCompat compatibility store below it (A-F14-136, Q-if-F14-01) |
| 3.3.2.1.1 | AppCompatDelegate | AppCompatDelegate | the activity is recreated with the English resource set; every user-visible string is read from it at once, with no manual restart (internal) | — | self |  | Output: AppCompatDelegate = locale list [en]; the dictionary terms, the script text and the speech recognition language stay Vietnamese |

#### 3.1.12.2 Alternate Scenario

##### 3.1.12.2.1 Switch the App Back to Vietnamese

###### 3.1.12.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppLanguage_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_AppLanguage_UC_001_SQ_002<br>
**Description:** The user chooses "Tiếng Việt"; the language is stored and every string comes from the Vietnamese resource set at once. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | AppearanceViewModel | AppearanceAdapter | AppSettingsStore | AppDispatchers | LiveActivityGate | DataStore | AppCompatDelegate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Language control shows English | Language en | Ready | Per-app language en | locale.tag = en | — | isLive = false | — | — |
| 1. Choose "Tiếng Việt" | Capture the choice "Tiếng Việt" and send the SetLanguage event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — |
| 2. Store the language | — | map the event to SettingsChange.Locale(vi) (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Request the write of the language "Tiếng Việt"<br>*Interface: AppSettingsStore.update* | — | — | Check the live state and persist the value<br>*Interface: AppSettingsStore.update* | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | — | Write the key in one atomic transaction<br>*Interface: DataStore.edit* | — | — | Commit the preference file<br>*Interface: DataStore.edit* | — |
| 3. Show the choice in S12 | — | — | — | — | Receive the new preferences<br>*Interface: DataStore.data* | — | — | Emit the committed preference file<br>*Interface: DataStore.data* | — |
| ↳ | — | — | — | — | update the in-memory StateFlow of the group (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Receive the new value<br>*Interface: AppSettingsStore.locale* | — | — | Publish the new value from memory<br>*Interface: AppSettingsStore.locale* | — | — | — | — |
| ↳ | — | rebuild the UiState: language control shows "Tiếng Việt" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | Render the new state<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — |
| 4. Apply the language to the app | — | — | Receive the new language<br>*Interface: AppSettingsStore.locale* | — | Publish the new language from memory<br>*Interface: AppSettingsStore.locale* | — | — | — | — |
| ↳ | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — | — |
| ↳ | — | — | Apply the language Vietnamese<br>*Interface: AppearanceAdapter.applyLocale* | Set the per-app language vi<br>*Interface: AppearanceAdapter.applyLocale* | — | — | — | — | — |
| ↳ | — | — | — | Set the application locale list to vi<br>*Interface: AppCompatDelegate.setApplicationLocales* | — | — | — | — | Store the list and recreate the activity with the Vietnamese resource set<br>*Interface: AppCompatDelegate.setApplicationLocales* |
| ↳ | — | — | — | — | — | — | — | — | the activity is recreated with the Vietnamese resource set; every user-visible string is read from it at once, with no manual restart (internal)<br>*Interface: Not needed* |
| → Output State | Language control shows Tiếng Việt | Language vi | Applied vi | Per-app language vi | locale.tag = vi, kept after restart | — | isLive = false | — | Locale list [vi] |

###### 3.1.12.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppLanguage_UC_001_SQ_002

#### Sequence: LD_AppLanguage_UC_001_SQ_002 — Switch the app back to Vietnamese   (Scenario: LD_AppLanguage_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=AppearanceViewModel · P5=AppearanceAdapter · P6=AppSettingsStore · P7=AppDispatchers · P8=LiveActivityGate · P9=DataStore · P10=AppCompatDelegate
Input States: SettingsScreen = Language control shows English; SettingsViewModel = Language en; AppearanceViewModel = Ready; AppearanceAdapter = Per-app language en; AppSettingsStore = locale.tag = en; LiveActivityGate = isLive = false
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Tiếng Việt" in the section "Ngôn ngữ" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SetLanguage(tag = vi) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | map the event to SettingsChange.Locale(vi) (internal) | — | self |  |  |
| 2.1.2 | SettingsViewModel | AppSettingsStore | AppSettingsStore.update(change) | SettingsChange → Result<Unit> | sync |  | SettingsChange.Locale(vi); main-safe |
| 2.1.2.1 | AppSettingsStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false, so the write is allowed (A-F14-133) |
| 2.1.2.2 | AppSettingsStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the DataStore write |
| 2.1.2.3 | AppSettingsStore | DataStore | DataStore.edit(transform) | PrefsEdit → Preferences | sync |  | thread=Dispatchers.IO; writes key locale_tag = vi; kept after a restart (reloaded by INIT) |
| 3 | DataStore | AppSettingsStore | DataStore.data() | — → Preferences | async |  | thread=Dispatchers.IO; the committed file reaches the collector registered in INIT |
| 3.1 | AppSettingsStore | AppSettingsStore | update the in-memory StateFlow of the group (internal) | — | self |  | Output: AppSettingsStore = locale.tag vi |
| 3.2 | AppSettingsStore | SettingsViewModel | AppSettingsStore.locale() | — → LocaleSetting | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: language control shows "Tiếng Việt" (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = language control shows "Tiếng Việt" |
| 3.3 | AppSettingsStore | AppearanceViewModel | AppSettingsStore.locale() | — → LocaleSetting | async |  | thread=Main; the collector registered in INIT receives the new language |
| 3.3.1 | AppearanceViewModel | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the change is applied now (S12 cannot be opened in LIVE, A-F14-150) |
| 3.3.2 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.applyLocale(tag) | String → Result<Unit> | sync |  | tag = vi; applied because it differs from the current per-app language |
| 3.3.2.1 | AppearanceAdapter | AppCompatDelegate | AppCompatDelegate.setApplicationLocales(locales) | LocaleListCompat → Unit | sync |  | thread=Main; locale list = [vi]; the per-app language API of Android 13 or newer, the AppCompat compatibility store below it (A-F14-136, Q-if-F14-01) |
| 3.3.2.1.1 | AppCompatDelegate | AppCompatDelegate | the activity is recreated with the Vietnamese resource set; every user-visible string is read from it at once, with no manual restart (internal) | — | self |  | Output: AppCompatDelegate = locale list [vi]; the dictionary terms, the script text and the speech recognition language stay Vietnamese |

#### 3.1.12.3 Edge Scenario

##### 3.1.12.3.1 Use Vietnamese by Default Whatever the System Language Is

###### 3.1.12.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppLanguage_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_AppLanguage_UC_001_SQ_003<br>
**Description:** The app starts with no stored language on a device whose system language is English; the app language is set to `vi`, S12 shows "Tiếng Việt" and no value is written. Trigger: System

| Step | SettingsScreen | AppThemeHost | AppNavHost | SettingsViewModel | AppearanceViewModel | AppearanceAdapter | AppSettingsStore | AppCompatDelegate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | S12 not displayed | Not drawn | — | Not created | Not created (LiveActivityGate: isLive = false) | Per-app language not set, system language English | locale.tag absent (default vi) | — |
| 1. Apply the default language at the first screen | — | Start the root theme and collect the appearance<br>*Interface: AppThemeHost.AppTheme* | Wrap the themed screens in the app theme<br>*Interface: AppThemeHost.AppTheme* | — | — | — | — | — |
| ↳ | — | Collect the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | Create the ViewModel and provide the AppearanceState<br>*Interface: AppearanceViewModel.appearance* | — | — | — |
| ↳ | — | — | — | — | Read the stored language<br>*Interface: AppSettingsStore.locale* | — | Return the locale StateFlow holding the default vi<br>*Interface: AppSettingsStore.locale* | — |
| ↳ | — | — | — | — | Apply the default language vi<br>*Interface: AppearanceAdapter.applyLocale* | Set the per-app language vi<br>*Interface: AppearanceAdapter.applyLocale* | — | — |
| ↳ | — | — | — | — | — | Set the application locale list to vi<br>*Interface: AppCompatDelegate.setApplicationLocales* | — | Store the list; the first screen is drawn from the Vietnamese resource set<br>*Interface: AppCompatDelegate.setApplicationLocales* |
| ↳ | — | — | — | — | — | — | — | the first screen is drawn in Vietnamese although the system language is English (internal)<br>*Interface: Not needed* |
| 2. Open S12 and show the default | Collect the UiState of S12<br>*Interface: SettingsViewModel.uiState* | — | — | Create the ViewModel and provide the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| ↳ | — | — | — | Read the language<br>*Interface: AppSettingsStore.locale* | — | — | Return the locale StateFlow holding the default<br>*Interface: AppSettingsStore.locale* | — |
| ↳ | — | — | — | build the UiState: language control shows Tiếng Việt selected, exactly 1 of 2 options selected (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | Render the language control from the UiState<br>*Interface: SettingsViewModel.uiState* | — | — | Publish the UiState with the default language<br>*Interface: SettingsViewModel.uiState* | — | — | — | — |
| ↳ | show Tiếng Việt selected (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Tiếng Việt selected | Painting in Vietnamese | — | Language vi | Applied vi | Per-app language vi | locale.tag absent, 0 values written at launch | Locale list [vi] |

###### 3.1.12.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppLanguage_UC_001_SQ_003

#### Sequence: LD_AppLanguage_UC_001_SQ_003 — Use Vietnamese by default whatever the system language is   (Scenario: LD_AppLanguage_UC_001_SC_EDGE_001)
Participants: P1=User · P2=System · P3=SettingsScreen · P4=AppThemeHost · P5=AppNavHost · P6=SettingsViewModel · P7=AppearanceViewModel · P8=AppearanceAdapter · P9=AppSettingsStore · P10=AppCompatDelegate
Input States: SettingsScreen = S12 not displayed; AppThemeHost = Not drawn; SettingsViewModel = Not created; AppearanceViewModel = Not created (LiveActivityGate: isLive = false); AppearanceAdapter = Per-app language not set, system language English; AppSettingsStore = locale.tag absent (default vi)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Step 1 only: app process started, settings loaded with no stored language (AppStartInitializer done); the rows below create the themed screen |
| 2 | System | AppNavHost | the user launches the app; the first screen is composed | — | async |  | Trigger: System; thread=Main |
| 2.1 | AppNavHost | AppThemeHost | AppThemeHost.AppTheme(content) | UiContent → Unit | sync |  | wraps the 12 themed screens |
| 2.1.1 | AppThemeHost | AppearanceViewModel | AppearanceViewModel.appearance() | — → StateFlow<AppearanceState> | sync |  | collector registered (architectural subscription); Hilt creates the ViewModel |
| 2.1.1.1 | AppearanceViewModel | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | value read from memory: no stored tag, so the tag is vi (default); the system language is not read; 0 values written (A-F14-123, A-F14-136) |
| 2.1.1.2 | AppearanceViewModel | AppearanceAdapter | AppearanceAdapter.applyLocale(tag) | String → Result<Unit> | sync |  | tag = vi; set at the first launch because the per-app language is not set yet |
| 2.1.1.2.1 | AppearanceAdapter | AppCompatDelegate | AppCompatDelegate.setApplicationLocales(locales) | LocaleListCompat → Unit | sync |  | thread=Main; locale list = [vi]; kept by the per-app language store, not by the settings DataStore |
| 2.1.1.2.1.1 | AppCompatDelegate | AppCompatDelegate | the first screen is drawn in Vietnamese although the system language is English (internal) | — | self |  | Output: AppCompatDelegate = locale list [vi] |
| 3 | User | SettingsScreen | open Cài đặt (S12) from the navigation | — | async |  | Trigger: Touch; thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.uiState() | — → StateFlow<SettingsUiState> | sync |  | collector registered (architectural subscription); the ViewModel of S12 is created |
| 3.1.1 | SettingsViewModel | AppSettingsStore | AppSettingsStore.locale() | — → StateFlow<LocaleSetting> | sync |  | value read from memory: tag vi (default) |
| 3.1.2 | SettingsViewModel | SettingsViewModel | build the UiState: language control shows Tiếng Việt selected, exactly 1 of 2 options selected (internal) | — | self |  |  |
| 3.1.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 3.1.3.1 | SettingsScreen | SettingsScreen | show Tiếng Việt selected (internal) | — | self |  | Output: SettingsScreen = Tiếng Việt selected |

#### 3.1.12.4 Exception Scenario

##### 3.1.12.4.1 Show the Vietnamese Text When an English String Is Missing

###### 3.1.12.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_AppLanguage_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_AppLanguage_UC_001_SQ_004<br>
**Description:** The language is English and one string has no English translation; the screen shows the Vietnamese text of that string and no blank text or identifier. Trigger: Touch

| Step | SettingsScreen |
| --- | --- | --- |
| Input State | Language English, a string without English translation on this screen (AppCompatDelegate: Locale list [en]) (AppSettingsStore: locale.tag = en) |
| 1. Open a screen that holds the untranslated string | resolve each string by its id: the English set has no entry, so the default resource set (Vietnamese, `res/values`) is used (internal)<br>*Interface: Not needed* |
| ↳ | draw the untranslated string in Vietnamese and every other string in English; 0 blank texts, 0 string ids, no crash (internal)<br>*Interface: Not needed* |
| → Output State | Untranslated string shown in Vietnamese, others in English (AppCompatDelegate: Locale list [en] unchanged) (AppSettingsStore: locale.tag = en unchanged) |

###### 3.1.12.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_AppLanguage_UC_001_SQ_004

#### Sequence: LD_AppLanguage_UC_001_SQ_004 — Show the Vietnamese text when an English string is missing   (Scenario: LD_AppLanguage_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen
Input States: SettingsScreen = Language English, a string without English translation on this screen (AppCompatDelegate: Locale list [en]) (AppSettingsStore: locale.tag = en)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | SettingsScreen | open a screen of the app whose layout holds a string present in the Vietnamese set and absent from the English set | — | async |  | Trigger: Touch; Trigger: Touch; thread=Main |
| 1.1 | SettingsScreen | SettingsScreen | resolve each string by its id: the English set has no entry, so the default resource set (Vietnamese, `res/values`) is used (internal) | — | self |  | A-F14-136: the Vietnamese strings are the default resources and the English ones override them |
| 1.2 | SettingsScreen | SettingsScreen | draw the untranslated string in Vietnamese and every other string in English; 0 blank texts, 0 string ids, no crash (internal) | — | self |  | Output: SettingsScreen = 1 string in Vietnamese, the rest in English |

---

### 3.1.13 PersonalKeywords – Manage the Personal Keywords

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PersonalKeywords_UC_001<br>
**Description:** The SW shall let the user add, edit and delete personal keywords (phrases to avoid, each with the level 1, 2 or 3 and the default level 2) in the section "Từ khóa riêng" of S12, shall keep them on the device only for the current owner, and shall reject an empty, too long or duplicate phrase and a keyword beyond the cap of 100.

#### 3.1.13.1 Main Scenario

##### 3.1.13.1.1 Add Personal Keywords With the Default Level and a Chosen Level

###### 3.1.13.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PersonalKeywords_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_001<br>
**Description:** The user adds "nói thật là" without a level (saved at level 2) and "Shop Hoa Mai" at level 3; both stay on the device for the current owner. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordDao | AuthRepository | AppDispatchers | TimeSource | LiveActivityGate | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | Section shows an empty list | Ready, 0 keywords | Idle | current = 0 entries | Table empty for the guest owner | Guest owner | — | — | isLive = false | — |
| 1. Choose "Thêm từ khóa" | Capture the action and send the OpenAddKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | build KeywordFormState: editingId = null, phrase empty, severity = null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the form from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the open form<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Save the first keyword without a level | Capture the phrase and the level and send the SaveKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask the editor to validate and add the keyword<br>*Interface: PersonalKeywordEditor.add* | Validate, then store the keyword for the current owner<br>*Interface: PersonalKeywordEditor.add* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the StateFlow whose value holds the list<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | — | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask the store to insert the keyword<br>*Interface: PersonalKeywordStore.add* | Check the live state, take the owner and the time, then write the row<br>*Interface: PersonalKeywordStore.add* | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Wait until the start-up loading is done (returns at once after the start)<br>*Interface: AppStartGate.await* | — | — | — | — | — | Return as soon as the gate is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | Read the current owner id<br>*Interface: AuthRepository.ownerId* | — | Return the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the time in milliseconds<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | Write the row of the current owner<br>*Interface: PersonalKeywordDao.insert* | Run one Room transaction: re-check the duplicate key and the cap of 100, then insert the row<br>*Interface: PersonalKeywordDao.insert* | — | — | — | — | — |
| ↳ | — | — | If the write fails or the transaction refuses: return the failure (StorageFailed, Duplicate or CapReached); nothing is written and the form stays open with the message (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Result.success: close the form and clear the typed phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Receive the rows<br>*Interface: PersonalKeywordDao.observe* | Emit the rows of the current owner, oldest first<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — | — |
| ↳ | — | — | — | map the rows to PersonalKeyword and update the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the list<br>*Interface: PersonalKeywordStore.current* | — | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: the list in the order added with the levels, form closed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the list<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| 3. Choose "Thêm từ khóa" again | Capture the action and send the OpenAddKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | build KeywordFormState: editingId = null, phrase empty, severity = null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the form from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the open form<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 4. Save the second keyword at level 3 | Capture the phrase and the level and send the SaveKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask the editor to validate and add the keyword<br>*Interface: PersonalKeywordEditor.add* | Validate, then store the keyword for the current owner<br>*Interface: PersonalKeywordEditor.add* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the StateFlow whose value holds the list<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | — | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask the store to insert the keyword<br>*Interface: PersonalKeywordStore.add* | Check the live state, take the owner and the time, then write the row<br>*Interface: PersonalKeywordStore.add* | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Wait until the start-up loading is done (returns at once after the start)<br>*Interface: AppStartGate.await* | — | — | — | — | — | Return as soon as the gate is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | Read the current owner id<br>*Interface: AuthRepository.ownerId* | — | Return the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the time in milliseconds<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | Write the row of the current owner<br>*Interface: PersonalKeywordDao.insert* | Run one Room transaction: re-check the duplicate key and the cap of 100, then insert the row<br>*Interface: PersonalKeywordDao.insert* | — | — | — | — | — |
| ↳ | — | — | If the write fails or the transaction refuses: return the failure (StorageFailed, Duplicate or CapReached); nothing is written and the form stays open with the message (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | Result.success: close the form and clear the typed phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Receive the rows<br>*Interface: PersonalKeywordDao.observe* | Emit the rows of the current owner, oldest first<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — | — |
| ↳ | — | — | — | map the rows to PersonalKeyword and update the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the list<br>*Interface: PersonalKeywordStore.current* | — | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: the list in the order added with the levels, form closed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the list<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 2 rows in the order added with their levels | 2 keywords listed | 2 keywords accepted | current = 2 entries of the guest owner | 2 rows, kept after restart, 0 server records | Guest owner | — | — | isLive = false | — |

###### 3.1.13.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_001

#### Sequence: LD_PersonalKeywords_UC_001_SQ_001 — Add personal keywords with the default level and a chosen level   (Scenario: LD_PersonalKeywords_UC_001_SC_MAIN_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PersonalKeywordEditor · P5=PersonalKeywordStore · P6=PersonalKeywordDao · P7=AuthRepository · P8=AppDispatchers · P9=TimeSource · P10=LiveActivityGate · P11=AppStartGate
Input States: SettingsScreen = Section shows an empty list; SettingsViewModel = Ready, 0 keywords; PersonalKeywordEditor = Idle; PersonalKeywordStore = current = 0 entries; PersonalKeywordDao = Table empty for the guest owner; AuthRepository = Guest owner; LiveActivityGate = isLive = false; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Thêm từ khóa" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenAddKeyword |
| 2.1.1 | SettingsViewModel | SettingsViewModel | build KeywordFormState: editingId = null, phrase empty, severity = null (internal) | — | self |  | Output: SettingsViewModel = form open |
| 2.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.2.1 | SettingsScreen | SettingsScreen | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal) | — | self |  | Output: SettingsScreen = form shown |
| 3 | User | SettingsScreen | type the phrase "nói thật là", choose no level and choose "Lưu" | — | async |  | thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SaveKeyword(phrase = "nói thật là", severity = null) |
| 3.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.add(phrase, severity) | String, Int? → Result<PersonalKeyword> | sync |  | severity null: the editor applies the default level 2; main-safe |
| 3.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value read: 0 entries of the current owner, for the duplicate check and the cap check |
| 3.1.1.2 | PersonalKeywordEditor | PersonalKeywordEditor | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal) | — | self | alt [valid] |  |
| 3.1.1.2.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.add(phrase, severity) | String, Int → Result<PersonalKeyword> | sync |  | phrase "nói thật là" as typed after trimming, severity = 2; main-safe |
| 3.1.1.2.1.1 | PersonalKeywordStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the write is allowed (A-F14-133) |
| 3.1.1.2.1.2 | PersonalKeywordStore | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once once the start-up loading is done; before that it suspends, at most about 2 s (A-SP-51, A-F14-202); main-safe |
| 3.1.1.2.1.3 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value read: the guest owner id |
| 3.1.1.2.1.4 | PersonalKeywordStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of created_at and updated_at |
| 3.1.1.2.1.5 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the Room write |
| 3.1.1.2.1.6 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.insert(entity, cap) | PersonalKeywordEntity, Int → InsertOutcome | sync |  | thread=Dispatchers.IO; one Room transaction re-checks the duplicate key and the cap of 100 (cap = 100), then inserts 1 row (returns INSERTED): id, ownerId, phrase, severity 2, created_at, updated_at; local Room table, no dirty flag, 0 synchronisation (A-F14-134); main-safe (A-F14-208) |
| 3.1.1.2.2 | — | — | — | — | — | else [invalid] | see EXCEPTION_001 |
| 3.1.1.2.3 | — | — | — | — | — | else [valid, but the Room write fails or the transaction refuses] | branch not taken in this scenario (A-F14-221) |
| 3.1.1.2.4 | PersonalKeywordEditor | PersonalKeywordEditor | return the failure of the store: StorageFailed(cause) when the write throws IOException, Duplicate when the transaction returns DUPLICATE, CapReached(100) when it returns CAP_REACHED; nothing is written (internal) | — | self |  | the ViewModel keeps the form open with the typed phrase and shows the message kw_storage_failed "Không lưu được từ khóa. Hãy thử lại." for StorageFailed; the list is unchanged |
| 3.1.1.2.5 | — | — | — | — | — | end |  |
| 3.1.2 | SettingsViewModel | SettingsViewModel | Result.success: close the form and clear the typed phrase (internal) | — | self |  |  |
| 4 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits the rows of the current owner to the collector registered in INIT |
| 4.1 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and update the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = 1 entry |
| 4.2 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Main |
| 4.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: the list in the order added with the levels, form closed (internal) | — | self |  |  |
| 4.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = 1 row, "nói thật là" with "Mức 2" |
| 5 | User | SettingsScreen | choose "Thêm từ khóa" again | — | async |  | thread=Main |
| 5.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenAddKeyword |
| 5.1.1 | SettingsViewModel | SettingsViewModel | build KeywordFormState: editingId = null, phrase empty, severity = null (internal) | — | self |  | Output: SettingsViewModel = form open |
| 5.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 5.1.2.1 | SettingsScreen | SettingsScreen | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal) | — | self |  | Output: SettingsScreen = form shown |
| 6 | User | SettingsScreen | type the phrase "Shop Hoa Mai", choose "Mức 3" and choose "Lưu" | — | async |  | thread=Main |
| 6.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SaveKeyword(phrase = "Shop Hoa Mai", severity = 3) |
| 6.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.add(phrase, severity) | String, Int? → Result<PersonalKeyword> | sync |  | severity 3; main-safe |
| 6.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value read: 1 entries of the current owner, for the duplicate check and the cap check |
| 6.1.1.2 | PersonalKeywordEditor | PersonalKeywordEditor | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal) | — | self | alt [valid] |  |
| 6.1.1.2.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.add(phrase, severity) | String, Int → Result<PersonalKeyword> | sync |  | phrase "Shop Hoa Mai" as typed after trimming, severity = 3; main-safe |
| 6.1.1.2.1.1 | PersonalKeywordStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the write is allowed (A-F14-133) |
| 6.1.1.2.1.2 | PersonalKeywordStore | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once once the start-up loading is done; before that it suspends, at most about 2 s (A-SP-51, A-F14-202); main-safe |
| 6.1.1.2.1.3 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value read: the guest owner id |
| 6.1.1.2.1.4 | PersonalKeywordStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of created_at and updated_at |
| 6.1.1.2.1.5 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the Room write |
| 6.1.1.2.1.6 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.insert(entity, cap) | PersonalKeywordEntity, Int → InsertOutcome | sync |  | thread=Dispatchers.IO; one Room transaction re-checks the duplicate key and the cap of 100 (cap = 100), then inserts 1 row (returns INSERTED): id, ownerId, phrase, severity 3, created_at, updated_at; local Room table, no dirty flag, 0 synchronisation (A-F14-134); main-safe (A-F14-208) |
| 6.1.1.2.2 | — | — | — | — | — | else [invalid] | see EXCEPTION_001 |
| 6.1.1.2.3 | — | — | — | — | — | else [valid, but the Room write fails or the transaction refuses] | branch not taken in this scenario (A-F14-221) |
| 6.1.1.2.4 | PersonalKeywordEditor | PersonalKeywordEditor | return the failure of the store: StorageFailed(cause) when the write throws IOException, Duplicate when the transaction returns DUPLICATE, CapReached(100) when it returns CAP_REACHED; nothing is written (internal) | — | self |  | the ViewModel keeps the form open with the typed phrase and shows the message kw_storage_failed "Không lưu được từ khóa. Hãy thử lại." for StorageFailed; the list is unchanged |
| 6.1.1.2.5 | — | — | — | — | — | end |  |
| 6.1.2 | SettingsViewModel | SettingsViewModel | Result.success: close the form and clear the typed phrase (internal) | — | self |  |  |
| 7 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits the rows of the current owner to the collector registered in INIT |
| 7.1 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and update the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = 2 entries, oldest first |
| 7.2 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Main |
| 7.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: the list in the order added with the levels, form closed (internal) | — | self |  |  |
| 7.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = rows "nói thật là" "Mức 2" and "Shop Hoa Mai" "Mức 3", phrases as typed |

#### 3.1.13.2 Alternate Scenario

##### 3.1.13.2.1 Edit a Saved Personal Keyword

###### 3.1.13.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PersonalKeywords_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_002<br>
**Description:** The user edits "nói thật là" to "nói thật lòng" at level 1; the entry is replaced, the other one is unchanged and the list stays at 2 entries. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordDao | AuthRepository | AppDispatchers | TimeSource | LiveActivityGate | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | List shows 2 rows | Ready, 2 keywords | Idle | current = 2 entries | 2 rows of the guest owner | Guest owner | — | — | isLive = false | — |
| 1. Choose "Sửa" on "nói thật là" | Capture the action and send the OpenEditKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | build KeywordFormState: editingId = k1, phrase "nói thật là", severity = 2 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the form from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the open form<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Save the changed keyword | Capture the new phrase and level and send the SaveKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event; the open form holds editingId = k1<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask the editor to validate and update the keyword<br>*Interface: PersonalKeywordEditor.edit* | Validate, then update the keyword of the current owner<br>*Interface: PersonalKeywordEditor.edit* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the StateFlow whose value holds the list<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | — | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case; the cap of 100 is not checked for an edit; the entry k1 is left out of the duplicate check (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask the store to update the keyword<br>*Interface: PersonalKeywordStore.update* | Check the live state, take the owner and the time, then write the row<br>*Interface: PersonalKeywordStore.update* | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Wait until the start-up loading is done (returns at once after the start)<br>*Interface: AppStartGate.await* | — | — | — | — | — | Return as soon as the gate is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | Read the current owner id<br>*Interface: AuthRepository.ownerId* | — | Return the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the time in milliseconds<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | Write the row of the current owner<br>*Interface: PersonalKeywordDao.update* | Run the Room statement<br>*Interface: PersonalKeywordDao.update* | — | — | — | — | — |
| ↳ | — | Result.success: close the form (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Receive the rows<br>*Interface: PersonalKeywordDao.observe* | Emit the rows of the current owner, oldest first<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — | — |
| ↳ | — | — | — | map the rows to PersonalKeyword and update the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the list<br>*Interface: PersonalKeywordStore.current* | — | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: the list in the order added with the levels, form closed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the list<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 2 rows: nói thật lòng at Mức 1, Shop Hoa Mai at Mức 3 | 2 keywords listed | Update accepted | current = 2 entries | 1 row updated, 1 row unchanged | Guest owner | — | — | isLive = false | — |

###### 3.1.13.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_002

#### Sequence: LD_PersonalKeywords_UC_001_SQ_002 — Edit a saved personal keyword   (Scenario: LD_PersonalKeywords_UC_001_SC_ALTERNATE_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PersonalKeywordEditor · P5=PersonalKeywordStore · P6=PersonalKeywordDao · P7=AuthRepository · P8=AppDispatchers · P9=TimeSource · P10=LiveActivityGate · P11=AppStartGate
Input States: SettingsScreen = List shows 2 rows; SettingsViewModel = Ready, 2 keywords; PersonalKeywordEditor = Idle; PersonalKeywordStore = current = 2 entries; PersonalKeywordDao = 2 rows of the guest owner; AuthRepository = Guest owner; LiveActivityGate = isLive = false; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Sửa" on "nói thật là" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenEditKeyword(id = k1) |
| 2.1.1 | SettingsViewModel | SettingsViewModel | build KeywordFormState: editingId = k1, phrase "nói thật là", severity = 2 (internal) | — | self |  | Output: SettingsViewModel = form open |
| 2.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.2.1 | SettingsScreen | SettingsScreen | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal) | — | self |  | Output: SettingsScreen = form shown |
| 3 | User | SettingsScreen | change the phrase to "nói thật lòng", choose "Mức 1" and choose "Lưu" | — | async |  | thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SaveKeyword(phrase = "nói thật lòng", severity = 1) |
| 3.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.edit(id, phrase, severity) | String, String, Int → Result<PersonalKeyword> | sync |  | id = k1; the edited id is excluded from the duplicate check; main-safe |
| 3.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value read: 2 entries, for the duplicate check without k1 |
| 3.1.1.2 | PersonalKeywordEditor | PersonalKeywordEditor | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case; the cap of 100 is not checked for an edit (A-F14-219); the entry k1 is left out of the duplicate check (internal) | — | self | alt [valid] |  |
| 3.1.1.2.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.update(id, phrase, severity) | String, String, Int → Result<PersonalKeyword> | sync |  | id = k1, phrase "nói thật lòng", severity = 1; main-safe |
| 3.1.1.2.1.1 | PersonalKeywordStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the write is allowed (A-F14-133) |
| 3.1.1.2.1.2 | PersonalKeywordStore | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once once the start-up loading is done; before that it suspends, at most about 2 s (A-SP-51, A-F14-202); main-safe |
| 3.1.1.2.1.3 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value read: the guest owner id |
| 3.1.1.2.1.4 | PersonalKeywordStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of updated_at |
| 3.1.1.2.1.5 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the Room write |
| 3.1.1.2.1.6 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.update(entity) | PersonalKeywordEntity → Int | sync |  | thread=Dispatchers.IO; 1 row updated (returns 1): phrase, severity 1, updated_at; created_at unchanged; local Room table, no dirty flag, 0 synchronisation (A-F14-134); a unique-index violation (owner, lower-cased phrase) would come back as KeywordError.Duplicate (A-F14-208); main-safe |
| 3.1.1.2.2 | — | — | — | — | — | else [invalid] | see EXCEPTION_001 |
| 3.1.1.2.3 | — | — | — | — | — | end |  |
| 3.1.2 | SettingsViewModel | SettingsViewModel | Result.success: close the form (internal) | — | self |  |  |
| 4 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits the rows of the current owner to the collector registered in INIT |
| 4.1 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and update the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = 2 entries, k1 replaced |
| 4.2 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Main |
| 4.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: the list in the order added with the levels, form closed (internal) | — | self |  |  |
| 4.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = rows "nói thật lòng" "Mức 1" and "Shop Hoa Mai" "Mức 3"; 0 entries "nói thật là" |

##### 3.1.13.2.2 Delete a Saved Personal Keyword

###### 3.1.13.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PersonalKeywords_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_003<br>
**Description:** The user deletes "Shop Hoa Mai"; it leaves the list at once, "nói thật là" stays and the list given to the next sessions no longer holds it. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PersonalKeywordEditor | RuleIndexHolder | PersonalKeywordStore | PersonalKeywordDao | AuthRepository | AppDispatchers | LiveActivityGate | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | List shows 2 rows | Ready, 2 keywords | Idle | Holds the 2 keywords | current = 2 entries | 2 rows of the guest owner | Guest owner | — | isLive = false | — |
| 1. Choose "Xóa" | Capture the choice and send the DeleteKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| 2. Delete the row | — | Ask the editor to delete the keyword<br>*Interface: PersonalKeywordEditor.delete* | Delete the keyword of the current owner<br>*Interface: PersonalKeywordEditor.delete* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask the store to remove the keyword<br>*Interface: PersonalKeywordStore.remove* | — | Check the live state, take the owner and the time, then write the row<br>*Interface: PersonalKeywordStore.remove* | — | — | — | — | — |
| ↳ | — | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | — | Wait until the start-up loading is done (returns at once after the start)<br>*Interface: AppStartGate.await* | — | — | — | — | Return as soon as the gate is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | — | Read the current owner id<br>*Interface: AuthRepository.ownerId* | — | Return the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — |
| ↳ | — | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — |
| ↳ | — | — | — | — | Write the row of the current owner<br>*Interface: PersonalKeywordDao.delete* | Run the Room statement<br>*Interface: PersonalKeywordDao.delete* | — | — | — | — |
| ↳ | — | Result.success: nothing more to do (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 3. Show the list and update the next sessions | — | — | — | — | Receive the rows<br>*Interface: PersonalKeywordDao.observe* | Emit the rows of the current owner, oldest first<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — |
| ↳ | — | — | — | — | map the rows to PersonalKeyword and update the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Receive the list<br>*Interface: PersonalKeywordStore.current* | — | — | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — |
| ↳ | — | rebuild the UiState: the list in the order added with the levels, form closed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the list<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Receive the list for the next pre-check<br>*Interface: PersonalKeywordStore.current* | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — |
| → Output State | 1 row: nói thật là at Mức 2 | 1 keyword listed | Delete accepted | Holds 1 keyword, 0 occurrences of Shop Hoa Mai | current = 1 entry | 1 row deleted, 1 row left | Guest owner | — | isLive = false | — |

###### 3.1.13.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_003

#### Sequence: LD_PersonalKeywords_UC_001_SQ_003 — Delete a saved personal keyword   (Scenario: LD_PersonalKeywords_UC_001_SC_ALTERNATE_002)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PersonalKeywordEditor · P5=RuleIndexHolder · P6=PersonalKeywordStore · P7=PersonalKeywordDao · P8=AuthRepository · P9=AppDispatchers · P10=LiveActivityGate · P11=AppStartGate
Input States: SettingsScreen = List shows 2 rows; SettingsViewModel = Ready, 2 keywords; PersonalKeywordEditor = Idle; RuleIndexHolder = Holds the 2 keywords; PersonalKeywordStore = current = 2 entries; PersonalKeywordDao = 2 rows of the guest owner; AuthRepository = Guest owner; LiveActivityGate = isLive = false; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Xóa" on "Shop Hoa Mai" (no confirmation) | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent DeleteKeyword(id = k2) |
| 2.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.delete(id) | String → Result<Unit> | sync |  | id = k2; main-safe |
| 2.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.remove(id) | String → Result<Unit> | sync |  | id = k2; main-safe |
| 2.1.1.1.1 | PersonalKeywordStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the write is allowed (A-F14-133) |
| 2.1.1.1.2 | PersonalKeywordStore | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once once the start-up loading is done; before that it suspends, at most about 2 s (A-SP-51, A-F14-202); main-safe |
| 2.1.1.1.3 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value read: the guest owner id |
| 2.1.1.1.4 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the Room write |
| 2.1.1.1.5 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.delete(ownerId, id) | String, String → Int | sync |  | thread=Dispatchers.IO; 1 row deleted (returns 1): owner and id k2; local Room table, no dirty flag, 0 synchronisation (A-F14-134); main-safe |
| 2.1.2 | SettingsViewModel | SettingsViewModel | Result.success: nothing more to do (internal) | — | self |  |  |
| 3 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits the rows of the current owner to the collector registered in INIT |
| 3.1 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and update the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = 1 entry, k2 removed |
| 3.2 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Main |
| 3.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: the list in the order added with the levels, form closed (internal) | — | self |  |  |
| 3.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = 1 row, "nói thật là" with "Mức 2"; 0 rows "Shop Hoa Mai" |
| 3.3 | PersonalKeywordStore | RuleIndexHolder | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Dispatchers.Default; the list holds 0 occurrences of "Shop Hoa Mai" for the next pre-check and Live session; the list never leaves the device |

##### 3.1.13.2.3 Keep the Personal Keywords on the Device for the Signed-In Owner

###### 3.1.13.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_PersonalKeywords_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_004<br>
**Description:** A signed-in user adds "Shop Hoa Mai" at level 3; it is stored on the device for that account, the guest keywords are hidden and unchanged and nothing goes to the network. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordDao | AuthRepository | AppDispatchers | TimeSource | LiveActivityGate | AppStartGate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | List is empty | Ready, 0 keywords of the account | Idle | current = 0 entries of the account | 2 rows of the guest owner, 0 rows of the account | Signed in, owner id = account id | — | — | isLive = false | — |
| 1. Choose "Thêm từ khóa" | Capture the action and send the OpenAddKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | build KeywordFormState: editingId = null, phrase empty, severity = null (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the form from the UiState<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the open form<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| ↳ | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — | — |
| 2. Save the keyword of the account | Capture the phrase and the level and send the SaveKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — | — | — | — | — | — | — |
| ↳ | — | Ask the editor to validate and add the keyword<br>*Interface: PersonalKeywordEditor.add* | Validate, then store the keyword for the current owner<br>*Interface: PersonalKeywordEditor.add* | — | — | — | — | — | — | — |
| ↳ | — | — | Read the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the StateFlow whose value holds the list<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | — | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| ↳ | — | — | Ask the store to insert the keyword<br>*Interface: PersonalKeywordStore.add* | Check the live state, take the owner and the time, then write the row<br>*Interface: PersonalKeywordStore.add* | — | — | — | — | — | — |
| ↳ | — | — | — | Check that the session is not live<br>*Interface: LiveActivityGate.isLive* | — | — | — | — | Return the isLive StateFlow whose value is false<br>*Interface: LiveActivityGate.isLive* | — |
| ↳ | — | — | — | Wait until the start-up loading is done (returns at once after the start)<br>*Interface: AppStartGate.await* | — | — | — | — | — | Return as soon as the gate is ready<br>*Interface: AppStartGate.await* |
| ↳ | — | — | — | Read the current owner id<br>*Interface: AuthRepository.ownerId* | — | Return the owner id StateFlow<br>*Interface: AuthRepository.ownerId* | — | — | — | — |
| ↳ | — | — | — | Read the current time<br>*Interface: TimeSource.nowMs* | — | — | — | Return the time in milliseconds<br>*Interface: TimeSource.nowMs* | — | — |
| ↳ | — | — | — | Request the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | Provide the IO dispatcher<br>*Interface: AppDispatchers.io* | — | — | — |
| ↳ | — | — | — | Write the row of the current owner<br>*Interface: PersonalKeywordDao.insert* | Run one Room transaction: re-check the duplicate key and the cap of 100, then insert the row<br>*Interface: PersonalKeywordDao.insert* | — | — | — | — | — |
| ↳ | — | Result.success: close the form and clear the typed phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | — | — | — | Receive the rows<br>*Interface: PersonalKeywordDao.observe* | Emit the rows of the current owner, oldest first<br>*Interface: PersonalKeywordDao.observe* | — | — | — | — | — |
| ↳ | — | — | — | map the rows to PersonalKeyword and update the in-memory StateFlow (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| ↳ | — | Receive the list<br>*Interface: PersonalKeywordStore.current* | — | Publish the list of the current owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — |
| ↳ | — | rebuild the UiState: the list in the order added with the levels, form closed (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Render the list<br>*Interface: SettingsViewModel.uiState* | Publish the new UiState<br>*Interface: SettingsViewModel.uiState* | — | — | — | — | — | — | — | — |
| → Output State | 1 row for the account, 0 guest rows | 1 keyword listed | 1 keyword accepted | current = 1 entry of the account; 0 network requests, 0 sync requests | 1 row of the account added, 2 guest rows unchanged and hidden | Signed in | — | — | isLive = false | — |

###### 3.1.13.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_004

#### Sequence: LD_PersonalKeywords_UC_001_SQ_004 — Keep the personal keywords on the device for the signed-in owner   (Scenario: LD_PersonalKeywords_UC_001_SC_ALTERNATE_003)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PersonalKeywordEditor · P5=PersonalKeywordStore · P6=PersonalKeywordDao · P7=AuthRepository · P8=AppDispatchers · P9=TimeSource · P10=LiveActivityGate · P11=AppStartGate
Input States: SettingsScreen = List is empty; SettingsViewModel = Ready, 0 keywords of the account; PersonalKeywordEditor = Idle; PersonalKeywordStore = current = 0 entries of the account; PersonalKeywordDao = 2 rows of the guest owner, 0 rows of the account; AuthRepository = Signed in, owner id = account id; LiveActivityGate = isLive = false; AppStartGate = Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | choose "Thêm từ khóa" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent OpenAddKeyword |
| 2.1.1 | SettingsViewModel | SettingsViewModel | build KeywordFormState: editingId = null, phrase empty, severity = null (internal) | — | self |  | Output: SettingsViewModel = form open |
| 2.1.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.2.1 | SettingsScreen | SettingsScreen | show the form: the phrase field, "Mức 1", "Mức 2", "Mức 3" and "Lưu" (internal) | — | self |  | Output: SettingsScreen = form shown |
| 3 | User | SettingsScreen | type the phrase "Shop Hoa Mai", choose "Mức 3" and choose "Lưu" | — | async |  | thread=Main |
| 3.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SaveKeyword(phrase = "Shop Hoa Mai", severity = 3) |
| 3.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.add(phrase, severity) | String, Int? → Result<PersonalKeyword> | sync |  | severity 3; main-safe |
| 3.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value read: 0 entries of the current owner, for the duplicate check and the cap check |
| 3.1.1.2 | PersonalKeywordEditor | PersonalKeywordEditor | trim the phrase; check 1 to 50 characters, no duplicate ignoring the spaces at both ends and the letter case, fewer than 100 keywords; severity null becomes 2 (internal) | — | self | alt [valid] |  |
| 3.1.1.2.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.add(phrase, severity) | String, Int → Result<PersonalKeyword> | sync |  | phrase "Shop Hoa Mai" as typed after trimming, severity = 3; main-safe |
| 3.1.1.2.1.1 | PersonalKeywordStore | LiveActivityGate | LiveActivityGate.isLive() | — → StateFlow<Boolean> | sync |  | value read is false: the write is allowed (A-F14-133) |
| 3.1.1.2.1.2 | PersonalKeywordStore | AppStartGate | AppStartGate.await() | — → Unit | sync |  | returns at once once the start-up loading is done; before that it suspends, at most about 2 s (A-SP-51, A-F14-202); main-safe |
| 3.1.1.2.1.3 | PersonalKeywordStore | AuthRepository | AuthRepository.ownerId() | — → StateFlow<String> | sync |  | value read: the id of the signed-in account (not the guest owner) |
| 3.1.1.2.1.4 | PersonalKeywordStore | TimeSource | TimeSource.nowMs() | — → Long | sync |  | value of created_at and updated_at |
| 3.1.1.2.1.5 | PersonalKeywordStore | AppDispatchers | AppDispatchers.io() | — → CoroutineDispatcher | sync |  | IO dispatcher for the Room write |
| 3.1.1.2.1.6 | PersonalKeywordStore | PersonalKeywordDao | PersonalKeywordDao.insert(entity, cap) | PersonalKeywordEntity, Int → InsertOutcome | sync |  | thread=Dispatchers.IO; one Room transaction re-checks the duplicate key and the cap of 100 (cap = 100), then inserts 1 row (returns INSERTED): id, ownerId, phrase, severity 3, created_at, updated_at; local Room table, no dirty flag, 0 synchronisation (A-F14-134); main-safe (A-F14-208) |
| 3.1.1.2.2 | — | — | — | — | — | else [invalid] | see EXCEPTION_001 |
| 3.1.1.2.3 | — | — | — | — | — | end |  |
| 3.1.2 | SettingsViewModel | SettingsViewModel | Result.success: close the form and clear the typed phrase (internal) | — | self |  |  |
| 4 | PersonalKeywordDao | PersonalKeywordStore | PersonalKeywordDao.observe(ownerId) | String → List<PersonalKeywordEntity> | async |  | thread=Dispatchers.IO; Room invalidation re-emits the rows of the current owner to the collector registered in INIT |
| 4.1 | PersonalKeywordStore | PersonalKeywordStore | map the rows to PersonalKeyword and update the in-memory StateFlow (internal) | — | self |  | Output: PersonalKeywordStore = 1 entry of the account |
| 4.2 | PersonalKeywordStore | SettingsViewModel | PersonalKeywordStore.current() | — → List<PersonalKeyword> | async |  | thread=Main |
| 4.2.1 | SettingsViewModel | SettingsViewModel | rebuild the UiState: the list in the order added with the levels, form closed (internal) | — | self |  |  |
| 4.2.2 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main; Output: SettingsScreen = 1 row, "Shop Hoa Mai" with "Mức 3"; the 2 guest keywords are not listed |

#### 3.1.13.3 Edge Scenario

*None defined.*

#### 3.1.13.4 Exception Scenario

##### 3.1.13.4.1 Reject an Invalid Personal Keyword

###### 3.1.13.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PersonalKeywords_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_005<br>
**Description:** The user saves "shop hoa mai", equal to the saved "Shop Hoa Mai" ignoring case; the phrase is rejected, nothing is written, the message is shown once and the form stays open. Trigger: Touch

| Step | SettingsScreen | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- |
| Input State | Form open with the typed phrase, list shows 2 rows | Form open, 2 keywords (LiveActivityGate: isLive = false) | Idle | current = 2 entries (PersonalKeywordDao: 2 rows of the guest owner) |
| 1. Choose "Lưu" with a duplicate phrase | Capture the phrase and send the SaveKeyword event<br>*Interface: SettingsViewModel.onEvent* | Receive the event<br>*Interface: SettingsViewModel.onEvent* | — | — |
| ↳ | — | Ask the editor to validate and add the keyword<br>*Interface: PersonalKeywordEditor.add* | Validate the phrase; reject it when a rule fails<br>*Interface: PersonalKeywordEditor.add* | — |
| 2. Validate the phrase | — | — | Read the keywords of the current owner<br>*Interface: PersonalKeywordStore.current* | Return the StateFlow whose value holds the list<br>*Interface: PersonalKeywordStore.current* |
| ↳ | — | — | trim the phrase and run the 4 rules in order (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | return Result.failure(KeywordError.Empty): message kw_empty = "Hãy nhập từ khóa" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | return Result.failure(KeywordError.TooLong(50)): message kw_too_long = "Từ khóa tối đa 50 ký tự" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | "shop hoa mai" equals "Shop Hoa Mai": return Result.failure(KeywordError.Duplicate); no call to the store, so nothing is written (internal)<br>*Interface: Not needed* | — |
| ↳ | — | — | return Result.failure(KeywordError.CapReached(100)): the 100th keyword is accepted, the 101st is rejected; message kw_cap = "Đã đủ 100 từ khóa. Hãy xóa bớt trước khi thêm" (internal)<br>*Interface: Not needed* | — |
| 3. Keep the form open with the message | — | handle the failure: keep the form open with the typed phrase and set the form error kw_duplicate; the list stays at 2 entries (internal)<br>*Interface: Not needed* | — | — |
| ↳ | Render the form with the error message<br>*Interface: SettingsViewModel.uiState* | Publish the UiState with the form error<br>*Interface: SettingsViewModel.uiState* | — | — |
| ↳ | show the message "Từ khóa này đã có trong danh sách" once and keep the form open with the typed phrase (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | Message shown 1 time, form open, list of 2 rows | Form open with the error (LiveActivityGate: isLive = false) | Rejected, 0 added or changed | current = 2 entries, 0 writes (PersonalKeywordDao: 2 rows, no statement run) |

###### 3.1.13.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PersonalKeywords_UC_001_SQ_005

#### Sequence: LD_PersonalKeywords_UC_001_SQ_005 — Reject an invalid personal keyword   (Scenario: LD_PersonalKeywords_UC_001_SC_EXCEPTION_001)
Participants: P1=User · P2=SettingsScreen · P3=SettingsViewModel · P4=PersonalKeywordEditor · P5=PersonalKeywordStore
Input States: SettingsScreen = Form open with the typed phrase, list shows 2 rows; SettingsViewModel = Form open, 2 keywords (LiveActivityGate: isLive = false); PersonalKeywordEditor = Idle; PersonalKeywordStore = current = 2 entries (PersonalKeywordDao: 2 rows of the guest owner)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | — | — | — | — | — | ref [LD_AppSettings_INIT_SQ_001] | Steps 1 to 3 only: S12 open, collectors registered |
| 2 | User | SettingsScreen | type the phrase "shop hoa mai" and choose "Lưu" | — | async |  | Trigger: Touch; thread=Main |
| 2.1 | SettingsScreen | SettingsViewModel | SettingsViewModel.onEvent(event) | SettingsUiEvent → Unit | sync |  | UiEvent SaveKeyword(phrase = "shop hoa mai", severity = null) |
| 2.1.1 | SettingsViewModel | PersonalKeywordEditor | PersonalKeywordEditor.add(phrase, severity) | String, Int? → Result<PersonalKeyword> | sync |  | severity null: the default level 2 would apply if the phrase were valid; main-safe |
| 2.1.1.1 | PersonalKeywordEditor | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | value read: 2 entries, for the duplicate check and the cap check |
| 2.1.1.2 | PersonalKeywordEditor | PersonalKeywordEditor | trim the phrase and run the 4 rules in order (internal) | — | self | alt [the phrase is empty after trimming] |  |
| 2.1.1.2.1 | PersonalKeywordEditor | PersonalKeywordEditor | return Result.failure(KeywordError.Empty): message kw_empty = "Hãy nhập từ khóa" (internal) | — | self |  |  |
| 2.1.1.2.2 | — | — | — | — | — | else [the phrase is longer than 50 characters] |  |
| 2.1.1.2.3 | PersonalKeywordEditor | PersonalKeywordEditor | return Result.failure(KeywordError.TooLong(50)): message kw_too_long = "Từ khóa tối đa 50 ký tự" (internal) | — | self |  |  |
| 2.1.1.2.4 | — | — | — | — | — | else [the phrase equals a saved keyword ignoring the spaces at both ends and the letter case] |  |
| 2.1.1.2.5 | PersonalKeywordEditor | PersonalKeywordEditor | "shop hoa mai" equals "Shop Hoa Mai": return Result.failure(KeywordError.Duplicate); no call to the store, so nothing is written (internal) | — | self |  | branch taken in this scenario; message kw_duplicate = "Từ khóa này đã có trong danh sách" |
| 2.1.1.2.6 | — | — | — | — | — | else [the owner already holds 100 keywords] |  |
| 2.1.1.2.7 | PersonalKeywordEditor | PersonalKeywordEditor | return Result.failure(KeywordError.CapReached(100)): the 100th keyword is accepted, the 101st is rejected; message kw_cap = "Đã đủ 100 từ khóa. Hãy xóa bớt trước khi thêm" (internal) | — | self |  |  |
| 2.1.1.2.8 | — | — | — | — | — | end |  |
| 2.1.2 | SettingsViewModel | SettingsViewModel | handle the failure: keep the form open with the typed phrase and set the form error kw_duplicate; the list stays at 2 entries (internal) | — | self |  | Output: SettingsViewModel = form open with the error |
| 2.1.3 | SettingsViewModel | SettingsScreen | SettingsViewModel.uiState() | — → SettingsUiState | async |  | thread=Main |
| 2.1.3.1 | SettingsScreen | SettingsScreen | show the message "Từ khóa này đã có trong danh sách" once and keep the form open with the typed phrase (internal) | — | self |  | Output: SettingsScreen = message shown 1 time, form open |

## 3.2 Software Modes

The modes follow the state machine `SM_APPSETTINGS_MODES` of the SRS (session states owned by F10). F14 never changes the session state; it reads `LiveActivityGate.isLive`, which is true in LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK and false in every other state (A-F14-124, A-F14-133). The rehearsal screen S14 is not a live state: it gets the Pure Black tokens but no orientation lock and no brightness change (Q-spec-F14-24).

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Loading | The stored settings and the personal keywords are not yet in memory | The app process starts | `AppStartInitializer` has the first value of both stores (the first emission of `DataStore.data` fills the four StateFlows of `AppSettingsStore`, the first emission of the Room query fills `PersonalKeywordStore`), or 2 seconds have passed | `AppStartGate.ready()` stays false and the splash screen stays on; no screen is drawn with a wrong theme or language; when the 2 seconds pass first, the gate opens with the defaults of `DefaultSettings` and an entry is written in `TechLogStore`; a corrupt preference file is replaced by an empty one so the first emission always arrives; a write waits for the load (`AppStartGate.await`); nothing is written to the storage (A-F14-121, A-F14-123, A-F14-202, A-F14-203) |
| Editable | The session is not live and every setting can be changed | The loading ends while `isLive` is false, or `isLive` becomes false (session ended, or the session is in PRECHECK, DRAFT, READY or RECOVERABLE) | `isLive` becomes true | S12 is reachable and accepts every UiEvent: display, theme, palette, alert feedback, language, personal keywords, About actions; each write goes to the local storage first and the value returns through the in-memory StateFlow; the window of the activity is not touched; no network is needed except to open a web page (A-F14-122) |
| Live | The session is live and S10 is on screen | `isLive` becomes true (checklist OK or override, resume after PAUSED_*, FALLBACK, or "Tiếp tục phiên" after a crash) | `isLive` becomes false (session ended, or a crash that leaves the session RECOVERABLE) | `LiveWindowController` applies the orientation lock and the Live brightness to the app window only and keeps them in PAUSED_MANUAL, PAUSED_INTERRUPTED and FALLBACK; `AppSettingsStore.update` and the keyword writes answer `LiveLocked` as a safety net because S12 cannot be opened from Live; the hot path reads display and feedback settings from memory with no I/O; the Pure Black tokens are used by S10 and S14 only (A-F14-124, A-F14-126, A-F14-133) |
| Appearance held | A change of the system night mode or of the wallpaper colors arrives while the session is live | `AppearanceAdapter` publishes a change while `isLive` is true | `isLive` becomes false | `AppearanceViewModel` keeps the change and publishes no new `AppearanceState`; S10, the ASR and the teleprompter position are untouched; when `isLive` becomes false the new palette is resolved and published once, and the themed screens use it from their next display (A-F14-127, A-F14-150) |
| Vibration unavailable | The device has no vibration motor | `HapticPlayer.isAvailable` returns false when the section "Phản hồi cảnh báo" is built | Never on the same device | The switch "Rung" is shown OFF and disabled with the note "Máy này không có bộ rung."; "Âm Ting" stays available; no pulse is played and no value is written (A-F14-139) |
| Wallpaper colors unavailable | The device runs Android older than 12 | `AppearanceAdapter.dynamicColorAvailable` returns false | Never on the same device | `PalettePolicy.catalog` returns the 5 fixed palettes; the choice "Màu theo hình nền" is neither shown nor shown disabled (A-F14-140) |
| Offline | The device has no network connection | `NetworkMonitor.isOnline` becomes false | `NetworkMonitor.isOnline` becomes true | Every setting works as in Editable; "Chính sách riêng tư" and "Điều khoản sử dụng" show the message "Không có kết nối mạng. Hãy thử lại sau." and do not call the browser; the licence list, the quick guide and the feedback email do not use the network (A-F14-137) |

## 3.3 Concurrency Model

Thread names use the dispatchers of `AppDispatchers`. The use cases and the stores are main-safe suspend functions, so a ViewModel on Main never blocks on the storage (A-F14-121). The hot path (S10, AlertDispatcher, DirectorClock) reads only the in-memory `StateFlow.value` and takes no lock and no I/O (A-SP-15).

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | SettingsScreen, SettingsViewModel, AppearanceViewModel, AppThemeHost, LiveWindowController, LiveWindowAdapter, AppearanceAdapter, AccountSectionSlot (F01 content), SettingsSectionPlanner, PalettePolicy, LiveDisplayStandards, PersonalKeywordEditor, HapticPlayer, AudioCuePlayer, ExternalLauncher | Main dispatcher (`AppDispatchers.main`) | UI | Each UiEvent; each Flow emission of the stores and of the gate; each activity callback | `SettingsUiState`, `AppearanceState`, the effect channel, the saved window brightness | StateFlow with each ViewModel as the single writer of its state; effects through `Channel(BUFFERED).receiveAsFlow()`; the window values are touched on Main only; the pure functions of the planner, the palette policy and the standards keep no state |
| IO | AppSettingsStore, PersonalKeywordStore, PersonalKeywordDao, AppInfoProvider | Dispatchers.IO (`AppDispatchers.io`) and the Room query executor | Background | The first load; each write; each emission of `DataStore.data`; each Room invalidation of the keyword table; each read of the licence resource | The preference file, the table `personal_keywords`, the raw licence resource, the cached `AppInfo` | DataStore `edit` is one atomic transaction and runs one at a time; the four StateFlows of `AppSettingsStore` are written only by the single collector of `DataStore.data`; `PersonalKeywordDao.insert` is one Room transaction (duplicate re-check, cap re-check, insert); the other Room statements run in their own transaction; `AppInfoProvider.appInfo` is a main-safe suspend function that switches to IO inside and publishes the cached `AppInfo` once through a `lazy` holder (A-F14-208, A-F14-220); `AppStartInitializer` waits for the loads on IO with a 2 second timeout |
| SoundPool callback | AudioCuePlayer | SoundPool internal thread | Background | Once, when the Ting sample finishes loading (the load is started by `AudioCuePlayer.prepare` at the app start) | The loaded flag and the sound id | `@Volatile` loaded flag written by the load callback and read by `playTing`; a call made before the sample is loaded is skipped without a crash; `release` after the process is trimmed clears the flag (A-F14-146, A-F14-210) |

## 3.4 Resource Usage

The SRS gives no resource budget for this function. The only time limit in its acceptance criteria is that the themed screens repaint within 1 second after a theme or palette choice, which is the test parameter. The numbers below are estimates, recorded as A-F14-144 and A-F14-145 and not yet measured. The estimates assume a reference device that is a mid-range phone with 4 GB RAM and Android 12 or newer (A-F14-145).

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Main | SettingsScreen, SettingsViewModel, AppearanceViewModel, AppThemeHost, LiveWindowController, LiveWindowAdapter, AppearanceAdapter, SettingsSectionPlanner, PalettePolicy, LiveDisplayStandards, PersonalKeywordEditor, HapticPlayer, AudioCuePlayer, ExternalLauncher | 4 | 1 | 10 | Themed screens repaint within 1 s after a choice (SRS acceptance criterion, test parameter); CPU steady at most 15 % (ASSUMPTION A-F14-144) | ASSUMPTION A-F14-144: UiState with at most 100 keywords and 6 palette choices, the token and palette constants; the peak is one recomposition of the themed screens after a theme change |
| 2 | IO | AppSettingsStore, PersonalKeywordStore, PersonalKeywordDao, AppInfoProvider | 3 | 0 | 6 | No I/O on the hot path of S10 (NFR-PERF-001: the hot path reads memory only); CPU steady at most 15 % (ASSUMPTION A-F14-144) | ASSUMPTION A-F14-144: the preference file of about 12 keys and one Room connection; the peak is one DataStore write or one Room write of one row |
| 3 | SoundPool callback | AudioCuePlayer | 1 | 0 | 1 | CPU steady at most 15 % (ASSUMPTION A-F14-144) | ASSUMPTION A-F14-144: one decoded Ting sample of at most 1 MB; the callback runs once at the first load |
| 4 | Total | All components of the function | 8 | 1 | 10 | CPU steady at most 15 % (ASSUMPTION A-F14-144) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together |
