# FIX_LOG — TimelinePlanner (F06)

- Function: TimelinePlanner (F06, TAG TML)
- SAD: `docs/SWE.2/LD_SWE2_SAD_TimelinePlanner.md`, phiên bản 1.0.3 (Record of change dòng 4, "PROP-02 and review fixes")
- Ngày của bản sửa: 2026-12-21 (kiểm lại và viết log: 2026-12-24)
- Đầu vào: review static (S01, S02) và dynamic (D01..D06) ngày 2026-12-17; PROP-02 (A-SP-51, A-SP-57, A-SP-58, A-SP-63)

## Finding của review

| Finding | Mức | Kiểu | Trạng thái (Đã sửa / Đã quyết / Chưa sửa) | Sửa ở đâu (mục SAD, scenario, A-Fnn-2nn) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| S01 (static F01): danh sách loại hành động không có một nguồn duy nhất | Medium | Request | Đã sửa | 2.2.1.3, 2.2.1.4, 2.4.1; 3.1.1 INIT bước 1.1.2.3; A-F06-206 | `FrameCatalog` là nguồn duy nhất; biểu mẫu sửa giữ giá trị cũ ngoài danh sách làm một lựa chọn |
| S02 (static F02): ô Related Use Cases của DirectorClock | Medium | Request | Đã sửa | 2.2.2 hàng 11 | Ghi rõ không usecase nào của SRS này bao việc đọc mốc ở Live Mode (dựng ở F09) |
| D01 (dynamic F01): INIT công bố UiState trước khi có pha và danh sách | Medium | Defect | Đã sửa | 2.2.1.2, 2.4.1 (`loading`), 3.1.1 (ma trận và T-SEQ), 3.2 (mode Loading); A-F06-203 | Thêm step nhận giá trị đầu; UiState đầu là "đang tải" |
| D02 (dynamic F02): đường lỗi không có step | Medium | Request | Đã sửa | 2.4.1, 3.1 các sequence ghi; UC_003 SQ_001; A-F06-204, A-F06-205 | Nhánh `StorageFailed` ở 15 sequence ghi; `NotFound` ở UC_001 SQ_003, SQ_004; không có câu ở UC_003 SQ_001; chuỗi giờ / phút sai ghi ở note của step parse. Không thêm scenario |
| D03 (dynamic F03): `Input States:` và `Output:` thiếu trạng thái | Medium | Request | Đã sửa | Quy ước ở đầu 3.1; 20 T-SEQ | Lấy theo hàng Input State và Output State của ma trận |
| D04 (dynamic F04): `ref` tới INIT không giới hạn step | Medium | Defect | Đã sửa | 19 hàng `ref` của 3.1 (note "Step 1 only") | Công cụ `fix_init_ref_steps.py` đã sửa (A-SP-50); giữ nguyên |
| D05 (dynamic F05): `timeline_items` còn do `UserTableDao` ghi | Medium | Confirm | Đã quyết | 1.1, 2.2.1.6, 2.2.1.7, 3.3; A-F06-202, cập nhật A-F06-114 | Là chủ ý (A-SP-57). `markSynced` có điều kiện `upTo` (A-SP-58). Không thêm ràng buộc duy nhất, chấp nhận rủi ro trùng giờ / trùng mốc lặp khi hai thiết bị cùng sửa |
| D06 (dynamic F06): `DismissForm` / Back khi biểu mẫu mở | Cosmetic | Question | Đã quyết | 2.2.1.1, 2.4.1, 3.1.1 INIT hàng 2; A-F06-207 | Back đóng biểu mẫu trước, lần sau mới rời S08; không hỏi lại |

Tổng: 8 finding; 6 Đã sửa, 2 Đã quyết, 0 Chưa sửa.

## Điểm PROP-02 và ghi chú điều phối

| Điểm | Đã áp ở đâu | Quyết định |
| --- | --- | --- |
| A-SP-63: hộp xác nhận cổng trên S08 | 1.2, 2.1, 2.2.1.1, 2.3, 2.4 #36, #37, #39, #40, #41 (mới), 2.4.1, INIT (collector `PreLiveViewModel.uiState`) | A-F06-200 |
| A-SP-57: thao tác hệ thống trên `timeline_items` | 1.1, 2.2.1.6, 2.2.1.7, 3.3 | A-F06-202 |
| A-SP-51: chờ `AppStartGate.await()` trước khi đóng dấu `ownerId` hoặc đọc gói | 2.1, 2.2.2 #16, 2.3 (3 quan hệ mới), 2.4 #42 (mới), 3.1 các sequence ghi | A-F06-201 |
| A-SP-48 | Không áp dụng: F06 không dùng engine hay cổng của Live | — |
| F12: consumer của `DictionaryStore.snapshot()` | 2.4 #25 đã có `TemplateFramePlanner`, `RepeatMilestoneService` | Không đổi |
| F10: luồng bắt đầu ở `PreLiveViewModel` | 1.2, 2.4 #36, #37, #41 | Theo A-SP-28, A-SP-63 |

## Câu hỏi đã trả lời

| Q | Quyết định |
| --- | --- |
| Q-spec-F06-11 | Giữ A-F06-122 (A-F06-208) |
| Q-spec-F06-12 | Giữ A-F06-135: sequence của UC_003_SC_MAIN_001 gồm cả bước mở biểu mẫu (A-F06-208) |
| Q-spec-F06-13 | Đường lỗi ghi thành nhánh `alt` trong sequence, không thêm scenario (A-F06-204) |
| Q-spec-F06-14 | Giữ A-F06-136: chỉ đọc `ProductRepository.products` (A-F06-208) |
| Q-spec-F06-15 | Giữ A-F06-139: số cuối của câu theo thời lượng dự kiến (A-F06-208) |
| Q-spec-F06-16 | Giữ A-F06-121: không tự tạo mốc lặp khi không có câu (A-F06-208), chuỗi thông báo ở A-F06-204 |
| Q-spec-F06-17 | Giữ A-F06-142, A-F06-146, A-F06-147 (A-F06-208) |
| Q-beh-F06-07 | Giữ A-F06-127: khóa sửa khi pha rời DRAFT / READY (A-F06-208) |
| Q-beh-F06-08 | Giữ A-F06-126: thay thế ngay trong một transaction, không xác nhận (A-F06-208) |

Không còn dòng Open trong QA Log của F06. `Q-if-F06-03` (đã đóng) có thêm ghi chú theo A-SP-63.

## Chưa sửa và lý do

Không còn finding nào chưa sửa trong phạm vi F06. Các mục sau thuộc file của người khác nên chỉ nêu cho điều phối:

- SAD AccountPrivacy (F01): bảng TableSpec ghi function chủ của `timeline_items` là "F09", đúng là F06.
- SAD DictionarySync (F12) 2.4 hàng 1: consumer của `DictionaryStore.snapshot` chưa nêu F06 (`TemplateFramePlanner`, `RepeatMilestoneService`).
- `FIX_BRIEF.md` mục 3 không kê F06 cho A-SP-51; F06 vẫn áp vì `TimelineRepository` đóng dấu `ownerId` (SP-29 ghi mọi repository loại này là consumer).

## Chuỗi giao diện chưa có trong SRS

| Khóa | Chuỗi | Quyết định |
| --- | --- | --- |
| `repeat_no_phrase` | "Chưa có câu bắt buộc cho ngành hàng của phiên này" | A-F06-204 (A-F06-129) |
| `storage_failed` | "Không lưu được thay đổi. Vui lòng thử lại." | A-F06-204 |
| `time_format_invalid` | "Nhập thời điểm theo dạng phút:giây, ví dụ 10:00" | A-F06-205 |

## Kết quả tự kiểm

- `check_sad`: 0 lỗi, 0 cảnh báo (19 scenario SRS và INIT, 20 ma trận, 20 T-SEQ, 42 interface).
- `verify_sequence --all --strict`: 20 sequence, 0 pending, 0 lỗi, 0 cảnh báo, PASS.
- `get_sequence_index --pending-only`: rỗng.
- Grep SAD: không có `.puml`, đường dẫn cá nhân, chữ ký cũ. `OpenGateDialog` và `GateOverrideConfirmed` chỉ còn ở dòng lịch sử (Record of change).

## Giới hạn

- Chỉ là thiết kế, chưa biên dịch.
- Ngân sách chờ 2 giây của `AppStartGate` và 1 giây của thao tác lưu chưa được đo.
