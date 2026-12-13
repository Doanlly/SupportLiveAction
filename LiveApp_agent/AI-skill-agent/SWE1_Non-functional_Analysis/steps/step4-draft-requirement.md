---
step: 4
name: draft-requirement
description: Soạn đủ 9 hàng (ID đến Priority) + tiêu đề + dòng ghi chú cho một Reconciled Item đã duyệt ở STEP 3
---

# STEP 4 — Draft Requirement

## Input của bước này

Một Reconciled Item đã duyệt (`Concept`, `Category → Section`, `Chosen Target` + mức nguồn, `Contributing Sources`, `Conflict Note`, `Platform check`, `Assumptions`) + output STEP 1 (Owned Keywords, ràng buộc) + QA Log (để biết `A-nnn` đã ghi).
Không tự sửa kết quả STEP 3 — thấy cần sửa thì quay lại STEP 3.

## Nhiệm vụ

Soạn đúng 9 hàng theo thứ tự, mỗi hàng có quy tắc cố định. Ngôn ngữ: hàng `Description`, `Acceptance Criteria` bằng **tiếng Anh** chuẩn tắc; trích dẫn `Source reference` và ghi chú dưới bảng bằng **tiếng Việt**. Không viết tên class/hàm/thuật toán nội bộ (SWE.1 mô tả hành vi/chất lượng quan sát được; API nền tảng chỉ nêu khi là điều kiện môi trường).

### 4a. ID
`LD_NFR_<CATEGORY>_<nnn>`, CATEGORY ∈ PERFORMANCE, RELIABILITY, SECURITY, PRIVACY, USABILITY, ACCESSIBILITY, RESOURCE, MAINTAINABILITY.
- Nếu SRS Function đã nhắc ID này trong `Dependency` (STEP 1b) → **dùng lại đúng ID đó**.
- Ngược lại: số `nnn` kế tiếp **toàn dự án** của CATEGORY đó — chạy `tools/write_nfr_entry.py --mode next-ids --srs-dir <docs/SWE.1> --srs <SRS Function> --file <fragment> --qa-log <QA Log>`.
  (Khác bản gốc đếm theo từng file: ID không chứa mã Function nên phải duy nhất toàn dự án; tool từ chối ID đã có ở SRS khác.)

### 4b. Type — cố định `Non-Functional`.
### 4c. Product Variant — `Common` | `Free` | `Pro` (BR-003; không bao giờ `T.B.D`)
`Common` nếu yêu cầu áp dụng cho cả hai gói. `Free` hoặc `Pro` khi điều kiện kiểm chỉ đạt được ở một gói (vd phiên 120 phút chỉ Pro vì Free dừng ở 30 phút) — nêu lý do ở ghi chú.
### 4d. Status — cố định `Draft`.

### 4e. Description
`The SW shall <action> <measurable property> <threshold + unit> under <operating condition>, measured by <method>.`
- `threshold + unit` lấy từ `Chosen Target` (đã qua STEP 3); số tự đặt vẫn viết cụ thể.
- `operating condition`: trạng thái phiên, thiết bị, chế độ (vd "with the session in LIVE state and the screen on").
- `method`: log mốc thời gian / heap dump / quay màn hình / quét tĩnh / bắt gói mạng / tính tỷ lệ — công cụ có thật, kèm tập thiết bị (5 thiết bị tham chiếu).
- Một câu, kết thúc bằng dấu chấm; bắt đầu đúng `The SW shall `.

### 4f. Acceptance Criteria
Diễn giải lại thành tiêu chí pass/fail **độc lập** (không chép nguyên Description). Mỗi tiêu chí: `shall` + **con số + đơn vị** + điều kiện đo (cỡ mẫu, thống kê p95/p90, tập thiết bị). Nhiều tiêu chí: đánh số `1. …<br>2. …`. Tool kiểm TỪNG tiêu chí (tách theo `<br>`, bỏ số thứ tự `1. `): thiếu `shall` hoặc thiếu chữ số ở bất kỳ tiêu chí nào đều bị từ chối.

### 4g. Verification — tra theo bản chất phép đo

| Bản chất phép đo (cột "Đo lường" của §8 / điều kiện bạn đặt) | Verification |
|---|---|
| Đo định lượng trên thiết bị bằng log/benchmark/Battery Historian/thermal API/chèn lỗi/tải/bộ test chuẩn | `Test` |
| Tính từ sản phẩm có sẵn (tỷ lệ tương phản, số liệu tĩnh, số trong tài liệu) | `Analysis` |
| Kiểm tĩnh nhị phân: mã, kiến trúc, CI quét, checklist, dò kho lưu trữ, rà tài liệu | `Inspection` |
| Soak dài (≥60 phút) hoặc cảm nhận/thử với người dùng thật (guideline SWE.1 §5) | `Demonstration` |
Không tự chọn phương pháp khác với cột "Đo lường" của nguồn nếu nguồn đã nêu; nguồn chỉ nêu "Review pháp lý" → `Inspection` (rà tài liệu), và việc có thuê luật sư đã được chốt là KHÔNG (PD-05, `_COMMON/LIVEAPP_PROFILE.md` §3A); không được viết "đã rà soát pháp lý".

### 4h. Source reference
Mỗi dòng một nguồn, nối bằng `<br>`, dạng `<ID>: <trích ngắn tiếng Việt từ nguồn>` với ID thật (`NFR-/FR-/BR-/AC-/C-/BG-`). Dòng con trỏ cho phép: `Phụ lục E.2: …`, `§6: …`, `Android: …`.
- **Không** ghi `A-nnn`/"ASSUMPTION" ở hàng này: công cụ truy vết của umbrella coi `A-nnn` là mã nguồn và báo "mã lạ". Giả định ghi ở dòng `⚠️` dưới bảng (4j).
- Không ghi `Conflict Note`; không bịa mã (tool đối chiếu mã với SRS nguồn).

### 4i. Priority

| Mức | Khi nào |
|---|---|
| `Critical` | Nguồn nằm trong §12 "Kỹ thuật" (NFR-REL-001, NFR-ACC-001, NFR-PERF-001) hoặc ràng buộc cứng (C-1..C-4, BR-004) |
| `High` | NFR §8 khác có số/đo cụ thể gắn với Live Mode hoặc tuân thủ |
| `Medium` | Nguồn ghi "mục tiêu/kiểm chứng ở POC", hoặc số do chính bạn đặt (ASSUMPTION), hoặc ngoài Live Mode |
| `Low` | Mong muốn, không ảnh hưởng chức năng cốt lõi |
Đây là giá trị đề xuất; chủ dự án có thể chỉnh khi duyệt.

### 4j. Dòng ghi chú dưới bảng (sau một dòng trống)
- Mỗi số tự đặt: `⚠️ Not yet confirmed (Q<n>): <tiêu chí nào> — <giả định gì> (ASSUMPTION A-nnn); <nguồn nêu gì>.` `Q<n>` liên tục trong **một file SRS** — số nhỏ nhất chưa dùng trong cả phần Functional lẫn fragment (`next-ids` → `NEXT-Q`); `A-nnn` phải đã có trong QA Log.
- Tùy chọn: `Business Rule: …`.
- Tiêu đề entry (tham số `--title`): cụm danh từ tiếng Anh Title Case ≤8 từ, dạng `<Attribute> <Constraint>` (vd `Guardian Alert Latency`).

## Ví dụ (Concept "Guardian alert latency")

```
ID: LD_NFR_PERFORMANCE_001
Type: Non-Functional
Product Variant: Common
Status: Draft
Description: The SW shall display a Guardian alert (severity 2 banner, or severity 3 border, vibration and banner) within
  300 ms (p95) after an ASR partial result containing a prohibited phrase is received, with the session in LIVE state, ASR
  running and the screen on, measured by timestamp logs on the 5 reference devices.
Acceptance Criteria: 1. The time from partial-result receipt to the first displayed alert frame shall be 300 ms or less at
  the 95th percentile on each of the 5 reference devices, computed from at least 200 alert events per device.<br>2. The
  measurement shall be made with at least 300 effective rule terms loaded (the MVP seed size).
Verification: Test
Source reference: NFR-PERF-001: …<br>AC-LIVE-006: …<br>FR-LIVE-005: …<br>Phụ lục E.2: Ngân sách 300ms tính từ partial result
Priority: Critical
⚠️ Not yet confirmed (Q3): Acceptance Criteria 1 và 2 — … (ASSUMPTION A-003); SRS nguồn chỉ nêu "log trên 5 thiết bị tham chiếu".
```
(Bản đầy đủ nằm ở `sample/entries/01_PERFORMANCE_001.md`.)
Giải thích kèm (chat): Priority Critical vì NFR-PERF-001 là cổng §12; Verification Test vì đo log định lượng; Product Variant Common vì Guardian như nhau ở Free và Pro.

## Output của bước này (trình bày trước khi xin duyệt)

Khối 9 hàng + dòng ghi chú + `--title`, kèm giải thích ngắn tiếng Việt cho `Verification`, `Product Variant`, `Priority`, và `A-nnn`/`Qn` đã dùng.

## Self-check (trả lời được cả 5 câu)

12. ID đã dùng lại ID mà scenario nhắc tới (nếu có), hoặc lấy từ `next-ids` (không bắt đầu lại từ 001 khi dự án đã có)?
13. Description đúng khuôn (`The SW shall … measured by …`), threshold lấy đúng từ Chosen Target?
14. Mỗi Acceptance Criteria có `shall` + số + đơn vị + điều kiện đo (cỡ mẫu/thống kê/thiết bị)?
15. Verification tra đúng bảng 4g; Product Variant không phải `T.B.D`; Priority theo bảng 4i?
16. Source reference có ≥1 ID thật, không có `A-nnn`; mọi số tự đặt có dòng `⚠️ Not yet confirmed (Qn)` + `A-nnn` đã ghi trong QA Log?

Thiếu thông tin để xác định điều kiện đo hoặc ngưỡng → quay lại STEP 3d tự đặt số (ASSUMPTION); chỉ hỏi chủ dự án nếu là quyết định sản phẩm.
