# Bước 4: Mapping vào SRS Template và Export (LiveApp)

## Nhiệm vụ
Mapping toàn bộ UseCase + Scenario đã confirm vào `templates/srs_template.md`: điền Section 3 (Functional Requirements); Section 2 (System Context) qua `.claude/skills/system-context/SKILL.md`; Section 1 ở Feature cuối; Section 6 (bản tạm). Section 4 và 5 giữ heading + dòng "Chưa phân tích" cho các skill anh em (NFR / Environment Impact).

## Quy tắc mapping (QUAN TRỌNG)
- Điền nội dung thật vào **Section 3**; giữ nguyên cấu trúc/format/style của template.
- **Section 2:** điền ở Bước 4 của Feature đầu (bảng thực thể + giao diện + In/Out of Scope + T-STM), bổ sung khi Feature sau thêm thực thể/giao diện mới. Mọi dòng In/Out of Scope cite mã nguồn.
- **Section 1:** giữ placeholder đến Feature cuối của Function → điền ở Full Document Check (bước 7).
- **Section 4, 5:** KHÔNG viết ở skill này; để nguyên dòng "Chưa phân tích — chờ skill ...". Nếu skill anh em đã ghi nội dung → không đụng.
- **Section 6:** bảng `| Source ID | Covered by |` cho các ID của Function (tạm; umbrella tổng hợp toàn cục). ID Deferred (P2/P3)/Out of scope/Prohibition ghi lý do.
- KHÔNG thêm/bớt Section ngoài phạm vi trên; KHÔNG đổi cover page/TOC/Record of change ngoài các rule "Cover page" bên dưới và bước chạy `generate_toc.py`.

### Ngôn ngữ output (quy ước LiveApp — khác bản gốc 100% English)
- Câu chuẩn tắc (Description của UC, Given/When/Then, Acceptance Criteria, tên Condition ở 3.1, tên UC, tiêu đề Scenario) = **tiếng Anh**.
- Chuỗi UI, từ cấm, câu bắt buộc = **nguyên văn tiếng Việt** từ SRS nguồn, trong dấu nháy kép. Diễn giải (Section 1, 2, mô tả Feature, ghi chú `⚠️`, Business Rule, lý do `None.`, cột trích Source reference) = tiếng Việt. Không trộn Việt–Anh trong cùng 1 mệnh đề Given/When/Then.
- Giải thích tiếng Việt sau mỗi Scenario (`scenario_format_rules.md` mục 6) chỉ ở **chat**, không chép vào file.
- Trước khi ghi: tự rà không còn câu chuẩn tắc viết bằng tiếng Việt và không có chuỗi UI bị dịch sang tiếng Anh.

### Không lộ thuật ngữ nội bộ của skill (bắt buộc)
File SRS KHÔNG chứa tên quy trình/rule nội bộ (CV5, CV6, Pattern 3, Scenario Necessity Test, Merge Candidates...), kể cả trong ngoặc. (Chặt hơn guideline umbrella; khi trình bày với chủ dự án, nói ngôn ngữ nghiệp vụ trước, tên rule trong ngoặc.)

### Cover page — Header, Record of change, bảng Version/Effective date (khi TẠO file mới)
- Header: giữ `# LD`, dòng 2 thành `Software Requirement Specification — <Function>` (tên Function lấy từ tên file, giữa `SWE1_` và `_SRS.md`), `**Project Code: LD**`.
- Record of change: đúng 1 row — No `1`; Date = ngày chạy ISO `YYYY-MM-DD`; Version `0.1`; Change Description `Initial draft (Sections 1-3) from the source spec v1.0`; Reason `First created`; Creator để trống/tên chủ dự án nếu có; Reviewer `-`; Approver `-`.
- Bảng cover `Version | x.y`: `0.1` khi tạo; về sau = Version của row mới nhất (đồng bộ mỗi lần bump — `05_resolve.md`). `Effective date` để trống đến khi Feature CUỐI xong → điền ngày ISO; mỗi lần bump sau đó cập nhật.

## Cấu trúc Section 3 sau khi điền
```
3 Functional Requirements
  3.1 Condition definition   ← chuẩn hóa Given lặp lại; thêm row khi điều kiện dùng chung ≥2 scenario
  3.2 <Feature>              ← Feature đầu = 3.2; Description 1-2 câu (tiếng Việt) về User Goal chung, KHÔNG liệt kê lại từng ID gốc
      3.2.1 <Feature> – <Action> <Object>
            ID: LD_<Feature>_UC_001<br>
            Description: The SW shall ...
            #### 3.2.1.1 Main Scenario        → ##### 3.2.1.1.1 <Title> + bảng (thêm .2, .3 CHỈ khi peer Main thật sự)
            #### 3.2.1.2 Alternate Scenario   (heading LUÔN có — bảng nếu áp dụng, lý do nếu không)
            #### 3.2.1.3 Edge Scenario        (heading LUÔN có)
            #### 3.2.1.4 Exception Scenario   (heading LUÔN có)
      3.2.2 <UC tiếp theo>
  3.3 <Feature tiếp theo>
```

## Khi KHÔNG có Alternate/Edge/Exception (bắt buộc)
Heading 3.N.M.2/3/4 LUÔN xuất hiện. Không có → KHÔNG tạo bảng; ghi 1 dòng `None. <lý do cụ thể>` (tiếng Việt, dựa trên căn cứ ở Bước 2). KHÔNG chỉ "None." — checker `W-CATEGORY` cảnh báo. Với **Exception**: lý do phải cho thấy đã chạy SW → State → External → HW.
Đúng: `#### 3.3.1.3 Edge Scenario` / `None. Ngưỡng 80% âm tiết và chu kỳ 15 phút (FR-LIVE-007) đã nằm trong AC của SC_MAIN_001; nguồn không nêu biên khác.`  Sai: chỉ `None.`

## Scenario Table format
Đúng bảng 3 cột đã tạo ở Bước 3 (`scenario_format_rules.md`). Không lặp lại field list ở đây.

## Ghi chú Open Q&A / Assumption dưới mỗi Scenario Table
Scenario có field phụ thuộc 1 mục QA Log chưa `✅ Answered` (đang `Open` assumption, hoặc `⏭ T.B.D` Q-prod) → ngay dưới bảng thêm **1 dòng cho mỗi mục** (dòng nào không phải cuối kết thúc bằng `<br>`):
```
⚠️ Not yet confirmed (Q1): <Field>: <tóm tắt 1 dòng>. ASSUMPTION A-001 (Q-beh-01).
```
(Bản gốc có thêm nhãn `🔶 Assumption`; LiveApp gộp vào 1 dạng `⚠️ Not yet confirmed` để khớp umbrella — assumption đã điền nội dung thật và ghi rõ `ASSUMPTION A-nnn`.)
- `Qn` = số thứ tự câu hỏi mở trong file SRS (liên tục, không tái dùng); QA Log ghi cột Where `SRS Qn` để đối chiếu.
- **QA Log luôn đi trước:** KHÔNG viết `Not yet confirmed (Qn)` khi mục A-nnn/Q-xxx chưa có trong `docs/SWE.1/QA/LD_SWE1_QA_Log.md`. Câu hỏi/giả định mới phát sinh khi soạn Scenario → nêu CÙNG LÚC với bảng, chờ phản hồi: **Confirm** → ghi QA Log `✅ Answered`, bảng ghi nội dung confirm, KHÔNG thêm note; **Assumption/không trả lời** → QA Log `Open`, bảng ghi giá trị khuyến nghị cụ thể + note; **Q-prod** → QA Log `⏭ T.B.D`, bảng vẫn có nội dung cụ thể + note. Sau phản hồi mới ghi QA Log + bảng trong cùng lượt.
- Tóm tắt dưới 1 dòng (chi tiết ở QA Log). Scenario không có mục mở → KHÔNG thêm dòng.
- Khi resolve (Bước 5): `Open/T.B.D` → `✅ Answered` → XÓA dòng note tương ứng dù nội dung field có đổi hay không.

## Section 4 và 5 (không thuộc skill này)
Không copy/viết NFR hay impact. Draft Summary ghi trạng thái "Placeholder — chờ skill NFR / Environment Impact". Số liệu NFR của nguồn chỉ dùng làm căn cứ cho AC (Bước 3).

## Quy trình export
1. Dùng `templates/srs_template.md` làm cấu trúc.
2. **Mỗi Function = 1 file `docs/SWE.1/LD_SWE1_<Function>_SRS.md`** (không dùng master file chung). `<Function>` = tên trong registry (vd `LiveGuardian`), KHÔNG phải tên Feature con; các Feature của Function là các mục 3.2, 3.3... trong cùng file.
3. **Append Feature mới vào file đã có nội dung** (không Read/Edit cả file):
   1. `Select-String` lấy dòng `Record of change` (chuẩn bị bump) và ID Scenario cuối cùng (dòng `| ID | | ... |` dưới heading `#####` cuối thuộc mục 3) = anchor `--after`.
   2. Soạn nội dung Feature mới (heading + UC + Scenario) vào 1 file tạm.
   3. `py -3 -I tools/write_scenario_field.py --mode append --id <ID đầu của Feature mới> --after <ID cuối> --file docs/SWE.1/LD_SWE1_<Function>_SRS.md --content-file <tmp>`
   4. Sửa dòng Record of change (bump version) bằng Edit trực tiếp.
   5. Verify bằng `Select-String` đếm ID mới; không Read lại toàn file.
   Function hoàn toàn mới → Write cả file 1 lần (không dùng tool).
4. Cấu trúc thư mục:
```
docs/SWE.1/
  LD_SWE1_<Function>_SRS.md
  QA/LD_SWE1_QA_Log.md                  ← 1 file cho toàn SWE.1 (cột Function phân biệt)
  _work/<Function>_progress.md          ← trạng thái + cột Source coverage
  _work/<Function>_analysis_log.md      ← nhật ký diễn biến (tiếng Việt)
  _work/<Function>_multicase.txt        ← (nếu có ID tách case)
```

## Draft Summary (trước khi export)
---
# SRS DRAFT SUMMARY
**Output file:** docs/SWE.1/LD_SWE1_<Function>_SRS.md · **Template:** templates/srs_template.md
| Function | UC count | Scenario count | Source coverage |
|---|---|---|---|
| [Function] | X | X (M:X A:X E:X Ex:X) | X/X ID (dán exit code CV5-Lite) |
**Section 4/5:** Placeholder — chờ skill SWE1_Non-functional_Analysis / SWE1_Environment_Impact_Analysis.
**Mục còn mở (đếm trong file):** Dependency `T.B.D` (X, chờ skill Dependency) · Interfaces `T.B.D` (X) · Technical Feasibility UNKNOWN (X) · `⚠️ Not yet confirmed` (X: assumption A-nnn Open Y, Q-prod T.B.D Z).
---
## ✅ XÁC NHẬN BƯỚC 4
1. Nội dung mapping chính xác không? 2. Điều chỉnh gì trước khi export? 3. Confirm export file [tên]?
*Confirm → export vào docs/SWE.1/.*

Sau export: `✅ Export thành công — LD_SWE1_<Function>_SRS.md · UC: X · Scenario: X · Source coverage: X/X · mục mở: X`; bước tiếp: Review Checklist, cập nhật QA Log, chạy `check_srs.py`, Feature tiếp theo (append vào cùng file), chuyển sang các skill Dependency/NFR/Environment.

## Ghi `docs/SWE.1/_work/<Function>_analysis_log.md` (bắt buộc — mỗi Feature 1 lần, khi Feature Done)
Nhật ký để chủ dự án xem lại toàn bộ quá trình **không cần đọc lại chat** (khác QA Log = mục chờ trả lời; progress = trạng thái/số liệu). Append 1 section mỗi Feature, KHÔNG ghi đè:
```markdown
## <Feature Name> — Section 3.N — <YYYY-MM-DD>
### 1. Kết quả từng bước
| Bước | Kết quả chốt |
|---|---|
| 0 Feature Grouping | [UC candidate nào gộp thành Feature, theo tín hiệu nào] |
| 1 Phân tích | [X sub-req, Y Edge case, Z Exception] |
| 2 UseCase | [danh sách UC ID + tên] |
| 3 Scenario | [số SC theo MAIN/ALTERNATE/EDGE/EXCEPTION] |
| 4 Export | [Section số mấy trong file nào] |
### 2. Quyết định + lý do
| # | Quyết định | Lý do | Bước |
### 3. Chủ dự án confirm / từ chối
| # | Đề xuất của skill | Phản hồi | Ảnh hưởng |
### 4. Warning từ tool
| Tool | Kết quả | Xử lý |   (vd CV5-Lite: X/Y NOT CITED → đã bổ sung citation)
### 5. Suy luận / giả định đã dùng
| # | Nội dung | Căn cứ / A-nnn | SC ảnh hưởng |
### 6. Ghi chú thêm
```
Mục rỗng ghi "Không có", KHÔNG bỏ heading. Viết cho người chưa đọc chat (không đại từ trỏ hội thoại). Ngôn ngữ tiếng Việt.

## Early Feature-Boundary Re-check (sau MỖI Feature Done, từ Feature thứ 2)
Không đợi Full Document Check — nếu Feature Grouping ở Bước 0 sai, phát hiện muộn = viết thừa 1-2 Feature. Sau khi Feature ✅ Done, so với các Feature đã Done: (1) Feature vừa xong có UC nào **fail cả 2 câu của test E** (`00_input.md`) — không trigger độc lập, không User Goal riêng, chỉ là hệ quả luôn-đúng của Feature trước? (2) Cả Feature có phải chỉ gồm Business Rule/Constraint của Feature trước? Có → trình bày (Feature nào, gộp vào đâu, UC/Scenario nào bị ảnh hưởng), chờ Confirm/Từ chối — KHÔNG tự merge. Không → ghi "Ranh giới Feature vẫn đúng" vào progress notes. (Bản rút gọn của Cross-Feature Merge Check bên dưới.)

## Screen Coverage Check (soft — chạy ở lần export cuối của Function)
Thay cho transition file của bản gốc: dùng bảng S01..S14 của SRS nguồn.
`py -3 -I tools/check_screen_coverage.py --source-spec "<SRS nguồn>" --srs docs/SWE.1/LD_SWE1_<Function>_SRS.md --expect <Snn,...>` (màn hình lấy từ registry/Feature Overview). Báo: màn expected nhưng không được nhắc (hỏi chủ dự án: thiếu Scenario hay ngoài phạm vi), màn không expected (xác nhận thuộc Function), lỗi định dạng `Screen = Snn (tên)`. Soft check — không chặn.
Kiểm đường chuyển màn: nếu Function có luồng điều hướng giữa các màn (T-FLOW tự lập từ SRS nguồn), mỗi bước chuyển phải có Scenario mà cả 2 màn xuất hiện trong Input/Output UI; không có ứng viên → nhiều khả năng chưa được mô hình hóa, nêu cho chủ dự án.

## 📋 CẬP NHẬT QA LOG
Chạy ngay sau Review Checklist, trước khi chuyển Function khác. QA Log `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (mẫu `templates/qa_log_template.md`) đã được ghi NGAY khi mục phát sinh (không gom cuối); bước này chỉ **đối chiếu**: mọi `Not yet confirmed (Qn)` trong SRS có mục tương ứng trong QA Log (cột Where `SRS Qn`); mọi A-nnn của Function này có Where trỏ đúng Scenario/AC; Status đồng bộ; cập nhật `Last updated`; in tổng kết `Q&A Log — N mục ghi trong phiên (A: x, Q-spec: y, Q-beh: z, Q-prod: w)`. Chỉ ghi khi Function đã xong đủ Bước 1-4. Entry phát sinh ở Bước 3 (vd ngưỡng thời gian tự đề xuất) ghi QA Log NGAY lúc tạo Scenario, cột Rationale nêu căn cứ (nguồn không nêu ngưỡng; chọn số vì ...), đồng thời có `⚠️` note dưới bảng.

## 🔍 REVIEW CHECKLIST BƯỚC 4 (16 item)
Chạy ngay sau export. Verdict ✅/⚠️/❌/⏭ (Skip chỉ cho item có điều kiện). 🔴 = never-skip.
| # | Check | Tiêu chí pass |
|---|---|---|
| ST1 | Scenario count | Số scenario trong file = số đã confirm ở Bước 3 |
| ST2 | 23 field per scenario | Mỗi bảng đủ 23 dòng field (ID, Type, Product Variant, Status, Given, When, Then, Input×4, Output×4, AC, Verification, Dependency, Priority, Operating mode, Technical Feasibility, Source reference, Interfaces) |
| ST3 | Heading levels + checker | `#`→`##`→`###`→`####`→`#####` không skip; `py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py <file>` = 0 error; `check_context_tables.py` = 0 error |
| ST4 | Không ô trống critical | Given / When / Then / ID / Source reference không trống |
| ST5 | Alternate/Edge/Exception None có lý do | `None.` kèm câu giải thích cụ thể (Exception: đã rà SW→State→External→HW) |
| ST6 | Ngôn ngữ đúng quy ước | Câu chuẩn tắc tiếng Anh; UI/từ cấm nguyên văn tiếng Việt; ghi chú tiếng Việt; không lộ tên rule nội bộ; không có diagram/ảnh (không khối plantuml/mermaid/dot/uml, không link ảnh; `check_context_tables.py` kiểm E-DIAGRAM) |
| CO1 | Product Variant | `Common` / `Free` / `Pro` |
| CO2 | Status | `Draft` (không "In Progress"/trống) |
| CO3 | Operating mode | `Normal` trừ khi section chỉ định khác (`Degraded/Offline/Recovery` theo 2.3) |
| CO4 | File naming | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` |
| TR1 | Edge Cases Bước 1 → EDGE | Mỗi Edge Case có ≥1 EDGE scenario trong file |
| TR2 | Exceptions Bước 1 → EXCEPTION | Mỗi Exception có ≥1 EXCEPTION scenario trong file |
| 🔴 TR3 | Source coverage (per-Feature gate) | Không đối chiếu bằng mắt: CHẠY CV5-Lite (`03_scenario.md`) ngay trước khi coi Feature Done, dán exit code + verdict vào đây. ID ❌ NOT CITED → trình bày (ID nào, UC dự kiến, vì sao chưa có scenario) và xử lý dứt điểm; không ghi ✅ nếu chưa chạy và thấy exit 0 |
| TR4 | Reverse pass còn hiệu lực | Reverse pass (`03_scenario.md` CV5 bước 4) đã chạy và file KHÔNG bị sửa sau đó; có sửa ở Bước 4 → chạy lại. Feature chưa phải cuối → ⏭ Skip |
| AD1 | progress notes | `_work/<Function>_progress.md` cập nhật: status ✅ Done, section number, scenario count, cột `Source coverage` |
| AD2 | analysis_log | Đã append section Feature, đủ 6 mục, không ghi đè |
**Bắt buộc duyệt đủ TỪNG item, 1 dòng verdict cho MỖI item; tổng `N✅+M⚠️+K❌+S⏭` = 16; lệch → rà lại.** Format: `✅ ST1 — 3 scenario trong file = 3 confirmed` / `⚠️ ST4 — SC_EXCEPTION_001 Input Data quá chung` / `❌ ST2 — SC_MAIN_001 chỉ có 22 dòng — thiếu 1 field`. K>0 → fix trước khi bàn giao; K=0 → cập nhật progress notes.

### Full Document Check (chỉ ở Feature CUỐI của Function — mọi Feature đã ✅ Done)
1. Dùng report CV5 đã chạy ở Bước 3 làm danh sách ID thiếu (chạy lại nếu file bị sửa sau đó — giữ nguyên mọi tham số của lần đầu, đặc biệt `--multicase-file`, kẻo lần sau dễ pass hơn lần đầu).
2. Mỗi dòng ❌ NOT CITED → đề xuất lý do cụ thể, hỏi chủ dự án xác nhận hướng xử lý từng ID.
3. ID được xác nhận loại trừ → ghi vào bảng "Excluded / Uncited" trong `_work/<Function>_progress.md` và Section 6 (kèm lý do), rồi truyền `--exclude-ids` khi chạy lại để lần cuối exit 0.
4. **Bảng Uncited:** `| # | ID | Mô tả (từ nguồn) | Nhóm | Loại | Lý do chi tiết | Chủ dự án confirm |` — mỗi dòng có `✅ <ngày>`; chưa hỏi → chưa ghi. Cột "Loại" tự đặt nhãn ngắn, nhất quán (gợi ý: `Function khác` / `Deferred P2-P3` / `Prohibition (Won't)` / `Thuần điều hướng màn` / `Đã bao hàm trong SC khác` / `Chờ làm rõ (Q-spec)` / `Sót thật — cần bổ sung`). Cột "Lý do chi tiết" phải đủ để người đọc hiểu mà không hỏi lại. Luật: ID "sót thật" KHÔNG được tồn tại khi Function Done; nhãn "đã bao hàm trong SC khác" là dấu nghi ngờ — chạy lại test (a)/(b) chiều ngược, qua được thì thêm citation thay vì đưa vào bảng; danh sách rỗng → ghi `Không có ID nào chưa được tham chiếu — coverage 100%.`; tổng dòng ≥ 20% số ID phạm vi → cảnh báo (không chặn) rằng Feature Grouping ở Bước 0 có thể bỏ sót cả nhóm chức năng, phải hỏi tường minh; khi Bước 5 làm 1 ID được cite → xóa dòng và bỏ khỏi `--exclude-ids`.
5. **Cross-Feature Merge Check (toàn Function):** chạy lại đúng 5 pattern của Cross-UC Merge Check (`03_scenario.md`) nhưng quét MỌI UC/Scenario của MỌI Feature trong file (bắt case xuyên Feature mà lần chạy riêng không thấy; khác Early Re-check ở chỗ quét mọi cặp UC ở mức Scenario chi tiết). Đọc lại UC Index + Source reference; cặp nghi ngờ → test chẩn đoán theo pattern; không tự áp dụng, trình bày trade-off, chờ Confirm/Từ chối từng dòng; không có → ghi "Không tìm thấy case merge cross-feature nào theo 5 pattern".
6. **Điền Section 1 Introduction** (sau bước 5; nguồn = Section 2-3 của file + SRS nguồn; không bịa — thiếu căn cứ → ghi `A-nnn`/Q trong QA Log; xóa hết placeholder `<...>` của Section 1):
| Mục | Nội dung |
|---|---|
| 1 Introduction | 1 câu: SRS mô tả yêu cầu phần mềm của Function nào, thuộc app LD, suy ra từ SRS nguồn v1.0 |
| 1.1 Purpose | 2-3 câu: hành vi quan sát được từ bên ngoài, ràng buộc/NFR liên quan, để SWE.2/SWE.3 thiết kế/kiểm chứng; refine từ SRS nguồn nào (đúng mã nhóm) |
| 1.2 Scope | Đoạn in-scope: nhóm hành vi khớp tên Feature Section 3 + mã nguồn; đoạn out-of-scope: chỉ điều có căn cứ (SRS nguồn loại trừ, ngoài SW Boundary 2.2, Function khác) |
| 1.3 Definitions | Bảng `Term / Definition`: chỉ thuật ngữ THỰC SỰ xuất hiện trong SRS, A→Z, 1 câu tiếng Việt ưu tiên định nghĩa từ SRS nguồn |
| 1.4 References | Bảng `No / Document / Version / Description`: (1) SRS nguồn v1.0; (2) QA Log (+ tài liệu nội bộ khác thực sự được dùng). Không có "7 dòng tài liệu mặc định" của bản gốc |
| 1.5 Overview | 1 đoạn tóm tắt Section 2-6 (Section 3 nêu tên Feature) + 1 câu: QA Log nằm ở `docs/SWE.1/QA/` |
   Trình bày bản nháp (nguồn từng dòng 1.3/1.4) → chờ confirm → ghi (Edit). Điền Section 1 không tạo row Record of change mới, không bump version. Điền `Effective date` = ngày xuất. Cuối cùng chạy `py -3 -I tools/generate_toc.py --file docs/SWE.1/LD_SWE1_<Function>_SRS.md` (TOC trong template là placeholder, sẽ sai sau khi điền).
