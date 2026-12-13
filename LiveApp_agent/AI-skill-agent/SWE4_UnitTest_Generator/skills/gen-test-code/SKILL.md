---
name: gen-test-code
description: Hiện thực các test case do gen-test-case thiết kế thành test Kotlin (JUnit 5 + MockK + Turbine + coroutines-test; Robolectric/Compose chỉ khi cần), chạy bằng Gradle nếu có (hoặc verify tĩnh + bàn giao MANUAL), giới hạn báo cáo Kover vào các class được test
---

## Usage

Dùng khi cần **hiện thực và (nếu có Gradle) chạy** các unit test mà `gen-test-case` đã thiết kế cho một component LiveApp.

**Vị trí pipeline: `gen-test-case` -> `gen-test-code` -> `gen-test-report`.** Skill này tiêu thụ rows JSON của skill trước:

| Vai trò | Đường dẫn | Ghi chú |
|---|---|---|
| Test case rows (spec đóng) | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_rows.json` | Nguồn sự thật duy nhất cho việc viết test nào. |
| Rows obsolete (incremental) | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_obsolete.json` | Row mà `gen-test-case` đã bỏ; `@Test` tương ứng bị comment-out (bước 1). |
| Test-case spec (bản đọc) | `docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<Component>.md` | Chỉ đọc — không bao giờ sửa. |
| Production source | `src/<module>/src/main/kotlin/**/*.kt` | Code mà test kiểm thử (SUT và dependency). |
| Test code (OUTPUT của skill này) | `src/<module>/src/test/kotlin/<package SUT>/<SUTClass>Test.kt` | Phản chiếu package của SUT. JUnit 5. |
| Instrumentation test (row `Device`) | `src/<module>/src/androidTest/kotlin/...` | Chỉ **viết**, không chạy (cần thiết bị); kết quả do chủ dự án ghi tay. |
| Kover scoping file (OUTPUT) | `src/<module>/kover-exclude.txt` | Sinh bởi `scan_source.py --write-kover-exclude` (bước 5); build script của module đọc file này. |
| Hướng dẫn | `skills/gen-test-code/guidelines/UNIT_TEST_GUIDEBOOK.md`, `guidelines/kover-config.gradle.kts`, `references/livedirector-test-guidance.md` | Pattern viết test + đặc thù LiveApp. |

**CHỈ sinh các test case mà `gen-test-case` đã thiết kế**: một row = đúng một test (hàm `@Test`; hoặc một `@ParameterizedTest` khi các row-biên cùng công thức được gộp **chỉ khi** mỗi row vẫn có ID riêng trong `@DisplayName`/tên — mặc định mỗi row một hàm). Không tự thiết kế thêm test, không thêm test "cho đủ coverage", không viết test cho class không nằm trong spec.

## Environment (kiểm một lần, trước Step 1) — hai chế độ

```
py -I -c "import shutil,sys; print('java', bool(shutil.which('java')))"
Test-Path src\<module>\build.gradle.kts ; Test-Path .\gradlew.bat
```

| Chế độ | Điều kiện | Hành vi |
|---|---|---|
| **RUN** | Có `gradlew.bat` (hoặc `gradle`) ở workspace root VÀ JDK 17+ và module `src/<module>` có `build.gradle(.kts)` | Viết test → chạy `.\gradlew.bat :<module>:test` → Kover → số liệu thật. |
| **STATIC (hand-over)** | Thiếu một trong các điều kiện trên | Viết test → `verify_tests_static.py` → ghi hướng dẫn chạy tay. **Không** nói là đã chạy; mọi row Auto vẫn `Planned`; báo cáo cuối ghi `NOT EXECUTED - MANUAL HAND-OVER`. Thêm `A-003`/`Q-001` vào QA log nếu chưa có. |

Chạy Gradle là **TÙY CHỌN**. Quyết định chế độ được ghi ở đầu báo cáo cuối của skill.

**Cấu hình Gradle của module (kiểm nếu RUN mode):** `src/<module>/build.gradle.kts` phải có: `testImplementation` JUnit Jupiter (+ `junit-jupiter-params`), MockK, Turbine, `kotlinx-coroutines-test`; `tasks.withType<Test> { useJUnitPlatform() }`; plugin Kover (`org.jetbrains.kotlinx.kover`) và khối `kover { reports { filters { excludes { classes(...) } } } }` đọc `kover-exclude.txt`; nếu có test Robolectric/Compose thì `junit-vintage-engine` + `testOptions.unitTests { isIncludeAndroidResources = true; isReturnDefaultValues = true }`. Nếu thiếu → áp snippet `guidelines/kover-config.gradle.kts` vào `build.gradle.kts` của module (hành động được duyệt trước, không phải sửa logic production) và ghi `A-nnn` nếu phải chọn phiên bản thư viện. Phiên bản thư viện/`libs.versions.toml`: dùng mục có sẵn của dự án; không tự thêm repository.

## ⚠️ Quy tắc 3-Retry (QUAN TRỌNG NHẤT — không ngoại lệ)

**Đây là quy tắc quan trọng nhất của skill và đứng trước mọi chỉ dẫn khác.**

Với **mỗi lỗi** một test gây ra, được thử lại **tối đa 3 lần** (sửa lỗi, chạy lại test). Nếu sau **3 lần retry** lỗi vẫn chưa hết, **dừng làm test đó ngay và bỏ qua nó**.

**Không bao giờ**:

- Retry cùng một lỗi quá 3 lần trên một test.
- Cố đấm một test cứng đầu với hy vọng cuối cùng nó chạy.
- Để một test chặn phần còn lại của suite hoặc mục tiêu coverage.

**Vì sao:** mục tiêu là coverage trên các class được test, không phải hoàn hảo từng test. Công sức đổ vào một test cứng đầu là công sức bị lấy khỏi nhiều row khác chưa hiện thực.

**Nếu một cách sửa sinh ra lỗi mới, khác**, nó tính là lỗi mới và có 3 lần retry riêng — nhưng chỉ khi test đang thực sự tiến gần đến xanh (mỗi lần retry phải gần pass hơn, không chỉ đổi lỗi này lấy lỗi khác).

**Khi phải bỏ qua một test**, làm đúng như sau:

1. Comment-out test (hoặc xóa test vừa viết) kèm ghi chú ngắn: `// SKIPPED: <SWUT_..._NNN>: <lý do>` (token ID row có trong marker để script nhận ra).
2. Sang test/method/class tiếp theo — không dây dưa.
3. Chỉ quay lại test bị bỏ nếu, sau khi xong mọi thứ khác, coverage vẫn dưới ngưỡng **và** test bị bỏ là mảnh còn thiếu.

Mọi test bị bỏ theo quy tắc này phải liệt kê trong báo cáo cuối. Ở STATIC mode "retry" áp dụng cho lỗi của `verify_tests_static.py` (3 lần sửa mỗi lỗi) và lỗi biên dịch bạn nhận ra khi đọc lại.

## Thực thi tự chủ (BẮT BUỘC)

Chạy toàn bộ skill từ đầu đến cuối không dừng chờ xác nhận:

- KHÔNG xin phép trước khi ghi file test, chạy lệnh `gradlew`, hay chuyển bước/method — thực hiện trực tiếp.
- KHÔNG dừng sau một method/một bước để hỏi ("tiếp tục nhé?", "trông ổn chưa?"). Tự động đi qua Steps 1–6 tới khi toàn bộ suite xanh và coverage được kiểm (RUN), hoặc tới khi `verify_tests_static.py` PASS (STATIC).
- Khi coverage dưới ngưỡng, quay lại các row bị bỏ/fail và hiện thực chúng (vẫn bị quy tắc 3-Retry ràng buộc). Tập row là danh sách ĐÓNG: KHÔNG viết test cho class/method không có trong spec.
- "Chạy test", "sinh coverage", "tạo/sửa file test" là hành động được duyệt trước; chỉ dừng cho hành động thực sự phá hủy hoặc ngoài phạm vi (xóa hẳn file test, sửa logic production hơn mức cần để test được).

## Steps

### 1. Nạp test case do gen-test-case thiết kế (spec đóng)

- Đọc rows JSON (`rows`), đối chiếu với `.md`: cùng số row, cùng `name` theo cùng thứ tự (Markdown là render của JSON; JSON là spec).
- Mỗi row lấy: `name` (`SWUT_<method>_<NNN>` / `SWUT_<init>_<NNN>`), `feature` (class SUT, vd `ForbiddenPhraseMatcher`), `unit_id`, `verifies` (Method ID), `requirement_refs`, `test_method`, `pre_action`, `action`, `expected_result`, `description`.
- Gom row theo `feature` → một lớp test cho mỗi class SUT tại `src/<module>/src/test/kotlin/<package SUT>/<SUTClass>Test.kt` (cùng package với SUT dưới `src/main/kotlin`). Row `test_method = Device` → `src/<module>/src/androidTest/kotlin/<package SUT>/<SUTClass><Topic>DeviceTest.kt`; row `Manual` → không có mã test (chỉ liệt kê trong bàn giao).
- **Tập class SUT** = các giá trị `feature` riêng biệt. Dùng để giới hạn Kover ở bước 5.
- Số row `N` = tổng số test kỳ vọng.
- Thiếu rows JSON, hoặc `.md` và JSON không khớp → dừng và (chạy lại) `gen-test-case` trước. KHÔNG tự suy test case từ SDD hay mã nguồn.
- **Row → hàm test**: row có `test_ref` (`<TestClass>.<kotlinMethod>`, do mapping mode đặt cho test sẵn có) LÀ method đã có — giữ class, tên, vị trí, không tạo bản sao thứ hai dưới tên suy ra. Row không có `test_ref` dùng tên suy ra (bước 2b) trong `<feature>Test`.
- **Work set** — các row được hiện thực/cập nhật ở lần này:
  - row có `change_status` `new` hoặc `changed`;
  - row không có `change_status` (rows JSON cũ) → mọi row (full run);
  - row `unchanged` mà hàm test bị thiếu trong code (xóa tay, hoặc bị bỏ ở lần trước).
  Row `unchanged` mà hàm test còn tồn tại KHÔNG bị viết lại — chỉ chạy lại ở bước 4 làm regression.
- **Row obsolete** (`_obsolete.json`, nếu có): comment-out từng `@Test` tương ứng (theo `test_ref`, không thì tên suy ra) bằng `// OBSOLETE: <obsolete_reason> (gen-test-case <date>)`. Không bao giờ xóa — chủ dự án quyết. Liệt kê trong báo cáo cuối.
- `@Test` không khớp row nào và không khớp row obsolete nào KHÔNG bị đụng — liệt kê trong báo cáo cuối.

### 2. Viết test từng class một (QUAN TRỌNG — workflow bắt buộc)

Với mỗi class SUT có row trong work set (thứ tự = thứ tự xuất hiện đầu tiên của `feature` trong JSON):

**a. Chọn class SUT kế tiếp** (vd `ForbiddenPhraseMatcher`). Đọc nguồn của nó và các dependency để biết kiểu thật (suspend? Flow? object? Android API?). `scan_source.py <Component>` đã cho stack hint.

**b. Hiện thực ĐÚNG các row work-set của class này, một test mỗi row** — không hơn, không kém:

- Tên hàm: bỏ tiền tố `SWUT_` — `SWUT_findMatches_004` → `findMatches_004`; `SWUT_<init>_001` → `init_001`. Row có `test_ref`: giữ tên/class có sẵn; chỉ cập nhật thân nếu không còn khớp row.
- KDoc (tag traceability bắt buộc — `verify_tests_static.py` kiểm):
  ```
  ID: SWUT_<method>_<NNN>
  Unit ID: <unit_id>                    (bỏ qua với non-software-unit)
  Method ID: <verifies>                  (bỏ qua nếu verifies rỗng/placeholder)
  Requirement: FR-LIVE-005, BR-006       (mọi mã trong requirement_refs)
  Condition: ...  /  Expectation: ...    (từ ● Objective + expected_result)
  ```
  `@DisplayName("SWUT_<method>_<NNN> - <Expectation>")` để join với JUnit XML (bên cạnh tên hàm).
- `pre_action` → Arrange (mock/fake, SUT construct, `TestClock`, dispatcher), `action` → Act (input + lời gọi), `expected_result` → Assert (một assertion cho mỗi dòng). Mọi câu trong `expected_result` phải được assert, kể cả "is NOT invoked" (`verify(exactly = 0)`/`coVerify(exactly = 0)`), "emits nothing" (`expectNoEvents()`).
- Công cụ theo bảng:

  | Thấy trong SUT/row | Dùng |
  |---|---|
  | class/hàm thuần | JUnit 5 (`org.junit.jupiter.api.Assertions.*`, hoặc `kotlin.test` — chọn một kiểu cho cả module) |
  | `suspend fun` | `runTest { ... }` (kotlinx-coroutines-test) |
  | `Flow`/`StateFlow`/`SharedFlow` | Turbine `flow.test { awaitItem() ... }` trong `runTest` |
  | có `delay`/`withTimeout`/cửa sổ thời gian/debounce | `StandardTestDispatcher(testScheduler)` + `advanceTimeBy`/`advanceUntilIdle`/`runCurrent`; `TestClock` cho `Clock` tự định nghĩa |
  | `Dispatchers.Main` (ViewModel) | `MainDispatcherExtension` (JUnit 5) |
  | dependency interface/class | MockK `mockk<T>()` / `mockk(relaxed = true)` có chọn lọc; ưu tiên **fake** thủ công (`FakeAsrEngine`, `FakeClock`, `InMemoryXRepository`) khi mock làm test dài/mong manh |
  | Room DAO/Database | Room in-memory + Robolectric (`// JUNIT4-ROBOLECTRIC`) — chỉ khi cần SQL thật |
  | `Context`/`Intent`/`SharedPreferences`/Android API | Robolectric (`// JUNIT4-ROBOLECTRIC`) hoặc bọc interface rồi fake |
  | `@Composable` (module `ui`) | `createComposeRule()` + Robolectric (`// JUNIT4-ROBOLECTRIC`) |
  | `Accuracy Test` / `Resource Usage Test` | Harness trong `references/livedirector-test-guidance.md` |

- Pattern chi tiết theo `guidelines/UNIT_TEST_GUIDEBOOK.md`. **Cấm** (script chặn): Mockito/PowerMock, `Thread.sleep`, `runBlocking`, `GlobalScope`, `org.junit.Test` (JUnit 4) trong test thuần (chỉ cho phép trong class đánh dấu `// JUNIT4-ROBOLECTRIC`).

```kotlin
package app.livedirector.matcher.domain

class ForbiddenPhraseMatcherTest {

    private lateinit var sut: ForbiddenPhraseMatcher

    // === findMatches() tests ===

    /**
     * ID: SWUT_findMatches_001
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Requirement: FR-LIVE-005, BR-006
     * Condition: transcript is blank or punctuation only
     * Expectation: returns an empty list
     */
    @Test
    @DisplayName("SWUT_findMatches_001 - blank transcript returns no match")
    fun findMatches_001() {
        // Arrange - matcher built with one entry (pre_action)
        sut = ForbiddenPhraseMatcher(listOf(entry("E-001", "chữa khỏi hoàn toàn", severity = 3)))
        // Act - sut.findMatches("")
        val result = sut.findMatches("")
        // Assert - empty list
        assertTrue(result.isEmpty())
    }
}
```

**c. Chạy chỉ các test này** để kiểm chúng pass (RUN mode):

```
.\gradlew.bat :<module>:test --tests "<package SUT>.<SUTClass>Test"
```

(`<package SUT>` lấy từ vị trí class dưới `src/main/kotlin` — vd `app.livedirector.matcher.domain.ForbiddenPhraseMatcherTest`; không hardcode cho component khác. Module Android library: task là `:<module>:testDebugUnitTest`; module JVM thuần Kotlin: `:<module>:test`. Dùng `--console=plain` và đọc tóm tắt cuối.)

**d. Xác nhận TẤT CẢ pass** trước khi sang class kế tiếp (RUN). STATIC mode: chạy `verify_tests_static.py` sau mỗi vài class (bước 3).
**e. Nếu có test fail, sửa ngay** — không tiếp tục cho đến khi xanh, **trừ khi chạm quy tắc 3-Retry (bắt buộc): khi đó bỏ row (comment-out với `// SKIPPED: <SWUT_..._NNN>: <lý do>`) và đi tiếp**.
**f. Sang class SUT kế tiếp** và lặp từ (a).

**g. Row `Device`**: viết file `androidTest` (AndroidJUnit4 + `LatencyProbe`/`Instrumentation`), **không chạy**; `verify_tests_static.py` chỉ WARN nếu file chưa tồn tại. Ghi hướng dẫn chạy (`.\gradlew.bat :<module>:connectedDebugAndroidTest --tests "..."`) vào phần bàn giao của báo cáo.

### 3. Verify tĩnh (luôn chạy — bắt buộc ở STATIC mode, bổ sung ở RUN mode)

```
py -I skills\gen-test-code\scripts\verify_tests_static.py <Component> [--root <workspace>] [--json <findings.json>]
```

Kiểm không cần Gradle: mỗi row Auto có test (hoặc marker `// SKIPPED:`/`// OBSOLETE:`); mỗi test có đủ tag KDoc `ID:`/`Unit ID:`/`Method ID:`/mã SRS; có assertion; không có cấu trúc bị cấm (Mockito/PowerMock, `Thread.sleep`, `runBlocking`, `GlobalScope`, JUnit 4 trong test thuần); không trùng row. WARN: `@Test` không khớp row, `@Disabled`, androidTest chưa viết. `RESULT: PASS` bắt buộc trước khi sang bước 4. Lỗi → sửa test (3-Retry).

### 4. Chạy toàn bộ suite để kiểm cuối (RUN mode)

```
.\gradlew.bat :<module>:test --console=plain
```

- Suite phải có đúng một test cho mỗi row Auto (row bị bỏ đã comment-out). Đối chiếu số `@Test` đang active với số row Auto trước khi đi tiếp (với `@ParameterizedTest`, đếm theo row).
- Luôn chạy TOÀN BỘ suite, kể cả incremental: đây là kiểm regression cho row `unchanged`.
- Test của row `unchanged` mà giờ fail là **regression**, không phải work-set: thay đổi production đã làm hỏng nó, hoặc thay đổi lẽ ra phải ảnh hưởng row mà fingerprint/trace bỏ sót. Không viết lại cho pass (row là spec đóng). Báo cáo kèm thông báo lỗi và đề xuất chạy lại `gen-test-case` full cho unit đó. Chỉ cho phép sửa lỗi biên dịch thuần (vd đổi tên tham số constructor) mà giữ nguyên assertion, bị 3-Retry ràng buộc.
- Kết quả: `src/<module>/build/test-results/<task>/TEST-*.xml` (+ HTML `build/reports/tests/<task>/`). Đây là evidence của `gen-test-report`. Không xóa.

### 5. Giới hạn báo cáo Kover vào các class được test, rồi sinh coverage (RUN mode)

Ngưỡng coverage áp dụng cho các class được test (tập SUT từ spec). Vì `gen-test-case` thiết kế test cho TOÀN BỘ class production — software unit lẫn non-software-unit — nên tập SUT thực tế gần như mọi class production; tập bị loại chỉ gồm thứ không có row (code sinh, class không logic).

1. `py -I skills\gen-test-case\scripts\scan_source.py <Component> --write-kover-exclude` — ghi `src/<module>/kover-exclude.txt`: header + mỗi dòng một class bị loại (`<fqcn>` và `<fqcn>$*`), tức `Excluded = mọi class production − tập SUT`.
2. KHÔNG sửa tay snippet Gradle đã áp; `kover-exclude.txt` là cơ chế scoping duy nhất (xem `guidelines/kover-config.gradle.kts`).
3. Sinh báo cáo:
   ```
   .\gradlew.bat :<module>:koverXmlReport :<module>:koverHtmlReport --console=plain
   ```
   (Tên task Kover thay đổi theo phiên bản/Android variant: `koverXmlReportDebug`… — xác nhận bằng `.\gradlew.bat :<module>:tasks --all | findstr kover`; ghi tên đúng vào `A-nnn` nếu khác. Nếu `--continue` đã dùng ở bước 4, chạy Kover sau khi test xanh.)
4. Xác nhận `build/reports/kover/report.xml` (hoặc `reportDebug.xml`) chỉ liệt kê đúng các class SUT — không thừa, không thiếu. Có class không-SUT xuất hiện → sửa `kover-exclude.txt` rồi chạy lại.
5. Xác nhận ngưỡng LINE >= 90 % / BRANCH >= 80 % (A-002) trên các class SUT. Dưới ngưỡng: hành động DUY NHẤT được phép là làm lại các row bị bỏ/fail ở bước 2 (vẫn 3-Retry). KHÔNG tạo test cho class/method không có trong spec.

Nếu test fail ở bất kỳ bước nào, đọc `build/reports/tests/<task>/index.html` hoặc XML để lấy chi tiết lỗi.

### 6. Làm mới phần test của fingerprint baseline

Nếu `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_fingerprint.json` tồn tại, hash lại test code mà skill vừa ghi để lần `gen-test-case` sau không báo nó là thay đổi:

```
py -I skills\gen-test-case\scripts\fingerprint.py refresh-tests <Component> [--root <workspace>]
```

Chỉ khóa `test:*` bị thay; hash SDD và production giữ như `gen-test-case` ghi, nên thay đổi production xảy ra giữa chừng vẫn được phát hiện lần sau.

### 7. Bàn giao (luôn có; bắt buộc ở STATIC mode)

Báo cáo cuối liệt kê: chế độ (RUN/STATIC) và lý do; work set (row `new`/`changed` đã hiện thực/cập nhật); row bị bỏ (3-Retry); test obsolete đã comment-out; regression trong row `unchanged`; `@Test` không khớp; kết quả `verify_tests_static.py`; kết quả coverage (RUN) hoặc "chưa đo (STATIC)". STATIC mode: kèm **lệnh để chủ dự án tự chạy** (`.\gradlew.bat :<module>:test`, `.\gradlew.bat :<module>:koverXmlReport`, rồi `gen-test-report`), và danh sách row Device/Manual kèm checklist/lệnh `connectedDebugAndroidTest`. Cập nhật QA log: `A-nnn` mới (vd phiên bản thư viện đã chọn), `D-nnn` cho lỗi mà test phát hiện nghi là lỗi production.

## Hard rules

- Rows (Markdown/JSON từ `gen-test-case`) là spec ĐÓNG: một row = đúng một test; số test active phải bằng số row Auto.
- Row có `test_ref` ánh xạ tới method hiện có — không nhân đôi dưới tên suy ra. Không bao giờ xóa method test; obsolete thì comment-out.
- Không viết test cho class không nằm trong cột `feature`; tập SUT chỉ lấy từ spec.
- Không sửa Markdown test case, rows JSON, hoặc SDD — chúng thuộc skill trước.
- Không sửa logic production để test pass; chỉ được tạo seam tối thiểu (interface + injection `Clock`/`CoroutineDispatcher`) khi không có cách khác, ghi `D-nnn`/`A-nnn`, và không làm đổi hành vi.
- Không bao giờ giả vờ đã chạy test. STATIC mode không ghi kết quả pass/fail.
- Chỉ scoping Kover qua `kover-exclude.txt`; báo cáo coverage phải chứa đúng các class SUT.
- Test không phụ thuộc mạng/đồng hồ thật/thiết bị: dùng fake và virtual time (dispatcher `StandardTestDispatcher`, `TestClock`).
- Text-only: không sinh sơ đồ. Nếu cần minh họa thứ tự gọi trong báo cáo, viết bảng Markdown/bước đánh số. `[DORMANT: DIAGRAM_MODE=puml]` chỉ là ghi chú.
