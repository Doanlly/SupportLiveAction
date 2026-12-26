# live-engine — DD Review Report

- Date: 2026-12-24. Mode: dd. SDD hash (sau review): `f43d4e17be54121c895d148246f4d9a8a45c446c411106bf131a1d124fe7c1c1`. DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của module `live-engine`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 live-engine. Không có repo git.
- **Tính độc lập: đây là tự review** — cùng một agent viết SDD và review. Chưa có người hay agent thứ hai đọc lại.

## 1. Verdict

PASS có điều kiện. Findings: 3 Major, 4 Minor (3 FIXED, 1 còn chờ chủ dự án). Matrix 1: 45 phần tử, 0 MISSING, 0 PARTIAL.

Validator trước review: `validate_phase_b.py` 0 FAIL / 1 WARN (chưa có mã nguồn); `validate_phase_c.py` 1 FAIL (package root `liveengine`, Q-002) / 17 WARN (gói không có đoạn tên layer, theo SAD). Bản sao validator với ánh xạ `live-engine → live`: 0 FAIL / 17 WARN.

## 2. Findings

| ID | Severity | Category | Location | Mô tả | Hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-DD-001 | Major | Correctness | §3 CMP_LIVE_UT_003 isTarget | Luật trigger `SESSION_START` cùng category được chọn ở mốc PRODUCT_CHANGE | Trái SAD A-F08-128 (session_start không nhắc) | Loại `SESSION_START` trong isTarget | FIXED |
| RV-DD-002 | Major | Correctness | §3 CMP_LIVE_UT_002 select (A-F08-210) | Câu nói mới bắt đầu trong 2 s sau final, đã quá 10 s từ lần báo, bị coi là 'nhìn thấy liên tục' | Bỏ sót cảnh báo, trái SRS UC_002_SC_EDGE_001 | Thêm `endUtterance()` khi có final (A-024) | FIXED |
| RV-DD-003 | Minor | Consistency | §4 SEQ_..._Exc_StoreFailure_DD | Không có nhánh lỗi của `GuardianTechLog.write` (LOG_WRITE_FAILED) | Validator phase B WARN | Thêm nhánh alt | FIXED |
| RV-DD-004 | Major | SpecConflict | §3 CMP_LIVE_UT_002 select (A-F08-122) | Hai cụm cấm mới trong một final: cụm thứ hai không báo, không ghi | Báo cáo sau live thiếu sự kiện | Ghi sự kiện cho mọi cụm đủ điều kiện; cần sửa SAD | OPEN → chủ dự án (Q-001); code theo SAD |
| RV-DD-005 | Minor | SpecConflict | SAD §2.2.1.3 | Câu nói `warningsOff` = false khi PAUSED_MANUAL, trái SAD §2.4, §3.2 và SRS v0.4 | Người đọc SAD có thể làm sai | Sửa ở SWE.2 | ACCEPTED (A-023), thiết kế theo SRS |
| RV-DD-006 | Minor | Convention | §6.1 | Package `app.livedirector.live` thay vì `liveengine` | validate_phase_c FAIL 1 | Chủ dự án chọn quy ước | ACCEPTED (Q-002, A-014) |
| RV-DD-007 | Minor | ReverseTrace | §2.2, §2.3 | `AlertCooldown` và port `ViolationJournal` không có trong SAD | Tách để đúng AR-01 và test riêng | SWE.2 bổ sung nếu đồng ý | ACCEPTED (A-001, A-002) |

## 3. Coverage Matrix

### Matrix 1 — SWE.2 → SWE.3

| # | SWE.2 element | Loại | SWE.3 vị trí | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 GuardianEngine | Component | §2.2, §3 CMP_LIVE_UT_001 | COVERED | — |
| 2 | §2.2 MandatoryPhraseTracker | Component | §2.2, §3 CMP_LIVE_UT_003 | COVERED | — |
| 3 | §2.2 AlertDispatcher | Component | §2.2, §3 CMP_LIVE_UT_004 | COVERED | — |
| 4 | §2.2 ViolationLogger | Component | §2.2, §3 CMP_LIVE_UT_005 | COVERED | — |
| 5 | §2.2 GuardianTechLog | Component | §2.2, §3 CMP_LIVE_UT_006 | COVERED | — |
| 6 | §2.4 #1 GuardianEngine.arm | Provided | CMP_LIVE_UT_001_MT_001 | COVERED | — |
| 7 | §2.4 #2 GuardianEngine.disarm | Provided | CMP_LIVE_UT_001_MT_002 | COVERED | — |
| 8 | §2.4 #3 GuardianEngine.alerts | Provided | CMP_LIVE_UT_001_MT_003 | COVERED | — |
| 9 | §2.4 #4 GuardianEngine.mandatoryStatus | Provided | CMP_LIVE_UT_001_MT_004 | COVERED | — |
| 10 | §2.4 #5 GuardianEngine.onMilestone | Provided | CMP_LIVE_UT_001_MT_005 | COVERED | — |
| 11 | §2.4 #6 AlertSink.dispatch | Provided | port AlertSink; CMP_LIVE_UT_004_MT_001 | COVERED | — |
| 12 | §2.4 #7 ViolationLogger.record | Provided | CMP_LIVE_UT_005_MT_002 | COVERED | — |
| 13 | §2.4 #8 ViolationLogger.recordMandatory | Provided | CMP_LIVE_UT_005_MT_003 | COVERED | — |
| 14 | §2.4 #19 GuardianTechLog.write | Provided | CMP_LIVE_UT_006_MT_001 | COVERED | — |
| 15 | §2.4 #20 MandatoryPhraseTracker.load | Provided | CMP_LIVE_UT_003_MT_001 | COVERED | — |
| 16 | §2.4 #21 MandatoryPhraseTracker.onSpeech | Provided | CMP_LIVE_UT_003_MT_002 | COVERED | — |
| 17 | §2.4 #22 MandatoryPhraseTracker.onMilestone | Provided | CMP_LIVE_UT_003_MT_003 | COVERED | — |
| 18 | §2.4 #23 MandatoryPhraseTracker.finish | Provided | CMP_LIVE_UT_003_MT_004 | COVERED | — |
| 19 | §2.4 #24 MandatoryPhraseTracker.snapshot | Provided | CMP_LIVE_UT_003_MT_005 | COVERED | — |
| 20 | §2.4 #52 ViolationLogger.start | Provided | CMP_LIVE_UT_005_MT_001 | COVERED | — |
| 21 | §2.4 #53 ViolationLogger.flush | Provided | CMP_LIVE_UT_005_MT_004 | COVERED | — |
| 22 | §2.4 #54 GuardianTechLog.purgeOlderThan | Provided | CMP_LIVE_UT_006_MT_002 | COVERED | — |
| 23 | §2.4 #56 GuardianEngine.warningsOff | Provided | CMP_LIVE_UT_001_MT_006 | COVERED | — |
| 24 | §2.4 #29 AsrEngine.partials | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 25 | §2.4 #30 AsrEngine.finals | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 26 | §2.4 #31 LiveStateReader.state | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 27 | §2.4 #32 SessionRepository.config | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 28 | §2.4 #33 ProductRepository.products | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 29 | §2.4 #34 DictionaryStore.snapshot | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 30 | §2.4 #35 PersonalKeywordStore.current | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 31 | §2.4 #36 EntitlementRepository.current | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 32 | §2.4 #37 EffectiveRulesResolver.resolve | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 33 | §2.4 #38 Matcher.buildIndex | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 34 | §2.4 #39 Matcher.findForbidden | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 35 | §2.4 #40 Matcher.coverage | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 36 | §2.4 #41 AppSettingsStore.feedback | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 37 | §2.4 #42 HapticPlayer.pulse | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 38 | §2.4 #44 TimeSource.nowMs | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 39 | §2.4 #45 TimeSource.elapsedNanos | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 40 | §2.4 #47 AppDispatchers.matcher | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 41 | §2.4 #48 AppDispatchers.default | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 42 | §2.4 #49 AppDispatchers.io | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 43 | §2.4 #50 AppStartGate.await | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 44 | §2.4 #57 AsrEngine.state | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 45 | §3.1.1 LD_LiveGuardian_INIT_SQ_001 | Sequence | §4 UC_001 Main (arm), CMP_LIVE_UT_001_MT_002 | COVERED | — |

### Matrix 2 — SWE.3 → nguồn

Diện a: trace được về SWE.2 / SWE.1. Diện b: quyết định thiết kế của SWE.3.

| # | SWE.3 element | Diện | Nguồn | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 CMP_LIVE_UT_001 GuardianEngine | a | SAD §2.2.1 GuardianEngine; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 | OK | — |
| 2 | CMP_LIVE_UT_001_MT_001 GuardianEngine.arm | a | SAD §2.4 | OK | — |
| 3 | CMP_LIVE_UT_001_MT_002 GuardianEngine.disarm | a | SAD §2.4 | OK | — |
| 4 | CMP_LIVE_UT_001_MT_003 GuardianEngine.alerts | a | SAD §2.4 | OK | — |
| 5 | CMP_LIVE_UT_001_MT_004 GuardianEngine.mandatoryStatus | a | SAD §2.4 | OK | — |
| 6 | CMP_LIVE_UT_001_MT_005 GuardianEngine.onMilestone | a | SAD §2.4 | OK | — |
| 7 | CMP_LIVE_UT_001_MT_006 GuardianEngine.warningsOff | a | SAD §2.4 | OK | — |
| 8 | CMP_LIVE_UT_001_MT_007 GuardianEngine.load | b | Phục vụ GuardianEngine | OK | — |
| 9 | CMP_LIVE_UT_001_MT_008 GuardianEngine.startCollectors | b | Phục vụ GuardianEngine | OK | — |
| 10 | CMP_LIVE_UT_001_MT_009 GuardianEngine.evaluate | b | Phục vụ GuardianEngine | OK | — |
| 11 | CMP_LIVE_UT_001_MT_010 GuardianEngine.report | b | Phục vụ GuardianEngine | OK | — |
| 12 | CMP_LIVE_UT_001_MT_011 GuardianEngine.apply | b | Phục vụ GuardianEngine | OK | — |
| 13 | CMP_LIVE_UT_001_MT_012 GuardianEngine.recordMandatory | b | Phục vụ GuardianEngine | OK | — |
| 14 | CMP_LIVE_UT_001_MT_013 GuardianEngine.onPhase | b | Phục vụ GuardianEngine | OK | — |
| 15 | CMP_LIVE_UT_001_MT_014 GuardianEngine.onAsrState | b | Phục vụ GuardianEngine | OK | — |
| 16 | CMP_LIVE_UT_001_MT_015 GuardianEngine.updateWarningsOff | b | Phục vụ GuardianEngine | OK | — |
| 17 | CMP_LIVE_UT_001_MT_016 GuardianEngine.finishSession | b | Phục vụ GuardianEngine | OK | — |
| 18 | CMP_LIVE_UT_001_MT_017 GuardianEngine.release | b | Phục vụ GuardianEngine | OK | — |
| 19 | CMP_LIVE_UT_001_MT_018 GuardianEngine.elapsedSeconds | b | Phục vụ GuardianEngine | OK | — |
| 20 | §2.2 CMP_LIVE_UT_002 AlertCooldown | b | SAD §2.2.1 GuardianEngine; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002 | OK | — |
| 21 | CMP_LIVE_UT_002_MT_001 AlertCooldown.select | b | Phục vụ AlertCooldown | OK | — |
| 22 | CMP_LIVE_UT_002_MT_002 AlertCooldown.clear | b | Phục vụ AlertCooldown | OK | — |
| 23 | CMP_LIVE_UT_002_MT_003 AlertCooldown.endUtterance | b | Phục vụ AlertCooldown | OK | — |
| 24 | CMP_LIVE_UT_002_MT_004 AlertCooldown.isSuppressed | b | Phục vụ AlertCooldown | OK | — |
| 25 | §2.2 CMP_LIVE_UT_003 MandatoryPhraseTracker | a | SAD §2.2.1 MandatoryPhraseTracker; SRS LD_MandatoryPhrase_UC_001 | OK | — |
| 26 | CMP_LIVE_UT_003_MT_001 MandatoryPhraseTracker.load | a | SAD §2.4 | OK | — |
| 27 | CMP_LIVE_UT_003_MT_002 MandatoryPhraseTracker.onSpeech | a | SAD §2.4 | OK | — |
| 28 | CMP_LIVE_UT_003_MT_003 MandatoryPhraseTracker.onMilestone | a | SAD §2.4 | OK | — |
| 29 | CMP_LIVE_UT_003_MT_004 MandatoryPhraseTracker.finish | a | SAD §2.4 | OK | — |
| 30 | CMP_LIVE_UT_003_MT_005 MandatoryPhraseTracker.snapshot | a | SAD §2.4 | OK | — |
| 31 | CMP_LIVE_UT_003_MT_006 MandatoryPhraseTracker.restore | b | Phục vụ MandatoryPhraseTracker | OK | — |
| 32 | CMP_LIVE_UT_003_MT_007 MandatoryPhraseTracker.isTarget | b | Phục vụ MandatoryPhraseTracker | OK | — |
| 33 | CMP_LIVE_UT_003_MT_008 MandatoryPhraseTracker.isDue | b | Phục vụ MandatoryPhraseTracker | OK | — |
| 34 | §2.2 CMP_LIVE_UT_004 AlertDispatcher | a | SAD §2.2.1 AlertDispatcher; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 | OK | — |
| 35 | CMP_LIVE_UT_004_MT_001 AlertDispatcher.dispatch | b | Phục vụ AlertDispatcher | OK | — |
| 36 | §2.2 CMP_LIVE_UT_005 ViolationLogger | a | SAD §2.2.1 ViolationLogger; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 | OK | — |
| 37 | CMP_LIVE_UT_005_MT_001 ViolationLogger.start | a | SAD §2.4 | OK | — |
| 38 | CMP_LIVE_UT_005_MT_002 ViolationLogger.record | a | SAD §2.4 | OK | — |
| 39 | CMP_LIVE_UT_005_MT_003 ViolationLogger.recordMandatory | a | SAD §2.4 | OK | — |
| 40 | CMP_LIVE_UT_005_MT_004 ViolationLogger.flush | a | SAD §2.4 | OK | — |
| 41 | CMP_LIVE_UT_005_MT_005 ViolationLogger.enqueue | b | Phục vụ ViolationLogger | OK | — |
| 42 | CMP_LIVE_UT_005_MT_006 ViolationLogger.store | b | Phục vụ ViolationLogger | OK | — |
| 43 | §2.2 CMP_LIVE_UT_006 GuardianTechLog | a | SAD §2.2.1 GuardianTechLog; SRS LD_GuardianAlert_UC_001 | OK | — |
| 44 | CMP_LIVE_UT_006_MT_001 GuardianTechLog.write | a | SAD §2.4 | OK | — |
| 45 | CMP_LIVE_UT_006_MT_002 GuardianTechLog.purgeOlderThan | a | SAD §2.4 | OK | — |
| 46 | CMP_LIVE_UT_006_MT_003 GuardianTechLog.deleteExpired | b | Phục vụ GuardianTechLog | OK | — |

### Matrix 3 — Hành vi UI → SWE.3

Module `live-engine` không vẽ màn hình; hành vi hiển thị nằm ở SDD `ui`.

### Scenario SRS → T-SEQ

| # | SRS scenario | SWE.3 vị trí | Kết quả |
|---|---|---|---|
| 1 | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | §4 SEQ SeverityTwo | COVERED |
| 2 | LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | §4 SEQ SeverityOne | COVERED |
| 3 | LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | §4 SEQ FinalResult | COVERED |
| 4 | LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | §4 SEQ Offline | COVERED |
| 5 | LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | §4 SEQ ResumeFromPause | COVERED |
| 6 | LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | §4 SEQ VibrationOff | COVERED |
| 7 | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | §4 SEQ PersonalLevelTwo | COVERED |
| 8 | LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | §4 SEQ PersonalLevelThree | COVERED |
| 9 | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | §4 SEQ Fallback | COVERED |
| 10 | LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | §4 SEQ Interrupted | COVERED |
| 11 | LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | §4 SEQ StoreFailure | COVERED |
| 12 | LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | §4 SEQ AsrNotListening | COVERED |
| 13 | LD_GuardianAlert_UC_001_SC_MAIN_001 | §4 SEQ PartialSeverityThree | COVERED |
| 14 | LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | §4 SEQ OtherTerm | COVERED |
| 15 | LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | §4 SEQ Allowlisted | COVERED |
| 16 | LD_GuardianAlert_UC_002_SC_EDGE_001 | §4 SEQ ExactlyTenSeconds | COVERED |
| 17 | LD_GuardianAlert_UC_002_SC_EDGE_002 | §4 SEQ OneSyllableNearMiss | COVERED |
| 18 | LD_GuardianAlert_UC_002_SC_MAIN_001 | §4 SEQ RepeatWithinWindow | COVERED |
| 19 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | §4 SEQ ProductChange | COVERED |
| 20 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | §4 SEQ SaidWithCard | COVERED |
| 21 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | §4 SEQ SaidWithoutCard | COVERED |
| 22 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | §4 SEQ SaidRecently | COVERED |
| 23 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | §4 SEQ EndedWithCard | COVERED |
| 24 | LD_MandatoryPhrase_UC_001_SC_EDGE_001 | §4 SEQ FifteenMinutes | COVERED |
| 25 | LD_MandatoryPhrase_UC_001_SC_EDGE_002 | §4 SEQ FourteenOfSeventeen | COVERED |
| 26 | LD_MandatoryPhrase_UC_001_SC_EDGE_003 | §4 SEQ ThirteenOfSeventeen | COVERED |
| 27 | LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | §4 SEQ MilestoneWhilePaused | COVERED |
| 28 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 | §4 SEQ RepeatMilestone | COVERED |

## 4. Quyết định BASELINE_ALIGN

SKIPPED: module chưa có mã trước lần thiết kế này (`src/live-engine` chưa tồn tại).

## 5. Delta review sau khi viết mã

- Code review tìm ra lỗi chạy đua giữa `arm` và `disarm` (RV-CD-001 trong báo cáo Code Review). SDD đổi ở §3 CMP_LIVE_UT_001: thêm trường `lifecycle: Mutex` (Internal State), giới hạn Mutex cho `arm` và `disarm` (Algorithms considered), tiền điều kiện của hai hàm (Interface Specification); thêm A-025.
- Delta review (tự review) ba chỗ đó: không đổi signature, Method ID, T-SEQ hay đường nóng. Không có finding DD mới. SDD hash ở đầu báo cáo là hash sau thay đổi này.
