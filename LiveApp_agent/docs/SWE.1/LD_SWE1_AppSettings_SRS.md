# LD
Software Requirement Specification — AppSettings

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | 0.1 | Initial full draft from SRS nguồn v1.0 (3 UC, 15 scenario, 8 khối NFR); không có Retired ID | Viết đầy đủ function F14 AppSettings theo registry chốt 2026-12-13 | Claude | - | - |
| 2 | 2026-12-14 | 0.2 | Áp dụng toàn bộ gói PROP-01 (phần của F14): nhóm MVP — B0 chốt bảng màu Pure Black (Đổi nguồn, đóng Q-spec-01), B1 chủ đề giao diện (feature 3.3 AppTheme), B7 Về ứng dụng và gửi phản hồi (feature 3.4 AboutSupport), thứ tự các mục của S12 (LD_DisplaySettings_UC_005); nhóm P2 — B2 bảng màu và "Màu theo hình nền" (LD_AppTheme_UC_002), B3 màu chữ teleprompter và giãn dòng (LD_DisplaySettings_UC_004), B5 phản hồi cảnh báo (feature 3.5 AlertFeedback), B4 ngôn ngữ giao diện (feature 3.6 AppLanguage), C2 quản lý từ khóa riêng (feature 3.7 PersonalKeywords); thêm LD_NFR_ACCESSIBILITY_243; sửa LD_DisplaySettings_UC_003_SC_MAIN_001, LD_NFR_ACCESSIBILITY_001, LD_NFR_USABILITY_001, LD_NFR_MAINTAINABILITY_243; không đổi hay đánh số lại ID có sẵn; không có Retired ID | Chủ dự án duyệt toàn bộ PROP-01 ngày 2026-12-14 | Claude | - | - |

# Table of Contents

<!-- TOC:BEGIN -->
- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms, and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Overview](#15-overview)
- [2 System Context](#2-system-context)
  - [2.1 SW Context Diagram](#21-sw-context-diagram)
  - [2.2 SW Boundary](#22-sw-boundary)
  - [2.3 Operating Modes](#23-operating-modes)
- [3 Functional Requirements](#3-functional-requirements)
  - [3.1 Condition definition](#31-condition-definition)
  - [3.2 DisplaySettings](#32-displaysettings)
    - [3.2.1 DisplaySettings – Adjust Teleprompter Text Size](#321-displaysettings--adjust-teleprompter-text-size)
    - [3.2.2 DisplaySettings – Configure Live Screen Options](#322-displaysettings--configure-live-screen-options)
    - [3.2.3 DisplaySettings – Apply Live Display Standards](#323-displaysettings--apply-live-display-standards)
    - [3.2.4 DisplaySettings – Show the S12 Sections in the Fixed Order](#324-displaysettings--show-the-s12-sections-in-the-fixed-order)
    - [3.2.5 DisplaySettings – Choose the Teleprompter Text Color and Line Spacing](#325-displaysettings--choose-the-teleprompter-text-color-and-line-spacing)
  - [3.3 AppTheme](#33-apptheme)
    - [3.3.1 AppTheme – Choose the App Theme](#331-apptheme--choose-the-app-theme)
    - [3.3.2 AppTheme – Choose a Color Palette](#332-apptheme--choose-a-color-palette)
  - [3.4 AboutSupport](#34-aboutsupport)
    - [3.4.1 AboutSupport – View App Information and Legal Documents](#341-aboutsupport--view-app-information-and-legal-documents)
    - [3.4.2 AboutSupport – Send Feedback by Email](#342-aboutsupport--send-feedback-by-email)
  - [3.5 AlertFeedback](#35-alertfeedback)
    - [3.5.1 AlertFeedback – Set the Vibration and the Ting Sound](#351-alertfeedback--set-the-vibration-and-the-ting-sound)
  - [3.6 AppLanguage](#36-applanguage)
    - [3.6.1 AppLanguage – Choose the App Language](#361-applanguage--choose-the-app-language)
  - [3.7 PersonalKeywords](#37-personalkeywords)
    - [3.7.1 PersonalKeywords – Manage the Personal Keywords](#371-personalkeywords--manage-the-personal-keywords)
- [4 Non-functional Requirements](#4-non-functional-requirements)
  - [4.1 Performance Requirements](#41-performance-requirements)
  - [4.2 Reliability & Availability Requirements](#42-reliability--availability-requirements)
  - [4.3 Security & Privacy Requirements](#43-security--privacy-requirements)
  - [4.4 Usability & Accessibility Requirements](#44-usability--accessibility-requirements)
    - [4.4.1 First-Run Time to Rehearsal](#441-first-run-time-to-rehearsal)
    - [4.4.2 Live Mode Text Contrast](#442-live-mode-text-contrast)
    - [4.4.3 TalkBack Support in Pre-Live](#443-talkback-support-in-pre-live)
    - [4.4.4 App-Wide Flash Rate Limit](#444-app-wide-flash-rate-limit)
    - [4.4.5 Theme Text Contrast Outside Live Mode](#445-theme-text-contrast-outside-live-mode)
  - [4.5 Resource Constraints Requirements](#45-resource-constraints-requirements)
  - [4.6 Maintainability & Portability Requirements](#46-maintainability--portability-requirements)
    - [4.6.1 Dictionary and Prompt Separated From Code With Versions](#461-dictionary-and-prompt-separated-from-code-with-versions)
    - [4.6.2 ASR Behind an Interface](#462-asr-behind-an-interface)
    - [4.6.3 Reusable Matching Module](#463-reusable-matching-module)
    - [4.6.4 UI Strings in Resource Files](#464-ui-strings-in-resource-files)
- [5 Operating environment impact analysis](#5-operating-environment-impact-analysis)
  - [5.1 Hardware Impact](#51-hardware-impact)
    - [5.1.1 Screen (Usage)](#511-screen-usage)
    - [5.1.2 Vibration Motor (Usage)](#512-vibration-motor-usage)
    - [5.1.3 Speaker / Bluetooth headset output (Usage)](#513-speaker--bluetooth-headset-output-usage)
  - [5.2 Operating System Impact](#52-operating-system-impact)
    - [5.2.1 System night mode (uiMode) (Usage)](#521-system-night-mode-uimode-usage)
    - [5.2.2 Intent dispatch to the web browser (Usage)](#522-intent-dispatch-to-the-web-browser-usage)
    - [5.2.3 Intent dispatch to the email app (mailto) (Usage)](#523-intent-dispatch-to-the-email-app-mailto-usage)
    - [5.2.4 Clipboard (Usage)](#524-clipboard-usage)
    - [5.2.5 System dynamic color (wallpaper colors) (Usage)](#525-system-dynamic-color-wallpaper-colors-usage)
    - [5.2.6 Per-app language preference (Usage)](#526-per-app-language-preference-usage)
  - [5.3 Communication Impact](#53-communication-impact)
    - [5.3.1 Network connectivity state (Usage)](#531-network-connectivity-state-usage)
  - [5.4 Memory / Storage Impact](#54-memory--storage-impact)
    - [5.4.1 Local key-value storage (app preferences) (Usage)](#541-local-key-value-storage-app-preferences-usage)
    - [5.4.2 Room / SQLite database (Usage)](#542-room--sqlite-database-usage)
- [6 Traceability](#6-traceability)
<!-- TOC:END -->

# 1 Introduction
Tài liệu này mô tả yêu cầu phần mềm (SWE.1) cho chức năng **AppSettings** của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0 (SRS nguồn). Nội dung gồm mục đích, phạm vi, thuật ngữ, tham chiếu và bố cục tài liệu.

## 1.1 Purpose
Mô tả hành vi quan sát được từ bên ngoài của phần hiển thị trong Cài đặt (S12): cỡ chữ, hướng màn hình, lật gương cho kính teleprompter và độ sáng riêng trong Live; cùng các chuẩn hiển thị bắt buộc của Live Mode (§6: màu Pure Black, font, vùng chạm, giới hạn nhấp nháy) và bốn yêu cầu phi chức năng NFR-USE-001, NFR-A11Y-001, NFR-MAINT-001, dưới dạng Use Case, Scenario và khối NFR có truy vết về SRS nguồn, để SWE.2 và SWE.3 thiết kế và kiểm chứng mà không cần đoán.

Từ bản 0.2, tài liệu áp dụng thêm gói đề xuất PROP-01 mà chủ dự án đã duyệt ngày 2026-12-14: bảng màu Pure Black đã chốt (B0), chủ đề giao diện "Theo hệ thống"/"Sáng"/"Tối" (B1), mục "Về ứng dụng" và gửi phản hồi qua email (B7) và thứ tự cố định của các mục trong S12; thuộc phát hành P2 (không chặn MVP): bảng màu và "Màu theo hình nền" (B2), màu chữ teleprompter và giãn dòng (B3), ngôn ngữ giao diện (B4), phản hồi cảnh báo (B5) và quản lý từ khóa riêng (C2).

## 1.2 Scope
Phạm vi (function sở hữu): FR-SET-001 và ba NFR NFR-USE-001 (`LD_NFR_USABILITY_001`), NFR-A11Y-001 (`LD_NFR_ACCESSIBILITY_001`), NFR-MAINT-001 (`LD_NFR_MAINTAINABILITY_001`). Module đích: `ui`; màn hình S12 (chỉ phần hiển thị) và các chuẩn hiển thị của S10 theo §6. Từ PROP-01 (chủ dự án duyệt 2026-12-14), phạm vi MVP còn gồm: bảng token màu Pure Black đã chốt (B0, mục 1.3), chủ đề giao diện (B1, `LD_AppTheme_UC_001`), mục "Về ứng dụng" và gửi phản hồi (B7, `LD_AboutSupport_UC_001`, `LD_AboutSupport_UC_002`), thứ tự các mục của S12 (`LD_DisplaySettings_UC_005`) và NFR bổ sung `LD_NFR_ACCESSIBILITY_243` (tương phản chữ của chủ đề). Từ phát hành P2 của PROP-01 (không chặn MVP), phạm vi còn gồm: bảng màu và "Màu theo hình nền" (B2, `LD_AppTheme_UC_002`), màu chữ teleprompter và giãn dòng (B3, `LD_DisplaySettings_UC_004`), ngôn ngữ giao diện (B4, `LD_AppLanguage_UC_001`), phản hồi cảnh báo — rung và âm Ting (B5, `LD_AlertFeedback_UC_001`) và quản lý từ khóa riêng (C2, `LD_PersonalKeywords_UC_001`).

Hoãn sang P2: FR-SET-003 (giao diện tiếng Anh, NÊN) được phủ bởi `LD_AppLanguage_UC_001` (PROP-01/B4, phát hành P2, không chặn MVP); MVP chỉ có tiếng Việt nhưng mọi chuỗi giao diện phải nằm trong file tài nguyên, điều này được viết thành `LD_NFR_MAINTAINABILITY_243`. iOS để ở P2 (A-2); MVP chỉ Android.

Chỉ trích dẫn (thuộc function khác): FR-SET-002 (chế độ riêng tư, mặc định BẬT — AccountPrivacy; phần riêng tư của S12); FR-LIVE-006 (cảnh báo severity 3 có viền đỏ nhấp nháy ≤3 lần/giây — LiveGuardian; F14 chỉ đặt giới hạn nhấp nháy toàn app và, từ P2, cài đặt "Rung" và "Âm Ting" ở `LD_AlertFeedback_UC_001`); FR-LIVE-002 đến FR-LIVE-004 (teleprompter — LiveTeleprompter); FR-LIVE-010 (panic buttons — LiveDirectorClock); BR-006 và BR-007 (logic so khớp — TextMatcher); NFR-BAT-001 (độ sáng 50% khi đo pin — LiveSessionLifecycle); FR-TPL-003 (mẫu có sẵn — SessionSetup); mục "Tài khoản" của S12 (PROP-01/A3 — AccountPrivacy; F14 chỉ xếp vị trí); màn hình Onboarding S01 (phát lại từ "Xem lại hướng dẫn nhanh" — Onboarding); việc hợp nhất từ khóa riêng vào luật hiệu lực và gắn nhãn "từ do bạn thêm" (PROP-01/C2 — TextMatcher, PreCheck, LiveGuardian); việc dựng chữ teleprompter theo màu chữ và giãn dòng đã chọn (PROP-01/B3 — LiveTeleprompter); việc phát rung và âm Ting (PROP-01/B5 — LiveGuardian, LiveDirectorClock).

Đã chốt (PROP-01/B0, chủ dự án duyệt 2026-12-14): mâu thuẫn tương phản giữa NFR-A11Y-001 (≥7:1 trong Live) và các màu của §6 trong SRS nguồn (trước đây là Q-spec-01) được giải quyết bằng bảng token ở mục 1.3: dòng đã đọc `#9CA3AF` (8,27:1), chữ nguy hiểm `#FF6B6B` (7,57:1), `#DC2626` chỉ còn cho viền, vạch và nền không chứa chữ (4,35:1; ngưỡng 3:1 của thành phần không phải chữ). Đây là điểm khác với SRS nguồn (nhãn "Đổi nguồn", xem Business Rule của `LD_DisplaySettings_UC_003_SC_MAIN_001`).

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| sp / dp | Đơn vị cỡ chữ (scale-independent pixel) / đơn vị kích thước giao diện (density-independent pixel) |
| S10 / S12 | Màn hình Live Mode / màn hình Cài đặt/Quyền riêng tư (§5.1) |
| Live Mode | Màn hình S10 khi phiên ở LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED hoặc FALLBACK |
| Độ sáng riêng trong Live (Live brightness) | Độ sáng của cửa sổ app áp dụng khi phiên ở Live Mode, đặt riêng ở S12, không đổi độ sáng hệ thống ở các màn hình khác |
| Lật gương (mirror mode) | Chế độ lật ngang chữ teleprompter để đọc đúng khi phản chiếu qua kính teleprompter |
| Giao diện Pure Black | Bộ màu của Live Mode (S10) và Rehearsal (S14) theo bảng token bên dưới (PROP-01/B0): nền `#000000`, chữ `#FFFFFF`, nhấn `#FBBF24`, thông tin `#60A5FA`, dòng đã đọc `#9CA3AF`, chữ nguy hiểm `#FF6B6B`; `#DC2626` chỉ cho viền, vạch và nền không chứa chữ |
| Nhấp nháy (flash) | Một chu kỳ sáng-tối của một hiệu ứng thị giác; giới hạn là ≤3 lần/giây (NFR-A11Y-001) |
| Pre-Live | Giai đoạn chuẩn bị trước Live (kịch bản AI, tiền kiểm, timeline); coi là các màn hình S03 đến S09 |
| TalkBack | Trình đọc màn hình của Android |
| Tỷ lệ tương phản | Tỷ lệ độ chói tương đối giữa màu chữ và màu nền theo công thức WCAG |
| Chủ đề (theme) | Lựa chọn "Theo hệ thống" (mặc định), "Sáng" hoặc "Tối" ở S12; quyết định bảng màu của mọi màn hình trừ S10 và S14 (PROP-01/B1) |
| Chế độ khách (guest mode) | Dùng app không đăng nhập (S02 "Dùng thử không cần đăng nhập"): mọi dữ liệu lưu cục bộ; do AccountPrivacy sở hữu (PROP-01/A1) |
| uiMode (night mode) | Cấu hình sáng/tối của hệ điều hành Android mà app đọc để chủ đề "Theo hệ thống" đổi theo |
| Token màu | Vai trò màu (nền, chữ chính, nhấn, thông tin, dòng đã đọc, chữ nguy hiểm, viền/vạch/nền không chữ) kèm mã màu cố định ở bảng token |
| Bảng màu (color palette) | Bộ màu của các màn hình theo chủ đề ở phát hành P2: "Mặc định", một trong 4 bảng có sẵn ("Xanh dương", "Xanh lá", "Cam", "Tím") hoặc "Màu theo hình nền"; chỉ áp ngoài Live (PROP-01/B2) |
| Màu theo hình nền (dynamic color) | Bảng màu do Android 12 trở lên tạo từ hình nền của máy; ẩn trên máy cũ hơn (PROP-01/B2) |
| Giãn dòng (line spacing) | Hệ số nhân chiều cao dòng chữ của teleprompter: "Gọn" 1,0; "Vừa" 1,3; "Rộng" 1,6 (PROP-01/B3) |
| Phản hồi cảnh báo (alert feedback) | Cài đặt "Rung" (ba mức "Nhẹ", "Vừa", "Mạnh") và "Âm Ting"; viền, banner và nhấp nháy luôn bật (PROP-01/B5) |
| Từ khóa riêng (personal keyword) | Cụm cần tránh do người dùng tự thêm, mức 1–3 (mặc định 2), chỉ lưu trên máy theo chủ (khách hoặc tài khoản), không bao giờ rời máy (PROP-01/C2) |
| UC / SC | Use Case / Scenario |
| XREF | Token tạm trong trường Dependency chỉ hành vi của function khác; điều phối thay bằng ID thật ở bước Dependency toàn cục |

**Bảng token Pure Black (PROP-01/B0)** — tương phản tính trên nền `#000000` theo công thức độ chói tương đối WCAG (Verification = Analysis); ngưỡng 4,5:1 (chữ thường) và 3:1 (thành phần không phải chữ) là kiến thức chung, xem `LD_NFR_ACCESSIBILITY_001`.

| Token | Vai trò | Mã màu | Tương phản trên `#000000` | Quy tắc dùng trong Live (S10, S14) |
| --- | --- | --- | --- | --- |
| bg | Nền | `#000000` | - | Nền của S10 và S14; không thành phần nào có nền `#FFFFFF` |
| text | Chữ chính | `#FFFFFF` | 21,00:1 | Chữ chính của kịch bản và giao diện |
| accent | Nhấn | `#FBBF24` | 12,58:1 | Chữ và biểu tượng nhấn |
| info | Thông tin | `#60A5FA` | 8,26:1 | Chữ và biểu tượng thông tin |
| read | Dòng đã đọc | `#9CA3AF` | 8,27:1 | Chữ của các dòng đã đọc; mờ hơn chữ chính nhưng vẫn ≥7:1 |
| danger-text | Chữ nguy hiểm | `#FF6B6B` | 7,57:1 | Mọi chữ mang ý nghĩa nguy hiểm |
| danger-fill | Viền, vạch, nền không chứa chữ | `#DC2626` | 4,35:1 | Chỉ viền, vạch và nền KHÔNG chứa chữ (thành phần không phải chữ, ngưỡng 3:1); không đặt chữ lên nền này trong Live |

Ngoài Live: màn S07 (Pre-Live) vẫn dùng `#DC2626` làm nền đánh dấu severity 3 và `#FBBF24` cho severity 2 (FR-PRE-002) ở mọi chủ đề; chữ trên các nền đó tối thiểu 4,5:1 (chữ trắng `#FFFFFF` trên `#DC2626` đạt 4,83:1; chữ đen `#000000` trên `#FBBF24` đạt 12,58:1).

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148); nguồn của mọi Source reference |
| 2 | Hồ sơ dự án LiveApp (`LIVEAPP_PROFILE.md`) | - | Quyết định công nghệ (Kotlin, Compose), PD-08 và ràng buộc cứng |
| 3 | Q&A Log SWE.1 (`QA/LD_SWE1_QA_Log.md`) | - | Q-spec-01 (tương phản NFR-A11Y-001 so với màu §6; đã chốt bởi PROP-01/B0); phần của function này nằm ở `QA/_parts/AppSettings_QA.md` |
| 4 | Gói đề xuất PROP-01 (`PROPOSALS.md`) | - | 15 mục đã được chủ dự án duyệt ngày 2026-12-14; F14 áp dụng B0, B1, B7 (MVP), thứ tự các mục của S12 và B2, B3, B4, B5, C2 (phát hành P2) |

## 1.5 Overview
- Section 2 mô tả ngữ cảnh hệ thống (thực thể ngoài, giao diện, ranh giới, chế độ vận hành liên quan đến độ sáng Live).
- Section 3 liệt kê Use Case và Scenario của các feature 3.2 DisplaySettings, 3.3 AppTheme, 3.4 AboutSupport, 3.5 AlertFeedback, 3.6 AppLanguage và 3.7 PersonalKeywords.
- Section 4 là yêu cầu phi chức năng (NFR-USE-001, NFR-A11Y-001, NFR-MAINT-001); Section 5 là phân tích tác động môi trường vận hành; Section 6 là ma trận truy vết.

# 2 System Context
Mục này mô tả bối cảnh vận hành của AppSettings: thực thể bên ngoài, giao diện, ranh giới phần mềm và chế độ vận hành. (Dạng văn bản; không dùng sơ đồ.)

## 2.1 SW Context Diagram
Ngữ cảnh dạng bảng (thay cho sơ đồ ngữ cảnh).

| Entity ID | Entity | Type | Interaction with AppSettings |
| --- | --- | --- | --- |
| EXT-USER | Người bán / KOC (người dùng) | Actor | Chỉnh cỡ chữ, hướng, lật gương, độ sáng Live và chọn chủ đề ở S12; mở "Về ứng dụng" và gửi phản hồi; nhìn Live Mode; từ P2: chọn bảng màu, màu chữ teleprompter, giãn dòng, rung và âm Ting, ngôn ngữ và quản lý từ khóa riêng |
| EXT-SCREEN | Màn hình thiết bị | Hardware | Hiển thị S12 và S10; nhận hướng màn hình và độ sáng cửa sổ |
| EXT-OS | Hệ điều hành Android | Internal service | Cấp việc khóa hoặc theo hướng màn hình, độ sáng cửa sổ; cung cấp TalkBack; báo chế độ sáng/tối của hệ thống (uiMode) và trạng thái kết nối mạng; từ P2: cấp bảng màu động lấy từ hình nền (Android 12 trở lên) và ngôn ngữ riêng từng app |
| EXT-SETTINGS-STORE | Kho thiết lập cục bộ của app | Data store | Giữ cỡ chữ, hướng, lật gương, độ sáng Live và chủ đề giao diện (từ P2: cả bảng màu, màu chữ teleprompter, giãn dòng, rung và âm Ting) qua các lần mở lại app |
| EXT-LIVE-SESSION | Trạng thái phiên Live (chức năng LiveSessionLifecycle) | Internal service | Phát đổi trạng thái PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, RECOVERABLE |
| EXT-TELEPROMPTER | Teleprompter (chức năng LiveTeleprompter) | Internal service | Vẽ chữ kịch bản trên S10 theo cỡ chữ và lật gương |
| EXT-PANIC-BUTTONS | Panic buttons (chức năng LiveDirectorClock) | Internal service | Đặt ở cạnh phải hoặc cạnh dưới S10 theo hướng màn hình |
| EXT-GUARDIAN | Guardian (chức năng LiveGuardian) | Internal service | Phát hiệu ứng viền đỏ nhấp nháy khi cảnh báo severity 3 |
| EXT-ACCOUNT-SECTION | Mục "Tài khoản" của S12 (chức năng AccountPrivacy) | Internal service | Cung cấp nội dung mục "Tài khoản"; F14 chỉ xếp mục này ở đầu S12 |
| EXT-BROWSER | Trình duyệt web của máy | External system | Mở trang chính sách riêng tư và trang điều khoản sử dụng theo yêu cầu của app; app không tải nội dung web |
| EXT-EMAIL-CLIENT | Ứng dụng email của máy | External system | Nhận thư phản hồi soạn sẵn; người dùng tự bấm gửi |
| EXT-CLIPBOARD | Bộ nhớ tạm (clipboard) của Android | Internal service | Nhận địa chỉ email phản hồi khi máy không có ứng dụng email |
| EXT-ONBOARDING | Hướng dẫn nhanh S01 (chức năng Onboarding) | Internal service | Phát lại 3 bước giải thích theo yêu cầu từ "Về ứng dụng" |
| EXT-NETWORK-STATE | Trạng thái kết nối mạng của thiết bị | Internal service | Cho biết có mạng hay không trước khi mở trang web |
| EXT-HAPTIC | Bộ rung của máy | Hardware | Rung thử một xung khi người dùng chọn mức rung hoặc bật "Rung" ở S12; cho biết máy có bộ rung hay không (PROP-01/B5) |
| EXT-SPEAKER | Loa hoặc tai nghe | Hardware | Phát thử âm "Ting" một lần khi người dùng bật "Âm Ting" ở S12 (PROP-01/B5) |
| EXT-DYNAMIC-COLOR | Bảng màu động theo hình nền của Android 12 trở lên | Internal service | Cấp màu lấy từ hình nền cho lựa chọn "Màu theo hình nền" và báo khi hình nền đổi (PROP-01/B2) |
| EXT-LOCALE | Ngôn ngữ riêng từng app của hệ điều hành | Internal service | Áp và nhớ ngôn ngữ "Tiếng Việt" hoặc "English" cho app (PROP-01/B4) |
| EXT-LOCALDB | Cơ sở dữ liệu cục bộ của app | Data store | Giữ từ khóa riêng (cụm, mức, chủ) của khách và của từng tài khoản trên máy (PROP-01/C2) |
| EXT-ALERT-CONSUMERS | Cảnh báo Live và thông báo mốc (chức năng LiveGuardian, LiveDirectorClock) | Internal service | Đọc cài đặt "Rung" và "Âm Ting" khi phát cảnh báo hoặc âm báo mốc (PROP-01/B5) |
| EXT-EFFECTIVE-RULES | Luật hiệu lực (chức năng TextMatcher) | Internal service | Nhận danh sách từ khóa riêng của chủ hiện tại để hợp nhất vào luật hiệu lực (PROP-01/C2) |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-SETTINGS-STORE | UI ↔ kho thiết lập | cỡ chữ, hướng, lật gương, độ sáng Live, chủ đề giao diện; từ P2: bảng màu, màu chữ teleprompter, giãn dòng, rung, âm Ting | Ghi và đọc thiết lập cục bộ (offline) |
| IF-DISPLAY-SETTINGS | AppSettings → Live Mode (S10) | cỡ chữ, hướng, lật gương, độ sáng Live; từ P2: màu chữ chính và giãn dòng của teleprompter | Cấp thiết lập cho teleprompter và bố cục S10 |
| IF-DISPLAY-OS | AppSettings → hệ điều hành | khóa hoặc theo hướng, độ sáng cửa sổ | Áp hướng và độ sáng Live cho cửa sổ app |
| IF-DISPLAY-SESSION-STATE | Trạng thái phiên → AppSettings | PRECHECK / LIVE / PAUSED_* / FALLBACK / ENDED / RECOVERABLE | Quyết định lúc áp và lúc trả độ sáng Live |
| IF-UI-ALERT | Guardian → UI | alert (severity, phrase, replacement) | Hiệu ứng nhấp nháy của cảnh báo chịu giới hạn nhấp nháy toàn app |
| IF-APP-THEME | UI ↔ kho thiết lập → mọi màn trừ S10 và S14 | chủ đề đã chọn ("Theo hệ thống"/"Sáng"/"Tối") | Ghi và đọc lựa chọn chủ đề; cấp bảng màu sáng hoặc tối cho giao diện |
| IF-THEME-OS | hệ điều hành → AppSettings | chế độ sáng/tối của hệ thống (uiMode) | Báo khi người dùng đổi sáng/tối ở Android để chủ đề "Theo hệ thống" đổi theo |
| IF-SETTINGS-SECTIONS | AppSettings → S12 | danh sách mục và thứ tự | Xác định mục nào hiển thị theo bản phát hành và thứ tự cố định của bảng ở mục 2.2 |
| IF-APP-INFO | hệ điều hành → AppSettings | phiên bản app, phiên bản Android, kiểu máy | Cấp dữ liệu hiển thị ở "Về ứng dụng" và soạn nội dung thư phản hồi |
| IF-BROWSER | AppSettings → trình duyệt | địa chỉ trang (`PRIVACY_POLICY_URL`, `TERMS_URL`) | Nhờ trình duyệt của máy mở trang; app không tải nội dung web |
| IF-EMAIL-CLIENT | AppSettings → ứng dụng email | người nhận (`FEEDBACK_EMAIL`), tiêu đề, nội dung soạn sẵn | Mở thư mới; người dùng tự gửi |
| IF-CLIPBOARD | AppSettings → bộ nhớ tạm | địa chỉ email phản hồi | Chép địa chỉ khi không có ứng dụng email |
| IF-ONBOARDING-REPLAY | AppSettings → Onboarding (S01) | yêu cầu phát lại 3 bước | Phát lại không chọn lại ngành và không đổi trạng thái hoàn tất |
| IF-NETWORK-STATE | hệ điều hành → AppSettings | có mạng / không có mạng | Quyết định mở trang web hay hiện thông báo thiếu kết nối |
| IF-DYNAMIC-COLOR | hệ điều hành → AppSettings | bảng màu lấy từ hình nền (Android 12 trở lên) | Cấp màu cho lựa chọn "Màu theo hình nền" và báo khi hình nền đổi |
| IF-APP-LOCALE | AppSettings ↔ hệ điều hành | ngôn ngữ giao diện đã chọn ("Tiếng Việt"/"English") | Áp và nhớ ngôn ngữ riêng của app |
| IF-ALERT-FEEDBACK | AppSettings → Guardian, DirectorClock | "Rung" (bật/tắt, mức "Nhẹ"/"Vừa"/"Mạnh") và "Âm Ting" (bật/tắt) | Quyết định cảnh báo và âm báo mốc có rung và có phát Ting không; viền, banner và nhấp nháy không phụ thuộc |
| IF-HAPTIC | AppSettings → bộ rung | xung rung thử theo mức đã chọn (100 ms, 200 ms, 400 ms) | Rung thử khi chọn mức hoặc bật "Rung"; cho biết máy có bộ rung hay không |
| IF-AUDIO-CUE | AppSettings → loa hoặc tai nghe | âm "Ting" phát thử một lần | Phát thử khi bật "Âm Ting" |
| IF-PERSONAL-KEYWORDS | AppSettings → TextMatcher | danh sách từ khóa riêng của chủ hiện tại: cụm, mức 1–3 | Cấp danh sách để hợp nhất vào luật hiệu lực; chỉ chứa mục của chủ hiện tại và không bao giờ gửi qua mạng |
| IF-LOCALDB | AppSettings ↔ cơ sở dữ liệu cục bộ | từ khóa riêng (cụm, mức, chủ) | Ghi, đọc, sửa, xóa từ khóa riêng theo chủ hiện tại |

Tham số cấu hình (chủ dự án cung cấp giá trị trước khi phát hành; SRS chỉ ghi tên, không ghi giá trị):

| Tham số | Dùng ở | Mô tả |
| --- | --- | --- |
| `PRIVACY_POLICY_URL` | LD_AboutSupport_UC_001_SC_ALTERNATE_001 | Địa chỉ trang chính sách riêng tư, mở bằng trình duyệt |
| `TERMS_URL` | LD_AboutSupport_UC_001_SC_ALTERNATE_002 | Địa chỉ trang điều khoản sử dụng, mở bằng trình duyệt |
| `FEEDBACK_EMAIL` | LD_AboutSupport_UC_002_SC_MAIN_001 | Địa chỉ email nhận phản hồi |

## 2.2 SW Boundary
**In Scope**
- Cỡ chữ teleprompter 24–64 sp (bước 4 sp), hướng màn hình ngang, dọc hoặc tự động, lật gương cho kính teleprompter, độ sáng riêng trong Live (FR-SET-001).
- Chuẩn hiển thị Live Mode theo §6: màu Pure Black, font sans-serif đậm, dòng tối đa khoảng 32 ký tự ở 48 sp ngang, vùng chạm ≥64 dp, không thành phần trắng diện tích lớn, panic buttons cạnh phải (ngang) hoặc cạnh dưới (dọc) (§6, NFR-A11Y-001).
- Giới hạn nhấp nháy ≤3 lần/giây cho mọi hiệu ứng nhấp nháy toàn app (NFR-A11Y-001).
- Yêu cầu phi chức năng: thời gian người mới đến Live Mode diễn tập (NFR-USE-001), tương phản và TalkBack (NFR-A11Y-001), khả năng bảo trì (NFR-MAINT-001).
- Bảng token màu Pure Black đã chốt (PROP-01/B0) ở mục 1.3, áp dụng cho Live Mode (S10) và Rehearsal (S14) (NFR-A11Y-001, §6).
- Chủ đề giao diện "Theo hệ thống" (mặc định), "Sáng", "Tối" cho mọi màn hình trừ S10 và S14, giữ màu severity của FR-PRE-002 (PROP-01/B1).
- Mục "Về ứng dụng" của S12: phiên bản app, mở "Chính sách riêng tư" và "Điều khoản sử dụng" bằng trình duyệt, danh sách "Giấy phép mã nguồn mở" ngoại tuyến, "Xem lại hướng dẫn nhanh" và "Gửi phản hồi" qua email soạn sẵn (PROP-01/B7).
- Thứ tự cố định của các mục trong S12 (bảng ở cuối mục này, PROP-01).
- Từ phát hành P2 (PROP-01, không chặn MVP): "Màu theo hình nền" (Android 12 trở lên) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (B2).
- Từ phát hành P2: màu chữ chính của teleprompter ("Trắng", "Vàng nhạt", "Xanh lá nhạt") và giãn dòng ("Gọn", "Vừa", "Rộng"); dòng đã đọc vẫn mờ hơn chữ chính (B3).
- Từ phát hành P2: ngôn ngữ giao diện "Tiếng Việt" (mặc định) và "English", chọn ngay trong app (B4, FR-SET-003).
- Từ phát hành P2: phản hồi cảnh báo — bật/tắt "Rung" (ba mức "Nhẹ", "Vừa", "Mạnh") và "Âm Ting"; viền, banner và nhấp nháy luôn bật (B5).
- Từ phát hành P2: quản lý từ khóa riêng — thêm, sửa, xóa cụm cần tránh, mức 1–3 (mặc định 2), lưu trên máy theo chủ và không bao giờ rời máy (C2).

**Out of Scope**
- Chế độ riêng tư (mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm) và phần riêng tư của S12 (FR-SET-002, BR-004) — chức năng AccountPrivacy.
- Dịch nội dung từ điển, kịch bản và nhận dạng giọng nói sang tiếng Anh: ngoài phạm vi; F14 chỉ đổi chuỗi giao diện (FR-SET-003, phát hành P2, `LD_AppLanguage_UC_001`) và ràng buộc "mọi chuỗi trong tài nguyên" nằm ở LD_NFR_MAINTAINABILITY_243.
- Cuộn teleprompter, Smart Pause, fallback, nội dung panic buttons (FR-LIVE-002, FR-LIVE-003, FR-LIVE-004, FR-LIVE-010) — chức năng LiveTeleprompter và LiveDirectorClock; F14 chỉ cấp cỡ chữ, hướng, lật gương và vị trí cạnh của panic buttons.
- Nội dung cảnh báo (viền đỏ 3 giây, rung 200 ms, banner) (FR-LIVE-006) — chức năng LiveGuardian; F14 chỉ đặt giới hạn nhấp nháy và, từ P2, cài đặt "Rung" và "Âm Ting" (PROP-01/B5).
- Logic so khớp và độ chính xác (BR-006, BR-007, NFR-ACC-001) — chức năng TextMatcher; F14 chỉ đặt ràng buộc dùng lại được (LD_NFR_MAINTAINABILITY_242).
- Mức tiêu hao pin ở độ sáng 50% (NFR-BAT-001) — chức năng LiveSessionLifecycle.
- Đổi bảng token màu của mục 1.3 về sau: đã chốt bằng PROP-01/B0 (Q-spec-01 đã đóng); mọi thay đổi màu sau này cần quyết định mới của chủ dự án.
- Thanh toán, giá và bảng quyền lợi (S13) — chức năng BillingEntitlement.
- Giao diện iOS (A-2) — P2.
- Nội dung mục "Tài khoản" của S12 (email hoặc phương thức đăng nhập, gói, đăng xuất, xóa tài khoản, "Xin xóa tài khoản qua web", quản lý đồng ý) và các mục "Quyền riêng tư", "Dữ liệu của tôi" — chức năng AccountPrivacy; F14 chỉ xếp thứ tự các mục.
- Nội dung trang chính sách riêng tư và trang điều khoản sử dụng: là trang web do chủ dự án cung cấp (`PRIVACY_POLICY_URL`, `TERMS_URL`); app chỉ mở chúng bằng trình duyệt và không tải nội dung web trong app.
- Việc gửi và xử lý email phản hồi: người dùng tự bấm gửi trong ứng dụng email của máy; hộp thư `FEEDBACK_EMAIL` do chủ dự án quản lý; app không tự gửi thư và không đính kèm nhật ký.
- Nội dung 3 bước giải thích của S01 — chức năng Onboarding; F14 chỉ yêu cầu phát lại.
- Dựng chữ teleprompter theo màu chữ chính và giãn dòng đã chọn — chức năng LiveTeleprompter; F14 chỉ lưu và cấp lựa chọn (PROP-01/B3).
- Phát rung và âm "Ting" khi có cảnh báo hoặc đến mốc — chức năng LiveGuardian và LiveDirectorClock; F14 chỉ lưu cài đặt và cho rung thử, nghe thử (PROP-01/B5).
- Hợp nhất từ khóa riêng vào luật hiệu lực và việc hiển thị nhãn "từ do bạn thêm" ở tiền kiểm và cảnh báo Live — chức năng TextMatcher, PreCheck, LiveGuardian; F14 chỉ quản lý danh sách (PROP-01/C2).
- Nội dung bản dịch tiếng Anh của các chuỗi giao diện: sản phẩm của phát hành P2 (PROP-01/B4); SRS chỉ đặt hành vi chọn ngôn ngữ.

**Thứ tự các mục của S12 (chuỗi giao diện đã chốt, PROP-01)**

| # | Mục của S12 | Chủ sở hữu | Phát hành | Nội dung |
| --- | --- | --- | --- | --- |
| 1 | "Tài khoản" | AccountPrivacy | MVP | Email hoặc phương thức đăng nhập, gói, đăng xuất, xóa tài khoản, "Xin xóa tài khoản qua web", quản lý đồng ý; ở chế độ khách: "Bạn đang dùng chế độ khách" và nút "Đăng nhập" (PROP-01/A3). F14 chỉ xếp mục này ở đầu S12. |
| 2 | "Giao diện" | AppSettings | MVP | Chủ đề "Theo hệ thống"/"Sáng"/"Tối" (PROP-01/B1) và các cài đặt hiển thị của FR-SET-001 (cỡ chữ, hướng, lật gương, độ sáng Live); từ P2: "Màu theo hình nền", màu chữ teleprompter và giãn dòng (PROP-01/B2, B3). |
| 3 | "Phản hồi cảnh báo" | AppSettings | P2 | "Rung" (3 mức) và "Âm Ting" (PROP-01/B5). |
| 4 | "Ngôn ngữ" | AppSettings | P2 | "Tiếng Việt" và "English" (PROP-01/B4). |
| 5 | "Từ khóa riêng" | AppSettings | P2 | Thêm, sửa, xóa cụm từ cần tránh do người dùng tự nhập (PROP-01/C2). |
| 6 | "Dữ liệu của tôi" | AccountPrivacy | P2 | Sao lưu, khôi phục, xuất dữ liệu cá nhân, dung lượng và dọn dữ liệu (PROP-01/B6). |
| 7 | "Quyền riêng tư" | AccountPrivacy | MVP | Chế độ riêng tư và đồng ý theo từng mục (FR-SET-002, FR-ACC-003). |
| 8 | "Về ứng dụng" | AppSettings | MVP | Phiên bản, chính sách riêng tư, điều khoản, giấy phép mã nguồn mở, hướng dẫn nhanh, phản hồi (PROP-01/B7). |

## 2.3 Operating Modes
Chế độ liên quan (trích từ trạng thái phiên của SRS nguồn §5.2, do LiveSessionLifecycle sở hữu). Cỡ chữ, hướng và lật gương chỉ đổi ở S12 (ngoài Live); độ sáng Live chỉ có tác dụng khi phiên ở Live Mode.

#### State Machine: SM_APPSETTINGS_MODES — Độ sáng Live theo trạng thái phiên
Initial: PRECHECK · Final: ENDED
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | PRECHECK | checklist OK hoặc override | — | LIVE | Áp độ sáng Live cho cửa sổ app | |
| 2 | LIVE | người dùng chạm / remote tạm dừng | — | PAUSED_MANUAL | Giữ độ sáng Live | |
| 3 | PAUSED_MANUAL | tiếp tục | — | LIVE | Giữ độ sáng Live | |
| 4 | LIVE | cuộc gọi / mất micro | — | PAUSED_INTERRUPTED | Giữ độ sáng Live | |
| 5 | PAUSED_INTERRUPTED | ASR phục hồi | — | LIVE | Giữ độ sáng Live | |
| 6 | LIVE | ASR lỗi ≥3 lần trong 60 giây hoặc người dùng chọn | — | FALLBACK | Giữ độ sáng Live | |
| 7 | FALLBACK | quay lại | — | LIVE | Giữ độ sáng Live | |
| 8 | LIVE | Kết thúc, hoặc hết hạn mức Free (30 phút) | — | ENDED | Trả độ sáng trước khi vào Live | Xem Q1 |
| 9 | LIVE | crash | — | RECOVERABLE | Độ sáng Live không còn áp cho cửa sổ app | Xem Q1 |
| 10 | RECOVERABLE | "Tiếp tục phiên" | — | LIVE | Áp lại độ sáng Live | Xem Q1 |

⚠️ Not yet confirmed (Q1): T-STM dòng 1–10 — độ sáng Live áp cho cửa sổ app từ lúc vào LIVE, giữ ở PAUSED_MANUAL, PAUSED_INTERRUPTED và FALLBACK, trả độ sáng trước đó khi phiên kết thúc (ENDED), và áp lại khi "Tiếp tục phiên" sau crash; nguồn chỉ nêu "độ sáng riêng trong Live" (ASSUMPTION A-F14-001, Q-beh-F14-01).

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | S12 is displayed | Screen = S12 (Cài đặt/Quyền riêng tư) is displayed and its display settings are visible. |
| 2 | The session is in LIVE state | 1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory. |
| 3 | The session is in PRECHECK state | Session state = PRECHECK; the pre-live checklist is displayed. |
| 4 | The text size is 48 sp | Text size setting = 48 sp. |
| 5 | The text size is 40 sp | Text size setting = 40 sp. |
| 6 | The text size is 28 sp | Text size setting = 28 sp. |
| 7 | The text size is 60 sp | Text size setting = 60 sp. |
| 8 | The orientation setting is Auto | Orientation setting = Auto (Live Mode follows the device rotation). |
| 9 | The orientation setting is Landscape | Orientation setting = Landscape (Live Mode is locked to landscape). |
| 10 | The mirror mode is OFF | Mirror mode = OFF. |
| 11 | The mirror mode is ON | Mirror mode = ON. |
| 12 | The Live brightness is 50% | Live brightness setting = 50% of the maximum window brightness. |
| 13 | The Live brightness is 30% | Live brightness setting = 30% of the maximum window brightness. |
| 14 | The Live brightness is applied | The app window uses the Live brightness setting instead of the brightness it had before the session entered Live Mode. |
| 15 | The app is in the foreground | The app is visible to the user on one of the screens S01–S14. |
| 16 | The app theme is Follow system | App theme setting = "Theo hệ thống" (the default): the app follows the light or dark setting of Android. |
| 17 | The app theme is Light | App theme setting = "Sáng". |
| 18 | The app theme is Dark | App theme setting = "Tối". |
| 19 | No app theme is stored | The device holds 0 stored app theme values (first launch, nothing chosen yet). |
| 20 | The system night mode is OFF | The dark mode (night mode) of the Android system is OFF. |
| 21 | The system night mode is ON | The dark mode (night mode) of the Android system is ON. |
| 22 | The About section is displayed | S12 displays the section "Về ứng dụng" with the app version and its 5 entries. |
| 23 | The device has a network connection | The device reports an active network connection. |
| 24 | The device has no network connection | The device reports no active network connection (offline). |
| 25 | The onboarding is completed | The onboarding-completed marker is present on the device: the user finished S01 at least once. |
| 26 | An email app is installed on the device | At least 1 app on the device can open a message addressed to an email address. |
| 27 | No email app is installed on the device | 0 apps on the device can open a message addressed to an email address. |
| 28 | The account section of S12 is available | S12 provides the section "Tài khoản" with the content defined by the account function. |
| 29 | The sections of all releases are available in S12 | S12 provides all 8 sections of the fixed order (release P2). |
| 30 | The device runs Android 12 or newer | Android version of the device is 12 (API level 31) or newer, so the system can derive a color palette from the wallpaper. |
| 31 | The device runs an Android version older than 12 | Android version of the device is older than 12 (API level 30 or lower); the system provides no color palette from the wallpaper. |
| 32 | The default color palette is applied | Color palette setting = "Mặc định" (the default): the 12 themed screens use the default palette of the current light or dark theme. |
| 33 | The wallpaper colors palette is applied | Color palette setting = "Màu theo hình nền": the 12 themed screens use colors derived from the wallpaper. |
| 34 | A palette has a text color pair below 4.5:1 | At least 1 pair of a text color and its background color of the palette to apply has a WCAG contrast ratio below 4.5:1. |
| 35 | The teleprompter display settings are the defaults | Main text color = "Trắng" (`#FFFFFF`) and line spacing = "Vừa" (1.3). |
| 36 | No teleprompter display setting is stored | The device holds 0 stored main text color values and 0 stored line spacing values (the defaults apply). |
| 37 | The alert feedback settings are the defaults | Vibration = ON at the level "Vừa" (200 ms) and Ting sound = ON. |
| 38 | No alert feedback setting is stored | The device holds 0 stored vibration, level and Ting values (the defaults of the previous condition apply). |
| 39 | The vibration and the Ting sound are OFF | Vibration setting = OFF and Ting sound setting = OFF. |
| 40 | The device has no vibration motor | The device reports 0 vibration motors. |
| 41 | The app language is Vietnamese | App language setting = "Tiếng Việt" (the default). |
| 42 | The app language is English | App language setting = "English". |
| 43 | No app language is stored | The device holds 0 stored app language values; the default "Tiếng Việt" applies whatever the system language is. |
| 44 | A user-visible string has no English translation | At least 1 string of the Vietnamese resource set has no entry in the English resource set. |
| 45 | The personal keyword list is empty | The current owner holds 0 saved personal keywords on the device. |
| 46 | The personal keyword list holds 2 saved keywords | The current owner holds 2 saved personal keywords: "nói thật là" (level 2) and "Shop Hoa Mai" (level 3). |
| 47 | The user is signed in | An account is signed in on the device with a valid session. |
| 48 | 2 personal keywords are saved without an account | The device holds 2 personal keywords saved while no account was signed in (owner = none). |
| 49 | The system language is English | The language setting of the Android system is English (not Vietnamese). |

## 3.2 DisplaySettings
Description: Cài đặt hiển thị trong S12 (cỡ chữ, hướng màn hình, lật gương, độ sáng riêng trong Live) và các chuẩn hiển thị bắt buộc của Live Mode theo §6, cùng giới hạn nhấp nháy ≤3 lần/giây cho toàn app (NFR-A11Y-001). Mọi thiết lập lưu cục bộ và dùng được offline. Chế độ riêng tư (FR-SET-002) thuộc AccountPrivacy; giao diện tiếng Anh (FR-SET-003) được phủ ở phát hành P2 bởi LD_AppLanguage_UC_001 (PROP-01/B4). Giá trị mặc định: cỡ chữ 48 sp, hướng Tự động, lật gương TẮT, độ sáng Live 50% (giả định, xem Q2 và Q7). Từ bản 0.2, LD_DisplaySettings_UC_005 xếp các mục của S12 theo thứ tự cố định (PROP-01). Từ phát hành P2, LD_DisplaySettings_UC_004 cho chọn màu chữ chính của teleprompter và giãn dòng (PROP-01/B3).

### 3.2.1 DisplaySettings – Adjust Teleprompter Text Size
ID: LD_DisplaySettings_UC_001<br>
Description: The SW shall let the user set the teleprompter text size from 24 sp to 64 sp in steps of 4 sp and shall render the teleprompter text of Live Mode at the chosen size.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 Set the Text Size to 40 sp

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The text size is 48 sp |
| | When | The user sets the text size to 40 sp |
| | Then | The SW shall set the text size to 40 sp<br>The SW shall render the teleprompter text of S10 at 40 sp<br>The SW shall keep the text size of 40 sp after the app is restarted |
| Input Data | State | Text size = 48 sp |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Allowed text sizes = 24, 28, 32, 36, 40, 44, 48, 52, 56, 60, 64 sp (11 values) |
| Output Data | State | Text size = 40 sp |
| | Audio | Any |
| | UI | Text size control shows 40 sp; the decrease and the increase steps are both enabled; the teleprompter text of S10 is 40 sp the next time Live Mode is displayed |
| | Data | Stored text size = 40 sp (value kept after an app restart) |
| Acceptance Criteria | | 1. The text size setting shall be 40 sp, a multiple of 4 sp within the range 24–64 sp.<br>2. The teleprompter text of S10 shall render at 40 sp the next time Live Mode is displayed.<br>3. The stored text size shall equal 40 sp after the app is restarted (1 restart). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cỡ chữ là thiết lập cục bộ được lưu và đọc lại khi vẽ S10 |
| Source reference | | FR-SET-001: cỡ chữ 24–64sp (bước 4)<br>§6: dòng tối đa khoảng 32 ký tự ở 48sp (màn hình ngang) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q2): Given/Input Data/Output UI — giá trị mặc định (cỡ chữ 48 sp, hướng Tự động, lật gương TẮT, độ sáng Live 50%), điều khiển cỡ chữ cho đúng 11 giá trị 24, 28, …, 64 sp, và thiết lập có hiệu lực ở lần hiển thị Live Mode kế tiếp là giả định; nguồn chỉ nêu khoảng 24–64sp bước 4 (ASSUMPTION A-F14-002, Q-spec-F14-01).

#### 3.2.1.2 Alternate Scenario
##### 3.2.1.2.1 Set the Text Size to 48 sp With Lines of About 32 Characters in Landscape

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The text size is 40 sp <br>AND The orientation setting is Landscape |
| | When | The user sets the text size to 48 sp |
| | Then | The SW shall set the text size to 48 sp<br>The SW shall render the teleprompter text of S10 at 48 sp<br>The SW shall limit each teleprompter line of S10 in landscape to about 32 characters |
| Input Data | State | Text size = 40 sp<br>Orientation setting = Landscape |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Teleprompter script text with sentences longer than 32 characters |
| Output Data | State | Text size = 48 sp |
| | Audio | Any |
| | UI | Text size control shows 48 sp; teleprompter lines of S10 in landscape hold at most 32 characters (tolerance of 2 characters) |
| | Data | Stored text size = 48 sp |
| Acceptance Criteria | | 1. The text size setting shall be 48 sp.<br>2. The teleprompter text of S10 shall render at 48 sp.<br>3. Each teleprompter line of S10 in landscape at 48 sp shall hold at most 32 characters, with a tolerance of 2 characters (34 characters at most). |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_001_SC_MAIN_001; LD_DisplaySettings_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — số ký tự trên một dòng phụ thuộc cỡ chữ và chiều rộng màn hình; chiều rộng thiết bị tham chiếu kiểm bằng cách đếm ký tự trên các dòng đã vẽ |
| Source reference | | FR-SET-001: cỡ chữ 24–64sp (bước 4)<br>§6: Dòng tối đa khoảng 32 ký tự ở 48sp (màn hình ngang) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q3): Acceptance Criteria 3 — "khoảng 32 ký tự" đo bằng tối đa 32 ký tự mỗi dòng với dung sai 2 ký tự (tối đa 34 ký tự); nguồn không nêu dung sai và không nêu chiều rộng màn hình (ASSUMPTION A-F14-003, Q-spec-F14-02).

#### 3.2.1.3 Edge Scenario
##### 3.2.1.3.1 Set the Text Size to the Minimum of 24 sp

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The text size is 28 sp |
| | When | The user sets the text size to 24 sp |
| | Then | The SW shall set the text size to 24 sp<br>The SW shall disable the decrease step of the text size control |
| Input Data | State | Text size = 28 sp |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Allowed range = 24–64 sp |
| Output Data | State | Text size = 24 sp |
| | Audio | Any |
| | UI | Text size control shows 24 sp; the decrease step is Disabled; the increase step is Enabled |
| | Data | Stored text size = 24 sp |
| Acceptance Criteria | | 1. The text size setting shall be 24 sp, the minimum of the range 24–64 sp.<br>2. The decrease step shall be disabled (1 disabled control) and no text size below 24 sp shall be selectable (0 values). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — điều khiển chỉ cho các giá trị trong khoảng và bị vô hiệu ở biên |
| Source reference | | FR-SET-001: cỡ chữ 24–64sp (bước 4) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

##### 3.2.1.3.2 Set the Text Size to the Maximum of 64 sp

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The text size is 60 sp |
| | When | The user sets the text size to 64 sp |
| | Then | The SW shall set the text size to 64 sp<br>The SW shall disable the increase step of the text size control |
| Input Data | State | Text size = 60 sp |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Allowed range = 24–64 sp |
| Output Data | State | Text size = 64 sp |
| | Audio | Any |
| | UI | Text size control shows 64 sp; the increase step is Disabled; the decrease step is Enabled |
| | Data | Stored text size = 64 sp |
| Acceptance Criteria | | 1. The text size setting shall be 64 sp, the maximum of the range 24–64 sp.<br>2. The increase step shall be disabled (1 disabled control) and no text size above 64 sp shall be selectable (0 values). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — điều khiển chỉ cho các giá trị trong khoảng và bị vô hiệu ở biên |
| Source reference | | FR-SET-001: cỡ chữ 24–64sp (bước 4) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

#### 3.2.1.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — điều khiển chỉ cho 11 giá trị hợp lệ 24–64 sp bước 4 nên không có đầu vào sai; (2) trạng thái phiên — cỡ chữ đổi ở S12 ngoài Live; (3) dịch vụ ngoài — thiết lập chỉ lưu cục bộ, không dùng mạng; (4) phần cứng — không dùng micro, loa, rung hay pin. Nguồn không nêu hành vi khi ghi thiết lập cục bộ thất bại nên không viết scenario cho trường hợp đó.

### 3.2.2 DisplaySettings – Configure Live Screen Options
ID: LD_DisplaySettings_UC_002<br>
Description: The SW shall let the user choose the Live Mode orientation (landscape, portrait or automatic), turn mirror mode on or off for the teleprompter glass, and set a Live-only brightness that applies while the session is in Live Mode.

#### 3.2.2.1 Main Scenario
##### 3.2.2.1.1 Lock Live Mode to Landscape

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The orientation setting is Auto |
| | When | The user sets the orientation to Landscape |
| | Then | The SW shall set the orientation setting to Landscape<br>The SW shall lock Live Mode (S10) to landscape<br>The SW shall dock the panic buttons to the right edge of S10 |
| Input Data | State | Orientation setting = Auto |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Orientation values = Landscape, Portrait, Auto |
| Output Data | State | Orientation setting = Landscape |
| | Audio | Any |
| | UI | Orientation control shows Landscape; S10 stays in landscape when the device is rotated; panic buttons on the right edge of S10 |
| | Data | Stored orientation = Landscape |
| Acceptance Criteria | | 1. The orientation setting shall be Landscape (1 of 3 values) and shall be kept after an app restart.<br>2. S10 shall stay in landscape for 100% of device rotations (0 changes to portrait).<br>3. The panic buttons shall be docked to the right edge of S10 (1 edge). |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho khóa hướng ngang của cửa sổ app |
| Source reference | | FR-SET-001: hướng ngang/dọc/tự động<br>§6: Panic buttons cố định cạnh phải (ngang) hoặc cạnh dưới (dọc) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS, IF-DISPLAY-OS |

⚠️ Not yet confirmed (Q4): Then/Output UI — thiết lập hướng chỉ áp cho Live Mode (S10); các màn hình khác theo hướng thiết bị; nguồn không nêu phạm vi của "hướng ngang/dọc/tự động" (ASSUMPTION A-F14-004, Q-spec-F14-03).

##### 3.2.2.1.2 Turn Mirror Mode On

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_MAIN_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The mirror mode is OFF |
| | When | The user turns the mirror mode on |
| | Then | The SW shall set the mirror mode to ON<br>The SW shall mirror the teleprompter text of S10 horizontally<br>The SW shall leave all other components of S10 unmirrored |
| Input Data | State | Mirror mode = OFF |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Teleprompter text of S10 not mirrored |
| Output Data | State | Mirror mode = ON |
| | Audio | Any |
| | UI | Mirror control shows ON; the teleprompter text of S10 is flipped left-to-right; banners, cards and panic buttons are not flipped |
| | Data | Stored mirror mode = ON |
| Acceptance Criteria | | 1. The mirror mode setting shall be ON and shall be kept after an app restart.<br>2. The teleprompter text of S10 shall be flipped on 1 axis (left-to-right).<br>3. The SW shall mirror 0 components of S10 other than the teleprompter text. |
| Verification | | Test |
| Dependency | | LD_Teleprompter_UC_001_SC_MAIN_001 (State) — teleprompter text displayed on the Live Mode screen |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — lật ngang một vùng chữ là phép biến đổi hiển thị chuẩn của Compose |
| Source reference | | FR-SET-001: lật gương (mirror) cho kính teleprompter |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q5): Then/Output UI — lật gương chỉ lật ngang vùng chữ teleprompter của S10, không lật banner, thẻ nhắc và panic buttons; nguồn chỉ nêu "lật gương (mirror) cho kính teleprompter" (ASSUMPTION A-F14-005, Q-spec-F14-04).

##### 3.2.2.1.3 Set the Live Brightness to 30%

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_MAIN_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The Live brightness is 50% |
| | When | The user sets the Live brightness to 30% |
| | Then | The SW shall set the Live brightness to 30%<br>The SW shall leave the device brightness of all other screens unchanged |
| Input Data | State | Live brightness = 50% |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Live brightness range = 10% to 100% in steps of 10% |
| Output Data | State | Live brightness = 30% |
| | Audio | Any |
| | UI | Live brightness control shows 30%; the brightness of S12 and of the other screens is unchanged |
| | Data | Stored Live brightness = 30% |
| Acceptance Criteria | | 1. The Live brightness setting shall be 30% (a multiple of 10% within 10%–100%) and shall be kept after an app restart.<br>2. The brightness of every screen other than Live Mode shall change by 0% when the Live brightness is set. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — độ sáng riêng đặt cho cửa sổ app chứ không đổi độ sáng hệ thống |
| Source reference | | FR-SET-001: độ sáng riêng trong Live<br>NFR-BAT-001: tiêu hao ≤20% pin/60 phút ở độ sáng 50% |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q6): Input Data/Then — khoảng 10%–100% bước 10% và giá trị mặc định 50% (khớp điều kiện đo của NFR-BAT-001) là giả định; nguồn chỉ nêu "độ sáng riêng trong Live" (ASSUMPTION A-F14-006, Q-spec-F14-05).

#### 3.2.2.2 Alternate Scenario
##### 3.2.2.2.1 Lock Live Mode to Portrait

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The orientation setting is Landscape |
| | When | The user sets the orientation to Portrait |
| | Then | The SW shall set the orientation setting to Portrait<br>The SW shall lock Live Mode (S10) to portrait<br>The SW shall dock the panic buttons to the bottom edge of S10 |
| Input Data | State | Orientation setting = Landscape |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Orientation values = Landscape, Portrait, Auto |
| Output Data | State | Orientation setting = Portrait |
| | Audio | Any |
| | UI | Orientation control shows Portrait; S10 stays in portrait when the device is rotated; panic buttons on the bottom edge of S10 |
| | Data | Stored orientation = Portrait |
| Acceptance Criteria | | 1. The orientation setting shall be Portrait (1 of 3 values) and shall be kept after an app restart.<br>2. S10 shall stay in portrait for 100% of device rotations (0 changes to landscape).<br>3. The panic buttons shall be docked to the bottom edge of S10 (1 edge). |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho khóa hướng dọc của cửa sổ app |
| Source reference | | FR-SET-001: hướng ngang/dọc/tự động<br>§6: Panic buttons cố định cạnh phải (ngang) hoặc cạnh dưới (dọc) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS, IF-DISPLAY-OS |

##### 3.2.2.2.2 Let Live Mode Follow the Device Rotation

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The orientation setting is Landscape |
| | When | The user sets the orientation to Auto |
| | Then | The SW shall set the orientation setting to Auto<br>The SW shall let Live Mode (S10) follow the device rotation<br>The SW shall dock the panic buttons to the edge that matches the current orientation of S10 |
| Input Data | State | Orientation setting = Landscape |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Orientation values = Landscape, Portrait, Auto |
| Output Data | State | Orientation setting = Auto |
| | Audio | Any |
| | UI | Orientation control shows Auto; S10 is in landscape or portrait as the device is held; panic buttons on the right edge in landscape and on the bottom edge in portrait |
| | Data | Stored orientation = Auto |
| Acceptance Criteria | | 1. The orientation setting shall be Auto (1 of 3 values) and shall be kept after an app restart.<br>2. S10 shall match the device orientation after 100% of device rotations.<br>3. The panic buttons shall be docked to the right edge in landscape and to the bottom edge in portrait (1 edge per orientation). |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho cửa sổ app theo hướng thiết bị |
| Source reference | | FR-SET-001: hướng ngang/dọc/tự động<br>§6: Panic buttons cố định cạnh phải (ngang) hoặc cạnh dưới (dọc) |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS, IF-DISPLAY-OS |

⚠️ Not yet confirmed (Q7): Then — "tự động" nghĩa là Live Mode theo hướng xoay thiết bị và tuân theo khóa xoay của hệ thống; nguồn không nêu (ASSUMPTION A-F14-007, Q-beh-F14-02).

##### 3.2.2.2.3 Turn Mirror Mode Off

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The mirror mode is ON |
| | When | The user turns the mirror mode off |
| | Then | The SW shall set the mirror mode to OFF<br>The SW shall render the teleprompter text of S10 unmirrored |
| Input Data | State | Mirror mode = ON |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), display settings |
| | Data | Teleprompter text of S10 mirrored |
| Output Data | State | Mirror mode = OFF |
| | Audio | Any |
| | UI | Mirror control shows OFF; the teleprompter text of S10 reads left-to-right as written |
| | Data | Stored mirror mode = OFF |
| Acceptance Criteria | | 1. The mirror mode setting shall be OFF and shall be kept after an app restart.<br>2. The teleprompter text of S10 shall be flipped on 0 axes. |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_002_SC_MAIN_002 |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trở về hiển thị không lật |
| Source reference | | FR-SET-001: lật gương (mirror) cho kính teleprompter |
| Interfaces | | IF-SETTINGS-STORE, IF-DISPLAY-SETTINGS |

##### 3.2.2.2.4 Apply the Live Brightness When the Session Enters LIVE

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in PRECHECK state <br>AND The Live brightness is 30% |
| | When | The system detects that the session state changes to LIVE |
| | Then | The SW shall apply the Live brightness of 30% to the app window<br>The SW shall keep the brightness setting of the device unchanged |
| Input Data | State | Session state = PRECHECK<br>Live brightness = 30% |
| | Audio | Any |
| | UI | Screen = S09 (Checklist trước khi live) |
| | Data | Window brightness before Live = the brightness the app window had in PRECHECK |
| Output Data | State | Session state = LIVE<br>Live brightness = applied |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) at a window brightness of 30% |
| | Data | Window brightness before Live kept for the restore |
| Acceptance Criteria | | 1. The window brightness of S10 shall be 30% from the moment the session state is LIVE.<br>2. The brightness setting of the device shall change by 0%. |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_002_SC_MAIN_003; LD_LivePrecheck_UC_002_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho đặt độ sáng riêng cho cửa sổ của app mà không đổi độ sáng hệ thống |
| Source reference | | FR-SET-001: độ sáng riêng trong Live<br>NFR-BAT-001: tiêu hao ≤20% pin/60 phút ở độ sáng 50% |
| Interfaces | | IF-DISPLAY-SESSION-STATE, IF-DISPLAY-OS |

⚠️ Not yet confirmed (Q1): Then/Output Data — độ sáng Live chỉ áp cho cửa sổ app khi vào LIVE và giữ độ sáng trước đó để trả lại khi phiên kết thúc (ASSUMPTION A-F14-001, Q-beh-F14-01).

##### 3.2.2.2.5 Restore the Brightness When the Session Ends

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_002_SC_ALTERNATE_005 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state <br>AND The Live brightness is applied |
| | When | The system detects that the session state changes to ENDED |
| | Then | The SW shall restore the window brightness that applied before the session entered Live Mode |
| Input Data | State | Session state = LIVE<br>Live brightness = applied |
| | Audio | ASR running and delivering text (ends with the session) |
| | UI | Screen = S10 (Live Mode) |
| | Data | Window brightness before Live kept |
| Output Data | State | Session state = ENDED<br>Live brightness = not applied |
| | Audio | Any |
| | UI | The window brightness equals the value it had before the session entered Live Mode |
| | Data | Window brightness before Live released |
| Acceptance Criteria | | 1. The window brightness after the session state changes to ENDED shall equal the window brightness it had in PRECHECK (difference of 0%). |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_002_SC_ALTERNATE_004; LD_LiveSessionEnd_UC_001_SC_MAIN_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — trả lại giá trị độ sáng đã giữ khi nhận sự kiện kết thúc |
| Source reference | | FR-SET-001: độ sáng riêng trong Live |
| Interfaces | | IF-DISPLAY-SESSION-STATE, IF-DISPLAY-OS |

⚠️ Not yet confirmed (Q1): Then/Acceptance Criteria 1 — việc trả độ sáng khi phiên kết thúc là giả định; nguồn không nêu (ASSUMPTION A-F14-001, Q-beh-F14-01).

#### 3.2.2.3 Edge Scenario
None. Các giá trị biên của thiết lập (cỡ chữ 24 và 64 sp) thuộc LD_DisplaySettings_UC_001; độ sáng Live và hướng không có ngưỡng biên được nguồn nêu.

#### 3.2.2.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — hướng, lật gương và độ sáng được chọn từ tập giá trị hữu hạn nên không có đầu vào sai; (2) trạng thái phiên — crash giữa Live được xử lý bằng dòng 9 và 10 của bảng 2.3 (áp lại độ sáng khi "Tiếp tục phiên"), việc khôi phục phiên thuộc LiveSessionLifecycle; (3) dịch vụ ngoài — không dùng mạng; (4) phần cứng — không dùng micro, loa, rung; độ sáng và hướng là việc của màn hình và nằm ở mục 5.1.

### 3.2.3 DisplaySettings – Apply Live Display Standards
ID: LD_DisplaySettings_UC_003<br>
Description: The SW shall render Live Mode in the Pure Black theme with the required colors, font, touch targets and no large white component, and shall limit every flashing visual effect of the app to 3 flashes per second or fewer.

#### 3.2.3.1 Main Scenario
##### 3.2.3.1.1 Render Live Mode in the Pure Black Theme

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_003_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The session is in LIVE state |
| | When | The system detects that Live Mode (S10) is displayed |
| | Then | The SW shall fill the background of S10 with `#000000`<br>The SW shall render the primary text of S10 in `#FFFFFF`<br>The SW shall render the lines already read in `#9CA3AF`<br>The SW shall use `#FBBF24` for accent text, `#FF6B6B` for danger text and `#60A5FA` for information text of S10<br>The SW shall use `#DC2626` only for borders, stripes and fills of S10 that contain no text<br>The SW shall render all text of S10 in a bold sans-serif font that shows all Vietnamese diacritics<br>The SW shall display no component of S10 with a `#FFFFFF` fill<br>The SW shall give every touch target of S10 a size of at least 64 dp |
| Input Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) being displayed |
| | Data | Color tokens of the table in section 1.3; font family with full Vietnamese diacritics (for example Be Vietnam Pro) |
| Output Data | State | Session state = LIVE |
| | Audio | Any |
| | UI | Background `#000000`; primary text `#FFFFFF`; lines already read `#9CA3AF`; accent text `#FBBF24`; danger text `#FF6B6B`; information text `#60A5FA`; danger borders, stripes and text-free fills `#DC2626`; all text in 1 bold sans-serif font family with Vietnamese diacritics; 0 components with a `#FFFFFF` fill; 0 texts on a `#DC2626` fill; every touch target at least 64 dp |
| | Data | Theme = Pure Black |
| Acceptance Criteria | | 1. The background of S10 shall be `#000000`.<br>2. The primary text shall be `#FFFFFF`, with a contrast ratio of 21.00:1 on `#000000` (at least 7:1).<br>3. The lines already read shall be `#9CA3AF`, with a contrast ratio of 8.27:1 on `#000000` (at least 7:1), and shall stay dimmer than the primary text (8.27:1 against 21.00:1).<br>4. The colors `#FBBF24` (12.58:1), `#FF6B6B` (7.57:1) and `#60A5FA` (8.26:1) shall each be used for exactly 1 text role (accent, danger, information), each at least 7:1; the color `#DC2626` (4.35:1) shall be used only for borders, stripes and fills that contain no text (non-text threshold of 3:1), and S10 shall render 0 texts on a `#DC2626` fill.<br>5. 100% of the text of S10 shall use 1 bold sans-serif font family that renders all Vietnamese diacritics.<br>6. S10 shall contain 0 components with a `#FFFFFF` fill.<br>7. Every touch target of S10 shall measure at least 64 dp. |
| Verification | | Test |
| Dependency | | LD_LivePrecheck_UC_002_SC_MAIN_001; LD_NFR_ACCESSIBILITY_001 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bộ màu, font và kích thước vùng chạm là thuộc tính giao diện của S10; tỷ lệ tương phản tính được từ mã màu |
| Source reference | | §6: Màu (Pure Black) — nền, chữ, nhấn, nguy hiểm, thông tin, dòng đã đọc (bảng màu của SRS nguồn đã được thay theo PROP-01/B0, xem Business Rule)<br>§6: Font sans-serif đậm (vd Be Vietnam Pro, đủ dấu tiếng Việt)<br>§6: Vùng chạm tối thiểu 64dp trong Live; không có thành phần màu trắng diện tích lớn<br>NFR-A11Y-001: tương phản ≥7:1 trong Live<br>S10: Live Mode<br>PROP-01/B0: bảng token Pure Black — dòng đã đọc `#9CA3AF`, chữ nguy hiểm `#FF6B6B`, `#DC2626` chỉ cho viền, vạch và nền không chữ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q8): Then/Acceptance Criteria 6 — "không có thành phần màu trắng diện tích lớn" không có ngưỡng trong nguồn; dùng điều kiện chặt hơn: 0 thành phần S10 có nền `#FFFFFF` (chữ trắng không tính) (ASSUMPTION A-F14-008, Q-spec-F14-06).

Đã chốt (PROP-01/B0): dòng đã đọc `#9CA3AF` (8,27:1) và chữ nguy hiểm `#FF6B6B` (7,57:1) đạt ≥7:1 trên `#000000`; `#DC2626` (4,35:1) chỉ còn cho viền, vạch và nền không chứa chữ nên chỉ cần đạt ngưỡng 3:1 của thành phần không phải chữ. Mâu thuẫn trước đây giữa NFR-A11Y-001 và màu §6 (Q-spec-01) đã được giải quyết; số Q9 bỏ trống, không đánh số lại.

Business Rule: Đổi nguồn (PROP-01/B0: bảng màu §6 của SRS nguồn bị thay bằng bảng token ở mục 1.3). Nguồn nêu dòng đã đọc `#6B7280` (4,34:1) và nguy hiểm `#DC2626` (4,35:1) trên `#000000`, thấp hơn ngưỡng ≥7:1 của NFR-A11Y-001. Chủ dự án chốt ngày 2026-12-14: dòng đã đọc dùng `#9CA3AF` (8,27:1); chữ nguy hiểm dùng `#FF6B6B` (7,57:1); `#DC2626` chỉ còn cho viền, vạch và nền không chứa chữ (ngưỡng 3:1 của thành phần không phải chữ); không bao giờ đặt chữ lên nền `#DC2626` trong Live; `#FFFFFF`, `#FBBF24` và `#60A5FA` giữ nguyên; `#6B7280` không còn là token. Màn S14 (Rehearsal) dùng cùng bảng token vì mô phỏng Live; màn S07 (Pre-Live) vẫn dùng `#DC2626` làm nền đánh dấu severity 3 (FR-PRE-002) với chữ ≥4,5:1.

#### 3.2.3.2 Alternate Scenario
##### 3.2.3.2.1 Limit Any Flashing Effect to 3 Flashes per Second

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_003_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app is in the foreground |
| | When | The system starts a flashing visual effect |
| | Then | The SW shall limit the flash rate of the effect to 3 flashes per second or fewer<br>The SW shall apply the same limit to the flashing effects of every screen of the app |
| Input Data | State | App state = foreground |
| | Audio | Any |
| | UI | Screen = any of S01–S14; a flashing effect requested by a feature (for example the red border of a severity 3 alert) |
| | Data | Requested flash rate = any |
| Output Data | State | App state = foreground |
| | Audio | Any |
| | UI | The effect flashes at no more than 3 flashes per second in every 1-second window |
| | Data | 0 flashing effects above 3 flashes per second on S01–S14 |
| Acceptance Criteria | | 1. The flash rate of the effect shall be 3 flashes per second or fewer, measured over any 1-second window.<br>2. The 14 screens S01–S14 shall show 0 flashing effects above 3 flashes per second. |
| Verification | | Test |
| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_NFR_ACCESSIBILITY_242 |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — tần số nhấp nháy do app điều khiển nên giới hạn được ở một nơi dùng chung và đo bằng ghi lại khung hình |
| Source reference | | NFR-A11Y-001: nhấp nháy ≤3 lần/giây<br>FR-LIVE-006: severity 3 — viền đỏ nhấp nháy 3 giây (≤3 lần/giây) |
| Interfaces | | IF-UI-ALERT, IF-DISPLAY-SETTINGS |

⚠️ Not yet confirmed (Q10): Then/Acceptance Criteria — "một lần nhấp nháy" là một chu kỳ sáng-tối; giới hạn đo trên mọi cửa sổ 1 giây và áp cho mọi hiệu ứng nhấp nháy ở mọi màn hình, không riêng viền đỏ của FR-LIVE-006 (ASSUMPTION A-F14-010, Q-spec-F14-07).

Business Rule: Đây là scenario mà LiveGuardian tham chiếu cho giới hạn ≤3 lần/giây của viền đỏ severity 3; thời lượng 3 giây, rung 200 ms và banner của cảnh báo thuộc LiveGuardian.

#### 3.2.3.3 Edge Scenario
##### 3.2.3.3.1 Keep a Flashing Effect at Exactly 3 Flashes per Second

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_003_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app is in the foreground |
| | When | The system starts a flashing effect at 3 flashes per second for 3 seconds |
| | Then | The SW shall render the flashing effect at 3 flashes per second without reducing the rate |
| Input Data | State | App state = foreground |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode); flashing effect requested at 3 flashes per second for 3 seconds |
| | Data | Requested flash rate = 3 flashes per second (the upper limit) |
| Output Data | State | App state = foreground |
| | Audio | Any |
| | UI | The effect flashes at 3 flashes per second for 3 seconds |
| | Data | 9 flashes rendered in 3 seconds |
| Acceptance Criteria | | 1. The rendered flash rate shall be exactly 3 flashes per second in every 1-second window of the effect (not reduced below the requested rate).<br>2. The SW shall render 9 flashes over the 3 seconds of the effect. |
| Verification | | Test |
| Dependency | | LD_DisplaySettings_UC_003_SC_ALTERNATE_001 |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — ngưỡng trên đúng 3 lần/giây được phép và kiểm bằng ghi lại khung hình |
| Source reference | | NFR-A11Y-001: nhấp nháy ≤3 lần/giây<br>FR-LIVE-006: viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây) |
| Interfaces | | IF-UI-ALERT, IF-DISPLAY-SETTINGS |

#### 3.2.3.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — giới hạn nhấp nháy là quy tắc hiển thị không có đầu vào người dùng có thể sai; (2) trạng thái phiên — quy tắc áp ở mọi trạng thái; (3) dịch vụ ngoài — không dùng mạng; (4) phần cứng — tần số làm tươi thấp của màn hình chỉ làm giảm số lần nháy hiển thị thực tế chứ không làm vượt giới hạn.

### 3.2.4 DisplaySettings – Show the S12 Sections in the Fixed Order
ID: LD_DisplaySettings_UC_005<br>
Description: The SW shall display the sections of S12 in the fixed top-to-bottom order "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng", showing only the sections that the installed release provides.

Business Rule: Thứ tự và tên mục lấy từ bảng chuỗi giao diện đã chốt của PROP-01; bảng ở mục 2.2 ghi chủ sở hữu và bản phát hành của từng mục. Mục "Tài khoản" do AccountPrivacy sở hữu: F14 chỉ xếp mục này ở đầu S12 và trích scenario của AccountPrivacy.

#### 3.2.4.1 Main Scenario
##### 3.2.4.1.1 Display the Sections of the MVP Release in the Fixed Order

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_005_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app is in the foreground <br>AND The account section of S12 is available |
| | When | The user opens S12 |
| | Then | The SW shall display the 4 sections "Tài khoản", "Giao diện", "Quyền riêng tư" and "Về ứng dụng" in this top-to-bottom order<br>The SW shall display the section "Tài khoản" first, with the content provided by the account function<br>The SW shall display no section of a later release ("Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi") and no empty placeholder for it |
| Input Data | State | App state = foreground<br>Account section = available |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) opened from the app navigation |
| | Data | Section order of the table in section 2.2; release = MVP |
| Output Data | State | Screen = S12 displayed |
| | Audio | Any |
| | UI | 4 section headings in the order "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng" |
| | Data | Displayed sections = rows 1, 2, 7 and 8 of the table in section 2.2 |
| Acceptance Criteria | | 1. S12 shall display exactly 4 section headings in the order "Tài khoản", "Giao diện", "Quyền riêng tư", "Về ứng dụng".<br>2. The heading "Tài khoản" shall be the 1st heading of S12 (position 1 of 4).<br>3. S12 shall display 0 headings of the 4 sections of later releases and 0 empty placeholders. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_007_SC_MAIN_001 (Activation) — The account section of S12 is available |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — thứ tự mục là cấu hình cố định của màn hình S12; nội dung mục "Tài khoản" do chức năng khác cung cấp |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-SET-002: Chế độ riêng tư, mặc định BẬT<br>PROP-01/A3: mục "Tài khoản" là mục đầu của S12 (chủ dự án duyệt 2026-12-14)<br>PROP-01/B1: thứ tự các mục của S12 theo bảng chuỗi giao diện đã chốt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SETTINGS-SECTIONS |

Đã chốt (PROP-01): thứ tự và tên 8 mục của S12 theo bảng chuỗi giao diện; mục chưa thuộc bản phát hành thì không hiển thị.

⚠️ Not yet confirmed (Q18): Then/Output UI — mục "Giao diện" chứa chủ đề và các cài đặt hiển thị của FR-SET-001; mục thuộc bản phát hành chưa có thì không hiển thị và không có chỗ giữ chỗ trống; thứ tự và tên theo bảng chuỗi giao diện của PROP-01 (ASSUMPTION A-F14-019, Q-spec-F14-13).

#### 3.2.4.2 Alternate Scenario
##### 3.2.4.2.1 Display the Eight Sections in the Fixed Order (Release P2)

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_005_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app is in the foreground <br>AND The sections of all releases are available in S12 |
| | When | The user opens S12 |
| | Then | The SW shall display the 8 sections "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư" and "Về ứng dụng" in this top-to-bottom order<br>The SW shall display the section "Tài khoản" first and the section "Về ứng dụng" last |
| Input Data | State | App state = foreground<br>Sections of all releases = available |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư) opened from the app navigation |
| | Data | Section order of the table in section 2.2; release = P2 (all 8 sections) |
| Output Data | State | Screen = S12 displayed |
| | Audio | Any |
| | UI | 8 section headings in the order of the table in section 2.2 |
| | Data | Displayed sections = rows 1 to 8 of the table in section 2.2 |
| Acceptance Criteria | | 1. S12 shall display exactly 8 section headings in the order "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng".<br>2. The heading "Tài khoản" shall be the 1st and the heading "Về ứng dụng" the 8th of 8 headings. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cấu hình thứ tự cố định; bản P2 chỉ thêm các mục có nội dung |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/A3: mục "Tài khoản" là mục đầu của S12 (chủ dự án duyệt 2026-12-14)<br>PROP-01/B1: thứ tự các mục của S12 theo bảng chuỗi giao diện đã chốt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SETTINGS-SECTIONS |

Business Rule: Phát hành P2 (PROP-01) — scenario này áp dụng khi đủ 8 mục; không thuộc MVP; không chặn việc phát hành MVP.

#### 3.2.4.3 Edge Scenario
None. Số mục hiển thị cố định theo bản phát hành (4 ở MVP, 8 ở P2) nên không có giá trị biên.

#### 3.2.4.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — thứ tự là cấu hình cố định, không có đầu vào người dùng; (2) trạng thái phiên — S12 không mở được từ Live (PROP-01/A3) nên thứ tự không phụ thuộc trạng thái phiên; (3) dịch vụ ngoài — không dùng mạng; (4) phần cứng — không dùng micro, loa, rung hay pin.

### 3.2.5 DisplaySettings – Choose the Teleprompter Text Color and Line Spacing
ID: LD_DisplaySettings_UC_004<br>
Description: The SW shall let the user choose the main text color of the teleprompter ("Trắng", "Vàng nhạt" or "Xanh lá nhạt") and the line spacing ("Gọn", "Vừa" or "Rộng") in the section "Giao diện" of S12, and shall apply them to Live Mode (S10) from its next display with the sentences already read staying dimmer than the main text.

Business Rule: Phát hành P2 (PROP-01/B3) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: F14 chỉ lưu và cấp lựa chọn; việc dựng chữ theo màu và giãn dòng đã chọn thuộc LiveTeleprompter, nơi trích LD_DisplaySettings_UC_004_SC_MAIN_001. Màu dòng đã đọc luôn là `#9CA3AF` (PROP-01/B0).

#### 3.2.5.1 Main Scenario
##### 3.2.5.1.1 Choose a Pale Yellow Main Text Color and a Wide Line Spacing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_004_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The teleprompter display settings are the defaults |
| | When | The user chooses the main text color "Vàng nhạt" and the line spacing "Rộng" in the section "Giao diện" |
| | Then | The SW shall set the main text color of the teleprompter to "Vàng nhạt" (`#FFF59D`)<br>The SW shall set the line spacing of the teleprompter to "Rộng" (1.6)<br>The SW shall keep the color of the sentences already read at `#9CA3AF`, dimmer than the chosen main text color<br>The SW shall apply both choices to Live Mode (S10) from the next time S10 is displayed and shall keep them after the app is restarted |
| Input Data | State | Main text color = "Trắng" (`#FFFFFF`)<br>Line spacing = "Vừa" (1.3) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" showing the main text colors "Trắng", "Vàng nhạt", "Xanh lá nhạt" and the line spacings "Gọn", "Vừa", "Rộng" |
| | Data | Main text colors on `#000000`: "Trắng" `#FFFFFF` (21.00:1), "Vàng nhạt" `#FFF59D` (18.80:1), "Xanh lá nhạt" `#A5D6A7` (12.78:1); line spacings: "Gọn" 1.0, "Vừa" 1.3, "Rộng" 1.6; color of the sentences already read `#9CA3AF` (8.27:1) |
| Output Data | State | Main text color = "Vàng nhạt" (`#FFF59D`)<br>Line spacing = "Rộng" (1.6) |
| | Audio | Any |
| | UI | Controls show "Vàng nhạt" and "Rộng"; Live Mode (S10) is not changed until it is displayed again |
| | Data | Stored main text color = `#FFF59D`; stored line spacing = 1.6 (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The main text color setting shall be "Vàng nhạt" (`#FFF59D`, 18.80:1 on `#000000`, at least 7:1) and the line spacing setting shall be "Rộng" (1.6), each kept after an app restart (1 restart).<br>2. The sentences already read shall keep the color `#9CA3AF` (8.27:1), which is dimmer than the chosen main text color (8.27:1 against 18.80:1).<br>3. The new settings shall apply from the next display of Live Mode (S10), with 0 changes to a session already in LIVE state.<br>4. The SW shall store both settings on the device only and shall send 0 network requests for them. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hai giá trị lưu cục bộ; màu chữ và hệ số giãn dòng là thuộc tính dựng chữ chuẩn của Android mà teleprompter đọc khi hiển thị |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-002: Teleprompter cuộn theo giọng nói<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B3: màu chữ chính (Trắng, Vàng nhạt, Xanh lá nhạt) và giãn dòng (Gọn, Vừa, Rộng) do người dùng chọn; dòng đã đọc vẫn mờ hơn chữ chính (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-DISPLAY-SETTINGS, IF-SETTINGS-STORE |

Đã chốt (PROP-01/B3): ba màu chữ "Trắng" `#FFFFFF` (21,00:1), "Vàng nhạt" `#FFF59D` (18,80:1), "Xanh lá nhạt" `#A5D6A7` (12,78:1) và ba mức giãn dòng "Gọn" 1,0, "Vừa" 1,3, "Rộng" 1,6; cả ba màu đạt ≥7:1 trên `#000000`; dòng đã đọc luôn `#9CA3AF`, mờ hơn chữ chính.

⚠️ Not yet confirmed (Q26): Then/Input Data — PROP-01/B3 chốt tên và hệ số của ba mức giãn dòng nhưng không nêu giãn dòng là gì và mặc định là gì. Giả định: giãn dòng là hệ số nhân của chiều cao dòng chữ (khớp với giả định giãn dòng của LiveTeleprompter); khi chưa chọn thì màu chữ là "Trắng" `#FFFFFF` và giãn dòng là "Vừa" (1,3); lựa chọn lưu theo thiết bị (không theo tài khoản) và áp ở lần hiển thị Live Mode kế tiếp, không đổi giữa phiên LIVE vì S12 không mở được từ Live (ASSUMPTION A-F14-028, Q-spec-F14-18).

#### 3.2.5.2 Alternate Scenario
##### 3.2.5.2.1 Choose a Pale Green Main Text Color and a Tight Line Spacing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_004_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The teleprompter display settings are the defaults |
| | When | The user chooses the main text color "Xanh lá nhạt" and the line spacing "Gọn" in the section "Giao diện" |
| | Then | The SW shall set the main text color of the teleprompter to "Xanh lá nhạt" (`#A5D6A7`)<br>The SW shall set the line spacing of the teleprompter to "Gọn" (1.0)<br>The SW shall keep the color of the sentences already read at `#9CA3AF`, dimmer than the chosen main text color<br>The SW shall apply both choices to Live Mode (S10) from the next time S10 is displayed and shall keep them after the app is restarted |
| Input Data | State | Main text color = "Trắng" (`#FFFFFF`)<br>Line spacing = "Vừa" (1.3) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" |
| | Data | Main text color "Xanh lá nhạt" `#A5D6A7` (12.78:1 on `#000000`); line spacing "Gọn" 1.0; color of the sentences already read `#9CA3AF` (8.27:1) |
| Output Data | State | Main text color = "Xanh lá nhạt" (`#A5D6A7`)<br>Line spacing = "Gọn" (1.0) |
| | Audio | Any |
| | UI | Controls show "Xanh lá nhạt" and "Gọn" |
| | Data | Stored main text color = `#A5D6A7`; stored line spacing = 1.0 (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The main text color setting shall be "Xanh lá nhạt" (`#A5D6A7`, 12.78:1 on `#000000`, at least 7:1) and the line spacing setting shall be "Gọn" (1.0), each kept after an app restart (1 restart).<br>2. The sentences already read shall keep the color `#9CA3AF` (8.27:1), which is dimmer than the chosen main text color (8.27:1 against 12.78:1).<br>3. The new settings shall apply from the next display of Live Mode (S10), with 0 changes to a session already in LIVE state. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cơ chế lưu và áp lựa chọn như scenario chính |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-002: Teleprompter cuộn theo giọng nói<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B3: màu chữ chính (Trắng, Vàng nhạt, Xanh lá nhạt) và giãn dòng (Gọn, Vừa, Rộng) do người dùng chọn; dòng đã đọc vẫn mờ hơn chữ chính (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-DISPLAY-SETTINGS, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q26): Then/Input Data — PROP-01/B3 chốt tên và hệ số của ba mức giãn dòng nhưng không nêu giãn dòng là gì và mặc định là gì. Giả định: giãn dòng là hệ số nhân của chiều cao dòng chữ (khớp với giả định giãn dòng của LiveTeleprompter); khi chưa chọn thì màu chữ là "Trắng" `#FFFFFF` và giãn dòng là "Vừa" (1,3); lựa chọn lưu theo thiết bị (không theo tài khoản) và áp ở lần hiển thị Live Mode kế tiếp, không đổi giữa phiên LIVE vì S12 không mở được từ Live (ASSUMPTION A-F14-028, Q-spec-F14-18).

#### 3.2.5.3 Edge Scenario
##### 3.2.5.3.1 Use the White Text Color and the Medium Line Spacing When Nothing Is Chosen

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_DisplaySettings_UC_004_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND No teleprompter display setting is stored |
| | When | The user opens the section "Giao diện" |
| | Then | The SW shall show "Trắng" as the selected main text color and "Vừa" as the selected line spacing<br>The SW shall provide the main text color `#FFFFFF` and the line spacing 1.3 as the defaults to Live Mode (S10)<br>The SW shall keep the color of the sentences already read at `#9CA3AF`, dimmer than the main text color<br>The SW shall write 0 display setting values when the section is opened |
| Input Data | State | Stored main text color = absent<br>Stored line spacing = absent |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" being opened |
| | Data | Default main text color "Trắng" `#FFFFFF` (21.00:1 on `#000000`); default line spacing "Vừa" 1.3 |
| Output Data | State | Main text color = "Trắng" (default, not yet stored)<br>Line spacing = "Vừa" (default, not yet stored) |
| | Audio | Any |
| | UI | S12 shows "Trắng" and "Vừa" selected; the next display of S10 shows the script in `#FFFFFF` with the line spacing 1.3 |
| | Data | 0 display setting values written when the defaults are used |
| Acceptance Criteria | | 1. The effective main text color shall be "Trắng" (`#FFFFFF`, 21.00:1) and the effective line spacing shall be "Vừa" (1.3) when 0 values are stored (2 of 2 settings).<br>2. S12 shall show exactly 1 selected main text color and exactly 1 selected line spacing.<br>3. The SW shall write 0 display setting values when it uses the defaults. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi chưa có giá trị lưu thì dùng giá trị mặc định cố định |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-002: Teleprompter cuộn theo giọng nói<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B3: màu chữ chính (Trắng, Vàng nhạt, Xanh lá nhạt) và giãn dòng (Gọn, Vừa, Rộng) do người dùng chọn; dòng đã đọc vẫn mờ hơn chữ chính (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-DISPLAY-SETTINGS, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q26): Then/Input Data — PROP-01/B3 chốt tên và hệ số của ba mức giãn dòng nhưng không nêu giãn dòng là gì và mặc định là gì. Giả định: giãn dòng là hệ số nhân của chiều cao dòng chữ (khớp với giả định giãn dòng của LiveTeleprompter); khi chưa chọn thì màu chữ là "Trắng" `#FFFFFF` và giãn dòng là "Vừa" (1,3); lựa chọn lưu theo thiết bị (không theo tài khoản) và áp ở lần hiển thị Live Mode kế tiếp, không đổi giữa phiên LIVE vì S12 không mở được từ Live (ASSUMPTION A-F14-028, Q-spec-F14-18).

#### 3.2.5.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — người dùng chỉ chọn một trong 3 màu và một trong 3 mức giãn dòng cố định nên không có đầu vào sai; (2) trạng thái phiên — S12 không mở được từ Live (PROP-01/A3) nên lựa chọn không đổi giữa phiên LIVE; (3) dịch vụ ngoài — thiết lập lưu cục bộ, không dùng mạng; (4) phần cứng — không dùng micro, loa, rung hay pin. Nguồn không nêu hành vi khi ghi thiết lập cục bộ thất bại nên không viết scenario cho trường hợp đó.

## 3.3 AppTheme
Description: Chủ đề giao diện của app (PROP-01/B1): người dùng chọn "Theo hệ thống" (mặc định), "Sáng" hoặc "Tối" ở S12; chủ đề áp ngay cho mọi màn hình trừ S10 (Live Mode) và S14 (Rehearsal), hai màn này luôn Pure Black theo bảng token ở mục 1.3. Thiết lập lưu cục bộ theo thiết bị, dùng được offline và như nhau ở chế độ khách và đã đăng nhập. Màu severity của FR-PRE-002 giữ nguyên ở mọi chủ đề. Bảng màu sáng và tối chi tiết là quyết định thiết kế của SWE.2; SRS chỉ đặt ngưỡng tương phản (LD_NFR_ACCESSIBILITY_243). Từ phát hành P2, LD_AppTheme_UC_002 thêm "Màu theo hình nền" (Android 12 trở lên) và 4 bảng màu có sẵn, chỉ ngoài Live, mọi bảng đạt chữ thường ≥4,5:1 (PROP-01/B2).

### 3.3.1 AppTheme – Choose the App Theme
ID: LD_AppTheme_UC_001<br>
Description: The SW shall let the user choose the app theme "Theo hệ thống", "Sáng" or "Tối" in S12, shall apply it at once to every screen except S10 and S14, and shall keep S10 and S14 in the Pure Black theme.

Business Rule: Chủ đề chỉ đổi màu giao diện ngoài Live. S10 (Live Mode) và S14 (Rehearsal, mô phỏng Live) luôn dùng bảng token Pure Black ở mục 1.3; màn S07 giữ nền đánh dấu severity của FR-PRE-002 (`#FBBF24` và `#DC2626`) ở mọi chủ đề.

#### 3.3.1.1 Main Scenario
##### 3.3.1.1.1 Choose the Light Theme

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The app theme is Follow system |
| | When | The user chooses the theme "Sáng" |
| | Then | The SW shall set the app theme to "Sáng"<br>The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the light palette at once, without restarting the app<br>The SW shall keep S10 and S14 in the Pure Black theme<br>The SW shall keep the theme "Sáng" after the app is restarted |
| Input Data | State | App theme = "Theo hệ thống" |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" |
| | Data | Theme values = "Theo hệ thống", "Sáng", "Tối"; the 12 themed screens = S01–S09 and S11–S13; the 2 Pure Black screens = S10 and S14 |
| Output Data | State | App theme = "Sáng" |
| | Audio | Any |
| | UI | Theme control shows "Sáng"; the 12 themed screens use the light palette; S10 and S14 keep the background `#000000` |
| | Data | Stored app theme = "Sáng" (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The app theme setting shall be "Sáng" (1 of 3 values) and shall be kept after an app restart (1 restart).<br>2. The 12 themed screens shall switch to the light palette within 1 second after the choice, with 0 app restarts.<br>3. S10 and S14 shall keep the background `#000000` (2 of 2 screens, 0 color changes).<br>4. The severity colors of FR-PRE-002 shall stay unchanged in the light palette: `#FBBF24` for severity 2 and `#DC2626` for severity 3 (2 of 2 colors, 0 changes).<br>5. The SW shall store the theme on the device only and shall send 0 network requests for it. |
| Verification | | Test |
| Dependency | | LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the light palette |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Jetpack Compose cho đổi bảng màu của giao diện ngay khi thiết lập đổi; chủ đề lưu trong kho thiết lập cục bộ và không cần mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-PRE-002: Severity 2: nền vàng `#FBBF24`; Severity 3: nền đỏ `#DC2626`<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-SETTINGS-STORE |

Đã chốt (PROP-01/B1): ba lựa chọn "Theo hệ thống" (mặc định), "Sáng", "Tối"; chủ đề áp ngay cho 12 màn hình S01–S09 và S11–S13; S10 và S14 luôn Pure Black; chủ đề lưu cục bộ; màu severity của FR-PRE-002 giữ nguyên ở mọi chủ đề.

⚠️ Not yet confirmed (Q15): Then/Acceptance Criteria 2 và 5 — "áp ngay" hiểu là trong ≤1 giây và không khởi động lại app; chủ đề lưu theo thiết bị (không theo tài khoản, như nhau ở chế độ khách và đã đăng nhập); bảng màu sáng và tối chi tiết là quyết định thiết kế của SWE.2, yêu cầu chỉ đặt ngưỡng tương phản của LD_NFR_ACCESSIBILITY_243 (ASSUMPTION A-F14-017, Q-beh-F14-03).

#### 3.3.1.2 Alternate Scenario
##### 3.3.1.2.1 Choose the Dark Theme

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The app theme is Light |
| | When | The user chooses the theme "Tối" |
| | Then | The SW shall set the app theme to "Tối"<br>The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the dark palette at once, without restarting the app<br>The SW shall keep S10 and S14 in the Pure Black theme<br>The SW shall keep the theme "Tối" after the app is restarted |
| Input Data | State | App theme = "Sáng" |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" |
| | Data | Theme values = "Theo hệ thống", "Sáng", "Tối" |
| Output Data | State | App theme = "Tối" |
| | Audio | Any |
| | UI | Theme control shows "Tối"; the 12 themed screens use the dark palette; S10 and S14 keep the background `#000000` |
| | Data | Stored app theme = "Tối" (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The app theme setting shall be "Tối" (1 of 3 values) and shall be kept after an app restart (1 restart).<br>2. The 12 themed screens shall switch to the dark palette within 1 second after the choice, with 0 app restarts.<br>3. S10 and S14 shall keep the background `#000000` (2 of 2 screens, 0 color changes).<br>4. The severity colors of FR-PRE-002 shall stay unchanged in the dark palette: `#FBBF24` for severity 2 and `#DC2626` for severity 3 (2 of 2 colors, 0 changes). |
| Verification | | Test |
| Dependency | | LD_AppTheme_UC_001_SC_MAIN_001 (State) — The app theme is Light; LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the dark palette |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cơ chế đổi bảng màu tại chỗ như khi chọn "Sáng" |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-PRE-002: Severity 2: nền vàng `#FBBF24`; Severity 3: nền đỏ `#DC2626`<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-SETTINGS-STORE |

##### 3.3.1.2.2 Follow the Dark Mode of the System

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app theme is Follow system <br>AND The system night mode is OFF <br>AND The app is in the foreground |
| | When | The system detects that the user turns the Android dark mode on |
| | Then | The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the dark palette at once, without restarting the app<br>The SW shall keep the stored theme "Theo hệ thống"<br>The SW shall keep S10 and S14 in the Pure Black theme |
| Input Data | State | App theme = "Theo hệ thống"<br>System night mode = OFF |
| | Audio | Any |
| | UI | One of the 12 themed screens displayed in the light palette |
| | Data | System night mode change event (OFF to ON) |
| Output Data | State | App theme = "Theo hệ thống" (unchanged)<br>System night mode = ON |
| | Audio | Any |
| | UI | The displayed screen uses the dark palette; S10 and S14 keep the background `#000000` |
| | Data | Stored app theme = "Theo hệ thống" (0 writes of another value) |
| Acceptance Criteria | | 1. The 12 themed screens shall use the dark palette within 1 second after the system night mode becomes ON, with 0 app restarts.<br>2. The stored theme shall remain "Theo hệ thống" (0 writes of another value).<br>3. S10 and S14 shall keep the background `#000000` (0 color changes).<br>4. When the user turns the system dark mode off again, the 12 themed screens shall use the light palette within 1 second (1 of 1 reverse switch). |
| Verification | | Test |
| Dependency | | LD_AppTheme_UC_001_SC_EDGE_001 (State) — The app theme is Follow system; LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the dark palette |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android báo thay đổi chế độ sáng/tối của hệ thống cho app đang chạy; bảng màu chọn lại từ cấu hình hiện hành |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-THEME-OS |

##### 3.3.1.2.3 Keep Live Mode and Rehearsal in Pure Black With the Light Theme

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app theme is Light <br>AND The app is in the foreground |
| | When | The system detects that Live Mode (S10) or the Rehearsal screen (S14) is displayed |
| | Then | The SW shall fill the background of S10 and of S14 with `#000000`<br>The SW shall render the text and the colored elements of S10 and of S14 with the tokens of the Pure Black theme and with no color of the light palette |
| Input Data | State | App theme = "Sáng" |
| | Audio | Any |
| | UI | Screen = S10 (Live Mode) or S14 (Rehearsal) being displayed |
| | Data | Pure Black tokens of the table in section 1.3 |
| Output Data | State | App theme = "Sáng" (unchanged) |
| | Audio | Any |
| | UI | S10 and S14 show the Pure Black theme: background `#000000` and 0 elements of the light palette |
| | Data | Stored app theme = "Sáng" (unchanged) |
| Acceptance Criteria | | 1. The background of S10 and of S14 shall be `#000000` (2 of 2 screens) while the app theme is "Sáng".<br>2. S10 and S14 shall contain 0 elements of the light palette.<br>3. The 12 themed screens shall keep the light palette (12 of 12 screens). |
| Verification | | Test |
| Dependency | | LD_AppTheme_UC_001_SC_MAIN_001 (State) — The app theme is Light |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hai màn hình dùng bảng token cố định của mục 1.3, tách khỏi chủ đề của các màn hình khác |
| Source reference | | S10: Live Mode<br>S14: Rehearsal<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-DISPLAY-SETTINGS |

#### 3.3.1.3 Edge Scenario
##### 3.3.1.3.1 Use the Follow System Theme When No Theme Is Stored

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | No app theme is stored <br>AND The system night mode is ON |
| | When | The user launches the app |
| | Then | The SW shall apply the theme "Theo hệ thống" as the default<br>The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the dark palette because the system night mode is ON<br>The SW shall show "Theo hệ thống" as the selected theme in S12 |
| Input Data | State | Stored app theme = absent<br>System night mode = ON |
| | Audio | Any |
| | UI | App launch; the first themed screen is displayed |
| | Data | Default theme = "Theo hệ thống" |
| Output Data | State | App theme = "Theo hệ thống" (default, not yet stored) |
| | Audio | Any |
| | UI | The first screen uses the dark palette; S12 shows "Theo hệ thống" selected |
| | Data | 0 theme values written at launch |
| Acceptance Criteria | | 1. The effective theme shall be "Theo hệ thống" (1 of 3 values) when 0 theme values are stored.<br>2. The 12 themed screens shall use the dark palette when the system night mode is ON and the light palette when it is OFF (2 of 2 cases).<br>3. S12 shall show exactly 1 selected theme option, "Theo hệ thống". |
| Verification | | Test |
| Dependency | | None |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi chưa có giá trị lưu thì dùng mặc định và đọc chế độ sáng/tối hiện hành của hệ thống |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-THEME-OS, IF-SETTINGS-STORE |

##### 3.3.1.3.2 Keep a LIVE Session Running When the System Night Mode Changes

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_001_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app theme is Follow system <br>AND The session is in LIVE state |
| | When | The system detects that the user changes the Android dark mode |
| | Then | The SW shall keep the session in LIVE state with ASR running and Live Mode (S10) displayed<br>The SW shall keep the teleprompter position of S10 unchanged<br>The SW shall keep S10 in the Pure Black theme<br>The SW shall apply the new palette to the themed screens the next time one of them is displayed |
| Input Data | State | Session state = LIVE<br>App theme = "Theo hệ thống" |
| | Audio | ASR running and delivering partial/final text |
| | UI | Screen = S10 (Live Mode); the user switches the dark mode of Android from the system panel |
| | Data | System night mode change event during LIVE |
| Output Data | State | Session state = LIVE (unchanged)<br>App theme = "Theo hệ thống" |
| | Audio | ASR still running (0 restarts) |
| | UI | S10 unchanged: same teleprompter position and background `#000000` |
| | Data | 0 session state changes caused by the night mode change |
| Acceptance Criteria | | 1. The session state shall remain LIVE (0 state changes) when the system night mode changes.<br>2. The ASR shall keep running with 0 restarts caused by the change.<br>3. The teleprompter position of S10 shall be unchanged (difference of 0 sentences).<br>4. S10 shall keep the background `#000000` (0 color changes). |
| Verification | | Test |
| Dependency | | LD_AppTheme_UC_001_SC_ALTERNATE_002 (State) — The app theme is Follow system; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho app tự xử lý thay đổi sáng/tối của hệ thống mà không tạo lại màn hình Live; cần kiểm trên máy thật khi đổi sáng/tối lúc đang LIVE |
| Source reference | | S10: Live Mode<br>FR-LIVE-002: Teleprompter cuộn theo giọng nói<br>PROP-01/B1: chủ đề "Theo hệ thống"/"Sáng"/"Tối" cho mọi màn trừ S10 và S14 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-THEME-OS, IF-DISPLAY-SESSION-STATE |

⚠️ Not yet confirmed (Q17): Then/Acceptance Criteria 1–3 — nguồn không nêu việc đổi sáng/tối của hệ thống khi đang LIVE; giả định phiên LIVE không bị gián đoạn và bảng màu mới chỉ áp ở lần hiển thị kế tiếp của các màn theo chủ đề (ASSUMPTION A-F14-018, Q-beh-F14-04).

#### 3.3.1.4 Exception Scenario
None. Đã rà lần lượt: (1) SW — người dùng chỉ chọn một trong 3 giá trị cố định nên không có đầu vào sai; (2) trạng thái phiên — đổi sáng/tối của hệ thống khi đang LIVE được xử lý ở LD_AppTheme_UC_001_SC_EDGE_002, còn S12 chỉ dùng ngoài Live; (3) dịch vụ ngoài — chủ đề lưu cục bộ, không dùng mạng; (4) phần cứng — không dùng micro, loa, rung hay pin. Nguồn không nêu hành vi khi ghi thiết lập cục bộ thất bại nên không viết scenario cho trường hợp đó.

### 3.3.2 AppTheme – Choose a Color Palette
ID: LD_AppTheme_UC_002<br>
Description: The SW shall let the user choose "Màu theo hình nền" (on Android 12 or newer) or one of 4 preset color palettes in the section "Giao diện" of S12 for the 12 themed screens, shall use the default palette when a palette has a text and background pair below 4.5:1, and shall keep S10 and S14 in the Pure Black theme.

Business Rule: Phát hành P2 (PROP-01/B2) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Bảng màu chỉ đổi giao diện ngoài Live (12 màn S01–S09 và S11–S13); S10 và S14 luôn Pure Black và màu severity của FR-PRE-002 giữ nguyên ở mọi bảng màu. Mọi bảng màu phải đạt chữ thường ≥4,5:1 (LD_NFR_ACCESSIBILITY_243).

#### 3.3.2.1 Main Scenario
##### 3.3.2.1.1 Choose a Preset Color Palette

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The default color palette is applied |
| | When | The user chooses the color palette "Xanh dương" in the section "Giao diện" |
| | Then | The SW shall set the color palette to "Xanh dương"<br>The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the palette "Xanh dương" of the current light or dark theme at once, without restarting the app<br>The SW shall keep S10 and S14 in the Pure Black theme<br>The SW shall keep the palette "Xanh dương" after the app is restarted |
| Input Data | State | Color palette = "Mặc định"<br>App theme = unchanged (any of the 3 theme values) |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" showing the palette choices "Mặc định", "Xanh dương", "Xanh lá", "Cam" and "Tím" (and "Màu theo hình nền" on Android 12 or newer) |
| | Data | Palette values = the default palette "Mặc định" and the 4 preset palettes "Xanh dương", "Xanh lá", "Cam", "Tím" (plus "Màu theo hình nền" on Android 12 or newer); the 12 themed screens = S01–S09 and S11–S13; the 2 Pure Black screens = S10 and S14 |
| Output Data | State | Color palette = "Xanh dương" |
| | Audio | Any |
| | UI | Palette control shows "Xanh dương"; the 12 themed screens use the palette; S10 and S14 keep the background `#000000` |
| | Data | Stored color palette = "Xanh dương" (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The color palette setting shall be "Xanh dương" (1 of the 5 fixed palettes) and shall be kept after an app restart (1 restart).<br>2. The 12 themed screens shall switch to the palette within 1 second after the choice, with 0 app restarts.<br>3. Each pair of a text color and its background color of the palette shall have a contrast ratio of at least 4.5:1 in the light theme and in the dark theme (100% of the pairs).<br>4. S10 and S14 shall keep the background `#000000` and the Pure Black tokens (2 of 2 screens, 0 color changes).<br>5. The severity colors of FR-PRE-002 shall stay unchanged in the palette: `#FBBF24` for severity 2 and `#DC2626` for severity 3 (2 of 2 colors, 0 changes).<br>6. The SW shall store the palette on the device only and shall send 0 network requests for it. |
| Verification | | Test |
| Dependency | | LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the chosen palette |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — bảng màu có sẵn là cấu hình màu cố định của giao diện, đổi ngay như khi đổi chủ đề; lưu trong kho thiết lập cục bộ và không cần mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-PRE-002: Severity 2: nền vàng `#FBBF24`; Severity 3: nền đỏ `#DC2626`<br>PROP-01/B2: "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-SETTINGS-STORE |

Đã chốt (PROP-01/B2): lựa chọn "Màu theo hình nền" (chỉ từ Android 12; máy cũ hơn thì ẩn) và 4 bảng màu có sẵn; chỉ ngoài Live; bảng nào có chữ và nền dưới 4,5:1 thì tự về bảng mặc định.

⚠️ Not yet confirmed (Q23): Then/Input Data — PROP-01/B2 chốt "Màu theo hình nền" (Android 12 trở lên, máy cũ hơn thì ẩn) và 4 bảng màu có sẵn nhưng không nêu tên. Giả định: bảng "Mặc định" là bảng màu của bản MVP và 4 bảng "Xanh dương", "Xanh lá", "Cam", "Tím" là lựa chọn thêm; tên do F14 đặt, mã màu do SWE.2 chọn sao cho đạt 4,5:1; bảng màu lưu theo thiết bị (không theo tài khoản, như chủ đề) (ASSUMPTION A-F14-025, Q-spec-F14-17).

#### 3.3.2.2 Alternate Scenario
##### 3.3.2.2.1 Choose the Colors of the Wallpaper on Android 12 or Newer

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_002_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The device runs Android 12 or newer |
| | When | The user chooses the color palette "Màu theo hình nền" in the section "Giao diện" |
| | Then | The SW shall derive the color palette of the 12 themed screens from the colors of the wallpaper of the device, in the current light or dark theme<br>The SW shall render the 12 themed screens (S01–S09 and S11–S13) with the derived palette at once, without restarting the app<br>The SW shall keep S10 and S14 in the Pure Black theme<br>The SW shall keep the choice "Màu theo hình nền" after the app is restarted |
| Input Data | State | Color palette = any palette other than "Màu theo hình nền"<br>Android version = 12 or newer |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" showing the choice "Màu theo hình nền" among the palette choices |
| | Data | Wallpaper colors supplied by the system (Android 12 or newer); palette value "Màu theo hình nền" |
| Output Data | State | Color palette = "Màu theo hình nền" |
| | Audio | Any |
| | UI | Palette control shows "Màu theo hình nền"; the 12 themed screens use colors derived from the wallpaper; S10 and S14 keep the background `#000000` |
| | Data | Stored color palette = "Màu theo hình nền" (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The color palette setting shall be "Màu theo hình nền" (1 of 6 values) and shall be kept after an app restart (1 restart).<br>2. The 12 themed screens shall use colors derived from the wallpaper within 1 second after the choice, with 0 app restarts.<br>3. Each pair of a text color and its background color of the derived palette shall have a contrast ratio of at least 4.5:1 (100% of the pairs); a derived palette below this ratio shall be replaced by the default palette.<br>4. S10 and S14 shall keep the background `#000000` (2 of 2 screens, 0 color changes).<br>5. The severity colors of FR-PRE-002 shall stay unchanged in the palette: `#FBBF24` for severity 2 and `#DC2626` for severity 3 (2 of 2 colors, 0 changes). |
| Verification | | Test |
| Dependency | | LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the chosen palette |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — từ Android 12 hệ điều hành cấp bảng màu động lấy từ hình nền cho app; máy cũ hơn không có tính năng này |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-PRE-002: Severity 2: nền vàng `#FBBF24`; Severity 3: nền đỏ `#DC2626`<br>PROP-01/B2: "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-DYNAMIC-COLOR, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q23): Then/Input Data — PROP-01/B2 chốt "Màu theo hình nền" (Android 12 trở lên, máy cũ hơn thì ẩn) và 4 bảng màu có sẵn nhưng không nêu tên. Giả định: bảng "Mặc định" là bảng màu của bản MVP và 4 bảng "Xanh dương", "Xanh lá", "Cam", "Tím" là lựa chọn thêm; tên do F14 đặt, mã màu do SWE.2 chọn sao cho đạt 4,5:1; bảng màu lưu theo thiết bị (không theo tài khoản, như chủ đề) (ASSUMPTION A-F14-025, Q-spec-F14-17).

#### 3.3.2.3 Edge Scenario
##### 3.3.2.3.1 Hide the Wallpaper Colors Choice Below Android 12

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_002_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The device runs an Android version older than 12 |
| | When | The user opens the section "Giao diện" |
| | Then | The SW shall display the 5 palette choices "Mặc định", "Xanh dương", "Xanh lá", "Cam" and "Tím"<br>The SW shall not display the choice "Màu theo hình nền" and shall not display a disabled placeholder for it |
| Input Data | State | Android version = older than 12 |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" being opened |
| | Data | Palette choices of the section = 5 fixed palettes; "Màu theo hình nền" available only on Android 12 or newer |
| Output Data | State | Section "Giao diện" displayed with 5 palette choices |
| | Audio | Any |
| | UI | 5 palette choices; 0 choices "Màu theo hình nền"; 0 disabled placeholders |
| | Data | 0 palette values written when the section is opened |
| Acceptance Criteria | | 1. S12 shall display exactly 5 palette choices on a device older than Android 12 (5 of 5 choices).<br>2. S12 shall display 0 choices "Màu theo hình nền" and 0 disabled placeholders for it.<br>3. The 4 preset palettes and the default palette shall stay selectable (5 of 5 palettes). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — app đọc phiên bản Android của máy và chỉ hiện lựa chọn từ Android 12 trở lên |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B2: "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-DYNAMIC-COLOR |

⚠️ Not yet confirmed (Q23): Then/Input Data — PROP-01/B2 chốt "Màu theo hình nền" (Android 12 trở lên, máy cũ hơn thì ẩn) và 4 bảng màu có sẵn nhưng không nêu tên. Giả định: bảng "Mặc định" là bảng màu của bản MVP và 4 bảng "Xanh dương", "Xanh lá", "Cam", "Tím" là lựa chọn thêm; tên do F14 đặt, mã màu do SWE.2 chọn sao cho đạt 4,5:1; bảng màu lưu theo thiết bị (không theo tài khoản, như chủ đề) (ASSUMPTION A-F14-025, Q-spec-F14-17).

##### 3.3.2.3.2 Keep a LIVE Session Running When the Wallpaper Colors Change

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_002_SC_EDGE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The wallpaper colors palette is applied <br>AND The session is in LIVE state |
| | When | The system detects that the user changes the wallpaper of the device |
| | Then | The SW shall keep the session in LIVE state with ASR running and Live Mode (S10) displayed<br>The SW shall keep the teleprompter position of S10 unchanged<br>The SW shall keep S10 in the Pure Black theme<br>The SW shall apply the new colors to the themed screens the next time one of them is displayed |
| Input Data | State | Session state = LIVE<br>Color palette = "Màu theo hình nền" |
| | Audio | ASR running and delivering partial/final text |
| | UI | Screen = S10 (Live Mode); the user changes the wallpaper from the system |
| | Data | Wallpaper colors change event during LIVE |
| Output Data | State | Session state = LIVE (unchanged)<br>Color palette = "Màu theo hình nền" |
| | Audio | ASR still running (0 restarts) |
| | UI | S10 unchanged: same teleprompter position and background `#000000` |
| | Data | 0 session state changes caused by the wallpaper change |
| Acceptance Criteria | | 1. The session state shall remain LIVE (0 state changes) when the wallpaper colors change.<br>2. The ASR shall keep running with 0 restarts caused by the change.<br>3. The teleprompter position of S10 shall be unchanged (difference of 0 sentences).<br>4. S10 shall keep the background `#000000` (0 color changes); the new colors shall apply the next time a themed screen is displayed (1 of 1 next display). |
| Verification | | Test |
| Dependency | | LD_AppTheme_UC_002_SC_ALTERNATE_001 (State) — The wallpaper colors palette is applied; LD_LivePrecheck_UC_002_SC_MAIN_001 (State) — The session is in LIVE state |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — app tự xử lý thay đổi màu hệ thống mà không tạo lại màn hình Live; cần kiểm trên máy thật khi đổi hình nền lúc đang LIVE |
| Source reference | | S10: Live Mode<br>FR-LIVE-002: Teleprompter cuộn theo giọng nói<br>PROP-01/B2: "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-DYNAMIC-COLOR, IF-DISPLAY-SESSION-STATE |

⚠️ Not yet confirmed (Q25): Then/Acceptance Criteria 1–4 — nguồn không nêu việc đổi hình nền khi đang LIVE; giả định giống LD_AppTheme_UC_001_SC_EDGE_002: phiên LIVE không bị gián đoạn và màu mới chỉ áp ở lần hiển thị kế tiếp của các màn theo chủ đề (ASSUMPTION A-F14-027, Q-beh-F14-07).

#### 3.3.2.4 Exception Scenario
##### 3.3.2.4.1 Use the Default Palette When a Palette Has a Pair Below 4.5:1

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppTheme_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The device runs Android 12 or newer <br>AND A palette has a text color pair below 4.5:1 |
| | When | The user chooses the color palette "Màu theo hình nền" in the section "Giao diện" |
| | Then | The SW shall calculate the contrast ratio of each pair of a text color and its background color of the derived palette before it applies the palette<br>The SW shall apply the default palette "Mặc định" instead of the derived palette because at least 1 pair is below 4.5:1<br>The SW shall set the color palette to "Mặc định" and shall display the message "Bảng màu này không đủ độ tương phản nên app dùng bảng màu mặc định."<br>The SW shall keep S10 and S14 in the Pure Black theme |
| Input Data | State | Color palette = any palette other than "Màu theo hình nền"<br>Derived palette = 1 pair of a text color and its background color below 4.5:1 |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Giao diện" |
| | Data | Wallpaper colors with 1 pair below 4.5:1 (for example 3.9:1) |
| Output Data | State | Color palette = "Mặc định" |
| | Audio | Any |
| | UI | Message "Bảng màu này không đủ độ tương phản nên app dùng bảng màu mặc định." displayed; the 12 themed screens use the default palette; S10 and S14 keep the background `#000000` |
| | Data | Stored color palette = "Mặc định" (0 server records) |
| Acceptance Criteria | | 1. The SW shall apply the default palette when at least 1 pair of the derived palette has a contrast ratio below 4.5:1 (1 of 1 revert).<br>2. The stored color palette shall be "Mặc định" after the revert (1 of 5 fixed palettes) and the message shall be displayed 1 time.<br>3. The default palette shall keep 100% of its text and background pairs at a contrast ratio of at least 4.5:1.<br>4. The same rule shall apply to each of the 4 preset palettes (4 of 4 palettes): a preset palette with a pair below 4.5:1 shall be replaced by the default palette. |
| Verification | | Test |
| Dependency | | LD_NFR_ACCESSIBILITY_243 (NFR-Usability) — the text of every themed screen keeps a contrast ratio of at least 4.5:1 in the chosen palette |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — tỷ lệ tương phản tính bằng công thức độ chói tương đối WCAG từ hai mã màu nên app kiểm được trước khi áp bảng màu |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>PROP-01/B2: "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn, chỉ ngoài Live, chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-THEME, IF-DYNAMIC-COLOR, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q24): Then/Acceptance Criteria 1–2 — PROP-01/B2 nêu bảng nào có chữ và nền dưới 4,5:1 thì tự về bảng mặc định. Giả định: app tính tỷ lệ tương phản (công thức độ chói tương đối WCAG) của bảng màu lấy theo hình nền trước khi áp; nếu có cặp dưới 4,5:1 thì áp bảng "Mặc định", lưu "Mặc định" làm lựa chọn và hiện thông báo "Bảng màu này không đủ độ tương phản nên app dùng bảng màu mặc định." (ASSUMPTION A-F14-026, Q-beh-F14-06).

## 3.4 AboutSupport
Description: Mục "Về ứng dụng" của S12 và kênh hỗ trợ (PROP-01/B7): hiển thị phiên bản app, mở chính sách riêng tư và điều khoản sử dụng bằng trình duyệt, xem giấy phép mã nguồn mở ngoại tuyến, xem lại hướng dẫn nhanh và gửi phản hồi qua email soạn sẵn. Ba tham số cấu hình `PRIVACY_POLICY_URL`, `TERMS_URL`, `FEEDBACK_EMAIL` do chủ dự án cung cấp giá trị trước khi phát hành (không chặn việc); SRS chỉ ghi tên tham số. Nội dung pháp lý của các trang là của chủ dự án (PD-05).

### 3.4.1 AboutSupport – View App Information and Legal Documents
ID: LD_AboutSupport_UC_001<br>
Description: The SW shall display the section "Về ứng dụng" of S12 with the app version and the entries "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh" and "Gửi phản hồi", and shall open the privacy policy and the terms in the system browser, the licence list inside the app without a network, and the quick guide as a replay of S01.

Business Rule: Nội dung trang chính sách riêng tư và trang điều khoản là trang web do chủ dự án cung cấp; SRS không viết nội dung pháp lý và không khẳng định việc rà soát hay tuân thủ pháp luật (PD-05). Ba tham số cấu hình `PRIVACY_POLICY_URL`, `TERMS_URL`, `FEEDBACK_EMAIL` do chủ dự án cung cấp giá trị trước khi phát hành.

#### 3.4.1.1 Main Scenario
##### 3.4.1.1.1 Display the About Section With the Version and the Five Entries

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed |
| | When | The user opens the section "Về ứng dụng" |
| | Then | The SW shall display the app version in the section "Về ứng dụng"<br>The SW shall display the 5 entries "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh" and "Gửi phản hồi" in this order<br>The SW shall send 0 network requests while it displays the section |
| Input Data | State | App state = foreground |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Về ứng dụng" |
| | Data | App version = the version name of the installed app |
| Output Data | State | Screen = S12 with the section "Về ứng dụng" displayed |
| | Audio | Any |
| | UI | Line "Phiên bản" followed by the version name; the 5 entries in the order of the Then |
| | Data | 0 network requests sent |
| Acceptance Criteria | | 1. The section shall display 1 app version value equal to the version name of the installed app (1 of 1).<br>2. The section shall display exactly 5 entries in the order "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh", "Gửi phản hồi".<br>3. The SW shall send 0 network requests when the section is displayed. |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — phiên bản app đọc được từ gói cài đặt và 5 mục là phần tử giao diện cố định; không cần mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B7: mục "Về ứng dụng" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SETTINGS-SECTIONS, IF-APP-INFO |

Đã chốt (PROP-01/B7): mục "Về ứng dụng" gồm phiên bản và 5 mục "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh", "Gửi phản hồi" theo thứ tự của bảng chuỗi giao diện.

#### 3.4.1.2 Alternate Scenario
##### 3.4.1.2.1 Open the Privacy Policy in the System Browser

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND The device has a network connection |
| | When | The user chooses "Chính sách riêng tư" |
| | Then | The SW shall ask the system browser to open the page at `PRIVACY_POLICY_URL`<br>The SW shall load no web content inside the app<br>The SW shall display the section "Về ứng dụng" again when the user returns from the browser |
| Input Data | State | Network = connected |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | `PRIVACY_POLICY_URL` = the address supplied by the project owner (the value is not written in this SRS) |
| Output Data | State | System browser = opened on the privacy policy page |
| | Audio | Any |
| | UI | The page is shown by the browser; the app shows no web view |
| | Data | 1 open request sent to the browser with the address of `PRIVACY_POLICY_URL` |
| Acceptance Criteria | | 1. The SW shall request the system browser to open exactly 1 address, the value of `PRIVACY_POLICY_URL` (1 of 1).<br>2. The app shall load 0 web pages inside its own screens (0 web views).<br>3. S12 shall show the section "Về ứng dụng" after the user returns from the browser (1 of 1 return). |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho app nhờ trình duyệt của máy mở một địa chỉ web; việc tải trang do trình duyệt đảm nhiệm |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-PRIV-001: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu<br>PROP-01/B7: mục "Về ứng dụng" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-BROWSER, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q19): Then/Input Data — địa chỉ trang là tham số cấu hình do chủ dự án cung cấp trước khi phát hành (SRS chỉ ghi tên tham số, không ghi giá trị; không chặn việc); trang mở bằng trình duyệt của máy, app không hiển thị nội dung web; nhãn "Phiên bản" và thông báo "Không có kết nối mạng. Hãy thử lại sau." do F14 đặt; việc kiểm tra mạng làm trước khi nhờ trình duyệt mở trang (ASSUMPTION A-F14-020, Q-spec-F14-14).

##### 3.4.1.2.2 Open the Terms of Use in the System Browser

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND The device has a network connection |
| | When | The user chooses "Điều khoản sử dụng" |
| | Then | The SW shall ask the system browser to open the page at `TERMS_URL`<br>The SW shall load no web content inside the app<br>The SW shall display the section "Về ứng dụng" again when the user returns from the browser |
| Input Data | State | Network = connected |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | `TERMS_URL` = the address supplied by the project owner (the value is not written in this SRS) |
| Output Data | State | System browser = opened on the terms of use page |
| | Audio | Any |
| | UI | The page is shown by the browser; the app shows no web view |
| | Data | 1 open request sent to the browser with the address of `TERMS_URL` |
| Acceptance Criteria | | 1. The SW shall request the system browser to open exactly 1 address, the value of `TERMS_URL` (1 of 1).<br>2. The app shall load 0 web pages inside its own screens (0 web views).<br>3. S12 shall show the section "Về ứng dụng" after the user returns from the browser (1 of 1 return). |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — cùng cơ chế nhờ trình duyệt mở địa chỉ web như chính sách riêng tư |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-ACC-003: Màn hình đồng ý riêng, không gộp với điều khoản chung<br>PROP-01/B7: mục "Về ứng dụng" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-BROWSER, IF-NETWORK-STATE |

⚠️ Not yet confirmed (Q19): Then/Input Data — địa chỉ trang là tham số cấu hình do chủ dự án cung cấp trước khi phát hành (SRS chỉ ghi tên tham số, không ghi giá trị; không chặn việc); trang mở bằng trình duyệt của máy, app không hiển thị nội dung web; nhãn "Phiên bản" và thông báo "Không có kết nối mạng. Hãy thử lại sau." do F14 đặt; việc kiểm tra mạng làm trước khi nhờ trình duyệt mở trang (ASSUMPTION A-F14-020, Q-spec-F14-14).

##### 3.4.1.2.3 Show the Open-Source Licences Without a Network

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND The device has no network connection |
| | When | The user chooses "Giấy phép mã nguồn mở" |
| | Then | The SW shall display the list of the open-source components bundled in the app, each with its licence name, from content packaged in the app<br>The SW shall send 0 network requests |
| Input Data | State | Network = not connected |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | Licence list packaged in the app: 1 entry per bundled open-source component |
| Output Data | State | Licence list displayed |
| | Audio | Any |
| | UI | List of entries, each with a component name and a licence name |
| | Data | 0 network requests sent |
| Acceptance Criteria | | 1. The list shall hold 1 entry (component name and licence name) for 100% of the open-source components bundled in the app.<br>2. The list shall be displayed with 0 network requests while the device has no connection. |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | Medium |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — danh sách được lập khi build và đóng gói trong app nên xem được khi không có mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B7: mục "Về ứng dụng" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-SETTINGS-SECTIONS |

⚠️ Not yet confirmed (Q20): Then/Acceptance Criteria 1 — nội dung danh sách (tên thành phần và tên giấy phép) và cách tạo khi build là quyết định thiết kế; nguồn không nêu (ASSUMPTION A-F14-021, Q-spec-F14-15).

##### 3.4.1.2.4 Replay the Quick Guide Without Choosing the Industry

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_ALTERNATE_004 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND The onboarding is completed |
| | When | The user chooses "Xem lại hướng dẫn nhanh" |
| | Then | The SW shall display the 3 explanation steps of S01 in order<br>The SW shall not ask the user to choose an industry again<br>The SW shall leave the stored industries, the onboarding-completed marker and the account state unchanged<br>The SW shall return to the section "Về ứng dụng" when the user leaves the replay |
| Input Data | State | Onboarding-completed marker = present<br>Account state = guest mode or signed in |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | Stored default industries (not changed by the replay) |
| Output Data | State | Onboarding-completed marker = present (unchanged) |
| | Audio | Any |
| | UI | S01 steps 1, 2 and 3 displayed in order; no industry selection step |
| | Data | 0 changes to the stored industries, the onboarding-completed marker and the account state |
| Acceptance Criteria | | 1. The replay shall display 3 steps in the order of the first launch (3 of 3 steps).<br>2. The replay shall display 0 industry selection screens.<br>3. The stored industries, the onboarding-completed marker and the account state shall change by 0 values after the replay. |
| Verification | | Test |
| Dependency | | LD_Onboarding_UC_001_SC_MAIN_003 (State) — The onboarding is completed |
| Priority | | Medium |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — các bước giải thích của S01 là màn hình có sẵn; chế độ phát lại không ghi trạng thái |
| Source reference | | S01: Onboarding (3 bước + chọn ngành)<br>PROP-01/B7: mục "Về ứng dụng" (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ONBOARDING-REPLAY |

⚠️ Not yet confirmed (Q21): Then — phát lại 3 bước giải thích của S01 (không có bước chọn ngành), không đổi ngành đã chọn, dấu hoàn tất onboarding hay trạng thái tài khoản; nguồn không nêu (ASSUMPTION A-F14-022, Q-beh-F14-05).

#### 3.4.1.3 Edge Scenario
None. Mục "Về ứng dụng" không có giá trị biên mà nguồn hay PROP-01 nêu: số mục cố định là 5 và danh sách giấy phép lấy nguyên từ nội dung đóng gói trong app.

#### 3.4.1.4 Exception Scenario
##### 3.4.1.4.1 Show a Message When the Page Cannot Be Opened Without a Connection

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND The device has no network connection |
| | When | The user chooses "Chính sách riêng tư" or "Điều khoản sử dụng" |
| | Then | The SW shall display the message "Không có kết nối mạng. Hãy thử lại sau."<br>The SW shall not open the browser<br>The SW shall keep the section "Về ứng dụng" displayed and the app running |
| Input Data | State | Network = not connected |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | `PRIVACY_POLICY_URL` and `TERMS_URL` not requested |
| Output Data | State | System browser = not opened |
| | Audio | Any |
| | UI | Message "Không có kết nối mạng. Hãy thử lại sau." displayed; S12 stays on the section "Về ứng dụng" |
| | Data | 0 open requests sent to the browser |
| Acceptance Criteria | | 1. The message "Không có kết nối mạng. Hãy thử lại sau." shall be displayed 1 time per choice (1 of 1).<br>2. The SW shall send 0 open requests to the browser while the device has no connection.<br>3. The app shall keep running with 0 crashes and S12 shall stay on the section "Về ứng dụng". |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | Medium |
| Operating mode | | Offline |
| Technical Feasibility | | FEASIBLE — app đọc trạng thái kết nối của hệ điều hành trước khi nhờ trình duyệt mở trang |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B7: không có mạng thì hiện thông báo và không crash (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-NETWORK-STATE, IF-BROWSER |

⚠️ Not yet confirmed (Q19): Then/Input Data — địa chỉ trang là tham số cấu hình do chủ dự án cung cấp trước khi phát hành (SRS chỉ ghi tên tham số, không ghi giá trị; không chặn việc); trang mở bằng trình duyệt của máy, app không hiển thị nội dung web; nhãn "Phiên bản" và thông báo "Không có kết nối mạng. Hãy thử lại sau." do F14 đặt; việc kiểm tra mạng làm trước khi nhờ trình duyệt mở trang (ASSUMPTION A-F14-020, Q-spec-F14-14).

### 3.4.2 AboutSupport – Send Feedback by Email
ID: LD_AboutSupport_UC_002<br>
Description: The SW shall open the email app of the device with a message addressed to the feedback address, with the subject and the body prefilled and the sending left to the user, and shall tell the user and copy the address when the device has no email app.

Business Rule: App không tự gửi thư, không đính kèm nhật ký, transcript hay âm thanh (BR-004); nội dung soạn sẵn chỉ có phiên bản app, phiên bản Android và kiểu máy, người dùng sửa hoặc xóa được trước khi tự bấm gửi.

#### 3.4.2.1 Main Scenario
##### 3.4.2.1.1 Open a Prefilled Email to the Feedback Address

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_002_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND An email app is installed on the device |
| | When | The user chooses "Gửi phản hồi" |
| | Then | The SW shall open the email app with a new message addressed to `FEEDBACK_EMAIL`<br>The SW shall prefill the subject with "Phản hồi về Trợ lý Đạo diễn Livestream"<br>The SW shall prefill the body with the app version, the Android version and the device model<br>The SW shall leave the sending of the message to the user<br>The SW shall attach no file and no log to the message |
| Input Data | State | Email app = installed |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | `FEEDBACK_EMAIL` = the address supplied by the project owner (the value is not written in this SRS); app version, Android version, device model |
| Output Data | State | Email app = opened on a new message that is not yet sent |
| | Audio | Any |
| | UI | New message with 1 recipient `FEEDBACK_EMAIL`, 1 subject and 1 body with 3 data items; the user can edit or delete them before sending |
| | Data | 0 messages sent by the app; 0 attachments |
| Acceptance Criteria | | 1. The SW shall open exactly 1 new message addressed to `FEEDBACK_EMAIL` (1 recipient).<br>2. The body shall contain 3 data items (app version, Android version, device model) and 0 other personal data items (0 account identifiers, 0 sign-in emails, 0 session or script contents).<br>3. The SW shall send 0 messages by itself and shall attach 0 files and 0 logs.<br>4. The subject and the body shall stay editable by the user before the user sends the message (2 of 2 fields). |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — Android cho mở ứng dụng email với người nhận, tiêu đề và nội dung soạn sẵn bằng ý định gửi tới địa chỉ mailto; người dùng tự bấm gửi trong ứng dụng email |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-004: Không lưu âm thanh dưới mọi hình thức. Không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>PROP-01/B7: "Gửi phản hồi" mở ứng dụng email soạn sẵn, người dùng tự gửi (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-EMAIL-CLIENT, IF-APP-INFO |

⚠️ Not yet confirmed (Q22): Then — tiêu đề "Phản hồi về Trợ lý Đạo diễn Livestream", nội dung thư (phiên bản app, phiên bản Android, kiểu máy), thông báo khi không có ứng dụng email và việc chép địa chỉ vào bộ nhớ tạm là giả định; địa chỉ nhận là tham số `FEEDBACK_EMAIL` do chủ dự án cung cấp trước khi phát hành, không chặn việc (ASSUMPTION A-F14-023, Q-spec-F14-16).

#### 3.4.2.2 Alternate Scenario
None. Cách gửi phản hồi khác (biểu mẫu web, chat, đính kèm nhật ký) không thuộc PROP-01/B7: app chỉ soạn sẵn email và không tự gửi.

#### 3.4.2.3 Edge Scenario
None. PROP-01/B7 không nêu ngưỡng biên (độ dài, số lần gửi); nội dung soạn sẵn gồm 3 dữ liệu ngắn cố định.

#### 3.4.2.4 Exception Scenario
##### 3.4.2.4.1 Show a Message and Copy the Address When No Email App Exists

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AboutSupport_UC_002_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The About section is displayed <br>AND No email app is installed on the device |
| | When | The user chooses "Gửi phản hồi" |
| | Then | The SW shall display the message "Không tìm thấy ứng dụng email. Địa chỉ phản hồi đã được chép vào bộ nhớ tạm."<br>The SW shall copy `FEEDBACK_EMAIL` to the clipboard<br>The SW shall keep the section "Về ứng dụng" displayed and the app running |
| Input Data | State | Email app = not installed |
| | Audio | Any |
| | UI | Screen = S12, section "Về ứng dụng" |
| | Data | `FEEDBACK_EMAIL` = the address supplied by the project owner (the value is not written in this SRS) |
| Output Data | State | Clipboard = holds the feedback address |
| | Audio | Any |
| | UI | Message "Không tìm thấy ứng dụng email. Địa chỉ phản hồi đã được chép vào bộ nhớ tạm." displayed; S12 stays on the section "Về ứng dụng" |
| | Data | Clipboard text = the value of `FEEDBACK_EMAIL` |
| Acceptance Criteria | | 1. The message "Không tìm thấy ứng dụng email. Địa chỉ phản hồi đã được chép vào bộ nhớ tạm." shall be displayed 1 time per choice (1 of 1).<br>2. The clipboard shall hold exactly 1 text equal to the value of `FEEDBACK_EMAIL` after the choice.<br>3. The app shall keep running with 0 crashes and S12 shall stay on the section "Về ứng dụng". |
| Verification | | Test |
| Dependency | | LD_AboutSupport_UC_001_SC_MAIN_001 (State) — The About section is displayed |
| Priority | | Medium |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — khi không có ứng dụng nào nhận được thư gửi tới địa chỉ email, việc mở thất bại và app chuyển sang chép địa chỉ vào bộ nhớ tạm |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>PROP-01/B7: không có ứng dụng email thì hiện thông báo và chép địa chỉ (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-EMAIL-CLIENT, IF-CLIPBOARD |

⚠️ Not yet confirmed (Q22): Then — tiêu đề "Phản hồi về Trợ lý Đạo diễn Livestream", nội dung thư (phiên bản app, phiên bản Android, kiểu máy), thông báo khi không có ứng dụng email và việc chép địa chỉ vào bộ nhớ tạm là giả định; địa chỉ nhận là tham số `FEEDBACK_EMAIL` do chủ dự án cung cấp trước khi phát hành, không chặn việc (ASSUMPTION A-F14-023, Q-spec-F14-16).

## 3.5 AlertFeedback
Description: Phản hồi cảnh báo (PROP-01/B5, phát hành P2): người dùng bật/tắt "Rung" (ba mức "Nhẹ", "Vừa", "Mạnh") và "Âm Ting" ở mục "Phản hồi cảnh báo" của S12. Mặc định giữ hành vi hiện tại của SRS (Rung BẬT mức "Vừa" 200 ms, Âm Ting BẬT). Viền, banner và nhấp nháy (≤3 lần/giây) luôn bật, không tắt được. LiveGuardian và LiveDirectorClock đọc các thiết lập này khi phát cảnh báo hoặc âm báo mốc; nội dung và thời lượng cảnh báo thuộc hai chức năng đó. Thiết lập lưu cục bộ theo thiết bị, dùng được offline và như nhau ở chế độ khách và đã đăng nhập.

### 3.5.1 AlertFeedback – Set the Vibration and the Ting Sound
ID: LD_AlertFeedback_UC_001<br>
Description: The SW shall let the user turn the vibration and the "Âm Ting" sound on or off and choose the vibration level "Nhẹ", "Vừa" or "Mạnh" in the section "Phản hồi cảnh báo" of S12, shall keep the alert border, the alert banner and the flash limit always on, and shall use the current behavior as the default (vibration on at the level "Vừa", Ting on).

Business Rule: Phát hành P2 (PROP-01/B5) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Mức rung "Nhẹ" 100 ms, "Vừa" 200 ms (FR-LIVE-006) và "Mạnh" 400 ms; hai mức "Nhẹ" và "Mạnh" là giả định. LiveGuardian và LiveDirectorClock đọc các thiết lập này khi phát cảnh báo hoặc âm báo mốc (trích LD_AlertFeedback_UC_001_SC_MAIN_001); viền, banner và nhấp nháy ≤3 lần/giây luôn bật, không có công tắc để tắt.

#### 3.5.1.1 Main Scenario
##### 3.5.1.1.1 Turn Off the Vibration and the Ting Sound

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AlertFeedback_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The alert feedback settings are the defaults |
| | When | The user turns off "Rung" and "Âm Ting" in the section "Phản hồi cảnh báo" |
| | Then | The SW shall set the vibration to OFF and the Ting sound to OFF<br>The SW shall produce 0 vibration pulses for the alerts and 0 Ting sounds for the timeline cues of the next LIVE session<br>The SW shall keep the alert border, the alert banner and the flash limit of 3 per second always on, with no switch to turn them off<br>The SW shall keep both settings after the app is restarted |
| Input Data | State | Vibration = ON at the level "Vừa"<br>Ting sound = ON |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Phản hồi cảnh báo" showing the switches "Rung" and "Âm Ting" and the levels "Nhẹ", "Vừa", "Mạnh" |
| | Data | Vibration levels: "Nhẹ" 100 ms, "Vừa" 200 ms, "Mạnh" 400 ms; defaults: vibration ON at "Vừa", Ting ON |
| Output Data | State | Vibration = OFF<br>Ting sound = OFF |
| | Audio | Any |
| | UI | Both switches show OFF; the level choice is unavailable while the vibration is OFF; no switch exists for the border, the banner or the flash |
| | Data | Stored vibration = OFF; stored Ting sound = OFF; stored level = "Vừa" (unchanged); 0 server records |
| Acceptance Criteria | | 1. The vibration setting shall be OFF and the Ting sound setting shall be OFF (2 of 2 switches), both kept after an app restart (1 restart).<br>2. The alerts of the next LIVE session shall produce 0 vibration pulses and the timeline cues shall play 0 Ting sounds.<br>3. The alert border, the alert banner and the flash (3 flashes per second or fewer) shall stay on: S12 shall show 0 switches for them (0 of 3).<br>4. The stored vibration level shall stay "Vừa" (0 changes) so that turning the vibration on again restores it.<br>5. The SW shall store the settings on the device only and shall send 0 network requests for them. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — hai giá trị bật/tắt lưu cục bộ; LiveGuardian và LiveDirectorClock đọc chúng khi phát cảnh báo hoặc âm báo mốc |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms<br>FR-LIVE-009: đến mốc timeline — banner lớn, âm "Ting" tùy chọn và rung<br>NFR-A11Y-001: nhấp nháy ≤3 lần/giây<br>PROP-01/B5: bật/tắt "Rung" (3 mức) và "Âm Ting"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALERT-FEEDBACK, IF-SETTINGS-STORE |

Đã chốt (PROP-01/B5): bật/tắt "Rung" với ba mức "Nhẹ", "Vừa", "Mạnh" ("Vừa" = 200 ms của FR-LIVE-006) và bật/tắt "Âm Ting"; mặc định giữ hành vi hiện tại (Rung BẬT mức "Vừa", Âm Ting BẬT); viền, banner và nhấp nháy (≤3 lần/giây) luôn bật, không tắt được.

⚠️ Not yet confirmed (Q27): Then/Acceptance Criteria — PROP-01/B5 chốt "Vừa" = 200 ms (FR-LIVE-006) và để hai mức còn lại là giả định: "Nhẹ" 100 ms, "Mạnh" 400 ms. Giả định thêm: chọn một mức hoặc bật lại "Rung" thì rung thử một xung đúng mức, bật lại "Âm Ting" thì phát thử âm một lần; khi "Rung" TẮT thì điều khiển mức bị vô hiệu hóa nhưng mức đã chọn được nhớ; các thiết lập lưu theo thiết bị (không theo tài khoản) (ASSUMPTION A-F14-029, Q-spec-F14-19).

#### 3.5.1.2 Alternate Scenario
##### 3.5.1.2.1 Choose the Strong Vibration Level With a Preview

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AlertFeedback_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The alert feedback settings are the defaults |
| | When | The user chooses the vibration level "Mạnh" in the section "Phản hồi cảnh báo" |
| | Then | The SW shall set the vibration level to "Mạnh" (400 ms)<br>The SW shall vibrate the device once for 400 ms as a preview of the level<br>The SW shall keep the vibration ON and the Ting sound ON<br>The SW shall keep the level after the app is restarted |
| Input Data | State | Vibration = ON at the level "Vừa"<br>Ting sound = ON |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Phản hồi cảnh báo" showing the levels "Nhẹ", "Vừa", "Mạnh" |
| | Data | Vibration levels: "Nhẹ" 100 ms, "Vừa" 200 ms, "Mạnh" 400 ms |
| Output Data | State | Vibration = ON at the level "Mạnh"<br>Ting sound = ON (unchanged) |
| | Audio | Any |
| | UI | Level control shows "Mạnh"; the device vibrates once as a preview |
| | Data | Stored level = "Mạnh" (kept on the device after an app restart; 0 server records); 1 preview pulse of 400 ms |
| Acceptance Criteria | | 1. The vibration level setting shall be "Mạnh" (1 of 3 levels) and the SW shall vibrate the device 1 time for 400 ms as a preview.<br>2. The 3 levels shall map to the pulse durations 100 ms ("Nhẹ"), 200 ms ("Vừa") and 400 ms ("Mạnh").<br>3. The vibration switch and the Ting switch shall stay ON (0 changes) and the level shall be kept after an app restart (1 restart). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — rung một xung với thời lượng cho trước là khả năng chuẩn của Android; cài đặt rung hoặc Không làm phiền của hệ thống có thể chặn xung rung thử |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms<br>PROP-01/B5: bật/tắt "Rung" (3 mức) và "Âm Ting"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALERT-FEEDBACK, IF-HAPTIC, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q27): Then/Acceptance Criteria — PROP-01/B5 chốt "Vừa" = 200 ms (FR-LIVE-006) và để hai mức còn lại là giả định: "Nhẹ" 100 ms, "Mạnh" 400 ms. Giả định thêm: chọn một mức hoặc bật lại "Rung" thì rung thử một xung đúng mức, bật lại "Âm Ting" thì phát thử âm một lần; khi "Rung" TẮT thì điều khiển mức bị vô hiệu hóa nhưng mức đã chọn được nhớ; các thiết lập lưu theo thiết bị (không theo tài khoản) (ASSUMPTION A-F14-029, Q-spec-F14-19).

##### 3.5.1.2.2 Turn the Vibration and the Ting Sound Back On

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AlertFeedback_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The vibration and the Ting sound are OFF |
| | When | The user turns on "Rung" and "Âm Ting" in the section "Phản hồi cảnh báo" |
| | Then | The SW shall set the vibration to ON at the last chosen level and the Ting sound to ON<br>The SW shall vibrate the device once at the level as a preview and shall play the Ting sound once as a preview<br>The SW shall provide the 2 settings to the alerts and the timeline cues of the next LIVE session<br>The SW shall keep both settings after the app is restarted |
| Input Data | State | Vibration = OFF<br>Ting sound = OFF<br>Stored level = "Vừa" |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Phản hồi cảnh báo" showing both switches OFF |
| | Data | Last chosen vibration level = "Vừa" (200 ms) |
| Output Data | State | Vibration = ON at the level "Vừa"<br>Ting sound = ON |
| | Audio | The Ting sound played once as a preview |
| | UI | Both switches show ON; the level control is available; the device vibrates once for 200 ms |
| | Data | Stored vibration = ON; stored Ting sound = ON; stored level = "Vừa" (unchanged); 0 server records |
| Acceptance Criteria | | 1. The vibration setting shall be ON at the last chosen level ("Vừa", 200 ms) and the Ting setting shall be ON (2 of 2 switches).<br>2. The SW shall play 1 preview pulse of 200 ms and 1 preview Ting sound, and shall play 0 previews when a setting is turned off.<br>3. The alerts of the next LIVE session shall vibrate according to the level and the timeline cues shall play the Ting sound (2 of 2 settings applied). |
| Verification | | Test |
| Dependency | | LD_AlertFeedback_UC_001_SC_MAIN_001 (State) — The vibration and the Ting sound are OFF |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xung rung và âm báo ngắn phát một lần là khả năng chuẩn của Android; mức đã chọn được nhớ trong thiết lập cục bộ |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-009: đến mốc timeline — banner lớn, âm "Ting" tùy chọn và rung<br>PROP-01/B5: bật/tắt "Rung" (3 mức) và "Âm Ting"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALERT-FEEDBACK, IF-HAPTIC, IF-AUDIO-CUE, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q27): Then/Acceptance Criteria — PROP-01/B5 chốt "Vừa" = 200 ms (FR-LIVE-006) và để hai mức còn lại là giả định: "Nhẹ" 100 ms, "Mạnh" 400 ms. Giả định thêm: chọn một mức hoặc bật lại "Rung" thì rung thử một xung đúng mức, bật lại "Âm Ting" thì phát thử âm một lần; khi "Rung" TẮT thì điều khiển mức bị vô hiệu hóa nhưng mức đã chọn được nhớ; các thiết lập lưu theo thiết bị (không theo tài khoản) (ASSUMPTION A-F14-029, Q-spec-F14-19).

#### 3.5.1.3 Edge Scenario
##### 3.5.1.3.1 Use the Defaults When No Alert Feedback Setting Is Stored

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AlertFeedback_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | No alert feedback setting is stored <br>AND S12 is displayed |
| | When | The user opens the section "Phản hồi cảnh báo" |
| | Then | The SW shall provide the vibration ON at the level "Vừa" (200 ms) and the Ting sound ON as the defaults<br>The SW shall show the switches "Rung" and "Âm Ting" as ON and the level "Vừa" as the selected level<br>The SW shall write 0 alert feedback values when the section is opened |
| Input Data | State | Stored vibration = absent<br>Stored Ting sound = absent<br>Stored level = absent |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Phản hồi cảnh báo" being opened |
| | Data | Defaults: vibration ON at "Vừa" (200 ms of FR-LIVE-006), Ting ON |
| Output Data | State | Vibration = ON at the level "Vừa" (default, not yet stored)<br>Ting sound = ON (default, not yet stored) |
| | Audio | Any |
| | UI | Switches "Rung" and "Âm Ting" show ON; level "Vừa" selected |
| | Data | 0 alert feedback values written |
| Acceptance Criteria | | 1. The effective settings shall be vibration ON, level "Vừa" (200 ms) and Ting sound ON (3 of 3 values) when 0 values are stored.<br>2. S12 shall show exactly 1 selected level, "Vừa".<br>3. The SW shall write 0 alert feedback values when the section is opened. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi chưa có giá trị lưu thì dùng mặc định cố định, giữ nguyên hành vi hiện tại của cảnh báo |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms<br>FR-LIVE-009: đến mốc timeline — banner lớn, âm "Ting" tùy chọn và rung<br>PROP-01/B5: bật/tắt "Rung" (3 mức) và "Âm Ting"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALERT-FEEDBACK, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q27): Then/Acceptance Criteria — PROP-01/B5 chốt "Vừa" = 200 ms (FR-LIVE-006) và để hai mức còn lại là giả định: "Nhẹ" 100 ms, "Mạnh" 400 ms. Giả định thêm: chọn một mức hoặc bật lại "Rung" thì rung thử một xung đúng mức, bật lại "Âm Ting" thì phát thử âm một lần; khi "Rung" TẮT thì điều khiển mức bị vô hiệu hóa nhưng mức đã chọn được nhớ; các thiết lập lưu theo thiết bị (không theo tài khoản) (ASSUMPTION A-F14-029, Q-spec-F14-19).

#### 3.5.1.4 Exception Scenario
##### 3.5.1.4.1 Show the Vibration Control as Unavailable When the Device Has No Vibration Motor

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AlertFeedback_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The device has no vibration motor |
| | When | The user opens the section "Phản hồi cảnh báo" |
| | Then | The SW shall display the switch "Rung" as OFF and disabled, with the note "Máy này không có bộ rung."<br>The SW shall keep the switch "Âm Ting" available<br>The SW shall keep the alert border and the alert banner always on and shall produce 0 vibration pulses |
| Input Data | State | Vibration motor = absent |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Phản hồi cảnh báo" being opened |
| | Data | Device report = 0 vibration motors |
| Output Data | State | Vibration = OFF and unavailable<br>Ting sound = unchanged |
| | Audio | Any |
| | UI | Switch "Rung" OFF and disabled with the note "Máy này không có bộ rung."; switch "Âm Ting" available |
| | Data | 0 vibration pulses produced; 0 alert feedback values written |
| Acceptance Criteria | | 1. The switch "Rung" shall be OFF and disabled, with 0 selectable levels, when the device has no vibration motor.<br>2. The switch "Âm Ting" shall stay available (1 of 1 switches) and the note "Máy này không có bộ rung." shall be displayed 1 time.<br>3. The alert border and the alert banner shall stay on (2 of 2 visual alerts). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Android cho biết máy có bộ rung hay không; cần kiểm trên máy không có bộ rung |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms<br>PROP-01/B5: bật/tắt "Rung" (3 mức) và "Âm Ting"; viền, banner và nhấp nháy luôn bật (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-ALERT-FEEDBACK, IF-HAPTIC |

⚠️ Not yet confirmed (Q28): Then — nguồn không nêu máy không có bộ rung; giả định "Rung" hiện TẮT và bị vô hiệu hóa kèm ghi chú "Máy này không có bộ rung.", "Âm Ting" vẫn dùng được và viền, banner vẫn hiện (ASSUMPTION A-F14-030, Q-beh-F14-08).

## 3.6 AppLanguage
Description: Ngôn ngữ giao diện (PROP-01/B4, phát hành P2; FR-SET-003): người dùng chọn "Tiếng Việt" (mặc định) hoặc "English" ở mục "Ngôn ngữ" của S12; chọn ngay trong app, dùng cơ chế ngôn ngữ riêng từng app của Android (Android 13 trở lên) và cơ chế tương thích cho máy cũ hơn (chưa kiểm chứng, UNKNOWN; xem Q29). Chỉ chuỗi giao diện đổi; từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (ngoài phạm vi: dịch nội dung). Bản dịch tiếng Anh là sản phẩm phát hành P2; chuỗi quy chiếu trong SRS vẫn là tiếng Việt.

### 3.6.1 AppLanguage – Choose the App Language
ID: LD_AppLanguage_UC_001<br>
Description: The SW shall let the user choose the app language "Tiếng Việt" or "English" in the section "Ngôn ngữ" of S12, shall switch every user-visible UI string to the chosen language at once, and shall keep the dictionary, the script text and the speech recognition in Vietnamese.

Business Rule: Phát hành P2 (PROP-01/B4) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Chuỗi giao diện quy chiếu của SRS này luôn là tiếng Việt; bản dịch tiếng Anh là sản phẩm của phát hành P2 (FR-SET-003). Dịch nội dung từ điển, kịch bản và nhận dạng giọng nói nằm ngoài phạm vi.

#### 3.6.1.1 Main Scenario
##### 3.6.1.1.1 Switch the App to English

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppLanguage_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The app language is Vietnamese |
| | When | The user chooses "English" in the section "Ngôn ngữ" |
| | Then | The SW shall set the app language to "English"<br>The SW shall display every user-visible UI string of the app in English at once, without the user restarting the app<br>The SW shall keep the dictionary terms, the script text and the speech recognition language in Vietnamese<br>The SW shall keep the language "English" after the app is restarted |
| Input Data | State | App language = "Tiếng Việt" |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Ngôn ngữ" showing the choices "Tiếng Việt" and "English" |
| | Data | Language values = "Tiếng Việt" (default), "English"; resource sets = the Vietnamese set and the English set of the P2 release |
| Output Data | State | App language = "English" |
| | Audio | Any |
| | UI | Language control shows "English"; all UI strings of the app are displayed in English; the language names "Tiếng Việt" and "English" are not translated |
| | Data | Stored app language = "English" (kept on the device after an app restart; 0 server records); dictionary, script and ASR language unchanged = Vietnamese |
| Acceptance Criteria | | 1. The app language setting shall be "English" (1 of 2 values) and shall be kept after an app restart (1 restart).<br>2. 100% of the user-visible UI strings shall be displayed from the English resource set after the choice, with 0 manual app restarts.<br>3. The dictionary terms, the script text and the speech recognition language shall stay Vietnamese (0 changes).<br>4. The language names "Tiếng Việt" and "English" shall be displayed unchanged in both languages (2 of 2 names). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — ngôn ngữ riêng từng app của Android (Android 13 trở lên) và thư viện tương thích cho máy cũ chưa được đối chiếu với tài liệu chính thức trong lần này (xem Q29) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-SET-003: giao diện tiếng Anh; mọi chuỗi PHẢI đặt trong file tài nguyên<br>PROP-01/B4: "Tiếng Việt" (mặc định) và "English", chọn ngay trong app; nội dung từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-LOCALE, IF-SETTINGS-STORE |

Đã chốt (PROP-01/B4): hai ngôn ngữ "Tiếng Việt" (mặc định) và "English", chọn ngay trong app; từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (ngoài phạm vi: dịch nội dung); bản dịch tiếng Anh là sản phẩm phát hành P2 và chuỗi quy chiếu trong SRS vẫn là tiếng Việt.

⚠️ Not yet confirmed (Q29): Technical Feasibility/Then — PROP-01/B4 chốt dùng ngôn ngữ riêng từng app của Android (Android 13 trở lên) và thư viện tương thích cho máy cũ, nhưng chưa đối chiếu tài liệu chính thức trong lần này nên ghi UNKNOWN; SRS chỉ đặt hành vi quan sát được (chọn ngay trong app, áp ngay, giữ sau khi khởi động lại); cách thực hiện do SWE.2 chọn (ASSUMPTION A-F14-031, Q-beh-F14-09).

#### 3.6.1.2 Alternate Scenario
##### 3.6.1.2.1 Switch the App Back to Vietnamese

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppLanguage_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The app language is English |
| | When | The user chooses "Tiếng Việt" in the section "Ngôn ngữ" |
| | Then | The SW shall set the app language to "Tiếng Việt"<br>The SW shall display every user-visible UI string of the app in Vietnamese at once, without the user restarting the app<br>The SW shall keep the language "Tiếng Việt" after the app is restarted |
| Input Data | State | App language = "English" |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Ngôn ngữ" showing the choices "Tiếng Việt" and "English" |
| | Data | Language values = "Tiếng Việt" (default), "English" |
| Output Data | State | App language = "Tiếng Việt" |
| | Audio | Any |
| | UI | Language control shows "Tiếng Việt"; all UI strings of the app are displayed in Vietnamese |
| | Data | Stored app language = "Tiếng Việt" (kept on the device after an app restart; 0 server records) |
| Acceptance Criteria | | 1. The app language setting shall be "Tiếng Việt" (1 of 2 values) and shall be kept after an app restart (1 restart).<br>2. 100% of the user-visible UI strings shall be displayed from the Vietnamese resource set after the choice, with 0 manual app restarts. |
| Verification | | Test |
| Dependency | | LD_AppLanguage_UC_001_SC_MAIN_001 (State) — The app language is English |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | UNKNOWN — cùng cơ chế ngôn ngữ riêng từng app như khi chọn "English" (xem Q29) |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-SET-003: giao diện tiếng Anh; mọi chuỗi PHẢI đặt trong file tài nguyên<br>PROP-01/B4: "Tiếng Việt" (mặc định) và "English", chọn ngay trong app; nội dung từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-LOCALE, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q29): Technical Feasibility/Then — PROP-01/B4 chốt dùng ngôn ngữ riêng từng app của Android (Android 13 trở lên) và thư viện tương thích cho máy cũ, nhưng chưa đối chiếu tài liệu chính thức trong lần này nên ghi UNKNOWN; SRS chỉ đặt hành vi quan sát được (chọn ngay trong app, áp ngay, giữ sau khi khởi động lại); cách thực hiện do SWE.2 chọn (ASSUMPTION A-F14-031, Q-beh-F14-09).

#### 3.6.1.3 Edge Scenario
##### 3.6.1.3.1 Use Vietnamese by Default Whatever the System Language Is

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppLanguage_UC_001_SC_EDGE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | No app language is stored <br>AND The system language is English |
| | When | The user launches the app |
| | Then | The SW shall display every user-visible UI string in Vietnamese<br>The SW shall show "Tiếng Việt" as the selected language in S12<br>The SW shall write 0 app language values at launch |
| Input Data | State | Stored app language = absent<br>System language = English |
| | Audio | Any |
| | UI | App launch; the first screen is displayed |
| | Data | Default app language = "Tiếng Việt" |
| Output Data | State | App language = "Tiếng Việt" (default, not yet stored) |
| | Audio | Any |
| | UI | The first screen is displayed in Vietnamese; S12 shows "Tiếng Việt" selected |
| | Data | 0 app language values written at launch |
| Acceptance Criteria | | 1. The effective app language shall be "Tiếng Việt" (1 of 2 values) when 0 values are stored, even when the system language is English (1 of 1 case checked).<br>2. S12 shall show exactly 1 selected language, "Tiếng Việt".<br>3. The SW shall write 0 app language values at launch. |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — khi chưa có giá trị lưu thì dùng mặc định cố định, không đọc ngôn ngữ của hệ thống |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>FR-SET-003: giao diện tiếng Anh; mọi chuỗi PHẢI đặt trong file tài nguyên<br>PROP-01/B4: "Tiếng Việt" (mặc định) và "English", chọn ngay trong app; nội dung từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-LOCALE, IF-SETTINGS-STORE |

⚠️ Not yet confirmed (Q30): Then — PROP-01/B4 chốt "Tiếng Việt" là mặc định; giả định mặc định luôn là "Tiếng Việt" dù ngôn ngữ hệ thống là gì (không theo ngôn ngữ hệ thống) và chuỗi chưa có bản dịch tiếng Anh hiện bằng tiếng Việt thay vì để trống (ASSUMPTION A-F14-032, Q-spec-F14-20).

#### 3.6.1.4 Exception Scenario
##### 3.6.1.4.1 Show the Vietnamese Text When an English String Is Missing

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_AppLanguage_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | The app language is English <br>AND A user-visible string has no English translation |
| | When | The app displays a screen that contains that string |
| | Then | The SW shall display the Vietnamese text of that string<br>The SW shall not display a blank text or a string identifier in its place<br>The SW shall keep running |
| Input Data | State | App language = "English"<br>English resource set = missing at least 1 string |
| | Audio | Any |
| | UI | A screen of the app containing the untranslated string |
| | Data | 1 string present in the Vietnamese resource set and absent from the English resource set |
| Output Data | State | App language = "English" (unchanged) |
| | Audio | Any |
| | UI | The untranslated string is shown in Vietnamese; all other strings stay in English |
| | Data | 0 blank texts and 0 string identifiers displayed |
| Acceptance Criteria | | 1. Each string without an English translation shall be displayed in Vietnamese (100% of the missing strings).<br>2. The app shall display 0 blank texts and 0 string identifiers in place of a missing translation.<br>3. The app shall keep running with 0 crashes. |
| Verification | | Test |
| Dependency | | LD_AppLanguage_UC_001_SC_MAIN_001 (State) — The app language is English |
| Priority | | Low |
| Operating mode | | Degraded |
| Technical Feasibility | | FEASIBLE — Android dùng bộ chuỗi mặc định khi bộ chuỗi tiếng Anh thiếu một chuỗi |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>NFR-MAINT-001: 100% chuỗi trong tài nguyên; Review kiến trúc<br>FR-SET-003: giao diện tiếng Anh; mọi chuỗi PHẢI đặt trong file tài nguyên<br>PROP-01/B4: "Tiếng Việt" (mặc định) và "English", chọn ngay trong app; nội dung từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-APP-LOCALE |

⚠️ Not yet confirmed (Q30): Then — PROP-01/B4 chốt "Tiếng Việt" là mặc định; giả định mặc định luôn là "Tiếng Việt" dù ngôn ngữ hệ thống là gì (không theo ngôn ngữ hệ thống) và chuỗi chưa có bản dịch tiếng Anh hiện bằng tiếng Việt thay vì để trống (ASSUMPTION A-F14-032, Q-spec-F14-20).

## 3.7 PersonalKeywords
Description: Từ khóa riêng (PROP-01/C2, phát hành P2): người dùng tự thêm, sửa, xóa cụm cần tránh ở mục "Từ khóa riêng" của S12; mỗi cụm có mức 1, 2 hoặc 3 (mặc định 2, mức vàng). Từ khóa riêng chỉ lưu trên máy theo chủ (khách hoặc tài khoản đang đăng nhập) và không bao giờ rời máy, kể cả khi đã đăng nhập; không đi vào bộ lọc phía máy chủ của ScriptAI. Việc hợp nhất vào luật hiệu lực (LD_EffectiveRules_UC_002, TextMatcher) và việc hiển thị nhãn "từ do bạn thêm" ở tiền kiểm và cảnh báo Live thuộc chức năng khác. Nhãn và thông báo không nói đây là vi phạm pháp lý (PD-05).

### 3.7.1 PersonalKeywords – Manage the Personal Keywords
ID: LD_PersonalKeywords_UC_001<br>
Description: The SW shall let the user add, edit and delete personal keywords (phrases to avoid, each with the level 1, 2 or 3 and the default level 2) in the section "Từ khóa riêng" of S12, shall keep them on the device only for the current owner, and shall reject an empty, too long or duplicate phrase and a keyword beyond the cap of 100.

Business Rule: Phát hành P2 (PROP-01/C2) — không thuộc MVP; không chặn việc phát hành MVP.

Business Rule: Từ khóa riêng thuộc về chủ hiện tại (khách hoặc một tài khoản) theo quy tắc dữ liệu cục bộ của PROP-01; chỉ lưu trên máy, không đồng bộ lên máy chủ, không gửi tới bộ lọc phía máy chủ của ScriptAI và không bao giờ rời máy, kể cả khi đã đăng nhập. Nhãn nguồn "từ do bạn thêm" do TextMatcher gắn và PreCheck, LiveGuardian hiển thị; SRS không nói đây là vi phạm pháp lý (PD-05).

#### 3.7.1.1 Main Scenario
##### 3.7.1.1.1 Add Personal Keywords With the Default Level and a Chosen Level

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PersonalKeywords_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The personal keyword list is empty |
| | When | The user adds the phrase "nói thật là" without choosing a level and then adds the phrase "Shop Hoa Mai" with the level "Mức 3" in the section "Từ khóa riêng" |
| | Then | The SW shall save "nói thật là" with the default level 2<br>The SW shall save "Shop Hoa Mai" with the chosen level 3<br>The SW shall keep both keywords on the device only, for the current owner, and list them in the order added with their levels<br>The SW shall keep both keywords after the app is restarted |
| Input Data | State | Account state = no signed-in account (guest mode)<br>Personal keyword list = 0 entries |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Từ khóa riêng" showing the button "Thêm từ khóa", the phrase field, the level choices "Mức 1", "Mức 2", "Mức 3" and the button "Lưu" |
| | Data | Phrase 1 = "nói thật là" (no level chosen); phrase 2 = "Shop Hoa Mai" with the level 3; cap = 100 keywords; phrase length = 1–50 characters |
| Output Data | State | Personal keyword list = 2 entries saved without an account |
| | Audio | Any |
| | UI | List rows: "nói thật là" with "Mức 2"; "Shop Hoa Mai" with "Mức 3" |
| | Data | 2 saved personal keywords of the current owner (phrase, level); 0 server records; 0 network requests |
| Acceptance Criteria | | 1. The list shall hold exactly 2 entries: "nói thật là" with the level 2 (the default) and "Shop Hoa Mai" with the level 3 (2 of 2 entries).<br>2. Both entries shall be kept after an app restart (1 restart) and shall belong to the current owner only.<br>3. The SW shall send 0 network requests when it saves a keyword and shall write 0 personal keywords to the server.<br>4. Each phrase shall be displayed as the user typed it, with its letter case (0 changes to the displayed text). |
| Verification | | Test |
| Dependency | | None |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — danh sách ngắn lưu cục bộ theo chủ; không cần mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-001: Luật hiệu lực ... Trùng cụm thì lấy severity cao nhất<br>FR-LIVE-006: cảnh báo theo mức severity 1, 2, 3<br>PROP-01/C2: từ khóa riêng do người dùng tự thêm, lưu trên máy, mức 1–3 (mặc định 2), không rời máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-LOCALDB |

Đã chốt (PROP-01/C2): người dùng thêm, sửa, xóa cụm cần tránh; mức mặc định 2 (vàng), người dùng chọn 1, 2 hoặc 3; lưu cục bộ theo chủ (khách hoặc tài khoản), không bao giờ rời máy kể cả khi đã đăng nhập; trùng, rỗng hoặc vượt trần là lỗi.

⚠️ Not yet confirmed (Q31): Then/Input Data — PROP-01/C2 để trần số mục và độ dài là giả định: tối đa 100 từ khóa, mỗi cụm 1–50 ký tự sau khi bỏ khoảng trắng đầu cuối; trùng nghĩa là cùng chữ khi bỏ khoảng trắng đầu cuối và không phân biệt hoa thường; nhãn mức "Mức 1", "Mức 2", "Mức 3", các nút "Thêm từ khóa", "Sửa", "Xóa", "Lưu" và các thông báo lỗi do F14 đặt; xóa không cần xác nhận (ASSUMPTION A-F14-033, Q-spec-F14-21).

#### 3.7.1.2 Alternate Scenario
##### 3.7.1.2.1 Edit a Saved Personal Keyword

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PersonalKeywords_UC_001_SC_ALTERNATE_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The personal keyword list holds 2 saved keywords |
| | When | The user chooses "Sửa" on "nói thật là", changes the phrase to "nói thật lòng" and the level to "Mức 1", and chooses "Lưu" |
| | Then | The SW shall replace the entry "nói thật là" with "nói thật lòng" at the level 1<br>The SW shall keep the other entry "Shop Hoa Mai" with the level 3 unchanged<br>The SW shall keep the list at 2 entries on the device only for the current owner |
| Input Data | State | Personal keyword list = 2 entries |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Từ khóa riêng" showing the entries and the buttons "Sửa", "Xóa" |
| | Data | Entry to edit = "nói thật là" with the level 2; new phrase = "nói thật lòng"; new level = 1 |
| Output Data | State | Personal keyword list = 2 entries |
| | Audio | Any |
| | UI | List rows: "nói thật lòng" with "Mức 1"; "Shop Hoa Mai" with "Mức 3" |
| | Data | 2 saved personal keywords of the current owner; 0 server records; 0 network requests |
| Acceptance Criteria | | 1. The list shall hold exactly 2 entries: "nói thật lòng" with the level 1 and "Shop Hoa Mai" with the level 3 (2 of 2 entries).<br>2. The list shall hold 0 entries "nói thật là" and 0 new entries (0 added).<br>3. The edit shall send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_PersonalKeywords_UC_001_SC_MAIN_001 (Data) — The personal keyword list holds 2 saved keywords |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — sửa một dòng của danh sách cục bộ |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-001: Luật hiệu lực ... Trùng cụm thì lấy severity cao nhất<br>PROP-01/C2: từ khóa riêng do người dùng tự thêm, lưu trên máy, mức 1–3 (mặc định 2), không rời máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-LOCALDB |

⚠️ Not yet confirmed (Q31): Then/Input Data — PROP-01/C2 để trần số mục và độ dài là giả định: tối đa 100 từ khóa, mỗi cụm 1–50 ký tự sau khi bỏ khoảng trắng đầu cuối; trùng nghĩa là cùng chữ khi bỏ khoảng trắng đầu cuối và không phân biệt hoa thường; nhãn mức "Mức 1", "Mức 2", "Mức 3", các nút "Thêm từ khóa", "Sửa", "Xóa", "Lưu" và các thông báo lỗi do F14 đặt; xóa không cần xác nhận (ASSUMPTION A-F14-033, Q-spec-F14-21).

##### 3.7.1.2.2 Delete a Saved Personal Keyword

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PersonalKeywords_UC_001_SC_ALTERNATE_002 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The personal keyword list holds 2 saved keywords |
| | When | The user chooses "Xóa" on "Shop Hoa Mai" |
| | Then | The SW shall remove the entry "Shop Hoa Mai" from the list at once<br>The SW shall keep the entry "nói thật là" with the level 2 unchanged<br>The SW shall not use the deleted keyword in the list that it provides for the next sessions |
| Input Data | State | Personal keyword list = 2 entries |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Từ khóa riêng" showing the entries and the buttons "Sửa", "Xóa" |
| | Data | Entry to delete = "Shop Hoa Mai" with the level 3 |
| Output Data | State | Personal keyword list = 1 entry |
| | Audio | Any |
| | UI | List row: "nói thật là" with "Mức 2" |
| | Data | 1 saved personal keyword of the current owner; 0 server records; 0 network requests |
| Acceptance Criteria | | 1. The list shall hold exactly 1 entry, "nói thật là" with the level 2 (1 of 1 entries), and 0 entries "Shop Hoa Mai".<br>2. The list that the SW provides for the next sessions shall hold 0 occurrences of "Shop Hoa Mai".<br>3. The deletion shall send 0 network requests. |
| Verification | | Test |
| Dependency | | LD_PersonalKeywords_UC_001_SC_MAIN_001 (Data) — The personal keyword list holds 2 saved keywords |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — xóa một dòng của danh sách cục bộ |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-001: Luật hiệu lực ... Trùng cụm thì lấy severity cao nhất<br>PROP-01/C2: từ khóa riêng do người dùng tự thêm, lưu trên máy, mức 1–3 (mặc định 2), không rời máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-LOCALDB |

⚠️ Not yet confirmed (Q31): Then/Input Data — PROP-01/C2 để trần số mục và độ dài là giả định: tối đa 100 từ khóa, mỗi cụm 1–50 ký tự sau khi bỏ khoảng trắng đầu cuối; trùng nghĩa là cùng chữ khi bỏ khoảng trắng đầu cuối và không phân biệt hoa thường; nhãn mức "Mức 1", "Mức 2", "Mức 3", các nút "Thêm từ khóa", "Sửa", "Xóa", "Lưu" và các thông báo lỗi do F14 đặt; xóa không cần xác nhận (ASSUMPTION A-F14-033, Q-spec-F14-21).

##### 3.7.1.2.3 Keep the Personal Keywords on the Device for the Signed-In Owner

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PersonalKeywords_UC_001_SC_ALTERNATE_003 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The user is signed in <br>AND 2 personal keywords are saved without an account |
| | When | The user adds the phrase "Shop Hoa Mai" with the level "Mức 3" in the section "Từ khóa riêng" |
| | Then | The SW shall save "Shop Hoa Mai" with the level 3 as a personal keyword of the signed-in account, on the device only<br>The SW shall list only the keyword of the signed-in account and none of the 2 keywords saved without an account<br>The SW shall send 0 network requests for the keyword and shall not include it in the data uploaded to the server or in the filter of the server-side script generation<br>The SW shall keep the 2 keywords saved without an account unchanged and hidden until the user is in guest mode again |
| Input Data | State | Account state = signed in<br>Personal keywords saved without an account = 2 entries ("nói thật là", "Shop Hoa Mai")<br>Personal keywords of the signed-in account = 0 entries |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Từ khóa riêng" showing an empty list |
| | Data | Phrase = "Shop Hoa Mai" with the level 3; owner = the signed-in account |
| Output Data | State | Personal keywords of the signed-in account = 1 entry |
| | Audio | Any |
| | UI | List row: "Shop Hoa Mai" with "Mức 3"; the 2 keywords saved without an account are not listed |
| | Data | 1 saved personal keyword of the signed-in account on the device; 2 keywords saved without an account unchanged; 0 server records; 0 network requests |
| Acceptance Criteria | | 1. The list shall show exactly 1 entry, "Shop Hoa Mai" with the level 3, for the signed-in account (1 of 1 entries) and 0 of the 2 keywords saved without an account.<br>2. The 2 keywords saved without an account shall be unchanged (0 changes) and shall be listed again when the user is in guest mode.<br>3. The keyword shall cause 0 network requests and 0 server records, and shall be 0 times part of the synchronized user data.<br>4. The keyword shall be kept after an app restart (1 restart) for the signed-in account only. |
| Verification | | Test |
| Dependency | | LD_AccountAuth_UC_001_SC_MAIN_002 (State) — The user is signed in; LD_PersonalKeywords_UC_001_SC_MAIN_001 (Data) — 2 personal keywords are saved without an account |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — mỗi từ khóa gắn với một chủ (không có tài khoản hoặc một tài khoản) và đọc theo chủ hiện tại; không cần mạng |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-001: Luật hiệu lực ... Trùng cụm thì lấy severity cao nhất<br>FR-LIVE-006: cảnh báo theo mức severity 1, 2, 3<br>PROP-01/C2: từ khóa riêng do người dùng tự thêm, lưu trên máy, mức 1–3 (mặc định 2), không rời máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-LOCALDB |

⚠️ Not yet confirmed (Q32): Then/Acceptance Criteria — từ khóa riêng chỉ lưu trên máy theo chủ (khách hoặc một tài khoản) và không bao giờ rời máy: đồng bộ dữ liệu người dùng (AccountPrivacy) không đồng bộ chúng và bộ lọc phía máy chủ của ScriptAI không nhận chúng; việc chuyển từ khóa của khách sang tài khoản khi khách đăng nhập do AccountPrivacy quyết định, F14 không nêu (ASSUMPTION A-F14-034, Q-spec-F14-22).

#### 3.7.1.3 Edge Scenario
None. Giá trị biên (trần 100 từ khóa, độ dài 1–50 ký tự) được kiểm ở LD_PersonalKeywords_UC_001_SC_EXCEPTION_001 vì vượt biên là lỗi; ba mức 1, 2, 3 là các giá trị rời nên không có giá trị biên nào khác.

#### 3.7.1.4 Exception Scenario
##### 3.7.1.4.1 Reject an Invalid Personal Keyword

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_PersonalKeywords_UC_001_SC_EXCEPTION_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | S12 is displayed <br>AND The personal keyword list holds 2 saved keywords |
| | When | The user chooses "Lưu" with the phrase "shop hoa mai", which equals the saved keyword "Shop Hoa Mai" when the spaces at both ends and the letter case are ignored |
| | Then | The SW shall reject the phrase and save nothing<br>The SW shall display the message "Từ khóa này đã có trong danh sách"<br>The SW shall keep the form open with the typed phrase and shall keep the list at 2 entries |
| Input Data | State | Personal keyword list = 2 entries |
| | Audio | Any |
| | UI | Screen = S12 (Cài đặt/Quyền riêng tư), section "Từ khóa riêng" with the form open |
| | Data | Typed phrase = "shop hoa mai"; saved keywords = "nói thật là", "Shop Hoa Mai"; cap = 100 keywords; phrase length = 1–50 characters |
| Output Data | State | Personal keyword list = 2 entries (unchanged) |
| | Audio | Any |
| | UI | Message "Từ khóa này đã có trong danh sách" displayed; the form stays open |
| | Data | 0 personal keywords added or changed; 0 network requests |
| Acceptance Criteria | | 1. The list shall hold exactly 2 entries after the rejected save (0 entries added, 0 entries changed).<br>2. The message "Từ khóa này đã có trong danh sách" shall be displayed 1 time per rejected save.<br>3. The same rejection with 0 entries added shall apply to a phrase that is empty after trimming ("Hãy nhập từ khóa"), to a phrase longer than 50 characters ("Từ khóa tối đa 50 ký tự") and to the 101st keyword when the list holds 100 ("Đã đủ 100 từ khóa. Hãy xóa bớt trước khi thêm") (3 of 3 rules).<br>4. The cap shall accept the 100th keyword and reject the 101st (boundary 100 of 100). |
| Verification | | Test |
| Dependency | | LD_PersonalKeywords_UC_001_SC_MAIN_001 (Data) — The personal keyword list holds 2 saved keywords |
| Priority | | Low |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — kiểm rỗng, độ dài, trùng và trần trên danh sách ngắn trước khi lưu |
| Source reference | | S12: Cài đặt/Quyền riêng tư<br>BR-001: Luật hiệu lực ... Trùng cụm thì lấy severity cao nhất<br>PROP-01/C2: từ khóa riêng do người dùng tự thêm, lưu trên máy, mức 1–3 (mặc định 2), không rời máy (chủ dự án duyệt 2026-12-14) |
| Interfaces | | IF-PERSONAL-KEYWORDS, IF-LOCALDB |

⚠️ Not yet confirmed (Q31): Then/Input Data — PROP-01/C2 để trần số mục và độ dài là giả định: tối đa 100 từ khóa, mỗi cụm 1–50 ký tự sau khi bỏ khoảng trắng đầu cuối; trùng nghĩa là cùng chữ khi bỏ khoảng trắng đầu cuối và không phân biệt hoa thường; nhãn mức "Mức 1", "Mức 2", "Mức 3", các nút "Thêm từ khóa", "Sửa", "Xóa", "Lưu" và các thông báo lỗi do F14 đặt; xóa không cần xác nhận (ASSUMPTION A-F14-033, Q-spec-F14-21).

# 4 Non-functional Requirements
## 4.1 Performance Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-PERF-001, NFR-PERF-002 và NFR-PERF-003 thuộc LiveGuardian, LiveTeleprompter và LiveSessionLifecycle theo registry; F14 không đặt ngân sách thời gian.

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-REL-001, NFR-REL-002 và NFR-OEM-001 thuộc LiveSessionLifecycle theo registry.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): chế độ riêng tư (FR-SET-002) và NFR-PRIV-001, NFR-PRIV-002 thuộc AccountPrivacy theo registry; thiết lập hiển thị không chứa dữ liệu cá nhân và không gửi lên server.

## 4.4 Usability & Accessibility Requirements

### 4.4.1 First-Run Time to Rehearsal

| ID | LD_NFR_USABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall let a new user go from the first launch after installation to a rehearsal in Live Mode with a pre-made template in 5 minutes or less, measured by a user test with 5 new users. |
| Acceptance Criteria | 1. Each of the 5 new users shall reach the rehearsal in Live Mode in 300 seconds or less, measured from the first launch after installation, entering the app through the guest mode ("Dùng thử không cần đăng nhập") and using a pre-made template of the template library (5 of 5 users).<br>2. The test shall use users who have not used the app before (0 prior sessions).<br>3. The measured path shall include 0 sign-ins and 0 account creations (guest mode only). |
| Verification | Test |
| Source reference | NFR-USE-001: Người mới từ cài đặt đến Live Mode diễn tập ≤5 phút với mẫu có sẵn; Test 5 người dùng<br>PROP-01/A1: đường đo đi qua chế độ khách, không đăng nhập (chủ dự án duyệt 2026-12-14) |
| Priority | Medium |

⚠️ Not yet confirmed (Q11): Description và Acceptance Criteria — "cài đặt" hiểu là cài app (lần mở đầu tiên sau khi cài) chứ không phải màn hình S12; "Live Mode diễn tập" hiểu là chế độ Rehearsal với mẫu của thư viện mẫu (FR-TPL-003); đạt khi cả 5 trong 5 người dùng ≤300 giây (ASSUMPTION A-F14-011, Q-spec-F14-08).

Business Rule: Đường đi từ lần mở đầu tiên đến diễn tập đi qua nhiều function (Onboarding, SessionSetup, LiveSessionLifecycle); F14 chỉ sở hữu chỉ tiêu đo được này.

Đã chốt (PROP-01/A1): đường đo đi qua chế độ khách ("Dùng thử không cần đăng nhập") nên không có bước đăng nhập hay tạo tài khoản trong 300 giây; Q11 vẫn giữ cho cách hiểu "cài đặt" và ngưỡng 5/5.

### 4.4.2 Live Mode Text Contrast

| ID | LD_NFR_ACCESSIBILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall render text in Live Mode with a contrast ratio of at least 7:1 against its background, measured by calculating the WCAG contrast ratio of each text color on its background color. |
| Acceptance Criteria | 1. The text colors `#FFFFFF` (21.00:1), `#FBBF24` (12.58:1), `#60A5FA` (8.26:1), `#9CA3AF` (8.27:1) and `#FF6B6B` (7.57:1) shall each have a contrast ratio of at least 7:1 on `#000000` (5 of 5 colors).<br>2. The color `#DC2626` (4.35:1 on `#000000`) shall be used in Live Mode only for borders, stripes and fills that contain no text, with a contrast ratio of at least 3:1 (the threshold of non-text components), and Live Mode shall render 0 texts on a `#DC2626` fill. |
| Verification | Analysis |
| Source reference | NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>§6: Màu (Pure Black) — nền, chữ, nhấn, nguy hiểm, thông tin, dòng đã đọc (bảng màu của SRS nguồn đã được thay theo PROP-01/B0, xem Business Rule)<br>PROP-01/B0: bảng token Pure Black — dòng đã đọc `#9CA3AF`, chữ nguy hiểm `#FF6B6B`, `#DC2626` chỉ cho viền, vạch và nền không chữ (chủ dự án duyệt 2026-12-14) |
| Priority | High |

Đã chốt (PROP-01/B0): mọi màu chữ trong Live đều ≥7:1 trên `#000000`; `#DC2626` chỉ còn cho viền, vạch và nền không chứa chữ (ngưỡng 3:1 của thành phần không phải chữ). Mâu thuẫn trước đây giữa NFR-A11Y-001 và màu §6 (Q-spec-01) đã được giải quyết; số Q9 bỏ trống, không đánh số lại.

⚠️ Not yet confirmed (Q16): Acceptance Criteria 2 — ngưỡng 3:1 của thành phần không phải chữ (và ngưỡng 4,5:1 của chữ thường ở LD_NFR_ACCESSIBILITY_243) là kiến thức chung về WCAG chưa đối chiếu tài liệu chính thức nên ghi UNKNOWN; tỷ lệ tương phản do điều phối tính bằng công thức độ chói tương đối WCAG (ASSUMPTION A-F14-016, Q-spec-F14-12).

Business Rule: Đổi nguồn (PROP-01/B0: bảng màu §6 của SRS nguồn bị thay bằng bảng token ở mục 1.3). Dòng đã đọc và màu nguy hiểm của nguồn thấp hơn 7:1; nay dòng đã đọc là `#9CA3AF`, chữ nguy hiểm là `#FF6B6B` và `#DC2626` chỉ còn cho viền, vạch và nền không chứa chữ. Chi tiết ở Business Rule của LD_DisplaySettings_UC_003_SC_MAIN_001.

### 4.4.3 TalkBack Support in Pre-Live

| ID | LD_NFR_ACCESSIBILITY_241 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall make every interactive element of the Pre-Live screens operable with TalkBack, measured by an accessibility scan and a TalkBack walkthrough on a reference device. |
| Acceptance Criteria | 1. 100% of the interactive elements of the Pre-Live screens S03–S09 shall have a spoken label (0 unlabeled interactive elements).<br>2. A user shall complete the flow from S03 to S09 with TalkBack on and without looking at the screen in 1 end-to-end walkthrough. |
| Verification | Test |
| Source reference | NFR-A11Y-001: TalkBack ở Pre-Live |
| Priority | Medium |

⚠️ Not yet confirmed (Q12): Description và Acceptance Criteria — Pre-Live là các màn hình S03 đến S09 (danh sách phiên đến checklist trước live); nguồn chỉ nêu "TalkBack ở Pre-Live" và không liệt kê màn hình (ASSUMPTION A-F14-012, Q-spec-F14-09).

### 4.4.4 App-Wide Flash Rate Limit

| ID | LD_NFR_ACCESSIBILITY_242 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall limit every flashing visual effect of the app to 3 flashes per second or fewer, measured by frame capture of each flashing effect at 60 frames per second. |
| Acceptance Criteria | 1. Each flashing effect of the app shall show 3 flashes or fewer in any 1-second window of the frame capture (for the 14 screens S01–S14).<br>2. The measurement shall include the red border of the severity 3 alert for its full duration of 3 seconds (at most 9 flashes). |
| Verification | Test |
| Source reference | NFR-A11Y-001: nhấp nháy ≤3 lần/giây<br>FR-LIVE-006: severity 3 — viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây) |
| Priority | High |

⚠️ Not yet confirmed (Q10): Acceptance Criteria — định nghĩa "một lần nhấp nháy" là một chu kỳ sáng-tối, đo ở mọi cửa sổ 1 giây (ASSUMPTION A-F14-010, Q-spec-F14-07).

Business Rule: Hành vi tương ứng của người dùng nhìn thấy ở LD_DisplaySettings_UC_003_SC_ALTERNATE_001 và LD_DisplaySettings_UC_003_SC_EDGE_001; thời lượng và nội dung cảnh báo thuộc LiveGuardian.

### 4.4.5 Theme Text Contrast Outside Live Mode

| ID | LD_NFR_ACCESSIBILITY_243 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall render the regular text of every screen other than S10 and S14 with a contrast ratio of at least 4.5:1 against its background in the light theme and in the dark theme and, from the P2 release, with each preset color palette, measured by calculating the WCAG contrast ratio of each text color on its background color. |
| Acceptance Criteria | 1. Each pair of a text color and its background color on the 12 themed screens (S01–S09 and S11–S13) shall have a contrast ratio of at least 4.5:1 in the light theme (100% of the pairs).<br>2. Each such pair shall have a contrast ratio of at least 4.5:1 in the dark theme (100% of the pairs).<br>3. The text drawn on the severity backgrounds of FR-PRE-002 shall have a contrast ratio of at least 4.5:1 in both themes (white `#FFFFFF` on `#DC2626` = 4.83:1; black `#000000` on `#FBBF24` = 12.58:1).<br>4. Each of the 4 preset color palettes of the P2 release shall have a contrast ratio of at least 4.5:1 for each pair of a text color and its background color in the light theme and in the dark theme (100% of the pairs of 4 of 4 palettes). |
| Verification | Analysis |
| Source reference | NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-PRE-002: Severity 2: nền vàng `#FBBF24`; Severity 3: nền đỏ `#DC2626`<br>PROP-01/B1: chữ thường ≥4,5:1 ở chủ đề sáng và tối (chủ dự án duyệt 2026-12-14)<br>PROP-01/B2: mọi bảng màu đạt chữ thường ≥4,5:1 (chủ dự án duyệt 2026-12-14) |
| Priority | Medium |

⚠️ Not yet confirmed (Q16): Description và Acceptance Criteria — ngưỡng 4,5:1 cho chữ thường (WCAG mức AA) là kiến thức chung chưa đối chiếu tài liệu chính thức nên ghi UNKNOWN; "chữ thường" hiểu là chữ không phải chữ cỡ lớn; nguồn chỉ nêu NFR-A11Y-001 cho Live (ASSUMPTION A-F14-016, Q-spec-F14-12).

Business Rule: Yêu cầu này do PROP-01/B1 đặt ra cho các màn hình ngoài Live và, từ phát hành P2, áp cho mọi bảng màu của PROP-01/B2; Live (S10, S14) theo LD_NFR_ACCESSIBILITY_001 (≥7:1).

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

Ghi chú phạm vi (không có requirement): NFR-BAT-001 (≤20% pin/60 phút ở độ sáng 50%) và NFR-THERM-001 thuộc LiveSessionLifecycle theo registry; F14 chỉ đặt độ sáng Live (LD_DisplaySettings_UC_002_SC_MAIN_003).

## 4.6 Maintainability & Portability Requirements

### 4.6.1 Dictionary and Prompt Separated From Code With Versions

| ID | LD_NFR_MAINTAINABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep the dictionary content and the AI prompts outside the compiled code, each with a version identifier, measured by an architecture review. |
| Acceptance Criteria | 1. The code files shall contain 0 hard-coded prohibited phrases and 0 hard-coded mandatory phrases.<br>2. The code files shall contain 0 hard-coded AI prompt texts; the prompts shall be kept as separate resources.<br>3. Each dictionary release and each prompt shall carry 1 version identifier (100% of releases and prompts). |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: Từ điển, prompt tách khỏi code, có phiên bản; Review kiến trúc |
| Priority | Medium |

⚠️ Not yet confirmed (Q13): Acceptance Criteria 2 và 3 — "prompt tách khỏi code" hiểu là prompt nằm ở tài nguyên riêng có phiên bản (phía Edge Function, C-1), không nằm trong mã; "có phiên bản" hiểu là mỗi bản từ điển (`dict_versions`) và mỗi prompt có 1 mã phiên bản; nguồn không nêu cách quản lý (ASSUMPTION A-F14-013, Q-spec-F14-10).

### 4.6.2 ASR Behind an Interface

| ID | LD_NFR_MAINTAINABILITY_241 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall access speech recognition only through the `AsrEngine` interface, so that an engine can be replaced without changing its callers, measured by an architecture review. |
| Acceptance Criteria | 1. The callers of speech recognition shall contain 0 references to a concrete engine.<br>2. At least 2 engines (Android SpeechRecognizer and sherpa-onnx) shall be usable through the `AsrEngine` interface. |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: ASR qua interface; Review kiến trúc<br>§6: ASR qua interface `AsrEngine` (`start()`, `stop()`, `onPartial(text, ts)`, `onFinal`, `onError(code)`) |
| Priority | Medium |

### 4.6.3 Reusable Matching Module

| ID | LD_NFR_MAINTAINABILITY_242 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall implement the matching logic as a module that does not depend on the Android framework, so that the module can be reused for iOS, measured by a dependency analysis of the module. |
| Acceptance Criteria | 1. The matching module shall contain 0 dependencies on the Android framework.<br>2. The unit tests of the matching module shall run on the JVM without a device or emulator (0 instrumented tests). |
| Verification | Analysis |
| Source reference | NFR-MAINT-001: logic so khớp là module dùng lại được cho iOS; Review kiến trúc<br>A-2: MVP chỉ làm Android; iOS để ở P2 |
| Priority | Medium |

⚠️ Not yet confirmed (Q14): Description và Acceptance Criteria — "dùng lại được cho iOS" đo bằng việc module không phụ thuộc Android và test chạy trên JVM; nguồn không nêu cách đo (ASSUMPTION A-F14-014, Q-spec-F14-11).

### 4.6.4 UI Strings in Resource Files

| ID | LD_NFR_MAINTAINABILITY_243 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep 100% of the user-visible strings in resource files, measured by static analysis of the code. |
| Acceptance Criteria | 1. The static analysis shall report 0 hard-coded user-visible strings in the code.<br>2. The MVP shall ship 1 language resource set (Vietnamese) and the P2 release shall ship 2 language resource sets (Vietnamese as the default and English) for the English UI of FR-SET-003 (PROP-01/B4). |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: 100% chuỗi trong tài nguyên; Review kiến trúc<br>FR-SET-003: MVP chỉ có tiếng Việt nhưng mọi chuỗi PHẢI đặt trong file tài nguyên<br>PROP-01/B4: bản dịch tiếng Anh là sản phẩm phát hành P2; chuỗi quy chiếu trong SRS vẫn là tiếng Việt (chủ dự án duyệt 2026-12-14) |
| Priority | Medium |

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 Screen (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DisplaySettings_UC_002_SC_MAIN_001,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_001,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_002,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_004,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_005 |
| HW Element | Screen |
| Impact Type | Usage |
| Impact Description | The SW shall use the Screen to lock or follow the display orientation of Live Mode and to apply the Live brightness to the app window while the session is in Live Mode. |
| Severity | Low |
| Risk | None identified. The Live brightness applies to the app window only and the previous window brightness is restored when the session ends, so the brightness of the device and of other apps is not changed. |

### 5.1.2 Vibration Motor (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AlertFeedback_UC_001_SC_ALTERNATE_001,<br>LD_AlertFeedback_UC_001_SC_ALTERNATE_002,<br>LD_AlertFeedback_UC_001_SC_EXCEPTION_001 |
| HW Element | Vibration Motor |
| Impact Type | Usage |
| Impact Description | The SW shall use the Vibration Motor to vibrate the device with one preview pulse of the chosen level (100 ms, 200 ms or 400 ms) when the user chooses a vibration level or turns the vibration on in S12, and to find out whether the device has a vibration motor before it offers the vibration control. |
| Severity | Low |
| Risk | None identified. The preview is one single pulse played in S12, outside a LIVE session, and a device without a vibration motor receives no pulse. |

### 5.1.3 Speaker / Bluetooth headset output (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AlertFeedback_UC_001_SC_ALTERNATE_002 |
| HW Element | Speaker / Bluetooth headset output |
| Impact Type | Usage |
| Impact Description | The SW shall use the Speaker / Bluetooth headset output to play the Ting sound once as a preview when the user turns on the Ting sound in S12. |
| Severity | Low |
| Risk | None identified. The preview plays the Ting sound once, in S12, outside a LIVE session. |

## 5.2 Operating System Impact

### 5.2.1 System night mode (uiMode) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AppTheme_UC_001_SC_ALTERNATE_002,<br>LD_AppTheme_UC_001_SC_EDGE_001,<br>LD_AppTheme_UC_001_SC_EDGE_002 |
| Resource Type | System night mode (uiMode) |
| Impact Type | Usage |
| Impact Description | The SW shall use the system night mode (uiMode) to choose the light or the dark palette while the app theme is "Theo hệ thống" and to apply the new palette when the user changes the night mode of the system. |
| Severity | Low |
| Risk | A running Live session may be disturbed - because Android can recreate the visible screen when the night mode of the system changes, which would reset a Live Mode screen that does not handle the change. |

### 5.2.2 Intent dispatch to the web browser (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AboutSupport_UC_001_SC_ALTERNATE_001,<br>LD_AboutSupport_UC_001_SC_ALTERNATE_002,<br>LD_AboutSupport_UC_001_SC_EXCEPTION_001 |
| Resource Type | Intent dispatch to the web browser |
| Impact Type | Usage |
| Impact Description | The SW shall use the intent dispatch to the web browser to ask the browser of the device to open the privacy policy page and the terms of use page, and shall load no web content inside the app. |
| Severity | Low |
| Risk | A page may not open - because the device may have no connection or no enabled browser to handle the address. |

### 5.2.3 Intent dispatch to the email app (mailto) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AboutSupport_UC_002_SC_MAIN_001,<br>LD_AboutSupport_UC_002_SC_EXCEPTION_001 |
| Resource Type | Intent dispatch to the email app (mailto) |
| Impact Type | Usage |
| Impact Description | The SW shall use the intent dispatch to the email app to open a new message addressed to the feedback address with a prefilled subject and body, and shall leave the sending to the user. |
| Severity | Low |
| Risk | The feedback message may not open - because the device may have no email app set up to handle a message addressed to an email address; the app then copies the address. |

### 5.2.4 Clipboard (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AboutSupport_UC_002_SC_EXCEPTION_001 |
| Resource Type | Clipboard |
| Impact Type | Usage |
| Impact Description | The SW shall use the clipboard to copy the feedback address when the device has no email app. |
| Severity | Low |
| Risk | None identified. The clipboard receives only the feedback address, which holds no user data. |

### 5.2.5 System dynamic color (wallpaper colors) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AppTheme_UC_002_SC_ALTERNATE_001,<br>LD_AppTheme_UC_002_SC_EDGE_001,<br>LD_AppTheme_UC_002_SC_EDGE_002,<br>LD_AppTheme_UC_002_SC_EXCEPTION_001 |
| Resource Type | System dynamic color (wallpaper colors) |
| Impact Type | Usage |
| Impact Description | The SW shall use the system dynamic color to derive the color palette of the themed screens from the wallpaper of the device on Android 12 or newer, to find out whether the system provides it, and to apply the new colors when the wallpaper changes. |
| Severity | Low |
| Risk | A derived palette may be hard to read - because its colors depend on the wallpaper chosen by the user; the SW calculates the contrast ratio and uses the default palette when a pair is below 4.5:1. |

### 5.2.6 Per-app language preference (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AppLanguage_UC_001_SC_MAIN_001,<br>LD_AppLanguage_UC_001_SC_ALTERNATE_001,<br>LD_AppLanguage_UC_001_SC_EDGE_001 |
| Resource Type | Per-app language preference |
| Impact Type | Usage |
| Impact Description | The SW shall use the per-app language preference of the system to apply the language chosen in S12 to all user-visible strings of the app and to keep the choice after an app restart. |
| Severity | Low |
| Risk | None identified. The language changes only in S12, which cannot be opened during a LIVE session, so no LIVE session is affected. |

⚠️ Not yet confirmed (Q29): Impact Description — mức hỗ trợ ngôn ngữ riêng từng app của Android và thư viện tương thích cho máy cũ chưa được đối chiếu tài liệu chính thức nên ghi UNKNOWN; SRS chỉ đặt hành vi quan sát được (ASSUMPTION A-F14-031, Q-beh-F14-09).

## 5.3 Communication Impact

### 5.3.1 Network connectivity state (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_AboutSupport_UC_001_SC_ALTERNATE_001,<br>LD_AboutSupport_UC_001_SC_ALTERNATE_002,<br>LD_AboutSupport_UC_001_SC_EXCEPTION_001 |
| Resource Type | Network connectivity state |
| Impact Type | Usage |
| Impact Description | The SW shall use the network connectivity state to decide whether the privacy policy page and the terms of use page can be opened or whether the message about the missing connection is displayed. |
| Severity | Low |
| Risk | A page may fail to load after the browser opens - because a network can be reported as connected while it cannot reach the internet, in which case the browser displays its own error page. |

## 5.4 Memory / Storage Impact

### 5.4.1 Local key-value storage (app preferences) (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_DisplaySettings_UC_001_SC_MAIN_001,<br>LD_DisplaySettings_UC_001_SC_ALTERNATE_001,<br>LD_DisplaySettings_UC_001_SC_EDGE_001,<br>LD_DisplaySettings_UC_001_SC_EDGE_002,<hr>LD_DisplaySettings_UC_002_SC_MAIN_001,<br>LD_DisplaySettings_UC_002_SC_MAIN_002,<br>LD_DisplaySettings_UC_002_SC_MAIN_003,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_001,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_002,<br>LD_DisplaySettings_UC_002_SC_ALTERNATE_003,<hr>LD_AppTheme_UC_001_SC_MAIN_001,<br>LD_AppTheme_UC_001_SC_ALTERNATE_001,<br>LD_AppTheme_UC_001_SC_ALTERNATE_002,<br>LD_AppTheme_UC_001_SC_EDGE_001,<hr>LD_AppTheme_UC_002_SC_MAIN_001,<br>LD_AppTheme_UC_002_SC_ALTERNATE_001,<br>LD_AppTheme_UC_002_SC_EXCEPTION_001,<hr>LD_DisplaySettings_UC_004_SC_MAIN_001,<br>LD_DisplaySettings_UC_004_SC_ALTERNATE_001,<br>LD_DisplaySettings_UC_004_SC_EDGE_001,<hr>LD_AlertFeedback_UC_001_SC_MAIN_001,<br>LD_AlertFeedback_UC_001_SC_ALTERNATE_001,<br>LD_AlertFeedback_UC_001_SC_ALTERNATE_002,<br>LD_AlertFeedback_UC_001_SC_EDGE_001 |
| Resource Type | Local key-value storage (app preferences) |
| Impact Type | Usage |
| Impact Description | The SW shall use the local key-value storage to persist the text size, the orientation, the mirror mode, the Live brightness, the app theme, the color palette, the teleprompter text color and line spacing, and the vibration and Ting sound settings so that they are kept after an app restart. |
| Severity | Low |
| Risk | None identified. Each scenario writes one small setting value when the user changes it. |

### 5.4.2 Room / SQLite database (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_PersonalKeywords_UC_001_SC_MAIN_001,<br>LD_PersonalKeywords_UC_001_SC_ALTERNATE_001,<br>LD_PersonalKeywords_UC_001_SC_ALTERNATE_002,<br>LD_PersonalKeywords_UC_001_SC_ALTERNATE_003,<br>LD_PersonalKeywords_UC_001_SC_EXCEPTION_001 |
| Resource Type | Room / SQLite database |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room / SQLite database to persist the personal keywords (phrase, level and owner) of the guest owner and of each account on the device, to read the list of the current owner, and to check the duplicate and the cap of 100 keywords before it saves a keyword. |
| Severity | Low |
| Risk | Keywords may be shown to another owner - because the keywords of the guest owner and of every account share the same database on the device, so each read must be limited to the current owner. |

Note: Các scenario của LD_DisplaySettings_UC_003 (SC_MAIN_001, SC_ALTERNATE_001, SC_EDGE_001), LD_DisplaySettings_UC_005 (thứ tự mục của S12), LD_AppTheme_UC_001_SC_ALTERNATE_003 (S10 và S14 giữ Pure Black), LD_AboutSupport_UC_001_SC_MAIN_001 (hiển thị phiên bản và 5 mục), LD_AboutSupport_UC_001_SC_ALTERNATE_003 (danh sách giấy phép đóng gói sẵn trong app), LD_AboutSupport_UC_001_SC_ALTERNATE_004 (phát lại màn hình S01 có sẵn) và LD_AppLanguage_UC_001_SC_EXCEPTION_001 (hiện chuỗi tiếng Việt có sẵn thay cho chuỗi chưa dịch) chỉ vẽ giao diện của chính app (màu, font, vùng chạm, tần số nhấp nháy, thứ tự mục, nội dung đóng gói) nên không có mục nào ở section 5 theo quy tắc của playbook Environment. Mọi scenario còn lại được trích ở ít nhất một bảng.

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| FR-SET-001 | LD_DisplaySettings_UC_001_SC_MAIN_001, LD_DisplaySettings_UC_001_SC_ALTERNATE_001, LD_DisplaySettings_UC_001_SC_EDGE_001, LD_DisplaySettings_UC_001_SC_EDGE_002, LD_DisplaySettings_UC_002_SC_MAIN_001, LD_DisplaySettings_UC_002_SC_MAIN_002, LD_DisplaySettings_UC_002_SC_MAIN_003, LD_DisplaySettings_UC_002_SC_ALTERNATE_001, LD_DisplaySettings_UC_002_SC_ALTERNATE_002, LD_DisplaySettings_UC_002_SC_ALTERNATE_003, LD_DisplaySettings_UC_002_SC_ALTERNATE_004, LD_DisplaySettings_UC_002_SC_ALTERNATE_005 |
| FR-SET-002 | Out of scope — chế độ riêng tư (mặc định BẬT) thuộc AccountPrivacy; F14 chỉ phủ phần hiển thị của S12 và vị trí mục "Quyền riêng tư" trong S12 (LD_DisplaySettings_UC_005_SC_MAIN_001) |
| FR-SET-003 | LD_AppLanguage_UC_001_SC_MAIN_001, LD_AppLanguage_UC_001_SC_ALTERNATE_001, LD_AppLanguage_UC_001_SC_EDGE_001, LD_AppLanguage_UC_001_SC_EXCEPTION_001, LD_NFR_MAINTAINABILITY_243 — giao diện tiếng Anh ở phát hành P2 (PROP-01/B4); MVP chỉ có tiếng Việt, ràng buộc "mọi chuỗi trong file tài nguyên" được phủ bởi LD_NFR_MAINTAINABILITY_243 |
| NFR-USE-001 | LD_NFR_USABILITY_001 |
| NFR-A11Y-001 | LD_NFR_ACCESSIBILITY_001, LD_NFR_ACCESSIBILITY_241, LD_NFR_ACCESSIBILITY_242, LD_DisplaySettings_UC_003_SC_MAIN_001, LD_DisplaySettings_UC_003_SC_ALTERNATE_001, LD_DisplaySettings_UC_003_SC_EDGE_001, LD_NFR_ACCESSIBILITY_243, LD_AppTheme_UC_001_SC_MAIN_001, LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_AppTheme_UC_001_SC_ALTERNATE_002, LD_AppTheme_UC_001_SC_ALTERNATE_003, LD_AppTheme_UC_002_SC_MAIN_001, LD_AppTheme_UC_002_SC_ALTERNATE_001, LD_AppTheme_UC_002_SC_EXCEPTION_001, LD_DisplaySettings_UC_004_SC_MAIN_001, LD_DisplaySettings_UC_004_SC_ALTERNATE_001, LD_AlertFeedback_UC_001_SC_MAIN_001 |
| NFR-MAINT-001 | LD_NFR_MAINTAINABILITY_001, LD_NFR_MAINTAINABILITY_241, LD_NFR_MAINTAINABILITY_242, LD_NFR_MAINTAINABILITY_243 |
| A-2 | Out of scope — MVP chỉ Android, iOS để ở P2; ràng buộc dùng lại được cho iOS ở LD_NFR_MAINTAINABILITY_242 |
| PROP-01/A1 | LD_NFR_USABILITY_001 |
| PROP-01/A3 | LD_DisplaySettings_UC_005_SC_MAIN_001, LD_DisplaySettings_UC_005_SC_ALTERNATE_001 |
| PROP-01/B0 | LD_DisplaySettings_UC_003_SC_MAIN_001, LD_NFR_ACCESSIBILITY_001 |
| PROP-01/B1 | LD_AppTheme_UC_001_SC_MAIN_001, LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_AppTheme_UC_001_SC_ALTERNATE_002, LD_AppTheme_UC_001_SC_ALTERNATE_003, LD_AppTheme_UC_001_SC_EDGE_001, LD_AppTheme_UC_001_SC_EDGE_002, LD_NFR_ACCESSIBILITY_243, LD_DisplaySettings_UC_005_SC_MAIN_001, LD_DisplaySettings_UC_005_SC_ALTERNATE_001 |
| PROP-01/B2 (Release P2) | LD_AppTheme_UC_002_SC_MAIN_001, LD_AppTheme_UC_002_SC_ALTERNATE_001, LD_AppTheme_UC_002_SC_EDGE_001, LD_AppTheme_UC_002_SC_EDGE_002, LD_AppTheme_UC_002_SC_EXCEPTION_001, LD_NFR_ACCESSIBILITY_243 |
| PROP-01/B3 (Release P2) | LD_DisplaySettings_UC_004_SC_MAIN_001, LD_DisplaySettings_UC_004_SC_ALTERNATE_001, LD_DisplaySettings_UC_004_SC_EDGE_001 |
| PROP-01/B4 (Release P2) | LD_AppLanguage_UC_001_SC_MAIN_001, LD_AppLanguage_UC_001_SC_ALTERNATE_001, LD_AppLanguage_UC_001_SC_EDGE_001, LD_AppLanguage_UC_001_SC_EXCEPTION_001, LD_NFR_MAINTAINABILITY_243 |
| PROP-01/B5 (Release P2) | LD_AlertFeedback_UC_001_SC_MAIN_001, LD_AlertFeedback_UC_001_SC_ALTERNATE_001, LD_AlertFeedback_UC_001_SC_ALTERNATE_002, LD_AlertFeedback_UC_001_SC_EDGE_001, LD_AlertFeedback_UC_001_SC_EXCEPTION_001 |
| PROP-01/B7 | LD_AboutSupport_UC_001_SC_MAIN_001, LD_AboutSupport_UC_001_SC_ALTERNATE_001, LD_AboutSupport_UC_001_SC_ALTERNATE_002, LD_AboutSupport_UC_001_SC_ALTERNATE_003, LD_AboutSupport_UC_001_SC_ALTERNATE_004, LD_AboutSupport_UC_001_SC_EXCEPTION_001, LD_AboutSupport_UC_002_SC_MAIN_001, LD_AboutSupport_UC_002_SC_EXCEPTION_001 |
| PROP-01/C2 (Release P2) | LD_PersonalKeywords_UC_001_SC_MAIN_001, LD_PersonalKeywords_UC_001_SC_ALTERNATE_001, LD_PersonalKeywords_UC_001_SC_ALTERNATE_002, LD_PersonalKeywords_UC_001_SC_ALTERNATE_003, LD_PersonalKeywords_UC_001_SC_EXCEPTION_001 |
