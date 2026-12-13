# Software Requirements Specification — LiveGuardian (trích mẫu để thử nghiệm skill SWE.2)

> Trích rút gọn từ SRS nguồn v1.0: FR-LIVE-005, FR-LIVE-006, BR-001, BR-006, BR-007, NFR-PERF-001. Chỉ dùng làm dữ liệu mẫu cho agent SWE.2.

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
| Given | | Session is LIVE; the dictionary snapshot is loaded; ASR is listening |
| When | | The seller says "trị dứt điểm" and ASR emits a partial result containing it |
| Then | | Within 300 ms the screen shows a blinking red border (#DC2626) for 3 s, the device vibrates 200 ms, the banner "Đã nói: … → Hãy nói: …" is shown for 5 s and the violation is recorded |
| Input Data | State | Guardian state = Armed<br>ASR state = Listening |
| Output Data | State | Guardian cooldown = Active<br>Alert display = Severity 3 |
| Dependency | | None |

#### Seller says a phrase that is allowed in its context

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_001_SC_ALTERNATE_001 |
| Given | | Session is LIVE; Guardian is armed |
| When | | The seller says "không cam kết 100%" |
| Then | | No alert is raised and nothing is recorded (context allowlist, BR-007) |
| Input Data | State | Guardian state = Armed |
| Output Data | State | Unchanged |
| Dependency | | None |

### 3.2.2 Suppress duplicate alert

ID: LD_LiveGuardian_UC_002<br>
Description: The SW shall not raise a second alert for the same dictionary entry within 10 seconds. (FR-LIVE-005)

#### Same entry heard again within 10 seconds

| Field | Sub-field | Content |
| --- | --- | --- |
| ID | | LD_LiveGuardian_UC_002_SC_MAIN_001 |
| Given | | An alert for the entry was raised less than 10 s ago |
| When | | ASR emits another partial result containing the same entry |
| Then | | No new alert, banner and vibration; the cooldown continues |
| Input Data | State | Guardian cooldown = Active |
| Output Data | State | Unchanged |
| Dependency | | LD_LiveGuardian_UC_001 (Guardian cooldown) — cooldown is created by the first alert |
