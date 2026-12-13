| ID | LD_NFR_RELIABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Pro |
| Status | Draft |
| Description | The SW shall run the Guardian through a continuous 120-minute LIVE session without any Guardian-attributed crash and shall keep the alert latency within 300 ms (p95) in every 30-minute window of that session, measured by 3 soak runs on each of the 5 reference devices with scripted prohibited phrases. |
| Acceptance Criteria | 1. In each of the 15 soak runs (3 runs x 5 devices) of 120 minutes, the Guardian shall cause 0 crashes.<br>2. In each run, with 1 scripted prohibited phrase injected per minute (at least 120 alert events), the 95th-percentile time from partial-result receipt to alert display shall be 300 ms or less in each of the 4 consecutive 30-minute windows. |
| Verification | Demonstration |
| Source reference | NFR-REL-001: Phiên 120 phút: 0 crash, ASR không hoạt động ≤1% thời gian; đo 3 lần × 5 thiết bị<br>NFR-PERF-001: Từ partial result đến cảnh báo từ cấm ≤300ms (p95)<br>BR-003: Free giới hạn 30 phút/phiên, Pro không giới hạn |
| Priority | Critical |

⚠️ Not yet confirmed (Q4): Acceptance Criteria 1 và 2 — tiêu chí riêng của Guardian (p95 ≤300 ms trong từng cửa sổ 30 phút, 1 cụm cấm mỗi phút, Product Variant = Pro vì Free bị chặn ở 30 phút/phiên) là giả định của agent (ASSUMPTION A-004); NFR-REL-001 nguồn chỉ nêu 0 crash và ASR không hoạt động ≤1% ở mức cả phiên.
