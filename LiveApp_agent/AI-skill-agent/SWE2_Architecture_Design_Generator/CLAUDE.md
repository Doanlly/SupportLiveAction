# Quy tắc chung khi chạy skill (SWE.2 SAD — LiveApp / `LD`)

> **Khi resume một skill sau context compaction:** đọc file skill trước để xác định đang ở bước nào trong state machine — TRƯỚC KHI xử lý Pending Tasks trong bản tóm tắt. Pending Tasks chỉ ghi việc còn dở trong vòng lặp hiện tại, không đại diện cho toàn bộ quy trình.

**Đọc trước mọi skill (binding):** `_COMMON/LIVEAPP_PROFILE.md` (hồ sơ dự án, workspace, ràng buộc cứng) · `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` (định dạng T-SEQ/T-CMP/T-CLS/T-STM) · `_COMMON/ADAPTATION_MAP.md` (component registry, ánh xạ khái niệm) · `rules/sad-text-format.md` (hợp đồng cú pháp SAD dạng văn bản + validator).

## Ba quy tắc nền

1. **TEXT-ONLY.** Không sinh sơ đồ (`.puml` / `.png` / `.svg` / mermaid). Sequence = bảng **T-SEQ**, component model = bảng **T-CMP**, class = T-CLS, state machine = T-STM. Phương pháp phân tích sơ đồ (participant, fragment, activation, ref, thread handoff…) vẫn giữ trong skill, chỉ kết xuất bằng bảng. Công tắc `DIAGRAM_MODE` mặc định `text`; các hướng dẫn `.puml` gốc nằm ở mục `[DORMANT: DIAGRAM_MODE=puml]` (không chạy trừ khi chủ dự án nói rõ "bật puml").
2. **Không có tài liệu đặc tả ngoài.** Dự án cá nhân không có SYS.2, operation-spec Excel, FW interface spec, thư viện nhị phân hay kho mã của khách. Agent **không dừng để xin** những thứ đó: tự thiết kế phần thiếu (component, interface Kotlin, Edge Function contract, luồng màn hình) từ SRS + `LIVEAPP_PROFILE.md` + API Android thật, và ghi **mỗi quyết định** thành `A-nnn` (ASSUMPTION) trong QA Log. `T.B.D` chỉ dành cho **quyết định sản phẩm** của chủ dự án (SRS Phụ lục D).
3. **Hỏi người dùng ở điểm HITL** (AskUserQuestion) như quy trình từng skill; luôn kèm phương án khuyến nghị. Chat với chủ dự án bằng tiếng Việt; nội dung ghi vào SAD bằng tiếng Anh (thuật ngữ kỹ thuật giữ nguyên).

Từ vựng chuẩn của Presentation layer: `UiState` (StateFlow, trạng thái hiển thị), `UiEvent` (hành động người dùng UI → ViewModel qua `onEvent`), `UiEffect` (hiệu ứng một lần ViewModel → UI: điều hướng/rung/snackbar, `Channel(BUFFERED).receiveAsFlow()`).

---

# SWE.2 SAD Skills

## Available Skills

| Skill | Invocation | Generates |
|---|---|---|
| Component Generator | `/component-generator` | SAD §2.1 (T-CMP), §2.2 (component descriptions), §2.3 (relationships), §2.4 (Interface Definition — do agent thiết kế) |
| Permission Definer | `/permission-definer` | Khối **Required Permissions** (Android runtime/manifest permissions) trong từng MAIN component §2.2.1 |
| Scenario-Component Mapping | `/scenario-components-mapping` | SAD §3.1 — Scenario Realization Matrix (INIT + mỗi scenario SRS) |
| Sequence Generator | `/sequence-generator` | Khối **T-SEQ** (bảng văn bản) trong §3.1.x.x.2 từ các MATRIX blocks — không sinh `.puml`/`.png` |
| Dynamic Design | `/sad-dynamic-design` | SAD §3.2 Software Modes / §3.3 Concurrency Model / §3.4 Resource Usage |
| Introduction Writer | `/sad-introduction` | SAD §1 Introduction (1.1–1.5) |
| TOC Generator | `/sad-toc` | SAD `# Table of Contents` (cấp 1.x / 2.x.x / 3.x.x) — chạy sau khi xong các mục, chạy lại khi heading đổi |
| Q&A Log | `/qa-log` (giao thức dùng chung) | `../../docs/SWE.2/QA/<Function>_QA_Log.md` — Q-spec/Q-if/Q-des/Q-beh + bảng Assumptions `A-nnn` |
| SAD Static Review | `/sad-static-review` | Review tĩnh §2.1–2.4 (viewpoints ST-A Block, ST-B Quan hệ, ST-C0…C5 Interface) → `../../docs/REVIEW/<SAD_stem>/static/` + `../../docs/REVIEW/<SAD_stem>_static_review_<YYYYMMDD>.md` (read-only) |
| SAD Dynamic Review | `/sad-dynamic-review` | Review động §3.1 (E Scenario coverage, F Step, G Sequence T-SEQ, H Tương tác giữa scenario) → `../../docs/REVIEW/<SAD_stem>/dynamic/` + `..._dynamic_review_<YYYYMMDD>.md` (read-only) |
| (chung) `sad-review-common` | — | Giao thức dùng chung của 2 skill review (hard rules, input, finding format, subagent) — không chạy riêng |

**Thứ tự khuyến nghị:** `/component-generator` → `/permission-definer` → `/scenario-components-mapping` → `/sequence-generator` → `/sad-dynamic-design` → `/sad-introduction` → `/sad-toc` → `/sad-static-review` → `/sad-dynamic-review`.

---

# Skill: Scenario-Component Mapping

## Purpose
Skill tương tác sinh **Scenario Realization Matrix** (SAD §3.1) cho một function LiveApp, từng scenario một, có người dùng duyệt ở mỗi bước. Cuối mỗi scenario có thể gọi `/sequence-generator` để sinh T-SEQ.

## Invocation
```
/scenario-components-mapping
```
hoặc kèm đường dẫn (tương đối từ thư mục agent; nguồn sự thật nằm ở `../../docs/`):
```
/scenario-components-mapping
- SRS: ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
- SAD: ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
```

## How It Works
```
Phase 1: Scope Discovery (một lần)
  └─ Quét SRS → liệt kê scenario theo feature + loại → user xác nhận scope → dựng skeleton §3.1 (placeholders MATRIX/SEQUENCE)
Phase 2: Analysis Preview (lặp mỗi scenario)
  └─ Steps 1–3: Decompose → Classify Responsibility → Allocate Component Owners → self-check → user duyệt
Phase 3: Final Matrix (lặp mỗi scenario, sau Phase 2)
  └─ Steps 4–5: Interface Mapping → Step Grouping → Matrix → self-check → user duyệt → ghi vào SAD (write_matrix.py)
Phase 4: Finalize (một lần)
  └─ Kiểm tra SAD đầy đủ + đồng bộ §2.4 Interface Definition → user xác nhận
```

## Inputs

| Input | Mô tả |
|---|---|
| SRS | `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md` — scenario Given/When/Then, ID `LD_<Feature>_UC_nnn_SC_(MAIN|ALTERNATE|EDGE|EXCEPTION)_nnn` |
| SAD | `../../docs/SWE.2/LD_SWE2_SAD_<Function>.md` — đã có §2.2/2.3/2.4 (từ `/component-generator`) và placeholder §3.1 |
| Component registry | `../../docs/SWE.2/_work/component_registry.md` (CMP-UI, CMP-LIVE, CMP-ASR, CMP-MATCH, CMP-DICT, CMP-SYNC, CMP-BILL, CMP-CORE, CMP-EF-*, PLT-*, EXT-*) |
| Interface Definition | Không phải file ngoài — §2.4 của chính SAD do agent thiết kế; interface thiếu → thiết kế + `A-nnn` (không còn "T.B.D vì chưa có spec") |

## Files

| File | Mô tả |
|---|---|
| `.claude/commands/component-generator.md` | Skill sinh §2.1–2.4 (/component-generator) |
| `.claude/commands/permission-definer.md` | Skill định nghĩa quyền Android cho MAIN component (/permission-definer) |
| `.claude/commands/scenario-components-mapping.md` | Skill: 4 phase, checklist, skeleton §3.1 |
| `.claude/commands/sequence-generator.md` | Skill sinh T-SEQ (/sequence-generator) |
| `.claude/commands/sad-dynamic-design.md` | Skill sinh §3.2–3.4 |
| `.claude/commands/sad-introduction.md` | Skill sinh §1 |
| `.claude/commands/sad-toc.md` | Skill sinh TOC qua `tools/update_sad_toc.py` |
| `.claude/commands/qa-log.md` | Giao thức Q&A Log dùng chung (câu hỏi + Assumptions `A-nnn`) |
| `.claude/commands/sad-static-review.md`, `sad-dynamic-review.md`, `sad-review-common.md` | Review tĩnh / động / phần chung |
| `rules/sad-text-format.md` | **Hợp đồng cú pháp** SAD text-only (T-CMP, 2.4, matrix, T-SEQ) + danh sách check của validator |
| `rules/step1-decompose.md` … `step5-matrix.md`, `step-grouping.md`, `step-input-output-state.md`, `exception-pattern.md` | Quy tắc phân tích scenario (steps 1–5, nhóm bước G1–G6, state Owner vs User, exception) |
| `rules/android-api-constraint.md` | Ràng buộc API Android cho LiveApp (AC/FG/AU/NW, permission, FGS microphone, các bẫy E.4) |
| `rules/SWE2_Static_Design_Review_Viewpoints.md`, `rules/SWE2_Dynamic_Design_Review_Viewpoints.md` | Checklist review (ST-A…ST-C5, E–H) |
| `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md` | Chính sách giao tiếp giữa module/layer (CP-1…7; dùng bởi component-generator và review ST-B4) |
| `guideline/SWE2_Component_Generator_Agent_Guideline.md`, `guideline/SWE2_Scenario_Component_Interface_Mapping_Guideline_v3.md` | Guideline phân tích component / ánh xạ scenario |
| `template/LD_SWE2_SAD_[Function_Name]_Template.md` | Template SAD |
| `sample/docs/…` | Ví dụ làm sẵn (LiveGuardian: SRS, registry, SAD một phần, QA Log) — chạy tool để thử |
| `tools/*.py` | Công cụ Python (xem bảng dưới) |
| `input/`, `output/` | Chỉ là **vùng đệm** — nguồn sự thật là `../../docs/` |

## Tools (Windows: `py -3 -I tools/<script>.py`; chỉ stdlib, không cần mạng)

| Tool | Vai trò |
|---|---|
| `write_matrix.py` / `write_sequence.py` | Ghi/cập nhật MỘT khối matrix / T-SEQ vào SAD (INSERT/UPDATE/APPEND; giữ LF/CRLF) |
| `verify_sequence.py` | Validator T-SEQ so với 2.2/2.3/2.4 của SAD (`--all`, `--seq`, `--strict`, `--json`; mặc định `--mode text`) |
| `get_sequence_index.py` | Chỉ mục JSON mọi sequence (provides/requires/refs) — dùng tra `ref` |
| `get_dependency_graph.py` | Đồ thị phụ thuộc giữa usecase từ SRS (thứ tự xử lý) |
| `update_sad_toc.py` | Sinh/cập nhật TOC |
| `get_sad_main_components.py`, `update_sad_permissions.py`, `get_component_manifest_permissions.py` | Hỗ trợ `/permission-definer` (đọc MAIN component, ghi khối quyền, quét `AndroidManifest.xml` khi đã có `src/`) |
| `get_service_threads.py`, `get_resource_hints.py` | Gợi ý luồng/tài nguyên từ mã Kotlin (cho `/sad-dynamic-design`; chưa có `src/` thì trả `no_source`, không phải lỗi) |
| `sad_dynamic_tools.py` | Phần cơ học của `/sad-dynamic-review` (`build`, `merge-llm`, `conclude`, `check-ids`) |
| `sad_text_lib.py` | Thư viện dùng chung (không chạy trực tiếp) |

## Component IDs (LiveApp)

| ID | Module | Ghi chú |
|---|---|---|
| CMP-UI | UI (Compose) | Presentation: screens, `UiState`/`UiEvent`/`UiEffect`, ViewModel |
| CMP-LIVE | Live engine | Phiên live, Guardian, Teleprompter, Timeline, trạng thái phiên |
| CMP-ASR | ASR | `AsrEngine` + `SpeechRecognizerAdapter` / `SherpaOnnxAdapter` |
| CMP-MATCH | Matcher | Khớp từ cấm/allowlist, quyết định cảnh báo |
| CMP-DICT | Dictionary | Từ điển + đồng bộ delta (nội bộ) |
| CMP-SYNC | Sync | Đồng bộ dữ liệu với Supabase |
| CMP-BILL | Billing | Google Play Billing + xác minh mua |
| CMP-CORE | Core | Tiện ích dùng chung (Result, dispatcher, logging) |
| CMP-EF-GEN / VERIFY / RTDN / DICT | Backend | Edge Functions `generate-script`, `verify-purchase`, `rtdn-webhook`, `dict-delta` |
| PLT-* / EXT-* | Android framework / ngoài hệ thống | Luôn là RELATED (`PLT-*` = `SpeechRecognizer`, `Vibrator`, `AudioManager`…; `EXT-SUPABASE/PLAY/AI`) |

Interface naming: `ClassName.methodName` (vd `GuardianEngine.alerts`, `AsrEngine.partials`, `GenerateScriptFunction.invoke`, `AudioManager.requestAudioFocus`). Chữ ký trong §2.4: `[suspend ]ClassName.methodName(param: Type, …): ReturnType`.

Hằng ràng buộc cứng (mọi thiết kế phải tuân): C-1 không để AI key trong APK; C-2 chỉ Play Billing; C-3 FGS microphone chỉ start khi ở foreground; C-4 không đọc nội dung TikTok/Shopee/Facebook; BR-004 không lưu/gửi audio-transcript khi chưa có consent; NFR-PERF-001 partial ASR → cảnh báo ≤ 300 ms p95; Live Mode chạy offline.
