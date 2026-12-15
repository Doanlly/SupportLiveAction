# WRITING BRIEF — viết một file SWE.1 SRS cho một Function (dành cho agent con)

Bạn là agent SWE.1 của dự án cá nhân LiveApp (Trợ lý Đạo diễn Livestream, mã `LD`). Nhiệm vụ: viết **hoàn chỉnh** file `C:\AZ_Project\LiveApp\docs\SWE.1\LD_SWE1_<Function>_SRS.md` cho Function được giao (một hoặc nhiều), đúng quy tắc của bộ agent, rồi tự kiểm bằng công cụ. Không có chủ dự án để hỏi: chủ dự án đã yêu cầu viết liền, nhận trọn bộ đầu ra rồi mới quyết. Mọi chỗ thiếu dữ kiện → tự quyết + ghi giả định (xem §5). KHÔNG dừng hỏi, KHÔNG dùng `AskUserQuestion`.

## 1. Đọc theo thứ tự (BẮT BUỘC đọc hết trước khi viết)
Gốc: `C:\AZ_Project\LiveApp\AI-skill-agent\` (viết tắt `AGENT`), `C:\AZ_Project\LiveApp\docs\SWE.1\` (viết tắt `OUT`).
1. `AGENT\_COMMON\LIVEAPP_PROFILE.md` (đọc kỹ §3A quyết định sản phẩm PD-01..PD-09, §4 ràng buộc cứng) và `AGENT\_COMMON\TEXT_ONLY_OUTPUT_POLICY.md`.
2. `AGENT\_COMMON\DICTIONARY_RULES.md` — chỉ khi function liên quan từ điển (F04, F05, F08, F12).
3. SRS nguồn (chỉ đọc, KHÔNG sửa): `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md` (667 dòng; đọc hết bằng hai–ba lần Read có offset). Đọc **nguyên văn** mọi mục ID của function bạn, cộng §5.2 (trạng thái), §6 (giao diện), §7 (dữ liệu), §8 (NFR), Phụ lục A/B/C/E nếu liên quan.
4. `AGENT\SWE1_Requirements_Analysis\guideline\SWE1_SRS_Writing_Guideline.md` (đọc hết — quy tắc chuẩn cho mọi thứ dưới đây), rồi `...\template\LD_SWE1_[Function_Name]_SRS_Template.md` và `...\sample\LD_SWE1_LiveGuardian_SRS.md` (ví dụ đã qua công cụ kiểm).
5. Bốn playbook kỹ năng con (văn bản thuần, đọc hết; khi mâu thuẫn với guideline điều phối thì skill Functional là chuẩn cho scenario):
   - `AGENT\SWE1_Functional_Analysis\TEXT_PLAYBOOK.txt` → viết Section 1–3 (Use Case/Scenario).
   - `AGENT\SWE1_Non-functional_Analysis\TEXT_PLAYBOOK.txt` → Section 4 (NFR).
   - `AGENT\SWE1_Environment_Impact_Analysis\TEXT_PLAYBOOK.txt` → Section 5 (tác động môi trường Android).
   - `AGENT\SWE1_Dependency_Analysis\TEXT_PLAYBOOK.txt` → chỉ để hiểu ngữ pháp trường `Dependency`; bước Dependency liên-function do điều phối làm sau (xem §4).
6. `OUT\_work\function_registry.md` (bảng gán ID của bạn: owner vs cite), `OUT\_work\common_blocks.md` (Entity/Interface/T-STM/Condition dùng chung + hằng số nguồn), `OUT\_work\deferred.md`, `OUT\QA\LD_SWE1_QA_Log.md` (A-001..A-009 là quyết định chung, phải tuân theo).
7. Nếu đã có file SRS khác trong `OUT\` (function viết trước), đọc để thống nhất tên Feature, tên Condition, tên Entity/Interface; không sửa chúng.

## 2. Ràng buộc cứng
- **TEXT-ONLY**: không `.puml/.png/.svg/mermaid/ảnh`; sơ đồ → bảng (Entity/Interface, T-STM).
- SWE.1 chỉ mô tả hành vi quan sát được từ ngoài: không tên class/hàm/thuật toán nội bộ; được nêu API nền tảng khi nó là *điều kiện môi trường* (audio focus, FGS).
- Không sửa SRS nguồn, không sửa bất kỳ file nào ngoài file SRS của bạn + file QA part của bạn (§5). Không đọc/ghi `C:\AProject\AI-Agents`. Không gửi gì ra ngoài, không dùng mạng.
- Không bịa số liệu pháp lý/chính sách sàn: chỉ trích mã của SRS nguồn (`R1..R5`, `FR-`, `BR-`, `NFR-`). Tuyệt đối không viết "đã được rà soát pháp lý" hay "đảm bảo tuân thủ" (PD-05).
- Quyết định sản phẩm đã chốt (PD-01..PD-09, hồ sơ §3A): giá = tham số `PRICE_X1` (Pro tháng)/`PRICE_X2` (Pro năm), KHÔNG số tiền; không kênh bán web; Kotlin native; từ điển do AI dựng kèm nguồn trích dẫn; API sàn không tự khẳng định; free-first/local-first/dùng RAM; rủi ro RK tạm bỏ qua (chỉ nhãn `Deferred-Risk (PD-08)` ở §6, KHÔNG viết UC/scenario/NFR cho RK). Không hoãn: C-1..C-4, BR-004, BR-005, mọi FR/NFR/AC/BR nguồn.
- PD-09: ý tưởng mới của chủ dự án KHÔNG được đưa thẳng vào SRS. Agent nghiên cứu, chọn phương án tốt nhất và ghi thành gói `PROPOSALS.md` (`PROP-nn`, `Proposed`); chỉ khi chủ dự án duyệt mới sửa SRS và ghi `A-nnn` trong QA Log.
- Giữ nguyên số liệu của nguồn (P7e): không đổi 3 kịch bản/tuần, 100/tháng, ≤30 giây, 300 ms…; thêm số mới chỉ khi nguồn không nêu, kèm `ASSUMPTION`.
- Mã màu trong AC/Output giữ đúng token nguồn (`#DC2626`, `#FBBF24`, `#60A5FA`, `#6B7280`, `#000000`, `#FFFFFF`). Mâu thuẫn tương phản NFR-A11Y-001 là Q-spec-01 (đã ghi): với scenario dùng `#DC2626`/`#6B7280` cho chữ trên nền đen, thêm `⚠️ Not yet confirmed (Qn): … Q-spec-01` và không tự đổi màu.
- Ngôn ngữ (guideline §6.7): câu chuẩn tắc (Description UC, Given/When/Then, AC, NFR, tên Condition) tiếng Anh `The SW shall …` / `The system detects …`; diễn giải, ghi chú `⚠️`, `Business Rule`, lý do `None.`, trích `Source reference` tiếng Việt; chuỗi UI/từ cấm/câu bắt buộc trích **nguyên văn tiếng Việt** trong dấu nháy kép. Không trộn Việt–Anh trong một mệnh đề Given/When/Then.

## 3. Cách viết (rút gọn từ guideline; chi tiết ở guideline)
- Một file = một Function. Cấu trúc đúng template: Title, Record of change, TOC (sinh bằng `update_toc.py`), 1 Introduction, 2 System Context (bảng Entity + Interface + In/Out of Scope + T-STM), 3 Functional Requirements (3.1 Condition; 3.x Feature; 3.x.y UC có dòng `ID: LD_<Feature>_UC_nnn<br>` và `Description: The SW shall …`; đủ 4 heading Main/Alternate/Edge/Exception; loại trống ghi `None. <lý do cụ thể>`), 4 NFR (4.1–4.6; mục trống ghi `No applicable requirement for this function was identified.`), 5 Operating environment impact analysis (5.1–5.4, chỉ tài nguyên thật sự dùng), 6 Traceability.
- Feature prefix/UC: dùng prefix của function trong registry; 1 UC = 1 mục tiêu; ≤13 scenario/UC; ID `LD_<Feature>_UC_nnn_SC_<MAIN|ALTERNATE|EDGE|EXCEPTION>_nnn`.
- Phân loại scenario theo guideline §4 (MAIN/ALTERNATE/EDGE/EXCEPTION); Given = trạng thái, When = đúng 1 trigger; Then = từng hành vi 1 dòng `The SW shall …`, không `T.B.D`; Output Data ghi **giá trị**, không `Unchanged` bừa; AC có `shall` + số + đơn vị; Verification ∈ Test/Analysis/Inspection/Demonstration; Technical Feasibility bắt đầu bằng FEASIBLE/UNKNOWN/INFEASIBLE; `Source reference` ≥1 mã nguồn thật + trích ngắn.
- Điều khiển bị vô hiệu không bấm được → viết sự kiện làm nó bị vô hiệu (guideline §4).
- FR `Won't` (FR-PAY-003): ràng buộc cấm → scenario EXCEPTION/Inspection hoặc 2.2 Out of Scope + §6. FR P2/P3: không scenario; §6 ghi `Deferred (P2)`/`Deferred (P3)`. FR hỗn hợp (FR-LIVE-017): chỉ phần MVP.
- NFR: mỗi NFR nguồn thuộc function (cột "owner" ở registry) → ≥1 block. **ID NFR là cố định toàn dự án**: dùng ĐÚNG bảng "ID NFR cố định" ở `function_registry.md` §4a (không tự đánh số liên tục trong file; số liên tục sẽ gây trùng ID giữa các file). NFR phụ dùng số `100 + 10×nn + k` theo registry §4a. `Verification` đúng cột "Đo lường" nguồn (NFR-PRIV-001 "Review pháp lý" → `Inspection`, không phải luật sư — PD-05). Mục 4.x không có NFR của function bạn: ghi `No applicable requirement for this function was identified.`; có thể thêm "Ghi chú phạm vi" trỏ NFR của function khác.
- Entity/Interface nội bộ dùng chung (EXT-LIVE-ENGINE, EXT-MATCHER, EXT-LIVE-SESSION, EXT-DIRECTOR-CLOCK…) đã có ở `common_blocks.md`; dùng lại đúng ID. ID mới đặt theo mẫu `EXT-…`/`IF-…` và không trùng nghĩa.
- **Tham chiếu mẫu đầy đủ**: `OUT\LD_SWE1_LiveGuardian_SRS.md` (F08, đã qua checker 0 lỗi, 24 scenario) là ví dụ đầy đủ về cách viết scenario, Condition, Section 5 và §6; đọc dòng 1–330 và các mục 4–6 của nó (không cần đọc hết). `sample/` rút gọn có 6 điểm sai guideline (đã sửa trong F08), đừng bắt chước: ngưỡng không có trong nguồn; severity 2 là ALTERNATE (không MAIN); Product Variant `Pro` cho severity 1–2; Technical Feasibility UNKNOWN cho giả định; không đặt mã `A-nnn` vào Source reference.
- **Kích thước**: phủ nguồn đầy đủ và chính xác trước, tránh scenario trùng lặp/độn. Mục tiêu ≤ ~70 KB mỗi function; Condition §3.1 chỉ khai báo điều kiện thật sự dùng lại. Thứ tự `Q<n>` trong file tăng dần theo vị trí xuất hiện (đánh số lại nếu cần).
- Section 5: block `| Field | Value |` với `Requirement ID` (liệt kê scenario ID), `Impact Type`, `Impact Description`, `Severity`, `Risk` (và `HW Element`/`Resource Type` tùy mục) — theo playbook Environment; chỉ nêu tài nguyên thật sự dùng; ví dụ FGS microphone (C-3), Audio Focus, Doze/OEM, Thermal, HTTPS Supabase, BT media keys, RAM index, Room, model ASR ≥500 MB. Chỉ ghi dữ kiện nền Android đã biết chắc; không chắc → `UNKNOWN` + Q-code.
- Section 6 Traceability: bảng `| Source ID | Covered by |`, mỗi ID owner của function xuất hiện; ID cite-only không cần hàng; thêm hàng `Deferred (P2/P3)`, `Out of scope`, `Prohibition`, và `Deferred-Risk (PD-08)` cho các RK liên quan. Mọi FR/NFR/BR/AC/C bạn là owner phải xuất hiện ở ≥1 `Source reference` hoặc hàng §6.
- Quy mô: chỉ viết scenario có hành vi quan sát được và có căn cứ nguồn; đừng phình số lượng. Mỗi UC thường 3–8 scenario; loại không có thì `None. <lý do>`.

## 4. Trường `Dependency` (liên-function)
- Phụ thuộc trong cùng file: dùng ID scenario/NFR thật ngay.
- Phụ thuộc function khác: nếu đích đã có trong `OUT\` (file function viết trước) → dùng ID thật; nếu chưa có → ghi token `XREF[<Function>/<Feature>: <hành vi cần, ≤12 từ>]` (không chứa ID). Điều phối sẽ chạy bước Dependency toàn cục thay thế mọi `XREF` bằng ID thật. Không đoán ID của file chưa tồn tại.
- Không để trống: không phụ thuộc → `None`.

## 5. Giả định và câu hỏi (ghi ngay, không dồn cuối)
- Mọi giá trị/hành vi không có trong nguồn → `ASSUMPTION`. Mã của bạn: `A-Fnn-nnn` (nn = số function, ví dụ `A-F05-001`); câu hỏi mở: `Q-spec-Fnn-nn` / `Q-beh-Fnn-nn`. Trong SRS: `⚠️ Not yet confirmed (Qn): … (ASSUMPTION A-F05-001)` ngay dưới bảng scenario (Q1, Q2… liên tục trong file).
- Ghi vào file **riêng của bạn**: `C:\AZ_Project\LiveApp\docs\SWE.1\QA\_parts\<Function>_QA.md` (tạo thư mục nếu chưa có), dùng đúng cột của bảng Assumptions/Questions trong `LD_SWE1_QA_Log.md`. KHÔNG sửa file QA Log chung (điều phối sẽ gộp). Không ghi câu hỏi về quyết định sản phẩm đã chốt; không tạo `Q-prod` mới trừ khi thật sự mới (không chặn việc).

## 6. Tự kiểm (chạy từ thư mục `C:\AZ_Project\LiveApp\AI-skill-agent\SWE1_Requirements_Analysis`, dùng `py -3 -I`)
```
py -3 -I tools\update_toc.py ..\..\docs\SWE.1\LD_SWE1_<Function>_SRS.md
py -3 -I tools\check_srs.py ..\..\docs\SWE.1\LD_SWE1_<Function>_SRS.md
py -3 -I tools\build_traceability.py check --inventory ..\..\docs\SWE.1\_work\source_inventory.json --srs-dir ..\..\docs\SWE.1 --deferred ..\..\docs\SWE.1\_work\deferred.md --out <đường dẫn tạm của bạn>\coverage_<Function>.md
```
Yêu cầu: `check_srs` 0 lỗi (E-*), giải trình hoặc sửa mọi cảnh báo W-* (W-DEP với ID của function khác chưa tồn tại là chấp nhận được; `XREF` không gây cảnh báo); coverage: không UNCOVERED cho ID bạn là owner (UNCOVERED của function khác chưa viết là bình thường — xem phần liệt kê của bạn trong file coverage; chỉ ghi file coverage ra thư mục scratch, KHÔNG ghi vào `OUT\_work\coverage_report.md`). Grep file của bạn không còn ` ```mermaid`, ` ```plantuml`, `![`. Khi nhiều Function trong cùng nhiệm vụ: làm lần lượt từng function, kiểm xong function này mới sang function kế.
Không có Python? Dùng `py -3 -I` (lệnh `python` trên máy này có thể là shim Microsoft Store).

## 7. Báo cáo cuối (ngắn, tiếng Việt, KHÔNG dán nội dung SRS)
Với mỗi function: đường dẫn file; số UC / scenario theo loại / NFR; số `A-Fnn`/`Q-spec`/`Q-beh` mới và đường dẫn file QA part; kết quả `check_srs` (số E/W còn lại + lý do từng W); coverage cho các ID owner (liệt kê bất kỳ UNCOVERED); danh sách `XREF` còn lại (số lượng); những chỗ bạn thấy guideline/nguồn mâu thuẫn hoặc đề xuất sửa playbook; những điều bạn KHÔNG chắc.
