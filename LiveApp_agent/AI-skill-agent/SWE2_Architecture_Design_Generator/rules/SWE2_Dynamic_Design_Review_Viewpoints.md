# SWE.2 Dynamic Design Review Viewpoints (LiveApp)

- **Phạm vi:** dynamic design của `LD_SWE2_SAD_<Function>.md` — section 3.1 Scenario Realization: 3.1.1 Initialization, các **ma trận** Scenario-Components mapping và các khối **T-SEQ** (`#### Sequence: <SEQ_ID> …`, định dạng `rules/sad-text-format.md` §5). Không có ảnh / `.puml` để xem: mọi bằng chứng là dòng bảng văn bản. Section 3.2 / 3.3 / 3.4 chưa thuộc phạm vi (nhóm I, bổ sung sau).
- **Bốn nhóm:** **E. Scenario coverage** (3.1 so với SRS) · **F. Step realization** (từng step của ma trận) · **G. Sequence** (T-SEQ so với ma trận và các bảng 2.2 / 2.3 / 2.4) · **H. Tương tác giữa các scenario**.
- **Chuẩn đối chiếu:** SRS cho "phải làm gì"; dữ liệu static (`../../docs/REVIEW/<SAD_stem>/static/`, `rules/SWE2_Static_Design_Review_Viewpoints.md`) cho "ai làm, qua interface nào, quan hệ nào được phép"; registry interface của chính SAD (2.4 + QA Log) cho "interface có hợp lệ không". Không có source FW hay baseline ngoài.
- **"Cách làm"** là quan điểm và bước tư duy của reviewer, không quy định tool.

## Quyết định đã chốt (áp dụng như luật, không đặt câu hỏi lại)

**D1–D10 của rules static áp dụng nguyên văn** (Domain thuần Kotlin; `UI → Presentation → Domain ← Data`; chỉ Data sync / billing gọi Edge Function, AI chỉ trong Edge Function; Live Mode offline; FGS microphone chỉ start ở tiền cảnh; BR-004; chỉ Play Billing; Platform luôn RELATED; Flow cho event; không đọc app khác) cùng danh sách E.4 "không mặc định là đúng". Bổ sung:

| # | Quyết định |
|---|---|
| DD1 | **Ma trận 3.1 là bản thiết kế; T-SEQ phải bám theo ma trận.** T-SEQ lệch mà ma trận đúng → lỗi ở T-SEQ. Ma trận sai → lỗi ở ma trận (T-SEQ sai theo thì gộp một finding). |
| DD2 | **Không báo lại theo từng step các lỗi đã có finding ở static review.** Step / message chịu ảnh hưởng chỉ ghi trong dữ liệu trung gian kèm tham chiếu finding static; report nêu một dòng "đã báo ở static F<nn>, ảnh hưởng <n> step / <m> sequence". Chỉ tạo finding mới khi luồng có lỗi **riêng**. |
| DD3 | **Chỉ xét nội dung thiết kế.** Không xét trình bày: cách ghi `↳`, đánh số step / `#`, độ rộng cột, thứ tự cột phụ, văn phong. |
| DD4 | **Cần dữ liệu static còn hiệu lực** (header khớp SAD / SRS / QA Log hiện tại). Lệch → dựng lại bảng static bị ảnh hưởng trước. Riêng DT-03 / 08 / 12 / 13: nếu chưa có, `tools/sad_dynamic_tools.py` suy ra từ SAD (2.2 → block, 2.3 → quan hệ, dòng n của 2.4 → `IFC-nn`, ma trận → `MAP-`) và ghi vào header; kết luận dựa trên bảng suy ra mà không có chuẩn độc lập thì hạ xuống `Confirm`. |
| DD5 | **Điều kiện chung của SRS `3.1 Condition Definitions`** (vd "phiên ở trạng thái `LIVE`", "Live Mode offline") không cần có trong Input State của từng ma trận; không báo thiếu (SD-E2). Nhưng scenario chỉ chạy ở state khác (`PAUSED_MANUAL`, `PAUSED_INTERRUPTED`, `FALLBACK`, `RECOVERABLE`…) thì state đó phải có. |

**State machine phiên (SRS §5.2) — tham chiếu cho H1, H4, H6:** `DRAFT → READY` (kịch bản + tiền kiểm xong) `→ PRECHECK` (Bắt đầu) `→ LIVE` (checklist OK / override); `LIVE ↔ PAUSED_MANUAL` (chạm / remote); `LIVE → PAUSED_INTERRUPTED` (cuộc gọi / mất mic) `→ LIVE` (ASR phục hồi); `LIVE → FALLBACK` (ASR lỗi ≥ 3 / 60 s hoặc người dùng chọn) `→ LIVE`; `LIVE → ENDED` (kết thúc / hết quota Free 30 phút) `→ REPORTED`; `LIVE → RECOVERABLE` (crash) `→ LIVE` (Tiếp tục).

## Severity, Type

Dùng nguyên § Severity và § Type của rules static. Gợi ý ở "Kết luận khi lệch" của từng viewpoint. Mỗi finding trích dòng SAD (mục + dòng, hoặc `#` của dòng T-SEQ), SRS ID, `A-nnn` hoặc API Android.

---

# E. Scenario coverage — 3.1 so với SRS

**SD-E0 — Chuẩn bị.** Kiểm dữ liệu static (DD4); liệt kê scenario SRS (ID, UC, loại), ma trận 3.1 (Scenario ID, Sequence ID, dòng SAD) và khối T-SEQ (ID, dòng SAD); lấy finding static (DD2). Ghi DD-00.

**SD-E1 — Đủ, không thừa.** Mỗi scenario SRS có đúng một ma trận **đã điền** và một T-SEQ (đúng UC, loại); placeholder (`<!-- MATRIX: … -->` + `*To be completed.*`) = **chưa thiết kế**. Ma trận không có scenario SRS → Question. Mỗi ma trận có Sequence ID và khối T-SEQ cùng ID (`(Scenario: …)` khớp); T-SEQ không ma trận nào tham chiếu → thừa. Initialization (3.1.1) có cả hai. Thiếu scenario → Serious; thiếu T-SEQ → Medium; lệch ID do khác version SRS → Question.

**SD-E2 — Given / When / Then được hiện thực.**
1. **Given ↔ Input State:** điều kiện của Given có ở Input State của component sở hữu state (DT-10), không mâu thuẫn; DD5 cho điều kiện chung.
2. **When ↔ step 1:** trigger phát ra từ đúng component (DT-07): chạm → UI của màn hình; giọng nói → ASR (`Trigger: Voice`); `MediaKey` → `MediaSession` / callback; event hệ thống → component phát event.
3. **Then ↔ Output State cuối:** mỗi kết quả của Then (UI, rung, lưu bền, state phiên) có ở Output State đúng component, không thiếu kết quả nào.
4. **Điều kiện** (DT-07 `CND-`: quyền, consent, quota, state phiên) có step kiểm tra, do component sở hữu state kiểm.
Then không hiện thực, trigger sai component, điều kiện không được kiểm → Serious; Input State thiếu một phần Given mà không đổi luồng → Medium.

**SD-E3 — Initialization (3.1.1).** Mọi Flow collector / listener / `MediaSession` callback mà scenario dùng có bước đăng ký (Initialization hoặc scenario mở màn hình, `PAIR-`) và bước huỷ; thứ tự theo `INIT-` (vd dictionary snapshot trước `arm`); phụ thuộc "không đảm bảo" (ASR on-device có sẵn không — E.4, quyền micro, start FGS) có xử lý khi chưa sẵn sàng; state bền được khôi phục (`RECOVERABLE`); không có việc thừa. Thiếu đăng ký, dùng phụ thuộc trước khi sẵn sàng → Serious; thiếu huỷ → Medium (Serious nếu leak).

---

# F. Step realization — từng step trong ma trận

**SD-F1 — Đúng owner.** Việc của step khớp DT-09 `RSP-` / DT-08 `BLK-`; layer theo ST-A9 (UI không chứa logic nghiệp vụ; Domain không I/O hay gọi Android; Data không quyết định nghiệp vụ). Step "internal" chỉ chứa việc của chính component. Sai layer / owner làm sai hành vi hoặc phá phân tầng → Serious; nhầm cột → Medium; owner sai do block sai đã báo ở static → DD2.

**SD-F2 — Interface đúng.** Interface ở step là một dòng 2.4 (DT-13); không có → lệch nội bộ (ST-C2) nếu chưa báo. Bên gọi / nhận đúng Provider / Consumer; event theo chiều Flow / callback đã đăng ký (không "Domain gọi UI"). Đúng loại: lệnh `suspend` / `sync`, `Flow` / `SharedFlow` cho luồng và sự kiện, callback Android; kết quả lệnh bất đồng bộ về bằng event ở step sau (D9). "Not needed" / internal chỉ khi không có tương tác giữa hai component. `T.B.D` chưa theo dõi bằng finding / QA Log → Question. Sai chiều / loại làm luồng không chạy → Serious; tên ở step khác 2.4 → Medium.

**SD-F3 — Chuỗi nhân quả.** Mỗi tương tác có bên gửi và bên nhận đúng step, đúng thứ tự; component không dùng thông tin chưa nhận (hoặc chưa có trong Input State); Flow / callback chỉ phát sinh sau khi đăng ký và trước khi huỷ; lệnh bất đồng bộ có step nhận kết quả (thành công và thất bại, nếu SRS có); biên luồng (Main ↔ `Default` / `IO`) có step riêng. Luồng không chạy được → Serious; thứ tự sai nhưng kết quả cuối không đổi → Medium.

**SD-F4 — Policy theo luồng.** Mỗi cặp nằm trong ma trận ST-B4 (DT-12), không ô "Cấm". Soi riêng: không mạng trên đường LIVE (D4); FGS `microphone` chỉ start sau thao tác ở tiền cảnh (D5); không lưu / gửi âm thanh hay transcript khi chưa consent (D6); billing chỉ `BillingClient` + `verify-purchase` (D7); không đọc app khác (D10); không gọi AI từ app (D3). Vi phạm → Serious / Fatal theo ST-B4; đã báo ở static → DD2.

**SD-F5 — State trong scenario.** Output State của step khớp Input State / điều kiện step sau; state chỉ đổi bởi owner (DT-10), component khác cache qua Flow; state cần lưu bền có step lưu trước khi scenario kết thúc; Output State cuối khớp Then và state mà scenario sau giả định (SD-H1). Đổi sai component, thiếu lưu bền gây mất dữ liệu → Serious; lệch không đổi hành vi → Medium.

**SD-F6 — Xử lý bất thường.** Mỗi bất thường của SRS (ASR lỗi, mất mic, cuộc gọi, mất audio focus / mạng, từ chối quyền, hết quota, process death) có nhánh và kết thúc ở state xác định (`PAUSED_INTERRUPTED`, `FALLBACK`, `ENDED`, `RECOVERABLE`) — không treo, không nửa chừng; lỗi trả qua `Result` / event, không ném qua biên module; lỗi báo đúng bên. Thiếu nhánh gây treo / crash / ANR → Fatal; sai hành vi → Serious; thiếu báo lỗi nhưng state cuối đúng → Medium.

**SD-F7 — Lặp và thời gian.** Mỗi loop / timer (cooldown 10 s, banner 5 s, đồng hồ đạo diễn, retry ASR) có owner, điều kiện bắt đầu và dừng, khớp SRS. Ngân sách **partial ASR → alert ≤ 300 ms p95** (NFR-PERF-001): step trên đường này không blocking, không I/O mạng / đĩa thừa, không việc nặng trên Main; T-SEQ có điểm bắt đầu / kết thúc ngân sách. Timer không owner / không điều kiện dừng, chu kỳ lệch SRS → Serious; NFR không owner → Medium.

---

# G. Sequence (T-SEQ) — so với ma trận và các bảng chuẩn

**Đọc T-SEQ.** Chiều theo cột `From → To` (không có mũi tên). `Kind`: `sync` (caller chờ, gồm `suspend`), `async` (emit Flow, post sang dispatcher khác, callback không giá trị trả về), `self`, `return`, `create`, `destroy`; kiểu trả về nằm ở `Args → Return`. Fragment mở **sau** message cùng dòng. Cú pháp (8 cột, `Class.method` ∈ 2.4, `alt` cân `end`, không `opt`) do `tools/verify_sequence.py` kiểm: **không báo lại**, chỉ báo lỗi thiết kế. Trước khi kết luận "thiếu message": xét mọi dòng có cả hai participant và các `ref` đi qua; ghi `#` + dòng SAD làm bằng chứng.

**SD-G1 — Participant.** Khớp cột component của ma trận và DT-08 `BLK-` (không thừa / thiếu; actor `User` / `System` ngoại lệ); mỗi participant ∈ 2.2; thứ tự trái → phải User / System → UI → Presentation → Domain → Data → Platform → Backend → External. Platform chỉ xuất hiện sau Data adapter (D8). Lệch nội bộ → Medium; participant là block sai đã báo ở static → DD2.

**SD-G2 — Message khớp step.** Mỗi tương tác giữa hai component trong ma trận có message tương ứng và ngược lại; đúng thứ tự, bên gửi / nhận; `Message` khớp interface của step, `Args → Return` khớp chữ ký 2.4 (DT-13); `Kind` đúng (`suspend` / có giá trị trả về = `sync`; phát Flow, callback không giá trị trả về = `async` kèm `thread=`); dòng trigger khớp step 1 (SD-E2); `Output:` / `Input States:` khớp Output / Input State của ma trận. Lệch ma trận (DD1) → Medium; luồng không chạy được mà ma trận cũng sai → theo SD-F2 / F3.

**SD-G3 — Fragment và `ref`.** `alt` / `loop` / `par` khớp ghi chú Loop và nhánh điều kiện của ma trận, điều kiện `alt` khớp SRS, nhánh `else` có xử lý nếu SRS có. `ref [SEQ_ID]`: ID tồn tại và sequence đích thực sự tạo ra điều kiện / state mà sequence hiện tại giả định — so `Input States:` hiện tại với `Output:` của đích (DD1; kiểm chéo H1, H4). Ref không tồn tại / không tạo điều kiện cần → Medium (Serious nếu che bước đăng ký / khởi tạo thiếu); fragment lệch ma trận → Medium.

**SD-G4 — Quan hệ được phép.** Mỗi cặp component có message là quan hệ ở DT-12 / 2.3, không ô "Cấm" của ST-B4. Quan hệ thiếu ở 2.3 → tham chiếu finding static (DD2); "Cấm" chưa báo → Serious.

---

# H. Tương tác giữa các scenario

**Nguyên tắc.** Không so từng cặp scenario. Gom theo thứ chúng dùng chung — **state**, **trigger**, **tài nguyên** (Flow collector, listener, timer, FGS, `AudioRecord`, Room, màn hình), **interface** — rồi chỉ so các scenario cùng chạm một thứ. Nguồn: DD-01…DD-04 và DT-01 / 07 / 10 / 12; không đọc lại SAD trừ khi cần xác nhận. Conflict chỉ kết luận khi các scenario **có thể xảy ra trong cùng điều kiện**.

**SD-H1 — State dùng chung.** Với mỗi state (DT-10: state phiên, guardian cooldown, ASR state, dictionary version, entitlement, consent): bảng giá trị × scenario đặt (Output) × scenario giả định (Input). Mọi giá trị được giả định có scenario hoặc Initialization tạo ra; mọi giá trị tạo ra có scenario xử lý tiếp hoặc là trạng thái cuối hợp lệ; không hai scenario đặt một state về hai giá trị trong cùng trigger + điều kiện; chuyển `LIVE` / `PAUSED_*` / `FALLBACK` / `ENDED` / `RECOVERABLE` khớp state machine phiên; state bền ghi và đọc cùng khoá, cùng ý nghĩa. Giá trị không thể đạt / mâu thuẫn → Serious (Fatal nếu mất dữ liệu người dùng).

**SD-H2 — Cùng trigger, cùng điều kiện, cùng hành vi.** Gom theo trigger (DT-07): cuộc gọi đến, mất audio focus, mất mic, ASR lỗi, tắt màn hình / app ra nền, Back, mất mạng, hết quota, process death. Với mỗi trigger lập bảng điều kiện (màn hình, state phiên) × scenario × hành vi; cùng trigger + điều kiện mà hành vi khác nhau → conflict (Defect nếu SRS rõ, Question nếu SRS không phân biệt); tổ hợp hợp lệ không scenario nào xử lý → lỗ hổng (Question cho SWE.1; Serious nếu xảy ra thường xuyên).

**SD-H3 — Chạy đồng thời / xen kẽ.** Cặp có thể chồng: partial ASR đến muộn sau `PAUSED_*`; callback sau khi collector đã huỷ; timer vs thao tác người dùng; ghi Room (log vi phạm, sync nền) vs đường live; nhiều nguồn vào cùng engine. Xác định tài nguyên chung và luồng thực thi (`Main` / `Default` / `IO`, `limitedParallelism(1)`, buffer `SharedFlow`), kiểm có cơ chế thứ tự / loại trừ và kết quả xác định (race, mất cập nhật, ghi đè, banner chồng banner, cập nhật UI sau khi màn hình đóng). Race gây crash / ANR / mất dữ liệu → Fatal; không xác định / sai hiển thị → Serious; thiếu mô tả nhưng đã tuần tự hoá → Request.

**SD-H4 — Vòng đời tài nguyên so với nhu cầu.** Với từng tài nguyên — **FGS `microphone`**, `AudioRecord` / engine ASR, **audio focus**, **wake lock / giữ màn hình sáng**, notification, collector (`repeatOnLifecycle`), listener, timer, `MediaSession` — ghi thời điểm tạo / đăng ký và huỷ / dừng, so với khoảng các scenario cần nó. Giải phóng ở mọi lối ra (`ENDED`, `PAUSED_INTERRUPTED`, lỗi, process death); không leak; không huỷ giữa scenario đang chạy; wake lock và screen-on thả khi kết thúc / ra nền; audio focus được trả; FGS dừng và notification gỡ; không collector sống ở scope đã đóng; sau `RECOVERABLE` tài nguyên dựng lại khớp giả định. Không tồn tại khi cần → Serious; leak / callback vào object đã huỷ → Serious (Fatal nếu crash); lệch nhỏ → Medium.

**SD-H5 — Interface dùng nhất quán.** Gom step dùng cùng interface (DT-13): điều kiện trước, tham số, hiệu ứng, event về giống nhau giữa các scenario; gom luồng con lặp lại (tính → lưu → phát event; đóng banner → huỷ timer → cập nhật UI): scenario thiếu một bước so với các scenario còn lại nhiều khả năng là bug (trừ khi SRS cho phép khác). Sai hành vi (thiếu lưu, thiếu event) → Serious; chỉ mô tả → Medium.

**SD-H6 — Đồ thị màn hình và state phiên ghép lại.** Ghép chuyển màn hình (S01–S14) và chuyển state phiên của mọi scenario thành đồ thị (nút: màn hình / popup / state; cạnh: trigger + điều kiện + scenario). Kiểm: không nút nào không tới được hoặc không có đường ra (trừ trạng thái cuối hợp lệ); đường quay về đúng; khớp state machine phiên và DT-01 `TRN-`; state điều hướng cập nhật nhất quán ở mọi cạnh rời. Không tới / không ra được → Serious; lệch DT-01 → theo ST-A1 (thường Question).

**SD-H7 — Impact sang function khác.** Component dùng chung (DT-08: `LiveEngine`, `AsrEngine`, `DictionaryStore`… phục vụ nhiều function, vd Teleprompter và Guardian cùng thu partial): scenario này có đổi / xoá state dùng chung, chiếm hoặc giải phóng tài nguyên dùng chung (micro, FGS, collector), đổi vòng đời engine dùng chung không? Đối chiếu SAD function liên quan ở `../../docs/SWE.2/LD_SWE2_SAD_*.md`; không có → "Không kiểm tra được". Làm hỏng function khác → Serious (Fatal nếu crash engine dùng chung); chưa xác nhận → Confirm.

---

# Dữ liệu trung gian

**Quy tắc ghi.** Áp dụng "Quy tắc ghi" của rules static (đầy đủ kể cả dòng đúng, ID ổn định, bằng chứng, tên gốc, header, chỉ đọc SAD). Header bổ sung: số khối T-SEQ và ma trận đã điền / placeholder, dữ liệu static đã dùng (ngày review, finding cuối; bảng nào suy ra từ SAD).

**ID đầy đủ.** Scenario ID, Sequence ID, UC ID luôn ghi **đầy đủ** như SRS / SAD (`LD_LiveGuardian_UC_001_SC_MAIN_001`, `LD_LiveGuardian_UC_001_SQ_001`) ở mọi ô, ghi chú và report; không viết tắt (`SC_MAIN_001`, `SQ_001`, `… / 002`). Initialization ghi `INIT` ở cột Scenario ID. Lý do: bảng DD nối với nhau và với DT-03 theo ID; tác giả SAD phải tìm được ID trong SAD.

**Bảng do tool sinh** (`tools/sad_dynamic_tools.py build`): DD-01…DD-04 sinh từ SAD, SRS và bảng static. Cột do tool điền: **DD-02** — `STP-nnnn` = `MAP-nnnn`; "Interface" = `IFC-nn` + tên; "Chiều / loại" theo Provider / Consumer của 2.4 (callback Android: Provider = bên cài listener; Flow: Provider = bên phát); "Nhân quả" cho bên nhận và step 1; "State đổi" = Output State ngay sau step; "Finding static" = finding có `MAP-` / `IFC-` trong "Dữ liệu:" của report static. **DD-03** — một dòng / ma trận × component × mục state; "Owner", "Lưu bền?" để `—` (main agent bổ sung cho H1). **DD-04** — `SEQ-` mỗi T-SEQ (participant ∈ cột ma trận và 2.2, fragment, ref); `ARW-` = lệch tool phát hiện: interface có ở ma trận mà không có message (hoặc ngược lại; chỉ qua `ref` thì không báo), `Args → Return` của `sync` ≠ 2.4, message ∉ 2.4, From / To chưa khai báo, fragment không cân / `opt`, Output / Input State lệch. Thứ tự, nhân quả, điều kiện `ref` do LLM ghi ở `_parts/anomalies.md`. Cột "Kết luận" do `conclude` điền từ `_parts/conclusions.json`.

**Nơi lưu:** `../../docs/REVIEW/<SAD_stem>/dynamic/NN_<tên>.md`; `_packs/` (dữ liệu nén theo UC cho LLM), `_parts/` (`llm_<n>.md`, `anomalies.md`, `conclusions.json`).

| Mã · file | ID | Sinh ở · phụ thuộc | Cột chính (ngoài `ID`) |
|---|---|---|---|
| DD-00 `00_scope.md` | — | SD-E0 · SAD, SRS, static | SAD, SRS, số T-SEQ / ma trận (đã điền / placeholder), static đã dùng (bảng nào suy ra từ SAD), finding static (DD2), nguồn thiếu |
| DD-01 `01_scenario_coverage.md` | `SCN-` | SD-E1…E3 · SRS, SAD 3.1 | Scenario ID · UC · Loại · Matrix (ID + dòng SAD) · Sequence ID · T-SEQ (dòng SAD, số message) · Given ↔ Input State · When ↔ step 1 · Then ↔ Output State cuối · Điều kiện được kiểm ở step · Kết luận (Initialization một dòng riêng) |
| DD-02 `02_step_check.md` | `STP-` | SD-F1…F7, H5 · DT-03, 07, 09, 10, 12, 13 | Scenario ID · Step · `MAP-` · Component · Việc · Owner kỳ vọng · Interface · Chiều / loại · Nhân quả · Quan hệ (`REL-`) / ô ST-B4 · State đổi · Nhất quán scenario khác · Finding static · Kết luận F1…F7 |
| DD-03 `03_state_chain.md` | `STC-` | SD-E2, F5 · SAD 3.1, DT-10 | Scenario ID · Component · State · Giá trị vào · Step đổi · Giá trị ra · Owner (`STA-`) · Lưu bền? · Kết luận |
| DD-04 `04_sequence_check.md` | `SEQ-` `ARW-` | SD-G1…G4 · T-SEQ, DT-08, 12, 13 | `SEQ-` Sequence ID · Vị trí · Matrix · Participant · Fragment · `ref` · Kết luận. `ARW-` `SEQ-` · `#` (dòng SAD) · Từ → Đến · Label · Loại lệch · `STP-` · `REL-` · Kết luận (chỉ dòng lệch) |
| DD-05 `05_state_model.md` | `STM-` | SD-H1 · DD-03, DT-10 | State (`STA-`) · Giá trị · Scenario đặt · Scenario giả định · Lưu bền (khoá) · Kết luận (đạt được / không đạt được / mâu thuẫn / không xử lý tiếp) |
| DD-06 `06_trigger_matrix.md` | `TRX-` | SD-H2 · DD-01, 02, DT-07 | Trigger (`TRG-`) · Điều kiện · Scenario · Hành vi · Căn cứ SRS · Kết luận (nhất quán / conflict / lỗ hổng) |
| DD-07 `07_concurrency.md` | `CNC-` | SD-H3 · DD-02, 05, 06, SAD 3.3 | Scenario A · B · Chồng nhau vì · Tài nguyên chung · Luồng (dispatcher) · Cơ chế thứ tự / loại trừ · Kết quả · Kết luận |
| DD-08 `08_lifecycle.md` | `LFC-` | SD-H4, E3 · DD-02, DT-12 | Tài nguyên (FGS / `AudioRecord` / audio focus / wake lock / collector / listener / timer) · Tạo · Huỷ · Scenario cần · Qua `PAUSED_*` / `ENDED` / `RECOVERABLE` · Kết luận (đủ / thiếu / leak / huỷ giữa chừng) |
| DD-09 `09_screen_graph.md` | `SGR-` | SD-H6 · DD-02, DT-01 | Từ (màn hình / popup / state) · Trigger + điều kiện · Đến · Scenario · `TRN-` · State điều hướng · Kết luận; cuối bảng: nút không tới được / không có đường ra |

**Dùng lại.** Sau khi tác giả sửa vài scenario: dựng lại DD-01…DD-04 cho scenario đổi; chạy lại H với nhóm state / trigger / tài nguyên mà chúng chạm. Review 3.2 / 3.3 / 3.4 (nhóm I): dùng DD-05 (state), DD-07 (luồng), DD-08 (tài nguyên).
