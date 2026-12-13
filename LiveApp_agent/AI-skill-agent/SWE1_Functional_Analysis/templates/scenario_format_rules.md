# Scenario Output Format Rules (LiveApp)
Áp dụng cho mọi Scenario của SRS `LD_SWE1_<Function>_SRS.md`. File này override ví dụ định dạng cụ thể trong `prompts/03_scenario.md` nếu có xung đột. Tương thích `SWE1_Requirements_Analysis/template` và checker `check_srs.py`.

> Nguyên tắc nền (thay cho "No Fabrication" của bản gốc): **sự kiện đến từ SRS nguồn** (`FR-/NFR-/BR-/AC-/C-/Snn`). Thứ agent phải tự suy ra thì viết **cụ thể** và ghi `ASSUMPTION A-nnn` (+ mã Q) trong QA Log, dán `⚠️ Not yet confirmed (Qn)` dưới bảng. **Không bao giờ** để Then / Output Data / Acceptance Criteria là `T.B.D`. `T.B.D` chỉ dành cho quyết định sản phẩm của chủ dự án (Q-prod) và các field Dependency/Interfaces theo mục 7.

## 0. Ngôn ngữ và thuật ngữ nội bộ
- Câu chuẩn tắc (Given/When/Then, Acceptance Criteria, Description của UC, tên Condition, tên UC) = tiếng Anh. Chuỗi UI, từ cấm, câu bắt buộc = trích **nguyên văn tiếng Việt** từ SRS nguồn, trong dấu nháy kép. Giải thích/ghi chú/lý do `None.` = tiếng Việt. Ngày ISO `YYYY-MM-DD`.
- KHÔNG lộ tên rule nội bộ của skill (CV5, CV6, Pattern 3, Split Check...) trong file SRS. Khi trình bày với chủ dự án, nói bằng ngôn ngữ nghiệp vụ trước, đặt tên rule trong ngoặc.

## 1. Table Structure
- Mỗi Scenario = 1 bảng hợp nhất 3 cột `| Field | Subfield | Content |` + dòng `| --- | --- | --- |`. Field chỉ hiện ở dòng đầu của nhóm (các dòng sau để trống).
- Field chuẩn (thứ tự): ID, Type (`Functional`), Product Variant (`Common|Free|Pro`), Status (`Draft`), Description (Given/When/Then), Input Data (State/Audio/UI/Data), Output Data (State/Audio/UI/Data), Acceptance Criteria, Verification, Dependency, Priority, Operating mode, Technical Feasibility, Source reference, Interfaces. Không có field "Screens" riêng — màn hình nằm ở category UI (mục 2). App không có video → không dùng category Video.
- Mỗi subfield/category là **1 dòng riêng** — không gộp State/Audio/UI/Data vào 1 dòng bằng `<br>`, dù giá trị chỉ là `Any`.
- `<br>` **chỉ** dùng để xuống dòng trong CÙNG 1 ô khi 1 subfield có nhiều item (nhiều AC, 2 giá trị cùng Data). Không nối bằng `;` hay `/`.
- Given nhiều điều kiện: mỗi điều kiện 1 dòng trong cùng ô, đặt `<br>` NGAY TRƯỚC `AND` (điều kiện đầu không có AND): `The session is in LIVE state <br>AND the effective rules are loaded <br>AND ...`. Áp dụng cho cả 4 loại scenario.
- Khối UC (ngoài bảng): dòng `ID: LD_<Feature>_UC_nnn<br>` kết thúc bằng `<br>` trước dòng `Description:` (nếu không Markdown gộp 2 dòng).
- Ghi chú dưới bảng (thứ tự): `⚠️ Not yet confirmed (Qn): ...` → `Business Rule: ...` → `Retired ID: ...`.

Đúng:
```
| Input Data | State | Session state = LIVE |
| | Audio | Microphone active; ASR partial text contains the phrase |
| | UI | Screen = S10 (Live Mode) |
| | Data | Matched term severity = 3 |
```
Sai (gộp category): `| Input Data | State = Any<br>Audio = Any<br>UI = Any | |`

## 2. Input Data và Output Data
- **State** = tình trạng vận hành/chế độ/cấu hình đang có, tập giá trị hữu hạn, quan sát được ở mọi thời điểm (VD `Session state = LIVE`, `Guardian state = Listening`, `Microphone permission = Granted`, `Network = Offline`).
- **Data** = tham số/nội dung/thông tin ngoài/kết quả xử lý của 1 thao tác (VD `Matched term severity = 3`, `Replacement phrase = "hỗ trợ cải thiện"`, `Script length = 1200 words`, `Match result = Matched`).
- Quick test: State = "hệ thống đang ở trạng thái gì?"; Data = "hệ thống đang xử lý/vừa tạo giá trị gì?".
- Cùng 1 đại lượng có thể là State hoặc Data theo vai trò → khi có nguy cơ nhầm trong CÙNG scenario, đặt tên `Current [X]` (State) vs `Target [X]` (Data). Nếu đại lượng chỉ có 1 vai trò → giữ tên tự nhiên, không ép tiền tố. Không xác định được State hay Data → ghi giả định A-nnn (hoặc hỏi nếu ảnh hưởng hành vi), KHÔNG đoán thầm.
- Default token KHÔNG đối xứng: Input không áp dụng/không phân nhánh theo → `Any`. Output không có giá trị thật hoặc không đổi so với Input **của chính bảng này** → `Unchanged` (mọi category).
- **UI** (gồm cả hiển thị và phản hồi xúc giác — rung): giá trị thật viết theo pattern `Screen = Snn (tên màn hình)` với mã và tên lấy từ bảng màn hình S01..S14 của SRS nguồn (VD `Screen = S10 (Live Mode)`). Input UI: trigger xảy ra ở mọi màn hình → `Any`. Output UI: màn không đổi → `Unchanged` (không viết "Screen = Unchanged"). Thành phần giao diện (banner, viền, thẻ, rung) ghi thêm dòng `[Tên] = [giá trị]` cùng ô, kèm token màu/thời lượng/tần số đúng SRS nguồn (`#DC2626`, 3 s, ≤3 lần/giây, rung 200 ms). Chuỗi hiển thị lấy NGUYÊN VĂN từ SRS nguồn. Nguồn không có màn/thành phần khớp → dùng tên mô tả tự đặt, KHÔNG bịa mã Snn, ghi A-nnn.
- Popup/overlay trên màn nền: Input UI chỉ nêu màn nền nếu thật sự là điều kiện trigger, không nêu trạng thái ẩn của popup; Output UI chỉ nêu popup, không nhắc "màn nền không đổi". Không gắn nhãn "(Normal state)" cho Screen.
- Output "Unchanged" luôn so với Input trong CÙNG bảng. Chỉ viết giá trị tuyệt đối khi nó thật sự đổi hoặc Input không có giá trị để so.
- Input Data chỉ phản ánh dữ liệu mà logic **thật sự đọc/phân nhánh theo**, không phải tiền đề chung của UC (đó là Given/Condition). NHƯNG điều kiện Given **khác baseline** (lý do phân biệt scenario này với scenario khác trong UC, VD "an alert for the same term was shown less than 10 seconds ago") BẮT BUỘC có trong Input Data.
- Given tham chiếu Condition ghép nhiều sự kiện bằng "and": giữ nguyên Condition ở 3.1 nhưng khi map sang Input phải tách từng sự kiện con và phân loại State/Data riêng (xem Cross-Scenario Matrix ở `03_scenario.md`).
- Input Data → Data khi chỉ có trigger, không payload → `Any` (không để trống, không bịa payload).
- Audio (micro/ASR/âm báo): nếu có đầu ra đang phát thì ghi nguồn: `Audio output = TTS prompt` thay vì "Play" trần; không có → Input `Stop/Pause/Any`, Output `Stop/Pause/Unchanged`.
- Giá trị viết bằng ngôn ngữ phần mềm dễ hiểu; tránh `active/unselected/None`. Không viết kiểu định danh code (button id, tên class).
- Naming biến: ngôn ngữ tự nhiên có dấu cách (`Guardian alert state`, KHÔNG `GuardianAlertState`). Chỉ thêm tiền tố ngữ cảnh khi thuật ngữ chung dễ nhầm giữa các feature ("Playback State" → "Reminder card state"). AC phải dùng **đúng tên** đã dùng ở Output Data.
- Output Data không lặp category hành động của Input ("Key action performed = Short press" → Output phải là kết quả: "Assigned action = Executed").
- Output Data bắt buộc map đủ với Then (mỗi kết quả Then nêu có ≥1 Output item đúng category). Atomic idea trong Given/When/Then không map được vào Input/Output nào → bổ sung Input/Output; muốn bỏ idea khỏi G/W/T thì phải báo chủ dự án trước.

## 3. Then
| Mục | Trả lời | Pattern |
|---|---|---|
| Then | SW phải làm gì | Verb + Object: `The SW shall [action] [object]` |
| Output Data | SW tạo ra dữ liệu/trạng thái gì | `[Name] = [value/state]` |
- Then = hành vi chính, ngắn gọn, không lặp nội dung Output Data (không viết "set state to X" nếu Output đã có State = X), không liệt kê bước nội bộ.
- Tuyến tính: không IF/ELSE, không rẽ nhánh, không xử lý lỗi (Main/Alternate/Edge); Exception mô tả lỗi và phản ứng của SW. Chi tiết theo `templates/SWE.1_Guideline.md` mục 4.
- Cơ chế còn là quyết định sản phẩm (Q-prod) → viết chung ("provide an indication that ...") thay vì chỉ đích danh cơ chế.
- IF ẩn (mục 15) phải được quét trước khi trình bày scenario.

## 4. Acceptance Criteria
- Mỗi Output Data item ↔ 1 AC (1:1): không gộp nhiều Output vào 1 câu, không bỏ sót.
- Output "Unchanged": chỉ miễn AC khi nghĩa là "category không có giá trị thật" (VD Audio khi scenario không liên quan âm). Nghĩa "có giá trị thật nhưng không đổi" → vẫn cần 1 AC invariant ("Guardian state shall remain Listening").
- Câu tự nhiên, dạng KHẲNG ĐỊNH, bám Output ("The banner shall remain visible for 5 seconds"), không phủ định đánh đố ("No audio shall remain...").
- Con số: lấy theo thứ tự (1) SRS nguồn (AC-/NFR-/FR- có số; khớp tuyệt đối), (2) NFR của chính Function (`NFR-PERF-001`), (3) tự đề xuất 1 con số cụ thể có căn cứ → ghi `ASSUMPTION A-nnn` + `⚠️ Not yet confirmed (Qn)`. Không bao giờ viết `[TBD] ms`.
- Pattern thời gian: `shall ... within N ms (p95) after [trigger]`. Nhiều AC → đánh số `1.` `2.` ngăn bằng `<br>`.
- Không nêu mã màn/nút/chuỗi hiển thị khi cơ chế hiển thị còn là Q-prod.

## 5. Quy trình ghi file
- Trình bày Scenario trong chat → xin confirm → CHỈ SAU confirm mới ghi vào file (mặc định confirm theo UC; chủ dự án có thể chọn theo từng scenario). Sửa theo yêu cầu → trình bày lại → confirm lại.
- Scenario phát sinh câu hỏi/giả định mới → trình bày CÙNG LÚC với Scenario; sau confirm append vào QA Log rồi ghi Scenario trong cùng lượt ghi.

## 6. Giải thích tiếng Việt sau mỗi Scenario (trong chat)
Sau mỗi bảng: tình huống thực tế, vì sao phân loại Main/Alternate/Edge/Exception, lý do các field quan trọng (Given/Then/Input-Output/AC), điểm mở (A-nnn/Q-code). Phần này nằm ở chat, không chép vào file (file chỉ có dòng `⚠️ Not yet confirmed`).

## 7. Dependency, Technical Feasibility, Priority, Verification, Operating mode
- **Dependency**: mặc định `T.B.D` — field do skill `SWE1_Dependency_Analysis` điền (ID scenario/NFR đầy đủ hoặc `None`). Nếu skill đó chưa chạy khi hoàn tất Function: điền theo quy tắc Given↔Then (Given của scenario này dựa vào Then/Output của scenario nào) hoặc `None`, và ghi chú. Dependency chỉ trỏ ID tồn tại (checker `W-DEP`).
- **Technical Feasibility**: viết giá trị sơ bộ theo umbrella: `FEASIBLE — <lý do>` / `UNKNOWN — <điều chưa biết + Q-code>` / `INFEASIBLE — <lý do>` (kiến thức Android/Kotlin; ràng buộc đã biết C-3, ASR on-device không bảo đảm mọi máy).
- **Priority**: `Critical|High|Medium|Low`; mặc định `High`; `Critical` cho tuân thủ/lõi Live (PHẢI + MVP + liên quan C-1..C-4/BR-004/Guardian); `Medium/Low` cho biến thể/biên ít gặp. Ghi lý do ở chat.
- **Verification**: `Test|Analysis|Inspection|Demonstration`. **Operating mode**: `Normal|Degraded|Offline|Recovery` theo Section 2.3.

## 8. Source reference (thay "SYS.2 reference")
- Mỗi ID kèm mô tả ngắn **cụ thể** (không ghi ID trần): `FR-LIVE-006: cảnh báo severity 3<br>AC-LIVE-006: ≤300 ms (p95)`. Mỗi ID 1 dòng, ngăn bằng `<br>`. Mô tả lấy từ SRS nguồn đã đọc, không bịa. Ít nhất 1 mã thật; hành vi tự suy ra → ghi thêm `ASSUMPTION A-nnn`.
- ID multicase (tách sub-case ở Step 1): bắt buộc marker `(case N of M)` ngay sau ID hoặc cuối mô tả, trong đúng đoạn của ID đó. Thiếu marker → coverage tool báo PARTIAL/NOT CITED.
- Câu trong Scenario trích bảng dùng chung (VD "per Appendix A seed dictionary") → gắn kèm ID chứa bảng đó ngay trong cụm trích dẫn, ở MỌI field nhắc tới bảng (bổ sung, không thay thế Source reference).
- Nhiều ID trong 1 field không tự nó là dấu gộp sai — miễn Then vẫn là 1 chuỗi hệ quả của đúng 1 trigger.
- Mỗi ID phải qua đúng 1 trong 2 test, chạy **2 chiều**: (a) nội dung ID được thể hiện bằng 1 điều kiện cụ thể trong Given của chính scenario (xóa câu Given đó thì Given sai/thiếu); (b) có ≥1 dòng Then/AC tương ứng trực tiếp. Không qua (a)/(b) → không thêm vào reference của scenario này ("cùng màn hình" không đủ). Chiều ngược: Given/Then/AC thỏa (a)/(b) với ID nào thì ID đó BẮT BUỘC có trong ref của chính scenario, kể cả đã trích ở nơi khác (coverage tool chỉ kiểm "ít nhất 1 lần").

## 9. Tool ghi/sửa Scenario — `tools/write_scenario_field.py`
Dùng khi ghi/sửa Scenario vào file SRS **đã có nội dung** (không dùng Read+Edit để khỏi đọc lại file lớn). 3 mode: `update` (thay cả block; `--content-file` phải chứa đủ cả dòng `⚠️` cần giữ), `append --after <ID>` (chèn scenario/UC mới), `patch-field --field <tên> [--subfield State|Audio|UI|Data]` (sửa 1 dòng). Thêm `--dry-run` để kiểm tra trước.

| Tình huống | Dùng tool? | Mode |
|---|---|---|
| Ghi scenario thứ 2+ trong UC đã có (Step 3) | Có | append |
| Append Feature/UC mới vào file đã có (Step 4) | Có | append |
| Resolve A-nnn/Q (Step 5, L1/L2) | Có | patch-field (update nếu đổi nhiều field) |
| File SRS mới hoàn toàn | Không | Write cả file 1 lần |
| L4 Invalidate (đổi cấu trúc) | Không | chạy lại Step 1/2 |
| Sửa QA Log / progress notes | Không | Read/Edit trực tiếp |

Bắt buộc `Select-String -Pattern "<ID>" -Path <file>` (đếm) TRƯỚC khi ghi: `append` (ID mới) kỳ vọng 0; `update`/`patch-field` kỳ vọng đúng 1 (≥2 = ID trùng, dừng xử lý). Tool từ chối chạy nếu ID trùng. Sau khi ghi: đếm lại + `check_srs.py`.

## 10. Ví dụ tham chiếu
### Ví dụ A — Main, nhiều category cùng đổi (rút gọn từ sample)
| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| Description | Given | The session is in LIVE state <br>AND the effective rules contain the severity 3 term "trị dứt điểm" |
| | When | The system receives an ASR partial result containing "trị dứt điểm" |
| | Then | The SW shall flash the screen border red<br>The SW shall vibrate the device<br>The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện" |
| Input Data | State | Session state = LIVE<br>Guardian state = Listening |
| | UI | Screen = S10 (Live Mode) |
| Output Data | State | Guardian state = Alerting (severity 3) |
| | UI | Red border `#DC2626` flashing for 3 seconds, no more than 3 times per second<br>Vibration = 200 ms<br>Banner shown for 5 seconds |
Điểm minh họa: Given chứa đúng điều kiện phân biệt (term severity 3) và Input Data lặp nó ở Data; State vs Data tách đúng; UI có 3 fact riêng → AC có 3 mục tương ứng (đúng 1:1); rung ghi ở UI.

### Ví dụ B — Given phải nhất quán với Input Data
Given nói "reminder card đã hiển thị nhưng chưa được đọc" thì Input State phải là `Mandatory phrase status = reminded`, không phải `missed`. Hai nơi mô tả cùng 1 sự thật bằng cùng 1 giá trị.

## 11. Given — Domain-Invariant Precondition
Tiền đề bắt buộc của cả domain (VD `The session is in LIVE state` cho mọi scenario Guardian) phải luôn có trong Given dù SRS nguồn không lặp lại từng FR. Ngoại lệ: chính scenario mô tả sự phủ định/vi phạm tiền đề đó (Exception "ASR lỗi ≥3 lần/60 s") — Given nêu failure condition, không ghi cả hai vế mâu thuẫn. Đây là tiền đề cấu trúc hiển nhiên, khác với bịa cơ chế (timeout/retry) — loại sau phải là A-nnn.

## 12. When — gộp quá trình
Hai loại gộp: **A** — SW tự thực hiện tuần tự nhiều bước nội bộ sau 1 sự kiện: When = trigger khởi đầu. **B** — user nhập/chọn rồi mới xác nhận: When = hành động XÁC NHẬN cuối; các bước chọn/nhập trước chuyển thành Given ("selection đã tồn tại") hoặc Input Data. When luôn đúng 1 hành động/sự kiện; sau đó chạy self-check mục 15.

## 13. Output UI khi đã gộp quá trình
Chỉ ghi màn hình/trạng thái CUỐI CÙNG; màn trung gian cần verify riêng → tách Scenario riêng.

## 14. Range/format giá trị nhập
Nếu Source reference hoặc Given nêu range/format hợp lệ (độ dài tối thiểu 3 âm tiết, ngưỡng 80% âm tiết, giới hạn kịch bản), mọi field nhắc giá trị đó (Given/When/Then/AC/Input/Output) ghi range ngắn trong ngoặc ở LẦN ĐẦU field đó nhắc tới; nhắc lại sau trong cùng field không cần lặp. Nguồn không nêu → không bịa; cần thì A-nnn.

## 15. Then — phát hiện IF ẩn (self-check bắt buộc trước khi trình bày)
1. Quét cụm: `when/once/if X becomes Y`, `to the opposite state`, `depending on`, `according to whether`, `based on the current state`, `otherwise`, `in case of`, `respectively`, `whichever applies`, "khi X chuyển sang Y", "tùy theo", "ngược lại".
2. Test 2-outcome: cùng 1 trigger từ 2 state đầu khác nhau cho 2 kết quả khác nhau (field xuất hiện/biến mất, không chỉ đổi giá trị)? Có → KHÔNG phải 1 Scenario tuyến tính.
3. Tách theo chiều: mỗi chiều ≥1 scenario riêng, When nêu đích danh chiều chuyển (`...from OFF to ON`), Given ghim state đầu. Chỉ tách chiều có căn cứ trong SRS nguồn.
4. Quyết định 1 hay 2 UC thuộc Step 2 (toggle setting user chủ động đổi = 2 UC khi Then khác nhau; hiển thị phụ thuộc state = Scenario của UC hiển thị). Phát hiện ở Step 3 → quay lại Step 2, không tự tách UC.

## 16. When — chủ thể bắt buộc
`When: [Actor/System] performs/receives/detects [single event]`. Trigger do user → `The user ...` (VD `The user taps "Bắt đầu live"`). Trigger không do user (state change, timeout, ASR event, lỗi, thiết bị ngoài) → `The system ...` (VD `The system detects 3 or more ASR errors within 60 seconds`). Cấm câu không chủ thể ("An ASR error occurs ..."). Khó viết theo pattern/mơ hồ → ghi A-nnn và nêu ở cổng xác nhận.

## 17. Nhiều cơ chế kích hoạt (khác biệt có chủ đích với umbrella)
Nhiều cơ chế kích hoạt cho CÙNG Then/Output và không có điều kiện môi trường riêng (nút trên màn hình, gesture) → gộp 1 scenario; When = 1 hành động logic duy nhất (`The user pauses the teleprompter`), cơ chế cụ thể nêu ở Input Data/Source reference; chỉ khi cần nêu từng cơ chế mới dùng `OR` giữa các cơ chế tương đương của CÙNG 1 hành động (ngoại lệ hợp lệ của check W1). Không bao giờ nối 2+ hành động tuần tự bằng AND/while/during. Cơ chế có tiền điều kiện môi trường riêng (tai nghe/remote BT đã ghép đôi, phím âm lượng chỉ khi bật tùy chọn — `FR-LIVE-012`) → giữ scenario riêng (Given khác nhau). Guideline umbrella yêu cầu tách theo mọi cơ chế khác nhau; khác biệt được ghi ở `ADAPTATION_REPORT.md`.
