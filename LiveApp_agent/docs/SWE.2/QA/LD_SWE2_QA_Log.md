# Q&A Log — SWE.2 (merged index of the 14 SADs)

**Project:** LD (Livestream Director)  
**Created:** 2026-12-24  
**Source of truth:** the per-Function logs `QA/<Function>_QA_Log.md` and `QA/SharedPorts_QA_Log.md` (decisions `A-SP-01..A-SP-72`). This file is an index generated from them; fix a row in its own log, then regenerate.

## 1. Counts per Function

| Function | Decisions A-Fnn | Q-spec (Open) | Q-if (Open) | Q-des (Open) | Q-beh (Open) |
|---|---|---|---|---|---|
| F01 AccountPrivacy | 95 | 6 (1) | 5 (1) | 11 (0) | 2 (0) |
| F02 SessionSetup | 80 | 8 (1) | 6 (0) | 5 (0) | 8 (0) |
| F03 ScriptAI | 53 | 7 (5) | 4 (0) | 2 (0) | 4 (0) |
| F04 PreCheck | 45 | 4 (3) | 5 (0) | 1 (0) | 2 (0) |
| F05 TextMatcher | 47 | 2 (0) | 4 (0) | 2 (0) | 1 (0) |
| F06 TimelinePlanner | 57 | 7 (0) | 3 (0) | 4 (0) | 2 (0) |
| F07 LiveTeleprompter | 49 | 4 (1) | 9 (0) | 3 (0) | 7 (0) |
| F08 LiveGuardian | 66 | 3 (0) | 7 (0) | 2 (0) | 6 (0) |
| F09 LiveDirectorClock | 52 | 5 (1) | 12 (0) | 4 (0) | 7 (0) |
| F10 LiveSessionLifecycle | 112 | 9 (3) | 4 (0) | 9 (0) | 6 (0) |
| F11 PostLiveReport | 57 | 6 (2) | 5 (0) | 5 (0) | 4 (0) |
| F12 DictionarySync | 59 | 5 (3) | 3 (0) | 1 (0) | 2 (0) |
| F13 BillingEntitlement | 60 | 4 (2) | 3 (0) | 1 (0) | 4 (0) |
| F14 AppSettings | 84 | 5 (1) | 8 (1) | 6 (0) | 4 (0) |
| **Total** | 916 | 75 (23) | 78 (2) | 56 (0) | 59 (0) |

Shared decisions of the coordinator: see `SharedPorts_QA_Log.md` (A-SP-01..A-SP-72). Q-des and Q-if rows marked `Closed` were answered by those decisions (Change note names the decision).

## 2. Rows that need the project owner

Rows labelled `Cần chủ dự án`, `Đổi ràng buộc` or `Đổi nguồn` (PD-09) and still Open. Nothing here blocks SWE.3; each has a default in its own log.

| ID | Question (clipped) | Status |
|---|---|---|
| Q-spec-F03-13 | **Cần chủ dự án.** Nhà cung cấp AI, tên model (`app_config.ai_model`), giá mỗi lượt gọi và khóa API chưa được chọn. SRS chỉ nêu cấu hình `ai_model` ở E.3 và chi phí là 1 lượt cho một kịch bản (0,25 cho một block). API structured … | Open |
| Q-spec-F13-09 | **Cần chủ dự án (chỉ còn số tiền).** Số tiền `PRICE_X1` và `PRICE_X2` của Pro tháng và Pro năm chưa có. Mã sản phẩm và base plan đã được chủ dự án trả lời (PROP-02 mục 4): `ld_pro_monthly` (base plan `monthly`) và `ld_pro_yearly`… | Open |

## 3. Open design and interface questions across Functions

Open `Q-des` and `Q-if` rows after the reconciliation of 2026-12-24 (questions that still ask another Function or the coordinator for something).

| ID | Question (clipped) |
|---|---|
| Q-if-F01-01 | Nơi nhận telemetry ẩn danh: bảng Postgres `telemetry_events` của Supabase, chỉ INSERT (RLS). Đây là việc đưa dữ liệu (ẩn danh, chỉ khi đồng ý (c)) ra một dịch vụ ngoài; chủ dự án xác nhận được không? |
| Q-if-F14-04 | `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL` là cấu hình build do chủ dự án cung cấp; SAD chỉ có tên, chưa có giá trị |

(2 rows.)

## 4. PROP-03 (24-Dec-2026)

The project owner approved PROP-03 (`../../SWE.1/PROPOSALS.md`). Eight logs have a "PROP-03 (24-Dec-2026)" section, one row per item: TextMatcher (M1–M6, forbidden index), AppSettings (U1, U3), LiveTeleprompter (U1, U3), LiveSessionLifecycle (U2, U5), LiveGuardian (U4, U6, M4), LiveDirectorClock (U5, U7), PreCheck (M4), PostLiveReport (M4).

One row found while applying U4, **Q-beh-F10-24** (the recognizer was not restarted in `PAUSED_MANUAL`), was closed the same day by the coordinator decision A-SP-72: the SAD now follows the approved SRS.
