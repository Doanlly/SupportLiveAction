# ADAPTATION REPORT — SWE.1 Dependency Analysis (LiveApp / LD)

Ngày: 2026-12-13. Nguồn chỉnh sửa: bản skill gốc (miền ô tô) (đã xóa sau khi chuyển thể). Thư mục kết quả: `AI-skill-agent/SWE1_Dependency_Analysis/` (45 file; không có `.git`, không có `__pycache__`). Báo cáo này **không ghi tên riêng** của khách hàng/dự án/file gốc; chỉ ghi loại và số lượng đã xóa.

## 1. Giữ nguyên (Kept)
- Quy trình 4 bước `00_input → 01_extract → 02_match → 03_output`, cổng người duyệt (HITL) mỗi bước, ngoại lệ file nhỏ (gộp Bước 0+1), chạy lại một phần.
- Quy tắc lõi: Scenario A phụ thuộc B khi Given(A) cần state/data/service do Then(B) tạo ra; ưu tiên MAIN của UC sở hữu mục tiêu; External state không nguồn → `None`; Data/Service không nguồn → Coverage Gap; nguồn ngoài scope ≠ Gap; phép thử sibling over-link; re-validate mọi giá trị điền sẵn; cấm suy diễn/cấm vòng; Test NFR hai điều kiện (ngưỡng + phạm vi áp dụng).
- Phân loại hoàn thành A/B/C/D và P/P1/P2; checklist V1–V6; báo cáo + file đồ thị tách riêng; quy tắc báo cáo (liệt kê đủ từng cặp, đủ từng P2, không dùng `~`, số liệu đếm bằng công cụ); khối "Giải thích nhanh".
- Công cụ ghi ô Dependency neo theo SC_ID đầy đủ (không theo số dòng), kiểm giá trị, giữ kiểu xuống dòng, chỉ đổi dòng `| Dependency |`.
- Phương pháp đồ thị: chuỗi dài nhất mỗi Feature, tách theo Feature khi lớn, quan hệ xuyên Feature.

## 2. Thay đổi (Changed)
- **Miền và ví dụ:** toàn bộ ví dụ/dữ liệu chuyển sang LiveApp (vòng đời phiên PreCheck → Live → Fallback; Guardian cần `Session state = LIVE` và ASR partial; Resume cần `FALLBACK`; entitlement Pro; NFR 300 ms / 2 s / 5 s). Mã dự án `LD_`, tên file `LD_SWE1_<Function>_SRS.md`, báo cáo/đồ thị `LD_SWE1_Dependency_Report|Graph_<YYYYMMDD>.md` (không còn version trong tên).
- **Corpus nhiều file:** phân biệt corpus (kho Then) với scope; link chéo file dùng ID đầy đủ; bảng *Pending cross-file* cho Function chưa có SRS (F02 SessionSetup, F04 PreCheck, F06 TimelinePlanner); đồ thị cấp UC và cấp Function (file) kèm thứ tự xử lý khuyến nghị; vòng mức file chỉ là thông tin.
- **Ô Dependency có grammar máy đọc được** (SWE.2 `get_dependency_graph.py` và `check_srs.py` W-DEP đọc mọi mã `LD_…` trong ô): `None` | `<SC_ID> (State|Data|Activation|Service) — <Given nguyên văn>` | `<NFR_ID> (NFR-Timing|-Reliability|-Security|-Usability|-Resource|-Maintainability) — …` | `"<atom>" (Data|Service): GAP Q-…`. `T.B.D` **không còn** trong ô sau phân tích (Gap = `GAP Q-…`, theo ràng buộc "T.B.D chỉ cho quyết định sản phẩm").
- **Bước 1:** mở rộng tên Condition (mục 3.1) thành atom; thêm loại **Context-provided** (thực thể EXT-… ở mục 2.1 → `None`, không phải Gap); kiểm When-trigger do dịch vụ khác phát; đánh số atom để Bước 3 copy nguyên văn.
- **Bước 2:** quy tắc mới L1 (state phiên đa nguồn → nguồn là tiền thân trên đường ngắn nhất từ trạng thái khởi tạo), quy tắc MAIN số nhỏ nhất cùng UC, loại scenario "chỉ giữ nguyên state"; ghi quyết định vào `decisions.json`; **V7** (tương thích consumer).
- **Bước 3:** `decisions.json → build-mapping → update_dependency_field → report/graph/QA Log`; lớp L (kiểu cũ chỉ-ID, cảnh báo) và X (chưa xử lý); `compare` đếm P/P1/P2 và dạng thay đổi; kết quả ở `output/` rồi mới đưa về `docs/SWE.1/` sau khi chủ dự án duyệt.
- **Đồ thị:** mermaid → bảng cạnh + adjacency list (Depends-on / Used-by) + cạnh UC/file + tầng + chuỗi + danh sách link cùng UC cần kiểm lại + góc nhìn SWE.2.
- **Công cụ (stdlib, `py -3 -I`):** `dep_scan.py` viết mới (6 lệnh: `extract`, `candidates`, `build-mapping`, `graph`, `compare`, `selftest`, 1.093 dòng); `update_dependency_field.py` viết lại (đa file, `--outdir`, `--corpus`, `--dry-run`, `--partial`, kiểm grammar, từ chối `T.B.D`/ID treo/tự tham chiếu/ID UC). Lệnh shell chạy tay (đếm bằng dòng lệnh) được thay bằng `dep_scan`.
- **Tài liệu mới/viết lại:** `SKILL.md`, `README.md`, `CLAUDE.md` (DIAGRAM_MODE=text, vai trò, lệnh nhanh), `CHANGELOG.md` (reset còn 5 dòng), `TEXT_PLAYBOOK.txt` (13.441 ký tự, 10 mục), QA Log mẫu.

## 3. Đã xóa (Deleted) — loại và số lượng
Không lưu trữ lại. Số liệu đếm bằng script riêng trên bản gốc (không lưu vào thư mục này).

| Loại | Số lượng |
|---|---|
| Ví dụ ID Use Case/Scenario/Feature của miền ô tô | 7 lần xuất hiện ở 3 file |
| Ví dụ tên state/trigger/nguồn phát của miền ô tô | 7 lần xuất hiện ở 5 file |
| Tên/mã dự án và ví dụ tên file có tiền tố mã dự án | 5 lần ở 3 file |
| Placeholder tiền tố mã dự án + version trong tên file (thay bằng `LD_` + ngày) | 12 lần ở 5 file |
| Tên skill tiền nhiệm/công cụ ngoại lai được nhắc tới | 12 lần ở 4 file |
| Thuật ngữ miền ô tô trong ví dụ/giải thích | 47 lần ở 8 file |
| Ví dụ minh họa (đánh dấu "VD") dữ liệu của dự án gốc | 29 lần ở 6 file |
| Khối sơ đồ mermaid | 2 |
| Dòng lệnh shell chạy tay (đếm/sửa bằng dòng lệnh) | 18 dòng |
| Tình huống "case thực tế" của dự án gốc dùng làm ví dụ | 1 |
| Lịch sử CHANGELOG của bản gốc | 5 mục (khoảng 12,6 KB) → reset 5 dòng |
| Lịch sử git của bản gốc | không sao chép (1 thư mục `.git`) |
| Số file gốc bị xóa nguyên file | 0 (11 file gốc đều được viết lại nội dung) |

**Tự kiểm sau khi xóa:** quét toàn bộ thư mục skill bằng danh sách mẫu riêng (mọi tên/mã/ID/tên skill/cụm ví dụ tìm được trong bản gốc, kèm các chuỗi trích dẫn dài) → 0 chỗ còn sót dữ liệu của dự án gốc. Ngoại lệ đã xem xét và chấp nhận: vài tiêu đề mẫu tiếng Việt trung tính (vd "Giải thích nhanh", "NFR không áp dụng") và dòng thông báo `FAILED` của công cụ ghi — là cấu trúc/định dạng, không phải dữ liệu dự án.

## 4. Ngủ đông (Dormant)
- `DIAGRAM_MODE=puml`: chỉ còn một ghi chú văn bản (không khối mã) trong `templates/dependency_graph_template.md` và `SKILL.md`; không có mã sinh/render sơ đồ. Mặc định `text`, bắt buộc.
- `--split feature` / `--split auto` của `dep_scan graph` cho đồ thị lớn (> 30 scenario có link): đã cài đặt nhưng **chưa chạy trên corpus lớn** (mẫu chỉ có 9 link scenario).
- Lớp L (ô kiểu cũ chỉ-ID như ở umbrella): công cụ nhận diện, cảnh báo `W-LEGACY`; không có trong kết quả mẫu cuối (L = 0).
- `--partial` của `update_dependency_field.py` (ghi các scenario hợp lệ khi có lỗi): đã có, không dùng trong mẫu.
- Dependency không dựa trên state (tái sử dụng chức năng, vd bộ so khớp từ cấm): chưa mô hình hóa.

## 5. Khác biệt với skill umbrella `SWE1_Requirements_Analysis`
| Khía cạnh | Umbrella | Skill Dependency |
|---|---|---|
| Phạm vi | Intake, viết SRS, review, truy vết toàn cục | Chỉ ô `Dependency` của scenario đã có; không viết/sửa scenario |
| Định dạng ô | Guideline: ID scenario/NFR đầy đủ hoặc `None` (kiểu chỉ-ID); `check_srs.py` W-DEP chỉ kiểm ID tồn tại | Grammar mở rộng (Type + Given trích + NFR + `GAP Q-…`); **tương thích ngược** (kiểu chỉ-ID vẫn qua `check_srs.py`, `dep_scan` báo L). `dep_scan` kiểm thêm grammar/vòng/ID UC |
| Điền sẵn | Dependency sơ bộ khi viết SRS | Re-validate mọi ô điền sẵn (P1/P2): 7/8 ô của mẫu umbrella bị đổi tập đích |
| Phụ thuộc chéo file | Dùng ID đầy đủ + `--known-ids` | Phân tích có hệ thống toàn corpus, bảng Pending cross-file, đồ thị cấp UC/Function |
| I/O | Đọc/ghi thẳng `docs/SWE.1/…` | Ghi vào `output/` (vùng đệm), chỉ đưa về `docs/SWE.1/` sau duyệt |
| Lệnh `/…` | Có (`.claude/commands`) | Không có slash command; kích hoạt qua `SKILL.md` (đề xuất umbrella thêm `/swe1-dependency` nếu muốn) |
| QA Log | A-nnn, Q-spec/Q-beh/Q-prod | Cùng giao thức; mẫu bắt đầu từ A-003 (A-001/002 là của mẫu umbrella); công cụ chấp nhận thêm `Q-des` |
| Playbook | 23.7K ký tự (nhiều skill) | 13.4K ký tự (một nhiệm vụ) |
| Sample | 1 file (LiveGuardian) | Cùng file + 1 file giả lập (A-003) để có link chéo file |

Chưa sửa/đề nghị sửa gì ở umbrella (chỉ đọc): các điểm cần umbrella quyết định gồm cập nhật guideline §5 (`Dependency`) cho khớp grammar, và có hay không cho `check_srs.py` kiểm grammar.

## 6. Bằng chứng (Evidence) — đã chạy thật, chi tiết `sample/EVIDENCE.md`
- `py -3 -I tools/dep_scan.py selftest` → 21 passed, 0 failed (dữ liệu tổng hợp).
- `dep_scan extract` trên 2 file mẫu: 11 scenario, 4 NFR, 36 atom, không lỗi cấu trúc; trước phân tích A=4, L=4, X=3.
- `build-mapping` (decisions.json → mapping.json) → 11 mục; `update_dependency_field.py --dry-run` rồi `--outdir sample/output` → `OK update 11/11`, 10 dòng Dependency đổi; diff với file nguồn: 0 dòng ngoài `| Dependency |`; 0 `T.B.D`; file nguồn LiveGuardian byte-giống mẫu umbrella (SHA-256 trùng).
- `dep_scan compare` → P = 8, P1 = 1, P2 = 7.
- `dep_scan graph` → N = 11 (A 2, B 8, C 1, D 0, L 0, X 0), 9 link scenario (7 chéo file), 5 link NFR, 1 Gap, 3 cạnh UC, 2 cạnh file; 0 error, 0 warning, 3 info; `--strict` exit 0.
- `check_srs.py` (umbrella) với `--known-ids` (kể cả `--strict`) → 0 lỗi, 0 cảnh báo cho cả hai file output; không có `--known-ids` thì 6 + 1 W-DEP (ID chéo file) như thiết kế.
- `get_dependency_graph.py` (SWE.2, chỉ đọc) → exit 0 trên từng file (table + JSON); trên bản gộp giả lập báo 1 vòng UC (LiveInterruption ↔ GuardianAlert) do suy luận state (ghi nhận A-008); bản mirror trong `dep_scan` khớp đầu ra thật (graph, thứ tự UC, vòng).
- `TEXT_PLAYBOOK.txt`: kiểm bằng script — 10 mục đúng thứ tự, mục lớn nhất 2.4K ký tự, 13.441 ký tự / 15.753 byte, 5 khối `[BLOCK]` cân bằng, không bảng/fence/HTML/tab ngoài khối.

## 7. Khoảng trống đã biết (Known gaps)
- **Dữ liệu giả lập:** `LD_SWE1_LiveSessionLifecycle_SRS.md` chỉ minh họa (A-003); chưa chạy trên SRS thật của các Function khác (chưa tồn tại).
- **Consumer SWE.2** nhận một file mỗi lần: không thấy cạnh chéo file; việc nó dùng link chéo file chưa kiểm chứng được. Thứ tự chéo file lấy từ đồ thị của skill này. Khi gộp file giả lập, heuristic state của SWE.2 sinh vòng UC (A-008) — chỉ cảnh báo; chưa đề xuất sửa SWE.2 (chỉ đọc).
- **Cổng người duyệt (HITL) chưa thực hiện:** lần chạy tự động, các quyết định Bước 2 do agent đề xuất (`decisions.json`), QA Log ở trạng thái `Open`; chưa có xác nhận của chủ dự án.
- **Pending cross-file:** các điều kiện chờ F02/F04/F06 (state `PRECHECK`, checklist, mốc lặp, loại phiên) chưa có nguồn thật; ghi `None`/`GAP` tạm.
- `candidates` chỉ là gợi ý; `selftest` dùng dữ liệu tổng hợp; chưa chạy trên corpus lớn hoặc đồ thị > 30 link; chưa mô hình hóa dependency không dựa trên state.
- `TEXT_PLAYBOOK.txt` chưa được thử với một agent nhỏ; `tools/export_text_bundle.py` (chung) chưa chạy để xác nhận gói.
