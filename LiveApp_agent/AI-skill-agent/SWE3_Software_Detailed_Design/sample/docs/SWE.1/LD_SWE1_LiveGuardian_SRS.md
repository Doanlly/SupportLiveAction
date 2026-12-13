# Software Requirements Specification — LiveGuardian (trích mẫu cho agent SWE.3)

> Trích rút gọn từ SRS nguồn v1.0: FR-LIVE-005, FR-LIVE-006, BR-001, BR-006, BR-007, NFR-PERF-001. Chỉ dùng làm dữ liệu mẫu cho `sample/`.
> Hai scenario EDGE và EXCEPTION bên dưới được **thêm cho mục đích thử validator** (SRS nguồn chưa định nghĩa) — trong dự án thật chúng là gợi ý bổ sung cho SWE.1.

## 3.1 Condition Definitions

Điều kiện dùng chung: phiên ở trạng thái `LIVE`; Live Mode chạy hoàn toàn offline.

## 3.2 Guardian Alert

### 3.2.1 Raise alert on forbidden phrase

ID: LD_LiveGuardian_UC_001<br>
Description: The SW shall raise an alert within 300 ms (p95) from the ASR partial result whenever a forbidden phrase of the active dictionary is heard during a live session. (FR-LIVE-005, FR-LIVE-006, NFR-PERF-001)

#### Seller says a severity 3 forbidden phrase

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_001_SC_MAIN_001 |
| Given | | Session is LIVE; the phrase index is loaded; ASR is listening |
| When | | The seller says "trị dứt điểm" and ASR emits a partial result containing it |
| Then | | The matcher reports a hit of severity 3 for that phrase within the 300 ms budget |
| Input Data | State | Phrase index = Loaded |
| Output Data | State | Hit list contains one severity 3 hit |
| Dependency | | None |

#### Seller says a phrase that is allowed in its context

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_001_SC_ALTERNATE_001 |
| Given | | Session is LIVE; the phrase index is loaded |
| When | | The seller says "không cam kết 100%" |
| Then | | No hit is reported (context allowlist, BR-007) |
| Input Data | State | Phrase index = Loaded |
| Output Data | State | Hit list is empty |
| Dependency | | None |

#### Seller says a short phrase without diacritics

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_001_SC_EDGE_001 |
| Given | | Session is LIVE; the phrase index is loaded |
| When | | ASR emits a partial result of 2 syllables that equals a forbidden phrase only after stripping diacritics |
| Then | | No hit is reported (no-diacritics match requires at least 3 syllables, BR-007) |
| Input Data | State | Phrase index = Loaded |
| Output Data | State | Hit list is empty |
| Dependency | | None |

#### Phrase index is not ready

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_001_SC_EXCEPTION_001 |
| Given | | Session is LIVE; the phrase index is not loaded |
| When | | ASR emits a partial result |
| Then | | The matcher reports the failure INDEX_NOT_READY and no hit; no state changes |
| Input Data | State | Phrase index = Not loaded |
| Output Data | State | Unchanged |
| Dependency | | None |
