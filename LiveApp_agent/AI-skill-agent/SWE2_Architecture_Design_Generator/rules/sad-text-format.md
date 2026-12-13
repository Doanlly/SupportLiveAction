# SAD Text Format — hợp đồng định dạng của SAD dạng văn bản (normative)

> Mọi skill và tool của agent SWE.2 đọc/ghi SAD theo file này. Nó cụ thể hóa `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` (T-SEQ / T-CMP) cho SAD của LiveApp.
> `DIAGRAM_MODE=text` là mặc định. Không sinh `.puml/.png/.svg/mermaid`; không chèn ảnh.

## 1. Tên file, thư mục, ID

| Mục | Quy ước |
|---|---|
| SAD | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` (từ agent: `../../docs/SWE.2/…`). `<Function>` = PascalCase không dấu cách, vd `LiveGuardian`, `Teleprompter`, `ScriptAI`, `Timeline`, `DictionarySync`, `Billing` |
| SRS vào | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` |
| Vùng làm việc | `docs/SWE.2/_work/` — `component_registry.md` (registry Component ID), `function_ids.md`, `dependency_graph.json` |
| QA Log | `docs/SWE.2/QA/<Function>_QA_Log.md` (giao thức: `.claude/commands/qa-log.md`) |
| Usecase ID | `LD_<Feature>_UC_nnn` (lấy nguyên văn từ SRS) |
| Scenario ID | `<Usecase ID>_SC_<MAIN|ALTERNATE|EDGE|EXCEPTION>_nnn` |
| Sequence ID | `<Usecase ID>_SQ_nnn` (3 chữ số, tăng dần trong usecase); Initialization: `LD_<Function>_INIT_SQ_001` |
| Component ID | Registry `CMP-*` / `PLT-*` / `EXT-*` (xem §3). Alias nếu cần: thay `-` bằng `_` |

## 2. Khung SAD (giữ nguyên đánh số để SWE.3 tìm đúng)

```
Software Architectural Design / <Function> / Project Code: LD / bảng Version + Record of change
# Table of Contents                      (do /sad-toc sinh)
# 1 Introduction        1.1 Purpose · 1.2 Scope · 1.3 Definitions · 1.4 References · 1.5 Overview
# 2 Static Architecture
## 2.1 Component Model                   (T-CMP: 2 bảng — Components, Relationships)
## 2.2 Component Descriptions            2.2.1 MAIN Components (#### 2.2.1.N <Name>) · 2.2.2 RELATED Components
## 2.3 Component Relationships           (bảng)
## 2.4 Interface Definition              (bảng, do agent THIẾT KẾ; cột Origin) [+ ### 2.4.1 Data Types & Contracts]
# 3 Dynamic Architecture
## 3.1 Scenario Realization              3.1.1 Initialization · 3.1.N <Usecase> → 3.1.N.T <Type> Scenario → 3.1.N.T.S <Scenario title>
###### 3.1.N.T.S.1 Scenario-Components mapping   (ma trận)
###### 3.1.N.T.S.2 Sequence (T-SEQ)              (khối T-SEQ)
## 3.2 Software Modes · 3.3 Concurrency Model · 3.4 Resource Usage
```
T = 1 Main · 2 Alternate · 3 Edge · 4 Exception (đủ 4 mục; loại trống ghi `*None defined.*`). N bắt đầu từ 2 (3.1.1 = Initialization).

Placeholder trong khung (skill `scenario-components-mapping` tạo ở Phase 1):
```
###### 3.1.N.T.S.1 Scenario-Components mapping
<!-- MATRIX: <SCENARIO_ID> -->
*To be completed.*
###### 3.1.N.T.S.2 Sequence (T-SEQ)
<!-- SEQUENCE: <SEQUENCE_ID> -->
*To be completed.*
```
Initialization (3.1.1) dùng `<!-- MATRIX: INIT -->` / `<!-- SEQUENCE: LD_<Function>_INIT_SQ_001 -->`.

Sau khi điền, mục `.1` có header block rồi bảng ma trận; mục `.2` có `**Sequence ID:** <SEQ_ID>` rồi khối T-SEQ (§5):
```
**Scenario ID:** <SC_ID><br>
**Sequence ID:** <SEQ_ID><br>
**Description:** <mô tả>
```
(`Sequence Diagram ID` của bản cũ = `Sequence ID`; tool chấp nhận cả hai khi đọc, chỉ ghi `Sequence ID`.)

## 3. Component model

**Granularity.** Một SAD component = khối kiến trúc có 1 trách nhiệm chính, có facade/interface công khai (`ClassName.methodName`), ≤ ~12 khối MAIN cho 1 function. Registry mức module (ADAPTATION_MAP §1): `CMP-UI, CMP-LIVE, CMP-ASR, CMP-MATCH, CMP-DICT, CMP-SYNC, CMP-BILL, CMP-CORE`; backend `CMP-EF-GEN, CMP-EF-VERIFY, CMP-EF-RTDN, CMP-EF-DICT`; ngoài hệ thống `EXT-SUPABASE, EXT-PLAY, EXT-AI`. Khi một module có ≥2 khối tham gia, dùng ID con `CMP-<MOD>-<SHORT>` (vd `CMP-LIVE-GUARD`, `CMP-UI-LIVEVM`) và đăng ký trong `docs/SWE.2/_work/component_registry.md` (cột: `Component ID | Name | Module | Layer | Type | Package | Functions`). Component Android framework dùng `PLT-<SHORT>` (vd `PLT-AUDIOREC` = `AudioRecord`, `PLT-VIB` = `Vibrator`).

| Layer (cột `Layer`) | Ý nghĩa | Type gợi ý |
|---|---|---|
| `UI` | Composable screen / component | Compose Screen |
| `Presentation` | ViewModel, UiState/UiEvent/UiEffect | Hilt ViewModel |
| `Domain` | UseCase, engine, matcher, state machine (không phụ thuộc Android) | Kotlin class / Kotlin module |
| `Data` | Repository, Room DAO, Retrofit/Supabase client, ASR adapter | Repository / Adapter |
| `Core` | Tiện ích dùng chung | Kotlin library |
| `Backend` | Edge Function | Supabase Edge Function (Deno) |
| `Platform` | API Android framework (luôn RELATED, không bao giờ MAIN) | Android framework API |
| `External` | Supabase, Google Play, nhà cung cấp AI, người dùng/thiết bị ngoài | External System |

Quy tắc phụ thuộc (kiểm bởi review viewpoint B): `UI → Presentation → Domain ← Data`; `Domain` không import Android; `Data` tới `Platform`/`External`/`Backend`; Platform/External KHÔNG gọi ngược lên UI (chỉ callback/Flow); không component nào gọi ngược `ui`; chỉ `Data(sync/billing)` gọi Edge Function (C-1/C-2); Live Mode không gọi mạng.

### T-CMP trong mục 2.1
```
#### Component Model: CM-<Function>-01 — <tên>
| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
|---|---|---|---|---|---|
#### Component Relationships: CM-<Function>-01
| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
|---|---|---|---|---|---|
```
`Tên` và `From/To` PHẢI trùng tuyệt đối tên ở 2.2 / 2.3. Mỗi component có ≥1 dòng Relationship (không có khối "cô lập"). `Relationship ID` = `R-nn`, ứng với dòng số nn của 2.3. `Interface` = `ClassName.methodName` hoặc `—` (chỉ khi quan hệ không có API gọi trực tiếp).

## 4. Bảng 2.2.2 / 2.3 / 2.4

- **2.2.1.N** (mỗi MAIN): bảng `Item | Value` gồm `Component ID`, `Layer`, `Type`, (tuỳ chọn) `Package`; sau đó `**Description:**`, `**Responsibilities:**` (2–3 bullet < 12 từ), `**Required Permissions:**` (do `/permission-definer`).
- **2.2.2**: `No. | Component Name | Component ID | Layer | Role in <Function> function | Related Use Cases`.
- **2.3**: `No. | Source Component | Target Component | Relationship Type | Description | Notes`. Relationship Type ∈ `Presentation Dependency` (UI → ViewModel), `UseCase Dependency` (Presentation → Domain và Domain → Domain), `Repository Dependency` (Domain → Data qua repository/port do domain sở hữu), `Flow Subscription` (Flow/SharedFlow/StateFlow/Channel; Source = bên PHÁT, Target = bên thu — cùng chiều với event), `Callback Dependency` (listener/callback của framework: Source = bên gọi callback), `Platform API Dependency` (component → API Android), `Backend API Dependency` (HTTPS → Edge Function), `Persistence Dependency` (→ Room), `External Dependency`. Với mọi quan hệ chỉ cần có mặt MỘT dòng cho mỗi cặp component khi kiểm bằng tool (chiều gọi/chiều event đều được chấp nhận).
- **2.4**: `No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin`.
  - `Interface Specification` = `[suspend ]ClassName.methodName(param: Type, …): ReturnType` (Kotlin). Dạng ngắn trong ma trận/T-SEQ: `ClassName.methodName`.
  - `Origin` ∈ `ANDROID` (API framework thật, đúng tên/gói) · `DESIGNED A-nnn` (agent tự thiết kế; `A-nnn` là dòng ASSUMPTION trong QA Log) · `EF-CONTRACT A-nnn` (hợp đồng REST/JSON của Edge Function) · `T.B.D Q-if-nn` (chỉ khi cần quyết định sản phẩm của chủ dự án).
  - `### 2.4.1 Data Types & Contracts` (tuỳ chọn): bảng `Type | Fields (name: Type) | Dùng bởi` cho DTO/UiEvent/UiEffect/enum xuất hiện trong chữ ký; với Edge Function thêm `Method/Path`, request/response JSON field, mã lỗi.

## 5. T-SEQ (định dạng khối sequence trong mục `3.1.N.T.S.2`)

```
#### Sequence: <SEQ_ID> — <tên>   (Scenario: <SC_ID>)
Participants: P1=User · P2=LiveScreen · P3=LiveViewModel · …
Input States: <Component> = <trạng thái>; <Component> = <trạng thái>     (tuỳ chọn)
System State: <mô tả>                                                    (tuỳ chọn)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | tap "Bắt đầu" | — | sync | | Trigger: Touch |
| 2 | LiveScreen | LiveViewModel | LiveViewModel.onStartClicked() | — → Unit | sync | | |
```
Quy tắc cú pháp (validator `tools/verify_sequence.py` kiểm):

1. Dòng `**Sequence ID:** <SEQ_ID>` đứng ngay trước mỗi khối `#### Sequence:` (thiếu = cảnh báo). Header chính xác như trên; 8 cột; 1 dòng/message; không gộp ô; không `<br>`, không ký tự `|` trong ô (dùng `¦` hoặc `/`).
2. `Participants` liệt kê đúng thứ tự cột trái→phải (User/System → UI → Presentation → Domain → Data → Platform → Backend → External). Mỗi tên (trừ actor `User`, `System`, `Admin`) PHẢI có trong 2.2 (MAIN hoặc RELATED). `From`/`To` chỉ dùng tên đã khai báo; ID `P<n>` chỉ để đọc.
3. `Kind` ∈ `sync | async | return | self | create | destroy`. `sync` = caller chờ kết quả (gọi hàm/`suspend`); `async` = bắn rồi đi (emit vào `SharedFlow`/`Channel`, post sang dispatcher khác, callback không có giá trị trả về); `self` = xử lý nội bộ (Message = hành động tự nhiên + `(internal)`); `return` chỉ khi giá trị trả về quan trọng, From=callee, To=caller (nếu `Args → Return` của dòng gọi đã nêu kiểu trả về thì không cần dòng return).
4. `Message` của `sync|async|create` giữa hai component PHẢI ở dạng `ClassName.methodName(args)` và `ClassName.methodName` phải có trong 2.4 (ngoại lệ: dòng có From = `User`/`System` ghi gesture/sự kiện tự nhiên: `tap "…"`, `lifecycle onStop`, `timer 15 phút`).
5. `Args → Return`: `kiểu args → kiểu trả về` theo chữ ký 2.4 (`—` nếu không có). Với API Android dùng tên thật. Ở dòng phát bất đồng bộ qua Flow/SharedFlow/StateFlow, phần Return có thể ghi kiểu phần tử bên trong (vd `AsrPartial` cho `Flow<AsrPartial>`). `From`/`To` của dòng nên khớp Provider/Consumer của dòng 2.4 tương ứng (chiều gọi hoặc chiều event đều được; lệch = cảnh báo).
6. `Fragment` ∈ `alt [cond] | else [cond] | loop [cond] | par | break [cond] | end | ref [<SEQ_ID>]`. Luôn dùng `alt` cho mọi nhánh điều kiện (kể cả 1 nhánh) — KHÔNG dùng `opt`. Dòng fragment riêng: `From/To/Message/Args/Kind` = `—`. Một dòng message có thể kèm `alt/loop/par` ở cột Fragment: fragment mở SAU message đó. Mỗi `alt/loop/par` có `end`; `else` chỉ trong `alt`/`par`. `ref [SEQ_ID]` (phần mở rộng so với policy, dùng cho tiền điều kiện đã mô tả ở sequence khác) — dòng riêng, `Note` mô tả tiền điều kiện (có thể giới hạn bước: `Steps 1–3`); `SEQ_ID` phải tồn tại trong SAD (ref tới placeholder chưa điền = cảnh báo).
7. `#`: số thập phân phân cấp: `N` = bước mức cao / trigger mới; `N.M` = message gửi trong execution của dòng `N` (callee của `N` đang chạy) hoặc nằm trong fragment mở ở dòng `N`. Mọi dòng nằm trong một fragment (kể cả dòng `else` và `end`) được đánh số `<số dòng mở fragment>.x`. Mọi tiền tố cha phải tồn tại; số không trùng, tăng dần theo thứ tự dòng. Một dòng `ref` có thể đứng ở mức cao nhất.
8. Bất đồng bộ giữa luồng/dispatcher (thay "Binder → worker thread" của bản cũ): dòng `async` + `Note: thread=<Dispatchers.Default|Main|IO|Handler…>`; callback quay về kèm `Note: thread=Main`. Mỗi ranh giới luồng là một dòng riêng.
9. Trigger của người dùng/hệ thống: `Note` dòng đầu ghi `Trigger: Touch | MediaKey | Voice | System | Mixed` (Voice = người dùng nói, đi vào ASR; Mixed = nhánh `alt` cho nhiều loại). `MediaKey` đi qua `MediaSession`/callback (FR-LIVE-012); KHÔNG coi tắt âm bằng `STREAM_SYSTEM` là đúng (SRS E.4).
10. Trạng thái: `Input States:` (trước bước 1) và `Note: Output: <Component> = <trạng thái>` ở dòng gây thay đổi; nhiều trạng thái cách nhau `;`. Khớp với dòng `Input State` / `→ Output State` của ma trận.
11. Dòng trạng thái/ref không được đánh số riêng ngoài quy tắc 7.
12. Message tới/từ Platform hay External ghi API thật (`AudioRecord.read`, `Vibrator.vibrate`, `BillingClient.launchBillingFlow`, `supabase functions: dict-delta`).

## 6. Danh mục kiểm tự động (tool)

| Tool | Kiểm |
|---|---|
| `tools/verify_sequence.py` (dùng `tools/sad_text_lib.py`) | Cú pháp T-SEQ (1–7), participant ∈ 2.2, Interface ∈ 2.4, cặp `From→To` có quan hệ trong 2.3 hoặc là actor, `alt/else/end` cân, `ref` trỏ được. `--strict` biến cảnh báo thành lỗi |
| `tools/get_sequence_index.py` | Chỉ mục mọi sequence (type, participants, steps, provides/requires state) để tìm `ref` |
| `tools/write_matrix.py` / `tools/write_sequence.py` | Ghi/cập nhật khối `MATRIX` / `SEQUENCE` theo ID, không cần đọc cả SAD |
| `tools/update_sad_toc.py` | TOC từ heading đánh số (≤3 cấp) |
| `tools/get_sad_main_components.py`, `tools/update_sad_permissions.py`, `tools/get_component_manifest_permissions.py` | Liệt kê MAIN component, chèn bảng `Required Permissions`, đọc `AndroidManifest.xml` (status `no_source` khi chưa có `src/` — bình thường ở giai đoạn thiết kế) |
| `tools/get_service_threads.py`, `tools/get_resource_hints.py` | Gợi ý luồng/tài nguyên từ mã Kotlin có sẵn (status `no_source` khi chưa có mã) cho 3.3/3.4 |
| `tools/sad_dynamic_tools.py` | Phần cơ học của `/sad-dynamic-review` (build/merge-llm/conclude/check-ids/extract-dt03) trên bảng ma trận + T-SEQ |
| `tools/get_dependency_graph.py` | Đồ thị phụ thuộc usecase từ SRS (thứ tự xử lý scenario) |

## 7. DIAGRAM_MODE

`text` (mặc định, bắt buộc) | `puml` (chỉ khi chủ dự án nói rõ "bật puml"). Ở `puml` các bước tạo/render `.puml` được mô tả trong các mục `[DORMANT: DIAGRAM_MODE=puml]` của skill tương ứng; bảng text vẫn là nguồn sự thật.
