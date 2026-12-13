# SWE.3 Pipeline — Architecture Overview (LiveApp, Kotlin)

Mô tả cấu trúc của agent: skill nào làm gì, đọc/ghi gì, validator kiểm gì. Quy tắc dùng chung (TEXT-ONLY, không spec ngoài → ASSUMPTION) nằm ở `_COMMON/`.

## 1. Cấu trúc thư mục

```text
SWE3_Software_Detailed_Design/                 ← thư mục agent (mở Claude Code tại đây, hoặc cài vào workspace bằng install.ps1)
├── CLAUDE.md  ARCHITECTURE.md  README.md
├── ADAPTATION_REPORT.md                       ← nhật ký chuyển thể (đã xoá gì, giữ gì, vì sao)
├── LD_SWE3_SDD_[Component_Name].md            ← TEMPLATE SDD (giữ nguyên, copy khi tạo SDD mới)
├── TEXT_PLAYBOOK_A_DESIGN.txt / TEXT_PLAYBOOK_B_CODE.txt   ← bản text thuần để dán Teams/Outlook (huấn luyện agent nhỏ)
├── _COMMON/                                   ← 3 file quy tắc ràng buộc (LIVEAPP_PROFILE, TEXT_ONLY_OUTPUT_POLICY, ADAPTATION_MAP)
├── _dormant/                                  ← chế độ DIAGRAM_MODE=puml (README + render_puml.py) — KHÔNG dùng mặc định
├── sample/                                    ← ví dụ nhỏ (component matcher): docs/SWE.1, SWE.2, SWE.3 + src Kotlin 5 file
└── .claude/skills/
    ├── install.ps1                            ← cài skill vào workspace
    ├── pipeline-orchestrator/                 ← ĐIỀU PHỐI; references: phase-prerequisites.md, qa-log-protocol.md
    ├── unit-decompose-specify/                ← PHASE_A (tự chứa: naming, input-mapping, class-overview, interface-design, guideline, id-rules)
    ├── dynamic-design/                        ← PHASE_B (+ scripts/validate_phase_b.py, sdd_text.py; evals/)
    ├── finalize-design/                       ← PHASE_C (+ scripts/validate_phase_c.py, sdd_text.py)
    ├── code-construct/                        ← PHASE_D (+ scripts/validate_phase_d.py, sdd_text.py; rule Kotlin/Android)
    ├── design-code-review/                    ← 3 mode dd / baseline / code (+ scripts/sdd_hash.py, sdd_text.py)
    └── listener-flow-migration/               ← chuyển callback/LiveData → Flow, request→update UI
```

Mỗi skill **tự chứa** (references nằm trong thư mục skill, bản sao giống hệt ở nơi cần). Bốn bản `sdd_text.py` (thư viện parser dùng chung của validator) phải giống hệt nhau.

## 2. Pipeline và dữ liệu

```text
SRS nguồn v1.0 ──▶ SWE.1 SRS ──▶ SWE.2 SAD ──────────────────────────────┐   (không có spec ngoài)
                                                                           ▼
PHASE_A  unit-decompose-specify : §2.2 §2.3 §3  + T-CLS nháp + QA Log ⏸ (HITL từng unit)
PHASE_B  dynamic-design          : §4 T-SEQ (MAIN/ALTERNATE/EDGE/EXCEPTION) + T-STM ⏸ (HITL từng use case)   → validate_phase_b.py
PHASE_C  finalize-design         : §1 §2.1(T-CLS) §5 §6.1/§6.2 ⏸                                                → validate_phase_c.py
DD_REVIEW  design-code-review dd : coverage SWE.2↔SWE.3, reverse trace, consistency ⏸ → dd_reviewed_hash
BASELINE_ALIGN (tuỳ chọn)        : chỉ khi src/<module>/ đã có .kt của component; SKIPPED nếu rỗng
PHASE_D  code-construct          : source Kotlin theo §6.2 ⏸×3 (plan, domain, báo cáo)                         → validate_phase_d.py
CODE_REVIEW  design-code-review code : semantic trace 100% Method ID + checklist KT/AR ⏸
```

- **State** = YAML front-matter của SDD: `pipeline_status{PHASE_A..PHASE_CODE_REVIEW}`, `diagram_mode`, `dd_reviewed_hash`, `item_interaction`, `input_files{swe1_srs,swe2_sad}`, `last_skill`, `last_updated`.
  Orchestrator là bên duy nhất ghi `pipeline_status`/`dd_reviewed_hash`; worker chỉ báo giá trị.
- **Staleness**: `sdd_hash.py` băm thân SDD (bỏ front-matter). CODE_REVIEW so hash với `dd_reviewed_hash`; lệch → review delta SDD trước.
- **QA Log** `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`: mọi `ASSUMPTION` (A-nnn) và câu hỏi cho chủ dự án (Q-nnn, `T.B.D`).

## 3. Định dạng text thay cho sơ đồ (DIAGRAM_MODE=text)

| Mục đích | Chế độ puml (dormant) | Bản text trong SDD |
|---|---|---|
| Sequence (SDD §4) | `SEQ_*_DD.puml` + PNG | **T-SEQ**: heading `#### Sequence: <SEQ_ID> — … (Scenario: <SC_ID>)`, dòng `Participants:`, bảng 8 cột (`#, From, To, Message, Args → Return, Kind, Fragment, Note`) |
| Unit decomposition (§2.1) | `<Component>_unit_decomposition.puml` | **T-CLS**: 3 bảng Classes / Members / Relationships (`CO_<Component>`) |
| State machine (§3.x.7) | `SM_*.puml` | **T-STM**: `SM_<Unit_ID>`, `Initial/Final`, bảng transition |
| Component overview | — | **T-CMP** (dùng ở SWE.2) |

Validator kiểm cùng các bất biến trên bảng: participant/class ⊂ §2.2/§2.3, method ⊂ §3.x.6, ID đúng format, đủ loại scenario, policy giao tiếp, fragment cân bằng, mapping §6.2 hai chiều.

## 4. Chính sách giao tiếp (nền của T-SEQ, `dynamic-design/references/interaction-policy.md`)

```text
actor → ui | ext(speak)        ui → vm  chỉ onEvent(UiEvent)/onXxx        vm → ui  async UiState/UiEffect
vm → usecase                   usecase → usecase | repo | ext             repo → ds | ext
phát dữ liệu: ds → repo → usecase → vm → ui (async)       ext → usecase | ds | repo
CẤM: ui→usecase/repo/ds · usecase→ui/ds · vm→repo/ds/ext · repo/ds→vm/ui · domain→android
```

Request→update UI theo item: `CONFIRMED` (mặc định; UiState chỉ đổi sau kết quả) hoặc `OPTIMISTIC` (cập nhật tức thì + rollback khi Failure); lưu ở `item_interaction`. Không có lock/timeout/revert tự chế.

## 5. Kiến trúc code đích (Kotlin)

```text
ui ──▶ presentation ──▶ domain ◀── data          core: dùng chung
(Compose Screen)  (ViewModel, UiState/UiEvent/UiEffect)  (UseCase, model, Repository interface)  (RepositoryImpl, DataSource, Room, Edge Function client)
```

- 1 use case SWE.1 = 1 UseCase = 1 Software Unit (`<Verb><Object>UseCase`); Repository interface ở `domain/repository`, Impl ở `data/repository`; non-unit: Screen, ViewModel, UiState/UiEvent/UiEffect, Mapper, DataSource, Module, Model.
- Gradle multi-module: module = component (`live-engine`, `matcher`, `asr`, `dict-store`, `sync`, `billing`, `ui`, `core`); package `app.livedirector.<module-không-dấu-gạch>.<layer>`.
- Callback Android → `callbackFlow { … awaitClose {…} }` ở DataSource; ViewModel `stateIn`; Hilt DI; dispatcher inject; không `GlobalScope`, không `!!`; AppLogger; không lưu âm thanh, không secret/AI-key trong APK.
- Truy vết: KDoc `Unit ID: \`<ID>\`` (class) và `Method ID: \`<ID>\`` (từng hàm). **Strict mapping**: mọi `fun` trong file của unit (kể cả private/local) phải có dòng §6.2; ngoại lệ non-unit nêu ở `kotlin-coding-rules.md` §I.

## 6. Validator (chạy từ workspace root; Windows `py -3 -I`)

| Script | Kiểm |
|---|---|
| `dynamic-design/scripts/validate_phase_b.py <Component> [--root] [--diagram-mode text\|puml]` | §4: T-SEQ ↔ scenario/UC, participant, method ⊂ §3.x.6, policy, fragment, thread/dispatcher note, code mapping |
| `finalize-design/scripts/validate_phase_c.py <Component> …` | header/§1, T-CLS (§2.1), §3 sub-section, T-STM, §5 Signal ID, §6.1 tree, §6.2 mapping, text-only (không file/hình sơ đồ) |
| `code-construct/scripts/validate_phase_d.py <Component> [--scope domain] [--baseline] [--compare-backup DIR] [--source DIR]` | mapping hai chiều Unit/Method ID ↔ §6.2 + chữ ký, package/đường dẫn, KT/AR dạng pattern (`!!`, GlobalScope, runBlocking, Dispatchers cứng, Log trực tiếp, secret, MediaRecorder, import sai layer, `callbackFlow` thiếu `awaitClose`…) |
| `design-code-review/scripts/sdd_hash.py <Component>` | sha256 thân SDD (staleness) |

Exit 1 nếu có FAIL; WARN cần người xem ở CODE_REVIEW. Không build/compile mặc định; nếu có Gradle wrapper, bước tuỳ chọn `./gradlew :<module>:compileDebugKotlin` (PHASE_D Bước 3b). detekt/ktlint/Android Lint chạy được thì đính kèm kết quả, không thì MANUAL handover.

## 7. Phối hợp với các agent khác

`SWE1_Requirements_Analysis` → `docs/SWE.1`; `SWE2_Architecture_Design_Generator` → `docs/SWE.2`; **agent này** → `docs/SWE.3` + `src/<module>`; `SWE3_Screen_Generator` sinh Compose Screen (agent này coi file Screen có sẵn là `EXISTS`);
`SWE4_UnitTest_Generator` sinh test từ SDD/code (đọc Unit ID/Method ID và §3.x.6).
