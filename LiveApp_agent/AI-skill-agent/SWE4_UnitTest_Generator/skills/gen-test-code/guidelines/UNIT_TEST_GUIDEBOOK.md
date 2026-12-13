# Kotlin Unit Test Guidebook (LiveApp - JUnit 5 + MockK + Turbine + coroutines-test)

Hướng dẫn viết unit test cho app "Trợ lý Đạo diễn Livestream" (Kotlin + Jetpack Compose, MVVM Clean Architecture, Hilt, Room, Coroutines/Flow). Đây là tài liệu **pattern** cho skill `gen-test-code`; phần đặc thù sản phẩm (matcher accuracy, độ trễ, ASR fake, BR-004) nằm ở `skills/gen-test-code/references/livedirector-test-guidance.md`.

Nguyên tắc nền: một row của test-case spec = một test; test mô tả hành vi (điều kiện → kết quả), không phản chiếu cài đặt; JVM thuần trước, Robolectric chỉ khi Android framework không tránh được; **thời gian là ảo** (không `Thread.sleep`), **bất đồng bộ qua `runTest`** (không `runBlocking`).

---

## 1. Cấu hình dự án

### 1.1 Mẫu lớp test (JUnit 5)

```kotlin
package app.livedirector.<module>.<layer>

import io.mockk.*
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.*
import org.junit.jupiter.api.*
import org.junit.jupiter.api.Assertions.*

@OptIn(ExperimentalCoroutinesApi::class)
class FooServiceTest {

    private val repo = mockk<FooRepository>()
    private lateinit var sut: FooService

    @BeforeEach
    fun setUp() {
        sut = FooService(repo)
    }

    @AfterEach
    fun tearDown() {
        unmockkAll()        // chỉ khi có mockkObject/mockkStatic/mockkConstructor
    }

    // === load() tests ===

    /**
     * ID: SWUT_load_001
     * Unit ID: LD_FOO_UT_001
     * Method ID: LD_FOO_UT_001_MT_002
     * Requirement: FR-XXX-001
     * Condition: repository returns one item
     * Expectation: load() returns that item
     */
    @Test
    @DisplayName("SWUT_load_001 - returns the repository item")
    fun load_001() = runTest {
        // Arrange - pre_action
        coEvery { repo.fetch() } returns listOf(Item(1))
        // Act - action
        val result = sut.load()
        // Assert - expected_result
        assertEquals(listOf(Item(1)), result)
        coVerify(exactly = 1) { repo.fetch() }
    }
}
```

- Một lớp test cho mỗi SUT class; tên `<SUTClass>Test`, cùng package với SUT.
- Tên hàm `<method>_<NNN>` (backtick-name **không dùng** — để join với XML và grep dễ). `@DisplayName("SWUT_<method>_<NNN> - ...")` giữ ID row trong báo cáo.
- Chú thích AAA (`// Arrange`, `// Act`, `// Assert`) tương ứng `pre_action`, `action`, `expected_result` của row.
- Hàm test `suspend` dùng `= runTest { ... }` (không để `runBlocking`).

### 1.2 Phụ thuộc test (module `build.gradle.kts`)

```kotlin
dependencies {
    testImplementation(platform("org.junit:junit-bom:<version>"))
    testImplementation("org.junit.jupiter:junit-jupiter")                 // api + params + engine
    testImplementation("io.mockk:mockk:<version>")
    testImplementation("app.cash.turbine:turbine:<version>")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:<version>")
    // chỉ khi module có test Robolectric / Compose UI (JUnit 4 based):
    testImplementation("org.robolectric:robolectric:<version>")
    testImplementation("androidx.compose.ui:ui-test-junit4:<version>")
    testRuntimeOnly("org.junit.vintage:junit-vintage-engine")
}
tasks.withType<Test> { useJUnitPlatform() }
```

Phiên bản lấy từ `gradle/libs.versions.toml` của dự án; không tự đoán phiên bản (ghi `A-nnn` nếu phải chọn). Xem `guidelines/kover-config.gradle.kts` cho cấu hình Kover + vintage + Android unit-test options.

### 1.3 Kover (chỉ đọc)

Phạm vi coverage do `src/<module>/kover-exclude.txt` quyết định (sinh bởi `scan_source.py --write-kover-exclude`). Không sửa snippet Gradle đã áp trong từng lần chạy; không đưa class không-SUT vào báo cáo.

---

## 2. Nguyên tắc chung

### 2.1 Cấu trúc test

- **Arrange–Act–Assert**; mỗi assertion tương ứng một dòng `expected_result` (không gộp nhiều kết quả vào một `assertTrue` mơ hồ).
- Mỗi test độc lập: không phụ thuộc thứ tự, không chia sẻ state thay đổi được giữa test (mỗi test dựng SUT mới trong `@BeforeEach`; `object`/singleton phải reset).
- `assertEquals(expected, actual)` — expected trước. Nhiều thuộc tính của một object: `assertAll(...)` hoặc so sánh `data class`.
- Ngoại lệ: `assertThrows<X> { ... }` (JUnit 5 Kotlin) hoặc `assertFailsWith<X> { ... }` (kotlin.test) — chọn một kiểu cho cả module; kiểm `message` khi message là một phần hợp đồng.
- Test lỗi dùng `coEvery { ... } throws X()` hoặc `answers { throw X() }`.

### 2.2 Quy tắc import

- JUnit 5: `org.junit.jupiter.api.*` (`Test`, `BeforeEach`, `AfterEach`, `DisplayName`, `Nested`, `Tag`, `Assertions.*`, `Assumptions.*`). `org.junit.jupiter.params.*` cho `@ParameterizedTest`.
- MockK: `io.mockk.*`. Turbine: `app.cash.turbine.test`/`turbineScope`. Coroutines: `kotlinx.coroutines.test.*`.
- **JUnit 4** (`org.junit.Test`, `RunWith`, `Rule`) chỉ trong lớp được đánh dấu `// JUNIT4-ROBOLECTRIC` (Robolectric / Compose rule). Không trộn JUnit 4 và 5 trong cùng một lớp.

### 2.3 Công cụ bị cấm (script chặn)

| Cấm | Thay bằng |
|---|---|
| Mockito, PowerMock, `Mockito.*` | MockK |
| `Thread.sleep(...)` | virtual time: `runTest` + `advanceTimeBy`/`advanceUntilIdle` |
| `runBlocking { }` | `runTest { }` |
| `GlobalScope` | inject `CoroutineScope`; trong test dùng `backgroundScope`/`TestScope` |
| Đồng hồ hệ thống (`System.currentTimeMillis()`) trong SUT mà test cần xác định thời gian | inject `Clock` (xem guidance) |
| Mạng/đĩa thật | fake/in-memory |

### 2.4 Đặt tên, KDoc, traceability

Mọi test có KDoc với tag `ID:`, `Unit ID:`, `Method ID:` (khi có), `Requirement:` (mọi mã SRS của row), `Condition:`, `Expectation:`. Tag là bằng chứng traceability cho `verify_tests_static.py`; thiếu tag = FAIL.

---

## 3. Công cụ theo loại SUT — mẫu chính

### 3.1 Hàm/class thuần (domain, mapper, matcher)

JVM thuần, không mock nếu không cần. Input là giá trị trực tiếp; dùng `@ParameterizedTest` + `@MethodSource`/`@CsvSource` cho **bảng biên** (mỗi dòng vẫn phải có ID row riêng trong `name = "SWUT_.. [{index}] {0}"` nếu gộp nhiều row — mặc định mỗi row một hàm).

```kotlin
@ParameterizedTest(name = "SWUT_normalize_00{index} [{0}] -> [{1}]")
@CsvSource("Chữa Khỏi,chua khoi", "  A  B ,a b")
fun normalize_001(input: String, expected: String) = assertEquals(expected, normalizer.normalize(input))
```

### 3.2 `suspend fun` và use case

```kotlin
@Test fun invoke_001() = runTest {
    coEvery { repo.load(id) } returns Result.success(item)
    assertEquals(Result.success(item), sut(id))
    coVerify(exactly = 1) { repo.load(id) }
}
```

- `coEvery`/`coVerify` cho `suspend`; `every`/`verify` cho hàm thường.
- `relaxed = true` chỉ cho dependency mà test không quan tâm; dependency được verify thì mock chặt.
- Hàm trả `Result<T>`/sealed: assert đúng nhánh (`assertIs<Result.Success>(r)`), không `getOrThrow()` che nhánh lỗi.

### 3.3 Flow / StateFlow / SharedFlow (Turbine)

```kotlin
@Test fun uiState_001() = runTest {
    sut.uiState.test {
        assertEquals(UiState.Idle, awaitItem())          // giá trị ban đầu của StateFlow
        sut.start()
        assertEquals(UiState.Running, awaitItem())
        cancelAndIgnoreRemainingEvents()
    }
}
```

- `StateFlow` luôn phát giá trị hiện tại trước; `SharedFlow(replay = 0)` thì không — **subscribe trước khi phát** (collect trong `test { }` trước khi gọi stimulus).
- `expectNoEvents()` cho kết luận "không phát gì (trong khoảng thời gian ảo X)".
- `awaitComplete()` / `awaitError()` cho flow hữu hạn; luôn kết thúc bằng một trong `cancelAndIgnoreRemainingEvents()`/`awaitComplete()`/`ensureAllEventsConsumed()` — mặc định Turbine fail khi còn event chưa tiêu thụ.
- Nhiều flow cùng lúc: `turbineScope { val a = f1.testIn(backgroundScope); val b = f2.testIn(backgroundScope) ... }`.
- `SharedFlow` với `Channel(UNLIMITED)`/`conflate` — assert thứ tự và số lượng emission; không assert thời điểm thật.

### 3.4 Thời gian ảo, debounce, cửa sổ dedup

```kotlin
@Test fun dedup_001() = runTest {
    val clock = TestClock(testScheduler)             // Clock đọc testScheduler.currentTime
    val sut = AlertDeduper(clock, windowMs = 10_000)
    assertTrue(sut.shouldAlert("E-001"))
    advanceTimeBy(9_999)
    assertFalse(sut.shouldAlert("E-001"))           // trong cửa sổ
    advanceTimeBy(2)
    assertTrue(sut.shouldAlert("E-001"))            // đã qua cửa sổ
}
```

- `runTest` dùng `StandardTestDispatcher` mặc định: coroutine con **không chạy** cho tới khi có suspension/`runCurrent()`/`advanceUntilIdle()`. Gọi `advanceTimeBy(t)` rồi `runCurrent()` để các coroutine tới hạn tại đúng `t` chạy (`advanceTimeBy` không chạy task đúng tại `t`).
- SUT nhận `CoroutineDispatcher` (inject, `StandardTestDispatcher(testScheduler)`), không tự tạo `Dispatchers.IO` bên trong.
- `UnconfinedTestDispatcher` chỉ khi test cần side effect đồng bộ ngay lập tức; mặc định `Standard`.

### 3.5 ViewModel (Hilt + StateFlow)

Từ vựng dự án: `UiState` (StateFlow, trạng thái màn hình) · `UiEvent` (hành động người dùng UI -> ViewModel, vào qua `onEvent(event)`) · `UiEffect` (sự kiện MỘT LẦN ViewModel -> UI: điều hướng/rung/snackbar; `Channel(BUFFERED).receiveAsFlow()`).

```kotlin
@ExtendWith(MainDispatcherExtension::class)
class LiveViewModelTest {
    @Test fun onEvent_001() = runTest {
        val vm = LiveViewModel(useCase = fakeUseCase)
        vm.uiState.test {
            skipItems(1)                                   // initial UiState
            vm.onEvent(LiveUiEvent.StartClicked)           // UiEvent: UI -> ViewModel
            assertEquals(LiveUiState.Listening, awaitItem())
        }
    }

    @Test fun onEvent_002() = runTest {
        val vm = LiveViewModel(useCase = fakeUseCaseWithSevere3())
        vm.effects.test {                                  // UiEffect: ViewModel -> UI, one-shot
            vm.onEvent(LiveUiEvent.StartClicked)
            assertEquals(LiveUiEffect.ShowOverrideDialog, awaitItem())
            cancelAndIgnoreRemainingEvents()
        }
    }
}
```

`UiEffect` là Channel: chỉ MỘT collector nhận mỗi effect — trong test, mở `effects.test { }` TRƯỚC khi gọi `onEvent`, và không collect song song bằng hai nơi.

`MainDispatcherExtension` (JUnit 5): `BeforeEachCallback { Dispatchers.setMain(StandardTestDispatcher()) }` / `AfterEachCallback { Dispatchers.resetMain() }` — cung cấp sẵn trong module `core` test fixtures hoặc tự định nghĩa một lần cho module. `viewModelScope` dùng `Dispatchers.Main` → phải set main.
Dependency của ViewModel là interface → fake/mock; **không** khởi tạo Hilt trong unit test (dựng thẳng constructor).

### 3.6 Repository + Room

- Logic repository: mock DAO (MockK) cho đường chính + lỗi.
- SQL/migration: Room in-memory + Robolectric (xem 3.8) — test DAO thật chỉ khi row cần (kiểm query, ràng buộc, migration).
- Mapper entity↔domain: JVM thuần.

### 3.7 Model / data class

Chỉ test logic thật (hàm tính toán, validation trong `init`, `copy` có ràng buộc). `data class` sinh `equals/hashCode/toString` tự động không có row (bị loại ở `scan_source.py`).

### 3.8 Robolectric (chỉ khi Android framework không tránh được)

```kotlin
// JUNIT4-ROBOLECTRIC
@RunWith(AndroidJUnit4::class)
@Config(sdk = [34])
class DictDaoTest {
    private lateinit var db: AppDatabase
    @Before fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java)
            .allowMainThreadQueries()
            .setQueryExecutor(Runnable::run)             // đồng bộ, xác định
            .setTransactionExecutor(Runnable::run)
            .build()
    }
    @After fun tearDown() = db.close()
}
```

- Cần `testOptions.unitTests { isIncludeAndroidResources = true }` và `junit-vintage-engine`. Mỗi lớp Robolectric dùng JUnit 4 hoàn toàn (không import Jupiter).
- Ưu tiên bọc API Android sau interface (`Clock`, `FileStorage`, `PermissionChecker`) rồi fake ở JVM thuần; Robolectric là lựa chọn cuối.
- `@Config(sdk = [..])` cố định để kết quả lặp lại. `ShadowLooper`/`shadowOf(Looper.getMainLooper()).idle()` thay cho `Thread.sleep`.

### 3.9 Compose UI (module `ui`)

```kotlin
// JUNIT4-ROBOLECTRIC
@RunWith(AndroidJUnit4::class)
class AlertBannerTest {
    @get:Rule val compose = createComposeRule()

    @Test fun alertBanner_001() {
        compose.setContent { AlertBanner(state = AlertUiState(severity = 3, text = "...")) }
        compose.onNodeWithText("...").assertIsDisplayed()
        compose.onNodeWithContentDescription("Cảnh báo mức 3").assertExists()
    }
}
```

- Test **composable thuần** (state vào, sự kiện ra): truyền state trực tiếp, assert `onNode...`; không chạy ViewModel/Hilt thật trong test UI-đơn vị.
- Sự kiện: `performClick()` rồi assert lambda được gọi (`var clicked = false`), hoặc `mockk<() -> Unit>(relaxed = true)` + `verify`.
- Accessibility (NFR-A11Y-001): kiểm `contentDescription`/`semantics`, kích thước cảm ứng tối thiểu nếu SDD nêu; kiểm TalkBack thật là row `Manual`.
- `compose.mainClock.autoAdvance = false` + `advanceTimeBy` khi kiểm animation/timer.

### 3.10 Services / Foreground service / Worker

- Tách logic thành class thuần (use case / controller) rồi test JVM; phần `Service` vỏ mỏng chỉ test bằng Robolectric (`Robolectric.buildService`) hoặc Device test (FGS thật, NFR-REL).
- `WorkManager`: `TestListenableWorkerBuilder`/`WorkManagerTestInitHelper` (Robolectric).

---

## 4. Bộ công cụ MockK

### 4.1 Mock, stub, verify

```kotlin
val repo = mockk<FooRepository>()
every { repo.name } returns "x"
every { repo.find(any()) } answers { Item(firstArg()) }
coEvery { repo.fetch() } returns emptyList()
coEvery { repo.save(any()) } just Runs
every { repo.find(-1) } throws IllegalArgumentException("neg")

verify(exactly = 1) { repo.find(5) }
coVerify(exactly = 0) { repo.save(any()) }       // "is NOT invoked"
verifyOrder { repo.a(); repo.b() }               // thứ tự
confirmVerified(repo)                              // không còn tương tác nào khác
```

- `slot<T>()`/`capture(slot)`: bắt đối số (callback, listener). `val slot = slot<() -> Unit>(); every { x.register(capture(slot)) } just Runs; ...; slot.captured()`.
- `spyk(real)` chỉ khi cần giữ hành vi thật một phần.
- `mockkObject(Foo)` / `mockkStatic(File::class)` / `mockkConstructor(Bar::class)`: dùng tiết kiệm; luôn `unmockkAll()`/`unmockkObject` trong `@AfterEach`. Ưu tiên inject để tránh mock static.

### 4.2 Fake thay mock

Khi mock làm test dài hoặc mô tả sai hành vi (stream, state machine): viết fake nhỏ trong `src/test/.../fakes/` (`FakeAsrEngine`, `FakeClock`/`TestClock`, `InMemoryDictRepository`). Fake được tái dùng giữa row; không đặt logic phức tạp trong fake.

### 4.3 Mẫu "không gọi" và "không phát"

- Hàm không được gọi: `verify(exactly = 0) { dep.m(any()) }`.
- Không có tương tác nào: `verify { dep wasNot Called }`.
- Flow không phát: `expectNoEvents()` trong Turbine.

---

## 5. Parameterized, nested, tag

- `@ParameterizedTest`: dùng cho bảng biên cùng công thức; `name` phải chứa token `SWUT_<method>_<NNN>` nếu một test phủ một row (join). Dùng nhiều row cho một test chỉ được phép khi spec đã gộp — xem SKILL.
- `@Nested` để nhóm theo method; join gộp nested vào class ngoài, nhưng tên hàm vẫn `<method>_<NNN>` duy nhất toàn class.
- `@Tag("slow")`/`@Tag("device")` cho phân loại; `@Disabled` **không dùng** để bỏ test (dùng comment `// SKIPPED:`) vì XML sẽ ghi `skipped` → Blocked.

---

## Phụ lục A — Lỗi thường gặp (triệu chứng → cách sửa)

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| `Dispatchers.Main` không khả dụng / `IllegalStateException: Module with the Main dispatcher had failed to initialize` | ViewModel dùng `viewModelScope` trong JVM test | Thêm `MainDispatcherExtension` (`Dispatchers.setMain`) |
| Turbine `Timeout waiting for item` / `No value produced in 3s` | Stimulus chạy trước khi subscribe; hoặc coroutine chưa được chạy vì `StandardTestDispatcher` | Subscribe (`test { }`) trước stimulus; `runCurrent()`/`advanceUntilIdle()`; kiểm `SharedFlow` replay |
| Turbine `Unconsumed events found` | Còn event chưa `awaitItem()` | `cancelAndIgnoreRemainingEvents()` hoặc consume hết; đừng bỏ qua nếu event đó là hành vi sai |
| `advanceTimeBy(t)` nhưng coroutine tới hạn đúng `t` chưa chạy | `advanceTimeBy` không chạy task tại đúng `t` | `advanceTimeBy(t); runCurrent()` hoặc `advanceTimeBy(t + 1)` |
| Test treo / `UncompletedCoroutinesError` | Coroutine vô hạn (collect liên tục) trong `runTest` | Dùng `backgroundScope.launch { }` hoặc `cancelAndIgnoreRemainingEvents()` |
| `io.mockk.MockKException: no answer found for: ...` | Thiếu `every`/`coEvery` cho lời gọi | Stub đủ hoặc `relaxed = true` cho dependency không quan tâm |
| `Verification failed: call 1 of 1: ... was not called` nhưng code gọi | `every`/`coEvery` mismatch giữa `suspend`/không-suspend, hoặc matcher không khớp kiểu (`any()` thiếu) | Dùng đúng `coVerify` cho suspend; kiểm tham số bằng `match { }` |
| Mock `object`/static rò rỉ giữa test | Không `unmockkAll` | `@AfterEach unmockkAll()` |
| `NoClassDefFoundError`/`Stub!` khi gọi Android API trong JVM test | Android framework stub | `isReturnDefaultValues = true` chỉ để qua class không quan trọng; thường nên bọc interface hoặc Robolectric |
| Room test `Cannot access database on the main thread` | In-memory DB chạy trên main | `.allowMainThreadQueries()` + executor `Runnable::run` |
| Robolectric `Resource not found` | `isIncludeAndroidResources` chưa bật | Bật trong `testOptions.unitTests` |
| `@Test` Jupiter không chạy dưới `useJUnitPlatform()` với test JUnit 4 | Thiếu vintage engine | Thêm `junit-vintage-engine` (chỉ khi có lớp JUnit 4) |
| Join row↔test thất bại (row `Planned` dù test tồn tại) | Tên hàm không phải `<method>_<NNN>` và `@DisplayName` thiếu token `SWUT_..` | Đổi tên hoặc thêm `@DisplayName("SWUT_.. - ...")` |
| Kết quả phụ thuộc thứ tự test | Object/singleton giữ state | Reset trong `@BeforeEach`/`@AfterEach` |
| Test thời gian lúc đỏ lúc xanh | Dùng thời gian thật | Inject `Clock`/dispatcher; chỉ dùng virtual time |
| Coverage Kover 0 % dù test pass | `kover-exclude.txt` loại nhầm class SUT, hoặc test chạy ở variant khác với report | Kiểm file exclude và tên task Kover (variant) |

## Phụ lục B — Checklist cho một file test mới

- [ ] Một test cho mỗi row work-set của class (không hơn, không kém); tên `<method>_<NNN>`.
- [ ] KDoc có `ID:`, `Unit ID:`, `Method ID:`, `Requirement:`, `Condition:`, `Expectation:`; `@DisplayName` có token `SWUT_..`.
- [ ] Arrange/Act/Assert khớp `pre_action`/`action`/`expected_result`; mỗi dòng expected có một assertion (kể cả "NOT invoked").
- [ ] `suspend` → `runTest`; Flow → Turbine; thời gian → virtual time; không `Thread.sleep`/`runBlocking`/`GlobalScope`.
- [ ] MockK (không Mockito); `unmockkAll()` nếu dùng static/object mock.
- [ ] JUnit 5 (JUnit 4 chỉ trong lớp `// JUNIT4-ROBOLECTRIC`).
- [ ] Không phụ thuộc mạng/đĩa/đồng hồ thật/thiết bị; dùng fake + in-memory.
- [ ] `verify_tests_static.py <Component>` → `RESULT: PASS`.
- [ ] (RUN) `.\gradlew.bat :<module>:test --tests "<FQCN>"` xanh; suite đầy đủ xanh; Kover chỉ chứa class SUT.
