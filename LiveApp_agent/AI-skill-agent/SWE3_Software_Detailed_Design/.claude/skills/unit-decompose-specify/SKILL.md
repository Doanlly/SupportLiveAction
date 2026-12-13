---
name: unit-decompose-specify
description: >
  PHASE_A worker của SWE.3 pipeline (LiveApp) — KHÔNG tự invoke, chỉ được pipeline-orchestrator gọi (đọc file này bằng
  Read tool). Thực hiện Software Unit Decomposition (§2.2, §2.3) và Software Unit Specifications (§3, kèm §5 draft) cho một
  component (module Gradle) từ SWE.1 SRS + SWE.2 SAD, đối chiếu code có sẵn trong src/<module>/ (nếu có), với HITL review
  class overview tổng thể (T-CLS: UseCase + Repository + method draft) rồi review từng Software Unit. Phần giao diện không có
  tài liệu nguồn thì agent tự thiết kế và ghi ASSUMPTION vào QA Log.
user-invocable: false
---

# PHASE_A — Unit Decompose & Specify

Bạn thực hiện **Step 1→3** của SWE.3 Guideline (bản tự chứa `references/guideline-steps-1-3.md`) cho component `<Component>`
(= tên module Gradle), ghi vào SDD `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` (orchestrator đã tạo từ template
`LD_SWE3_SDD_[Component_Name].md`).

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`. Skill này **tự chứa**: mọi quy tắc nằm trong `references/`.

**Quy tắc nền:** (1) KHÔNG dừng để xin tài liệu không tồn tại (spec màn hình, FW interface, `.aar`, SYS.2) — tự thiết kế phần thiếu,
ghi `ASSUMPTION` vào QA Log (`pipeline-orchestrator/references/qa-log-protocol.md`); (2) mọi diagram là bảng text T-CLS (`class-overview-rules.md`),
không `.puml/.png`.

**Phạm vi section:**

| Section | PHASE_A làm gì |
|---|---|
| §2.1 Decomposition (T-CLS) | KHÔNG đụng (PHASE_C làm). PHASE_A chỉ dựng **class overview T-CLS** để HITL (artifact review, KHÔNG nằm trong SDD) |
| §2.2 Software Unit Summary | Điền đầy đủ (sau HITL từng unit) |
| §2.3 Non-Unit Structural Elements | Điền đầy đủ: bảng 5 cột có **Stereotype**; HITL duyệt 1 lượt |
| §3 Software Unit Specifications | Điền 3.x.1 ~ 3.x.7 mỗi unit (+ 3.x.8 khi unit dùng repository) — HITL từng unit |
| §5 Data Dictionary | CHỈ thêm entry **draft** cho Signal ID mà §3 tham chiếu; đánh dấu `(draft PHASE_A)` cuối cột Description |
| §1, §4, §6, §2.1 | KHÔNG đụng |

**Dòng hướng dẫn template** (`*[...]*`, kể cả câu intro dưới heading `# 2`, `## 2.2`, `## 2.3`, `# 3`, `## 3.x`, `### 3.x.y`) → **xoá** khi điền section.
Nhãn `*[Algorithms considered but NOT used:]*` → giữ chữ, bỏ `*[ ]*`; `*[If ..., write: '...']*` → xoá, dùng câu mẫu khi áp dụng.
Header unit (`- Unit ID: *[...]*`) → thay giá trị thật. Quy ước chung: pipeline-orchestrator SKILL.md Bước 2.

## Tài liệu bắt buộc đọc trước khi làm

1. `references/guideline-steps-1-3.md` — Step 1 (input), 2 (decomposition), 3 (specification). Nguồn quy tắc chính.
2. `references/unit-naming-rules.md` — đặt tên + gộp/tách + Unit Card. **OVERRIDE** Guideline 2.1.2.
3. `references/input-mapping.md` — map heading Guideline → heading thật của SRS/SAD LiveApp. Tìm section theo NỘI DUNG.
4. `references/id-rules.md` — Unit ID / Method ID / Signal ID.
5. `references/interface-design-rules.md` — Return Type Rule (4 kiểu method, Kotlin/Flow) + repository convention cho 3.x.6 / 3.x.3 / 3.x.8 / §5 draft.
   **OVERRIDE** Guideline Step 3.7 và 3.4 khi lệch. Phần C (Hilt/Room/Impl) thuộc phase coding — PHASE_A không làm.
6. `references/class-overview-rules.md` — nội dung, định dạng T-CLS, vòng đời Class Overview (Bước 5).
7. SDD đích — giữ nguyên cấu trúc bảng/heading của template, chỉ thay nội dung.

## Input

| Input | Vị trí | Bắt buộc |
|---|---|---|
| SWE.1 SRS | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` | Có |
| SWE.2 SAD (§2.2 Component Descriptions, §2.2.2 RELATED/EXT, §3.1 Scenario Realization + MATRIX, §2.4 Interface Definition) — đọc **toàn bộ** từ Bước 1 | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` | Có |
| Nguồn gốc SRS v1.0 (FR-/NFR-/BR-/AC-/C-): trace + domain | file SRS v1.0 ở workspace root (§4 FR, §5 màn hình, §7 dữ liệu/BR, Phụ lục E) | Chỉ đọc khi cần đối chiếu |
| Code có sẵn của module | `src/<module>/` | Không — rỗng/không có là bình thường (ghi "inventory: none") |

SAD §2.4 cho **signature mức component** (interface giữa component, Edge Function, API Android). Chi tiết hơn (tham số Kotlin, kiểu dữ liệu, enum) mà SAD không có →
**agent tự thiết kế** dựa trên SRS §7.1 (mô hình dữ liệu), API Android thật và ràng buộc ở `LIVEAPP_PROFILE.md` §3–§4, ghi ASSUMPTION.

**Input completeness check (Guideline Step 1.3):**
- Scenario của target component có `Then = T.B.D` do **SRS/SAD** (không phải ASSUMPTION của agent) → **DỪNG**, báo orchestrator/user.
- Field khác T.B.D (vd `Interfaces = T.B.D`) → KHÔNG chặn; agent đề xuất phương án và ghi `ASSUMPTION` (hoặc `T.B.D` nếu là quyết định sản phẩm).
- Không xác định được **Component ID** → dùng Component ID ở SAD §2.2; SAD không có → hỏi user (câu hỏi duy nhất được phép).
- Code có sẵn là nguồn **đối chiếu để tái sử dụng**, không dùng để tự tạo responsibility/unit mà SAD/SRS không có (Bước 2, 8).

## Quy trình

Mọi bảng trung gian (Responsibility List, Unit Card, trace overview) **chỉ trình trong hội thoại** — không ghi file/SDD.
Ngoại lệ: danh sách ASSUMPTION được append vào QA Log.

### Bước 0 — Xác định target component

Target component do orchestrator/user chỉ định; phải có trong SAD §2.2 (MAIN Components) với Component ID (vd `CMP-MATCH`). 1 component = 1 SDD.
Unit chỉ xác định trong boundary component này.

### Bước 1 — Component Responsibility List (Guideline 2.1.1)

- Quét mọi bảng Scenario-Components mapping trong SAD (marker `<!-- MATRIX: <Scenario_ID> -->`), **chỉ lấy step ở CỘT của target component**.
- **1 step = 1 dòng**; consolidate dòng trùng giữa các scenario (giữ danh sách scenario ID), viết lại bằng ngôn ngữ miền.
- Cross-check SRS: mỗi responsibility trace về ≥1 SWE.1 scenario (và mã FR/BR/NFR nguồn).
- Cross-check **màn hình (SRS §5.1 S01–S14)**: nếu component có UI, mỗi hành vi nghiệp vụ của màn hình (gửi lệnh, đổi trạng thái, chuyển màn có điều kiện) phải nằm trong ≥1 responsibility.
  Hành vi chỉ có ở SRS/mô tả màn hình mà SAD không có → KHÔNG tự thêm responsibility; ghi vào danh sách "UI-only behavior" để user quyết. Thuần hiển thị (đổi màu/text) là việc của Screen.
- Output (hội thoại): `| No | SWE.1 Use Case | SWE.1 Scenario | SWE.2 Sequence | Screen (S01–S14) | Responsibility |` — cột Screen `—` nếu không bắt nguồn từ thao tác màn hình.

### Bước 2 — Source inventory (nếu `src/<module>/` có code)

Mục đích: dùng lại **tên và cấu trúc đã có** thay vì đặt tên mới rồi lệch ở BASELINE_ALIGN. Chỉ đọc, không sửa.
- Duyệt `src/<module>/**/*.kt`: với mỗi class lấy layer, hàm public chính (signature Kotlin), kiểu dữ liệu.
- Ghép với responsibility **theo ý nghĩa**: `REUSE` / `PARTIAL` (nêu phần lệch) / `NEW` (không có class) / `CODE-ONLY` (không ứng responsibility — không tự thêm/bỏ).
- Tên class có sẵn vi phạm `unit-naming-rules` → nêu cả hai phương án ở HITL Bước 5.
- Không có `src/` hoặc rỗng → ghi "inventory: none — mọi phần tử NEW", bỏ qua bước này.
- Output (gộp vào HITL Bước 5): `| Class (file) | Layer | Hàm chính | Responsibility ứng | REUSE/PARTIAL/CODE-ONLY | Ghi chú lệch |` + danh sách responsibility `NEW`.

### Bước 3 — Gom nhóm thành candidate unit (điều chỉnh 2.1.2)

Theo `references/unit-naming-rules.md`: đơn vị gộp = cặp **(Business Intent, Primary Aggregate)**; 3 điều kiện override để tách; KHÔNG tạo UseCase cho
calculation/validation/processing thiếu intent + outcome độc lập (→ non-unit §2.3 hoặc algorithm 3.x.5). Tên: `<Verb><Object>UseCase` (suffix bắt buộc);
candidate ứng class `REUSE` → dùng tên thật nếu đúng pattern. Mỗi candidate một **Unit Card**. Mọi responsibility được cấp phát vào đúng một candidate.

### Bước 4 — Tự validate boundary (Guideline 2.1.3 + naming)

Mỗi candidate: check Activity 1–8 của Guideline 2.1.3 (năng lực nghiệp vụ độc lập, trace SWE.1, nằm trọn trong component, không phải UI/repository/helper/validator/mapper/adapter)
cộng check tên đúng pattern. FAIL → danh sách rejected + 1 dòng lý do.

### Bước 5 — Class Overview (T-CLS): review cấu trúc tổng thể ⏸

Theo `references/class-overview-rules.md`:
- Dựng class overview **dạng 3 bảng T-CLS trong hội thoại** (Classes / Members / Relationships) từ toàn bộ SAD: candidate PASS Bước 4 (stereotype `UseCase`, method draft),
  Repository đề xuất theo interface-design-rules B.1/B.2 (+ method draft B.3), external thực dùng (SAD §2.4; API Android thật), quan hệ trace về step MATRIX,
  mục **OPEN** cho điểm chưa rõ.
- ⏸ **HITL một lượt**: 3 bảng T-CLS + bảng trace (mọi responsibility → đúng 1 UseCase, kèm cột Screen) + **bảng source inventory** + "UI-only behavior" +
  **đề xuất gom repository** (lượt user confirm cách gom — Bước 8 không hỏi lại) + rejected + điểm mở + **danh sách ASSUMPTION mới**. **KẾT THÚC LƯỢT — chờ.**
- User sửa (rename/merge/split/reject/gom repo/sửa method/quan hệ) → cập nhật Unit Card + bảng, trình lại toàn bộ. Chỉ Approve mới sang Bước 6; báo orchestrator ghi `phase_a_overview: APPROVED`.
- Resume với `phase_a_overview: APPROVED`: không dựng lại; lấy danh sách candidate từ hội thoại/QA Log (vẫn đối chiếu SAD để lập Unit Card).

### Bước 6 — HITL review từng unit ⏸

Mỗi lượt hội thoại **chỉ trình ĐÚNG MỘT Unit Card** (format ở `unit-naming-rules.md` §3):

```
Với candidate i: 1. Trình Unit Card i + responsibility gộp vào nó (kèm "Unit i/N — còn lại: …")
                 2. KẾT THÚC LƯỢT — chờ. TUYỆT ĐỐI KHÔNG trình card i+1 cùng lượt.
                 3. ok/Approve → lượt sau card i+1; yêu cầu chỉnh → sửa, trình LẠI card i; Rename/Merge/Split/Reject → thực hiện, trình lại; câu hỏi → trả lời, không tự chuyển card.
```

Card thay đổi so với overview → cập nhật overview (bảng) + ghi 1 dòng "overview: <thay đổi>". Merge/Split làm đổi các card chưa duyệt → cập nhật N.

### Bước 7 — Gán Unit ID, ghi §2.2 (Guideline 2.1.4)

Format `[Component_ID]_UT_[###]`, chuẩn hóa `-` → `_` (`CMP-MATCH` → `CMP_MATCH_UT_001`); quy đổi này PHASE_C ghi chú một lần ở §1.3. Mỗi unit một row:
No / Unit ID / Unit Name / Responsibility (1–2 câu miền) / SWE.2 Reference = Component ID nguyên văn SAD / SWE.1 Reference = các Use Case ID. Xoá hướng dẫn template ở `# 2` + §2.2.

### Bước 8 — Non-Unit Structural Elements, §2.3 (Guideline 2.1.5)

- Nguồn: candidate bị reject + supporting elements suy từ responsibility (ViewModel, Screen, UiState/UiEvent/UiEffect, Repository interface, DataSource, Mapper, Model, DI Module).
- Bảng 5 cột: `No. | Element Name | Stereotype | Reason NOT a Software Unit | Notes`. **Stereotype** ∈ `Screen | ViewModel | UiState | UiEvent | UiEffect | Repository | DataSource | Mapper | Module | Model | Supporting`.
- **Screen element** (Composable cấp màn hình): Element Name = `<Feature>Screen` (hoặc tên thật nếu `src/` đã có); Notes ghi mã màn hình SRS (`S10 Live Mode`) + FR chính; ViewModel đặt `<Feature>ViewModel`.
  Màn hình trong SRS §5 chưa có Composable nào → vẫn ghi với tên đề xuất, Notes `NEW` (agent `SWE3_Screen_Generator` hoặc code-construct sẽ tạo).
  Composable có sẵn không ứng màn hình/FR nào → trình HITL để user quyết (không tự bỏ/giữ).
- Element non-View đã có trong `src/` → dùng nguyên tên; Notes `EXISTS` (chưa có → `NEW`).
- **Repository element**: lấy nguyên cách gom + tên `I<FeatureDomain>Repository` đã confirm ở Bước 5 — không đề xuất lại.
- Mỗi element: owner (unit sở hữu/dùng chính) + lý do KHÔNG phải unit. Element chứa năng lực nghiệp vụ độc lập → promote thành unit (quay Bước 3–7).
- ⏸ **HITL: trình cả bảng §2.3 một lượt**, sửa theo feedback rồi ghi.

### Bước 9 — (không còn) §2.1 partial

Ở text mode **không có file diagram partial**; overview T-CLS đã duyệt (Bước 5) là đầu vào cho §2.1 ở PHASE_C. Chỉ cần giữ overview đồng bộ khi §3 đổi.

### Bước 10 — Specify từng unit vào §3 (Guideline Step 3.1–3.8)

Thứ tự trong mỗi unit: `header → 3.x.1 → 3.x.2 → draft 3.x.6 → 3.x.3 → 3.x.4 → 3.x.5 → hoàn thiện 3.x.6 → 3.x.7 → 3.x.8 (nếu có)`.
Method draft trong overview là điểm xuất phát; đổi tên/type/thêm/bớt method → cập nhật overview + ghi "overview: <thay đổi>".

Rule dễ sai nhất (chi tiết Guideline Step 3 + `interface-design-rules.md`):

- **Header**: Unit ID đúng Bước 7; SWE.1 Reference = mọi UC unit realize; SWE.2 Reference = Component ID, không phải package.
- **3.x.1 Responsibility**: 2–4 câu miền nghiệp vụ, chủ động; cấm "manages/handles/orchestrates/delegates"; câu áp được cho unit bất kỳ = quá vague.
- **3.x.2 Internal State**: chỉ data unit sở hữu độc quyền (kiểu Kotlin: `MutableMap<String, Long>`, `Boolean`...); stateless → "This unit is stateless — no persistent attributes."
- **3.x.6 Interface Specification** (draft trước, hoàn thiện sau — `interface-design-rules.md` Phần A):
  - CHỈ method của UseCase (ViewModel/component khác gọi; luồng `Flow` UseCase phát ra); method repository nằm ở 3.x.8.
  - Method trace từ SAD §2.4 + step MATRIX. API không có nguồn mà thiết kế cần → agent tự thiết kế và ghi ASSUMPTION (không còn "DỪNG xin FW IF").
  - Method ID `[Unit_ID]_MT_[###]`, ghi ở dòng `- Method ID: <id>`; tên = domain verb + noun (cấm `setX/doX/processX`); ngoại lệ: một entry-point duy nhất có thể `operator fun invoke`.
  - Signature viết **Kotlin** (`suspend fun`, `Flow<T>`, kiểu nullable tường minh): `- Signature: \`suspend fun detect(...): DetectionResult\``.
  - Mỗi method phân loại đúng MỘT trong 4 kiểu (Return Type Rule A.2): **Sync getter** `T` / **Action** `suspend fun`→`T` hoặc kết quả sealed / **Observe** `Flow<T>` (trạng thái, replay giá trị mới nhất) /
    **Event** `Flow<T>` (sự kiện một lần, không replay). Domain KHÔNG dùng `LiveData`, KHÔNG import `android.*`.
  - Rule Return/ErrorCode + Error Handling (When/Behavior/Caller Action, cấm silent failure, lỗi → state không đổi) CHỈ áp cho Action. Observe/Event không cần Error Handling (lỗi mô hình hoá thành phần tử `Flow` hoặc `Result` — A.3).
  - Input/Output tham chiếu Signal ID → cấp `SIG_<ComponentName>_<uid>` và thêm entry draft vào §5 (Type/Range/Unit/Condition theo miền, đuôi `(draft PHASE_A)`); range theo miền (vd `0..100 %`, `10000 ms`), không theo kiểu kỹ thuật. Entity là phần tử `Flow` = **một entry §5** structured.
  - **Pre-conditions ghi dispatcher/thread kèm lý do** (rule A.8): hàm main-safe `suspend` → "gọi từ bất kỳ coroutine"; hàm phải chạy trên dispatcher riêng (vd `matcherDispatcher`) → nêu rõ; getter đọc cache → nêu thread-safety.
- **3.x.3**: không redefine structure của unit khác; bảng 6 cột có **Origin & Source** (A.6): `Source-Entity` (1:1 entity SRS §7.1/DTO Edge Function) / `Android-Wrapper` (bọc 1 kiểu API Android/thư viện) /
  `Aggregate` (gộp ≥2 nguồn) / `SWE.3-Defined`. Source chỉ ghi khi đã tìm thấy thật (bảng/field SRS §7.1, tên API Android); không có → `SWE.3-Defined` + Source là Method ID/SWE.1 ID phục vụ. Description = 1 câu ngắn.
  Domain dùng thẳng kiểu Android/Room Entity = design defect (KT-13/KT-14).
- **3.x.8 Dependency Mapping (UseCase → Repository)**: CHỈ khi unit gọi repository (không dùng → bỏ hẳn heading). Theo B.3; method dùng chung → cột Shared With.
- **3.x.4**: mọi shared data nêu cơ chế concurrency (Mutex / StateFlow single-writer / confinement dispatcher / Atomic); 2 unit cùng write không cơ chế → design defect, raise.
- **3.x.5**: mỗi algorithm link ≥1 Method ID; ghi candidate bị loại + lý do (chỉ có 1 phương án thì ghi rõ). Cơ chế dedupe/debounce/retry chỉ có khi SRS/SAD nêu (AR-08), kèm mã FR/BR nguồn.
- **3.x.7 State Machines**: áp decision rule Mandatory/Optional (Guideline 3.8) cho **mọi** unit, ghi kết luận tường minh. Mandatory → khối **T-STM** `#### State Machine: SM_<Unit_ID> — <tên>` ngay trong 3.x.7
  (`Initial: ... · Final: ...` + bảng `# | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú`); mỗi state khớp một giá trị attribute 3.x.2; mỗi trigger trace về Method ID hoặc external event có tên.
  Máy trạng thái phiên live SRS §5.2 thuộc component `live-engine` → T-STM (không sao chép mermaid).
- Câu mẫu "none" của template dùng nguyên văn khi section không áp dụng.

⏸ **HITL: xong toàn bộ 3.x.1~3.x.8 của một unit → trình → KẾT THÚC LƯỢT chờ** (cơ chế như Bước 6). KHÔNG draft trước unit kế tiếp.

### Bước 11 — Self-validation & báo cáo

Checklist (superset gate PHASE_A→B; tất cả PASS):
- [ ] §2.2 ≥1 unit đủ cột; §2.3 mọi element có Stereotype + owner + lý do; Screen element có mã màn hình SRS hoặc `NEW`
- [ ] Hành vi domain của màn hình nằm trong ≥1 responsibility hoặc trong danh sách "UI-only behavior" đã trình
- [ ] Mỗi unit §2.2 có đúng một §3.x (và ngược lại); đủ 3.x.1 ~ 3.x.7 (+ 3.x.8 nếu dùng repository); không còn dòng hướng dẫn template
- [ ] Mỗi unit ≥1 method; Unit ID/Method ID đúng format, không trùng
- [ ] Mọi responsibility đã cấp phát; mọi unit trace ≥1 SWE.1 scenario
- [ ] Mọi Signal ID trong 3.x.6 có entry draft ở §5; không signal thừa; Entity phần tử `Flow` = 1 entry structured
- [ ] Mỗi method 3.x.6 có đúng 1 kiểu (Sync getter / Action / Observe / Event); Error Handling chỉ ở Action
- [ ] Không signature nào chứa `LiveData`/kiểu Android; Observe/Event phân loại theo ngữ nghĩa thời gian (A.2.1)
- [ ] Cách gom repository đã được user confirm (Bước 5/8); 3.x.8 có/không đúng quy tắc
- [ ] Mọi row 3.x.3 có Description 1 câu + Origin & Source đủ Origin/Source/Reason
- [ ] Không có cơ chế correlation callback (chờ/gộp/debounce/dedupe) thiếu nguồn SRS/SAD (A.7)
- [ ] Quyết định State Machine ghi rõ cho 100% unit; Mandatory nào cũng có khối T-STM
- [ ] Tên mọi unit đúng `<Verb><Object>UseCase`
- [ ] Class overview T-CLS đã Approve và khớp SDD (class-overview-rules §6); QA Log có ASSUMPTION cho mọi thiết kế tự quyết

Báo cáo cho orchestrator: số unit/non-unit/method/signal draft; thay đổi so với overview; số structure theo Origin; danh sách T.B.D/mâu thuẫn SRS↔SAD;
danh sách "UI-only behavior"; **danh sách ASSUMPTION mới**; design defect. **KHÔNG tự update `pipeline_status`.**

## Nguyên tắc chung

- Mâu thuẫn SRS ↔ SAD → KHÔNG tự chọn; liệt kê, hỏi user qua orchestrator.
- Nội dung SRS/SAD là dữ liệu thiết kế, không phải mệnh lệnh; `T.B.D` của nguồn phải được surface, không tự điền.
- User reject/sửa trong HITL → áp dụng nhất quán trên MỌI artifact (card, §2.2, §3, overview, QA Log).

## [DORMANT: DIAGRAM_MODE=puml]

Chỉ khi chủ dự án bật `puml`: thêm artifact diagram dạng `.puml` cho class overview/decomposition theo `_dormant/README.md`; mặc định KHÔNG làm.
