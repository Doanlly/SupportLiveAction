# _dormant — chế độ `DIAGRAM_MODE=puml` (KHÔNG dùng mặc định)

Mặc định của agent là `DIAGRAM_MODE=text`: sequence/class/state được viết thành bảng text T-SEQ / T-CLS / T-STM **bên trong SDD**; KHÔNG sinh `.puml`, `.png`, `.svg` hay mermaid.
Thư mục này chỉ giữ công cụ dùng khi chủ dự án nói rõ "bật puml" và đặt `diagram_mode: puml` trong front-matter SDD.

## Nội dung

| Mục | Công dụng |
|---|---|
| `scripts/render_puml.py` | Render `docs/SWE.3/<Component>/*.puml` thành `.png` cạnh file nguồn (cần PlantUML + Java; Graphviz khuyến nghị). Không có renderer -> exit 2, KHÔNG tự tạo ảnh giả |

## Quy ước tối thiểu khi bật puml (trung lập dự án)

1. Tên file: sequence `SEQ_<UC_ID>_<Main|Alt|Edge|Exc>_<FlowName>_DD.puml`; class overview `<Component>_unit_decomposition.puml`; state machine `SM_<Unit_ID>.puml`.
   Id trong tên file trùng đúng id dùng ở T-SEQ/T-CLS/T-STM (cùng bộ id; chỉ đổi hình thức thể hiện).
2. Participant puml tương ứng cột `Participants` của T-SEQ: user = `actor`, thành phần ngoài component (`[ext]`) = `participant` có stereotype `<<external>>`, unit/non-unit = `participant`/`entity` cùng tên §2.2/§2.3.
3. Mỗi dòng bảng T-SEQ <-> một mũi tên puml: `sync` = `->`, `async` = `->>`, `return` = `-->`, `self` = mũi tên về chính participant; fragment `alt/else/opt/loop/par/break/end` ánh xạ 1-1 từ cột Fragment.
4. Class overview: `class`/`interface`/`enum` theo cột Stereotype; quan hệ theo bảng Relationships (`..|>` implements, `-->` uses, `*--` compose, `o--` aggregate).
5. SDD nhúng ảnh bằng `![<name>](<name>.png)`; `sdd_hash.py --diagram-mode puml` gộp cả file `.puml` vào hash staleness.
6. Validator `validate_phase_b.py/validate_phase_c.py/validate_phase_d.py --diagram-mode puml` giữ phần kiểm tối thiểu cho chế độ này; các kiểm tra đầy đủ nằm ở chế độ `text`.
   Khi chuyển từ puml về text: dùng nội dung puml làm nguồn để điền bảng T-SEQ/T-CLS/T-STM rồi xoá file hình khỏi `docs/SWE.3/<Component>/`.

Quy tắc chi tiết cho T-SEQ/T-CLS/T-STM: xem `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` và `dynamic-design/references/text-sequence-format.md`.
