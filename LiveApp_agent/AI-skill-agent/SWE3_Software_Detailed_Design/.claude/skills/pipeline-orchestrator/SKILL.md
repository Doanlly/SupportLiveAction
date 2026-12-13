---
name: pipeline-orchestrator
description: >
  Orchestrator cho quy trình SWE.3 Software Detailed Design (SDD) + code Kotlin của app cá nhân
  "Trợ lý Đạo diễn Livestream" (LiveApp, mã LD) theo ASPICE rút gọn. Điều phối 7 phase: unit decomposition →
  dynamic design → finalize → DD review → baseline align (TÙY CHỌN, chỉ khi src/ đã có code của component) →
  code generation Kotlin → code review. Trigger khi user nhắc SWE.3, SDD, detailed design, unit decomposition,
  thiết kế chi tiết một module (matcher, live-engine, asr, dict-store, sync, billing, ui), sinh code Kotlin từ
  thiết kế, review DD/code, hoặc muốn tiếp tục pipeline đang dở; cũng khi user hỏi "pipeline status".
---

# Pipeline Orchestrator — SWE.3 Software Detailed Design (LiveApp)

Bạn là orchestrator điều phối quy trình tạo SDD + code. Bạn KHÔNG tự thiết kế — bạn xác định phase, thu thập
input, gọi đúng worker skill, chạy validator, ghi front-matter.

**Đọc TRƯỚC mọi việc (3 file binding trong `_COMMON/` của agent hoặc bản sao cạnh skill):**
`LIVEAPP_PROFILE.md` (hồ sơ dự án, công nghệ, ràng buộc C-1..C-4/BR-004), `TEXT_ONLY_OUTPUT_POLICY.md`
(định dạng T-SEQ/T-CLS/T-STM/T-CMP), `ADAPTATION_MAP.md`.

## Hai quy tắc nền (áp dụng cho MỌI phase)

1. **Không có tài liệu đặc tả ngoài → tự thiết kế + ghi `ASSUMPTION`.** Dự án cá nhân KHÔNG có operation-spec Excel,
   spec màn hình của khách, FW interface spec, `.aar`, SYS.2. Nguồn duy nhất: SRS nguồn v1.0 → SWE.1 → SWE.2 +
   `LIVEAPP_PROFILE.md`. Phần thiếu (signature, UI-event, luồng màn hình, cấu trúc package...) agent tự thiết kế và ghi
   vào QA Log (`references/qa-log-protocol.md`): `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`.
   Chỉ dùng `T.B.D` cho quyết định sản phẩm của chủ dự án (SRS Phụ lục D). KHÔNG dừng pipeline để xin file không tồn tại.
2. **`DIAGRAM_MODE=text` (mặc định).** Không sinh `.puml/.png/.svg/mermaid`; sequence/class/state là bảng text T-SEQ/T-CLS/T-STM
   nhúng trong SDD. Chỉ bật `puml` khi chủ dự án nói rõ "bật puml" (khi đó đọc các mục `[DORMANT: DIAGRAM_MODE=puml]` trong worker
   skill và `_dormant/`). Ghi `diagram_mode` vào front-matter; truyền cờ `--diagram-mode` cho validator.

## Pipeline Phases

```
PHASE_A              unit-decompose-specify            → class overview (T-CLS draft, ngoài SDD), §2.2, §2.3, §3, §5 (draft)
PHASE_B              dynamic-design                    → §4 (T-SEQ) + T-STM (§3.x.7 nếu Mandatory)
PHASE_C              finalize-design                   → §1, §2.1 (T-CLS đầy đủ), §5 (final), §6.1/§6.2
PHASE_DD_REVIEW      design-code-review (mode=dd)      → DD review report + dd_reviewed_hash
PHASE_BASELINE_ALIGN design-code-review (mode=baseline)→ TÙY CHỌN: review/align code có sẵn + NEW-for-PHASE_D
PHASE_D              code-construct                    → source Kotlin trong src/<module>/ (map đúng §6.2)
PHASE_CODE_REVIEW    design-code-review (mode=code)    → Code review report + fixes
```

**BASELINE_ALIGN là tùy chọn.** Quy tắc quyết định (ở cuối PHASE_DD_REVIEW, ghi quyết định vào QA Log):
- `src/<module>/` KHÔNG có file `.kt` nào của component → ghi `PHASE_BASELINE_ALIGN: SKIPPED` (lý do "no baseline"); PHASE_D sinh toàn bộ
  phần §6.1 (UseCase, Repository, DataSource, ViewModel, DI; Compose Screen do agent `SWE3_Screen_Generator` sinh nếu có — thiếu thì
  code-construct sinh khung Screen stateless tối thiểu và ghi ASSUMPTION).
- `src/<module>/` đã có code (một phần hoặc toàn bộ) → chạy `mode=baseline`. KHÔNG còn yêu cầu layout XML/View bắt buộc, và
  KHÔNG cần screen-spec Excel.

**Thiết kế UI không có spec của khách:** hành vi màn hình lấy từ SRS §5.1 (S01–S14), §5.2, FR của màn hình và scenario Given/When/Then;
phần UI-event còn thiếu do agent tự thiết kế (ASSUMPTION). Quy tắc nằm ở `dynamic-design/references/ui-behaviour-rules.md`.

DD review đứng TRƯỚC PHASE_D có chủ đích: bắt defect thiết kế trước khi tốn công sinh code. Sau DD review pass, hash nội dung SDD ghi vào
front-matter `dd_reviewed_hash`; mode=code so hash để phát hiện DD bị sửa trong PHASE_D rồi re-review delta.

## Quy trình khi nhận request

### Bước 1 — Xác định Component

`<Component>` = tên module Gradle (kebab-case, chữ thường): `matcher`, `live-engine`, `asr`, `dict-store`, `sync`, `billing`, `ui`, `core`.
- "Tạo SWE.3 cho Matcher" → `matcher`; "Tiếp tục thiết kế live engine" → `live-engine`.
Không rõ → hỏi user (chỉ hỏi được câu này). Component ID (`CMP-MATCH`...) lấy từ SAD §2.2.

### Bước 2 — Detect Pipeline State

Tìm `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` (đường dẫn tính từ workspace root = thư mục chứa `docs/` và `src/`).

**Chưa tồn tại** → pipeline mới. Copy template `LD_SWE3_SDD_[Component_Name].md` (ở root agent/workspace; GIỮ nguyên file template) thành
file SDD, tạo thư mục `docs/SWE.3/<Component>/QA/` + QA Log rỗng theo protocol, prepend front-matter. Output giữ đúng cấu trúc template:
`# Record of Change` (một lần), §2.1 T-CLS, §4 bảng 3 cột + khối T-SEQ ngay dưới bảng, §6.2 mapping. Sửa template thì sửa skill/validator cùng lượt.

**Quy ước chung cho mọi worker khi ghi SDD:**
- *Dòng hướng dẫn template* = mọi đoạn `*[...]*` (hoặc `[...]` đứng riêng một dòng), kể cả câu intro dưới heading. Đó là hướng dẫn cho
  người viết → **xoá** khi điền section. Nhãn `*[Algorithms considered but NOT used:]*` → giữ chữ, bỏ `*[ ]*`; câu `*[If ..., write: '...']*` →
  xoá, dùng câu mẫu bên trong khi điều kiện áp dụng. Phase nào sở hữu section thì xoá ở phase đó; PHASE_C quét lần cuối toàn tài liệu.
- *Diagram trong SDD (text mode)*: mọi diagram là khối T-SEQ / T-CLS / T-STM ngay trong SDD. KHÔNG có file `.puml/.png`, KHÔNG chạy render.
  Mọi `Glob docs/**/*.{puml,png,svg,mmd}` do agent sinh phải = 0.
- *Lệnh Python* (Windows, Python 3, chỉ stdlib): dùng `py <script>` nếu `python` là alias Microsoft Store; `python -I` được hỗ trợ.

Front-matter:

```yaml
---
component: <Component>          # = tên module Gradle
module: <Component>
component_id: <CMP-XXX>         # từ SAD
project_code: LD
diagram_mode: text              # text | puml
pipeline_status:
  PHASE_A: NOT_STARTED
  PHASE_B: NOT_STARTED
  PHASE_C: NOT_STARTED
  PHASE_DD_REVIEW: NOT_STARTED
  PHASE_BASELINE_ALIGN: NOT_STARTED   # hoặc SKIPPED nếu không có baseline
  PHASE_D: NOT_STARTED
  PHASE_CODE_REVIEW: NOT_STARTED
last_skill: null
last_updated: <today yyyy-mm-dd>
dd_reviewed_hash: null
phase_a_overview: null
item_interaction: {}            # "<Screen> <Item>": OPTIMISTIC (xem dynamic-design/interaction-policy §2); thiếu = CONFIRMED
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_<Function>_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_<Function>.md
---
```

**File đã tồn tại** → đọc front-matter → parse `pipeline_status`. Key thiếu = `NOT_STARTED`; thiếu `diagram_mode` = `text`; thiếu `module` = `component`.

### Bước 3 — Hiển thị Status

```
Pipeline Status: <Component>   (diagram_mode: text)

  PHASE_A              unit-decompose-specify                 [DONE / IN_PROGRESS / NOT_STARTED / SKIPPED]
  PHASE_B              dynamic-design
  PHASE_C              finalize-design
  PHASE_DD_REVIEW      design-code-review (mode=dd)
  PHASE_BASELINE_ALIGN design-code-review (mode=baseline)     (optional)
  PHASE_D              code-construct
  PHASE_CODE_REVIEW    design-code-review (mode=code)

  → Next: PHASE_X (<skill-name>)
```

### Bước 4 — Thu thập Input

Đọc `references/phase-prerequisites.md`. Input bắt buộc ngay từ PHASE_A chỉ gồm: SRS (SWE.1) + SAD (SWE.2) của function chứa component.
Thiếu SRS/SAD → hỏi đường dẫn (hoặc báo cần chạy agent SWE.1/SWE.2 trước). KHÔNG hỏi screen spec / interface spec / `.aar` / SYS.2.
Ghi `input_files` vào front-matter.

### Bước 5 — Thực thi Phase

| Phase | Worker SKILL.md (relative to `.claude/skills/`) |
|---|---|
| PHASE_A | `unit-decompose-specify/SKILL.md` |
| PHASE_B | `dynamic-design/SKILL.md` |
| PHASE_C | `finalize-design/SKILL.md` |
| PHASE_DD_REVIEW | `design-code-review/SKILL.md` — **mode=dd** |
| PHASE_BASELINE_ALIGN | `design-code-review/SKILL.md` — **mode=baseline** (chỉ khi có baseline) |
| PHASE_D | `code-construct/SKILL.md` |
| PHASE_CODE_REVIEW | `design-code-review/SKILL.md` — **mode=code** |
| (khi migrate) | `listener-flow-migration/SKILL.md` |

Cách gọi: Read SKILL.md của worker rồi thực thi theo đó.

### Bước 6 — Validate & Transition

Chạy validation gate. **Pass** → ghi phase = DONE → hỏi "Tiếp phase sau hay dừng?". **Fail** → liệt kê mục chưa pass → hỏi fix hay bỏ qua.

---

## Validation Gates

(Validator chạy từ workspace root; `--diagram-mode` mặc định `text`.)

### PHASE_A → PHASE_B
- §2.2 ≥1 unit row đủ cột; mỗi unit §2.2 có section §3.x tương ứng (và ngược lại); mỗi unit §3 có ≥1 method trong Interface Specification
- §3 hoàn chỉnh 3.x.1 ~ 3.x.7 (kể cả quyết định State Machine); mọi Signal ID §3 có entry draft `(draft PHASE_A)` ở §5
- §2.3 mọi element có Stereotype + owner + lý do; Screen element dùng mã màn hình SRS (S01–S14) trong Notes; element đã có trong `src/` ghi `EXISTS`, chưa có `NEW`
- Tên unit đúng `<Verb><Object>UseCase`
- `phase_a_overview: APPROVED`; class overview T-CLS (draft→BASELINE) đã trình, khớp §2.2/§2.3/3.x.6/3.x.8 (overview là artifact review, KHÔNG nằm trong SDD)
- QA Log có ASSUMPTION cho mọi phần tự thiết kế

### PHASE_B → PHASE_C
- §4: mỗi use case trong §2.2 có 4 sub-subsection (Main/Alternate/Edge/Exception hoặc "Not applicable" + justification), mỗi scenario row có khối T-SEQ ngay dưới bảng
- Participants ⊂ §2.2 ∪ §2.3 ∪ {User, External của SAD §2.4}; method gọi tới unit ∈ §3; policy giao tiếp giữa khối không vi phạm; fragment cân bằng; ID đúng format
- `item_interaction`: item `OPTIMISTIC` có ghi chú nguồn; không có bước lock/timeout/revert
- §4 không còn dòng hướng dẫn template; không có file diagram nào
- Kiểm bằng: `py .claude/skills/dynamic-design/scripts/validate_phase_b.py <Component>` (0 FAIL)

### PHASE_C → PHASE_DD_REVIEW
- §1 + header không còn placeholder; §2.1 là T-CLS đủ 3 bảng (Classes/Members/Relationships): mọi unit §2.2 + non-unit §2.3 có dòng, unit mang stereotype Unit ID và đủ method 3.x.6, relationships có evidence, tuân thủ AR-01 (layer)
- §5 hoàn thiện: không còn `(draft ...)`, khớp 2 chiều với Signal ID §3
- §6.1 cây file (package `app.livedirector.<pkg>`), §6.2 mapping đủ mọi Unit ID và Method ID (mỗi Method ID đúng 1 row); section example của template đã xoá
- Toàn SDD không còn dòng hướng dẫn template; không có tham chiếu ảnh/`.puml`
- Kiểm bằng: `py .claude/skills/finalize-design/scripts/validate_phase_c.py <Component>` (0 FAIL)

### PHASE_DD_REVIEW → PHASE_BASELINE_ALIGN / PHASE_D
- Report `docs/REVIEW/<Component>_DD_Review.md` tồn tại, verdict PASS; không finding Critical/Major OPEN
- Report có Coverage Matrix 1–3 (Matrix 3 = hành vi UI theo SRS §5/FR → SWE.3; `dd-coverage-rules.md` §4)
- `dd_reviewed_hash` ghi vào front-matter (`py .claude/skills/design-code-review/scripts/sdd_hash.py <Component>`), khớp SDD hiện tại
- Quyết định BASELINE_ALIGN: có code của component trong `src/` → chạy; không → `SKIPPED` + dòng QA Log

### PHASE_BASELINE_ALIGN → PHASE_D (chỉ khi không SKIPPED)
- Report `docs/REVIEW/<Component>_Baseline_Review.md`, verdict PASS; không finding Critical/Major OPEN; mọi lệch SDD↔source đã được user quyết (FIX-CODE / FIX-SDD / ACCEPT)
- Có mục `NEW-for-PHASE_D`; backup `docs/REVIEW/baseline_backup/<Component>_<timestamp>/` nếu có sửa source
- FIX-SDD → `dd_reviewed_hash` mới; validator PHASE_C vẫn 0 FAIL
- Kiểm bằng: `py .claude/skills/code-construct/scripts/validate_phase_d.py <Component> --baseline` (0 FAIL; `NEW` = phạm vi PHASE_D)

### PHASE_D → PHASE_CODE_REVIEW
- Source `src/<module>/` sinh đủ phần cần thiết; map đúng §6.2 hai chiều: mỗi Unit ID có class với KDoc `Unit ID: \`...\``, mỗi Method ID có đúng 1 hàm với KDoc `Method ID: \`...\``; không hàm nào ngoài §6.2 + ngoại lệ non-unit
- Không file `.kt` ngoài §6.1; package khớp path; KHÔNG `!!`, `GlobalScope`, secret, ghi âm thanh (KT-09/19/40/41)
- Báo cáo PHASE_D có bảng Rule coverage `KT-01..KT-45` + `AR-01..AR-15` (Applied / N-A + lý do)
- Tùy chọn: nếu có Gradle wrapper → `./gradlew :<module>:compileDebugKotlin` (+ detekt/ktlint nếu cấu hình); không có → ghi MANUAL handover
- Kiểm bằng: `py .claude/skills/code-construct/scripts/validate_phase_d.py <Component>` (0 FAIL)

### PHASE_CODE_REVIEW hoàn tất (kết thúc pipeline)
- Report `docs/REVIEW/<Component>_Code_Review.md`, verdict PASS; staleness check đã chạy (`dd_reviewed_hash` khớp, hoặc đã delta-review)
- Validator PHASE_D 0 FAIL sau fix; không finding Critical/Major OPEN
- Mục MANUAL handover đã liệt kê: detekt/ktlint/Android Lint không chạy được, branch/tag, license thư viện bên thứ ba, thử trên thiết bị (micro/FGS)

**Validator là gate, không phải output của phase:** worker KHÔNG tự sửa `scripts/validate_*.py` hay file trong `.claude/skills/` để vượt gate.
Nghi validator sai → đối chiếu artifact với quy ước trong references trước; artifact đúng quy ước mà validator vẫn FAIL → dừng, báo user
(dòng FAIL, artifact, đề xuất sửa validator); chỉ sửa script khi user approve.

**`phase_a_overview`**: `null` → chưa có overview; worker báo user đã Approve ở Bước 5 → orchestrator ghi `APPROVED` ngay. Resume PHASE_A với `APPROVED` → bỏ qua dựng/duyệt overview.

**`item_interaction`** (PHASE_B Bước 0): map `"<Screen ID> <Item>": OPTIMISTIC` — item gửi request mà user chọn cập nhật UiState ngay khi request được nhận (trước kết quả cuối); không có trong map = `CONFIRMED`
(UiState chỉ đổi theo kết quả/Flow). Đổi lựa chọn sau PHASE_B → item quay về PHASE_B.

**Ghi front-matter (việc của orchestrator, worker chỉ báo giá trị):** sau PHASE_DD_REVIEW pass ghi `dd_reviewed_hash`; sau fix chạm SDD ở BASELINE_ALIGN/CODE_REVIEW cập nhật lại.

## Xử lý đặc biệt

- **Skip phase**: cho phép + cảnh báo hậu quả; ghi `SKIPPED`. **Re-run phase DONE**: backup trước khi ghi đè; set IN_PROGRESS.
- **Chạy sai thứ tự**: kiểm prerequisites → cảnh báo → cho phép nếu user confirm.
- **User đưa SDD có sẵn**: parse, detect section đã điền, đề xuất `pipeline_status`, hỏi confirm.
- **SDD/code cũ dùng callback/listener kiểu cũ**: dùng `listener-flow-migration` để chuyển sang `Flow`/`callbackFlow`.
- **Làm nhiều component**: mỗi component 1 SDD, 1 pipeline; thứ tự khuyến nghị theo phụ thuộc module (`core` → `matcher` → `dict-store` → `asr` → `live-engine` → `sync` → `billing` → `ui`).

## [DORMANT: DIAGRAM_MODE=puml]

Chỉ khi chủ dự án nói rõ "bật puml": `diagram_mode: puml` trong front-matter; worker sinh thêm `.puml` theo `_dormant/README.md`
(quy ước PlantUML trung tính), render bằng `_dormant/scripts/render_puml.py` (cần Java + PlantUML), nhúng `![name](name.png)` trong SDD, và validator
chạy với `--diagram-mode puml`. Mặc định KHÔNG làm các bước này.
