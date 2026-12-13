# Bước 1: Phân tích Requirement (SRS nguồn → SWE.1) (LiveApp)

## Nhiệm vụ
Đọc TOÀN BỘ ID thuộc Feature đang xử lý (theo Feature Overview đã confirm ở Bước 0), extract mọi sub-requirement để chuẩn bị tạo UseCase. CHƯA tạo UseCase ở bước này.

## Input
SRS nguồn (đã đọc ở Bước 0); Feature và danh sách ID của Feature; QA Log; UC Index các Feature trước (nếu có).

## Cross-Feature Check (bắt buộc, chỉ khi không phải Feature đầu tiên của Function)
**Chiều 1 — Continuation (sub-req của Feature mới có thừa/đặt sai chỗ không):** đọc UC Index các Feature trước (ưu tiên từ file SRS đã ghi). Với mỗi sub-requirement, áp test Pattern 3 ("cái gì thực sự gây ra sub-req này?") — chỉ là hệ quả tiếp nối của 1 UC đã có (không actor/trigger/điều kiện mới) → candidate continuation. Ranh giới Feature là cách tổ chức tài liệu, KHÔNG chặn chuỗi nhân-quả thật. Không có → ghi "Không phát hiện continuation".

| # | Sub-req ID (Feature mới) | UC cũ liên quan | Vì sao là continuation | Đề xuất |
|---|---|---|---|---|
| 1 | FR-... | LD_..._UC_001 | chỉ hệ quả, không actor/trigger mới | Merge vào UC cũ |

Xác nhận TỪNG dòng, KHÔNG tự merge: **Confirm** → loại khỏi Feature mới, ghi progress notes; soạn cập nhật UC cũ (Then/Output Data/AC/Source reference) → preview → confirm riêng → ghi bằng `write_scenario_field.py --mode update/patch-field`. **Confirm kèm điều kiện thêm** (hệ quả chỉ xảy ra khi có điều kiện mà Scenario cũ không có) → KHÔNG nhét vào Then cũ (tạo IF ẩn, `scenario_format_rules.md` mục 15) → tạo 1 ALTERNATE MỚI của UC cũ sở hữu trigger (Given = baseline cũ + điều kiện mới), ghi bằng `--mode append --after <SC cũ>`. **Từ chối** → giữ ở Feature mới như UC độc lập (có thể thêm Dependency trỏ UC cũ).

**Chiều 2 — Forward Consequence (Feature trước tạo hệ quả mà Feature mới thiếu?):** với mỗi UC/trigger/state-change đã confirm ở Feature trước, hỏi "có hệ quả mà Feature này LẼ RA phải phản ánh (cùng miền/shared state) nhưng SRS nguồn không nhắc?" Chỉ ghi candidate khi có căn cứ suy luận rõ từ state/data đã confirm; không bịa. Bảng: `| # | UC/trigger (Feature trước) | Hệ quả nghi thiếu | Căn cứ suy luận | Đề xuất |`. Confirm → thêm vào SUB-REQUIREMENTS như hạng mục "phát sinh từ Forward Consequence" (ghi _(Suy luận từ: UC_ID)_, kèm `A-nnn` trong QA Log). Từ chối → ghi "Đã xét, không áp dụng".

## Quy tắc
- Nguồn chính = các ID của Feature trong SRS nguồn. Cross-reference ID/mục khác → ghi _(Ref: FR-xxx / §n)_; không merge cross-section, không tạo Feature riêng cho phần tham chiếu.
- Mục chỉ mô tả trạng thái cố định "luôn đúng" (không ai/cái gì làm đổi) và đã có NFR tương ứng → đề xuất không tạo Feature/UC riêng (NFR thuộc Section 4); ghi lý do vào progress notes, chờ confirm.
- NFR liên quan (`NFR-PERF-001`...) → tham chiếu khi phân tích Trigger/Edge/Exception và khi chọn con số cho AC; ghi _(Ref: NFR-xxx)_.
- Trạng thái phiên (§5.2: `DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE`) và bảng màn hình S01..S14 của SRS nguồn thay cho file transition/screen khách hàng: dùng làm gợi ý tìm **ID nguồn** quy định điều kiện/biên/nhánh kết quả; khi cite, cite ID (FR-/BR-/AC-/C-) hoặc `§5.2`/`Snn`. Điều kiện thấy ở §5.2 mà không tìm được ID chi phối → vẫn dùng được nhưng ghi `A-nnn` (không coi như fact).
- Suy luận không có trong nguồn → ghi _(Suy luận từ: [căn cứ])_ + `A-nnn` trong QA Log. Thông tin còn thiếu: chọn phương án khuyến nghị cụ thể, ghi `A-nnn` + `Q-spec/Q-beh`; quyết định sản phẩm MỚI của chủ dự án → `Q-prod-nn`, giữ `T.B.D`, không chặn. Các câu Phụ lục D đã trả lời (giá tham số X1 = Pro tháng/X2 = Pro năm, Kotlin, từ điển do AI, không luật sư, API sàn tự tìm + miễn phí; `_COMMON/LIVEAPP_PROFILE.md` §3A) thì tuân theo, không hỏi lại; kênh bán web (PD-03) dùng mặc định không có.
- Giữ nguyên ID nguồn làm Source reference; ghi rõ Product Variant áp dụng (Common/Free/Pro, theo BR-003).
- **Bảng SUB-REQUIREMENTS phải liệt kê đủ MỌI ID** của Feature — đối chiếu trực tiếp SRS nguồn. Loại 1 ID → nêu lý do + đưa vào "THÔNG TIN CẦN LÀM RÕ" hỏi chủ dự án, không loại âm thầm.
- **Ghi phạm vi ID của Feature vào `docs/SWE.1/_work/<Function>_progress.md`** (cột `Source coverage`, dạng `FR-LIVE-005..006, AC-LIVE-006`) ngay khi SUB-REQUIREMENTS được confirm — nguồn chính thức cho `--scope-ids` khi chạy coverage ở Bước 3.
- **Requirement dạng "either/or" (nhiều case gộp trong 1 ID)** → tách từng dòng con `(case 1 of M)` ... `(case M of M)` (số, không dùng a/b/c). Ghi manifest `docs/SWE.1/_work/<Function>_multicase.txt` (`FR-LIVE-006:3` mỗi dòng — chỉ để tool kiểm, không chép vào SRS). Citation trong Source reference phải kèm case number (`scenario_format_rules.md` mục 8).

## Phân loại Edge vs Exception (nội bộ — không hiển thị trong SRS)
- **Edge**: input/state hợp lệ, reachable qua normal operation, nằm ở giới hạn biên → success path tại biên (clamp, wrap, bỏ qua, chỉ khớp chính xác...). Type EDGE.
- **Exception**: input/state không hợp lệ (ngoài miền) hoặc do lỗi trước đó/lỗi HW → phát hiện lỗi + phục hồi/thông báo/giữ giá trị hợp lệ cuối. Type EXCEPTION.
- Mỗi item điền đủ 3 phần trong "Căn cứ phân tích + Phân loại": Nguồn → Valid check / Invalid check → Boundary check / Not reachable check. Sau khi điền cả 2 bảng, kiểm chéo: item fail Valid check → chuyển Exception; fail Invalid check → chuyển Edge.

## Output format
---
# REQUIREMENT ANALYSIS: [Feature Name]
**Source:** SRS nguồn v1.0 · **ID gộp:** [FR-.., BR-.., AC-.., NFR-..] · **Feature name (cho SRS):** [đã confirm ở Bước 0] · **Function:** [tên trong registry] · **Analyzed date:** [YYYY-MM-DD]

## TOP REQUIREMENT
**ID:** [FR-xxx] · **Mô tả:** [nội dung]

*Ý nghĩa nghiệp vụ:* [requirement muốn nói gì từ góc độ người dùng]

*Cách Claude hiểu:*
Trigger:
- **Nguồn:** [User thao tác / System event (ASR, timer, hệ điều hành) / HW signal] _(Ref: FR-xxx hoặc Suy luận từ: ...)_
- **Hành động:** [thao tác cụ thể — "chạm Bắt đầu live", "ASR partial chứa từ cấm"] _(Ref: ...)_
- **Điều kiện kích hoạt:** [trạng thái cần có — `Session state = LIVE`, micro đã cấp quyền...] _(Ref: ...)_
> Trigger dạng "user mở/xem [màn hình]" → bắt buộc tìm màn khớp trong bảng S01..S14 của SRS nguồn trước khi viết. Không tìm thấy → không giả định có UI, coi là System event hoặc ghi `A-nnn`.

*Tính năng & thông tin liên quan:* quét các ID cùng nhóm/chung state/có thể xung đột khi xảy ra đồng thời; ghi vào bảng. Không có → "Không có tính năng liên quan đáng kể".
| Tính năng / Req liên quan | Mối liên hệ | Thông tin / Phân tích rút ra | Tham chiếu |
|---|---|---|---|

System: [hệ thống xử lý gì] · Kết quả: [output/trạng thái cuối]
*Điều kiện ngầm:* [điều kiện không nói rõ nhưng suy ra từ context — kèm A-nnn nếu là giả định]

*Edge cases tiềm ẩn:*
| # | Edge Case | Căn cứ phân tích + Phân loại | Loại biên | Ảnh hưởng nếu bỏ qua |
|---|---|---|---|---|
| 1 | [trường hợp biên] | **Nguồn:** [ID hoặc suy luận] → **Valid check:** [vì sao hợp lệ & reachable] → **Boundary check:** [vì sao ở giới hạn biên] | Data / State / Loop / Timing / HW | [hậu quả] |
Loại biên: Data (null/empty/ngoài khoảng, độ dài âm tiết) · State · Loop · Timing (đúng 3 giây, 10 giây, 15 phút) · HW.

*Exception tiềm ẩn* — thứ tự phân tích bắt buộc: 1. **SW** (lỗi nội bộ, timeout, dữ liệu null/sai schema, hết quota) 2. **State** (trigger khi chưa sẵn sàng, sai chế độ phiên) 3. **External** (ASR lỗi, mất mạng, Supabase, Play Billing, tai nghe BT, app khác chiếm micro) 4. **HW** (micro, loa, pin, nhiệt — sau cùng). Mỗi loại phải được phân tích; không có → ghi **"Không có"** kèm lý do ngắn.
| # | Exception | Căn cứ phân tích + Phân loại | Loại lỗi | Recovery |
|---|---|---|---|---|
| 1 | [lỗi] | **Nguồn:** ... → **Invalid check:** [vì sao invalid/do lỗi trước] → **Not reachable check:** [vì sao không tới được qua normal operation] | SW / State / External / HW | fallback / notify / retry / safe state |

**Lý do:** [nếu có]
---

## SUB-REQUIREMENTS
| # | Requirement ID | Mô tả (tiếng Việt, rút gọn từ nguồn) | Product Variant (Common/Free/Pro) | Release (MVP/P2/P3) | Ghi chú |
|---|---|---|---|---|---|
FR có release P2/P3 → `Deferred`, không viết scenario (FR hỗn hợp, vd "NÊN, P2; MVP có bản rút gọn": chỉ viết phần MVP).

## MERGE CANDIDATES
Trước khi lập "PHÂN TÍCH CHO USECASE", rà SUB-REQUIREMENTS tìm case merge — kết quả quyết định số dòng UseCase dự kiến. Ở Bước 1 dùng thuật ngữ **Pre-condition / Trigger / Behavior** (chưa có Scenario), KHÔNG dùng Given/When/Then.

| Pattern | Pre-condition | Trigger | Behavior | Cách merge |
|---|---|---|---|---|
| 1 | Giống nhau | Giống nhau | Giống hệt, luôn đi cùng nhau | 1 sub-req gộp, liệt kê nhiều Behavior |
| 2 | Giống nhau | Khác nhau | Giống hệt, không Behavior nào khác phát sinh từ 1 trigger | Gộp bằng OR trong Trigger (chỉ khi các cơ chế không có tiền điều kiện môi trường riêng; khác với đó → giữ tách) |
| 3 | B's Pre-condition = state do Behavior của A tạo ra | B không có trigger độc lập — chỉ là "A vừa xảy ra" | B là hệ quả vô điều kiện khi A trigger | Gộp B thành 1 dòng Behavior của A, dùng chung Trigger A |

- **Pattern 3 (Chained Consequence):** nếu state B phụ thuộc có thể đến từ ≥2 nguồn trigger trong toàn tài liệu → chỉ merge vào A khi A là nguồn duy nhất trong phạm vi Feature; không thì giữ tách + Dependency. Pattern 3 chỉ soát A/B trong SUB-REQUIREMENTS của **Feature hiện tại**; nghi B là hệ quả của trigger ở Feature KHÁC → quyết định khác hẳn (gộp cross-Feature): trình bày trade-off và hỏi tường minh; nếu lặp lại nhiều lần, cân nhắc sửa Feature Grouping ở Bước 0.
- **Pattern 3.1 — Gộp hệ quả ngay lập tức (BẮT BUỘC gộp):** khi B vừa (1) là hệ quả dây chuyền của A, (2) xảy ra NGAY LẬP TỨC (cùng flow, không delay; ngưỡng tham chiếu ≤300 ms theo NFR-PERF-001), (3) LUÔN LUÔN khi trigger thực hiện → gộp vào 1 sub-requirement liệt kê nhiều behavior. Ví dụ: ASR partial chứa từ cấm severity 3 → viền đỏ nháy + rung 200 ms + banner "Đã nói → Hãy nói" đều cùng trigger, <300 ms, luôn xảy ra → 1 sub-req, 1 MAIN. Hậu quả nếu bỏ: nhiều dòng candidate, mất luồng chính. Câu chẩn đoán: "Tất cả behavior này xảy ra NGAY LẬP TỨC + LUÔN LUÔN không?" Có → gộp; Không → giữ tách, xem Alternate/Exception ở Bước 3.
- **Bắt buộc xác minh trước khi liệt kê candidate:** (1) Pattern 1/2 — Behavior giống 100%, không biến thể nào khác; Pattern 3 — test chẩn đoán "cái gì thực sự gây ra B?" (chỉ "A vừa xong" → merge được; có actor/sự kiện/điều kiện mới thật → giữ tách). (2) Rà thêm các mục khác của SRS nguồn xem có sub-req nào dùng chung trigger/state nhưng ra Behavior **khác** không — có → không merge: hoặc thiếu điều kiện phân biệt (không tự bịa — `A-nnn`) hoặc là mâu thuẫn thật (`Q-spec-nn`).
- Output: `| # | Sub-req ID gộp | Pre-condition | Trigger (OR) | Behavior | Lý do merge |`. Pattern 3: Pre-condition = của A / của B (khác nhau); Trigger = chỉ của A; Behavior = A + 1 dòng B. Không có candidate → ghi "Không tìm thấy sub-requirement nào đủ điều kiện merge theo 3 pattern".
- **✅ Xác nhận Merge Candidates:** trình bày cho chủ dự án và DỪNG chờ — mỗi dòng: Confirm / Từ chối (giữ tách) / Yêu cầu rà lại. Chỉ sau đó mới lập User Goal Test.

## User Goal Test (bắt buộc TRƯỚC bảng "PHÂN TÍCH CHO USECASE")
- Không tạo UC trực tiếp từ nhóm FR/ID/heading; luôn chạy Merge Candidates + test này. Kết quả tình cờ ra 1 ID = 1 UC vẫn hợp lệ nếu đại diện đúng 1 User Goal — chỉ cấm mặc định 1:1 bỏ qua test. Luồng: Phân tích → Gom nhóm chức năng (Merge) → Xác định User Goal → Sinh UseCase (Bước 2).
- UC phải đại diện: mục tiêu của người dùng; chức năng nghiệp vụ có giá trị; khả năng bên ngoài quan sát được. Hợp lệ: "Bắt đầu live", "Nhắc câu bắt buộc", "Tạo kịch bản AI". KHÔNG phải UC (hành vi hỗ trợ): hiển thị banner, đổi màn hình, hiển thị mức pin, State Transition, Mode Switching, Error Handling, Connection Status.
- Nhiều requirement cùng phục vụ 1 User Goal → PHẢI gộp 1 UC; phần còn lại gắn vào UC đó dưới đúng loại (Display Rule / Business Rule / Alternate Flow / Exception Flow / Constraint). Ví dụ: "Phát hiện từ cấm" → MAIN = cảnh báo severity 3; hiển thị banner/viền → Display Rule; không báo lặp 10 s → Alternate; ASR lỗi → Exception (tham chiếu UC sở hữu Fallback).
- Nghi 1 nhóm con đủ phức tạp để tách UC → áp lại checklist cho nhóm đó ("có mục tiêu MỚI của người dùng không?"), không tách theo cảm tính.
- Hành vi chỉ mô tả UI/Display/Screen Switching/Status → KHÔNG tạo UC; gắn vào UC cha. Ví dụ đúng: "Banner hiển thị cụm thay thế" = Display Rule của UC Alert; sai: UC "Display Replacement Banner".
- Checklist trước khi tạo UC mới: "Requirement này có đại diện mục tiêu MỚI của người dùng không?" KHÔNG → gắn vào UC có sẵn. CÓ → tạo UC mới, verify lại bằng ví dụ hợp lệ/không hợp lệ. Toggle/switch 2 chiều → không mặc định 1 UC; nếu 2 chiều có hệ quả khác nhau → 2 UC (chốt ở Bước 2).
- Ưu tiên ÍT UC nhưng đầy đủ. Số UC dự kiến xấp xỉ số sub-requirement → dấu hiệu bỏ qua test: dừng và rà lại từng dòng.

## PHÂN TÍCH CHO USECASE
Áp dụng kết quả Merge (Pattern 1/2/3/3.1) VÀ User Goal Test; mỗi dòng là **UC mới** (1+ sub-req đã gộp, đúng 1 User Goal) hoặc **gắn vào UC khác** (hành vi hỗ trợ — nêu UC nào và dạng gì).
| Sub-req ID (đã gộp) | User Goal Test | UseCase Name / Gắn vào UC nào | Gắn dưới dạng | Action | Object | Ghi chú |
|---|---|---|---|---|---|---|
| FR-... | ✅ User Goal mới | [Feature – Action Object] | — | | | [lý do merge] |
| FR-... | ❌ Hành vi hỗ trợ | Gắn vào [UC] | Display Rule / Alternate Flow / Exception Flow / Constraint | — | — | [lý do fail] |
Không có dòng "gắn vào UC khác" → ghi "Không có sub-requirement nào bị loại theo User Goal Test trong Feature này".

## THÔNG TIN CẦN LÀM RÕ
| # | Câu hỏi | Liên quan đến | Loại (Q-spec / Q-beh / Q-prod) | Priority |
|---|---|---|---|---|
Mỗi câu: nêu **phương án khuyến nghị** (dùng làm ASSUMPTION ngay nếu chủ dự án bỏ qua).

## ✅ XÁC NHẬN BƯỚC 1
1. Thông tin trên có chính xác không? 2. Sub-requirement nào cần bỏ qua, gộp lại (Merge) hoặc gắn vào UC khác (User Goal Test) mà chưa đúng? 3. Function đúng không?

Với mỗi câu hỏi, chủ dự án có thể: **Trả lời chính thức** (ghi nhận như fact, Status ✅ Answered) · **Trả lời bằng giả định / không trả lời** (vẫn tạo UC/Scenario ngay với phương án khuyến nghị, ghi `A-nnn`, Status `Open`; KHÔNG để T.B.D ở Then/Output) · **Q-prod** (quyết định sản phẩm: Status `⏭ T.B.D`, không chặn).

Sau phản hồi, hiển thị bảng tổng kết:
| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu |
|---|---|---|---|---|---|---|
| Q1 | Bước 1 | [câu hỏi] | — | [trả lời / Assumption: ... / -] | ✅ Answered / 🔶 Assumption (A-nnn) / ⏭ T.B.D (Q-prod-nn) | [UC_ID / SC_ID / field] |
Origin: câu phát sinh ở Bước 1 → "Bước 1", Căn cứ "—". Tham chiếu: biết SC ID → ghi cụ thể (`LD_..._SC_MAIN_001 — Input Data`); chưa biết → `UC <Feature> — Input Data "<tên>"`; ảnh hưởng nhiều SC → `Tất cả SC của UC_001 — Given "<tên>"`.
Toàn bộ Q&A được ghi vào QA Log NGAY khi phát sinh (không gom cuối phiên): `> ✅ A-012 ghi nhận → docs/SWE.1/QA/LD_SWE1_QA_Log.md`.
**KHÔNG sang Bước 2 khi chưa có phản hồi (Answered / Assumption / Q-prod) cho mọi câu hỏi.** Sau đó chạy Review Checklist.

## 🔍 REVIEW CHECKLIST BƯỚC 1 (16 item)
Chạy ngay sau khi chủ dự án confirm. Verdict: ✅ Pass | ⚠️ Warning (nên fix, không chặn) | ❌ Fail (phải fix trước khi tiếp tục). 🔴 = never-skip.
| # | Check | Tiêu chí pass |
|---|---|---|
| T1 | Nguồn Trigger rõ | "User / System event / HW signal" — không phải "thao tác" chung chung |
| T2 | Hành động cụ thể | Tên control/event cụ thể (nút "Bắt đầu live", ASR partial, phím media) |
| T3 | System/HW state | Chế độ phiên (`Session state`) + trạng thái micro/ASR có mặt trong Điều kiện kích hoạt |
| T4 | Feature state | State của Feature (vd `Guardian state`) có mặt nếu Then phụ thuộc |
| T5 | History/memory state | "Lần cảnh báo gần nhất"/giá trị lưu có mặt nếu Then tham chiếu dữ liệu lưu |
| T6 | Citation đủ | Mỗi bullet Trigger có _(Ref: ID)_ hoặc _(Suy luận từ: ...)_ |
| E1 | Valid check pass | State reachable qua normal operation, không cần lỗi trước |
| E2 | Boundary chính xác | Giới hạn cụ thể (đúng 10 s, ≥3 âm tiết) — không phải "gần biên" |
| E3 | Behavior được đặt tên | clamp / bỏ qua / chỉ khớp chính xác — không phải "xử lý đặc biệt" |
| X1 | Invalid check pass | Ghi rõ vì sao state không đến được qua normal flow |
| X2 | Recovery xác định | fallback / giữ giá trị hợp lệ cuối / thông báo / safe state — không phải "xử lý lỗi" |
| X3 | Phân loại lỗi | SW / State / External / HW theo đúng thứ tự; không phân loại HW khi SW/State đủ giải thích |
| C1 | Edge → Valid check | Không Edge item nào fail Valid check (nếu có → chuyển Exception) |
| C2 | Exception → Invalid check | Không Exception item nào fail Invalid check (nếu có → chuyển Edge) |
| C3 | Cross-ref đủ | State mà Then tương lai phụ thuộc đã có trong Điều kiện ngầm hoặc Trigger |
| 🔴 C4 | SUB-REQUIREMENTS đủ so với nguồn | Đối chiếu trực tiếp với SRS nguồn (tool `--list-ids --scope-ids`): không thiếu ID; ID bị loại có trong "THÔNG TIN CẦN LÀM RÕ" kèm lý do, đã hỏi chủ dự án |

**Bắt buộc duyệt đủ TỪNG item theo thứ tự, in 1 dòng verdict cho MỖI item — không chọn mẫu. Tổng `N✅+M⚠️+K❌` phải bằng 16; lệch → đã bỏ sót, rà lại.** Format: `✅ T1 — [dẫn chứng]` / `⚠️ T5 — [vấn đề + gợi ý]` / `❌ C1 — [item sai + lý do chuyển bảng]`. Tổng kết `N✅ M⚠️ K❌`: K>0 → fix trước Bước 2; K=0,M>0 → ghi nhận, tiếp tục; K=0,M=0 → sang Bước 2.
