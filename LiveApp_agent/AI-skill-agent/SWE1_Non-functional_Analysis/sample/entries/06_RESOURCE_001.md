| ID | LD_NFR_RESOURCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall hold the effective Guardian rule index in memory using no more than 10 MB of heap for 1,500 terms, so that lookups need no disk access, measured by a heap dump taken during a LIVE session on the 5 reference devices. |
| Acceptance Criteria | 1. With 1,500 effective terms loaded, the heap retained by the Guardian rule index shall be 10 MB or less on each of the 5 reference devices.<br>2. Between minute 10 and minute 120 of a LIVE session, the heap retained by the Guardian shall grow by no more than 5 MB. |
| Verification | Test |
| Source reference | FR-LIVE-005: Tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ<br>Phụ lục E.2: Matcher chạy luồng riêng với chỉ mục trie trong bộ nhớ<br>§2.2: Môi trường: RAM ≥4GB |
| Priority | Medium |

⚠️ Not yet confirmed (Q8): Acceptance Criteria 1 và 2 — ngân sách 10 MB cho 1,500 mục và mức tăng ≤5 MB là giả định của agent (ASSUMPTION A-008); SRS nguồn không nêu số bộ nhớ cho Guardian, chỉ nêu RAM ≥4GB và seed ≥300 mục; cần kiểm chứng ở POC tuần 1–2.
