# Bước 3: Tạo Scenario (LiveApp)

> Format bảng theo `templates/scenario_format_rules.md` — đọc trước khi tạo scenario. Nguồn fact = SRS nguồn; thứ tự suy ra → viết cụ thể + `A-nnn` (không bao giờ T.B.D ở Then/Output/AC).

## Nhiệm vụ
Từ UseCase đã confirm ở Bước 2, tạo Scenario đầy đủ theo SWE.1 Guideline Step 4.3-4.6.

## Chọn chế độ xác nhận và chế độ ghi file (hỏi 1 lần trước Scenario đầu tiên)
- **Granularity xác nhận:** [U] theo UC (mặc định — trình bày cả bộ Scenario của 1 UC rồi xin confirm) hoặc [S] theo từng Scenario (bản gốc của skill này; chặt hơn). Scenario chỉ dựa trên suy luận (không có tín hiệu rõ trong nguồn) luôn được nêu riêng ở cổng xác nhận.
- **Ghi file:** [A] ghi ngay sau khi confirm (mặc định, theo `scenario_format_rules.md` mục 5) hoặc [B] gộp, ghi 1 lần khi sang Bước 4 (ở [B] không ghi file trong Bước 3).
- Lựa chọn áp dụng cho cả Bước 3 của Feature hiện tại.

## ID Rule
`<UC_ID>_SC_<Type>_<uid>` (Type: MAIN | ALTERNATE | EDGE | EXCEPTION) — `templates/srs_id_rule.md` mục 2.

## Quy tắc loại Scenario
| Type | Bắt buộc? | Mục đích | THEN |
|---|---|---|---|
| MAIN | ≥1 per UC (>1 chỉ khi đủ 3 criteria Multiple Peer Main hoặc Confirmation-Guarded Flow — Guideline Step 4.3) | Happy path | Linear, NO IF/ELSE, NO error |
| ALTERNATE | Chỉ khi có valid variation trong nguồn | Same goal, different path | Different success, NO error |
| EDGE | Chỉ khi có boundary condition (qua Boundary Check Step 4.5 mục 7) | Min/max/limit | Success at boundary |
| EXCEPTION | Luôn có, TRỪ khi đã rà đủ SW→State→External→HW, không có căn cứ → trình bày kết luận để chủ dự án xác nhận bỏ qua | Lỗi/thất bại/không hợp lệ | Detect + recover/notify |

Scenario ALTERNATE/EDGE không có tín hiệu rõ trong nguồn (chỉ do suy luận/thực hành tốt) → KHÔNG tự tạo; chỉ tạo khi chủ dự án xác nhận ở cổng, kèm `A-nnn` + `⚠️ Not yet confirmed`.

## Conditional-Visibility UI Element — UC Direction Rule (bắt buộc)
Áp dụng cho mọi thành phần UI có điều kiện hiển thị (nút, biểu tượng, nhãn, thẻ nhắc, panel):
- KHÔNG viết hướng "user tương tác với thành phần đang bị làm mờ, Then không có gì" — không phải behavior thật; không tách UC/Scenario cho case này.
- Viết theo hướng: When = trigger thực sự làm đổi điều kiện hiển thị → Then = SW cập nhật thành phần sang trạng thái mờ/active. Output Data → UI: `[Element name] display state = Disabled/Enabled`.
- Mặc định thêm làm Scenario (Alternate/Edge) của UC hiển thị màn hình đã có, KHÔNG tạo UC riêng. Chỉ tạo UC riêng (`[Screen] – Update [Element] Display State`) khi thành phần không thuộc rõ UC hiển thị nào.
- Cả 2 chiều chuyển đổi đều có căn cứ nguồn → 2 Scenario riêng (mỗi chiều 1 trigger).
- Phân loại MAIN/ALTERNATE, không phải EXCEPTION — áp dụng cho **display state thụ động**. Toggle/switch setting do user chủ động đổi: 2 chiều = 2 User Goal = 2 UC (chốt ở Bước 2).

## GIVEN Pattern (bắt buộc)
```
Given:
The session is in [Operating state/mode] AND
[Feature] is active and ready AND
[Trigger source] is available AND
[Required data/state] exists
```
Alternate/Edge: thêm 1 deviation condition cuối Given. Exception: thêm failure condition cuối Given. Dùng đúng cụm Condition của mục 3.1 (nguyên văn).

## WHEN Pattern for Timeout-based Exception
Xem Guideline Step 4.6 "Timeout-based Exception". Ví dụ: `When: The system starts the ASR engine, and confirmation that the first ASR result is received is not received within 5 seconds afterward` (ngưỡng 5 s: nguồn không nêu → `A-nnn`).

## THEN vs OUTPUT DATA, Acceptance Criteria
Bảng phân biệt + quy tắc + ví dụ: `scenario_format_rules.md` mục 3, mục 2, mục 4.

## Quy trình tạo Scenario (bắt buộc)
Tạo theo thứ tự MAIN → ALTERNATE → EDGE → EXCEPTION. Sau mỗi Scenario (hoặc mỗi UC nếu chọn [U]): hiển thị bảng đầy đủ (+ giải thích tiếng Việt trong chat), ghi `SCENARIO [X/Tổng] — [Type]`, hỏi `Confirm để tiếp tục → [Scenario tiếp theo]?`, **CHƯA tạo tiếp, chờ confirm**. Câu hỏi/giả định mới phát sinh được nêu CÙNG LÚC và ghi QA Log ngay khi confirm/skip.
Self-check trước khi trình bày: hidden branching (`scenario_format_rules.md` mục 15), subject của When (mục 16), Output↔Then, Source reference tests (a)/(b).
Sau confirm ở chế độ [A]:
- **File hoàn toàn mới** (chưa có scenario nào ở feature nào) → Write cả file theo `srs_template.md`.
- **File đã có nội dung** nhưng đây là scenario đầu của UC/Feature MỚI → `--mode append`, anchor = scenario cuối cùng hiện có (tìm ID bằng `Select-String`); tool chèn cả heading feature + UC + scenario.
- Scenario thứ 2+ trong UC đã có → `py -3 -I tools/write_scenario_field.py --mode append --id <SC mới> --after <SC ngay trước> --file <SRS> --content-file <tmp>`.
- Sửa Scenario đã ghi → `--mode update` (cả block) hoặc `--mode patch-field` (1 field). Sửa bản nháp trong chat → sửa, trình bày lại, chờ confirm lại.
Sau khi mọi Scenario confirm, hiển thị `| # | SC ID | Type | Status |` (✅ Confirmed) rồi mới hỏi chuyển bước.

## Output format — Scenario Table
Dùng đúng bảng 3 cột của `templates/srs_template.md` (`| Field | Subfield | Content |`). SCENARIO INDEX: `| SC ID | Title | UC | Type | Source reference |`. Mỗi Scenario: tiêu đề `##### 3.x.y.z <Title: Action State + Object Context>` dưới heading `#### 3.x.y.<n> <Type> Scenario`.

## ✅ TỔNG KẾT BƯỚC 3
Bảng `| # | SC ID | Type | Status |`. Tóm tắt: Tổng Scenario X — MAIN X | ALTERNATE X | EDGE X | EXCEPTION X · UC coverage: X/X UC đủ MAIN + EXCEPTION · Mục `A-nnn`/Q còn mở cần follow-up: X.
*Confirm → Cross-Scenario Matrix Check → Review Checklist → Cross-UC Merge Check → Bước 4.*

## 🔀 Cross-Scenario Given/Input Data Matrix Check (bắt buộc, 1 lần/UC, sau khi mọi Scenario của UC đã confirm, TRƯỚC Review Checklist)
**Mục đích:** Input Data map đủ với Given trên cả scenario set của UC — kể cả khi 1 điều kiện phân nhánh bị "ẩn" trong Condition Definition ghép nhiều sự kiện.
- **Bảng đầy đủ (bắt buộc)** khi UC có ≥3 scenario, HOẶC có Given tham chiếu Condition ghép/Dependency ngầm. **Rút gọn** khi UC chỉ có 2 scenario khác nhau đúng 1 biến rõ ràng: 1 câu xác nhận biến đó có trong Input Data của cả 2.
1. Liệt kê mọi **atomic condition/fact** trong Given của bất kỳ Scenario nào của UC — tách từng cụm nối bằng "and", kể cả trong Condition ghép ở 3.1 (3.1 giữ nguyên; chỉ tách khi lập ma trận).
2. Dựng bảng hàng = fact, cột = Scenario (MAIN, ALTERNATE_x, EDGE_x, EXCEPTION_x); điền giá trị của fact ở mỗi Scenario (không nhắc trực tiếp → baseline; không áp dụng → N/A):
   `| Atomic fact | MAIN_001 | ALTERNATE_001 | EXCEPTION_001 |` với hàng vd `Alert shown for same term < 10 s ago | No | Yes | N/A`.
3. Mỗi hàng: giá trị **khác nhau** giữa ≥2 Scenario → biến phân nhánh thật → BẮT BUỘC có trong Input Data (đúng State/Data) của **TẤT CẢ** Scenario liên quan, kể cả Scenario ở giá trị "bình thường". Giống nhau ở mọi Scenario → baseline UC, không cần vào Input.
4. Thiếu → bổ sung ngay (`write_scenario_field.py --mode patch-field`) trước Review Checklist.

## 🔍 REVIEW CHECKLIST BƯỚC 3 (31 item)
Chạy sau khi mọi Scenario đã confirm. Verdict: ✅ Pass | ⚠️ Warning | ❌ Fail | ⏭ Skip (chỉ item có điều kiện skip, kèm lý do). 🔴 = never-skip.

| # | Check | Tiêu chí pass |
|---|---|---|
| F1 | Ngôn ngữ đúng quy ước | Câu chuẩn tắc (Given/When/Then/AC) tiếng Anh; chuỗi UI/từ cấm nguyên văn tiếng Việt từ nguồn trong dấu nháy; ghi chú tiếng Việt; không lộ tên rule nội bộ (CV6, Pattern 3...) trong file SRS |
| G1 | MAIN Given: không có boundary/error | Không chứa "at limit / at maximum / failure / unable to" |
| G2 | EDGE Given: đúng boundary | Có giới hạn cụ thể (số/giá trị), không "near limit" |
| G3 | EXCEPTION Given: failure rõ | Mô tả rõ failure/invalid state, không "khi có lỗi" |
| G4 | Không overlap Given | Không 2 scenario có Given giống hệt |
| G5 | Given đủ để reproduce | Tester dựng môi trường chỉ từ Given |
| 🔴 G6 | Merge Rule đã áp dụng | Đã so Then (không chỉ Given) giữa các scenario ứng viên; không có 2 scenario cùng Then bị tách chỉ vì khác 1 biến (xem Cross-UC Merge Check) |
| 🔴 W1 | Single trigger | When chứa ĐÚNG 1 hành động — không AND 2+ hành động tuần tự, không "while/during" gắn 1 state (state đó chuyển sang Given). Ngoại lệ hợp lệ: OR các cơ chế tương đương cho CÙNG 1 hành động logic (vd "on-screen button or on-screen gesture"; "UP or DOWN" khi direction là tham số). Tham chiếu Guideline Step 4.3 + `scenario_format_rules.md` mục 12, 16 |
| TH1 | NO IF/ELSE — mọi type | Then không chứa "if / else / depending / unless / otherwise / when…then" (kèm quét cụm của mục 15) |
| TH2 | Then không lặp Output Data | Then = verb+object; không lặp nguyên văn state/giá trị đã có trong Output Data |
| TH3 | Display state có mặt | Trạng thái hiển thị được nêu trong Then |
| TH4 | System state có mặt | Trạng thái SW cuối được nêu trong Then |
| 🔴 IO1 | Input cover Given + When | Mọi biến trong Given/When có trong Input Data |
| IO2 | Input "previous state" | Then giữ nguyên giá trị cũ → "previous [x]" có trong Input |
| 🔴 IO3 | Output cover Then | Mọi state change trong Then có trong Output Data |
| IO4 | AC count = Output count | Số AC = số Output Data item có ý nghĩa (1:1; Unchanged-không-giá-trị miễn AC) |
| IO5 | AC format | "shall [verb] within [N] ms/s after [condition]", N cụ thể (từ nguồn hoặc `A-nnn`); KHÔNG "[TBD]"; không "should/must be" |
| IO6 | Cross-Scenario Matrix đã chạy | Ma trận fact × Scenario đã dựng; fact khác giá trị giữa ≥2 Scenario đã vào Input của mọi Scenario liên quan |
| 🔴 IO7 | G/W/T reverse trace | Mỗi atomic idea trong Given/When/Then truy được sang ≥1 Input (precondition) hoặc Output (kết quả). Không map → bổ sung Input/Output; muốn bỏ idea khỏi G/W/T phải hỏi chủ dự án, KHÔNG tự xóa |
| IO8 | Output không trùng nội bộ | Không 2 category Output diễn đạt lại 1 fact bằng tên khác; category không fact mới → `Unchanged` |
| IO9 | Then/Output có nguồn gốc | Giá trị cụ thể đến từ actor/trigger phải đã có trong Given/When/Input, không xuất hiện lần đầu ở Then/Output |
| R1 | ID tồn tại | Mọi ID trong Source reference có trong SRS nguồn (tool `--list-ids` hoặc coverage không cảnh báo "ID không tồn tại") |
| R2 | ID liên quan | ID thật sự liên quan scenario (test (a)/(b), mục 8 format rules) |
| R3 | Reference đầy đủ | Có ID `BR-/AC-/C-/NFR-` và `Snn` mà Given/Then/AC của scenario phụ thuộc (kiểm chiều ngược) |
| CV1 | MAIN có mặt | ≥1 MAIN per UC |
| CV2 | EXCEPTION có mặt | ≥1 EXCEPTION per UC — hoặc đã rà đủ SW/State/External/HW, chủ dự án xác nhận bỏ qua, lý do ghi ở mục Exception |
| CV3 | Edge Cases → EDGE | Mỗi Edge Case Bước 1 → ≥1 EDGE scenario |
| CV4 | Exceptions → EXCEPTION | Mỗi Exception Bước 1 → ≥1 EXCEPTION scenario |
| 🔴 CV5-Lite | Coverage theo Feature | Chạy `tools/check_requirement_coverage.py` với `--scope-ids` = ID của Feature (từ progress notes); ID ❌ NOT CITED → xử lý dứt điểm (thêm Scenario / thêm citation / exclude có xác nhận chủ dự án) trước khi coi Feature Done. KHÔNG kết luận "đã đối chiếu đủ" mà không chạy lệnh |
| 🔴 CV5 | Coverage toàn Function | Chỉ chạy ở Feature CUỐI của Function (đối chiếu toàn phạm vi ID của Function); exit code phải = 0. Feature chưa phải cuối → verdict `⏭ CV5 — skip (chưa phải Feature cuối)`, vẫn tính 1 item đã duyệt |
| 🔴 CV6 | Scenario Necessity Test | Mỗi Alternate/Edge qua ĐỦ 2 điều kiện (xem dưới); fail cả 2 → gộp, không là Scenario riêng |

**Bắt buộc duyệt đủ TỪNG item theo thứ tự, in 1 dòng verdict cho MỖI item — không chọn mẫu. Tổng `N✅+M⚠️+K❌+S⏭` phải bằng đúng 31 (đã tính CV5-Lite); lệch → rà lại.** Format: `✅ G1 — [dẫn chứng]` / `⚠️ IO2 — [vấn đề + gợi ý]` / `❌ TH1 — SC_EDGE_001 Then chứa "depending on" → vi phạm NO IF/ELSE`. Tổng kết `N✅ M⚠️ K❌`: K>0 → fix trước Cross-UC Merge Check; K=0 → chạy Cross-UC Merge Check.

### CV5-Lite — Per-Feature Coverage (chạy ở MỖI Feature, kể cả giữa chừng, trước khi coi Feature Done)
TR3 (`04_mapping.md`) đối chiếu từng ID với nội dung đã ghi; nếu chỉ làm bằng mắt/trí nhớ ("chắc đã cite hết") rất dễ sót hàng loạt (đã từng thấy: tự kết luận đủ trong khi tool báo gần nửa số ID NOT CITED). Mục này thay bằng 1 lệnh cơ giới. Phạm vi `--scope-ids` lấy từ cột `Source coverage` của `docs/SWE.1/_work/<Function>_progress.md` (đã ghi ở Bước 1); chưa có → quay lại ghi trước.
```
py -3 -I tools/check_requirement_coverage.py --source-spec "C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md" --srs docs/SWE.1/LD_SWE1_<Function>_SRS.md --scope-ids "<ID của Feature>" [--multicase-file docs/SWE.1/_work/<Function>_multicase.txt]
```
- Exit 0 → CV5-Lite Pass, Feature Done. ID ❌ NOT CITED → xử lý trước khi báo "coverage X/X"; không ghi con số đó vào Draft Summary nếu chưa chạy lệnh và thấy exit 0.
- Sau này sửa Scenario của Feature trước → chạy lại CV5-Lite của Feature đó.
- CV5-Lite là gate theo Feature (hẹp, thường xuyên); CV5 là lưới an toàn cuối Function (bắt ID mất citation do sửa sau, hoặc Feature Grouping gộp sai làm 1 ID rơi ngoài mọi phạm vi) — không dùng cái này thay cái kia.

### CV5 — Full Coverage cho cả FUNCTION (1 lần, sau Feature CUỐI, trước Bước 4)
**"Feature cuối"** theo phạm vi chủ dự án chọn ở Bước 0 (chỉ làm vài Feature lẻ → Feature cuối trong danh sách đó là mốc; ID ngoài đợt này hiện NOT CITED → ghi `Out of scope đợt này` trong §6/progress notes). Không bỏ CV5 vì "chưa làm hết tài liệu". Function chỉ 1 Feature → vừa đầu vừa cuối.
1. Chạy lệnh trên với `--scope-ids` = toàn bộ ID của Function [+ `--exclude-ids` cho ID đã exclude có xác nhận].
2. Mỗi ❌ NOT CITED → đúng 1 trong 3: thêm Scenario / thêm citation / Exclude chính thức (lý do cụ thể + xác nhận chủ dự án, ghi progress notes và §6) — không tự loại âm thầm.
3. Chạy lại; sang Bước 4 chỉ khi exit code = 0.
4. **Reverse pass — dò ref thiếu ở cấp Scenario** (sau exit 0): cột `Cited in` cho `ID → {SC đang cite}`; mỗi ID lấy 1-2 từ khóa → `Select-String` trong Given/When/Then/AC của mọi Scenario mọi Feature trong file → `{SC có nhắc}`. SC có nhắc mà không cite → chạy test (a)/(b) chiều ngược: Qua → thêm ID vào Source reference; Không qua → ghi 1 dòng lý do; lộ Scenario đáng có mà chưa viết → viết rồi chạy lại từ bước 1. Không chênh lệch → "Reverse pass: không tìm thấy ref thiếu".

### CV6 — Scenario Necessity Test (mỗi Alternate/Edge, trước khi ghi file)
Verify ĐỦ CẢ 2: (1) **Trigger độc lập** — trigger KHÔNG phải cùng 1 UI action/mechanism với Scenario khác, chỉ tái dùng ở state/thời điểm khác; (2) **Then chạm goal** — Then THỰC SỰ đổi/chặn/tiến triển goal-state của UC, không chỉ là ràng buộc thụ động của 1 cơ chế UI/input. **Fail CẢ 2** → KHÔNG tạo Scenario riêng; gộp thành Then/Output/AC bổ sung vào Scenario sở hữu cơ chế, ghi Source reference: `<ID>: [mô tả ngắn] (merged here — same mechanism as [Scenario gốc])` (mô tả ngắn vẫn đứng trước). Fail 1 trong 2 → giữ riêng.
| Case (LiveApp) | (1) Trigger độc lập? | (2) Then chạm goal? | Kết luận |
|---|---|---|---|
| Severity 3 vs severity 2 từ cùng 1 partial ASR | ✅ (nhóm luật khác) | ✅ (rung/không rung, banner khác) | Tách (Main + Alternate) |
| Banner tự tắt sau 5 s (cùng cơ chế banner) | ❌ | ❌ | Gộp vào AC của MAIN |
| Giới hạn tần số nháy ≤3 lần/giây (chỉ ràng buộc hiển thị viền) | ❌ | ❌ | Gộp vào AC |

### Red Flags (kiểm tra nhanh)
⚠️ Then > 3 clauses → thường có hidden branching (trừ khi đã qua test Pattern 3 và vô điều kiện) · ⚠️ Given của EDGE và EXCEPTION giống nhau → phân loại có thể sai · ⚠️ UC chỉ có MAIN → thiếu EXCEPTION · ⚠️ UC > 5 scenario → xem xét tách UC (ngưỡng cứng 13 theo check_srs).

## 🔀 Cross-UC Merge Check (bắt buộc, 1 lần/Feature, sau Review Checklist Pass, TRƯỚC Bước 4)
Ở Bước 1/2 việc gộp dựa trên Pre-condition/Trigger/Behavior dự kiến. Giờ Scenario đã viết xong: rà lại toàn bộ UC trong Feature để bắt case lẽ ra merge được hoặc xác nhận merge cũ còn đúng khi so Then thật. Dùng Given/When/Then (không dùng thuật ngữ Bước 1).

| Pattern | Given | When | Then | Cách merge |
|---|---|---|---|---|
| 1 | Giống nhau | Giống nhau | Giống hệt, luôn đi cùng nhau | 1 Scenario, nhiều dòng Then |
| 2 | Giống nhau | Khác nhau | Giống hệt, không Then nào khác phát sinh từ 1 When | Gộp bằng OR trong When |
| 3 | Chained Behavior | When chỉ là "Then của UC trước vừa xong", không actor/sự kiện mới | 1 mắt xích trong chuỗi behavior của UC to | Gộp vào Then của UC to, thêm 1 dòng Then |
| 4 | Khác nhau đúng 1 biến trạng thái (superset/subset) | Giống nhau | Then của 1 case = 1 bước bridge + toàn bộ Then case còn lại | Giữ 1 UC: Main + Alternate |
| 5 | Nhóm sub-req toàn điều kiện hủy/lỗi của process thuộc UC khác, không happy path riêng | Given = process đang chạy | Trigger = từng điều kiện hủy | Cancel + notify → KHÔNG tạo UC riêng, merge vào Exception của (các) UC sở hữu process, đúng phạm vi |

**Xác minh trước khi liệt kê candidate:** (1) Then giống 100%, không biến thể; (2) rà thêm UC/Scenario khác trong Feature (và nguồn khi cần) tìm case dùng chung When nhưng ra Then khác — có → không phải case merge (branching thật), không tự bịa điều kiện phân biệt.
**Pattern 3 — nhận diện:** test chẩn đoán "cái gì thực sự gây ra bước này?" (chỉ "bước trước vừa xong" → mắt xích, gộp; có actor/sự kiện/điều kiện mới → giữ tách). Gộp thành 1 UC khi đủ 4 điều kiện: (1) 1 trigger khởi đầu cho cả chuỗi; (2) không bước nào kích hoạt độc lập được; (3) cả chuỗi đặt tên được bằng đúng 1 cặp Action+Object; (4) điểm kết là hệ quả tự nhiên của cùng 1 mục tiêu. Không gộp khi 1 bước kích hoạt độc lập bằng trigger khác (giữ tách, nối bằng Dependency) hoặc đại diện mục đích khác. **Bắt buộc verify vô điều kiện:** bước phụ thuộc thêm điều kiện chưa có ở bước trước (vd chỉ phát khi không có audio khác) → là nhánh: tách Alternate/Exception với điều kiện trong Given. Then nhiều dòng do Chained Behavior hợp lệ không tính Red Flag.
**Pattern 4 — Bridge to Main:** When giống tuyệt đối; Given khác đúng 1 biến; Then 1 case = bridge + phần còn lại giống hệt. Không tách 2 UC — 1 Main + 1 Alternate; bên nào là Main theo rule Main/Alternate (path điển hình hơn), KHÔNG mặc định "Given đã sẵn sàng = Main". Then Alternate: `The SW shall [bridge action], then continue with the same [flow] as [Main SC ID]` — không chép lại. Verify: phần còn lại giống 100% (lệch dù nhỏ → 2 Alternate khác nhau); rà nguồn xác nhận không có case thứ 3 cần bridge khác.
**Pattern 5 — Pure Exception Cluster:** cụm toàn điều kiện hủy/lỗi/timeout của 1 process, Given luôn giả định process ĐANG chạy do UC khác sở hữu → không tạo UC riêng; merge từng item thành EXCEPTION của UC sở hữu. Xác định đúng phạm vi bằng nguyên văn nguồn (áp dụng chung hay chỉ 1 loại con); item áp dụng chung cho ≥2 UC sở hữu → 1 EXCEPTION **riêng ở mỗi UC** (Scenario ID gắn đúng 1 UC), dù Given/Then gần giống hệt.

**Bảng candidate:** `| # | Pattern | UC/Scenario ID gộp | Given | When | Then | Lý do merge |` — cột diễn giải khác nhau theo Pattern (1/2: Given chung, When = OR các trigger; 3: Given/When của UC to; 4: Given 2 case khác nhau, When giống nhau; 5: Given = process đang chạy, When = từng điều kiện hủy). Không có candidate → ghi "Không tìm thấy UC/Scenario nào đủ điều kiện merge theo 5 pattern trên".
**✅ Xác nhận (cả 5 pattern):** dừng chờ Confirm / Từ chối / Yêu cầu rà lại từng dòng — KHÔNG tự gộp, kể cả Pattern 3/4/5 trông "hiển nhiên". Confirm: P1/2 → gộp UC/Scenario (hợp nhất Description, Source reference, đổi ID nếu cần); P3 → xóa UC nhỏ, thêm dòng Then (+ Output + AC) vào UC to, gộp Source reference; P4 → gộp UC-B thành Alternate của UC-A, viết lại Then dạng bridge; P5 → thêm EXCEPTION vào (các) UC sở hữu, gộp Source reference. Xong → Bước 4.
