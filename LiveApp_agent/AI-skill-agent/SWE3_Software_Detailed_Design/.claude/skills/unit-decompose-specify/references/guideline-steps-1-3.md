# Project: LiveApp (LD) — SWE.3 SDD Guideline — Step 1–3 (bản tự chứa, rút gọn)

Phiên bản rút gọn. Giữ **phương pháp**: nhận diện input → phân rã unit → đặc tả unit.
Domain mẫu: Trợ lý Đạo diễn Livestream (matcher, guardian, teleprompter, ASR, dictionary, billing). Quy tắc override: `unit-naming-rules.md`, `interface-design-rules.md`.
Không có tài liệu spec ngoài (SYS.2, FW interface, màn hình Excel): phần thiếu → **agent tự thiết kế + ASSUMPTION** (QA Log).

---

# Step 1 — Identify Input Work Products

## 1.1 Xác định phạm vi SWE.3 (Target Component)

- **1 SDD = 1 component** = 1 module Gradle (`matcher`, `live-engine`, `asr`, `dict-store`, `sync`, `billing`, `ui`, `core`). Component ID lấy từ SAD §2.2 (`CMP-MATCH`...).
- Component được chỉ định bởi user/orchestrator. Mơ hồ (nhiều component trong cùng SAD, hoặc module chứa nhiều component) → hỏi **một câu** xác nhận; không đoán.
- Responsibility của component xác nhận bằng SAD §2.2 Description/Responsibilities. Component không có trong SAD → dừng, báo (SWE.2 chưa có).

## 1.2 Input bắt buộc

| Input | Vị trí | Dùng cho |
|---|---|---|
| SWE.1 SRS (Use Case → Scenario, Given/When/Then) | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` | Trace requirement; acceptance (ngưỡng đo được); Internal State |
| SWE.2 SAD (component, interface, mapping) | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` | Responsibility list; method của unit; external |
| `_COMMON/LIVEAPP_PROFILE.md` | workspace/agent | Ràng buộc kỹ thuật + C-1..C-4, BR-004 |

Một component có thể xuất hiện trong nhiều SAD function → đọc **toàn bộ SAD** có chứa Component ID đó; SRS tương ứng theo từng function.
Không yêu cầu bất kỳ tài liệu nào khác (Excel thao tác màn hình, FW interface, aar...). Màn hình lấy từ SRS §5.1 (S01–S14).

## 1.3 Input completeness

- **BLOCK**: scenario của component có `Then = T.B.D` (do SRS/SAD, không phải ASSUMPTION); không xác định được Component ID; mâu thuẫn SRS↔SAD chưa được user chọn.
- **WARN (không chặn)**: `Interfaces = T.B.D`, `*To be completed.*` ở mapping khác của component → agent thiết kế + ASSUMPTION.

---

# Step 2 — Software Unit Decomposition

Mục đích: xác định các **Software Unit** (đơn vị thiết kế/kiểm thử độc lập, mỗi unit = một năng lực nghiệp vụ có trace SWE.1) và các **Non-Unit Structural Element**
(Screen, ViewModel, Repository, Mapper, Model, DI Module...).

## 2.1.1 Phân tích Component Responsibilities

1. Quét mọi bảng Scenario-Components mapping (marker `<!-- MATRIX: <Scenario_ID> -->`), lấy step ở **cột của target component**.
2. Mỗi step = 1 dòng; consolidate dòng trùng giữa các scenario; viết lại bằng ngôn ngữ miền (vd "Search the forbidden phrase", không "call findForbidden").
3. Cross-check SRS: mỗi responsibility trace về ≥1 scenario SWE.1 (kèm mã FR/BR).
4. Cross-check màn hình (nếu có UI): hành vi nghiệp vụ trên S01–S14 phải có responsibility.
5. Output (hội thoại): `| No | SWE.1 Use Case | SWE.1 Scenario | SWE.2 Sequence | Screen | Responsibility |`.
Rule: không suy responsibility mà SAD/SRS không có; hành vi thuần hiển thị không phải responsibility domain.

## 2.1.2 Derive Candidate Units

Gom responsibility thành candidate theo `unit-naming-rules.md` §1–§2 (**override** guideline gốc): cặp (Business Intent, Primary Aggregate); đặt tên `<Verb><Object>UseCase`.
Tách bổ sung chỉ khi: có Cancel/Reset độc lập; outcome bulk khác chất; có màn hình riêng. KHÔNG tạo unit cho calculation/validation/mapping/adapter thiếu intent+outcome độc lập.
Mỗi responsibility thuộc đúng một candidate; mỗi candidate trình bằng **Unit Card**.

## 2.1.3 Validate Software Unit Boundaries

Mỗi candidate qua 8 activity; FAIL ≥1 → reject (1 dòng lý do):

1. Có **năng lực nghiệp vụ độc lập** (intent + outcome quan sát được), không chỉ bước kỹ thuật.
2. Trace được về ≥1 Use Case/Scenario SWE.1.
3. Nằm **trọn trong component** (không chiếm trách nhiệm component khác theo SAD).
4. Không phải UI (Screen/Composable) — thuộc §2.3.
5. Không phải Repository/DataSource (truy cập dữ liệu) — thuộc §2.3 (trừ Impl có logic data-access riêng, xác nhận theo SAD).
6. Không phải helper/validator/mapper/adapter thuần kỹ thuật.
7. Tên đúng pattern `<Verb><Object>UseCase`, động từ nghiệp vụ.
8. Granularity: không quá thô (nhiều intent) cũng không quá mịn (1 method = 1 unit).

Granularity rules: một unit ~ 1–6 method cùng intent; unit có > ~8 method hoặc ≥2 intent → xem xét tách; unit chỉ có 1 hàm CPU thuần không state → xem xét non-unit/algorithm trừ khi nó chính là năng lực nghiệp vụ của component (vd `DetectForbiddenPhraseUseCase`).

**Ví dụ Accepted**: `DetectForbiddenPhraseUseCase` (Detect × ForbiddenPhrase), `AdvanceTeleprompterOnMatchUseCase`, `RaiseGuardianAlertUseCase`.
**Ví dụ Rejected**: `NormalizeSyllables` (bước kỹ thuật → algorithm 3.x.5 của DetectForbiddenPhrase), `PhraseDao` (data access → §2.3 DataSource), `LiveViewModel` (→ §2.3 ViewModel).

## 2.1.4 Assign Unit IDs

`[Component_ID]_UT_[###]`, `-` → `_` (vd `CMP_MATCH_UT_001`); thứ tự theo thứ tự trình/duyệt; không đánh lại số khi unit bị reject sau khi đã cấp (bỏ số, không tái sử dụng). Ghi §2.2.

## 2.1.5 Identify Non-Unit Structural Elements

1. Phân tích responsibility của từng unit → suy ra phần tử hỗ trợ: Screen, ViewModel, UiState/UiEvent/UiEffect, Repository interface (+ Impl), DataSource, Mapper, Model, Hilt Module.
2. Xác định **owner** (unit sở hữu/dùng chính) + lý do KHÔNG phải unit.
3. Đủ 5 cột + Stereotype (xem SKILL Bước 8). Element chứa năng lực độc lập → promote thành unit.
4. Repository: dùng cách gom đã được user confirm ở class overview (interface-design-rules B.2).
5. ViewModel chứa logic nghiệp vụ (tính toán, quyết định) → không hợp lệ; tách thành UseCase (AR-04).

## 2.2 Software Unit Decomposition (§2.1 của SDD)

Do **PHASE_C** thực hiện: biểu diễn cấu trúc dưới dạng T-CLS (`finalize-design/references/decomposition-diagram-rules.md`). PHASE_A chỉ cung cấp class overview T-CLS draft (`class-overview-rules.md`).

---

# Step 3 — Specify Software Units

Mỗi unit một mục §3.x theo template SDD (3.x.1~3.x.7, thêm 3.x.8 khi gọi repository). Thứ tự làm: header → 3.x.1 → 3.x.2 → draft 3.x.6 → 3.x.3 → 3.x.4 → 3.x.5 → hoàn thiện 3.x.6 → 3.x.7 → 3.x.8.

## 3.1 Unit Header

`- Unit ID`, `- Description` (1 câu), `- SWE.1 Reference` (UC ID nguyên văn; nhiều UC cách nhau `, `), `- SWE.2 Reference` (Component ID nguyên văn SAD).

## 3.2 Responsibility (3.x.1)

2–4 câu, miền nghiệp vụ, văn chủ động, nêu **input → quyết định → outcome**. Cấm "manages/handles/orchestrates/delegates". Câu áp được cho unit bất kỳ = quá vague.
Ví dụ tốt: "Tìm các cụm từ cấm trong văn bản partial của ASR theo chỉ mục âm tiết của từ điển hiện hành, áp luật chống báo nhầm BR-007 và trả về danh sách trùng khớp có mức nghiêm trọng 1–3."

## 3.3 Internal State (3.x.2)

Chỉ dữ liệu unit **sở hữu độc quyền** (không truy cập từ ngoài). Mỗi attribute: tên, kiểu Kotlin, giá trị khởi tạo, ý nghĩa. Dữ liệu dùng chung với unit khác → 3.x.4 chứ không phải đây.
Unit không có state → "This unit is stateless — no persistent attributes."

## 3.4 Data Structures Definition (3.x.3)

Bảng 6 cột (xem template). Chỉ cấu trúc unit **định nghĩa hoặc tiêu thụ**; cấu trúc của unit khác → tham chiếu. Kind ∈ data class / sealed interface / enum class / value class. Origin & Source theo `interface-design-rules.md` A.6.
Không liệt kê getter/method ở đây. Không có cấu trúc mới → câu mẫu của template.

## 3.5 Global Variable / Shared Data Analysis (3.x.4)

Mọi dữ liệu dùng chung với unit/thread khác (singleton state, `StateFlow` chia sẻ, cache chỉ mục, bộ đếm) phải nêu: tên, kiểu, Access (Read/Write/Read-Write), unit chia sẻ, **cơ chế đồng thời**
(`Mutex`, `Atomic*`, single-writer `StateFlow`, confinement vào `limitedParallelism(1)`, immutable snapshot). Hai unit cùng ghi, không cơ chế → design defect, raise. Không có → câu mẫu.

## 3.6 Algorithm Design (3.x.5)

Với mỗi thuật toán không tầm thường: tên, mục đích, các bước/pseudocode (có độ phức tạp nếu liên quan NFR), Method ID sử dụng. **Bắt buộc** ghi phương án đã cân nhắc nhưng loại + lý do
(vd "Levenshtein toàn văn bản: loại — O(n·m) vượt ngân sách 300 ms; chọn trie âm tiết + Smith-Waterman cửa sổ 2 câu"). Hằng số/ngưỡng lấy từ SRS (BR-006: N=12 âm tiết; điểm 1/0.7/−0.5) — ghi mã nguồn.
Thuật toán chỉ có 1 phương án → nói rõ. Không có → câu mẫu.

## 3.7 Interface Specification (3.x.6)

Mỗi method một mục `3.x.6.y`. 8 sub-step (áp dụng cùng `interface-design-rules.md` — override):

1. **Identity**: Method ID `[Unit_ID]_MT_[uid]`; Signature Kotlin; tên domain verb+noun; Type ∈ Sync getter / Action (suspend) / Observe / Event (A.2).
2. **Input**: mỗi tham số → Name, Signal ID (§5), Description. Không redefine range/đơn vị ở đây. Input có điều kiện → nêu điều kiện trong Description.
3. **Output**: chỉ đại lượng miền có Signal ID. Cờ boolean và mã lỗi KHÔNG là Output — thuộc Return.
4. **Return**: Type + ý nghĩa từng Value (enum/sealed). Dùng sealed result, không `Boolean` mơ hồ, cho method có thể fail (chỉ Action).
5. **Flow / Callbacks (Optional)**: cho Observe/Event — tên Flow, kiểu phần tử, điều kiện phát. Bắt buộc với method kiểu Observe/Event; bỏ với Sync getter/Action thuần.
6. **Pre-conditions (Optional)**: điều kiện trạng thái, phụ thuộc, **thread/dispatcher** (A.8). Là yêu cầu hệ thống, không phải range tín hiệu. Không thoả → method trả mã lỗi tương ứng, không hành vi vô định.
7. **Post-conditions (Optional)**: bảo đảm khi thành công; khi lỗi trạng thái không đổi, không tác dụng phụ một phần.
8. **Error handling** (Action): mỗi mã lỗi → When / System Behavior (quan sát được, kiểm thử được) / Caller Action. Không silent failure.

Rules: mọi Signal ID ở Input/Output phải có ở §5 (không tự bịa cục bộ); Method ID duy nhất trong unit; tên method đã baseline không đổi âm thầm (đổi → ghi Record of Change).

Ví dụ (rút gọn):

```text
Method: findForbidden
  Method ID: CMP_MATCH_UT_001_MT_001
  Signature: fun findForbidden(partialText: String, index: PhraseIndex): List<MatchHit>
  Type: Sync getter  (CPU thuần, không suspend)
  Input : partialText — SIG_Matcher_001 — văn bản partial ASR
  Return: List<MatchHit> — rỗng nếu không có cụm cấm
  Pre-conditions: 1. index đã nạp; 2. gọi trên matcherDispatcher
  Post-conditions: không thay đổi state của unit ngoài cửa sổ chống lặp
```

## 3.8 State Machines (3.x.7) — Mandatory / Optional

Dùng Internal State (3.x.2) làm input chính; State Machine hình thức hoá vòng đời của **một** attribute.

**MANDATORY khi TẤT CẢ đúng:**
1. Internal State có attribute thể hiện lifecycle/mode/status (vd `GuardianState`, `SessionPhase`, `AsrState`) — không phải giá trị cache thuần.
2. Cùng một method ở các trạng thái khác nhau cho hành vi khác (kết quả/hiệu ứng khác, hoặc bị từ chối ở trạng thái này, chấp nhận ở trạng thái khác).
3. Có ≥3 trạng thái, HOẶC 2 trạng thái với ≥1 transition có guard.

**OPTIONAL (bỏ) khi BẤT KỲ đúng:** (1) unit stateless; (2) chỉ cache dữ liệu thuần mà mọi method hành xử như nhau; (3) ≤2 trạng thái, một transition vô điều kiện một chiều (mô tả bằng 1 câu trong 3.x.1).

**Ghi quyết định cho MỌI unit**: Mandatory → khối T-STM; Optional → "Not applicable — <attribute/unit> has no lifecycle-dependent behavior; see Internal State (3.x.2)."

**T-STM** (`#### State Machine: SM_<Unit_ID> — <tên>`, `Initial: ... · Final: ...`, bảng `# | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú`):
- Mỗi state khớp một giá trị attribute 3.x.2; mỗi trigger trace về Method ID (3.x.6) hoặc external event có tên; internal transition (từ chối/chấp nhận không đổi state) ghi với From = To.
- Rule: Mandatory mà bỏ trống hoặc ghi Optional không có lập luận = finding (non-conformity). Optional vẫn phải có câu lập luận.
- Bảng T-STM là dạng chính (không còn "diagram"); với > 7 state vẫn dùng một bảng, nhóm theo From State.

Decision table mẫu (trình trong báo cáo):

| Unit | Attribute | Behavior varies by state? | Decision | Reason |
|---|---|---|---|---|
| `EnterSmartPauseUseCase` | `pauseState: ACTIVE / PAUSED_AUTO / PAUSED_MANUAL` | Có — `resume()` bị từ chối khi `ACTIVE` | **Mandatory** | 3 trạng thái, guard theo FR-LIVE-003 |
| `DetectForbiddenPhraseUseCase` | `lastAlertAt: MutableMap<String, Long>` | Không — mọi lần gọi cùng logic | **Optional** | Là cache thời điểm, không phải lifecycle |
| `RaiseGuardianAlertUseCase` | (stateless) | N/A | **Optional** | Stateless |
