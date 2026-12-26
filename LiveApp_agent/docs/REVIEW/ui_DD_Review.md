# ui — DD Review Report

- Date: 2026-12-24. Mode: dd. SDD hash (sau review): `4bb7a2a3a83b8114805913ba535c5c5e04bfe4ee4a4ac7896c5a7da3c48c5a3f`. DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của module `ui`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 ui. Không có repo git.
- **Tính độc lập: đây là tự review** — cùng một agent viết SDD và review. Chưa có người hay agent thứ hai đọc lại.

## 1. Verdict

PASS có điều kiện. Findings: 2 Major, 2 Minor (2 FIXED, 2 còn chờ chủ dự án). Matrix 1: 10 phần tử, 0 MISSING, 2 PARTIAL.

Validator trước review: `validate_phase_b.py` 0 FAIL / 1 WARN (chưa có mã); `validate_phase_c.py` 0 FAIL / 7 WARN (gói theo SAD).

## 2. Findings

| ID | Severity | Category | Location | Mô tả | Hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-DD-001 | Minor | Consistency | §4 bốn sequence Exception | Không có nhánh `alt [<điều kiện lỗi>]` | Validator phase B WARN | Thêm nhánh alt | FIXED |
| RV-DD-002 | Major | Completeness | §6.1 AlertOverlay.kt | Composable chưa viết nên phần vẽ (màu, vị trí, nháy tối đa 3 lần/giây) chưa hiện thực, chưa test | SRS UC_001 phần hiển thị | Viết khi có module app Android | OPEN → chủ dự án (Q-001) |
| RV-DD-003 | Minor | UX | §3 CMP_UI_UT_001 showForbidden | Banner mức 2 thay ngay banner mức 3 đang hiện | Đúng A-F08-132 nhưng người bán có thể lỡ cảnh báo đỏ | Ưu tiên mức cao | OPEN → chủ dự án (Q-002) |
| RV-DD-004 | Major | Correctness | §3 CMP_UI_UT_001 detach (phát hiện khi viết mã) | Gỡ pane xóa thẻ nhắc trong khi tracker vẫn coi thẻ đang mở | Gắn lại thì mất thẻ và không có nhắc mới | Giữ thẻ chưa đánh dấu, đối chiếu khi gắn lại (A-004) | FIXED |

## 3. Coverage Matrix

### Matrix 1 — SWE.2 → SWE.3

| # | SWE.2 element | Loại | SWE.3 vị trí | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 GuardianPresenter | Component | §2.2, §3 CMP_UI_UT_001 | COVERED | — |
| 2 | §2.2 AlertOverlay | Component | §2.3 (Composable), §6.1; chưa sinh mã | PARTIAL | RV-DD-002 |
| 3 | §2.4 #25 GuardianPresenter.state | Provided | CMP_UI_UT_001_MT_001 | COVERED | — |
| 4 | §2.4 #26 GuardianPresenter.onEvent | Provided | CMP_UI_UT_001_MT_002 | COVERED | — |
| 5 | §2.4 #28 AlertOverlay.render | Provided | §2.3 AlertOverlay | COVERED | — |
| 6 | §2.4 #3 GuardianEngine.alerts | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 7 | §2.4 #4 GuardianEngine.mandatoryStatus | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 8 | §2.4 #46 AppDispatchers.main | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 9 | §2.4 #55 LiveDisplayStandards.flashSchedule | Required | Chỉ AlertOverlay gọi; chưa sinh mã | PARTIAL | RV-DD-002 |
| 10 | §2.4 #56 GuardianEngine.warningsOff | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |

### Matrix 2 — SWE.3 → nguồn

Diện a: trace được về SWE.2 / SWE.1. Diện b: quyết định thiết kế của SWE.3.

| # | SWE.3 element | Diện | Nguồn | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 CMP_UI_UT_001 GuardianPresenter | a | SAD §2.2.1 GuardianPresenter; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 | OK | — |
| 2 | CMP_UI_UT_001_MT_001 GuardianPresenter.state | a | SAD §2.4 | OK | — |
| 3 | CMP_UI_UT_001_MT_002 GuardianPresenter.onEvent | a | SAD §2.4 | OK | — |
| 4 | CMP_UI_UT_001_MT_003 GuardianPresenter.attach | b | Phục vụ GuardianPresenter | OK | — |
| 5 | CMP_UI_UT_001_MT_004 GuardianPresenter.detach | b | Phục vụ GuardianPresenter | OK | — |
| 6 | CMP_UI_UT_001_MT_005 GuardianPresenter.onAlert | b | Phục vụ GuardianPresenter | OK | — |
| 7 | CMP_UI_UT_001_MT_006 GuardianPresenter.showForbidden | b | Phục vụ GuardianPresenter | OK | — |
| 8 | CMP_UI_UT_001_MT_007 GuardianPresenter.showReminder | b | Phục vụ GuardianPresenter | OK | — |
| 9 | CMP_UI_UT_001_MT_008 GuardianPresenter.onStatus | b | Phục vụ GuardianPresenter | OK | — |
| 10 | CMP_UI_UT_001_MT_009 GuardianPresenter.restart | b | Phục vụ GuardianPresenter | OK | — |

### Matrix 3 — Hành vi UI → SWE.3

| # | Screen + Item | Nguồn | SWE.3 vị trí | Kết quả |
|---|---|---|---|---|
| 1 | S10 viền đỏ 3 s | SRS UC_001 MAIN_001 | CMP_UI_UT_001_MT_006; vẽ: AlertOverlay (chưa sinh) | PARTIAL |
| 2 | S10 banner mức 3 / mức 2 | SRS UC_001 MAIN_001, ALTERNATE_001 | CMP_UI_UT_001_MT_006 | PARTIAL |
| 3 | S10 nhãn 'từ do bạn thêm' | SRS UC_001 ALTERNATE_007/008 | BannerUi.personalLabel | PARTIAL |
| 4 | S10 thẻ nhắc và ✓ | SRS UC_001 MandatoryPhrase | CMP_UI_UT_001_MT_007, MT_008 | PARTIAL |
| 5 | S10 dòng 'Cảnh báo từ cấm đang tắt' | SRS UC_001 EXCEPTION_004 | AlertUiState.warningsOff | PARTIAL |

PARTIAL: trạng thái đã thiết kế; phần vẽ chờ AlertOverlay.

### Scenario SRS → T-SEQ

| # | SRS scenario | SWE.3 vị trí | Kết quả |
|---|---|---|---|
| 1 | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | §4 SEQ YellowBanner | COVERED |
| 2 | LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | §4 SEQ NothingForLevelOne | COVERED |
| 3 | LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | §4 SEQ FinalBanner | COVERED |
| 4 | LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | §4 SEQ OfflineBanner | COVERED |
| 5 | LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | §4 SEQ RemoveOffLine | COVERED |
| 6 | LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | §4 SEQ BannerNoVibration | COVERED |
| 7 | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | §4 SEQ PersonalYellow | COVERED |
| 8 | LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | §4 SEQ PersonalRed | COVERED |
| 9 | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | §4 SEQ OffLineFallback | COVERED |
| 10 | LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | §4 SEQ OffLineInterrupted | COVERED |
| 11 | LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | §4 SEQ BannerDespiteStore | COVERED |
| 12 | LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | §4 SEQ OffLineDeaf | COVERED |
| 13 | LD_GuardianAlert_UC_001_SC_MAIN_001 | §4 SEQ BorderAndBanner | COVERED |
| 14 | LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | §4 SEQ ReplaceBanner | COVERED |
| 15 | LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | §4 SEQ NoBannerAllowlist | COVERED |
| 16 | LD_GuardianAlert_UC_002_SC_EDGE_001 | §4 SEQ BannerAgain | COVERED |
| 17 | LD_GuardianAlert_UC_002_SC_EDGE_002 | §4 SEQ NoBannerNearMiss | COVERED |
| 18 | LD_GuardianAlert_UC_002_SC_MAIN_001 | §4 SEQ NoRepeat | COVERED |
| 19 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | §4 SEQ ShowCardProduct | COVERED |
| 20 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | §4 SEQ CheckCard | COVERED |
| 21 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | §4 SEQ SaidWithoutCard | COVERED |
| 22 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | §4 SEQ NoCard | COVERED |
| 23 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | §4 SEQ RemoveCardAtEnd | COVERED |
| 24 | LD_MandatoryPhrase_UC_001_SC_EDGE_001 | §4 SEQ ShowCardAtFifteen | COVERED |
| 25 | LD_MandatoryPhrase_UC_001_SC_EDGE_002 | §4 SEQ CheckCardFourteen | COVERED |
| 26 | LD_MandatoryPhrase_UC_001_SC_EDGE_003 | §4 SEQ CardStays | COVERED |
| 27 | LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | §4 SEQ NoCardPaused | COVERED |
| 28 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 | §4 SEQ ShowCard | COVERED |

## 4. Quyết định BASELINE_ALIGN

SKIPPED: module chưa có mã trước lần thiết kế này (`src/ui` chưa tồn tại).
