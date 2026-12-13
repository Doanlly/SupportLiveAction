# SWE.2 SAD — Architecture Design Generator (LiveApp)

Bộ **AI Skill (Claude Code)** hỗ trợ tạo **Software Architecture Document (SAD)** theo ASPICE SWE.2 cho app cá nhân **"Trợ lý Đạo diễn Livestream"** (Livestream Director, mã dự án `LD`, Kotlin + Jetpack Compose): từ Static Architecture (mục 2) đến Dynamic Architecture (mục 3) và Introduction (mục 1).

Vị trí trong chuỗi: `SWE.1 SRS` (`docs/SWE.1/LD_SWE1_<Function>_SRS.md`) → **SWE.2 SAD** (`docs/SWE.2/LD_SWE2_SAD_<Function>.md`) → SWE.3 SDD/Code → kiểm thử.

---

## Mục lục

1. [Ba quy tắc nền](#1-ba-quy-tắc-nền)
2. [Yêu cầu](#2-yêu-cầu)
3. [Cấu trúc thư mục và workspace](#3-cấu-trúc-thư-mục-và-workspace)
4. [Thứ tự sử dụng skill](#4-thứ-tự-sử-dụng-skill)
5. [Chi tiết từng skill](#5-chi-tiết-từng-skill)
6. [DIAGRAM_MODE và định dạng văn bản (T-CMP / T-SEQ)](#6-diagram_mode-và-định-dạng-văn-bản)
7. [QA Log và ASSUMPTION](#7-qa-log-và-assumption)
8. [Công cụ (tools/) trên Windows](#8-công-cụ-tools-trên-windows)
9. [Sample](#9-sample)
10. [Lưu ý và tips](#10-lưu-ý-và-tips)
11. [Ước tính RAM/CPU cho mục 3.4](#11-ước-tính-ramcpu-cho-mục-34)

---

## 1. Ba quy tắc nền

1. **TEXT-ONLY.** Không sinh sơ đồ (`.puml`/`.png`/`.svg`/mermaid). Component model = bảng T-CMP; sequence = bảng T-SEQ; (class = T-CLS, state = T-STM, định nghĩa ở `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`). Phương pháp phân tích sơ đồ vẫn nằm trong skill.
2. **Không có tài liệu đặc tả ngoài.** Dự án không có SYS.2, operation-spec Excel, interface spec của firmware, thư viện nhị phân hay kho mã của khách. Agent tự thiết kế phần thiếu (component, interface Kotlin, Edge Function REST/JSON, luồng màn hình) dựa trên SRS + `_COMMON/LIVEAPP_PROFILE.md` + API Android thật, rồi ghi mỗi quyết định thành `A-nnn` (ASSUMPTION) trong QA Log — **không dừng lại xin file không tồn tại**. `T.B.D` chỉ dành cho quyết định sản phẩm của chủ dự án.
3. **Người dùng duyệt ở điểm HITL** (AskUserQuestion) của từng skill; agent luôn đề xuất phương án khuyến nghị. Chat bằng tiếng Việt, nội dung SAD bằng tiếng Anh.

Từ vựng Presentation layer: `UiState` (StateFlow), `UiEvent` (người dùng → ViewModel qua `onEvent`), `UiEffect` (một lần, ViewModel → UI: điều hướng/rung/snackbar; `Channel(BUFFERED).receiveAsFlow()`).

---

## 2. Yêu cầu

- **Claude Code** (CLI hoặc IDE extension); working directory = thư mục này (`...\AI-skill-agent\SWE2_Architecture_Design_Generator\`).
- **Python 3** trên Windows: dùng `py -3 -I tools/<script>.py` (`-I` = isolated). Chỉ thư viện chuẩn; không cần mạng.
- SRS của function đã có ở `../../docs/SWE.1/` (định dạng SWE.1: Feature → Usecase → Scenario Given/When/Then, ID `LD_<Feature>_UC_nnn_SC_(MAIN|ALTERNATE|EDGE|EXCEPTION)_nnn`).
- Đọc `_COMMON/LIVEAPP_PROFILE.md` để nắm sản phẩm, ràng buộc cứng (C-1…C-4, BR-004, NFR-PERF-001) và quyết định công nghệ.

---

## 3. Cấu trúc thư mục và workspace

```
SWE2_Architecture_Design_Generator/
├── CLAUDE.md                  ← quy tắc + bảng skill (Claude Code đọc tự động)
├── README.md                  ← file này
├── ADAPTATION_REPORT.md       ← báo cáo chuyển đổi từ bản gốc ô tô sang LiveApp
├── TEXT_PLAYBOOK.txt          ← bản rút gọn thuần văn bản để huấn luyện agent nhỏ
├── _COMMON/                   ← LIVEAPP_PROFILE, TEXT_ONLY_OUTPUT_POLICY, ADAPTATION_MAP (binding)
├── .claude/commands/          ← skill: component-generator, permission-definer, scenario-components-mapping,
│                                 sequence-generator, sad-dynamic-design, sad-introduction, sad-toc, qa-log,
│                                 sad-static-review, sad-dynamic-review, sad-review-common
├── rules/                     ← step1…step5, step-grouping, step-input-output-state, exception-pattern,
│                                 android-api-constraint, sad-text-format (hợp đồng cú pháp),
│                                 SWE2_Static/Dynamic_Design_Review_Viewpoints
├── guideline/                 ← LIVEAPP_MODULE_COMMUNICATION_POLICY, Component_Generator_Agent_Guideline,
│                                 Scenario_Component_Interface_Mapping_Guideline_v3
├── template/                  ← LD_SWE2_SAD_[Function_Name]_Template.md
├── tools/                     ← Python (xem mục 8)
├── sample/docs/               ← ví dụ LiveGuardian (SWE.1 SRS, SWE.2 SAD một phần + registry + QA Log)
├── input/  output/            ← chỉ là vùng đệm (nguồn sự thật là ../../docs)
```

**Workspace (nguồn sự thật):**

```
C:\AZ_Project\LiveApp\
├── docs\SWE.1\   LD_SWE1_<Function>_SRS.md
├── docs\SWE.2\   LD_SWE2_SAD_<Function>.md ; _work\component_registry.md ; _work\dependency_graph.json ; QA\<Function>_QA_Log.md
├── docs\SWE.3\<Component>\ ...
├── docs\REVIEW\  <SAD_stem>\static|dynamic\ ; <SAD_stem>_static_review_<YYYYMMDD>.md ; <SAD_stem>_dynamic_review_<YYYYMMDD>.md
├── src\          ← dự án Android (Gradle multi-module; chưa có thì các tool quét mã trả no_source)
└── AI-skill-agent\SWE2_Architecture_Design_Generator\   ← thư mục này
```

---

## 4. Thứ tự sử dụng skill

```
BƯỚC 1  /component-generator          → §2.1 T-CMP, §2.2, §2.3, §2.4 (agent tự thiết kế interface)
BƯỚC 1.5 /permission-definer          → khối "Required Permissions" trong §2.2.1 (quyền Android)
BƯỚC 2  /scenario-components-mapping  → §3.1 Scenario Realization Matrix (INIT + mỗi scenario)
BƯỚC 2.5 /sequence-generator          → T-SEQ trong §3.1.x.x.2 (gọi tự động từ bước 2 hoặc chạy độc lập)
BƯỚC 3  /sad-dynamic-design           → §3.2 Modes, §3.3 Concurrency, §3.4 Resources
BƯỚC 4  /sad-introduction             → §1 Introduction (1.1–1.5)
BƯỚC 5  /sad-toc                      → Table of Contents (chạy lại khi heading đổi)
REVIEW  /sad-static-review, /sad-dynamic-review  (chỉ đọc SAD)
```

Xuyên suốt: `qa-log` ghi câu hỏi và `A-nnn` vào `../../docs/SWE.2/QA/<Function>_QA_Log.md`.

---

## 5. Chi tiết từng skill

| Skill | Mục đích | Gọi | Đầu ra |
|---|---|---|---|
| `/component-generator` | Static design: phân rã component theo layer (UI/Presentation/Domain/Data/Core/Backend/Platform/External), thiết kế interface | `/component-generator` hoặc `/component-generator LiveGuardian` | §2.1–2.4 trong SAD; cập nhật registry; `A-nnn` cho mỗi interface thiết kế |
| `/permission-definer` | Quyền Android cho từng MAIN component (RECORD_AUDIO, FOREGROUND_SERVICE_MICROPHONE, POST_NOTIFICATIONS, INTERNET, WAKE_LOCK, VIBRATE, BLUETOOTH_CONNECT…) và lý do/kiểu cấp quyền | `/permission-definer` | Khối `Required Permissions` ở §2.2.1.N |
| `/scenario-components-mapping` | Matrix mỗi scenario: decompose → classify → allocate → interface mapping → grouping → matrix; 4 phase, HITL mỗi scenario | `/scenario-components-mapping` (kèm `- SRS:` / `- SAD:`) | Khối `<!-- MATRIX: <SC_ID> -->` đã điền |
| `/sequence-generator` | T-SEQ từ matrix: participant theo layer, fragment `alt/loop/par/break/ref`, đánh số thập phân, thread handoff | `/sequence-generator` (tuỳ chọn `- Usecase:` / `- Scenario:`) | Khối T-SEQ ghi bằng `write_sequence.py`; verify bằng `verify_sequence.py` |
| `/sad-dynamic-design` | Modes (trạng thái phiên DRAFT…RECOVERABLE, chế độ mạng/ASR…), Concurrency (dispatcher, scope, thread), Resource (RAM/CPU) | `/sad-dynamic-design` | §3.2–3.4 |
| `/sad-introduction` | Purpose, Scope, Glossary (kể cả `UiState/UiEvent/UiEffect`), References, Overview | `/sad-introduction` | §1.1–1.5 |
| `/sad-toc` | TOC cấp 1.x / 2.x.x / 3.x.x | `/sad-toc` | `# Table of Contents` (`update_sad_toc.py`) |
| `/sad-static-review` | Review §2.1–2.4: A Block, B Quan hệ (phân tầng, `LIVEAPP_MODULE_COMMUNICATION_POLICY`), C Interface (ST-C0…C5: tính hiện thực Android, nhất quán, `Origin` trung thực, `A-nnn` tồn tại) | `/sad-static-review [SAD]` | DT-00…DT-13 + report, ghi vào `../../docs/REVIEW/` |
| `/sad-dynamic-review` | Review §3.1: E Scenario coverage, F Step, G Sequence (T-SEQ), H Tương tác giữa scenario | `/sad-dynamic-review [SAD]` (cần dữ liệu static trước) | DD-00…DD-09 + report |

Chi tiết quy trình từng skill nằm trong `.claude/commands/<skill>.md`; mọi quy tắc phân tích nằm ở `rules/` và `guideline/`.

---

## 6. DIAGRAM_MODE và định dạng văn bản

- `DIAGRAM_MODE=text` (**mặc định**): mọi đầu ra là Markdown thuần văn bản/bảng.
  - **T-CMP** (§2.1): hai bảng — Components (`CM-<Function>-01`) và Relationships (`R-nn`).
  - **T-SEQ**: `#### Sequence: <SEQ_ID> — <title>   (Scenario: <SC_ID>)` + `Participants:` + bảng 8 cột `| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |`. Fragment `alt/else/loop/par/break/end/ref [SEQ_ID]` (không dùng `opt`); đánh số thập phân; `Note: Output: <Comp> = <state>`; `Note: thread=<dispatcher>`.
  - Hợp đồng đầy đủ + danh sách check của validator: `rules/sad-text-format.md`.
- `DIAGRAM_MODE=puml` (**ngủ đông**): chỉ khi chủ dự án nói rõ. Hướng dẫn `.puml` gốc nằm ở các mục `[DORMANT: DIAGRAM_MODE=puml]` trong skill; công cụ hỗ trợ chế độ này tối thiểu (`--mode puml` của `verify_sequence.py` / `get_sequence_index.py` chỉ quét cú pháp chung; `sad_dynamic_tools.py` chưa hỗ trợ). Repo không đi kèm trình render.

---

## 7. QA Log và ASSUMPTION

- File: `../../docs/SWE.2/QA/<Function>_QA_Log.md` (mẫu: `sample/docs/SWE.2/QA/LiveGuardian_QA_Log.md`).
- Gồm: `Q-spec-XX` (đặc tả), `Q-if-XX` (interface), `Q-des-XX` (thiết kế), `Q-beh-XX` (hành vi) + bảng **Assumptions** `A-nnn` (`Origin | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng | Tham chiếu | Status`).
- Trạng thái: `✅ Answered` (chủ dự án đã trả lời), `🅰 ASSUMPTION` (agent tự quyết, chờ duyệt), `⏭ T.B.D` (quyết định sản phẩm đang chờ).
- Mọi dòng §2.4 có `Origin` = `DESIGNED A-nnn` hoặc `EF-CONTRACT A-nnn` phải có `A-nnn` tương ứng; `ANDROID` = API framework thật; `T.B.D Q-if-nn` chỉ khi là quyết định sản phẩm.

---

## 8. Công cụ (`tools/`) trên Windows

Chạy từ thư mục agent: `py -3 -I tools/<script>.py ...`

| Tool | Cách dùng chính |
|---|---|
| `verify_sequence.py` | `--sad <SAD> --all [--strict] [--json]` hoặc `--seq <SEQ_ID>`; exit 0 = pass. Kiểm: header/8 cột/Kind, participant ∈ 2.2, Message ∈ 2.4, `From→To` ∈ 2.3, fragment cân, `ref` tồn tại, đánh số thập phân. Placeholder = `PENDING` (không phải lỗi) |
| `get_sequence_index.py` | `--sad <SAD> [--id ID] [--type MAIN\|ALTERNATE\|EDGE\|EXCEPTION\|INIT\|EXIT] [--pending-only]` → JSON `provides/requires/refs` |
| `write_sequence.py` | `--id <SEQ_ID> --file <SAD> --content-file <tmp> [--check] [--dry-run]` (INSERT/UPDATE một khối T-SEQ) |
| `write_matrix.py` | `--id <SC_ID\|INIT> --file <SAD> --content-file <tmp>` (INSERT/UPDATE/APPEND một khối matrix) |
| `get_dependency_graph.py` | `--file <SRS> [--output ../../docs/SWE.2/_work/dependency_graph.json] [--format table]` |
| `update_sad_toc.py` | `<SAD> [--max-depth 3] [--dry-run]` |
| `get_sad_main_components.py` | `--file <SAD>` → JSON MAIN component (layer, type, package, responsibilities, permissions) |
| `update_sad_permissions.py`, `get_component_manifest_permissions.py` | Ghi khối quyền vào §2.2.1; quét `AndroidManifest.xml` (không có `src/` → `no_source`) |
| `get_service_threads.py`, `get_resource_hints.py` | Quét mã Kotlin cho dispatcher/scope/Service và hằng số chu kỳ/timeout/kích thước (cho §3.3/§3.4; không có `src/` → `no_source`) |
| `sad_dynamic_tools.py` | `build \| merge-llm \| conclude \| check-ids \| extract-dt03` — phần cơ học của review động/tĩnh |

Ví dụ kiểm tra nhanh trên sample:
```
py -3 -I tools/verify_sequence.py --sad sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md --all --strict
py -3 -I tools/get_sequence_index.py --sad sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
py -3 -I tools/get_dependency_graph.py --file sample/docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md --format table
```

**TODO (khoảng trống đã biết):** chưa có tool kiểm tra tự động *khớp ma trận ↔ T-SEQ* (skill hướng dẫn agent đối chiếu thủ công — "Level 2" trong `/sequence-generator`); các tool quét Kotlin dùng regex nên chỉ là gợi ý.

---

## 9. Sample

`sample/docs/` minh hoạ function **LiveGuardian** (partial ASR → matcher → alert): SRS (3 scenario, 2 usecase), `component_registry.md`, SAD với §2.1–2.4 (T-CMP), một Scenario Realization Matrix (INIT và `UC_001_SC_MAIN_001`) cùng T-SEQ tương ứng (có `ref`, `alt/else/end`, thread handoff), và QA Log với `A-001…A-010`. Dùng để thử các tool ở mục 8 và làm mẫu khi viết SAD thật (đặt vào `../../docs/SWE.2/`, không sửa `sample/` thành sản phẩm).

---

## 10. Lưu ý và tips

- **Resume:** đọc file skill trước để biết đang ở bước nào (xem `CLAUDE.md`).
- **Interface thiết kế (§2.4):** ổn định, tối thiểu, kiểm thử được, dựa trên `suspend`/`Flow`; dữ liệu động đi qua Flow, `get…()` chỉ cho snapshot tĩnh; mỗi dòng có Provider/Consumer và `Origin`. Edge Function: `<Name>Function.invoke(request): Result<Response>` ở §2.4, REST/JSON (`POST /functions/v1/<name>`, JWT, `schemaVersion`, mã lỗi) ở §2.4.1.
- **Live Mode offline:** đường LIVE (CMP-LIVE/ASR/MATCH/DICT) không phụ thuộc mạng; AI chỉ nằm trong Edge Function (C-1).
- **Exception scenario** dùng pattern rút gọn: `Trigger → Detect → Reject/Fallback → Notify → UI Update` (xem `rules/exception-pattern.md`); thường 3–5 step.
- **Các bẫy "không mặc định đúng"** (SRS E.4): beep qua `STREAM_SYSTEM`, ASR tiếng Việt on-device có sẵn mọi máy, API comment TikTok, VietQR trong app — xem `rules/android-api-constraint.md`.
- **Làm function khác:** mỗi lần gọi skill là một session mới; đổi đường dẫn SRS/SAD.
- **Tiết kiệm token ở review:** `sad_dynamic_tools.py` làm phần cơ học (bảng DD-01…04, pack theo UC) — LLM chỉ phân tích.

---

## 11. Ước tính RAM/CPU cho mục 3.4

Do `/sad-dynamic-design` thực hiện (chi tiết: `.claude/commands/sad-dynamic-design.md`, Phase 4). Tóm tắt:

- Thiết bị tham chiếu: tầm trung, 4 GB RAM, 8 nhân, API 31+ — ghi thành **một** `A-nnn`.
- **RAM process-aware:** các luồng cùng process dùng chung heap; mỗi dòng chỉ cộng RAM sở hữu riêng + stack, không tính lại baseline process (Compose/Hilt/Room runtime).
- **CPU độc lập theo luồng** (% của một nhân tham chiếu); dòng tổng **cộng Steady, không cộng Peak** (peak không đồng thời); Peak ≥ Steady.
- Hệ số điều chỉnh: kích thước model/chỉ mục từ điển, tần suất partial ASR (~2–5 lần/s), độ dài phiên (heap không tăng theo thời gian phiên), pin (FGS microphone + màn hình bật).
- `Constraint Reference` lấy từ SRS (vd `NFR-PERF-001: partial → alert ≤ 300 ms p95`); chưa có ràng buộc → agent đề xuất ngân sách + `A-nnn`; `T.B.D` chỉ khi là quyết định sản phẩm.
- `get_service_threads.py` / `get_resource_hints.py` hiệu chỉnh Notes khi đã có mã Kotlin trong `../../src/`.
