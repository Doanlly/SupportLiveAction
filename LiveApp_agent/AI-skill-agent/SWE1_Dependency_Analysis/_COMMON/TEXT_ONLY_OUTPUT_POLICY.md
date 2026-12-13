# TEXT_ONLY_OUTPUT_POLICY — Chỉ xuất nội dung dạng văn bản

> Áp dụng cho MỌI skill/agent trong `AI-skill-agent/`. Yêu cầu của chủ dự án:
> *"Không dùng các class/sequence diagram làm output, nhưng vẫn bao gồm trong skill; khi AI sinh tài liệu chỉ có nội dung dạng văn bản."*

## 1. Nguyên tắc

1. **Đầu ra = Markdown văn bản + bảng.** Cấm sinh: file `.puml`, `.png`, `.svg`, `.jpg`, `.mmd`, `.drawio`; cấm khối mã ` ```plantuml `, ` ```mermaid `, ` ```dot `, ` ```uml `; cấm chèn ảnh `![...](...)`; cấm gọi `plantuml.jar`, `render_puml.py` hoặc bất kỳ bước render ảnh nào.
2. **Phương pháp luận diagram vẫn nằm trong skill.** Các bước *phân tích* (liệt kê participant, thứ tự message, fragment alt/opt/loop/par, phân rã unit, quan hệ phụ thuộc, trạng thái) KHÔNG bị bỏ — chỉ đổi **dạng kết xuất** sang bảng văn bản chuẩn ở §3. Nội dung hướng dẫn `.puml` gốc được giữ trong skill dưới nhãn **`[DORMANT: DIAGRAM_MODE=puml]`**.
3. **Công tắc**: mỗi agent có `DIAGRAM_MODE` trong `CLAUDE.md`: `text` (**mặc định, bắt buộc**) | `puml` (chỉ bật khi chủ dự án nói rõ "bật puml"). Khi `text`: bỏ qua mọi bước tạo/render/kiểm `.puml/.png`; validator chạy nhánh kiểm bảng văn bản.
4. **ID giữ nguyên** (vd `SQ`, `SEQ_…`, `Unit ID`, `Method ID`) để truy vết SRS ↔ SAD ↔ SDD ↔ code không đổi. Bảng text mang ID thay cho file diagram.
5. Khi nguồn (SRS gốc) có sơ đồ (vd `stateDiagram-v2` mermaid §5.2) → **chuyển thành bảng T-STM**, không sao chép khối mermaid.

## 2. Quy ước chung cho bảng text

- Mỗi "diagram" = 1 mục có tiêu đề `#### <Loại>: <ID> — <Tên>` + dòng `Participants/Elements:` + bảng. Bảng PHẢI parse được bằng script (header cố định, 1 dòng/phần tử, không gộp ô, không HTML `<br>` trong cột khóa).
- Tên component/class/method trong bảng PHẢI khớp tuyệt đối với bảng mô tả component (SAD §2.2/§2.3) hoặc Unit Summary (SDD §2.2) — validator đối chiếu chuỗi.
- Điều kiện (guard) viết trong `[...]`; không dùng dấu `|` trong ô (dùng `¦` hoặc `/` nếu cần).

## 3. Định dạng kết xuất chuẩn (normative)

### T-SEQ — Sequence (thay `.puml` sequence)

```
#### Sequence: <SEQ_ID> — <tên>   (Scenario: <SC_ID>)
Participants: P1=<Actor|Component> · P2=<Component> · …
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | tap "Bắt đầu" | — | sync | | |
| 2 | LiveScreen | LiveViewModel | onStartClicked() | — → Unit | sync | | |
| 3 | LiveViewModel | PreCheckUseCase | invoke(sessionId) | String → PreCheckResult | sync | alt [còn severity 3] | |
| 3.1 | LiveViewModel | LiveScreen | emit(ShowOverrideDialog) | — | async | | UiEffect |
| 3.2 | — | — | — | — | — | else [sạch] | |
| 3.3 | LiveViewModel | LiveEngine | start(sessionId) | String → Result<Unit> | sync | | |
| 3.4 | — | — | — | — | — | end | đóng alt |
```
Quy tắc: `Kind` ∈ `sync | async | return | self | create | destroy`; `Fragment` ∈ `alt [cond] | else [cond] | opt [cond] | loop [cond] | par | break [cond] | end` (dòng fragment không có From/To/Message — điền `—`); đánh số `#` dạng dotted để thể hiện lồng nhau (3, 3.1, 3.2 …); mỗi `alt/opt/loop/par` PHẢI có `end` tương ứng; `return` chỉ dùng khi cần nêu giá trị trả về quan trọng. Message tới/từ thành phần ngoài (Supabase, Google Play, Android framework) ghi rõ tên API thật.

Mở rộng dùng trong **SAD (SWE.2)** — chi tiết ở `SWE2_Architecture_Design_Generator/rules/sad-text-format.md`: (1) dòng tùy chọn `Input States: <Component> = <trạng thái>; …` ngay dưới `Participants`; (2) `Fragment` có thêm `ref [<SEQ_ID>]` (dòng riêng, dùng cho tiền điều kiện đã mô tả ở sequence khác); (3) SAD luôn dùng `alt` cho mọi nhánh điều kiện, không dùng `opt`; (4) bảng Interface (mục 2.4) có cột `Origin` ∈ `ANDROID | DESIGNED A-nnn | EF-CONTRACT A-nnn | T.B.D Q-if-nn`. SDD (SWE.3) vẫn dùng khung T-SEQ cơ bản ở trên.

### T-CMP — Component / Architecture (thay component diagram)

```
#### Component Model: <ID> — <tên>
| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
```
(2 bảng liên tiếp: Components rồi Relationships.)

### T-CLS — Class / Unit decomposition (thay class diagram, decomposition diagram)

```
#### Class Overview: <ID> — <Unit hoặc nhóm>
| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
```
Layer ∈ `ui | presentation | domain | data | core`. Quy tắc phụ thuộc: `ui → presentation → domain ← data`; `domain` KHÔNG phụ thuộc Android framework (vi phạm = lỗi review).

### T-STM — State machine (thay state diagram)

```
#### State Machine: <ID> — <tên>
Initial: <State> · Final: <State, …>
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
```
Mỗi state xuất hiện ≥1 lần ở cột From hoặc To; state không có đường ra (ngoài Final) bị coi là lỗi.

### T-FLOW — Luồng màn hình / activity (thay transition diagram)

```
| # | From Screen | Trigger | Guard | To Screen | Ghi chú |
```

## 4. Cách mỗi agent áp dụng

| Agent | Thay đổi bắt buộc |
|---|---|
| SWE.1 | Mục "SW Context Diagram/Boundary" → bảng External Entities + Interfaces + In/Out-of-scope; state machine §5.2 → T-STM |
| SWE.2 | Component diagram → T-CMP; `/sequence-generator` → sinh **T-SEQ** vào cuối từng mục "Sequence diagram" của SAD; bỏ `plantuml.jar`, `update_sequence_main_colors.py`, `verify_sequence.py` bản `.puml` (giữ ở `_dormant/`) |
| SWE.3 SDD | Unit decomposition → T-CLS; sequence mỗi scenario → T-SEQ trong SDD §4; state machine §3.x.7 → T-STM; `render_puml.py` ngừng dùng; `validate_phase_b/c` có nhánh `--diagram-mode text` (mặc định) |
| SWE.3 Screen | Không sinh ảnh mockup; sinh Compose code + bảng T-FLOW/bảng mô tả bố cục |
| SWE.4 | Test report dạng Markdown; không chèn sơ đồ |

## 5. Danh sách kiểm (mọi skill tự chạy trước khi bàn giao)

- [ ] `Glob docs/**/*.{puml,png,svg,mmd}` do AI sinh = 0 file.
- [ ] `Grep "```(plantuml|mermaid|dot|uml)"` trong tài liệu đầu ra = 0 kết quả.
- [ ] Mọi diagram có bảng text đúng §3 + ID truy vết.
