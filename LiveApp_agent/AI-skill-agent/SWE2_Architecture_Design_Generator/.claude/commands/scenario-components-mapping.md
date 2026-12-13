# SWE.2 SAD — Scenario-Component Mapping (3.1 Scenario Realization Matrix)

Sinh **SAD section 3.1.x.x.1 (Scenario-Components mapping)** cho một function của app "Trợ lý Đạo diễn Livestream" (`LD`). Xử lý **từng scenario một**. Sau mỗi lần sinh, agent tự kiểm theo checklist và hiển thị kết quả trước khi người dùng (chủ dự án) duyệt.

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md` (bối cảnh, ràng buộc cứng C-1…C-4, BR-004, NFR-PERF-001, trạng thái phiên, bố cục workspace), `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `rules/sad-text-format.md` (hợp đồng định dạng của SAD).

**Quy tắc nền:**
- Chat với chủ dự án: **tiếng Việt**. Nội dung ghi vào SAD: **tiếng Anh** (mô tả hành động bằng ngôn ngữ tự nhiên; tên component/interface/ID nguyên văn).
- **Không có tài liệu đặc tả ngoài** (không SYS.2, operation-spec, screen transition, FW interface spec, `.aar`). KHÔNG dừng để xin chúng. Phần còn thiếu (interface, component, luồng, quyền sở hữu state) → **agent tự thiết kế** và ghi **ASSUMPTION `A-nnn`** vào QA Log (`.claude/commands/qa-log.md`). `T.B.D` chỉ cho **quyết định sản phẩm** của chủ dự án.
- Output chỉ là bảng Markdown/văn bản (TEXT-ONLY). Không sinh sơ đồ.

---

## Invocation

```
/scenario-components-mapping
```
hoặc chỉ định đường dẫn:
```
/scenario-components-mapping
- SRS: ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
- SAD: ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
```
SAD được sửa **tại chỗ** (in place); SAD phải đã có 2.2/2.3/2.4 (chạy `/component-generator` trước). `input/` và `output/` trong thư mục agent chỉ là vùng đệm khi chủ dự án chỉ định.

### Step 0 — Quét thư mục trước khi hỏi

Chạy song song 3 Glob:
- `../../docs/SWE.1/LD_SWE1_*_SRS.md` — ứng viên SRS
- `../../docs/SWE.2/LD_SWE2_SAD_*.md` — ứng viên SAD
- `../../docs/SWE.2/QA/*_QA_Log.md` — QA Log hiện có
(Fallback nếu không thấy: `input/**/*.md`, `output/**/*.md`.)

Hỏi **trong một AskUserQuestion** (nếu mỗi mục chỉ có 1 ứng viên rõ ràng thì chỉ xác nhận):

**Q1 — SRS file** — header `SRS file`; question `File SRS nào chứa các scenario (Given/When/Then)?`; options: ứng viên SRS (tối đa 2, đầu tiên = Recommended) + `Custom path`.

**Q2 — SAD file** — header `SAD file`; question `File SAD nào chứa mô hình component (2.2–2.4)? (sẽ được sửa tại chỗ)`; options: ứng viên SAD (tối đa 2, đầu tiên = Recommended) + `Custom path`.

> AskUserQuestion cần 2–4 lựa chọn; "Other" luôn tự thêm — KHÔNG tự thêm. **Không hỏi file Interface Spec** (không có): interface lấy từ `## 2.4` của SAD, API Android thật, hoặc do agent tự thiết kế.

---

## Rule Files

| Phase | File đọc trước khi bắt đầu |
|---|---|
| Phase 2 (Analysis Preview) | `rules/step1-decompose.md`, `rules/step2-classify.md`, `rules/step3-allocate.md`, `rules/step4-interface-mapping.md`, `rules/step-grouping.md`, `rules/android-api-constraint.md`, `rules/step-input-output-state.md`, `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md` |
| Phase 3 (Final Matrix) | `rules/step5-matrix.md` — các file khác đã đọc ở Phase 2, KHÔNG đọc lại |
| Scenario EXCEPTION (Phase 2) | thêm `rules/exception-pattern.md` nếu chưa đọc trong phiên |

Đọc SAD **một lần** ở đầu Phase 1: lấy mô hình component từ 2.2 (Component Descriptions), 2.3 (Component Relationships) và `## 2.4` (nạp thành `IF_REGISTRY`). Đọc `docs/SWE.2/_work/component_registry.md` nếu có.

**Ràng buộc Android API:** dự án nhắm `minSdk 28` (khuyến nghị thiết kế cho 31+). Mọi class/method/hằng Android được nhắc (đặc biệt ở component Platform như `SpeechRecognizer`, `AudioManager`, `Vibrator`, `MediaSession`, `BillingClient`) phải là **public API thật**; không chắc → `†` + `A-nnn`. Chi tiết: `rules/android-api-constraint.md`.

---

## Session State

| Biến | Mô tả |
|---|---|
| `SCENARIO_LIST` | Danh sách **thứ tự xử lý**: {id, feature, section, type, given, when, then}. Ban đầu theo thứ tự SRS; sắp lại bởi Dependency Analysis trước Phase 2. Phase 2 luôn xử lý `SCENARIO_LIST[CURRENT_IDX]`. |
| `SCENARIO_LIST_SRS_ORDER` | Danh sách theo thứ tự SRS (bất biến sau Phase 1). Dùng dựng khung 3.1 theo thứ tự SRS. |
| `USECASE_LIST` | Mọi usecase theo thứ tự SRS: {id, title, description} trích **nguyên văn** từ SRS. Dựng khung `### 3.1.N` (N bắt đầu từ **2**; 3.1.1 = Initialization). |
| `DEPENDENCY_GRAPH` | `{usecase_id → [usecase_id phải xử lý trước]}` từ `get_dependency_graph.py`. Dùng để (1) sắp hàng đợi, (2) Reference Matrix Lookup tier 2. `{}` nếu không phụ thuộc. |
| `CURRENT_IDX` | Vị trí hiện tại trong SCENARIO_LIST (từ 0) |
| `APPROVED` | Danh sách {scenario_id, matrix_markdown} đã duyệt |
| `SKIPPED` | Scenario ID đã bỏ qua |
| `PENDING_ANALYSIS` | Kết quả Step 1–3 của scenario hiện tại (set ở Phase 2, dùng ở Phase 3) |
| `TOTAL` | Tổng số scenario |
| `IF_REGISTRY` | Interface từ `## 2.4`: {no, package, spec, provider, consumer, purpose, origin}; `spec` = chữ ký đầy đủ `[suspend ]ClassName.methodName(param: Type, …): ReturnType`. Ô ma trận dùng dạng ngắn `ClassName.methodName`. `[]` nếu 2.4 chưa có. Cập nhật ở Phase 3 khi phát hiện/thiết kế interface mới. |
| `IF_REGISTRY_ORIGINAL_MD` | Markdown thô của mục `## 2.4` đọc từ SAD (hoặc chuỗi rỗng). Dùng làm `old_string` khi cập nhật 2.4. |
| `ARCH_REGISTRY` | Các đăng ký **Architectural** phát hiện ở Phase 2 (D14): `{component, callback_type, registered_with, interface, deregister_interface}`; khử trùng theo (component + registered_with + callback_type). Phạm vi: đăng ký thiết lập khi **khởi tạo function/engine** (vd GuardianEngine collect `AsrEngine.partials` khi arm; LiveViewModel collect `GuardianEngine.alerts` khi Started; BillingManager đặt `PurchasesUpdatedListener` khi khởi tạo `BillingClient`). Đăng ký chỉ xảy ra trong một scenario (Runtime) KHÔNG vào đây. `deregister_interface` suy từ `interface` bằng đổi `register/subscribe/collect` → `unregister/cancel`; không suy được → `—` (ghi "cancel by scope"). Dùng ở Phase 4 điền `3.1.1 Initialization`. |
| `SCENARIO_TITLES` | `{scenario_id → tiêu đề heading scenario trong SRS}` (trích ở Phase 1 Step 3). Dùng làm heading `#####` khi dựng khung. Fallback: dùng scenario_id. |
| `NEW_ASSUMPTIONS` | Danh sách `A-nnn` ghi trong phiên này (để in tóm tắt). |
| `AUTO_WRITE` | Mặc định false; true khi người dùng chọn "Auto-write all…". |

---

## Output Format Rules

Áp dụng cho **mọi checklist** ở mọi phase:
- KHÔNG bọc checklist trong code block; xuất Markdown thường.
- Icon: ✅ OK · ❌ NG (đã tự sửa; nếu không sửa được → báo người dùng) · ⚠️ Warning (cần người xem, không tự sửa).
- **Compact:** mục OK không liệt kê (chỉ đếm); NG liệt kê ID + mô tả + cách sửa; Warning liệt kê ID + chi tiết. Nếu 0 NG và 0 Warning → chỉ in dòng tổng.
- Mọi checklist kết thúc bằng: `**Result: X ✅ OK | Y ❌ NG | Z ⚠️ Warning**`

---

## PHASE 1 — Scope Discovery

### Khi nào chạy
Một lần, đầu phiên.

### Hướng dẫn
1. **Chạy công cụ đồ thị phụ thuộc** (thay cho đọc cả SRS):
   ```
   py -3 -I tools/get_dependency_graph.py --file [SRS_FILE_PATH] --output ../../docs/SWE.2/_work/dependency_graph.json
   ```
   (Công cụ tự nhận prefix ID — `LD_`. Trên macOS/Linux dùng `python3 -I`.) Phân tích JSON:
   - `usecases_srs_order` → `USECASE_LIST`, `SCENARIO_LIST_SRS_ORDER`
   - `processing_order` → `SCENARIO_LIST` ban đầu (sắp lại sau khi người dùng xác nhận phạm vi)
   - `dependency_graph` → `DEPENDENCY_GRAPH`; `total_scenarios` → `TOTAL`; `cycles_detected` → ghi chú nếu có
   File JSON được ghi sẵn để `sequence-generator` đọc lại, không cần chạy lại công cụ.

2. **Dựng session state từ output công cụ:** `USECASE_LIST` (tiêu đề/mô tả nguyên văn từ SRS), `SCENARIO_LIST_SRS_ORDER` (UC theo thứ tự SRS; trong UC: MAIN → ALTERNATE → EDGE → EXCEPTION; bất biến), `SCENARIO_LIST` (cùng ID nhưng UC theo thứ tự phụ thuộc), `DEPENDENCY_GRAPH`, `TOTAL`.
   > SC-2 (mỗi scenario có Given + When + Then) **hoãn sang Phase 2** — đọc đầy đủ khi xử lý từng scenario.

3. **Trích tiêu đề scenario từ SRS** (một lần). Heading scenario nằm ngay trước bảng có dòng `| ID | | <SCENARIO_ID> |` (hoặc trước `**Scenario ID:**`):
   ```bash
   py -3 -I -c "
   import re, json
   content = open('[SRS_FILE_PATH]', encoding='utf-8').read()
   result = {}
   for m in re.finditer(r'\*\*Scenario ID:\*\*\s*([^\s*<\n]+)', content):
       sid = m.group(1).strip()
       headings = re.findall(r'^#{1,6}\s+(.+?)$', content[:m.start()], re.MULTILINE)
       if headings: result[sid] = re.sub(r'^[\d.]+\s+', '', headings[-1].strip())
   if not result:
       current = None
       for line in content.split('\n'):
           if re.match(r'^#{4,6}\s', line):
               current = re.sub(r'^[\d.]+\s+', '', re.sub(r'^#{1,6}\s+', '', line).strip())
           m = re.search(r'\|\s*([A-Za-z][A-Za-z0-9_]+_SC_(?:MAIN|ALTERNATE|EDGE|EXCEPTION)_\d+)\s*\|', line)
           if m and current and m.group(1) not in result: result[m.group(1)] = current
   print(json.dumps(result, ensure_ascii=False, indent=2))
   "
   ```
   Kết quả → `SCENARIO_TITLES`. Báo: `✓ Scenario titles extracted: [N] titles`. Không trích được → dùng `scenario_id` làm heading.

4. **Nạp `## 2.4 Interface Definition`** từ SAD: có → parse thành `IF_REGISTRY`, lưu `IF_REGISTRY_ORIGINAL_MD`; không có → `IF_REGISTRY = []`, `IF_REGISTRY_ORIGINAL_MD = ""`.

5. **Nạp mô hình component** từ 2.2/2.3 (tên, Layer, MAIN/RELATED, trách nhiệm) để dùng ở Step 3 (owner) và ở State Domain Identification.

> (Bản gốc có thêm bước đọc transition diagram và screen-operation spec để suy ra trigger Soft/Hard key. **LiveApp không có các tài liệu đó** — trigger được phân loại từ SRS, xem D16.)

### Self-Check (chạy trước khi hiển thị)

| ID | Kiểm tra | Cách xác minh |
|----|----------|---------------|
| SC-1 | Mọi mục feature của SRS đã quét — `usecases_srs_order` phủ mọi `## 3.X` ngoại trừ 3.1 (định nghĩa điều kiện chung) | So sánh heading SRS `## 3.X` với output công cụ |
| SC-2 | *(Hoãn sang Phase 2)* Mỗi scenario có Given + When + Then | Phase 2 đánh ⚠ nếu thiếu |
| SC-3 | Loại scenario đúng theo hậu tố ID | SC_MAIN→MAIN, SC_ALTERNATE→ALTERNATE, SC_EDGE→EDGE, SC_EXCEPTION→EXCEPTION; kiểm vài ID |
| SC-4 | Tiêu đề/mô tả usecase khớp SRS nguyên văn | So 2–3 mục; cờ nếu bị cắt/diễn giải |
| SC-5 | Số scenario của `SCENARIO_LIST_SRS_ORDER` = `total_scenarios`; `SCENARIO_LIST` cùng ID (có thể khác thứ tự) | Đếm |
| SC-6 | SAD đã có 2.2/2.3 (và 2.4 hoặc được phép tạo mới) | Nếu thiếu 2.2/2.3 → dừng, báo chạy `/component-generator` |

### Output cho người dùng

Xuất dạng **plain text** (không code block):

```
Function: [tên function từ tiêu đề SRS]
Source:   [đường dẫn SRS]
SAD:      [đường dẫn SAD]  (sửa tại chỗ)
IF Spec:  không có — interface lấy từ 2.4 / API Android / agent tự thiết kế (ghi A-nnn)

Phát hiện [N] feature, [TOTAL] scenario trong [M] usecase:
```

**Bảng tóm tắt feature:**

| Section | Feature | UCs | Scenarios |
|---|---|---|---|
| [X.Y] | [Tên feature] | [m] | [n] |
| **Total** | | **[M]** | **[TOTAL]** |

**Bảng thứ tự xử lý theo phụ thuộc** (đầu ra chính của Phase 1 — người dùng duyệt kế hoạch trước Phase 2):

| # | Usecase ID | Title | Sec | SCs | Dependency |
|----|---|---|---|---|---|
| 1 | [UC_ID_1] | [title] | [sec] | [n] | — |
| N | [UC_ID_N] | [title] | [sec] | [n] | ⚑ MOVED — requires [PREREQ_UC_ID] |

Cột Dependency: `—` = không phụ thuộc UC khác; `⚑ MOVED — requires [PREREQ_UC_ID]` = đã đổi chỗ so với SRS do phụ thuộc. Thứ tự N khớp `processing_order[N-1]`.

Rồi in self-check (compact, plain text):

── Phase 1 Self-Check ──────────────────────────────────────────
[NG: ❌ [ID] [mô tả] — [chi tiết]] [Warning: ⚠️ [ID] [chi tiết]]
────────────────────────────────────────────────────────────────
**Result: X ✅ OK | Y ❌ NG | Z ⚠️ Warning**

### Xác nhận (Phase 1)

**KHÔNG dùng AskUserQuestion** — bảng thứ tự xử lý phải còn hiển thị đầy đủ. Kết thúc bằng lời nhắc plain text:

```
Trả lời để xác nhận phạm vi và bắt đầu Phase 2:

  ok                    — xử lý cả [TOTAL] scenario theo thứ tự trên
  skip all exception    — bỏ mọi scenario EXCEPTION (≈ [N]), rồi tiếp tục
  only <section>        — chỉ xử lý một mục (vd: only 3.2)
  skip <UC_ID>          — bỏ một usecase; lặp lại để bỏ thêm

Đang chờ phản hồi.
```

| Lệnh | Tác dụng |
|---|---|
| `ok` | Chấp nhận kế hoạch → Phase 2 với UC #1 |
| `skip all exception` | Loại mọi scenario EXCEPTION khỏi SCENARIO_LIST |
| `only <section>` | Lọc SCENARIO_LIST theo mục feature |
| `skip <UC_ID>` | Thêm UC vào SKIPPED, loại mọi scenario của nó |

### Dependency Analysis & Processing Plan

Chạy ngay sau khi phạm vi được xác nhận, **trước** Pre-populate. Mục tiêu: sắp lại hàng đợi sao cho scenario làm baseline tham chiếu được xử lý trước. Cấu trúc khung 3.1 luôn theo thứ tự usecase của SRS — chỉ **hàng đợi xử lý** đổi.

| Rule | Mô tả |
|---|---|
| DEP-1 | **Ưu tiên loại trong cùng usecase:** MAIN → ALTERNATE → EDGE → EXCEPTION. MAIN là baseline cho các loại còn lại. |
| DEP-2 | **Phụ thuộc state giữa usecase:** nếu `Given`/`Input Data` của UC_B tham chiếu state mà `Then`/`Output Data` của UC_A sinh ra → mọi MAIN của UC_A đứng trước UC_B (vd `Guardian cooldown = Active` ở UC_002 do UC_001 tạo). |
| DEP-3 | **Giữ nhóm:** giữ mọi scenario của cùng usecase liền nhau sau khi giải quyết phụ thuộc. |
| DEP-4 | **EXCEPTION sau cùng** trong nhóm usecase. |
| DEP-5 | **Không vòng:** gặp vòng → cắt tại usecase tổng quát nhất (ít điều kiện Given nhất) và ghi chú trong kế hoạch. |

Đường chính: dùng lại output Phase 1 (`SCENARIO_LIST` đã sắp, `DEPENDENCY_GRAPH` đã có). Công cụ chỉ so khớp state trên scenario MAIN (tránh vòng giả). Phiên được nối lại giữa chừng (biến mất) → chạy lại công cụ hoặc đọc `../../docs/SWE.2/_work/dependency_graph.json`.

Dự phòng khi công cụ lỗi (thủ công): (1) với mỗi UC lấy *required states* (Input Data của MAIN) và *produced states* (Output Data của MAIN); (2) cạnh UC_A → UC_B khi produced của A khớp required của B; (3) sắp topo, UC không phụ thuộc giữ thứ tự SRS; (4) trong UC: MAIN → ALTERNATE → EDGE → EXCEPTION.

Không hiển thị lại bảng ở đây và **không dùng AskUserQuestion** cho xác nhận kế hoạch — lời xác nhận ở Phase 1 là đủ. Chuyển thẳng sang Pre-populate.

---

### Pre-populate khung 3.1 (chạy ngay sau khi phạm vi được xác nhận)

1. SAD đã có sẵn (sửa tại chỗ). Nếu người dùng chỉ định đường dẫn output khác và file đó chưa tồn tại → sao chép SAD sang đó trước.
2. **Dựng toàn bộ khung Section 3.1** từ `SCENARIO_LIST_SRS_ORDER` + `USECASE_LIST` (luôn theo thứ tự SRS, **không** theo hàng đợi). Khung xác định chỗ đặt placeholder; thứ tự xử lý do `SCENARIO_LIST` điều khiển.

   **Function prefix:** từ tên file SRS `LD_SWE1_<Function>_SRS.md` lấy `<Function>` (vd `LiveGuardian`) — dùng cho Sequence ID của Initialization.

   **Sequence ID:** mỗi scenario một Sequence ID `[USECASE_ID]_SQ_nnn`; `nnn` đánh số tăng dần theo thứ tự SRS của scenario trong usecase (qua mọi loại), từ `001`. Initialization: `LD_<Function>_INIT_SQ_001`.

   **Bước A — Container + Initialization (luôn đầu tiên):**
   ```
   ## 3.1 Scenario Realization

   *[Architectural realization of all usecases of this function. For each usecase: a step-by-step mapping of component interactions for every scenario (Main, Alternate, Edge, Exception) as a Scenario-Components matrix, followed by the T-SEQ sequence table of the same flow. Format: rules/sad-text-format.md.]*

   ### 3.1.1 Initialization

   *[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

   #### 3.1.1.1 Scenario-Components mapping

   <!-- MATRIX: INIT -->
   *To be completed.*

   #### 3.1.1.2 Sequence (T-SEQ)

   <!-- SEQUENCE: LD_[Function]_INIT_SQ_001 -->
   *To be completed.*
   ```

   **Bước B — Usecase (N từ 2):** mỗi usecase thành `### 3.1.N [Usecase title nguyên văn từ SRS]`, ngăn bằng `---`. Cấu trúc:
   - Dòng mô tả usecase (nguyên văn): `*[Architectural realization of a specific usecase and its scenarios.]*`
   - Header block (nguyên văn từ `USECASE_LIST`):
     ```
     **Usecase ID:** [USECASE_ID]<br>
     **Description:** [mô tả usecase nguyên văn từ SRS]
     ```
   - Bốn mục loại cố định (T = 1 Main, 2 Alternate, 3 Edge, 4 Exception; luôn đủ cả bốn): `#### 3.1.N.T [Type] Scenario` + mô tả loại (bảng dưới).
     - Loại 0 scenario: `*None defined.*`
     - Loại ≥1 scenario (S = 1, 2, … theo thứ tự SRS trong loại; S reset về 1 cho loại mới):
       ```
       ##### 3.1.N.T.S {SCENARIO_TITLES[SCENARIO_ID]}

       ###### 3.1.N.T.S.1 Scenario-Components mapping

       <!-- MATRIX: {SCENARIO_ID} -->
       *To be completed.*

       ###### 3.1.N.T.S.2 Sequence (T-SEQ)

       <!-- SEQUENCE: {SEQUENCE_ID} -->
       *To be completed.*
       ```
3. **Thay khối Section 3.1 hiện có** trong SAD (Edit). Nếu SAD đã có phần 3.1 đã điền (chạy lại) → KHÔNG ghi đè; chỉ bổ sung placeholder cho scenario chưa có.
4. Báo: `✓ SAD ready: [path] — [TOTAL] placeholders created`.

**Mô tả loại (chèn nguyên văn dưới mỗi heading `#### 3.1.N.T`):**

| Loại | Placeholder mô tả |
|---|---|
| Main Scenario | `*[Normal execution flow under expected conditions.]*` |
| Alternate Scenario | `*[Valid alternative flows that adapt to different input conditions or user actions while still achieving the intended outcome.]*` |
| Edge Scenario | `*[Boundary or less common conditions that are not part of the normal flow.]*` |
| Exception Scenario | `*[Error conditions or failure cases: how the system detects, handles and recovers from them.]*` |

---

## PHASE 2 — Per-Scenario Analysis Preview

### Khi nào chạy
Với mỗi scenario: `SCENARIO_LIST[CURRENT_IDX]`.

### Hướng dẫn
1. Đọc các rule file của Phase 2 (bảng Rule Files). Nếu scenario là EXCEPTION và `rules/exception-pattern.md` chưa đọc → đọc thêm.
2. Đọc nguyên văn scenario (Given/When/Then/Input Data/Output Data/Dependency) từ SRS.
3. **Reference Matrix Lookup** (trước khi sinh Step Analysis):
   a. Chọn scenario tham chiếu trong `APPROVED` theo thứ tự ưu tiên: (1) cùng Usecase ID — cao nhất; (2) **UC tiền nhiệm qua `DEPENDENCY_GRAPH`** — MAIN đã duyệt gần nhất của UC tiền nhiệm (cho thấy chính xác state mà UC này phụ thuộc đã được thiết lập thế nào); (3) cùng loại trong cùng feature. Nhiều ứng viên cùng bậc → chọn duyệt gần nhất. `APPROVED` rỗng → bỏ qua, phân tích mới hoàn toàn.
   b. Guard: chỉ dùng nếu ID tham chiếu nằm trong `APPROVED` (không SKIPPED, không còn placeholder).
   c. Chưa có `DEPENDENCY_GRAPH` trong bộ nhớ khi cần tier 2 → đọc `../../docs/SWE.2/_work/dependency_graph.json`.
   d. Đọc ma trận tham chiếu từ SAD (khối sau `<!-- MATRIX: {REF_SCENARIO_ID} -->` hoặc mục tương ứng).
   e. Đánh giá từng dòng của ma trận tham chiếu so với scenario hiện tại:

      | Loại dòng tham chiếu | Hợp lệ nếu… | Hành động |
      |---|---|---|
      | `Input State` | Cùng state + cùng giá trị trong `Input Data` hiện tại | Giữ |
      | `Step N` / `↳` | Cùng điều kiện kích hoạt và owner + interface vẫn đúng với luồng hiện tại | Giữ |
      | `→ Output State` | Cùng thay đổi state trong `Output Data` hiện tại | Giữ |
      | Bất kỳ | Điều kiện/state/trách nhiệm khác | KHÔNG giữ — phân tích lại |

   f. Dựng Step Analysis từ dòng giữ lại (baseline) + chỉnh sửa + dòng mới.
4. Áp ánh xạ trường SWE.1:
   - `When` → bước Trigger (luôn Step 1)
   - `Given` → chỉ sinh bước Validation cho điều kiện kiểm tra lúc chạy (KHÔNG cho giả định kiến trúc)
   - `Then` → cập nhật UI + cập nhật State + Notification, theo **chính sách UI-first**:
     - **Type 1 — Cập nhật UI tức thì** (thêm SAU Step 1, TRƯỚC mọi Send tới tầng dưới): khi `Then`/`Output Data` có thay đổi UI mà UI tự xác định được từ thao tác người dùng, không cần chờ dữ liệu từ tầng dưới:
       - Trạng thái toggle/nút: biểu tượng Play↔Pause của teleprompter, bật/tắt panic overlay
       - Trạng thái chọn: item được chọn, tab đang hoạt động, chip lọc
       - Giá trị người dùng muốn: vị trí thanh trượt tốc độ cuộn khi kéo
       - Trạng thái chuyển tiếp: spinner "Đang tạo kịch bản…", nút bị vô hiệu tạm thời (chống bấm đôi)
     - **Type 2 — Cập nhật UI xác nhận** (thêm SAU khi nhận phản hồi/notify): khi UI cần dữ liệu hoặc giá trị đã xác nhận từ tầng dưới: nội dung kịch bản AI trả về, số quota còn lại, danh sách từ cấm sau sync, trạng thái entitlement sau `verify-purchase`.
     - **Quy tắc hoàn tác (revert):** nếu tầng dưới trả lỗi HOẶC giá trị thực ≠ giá trị người dùng mong muốn ở Type 1 → thêm bước revert/điều chỉnh UI sau phản hồi.
   - `Input Data` / `Output Data` → tham chiếu trong mô tả bước và dòng state.
5. **Phân loại Trigger (`input_trigger_type`)** — thay cho Soft/Hard key của bản gốc; xác định từ SRS `When` (và danh sách màn hình S01–S14 của SRS §5 nếu cần), KHÔNG có spec ngoài:

   | Trigger | Khi nào | Owner của Step 1 |
   |---|---|---|
   | `Touch` | Người dùng chạm/kéo/giữ trên màn hình (bấm "Bắt đầu Live", kéo thanh tốc độ) | Component UI (Composable Screen) |
   | `MediaKey` | Nút media của tai nghe/remote (qua `MediaSession` callback) | Component Platform `MediaSession` (RELATED) → LiveEngine |
   | `Voice` | Người bán nói; ASR phát partial/final (guardian, teleprompter theo giọng) | Component Platform `SpeechRecognizer` / `AsrEngine` |
   | `System` | Sự kiện hệ thống/đồng hồ/vòng đời: mất audio focus, cuộc gọi đến, hết giờ timeline, mạng đổi, nhiệt/pin | Component Platform hoặc Domain sở hữu bộ đếm |
   | `Mixed` | Cùng thao tác kích hoạt được bằng ≥2 loại trên (vd tạm dừng bằng chạm HOẶC phím media) | Giữ Step 1 duy nhất, ghi cả hai nguồn; sequence-generator mô hình hóa bằng `alt` |

   Ghi kết quả vào **Description của Step 1**: `Trigger: Touch` / `MediaKey` / `Voice` / `System` / `Mixed (touch: <name> / media key: <name>)`. Không xác định chắc → chọn phương án hợp lý nhất, ghi `A-nnn` (không dừng hỏi).
6. Thực hiện Step 1–4 + Step Grouping:
   - **Step 1**: phân rã thành bước nguyên tử (mỗi bước một hành động) theo `rules/step1-decompose.md`.
   - **Step 2**: phân loại trách nhiệm (UI/Application/Service/Platform/Backend/External System).
   - **Step 3**: giao đúng một component owner mỗi bước (theo sở hữu hành vi/state).
   - **Step 4**: ánh xạ interface theo thứ tự ưu tiên: (1) `IF_REGISTRY` (interface đã xác nhận ở scenario trước) → (2) API Android/thư viện thật → (3) **agent tự thiết kế** theo `rules/step4-interface-mapping.md` + `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md` §4 và ghi `A-nnn` (Origin `DESIGNED`/`EF-CONTRACT`) → (4) `T.B.D Q-if-nn` CHỈ cho quyết định sản phẩm.
   - **Rule 8 — get vs event:** dữ liệu động (state phiên, partial ASR, alert, tiến độ sync, trạng thái entitlement) PHẢI đi qua `Flow/StateFlow/SharedFlow` — KHÔNG qua `get<Noun>`/polling. Nếu một bước đọc dữ liệu động bằng `get…` → cờ ⚠ Rule 8 và đề xuất thay bằng subscribe Flow (nguồn phát giá trị hiện tại ngay khi subscribe — `StateFlow`). Ngoại lệ: dữ liệu tĩnh (cấu hình, snapshot từ điển lúc arm, `app_config`) có thể dùng `get/snapshot`.
   - **Step Grouping**: áp G1–G6 để ra số hàng và dòng `↳`. Đặt dòng `→ Output State` ngay sau hàng kích hoạt (không để cuối bảng).
7. Chạy Phase 2 Self-Check (D1–D16, R1–R4, C1–C5, I1–I5, A1, K1, REF1–2).
8. Có check FAIL: tự sửa → chạy lại → hiển thị bản đã sửa kèm kết quả.
9. Hiển thị Step Analysis cho người dùng.

### Phase 2 Self-Check

Chạy mọi mục; đánh ✓/✗; sửa tự động nếu được, không thì cờ.

| ID | Kiểm tra | Nếu fail |
|----|----------|----------|
| D1 | Mỗi STEP đúng một hành động (không "A và B") | Tự sửa: tách bước |
| D2 | Không bước nào trộn cập nhật UI với xử lý nghiệp vụ | Tự sửa: tách |
| D3 | Không bước nào trộn validation với thực thi | Tự sửa: tách |
| D4 | `Then` có đổi state → có bước cập nhật state | Tự sửa: thêm bước |
| D5 | `Then` có thông báo/sự kiện → có bước notification | Tự sửa: thêm bước |
| D6 | `Then` có đổi UI (icon/hiển thị) → có bước cập nhật UI | Tự sửa: thêm bước |
| D7 | Không có bước validation cho giả định kiến trúc/chế độ trong Given | Tự sửa: xóa bước |
| D8 | Mọi ranh giới cross-component có bước Send (caller) VÀ Receive (callee) — mọi tầng. Xem `rules/step1-decompose.md` | Tự sửa: chèn Send/Receive thiếu |
| D9 | Mọi lời gọi đồng bộ cross-component có giá trị trả về có: Send (caller) → Response (callee) → Receive-Response (caller). Không áp dụng cho fire-and-forget (emit SharedFlow, `launch` không chờ) | Tự sửa: chèn Response + Receive-Response |
| D10 | Mỗi bước "Update [State]" đứng sau trigger tường minh (nhận response / nhận notification / tính cục bộ) — KHÔNG chỉ sau "Send/Forward command" ở component khác. **Ngoại lệ:** bước cập nhật UI Type 1 ngay sau Step 1 hợp lệ — thao tác người dùng là trigger đủ | Tự sửa: thêm chuỗi notification (không tự sửa Type 1 ngay sau Step 1) |
| D15 | **UI-first — MAIN/ALTERNATE/EDGE:** scenario do người dùng kích hoạt (Step 1 = chạm/kéo/bấm), nếu `Then`/`Output Data` có thay đổi UI **Type 1** → phải có bước Type 1 sau Step 1 VÀ trước Send đầu tiên tới tầng dưới. Nếu tầng dưới trả lỗi hoặc giá trị thực ≠ giá trị mong muốn → phải có bước revert/điều chỉnh sau phản hồi. **UI-first — EXCEPTION:** xem MAIN đã duyệt của cùng UC: nếu MAIN có Type 1 → EXCEPTION phải (1) có cùng bước Type 1 sau Step 1 và trước Send đầu; (2) có bước Revert sau khi nhận từ chối. MAIN không có Type 1 → bỏ qua cả hai. | Tự sửa: chèn Type 1 sau Step 1; chèn revert nếu cần |
| D11 | Lệnh tới hệ thống ngoài/Platform làm đổi state bất đồng bộ → mô hình chuỗi thông báo: External gửi notification → Platform nhận → Platform chuyển → Service nhận (trigger) → Service cập nhật state | Tự sửa: thêm chuỗi notification |
| D12 | `Input Data` có ≥1 sub-field khác `Any` → thêm **dòng Input State** đầu bảng, mỗi giá trị một dòng. (a) xác định owner thật từ SAD 2.2 (xem `rules/step-input-output-state.md` Owner vs User); (b) owner CÓ trong cột ma trận → gán vào cột đó (Component State, nhãn `Input State`); (c) KHÔNG có (hoặc state hệ thống không có owner đơn) → **System State** (blockquote `> **Input System State:** …` phía trên ma trận). Tách state ghép thành dòng riêng. | Tự sửa: thêm dòng thiếu; phân loại System/Component State |
| D13 | `Output Data` có ≥1 sub-field khác `Unchanged` → thêm **`→ Output State`** ngay sau hàng kích hoạt từng thay đổi (không để cuối). Phân loại Component/System State như D12. State hệ thống không có cột owner → bỏ khỏi Step Analysis | Tự sửa: thêm dòng Output State inline; chuyển dòng Output State đang ở cuối |
| D14 | Với mỗi bước "Receive [Notification/Callback/Flow emission]": phân loại đăng ký **Architectural** (SAD 2.2 mô tả lắng nghe liên tục/đăng ký lúc khởi tạo → KHÔNG thêm bước; ghi `Registration: architectural`; thêm vào `ARCH_REGISTRY` nếu chưa có) hoặc **Runtime** (đăng ký lần đầu trong luồng scenario → thêm bước "Register [Callback] with [Component]" trước bước Receive, kèm interface). Xem `rules/step1-decompose.md` Callback Registration Pattern | Tự sửa: ghi chú Architectural + entry ARCH_REGISTRY; hoặc thêm bước Runtime register |
| D16 | **Phân loại trigger:** nếu Step 1 là hành động từ người dùng/Platform, Description của Step 1 phải có `Trigger: Touch|MediaKey|Voice|System|Mixed`. Xác định từ ý nghĩa SRS `When` theo bảng ở Phase 2 bước 5. **Touch:** Step 1 owner = Screen (UI); **MediaKey:** owner = `MediaSession` (Platform, RELATED) rồi LiveEngine; **Voice:** owner = `SpeechRecognizer`/`AsrEngine`; **System:** owner = Platform/Domain phát sự kiện; **Mixed:** Step 1 duy nhất, ghi cả hai nguồn. | Tự sửa: suy lại trigger từ `When`; thêm vào Description Step 1; phân lại owner nếu sai |
| R1 | Mỗi bước đúng một loại trách nhiệm | Tự sửa: phân loại lại |
| R2 | Không có trách nhiệm bị cấm (Event Bus/Persistence/Repository/Storage/Cache/Flow/Coroutine…) | Tự sửa: phân lại thành Service hoặc Platform |
| R3 | "Receive [X] from [Component]" tại entry của component Service → Service (KHÔNG Application) | Tự sửa |
| R4 | Responsibility khớp Layer của owner (UI→UI; Presentation→Application/UI; Domain/Core→Service; Data→Service/Platform adapter; Platform→Platform; Backend→Backend; External→External System). Component ĐÍCH của lời gọi KHÔNG quyết định Responsibility — OWNER quyết định | Tự sửa |
| C1 | Mỗi bước đúng một component owner | Tự sửa: giao lại |
| C2 | Mọi owner tồn tại trong mô hình component (SAD 2.2/2.3) | Nếu thiếu: thêm vào registry/2.2 (RELATED nếu Platform/External) + `A-nnn`; báo người dùng |
| C3 | Owner chọn theo sở hữu hành vi/state (không theo giống tên) | Cờ ⚠ — cần người xem |
| C4 | Component UI KHÔNG sở hữu bước Service/Platform/validation | Tự sửa: giao cho component Service |
| C5 | Responsibility mỗi bước khớp Layer của owner (đối chiếu Step 2 vs Step 3) | Tự sửa |
| I1 | Mọi hàng/dòng cross-component có Interface (`ClassName.methodName`) — trừ biên External System (R10) và bước nội bộ (Not needed). Interface chưa có ở đâu → **thiết kế** (`A-nnn`); `T.B.D Q-if-nn` chỉ cho quyết định sản phẩm | Tự sửa: thiết kế interface; thêm vào IF_REGISTRY |
| I2 | Hàng publish event có Event interface (Flow/callback) kể cả khi Caller = Owner | Tự sửa: thêm Event interface |
| I3 | Hàng nội bộ (không notification, không cross-component) có `Interface: Not needed` | Tự sửa |
| I4 | Mọi Interface theo `ClassName.methodName` — không `IF-[SRC]-[TGT]-NN`, không tiền tố lạ | Tự sửa: đổi định dạng |
| I5 | **Rule 8 — get vs event:** không bước nào đọc dữ liệu động bằng `get<Noun>`/polling. Chỉ dữ liệu tĩnh mới dùng `get/snapshot` | Cờ ⚠ — đề xuất subscribe Flow |
| A1 | Mỗi interface/component do agent thiết kế mới đã có dòng `A-nnn` trong QA Log (hoặc sẽ ghi ở Phase 3) | Tự sửa: thêm `A-nnn` |
| K1 | Tuân thủ ràng buộc cứng: đường Live không gọi mạng; không khóa AI trong APK (C-1); transcript/audio không ra ngoài tiến trình (BR-004); không đọc app TikTok/Shopee/Facebook (C-4); FGS micro chỉ start khi foreground (C-3) | Cờ ⚠ — báo người dùng (`Q-spec`) |
| REF1 | Nếu dùng ma trận tham chiếu: mọi dòng giữ lại đã được xác minh với Given/When/Then/Input/Output hiện tại, không sao chép mù | Cờ ⚠ nếu giữ không xác minh |
| REF2 | Nếu tham chiếu từ **UC tiền nhiệm** (tier 2): chỉ giữ dòng có owner + interface cùng thuộc ma trận tiền nhiệm VÀ mô hình component của scenario hiện tại | Tự sửa: bỏ dòng ngoài phạm vi; ghi chú |

*(TD1/SO1 của bản gốc — bổ sung từ transition diagram/screen-operation spec — không còn áp dụng; xem `ADAPTATION_REPORT.md`.)*

### Output cho người dùng

```
Progress: [████░░░░░░] Scenario [CURRENT_IDX+1]/[TOTAL] | Approved: [len(APPROVED)] | Skipped: [len(SKIPPED)]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Scenario: [SCENARIO_ID]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Feature: [Tên feature]   Type: [MAIN/ALTERNATE/EDGE/EXCEPTION]   Trigger: [Touch|MediaKey|Voice|System|Mixed]

Given:  [text]
When:   [text]
Then:   [text]
[Input Data: ... (nếu có)]
[Output Data: ... (nếu có)]

Step Analysis:

**System State:** [state hệ thống từ `Input Data` không có cột owner đơn; nếu mọi state đều thuộc component → "None (all input states are component-owned)."]

| Step | Description | Responsibility | Component Owner | Interface |
|------|-------------|----------------|-----------------|-----------|
| Input State | [state: value] — state thuộc component | State | [component sở hữu] | — |
| Step 1 | [hành động kích hoạt — nhận từ người dùng/Platform] | UI | [ComponentName] | Not needed |
| Step 2 | [phía caller: gửi yêu cầu cross-component] | [responsibility] | [ComponentName] | [ClassName.methodName] |
| ↳ | [phía nhận: nhận yêu cầu] | [responsibility] | [ComponentName] | [ClassName.methodName] |
| ↳ | [phản hồi đồng bộ về caller] | [responsibility] | [ComponentName] | [ClassName.methodName] |
| → Output State | [state: giá trị mới] | State | [component sở hữu] | — |
| Step 3 | [chuỗi A→B→C: caller] | [responsibility] | [ComponentName] | [ClassName.methodName] |
| ↳ | [node relay B: Incoming + forward] | [responsibility] | [ComponentName] | Incoming: [X] |
| ↳ | [hoàn tất: cập nhật nội bộ + publish + subscriber] | [responsibility] | [ComponentName] | [ClassName.methodName] |

**Chú giải cột Step:** `Input State` (mỗi state thuộc component khác `Any`, trước Step 1; state hệ thống → mục System State phía trên, KHÔNG thành dòng) · `Step 1, 2, 3…` (một hành động logic hoặc ranh giới cross-component, G1–G5) · `↳` (dòng con cùng step: D9 response, G3 nội bộ gộp, G5 relay, G6 completion) · `→ Output State` (ngay sau bước kích hoạt thay đổi; state hệ thống → bỏ).

**Ghi chú:** thứ tự bước = thứ tự thực thi (đồ thị phụ thuộc component), KHÔNG theo số STEP. Tách state ghép (vd "ASR và Guardian state") thành dòng riêng.

> **Chỉ một bảng.** Step Grouping (G1–G6) mã hóa trực tiếp trong số Step và dòng `↳`. KHÔNG hiển thị thêm bảng "Step Grouping Preview".

Step Analysis được duyệt? (Duyệt = Phase 3 chạy nội bộ: sinh ma trận + ghi vào file)
```

Sau đó in checklist (plain text, compact):

── Phase 2 Self-Check ────────────────────────────────────────
[NG: ❌ [ID] [mô tả] — [đã sửa/ lý do không sửa được]] [Warning: ⚠️ [ID] [chi tiết]]
──────────────────────────────────────────────────────────────
**Result: X ✅ OK | Y ❌ NG | Z ⚠️ Warning**

Khi có tự sửa, hiển thị phía trên checklist:
```
⚠ Auto-fixed [N] issue(s):
  • [D4] Added STEP-08 "Update Guardian Cooldown" — "cooldown → Active" in Then had no state update step
  • [C4] Changed STEP-06 Owner: LiveScreen → GuardianEngine
         (the 10-second duplicate window is business logic owned by the Domain engine)
```

Nếu có interface/component do agent thiết kế mới trong scenario này → liệt kê ngắn dưới checklist:
```
🅰 New assumptions (agent-designed): A-011 `GuardianEngine.alerts` … ; A-012 `AlertSink.dispatch` …
```
(ghi vào QA Log ngay theo `qa-log.md`; thêm vào `NEW_ASSUMPTIONS`).

### Xác nhận (Phase 2)

Sau khi hiển thị Phase 2, dùng **AskUserQuestion**:

**Q1 — Quyết định Step Analysis** — header `Analysis`; question `Step Analysis cho [SCENARIO_ID] — duyệt chưa?`; multiSelect false; options:
- `Approve — write to file` (Recommended) — lưu PENDING_ANALYSIS; Phase 3 chạy nội bộ: sinh ma trận + ghi vào file
- `Auto-write all: approve + skip confirmation for all remaining` — như trên, và bỏ hỏi "Next" cho mọi scenario còn lại (`AUTO_WRITE = true`)
- `Skip this scenario` — thêm vào SKIPPED, sang scenario kế
- *Other → gõ chỉnh sửa* — áp chỉnh sửa, chạy lại Step 1–4 + Grouping, hiển thị lại Phase 2

**`AUTO_WRITE`** (mặc định false): `true` khi chọn "Auto-write all…"; khi true, sau mỗi lần ghi bỏ hỏi "Continue to next scenario?" và chuyển ngay.

| Lệnh | Tác dụng |
|---|---|
| `ok` | Lưu PENDING_ANALYSIS, sang Phase 3 (ghi file) |
| `<chỉnh sửa>` | Áp chỉnh sửa, chạy lại Step 1–4 + Grouping + checklist, hiển thị lại Phase 2 |
| `skip` | Thêm SKIPPED, tăng CURRENT_IDX, bắt đầu Phase 2 cho scenario kế (hoặc Phase 4 nếu hết) |

**Ví dụ chỉnh sửa người dùng có thể đưa ra:**
- `"Step 3 owner nên là GuardianEngine thay vì LiveViewModel"`
- `"Thêm bước kiểm tra quyền RECORD_AUDIO trước khi yêu cầu audio focus"`
- `"Given: phiên đang LIVE là giả định kiến trúc — bỏ bước validate"`
- `"Hàng 4 và 5 nên tách — cập nhật state và thông báo là hai ranh giới khác nhau"`
- `"Đổi A-012 thành SharedFlow có replay=1"`

---

## PHASE 3 — Per-Scenario Final Matrix

### Khi nào chạy
Ngay sau khi Phase 2 được duyệt cho `SCENARIO_LIST[CURRENT_IDX]`.

### Hướng dẫn
1. Đọc `rules/step5-matrix.md` (định dạng ô). Các rule khác đã đọc ở Phase 2 — KHÔNG đọc lại.
2. Dùng `PENDING_ANALYSIS` (bảng Step 1–4 + Grouping đã xác nhận).
3. Dịch Step Analysis thành Scenario Realization Matrix:
   - Hàng N → hàng N của ma trận (cùng hành động, trải ra cột component)
   - `↳` → dòng con `↳` ở cùng vị trí
   - `→ Output State` → dòng `| → Output State | … |` ở cùng vị trí
   - `Input State` → dòng `| Input State | … |` đầu bảng (chỉ state thuộc component)
   - State hệ thống → blockquote `> **Input System State:** …` phía trên bảng
   - Cột Interface của Step Analysis → inline trong ô component: `*Interface: ClassName.methodName*`
   - Áp định dạng ô theo `rules/step5-matrix.md`: danh sách đánh số khi ≥2 hành động trong một ô, ngôn ngữ tự nhiên, `—` cho ô không tham gia; thứ tự cột UI → Presentation → Domain → Data → Platform → Backend → External
4. Chạy Phase 3 Self-Check nội bộ (không hiển thị ma trận để duyệt lại).
5. Check tự sửa được fail → sửa, chạy lại. Không sửa được → hiển thị đúng mục lỗi và hỏi người dùng trước khi ghi.
6. **Xác nhận quyết định chờ chủ dự án** (chỉ khi có `T.B.D Q-if-nn` mới trong scenario này) — AskUserQuestion: header `T.B.D Interfaces`; question `[N] interface chờ quyết định sản phẩm — giữ T.B.D hay trả lời bây giờ?`; options `Keep all as T.B.D — write to file` (Recommended) | `Tôi sẽ trả lời ngay` (gõ ở Other). Trả lời → cập nhật IF_REGISTRY + ô ma trận + QA Log (`✅ Answered`). Không có T.B.D → bỏ bước này (interface do agent thiết kế KHÔNG cần xác nhận riêng, chỉ ghi `A-nnn`).
7. Ghi file. In một dòng: `── Phase 3 Self-Check: X ✅ OK | Y ❌ NG | Z ⚠️ Warning ──`

### Phase 3 Self-Check (nội bộ — chỉ hiện khi có lỗi)

| ID | Kiểm tra | Nếu fail |
|----|----------|----------|
| I1 | Mọi lời gọi cross-component có Interface (trừ biên External — R10) | Tự sửa: thiết kế + `A-nnn`; thêm vào IF_REGISTRY |
| I2 | Ô publish event có Event interface | Tự sửa |
| I3 | Ô nội bộ có `Interface: Not needed` | Tự sửa |
| I4 | Mọi Interface theo `ClassName.methodName` | Tự sửa: đổi định dạng |
| I5 | `UNRESOLVED` dùng đúng (không thay `T.B.D`/không thay việc thiết kế) | Tự sửa |
| I6 | Không ô nào ánh xạ nhiều hơn một interface | Cờ ⚠ — bước cần tách |
| I7 | Interface đã có trong IF_REGISTRY (`## 2.4`) được dùng lại — không suy lại/không đánh T.B.D | Tự sửa: thay bằng entry sẵn có |
| I8 | Interface mới phát hiện/thiết kế trong scenario đã thêm vào IF_REGISTRY VÀ được ghi vào `## 2.4` ngay sau khi ghi ma trận — không hoãn sang Phase 4 | ❌ Fail — cập nhật 2.4 ngay trước khi sang scenario kế |
| I9 | Interface chưa quyết (T.B.D Q-if-nn): đánh dấu trong ô VÀ có entry trong IF_REGISTRY + QA Log | Tự sửa: thêm entry |
| I10 | Ô External System: Interface = **Not needed** (KHÔNG T.B.D) — R10. Ô relay: Project→relay→Ext chỉ Incoming IF; Ext→relay→Project chỉ Outgoing IF | Tự sửa |
| G1 | Step 1 = hàng trigger riêng | Tự sửa: tái cấu trúc |
| G2 | Mọi lời gọi cross-component có ranh giới hàng (hiện cả hai phía) | Tự sửa |
| G3 | Bước nội bộ (cùng owner, cùng thao tác logic) gộp thành dòng con `↳` | Tự sửa: gộp |
| G4 | Bước tương tác External System đứng riêng — không gộp với bước kề | Tự sửa: tách |
| G5 | Chuỗi A→B→C gộp một hàng với `↳` cho từng chặng | Tự sửa: gộp lại |
| G6 | Nhóm completion (cập nhật nội bộ + publish + subscriber) gộp một hàng với `↳` | Tự sửa |
| G7 | Thứ tự hàng = thứ tự thực thi (không theo số STEP) | Tự sửa: sắp lại |
| M1 | Chỉ component tham gia là cột | Tự sửa: bỏ cột rỗng |
| M2 | Interface inline trong ô (không cột riêng) | Tự sửa |
| M3 | Event interface xuất hiện ở CẢ ô publisher và ô subscriber | Tự sửa: thêm vào subscriber |
| M4 | Header scenario có `Sequence ID` dạng `[USECASE_ID]_SQ_nnn` khớp placeholder `<!-- SEQUENCE: … -->` | Tự sửa |
| M5 | Ô không tham gia dùng `—` (không để trống) | Tự sửa |
| M9 | Ô ≥2 hành động dùng danh sách đánh số (`1. …<br>2. …`) | Tự sửa |
| M10 | Mô tả hành động dùng ngôn ngữ tự nhiên (không camelCase method, không tên class Android) | Tự sửa: diễn đạt lại |
| M11 | Header scenario: Scenario ID, Sequence ID, Description mỗi dòng một dòng với `<br>`; Description có `Trigger: …` | Tự sửa |
| M13 | Thứ tự cột: UI → Presentation → Domain → Data → Platform → Backend → External System | Tự sửa: sắp lại |
| S1 | Dòng Input State: state thuộc component nằm trong cột của nó (dòng đầu ma trận) | Tự sửa |
| S2 | Blockquote Input System State đặt PHÍA TRÊN bảng | Tự sửa |
| S3 | `→ Output State` ngay sau hàng kích hoạt; không có dòng Output State cuối bảng | Tự sửa: chuyển vị trí |
| S4 | Sub-field `Any`/`Unchanged` bị bỏ khỏi dòng state | Tự sửa |
| S5 | Dòng state không mang Interface | Tự sửa |
| S6 | Fallback đúng: Branch A khi có đối tác interface trực tiếp trong ma trận; Branch B (blockquote) khi không cột nào sở hữu state | Tự sửa |
| S7 | Dòng state chỉ dùng cột đã có (không tạo cột mới) | Tự sửa |
| S8 | State gán cho OWNER THẬT (động từ sở hữu trong SAD 2.2), không gán cho User/monitor (vd session state → LiveEngine, không phải ViewModel) | Tự sửa |

### Write to File — Procedure

Chạy tự động sau khi Phase 3 self-check đạt (kích hoạt bởi "Approve — write to file" hoặc `AUTO_WRITE`):

1. Thêm `{SCENARIO_ID, matrix_markdown}` vào `APPROVED`.

#### Case A — Ghi lần đầu (placeholder còn nguyên)

Placeholder `<!-- MATRIX: {SCENARIO_ID} -->` đã tạo ở Phase 1. Heading `#####` đã chứa tiêu đề đúng — không cần cập nhật heading.

2. Dùng **Edit trực tiếp** — không cần Read:
   ```
   old_string: "<!-- MATRIX: {SCENARIO_ID} -->\n*To be completed.*"
   new_string: [nội dung ma trận đầy đủ]
   ```
   **Cấu trúc new_string:**
   - Header block scenario: `**Scenario ID:** …<br>` / `**Sequence ID:** [USECASE_ID]_SQ_nnn<br>` / `**Description:** …. Trigger: …`
   - Dòng trống
   - Bảng ma trận: `| Step | [Component 1] | … | [Component N] |` (KHÔNG có cột Scenario/Sequence)
   - Dòng bảng: Input State (đầu), các hàng step đánh số, `→ Output State` inline ngay sau hàng kích hoạt (không để cuối)

   > Header block usecase (`**Usecase ID:**` / `**Description:**`) đã có trong khung từ Phase 1 — KHÔNG ghi lại.
3. Báo: `✓ Written: {sad_path}`

#### Case B — Sửa (placeholder đã được thay — scenario đã tồn tại trong file)

2. Ghi ma trận đã sửa ra file tạm trong thư mục scratchpad.
3. Gọi script ghi qua Bash:
   ```
   py -3 -I tools/write_matrix.py --id {SCENARIO_ID} --file {SAD_PATH} --content-file {SCRATCHPAD}/matrix_tmp.md
   ```
   Script tìm scenario theo ID và thay thế — Claude không cần Read. (Dùng `--dry-run` để xem trước; `--after <ID>` để chèn mới sau một scenario.)
4. Báo output script: `✓ Updated: {SCENARIO_ID}`.

---

#### Post-write: Cập nhật `## 2.4 Interface Definition` (BẮT BUỘC — sau MỖI lần ghi)

Sau khi ghi ma trận (Case A hoặc B), kiểm tra ngay các entry `IF_REGISTRY` thêm trong Phase 3 của scenario này chưa có trong `## 2.4` của SAD.

**Vì sao:** Phase 3 của scenario kế tra `IF_REGISTRY` (Priority 1) — nếu 2.4 không đồng bộ thì interface của scenario trước bị suy lại thay vì dùng lại → trùng lặp, mâu thuẫn.

**Cách làm:**
- So `IF_REGISTRY` với interface đã có trong `## 2.4`.
- Có entry mới:
  - 2.4 đã có bảng → Edit thêm dòng vào bảng.
  - 2.4 còn là placeholder → Edit thay placeholder bằng bảng `## 2.4` đầy đủ (mọi dòng IF_REGISTRY), cột `No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin`.
- Cập nhật `IF_REGISTRY_ORIGINAL_MD` = nội dung hiện tại của 2.4 (để Phase 4 có `old_string` đúng).
- Báo: `✓ 2.4 updated: [N] interface(s) added (total: [M])`; không có mới: `✓ 2.4 already up to date`.
- Kiểm `docs/SWE.2/QA/<Function>_QA_Log.md` có `A-nnn` tương ứng cho mỗi dòng `Origin = DESIGNED/EF-CONTRACT` (A1).

4. Hiển thị tóm tắt hoàn tất ghi (✓ Written + ✓ 2.4 updated).
5. **Trừ khi `AUTO_WRITE = true`:** AskUserQuestion xác nhận trước khi sang tiếp:
   - header `Next`; question `[SCENARIO_ID] đã ghi. Tiếp theo?`; multiSelect false; options:
     - `Continue to next scenario ([NEXT_SCENARIO_ID])` (Recommended)
     - `Generate T-SEQ sequence, then continue`
     - `Generate T-SEQ sequence, then stop`
     - `Stop here for now`

   **Nếu chọn "Generate T-SEQ sequence…":** dùng **Skill tool** gọi `sequence-generator`: skill `sequence-generator`, args `generate T-SEQ for [SCENARIO_ID] in file [SAD_PATH]`. Xong: "...then continue" → sang scenario kế; "...then stop" → lưu session state và chờ.

   Chọn Stop: lưu session state, chờ. `AUTO_WRITE = true`: bỏ câu hỏi, chuyển ngay, in `⚡ Auto-write ON — advancing to [NEXT_SCENARIO_ID]…`
6. Tăng `CURRENT_IDX`. Còn scenario → Phase 2 cho scenario kế. Hết → Phase 4.

**Luồng sửa (Phase 3):** nếu check không tự sửa được fail hoặc người dùng gõ chỉnh sửa sau khi thấy kết quả self-check Phase 3 → chạy lại Phase 2 với chỉnh sửa (mọi chỉnh sửa quay về Phase 2 vì Phase 2 là bước review duy nhất).

---

## PHASE 4 — Finalize Output

### Khi nào chạy
Sau khi mọi scenario trong `SCENARIO_LIST` đã approved hoặc skipped.

### Hướng dẫn
1. SAD đã chứa mọi ma trận đã duyệt (ghi dần sau mỗi Phase 3).
2. **Xác minh `## 2.4 Interface Definition`** còn hiện hành (Phase 3 đã cập nhật sau mỗi lần ghi — đây là kiểm tra an toàn). Nếu W6 fail, sửa:

   **Case A — 2.4 đã tồn tại** (`IF_REGISTRY_ORIGINAL_MD` khác rỗng): Edit thay nội dung cũ:
   ```
   old_string: [IF_REGISTRY_ORIGINAL_MD — markdown thô đã lưu ở Phase 1]
   new_string: ## 2.4 Interface Definition

   | No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
   |-----|--------------|-------------------------|--------------------|--------------------|---------|--------|
   [mọi dòng IF_REGISTRY hiện tại, đánh số lại tuần tự]
   ```

   **Case B — 2.4 chưa tồn tại** và `IF_REGISTRY` có entry: Edit chèn mục trước `# 3 Dynamic Architecture`/`## 3.`:
   ```
   old_string: [dòng cuối của Section 2.3]
   new_string: [chính dòng đó]

   ## 2.4 Interface Definition

   [bảng như trên với mọi dòng IF_REGISTRY]
   ```

   **Case C — W6 đạt:** bỏ qua.
3. Xác minh SAD đã lắp ghép: ma trận nhóm đúng theo feature và loại (Main → Alternate → Edge → Exception); cấu trúc khung 3.1 khớp output Phase 1.
4. Còn `*To be completed.*` trong ma trận (đáng lẽ không) → thay bằng ma trận đã duyệt trong `APPROVED`. (Placeholder của **Sequence (T-SEQ)** vẫn còn cho tới khi chạy `sequence-generator` — điều này đúng.)
5. Giữ NGUYÊN mọi section khác của template (Section 1, 2.1–2.3, 3.2–3.4).
6. **Điền Initialization mapping** (chạy nếu `ARCH_REGISTRY` khác rỗng HOẶC SRS/Phase 2 có bước khởi tạo function):
   `### 3.1.1 Initialization` đã được dựng ở Phase 1 với placeholder `<!-- MATRIX: INIT -->`.
   a. Cột component: mọi `component` trong ARCH_REGISTRY + `registered_with` (loại trừ External System). Nếu có bước kích hoạt khởi tạo (vd `LiveEngine` arm Guardian khi phiên vào LIVE) thì thêm component kích hoạt.
   b. Hàng 1 (nếu có): bước kích hoạt khởi tạo (vd `Arm Guardian`: LiveEngine gọi `GuardianEngine.arm` → GuardianEngine nạp snapshot `DictionaryStore.snapshot` → dựng chỉ mục nội bộ). Mỗi bước dùng interface từ `IF_REGISTRY`.
   c. Mỗi entry ARCH_REGISTRY một hàng, sắp theo component rồi `callback_type`:
      - Nhãn: `N. Subscribe/Register [callback_type]`
      - Ô component đăng ký: `Subscribe to [stream] of [registered_with]`<br>`*Interface: [interface]*`
      - Ô component được đăng ký: `Provide [stream]`<br>`*Interface: [interface]*`
      - Ô khác: `—`
   d. Header: `**Scenario ID:** INIT<br>` / `**Sequence ID:** LD_<Function>_INIT_SQ_001<br>` / `**Description:** …`. Dòng `Input State`/`→ Output State` chỉ khi khởi tạo thay đổi state có owner trong ma trận (vd `Guardian state = Armed`).
   e. Ghi bằng Edit (`<!-- MATRIX: INIT -->` + `*To be completed.*` → header + ma trận) hoặc `py -3 -I tools/write_matrix.py --id INIT --file {SAD} --content-file …`.
   f. Báo: `✓ Initialization mapping written: [N] registration step(s)`.
   g. `deregister_interface` của mỗi entry giữ lại cho `sequence-generator` (quy tắc cleanup/unsubscribe ở exit). Section Exit riêng là tùy chọn (`LD_<Function>_EXIT_SQ_001`), chỉ tạo khi chủ dự án yêu cầu.
7. Chạy Phase 4 Self-Check.
8. Hiển thị tóm tắt + checklist trước khi kết thúc.

### Phase 4 Self-Check

| ID | Kiểm tra | Nếu fail |
|----|----------|----------|
| W1 | Số ma trận trong SAD = len(APPROVED) (+1 nếu INIT) | Tự sửa: lắp lại |
| W2 | Usecase theo thứ tự SRS | Tự sửa: sắp lại |
| W3 | Trong mỗi usecase (N ≥ 2), loại theo thứ tự Main → Alternate → Edge → Exception (3.1.N.1 → 3.1.N.4) | Tự sửa |
| W4 | Số thứ tự usecase `3.1.2` … `3.1.[1+M]` liên tục, không hở (M = số usecase trong USECASE_LIST) | Tự sửa: đánh số lại |
| W5 | Section ngoài 3.1 không đổi so với template/SAD gốc | Tự sửa: khôi phục |
| W6 | `## 2.4 Interface Definition` chứa mọi entry của IF_REGISTRY hiện tại | Tự sửa: cập nhật theo Case A/B |
| W7 | Nếu `ARCH_REGISTRY` khác rỗng: `#### 3.1.1.1 Scenario-Components mapping` có bảng ma trận (không còn `*To be completed.*`) | Tự sửa: chạy bước 6 |
| W8 | Mọi interface `Origin = DESIGNED/EF-CONTRACT` trong 2.4 có `A-nnn` tương ứng trong QA Log | Tự sửa: bổ sung `A-nnn` |

### Output cho người dùng

```
Session Complete:
  Total scenarios:   [TOTAL]
  ✓ Approved:        [len(APPROVED)]
  ✗ Skipped:         [len(SKIPPED)]
  ⟳ Arch. subscriptions tracked: [len(ARCH_REGISTRY)] (→ Initialization)
  🅰 New assumptions: [len(NEW_ASSUMPTIONS)] (A-0nn … A-0mm) — xem QA Log

[Danh sách ID đã skip nếu có]

SAD: [sad_path]

Bước tiếp theo gợi ý: /sequence-generator → /sad-dynamic-design → /sad-introduction → /sad-toc → /sad-static-review, /sad-dynamic-review
```

Rồi in checklist Phase 4 (plain text, compact).

### Xác nhận (Phase 4)

AskUserQuestion: header `Finalize`; question `Phiên hoàn tất ([len(APPROVED)] approved, [len(SKIPPED)] skipped) — làm gì tiếp?`; multiSelect false; options:
- `Finish` (Recommended) — kết thúc (SAD đã ghi dần)
- `Review a specific scenario` — quay Phase 3 để sửa (hỏi tiếp ID)
- `Run /sequence-generator now` — gọi Skill `sequence-generator` cho toàn SAD

Nếu "Review a specific scenario" → AskUserQuestion thứ hai: header `Review ID`; question `Scenario nào cần review?`; options: ID từ APPROVED (tối đa 4; nhiều hơn → dùng Other).

| Lệnh | Tác dụng |
|---|---|
| `ok` | Kết thúc; hiển thị đường dẫn SAD |
| `review <ID>` | Quay Phase 3 cho scenario đó (vào lại vòng sửa) |

---

## Correction Handling (mọi phase)

Khi người dùng đưa chỉnh sửa ở bất kỳ phase nào:
1. Áp chỉnh sửa.
2. Chạy lại **mọi** mục checklist của phase hiện tại (không chỉ mục bị ảnh hưởng).
3. Hiển thị output cập nhật kèm kết quả checklist đầy đủ.
4. KHÔNG tự chuyển tiếp — chờ `ok` tường minh.

Nếu chỉnh sửa mâu thuẫn rule: báo rõ:
```
⚠ Guideline conflict: [ID rule + mô tả mâu thuẫn]
   Đã áp dụng chỉnh sửa của bạn. Đánh dấu ⚠ OVERRIDE trong checklist.
   Tiếp tục theo chỉ dẫn của người dùng.
```
Ràng buộc cứng (C-1…C-4, BR-004, NFR-PERF-001) KHÔNG được override im lặng — luôn nhắc lại và ghi `Q-spec`.

---

## Interface Naming Reference

| Ngữ cảnh | Định dạng | Ví dụ |
|---|---|---|
| **Bảng 2.4** (cột Interface Specification) | `[suspend ]ClassName.methodName(param: Type, …): ReturnType` | `AudioManager.requestAudioFocus(focusRequest: AudioFocusRequest): Int` |
| **Ô ma trận** (tham chiếu inline) | `ClassName.methodName` (dạng ngắn) | `AudioManager.requestAudioFocus` |

| Loại interface | Specification (2.4) | Tham chiếu ô ma trận | Origin |
|---|---|---|---|
| Kotlin interface của dự án | `GuardianEngine.arm(sessionId: String): Result<Unit>` | `GuardianEngine.arm` | `DESIGNED A-nnn` |
| Luồng dữ liệu | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` | `GuardianEngine.alerts` | `DESIGNED A-nnn` |
| API Android | `Vibrator.vibrate(vibrationEffect: VibrationEffect): Unit` | `Vibrator.vibrate` | `ANDROID` |
| Edge Function | `GenerateScriptFunction.invoke(request: GenerateScriptRequest): Result<GenerateScriptResponse>` (Provider = `generate-script`; REST `POST /functions/v1/generate-script` ghi ở 2.4.1) | `GenerateScriptFunction.invoke` | `EF-CONTRACT A-nnn` |
| Chờ quyết định sản phẩm | `T.B.D Q-if-nn` | `T.B.D` | `T.B.D Q-if-nn` |

Cách xác định chữ ký đầy đủ: API Android → public API thật (`rules/android-api-constraint.md`; không chắc → thêm `†` + `A-nnn`); interface dự án → thiết kế theo `LIVEAPP_MODULE_COMMUNICATION_POLICY.md` §4 từ SAD 2.2/2.3. Chữ ký Interface Specification CHÍNH LÀ định danh trong 2.4 — không có cột IF-ID riêng.

---

## Exception Scenario Fast Path

Với scenario EXCEPTION áp mẫu rút gọn (`rules/exception-pattern.md`):
```
Trigger
  → [Type 1 UI Update — chỉ nếu MAIN của cùng UC có bước Type 1; chèn sau trigger, trước Send xuống tầng dưới]
  → Detect Error Condition
  → Reject Operation
  → [Revert Type 1 UI state — hoàn tác cập nhật tức thì vì bị từ chối]
  → Notify User (UiState lỗi / UiEffect snackbar / thông báo hệ thống)
  → UI Update (hiển thị trạng thái lỗi)
```

> **Type 1 trong luồng exception:** cập nhật UI Type 1 xảy ra TRƯỚC lời gọi xuống dưới (ngay sau trigger, như MAIN). Vì bị từ chối nên phải revert ngay sau khi nhận lỗi. Nếu MAIN của UC không có Type 1 (scenario do hệ thống kích hoạt, hoặc không có thay đổi UI tức thì) → bỏ cả Type 1 lẫn Revert.

---

## Q&A Log

Áp giao thức `.claude/commands/qa-log.md`.

### Triggers thu thập

| Phase | Trigger | Loại | Tác động | Cách xử lý |
|---|---|---|---|---|
| Phase 2 bước 1 | Văn bản SRS quá mơ hồ để xác định trigger/hành động | Q-spec | Med | Hỏi theo Format 2 (kèm phương án khuyến nghị) |
| Phase 2 bước 3 | Quyền sở hữu component mơ hồ — áp tie-breaker | Q-des / `A-nnn` | Low | Ghi `A-nnn` (không hỏi) |
| Phase 2 bước 4 | Interface chưa có ở đâu → agent thiết kế | `A-nnn` (Interface) | Med | Ghi `A-nnn` (không hỏi) |
| Phase 2 bước 4 | Interface phụ thuộc quyết định sản phẩm (giá/quota/…) | Q-if (`T.B.D`) | High | Hỏi (Format 1/2) |
| Phase 2 bước 5 | Phân loại trigger không chắc | `A-nnn` | Low | Ghi `A-nnn` |
| Phase 2 K1 | Scenario chạm ràng buộc cứng | Q-spec | High | Hỏi, nêu phương án tuân thủ |
| Phase 4 | Ước lượng tài nguyên/ràng buộc ở mục 3.4 còn T.B.D | Q-spec / `A-nnn` | Med | Chuyển cho `/sad-dynamic-design` |

Người dùng trả lời xong → ghi Q+A vào QA_LOG và tiếp tục ngay. Nếu người dùng giữ T.B.D ở Phase 3 bước 6: KHÔNG hỏi trùng — Q-if đã hỏi ở Phase 2.

### Trigger ghi file

Mỗi mục Q&A/Assumption được ghi vào `../../docs/SWE.2/QA/<FunctionID>_QA_Log.md` **ngay** sau khi có phản hồi/quyết định — không có bước ghi riêng. Sau khi Phase 4 self-check W1–W8 đạt, in End-of-Session Summary theo `qa-log.md`.

---

## `[DORMANT: DIAGRAM_MODE=puml]`

Mặc định `DIAGRAM_MODE=text`: skill này KHÔNG sinh sơ đồ. Chế độ `puml` chỉ ảnh hưởng skill `sequence-generator` (khối T-SEQ ↔ `.puml`); ma trận Scenario-Components luôn là bảng Markdown ở cả hai chế độ, nên skill này **không có phần dormant riêng**.
