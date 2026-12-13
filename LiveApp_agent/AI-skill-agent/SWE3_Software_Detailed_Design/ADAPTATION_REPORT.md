# ADAPTATION_REPORT - SWE3_Software_Detailed_Design (LiveApp, code LD)

Adapted IN PLACE from the corporate SWE.3 agent repo (Java / automotive) to the personal Android app "Tro ly Dao dien Livestream" (Kotlin + Compose, MVVM + Clean Architecture, Hilt, Room, Coroutines/Flow, Supabase). The upstream copy was deleted after adaptation. Binding rules: `_COMMON\LIVEAPP_PROFILE.md`, `_COMMON\TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON\ADAPTATION_MAP.md` (read, not edited).

## 1. Kept (methodology and structure)

- Pipeline `pipeline-orchestrator`: PHASE_A -> B -> C -> DD_REVIEW -> BASELINE_ALIGN -> D -> CODE_REVIEW; state in the SDD YAML front-matter; HITL checkpoints; QA Log protocol.
- Worker skills: `unit-decompose-specify`, `dynamic-design`, `finalize-design`, `code-construct`, `design-code-review`, `listener-flow-migration` (same names and roles).
- Traceability and strict mapping: SDD 6.2 is the contract; `Unit ID:` / `Method ID:` KDoc tags; two-way mapping checked by `validate_phase_d.py`.
- Scenario coverage MAIN / ALTERNATE / EDGE / EXCEPTION, interaction policy, Return Type Rule, CONFIRMED / OPTIMISTIC item flow, code-mapping rules, 3 DD coverage matrices.
- `install.ps1` idea (copy skills into a workspace).

## 2. Changed

- Naming/paths: SDD `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md`, template `LD_SWE3_SDD_[Component_Name].md`, SRS `docs/SWE.1/LD_SWE1_<Function>_SRS.md`, SAD `docs/SWE.2/LD_SWE2_SAD_<Function>.md`, reviews `docs/REVIEW/`, QA Log `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`, source `src/<module>/src/main/kotlin/app/livedirector/<pkg>/`.
- Language/architecture: Kotlin, UiState (StateFlow) / UiEvent (user action via `onEvent`) / UiEffect (one-shot, Channel), UseCase/Repository/DataSource/ViewModel/Composable layers, Hilt, Room, Coroutines.
- No-spec-document rule: missing inputs are designed by the agent and logged as `A-nnn` ASSUMPTION in the QA Log; `T.B.D` is only for product-owner decisions.
- Text-only diagrams (DIAGRAM_MODE=text default): T-SEQ in SDD section 4, T-CLS in 2.1, T-STM in 3.x.7, T-CMP for decomposition (formats in `dynamic-design/references/text-sequence-format.md`, `unit-decompose-specify/references/class-overview-rules.md`).
- BASELINE_ALIGN is optional (SKIPPED when `src/<module>/` has no component code); no layout/View gate; no screen-spec Excel. UI behaviour derives from SRS screens S01-S14 and scenarios (`dynamic-design/references/ui-behaviour-rules.md`).
- NEW references (self-contained copies per skill): `kotlin-coding-rules.md` (KT-01..KT-45), `android-architecture-rules.md` (AR-01..AR-15), `source-structure-rules.md`, `logging-rules.md`, `id-rules.md`, `ui-behaviour-rules.md`, `text-sequence-format.md`.
- Validators rewritten, stdlib only, Windows `py -3`: `validate_phase_b.py`, `validate_phase_c.py`, `validate_phase_d.py` (Kotlin), `sdd_hash.py`, shared `sdd_text.py` (4 identical copies). `--diagram-mode text` is the default; `--diagram-mode puml` keeps the old `.puml` logic.
- Rule IDs in `design-code-review/references/review-checklist.md` now point to KT/AR; static analysis is detekt / ktlint / Android Lint (MANUAL handover when not runnable).
- `code-construct`: Kotlin from SDD 6.2; optional step 3b `./gradlew :<module>:compileDebugKotlin` when a Gradle wrapper exists; no build by default.
- `listener-flow-migration`: callback/LiveData -> `callbackFlow`/Flow migration plus CONFIRMED/OPTIMISTIC request flow.
- Evals (`dynamic-design/evals/`): 2 new LiveApp cases (`guardian-alert-severity3`, `teleprompter-advance-on-match`), `case.yaml` + `prompt.md` + 9 text-only graders each.
- `CLAUDE.md`, `ARCHITECTURE.md`, `README.md`, `.gitignore` rewritten.
- Vocabulary standardised: one-shot VM->UI stream is `UiEffect` everywhere in this folder (text files and validators). `_COMMON` and sibling agents were NOT changed.

## 3. Deleted (all original automotive data removed, not archived)
Toàn bộ dữ liệu của dự án nguồn (ô tô) đã bị XÓA, không lưu trữ lại. Theo chỉ thị của chủ dự án, báo cáo này không chép lại tên riêng của dự án gốc; chỉ ghi loại và số lượng:
- 1 ảnh chụp màn hình của dự án gốc và 1 template SDD mang mã dự án gốc (đã thay bằng template LD).
- 4 file quy tắc về khung ứng dụng nền / thư viện UI / thông điệp / hạn chế khi lái của dự án gốc (không có tương đương).
- 6 file bộ quy tắc Java (bảo mật, coding convention, quy tắc cốt lõi); thay bằng `kotlin-coding-rules.md`.
- 1 script và 1 file quy tắc đọc đặc tả màn hình dạng Excel của khách; thay bằng `ui-behaviour-rules.md`.
- 3 file chỉ dành cho PlantUML (quy ước, 2 ví dụ); thay bằng định dạng văn bản.
- 3 bộ eval của dự án gốc (cases ô tô); thay bằng 2 eval LiveApp.
- `render_puml.py` chuyển sang `_dormant/scripts/` (không chứa nội dung ô tô).

## 4. Dormant

- `_dormant/README.md` and `_dormant/scripts/render_puml.py` (PlantUML rendering, off by default).
- Sections labelled `[DORMANT: DIAGRAM_MODE=puml]` inside `dynamic-design`, `finalize-design`, `design-code-review`, `code-construct` SKILLs, and the `--diagram-mode puml` code paths in the validators and `sdd_hash.py`.

## 5. Invocation

From the agent folder (workspace root = `..\..`), or after `.claude\skills\install.ps1 -Workspace C:\AZ_Project\LiveApp [-WithSample] [-Force] [-WhatIf]` (install was only exercised on a scratch workspace):
- Orchestrator entry: ask for pipeline-orchestrator with the component name (e.g. `matcher`); it runs the phases and owns `pipeline_status` / `dd_reviewed_hash`.
- Validators (`--root` = workspace root, default auto-search): `py -3 -I .claude/skills/dynamic-design/scripts/validate_phase_b.py <component> --root <ws>`, `.../finalize-design/scripts/validate_phase_c.py`, `.../code-construct/scripts/validate_phase_d.py [--scope domain] [--baseline] [--compare-backup <dir>]`, `.../design-code-review/scripts/sdd_hash.py`.

## 6. Validator evidence (final state)

Run from the agent folder against `sample` (component `matcher`):

- `validate_phase_b.py matcher --root sample` -> `PHASE_B: 0 FAIL, 0 WARN`
- `validate_phase_c.py matcher --root sample` -> `PHASE_C: 0 FAIL, 0 WARN`
- `validate_phase_d.py matcher --root sample` -> `PHASE_D: 0 FAIL, 0 WARN` (5 Kotlin files, 4 functions, 3 Method IDs)
- `sdd_hash.py matcher --root sample` -> `de1d1a1b1b6ea0cbed57467545486760660efcfd06d22b1a3a54b5ab7c4cd8ad`
- `--diagram-mode puml` on the text-only sample: B reports 4 FAIL and C 1 FAIL (no `.puml` files), as designed; D passes; no crash.
- `py -3 -I -m py_compile` on all 9 remaining `.py` files: OK. The 4 `sdd_text.py` copies have the same md5.
- Mutation harness (scratch work copy of the sample): 3 baselines + 26 mutation/scenario cases -> 29 caught/OK, 0 missed. Caught: B (unknown participant, method not in section 3, missing EDGE block, unbalanced fragment, bad SEQ id, ui->usecase policy violation); C (signal id, bad Unit ID, T-CLS member with unknown Method ID, 6.2 unknown Method ID, dropped 6.2 row, T-CLS relationship to unknown class); D (`!!`, GlobalScope, wildcard import, android import in domain, `Log.d`, wrong package, missing Method ID tag, signature differs from 6.2, unmapped function, hard-coded API key, MediaRecorder, hard-coded Dispatchers, `callbackFlow` without `awaitClose`, deleted unit file, `--baseline`, `--scope domain`).
- Self-check grep for the automotive/diagram term list outside `_COMMON` and `_dormant`: remaining hits are only "forbidden / does not exist / replaced by" statements, dormant labels, the T-SEQ column name "Fragment", `LiveData` as forbidden/migration source, and the puml-mode validator branches.

## 7. Sample

`sample/` contains a small `matcher` worked example: SRS and SAD excerpts, SDD (2.2, T-CLS, one unit spec, four T-SEQ, 5, 6.1, 6.2), QA Log (A-001..A-004) and 5 Kotlin files + `build.gradle.kts`. The SRS EDGE/EXCEPTION scenarios were added for the sample so all four scenario types exist.

## 8. Text playbooks (for pasting into Teams/Outlook)

- `TEXT_PLAYBOOK_A_DESIGN.txt` - orchestrator + phases A/B/C + DD_REVIEW up to the finished SDD (24,994 characters, 16 sections).
- `TEXT_PLAYBOOK_B_CODE.txt` - code-construct with KT/AR rules + source structure + baseline-align + code review + callback->Flow migration (24,997 characters, 15 sections).
- Format: plain text, no markdown tables / fences / HTML outside `[BLOCK]...[/BLOCK]`; section headers `## N. TITLE`; every section <= 6,000 characters (largest: 4,064); SDD level-2 headings inside blocks are written `(H2)` so they never start a playbook section. They are hand-made distillations of the skills and must be updated by hand when a skill changes.

## 9. Known gaps / TODO

- `.puml` mode in the validators is minimal and not regression-tested beyond "no crash".
- Evals have no fixtures: running them needs a PHASE_A-state `live-engine` workspace.
- No Gradle / detekt / ktlint / Android Lint run in this environment: all such checks are MANUAL handover items.
- `install.ps1` was tested only into a scratch workspace, not the real `C:\AZ_Project\LiveApp`.
- The UiEvent -> UiEffect rename was applied only inside this folder; `_COMMON` and sibling agents still use the old wording where they have it.
- The sample is an excerpt, not a complete SDD of a real component; real SRS/SAD for LiveApp functions are not in this repo.
- Playbooks are text-only distillations and are not machine-validated by the repo validators (only by a scratch size/format checker).
