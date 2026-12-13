# Bước 0: Nhận input (corpus nhiều file SRS) & Parse Scenario

## Nhiệm vụ
Nhận danh sách file SWE.1 SRS của app LD, parse toàn bộ Scenario + NFR, xác nhận **scope** với chủ dự án trước khi sang Bước 1.

## Input hợp lệ
- **Corpus** = mặc định mọi `../../docs/SWE.1/LD_SWE1_*_SRS.md` (hoặc danh sách file chủ dự án chỉ định). Corpus là "kho Then/Output State": dùng để tìm nguồn kể cả file nằm ngoài scope.
- **Scope** (phần được cập nhật `Dependency`) = cả corpus, hoặc 1 Function (file), 1 Feature (`3.N`), 1 UC.
- Mỗi scenario là bảng `| Field | Subfield | Content |` theo `SWE1_SRS_Writing_Guideline` §5. Skill đọc: `ID`, `Description/Given|When|Then`, `Input Data/State`, `Output Data/State|Audio|UI|Data`, `Acceptance Criteria`, `Dependency`, `Source reference`; cùng với bảng Condition (mục 3.1), bảng Entity (mục 2.1) và các khối NFR (mục 4: `| ID | LD_NFR_… |`).
- Giá trị `Dependency` ban đầu: `T.B.D` (chưa phân tích) · `None` · danh sách ID điền tay · giá trị đã đúng grammar của skill. Mọi giá trị khác `T.B.D` là **pre-filled (P)** và luôn bị re-validate ở Bước 2.

## Việc cần làm
1. Ghi nhận thư mục input. Kết quả ghi vào `output/` (vùng đệm của skill; nguồn sự thật là `docs/SWE.1/`); **không sửa file nguồn** ở bước này. Nếu `output/` đã có file trùng tên → hỏi ghi đè hay đổi tên, không tự quyết.
2. Chạy (một lệnh, toàn corpus — đừng chỉ chạy trong scope vì Bước 2 cần đủ kho Then):
   ```
   py -3 -I tools/dep_scan.py extract --files <mọi file SRS> --atoms --json output/_work/store.json --ids-out output/_work/known_ids.txt
   ```
   Lệnh in: bảng tổng hợp từng file (UC, scenario theo loại, NFR, số dòng `| ID |` so với `| Dependency |`), thống kê giá trị Dependency hiện có (A none, B links, C links+GAP, D GAP only, L chỉ-ID kiểu cũ, X `T.B.D`/sai), mục *Structure checks*, bảng Step 0, bảng NFR, bảng thực thể 2.1, bảng atom Given. File `known_ids.txt` dùng cho `check_srs.py --known-ids` ở Bước 3.
3. Đọc *Structure checks*. Lỗi `E-*` (trùng ID, `| ID |` ≠ `| Dependency |`, ID sai mẫu) → xem "Điều kiện dừng".
4. Hiển thị bảng Step 0 (rút gọn nếu > 30 dòng, nhóm theo Function/Feature):

   | # | SC ID | Type | Given (rút gọn) | Then (rút gọn) |
   |---|-------|------|------------------|-----------------|

5. Đối chiếu corpus với `docs/SWE.1/_work/function_registry.md` (nếu có): Function **chưa có file** → ghi vào danh sách "Pending cross-file" (dùng ở Bước 2/3); không dừng.
6. Hỏi xác nhận scope (một `AskUserQuestion`, khuyến nghị đứng đầu): "Phân tích toàn bộ N scenario trong K file, hay chỉ <Function/Feature/UC>?" Nêu thêm: có M NFR sẽ được đối chiếu ở Bước 2; có P scenario đã điền sẵn sẽ được re-validate.
7. Ngưỡng số lượng: **> 30 scenario trong scope** → gợi ý chia theo Function/Feature (vẫn tôn trọng nếu chủ dự án muốn toàn bộ). **> 150** → cảnh báo Bước 2/3 có thể cần nhiều lượt hội thoại, hỏi có làm cuốn chiếu ngay từ đầu không.

## Điều kiện dừng (báo rõ, không tự đoán, không tự sửa SRS)
- Không thấy scenario table → báo lỗi định dạng.
- Thiếu Given/Then, lệch cột, ID sai mẫu → liệt kê SC ID/dòng; hỏi bỏ qua hay dừng để tác giả SRS sửa.
- **SC_ID trùng lặp** (trong một file hoặc giữa hai file) → liệt kê, dừng: ID trùng làm mọi link mơ hồ. Ghi `Q-spec-nn` vào QA Log và báo umbrella/Functional.
- File không đọc được → báo lỗi cụ thể.

**Chờ chủ dự án xác nhận scope → sang Bước 1.**
