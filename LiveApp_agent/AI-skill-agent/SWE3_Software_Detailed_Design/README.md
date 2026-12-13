# SWE.3 Software Detailed Design + Code Pipeline — LiveApp

Agent cho app Android cá nhân **"Trợ lý Đạo diễn Livestream"** (mã dự án `LD`; Kotlin + Jetpack Compose, MVVM + Clean Architecture, Hilt, Room, Coroutines/Flow, Supabase).
Đầu vào là SWE.1 SRS + SWE.2 SAD; đầu ra là **SDD** (tài liệu thiết kế chi tiết, Markdown) rồi **source Kotlin** đúng từng dòng mapping của SDD.
Chạy trong Claude Code; trạng thái pipeline nằm ngay trong YAML front-matter của SDD nên resume được ở session khác.

> Quy tắc ràng buộc dùng chung: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md`. Nhật ký chuyển thể: `ADAPTATION_REPORT.md`.

## Mục lục
1. Hai quy tắc nền · 2. Pipeline và skill · 3. Chuẩn bị input · 4. Cách sử dụng · 5. Phase chi tiết · 6. Validator · 7. Sample · 8. Cài vào workspace · 9. Xử lý sự cố

## 1. Hai quy tắc nền

**TEXT-ONLY (`DIAGRAM_MODE=text`, mặc định).** Không sinh `.puml/.png/.svg/mermaid`. Phương pháp sequence/class/state vẫn nguyên, nhưng kết xuất thành bảng text nhúng trong SDD:
**T-SEQ** (§4, mỗi scenario một khối), **T-CLS** (§2.1, class overview), **T-STM** (§3.x.7, state machine). Chế độ `puml` còn lại dưới dạng dormant (`_dormant/`, các mục `[DORMANT: DIAGRAM_MODE=puml]` trong skill),
chỉ bật khi chủ dự án nói rõ; khi đó validator nhận `--diagram-mode puml`.

**Không có tài liệu spec ngoài → tự thiết kế + `ASSUMPTION`.** Dự án KHÔNG có Excel thao tác màn hình, FW interface spec, thư viện `.aar`, SYS.2. Hành vi UI suy từ SRS nguồn §5.1 (màn hình S01–S14), §5.2 (trạng thái phiên) và Given/When/Then của scenario
(`dynamic-design/references/ui-behaviour-rules.md`). Mọi phần thiếu (chữ ký, UiState, luồng màn hình, cấu trúc package) agent tự quyết và ghi vào **QA Log**
`docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md` dòng `A-nnn` (`ASSUMPTION`); chỉ quyết định sản phẩm mới là `T.B.D`/`Q-nnn` hỏi chủ dự án. Agent không dừng để xin file không tồn tại.

## 2. Pipeline và skill

| Phase | Skill | Sinh ra |
|---|---|---|
| (điều phối) | `pipeline-orchestrator` | tạo SDD từ template, ghi `pipeline_status`, kiểm prerequisite, gọi worker, chạy validator |
| A | `unit-decompose-specify` | §2.2 Unit Summary, §2.3 Non-Unit, §3 đặc tả từng unit (Unit Card, method spec, Return Type Rule), T-CLS nháp, QA Log |
| B | `dynamic-design` | §4: mỗi scenario MAIN/ALTERNATE/EDGE/EXCEPTION một T-SEQ; T-STM (§3.x.7) nếu unit có state |
| C | `finalize-design` | §1, §2.1 (T-CLS đầy đủ), §5 Data Dictionary (Signal ID), §6.1 cây source + §6.2 mapping Unit/Method ID ↔ file/hàm |
| DD_REVIEW | `design-code-review` (mode=dd) | `docs/REVIEW/<Component>_DD_Review.md` (3 coverage matrix) + `dd_reviewed_hash` |
| BASELINE_ALIGN | `design-code-review` (mode=baseline) | **tuỳ chọn**: align code Kotlin có sẵn; `SKIPPED` nếu `src/<module>/` chưa có code của component |
| D | `code-construct` | source Kotlin `src/<module>/src/main/kotlin/app/livedirector/<pkg>/…` (domain → data/presentation/ui/di) |
| CODE_REVIEW | `design-code-review` (mode=code) | `docs/REVIEW/<Component>_Code_Review.md` (trace 100% Method ID + checklist KT/AR) |
| (khi cần) | `listener-flow-migration` | chuyển callback/LiveData → `callbackFlow`/`Flow`; request→update UI theo `CONFIRMED`/`OPTIMISTIC` |

HITL: mỗi phase có checkpoint ⏸ (duyệt từng unit, từng use case, kế hoạch code, finding review) — pipeline không tự trôi qua.

## 3. Chuẩn bị input

| Input | Đường dẫn (từ workspace root) | Bắt buộc |
|---|---|---|
| SWE.1 SRS | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` | Có (từ PHASE_A) |
| SWE.2 SAD | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` | Có (từ PHASE_A) |
| Template SDD | `LD_SWE3_SDD_[Component_Name].md` (ở root agent/workspace) | Có |
| Compose Screen | `src/<module>/…` do `SWE3_Screen_Generator` | Không — có thì coi là `EXISTS`, không thì `NEW` |
| Code baseline | `src/<module>/…` | Không — rỗng thì BASELINE_ALIGN = SKIPPED |

Workspace root mặc định `C:\AZ_Project\LiveApp` (`docs/`, `src/`). Mở Claude Code trong thư mục agent thì root là `../..` (validator tự dò lên tối đa 5 cấp tìm `docs/SWE.3/<Component>`; hoặc truyền `--root`).
Môi trường: Python 3 (Windows dùng `py -3`), chỉ thư viện chuẩn. Gradle/detekt/ktlint là tuỳ chọn (không có → ghi MANUAL handover).

## 4. Cách sử dụng

```text
Tạo SWE.3 cho module matcher              ← orchestrator copy template → docs/SWE.3/matcher/LD_SWE3_SDD_matcher.md + front-matter
Tiếp tục pipeline matcher                 ← đọc front-matter, chạy phase kế tiếp
Pipeline status của live-engine?
Chạy PHASE_D cho matcher                  ← kiểm prerequisite; thiếu thì cảnh báo, bạn confirm mới chạy
```

Front-matter (rút gọn): `component, module, component_id, project_code: LD, diagram_mode: text, pipeline_status{PHASE_A…PHASE_CODE_REVIEW}, dd_reviewed_hash, item_interaction, input_files{swe1_srs, swe2_sad}`.
Component gợi ý (module Gradle): `live-engine`, `matcher`, `asr`, `dict-store`, `sync`, `billing`, `ui`, `core`.

## 5. Phase chi tiết (tóm tắt)

- **A** — trích trách nhiệm từ SAD, gom thành unit (1 use case = 1 UseCase = 1 unit), xác định non-unit (Screen/ViewModel/Repository/DataSource/Mapper/Model/Module), T-CLS nháp; HITL từng unit rồi đặc tả §3 (Return Type Rule: Sync getter / Action `suspend`+sealed result / Observe `Flow` có replay / Event `Flow` không replay).
- **B** — mỗi use case đủ 4 loại scenario (loại SRS không có → `A-nnn`); T-SEQ tuân chính sách giao tiếp; tên method/Flow nguyên văn §3.x.6; UI suy từ S01–S14; item request chọn `CONFIRMED`/`OPTIMISTIC`.
- **C** — hoàn thiện §2.1 T-CLS, §5 (Signal ID `SIG_<Comp>_nnn`), §6; điền §1 + header cuối cùng; quét sạch placeholder.
- **DD_REVIEW** — coverage SWE.2→SWE.3, SWE.3→nguồn (kể cả `A-nnn`), hành vi UI S01–S14; report → user duyệt → fix → verdict.
- **D** — Construction Plan ⏸ → domain layer ⏸ → data + presentation + ui + di → (tuỳ chọn) `./gradlew :<module>:compileDebugKotlin` → validator → báo cáo kèm bảng Rule coverage KT-01..45 + AR-01..15.
- **CODE_REVIEW** — staleness hash, validator D, semantic trace từng Method ID (MATCH/EXCESS/MISSING/DEVIATION), checklist (AUTO/MANUAL), fix sau khi duyệt.

## 6. Validator (từ workspace root; `sample` làm root để thử)

```text
py -3 -I .claude/skills/dynamic-design/scripts/validate_phase_b.py <Component> [--root <ws>] [--diagram-mode text|puml]
py -3 -I .claude/skills/finalize-design/scripts/validate_phase_c.py <Component> [--root <ws>] [--diagram-mode text|puml]
py -3 -I .claude/skills/code-construct/scripts/validate_phase_d.py <Component> [--root <ws>] [--scope domain] [--baseline] [--compare-backup <dir>]
py -3 -I .claude/skills/design-code-review/scripts/sdd_hash.py <Component> [--root <ws>]
```

Mặc định kiểm trên bảng text (T-SEQ/T-CLS/T-STM) cùng các bất biến ID/mapping/scenario/policy; exit 1 nếu có FAIL. Ví dụ thử: `… validate_phase_b.py matcher --root sample` → `PHASE_B: 0 FAIL, 0 WARN`.

## 7. Sample

`sample/` chứa lát cắt nhỏ của component `matcher`: SRS/SAD trích mẫu (`LD_LiveGuardian`), SDD với 1 unit `DetectForbiddenPhraseUseCase` (§2.2, T-CLS, §3 spec, 4 T-SEQ cho 4 loại scenario, §5, §6.2), QA Log (A-001..A-004) và 5 file Kotlin khớp §6.2.
Dùng để thử validator và làm mẫu cho agent; KHÔNG phải sản phẩm của app.

## 8. Cài vào workspace

```text
powershell -ExecutionPolicy Bypass -File .claude\skills\install.ps1 [-Workspace C:\AZ_Project\LiveApp] [-Force] [-WhatIf] [-WithSample]
```

Chép 7 skill + `_COMMON/` + `_dormant/` + template vào workspace (mặc định hai cấp trên thư mục agent), không đụng `docs/` và `src/`; file đã có chỉ bị ghi đè khi có `-Force`.

## 9. Xử lý sự cố

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `python` không chạy / exit 49 | alias Microsoft Store | dùng `py -3 -I <script>` |
| Validator không thấy SDD | sai root | chạy từ workspace root hoặc `--root <ws>` |
| Phase B báo participant/method không có | tên T-SEQ lệch §2.2/§2.3/§3.x.6 | sửa T-SEQ cho khớp nguyên văn (hoặc cập nhật §3 nếu là SDD defect) |
| Phase C báo mapping thiếu | §6.2 thiếu dòng Method ID | mỗi `fun` của unit (kể cả private) cần 1 dòng §6.2 |
| Phase D báo `no Method ID: KDoc` | hàm thiếu tag | thêm ``Method ID: `<ID>` `` vào KDoc hoặc bổ sung §6.2 |
| Muốn đọc ở dạng hình | text-only | không sinh hình; dùng chế độ `puml` dormant nếu thực sự cần (`_dormant/README.md`) |
| Không có Gradle/detekt | môi trường | bỏ bước tuỳ chọn; ghi MANUAL handover trong báo cáo |
