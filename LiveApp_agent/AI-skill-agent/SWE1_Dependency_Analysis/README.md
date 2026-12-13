# SWE.1 Dependency Analysis — LiveApp (`LD`)

Skill phân tích quan hệ phụ thuộc của các Scenario trong các file SWE.1 SRS của app **Trợ lý Đạo diễn Livestream**, điền ô `Dependency` của mọi scenario, và xuất báo cáo + đồ thị **dạng văn bản** (bảng + adjacency list; không ảnh).

```
Scenario A depends on Scenario B   IF   Given(A) cần một state/data/service do Then(B) tạo ra
Scenario A depends on NFR N        IF   ngưỡng trong AC(A) khớp N VÀ Given/When(A) đúng phạm vi áp dụng của N
```

## Dùng khi
- Các file `docs/SWE.1/LD_SWE1_<Function>_SRS.md` đã có scenario (do `/swe1-write-srs` hoặc skill Functional viết) và ô `Dependency` còn `T.B.D` hoặc cần kiểm lại.
- Cần dependency **chéo file** (vd Guardian cần `Session state = LIVE` do màn Bắt đầu Live tạo; Resume Live cần `FALLBACK` do Guardian đặt), Coverage Gap, hoặc thứ tự xử lý UC/Function cho SWE.2.

Skill không viết/sửa Scenario, không review, không phủ truy vết toàn cục (việc của umbrella `SWE1_Requirements_Analysis`) — chỉ sửa ô `Dependency`.

## Quy trình (4 bước, mỗi bước có cổng người duyệt)
`prompts/00_input.md` corpus + scope → `01_extract.md` tách Given thành atom + phân loại → `02_match.md` match Given↔Then, Scenario↔NFR, validate V1–V7 → `03_output.md` ghi Dependency, Report, Graph, QA Log. Chi tiết: `SKILL.md`.

## Công cụ (stdlib, Windows: `py -3 -I`)
| Tool | Việc |
|---|---|
| `tools/dep_scan.py` | `extract` · `candidates` · `build-mapping` · `graph` · `compare` · `selftest` |
| `tools/update_dependency_field.py` | ghi ô Dependency theo SC_ID (nhiều file, kiểm grammar, chỉ đổi dòng Dependency) |

## Cấu trúc
```
SKILL.md  CLAUDE.md  README.md  ADAPTATION_REPORT.md  TEXT_PLAYBOOK.txt
prompts/    00_input.md  01_extract.md  02_match.md  03_output.md
templates/  dependency_report_template.md  dependency_graph_template.md
tools/      dep_scan.py  update_dependency_field.py
sample/     input/ (2 file SRS) · output/ (kết quả + Report + Graph + QA Log) · EVIDENCE.md
```

## Ví dụ chạy thật
`sample/` chạy trên mẫu của umbrella (`LD_SWE1_LiveGuardian_SRS.md`) cộng một file giả lập `LD_SWE1_LiveSessionLifecycle_SRS.md` (ghi rõ là ASSUMPTION A-003). Lệnh và kết quả thật: `sample/EVIDENCE.md`.

## Bàn giao
`TEXT_PLAYBOOK.txt` là bản văn bản thuần để dán vào MS Teams/Outlook cho agent không có thư mục này. Skill không dùng mạng, không commit/push, không gửi đi đâu.
