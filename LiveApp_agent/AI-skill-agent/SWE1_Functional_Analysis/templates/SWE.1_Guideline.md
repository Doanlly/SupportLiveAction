# Guideline for SWE.1 (LiveApp) — phần dùng cho SRS Section 1-3
Nguồn đầu vào = SRS nguồn của app (read-only); không có tài liệu khách hàng. Steps 5-7 (Dependency, Technical Feasibility, Environment Impact) thuộc các skill anh em / umbrella — xem cuối file.

# Step 1: Clarify System Context
Section 2 của SRS = bảng thực thể ngoài + giao diện (2.1), In/Out of Scope có mã nguồn (2.2), chế độ vận hành dạng bảng T-STM trích từ SRS nguồn §5.2 (2.3). Dùng `.claude/skills/system-context/SKILL.md`. Không sinh sơ đồ/ảnh.

# Step 2: Categorize requirement
Mỗi ID của SRS nguồn thuộc đúng 1 nhóm xử lý: **FR** (hành vi) → Use Case/Scenario; **BR/AC/C** (luật, tiêu chí nghiệm thu, ràng buộc cứng) → Scenario (Given/AC) và `Source reference`; **NFR** → Section 4 (skill NFR), nhưng con số của NFR được dùng làm căn cứ cho AC của scenario; **BG/RK/A/G** → thông tin; **Snn** → UI của Output/Input Data. Phân loại mơ hồ → `A-nnn`.

# Step 3: Classify requirement
## 3.1 Functional requirement
- Mọi FR-/BR-/AC-/C- thuộc nhóm chức năng trong phạm vi Function (theo `guideline/SWE1_Function_Registry.md` của umbrella) là đầu vào Section 3.
- Mục chung (tổng quan, nguyên tắc UX, bảng màu, ràng buộc kỹ thuật tổng) **không** trở thành Feature riêng; chúng đi vào Condition (3.1), Given hoặc AC của các Scenario liên quan.
## 3.2 Non-functional requirement
`NFR-*` thuộc Section 4 do skill `SWE1_Non-functional_Analysis` viết; skill này chỉ trích số liệu và cite `NFR-…` trong Source reference.

# Step 4: Specify requirement
## 4.1 Identify Feature
- Nhóm FR trong SRS nguồn (vd `FR-LIVE-005/006/007`) là ứng viên Feature — KHÔNG ánh xạ cứng 1:1. Nhiều FR mô tả cùng hành vi cốt lõi (cùng mục tiêu người dùng, cùng trạng thái dùng chung, tham chiếu chéo) được gộp thành 1 Feature.
- Quyết định gộp/tách được chốt TRƯỚC khi viết: liệt kê UC candidate từ dưới lên (theo mục tiêu người dùng, không theo từng FR), nhóm thành Feature, và **xác nhận với chủ dự án** trước Step 4.2 (Step 0 của skill).
- Tên Feature = tên nhóm trong registry (nếu đứng riêng) hoặc tên đại diện hành vi chung (nếu gộp). CamelCase tiếng Anh.
- Ví dụ gộp: `FR-LIVE-005` (tra từ cấm), `FR-LIVE-006` (cảnh báo theo mức) → Feature `GuardianAlert`; `FR-LIVE-007` (nhắc câu bắt buộc) là mục tiêu khác → Feature `MandatoryPhrase`.

## 4.2 Identify Use Case
- KHÔNG mặc định "mỗi FR = 1 UC". UC = 1 **User Goal** riêng biệt (xem `prompts/01_analyze.md`, User Goal Test). Hành vi hỗ trợ (hiển thị, quy tắc hiển thị, chuyển trạng thái, xử lý lỗi, đổi chế độ) gắn vào UC có sẵn như Flow/Rule.
- Đặt tên: `<Feature> – <Action> <Object> [Context]` (en dash).
- Description: `The SW shall <goal> whenever <trigger family>.`
- Ví dụ: `FR-LIVE-005/006` → UC "GuardianAlert – Alert on Prohibited Phrase": `The SW shall detect a prohibited phrase in the ASR partial/final text of a LIVE session and shall alert the user according to the phrase severity.`

## 4.3 Main Scenario
1. Main = luồng chuẩn (happy path) của UC: hành vi chính, đường thực thi danh định, loại trừ xử lý lỗi, điều kiện biên tạo kết quả xử lý khác, biến thể/độ lệch.
2. **Biên là phản chiếu trạng thái thụ động** (vd nút bị làm mờ ở min/max) không cần Edge riêng nếu bỏ dòng đó khỏi Then mà Then vẫn đầy đủ và đúng. Nếu bỏ dòng đó làm Then sai (giá trị ngừng đổi ở biên) → Edge riêng (Step 4.5 mục 7).
3. **Nhiều Main ngang hàng (Multiple Peer Main)** chỉ khi ≥2 candidate đều thỏa CẢ 3: (1) cùng mục tiêu, không phụ thuộc/mở rộng/biến thể trạng thái của nhau; (2) trigger là hành động người dùng trực tiếp thực hiện trên app (khác lối vào UI), không phải sự kiện hệ thống/bên ngoài và không phải điều kiện vận hành đặc biệt; (3) không đòi hỏi điều kiện hẹp hơn baseline của UC (chế độ đặc biệt, giá trị biên, lỗi). Thiếu 1 tiêu chí → Alternate của Main gần nhất. Đặt tên MAIN_001, 002... theo thứ tự trong SRS nguồn (số không hàm ý ưu tiên).
   - Ví dụ qualify: bắt đầu live từ nút "Bắt đầu" trên S09 vs từ S03 (nếu SRS nguồn nêu 2 lối vào cùng kết quả).
   - Ví dụ KHÔNG qualify: cảnh báo severity 2 vs severity 3 — trigger là sự kiện hệ thống (partial ASR) và điều kiện khác baseline (độ nghiêm trọng) → severity 3 là MAIN_001, severity 2 là ALTERNATE (độ lệch).
4. **Confirmation-Guarded Flow** (nới tiêu chí 1): khi SRS nguồn bắt buộc bước xác nhận giữa trigger và hành động (vd "Kết thúc live?" → Có/Không), 1-trigger-rule buộc ≥2 scenario ngang hàng: 1 Main hiển thị xác nhận + 1 Main cho mỗi lối thoát có căn cứ SRS nguồn (xác nhận/hủy). Các Main thoát phụ thuộc Main hiển thị qua Given ("confirmation dialog is displayed"). Lối thoát "trạng thái không đổi" (hủy) vẫn là Main, không phải Exception. Chỉ áp dụng cho cổng xác nhận. Lối thoát không có căn cứ SRS nguồn → `A-nnn` + nêu ở cổng UC.
5. **Toggle/setting do user chủ động đổi**: 2 chiều = 2 User Goal = 2 UC khi Then khác nhau (không gộp thành 1 UC "Manage ... State" — nhãn container không phải User Goal).
6. Tên Scenario: `<Action/State> <Object> [Context]`, vd "Alert on Severity 3 Phrase".
7. **Given** (mô tả trạng thái trước trigger): gồm chế độ vận hành, tính sẵn sàng của feature, nguồn trigger sẵn sàng, dữ liệu/trạng thái cần có. Không mô tả hành vi, không rẽ nhánh IF/ELSE (cho phép tiền điều kiện tuyển "A, HOẶC (B VÀ C)" — cấm là phân nhánh HÀNH VI), quan sát được và kiểm thử được, tránh từ mơ hồ ("properly", "normally").
8. **When**: đúng 1 trigger; chủ thể `The user`/`The system`. Nhiều hành động con nối bằng "and"/"while"/"during" → gộp thành 1 hành động logic duy nhất (bước chọn/nhập trước đó chuyển sang Given/Input Data). Nhiều cơ chế tương đương cho CÙNG 1 hành động logic → ưu tiên 1 hành động logic duy nhất; cần nêu từng cơ chế thì dùng `OR` (ngoại lệ hợp lệ). Sai: `The user enters a valid script and taps "Tiền kiểm"`. Đúng: `The user starts the pre-live check` hoặc `The user pauses the teleprompter via the on-screen button OR via the on-screen gesture` (2 cơ chế trên cùng màn hình, cùng Then). Tai nghe/remote BT (`FR-LIVE-012`) có tiền điều kiện riêng (đã ghép đôi) → scenario riêng, không OR.
9. **Then**: tuyến tính, tuần tự, hành động rõ ràng, kết quả quan sát được. CẤM IF/ELSE, luồng thay thế, xử lý lỗi, điều kiện biên. Sai: "If a prohibited phrase is found, alert; else do nothing". Đúng: "The SW shall flash the screen border red / The SW shall display the banner ...".

## 4.4 Alternate Scenario
- Alternate = **đường khác → cùng kết quả thành công**: hệ thống vẫn hoạt động, KHÔNG lỗi, KHÔNG fallback/phục hồi. Công thức: Main + đúng 1 độ lệch hợp lệ.
- Nhận diện: tìm trong SRS nguồn các mẫu "nếu … thì … ngược lại", "tùy theo", "trong trường hợp (vẫn là thao tác hợp lệ)", "khi … nhưng …". Phân loại: dữ liệu/đầu vào hợp lệ khác, trạng thái hệ thống không-lỗi khác, dữ liệu có sẵn khác → Alternate; điều kiện biên → Edge; lỗi/không hợp lệ → Exception.
- **Scenario Separation Rule (Alternate & Edge):** nếu SRS nguồn KHÔNG có tín hiệu biến thể/biên rõ ràng (nếu, tùy theo, ngược lại, đúng bằng, ≥, ≤...) và scenario riêng chỉ dựa trên suy luận (kiến thức miền, thực hành tốt, phủ test giả định) → KHÔNG tự tạo Scenario ID; chỉ tạo khi chủ dự án xác nhận ở cổng UC, ghi `A-nnn` + `⚠️ Not yet confirmed`.
- Given: dùng lại mọi tiền điều kiện của Main + thêm ĐÚNG 1 điều kiện lệch. When: cùng trigger với Main, hoặc trigger khác hợp lệ cùng mục tiêu. Then: hành vi KHÁC Main nhưng vẫn thành công, tuyến tính; cấm lỗi/fallback/IF-ELSE/degraded.
- Ví dụ: Main = cảnh báo severity 3 → Alternate "Suppress Repeated Alert Within 10 Seconds" (Given thêm "an alert for the same term was shown less than 10 seconds ago", Then "The SW shall not show a new alert for that term") — căn cứ `FR-LIVE-005` ("không báo lặp cùng mục trong 10 giây").

## 4.5 Edge Scenario
- Edge = **điều kiện biên → vẫn thành công**: cùng mục tiêu với Main, nhưng đầu vào/trạng thái/thời gian ở ngưỡng; có thể hành xử khác do ràng buộc.
- Tín hiệu trong SRS nguồn: min/max, ≥/≤ ngưỡng, "đúng bằng", giới hạn/dung lượng, timeout/thời lượng ngưỡng. Phân loại: min/max, ngưỡng chính xác, giới hạn dung lượng, biên thời gian → Edge; dữ liệu hợp lệ khác (không phải biên) → Alternate; không hợp lệ → Exception.
- Biên phải: xác định rõ, đo được, có căn cứ SRS nguồn hoặc ràng buộc hệ thống.
- Given = Main + đúng 1 điều kiện biên. When = cùng trigger (KHÔNG đưa luồng khác). Then = hành vi tại biên, đo được, kiểm thử được; cấm lỗi/fallback/trạng thái không hợp lệ/IF-ELSE.
- 7. **Boundary Check bắt buộc** mỗi khi xuất hiện ngưỡng số:
  - 7.1 *Ngưỡng thời gian*: tại ĐÚNG giá trị biên có kết quả mơ hồ giữa 2 kết quả hợp lệ mà SRS nguồn không nói thuộc bên nào? Có → Edge (Technical Feasibility UNKNOWN, đề xuất 1 cách diễn giải theo câu chữ nguồn, ghi A-nnn/Q-spec). Không (chạm ngưỡng chính là trigger, không có kết quả thứ hai) → không phải Edge. Trước khi thêm Edge: viết Then ứng viên và so với Then của Main — giống hệt → không phải Edge.
  - 7.2 *Ngưỡng giá trị/trạng thái (min/max)*: nếu biên chỉ thêm 1 dòng phản chiếu trạng thái thụ động vào Then, so Then từng dòng với Main: giống trừ 1 dòng phản chiếu → KHÔNG phải Edge, thêm dòng đó vào Main. Khác thực chất (giá trị ngừng đổi ở biên; có đường phục hồi/thông báo khác) → Edge riêng.
- Ví dụ Edge LiveApp: cụm 1 âm tiết chỉ khớp chính xác (`BR-007`) — Then: "The SW shall not raise an alert" khi từ gần giống lệch 1 ký tự; ngưỡng "≥3 âm tiết mới khớp không dấu"/"≥4 mới fuzzy" cũng là Edge. Ngưỡng 80% âm tiết của `FR-LIVE-007` là Edge nếu SRS nguồn nêu kết quả khác ở đúng 80%.

## 4.6 Exception Scenario
- Exception = **lỗi/thất bại/không hợp lệ → phản ứng có kiểm soát**: SW không đạt mục tiêu chính trực tiếp; phải xử lý an toàn, dự đoán được (từ chối, thông báo, thử lại/fallback, chuyển sang trạng thái an toàn).
- Tín hiệu: "lỗi", "không khả dụng", "không hợp lệ", "từ chối/bỏ qua/chặn", "timeout", "mất kết nối", "không được phép". Phân loại: đầu vào/dữ liệu không hợp lệ, tài nguyên không khả dụng (dịch vụ/dữ liệu/thiết bị), trạng thái lỗi hệ thống, timeout/không hoàn tất → Exception; dữ liệu hợp lệ khác → Alternate; biên → Edge.
- Rà tuần tự **SW → State → External → HW** để tìm nguồn lỗi (SW: lỗi logic/dữ liệu/quota; State: trạng thái phiên không cho phép (ví dụ `PAUSED_INTERRUPTED`); External: ASR, mạng, Supabase, Play Billing, tai nghe BT; HW: micro, loa, pin, nhiệt). Category chỉ được ghi `None.` khi đã rà đủ 4 lớp và nêu lý do.
- Given = tiền điều kiện chuẩn + đúng 1 điều kiện lỗi. When = cùng trigger với Main hoặc hệ thống cố gắng thao tác tương tự. Then = phản ứng xử lý tường minh, quan sát được, an toàn; CẤM hành vi chưa định nghĩa, lỗi âm thầm, trộn với luồng bình thường.
- **Timeout-based Exception — mẫu When dùng lại**: khi Exception xảy ra do KHÔNG nhận xác nhận/phản hồi trong khung thời gian, KHÔNG đặt điều kiện timeout vào Given (Given giữ như Main); dùng: `When: [Actor/System] performs [trigger], and confirmation that [expected outcome] is not received within [threshold] afterward`. Ví dụ: `The system starts listening, and confirmation that the first ASR result is received is not received within 5 seconds afterward` (số 5 s do `A-nnn` nếu nguồn không nêu).
- Ví dụ: `FR-LIVE-004` — ASR lỗi ≥3 lần/60 giây → chuyển `FALLBACK`: Given "The session is in LIVE state"; When "The system detects 3 or more ASR errors within 60 seconds"; Then "The SW shall pause the Guardian / The SW shall suggest the fallback scroll mode".
- `FR` loại "Won't"/ràng buộc cấm (vd FR-PAY-003) không viết Main; viết Exception/Inspection (không có điều hướng bị cấm) hoặc nêu ở 2.2 Out of Scope + §6.

# Steps 5-7 (không thuộc skill này)
- Step 5 Dependency → skill `SWE1_Dependency_Analysis` (field `Dependency`; mặc định `T.B.D` khi skill này viết).
- Step 6 Technical Feasibility → skill này ghi giá trị sơ bộ; kiểm chứng sâu theo guideline umbrella.
- Step 7 Operating Environment Impact → skill `SWE1_Environment_Impact_Analysis` (Section 5).
