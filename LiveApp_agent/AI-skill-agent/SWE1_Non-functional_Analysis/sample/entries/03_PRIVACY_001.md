| ID | LD_NFR_PRIVACY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep no audio and no ASR text other than the matched phrase of each violation event in local storage, and shall send no audio or ASR text to any server, while the Guardian is active with transcript consent FR-ACC-003(b) OFF, measured by inspecting the app storage and a network capture after a LIVE session. |
| Acceptance Criteria | 1. After a LIVE session of at least 30 minutes with at least 20 alert events and transcript consent OFF, the app-private storage (database, files, cache and technical log) shall contain 0 audio files and 0 stored ASR text strings other than the matched phrases of the violation events.<br>2. During the same session, the network capture shall show 0 requests carrying audio or ASR text. |
| Verification | Inspection |
| Source reference | BR-004: Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b)<br>FR-SET-002: Chế độ riêng tư mặc định BẬT: chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ)<br>FR-ACC-003: (b) lưu transcript, mặc định TẮT |
| Priority | Critical |

⚠️ Not yet confirmed (Q5): Acceptance Criteria 1 và 2 — cỡ phiên kiểm (≥30 phút, ≥20 cảnh báo) và phạm vi quét (DB, file, cache, log kỹ thuật, bắt gói mạng) là giả định của agent (ASSUMPTION A-005); BR-004 là điều cấm tuyệt đối nhưng SRS nguồn không nêu cách kiểm chứng.
