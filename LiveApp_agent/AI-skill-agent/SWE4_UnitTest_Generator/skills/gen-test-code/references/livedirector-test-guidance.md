# LiveDirector - hướng dẫn test đặc thù (reference cho gen-test-case / gen-test-code)

Phạm vi: các thực hành test riêng của "Trợ lý Đạo diễn Livestream" (`LD`) mà guidebook chung (`../guidelines/UNIT_TEST_GUIDEBOOK.md`) không nêu. Nguồn yêu cầu: SRS v1.0 (mục 7 Business Rules, mục 8 NFR, Phụ lục E). **Mọi ngưỡng không có trong SRS/SDD là `ASSUMPTION` (`A-nnn`)** trong `docs/SWE.4/QA/LD_SWE4_QA_Log.md`; nơi dưới đây ghi `(A-0xx)` là mục đã được seed sẵn trong QA log template.

Quy ước chung: test ở mức **unit** chạy trên JVM, không audio thật, không mạng, không đồng hồ thật. Phần đo trên thiết bị là row `Device`/`Manual` (chủ dự án ghi kết quả vào `_work/..._manual_results.json`).

---

## 1. Bảng module → công cụ chính

| Module (package `app.livedirector.<module>`) | Nội dung đơn vị | Công cụ | Ghi chú |
|---|---|---|---|
| `matcher` | Chuẩn hóa, tách âm tiết, trie, so khớp, căn chỉnh teleprompter, dedup, allowlist (BR-006/007) | JUnit 5 thuần, `@ParameterizedTest`, corpus harness | Thuần Kotlin, KHÔNG Android. Phạm vi unit-test chính của dự án. |
| `asr` | Wrapper engine nhận dạng, partial/final, phục hồi lỗi (NFR-REL-002) | MockK + `FakeAsrEngine` + Turbine + virtual time | Engine thật (Vosk/Sherpa/…) là Device. |
| `live-engine` | `LiveSession`, state machine, luồng partial → matcher → alert, panic, timeline | Turbine + `runTest` + `TestClock` + fake | State Transition (T-STM). |
| `dict-store` | Từ điển (entries, variants, severity), cache, import | Room in-memory (Robolectric) + JVM cho mapper | BR-004 không liên quan; xem 6. |
| `sync` | Đồng bộ từ điển/kịch bản với Supabase, giới hạn tốc độ | MockK trên interface gateway; KHÔNG gọi mạng | RLS/Edge Function (NFR-SEC-002/003) = review/test policy ngoài phạm vi unit. |
| `billing` | Quyền lợi/gói (Play Billing) | Fake `BillingGateway` + Turbine | Không gọi Play thật. |
| `ui` | ViewModel (StateFlow), composable thuần | `MainDispatcherExtension`, Turbine, Compose UI Test (Robolectric) | NFR-A11Y: `contentDescription`; TalkBack thật = Manual. |
| `core` | Tiện ích dùng chung (`Clock`, `Result`, mapper) | JVM thuần | Định nghĩa `Clock`, `TestClock`, `MainDispatcherExtension` (test fixtures). |

---

## 2. Matcher - corpus accuracy (NFR-ACC-001)

**Yêu cầu SRS**: Guardian recall >= 85 %, precision >= 90 % trên bộ chuẩn 200 câu ghi âm, Bắc-Trung-Nam, 2 mức ồn. Ở unit-level không có audio, nên (A-008) dùng **corpus transcript**: các câu đã được ASR thật phiên âm (kể cả lỗi) và gán nhãn tay, chạy qua `ForbiddenPhraseMatcher`.

**Cấu trúc corpus** `src/matcher/src/test/resources/guardian_corpus_v1.jsonl` (mỗi dòng một JSON):

```json
{"id":"C-001","region":"north","noise":"low","transcript":"sản phẩm này chữa khỏi hoàn toàn bệnh","expected":[{"entry":"E-001","start":3}]}
{"id":"C-002","region":"south","noise":"high","transcript":"em không cam kết 100% khỏi bệnh","expected":[]}
```

- `expected` = các lần khớp đúng (entry + vị trí âm tiết bắt đầu); `[]` = câu hợp lệ (negative, phục vụ precision và allowlist).
- Cỡ tối thiểu v1: 200 câu (A-008), phân bố vùng x mức ồn >= 20 câu mỗi ô; >= 30 % câu negative (gồm cụm giống nhưng hợp lệ: "không cam kết 100%", từ gần âm "trị"/"trí").
- Nhãn do chủ dự án gán; corpus không đổi giữa các lần chạy cho cùng phiên bản (`v1`). Sửa corpus = `guardian_corpus_v2.jsonl` + `A-nnn`, không sửa v1.
- **Không** dùng corpus có dữ liệu cá nhân thật; câu tổng hợp hoặc đã ẩn danh.

**Harness** (một row `Accuracy Test`, `SWUT_findMatches_0NN`):

```kotlin
/**
 * ID: SWUT_findMatches_020
 * Unit ID: LD_MATCH_UT_001
 * Method ID: LD_MATCH_UT_001_MT_001
 * Requirement: NFR-ACC-001, BR-006, BR-007
 * Condition: matcher runs over guardian_corpus_v1.jsonl (200 sentences)
 * Expectation: recall >= 0.85 and precision >= 0.90
 */
@Test
@DisplayName("SWUT_findMatches_020 - guardian corpus v1 recall/precision (NFR-ACC-001)")
fun findMatches_020() {
    val corpus = CorpusLoader.load("guardian_corpus_v1.jsonl")          // id, transcript, expected
    var tp = 0; var fp = 0; var fn = 0
    val misses = mutableListOf<String>()
    for (s in corpus) {
        val got = sut.findMatches(s.transcript).map { it.entryId to it.startSyllable }.toSet()
        val exp = s.expected.map { it.entry to it.start }.toSet()
        tp += (got intersect exp).size; fp += (got - exp).size; fn += (exp - got).size
        if (got != exp) misses += s.id
    }
    val recall = tp.toDouble() / (tp + fn)
    val precision = tp.toDouble() / (tp + fp)
    println("corpus=v1 recall=%.3f precision=%.3f misses=%s".format(recall, precision, misses))   // vào XML system-out
    assertTrue(recall >= 0.85, "recall $recall < 0.85; misses=$misses")
    assertTrue(precision >= 0.90, "precision $precision < 0.90; misses=$misses")
}
```

- In số liệu thực (recall/precision, danh sách câu hụt) ra `system-out` để `Evidence` của báo cáo thấy được.
- Kiểm accuracy trên **audio thật** (ASR + matcher) là `Device`/`Manual`; ghi kết quả vào `manual_results.json` với đường dẫn file kết quả bộ 200 câu.
- Test accuracy là `Test Design Method = Requirements Analysis` hoặc `Equivalence Class Analysis` + override Test Type `Accuracy Test`.

## 3. Matcher - quy tắc BR-006 / BR-007 (kiểm biên)

Mọi ngưỡng dưới đây lấy từ SRS; row BVA phải cặp biên (hợp lệ / ngay dưới ngưỡng):

| Quy tắc | Giá trị biên cần kiểm | Row gợi ý |
|---|---|---|
| Khớp **không dấu** chỉ cho cụm >= 3 âm tiết (BR-007) | cụm 2 âm tiết không dấu: KHÔNG khớp; 3 âm tiết: khớp | BVA, Boundary Values Test |
| **Fuzzy** (sai 1 âm tiết) chỉ cho cụm >= 4 âm tiết | 3 âm tiết sai 1: KHÔNG; 4 âm tiết sai 1: khớp | BVA |
| Cụm **1 âm tiết** (vd "fake") chỉ khớp chính xác | "fake" khớp; "feik"/variant không trong `variants`: không | BVA / ECA |
| **Allowlist** theo ngữ cảnh ("không cam kết 100%") | câu chứa cụm + ngữ cảnh allowlist: không báo; cùng cụm không ngữ cảnh: báo | Requirements Analysis |
| Chuẩn hóa: NFC, lowercase, bỏ dấu câu, **số <-> chữ** ("100" <-> "một trăm", giữ cả hai dạng) | "100", "một trăm", "100%" | ECA |
| Âm tiết có dấu = 1 điểm, không dấu = 0,7, sai = -0,5 (căn chỉnh teleprompter) | điểm chính xác từng loại; tổng căn chỉnh trên cửa sổ N = 12 | Requirements Analysis |
| Cửa sổ N = 12 âm tiết gần nhất, 2 câu kế tiếp; con trỏ **chỉ tiến**, trừ khi người dùng lùi | 11/12/13 âm tiết; lùi có/không có thao tác người dùng | BVA, State Transition |
| `đ` -> `d`; NFD loại nhóm Mn; NFC trước khi tách | "đau"/"dau", chuỗi NFC vs NFD cùng chữ | ECA |

Kiểm `variants` (biến thể lỗi STT do admin tuyển chọn): entry có `variants = ["chua khoi"]` khớp qua variant, entry không có thì không (Fault Injection nếu là lỗi nhập).

**Dedup 10 giây (FR-LIVE-005)**: "Cùng một mục không báo lặp trong 10 giây" -> row `Concurrency/Timing Test` với virtual time (`advanceTimeBy(9_999)` không báo lại, `advanceTimeBy(2)` báo lại; hai entry khác nhau không dedup lẫn nhau). Xem mẫu ở guidebook 3.4. Hệ quả cho SUT: dedup nhận `Clock`, không đọc `System.currentTimeMillis()`.

## 4. Độ trễ - NFR-PERF-001 (<= 300 ms p95) và các NFR thời gian khác

SRS: từ partial result đến cảnh báo <= 300 ms (p95), đo "log thời điểm trên 5 thiết bị tham chiếu". Unit test không chứng minh điều này; chia thành hai nhóm row:

1. **JVM micro-benchmark, phần của riêng matcher** (`Resource Usage Test`, A-007): p95 <= 50 ms cho `findMatches` với transcript <= 40 từ và từ điển 500 mục. Harness: 200 lần ấm máy (warm-up) rồi >= 1000 lần đo `System.nanoTime()`; so p95. Kết quả in ra `system-out`. Test này **phụ thuộc máy** -> gắn `@Tag("perf")`; nếu máy chạy quá chậm/nhiễu, kết quả `Fail` phải được xem xét trước khi mở defect (ghi `D-nnn` kèm thông số máy).
2. **Đo trên thiết bị** (`Device`): `androidTest` với `LatencyProbe` ghi `t_partial_received` và `t_alert_emitted` cho mỗi cảnh báo, tính p95 theo thiết bị:

   ```kotlin
   // src/<module>/src/androidTest/kotlin/.../GuardianLatencyDeviceTest.kt
   @RunWith(AndroidJUnit4::class)
   class GuardianLatencyDeviceTest {
       /** ID: SWUT_findMatches_021 ... Requirement: NFR-PERF-001 ... p95 <= 300 ms on the reference devices */
       @Test fun partialToAlertP95() { /* replay the 200-sentence partial script; LatencyProbe.record(); assert p95 <= 300 */ }
   }
   ```
   Row `Device` có `evaluation = Manual` cho tới khi chủ dự án chạy `.\gradlew.bat :<module>:connectedDebugAndroidTest --tests "...GuardianLatencyDeviceTest"` và ghi `manual_results.json` (p95 từng thiết bị + file CSV).
3. NFR khác dùng virtual time ở unit level được: **NFR-REL-002** (ASR tự phục hồi <= 2 s sau lỗi: `FakeAsrEngine.failWith(...)`, `advanceTimeBy(2_000)`, assert đã khởi động lại; `Concurrency/Timing Test`); **FR-PRE-001** (debounce 300 ms của tiền kiểm: gõ liên tiếp, chỉ 1 lần quét sau 300 ms). Còn lại (NFR-PERF-002/003, NFR-BAT-001, NFR-THERM-001, NFR-REL-001 phiên 120 phút, NFR-OEM-001, NFR-A11Y-001 thật) là `Device`/`Manual`.

## 5. `FakeAsrEngine` (module `asr`, dùng ở `live-engine`/`matcher` pipeline test)

Fake thay engine nhận dạng; không audio, chỉ phát kết quả theo kịch bản:

```kotlin
class FakeAsrEngine : AsrEngine {
    private val _events = MutableSharedFlow<AsrEvent>(extraBufferCapacity = 64)
    override val events: SharedFlow<AsrEvent> = _events
    var started = false; private set
    var startCalls = 0; private set

    override suspend fun start() { started = true; startCalls++ }
    override suspend fun stop() { started = false }

    suspend fun emitPartial(text: String) = _events.emit(AsrEvent.Partial(text))
    suspend fun emitFinal(text: String)   = _events.emit(AsrEvent.Final(text))
    suspend fun emitError(cause: Throwable = IllegalStateException("fake asr error")) = _events.emit(AsrEvent.Error(cause))
}
```

- `AsrEngine`/`AsrEvent` là hợp đồng của SDD module `asr`; fake phải bám đúng hợp đồng đó, không tự thêm (nếu SDD dùng tên khác, đổi theo SDD).
- Kịch bản có thứ tự: `emitPartial("sản phẩm") -> emitPartial("sản phẩm này chữa") -> emitFinal("sản phẩm này chữa khỏi bệnh")`; assert theo thứ tự bằng Turbine ở đầu ra `LiveSession.alerts`.
- Subscribe trước khi emit (SharedFlow replay = 0).
- Không dùng `delay` thật trong fake; kịch bản có khoảng thời gian dùng `advanceTimeBy` ở test.

## 6. Clock và dispatcher

- `interface Clock { fun nowMs(): Long }` ở `core`; production dùng `SystemClock`; test dùng `TestClock(testScheduler)` đọc `testScheduler.currentTime`. SUT nào cần "bây giờ" (dedup, timeline, panic, throttle) nhận `Clock` qua constructor.
- Timeline / teleprompter timing: kiểm bằng virtual time (`advanceTimeBy`), không `delay` thật. Mọi `Flow` có `debounce`/`timeout`/`sample` -> `runTest` + `advanceTimeBy`.
- Dispatcher inject (`CoroutineDispatcher`); không `Dispatchers.IO` cố định trong class cần test. `MainDispatcherExtension` cho ViewModel.
- Nếu SUT hiện tại đọc đồng hồ thật hoặc tự tạo dispatcher và không thể test xác định -> **không sửa production tại chỗ**: ghi `D-nnn` "testability seam missing" + `A-nnn`, hoặc thêm seam tối thiểu theo hard rule của `gen-test-code`.

## 7. Room in-memory (module `dict-store`, `sync` cache)

- JVM test cho mapper/Repository logic với DAO mock (MockK).
- Test DAO/migration thật: Robolectric + `Room.inMemoryDatabaseBuilder(...)`, `.allowMainThreadQueries()`, executor `Runnable::run` (mẫu ở guidebook 3.8), `// JUNIT4-ROBOLECTRIC`.
- Seed dữ liệu bằng entity thật theo Data Dictionary §5 của SDD; kiểm ràng buộc (unique, FK, giá trị `severity` ngoài range 1..3) bằng row BVA.
- Migration: `MigrationTestHelper` là androidTest (Device) - đánh dấu `Device` nếu cần.

## 8. BR-004 - không lưu âm thanh, không gửi transcript khi chưa đồng ý

Phủ định tuyệt đối không chứng minh được ở unit; dùng hai bằng chứng (A-009):

1. **Gateway giả**: mọi đường ghi/gửi đi qua interface (`AudioStorageGateway`, `TranscriptUploader`). Test chạy một phiên giả lập đầy đủ (`FakeAsrEngine` phát partial/final) và `coVerify(exactly = 0) { audioStorage.save(any()) }`, `coVerify(exactly = 0) { uploader.send(any()) }` khi chưa có đồng ý FR-ACC-003(b); có đồng ý -> `uploader.send` được gọi đúng một lần với transcript mong đợi.
2. **Quét file hệ thống** (Robolectric): sau phiên giả lập, `context.filesDir` và `context.cacheDir` không chứa file `*.wav|*.pcm|*.m4a|*.opus|*.mp3|*.ogg|*.aac`:

   ```kotlin
   val audioExt = setOf("wav", "pcm", "m4a", "opus", "mp3", "ogg", "aac", "amr")
   val found = listOf(context.filesDir, context.cacheDir, context.getExternalFilesDir(null))
       .filterNotNull().flatMap { it.walkTopDown().filter(File::isFile).toList() }
       .filter { it.extension.lowercase() in audioExt }
   assertTrue(found.isEmpty(), "audio files found: $found")
   ```
   Test này là `Fault Injection Test` (cố tình đẩy buffer audio qua đường ghi) hoặc `Functional Test`; `Requirement: BR-004, NFR-PRIV-001`.
3. Mức Device/Manual: review code + kiểm `adb shell run-as <pkg> find . -type f` sau phiên live thật (`Manual`).

## 9. State machine (T-STM) và Turbine

- Mỗi transition của bảng T-STM trong SDD -> một row `State Transition Analysis` (state đầu, event, guard, state cuối, action quan sát được); thêm row âm cho mỗi event không hợp lệ tại một state (ví dụ `stop` khi đang `Idle`): kỳ vọng state không đổi và không có emission/side effect.
- Quan sát state qua `uiState`/`state: StateFlow` bằng Turbine; action qua `coVerify` hoặc emission của `UiEffect` (một lần, `Channel.receiveAsFlow()`); event đầu vào của ViewModel là `UiEvent` qua `onEvent(...)`.
- Thứ tự quan trọng: assert chuỗi `awaitItem()` theo T-SEQ của SDD (`Idle -> Listening -> Alerting -> Listening`), và `expectNoEvents()` giữa các bước khi SDD nói "không phát gì".
- Panic/Stop khẩn cấp: kiểm rằng thao tác huỷ dừng ASR trong thời gian ảo và không còn emission sau khi huỷ (`cancelAndIgnoreRemainingEvents()` KHÔNG dùng để che lỗi này - dùng `expectNoEvents()` trước).

## 10. StateFlow / SharedFlow - lưu ý nhanh

| Tình huống | Cách kiểm |
|---|---|
| `StateFlow` giá trị đầu | `awaitItem()` đầu tiên là initial; `skipItems(1)` chỉ khi row không quan tâm |
| `StateFlow` conflation (cùng giá trị không phát lại) | phát hai lần cùng giá trị -> chỉ một emission; đây là hành vi, không phải lỗi |
| `SharedFlow(replay = 0)` | subscribe trước stimulus |
| `SharedFlow` với `DROP_OLDEST`/buffer | kiểm số emission tối đa; không assert thời điểm thật |
| `combine`/`flatMapLatest` | emission trung gian: assert đúng chuỗi cuối hoặc dùng `distinctUntilChanged` theo SDD |
| `stateIn(WhileSubscribed)` | cần collector sống trong `backgroundScope`; kiểm giá trị sau khi hết subscriber nếu SDD yêu cầu |

## 11. Quy ước tên trong test và dữ liệu mẫu

- Entry mẫu dùng ID `E-001`, `E-002` ...; severity theo SRS (1..3); không dùng dữ liệu người dùng thật.
- Văn bản tiếng Việt: lưu file test ở UTF-8; dùng chuỗi NFC trong mã nguồn test; test chuẩn hóa phải kiểm cả NFC và NFD của cùng chữ.
- Tên fake/helper: `Fake<Interface>`, `InMemory<Repo>`, `Test<Clock>`, đặt trong `src/test/kotlin/.../fakes/` của module; không chia sẻ fake giữa module trừ khi qua `testFixtures`.

## 12. Bẫy riêng của dự án (bổ sung Phụ lục A của guidebook)

| Triệu chứng | Nguyên nhân | Cách sửa |
|---|---|---|
| Matcher test đỏ chỉ khi chạy trên CI/Windows | Chuỗi tiếng Việt khác dạng NFC/NFD giữa nguồn và test | Chuẩn hóa NFC khi nạp corpus; kiểm file ở UTF-8 |
| Dedup 10 giây không lặp lại được | SUT đọc `System.currentTimeMillis()` | Inject `Clock`; `TestClock` |
| Accuracy dao động giữa các lần chạy | Corpus hoặc từ điển seed đổi | Khóa phiên bản corpus (`v1`); seed cố định |
| p95 matcher thay đổi theo máy | Micro-benchmark phụ thuộc phần cứng | `@Tag("perf")`; ghi thông số máy vào evidence; không dùng làm cổng pass/fail duy nhất của NFR-PERF-001 |
| Test `LiveSession` chờ mãi (`awaitItem` timeout) | Fake ASR phát trước khi collector bắt đầu | Subscribe -> emit; dùng `runCurrent()` |
| `FakeAsrEngine` pass nhưng engine thật lỗi | Fake không bám hợp đồng SDD | Giữ fake đúng hợp đồng; hành vi engine thật là Device |
| Room test chậm/treo | Query chạy trên executor nền | executor `Runnable::run` + `allowMainThreadQueries()` |
| Kết quả `Manual` làm tưởng đã đạt | Row Device chưa chạy | Báo cáo §6 liệt kê; không đổi Unit Result cho tới khi có kết quả tay (A-004) |
