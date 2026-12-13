---
step: 3
name: reconcile-sources
description: Gộp các đầu mục Related cùng một khái niệm đo lường, áp thứ bậc nguồn của SRS nguồn, kiểm khả thi với sự thật nền tảng Android, tự đặt số cụ thể (ASSUMPTION) khi nguồn thiếu
---

# STEP 3 — Reconcile Sources

## Input của bước này

Mọi đầu mục `Related` đã duyệt ở STEP 2 + nhóm E (sự thật nền tảng Android, môi trường §2.2, token §6, Phụ lục E) + QA Log hiện có.
Không tự sửa phân loại STEP 2 — thấy một đầu mục không nên `Related` thì quay lại STEP 2 hỏi, không âm thầm bỏ.

## "Sources to reconcile" của LiveApp

Không còn 3 file khách hàng. Cần đối chiếu **ba thứ**: (1) các đầu mục của chính SRS nguồn nói về cùng khái niệm (NFR/AC/FR/BR/C); (2) sự thật nền tảng Android và thiết bị tham chiếu; (3) phần phải tự thiết kế vì nguồn thiếu (ASSUMPTION).

## Nhiệm vụ

### 3a. Gom nhóm theo khái niệm đo lường
Hai đầu mục là **cùng khái niệm** khi cùng trigger bắt đầu đo VÀ cùng điểm kết thúc/kết quả (đánh giá ngữ nghĩa, không so chuỗi). Không chắc → **mặc định KHÔNG gộp** (mỗi khái niệm một khối ở STEP 4). Ví dụ:
- NFR-PERF-001 ("partial result → cảnh báo ≤300ms p95"), AC-LIVE-006 ("≤300ms p95 viền đỏ, rung, banner"), FR-LIVE-005 ("≤300ms từ lúc nhận partial"): cùng trigger (nhận partial) + cùng kết quả (hiện cảnh báo) → **một khái niệm**.
- "Nhịp nháy ≤3 lần/giây" và "tương phản chữ ≥7:1" cùng nằm trong NFR-A11Y-001 nhưng đo hai thứ khác nhau → **hai khái niệm**, hai khối.

### 3b. Thứ bậc nguồn khi giá trị mâu thuẫn
```
C-1..C-4, BR-004 (không đánh đổi)  >  NFR-xxx (§8)  >  AC-xxx  >  FR-xxx  >  §6/§7/Phụ lục E  >  KPI BG/§12 (thông tin)
```
- Lấy giá trị/điều kiện đo theo nguồn cao nhất trong nhóm; **ghi `Q-spec-nn` vào QA Log** (trạng thái `Closed`, "đã chốt theo thứ bậc nguồn") để chủ dự án — tác giả SRS nguồn — thấy mâu thuẫn. Khác bản gốc: không chỉ nói trong chat.
- Nguồn cao nhất **không có số** (định tính / "mục tiêu, kiểm chứng ở POC") → dùng số của nguồn thấp hơn nếu có (ghi nguồn); không có → 3d.
- Mốc bắt đầu/kết thúc đo mơ hồ → chốt theo mục nêu rõ nhất (vd Phụ lục E.2: "ngân sách 300ms tính từ partial result"); ghi vào Conflict Note.

### 3c. Kiểm với sự thật nền tảng (Platform check)
Với mỗi Chosen Target, tự hỏi và ghi 1 dòng:
- Có thực hiện được trên Android 9 (API 28) trở lên và trên tập 5 máy tham chiếu (Samsung A, Xiaomi/Redmi, Oppo, Vivo, 1 tablet) không? API/tính năng bị giới hạn theo phiên bản (vd `PowerManager` thermal status chỉ có từ API 29, `createOnDeviceSpeechRecognizer` từ API 31 — kiến thức nền, ghi "chưa xác minh" nếu không chắc) → ghi `Q-beh-nn`.
- Có đụng ràng buộc cứng không (C-3: micro FGS chỉ start khi app ở tiền cảnh; BR-004; Live chạy offline)? Đụng → ràng buộc thắng, đầu mục điều chỉnh.
- Có tương thích Free/Pro (BR-003) không? (vd phiên 120 phút chỉ đạt được ở Pro vì Free dừng ở 30 phút → Product Variant = Pro.)
- Tính toán được thì tính thật (vd tỷ lệ tương phản WCAG của token §6 bằng script stdlib) và ghi số liệu thật, không ước chừng.
Không khả thi / chưa rõ → giữ yêu cầu, ghi `UNKNOWN` trong Conflict Note + `Q-beh-nn`; không bỏ requirement.

### 3d. Tự đặt số cụ thể khi nguồn thiếu (ASSUMPTION)
Áp dụng khi Chosen Target định tính, thiếu cỡ mẫu/thống kê/điều kiện đo, hoặc nguồn chỉ nêu "kiểm tra". Quy tắc:
1. Đặt **con số + đơn vị + điều kiện đo** cụ thể (vd "≥200 sự kiện cảnh báo mỗi thiết bị", "≤10 MB heap với 1,500 mục"); neo vào con số có sẵn trong nguồn khi có thể (seed ≥300 mục, 5 thiết bị, 120 phút).
2. Chọn phương án bảo thủ, đo được bằng công cụ có thật (log mốc thời gian, heap dump, quay màn hình, quét tĩnh, bắt gói mạng).
3. Ghi NGAY vào QA Log một dòng `A-nnn` (`Where` = ID khối NFR + mã `Qn`; Assumption; Rationale; Rejected alternatives; Impact; Status `Open`). Lấy số kế tiếp bằng `tools/write_nfr_entry.py --mode next-ids ...`.
4. `T.B.D` chỉ dành cho quyết định sản phẩm của chủ dự án (`Q-prod`, SRS nguồn Phụ lục D) — không bao giờ cho một con số kỹ thuật.
5. Không bịa số liệu pháp lý/chính sách sàn; số pháp lý chỉ trích mã `R1…R5`/`[n]`/`FR-`/`BR-` của SRS nguồn, chưa biết → ghi "chưa xác minh" + `Q-spec`.

### 3e. Output mỗi Reconciled Item
```
Concept: <tên khái niệm ngắn gọn, tiếng Anh, tự đặt>
Category → Section: <CATEGORY> → <4.x>
Chosen Target: <giá trị> (mức nguồn: NFR | AC | FR | BR | C | ASSUMPTION A-nnn)
Contributing Sources:
  - <ID nguồn>: <trích ngắn / giá trị / mục>
  - Android: <sự thật nền tảng liên quan, nếu có>
Conflict Note: <chênh lệch + mốc đo đã chốt; hoặc "Không có conflict">
Platform check: <FEASIBLE | UNKNOWN + Q-beh-nn | điều chỉnh vì ràng buộc cứng>
Assumptions cần ghi: <A-nnn dự kiến + Qn>
```

## Ví dụ

```
Concept: Guardian alert latency
Category → Section: PERFORMANCE → 4.1
Chosen Target: ≤300 ms at p95 from partial-result receipt (mức nguồn: NFR-PERF-001)
Contributing Sources:
  - NFR-PERF-001: partial → cảnh báo từ cấm ≤300ms (p95); đo: log trên 5 thiết bị tham chiếu
  - AC-LIVE-006: "trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung, banner"
  - FR-LIVE-005: "cảnh báo trong ≤300ms từ lúc nhận partial"
  - Phụ lục E.2: ngân sách 300ms tính từ partial result
Conflict Note: AC-LIVE-006 viết "khi người nói …" (có thể hiểu mốc là lúc nói); NFR-PERF-001 và Phụ lục E.2 nêu mốc là lúc nhận partial → chốt theo NFR (Q-spec-01, Closed). Độ trễ của chính ASR nằm ngoài ngân sách.
Platform check: FEASIBLE nếu chỉ mục luật nằm trong RAM và đường cảnh báo không chờ I/O; cần đo trên máy yếu nhất trong 5 máy.
Assumptions cần ghi: A-003 / Q3 — p95 tính RIÊNG từng thiết bị, ≥200 sự kiện/thiết bị, ≥300 mục luật nạp sẵn (nguồn chỉ nêu "log trên 5 thiết bị").
```

## Output của bước này (trình bày trước khi xin duyệt)

Danh sách toàn bộ Reconciled Item (khuôn 3e) + danh sách `A-nnn`/`Q-spec`/`Q-beh` sẽ ghi (đã ghi vào QA Log chưa). Chủ dự án có thể yêu cầu tách lại nhóm gộp nhầm, gộp thêm, hoặc đổi số tự đặt.

## Self-check (trả lời được cả 4 câu cho MỖI Reconciled Item)

8. Gộp nhóm (nếu có) dựa trên cùng trigger + cùng kết quả thật sự, hay chỉ trùng từ khóa? Không chắc → đã để riêng chưa?
9. Mâu thuẫn đã xử lý theo đúng thứ bậc nguồn và đã ghi `Q-spec` (không chỉ nói trong chat) chưa?
10. Platform check đã làm (API 28+, 5 máy, C-3/BR-004, Free/Pro) và con số tính được đã tính thật chưa?
11. Mọi giá trị tự đặt đã có `A-nnn` trong QA Log chưa, và không có số kỹ thuật nào để `T.B.D`?

Không xác định được có nên gộp hay không → trình bày 2 phương án (gộp / không gộp) kèm khuyến nghị "không gộp".
