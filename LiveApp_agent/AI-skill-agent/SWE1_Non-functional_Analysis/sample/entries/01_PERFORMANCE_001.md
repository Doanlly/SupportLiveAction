| ID | LD_NFR_PERFORMANCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall display a Guardian alert (severity 2 banner, or severity 3 border, vibration and banner) within 300 ms (p95) after an ASR partial result containing a prohibited phrase is received, with the session in LIVE state, ASR running and the screen on, measured by timestamp logs on the 5 reference devices. |
| Acceptance Criteria | 1. The time from partial-result receipt to the first displayed alert frame shall be 300 ms or less at the 95th percentile on each of the 5 reference devices, computed from at least 200 alert events per device.<br>2. The measurement shall be made with at least 300 effective rule terms loaded (the MVP seed size). |
| Verification | Test |
| Source reference | NFR-PERF-001: Từ partial result đến cảnh báo từ cấm ≤300ms (p95); đo: log thời điểm trên 5 thiết bị tham chiếu<br>AC-LIVE-006: Trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung và banner hiện gợi ý thay thế<br>FR-LIVE-005: Cảnh báo trong ≤300ms từ lúc nhận partial<br>Phụ lục E.2: Ngân sách 300ms tính từ partial result |
| Priority | Critical |

⚠️ Not yet confirmed (Q3): Acceptance Criteria 1 và 2 — cách đo "p95 riêng từng thiết bị, ≥200 sự kiện mỗi thiết bị, ≥300 mục luật nạp sẵn" là giả định của agent (ASSUMPTION A-003); SRS nguồn chỉ nêu "log thời điểm trên 5 thiết bị tham chiếu", và AC-LIVE-006 không nói mốc bắt đầu đo (đã chốt theo NFR-PERF-001 và Phụ lục E.2: từ lúc nhận partial, độ trễ của chính ASR nằm ngoài ngân sách).
