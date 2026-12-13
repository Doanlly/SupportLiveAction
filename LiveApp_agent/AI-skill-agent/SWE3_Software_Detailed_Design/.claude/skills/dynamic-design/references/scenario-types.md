# Scenario Types — phân loại, mapping ID, và quy tắc coverage

File này chốt các quy tắc mà Guideline Step 4 (`guideline-step4.md`) không nói rõ. Khi `guideline-step4.md`/`id-rules.md` và file này lệch nhau về **Sequence ID và phân loại scenario**,
file này thắng.

## 1. Phân loại scenario — theo ID token, KHÔNG theo heading

Scenario type được xác định bằng token `SC_<TYPE>` trong Scenario ID của SRS:

| Token trong SRS Scenario ID | Type trong §4 / SEQ ID |
|---|---|
| `SC_MAIN` | Main |
| `SC_ALTERNATE` (hoặc `SC_ALT`) | Alt |
| `SC_EDGE` | Edge |
| `SC_EXCEPTION` | Exc |

**Lý do:** SRS viết tay có thể đặt scenario sai heading (vd `…_SC_EDGE_001` nằm dưới heading "Alternate Scenario", còn heading "Edge Scenario" ghi "None").
Phân loại theo heading sẽ vừa thiếu Edge vừa thừa Alt.

- Heading và ID token lệch nhau → **tin ID token**, ghi discrepancy vào báo cáo cuối (không tự sửa SRS).
- Scenario ID không chứa token nào trong 4 loại → DỪNG scenario đó, hỏi user.

## 2. Scenario type không tồn tại → "Not applicable", không được bỏ trống

Mỗi use case phải có đủ 4 sub-subsection (Main / Alternate / Edge / Exception). Loại nào SRS không định nghĩa scenario:

- Vẫn giữ heading sub-subsection trong §4.
- Thay bảng bằng một dòng: `*Not applicable — <justification>.*`
- Justification lấy từ chính SRS nếu có (vd "None defined" trong SRS) — trích lại, không bịa lý do mới. SRS không nói gì → "SRS defines no <type> scenario for this use case."
  và đưa vào báo cáo cuối như **gợi ý bổ sung scenario cho SWE.1** (vd UC có ngưỡng đo được 300 ms nhưng chưa có Edge).

## 3. Chuỗi mapping ID (SRS → SAD → SWE.3)

```
SRS Scenario ID          (vd LD_LiveGuardian_UC_001_SC_MAIN_001)
  → SAD MATRIX marker    (<!-- MATRIX: LD_LiveGuardian_UC_001_SC_MAIN_001 --> hoặc **Scenario ID:** trong SAD 3.1)
  → SWE.2 Sequence ID    (dòng "**Sequence ID:**" / "**Sequence Diagram ID:**", vd LD_LiveGuardian_UC_001_SQ_001)
  → SWE.3 Sequence ID    (SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD — do PHASE_B cấp)
```

- Scenario có trong SRS nhưng SAD chưa có mapping (`*To be completed.*`) → không tự chế; ghi `—` vào cột SWE2 + đưa vào danh sách cảnh báo. Agent vẫn viết T-SEQ SWE.3 từ SRS + §3
  (kèm ASSUMPTION nếu phải suy luận luồng cấp component).
- Cột SWE2 khác `—` phải là ID **có thật trong SAD** (validator FAIL nếu SAD đọc được mà không tìm thấy).
- Một Scenario ID ứng nhiều SWE.2 SQ (hiếm): chọn SQ chính cho cột; SQ còn lại ghi ở cột Note của hàng đầu T-SEQ.

## 4. SWE.3 Sequence ID — format

```
SEQ_[UC_ID]_[Type]_[FlowName]_DD
```

- **`UC_ID` = nguyên văn Use Case ID của SWE.1** (vd `LD_LiveGuardian_UC_001`), KHÔNG rút gọn. PHASE_C ghi chú một lần ở §1.3.
- `Type` ∈ {Main, Alt, Edge, Exc}. `FlowName` PascalCase 1–3 từ, đặt theo tên scenario; hai scenario cùng UC + cùng Type phải có FlowName khác nhau.
- **Một Scenario ID = một SEQ ID = một khối T-SEQ** (text-sequence-format.md).

## 5. Nội dung bắt buộc theo từng type

| Type | T-SEQ phải thể hiện |
|---|---|
| Main | Mọi hành động **Then** của SRS Main Scenario trace về một message cụ thể giữa các block; Args → Return từng call + fragment `alt` cho giá trị của scenario; trạng thái cuối = Output Data của SRS (ghi ở Note hàng cuối: `Output: …`) |
| Alt | **Điểm phân kỳ** so với Main: unit nào phát hiện điều kiện alternate, luồng rẽ nhánh ra sao (`alt`/`else`) |
| Edge | Unit nào **phát hiện boundary** (pre-condition 3.x.6 hoặc range §5), phản ứng + kết quả trả về caller |
| Exc | Điểm phát hiện lỗi, đường truyền lỗi qua các block, xử lý; **unit phát hiện + error code phải khớp bảng Error Handling** của method đó (`alt [<ERROR_CODE>]`); thể hiện state KHÔNG đổi khi trả lỗi (`Note: state unchanged`) |

## 6. Phạm vi use case

- Danh sách use case = hợp (union) cột **SWE.1 Reference** của §2.2 SDD, giới hạn bởi `scope_note` trong front-matter (nếu có).
- Mỗi use case = đúng một subsection `4.1.<n>`, thứ tự theo §2.2 (unit số nhỏ trước; UC đã xuất hiện không lặp).
- UC nằm ngoài danh sách → KHÔNG tạo subsection; nhắc trong báo cáo cuối.

## 7. Format heading & bảng trong §4 (validator phụ thuộc format này)

```markdown
### 4.1.<n> <UC_ID>: <Use Case Name theo SRS>
#### 4.1.<n>.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_LiveGuardian_UC_001_SC_MAIN_001 | LD_LiveGuardian_UC_001_SQ_001 | SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD |

#### Sequence: SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD — Severity 3 hit   (Scenario: LD_LiveGuardian_UC_001_SC_MAIN_001)
Participants: P1=User · P2=LiveEngine[ext] · P3=DetectForbiddenPhraseUseCase · …
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | … |
```

- Mỗi bảng 3 cột **một** row, khối T-SEQ **ngay dưới** bảng; rồi mới tới sequence kế tiếp. Ngoại lệ: nhiều Scenario ID cùng realize **một** SEQ → các row chung một bảng, rồi một khối.
- **Không có Description** dưới bảng: điểm phân kỳ / unit phát hiện / error code thể hiện trong chính T-SEQ (fragment + cột Note). Giải thích bắt buộc nằm ngoài → một đoạn ngắn ngay dưới heading `4.1.<n>.x`, TRƯỚC bảng đầu tiên.
- **Xoá mọi dòng hướng dẫn template** (`*[...]*`) trong `# 4`, `## 4.1` và từng `4.1.<n>`/`4.1.<n>.x`.
- Nhiều scenario cùng type → lặp cặp "bảng một row + khối T-SEQ" theo thứ tự Scenario ID.
- Cấm: ảnh `![...](...)`, khối ` ```plantuml `/` ```mermaid `, tham chiếu file `.puml/.png` (text-only; chỉ ngoại lệ khi `diagram_mode: puml` — xem phần dormant).

## [DORMANT: DIAGRAM_MODE=puml]

Khi front-matter `diagram_mode: puml`: mỗi SEQ ID ứng một file `docs/SWE.3/<Component>/<SEQ_ID>.puml` (+ PNG nhúng ngay dưới bảng bằng `![<SEQ_ID>](<SEQ_ID>.png)`), thay cho khối T-SEQ;
render bằng `_dormant/scripts/render_puml.py`. Quy ước vẽ: `_dormant/README.md`. Mặc định (`text`) bỏ qua toàn bộ phần này.
