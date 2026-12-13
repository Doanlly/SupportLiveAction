# SWE.2 SAD — Sequence Generator (T-SEQ, text-only)

Sinh **chuỗi tương tác (sequence) dạng bảng văn bản T-SEQ** từ các khối ma trận `Scenario-Components mapping` của SAD, rồi ghi vào đúng mục `###### 3.1.N.T.S.2 Sequence (T-SEQ)` (và `#### 3.1.1.2 Sequence (T-SEQ)` cho Initialization). **Không sinh `.puml`/`.png`/mermaid** — `DIAGRAM_MODE=text` là mặc định (xem `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`). Phương pháp sequence (participant, fragment, numbering, ref, thread handoff…) vẫn giữ nguyên, chỉ đổi kết xuất.

**Đọc trước:** `rules/sad-text-format.md` (hợp đồng T-SEQ — §5 là chuẩn tắc, có quy tắc 1–12), `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` §3, `.claude/commands/scenario-components-mapping.md` (quy tắc ma trận), `rules/android-api-constraint.md` (luồng/thread của API Android).

**Quy tắc nền:**
- Chat với chủ dự án: tiếng Việt. Nội dung ghi vào SAD: tiếng Anh (Message dạng `Interface.method(args)`; mô tả tự nhiên bằng tiếng Anh).
- Không có tài liệu ngoài (không FW spec, không source tham chiếu để "verify"). Kiểm tra dựa trên **chính SAD**: participant ∈ 2.2, interface ∈ 2.4 (do agent thiết kế), cặp `From→To` có trong 2.3. Thiếu/không khớp → sửa SAD hoặc T-SEQ và ghi `A-nnn` (không dừng xin spec).
- Nguồn sự thật = ma trận đã duyệt. T-SEQ KHÔNG được thêm component/interface mới so với ma trận trừ khi bổ sung đồng thời vào 2.2/2.4 + `A-nnn`.

---

## Đầu ra và cấu trúc

Mỗi sequence là một khối trong SAD (không có file riêng):

```
###### 3.1.N.T.S.2 Sequence (T-SEQ)

**Sequence ID:** <SEQ_ID>

#### Sequence: <SEQ_ID> — <tên>   (Scenario: <SC_ID>)
Participants: P1=User · P2=LiveScreen · …
Input States: <Component> = <trạng thái>; …                      (tuỳ chọn)
System State: <mô tả>                                             (tuỳ chọn)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | tap "Bắt đầu" | — | sync | | Trigger: Touch |
```

- `<SEQ_ID>` lấy từ placeholder `<!-- SEQUENCE: <SEQ_ID> -->` trong SAD (đã gán ở Phase 1 của `scenario-components-mapping`) và phải khớp `**Sequence ID:**` trong header ma trận của scenario.
- Không thư mục `output/sequences/…`, không file ảnh. `input/`, `output/` của agent chỉ là vùng đệm (ghi khối tạm vào scratchpad để đưa cho `write_sequence.py`).

---

## Invocation

```
/sequence-generator
```
hoặc:
```
/sequence-generator
- SAD: ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
- Usecase: <UC_ID>        (tuỳ chọn — bỏ qua thì xử lý toàn bộ file)
- Scenario: <SC_ID>       (tuỳ chọn — chỉ một scenario)
```
hoặc từ skill khác: `generate T-SEQ for <SC_ID> in file <SAD_PATH>`.

Khi nhận task xác định: file SAD (mặc định: SAD duy nhất trong `../../docs/SWE.2/`, nếu nhiều thì hỏi), Usecase/Scenario cụ thể (nếu có), mặc định xử lý toàn bộ.

---

## QUY TRÌNH LÀM VIỆC (Interactive — 4 bước)

Làm **từng bước một**, đợi người dùng xác nhận trước khi tiếp tục. Dùng AskUserQuestion cho mọi xác nhận quan trọng.

### BƯỚC 1: PHÂN TÍCH

**1.1 Đọc**
- Đọc `scenario-components-mapping.md` và `rules/sad-text-format.md`.
- Đọc SAD. Xây **IF_REGISTRY** từ `## 2.4` (`ClassName.methodName` → chữ ký đầy đủ + Origin), **COMPONENTS** từ 2.2 (MAIN + RELATED), **RELATIONS** từ 2.3.
- Đọc `../../docs/SWE.2/_work/dependency_graph.json` (nếu có) → **DEPENDENCY_MAP**: `usecase_id → [prerequisite usecase IDs]`; không có → rỗng.
- Chạy chỉ mục sequence hiện có:
  ```
  py -3 -I tools/get_sequence_index.py --sad <SAD>
  ```
  → JSON: mỗi sequence có `id`, `type` (INIT/MAIN/ALTERNATE/EDGE/EXCEPTION/EXIT), `scenario`, `title`, `pending`, `matrix`, `participants`, `steps`, `interfaces`, `provides{subscriptions,emissions,register_callbacks,output_states,threads}`, `requires{input_states,system_state}`, `refs`. Dùng để tra `ref` ở Bước 4 và biết sequence nào còn `pending`. (`--pending-only`, `--id`, `--type` để lọc.)

**1.2 Parse**
Xác định: mọi khối `<!-- MATRIX: ID -->` / ma trận đã điền; trạng thái từng scenario: `[READY]` (ma trận có nội dung) hoặc `[TBD]` (`*To be completed.*`); sequence đã có hay còn placeholder `<!-- SEQUENCE: … -->`; với mỗi READY: liệt kê component tham gia.

**1.3 Đánh giá và đề xuất** — trình bày bảng:

```
## Phân tích Scenarios — <Usecase ID hoặc tên file>

Tìm thấy **N** scenario:

| # | Scenario ID | Sequence ID | Matrix | Sequence | Components |
|---|-------------|-------------|--------|----------|------------|
| 1 | LD_LiveGuardian_UC_001_SC_MAIN_001 | LD_LiveGuardian_UC_001_SQ_001 | ✅ READY | ⏳ pending | LiveScreen, LiveViewModel, GuardianEngine, … |
| 2 | LD_LiveGuardian_UC_001_SC_ALTERNATE_001 | LD_LiveGuardian_UC_001_SQ_002 | ⏳ TBD | — | — |

**Đề xuất tạo: M sequence** (theo thứ tự phụ thuộc: INIT → MAIN → ALTERNATE/EDGE/EXCEPTION; UC tiền nhiệm trước)
1. LD_LiveGuardian_INIT_SQ_001 — <lý do ngắn>
```

Rồi AskUserQuestion: header `Xác nhận scope`; question `Đề xuất tạo M sequence theo thứ tự trên. Tiến hành thế nào?`; options `OK — tiến hành theo thứ tự đề xuất` (Recommended) | `Thay đổi thứ tự hoặc bỏ bớt` (mô tả ở Other). "Thay đổi" → áp dụng, hiển thị lại, hỏi lại. "OK" → Bước 2.

---

### BƯỚC 2: TẠO SEQUENCE (lặp cho từng sequence)

**2.1 Thông báo:** `--- ## Generating: <SEQ_ID> — <SC_ID>`

**2.2 Phân tích ma trận** (liệt kê ngắn gọn trước khi viết T-SEQ):
- **Trigger** — đọc `Trigger: Touch|MediaKey|Voice|System|Mixed` ở Description của ma trận (rule Q). Thiếu → suy từ nhãn Step 1 (chạm/kéo → Touch; "presses media key" → MediaKey; seller nói/ASR → Voice; sự kiện hệ thống/hẹn giờ/vòng đời → System); vẫn không rõ → chọn hợp lý nhất + `A-nnn`.
- **Participants** và thứ tự (rule A/B): User/System → UI → Presentation → Domain → Data → Platform → Backend → External.
- **Danh sách hàng** theo thứ tự thực thi (kể cả return quan trọng, self, create/destroy).
- **Fragment** cần dùng (alt/else/loop/par/break/end/ref) — rule J/K.
- **Thread handoff** — với mỗi ranh giới luồng (callback Android về Main, `Dispatchers` đổi, emit sang collector) đánh dấu để áp rule R.
- **Output state** cần ghi trên hàng nào (`Note: Output: <Component> = <state>`).
- **Input States / System State** từ dòng `Input State` / blockquote của ma trận.

Ví dụ:
```
### Phân tích bảng:
- Components: LiveScreen [UI], LiveViewModel [Presentation], GuardianEngine [Domain], Matcher [Domain], AsrEngine [Data], SpeechRecognizer [Platform], Vibrator [Platform]
- Flow:
  Step 1: User → SpeechRecognizer  (speak; Trigger: Voice)
  Step 2: SpeechRecognizer → AsrEngine  [RecognitionListener.onPartialResults] async, thread=Main
  Step 3: AsrEngine → GuardianEngine [AsrEngine.partials] async, thread=Dispatchers.Default
  Step 4: GuardianEngine → Matcher [Matcher.findForbidden] sync …
```

**2.2b Xác định `ref` cần thêm (từ dependency order) — BẮT BUỘC cho MỖI sequence**

1. Trích Usecase ID từ Scenario ID (`LD_LiveGuardian_UC_001_SC_MAIN_001` → `LD_LiveGuardian_UC_001`).
2. Tra `DEPENDENCY_MAP[UC]`: rỗng/không có → ghi `"Không có dependency-based ref."` và sang 2.3.
3. Có prerequisite `PREREQ_UC`: lấy mọi sequence của nó (đã generate hoặc ID dự kiến theo quy ước `<PREREQ_UC>_SQ_001`), xác định loại phụ thuộc từ ma trận hiện tại:

   | Loại phụ thuộc | Sequence cần ref | Note của dòng ref |
   |---|---|---|
   | Nhận Flow/callback đã được đăng ký ở Initialization | INIT sequence của function (hoặc của `PREREQ_UC`) | `Subscription registered - see <SEQ_ID>` |
   | Giả định `Input State` do sequence X của `PREREQ_UC` tạo | Sequence X | `<state description> - see <SEQ_ID>` |

4. Ghi lại: `Refs cần thêm: - Trước hàng <#>: ref [<SEQ_ID>] — <note>` hoặc `"Không có dependency-based ref."`. Prerequisite chưa generate → dùng ID dự kiến (sẽ xem lại ở Bước 4; `verify_sequence` sẽ cảnh báo "ref tới placeholder" cho tới khi sequence đó được điền — là bình thường).

**2.3 Sinh T-SEQ**

Dịch ma trận → T-SEQ theo bảng ánh xạ và quy tắc kỹ thuật bên dưới. Header block:
- Dòng `#### Sequence: <SEQ_ID> — <tên lấy từ Description của ma trận, bỏ phần Trigger>   (Scenario: <SC_ID>)` (dấu `—` là em dash).
- `Participants: P1=… · P2=… · …` theo thứ tự cột trái → phải.
- `Input States:` (từ dòng `Input State` của ma trận) và `System State:` (từ blockquote `Input System State`) — chỉ khi có.
- Bảng 8 cột `| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |`.
- `ref [...]` từ 2.2b đặt đúng vị trí (rule P).
- Dòng đầu mang `Trigger: …` trong `Note`.

Trình bày khối T-SEQ đầy đủ cho người dùng (và lưu bản nháp vào scratchpad `seq_tmp.md`).

**2.4 Review (AskUserQuestion)**
- header `Review T-SEQ`; question `Sequence <SEQ_ID> đã được tạo. Bạn muốn điều chỉnh gì không? (thêm/bớt bước, sửa Message, fragment, thread…)`
- options: `OK — Ghi vào SAD và kiểm tra` (Recommended) | `Cần điều chỉnh` (mô tả ở Other)

> Ghi vào SAD và verify là bước riêng (Bước 3). Không gộp với bước review.

---

### BƯỚC 3: CẬP NHẬT + KIỂM TRA

**3.1 Nếu người dùng chỉnh sửa:** áp dụng đúng điều được yêu cầu, không đổi phần khác; hiển thị lại toàn bộ T-SEQ; ghi chú ngắn `**Đã cập nhật:** …`; hỏi lại (AskUserQuestion `Chỉnh sửa thêm?`: `OK — Ghi file` (Recommended) | `Cần chỉnh sửa thêm`). Lặp tới khi "OK".

**3.2 Ghi vào SAD** (không cần Read SAD): ghi khối đã duyệt vào scratchpad rồi chạy:
```
py -3 -I tools/write_sequence.py --id <SEQ_ID> --file <SAD> --content-file <SCRATCHPAD>/seq_tmp.md --check
```
- Tự phát hiện **INSERT** (thay `<!-- SEQUENCE: <SEQ_ID> -->` + `*To be completed.*`) hoặc **UPDATE** (thay khối `#### Sequence: <SEQ_ID>` đã có). Luôn ghi đúng một dòng `**Sequence ID:** <SEQ_ID>` trước khối. Giữ nguyên LF/CRLF và BOM của SAD.
- `--check` chạy luôn validator cho sequence vừa ghi (exit 1 nếu lỗi; file vẫn được ghi để sửa bằng UPDATE). `--dry-run` để xem trước.
- Báo: `✅ Đã ghi <SEQ_ID> (INSERT|UPDATE) → <SAD>`.

**3.3 Verification (tự động ngay sau khi ghi — không hỏi trước)**

**Level 1 — Cấu trúc và tính nhất quán với SAD** (`verify_sequence.py`):
```
py -3 -I tools/verify_sequence.py --sad <SAD> --seq <SEQ_ID> [--strict] [--json]
```
Công cụ kiểm: header/8 cột/`Kind` hợp lệ; dòng `**Sequence ID:**`; participant ∈ 2.2 (trừ actor `User`/`System`/`Admin`); `Message` dạng `ClassName.methodName(args)` có trong 2.4; `From→To` có quan hệ trong 2.3 (hoặc là actor); `From/To` khớp Provider/Consumer của dòng 2.4 (lệch = cảnh báo); fragment `alt/else/loop/par/break/end` cân; `ref [SEQ_ID]` trỏ tới sequence tồn tại (placeholder = cảnh báo); đánh số thập phân phân cấp không trùng và mọi tiền tố cha tồn tại. `--strict` biến cảnh báo thành lỗi.

**Level 2 — Khớp ma trận ↔ T-SEQ (agent tự đọc — chưa có công cụ tự động, xem TODO trong `ADAPTATION_REPORT.md`):** đối chiếu thủ công và báo từng mục lệch:
- Mỗi hàng/dòng con có interface trong ma trận → có ≥1 hàng T-SEQ cùng `Interface.method`, đúng From/To.
- Mỗi hàng T-SEQ cross-component có tương ứng trong ma trận (không thêm bước bịa).
- `Input States:` ≙ dòng `Input State`; mọi `→ Output State` ≙ `Note: Output: …`.
- Thứ tự thực thi khớp thứ tự hàng ma trận; trigger khớp `Trigger:` của ma trận.

**3.3c — Hiển thị kết quả** inline:
```
## Verification — <SEQ_ID>
**Level 1 — SAD consistency** (verify_sequence.py): <dán dòng tổng: N rows, E errors, W warnings>
**Level 2 — Matrix ↔ T-SEQ** (đọc thủ công): <OK | danh sách lệch>
```

**3.3d — Xử lý lỗi**

| Tình huống | Hành động |
|---|---|
| Level 1: 0 error, 0 warning (hoặc chỉ cảnh báo ref-to-placeholder) và Level 2 OK | `✅ Verification passed!` → Bước 3.4 |
| Có error/warning thật | AskUserQuestion: header `Verification`; question `<SEQ_ID>: [N error / N warning]. Xử lý thế nào?`; options `Sửa T-SEQ — quay lại 3.1` (Recommended) \| `Bỏ qua — tiếp tục` |

Nguyên nhân phổ biến và cách sửa: Message không có trong 2.4 → thêm dòng 2.4 (`DESIGNED A-nnn`) hoặc sửa Message cho khớp; cặp `From→To` không có trong 2.3 → thêm quan hệ 2.3 + dòng T-SEQ vào 2.1 (T-CMP) nếu cần; participant ngoài 2.2 → thêm vào 2.2 (RELATED nếu Platform/External) hoặc sửa tên. Mọi thay đổi SAD đi kèm `A-nnn` trong QA Log.

**3.4 Chuyển tiếp (AskUserQuestion):** header `Next`; question `✅ <SEQ_ID> đã ghi và verify. Tiếp theo?`; options `Sang sequence kế tiếp` (Recommended) | `Cần chỉnh sửa thêm` | `Dừng ở đây`. Còn sequence → quay Bước 2. Là sequence cuối → AskUserQuestion `Full ref review`: `Có — đánh giá toàn diện và cập nhật ref` (Recommended) | `Không — hoàn thành` → "Có" sang Bước 4; "Không" sang 4.6.

---

### BƯỚC 4: ADD REFERENCES (đánh giá toàn diện — khi người dùng xác nhận ở 3.4)

Phân tích **tất cả** sequence để chắc `ref` đầy đủ và chính xác (gồm cả ref đã thêm ở 2.2b).

**4.1 Dữ liệu phân tích (2 nguồn)**
- **Nguồn A — DEPENDENCY_MAP** (nguồn chính cho ref cấp UC). Rỗng → chỉ Nguồn B.
- **Nguồn B — sequence index:** `py -3 -I tools/get_sequence_index.py --sad <SAD>`. Dùng:

  | Trường JSON | Dùng để tìm ref khi |
  |---|---|
  | `provides.subscriptions` | sequence nhận Flow/event (ai đã subscribe/collect?) |
  | `provides.register_callbacks` | sequence nhận callback Android (ai đã đăng ký listener?) |
  | `provides.emissions` | sequence cung cấp event/Flow cho sequence khác |
  | `provides.output_states` | sequence giả định component ở state X (ai đặt state đó?) |
  | `provides.threads` | kiểm tra ranh giới luồng nhất quán giữa sequence tiền nhiệm và hiện tại |
  | `requires.input_states` / `requires.system_state` | state mà sequence cần — tìm ngược sequence cung cấp |
  | `steps`, `interfaces` | mô tả flow — dùng khi các trường trên chưa đủ để phán đoán |
  | `refs` | các ref đã có (để bỏ qua) |

**4.2 Phân tích 2 tầng** (với mỗi sequence SQ_X, UC_X = phần UC của Scenario ID):

**Tầng 1 — UC dependency (từ DEPENDENCY_MAP):** với mỗi `PREREQ_UC` của UC_X, tìm sequence của nó trong index (id có prefix `PREREQ_UC`):

| Loại pre-condition trong SQ_X | Cách xác định ref |
|---|---|
| `requires.input_states` chứa state Z | Sequence của `PREREQ_UC` có `provides.output_states` chứa Z (quy tắc P.2) |
| Nhận Flow/callback mà `PREREQ_UC` đã đăng ký | Sequence có `provides.subscriptions` / `register_callbacks` chứa interface đó |
| Gọi component mà `PREREQ_UC` đã khởi tạo | INIT sequence liên quan |

**Tầng 2 — Structural pre-conditions** (bổ sung): pre-condition không được Tầng 1 phủ — vd INIT chung của function không nằm trong `DEPENDENCY_MAP`; dependency về state từ sequence cùng UC hoặc UC không có trong `DEPENDENCY_MAP`; timer/đồng hồ (vd Timeline milestone cần timer đã khởi động).

**Bỏ qua ref đã có:** nếu T-SEQ đã chứa `ref [<TARGET_SEQ_ID>]` → skip (đã thêm ở 2.2b).

Ghi nhận mỗi ref: sequence chứa ref, target sequence ID, loại pre-condition, trạng thái **Found** / **Not Found**.

**4.3 Bảng cho người dùng review**
```
## Reference Analysis — N sequence(s)

| # | Sequence | Action cần tiền xử lý | Ref Sequence ID | Status |
|---|---|---|---|---|
| 1 | <SEQ_ID> | <mô tả> | <REF_SEQ_ID> | ✅ Found |
| 3 | <SEQ_ID> | <mô tả> | — | ❌ Not found |
```
AskUserQuestion: header `Add references`; question `Tìm thấy N pre-condition. Tiến hành thế nào?`; options `OK — thêm tất cả Found, bỏ Not Found` (Recommended) | `Review từng item`.

**4.4 Not Found** — AskUserQuestion: header `Ref not found`; question `Pre-condition "<mô tả>" trong <SEQ_ID> không tìm được Sequence ID. Xử lý?`; options `Bỏ qua — không thêm ref` (Recommended) | `Thêm dòng ref ghi chú T.B.D` | `Tôi sẽ cung cấp Sequence ID`. (Chọn bỏ qua/T.B.D → `Q-beh` trong QA Log.)

**4.5 Cập nhật T-SEQ với ref đã duyệt:** với mỗi ref: lấy khối T-SEQ hiện có, thêm dòng `ref [<REF_SEQ_ID>]` đúng vị trí (rule P.3) — **đánh số lại** các hàng theo quy tắc số thập phân nếu chèn giữa — rồi `write_sequence.py` (UPDATE, `--check`).

**4.6 Hoàn thành**
```
## Hoàn thành!
Đã tạo N sequence (T-SEQ) trong <SAD>:
- <SEQ_ID1> (<SC_ID1>)
- ...
Đã thêm M ref:
- <SEQ_ID>: <tiền xử lý> → ref [<REF_SEQ_ID>]
Kiểm tra cuối: py -3 -I tools/verify_sequence.py --sad <SAD> --all --strict
```
Chạy lệnh kiểm tra cuối và dán dòng `SUMMARY:`. Gợi ý bước kế: `/sad-dynamic-design` → `/sad-introduction` → `/sad-toc` → review.

---

## QUY TẮC KỸ THUẬT (T-SEQ + quy ước dự án)

> Các quy tắc A–R dưới đây là phương pháp của bản gốc đã **chuyển sang kết xuất bảng**. Mỗi quy tắc nêu rõ "bản gốc (sơ đồ)" và "T-SEQ (văn bản)". Hợp đồng cú pháp chuẩn tắc: `rules/sad-text-format.md` §5.

### Bảng ánh xạ ma trận → T-SEQ

| Ma trận (3.1.x.x.1) | T-SEQ (3.1.x.x.2) |
|---|---|
| Header: Scenario ID, Sequence ID, Description (`Trigger: …`) | Dòng `#### Sequence:`; `Note: Trigger: …` ở hàng đầu |
| Dòng `Input State` | Dòng `Input States: <Comp> = <state>; …` |
| Blockquote `> **Input System State:**` | Dòng `System State: …` |
| Step có lời gọi cross-component, interface `X.m` | Hàng `Kind=sync` (caller chờ) hoặc `async` (bắn rồi đi), `From`=caller, `To`=callee, `Message`=`X.m(args)`, `Args → Return` theo chữ ký 2.4 |
| Interface sự kiện (publisher/subscriber cùng `X.alerts`) | Hàng `Kind=async`, `From`=publisher, `To`=subscriber, `Message`=`X.alerts()`; Note `emit on SharedFlow` / `StateFlow` |
| Hành động nội bộ (`Interface: Not needed`) | Hàng `Kind=self`, `Message` = mô tả tự nhiên + `(internal)` |
| Relay A→B→C (ô B có Incoming + Outgoing) | Hai hàng lồng nhau: `N` A→B, `N.1` B→C |
| Dòng con `↳` cùng step | Hàng con `N.M` (cùng activation) hoặc hàng top-level kế tiếp nếu là giai đoạn mới |
| `→ Output State` | `Note: Output: <Component> = <state>` trên hàng kích hoạt |
| Type 1 UI update (sau Step 1) | Hàng `self` ở UI ngay sau trigger, Note `immediate UI update (Type 1)`; revert → hàng `self` sau phản hồi lỗi |
| Trigger = Mixed | `alt [<nguồn 1>]` … `else [<nguồn 2>]` … `end` quanh hai nhánh trigger, nhánh sau hội tụ về cùng hàng kế |
| Ô External System (`Not needed`) | Hàng có `From`/`To` là actor/Platform với Message tự nhiên (vd `User` speaks); không `Interface.method` |

### A. Phân loại participant (≙ "box" của bản gốc)

Bản gốc nhóm component vào box theo loại. T-SEQ: không có box; thay bằng **thứ tự cột** trong `Participants:` và cột `Layer` ở 2.2. Thứ tự cố định trái → phải: **User/System → UI → Presentation → Domain → Data → Platform → Backend → External**; cùng tầng: theo lần xuất hiện đầu trong luồng (caller trước callee). Mỗi tên (trừ actor `User`, `System`, `Admin`) PHẢI có trong 2.2 (MAIN hoặc RELATED).

### B. Thứ tự và nhấn mạnh MAIN (≙ màu MAIN của bản gốc)

Bản gốc tô màu hộp MAIN (đồng bộ với component diagram). Văn bản không có màu: **bỏ** (chuyển sang phần `[DORMANT]`). Nếu cần phân biệt MAIN/RELATED, tra cột 2.2.1/2.2.2 — không đánh dấu trong T-SEQ.

### C. Định dạng bảng (≙ `skinparam`)

Header chính xác: `| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |` + dòng phân cách `|---|---|---|---|---|---|---|---|`. 8 cột; mỗi message một hàng; không gộp ô; không `<br>`; không ký tự `|` trong ô (dùng `¦` hoặc `/`); ô trống để trống (không bỏ cột).

### D. Tên participant (≙ alias convention)

`From`/`To` dùng **đúng tên ở 2.2** (không alias, không viết tắt). ID `P<n>` trong `Participants:` chỉ để đọc. Actor ngoài hệ thống: `User` (người dùng), `System` (sự kiện OS/hẹn giờ/vòng đời), `Admin` (nếu có). Component Platform dùng tên API (`SpeechRecognizer`, `Vibrator`, `AudioManager`, `MediaSession`).

### E. Sequence ID

`<Usecase ID>_SQ_nnn` (3 chữ số; tăng theo thứ tự scenario trong usecase); Initialization: `LD_<Function>_INIT_SQ_001`; Exit (tùy chọn): `LD_<Function>_EXIT_SQ_001`. ID lấy từ placeholder, không tự đặt.

### F. Loại message (≙ ký hiệu mũi tên UML)

| Kind | Nghĩa | Tương ứng mũi tên bản gốc |
|---|---|---|
| `sync` | caller **chờ** kết quả (gọi hàm, `suspend fun`) | `->` + reply |
| `async` | bắn rồi đi: emit vào `SharedFlow`/`Channel`, post sang dispatcher khác, callback không giá trị trả về, `launch` không chờ | `->>` |
| `return` | giá trị trả về quan trọng; From=callee, To=caller (nếu `Args → Return` của hàng gọi đã nêu kiểu trả về thì KHÔNG cần hàng return) | `-->` |
| `self` | xử lý nội bộ của một component | `A -> A` |
| `create` / `destroy` | tạo/huỷ đối tượng có vòng đời (vd khởi tạo `SpeechRecognizer`, `release()`) | `create` / `destroy` |

Trigger từ người dùng/hệ thống (hàng đầu): `From` = `User`/`System`, Message = gesture/sự kiện tự nhiên (`tap "Bắt đầu"`, `lifecycle onStop`, `timer 15 phút`), Kind `sync`/`async` tùy, `Note: Trigger: …`.

### G. Định dạng Message và Args → Return

- `Message` của hàng `sync|async|create` giữa hai component: **`ClassName.methodName(args)`**, và `ClassName.methodName` phải có trong 2.4. (Ngoại lệ: From = `User`/`System`.)
- `Args → Return`: `kiểu args → kiểu trả về` theo chữ ký 2.4 (`—` nếu không có). Với Flow: ghi kiểu phần tử bên trong (`AsrPartial` cho `Flow<AsrPartial>`).
- Một step ma trận có **nhiều interface** → nhiều hàng riêng (không dồn một hàng).
- Mô tả tự nhiên chỉ ở hàng `self`, hàng trigger, và `Note`.
- Interface `T.B.D Q-if-nn` → ghi `T.B.D` trong Message và `Note: pending Q-if-nn` (validator cảnh báo; ghi `Q-if` theo qa-log).
- Platform/External: ghi API thật (`AudioRecord.read`, `Vibrator.vibrate`, `BillingClient.launchBillingFlow`, Edge Function: `GenerateScriptFunction.invoke`).

### H. Hàng đặc biệt

- **Hàng fragment/ref** (không có message): `From/To/Message/Args/Kind` = `—`; chỉ cột `Fragment` (và `Note`).
- **Input States / System State:** dòng header (không phải hàng bảng).
- **Output state:** ở `Note` của hàng kích hoạt: `Output: GuardianEngine = Cooldown active` (nhiều state cách nhau `;`).
- Hàng nối tiếp (`↳` của ma trận) KHÔNG có "divider" mới — chỉ là hàng con theo quy tắc L.

### I. Execution/activation (≙ activation bar của bản gốc)

Bản gốc dùng thanh activation (`++`/`--`) để cho thấy component đang thực thi. T-SEQ biểu diễn bằng **đánh số phân cấp** + **hàng return**:
- `N` = bước mức cao / trigger mới; `N.M` = message **gửi trong lúc callee của hàng `N` đang thực thi** (activation lồng nhau). Quan hệ cha–con = "execution của dòng cha còn đang mở".
- Hàng `N.M` nằm ngay dưới hàng `N`; chuỗi gọi lồng sâu `N.M.k`…
- **Không ngắt execution tại ranh giới step** (≙ I.1): nếu step kế tiếp vẫn do cùng component đang thực thi, không có trigger mới → tiếp tục đánh số `N.M+1` (không tăng `N`).
- **Nhánh `alt`/`else`** (≙ I.2): component đang thực thi khi vào `alt` vẫn còn thực thi ở cuối mỗi nhánh; mọi hàng trong fragment (kể cả `else` và `end`) đánh số `<số hàng mở fragment>.x`.
- Hàng `return` chỉ khi cần cho thấy giá trị trả về quan trọng; execution kết thúc ngầm khi hết hàng con.

### J. Combined fragments

- Dùng **`alt [điều kiện]`** cho MỌI nhánh điều kiện (kể cả một nhánh) — **KHÔNG dùng `opt`**. Nhánh còn lại: `else [điều kiện]`.
- `loop [điều kiện]` cho lặp (vd quét từng entry); `par` cho song song (vd rung thiết bị song song với ghi log); `break [điều kiện]` thoát sớm.
- Mỗi `alt/loop/par` có `end`; `else` chỉ trong `alt`/`par`.
- Một hàng message có thể kèm `alt/loop/par` ở cột Fragment: fragment mở **sau** message đó. Hàng fragment riêng: `From/To/Message/Args/Kind` = `—`.
- `ref [<SEQ_ID>]` = tham chiếu sequence khác (xem P).

### K. Guard condition

Điều kiện nằm trong ngoặc của fragment: `alt [match severity 3 and not alerted in last 10 s]`, `else [no match, allowlisted, or duplicate within 10 s]`. Guard là biểu thức tự nhiên/ngắn, kiểm được; ghi rõ ngưỡng (10 s, 300 ms) và mã SRS nếu có (`BR-007`).

### L. Đánh số (Astah style → số thập phân)

- Hàng đánh số thập phân phân cấp: `1`, `1.1`, `1.1.1`, `2`…; số không trùng, tăng dần theo thứ tự hàng; mọi tiền tố cha phải tồn tại.
- Mọi hàng trong fragment (kể cả `else`, `end`) mang `<số hàng mở fragment>.x`.
- Hàng `ref` có thể ở mức cao nhất.
- Không dùng đánh số tự động; không số trùng.

### M. Initialization pattern (3.1.1.2, `LD_<Function>_INIT_SQ_001`)

Init không có scenario SRS; nội dung do phân tích kiến trúc. **Pha khởi tạo của LiveApp:**

| Giai đoạn | Trigger | Nội dung |
|---|---|---|
| **Phase 1** — Khởi tạo process/DI | `System`: `Application.onCreate` / Hilt khởi tạo singleton | Tạo `BillingClient`, `AsrEngine` adapter…; đăng ký listener ở scope ứng dụng (vd `PurchasesUpdatedListener`) |
| **Phase 2** — Khởi tạo function/engine | `System`/`User`: session vào trạng thái cần thiết (vd `LIVE`), hoặc `ViewModel.init`/`Lifecycle.Started` | `LiveEngine` arm `GuardianEngine`; Guardian nạp `DictionaryStore.snapshot`, dựng chỉ mục; subscribe `AsrEngine.partials`; `LiveViewModel` collect `GuardianEngine.alerts` |
| **Phase 3** — Mất/khôi phục nguồn | Callback Android báo mất (`onError`, `AUDIOFOCUS_LOSS`, service disconnect) | Release tham chiếu → re-subscribe/restart (nối với trạng thái `PAUSED_INTERRUPTED`/`FALLBACK`/`RECOVERABLE` của SRS) |

Quy tắc:
- Hàng đầu: `From = System`, Message = sự kiện kích hoạt (vd `session state changed to LIVE`), `Note: Trigger: System`; `Input States:` nêu state tiền điều kiện.
- Mỗi **đăng ký Architectural** (ARCH_REGISTRY): một hàng `sync` kiểu `Receiver → Publisher: Publisher.flow()` với `Note: collector registered (architectural subscription)`.
- Nếu nguồn trả **snapshot hiện tại ngay khi subscribe** (`StateFlow`): ghi `Note: current value replayed on subscribe`.
- Kết thúc pha: `Note: Output: <Component> = Armed` (trạng thái "Ready").
- Phase 3 (mất nguồn) là **BẮT BUỘC** nếu SRS có scenario Exception tương ứng: hàng `async` callback → `self` release → hàng khởi động lại.

Ví dụ rút gọn (mẫu thật trong `sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md`):
```
| 1 | System | LiveEngine | session state changed to LIVE | — | sync | | Trigger: System |
| 1.1 | LiveEngine | GuardianEngine | GuardianEngine.arm(sessionId) | String → Result<Unit> | sync | | thread=Dispatchers.Default |
| 1.1.1 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot(sessionType) | SessionType → DictionarySnapshot | sync | | thread=Dispatchers.IO |
| 1.1.2 | GuardianEngine | GuardianEngine | build phrase index and allowlist (internal) | — | self | | Output: GuardianEngine = Armed |
| 1.1.3 | GuardianEngine | AsrEngine | AsrEngine.partials() | — → Flow<AsrPartial> | sync | | collector registered (architectural subscription) |
```

### N. Exit / cleanup pattern (≙ "Screen Exit — Integrated Cleanup")

Chỉ cho đăng ký **cấp feature** (collector/listener đăng ký khi màn hình/ViewModel/engine bắt đầu). Không có sequence riêng bắt buộc: **nhúng cleanup vào cuối sequence hành động thoát** (vd người dùng rời màn Live, phiên `ENDED`), hoặc (tùy chọn, khi chủ dự án muốn) một sequence `LD_<Function>_EXIT_SQ_001`.

Nguyên tắc: **bên đăng ký huỷ ở phía trên; bên cung cấp giữ nguyên các đăng ký phía dưới**.

| Tầng | Hành động khi thoát |
|---|---|
| ViewModel/Engine → nguồn Flow | Huỷ collector (`cancel` scope / `unregister`) — dùng `deregister_interface` ghi trong `ARCH_REGISTRY` |
| Adapter → Android | `release()`/`stopListening()` của `SpeechRecognizer`, `abandonAudioFocus`, dừng FGS khi phiên kết thúc |
| Dịch vụ cấp app (Billing, DI singleton) | KHÔNG huỷ — sống cả đời process |

Hàng mẫu: `| N | System | LiveViewModel | lifecycle onCleared | — | async | | Trigger: System |` rồi `| N.1 | LiveViewModel | GuardianEngine | cancel collection of GuardianEngine.alerts (internal) | — | self | | collector scope cancelled |`.

`Input States:` cho exit: các state đang chạy (`ASR state = Listening`, …).

### O. Component RELATED — chỉ luồng một phần

Khi một component **RELATED** (ngoài phạm vi SAD) tham gia, KHÔNG vẽ luồng nội bộ đầy đủ của nó. Dùng **một hàng `self` mô tả ngắn** rồi chỉ thể hiện message đi ra:
```
| 3 | SpeechRecognizer | SpeechRecognizer | recognize speech and produce partial hypotheses (internal, outside this SAD) | — | self | | RELATED: full behaviour belongs to the Android framework |
| 3.1 | SpeechRecognizer | AsrEngine | RecognitionListener.onPartialResults(partialResults) | Bundle → Unit | async | | thread=Main |
```
Quy tắc: hàng `self` mô tả có `Note: RELATED …` (≙ note màu vàng của bản gốc); chỉ **một** message đi ra; đánh số tiếp tục theo độ sâu; Related component không có hàng con nội bộ nào khác.

### P. Reference (`ref`) — tra cứu pre-condition

Mỗi action có thể phụ thuộc tiền xử lý đã xảy ra ở sequence khác. Dùng hàng `ref [SEQ_ID]` (phần mở rộng của policy; xem `sad-text-format.md` rule 6).

**P.1 — Các loại pre-condition cần ref**

| Loại pre-condition | Dấu hiệu | Sequence cần tra |
|---|---|---|
| Flow/callback đã được đăng ký | Hàng nhận `async` từ publisher nhưng không có bước đăng ký trong sequence | **Initialization** (`INIT`) |
| Engine/session đã được arm | Gọi `GuardianEngine.*` mà không có `arm` trong sequence | INIT hoặc sequence đưa engine vào `Armed` |
| Timer/đồng hồ đang chạy | Callback timer (Timeline milestone, panic countdown) mà không có bước start | Sequence nào start timer đó |
| Kết nối/nguồn đã sẵn sàng | Logic giả định `ASR state = Listening`, mạng, `BillingClient` ready | Sequence thiết lập nguồn |
| State machine ở trạng thái X | Guard `[state = X]` hoặc `Input States` | Sequence đưa nó vào X |
| Màn hình đang hiển thị | `Input States: Screen = S…` | Sequence điều hướng tới màn hình đó |

**P.2 — Tra Sequence ID từ chỉ mục (Bước 4.1)**

| Pre-condition | Cách match trong JSON |
|---|---|
| Flow `X.f` đã được subscribe | `provides.subscriptions` chứa `X.f` |
| Callback Android đã đăng ký | `provides.register_callbacks` chứa interface đó |
| Component Y ở state Z | `provides.output_states` chứa `"Y: Z"` |
| Timer/đồng hồ chạy | sequence có `steps`/`interfaces` start timer liên quan |
| Chưa match | Đọc `steps` của INIT/MAIN gần nhất → chọn sequence mô tả đúng pre-condition nhất |

Với mỗi mục trong `requires.input_states`: (1) **Exact/substring match** trên `provides.output_states`; (2) **Semantic match** — bỏ qualifier trong ngoặc `(...)` rồi thử lại; (3) **Context match** — đọc `steps` INIT/MAIN gần nhất. Match (bất kỳ bước) → **Found**; không → **Not Found** (xử lý theo 4.4).

**P.3 — Vị trí đặt ref**

`ref` đặt **trước** hàng đầu tiên cần pre-condition (trước khi component phụ thuộc được kích hoạt):

| Tình huống | Vị trí |
|---|---|
| Flow/callback đã subscribe trước khi publisher phát | Trước hàng `async` đầu tiên từ publisher |
| Engine đã Armed | Trước hàng đầu tiên dùng engine |
| State machine ở X | Trước hàng đầu tiên có guard `[state = X]` |
| Timer đã chạy | Trước hàng nhận callback timer |

Định dạng hàng: `| N | — | — | — | — | — | ref [<SEQ_ID>] | <mô tả pre-condition> |` (có thể kèm giới hạn bước trong Note: `Steps 1–3`). `SEQ_ID` phải tồn tại trong SAD; ref tới placeholder chưa điền = cảnh báo (bình thường tới khi điền).

### Q. User/system trigger pattern (thay cho Soft key / Hard key)

Khi Step 1 là hành động từ ngoài, chọn mẫu theo `Trigger:` của ma trận — KHÔNG tự suy từ câu chữ SRS.

| Trigger | Hàng đầu | Ghi chú |
|---|---|---|
| `Touch` | `User → <Screen>`: `tap "<nhãn>"` (hoặc `drag`, `long-press`…), `Note: Trigger: Touch` | Screen → ViewModel qua `ViewModel.onEvent(event)` (cổng `UiEvent`) |
| `MediaKey` | `User → MediaSession`: `press media key (play/pause)` → `MediaSession → LiveEngine: MediaSession.Callback.onMediaButtonEvent(mediaButtonIntent)` (`thread=Main`), `Note: Trigger: MediaKey` | Không coi `STREAM_SYSTEM` mute là đúng (SRS E.4) |
| `Voice` | `User → SpeechRecognizer`: `speak "<cụm>"`, rồi `SpeechRecognizer → AsrEngine`: `RecognitionListener.onPartialResults(...)` (`async`, `thread=Main`), `Note: Trigger: Voice` | Ngân sách 300 ms bắt đầu từ hàng nhận partial (NFR-PERF-001) |
| `System` | `System → <Component>`: sự kiện (`audio focus loss`, `incoming call`, `timer 15 phút`, `lifecycle onStop`), `Note: Trigger: System` | Component nhận là Platform hoặc Domain sở hữu bộ đếm |
| `Mixed` | `alt [touch: <nhãn>]` hàng Touch; `else [media key: <tên>]` hàng MediaKey; `end`; rồi hàng chung | Hai nguồn cùng dẫn tới một hàng kế tiếp |

Quy tắc: nếu không có model phần mềm cho nguồn vật lý trong SAD (chưa có `MediaSession` ở 2.2) → hàng `User → LiveEngine` trực tiếp + `A-nnn`.

### R. Thread handoff (thay cho Binder → worker thread)

Nhiều thành phần không xử lý trực tiếp trên luồng gọi mà **chuyển luồng**: callback Android trả về Main thread; emit vào `SharedFlow` được collector xử lý trên dispatcher khác; `withContext(Dispatchers.IO)` cho Room/mạng. Nếu biểu diễn liền mạch như inline, luồng bị ngắt đoạn (callback xuất hiện mà không có trigger rõ).

**R.1 Khi nào áp dụng:** có `withContext`/`launch(dispatcher)`/`flowOn`/`emit` tới collector chạy dispatcher khác/callback Android về `Main` giữa các hàng.
**KHÔNG áp dụng:** khi toàn bộ xử lý inline trên cùng luồng (vẽ `sync` bình thường); nhánh reject sớm (validation chạy trước khi chuyển luồng).

**R.2 Pattern:** một hàng `async` đánh dấu ranh giới + `Note: thread=<Dispatchers.Default|Main|IO|Handler…>`; callback quay về kèm `Note: thread=Main`.
```
| 3 | SpeechRecognizer | AsrEngine | RecognitionListener.onPartialResults(partialResults) | Bundle → Unit | async | | thread=Main; latency budget 300 ms starts here |
| 3.2 | AsrEngine | GuardianEngine | AsrEngine.partials() | — → AsrPartial | async | | emit on Flow; thread=Dispatchers.Default |
```

**R.3 Quy tắc quan trọng**
- **Mỗi ranh giới luồng là một hàng riêng** — không gộp chuỗi nhiều lần chuyển luồng thành một hàng.
- Tên luồng lấy từ thiết kế (Note hoặc `get_service_threads.py` khi đã có mã Kotlin); chưa có → mô tả `(worker coroutine)`.
- Đánh số: hàng chuyển luồng `N.M.k`; các bước xử lý trên luồng mới là hàng cùng cấp `N.M.(k+1)`… (giữ số phẳng, không lồng sâu theo hàng chuyển luồng).
- Đường nóng NFR-PERF-001 (partial → alert ≤ 300 ms p95): chỉ có tối đa các ranh giới `Main → Default` (nhận partial), `Default` (matcher, quyết định), `→ Main` (UiState); `ViolationLogger.record` và mọi I/O đi **async sang IO**, không nằm trên đường nóng.
- **Multi-hop:** nếu luồng mới lại chờ callback ngoài rồi chuyển luồng nữa → lặp pattern ở mỗi ranh giới.

**R.4 Phân biệt:** handoff (nội bộ một tiến trình) ≠ callback cross-component bình thường (`Publisher → Subscriber`). Hai mẫu có thể cùng xuất hiện ở một hàng (`async` + `thread=`).

---

## LƯU Ý QUAN TRỌNG

1. **Luôn đọc `scenario-components-mapping.md` + `rules/sad-text-format.md` trước** — không tự suy đoán quy tắc.
2. **Không tự chạy qua nhiều bước** — mỗi bước đợi người dùng xác nhận.
3. **Không tự ý thay đổi** phần người dùng không yêu cầu khi cập nhật.
4. **Chỉ bỏ qua scenario TBD** — không bỏ READY nào.
5. Task chỉ định Usecase/Scenario → chỉ xử lý các ma trận thuộc đó; không chỉ định → toàn bộ file, nhóm theo usecase.
6. **Dùng AskUserQuestion** cho mọi bước xác nhận quan trọng (scope, review, verify, ref) — không chỉ in text.
7. **Cập nhật mục Sequence (T-SEQ) theo nguyên tắc ghi qua `write_sequence.py`** — không xóa nội dung usecase đã có; mỗi sequence một khối, một dòng `**Sequence ID:**`.
8. **Mọi `alt` đều dùng `alt`** (kể cả một nhánh); **không dùng `opt`**; mỗi `alt/loop/par` có `end`.
9. **Đánh số thập phân thủ công**: tiền tố cha tồn tại, không trùng; hàng trong fragment mang tiền tố của hàng mở fragment.
10. **Thread handoff** (rule R): mỗi ranh giới luồng một hàng `async` + `thread=`.
11. **Không có sơ đồ**: không sinh `.puml/.png/mermaid`; không chèn ảnh vào SAD.
12. **Tool**: Windows dùng `py -3 -I tools/<script>.py`; không cần mạng.

---

## Q&A Log

Áp giao thức `.claude/commands/qa-log.md`.

### Collection Triggers

| Bước | Trigger | Loại | Tác động | Cách xử lý |
|---|---|---|---|---|
| Bước 2 | Mũi tên có interface `T.B.D Q-if-nn` trong ma trận | Q-if | High | Hỏi (Format 1/2) nếu chưa hỏi |
| Bước 2 | Phân loại trigger không chắc / ranh giới luồng chưa có trong thiết kế | `A-nnn` | Low–Med | Ghi A-nnn (không hỏi) |
| Bước 3.3 | `verify_sequence.py`: Message không có trong 2.4 / participant ngoài 2.2 / cặp `From→To` thiếu ở 2.3 | `A-nnn` (Interface/Design) | Med | Sửa SAD + ghi A-nnn |
| Bước 3.3 | Level 2: lệch ma trận ↔ T-SEQ không tự giải quyết được | Q-beh | Med | Hỏi người dùng |
| Bước 4.3 | Pre-condition không tìm thấy sequence → placeholder T.B.D hoặc bỏ qua | Q-beh | Med | Ghi Q-beh |

Mỗi mục được ghi vào `../../docs/SWE.2/QA/<FunctionID>_QA_Log.md` **ngay** sau khi có phản hồi/quyết định. Sau thông báo hoàn thành Bước 4.6 (hoặc 3.4 nếu bỏ Bước 4), in End-of-Session Summary theo `qa-log.md`.

---

## `[DORMANT: DIAGRAM_MODE=puml]` — Sinh sơ đồ sequence (chỉ khi chủ dự án nói rõ "bật puml")

Mặc định KHÔNG chạy. Khi `DIAGRAM_MODE=puml`, bảng T-SEQ vẫn là nguồn sự thật; sơ đồ là phụ. Nguyên tắc giữ lại từ phương pháp gốc, ví dụ trung tính theo LiveApp:

1. **Participant & box:** nhóm theo Layer (UI, Presentation, Domain, Data, Platform, Backend, External), mỗi nhóm một màu nền nhạt; MAIN có màu nhấn, RELATED màu mặc định; alias = tên component viết liền (vd `GuardianEngine`).
2. **Mũi tên:** `sync` = mũi tên đặc + reply đứt nét; `async` = mũi tên hở; `self` = mũi tên tự quay về; `create`/`destroy` = ký hiệu tạo/huỷ.
3. **Activation:** mở thanh thực thi (`++`) khi callee bắt đầu; đóng (`--`) khi trả về; không ngắt thanh tại divider step; không đóng giữa nhánh `alt` (đóng một lần sau `end`); handoff luồng = self-message `async` + note + activate lại.
4. **Fragment:** `alt/else/loop/par/break` ≙ cột `Fragment`; không dùng `opt`; guard trong ngoặc.
5. **Ref:** `ref over A, B : <pre-condition> - see <SEQ_ID>`; đặt trước hàng đầu tiên phụ thuộc.
6. **Đánh số:** thủ công dạng thập phân `N.M` trong nhãn (không autonumber).
7. **Tiêu đề:** `title` = Description của ma trận (thay `—` bằng ` - `).
8. **Đầu ra (chỉ ở chế độ puml):** một file `.puml` cho mỗi `<SEQ_ID>` ở `output/sequences/<Function>/`, chèn tham chiếu ảnh **bên cạnh** (không thay) khối T-SEQ. Không có công cụ render mặc định đi kèm repo này; việc render do chủ dự án chỉ định. Kiểm tra: `py -3 -I tools/verify_sequence.py --mode puml --puml <thư mục hoặc file>` (chỉ quét cú pháp chung, tối thiểu).
9. **Ví dụ trung tính:**
   ```
   participant "AsrEngine" as ASR
   participant "GuardianEngine" as GUARD
   ASR ->> GUARD : 3.2: Publish partial result\nAsrEngine.partials()
   activate GUARD
   GUARD -> GUARD : 3.3: Decide alert (internal)
   deactivate GUARD
   ```
