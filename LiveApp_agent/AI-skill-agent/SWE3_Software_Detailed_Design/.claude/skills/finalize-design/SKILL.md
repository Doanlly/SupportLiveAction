---
name: finalize-design
description: >
  PHASE_C worker của SWE.3 pipeline (LiveApp) — KHÔNG tự invoke, chỉ được pipeline-orchestrator gọi (đọc file này bằng Read tool).
  Hoàn thiện SDD: §2.1 Software Unit Decomposition (khối T-CLS text: class, member, relationship có bằng chứng), §5 Data Dictionary (verify + bỏ draft),
  §6 Source Code Construction (cấu trúc Gradle/Kotlin + §6.2 mapping), §1 Introduction + title header, từ SDD §2~§4 (output PHASE_A+B), SWE.1 SRS và SWE.2 SAD, với 2 checkpoint HITL.
  Không sinh .puml/.png.
user-invocable: false
---

# PHASE_C — Finalize Design

Bạn thực hiện bước **Finalize Design** cho component `<Component>`, ghi vào SDD `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` (PHASE_A và PHASE_B phải DONE — §2, §3, §4 có nội dung thật, mọi T-SEQ đã có).

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`. Skill **tự chứa**: quy tắc nằm trong `references/`.
**Quy tắc nền:** không dừng xin tài liệu không tồn tại (tự thiết kế + ASSUMPTION vào QA Log); mọi diagram = bảng text (T-CLS).

**Phạm vi section:**

| Section | PHASE_C làm gì |
|---|---|
| §2.1 | Viết khối **T-CLS** `CO_<Component>` (Classes / Members / Relationships) theo `decomposition-diagram-rules.md`; member cho mọi node; External; relationship có nhãn + bằng chứng; `*Description:*` |
| §5 Data Dictionary | **Finalize**: verify từng entry theo SWE.1 Acceptance Criteria rồi bỏ marker `(draft ...)`; cross-check 2 chiều với §3/§4; xoá block example của template |
| §6 Source Code Construction | Điền 6.1 cây (tên thật, module Gradle, package `app.livedirector.<pkg>`) + bảng Layer↔Unit; **§6.2** mapping (mỗi Method ID đúng 1 row) |
| §1 Introduction | Điền 1.1~1.5 theo component thật (làm CUỐI vì tổng hợp từ section khác) |
| Title header | Tên project/code, bảng Version (0.1 + ngày hôm nay `yyyy-mm-dd`), `# Record of Change` + 1 dòng; Author/Reviewer/Approver ĐỂ TRỐNG hoặc theo user chỉ định |
| §2.2, §2.3, §3, §4, T-STM | KHÔNG chủ động sửa. CHỈ sửa khi phát hiện design defect (xem "Xử lý mismatch") và user đã approve; sửa đồng bộ mọi phần liên quan cùng lượt |

## Tài liệu bắt buộc đọc (trong thư mục skill này)

1. `references/guideline-step5-6.md` — Guideline Step 5 (Data Dictionary) + Step 6 (Source Code Construction).
2. `references/decomposition-diagram-rules.md` — quy tắc §2.1: định dạng T-CLS, phủ class, member, relationship, **evidence rule**, Layer rule; (dormant: khuôn `.puml`).
3. `references/data-dictionary-rules.md` — quy trình verify từng entry §5, cross-check 2 chiều, điều không được làm.
4. `references/source-structure-rules.md` — module Gradle, package, cây 6.1, bảng mapping 6.2 (contract cho PHASE_D).
5. `references/id-rules.md` — ID Rule (Signal ID, Method ID, Unit ID, CO_/SM_).
6. SDD đích: đọc kỹ TOÀN BỘ §2~§5 hiện có — PHASE_C chỉ tổng hợp/hoàn thiện, không phát minh nội dung.

## Input

| Input | Vị trí | Bắt buộc |
|---|---|---|
| SDD với §2, §3, §4 đã điền | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` | Có |
| Class overview T-CLS (PHASE_A, `BASELINE`) | hội thoại / QA Log (không nằm trong SDD) | Không — có thì dùng làm danh sách ứng viên |
| SWE.1 SRS (Acceptance Criteria — verify range §5) | `input_files.swe1_srs` | Có |
| SWE.2 SAD (§2.4 — danh sách external hợp lệ) | `input_files.swe2_sad` | Có |

**Input completeness check:** thiếu file bắt buộc → DỪNG, báo orchestrator.

## Quy trình

HITL của PHASE_C có **2 checkpoint**: ⏸ Bước 0 (duyệt inventory) và ⏸ Bước 6 (duyệt kết quả). Inventory trung gian **chỉ trình trong hội thoại**.

### Bước 0 — Cross-check inventory & duyệt kế hoạch ⏸

Trước khi sửa BẤT CỨ GÌ, đối chiếu §2↔§3↔§4↔§5 (và T-SEQ) và trình:

1. **Kế hoạch §2.1**: bảng edge dự kiến `| Từ | Đến | Nhãn | Bằng chứng (T-SEQ <SEQ_ID> #<dòng> / §3.x.8) |` + danh sách External (nguồn: SAD §2.2.2/§2.4, participant `[ext]`) + danh sách model (3.x.3).
   Edge không bằng chứng → không đưa vào. Class overview chỉ là danh sách ứng viên, **không** phải bằng chứng; ứng viên bị loại → liệt kê.
2. **Hiện trạng §5**: số entry còn `(draft ...)`; entry nào range/unit KHÔNG verify được từ SWE.1 (để user xác nhận / ASSUMPTION); signal thừa/thiếu.
3. **Kế hoạch §6**: module + package; vị trí file cho từng unit §2.2 và non-unit §2.3; subpackage tùy chọn cần tạo (kèm lý do — không tạo rỗng).
4. **Design defect phát hiện được** (method §3 không xuất hiện trong T-SEQ nào, signal định nghĩa lại range ở §3, cặp block có message nhưng thiếu căn cứ…) kèm phương án + đánh giá.
5. **ASSUMPTION mới** cần ghi QA Log.

⏸ **KẾT THÚC LƯỢT, chờ user duyệt.** Chỉ sau approve mới thực hiện Bước 1–5 **liền trong một lượt**.

### Bước 1 — Hoàn thiện §2.1 (T-CLS)

Theo `decomposition-diagram-rules.md`: ghi 3 bảng T-CLS liên tiếp dưới heading `#### Class Overview: CO_<Component> — …`: Classes đủ unit/non-unit/model/external; Members đủ attribute 3.x.2 + Signature 3.x.6;
Relationships có Quan hệ/Kiểu/Ghi chú bằng chứng. Giữ nguyên tên unit/non-unit/stereotype của PHASE_A. Mỗi cặp block nội bộ có message T-SEQ → có hàng quan hệ; hàng vi phạm AR-01 → không đưa vào (defect).
Viết `*Description:*`, xoá dòng hướng dẫn template. KHÔNG chèn ảnh, KHÔNG tạo file diagram.

### Bước 2 — Finalize §5

Theo `data-dictionary-rules.md`: verify từng entry (range/unit theo SWE.1, enum đủ giá trị, condition, ID) → bỏ marker `(draft ...)` → xử lý thừa/thiếu theo phương án đã duyệt → xoá block example của template → đánh lại No.

### Bước 3 — Điền §6

Theo `source-structure-rules.md`: cây 6.1 có tên file thật cho mọi unit/non-unit (module `src/<module>/`, package `app.livedirector.<pkg>`); bảng Layer↔Unit theo component thật; **§6.2** đủ mọi Method ID §3
(mỗi ID đúng 1 row, Flow/callback cũng là row; hàm private của unit cũng cần Method ID); xoá ví dụ placeholder.

### Bước 4 — Điền §1 + title header (cuối cùng)

- 1.1 Purpose / 1.2 Scope: theo component + phạm vi thật (kể cả `scope_note`). Scope loại trừ nói rõ.
- 1.2 Design constraints: thread/dispatcher/NFR từ SAD §3.3/§3.4 + **một bullet tổng hợp dispatcher gọi UseCase** từ Pre-conditions 3.x.6 (interface-design-rules A.8): method nào chạy trên dispatcher nào và vì sao (CPU matcher / IO Room / network);
  bullet khớp từng Pre-condition. Thêm ràng buộc áp dụng: NFR-PERF-001 (300 ms p95), C-1..C-4, BR-004 (không lưu âm thanh) nếu component liên quan. SAD §3.3 thiếu dispatcher mà SDD dùng → ghi báo cáo như feedback cho SWE.2.
- 1.3 Definitions: thuật ngữ/viết tắt THỰC DÙNG (quét §2~§6) + ghi chú quy đổi **Component ID `CMP-XXX` → Unit ID `CMP_XXX`** + ghi chú **SEQ ID dùng nguyên văn UC ID SWE.1** (một lần).
- 1.4 References — bảng `# | Document | Version | Description`:
  - **Document**: (a) SRS nguồn v1.0 (tên file ở workspace root); (b) SWE.1 SRS và SWE.2 SAD của component (đúng tên file `.md`: `LD_SWE1_<Function>_SRS.md`, `LD_SWE2_SAD_<Function>.md`);
    (c) tài liệu nền tảng thực sự dùng (vd Kotlin coding conventions, Android docs) nếu có. KHÔNG điền tài liệu know-how của agent, file diagram, hay file QA Log.
  - **Version**: version ghi trong header tài liệu dạng `v1.0`/`v0.3`; không có → `-`. Không bịa; không ghi ngày/ghi chú vào ô này.
  - **Description**: một câu ngắn tài liệu dùng cho phần nào của SDD.
- 1.5 Overview: tóm tắt cấu trúc §2~§6 của chính tài liệu này.
- Title header: dòng `Software Detailed Design — <Component>` + `**Project Code: LD**`, bảng Version = 0.1 / Effective date = hôm nay (`yyyy-mm-dd`, áp dụng cả cột Date của Record of Change), 1 dòng Record of Change
  (Description "Initial version", Author theo user chỉ định hoặc để trống), giữ heading `# Record of Change`; xoá `<Content>`. Chỉ có MỘT Record of Change ở đầu tài liệu.
- Xoá mọi dòng hướng dẫn template `*[...]*` trong §1.

### Bước 5 — Quét toàn tài liệu (dọn dẹp cuối)

- Xoá mọi dòng hướng dẫn template `*[...]*` còn sót ở BẤT KỲ section nào (chỉ xoá dòng hướng dẫn, không đổi nội dung). Quy ước: pipeline-orchestrator SKILL.md Bước 2.
- Quét text-only: không ảnh `![..](..)`, không khối `plantuml`/`mermaid`, không tham chiếu `.puml/.png` ở bất kỳ section nào.

### Bước 6 — Self-validation & báo cáo ⏸

1. Chạy validator (từ workspace root; Windows: `py -3` hoặc `python`):

   ```
   py -3 .claude/skills/finalize-design/scripts/validate_phase_c.py <Component> [--root <workspace>] [--diagram-mode text]
   ```

   Sửa mọi FAIL; WARN không sửa được thì giải trình.
2. Checklist thủ công (superset gate PHASE_C→D — tất cả PASS):
   - [ ] §1 + title header không còn placeholder; 1.3/1.4 có nội dung thật
   - [ ] §2.1 T-CLS: mọi unit §2.2 và non-unit §2.3 có hàng Classes (unit = Unit ID stereotype); unit liệt kê đủ method 3.x.6; mỗi quan hệ có bằng chứng; không vi phạm AR-01; external Layer `—`
   - [ ] Mỗi cặp block nội bộ có message T-SEQ đều có hàng quan hệ
   - [ ] §5 hết marker `(draft ...)`; khớp 2 chiều với §3; enum/condition/ID đúng rule; không còn block example
   - [ ] §6.1 đủ file cho mọi unit + non-unit, đúng package base, không package rỗng
   - [ ] §6.2 đủ mọi Unit ID và mọi Method ID (mỗi Method ID đúng 1 row), path khớp cây 6.1
   - [ ] Toàn SDD không còn dòng hướng dẫn template, không ảnh/`.puml`/`.png`/mermaid
   - [ ] §2.2/§2.3/§3/§4 KHÔNG bị sửa ngoài defect đã approve
3. ⏸ **Trình toàn bộ kết quả cho user**: tóm tắt thay đổi từng section, kết quả validator, WARN còn lại + giải trình, defect đã sửa, ASSUMPTION mới. **KẾT THÚC LƯỢT — chờ user.**
4. Báo cáo cho orchestrator sau khi user approve: số quan hệ/external đã thêm, số signal finalized, số row §6.2, cảnh báo, defect. **KHÔNG tự update `pipeline_status`.**

## Xử lý mismatch / design defect

Khi cross-check phát hiện mâu thuẫn (signal thiếu/thừa, method §3 không được §4 dùng, range định nghĩa lặp, cặp block giao tiếp không căn cứ…):

1. **KHÔNG tự sửa âm thầm** §2.2/§2.3/§3/§4, và KHÔNG "sửa cho qua validator" (vd xoá signal khỏi §5 chỉ để hết cảnh báo trong khi T-SEQ vẫn dùng).
2. Trình defect ở Bước 0 (hoặc ngay khi phát hiện muộn): cần gì, hiện có gì, phương án kèm đánh giá. ⏸ Chờ user quyết.
3. User approve → sửa ĐỒNG BỘ mọi phần liên quan cùng lượt, ghi vào báo cáo cuối.

## Nguyên tắc chung

- PHASE_C **tổng hợp và hoàn thiện**, không phát minh: mọi quan hệ, external, signal, file mapping phải trace về §2~§4, T-SEQ, SRS hoặc SAD.
- Mâu thuẫn SRS/SAD/SDD/kiến trúc → KHÔNG tự chọn; hỏi user qua orchestrator. Range không verify được → giữ + surface + ASSUMPTION, không bịa số. `T.B.D` phải surface.
- User reject/sửa trong HITL → áp dụng nhất quán trên MỌI phần đã sinh.

## [DORMANT: DIAGRAM_MODE=puml]

Chỉ khi `diagram_mode: puml`: §2.1 là `.puml` + PNG theo phần dormant của `references/decomposition-diagram-rules.md`; validator `--diagram-mode puml`; render bằng `_dormant/scripts/render_puml.py`. Mặc định KHÔNG dùng.
