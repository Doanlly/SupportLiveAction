| ID | LD_NFR_ACCESSIBILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall flash the Guardian severity 3 alert border at no more than 3 flashes per second, measured by frame-by-frame analysis of screen recordings of severity 3 alerts on the 5 reference devices. |
| Acceptance Criteria | 1. In recordings made at 60 frames per second or higher, covering at least 10 severity 3 alerts per device, no 1-second window of any alert shall contain more than 3 flashes.<br>2. No alert shall contain more than 9 flashes in total (3 flashes per second for 3 seconds). |
| Verification | Test |
| Source reference | NFR-A11Y-001: Nhấp nháy ≤3 lần/giây (kiểm tra)<br>FR-LIVE-006: Severity 3: viền đỏ nhấp nháy 3 giây (≤3 lần/giây) |
| Priority | High |

⚠️ Not yet confirmed (Q6): Acceptance Criteria 1 — cách đo (quay ≥60 khung hình/giây, ≥10 cảnh báo mỗi thiết bị) là giả định của agent (ASSUMPTION A-006); SRS nguồn chỉ nêu ngưỡng ≤3 lần/giây.
