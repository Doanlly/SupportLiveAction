# core — DD Review Report

- Date: 2026-12-24. Mode: dd. SDD hash (sau review): `12b2d78b131cde6e66a0d225185c760e3d5e53bbf3549ac47534b4db22972386`. DIAGRAM_MODE: text.
- Phạm vi: phần F08 LiveGuardian của module `core`.
- Input: SDD 0.1; SAD LiveGuardian 1.0.6; SRS LiveGuardian v0.4; shared_ports v1.3; QA Log SWE.3 core. Không có repo git.
- **Tính độc lập: đây là tự review** — cùng một agent viết SDD và review. Chưa có người hay agent thứ hai đọc lại.

## 1. Verdict

PASS có điều kiện. Findings: 2 Minor (0 FIXED, 0 còn chờ chủ dự án). Matrix 1: 15 phần tử, 0 MISSING, 0 PARTIAL.

Validator trước review: `validate_phase_b.py` 0 FAIL / 2 WARN (chưa có mã; `purgeOlderThan` không có trong T-SEQ); `validate_phase_c.py` 0 FAIL / 2 WARN (gói theo SAD).

## 2. Findings

| ID | Severity | Category | Location | Mô tả | Hệ quả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-DD-001 | Minor | Coverage | §3 CMP_CORE_UT_001_MT_005 | `purgeOlderThan` không xuất hiện trong T-SEQ nào | Bên gọi là LocalDataManager (F01), ngoài F08 | Vẽ khi thiết kế F01 | ACCEPTED (A-006) |
| RV-DD-002 | Minor | Completeness | §2.3 GuardianEventDao, entity | Chưa có annotation Room | Máy không có Room | Thêm ở CMP-CORE-DB | ACCEPTED (A-002) |

## 3. Coverage Matrix

### Matrix 1 — SWE.2 → SWE.3

| # | SWE.2 element | Loại | SWE.3 vị trí | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 ViolationRepository | Component | §2.2, §3 CMP_CORE_UT_001 | COVERED | — |
| 2 | §2.2 GuardianEventDao | Component | §2.3 GuardianEventDao | COVERED | — |
| 3 | §2.4 #9 ViolationRepository.insert | Provided | CMP_CORE_UT_001_MT_001 | COVERED | — |
| 4 | §2.4 #10 ViolationRepository.insertMandatory | Provided | CMP_CORE_UT_001_MT_002 | COVERED | — |
| 5 | §2.4 #11 ViolationRepository.eventsFor | Provided | CMP_CORE_UT_001_MT_003 | COVERED | — |
| 6 | §2.4 #12 ViolationRepository.mandatoryEventsFor | Provided | CMP_CORE_UT_001_MT_004 | COVERED | — |
| 7 | §2.4 #13 ViolationRepository.purgeOlderThan | Provided | CMP_CORE_UT_001_MT_005 | COVERED | — |
| 8 | §2.4 #14 GuardianEventDao.insertViolation | Provided | §2.3 GuardianEventDao | COVERED | — |
| 9 | §2.4 #15 GuardianEventDao.insertMandatory | Provided | §2.3 GuardianEventDao | COVERED | — |
| 10 | §2.4 #16 GuardianEventDao.violationsFor | Provided | §2.3 GuardianEventDao | COVERED | — |
| 11 | §2.4 #17 GuardianEventDao.mandatoryFor | Provided | §2.3 GuardianEventDao | COVERED | — |
| 12 | §2.4 #18 GuardianEventDao.purgeOlderThan | Provided | §2.3 GuardianEventDao | COVERED | — |
| 13 | §2.4 #43 AuthRepository.ownerId | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 14 | §2.4 #44 TimeSource.nowMs | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |
| 15 | §2.4 #49 AppDispatchers.io | Required | §2.1 Relationships, §4 T-SEQ | COVERED | — |

### Matrix 2 — SWE.3 → nguồn

Diện a: trace được về SWE.2 / SWE.1. Diện b: quyết định thiết kế của SWE.3.

| # | SWE.3 element | Diện | Nguồn | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 CMP_CORE_UT_001 ViolationRepository | a | SAD §2.2.1 ViolationRepository; SRS LD_GuardianAlert_UC_001, LD_GuardianAlert_UC_002, LD_MandatoryPhrase_UC_001 | OK | — |
| 2 | CMP_CORE_UT_001_MT_001 ViolationRepository.insert | a | SAD §2.4 | OK | — |
| 3 | CMP_CORE_UT_001_MT_002 ViolationRepository.insertMandatory | a | SAD §2.4 | OK | — |
| 4 | CMP_CORE_UT_001_MT_003 ViolationRepository.eventsFor | a | SAD §2.4 | OK | — |
| 5 | CMP_CORE_UT_001_MT_004 ViolationRepository.mandatoryEventsFor | a | SAD §2.4 | OK | — |
| 6 | CMP_CORE_UT_001_MT_005 ViolationRepository.purgeOlderThan | a | SAD §2.4 | OK | — |
| 7 | CMP_CORE_UT_001_MT_006 ViolationRepository.toViolationEntity | b | Phục vụ ViolationRepository | OK | — |
| 8 | CMP_CORE_UT_001_MT_007 ViolationRepository.toMandatoryEntity | b | Phục vụ ViolationRepository | OK | — |
| 9 | CMP_CORE_UT_001_MT_008 ViolationRepository.toViolationEvent | b | Phục vụ ViolationRepository | OK | — |
| 10 | CMP_CORE_UT_001_MT_009 ViolationRepository.toMandatoryEvent | b | Phục vụ ViolationRepository | OK | — |

### Matrix 3 — Hành vi UI → SWE.3

Module `core` không vẽ màn hình; hành vi hiển thị nằm ở SDD `ui`.

### Scenario SRS → T-SEQ

| # | SRS scenario | SWE.3 vị trí | Kết quả |
|---|---|---|---|
| 1 | LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | §4 SEQ StoreSeverityTwo | COVERED |
| 2 | LD_GuardianAlert_UC_001_SC_ALTERNATE_002 | §4 SEQ StoreSeverityOne | COVERED |
| 3 | LD_GuardianAlert_UC_001_SC_ALTERNATE_003 | §4 SEQ StoreFinal | COVERED |
| 4 | LD_GuardianAlert_UC_001_SC_ALTERNATE_004 | §4 SEQ StoreOffline | COVERED |
| 5 | LD_GuardianAlert_UC_001_SC_ALTERNATE_005 | §4 SEQ ResumeNoWrite | COVERED |
| 6 | LD_GuardianAlert_UC_001_SC_ALTERNATE_006 | §4 SEQ StoreVibrationOff | COVERED |
| 7 | LD_GuardianAlert_UC_001_SC_ALTERNATE_007 | §4 SEQ StorePersonalTwo | COVERED |
| 8 | LD_GuardianAlert_UC_001_SC_ALTERNATE_008 | §4 SEQ StorePersonalThree | COVERED |
| 9 | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | §4 SEQ FallbackNoWrite | COVERED |
| 10 | LD_GuardianAlert_UC_001_SC_EXCEPTION_002 | §4 SEQ InterruptedNoWrite | COVERED |
| 11 | LD_GuardianAlert_UC_001_SC_EXCEPTION_003 | §4 SEQ StoreFailure | COVERED |
| 12 | LD_GuardianAlert_UC_001_SC_EXCEPTION_004 | §4 SEQ DeafNoWrite | COVERED |
| 13 | LD_GuardianAlert_UC_001_SC_MAIN_001 | §4 SEQ RestoreAndStore | COVERED |
| 14 | LD_GuardianAlert_UC_002_SC_ALTERNATE_001 | §4 SEQ StoreOtherTerm | COVERED |
| 15 | LD_GuardianAlert_UC_002_SC_ALTERNATE_002 | §4 SEQ AllowlistNoWrite | COVERED |
| 16 | LD_GuardianAlert_UC_002_SC_EDGE_001 | §4 SEQ StoreAfterTenSeconds | COVERED |
| 17 | LD_GuardianAlert_UC_002_SC_EDGE_002 | §4 SEQ NearMissNoWrite | COVERED |
| 18 | LD_GuardianAlert_UC_002_SC_MAIN_001 | §4 SEQ SuppressedNoWrite | COVERED |
| 19 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001 | §4 SEQ StoreRemindedProduct | COVERED |
| 20 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002 | §4 SEQ StoreSaid | COVERED |
| 21 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_003 | §4 SEQ StoreSaidNoCard | COVERED |
| 22 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_004 | §4 SEQ RecentlySaidNoWrite | COVERED |
| 23 | LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 | §4 SEQ StoreMissed | COVERED |
| 24 | LD_MandatoryPhrase_UC_001_SC_EDGE_001 | §4 SEQ StoreAtFifteen | COVERED |
| 25 | LD_MandatoryPhrase_UC_001_SC_EDGE_002 | §4 SEQ StoreFourteen | COVERED |
| 26 | LD_MandatoryPhrase_UC_001_SC_EDGE_003 | §4 SEQ ThirteenNoWrite | COVERED |
| 27 | LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001 | §4 SEQ PausedNoWrite | COVERED |
| 28 | LD_MandatoryPhrase_UC_001_SC_MAIN_001 | §4 SEQ StoreReminded | COVERED |

## 4. Quyết định BASELINE_ALIGN

SKIPPED: module chưa có mã trước lần thiết kế này (`src/core` chưa tồn tại).
