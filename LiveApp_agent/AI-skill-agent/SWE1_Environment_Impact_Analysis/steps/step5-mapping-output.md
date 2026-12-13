---
step: 5
name: mapping-output
description: Ghi Impact Record đã xác nhận (STEP 1-4) vào Section 5 của BẢN SAO SRS trong output/, gộp bảng cùng Resource + Impact Type, rồi kiểm bằng write_impact_table.py check và check_srs.py
---

# STEP 5 — Mapping Output

## Input của bước này

- Output STEP 2 đã xác nhận (`Environment Group`, `Resource`), STEP 3 (`Impact Type`, `Impact Description`, `Severity` tạm), STEP 4 (`Risk`).
- Scenario ID của scenario đang xử lý (dùng làm `Requirement ID`).
- File SRS gốc (chỉ đọc; mặc định `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md`) và file output tương ứng trong `output/` (nơi thực sự ghi).

`Behavior`/`Action`/`Data` (STEP 1) chỉ dùng nội bộ để suy luận — bảng đích không có cột cho chúng.

## Nhiệm vụ

Ghi **Impact Record** (Requirement ID + Resource + Impact Type + Impact Description + Severity + Risk) vào đúng subsection `5.x` trong **file output**, theo `Environment Group` của entry. File SRS gốc **luôn giữ nguyên**; chỉ Section 5 (và mục lục) của bản sao được phép thay đổi.

**Nguyên tắc gộp bảng:** trong cùng 1 subsection, nếu đã có bảng **cùng Resource và cùng Impact Type** → không tạo bảng mới mà nối Requirement ID + viết lại Impact Description/Risk của bảng đó (5c.5). Resource khác hoặc Impact Type khác → luôn bảng riêng (ví dụ `Room / SQLite database (Usage)` và `Room / SQLite database (Constraint)` là hai bảng). Một scenario được phép xuất hiện ở nhiều bảng khác Resource.

**Công cụ ghi file — `tools/write_impact_table.py`** (chạy `py -3 -I tools/write_impact_table.py ...`; xem docstring): mọi thao tác ghi/sửa Section 5 dùng script này, **không** dùng `Read` nạp cả file rồi `Edit`/`Write` đè. Script tự tìm vị trí bằng regex, kiểm khung bảng (đúng 6 dòng, đúng tên cột, Impact Type, Severity, định dạng Requirement ID và Risk), giữ nguyên kiểu xuống dòng LF/CRLF và BOM của file. Sáu chế độ: `scenarios` (tóm tắt scenario, chỉ đọc), `reset-section`, `append-table`, `patch-field`, `set-no-impact`, `check`.

### 5a. Xác định file output

File output = `output/<tên file SRS>` (cùng tên, khác thư mục).

- Chưa tồn tại → `Copy-Item "<SRS gốc>" "output\<tên file>"` (không cần model đọc nội dung).
- Đã tồn tại (đã xử lý entry trước đó trong lượt) → không `Read` lại cả file; dùng `append-table` hoặc `patch-field`.
- SRS gốc đã có **bản nháp Section 5** (ví dụ do `/swe1-write-srs` viết sơ bộ) → hỏi chủ dự án MỘT lần "thay bản nháp bằng kết quả phân tích này?" (khuyến nghị: Đồng ý); nếu đồng ý, chạy một lần ở đầu lượt: `--mode reset-section --section all --file output\... --yes`. Không dùng `reset-section` trên file gốc.
- **Không bao giờ** ghi vào file trong `docs/SWE.1/` hay `sample/input/`.

Placeholder của subsection (chữ "Pending environment impact analysis." hoặc bản nháp cũ) do `append-table` tự thay khi ghi bảng ĐẦU TIÊN vào subsection (phát hiện chưa có heading `### 5.x.n`), và tự append sau bảng cuối khi đã có bảng.

**Ngôn ngữ:** Impact Description, Risk, câu "No impact identified..." viết **tiếng Anh**; `Note:` và `⚠️ Not yet confirmed (Qn)` viết tiếng Việt (quy ước tài liệu SWE.1). Chat với chủ dự án: tiếng Việt.

### 5b. Chọn subsection và cột Resource

| Environment Group | Subsection | Tên cột chứa Resource |
|---|---|---|
| Hardware | `## 5.1 Hardware Impact` | `HW Element` |
| Operating System | `## 5.2 Operating System Impact` | `Resource Type` |
| Communication | `## 5.3 Communication Impact` | `Resource Type` |
| Memory / Storage | `## 5.4 Memory / Storage Impact` | `Resource Type` |

`--section` chỉ cần SỐ (`5.1`); tool tự tìm `## 5.1 ...`. Không tìm thấy → tool báo `Subsection heading not found`, không tự tạo heading.

### 5c. Định dạng và nội dung bảng

**1. Khung bảng** (nội dung `--content-file`, KHÔNG kèm heading `### 5.x.n` vì tool sinh từ `--resource`/`--impact-type`):

```
| Field | Value |
| --- | --- |
| Requirement ID | <scenario IDs, xem mục 2> |
| <HW Element hoặc Resource Type> | <Resource, STEP 2b — trùng với --resource> |
| Impact Type | <Usage hoặc Constraint> |
| Impact Description | <đoạn tổng hợp bắt đầu bằng "The SW shall use ", xem mục 2> |
| Severity | <Low, Medium hoặc High — chốt theo STEP 3c> |
| Risk | <xem mục 3> |
```

Đúng 6 dòng, không thêm/bớt/đổi thứ tự. Sau bảng được phép thêm (cách một dòng trống, theo thứ tự): dòng `⚠️ Not yet confirmed (Qn): ...` (kèm `ASSUMPTION A-nnn`) → dòng `Note: ...` → dòng `Business Rule: ...`. Dòng khác bị tool từ chối.

**2. `Requirement ID`** — liệt kê **scenario ID đầy đủ** (đúng khớp với SRS; để SWE.2 truy vết scenario → tài nguyên): ID cách nhau bằng `,<br>` (ID cuối không có dấu phẩy); hai **Feature khác nhau** trong cùng bảng ngăn bằng `,<hr>` (đường kẻ thật, không gõ chữ "---"); nhiều UC cùng một Feature dùng `,<br>`, không `<hr>`. Không dùng UC ID, không dùng `(except ...)`.

`Impact Description` không gắn ID: **một đoạn tổng hợp duy nhất** mô tả đủ các *loại* hành vi của mọi scenario trong bảng (không map lại từng ID).

**3. `Risk`** — không gắn ID, đúng 1 trong 2 cách:

- Không có rủi ro thật trong toàn bộ bảng → `None identified. <lý do>`.
- Có ≥1 rủi ro thật → chỉ viết các rủi ro thật theo dạng `[risk content] - [reason]` (hậu quả trước, lý do sau); nhắc hành vi gây rủi ro ngay trong câu; nhiều rủi ro khác nhau → mỗi rủi ro một câu, ngăn bằng `<br>`; không thêm câu giải thích cho phần không rủi ro.

**4. Ví dụ hoàn chỉnh** (bảng gộp 2 Feature; trích mẫu LiveGuardian):

```
### 5.4.2 Room / SQLite database (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_GuardianAlert_UC_001_SC_MAIN_001,<br>LD_GuardianAlert_UC_001_SC_MAIN_002,<hr>LD_MandatoryPhrase_UC_001_SC_MAIN_001 |
| Resource Type | Room / SQLite database |
| Impact Type | Usage |
| Impact Description | The SW shall use the Room / SQLite database to record one violation event for each alert that is raised and one mandatory-phrase event for each reminder that is shown. |
| Severity | Low |
| Risk | None identified. Each scenario records a single small event row, and the 10-second suppression of the same term bounds repeated writes for that term. |
```

**5. Nối vào bảng đã có** (tìm thấy bảng cùng Resource + cùng Impact Type): `Grep -A 10 "^### 5\.4\.\d+ RAM"` lấy đúng bảng đó; dựng giá trị MỚI: `Requirement ID` thêm ID theo mục 2; `Impact Description` **viết lại toàn bộ** thành một đoạn mới bao quát cả cũ và mới; `Risk` cập nhật theo mục 3. Với mỗi field đổi, ghi giá trị một dòng vào file tạm rồi:

```
py -3 -I tools/write_impact_table.py --mode patch-field --section 5.4 --resource "RAM" --impact-type Usage --field "Requirement ID" --file "output/<file>" --content-file "<tmp>"
```
(mỗi field một lệnh). Bảng Constraint nhận thêm scenario `Priority = Critical` hoặc trích C-1..C-4/BR-004 → `patch-field --field Severity` lên `High` (STEP 3c).

### 5c'. Cách gọi tool để thêm bảng mới

Trước khi ghi, xác định bảng đã tồn tại chưa bằng `Grep` heading `^### 5\.<n>\.\d+ <Resource> \(<Impact Type>\)` trên file output (không `Read` cả file).

- Chưa có → ghi nội dung khung 5c.1 (+ dòng `⚠️`/`Note` nếu cần) vào file tạm rồi:
  ```
  py -3 -I tools/write_impact_table.py --mode append-table --section 5.<n> --resource "<Resource>" --impact-type <Usage|Constraint> --file "output/<file>" --content-file "<tmp>"
  ```
- Đã có → mục 5c.5.

### 5d. Trùng lặp

Tool tự từ chối `append-table` khi đã có bảng cùng Resource + Impact Type (báo dùng `patch-field`), và `check` báo lỗi khi một scenario xuất hiện hai lần trong cùng một bảng. Trước `patch-field Requirement ID`, `Grep` ID mới trên subsection đích để chắc chưa có. Phát hiện cùng một scenario × Resource × Impact Type nằm ở hai bảng khác nhau (do sửa tay) → dừng, báo chủ dự án chọn giữ bảng nào; không tự ghi đè.

### 5e. Subsection không có entry nào (làm một lần, sau khi xử lý xong mọi entry)

```
py -3 -I tools/write_impact_table.py --mode set-no-impact --section 5.<n> --file "output/<file>" --content-file "<tmp>"
```
Nội dung tmp: 1–2 câu tiếng Anh bắt đầu bằng `No impact identified.` rồi lý do cụ thể bám phân tích STEP 2 (không câu chung chung); tool từ chối nếu thiếu lý do hoặc subsection đã có bảng. Ví dụ:
```
No impact identified. LiveGuardian runs fully on the device and requires no network, because Live Mode needs no connection (SRS source section 6).
```

### 5f. Phủ scenario và kiểm toàn file

Sau khi ghi xong mọi entry:

```
py -3 -I tools/write_impact_table.py --mode check --file "output/<file>" --against "<SRS gốc>" [--exempt <SC_ID>,<SC_ID>]
```
`check` xác nhận: mọi subsection 5.1–5.4 có bảng hoặc câu `No impact identified.`; khung 6 dòng và tên cột đúng từng bảng; Requirement ID tồn tại trong SRS; **Severity khớp quy tắc 3c**; **mọi scenario của SRS được trích ít nhất một lần hoặc được khai báo `--exempt`** (scenario no-op/UI-only/chỉ-phủ-định phải khai báo rõ, kèm lý do trong QA Log); và phần ngoài Section 5 + mục lục giống hệt file gốc.

### 5g. Mục lục, tương thích SWE.1, bàn giao

1. `py -3 -I ../SWE1_Requirements_Analysis/tools/update_toc.py "output/<file>"` (đưa các heading `### 5.x.n` mới vào mục lục).
2. `py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py "output/<file>"` → 0 lỗi (E-SEC5 bảo đảm Requirement ID, Impact Type, Impact Description, Severity, Risk có đủ).
3. Ghi QA Log (`/qa-log`): mỗi `⚠️ Not yet confirmed (Qn)` có `A-nnn`; danh sách scenario `--exempt`/loại trừ 2c–2g kèm lý do.
4. Báo chủ dự án bằng tiếng Việt: số bảng theo subsection, số scenario được phủ/miễn, các A-nnn mới. Sao chép `output/<file>` đè lên SRS trong `docs/SWE.1/` là quyết định của chủ dự án (agent chỉ đề xuất lệnh `Copy-Item`, không tự đè).

## Output của bước này

Sau khi tool in `OK ...`, trình bày lại cho chủ dự án: đã ghi bảng mới hay nối vào bảng nào, ở subsection nào, file output nào — kèm nội dung bảng (lấy bằng `Grep -A 10`, không `Read` cả file) và xác nhận file SRS gốc không bị thay đổi.

## Self-check

13. Entry thuộc Environment Group nào, subsection đích hợp lệ (tool tự xác nhận)?
14. Đã `Grep` heading để biết có bảng cùng Resource + Impact Type chưa; nếu có, đã `patch-field` đúng field (Requirement ID, Impact Description, Risk, và Severity nếu thêm scenario Critical/BR-004) thay vì `append-table` bảng trùng?
15. Requirement ID liệt kê scenario ID đầy đủ, đúng `,<br>` / `,<hr>` (không UC ID, không chữ "---")?
16. File SRS gốc có được giữ nguyên (không ghi đè, không chạy tool có `--file` trỏ vào nó)?
17. Có `Read` cả file output ở bước nào không cần thiết (thay bằng `Grep` hoặc `--mode scenarios`/`check`)?
18. Mọi nội dung vừa ghi (Impact Description, Risk, câu no-impact) bằng tiếng Anh; `Note:`/`⚠️` bằng tiếng Việt?
19. Resource ghi vào cột đích đã đối chiếu `input/operating-environment-fields-reference.md` ở STEP 2b (Resource mới → đã nêu cho chủ dự án)?
20. Nội dung `--content-file` đúng 6 dòng, đúng thứ tự, đúng tên cột của subsection (5.1 `HW Element`; 5.2–5.4 `Resource Type`)?
21. Bảng gộp nhiều Feature đã dùng `,<hr>` giữa Feature và `,<br>` trong cùng Feature?
22. `--mode check --against` báo PASS và `check_srs.py` báo 0 lỗi; mục lục đã cập nhật?

Nếu không xác định được subsection đích hoặc tool báo `ERROR` → đọc thông báo, sửa tham số/nội dung rồi gọi lại; không chuyển sang `Read`/`Edit` thủ công để né lỗi.
