---
name: swe1-dependency
description: >
  Dùng skill này khi các file SWE.1 SRS của app LD (Trợ lý Đạo diễn Livestream) đã có Scenario
  (Given/When/Then) và cần phân tích quan hệ phụ thuộc: Scenario ↔ Scenario (trong file và chéo file) và
  Scenario ↔ NFR (mục 4), để điền field "Dependency" của mọi scenario, phát hiện Coverage Gap, và xuất
  báo cáo + đồ thị dạng văn bản (bảng + adjacency list). Kết quả là đầu vào để SWE.2 sắp thứ tự xử lý.
  Trigger: "phân tích dependency", "resolve dependency", "điền field Dependency", "scan scenario dependency",
  "tìm scenario phụ thuộc", "dependency chéo file", "scenario phụ thuộc NFR", "thứ tự xử lý UC".
---

# Skill: SWE.1 Dependency Analysis (LiveApp / `LD`)

> Đọc trước: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `CLAUDE.md` (thư mục này).
> Skill này chạy **sau** khi Scenario đã tồn tại (do `/swe1-write-srs` hoặc skill Functional viết). Nó **không tạo/sửa Scenario**, không review, không phủ truy vết toàn cục (việc của umbrella `SWE1_Requirements_Analysis`); nó chỉ sửa **đúng một ô: `Dependency`**.

## Mục đích
Xác định phụ thuộc của MỌI scenario trong một **corpus** gồm nhiều file `LD_SWE1_<Function>_SRS.md`:
1. **Scenario ↔ Scenario**: Given của A cần một trạng thái/dữ liệu/dịch vụ do Then (Output State) của B tạo ra — cùng file hoặc **khác file** (dùng ID đầy đủ).
2. **Scenario ↔ NFR** (mục 4): ngưỡng trong Acceptance Criteria của A nằm đúng phạm vi áp dụng của một NFR.

Kết quả: điền `Dependency` (máy đọc được), báo cáo (số liệu, danh sách cặp, Coverage Gap, validation) và đồ thị văn bản (bảng cạnh + adjacency list + chuỗi + tầng xử lý), kèm thứ tự xử lý UC/Function khuyến nghị cho SWE.2.

Ví dụ LiveApp: Guardian cần `Session state = LIVE` và "ASR đang gửi partial" do màn **Bắt đầu Live** (PreCheck → Live) tạo ra; **Resume Live** cần `FALLBACK` do Guardian tạo ra; tính năng Pro cần "entitlement = Pro" do BillingEntitlement tạo ra.

## Input

| Nguồn | Vai trò |
|---|---|
| Các file `../../docs/SWE.1/LD_SWE1_*_SRS.md` (≥1 file; scenario table + 2.1 Entity + 3.1 Condition + mục 4 NFR) | Corpus: kho Then/Output State; scope là tập con được cập nhật |
| `docs/SWE.1/_work/function_registry.md` (nếu có) | Biết Function nào chưa có file → bảng "Pending cross-file" |
| `templates/dependency_report_template.md`, `templates/dependency_graph_template.md` | Mẫu báo cáo + đồ thị văn bản |
| `tools/dep_scan.py` | extract / candidates / build-mapping / graph / compare / selftest (stdlib) |
| `tools/update_dependency_field.py` | Ghi ô Dependency (neo theo SC_ID, kiểm grammar, nhiều file) |

Chạy Python: `py -3 -I <script>` (lệnh `python` có thể là shim Microsoft Store). Không mạng, không git.

## Core concept

```
Scenario A depends on Scenario B
IF  Given(A) requires a state/data/service that is produced by Then(B)  (Output State của B ≠ Input State của B cho khóa đó)

Scenario A depends on NFR N
IF  (1) ngưỡng đo được trong AC(A) khớp ngưỡng của N   VÀ   (2) Given/When của A đúng là tình huống (trigger) mà Description của N mô tả
```

## Quy trình bắt buộc — 4 bước, mỗi bước có cổng người duyệt

```
[BƯỚC 0] Corpus + scope: dep_scan extract → parse, kiểm cấu trúc, bảng scenario      → HITL ✅
[BƯỚC 1] Tách Given thành atom (mở rộng Condition 3.1) + phân loại                   → HITL ✅
[BƯỚC 2] Match Given↔Then, Scenario↔NFR, validate V1–V7 (candidates là công cụ phụ)   → HITL ✅
[BƯỚC 3] decisions.json → build-mapping → update_dependency_field → report + graph    → HITL ✅
OUTPUT (output/): bản sao SRS (cùng tên file) · LD_SWE1_Dependency_Report_<YYYYMMDD>.md · LD_SWE1_Dependency_Graph_<YYYYMMDD>.md
```

- HITL = hỏi chủ dự án bằng `AskUserQuestion`, **phương án khuyến nghị đứng đầu**; không tự sang bước sau khi chưa có xác nhận. Chat tiếng Việt.
- **Ngoại lệ file nhỏ (≤ 5 scenario trong scope):** gộp hiển thị Bước 0 + 1 trong một lần xác nhận. Bước 2 và 3 vẫn tách (nơi phát sinh quyết định ghi file).
- **Chạy lại một phần** (SRS có thêm/sửa scenario, hoặc vừa có file Function mới): đọc report cũ (bảng *Pending cross-file*, *Lưu ý riêng*, *Coverage Gap*) → chỉ chạy Bước 1–2 cho Feature/UC bị ảnh hưởng và cho các điều kiện đang chờ file mới → đối chiếu với link cũ (nguồn bị đổi/xoá → kiểm lại các scenario trỏ tới) → Bước 3 chỉ cập nhật scenario bị ảnh hưởng, cập nhật report cũ (không tạo report mới đè lên, trừ khi chủ dự án muốn).
- Không bao giờ dừng để xin tài liệu không có. Thiếu dữ kiện/quyết định thiết kế → chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + Q-code vào QA Log (`docs/SWE.1/QA/LD_SWE1_QA_Log.md`, cột Function = `Dependency`). `T.B.D` chỉ trong QA Log cho quyết định sản phẩm của chủ dự án (SRS nguồn Phụ lục D).

## Dependency Types (nhãn `(Type)` trong field — token cố định, máy kiểm)

| Type | Ý nghĩa | Ví dụ LiveApp |
|---|---|---|
| `State` | A cần trạng thái do B tạo | Then(B) `Session state = LIVE` → Given(A) "The session is in LIVE state" |
| `Data` | A cần dữ liệu cụ thể do B sinh | Then(B) "the draft script is saved" → Given(A) "a saved script exists" |
| `Activation` | A cần tính năng/engine đã được B kích hoạt | Then(B) `Guardian state = Listening` → Given(A) "Guardian is listening" |
| `Service` | A cần dịch vụ/giao diện/nguồn sự kiện đang chạy | Then(B) "start the ASR engine" → Given(A) "ASR is running and delivering partial/final text" |
| `NFR-Timing` | AC(A) bị chi phối bởi NFR mục 4.1 (Performance) | AC(A) "within 300 ms (p95) after the partial result" → `LD_NFR_PERFORMANCE_001` |
| `NFR-Reliability` / `-Security` / `-Usability` / `-Resource` / `-Maintainability` | NFR mục 4.2 / 4.3 / 4.4 / 4.5 / 4.6 | "ASR restarts within 2 s" → `LD_NFR_RELIABILITY_001` |

## Định dạng field `Dependency` (hợp đồng máy đọc — SWE.2 và `check_srs.py` phụ thuộc vào nó)

```
None
<SC_ID> (<Type>) — <atom Given nguyên văn, nhiều atom cùng dịch nối " AND ">; <NFR_ID> (NFR-Timing) — <ngưỡng + phạm vi>; "<atom>" (Data|Service): GAP Q-spec-nn
```
- Các item nối bằng `; `; dấu gạch dài `—` (U+2014) sau Type; thứ tự: link scenario (sort theo ID) → NFR → GAP.
- **Mỗi mã `LD_…` xuất hiện trong ô được các công cụ coi là một dependency.** Vì vậy phần trích Given **không được chứa ID**; không dùng `;`, `"` (đổi `;`→`,`, `"`→`'`), `|`, xuống dòng. Chỉ dẫn **scenario ID đầy đủ** (`..._SC_<TYPE>_nnn`) hoặc NFR ID — không dẫn ID của UC.
- Sau phân tích **không còn `T.B.D`** trong ô Dependency (T.B.D còn lại = chưa phân tích). Gap = `GAP Q-xxx-nn`, Q-code có trong QA Log.
- Hợp đồng với consumer (đã kiểm bằng chạy thật, xem `sample/EVIDENCE.md`): `get_dependency_graph.py` của SWE.2 gom mọi ID scenario trong ô về UC cha, bỏ ID cùng UC và ID NFR, **chỉ thấy cạnh trong cùng một file**, và tự thêm cạnh suy luận từ `Input State`/`Output State` của scenario MAIN (khóa **và** giá trị trùng). `check_srs.py` W-DEP kiểm mọi ID trong ô: chạy với `--known-ids output/_work/known_ids.txt` để ID chéo file hợp lệ.
- Công cụ bảo vệ hợp đồng: `build-mapping` copy atom nguyên văn (không gõ lại); `update_dependency_field.py` từ chối giá trị sai grammar.

## MUST / MUST NOT

MUST:
- Phân tích **mọi** Given của **mọi** scenario trong scope; mở rộng tên Condition ở mục 3.1 thành atom trước khi phân loại.
- Quét **toàn corpus** (mọi file) để tìm nguồn; nguồn ngoài scope vẫn là link bình thường.
- Mỗi atom cần-match phải có kết cục: link (kèm trích Given + Then), Coverage Gap, hoặc `None` có lý do (External state / Context-provided / mutable).
- Re-validate **mọi** giá trị pre-filled, kể cả `None` điền tay (có thể che một dependency chéo file).
- Chạy kiểm bằng công cụ và ghi số liệu từ công cụ, không đếm bằng trí nhớ.

MUST NOT:
- Không suy diễn dependency khi Given không nói rõ; không link vì "cùng Feature/UC".
- Không tạo vòng (A→B→…→A) ở mức scenario hoặc UC; gặp vòng → dừng hỏi (kèm khuyến nghị hướng).
- **Sibling over-link:** không giữ link chỉ vì SC_ID "nghe hợp lý" (vd `…_ALTERNATE_002` trỏ `…_MAIN_001` cùng UC trong khi Given của nó — "hộp thoại override đang hiện" — do `…_ALTERNATE_001` tạo, MAIN_001 chỉ cùng tiền điều kiện chung). Xem `prompts/02_match.md`.
- **NFR over-link:** không gán NFR chỉ vì trùng con số (cold start ≤ 3 s và tải model ASR ≤ 5 s cùng nguồn NFR-PERF-003 nhưng khác phạm vi áp dụng).
- Không coi scenario chỉ **giữ nguyên** một state (Input = Output cho khóa đó) là nguồn tạo ra state đó.
- Không sửa Given/When/Then/ID/AC, không thêm scenario; khuyết điểm của SRS → QA Log `Q-spec-nn` + báo umbrella/Functional.
- Không gửi gì ra ngoài, không dùng mạng/git.

## Validation Checklist V1–V7 (chạy ở Bước 2, số liệu lấy từ `dep_scan graph`)
V1 Given có nguồn · V2 không vòng · V3 không over-link · V4 truy vết được (ID tồn tại, đúng grammar) · V5 Coverage Gap đầy đủ · V6 đã đối chiếu NFR mục 4 · **V7 tương thích consumer** (check_srs `--known-ids` 0 lỗi/0 W-DEP; không còn `T.B.D`; chỉ các dòng `| Dependency |` đổi; SWE.2 `get_dependency_graph.py` chạy được). Chi tiết + định dạng verdict: `prompts/02_match.md`.

## DIAGRAM_MODE
`text` (mặc định, bắt buộc): đồ thị = bảng cạnh + adjacency list + chuỗi + tầng (xem `templates/dependency_graph_template.md`). Không `.puml/.png/.svg/mermaid`, không ảnh.

## Đọc thêm
`prompts/00_input.md` (Bước 0) · `01_extract.md` (Bước 1) · `02_match.md` (Bước 2) · `03_output.md` (Bước 3) · `sample/` (ví dụ chạy thật 2 file + EVIDENCE) · `TEXT_PLAYBOOK.txt` (bản dán Teams/Outlook).
