# Bước 0: Nhận input và Feature Grouping (LiveApp)

## Nhiệm vụ
Nhận Function cần viết (từ registry của umbrella), đọc SRS nguồn trong phạm vi Function, rồi chạy Feature Grouping: lập bảng UC candidate → đối chiếu đủ ID → gộp thành Feature → chốt với chủ dự án Feature nào làm trước. **Không có tài liệu khách hàng**: nguồn duy nhất là SRS nguồn của app (read-only) + QA Log.

## Files cần có
| File | Bắt buộc | Vai trò |
|---|---|---|
| `Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ ....md` (thư mục `C:\AZ_Project\LiveApp\`) | Có | Nguồn mọi fact (FR-/NFR-/BR-/AC-/C-/Snn, §5.2 state, Phụ lục A/B/D). Không sửa |
| `SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md` | Có | Function nào gồm ID/Feature gợi ý/màn hình nào |
| `templates/srs_template.md`, `srs_id_rule.md`, `SWE.1_Guideline.md` (đến hết Step 4), `scenario_format_rules.md` | Có | Khuôn và quy tắc |
| `docs/SWE.1/_work/source_inventory.md` (do umbrella intake tạo) | Nếu có | Danh sách ID chuẩn; nếu chưa có dùng tool (bước 2b) |
| `docs/SWE.1/QA/LD_SWE1_QA_Log.md` | Tạo nếu chưa có | Ghi A-nnn / Q-spec / Q-beh / Q-prod (`templates/qa_log_template.md`) |
| SRS các Function khác đã có (`docs/SWE.1/LD_SWE1_*_SRS.md`) | Nếu có | Cross-Function check (cùng ID/Condition) — chỉ đọc |

## Quy trình đọc
1. Đọc registry → lấy hàng của Function: danh sách Feature gợi ý, ID nguồn, màn hình. Function không có trong registry → dừng, yêu cầu umbrella (intake) thêm trước.
2. Đọc SRS nguồn: phần của các ID trong phạm vi + §5.2 (trạng thái phiên), bảng màn hình S01..S14, Phụ lục liên quan (A từ điển mẫu, B câu bắt buộc, D câu hỏi mở), và các ID `BR-/AC-/C-/NFR-` mà các FR trong phạm vi tham chiếu. Không pre-load toàn tài liệu; đọc thêm khi cần.
3. Đọc `srs_id_rule.md`, `SWE.1_Guideline.md` (đến Step 4.6), `srs_template.md`, `scenario_format_rules.md`.
4. **Kiểm nguồn (thay cho "check ngôn ngữ"):** xác nhận phiên bản SRS nguồn (v1.0) và phạm vi ID của Function; mâu thuẫn/mơ hồ trong nguồn → ghi `Q-spec-nn`, không dừng.

## Feature Grouping (bắt buộc)
Xác định ranh giới Feature THỰC SỰ dựa trên UC candidate (bottom-up): liệt kê UC candidate theo hành vi/User Goal trước, rồi gom thành Feature — không lấy nhóm FR làm đơn vị gốc (1 User Goal có thể bị xé theo ranh giới tài liệu; 1 nhóm FR có thể ôm nhiều User Goal). Kết quả quyết định đơn vị xử lý từ Bước 1: pipeline chạy theo **FEATURE** (1+ UC candidate). UC candidate ở đây chỉ sơ bộ; Bước 1-2 chạy lại đầy đủ và có thể đổi tên/số lượng UC.

1. Đọc toàn bộ ID trong phạm vi Function, kể cả BR-/AC-/C- chung và mục "chung" (tổng quan, nguyên tắc UX).
2. **Liệt kê UC candidate sơ bộ** theo hành vi/User Goal, áp sơ bộ 3 Merge Pattern (rule đầy đủ ở `01_analyze.md`). Phạm vi Pattern 3 ở bước này là toàn phạm vi Function; mọi merge Pattern 3 phải được Bước 1 xác nhận lại. Không chắc → giữ tách (tách nhầm dễ sửa hơn gộp nhầm).

   | # | UC candidate (tên tạm) | ID tham chiếu — nội dung + căn cứ gán | Nhóm FR/§ liên quan |
   |---|---|---|---|
   | 1 | Alert on Prohibited Phrase | FR-LIVE-005: tra từng partial/final trên chỉ mục — trigger chính<br>FR-LIVE-006: cảnh báo theo mức — hệ quả của cùng trigger | FR-LIVE-005/006 |

   Cột "ID tham chiếu": mỗi ID 1 dòng (`<br>`), gồm **Nội dung** (1 mệnh đề ngắn lấy từ SRS nguồn, không bịa) + **Căn cứ gán** (trigger chính / hệ quả tức thời / tiền điều kiện / thuộc tính của đối tượng / ràng buộc hiển thị). Không nêu được căn cứ → dấu hiệu gom cho đủ số: tách riêng hoặc đưa vào "Phát sinh cần làm rõ".
   Mục "chung" (nguyên tắc UX, bảng màu, ràng buộc tổng): vẫn được quét để bổ sung ID/ngữ cảnh cho UC candidate khác. Cụm không gắn được vào UC candidate nào → KHÔNG tự tạo Feature riêng; đưa vào "Cần làm rõ" (hoặc đưa vào Condition 3.1/Given/AC).

3. **2b. Đối chiếu ID (bắt buộc, trước bước Split Check):** bảng UC candidate đi theo chiều UC → ID; phải soát chiều ngược (ID → UC) vì ID bị bỏ quên không để lại dấu vết.
   - Lấy danh sách ID bằng tool (không đếm tay):
     `py -3 -I tools/check_requirement_coverage.py --source-spec "<đường dẫn SRS nguồn>" --list-ids --scope-ids "<ID của Function, vd FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001>"`
   - In: `Tổng ID trong phạm vi: X / Đã gán vào UC candidate: Y / Chưa gán: Z`. Z = 0 → `Đối chiếu ID: X/X đã gán ✅`. Z > 0 → lập bảng `| # | ID chưa gán | Nhóm | Tóm tắt | Hướng xử lý + căn cứ |` và xử lý dứt điểm từng dòng: gắn vào UC candidate có căn cứ cụ thể / tạo UC candidate mới (cập nhật bảng) / "Cần làm rõ" (chỉ khi thật sự không quyết được).
   - ID thuộc loại thông tin (BG/RK/A/G) hoặc ID `FR` thuộc P2/P3 → ghi "Deferred/Info" cùng lý do, không phải ID bị sót. ID thuộc Function khác → ghi tên Function (không viết lại).

4. **Split Check** trên từng UC candidate (có đang bundle ≥2 User Goal độc lập không?): S1 không cross-reference nội bộ giữa các cụm; S2 đối tượng/hành vi khác hẳn, không chia sẻ trigger/state/NFR; S3 áp sơ bộ User Goal Test (`01_analyze.md`) thấy ≥2 User Goal độc lập. Đạt cả 3 → tách ngay. Đạt 1-2 hoặc không chắc → KHÔNG tách.

> Thứ tự: tín hiệu A-D (chỉ nhóm lại) trước, tín hiệu E (quyết định phá hủy — gộp UC candidate vào cái khác) sau, chỉ áp cho phần A-D chưa gộp được.

5. **Gộp UC candidate thành Feature — tín hiệu A-D** (khách quan nhất trước):
   | Tín hiệu | Cách tìm | Độ tin cậy |
   |---|---|---|
   | A. Cross-reference tường minh | Tìm "xem FR-…/theo BR-…/§" nối 2 UC candidate | Cao |
   | D. Cấu trúc câu lặp lại | Sub-req ở 2 UC candidate dùng chung mẫu câu, cùng mục đích/vị trí UI | Trung bình-Cao |
   | B. Từ khóa gốc chung trong tên | Tên/nhóm giống nhau | Trung bình — PHẢI verify bằng nội dung |
   | C. Shared state/trigger | So precondition/trigger khi không có cross-ref | Trung bình — rủi ro suy diễn |
   Cảnh báo B: tên giống KHÔNG bảo đảm hành vi giống; chỉ match mức B mà nội dung khác bản chất → KHÔNG merge. UC candidate không match tín hiệu nào → chưa kết luận đứng riêng, xét tín hiệu E.

6. **Tín hiệu E — Feature-level User Goal Test** (trên mọi UC candidate chưa gộp được; là lưới an toàn bắt lỗi của bước 2). Hỏi 2 câu: (1) **Có trigger độc lập không?** (người dùng/hệ thống có tác động trực tiếp riêng vào nó không; nếu chỉ là trạng thái "luôn đúng khi X đang chạy" → fail); (2) **Có User Goal riêng không?** (hay chỉ là thuộc tính của việc làm ở UC khác). Cùng Feature KHÔNG phải căn cứ fail test E. **Fail cả 2** → gộp vào UC candidate chủ (dạng Business Rule/Constraint/Display Rule, phân loại chính thức ở Bước 1); chủ = UC tạo ra/điều khiển đối tượng mà candidate fail mô tả. Fail 1/2 hoặc không chắc → giữ riêng + "Cần làm rõ". Pass hết → ghi "Không có UC candidate nào fail test E".
   - Ví dụ LiveApp: "Highlight câu bắt buộc đã nói ✓" chỉ là hệ quả hiển thị của "Remind Missing Mandatory Phrase" (không có trigger/goal riêng) → gộp làm Business Rule.
   - **Hỏi chủ dự án, không tự quyết:** UC candidate match ≥2 nhóm tín hiệu mâu thuẫn; fail test E nhưng có ≥2 UC chủ ứng viên; ID mục chung không gắn được.

### Trường hợp chỉ có 1 nhóm FR Feature-eligible
Vẫn PHẢI chạy bước 2 và bước 4 (Split Check). Ra đúng 1 UC candidate → bỏ bước 5-6, ghi: `Chỉ có 1 nhóm Feature-eligible: [tên], 1 UC candidate: [tên] → dùng làm Feature duy nhất.` Ra ≥2 UC candidate → chạy đầy đủ bước 5-6 và hỏi xác nhận (KHÔNG kết luận "Feature duy nhất").

## Chọn Feature cần làm
Hỏi nếu chưa chỉ định: Feature nào làm trước, hay làm hết theo "Thứ tự xử lý" (mặc định theo cột `#`). Cảnh báo nếu thứ tự đặt Feature phụ thuộc trước Feature nền tảng (Cross-Feature Check sẽ không có gì để so).

## Output confirm

---
## 📥 INPUT RECEIVED
| File | Status | Ghi chú |
|---|---|---|
| SRS nguồn v1.0 | ✅ Đọc được | Phạm vi Function: [ID...] |
| Registry hàng [Function] | ✅ | Feature gợi ý: [...] |
| srs_template / srs_id_rule / SWE.1_Guideline / scenario_format_rules | ✅ | |
| LD_SWE1_QA_Log.md | ✅ Có / ➕ Mới tạo | |

**BẢNG UC CANDIDATE (sơ bộ):** `| # | UC candidate | ID tham chiếu — nội dung + căn cứ gán | Nhóm FR/§ | Kết quả rà soát (Giữ / Tách thành X,Y / Gộp vào Z làm Business Rule) |`

**BẢNG FEATURE OVERVIEW:** `| # | Feature (đề xuất) | UC candidate gộp | Nhóm FR/§ gộp | Thứ tự xử lý | Lý do (tín hiệu nào, evidence gì) |`. UC candidate đã tách ở Split Check ghi nguồn tách (`UC candidate A (Part A)`). Sắp cột `#` theo ID nhỏ nhất trong nhóm (thứ tự tài liệu nguồn). "Thứ tự xử lý" chỉ điền khi có phụ thuộc: Feature nền tảng (trigger độc lập, tạo state/đối tượng cho Feature khác) trước; Feature sinh từ UC bổ trợ giữ riêng xếp sau Feature chủ; không phụ thuộc → `—`.

**Đối chiếu ID (2b):** Tổng ID: X / Đã gán: Y ✅ (Z ID mục chung/Deferred/Function khác — đã liệt kê).
**Phát sinh cần làm rõ:** [...]
**Feature được chọn:** [...]

---
## ✅ XÁC NHẬN INPUT
1. Phạm vi ID của Function đúng và đủ chưa? 2. Bảng Feature Overview đúng chưa? (Confirm / Từ chối-tách riêng / Yêu cầu đọc thêm cho từng dòng) 3. Bắt đầu từ Feature nào?

*Chỉ sau khi chủ dự án confirm đủ toàn bộ bảng Feature Overview → sang Bước 1, xử lý theo ĐƠN VỊ FEATURE. Ghi quyết định vào `docs/SWE.1/_work/<Function>_progress.md` (tạo nếu chưa có: cột Feature | ID coverage | Status).*
