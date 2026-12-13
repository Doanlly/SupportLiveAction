---
step: 5
name: map-output
description: Ghi các entry đã duyệt (STEP 4) vào fragment mục 4 bằng tools/write_nfr_entry.py, kiểm, rồi chèn fragment vào LD_SWE1_<Function>_SRS.md; không Read/Edit tay cả file
---

# STEP 5 — Map Output

## Input của bước này

- Các entry đã duyệt ở STEP 4 (9 hàng + dòng ghi chú + `--title`).
- Template `input/non_functional_template.md` (chỉ đọc, KHÔNG bao giờ chỉnh).
- QA Log `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (các `A-nnn` đã ghi từ STEP 3–4).
- SRS Function `docs/SWE.1/LD_SWE1_<Function>_SRS.md` (đích để chèn; có thể mới là khung có sẵn `# 4 …`).

## Nhiệm vụ

Mọi thao tác tạo/ghi file dùng `tools/write_nfr_entry.py` qua `py -3 -I` (stdlib; `python` trên máy này có thể chỉ là shim Microsoft Store). **Không** `Read` cả file rồi `Edit`/`Write` đè.
Tool tự suy mục 4.x từ CATEGORY của ID, tự đánh số `4.x.n`, tự chặn ID trùng, và từ chối ghi khi nội dung sai khuôn (thông báo `ERROR:`/`REFUSED`, không ghi gì).
Đường dẫn dưới đây tính từ thư mục skill: `../../docs` = `C:\AZ_Project\LiveApp\docs`.

### 5a. Khởi tạo fragment (1 lần đầu phiên)
```
py -3 -I tools/write_nfr_entry.py --mode init-output --template input/non_functional_template.md --file output/LD_SWE1_<Function>_NFR.md --function <Function>
```
Copy template, điền tên Function, đưa **cả 6 mục** 4.1–4.6 về câu mặc định `No applicable requirement for this function was identified.` Tên file cố định `LD_SWE1_<Function>_NFR.md` (không tự đặt khác). Nếu file đã có (phiên trước) tool không ghi đè.

### 5b. Chuẩn bị content-file cho từng entry
Dùng `Write` tạo file tạm (vd `output/.tmp_entry.md`) gồm: bảng `| ID | … |`, dòng `| --- | --- |`, đúng 8 hàng `Type … Priority`, một dòng trống, rồi các dòng ghi chú `⚠️ Not yet confirmed (Qn): … (ASSUMPTION A-nnn)…` (nếu có). **Không** có heading `###` (tool tạo từ `--title`).

Checklist nội dung (tool bắt phần lớn, vẫn rà trước khi gọi):
- [ ] Hàng đầu là `| ID | LD_NFR_<CATEGORY>_<nnn> |`, đúng thứ tự `Type → Product Variant → Status → Description → Acceptance Criteria → Verification → Source reference → Priority`.
- [ ] Mỗi ô một dòng, xuống dòng trong ô bằng `<br>`, không dùng ký tự `|` trong ô.
- [ ] `Source reference`: ≥1 dòng `<ID thật>: …`, không có `A-nnn`.
- [ ] Mọi `A-nnn` trích ở ghi chú đã có trong QA Log; `Qn` chưa dùng trong SRS Function lẫn fragment.
- [ ] Không code fence, không ảnh, không tab.

Checklist an toàn: `--file` luôn nằm trong `output/` (tool từ chối `input/`); `--template` chỉ ở `init-output`; `--title` đúng `Concept` đã duyệt.

### 5c. Ghi entry
```
py -3 -I tools/write_nfr_entry.py --mode append-entry --file output/LD_SWE1_<Function>_NFR.md --title "<Concept>" --content-file output/.tmp_entry.md --srs ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md --srs-dir ../../docs/SWE.1 --qa-log ../../docs/SWE.1/QA/LD_SWE1_QA_Log.md
```
Đọc dòng `OK append-entry 4.x.n … (ID: …)`: số mục và ID khớp dự kiến? Nếu in `REFUSED …`: dừng, đọc nguyên văn từng `[E]`, sửa **nội dung** rồi gọi lại (không thử đổi tham số cho tới khi hiểu lỗi). Lỗi trùng ID → hỏi chủ dự án ghi đè hay bỏ qua, đừng tự xoá.

### 5d. Mục không có requirement và ghi chú phạm vi
- Mục chắc chắn không có yêu cầu (đã duyệt ở STEP 2): `--mode set-no-requirement --file … --section 4.2 --note "<lý do tiếng Việt, 1 dòng>"` — bắt buộc có lý do; tool từ chối nếu mục đã có entry.
- NFR bị xếp *different function* hoặc phần khái niệm thuộc Function khác: `--mode add-note --file … --section 4.x --note "NFR-ACC-001 … thuộc TextMatcher theo registry; …"` (dòng `Ghi chú phạm vi:`) để umbrella trace và người đọc không tưởng bị bỏ sót.
- Mục nào còn ở "mặc định chưa xác nhận" thì `check-fragment` cảnh báo và `merge-into-srs` từ chối (trừ `--allow-unconfirmed`).

### 5e. Kiểm và chèn
```
py -3 -I tools/write_nfr_entry.py --mode check-fragment --file output/LD_SWE1_<Function>_NFR.md --srs … --srs-dir … --qa-log …
py -3 -I tools/write_nfr_entry.py --mode merge-into-srs --file output/LD_SWE1_<Function>_NFR.md --srs ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md --in-place --srs-dir ../../docs/SWE.1 --qa-log ../../docs/SWE.1/QA/LD_SWE1_QA_Log.md
```
`merge-into-srs` thay phần từ `# 4 Non-functional Requirements` tới trước `# 5 …`, giữ nguyên kiểu xuống dòng của SRS, và **từ chối** nếu: (i) mất NFR ID đang có ở mục 4 cũ, (ii) SRS còn trích `LD_NFR_*` mà fragment không định nghĩa (Dependency treo), (iii) `Qn` của fragment trùng `Qn` của phần Functional, (iv) mục chưa xác nhận. Chỉ dùng `--in-place` cho SRS thật sau khi chủ dự án đồng ý; thử nghiệm dùng `--out <file khác>`. `--force` chỉ khi chủ dự án chấp nhận mất/treo ID.

### 5f. Hoàn tất
```
py -3 -I ../SWE1_Requirements_Analysis/tools/update_toc.py ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
```
Kết quả phải là **0 lỗi**; còn cảnh báo thì sửa hoặc giải trình. Thêm 1 dòng vào bảng Record of change của SRS (bằng `Edit` có mục tiêu): "Section 4: n NFR (swe1-nfr-analyzer)". Cập nhật `docs/SWE.1/_work/status.md` nếu có. Báo chủ dự án: số khối, A/Q mới, NFR thuộc Function khác, gợi ý `/swe1-review <Function>` (umbrella chạy `build_traceability.py check` để phủ nguồn — NFR gán cho Function khác sẽ UNCOVERED cho tới khi Function đó được viết).

## Output của bước này

Trình bày: các mục 4.x.n đã ghi (ID + tiêu đề), trạng thái từng mục 4.1–4.6 (entry / NONE-CONFIRMED), kết quả `check_srs.py`, xác nhận template `input/` không đổi.

## Self-check

17. Đã `init-output` đúng 1 lần, và **mọi** `--file` nằm trong `output/` (template không bị ghi)?
18. Content-file có đúng 9 hàng + ghi chú, không heading, không `A-nnn` trong Source reference?
19. Tool báo lỗi → đã dừng, đọc nguyên văn, sửa nội dung (không vá tay file fragment/SRS)?
20. Cả 6 mục 4.1–4.6 đều "có entry" hoặc "NONE-CONFIRMED có lý do" (không còn mặc định chưa xác nhận)?
21. NFR của Function khác đã có `add-note` ở đúng mục?
22. `merge-into-srs` không dùng `--force`/`--allow-unconfirmed` trừ khi chủ dự án đồng ý; `--in-place` chỉ sau khi được duyệt?
23. Sau chèn: `update_toc.py` đã chạy, `check_srs.py` 0 lỗi, Record of change + QA Log đã cập nhật?

Tool báo lỗi không rõ cách xử lý → trình bày nguyên văn lỗi cho chủ dự án kèm phương án khuyến nghị, không tự sửa trực tiếp file đích.
