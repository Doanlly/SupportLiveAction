# LD
Software Requirement Specification — LiveGuardian (Section 4 fragment: Non-functional Requirements)

**Project Code: LD**

> Fragment do skill `swe1-nfr-analyzer` sinh ra bằng `tools/write_nfr_entry.py`; được chèn vào `docs/SWE.1/LD_SWE1_<Function>_SRS.md` ở mode `merge-into-srs`. Không sửa tay các mục dưới đây; mục nào bracket `[...]` là placeholder và sẽ bị thay khi ghi entry thật.

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 Guardian Alert Latency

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

Ghi chú phạm vi: NFR-ACC-001 (độ chính xác khớp từ khóa) thuộc Function TextMatcher; NFR-PERF-002 (cuộn teleprompter) thuộc LiveTeleprompter; NFR-PERF-003 chưa được registry gán cho Function nào (xem Q-spec-03 trong QA Log).

## 4.2 Reliability & Availability Requirements

### 4.2.1 Guardian Stability and Alert Timeliness in a 120-minute Session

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

Ghi chú phạm vi: NFR-REL-002 (khôi phục khi hệ thống kill), NFR-OEM-001 (OEM kill nền) và ngưỡng ASR không hoạt động <=1% thuộc LiveSessionLifecycle; Function này chỉ chịu NFR-REL-001 (ổn định 120 phút) ở trên (lát cắt riêng của Guardian, xem Q-spec-04).

## 4.3 Security & Privacy Requirements

### 4.3.1 No Audio or Transcript Persistence by Guardian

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

Ghi chú phạm vi: NFR-SEC-* không áp dụng cho LiveGuardian (chạy offline trong Live, không gọi server; C-1 không liên quan); NFR-PRIV-001 và NFR-PRIV-002 (quyền riêng tư/xóa dữ liệu) thuộc AccountPrivacy; Function này chỉ chịu BR-004 (không lưu audio/transcript) ở trên.

## 4.4 Usability & Accessibility Requirements

### 4.4.1 Alert Flash Rate Limit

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

### 4.4.2 Alert Text Contrast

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

Ghi chú phạm vi: NFR-USE-001 (thao tác một tay) và yêu cầu TalkBack/accessibility toàn app thuộc AppSettings; Function này chỉ giữ hai ràng buộc về tốc độ nháy và độ tương phản của cảnh báo ở trên (lát cắt riêng của Guardian, xem Q-spec-04).

## 4.5 Resource Constraints Requirements

### 4.5.1 Guardian Rule Index Memory Footprint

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

Ghi chú phạm vi: NFR-BAT-001 (pin) và NFR-THERM-001 (nhiệt) thuộc LiveSessionLifecycle; xem Q-beh-01 trong QA Log về xung đột giữa giảm tải nhiệt và viền nháy cảnh báo.

## 4.6 Maintainability & Portability Requirements

### 4.6.1 Guardian Terms and Strings Outside Code

| ID | LD_NFR_MAINTAINABILITY_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall keep the prohibited terms and mandatory phrases that the Guardian enforces in the versioned dictionary data, and all user-visible Guardian strings in string resources, with 0 hard-coded terms and 0 hard-coded user-visible literals in the Guardian source, measured by a static scan of the Guardian source. |
| Acceptance Criteria | 1. A scan of the Guardian source for the 9 seed rows of the sample dictionary (Appendix A) and the 4 sample mandatory phrases (Appendix B) shall find 0 occurrences outside test code and dictionary seed data.<br>2. A static analysis of the Guardian user-interface source shall report 0 hard-coded user-visible Vietnamese string literals. |
| Verification | Inspection |
| Source reference | NFR-MAINT-001: Từ điển, prompt tách khỏi code, có phiên bản; 100% chuỗi trong tài nguyên; đo: review kiến trúc<br>FR-SET-003: Mọi chuỗi PHẢI đặt trong file tài nguyên (MVP chỉ có tiếng Việt)<br>FR-DICT-001: Đồng bộ delta theo dict_version; APK đóng gói sẵn bản từ điển nền |
| Priority | Medium |

⚠️ Not yet confirmed (Q9): Acceptance Criteria 1 và 2 — phạm vi "chỉ mã và UI của Guardian" và cách quét tĩnh là giả định của agent (ASSUMPTION A-009); NFR-MAINT-001 nguồn nói "100% chuỗi trong tài nguyên" cho toàn app và đo bằng review kiến trúc.

Ghi chú phạm vi: Phần tái sử dụng giao diện matcher/ASR (interface) thuộc các Function TextMatcher và LiveSessionLifecycle; Function này chỉ chịu ràng buộc không hard-code thuật ngữ/chuỗi ở trên (lát cắt riêng của Guardian, xem Q-spec-04).
