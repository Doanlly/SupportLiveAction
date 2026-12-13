---
name: gen-test-case
description: Thiết kế test case đơn vị (SWE.4) cho một component LiveApp từ SDD SWE.3 + mã Kotlin (+ test JUnit5/MockK nếu đã có) và xuất rows JSON + Markdown test-case spec
---

## Usage

Dùng khi cần **thiết kế bộ test case đơn vị** (một dòng = một test) cho component của "Trợ lý Đạo diễn Livestream" (`LD`), ví dụ `Matcher`, `LiveEngine`, `Asr`, `DictStore`, `Sync`, `Billing`, `Ui`, `Core`. Skill này **không chạy Gradle và không thực thi test** — việc viết/chạy test thuộc `gen-test-code`.

Chạy các script bằng `py -I` (Windows; `python`/`python3` có thể là stub Microsoft Store). Mọi script có chung tham số `<Component> [--root <workspace>] [--module <dir>] [--out-dir <dir>] [--sdd <file>]` (xem `RUNBOOK.md`).

**Phạm vi: TOÀN BỘ mã production của module `src/<module>/src/main/kotlin`, không chỉ các unit trong SDD.** Có hai loại class (quyết định ở bước 2):

- **Software unit** = class có mục `## 3.x <UnitName>` trong SDD (unit map). Row suy ra từ SDD + mã nguồn; `Verifies` = **Method ID** của SDD (`LD_<COMP>_UT_nnn_MT_nnn`).
- **Non-software-unit** = class production khác (SDD không mô tả). Row suy ra **chỉ từ mã nguồn**; `Verifies` **để trống**.

**Pipeline: `gen-test-case` -> `gen-test-code` -> `gen-test-report`.** Test code là OUTPUT của `gen-test-code` (chạy sau). Hai chế độ (chọn ở bước 1):

- **Planned mode** (mặc định, lần chạy đầu): chưa có `*Test.kt` → row sinh từ SDD + mã nguồn (bước 3P/3N); đây là danh sách test sẽ được `gen-test-code` hiện thực.
- **Mapping mode** (đã có `*Test.kt`, vd sau một lần `gen-test-code` hoặc test viết tay): row được map từ test code hiện có (bước 3, 3a, 3b) đúng theo mapping spec.

Ngoài ra một lần chạy là **incremental** khi lần chạy trước đã để lại rows JSON + fingerprint baseline trong `docs/SWE.4/<Component>/_work/`: chỉ row bị ảnh hưởng bởi thay đổi SDD / mã nguồn / test code được suy ra lại, các row khác giữ nguyên (bước 3I). Lần chạy đầu luôn là full run và ghi baseline.

> **Không có tài liệu đặc tả của khách hàng.** SDD (SWE.3) + SRS v1.0 của dự án là nguồn duy nhất. Mọi quyết định thiết kế test chưa có căn cứ (ngưỡng, kỹ thuật, cách tách Manual/Device, kích thước corpus …) phải ghi vào QA log `docs/SWE.4/QA/LD_SWE4_QA_Log.md` dạng `A-nnn ASSUMPTION` (xem "QA log protocol" bên dưới) — không im lặng chọn.

## Authoritative mapping rules (đọc trước)

`templates/Mapping_SDD_Testcode_To_Testcase.md` định nghĩa nội dung từng field (mục 0–13). SKILL.md này là quy trình vận hành áp dụng các rule đó; nếu hai file mâu thuẫn, **mapping file thắng**.

Các nguyên tắc không thương lượng:

1. **Không bịa.** Thiếu thông tin SDD / KDoc không cấu trúc / tham chiếu không giải được → ghi placeholder đã định nghĩa + cờ. Không đoán thầm.
2. **Mỗi row có `confidence_flag`**: `HIGH` hoặc `MED: <lý do>` / `Mandatory-review: <lý do>` mỗi khi dùng nhánh fallback (placeholder Description, TDM bước 5 của software unit, Verifies không tìm thấy trong SDD với method của software unit, methodUnderTest suy ra từ assertion, planned row, Device/Manual …). Non-software-unit **không** phải fallback: chỉ gắn `MED: non-software-unit - derived from source code only` để reviewer phân biệt.
3. **Skill này không bao giờ điền kết quả.** Mọi row Auto = `Planned`, row Device/Manual = `Manual`; `actual_result`/`tested_on` trống. Các cột đó do `gen-test-report` (`fill_testcase_results.py`) điền từ JUnit XML (mapping mục 13).
4. **Text-only**: mọi output là Markdown/JSON. Không tạo `.puml`/`.png`/mermaid. Chế độ: `DIAGRAM_MODE=text` (mặc định). `[DORMANT: DIAGRAM_MODE=puml]` — SWE.4 không có bước vẽ hình nào; nếu sau này cần minh họa sequence trong test spec thì mới dùng mode `puml` (ví dụ trung tính: sequence `FakeAsrEngine -> LiveSession -> Matcher`), hiện bỏ qua.

## Inputs (đường dẫn mặc định, tương đối so với workspace root)

| Vai trò | Đường dẫn | Ghi chú |
|---|---|---|
| SDD | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` | Parse bằng `sdd_parse.py` (header-based: §2.2 unit map, §2.3 non-unit, §3.x unit + §3.x.6.N method + Method ID, Return/Post/Error, Internal State, Algorithm, T-STM, §4 T-SEQ + scenarios, §5 Data Dictionary + range, §6.2 mapping). |
| Test code (tùy chọn — quyết định run mode) | `src/<module>/src/test/kotlin/**/*Test.kt` (+ `src/<module>/src/androidTest/kotlin/**` cho row Device) | KHÔNG phải input ban đầu — là output của `gen-test-code`. Có → mapping mode; không → planned mode. Không bao giờ xóa; chỉ map. |
| Source code | `src/<module>/src/main/kotlin/**/*.kt` (hoặc `src/main/java` nếu chứa `.kt`) | Cần cho TDM bước 1 (so sánh/ngưỡng trong `methodUnderTest`), xác định kiểu SUT, và là nguồn DUY NHẤT của non-software-unit (bước 3N). Loại trừ & liệt kê trong báo cáo: code sinh (`R`, `BuildConfig`, `Hilt_*`, `*_Factory`, `*_HiltModules`, `*_Impl` của Room/Dagger, `*Binding`…), data holder không logic (`data class` chỉ chứa field, `enum` không có hàm, `object` hằng số, interface thuần, annotation). |

- `Component` = phần cuối của tên file SDD (`LD_SWE3_SDD_Matcher.md` → `Matcher`); `module` mặc định = kebab-case (`LiveEngine` → `live-engine`, `DictStore` → `dict-store`).
- **SDD ID** (dùng trong báo cáo) = stem tên file SDD; version = hàng `Version` ở trang bìa.
- **Số mục SDD**: đừng hardcode — mục unit là `## 3.x <UnitName>`, `Interface Specification` là `### 3.x.6` (tìm theo tên heading), method là `#### 3.x.6.N <methodName>`. Số trong mapping spec chỉ là ví dụ.
- **SRS IDs** (`FR-*`, `NFR-*`, `BR-*`, `AC-*`): lấy từ SDD (cột `Source reference`…). Chỉ ghi mã thực sự xuất hiện; mã tìm thấy trong SDD nhưng chưa có test sẽ hiện ở §4 của báo cáo.

## Outputs

| Artifact | Đường dẫn |
|---|---|
| Rows JSON (nguồn sự thật, bước 6) | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_rows.json` |
| Test-case spec Markdown (bản đọc cho người) | `docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<Component>.md` — render từ rows JSON bằng `build_testcases.py` (template `templates/LD_SWE4_Unit_Testcase_Template.md`) |
| Fingerprint baseline | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_fingerprint.json` — hash từng method/section của SDD, mã nguồn, test code (`fingerprint.py`); lần chạy sau diff với file này |
| Obsolete rows (incremental) | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_obsolete.json` — `{"component", "rows": [<row + obsolete_reason>]}`; `gen-test-code` comment-out `@Test` tương ứng |
| QA log | `docs/SWE.4/QA/LD_SWE4_QA_Log.md` (copy từ `templates/LD_SWE4_QA_Log_Template.md` ở lần chạy đầu tiên của bất kỳ component nào) |

Markdown test-case spec gồm: Document information, Summary (số row theo TDM/Test Type/Test Method/Evaluation), Index (bảng 1 dòng/row), Details (mỗi row một khối field), Review flags (mọi row không-`HIGH`). **Không** có sơ đồ/hình.

Rows JSON schema (kiểm bởi `build_testcases.py` / `ld_common.validate_rows`):

```json
{
  "component": "Matcher",
  "module": "matcher",
  "sdd_id": "LD_SWE3_SDD_Matcher",
  "sdd_version": "1.0",
  "run_mode": "planned | mapping",
  "rows": [
    {
      "name": "SWUT_<methodUnderTest>_<NNN>",
      "description": "● Test target: ... ● Objective: ... (mapping mục 2)",
      "feature": "<SUT class simple name>",
      "unit_id": "LD_MATCH_UT_001 | \"\" (non-software-unit)",
      "test_design_method": "Boundary Value Analysis | Equivalence Class Analysis | Error Guessing | State Transition Analysis | Requirements Analysis",
      "test_type": "Boundary Values Test | Equivalence Test | Fault Injection Test | Functional Test | Resource Usage Test | State Transition Test | Concurrency/Timing Test | Accuracy Test",
      "verifies": "<Method ID> | [SDD-ID chưa cập nhật cho method này] | \"\"",
      "test_method": "Auto | Device | Manual",
      "requirement_refs": ["FR-LIVE-005", "BR-006", "NFR-ACC-001"],
      "pre_action": "1. ...\n2. ... | No pre-condition required.",
      "action": "1. Set input data:\n   - <param> = <value>\n2. Call <sut>.<method>(<args>).",
      "expected_result": "1. ...\n2. ... (một dòng đánh số cho mỗi assertion)",
      "tester": "",
      "reviewer": "",
      "tested_on": "",
      "actual_result": "",
      "evaluation": "Planned | Manual",
      "confidence_flag": "HIGH | MED: ... | Mandatory-review: ...",
      "test_ref": "<TestClass>.<kotlinMethod> | \"\"",
      "trace": ["sdd:<Unit>.<method>", "src:<Class>.<method>", "test:<TestClass>.<kotlinMethod>"],
      "change_status": "new | changed | unchanged",
      "change_reason": "<fingerprint keys gây ra, hoặc \"\">"
    }
  ]
}
```

Field bổ sung (không bắt buộc ở rows cũ):

- `test_ref` — `@Test` hiện có mà row này được map từ đó (`<TestClass>.<kotlinMethod>`); `""` cho planned row. `gen-test-code` và `gen-test-report` join row→test bằng `test_ref` nếu có, không thì bằng tên suy ra (bỏ `SWUT_`).
- `trace` — khóa fingerprint (`sdd:<Unit>.<method>`; `sdd:<Unit>#<title>` cho Internal State/Algorithm/T-STM; `sdd:#<title>` cho mục ngoài chương 3; `src:<Class>.<method>` / `<init>`; mapping mode thêm `test:<TestClass>.<kotlinMethod>`). Bước 3I dùng để quyết định row nào bị ảnh hưởng.
- `change_status` / `change_reason` — đặt ở mọi lần chạy: full run → `new` cho tất cả; incremental → theo bước 3I. `gen-test-code` chỉ (re)implement `new`/`changed`.
- `requirement_refs`, `unit_id`, `module`, `sdd_id`, `sdd_version`, `run_mode` — phục vụ bảng "Requirement coverage" của báo cáo.

## Steps

### 0. Môi trường & QA log (một lần mỗi phiên)

- Kiểm `py -I --version` (3.9+). Không cần Gradle/JDK ở skill này.
- Nếu `docs/SWE.4/QA/LD_SWE4_QA_Log.md` chưa có → copy `templates/LD_SWE4_QA_Log_Template.md` vào đó (đã seed sẵn các `A-001…`). Mỗi quyết định thiết kế mới trong lần chạy → thêm một dòng `A-nnn` (Date | Component | Statement | Rationale | Impact if wrong | Status=Open). Câu hỏi cho chủ dự án → `Q-nnn`.

### 1. Kiểm kê input & chọn run mode

- **Full hay incremental?** Incremental khi ĐỒNG THỜI: rows JSON tồn tại, `..._fingerprint.json` nằm cạnh nó, mọi row có `trace`, và người dùng không yêu cầu sinh lại toàn bộ. Ngược lại → full run (`change_status = new`).
- Incremental → snapshot hiện tại rồi diff với baseline:
  ```
  py -I skills\gen-test-case\scripts\fingerprint.py snapshot <Component> --out docs\SWE.4\<Component>\_work\LD_SWE4_UnitTestcase_<Component>_fingerprint.new.json
  py -I skills\gen-test-case\scripts\fingerprint.py diff docs\SWE.4\<Component>\_work\LD_SWE4_UnitTestcase_<Component>_fingerprint.json docs\SWE.4\<Component>\_work\LD_SWE4_UnitTestcase_<Component>_fingerprint.new.json
  ```
  Diff liệt kê khóa `added` / `removed` / `modified` và `propagated` (method không đổi nhưng gọi method đã đổi trong cùng class, vd private helper). Comment, whitespace, import, đổi số mục SDD không tính là thay đổi. Diff rỗng và không còn row nào đang chờ (3I.4) → báo "không có thay đổi so với baseline" rồi dừng, không render lại.
- Có `*Test.kt` dưới `src/<module>/src/test/kotlin` → **mapping mode** (liệt kê theo alphabet; đếm `@Test` + `@ParameterizedTest` = số row kỳ vọng, bước 7). Không có → **planned mode** (số row kỳ vọng = số requirement row liệt kê ở 3P + 3N).
- `py -I skills\gen-test-case\scripts\sdd_parse.py <Component> --check` — in tóm tắt SDD (số unit, method, signal) và các vấn đề (thiếu Method ID, bảng rỗng…). Lỗi `--check` → ghi `Q-nnn` / sửa SDD là việc của SWE.3, KHÔNG sửa SDD ở đây; chỉ gắn `Mandatory-review` cho row bị ảnh hưởng.
- Mã nguồn production cần ở CẢ HAI mode.

### 2. Cấu trúc hóa SDD và kiểm kê class

- `sdd_parse.py <Component> [--json <file>]` cho: **Unit map** (§2.2: Unit name → Unit ID + section + Source reference), **non-unit** (§2.3), **Method map** (mỗi `3.x.6.N`: Method ID, Signature, **Return value**, **Post-conditions**, **Error handling**, Input), **Internal State** (`3.x.2`), **Algorithm Design** (`3.x.5`), **T-STM** (state transition table), **§4 T-SEQ** (sequence text + scenarios NORMAL/ALTERNATIVE/EXCEPTION), **§5 signals/Data Dictionary** (kiểu, range, đơn vị, default), **§6.2 mapping**. Bộ ba Return/Post/Error là **condition→result table** của method (dùng cho TDM bước 4).
- `scan_source.py <Component>` — kiểm kê class: `unit` (có trong unit map) / `non-unit` / `excluded` (generated, data holder, interface thuần) + stack hint (Flow/suspend/Room/Compose/Android API) để `gen-test-code` chọn công cụ. In số liệu `<n> classes: <u> units, <m> non-units, <x> excluded`.
- Đối chiếu mọi SUT với unit map. Class không có trong SDD → non-software-unit (hợp lệ, không cờ). Chỉ cờ "Feature không tồn tại trong SDD" khi class trông như software unit bị đổi tên/di chuyển.

### 3P. (Planned mode) Liệt kê row từ SDD + mã nguồn

Mỗi **requirement** riêng biệt của mỗi method SDD (`3.x.6.N`) → một planned row, theo thứ tự unit (3.1, 3.2 …), method theo `3.x.6.N`. Nguồn row (theo thứ tự):

- **a.** Mỗi hàng bảng **Return value** (`Value` → `Description`).
- **b.** Mỗi hàng **Post-conditions**.
- **c.** Mỗi hàng **Error handling** — scenario EXCEPTION của §4 T-SEQ cũng sinh row lỗi (`assertFailsWith`, hoặc `Result.Failure`/`UiEffect` lỗi).
- **d.** Mỗi giá trị khởi tạo **Internal State** (`3.x.2`) → một row kiểm state ban đầu (query method / property + giá trị quan sát được).
- **e.** **Biên từ mã nguồn**: với mỗi `<, <=, >, >=, ==`, `in a..b`, `coerceIn`, `require(...)` trên giới hạn số/độ dài trong `methodUnderTest`, giá trị biên (vd `>= MAX` → `MAX` và `MAX - 1`). Chỉ phát row nếu (a)–(d) chưa phủ.
- **f.** **Biên/lớp tương đương từ §5 Data Dictionary** (range của signal/tham số: `min`, `min+1`, `max-1`, `max`, ngoài range hai phía, đơn vị) → row BVA (Boundary Values Test) cho method nhận tham số đó; nhóm tương đương không liệt kê → một giá trị đại diện giữa lớp (ECA).
- **g.** **State Transition** (T-STM): mỗi transition (State, Event, Guard → To State, Action) → một row `State Transition Analysis`; thêm một row âm cho **mỗi event không hợp lệ ở một state** (kỳ vọng: state không đổi/ignore). Chuỗi nhiều transition của một T-SEQ → một row "sequence". Quy ước đặt tên state/event theo bảng SDD — không đặt lại.
- **h.** **Thứ tự/thời gian (Flow, coroutine)**: T-SEQ có fragment `alt`/`else`/`loop`/timeout (vd cửa sổ dedup 10 giây của FR-LIVE-005, debounce) → row `Concurrency/Timing Test` dùng Turbine + virtual time (`advanceTimeBy`). Quy tắc xác định thời gian đo bằng **virtual time**, không phải `Thread.sleep`.
- **i.** **Hành vi khởi tạo** ghi ngoài `3.x.6` (listener đăng ký lúc construct, collect `init {}`) → một row `SWUT_<init>_<NNN>`; Verifies theo mapping mục 7 (placeholder + Mandatory-review).
- **j.** **NFR đo được gắn với unit** (NFR-ACC-001 → `Accuracy Test` trên corpus; NFR-PERF-001 phần JVM → `Resource Usage Test`; phần đo thật trên thiết bị → row `Device`) — theo `skills/gen-test-code/references/livedirector-test-guidance.md`. Ngưỡng nào không có trong SDD/SRS → ghi `A-nnn`.
- **k.** **Ràng buộc nghiệp vụ BR-nnn** trích trong SDD cho unit (vd BR-004 không lưu audio, BR-006/007 quy tắc match) → ít nhất một row Functional/Fault Injection khẳng định tuân thủ (vd assert không có ghi file audio).

Quy tắc:

- **Khử trùng**: hai nguồn cho cùng stimulus + cùng kết quả → gộp thành MỘT row, ghi cả hai tham chiếu.
- **Giá trị input**: dùng giá trị giữa lớp cho nhóm không liệt kê (vd `severity = 2`, `transcript` một câu bình thường) — tránh `0`/`-1`/`""` trần cho row không phải biên để TDM bước 1 xác định được; row biên (e, f) dùng đúng giá trị biên.
- **Test Method**: `Auto` mặc định; `Device` cho đo trên thiết bị / FGS / OEM; `Manual` cho checklist (xem mapping mục 6). Ghi `MED: planned test case - test code pending` + dẫn xuất TDM trong cờ.
- **Description**: khối cấu trúc của mapping mục 2; `● Objective` = `Verify [method] [result] when [condition].` lấy thẳng từ hàng SDD (không cần parse tên, không placeholder); `● Test target` mang signature SDD, Method ID và đường dẫn section của hàng SDD đã dùng.
- **Pre-Action / Action / Expected result**: từ condition/result của SDD + interface của mã nguồn (mock/fake cần cho test, signature SDD, kết quả quan sát được nêu trong SDD) — định dạng như bước 4.
- **Evaluation**: `Planned` (Auto) / `Manual` (Device, Manual); `actual_result` / `tested_on` rỗng.

### 3N. (Planned mode, và mapping mode cho class chưa có test) Row cho non-software-unit

Sau row software-unit (3P), thêm row cho mỗi class `non-unit` của kiểm kê bước 2, sắp theo package rồi tên class, method theo thứ tự nguồn. Không có SDD → requirement xuất phát từ mã nguồn:

- **a.** Mỗi method public/internal và constructor/`init {}` có logic: một row cho mỗi nhánh hành vi riêng biệt — mỗi nhánh `if/else`/`when`/elvis `?:`/safe-call null path, mỗi đường `return`, mỗi `throw`/`runCatching`/`try-catch`, vòng lặp 0/1/nhiều phần tử khi ảnh hưởng kết quả. Method `private` được phủ qua caller công khai (không có row riêng).
- **b.** Biên từ so sánh số/độ dài/null (như 3P.e).
- **c.** Tương tác cộng tác: method `Unit`/side-effect → mỗi side effect quan sát được (gọi dependency, state đổi, emission Flow, sự kiện UI) một row.
- **d.** Kotlin riêng: `suspend` (cần `runTest`), `Flow`/`StateFlow` (Turbine; một row cho mỗi emission quan trọng/thứ tự), `sealed`/`enum` `when` (mỗi nhánh), extension function, `object`/singleton (reset state giữa test), property có custom getter. `@Composable` → row Compose UI test chỉ khi module là `ui` (Test Method = `Auto` qua Robolectric + `createComposeRule`, ghi `JUNIT4-ROBOLECTRIC`).
- Member tầm thường (getter/setter thuần, `data class` auto-generated `equals/hashCode/toString/copy/componentN`, lifecycle chỉ gọi `super`, `@Provides` chỉ `return`, Hilt module) bị bỏ qua và liệt kê trong báo cáo.
- Khử trùng, giá trị input, Test Method, định dạng Pre/Action/Expected, `Planned` — như 3P.
- **Description**: cùng khối, nhưng `● Test target` mang `Method: <Class>.<method>(<signature từ nguồn>): <kiểu trả về>`, `Method ID: -` (không SDD) và một dòng `Source: <File>.kt:<line>`; câu `● Objective` suy từ nhánh nguồn (`Verify [method] [result] when [condition].`) — không bịa.
- **Verifies**: `""`; **Feature**: tên class; **TDM**: bước 1, 2, 3 (chỉ nếu có state machine rõ ràng trong code, cờ `MED`), 5 — bước 4 (Requirements Analysis) cần bảng SDD nên không bao giờ dùng. Test Type theo bảng thường.
- **Flag**: `MED: non-software-unit - derived from source code only; planned test case - test code pending`.
- **trace**: `["src:<Class>.<method>"]` (không có `sdd:`; mapping mode thêm `test:`).
- **Name**: `SWUT_<methodUnderTest>_<NNN>` đánh số theo method trên toàn component (xem mapping mục 1) — khóa join của `gen-test-code`/`gen-test-report`.

### 3. (Mapping mode) Parse từng file test

Với mỗi `*Test.kt` (`ld_tests.scan_test_file`):

- **SUT instance + type** (mapping mục 3): field/`val` có kiểu là class production không phải mock — `private lateinit var sut: ForbiddenPhraseMatcher`, `val sut = X(...)` trong `@BeforeEach`. SUT có thể là software unit hoặc non-unit; cả hai được map (non-unit → `Verifies = ""`).
- Sau khi map xong, class production nào của kiểm kê bước 2 chưa có test phủ → planned row: software unit theo 3P, non-unit theo 3N (`new`, `test_ref = ""`), giới hạn ở method chưa bị test nào đã map đụng tới.
- **Trạng thái setUp cấp class**: `@BeforeEach` (mock `mockk<>()`, `MainDispatcherExtension`, `TestClock`, in-memory Room, SUT construction, field fake) — dùng lại cho Pre-Action của từng row chỉ khi test đó thật sự dựa vào (mapping mục 8).
- Với mỗi `@Test` / `@ParameterizedTest` / `@TestFactory` (theo thứ tự file):
  - Tên hàm test; `@DisplayName`; KDoc ngay trên hàm (`ID:`, `Unit ID:`, `Method ID:`, `Condition:`/`Expectation:`, `Verifies:`/`Requirement:`).
  - Marker section trong comment (`// --- LD_MATCH_UT_001_MT_001 - findMatches (SDD 3.1.6.1) ---`) làm neo SDD cho `[Source: ...]` và đối chiếu Verifies.
  - **Dòng mock/fake**: `every { ... } returns/throws/answers`, `coEvery { ... }`, `every { ... } just Runs`, `coEvery { } coAnswers`, `FakeAsrEngine.emit...`, `clock.advance...` xuất hiện **trước** lời gọi SUT — **kể cả trong helper private** của test (đọc thân helper trong cùng file).
  - **Dòng gọi SUT**: `sut.method(...)` — trực tiếp, hoặc qua helper / `runTest { ... }` / `turbineScope { sut.flow.test { ... } }`.
  - **Assertion sau lời gọi**: `assertEquals/Same/NotEquals/Null/NotNull/True/False`, `assertThrows<X>`/`assertFailsWith<X>`, `assertIs<T>`, `verify`/`coVerify` (kể cả `exactly = n`/`atLeast`/`ordering`), `verify(exactly = 0)`, `confirmVerified`, Turbine (`awaitItem()`, `expectNoEvents()`, `awaitComplete()`, `cancelAndIgnoreRemainingEvents()`), kết quả `ExtensionContext`. Ghi chuỗi message — dự án này mang văn bản expected-result trong message/`@DisplayName`.
  - **methodUnderTest** — xác định theo 3a.

#### 3a. Xác định methodUnderTest (rule khớp đầu tiên thắng)

1. **Trực tiếp**: lời gọi `<sut>.<method>(...)` cuối cùng trong thân test (loại trừ construct SUT, loại trừ lời gọi nằm trong assertion) trước assertion cuối.
2. **Nhiều lời gọi SUT khác nhau** trước assertion cuối: lời gọi **cuối** thắng.
3. **Qua helper**: test chỉ gọi helper private mà helper gọi SUT → methodUnderTest = method SUT đó; gộp stub của helper vào Pre-Action và nhắc tên helper ở Action.
4. **Constructor test**: không có lời gọi method; SUT được construct và test kiểm một side effect khi construct (`init {}` collect flow, đăng ký listener). methodUnderTest = `<init>`. Verifies: constructor không có `3.x.6.N` → placeholder mapping mục 7 + **Mandatory-review**, neo vào các tham chiếu SDD gần nhất mà test nêu.
5. **State/query test**: SUT chỉ xuất hiện trong assertion hoặc trong block Turbine collect mà không có stimulus (`uiState.test { awaitItem() }`) → methodUnderTest = property/query dùng trong assertion + cờ **MED** ("method-under-test inferred from assertion - no stimulus call in test body").
6. **Flow/StateFlow**: test collect `sut.flow` sau một stimulus → methodUnderTest = hàm kích hoạt stimulus; nếu stimulus là tín hiệu từ fake (vd `FakeAsrEngine.emitFinal`) thì methodUnderTest = hàm/property của SUT đang được quan sát + cờ MED.

#### 3b. Đánh số Name (mapping mục 1)

Gom mọi test của một file theo methodUnderTest, sắp theo thứ tự file, đánh số `001`, `002` … theo từng hàm (số theo hàm chứ không theo class, và bắt đầu lại ở mỗi file test). `Name = SWUT_<methodUnderTest>_<NNN>`. ID gốc trong comment (TC ID / MT ID) không bao giờ làm Name — giữ làm tham chiếu `[Source: ...]` trong Description. Đặt `test_ref = <TestClass>.<kotlinMethod>` cho mọi row đã map — tên hàm Kotlin của test cũ thường khác tên row và `test_ref` là liên kết duy nhất. Nếu số theo file trùng tên đã có ở file khác → đánh số liên tục toàn component và ghi chú trong cờ (MED).

### 3I. (Incremental) Chỉ đối soát các row bị ảnh hưởng

Bắt đầu từ rows JSON cũ (thứ tự row, tên, mọi field, kết quả). Sau đó:

1. **Row bị ảnh hưởng** = row có `trace` chứa khóa `modified`/`removed`, hoặc khóa trong bản đồ `propagated` của diff (method không đổi nhưng gọi method đã đổi trong cùng class — thường là helper private, trực tiếp hoặc qua helper khác; gồm cả helper private của test), cộng:
   - `src:<Class>#members` modified → mọi row của `feature` đó mà expected/pre-action phụ thuộc field/hằng của class (đọc diff; nghi ngờ → coi là bị ảnh hưởng).
   - `sdd:<Unit>#<title>` modified (Internal State, Algorithm Design, T-STM …) → mọi row của unit trích section đó.
   - `test:<TestClass>.setUp` / `#members` modified → mọi row đã map của class test đó (`@BeforeEach` không phải method được test gọi nên `propagated` không tới).
   - `change_reason` của row chỉ bị ảnh hưởng qua `propagated` nêu callee đổi: `propagated: src:Foo.bar <- src:Foo.helper`.
   - `sdd:#<title>` / `sdd:#cover`: mặc định không ảnh hưởng row — liệt kê trong báo cáo để người dùng quyết.
   - Non-software-unit nằm trong phạm vi: `src:<Class>.<method>` modified/removed ảnh hưởng row của class đó như software unit; class production mới (`added`) → row theo 3N. Class vừa có/mất mục unit SDD đổi loại: suy lại mọi row của nó (Verifies điền/xóa, TDM bước 4 cho phép/cấm) và đánh `changed`.
2. **Suy lại các method bị ảnh hưởng**: với mỗi `(feature, methodUnderTest)` có row bị ảnh hưởng hoặc khóa `added`:
   - Row mapping (`test_ref` có): map lại test theo bước 3/3a/4 nếu khóa test đổi; nếu chỉ phía SDD/mã nguồn đổi, vẫn map lại (Verifies, TDM, Description phụ thuộc SDD).
   - Phía SDD/mã nguồn: liệt kê requirement row của method đó theo 3P (a–k), giới hạn ở method này.
   - Ghép mỗi row suy lại với một row hiện có của cùng method: cùng `test_ref`, nếu không thì cùng requirement SDD (điều kiện/kết quả `● Objective`). Row khớp giữ **tên** và vị trí; thành `changed` nếu có field khác (reset `evaluation = Planned`/`Manual`, `actual_result = ""`, `tested_on = ""`), không thì `unchanged` giữ kết quả.
   - Row suy lại không khớp → `new`: tên = `<NNN>` trống tiếp theo của method (không bao giờ dùng lại số đã từng dùng, kể cả trong `_obsolete.json`); chèn ngay sau row cuối cùng cùng method (hoặc cùng feature cho method mới).
   - Mapping mode: requirement SDD của method đổi/mới mà không test cũ nào phủ → planned row (`new`, `test_ref = ""`) — `gen-test-code` implement cạnh test cũ.
3. **Row obsolete**: row hiện có của method đã suy lại mà không khớp gì (requirement bị xóa khỏi SDD, method bị xóa khỏi nguồn, test bị xóa) → bỏ khỏi rows JSON và thêm vào `_obsolete.json` với `obsolete_reason`. Không bao giờ bỏ row thầm lặng.
4. **Mọi row khác**: copy nguyên văn, `change_status = unchanged` — trừ row `new`/`changed` ở rows JSON trước mà vẫn `Planned` (chưa từng chạy): giữ trạng thái, để lần `gen-test-code` bị ngắt không bị mất.
5. `change_reason` = các khóa fingerprint kích hoạt (`""` cho `unchanged`).
6. **Không bao giờ đánh số lại** tên có sẵn: khoảng trống sau row obsolete là được. Tên là khóa join tới test code và các báo cáo trước.

### 4. Tính từng row (mapping mục 1–11)

Xử lý theo thứ tự row (mapping mode: file test theo alphabet, trong file theo thứ tự file; planned mode: thứ tự unit SDD, rồi `3.x.6.N`, rồi nguồn 3P a–k). Với mỗi row:

- **Name** — mapping mode: 3b. Planned mode: `SWUT_<methodUnderTest>_<NNN>` đánh số `001`, `002` … theo method theo thứ tự 3P (row constructor `SWUT_<init>_<NNN>`).
- **Description** — các khối theo thứ tự (mapping mục 2): `● Test target` / `● Objective` / `● Input (method parameter)` / `● Pre-condition (held state read by the method, not a parameter)` / `● Output` / `● Post-condition`. Dùng số section thật của bước 2. Input/Pre-condition/Output/Post-condition tóm tắt đúng nội dung Pre-Action, Action, Expected result — không thêm gì mà test không set/assert. `● Objective` (mapping mode):
  1. KDoc phía trên `@Test` có `Condition:`/`Expectation:` → `Verify [method] [Expectation] when [Condition].`
  2. Không có → `@DisplayName`, hoặc tách tên hàm test theo `_` (`<method>_<condition>_<result>`; dự án này không dùng backtick-name): đoạn đầu = method, phần còn lại = condition/result.
  3. Không rút được câu đáng tin → `<NEED MANUAL DESCRIPTION>` + cờ. Không bịa.
  Method của software unit không có trong SDD `3.x.6` (vd `<init>`) → `Method ID: [SDD-ID chưa cập nhật cho method này]` + Mandatory-review. Method của non-software-unit → `Method ID: -`.
- **Feature**, **Test Design Method** (thứ tự BVA → EG → STA → RA → ECA, dừng ở match đầu tiên), **Test Type** (theo bảng ghép + override Resource Usage / Accuracy / Concurrency-Timing), **Test Method** (Auto/Device/Manual), **Verifies** (Method ID | placeholder | rỗng), **Pre-Action**, **Action**, **Expected result** (một dòng đánh số cho mỗi assertion; bảng pattern Kotlin ở mapping mục 10) — đúng như mapping mục 3–10.
  - Pre-Action chỉ ghi bước **thực sự thực hiện**; cấm dòng "không có gì xảy ra" (script từ chối). Không mock/không state liên quan → `No pre-condition required.`
  - Nhiều test dùng chung setUp → lặp lại đúng bước đó ở mỗi row dùng nó (mỗi row tự đọc được).
- **requirement_refs** — danh sách mã SRS thật từ SDD (mapping mục 7). **unit_id** — Unit ID của SDD (rỗng cho non-unit).
- **Tester / Reviewer** — luôn trống.
- **Tested On / Actual result / Evaluation** — `""` / `""` / `Planned` (Auto) hoặc `Manual` (Device/Manual). Ngoại lệ: row `unchanged` của incremental giữ giá trị đã điền (3I.4).
- **test_ref / trace / change_status / change_reason** — theo mục Outputs và 3I.
- **Name phải khớp tên hàm test** mà `gen-test-code` dùng (`SWUT_` + tên hàm Kotlin, `<init>` → `init`) — `gen-test-report` join row↔test bằng nó. Với `@ParameterizedTest`/`@DisplayName`, tên hiển thị có chứa token `SWUT_<method>_<NNN>` cũng là cách join hợp lệ.

### 5. Confidence/Flag (mapping mục 12)

- `HIGH` — mọi field suy ra deterministic; có thể ghi thêm dẫn xuất trong ngoặc (`HIGH (TDM=BVA via range 0..3 of §5 severity)`).
- `MED: <lý do>` — dùng nhánh fallback: TDM bước 5 của software unit; methodUnderTest suy ra (3a.5/3a.6); neo SDD là văn xuôi thay vì dòng bảng; Description từ tên không chuẩn; planned row; non-software-unit; Device/Manual.
- `Mandatory-review: <lý do>` — placeholder Description (mục 2), Feature không có trong SDD (chỉ software unit bị đổi tên), Verifies không tìm thấy (chỉ method của software unit), 3a.4 constructor của software unit. (Constructor của non-unit: `Verifies = ""` và chỉ MED non-software-unit.)
- Nhiều lý do → phân tách bằng `;` trong một ô. Cờ giúp reviewer biết row nào phải kiểm tay.
- Mỗi quyết định mà **chủ dự án có thể muốn khác** (ngưỡng, gộp/tách row, chọn Manual cho một NFR) → thêm `A-nnn` trong QA log và ghi `see A-nnn` trong cờ.

### 6. Ghi output

1. Ghi mọi row (thứ tự: mapping mode — file test theo alphabet, trong file theo thứ tự file; incremental — thứ tự cũ với row `new` chèn theo 3I) vào `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_rows.json` theo schema ở trên.
2. Từ thư mục agent (hoặc đường dẫn tuyệt đối tới script), chạy:
   ```
   py -I skills\gen-test-case\scripts\build_testcases.py <Component> [--root <workspace>]
   ```
   Script kiểm schema (name `SWUT_<method>_<NNN>`/`SWUT_<init>_<NNN>`, tên duy nhất, TDM/Test Type/Test Method hợp lệ và đúng cặp, Tester/Reviewer trống, Description có `● Test target`/`● Objective`, Verifies là Method ID/placeholder/rỗng, Pre-Action và Expected result đánh số, không có dòng "no state change", Evaluation hợp lệ, `Planned`/`Manual` có actual_result/tested_on rỗng, row đã Pass/Fail/Blocked phải có `Result:` + `Evidence:` và ngày ISO, `requirement_refs`/`unit_id`/`trace` đúng định dạng), rồi render `LD_SWE4_UnitTestcase_<Component>.md` và in tóm tắt (số row, phân bố TDM/Test Type/Test Method/Evaluation, các cờ không-HIGH). `--check-only` chỉ kiểm. Lỗi → sửa JSON rồi chạy lại — không bao giờ sửa tay file Markdown.
3. Ghi fingerprint baseline — chỉ sau khi bước 2 thành công (để lần chạy lỗi được phát hiện lại):
   - incremental: đổi tên `..._fingerprint.new.json` thành `..._fingerprint.json` (ghi đè);
   - full run: `py -I skills\gen-test-case\scripts\fingerprint.py snapshot <Component>` (ghi mặc định vào `_work/..._fingerprint.json`).

### 7. Verify (bắt buộc trước khi báo xong)

- Số row == số row kỳ vọng (mapping mode: tổng `@Test`/`@ParameterizedTest` + planned row cho class chưa test; planned mode: số liệt kê 3P + 3N; incremental: số cũ − obsolete + new) — in cả hai số.
- Mọi class production của kiểm kê bước 2 có ít nhất một row (hoặc nằm trong danh sách excluded/trivial); in `<n> classes: <u> software units, <m> non-software-units`.
- Nhất quán `Verifies`: row có Feature trong unit map → có Method ID hoặc placeholder; Feature không trong unit map → `Verifies` rỗng.
- Cột `Name`: không trùng; full run: `001..N` liên tục cho mỗi methodUnderTest; incremental: không dùng lại tên trong `_obsolete.json`, cho phép khoảng trống.
- Mỗi row có `trace`; mỗi row đã map có `test_ref` trỏ tới `@Test` có thật.
- Mỗi mã `FR-/NFR-/BR-/AC-` mà SDD của component trích dẫn có ít nhất một row (hoặc có `A-nnn` giải thích vì sao chưa) — `verify_report.py` sẽ kiểm lại.
- Spot-check 3 row (mỗi file test một row; incremental: ưu tiên `changed`/`new`): suy lại field từ file nguồn và đối chiếu với Markdown.
- Mở lại `.md` và in header + khối row đầu tiên để xác nhận well-formed.
- Mỗi row `new`/`changed` có `Evaluation = Planned|Manual` và actual_result/tested_on rỗng (full run: mọi row).
- Báo cáo cho người dùng: số row, breakdown theo TDM / Test Type / Test Method, và mọi row có cờ không-`HIGH`. Incremental: thêm số `new`/`changed`/`unchanged`/obsolete kèm tên, và các khóa fingerprint đã đổi nhưng không có row bị ảnh hưởng (3I.1, gạch đầu dòng cuối). Liệt kê các `A-nnn`/`Q-nnn` mới.

## QA log protocol

- File: `docs/SWE.4/QA/LD_SWE4_QA_Log.md`. Ba bảng: **Assumptions** (`A-nnn`), **Questions** (`Q-nnn`), **Defects / Findings** (`D-nnn`).
- Không có tài liệu khách hàng ⇒ mọi tiêu chí chưa có nguồn (ngưỡng coverage, kỹ thuật chọn test, tỷ lệ Manual, kích thước corpus, "budget" độ trễ của riêng matcher) là `ASSUMPTION`: ghi *Statement*, *Rationale*, *Impact if wrong*, *Status* (Open/Confirmed/Rejected). Chủ dự án xác nhận hoặc bác bỏ; bác bỏ → chạy lại skill với giá trị mới (rows `changed`).
- `D-nnn`: lỗi phát hiện bởi test (xem `gen-test-report`) — ghi ID, component, row, mô tả, trạng thái.
- Chỉ thêm/sửa dòng; không xóa lịch sử.

## Hard rules

- Input (`docs/SWE.3`, `src/<module>/src/main`, `src/<module>/src/test`) chỉ đọc — không sửa SDD, mã production, test code. Không xóa `src/<module>/src/test` (test cũ được map, không bỏ); chỉ `build/` được xóa.
- Incremental run không bao giờ đánh số lại row và không bỏ row mà không liệt kê trong `_obsolete.json`.
- Không bao giờ ghi `Pass`/`Fail`/`Blocked`, Actual result, Tested On — chúng được điền từ evidence thực thi bởi `gen-test-report` (mapping mục 13). Row Device/Manual luôn `Manual` ở bước này.
- Không bịa nội dung SDD, số section, tham chiếu method, mã SRS — placeholder + cờ. Non-software-unit không có gì để trích: `Verifies` để trống.
- Không bỏ class production vì nó không có trong SDD — mọi class không sinh tự động đều có test case (bước 3N).
- Không chạy Gradle hay thực thi test ở skill này.
- Rows JSON là nguồn sự thật; file Markdown chỉ là render. Không sửa tay Markdown; sinh lại từ JSON.
- Text-only: không tạo `.puml`/`.png`/mermaid; `[DORMANT: DIAGRAM_MODE=puml]` chỉ là ghi chú.
