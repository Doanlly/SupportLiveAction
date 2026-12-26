# SWE.2 Status (LD)

Cập nhật: 2026-12-24. Trạng thái: 14 SAD đã tạo, đã review (28 báo cáo), đã sửa theo review và PROP-02, đã đối chiếu liên-SAD. **CHECKED** bằng công cụ. Các bản đã sửa **chưa được review lại**.

Đầu ra chỉ có văn bản (T-CMP, T-SEQ là bảng). Nguồn: 14 SRS trong `docs/SWE.1/` (101 UC, 518 scenario). Mỗi scenario có một ma trận và một T-SEQ, cộng một INIT cho mỗi SAD (532 chuỗi).

## Bảng theo Function

| Function | Bản SAD | Quyết định A-* trong QA Log | SAD KiB |
|---|---|---|---|
| F01 AccountPrivacy | 1.0.4 | 95 | 826 |
| F02 SessionSetup | 1.0.4 | 80 | 564 |
| F03 ScriptAI | 1.0.4 | 53 | 354 |
| F04 PreCheck | 1.0.3 | 44 | 333 |
| F05 TextMatcher | 1.0.3 | 44 | 278 |
| F06 TimelinePlanner | 1.0.3 | 57 | 246 |
| F07 LiveTeleprompter | 1.0.3 | 49 | 341 |
| F08 LiveGuardian | 1.0.4 | 65 | 340 |
| F09 LiveDirectorClock | 1.0.4 | 52 | 337 |
| F10 LiveSessionLifecycle | 1.0.4 | 110 | 658 |
| F11 PostLiveReport | 1.0.4 | 57 | 339 |
| F12 DictionarySync | 1.0.4 | 59 | 234 |
| F13 BillingEntitlement | 1.0.4 | 60 | 291 |
| F14 AppSettings | 1.0.4 | 83 | 561 |

## Tệp chính
- `_work/shared_ports.md` v1.3 (cổng chung, chữ ký đóng băng), `_work/component_registry.md`, `_work/component_index.md`, `_work/registry_additions/`.
- `QA/<Function>_QA_Log.md`, `QA/SharedPorts_QA_Log.md` (A-SP-01..A-SP-71), `QA/LD_SWE2_QA_Log.md` (gộp, sinh tự động).
- `QA/fix_logs/<Function>_FIX_LOG.md`: từng finding review đã sửa hay quyết thế nào.
- `_work/SHARED_PORT_FIX_PROPOSAL.md` (PROP-02), `_work/FIX_BRIEF.md`, `_work/RECONCILE_BRIEF.md`, `_work/SWE2_WRITING_BRIEF.md`, `_work/ALIGNMENT_BRIEF.md`.
- Báo cáo review: `docs/REVIEW/` (không có Fatal; 237 finding).

## Kiểm (2026-12-24, sau lần sửa cuối)
| Kiểm | Kết quả |
|---|---|
| `check_sad` 14 SAD | 0 lỗi, 0 cảnh báo |
| `verify_sequence --all --strict` 14 SAD | PASS, không sequence chờ |
| Kiểm chéo giữa các SAD | 1 điểm vô hại: `ActivityResultLauncher.launch` (API Android, kiểu tham số theo contract) |

## Cần chủ dự án (không chặn SWE.3; mỗi mục có mặc định trong log gốc)
- Số tiền `PRICE_X1`, `PRICE_X2` (Q-spec-F13-09). Mã sản phẩm đã đặt: `ld_pro_monthly`, `ld_pro_yearly`.
- Nhà cung cấp AI (Q-spec-F03-13): mặc định Google Gemini gói miễn phí, tên model ở `AI_MODEL`. Chữ về sản phẩm người bán nhập sẽ rời máy tới nhà cung cấp; điều khoản gói miễn phí có thể cho họ dùng nội dung đó (chưa kiểm chứng). Chi phí cố định khi vượt gói miễn phí.
- Telemetry ẩn danh đưa ra máy chủ (Q-if-F01-01).
- ASR mặc định và nơi lưu tệp model (Q-spec-F10-18, Q-spec-F10-21).
- Chống lạm dụng và chi phí tải từ điển (Q-spec-F12-16).
- `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL` (Q-if-F14-04).

## Đề nghị đổi SRS (đều `Open`, SAD theo quyết định điều phối; SRS chưa sửa)
| ID | Nội dung ngắn |
|---|---|
| Q-spec-F01-29 | RLS và xóa tài khoản thêm `ai_usage`, `ai_request_log` |
| Q-spec-F02-27 | Lối vào "Lịch sử" trên S03 |
| Q-spec-F03-15, 16, 17, 18 | Gói `canceled` còn hạn là Pro; "Pre-check notified 1 time"; `AI_MODEL`; `ai_usage.units` |
| Q-spec-F04-16, 17, 18, 19 | Cổng bắt đầu ở S08; đánh dấu 300 ms sau lần lưu; scenario "S08 khi S07 đã đóng"; cách đo câu bắt buộc |
| Q-spec-F07-17, F10-25 | Cạnh PAUSED_MANUAL → PAUSED_INTERRUPTED |
| Q-spec-F09-18 | Scenario tiếp tục phiên sau sự cố |
| Q-spec-F11-18, 19 | Gợi ý từ thay thế đã lưu; độ phủ 0% hay "không áp dụng" |
| Q-spec-F12-18, 19 | Bản từ điển của phiên đã tạo và khi tiếp tục phiên |
| Q-spec-F13-12 | Hạn mức AI lưu ở `ai_usage.units` |
| Q-spec-F14-27 | Hàng "Gói của tôi" ở S12 |

Ghi chú thêm: SRS F05 `LD_PhraseMatch_UC_001_SC_EXCEPTION_001` ghi `In.UI = S09` trong khi việc quét xảy ra ở S07. Một số chuỗi giao diện mới chưa có trong SRS (xem các dòng "string chưa có trong SRS" trong QA Log).

## Còn hở nhỏ
- `shared_ports.md`: cột Consumers của SP-03, SP-04, SP-19 còn lệch SAD (cột tham khảo).
- `AppNavHost.navigate` (A-SP-28) chưa có hàng trong `shared_ports.md`.
- Việc dữ liệu: dòng từ điển nền chứa câu công khai hợp tác quảng cáo cần `session_types` = review (A-F05-211).

## Giới hạn trung thực
- `check_sad` không kiểm nội dung so với SRS ngoài danh sách scenario, thành phần và chữ ký.
- Bản đã sửa chưa qua review độc lập lần hai.
- API Android, Supabase, Play Billing, Room, WorkManager, Compose và Sherpa viết từ kiến thức chung, chưa đối chiếu tài liệu chính thức.
- Số RAM, CPU, thời gian và ngân sách là ước lượng chưa đo. Chưa có mã Kotlin, chưa biên dịch, chưa chạy trên máy Android.
- Gói đóng gói chưa được thử trên MacBook hoặc Outlook thật trong đợt này.
- Ngày "Record of change" của một số SAD ghi 21-Dec-2026 theo FIX_BRIEF dù việc sửa hoàn tất 24-Dec-2026.

## Bước tiếp theo
SWE.3 (SDD và code) theo từng Function, hoặc review lại các SAD đã sửa trước khi code.

## PROP-03 và SWE.3 (2026-12-24, sau phần trên)
PROP-03 đã áp vào SAD (bản 1.0.4..1.0.6), thêm A-SP-72 (vòng khởi động lại ASR chạy cả khi tạm dừng thủ công). 14 SAD vẫn đạt `check_sad` và `verify_sequence --strict`. SWE.3 đã bắt đầu: xem `docs/SWE.3/_work/status.md` (có danh sách chỗ SAD chưa cập nhật theo code). Gói gửi văn bản mới: `_PACK_SWE2_V3`.
