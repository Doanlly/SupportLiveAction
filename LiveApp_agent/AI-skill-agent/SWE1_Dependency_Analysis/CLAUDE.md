# SWE.1 Dependency Analysis Agent — LiveApp (Trợ lý Đạo diễn Livestream)

> Đọc ngay khi bắt đầu: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `SKILL.md` (thư mục này).

## Quy tắc cứng
- `DIAGRAM_MODE = text` (mặc định, bắt buộc): đồ thị = bảng cạnh + adjacency list + chuỗi + tầng. Không `.puml/.png/.svg/mermaid/ảnh`.
- **Vai trò:** chạy sau khi Scenario đã có. Chỉ sửa **một ô: `Dependency`**; không đổi Given/When/Then/ID/AC, không thêm scenario. Khuyết điểm của SRS → `Q-spec-nn` trong QA Log + báo umbrella/Functional. Intake, review, truy vết toàn cục thuộc `SWE1_Requirements_Analysis`.
- **Không có tài liệu ngoài.** Thiếu dữ kiện → chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + Q-code (QA Log `docs/SWE.1/QA/LD_SWE1_QA_Log.md`, Function = `Dependency`). `T.B.D` chỉ cho quyết định sản phẩm của chủ dự án; **không còn `T.B.D` trong ô Dependency sau phân tích** (dùng `GAP Q-…`).
- Chat với chủ dự án bằng tiếng Việt, HITL bằng `AskUserQuestion` (phương án khuyến nghị đứng đầu). Chuẩn tắc/ID tiếng Anh.
- Hợp đồng ô Dependency là máy đọc được (SWE.2 `get_dependency_graph.py` và `check_srs.py` dùng nó): `None` | `<SC_ID> (State|Data|Activation|Service) — <Given>` | `<NFR_ID> (NFR-…) — …` | `"<atom>" (Data|Service): GAP Q-…`, nối bằng `; `. Chỉ ID scenario đầy đủ, không ID UC, không ID trong phần trích. Chi tiết `SKILL.md`.
- Python: `py -3 -I <script>` (stdlib; `python` có thể là shim Store). Không mạng, không git, không gửi gì ra ngoài. Xoá `__pycache__` khi xong.
- Không sửa `_COMMON/`, `SWE1_Requirements_Analysis/`, `SWE2_*/` (chỉ đọc/chạy đọc). Ghi vào `output/` (vùng đệm); đưa về `docs/SWE.1/` chỉ sau khi chủ dự án duyệt.

## Files
| File | Vai trò |
|---|---|
| `SKILL.md` | Quy trình 4 bước, grammar, MUST/MUST NOT, V1–V7 |
| `prompts/00..03_*.md` | Chi tiết từng bước |
| `templates/dependency_report_template.md`, `dependency_graph_template.md` | Mẫu Report + Graph văn bản |
| `tools/dep_scan.py` | `extract`, `candidates`, `build-mapping`, `graph`, `compare`, `selftest` |
| `tools/update_dependency_field.py` | Ghi ô Dependency (multi-file, kiểm grammar) |
| `sample/` | Ví dụ chạy thật 2 file + `EVIDENCE.md` + QA Log mẫu |
| `TEXT_PLAYBOOK.txt` | Bản dán Teams/Outlook |

## Lệnh nhanh (từ thư mục này)
```
py -3 -I tools/dep_scan.py selftest
py -3 -I tools/dep_scan.py extract --files <SRS...> --atoms --json output/_work/store.json --ids-out output/_work/known_ids.txt
py -3 -I tools/dep_scan.py build-mapping --files <SRS...> --decisions output/_work/decisions.json --out output/_work/mapping.json
py -3 -I tools/update_dependency_field.py --files <scope...> --mapping output/_work/mapping.json --outdir output --corpus <khác>
py -3 -I tools/dep_scan.py graph --files <SRS output...> --swe2-view
```
