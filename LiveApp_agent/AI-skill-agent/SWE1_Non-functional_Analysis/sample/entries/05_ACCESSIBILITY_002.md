| ID | LD_NFR_ACCESSIBILITY_002 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall display the text of the Guardian banners and of the mandatory-phrase reminder card in LIVE state with a contrast ratio of at least 7:1 against the background directly behind the text, measured by computing the WCAG 2.x contrast ratio from the rendered colors in screenshots. |
| Acceptance Criteria | 1. For every text element of the severity 2 banner, the severity 3 banner and the reminder card, the contrast ratio between text color and background color shall be 7:1 or higher, computed from a screenshot taken on each of the 5 reference devices.<br>2. Text on a `#000000` background shall not be rendered in `#DC2626` or `#6B7280`, because their contrast ratios (4.35:1 and 4.34:1) are below 7:1. |
| Verification | Analysis |
| Source reference | NFR-A11Y-001: Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây<br>FR-LIVE-006: Severity 2 banner vàng, severity 3 viền đỏ #DC2626<br>FR-LIVE-007: Thẻ xanh dương "Nhắc: hãy nói …"<br>§6: Bảng màu Pure Black (nền #000000, nhấn #FBBF24, nguy hiểm #DC2626, thông tin #60A5FA, dòng đã đọc #6B7280) |
| Priority | High |

⚠️ Not yet confirmed (Q7): Acceptance Criteria 1 và 2 — việc áp ngưỡng 7:1 cho CHỮ (viền đỏ #DC2626 là thành phần không chữ nên không bị áp) và danh sách màu chữ được phép (#FFFFFF 21:1, #FBBF24 12.58:1, #60A5FA 8.26:1 trên #000000) là diễn giải của agent (ASSUMPTION A-007); NFR-A11Y-001 nguồn không nói áp cho chữ hay cho mọi thành phần.
