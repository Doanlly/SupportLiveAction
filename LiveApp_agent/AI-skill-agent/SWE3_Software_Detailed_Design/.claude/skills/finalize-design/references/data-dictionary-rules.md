> **Bản sao tự chứa** — quy tắc finalize §5 Data Dictionary, tổng hợp từ Guideline Step 5 + quy ước draft của pipeline (PHASE_A/B).

# Quy tắc finalize §5 Data Dictionary (PHASE_C)

## Trạng thái đầu vào

- PHASE_A đã tạo entry **draft** cho mọi Signal ID mà §3 tham chiếu, đánh dấu `(draft PHASE_A)` ở cuối cột Description.
- PHASE_B có thể thêm entry draft khi sửa design defect (cùng marker).
- §5 finalize = **verify từng entry rồi mới bỏ marker**, KHÔNG phải chỉ xoá chữ draft.

## Quy trình verify từng entry (bắt buộc trước khi bỏ marker)

Với MỖI entry còn marker `(draft ...)`:

1. **Range/Unit theo miền** — đối chiếu **SWE.1 Acceptance Criteria** (và Input/Output Data của scenario), và SRS nguồn v1.0 (BR/NFR/FR được trích) khi cần: range phản ánh giới hạn nghiệp vụ,
   không phải giới hạn kỹ thuật của kiểu (đúng: severity `1 / 2 / 3`; thời gian chống lặp `10000 ms`; sai: `Int = -2^31..2^31-1`). SRS không cho căn cứ → giữ range PHASE_A, ghi vào báo cáo
   mục "range không verify được từ SRS" (đề xuất ASSUMPTION `A-nnn`) để user xác nhận — KHÔNG bịa số.
2. **Type theo miền** — Enum/Int/Boolean/String/struct theo ngữ nghĩa. Enum: cột Range liệt kê ĐỦ mọi giá trị hợp lệ, cột Unit là `-`. Kiểu structured (data class): liệt kê field trong Description.
3. **Condition** — signal có range khác nhau theo điều kiện → mỗi điều kiện một row, CÙNG Signal ID. Không có điều kiện → `always`.
4. **ID format** — `SIG_[Component_Name]_[uid]`, uid 3 chữ số, duy nhất toàn dự án (id-rules.md). Một Signal ID không bao giờ tái sử dụng cho signal khác.
5. **Description** — nghĩa miền, 1–2 câu; bỏ marker `(draft ...)` sau khi các mục trên đạt.

## Cross-check hai chiều với phần còn lại của SDD (bắt buộc)

- **Thừa**: signal có trong §5 nhưng KHÔNG được 3.x.6 (Input/Output/Flow) tham chiếu → defect, trình user quyết (không tự xoá âm thầm).
- **Thiếu**: Signal ID được tham chiếu trong §3 (hoặc Note của T-SEQ) mà không có entry §5 → defect, bổ sung sau khi user approve.
- §3 chỉ tham chiếu Signal ID; range/unit KHÔNG định nghĩa lại trong Interface Specification. Định nghĩa lặp → defect.
- Cột No. đánh số lại tuần tự 1..n sau khi chốt.

## Điều KHÔNG làm

- KHÔNG đổi Signal ID đã cấp (đã gắn vào §3/T-SEQ — đổi ID phá traceability). Sai nghiêm trọng về ID → design defect, sửa đồng bộ mọi phần sau khi user approve.
- KHÔNG thêm signal mới không được tham chiếu từ §3/§4.
- KHÔNG giữ marker `(draft ...)` trong bản finalize — gate PHASE_C→D fail nếu còn.
- KHÔNG đưa giá trị nhạy cảm (khoá API, token) vào §5; giá trị pháp lý/chính sách chỉ trích mã tham chiếu của SRS (BR-/FR-/R1…R5), không tự suy.
