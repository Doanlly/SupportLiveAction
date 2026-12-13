# Mapping SDD + mã nguồn Kotlin (+ test code) → dòng test case (SWE.4, LiveApp)

Spec này định nghĩa rule để **thiết kế từng dòng test case** (một phần tử của `rows[]` trong rows JSON; được `build_testcases.py` kết xuất thành Markdown `LD_SWE4_UnitTestcase_<Component>.md`).

- **Input** = SDD (`docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md`) + mã Kotlin `src/<module>/src/main/kotlin/**` (+ test code JUnit 5/MockK nếu đã có → *mapping mode*).
- **Output** = một dòng cho mỗi test case. Mục tiêu: mapping **deterministic** tối đa; chỗ không deterministic 100% phải có placeholder + cờ `confidence_flag` cho reviewer (chủ dự án) và, nếu là quyết định thiết kế tự đặt, một mục `ASSUMPTION` trong QA log (`docs/SWE.4/QA/`).
- ID chuẩn của dự án: `Unit ID` / `Method ID` của SDD (`<PREFIX>_UT_nnn`, `<PREFIX>_UT_nnn_MT_nnn`), mã SRS `FR-/NFR-/BR-/AC-` (nguồn: SRS v1.0). **Không có tài liệu khách hàng** — mọi thứ truy về SDD/SRS/mã nguồn.

---

## 0. Bảng nguồn dữ liệu

| Field | Cần SDD? | Cần mã nguồn / test code? |
|---|---|---|
| Name, Feature, Test Method, Pre-Action, Action, Expected result | Không (planned mode: có) | Có |
| Description | **Có** (Signature, Method ID, section) | Có |
| Test Design Method, Test Type | **Có** (bảng Return/Post/Error, §5 range, T-STM, T-SEQ) | Có |
| Verifies, Unit ID | **Có** (`- Method ID:` / `- Unit ID:`) | Có (tên method) |
| Requirement refs (SRS) | **Có** (cột `Source reference` §2.2, dòng `Source reference` của §3.x, mô tả method) | Không |
| Tester, Reviewer | Không | Không — luôn để trống |
| Actual result, Evaluation, Tested On | Không | Không — gen-test-case ghi `Planned` (Auto) / `Manual` (Device, Manual) và để trống; **gen-test-report** điền từ JUnit XML (mục 13) |

---

## 1. Name

**Rule:** `SWUT_<methodUnderTest>_<NNN>`

- `methodUnderTest` = tên hàm Kotlin thực sự được gọi để lấy kết quả (planned mode: hàm của SDD `3.x.6.N`; mapping mode: lời gọi `sut.method(...)` **gần nhất trước assertion cuối**, kể cả đi qua helper trong file test). Không lấy từ tên test.
  - Constructor / khối `init {}` / giá trị khởi tạo → `<init>` (`SWUT_<init>_001`).
  - Thuộc tính / `Flow`/`StateFlow` property công khai → tên property (`SWUT_uiState_001`).
  - Hàm top-level → class `<File>Kt` (tên facade JVM mà Kover báo cáo), `methodUnderTest` = tên hàm.
  - Extension function → tên hàm (không kèm receiver).
- `NNN`: đếm theo từng `methodUnderTest` (không theo class), thứ tự xuất hiện, `001`, `002`, … Nếu hai class cùng có hàm trùng tên (vd `onCleared`), đánh số **liên tục trên toàn component** để `Name` luôn duy nhất.
- Tên hàm test Kotlin = `<methodUnderTest>_<NNN>` (`<init>` → `init`). Với test hiện có (mapping mode) dùng `test_ref`.
- ID gốc trong comment (TC ID cũ) **không** dùng làm Name — giữ làm reference trong Description.

---

## 2. Description

Khối có cấu trúc, mỗi khối bắt đầu `● `, item con thụt 3 space + `- `:

```
● Test target:
   - Method: <SUT class>.<methodUnderTest>(<signature Kotlin theo SDD>): <return type>
   - Method ID: <Method ID của SDD>
     (SDD <unit section> <Unit name> > <method section> <methodUnderTest>)
   - Source: <SRS IDs / TC ID gốc / SDD row đã dùng>
● Objective:
   - Verify <methodUnderTest> <result> when <condition>.
● Input (method parameter):
   - <param> = <value>                      (không có → "- (none)")
● Pre-condition (held state read by the method, not a parameter):
   - <state / fake / virtual time mà method đọc>   (không có → "- (none)")
● Output:
   - Return value = <expected>              (Unit → "- (none - void method)"; Flow → "Emissions = [...]")
● Post-condition:
   - <side effect được assert: gọi dependency, state đổi/không đổi, `UiEffect` một-lần được phát ra …>   (không có → "- (none)")
```

- Dòng `Method` lấy từ Signature của SDD; dòng `(SDD …)` dùng section number thật (nơi giữ trace tới SDD vì cột Verifies chỉ còn Method ID).
- Hàm không có trong SDD 3.x.6 (constructor, hàm bổ sung): `Method ID: [SDD-ID chưa cập nhật cho method này]` + `Mandatory-review` (software unit); non-software-unit: `Method ID: -`.
- Câu `Objective` — nguồn: KDoc `Condition:`/`Expectation:` phía trên `@Test` (ưu tiên) hoặc `@DisplayName`, hoặc tách tên test `<method>_<condition>_<result>` theo `_`; không được → `<NEED MANUAL DESCRIPTION>` + cờ. **Không tự suy đoán.**
- Input/Pre-condition/Output/Post-condition tóm tắt đúng Pre-Action, Action, Expected result — không thêm điều test không set/assert.

---

## 3. Feature

Tên class chứa hàm được test (không phải class Test). Planned mode: class của SDD §3.x / class nguồn. Mapping mode: type của instance trong test (`private lateinit var sut: X`, `val sut = X(...)`). Đối chiếu với unit map của SDD:

- Có → **software unit**; không có → **non-software-unit** (hợp lệ, không cờ).
- Chỉ cờ "Feature không tồn tại trong SDD" khi class có vẻ là unit bị đổi tên/di chuyển.

---

## 4. Test Design Method (TDM)

Kiểm theo thứ tự, **dừng ngay khi khớp**:

| Bước | Điều kiện | TDM |
|---|---|---|
| 1 | Input = `0`, `-1`, `""`, `emptyList()`, `null`, `MAX/MIN`, phần tử đầu/cuối, **hoặc sát một ngưỡng** (`<, <=, >, >=, ==, in a..b, coerceIn, require(...)`) tìm được trong mã của hàm; hoặc biên của range trong SDD §5 Data Dictionary; với mock/fake: giá trị cấp cho phép so sánh đó | **Boundary Value Analysis** |
| 2 | Test dùng `throws`/`coEvery {...} throws` với exception **không** nằm trong bảng Error handling của SDD cho hàm này; hoặc tên/comment chứa từ khóa lỗi bất thường/ghép thời gian: `race`, `concurrent`, `duplicate`, `timeout`, `debounce`, `window`, `ordering`, `cancel`, `reentrancy` | **Error Guessing** |
| 3 | Test điều khiển **một transition của bảng T-STM** trong SDD (Event/Trigger + Guard → To State + Action) và assert state/action; hoặc event không hợp lệ ở một state | **State Transition Analysis** |
| 4 (chỉ software unit) | Điều kiện + kết quả của test khớp verbatim một dòng của bảng Return value / Post-conditions / Error handling / Algorithm / T-SEQ fragment của SDD cho hàm này | **Requirements Analysis** |
| 5 | Còn lại — giá trị đại diện cho nhóm SDD không liệt kê chi tiết (+ cờ `MED` nếu là software unit) | **Equivalence Class Analysis** |

> Bước 3→4 buộc phải đọc SDD thật (dùng `sdd_parse.py`), không suy chỉ từ code. Non-software-unit: bỏ bước 4; chỉ dùng được bước 1, 2, 5 (và 3 nếu class có `enum`/`sealed` state machine rõ ràng trong code → ghi `MED`).

---

## 5. Test Type

Suy từ TDM, cộng 3 kiểu "override" theo thứ được đo:

| TDM | Test Type |
|---|---|
| Boundary Value Analysis | Boundary Values Test |
| Equivalence Class Analysis | Equivalence Test |
| Error Guessing | Fault Injection Test; **Concurrency/Timing Test** nếu lý do là thứ tự/thời gian/hủy coroutine |
| State Transition Analysis | State Transition Test |
| Requirements Analysis + kết quả mong đợi là **lỗi/từ chối** (enum chứa FAIL/ERROR/INVALID, exception được assert) | Fault Injection Test |
| Requirements Analysis + kết quả bình thường | Functional Test |

Override (kết hợp với mọi TDM):
- **Resource Usage Test** — assertion chính đo thời gian/bộ nhớ/allocation (`System.nanoTime()`, p95, kích thước hàng đợi). Ví dụ NFR-PERF-001 phần matcher.
- **Accuracy Test** — assertion chính là recall/precision/F1 trên corpus (NFR-ACC-001).
- **Concurrency/Timing Test** — assertion chính là thứ tự emission/độ trễ **ảo** (`advanceTimeBy`, Turbine).

`Common Cause Test` không dùng (chỉ gán tay).

---

## 6. Test Method

| Giá trị | Ý nghĩa |
|---|---|
| `Auto` | `@Test`/`@ParameterizedTest` trong `src/<module>/src/test/kotlin` (JVM, JUnit 5; hoặc JUnit 4 qua vintage cho Robolectric/Compose) — chạy bằng `gradlew :<module>:test` |
| `Device` | Instrumentation test (`src/<module>/src/androidTest/kotlin`) cần thiết bị/emulator — chạy tay, kết quả ghi vào `_work/..._manual_results.json`. Dùng cho NFR-PERF-001 (độ trễ thật), NFR-REL-001/002, NFR-BAT-001, NFR-THERM-001, FGS thật |
| `Manual` | Kiểm tra bằng mắt/checklist (NFR-OEM-001 S09, NFR-A11Y-001 TalkBack…) — không có mã test |

Row `Device`/`Manual` luôn có `evaluation = "Manual"` cho tới khi chủ dự án ghi kết quả; cờ `MED: device/instrumentation test`.

---

## 7. Verifies / Unit ID / Requirement refs

- **Software unit** — `verifies` = **Method ID** nguyên văn từ `- Method ID:` của mục `3.x.6.N` (vd `LD_MATCH_UT_001_MT_001`); `unit_id` = `- Unit ID:`. Không tìm thấy (constructor, hàm bổ sung) → `[SDD-ID chưa cập nhật cho method này]` + `Mandatory-review`. Không bịa ID.
- **Non-software-unit** — `verifies` = `""`, `unit_id` = `""`; không placeholder, không `Mandatory-review` vì lý do này (flag `MED: non-software-unit - derived from source code only`).
- **`requirement_refs`** — danh sách mã SRS (`FR-LIVE-005`, `BR-007`, `NFR-PERF-001`, `AC-LIVE-006` …) lấy từ SDD (cột `Source reference`, dòng `Source reference` của unit, mô tả method, ghi chú row) — chỉ mã **thật có trong SDD/SRS**. Non-software-unit: lấy từ KDoc/`@see` của mã nguồn nếu có, nếu không `[]` và flag `MED`.
- `trace` — khóa fingerprint: `sdd:<Unit>.<method>`, `src:<Class>.<method>`, `test:<TestClass>.<fn>`.

---

## 8. Pre-Action

Các dòng `every { … } returns/throws …` / `coEvery { … }` / fake / `TestClock` / dispatcher đặt **trước** lời gọi hàm, cộng setup trong `@BeforeEach` mà test thực sự dùng.

- Đánh số `1.`, `2.` … theo thứ tự thực hiện (setup chung trước):
  - Mock: `Mock <dep>.<method>(<args>) to return/throw <value>` (suspend: ghi rõ `(suspend)`).
  - Fake: `FakeAsrEngine emits partial("…") then final("…")`; `TestClock at 0 ms`; `dispatcher = StandardTestDispatcher(testScheduler)`; `Room in-memory database with <seed rows>`.
  - Đối tượng thật / SUT: `sut = X(dep1, dep2, clock)`.
- Chỉ ghi bước **thực sự thực hiện**. **Cấm** dòng "không làm gì" (`No state change before the call …`) — script từ chối.
- Không có gì → `No pre-condition required.`

## 9. Test Steps.Action

```
1. Set input data:
   - <param> = <value>
2. Call <sutInstance>.<methodUnderTest>(<args>).
```
Không tham số → chỉ `1. Call …`. Test điều khiển thời gian/callback sau lời gọi → thêm bước: `3. Advance virtual time by 300 ms (advanceTimeBy(300)).` / `3. FakeAsrEngine emits final("…").` / `3. Collect uiState with Turbine.`

## 10. Test Steps.Expected result

Mỗi assertion một dòng đánh số, theo thứ tự assertion:

| Assertion pattern | Dòng kết quả |
|---|---|
| `assertEquals(expected, actual)` / `assertSame` | `Return value of <method>(<args>) = <expected>` (Flow: `Emissions of <flow> = <expected>`) |
| `assertNull(x)` / `assertNotNull(x)` | `<target> = null` / `<target> is not null` |
| `assertNotEquals(a, b)` | `<b> != <a>` |
| `assertTrue(cond)` / `assertFalse(cond)` | `<cond> is true` / `<cond> is false` (có message → `= true/false (<message>)`) |
| `assertThrows<X> { … }` / `assertFailsWith<X>` | `<method>(<args>) throws <X>` |
| `verify { mock.m(args) }` / `coVerify { … }` | `<mock>.<m>(<args>) is invoked` |
| `verify(exactly = 0) { … }` | `<mock>.<m>(<args>) is NOT invoked (exactly = 0)` |
| `verify(exactly = n) { … }` | `<mock>.<m>(<args>) is invoked exactly n time(s)` |
| `confirmVerified(mock)` | `No other interactions with <mock>` |
| Turbine `awaitItem()` | `Emission n of <flow> = <value>` |
| Turbine `expectNoEvents()` | `<flow> emits nothing (until <virtual time>)` |
| Turbine `awaitComplete()` / `awaitError()` | `<flow> completes` / `<flow> fails with <X>` |
| `advanceTimeBy(t)` + assert | gộp vào dòng của assertion: `… after t ms virtual time` |
| p95 / recall / precision | `p95 duration of <method> <= <budget> ms` / `recall >= <x> and precision >= <y> on corpus <name>` |

---

## 11. Tester / Reviewer / Tested On

- `Tester`, `Reviewer`: **luôn để trống** (người thật điền).
- `Tested On`: gen-test-case để trống; **gen-test-report** điền ngày chạy (`timestamp` của JUnit XML, ISO `YYYY-MM-DD`) khi row có kết quả thật; row `Planned`/`Manual` → trống.

## 12. Confidence/Flag

- `HIGH` — mọi field suy ra deterministic.
- `MED: <lý do>` — dùng nhánh fallback: TDM bước 5 (software unit), methodUnderTest suy từ assertion, SDD chỉ có văn xuôi (không có bảng), planned row (`test code pending`), non-software-unit, Device/Manual.
- `Mandatory-review: <lý do>` — placeholder Description/Verifies, constructor của software unit, hàm không có trong SDD, `<NEED MANUAL DESCRIPTION>`.
- Nhiều lý do → ngăn bằng `;` trong một ô. Cờ chỉ nằm trong rows JSON + phần "Review flags" của Markdown.
- Không tự bịa nội dung khi thiếu thông tin: placeholder + cờ + (nếu là lựa chọn thiết kế) `ASSUMPTION` trong QA log.

## 13. Actual result / Evaluation (do gen-test-report điền)

**Nguồn:** JUnit XML do Gradle sinh `src/<module>/build/test-results/<task>/TEST-<FQCN>.xml` (`<task>` = `test` hoặc `testDebugUnitTest`). Join row ↔ testcase (`ld_common.find_testcases`): class `<Feature>Test` (hoặc class của `test_ref`), và testcase có tên chuẩn hóa (bỏ `()`) bằng `<method>_<NNN>`, **hoặc** chứa token `SWUT_<method>_<NNN>` (đặt trong `@DisplayName` / `@ParameterizedTest(name = …)`). Một row có thể ứng với nhiều lần gọi (parameterized) — gộp: có `failure/error` → Fail; có `skipped` → Blocked; còn lại Pass. Không có testcase → `Planned`. **Không bao giờ** điền Pass/Actual result khi chưa có evidence.

| Kết quả | Evaluation |
|---|---|
| mọi `<testcase>` sạch | `Pass` |
| có `<failure>`/`<error>` | `Fail` |
| có `<skipped>` (`@Disabled`, `Assumptions`) | `Blocked` |
| chưa có test / bị bỏ (3-retry) | `Planned` |
| `Device`/`Manual` chưa có kết quả tay | `Manual` (có kết quả trong `manual_results.json` → `Pass`/`Fail`) |

`Test Steps.Actual result`:

```
Result:
1. <kết quả thực tế dòng Expected 1 (Pass) | "Test failed: <message>" (Fail) | "Test skipped (@Disabled) - not executed" (Blocked)>
Evidence: <đường dẫn XML (tính từ workspace root)> (testcase "<tên>", time <t>s[; HTML <đường dẫn> line <n>])
```
