# ADAPTATION_REPORT - SWE4_UnitTest_Generator -> LiveApp

Chuyển thể agent SWE.4 (unit verification) của dự án ô tô sang app cá nhân "Trợ lý Đạo diễn Livestream" (`LD`). Bản gốc đã bị xóa sau khi chuyển thể. Quy tắc nền: `_COMMON\LIVEAPP_PROFILE.md`, `TEXT_ONLY_OUTPUT_POLICY.md`, `ADAPTATION_MAP.md`. Theo chỉ thị của chủ dự án: dữ liệu thuộc app gốc bị **xóa**, không lưu trữ (không có `_removed_automotive/`).

## 1. Kept (giữ nguyên phương pháp)

- Pipeline `gen-test-case -> gen-test-code -> gen-test-report`; spec test case đóng (một row = một test); tests cho TOÀN BỘ class production (software unit và non-software-unit).
- Rule mapping field (Name `SWUT_<method>_<NNN>`, Description khối `●`, Pre-Action/Action/Expected đánh số, `confidence_flag` HIGH/MED/Mandatory-review, Verifies = Method ID | placeholder | rỗng), `test_ref`, `trace`, `change_status`.
- Chạy incremental bằng fingerprint (`new/changed/unchanged`, propagated, `_obsolete.json`, không đánh số lại).
- Quy tắc 3-Retry, thực thi tự chủ, regression bằng full suite, Unit Result = Pass chỉ khi không còn Fail/Blocked/Planned, build + verify báo cáo từ evidence thô.
- `input/SDD`, `input/SourceCode`, `output/` giữ làm placeholder (`.gitkeep`); `.gitignore`.

## 2. Changed

| Hạng mục | Bản gốc | LiveApp |
|---|---|---|
| Ngôn ngữ / test stack | Java, JUnit 4, Mockito, PowerMock | Kotlin, JUnit 5, MockK, Turbine, kotlinx-coroutines-test (`runTest`, `StandardTestDispatcher`, virtual time), Robolectric/Compose UI Test chỉ khi cần (qua vintage), Kover |
| Coverage | JaCoCo C1 90 % + `jacoco-exclude.txt` | Kover XML (cùng schema JaCoCo): LINE >= 90 %, BRANCH >= 80 % (A-002), phạm vi qua `src/<module>/kover-exclude.txt` |
| Input | `input\SWE3\SDD\(tên file của dự án gốc)`, `SourceCode\app\src\main\java` | `docs/SWE.3/<C>/LD_SWE3_SDD_<C>.md`, `src/<module>/src/main/kotlin`; SDD parse theo bảng text (T-STM, T-SEQ, §5 range) |
| Output | 2 workbook xlsx (OOXML vá bằng script) | Markdown text-only: `LD_SWE4_UnitTestcase_<C>.md`, `LD_SWE4_UnitTestReport_<C>.md` trong `docs/SWE.4/<C>/`; trung gian `_work/*.json` |
| Chạy test | Bắt buộc Gradle | **Tùy chọn**: RUN mode (Gradle + Kover) hoặc STATIC mode (verify tĩnh + bàn giao MANUAL, verdict `NOT EXECUTED - MANUAL HAND-OVER`) |
| Kỹ thuật thiết kế | BVA / ECA / Error Guessing / Requirements Analysis | + State Transition Analysis (T-STM); Test Type + State Transition / Concurrency-Timing / Accuracy; override Resource Usage/Accuracy/Concurrency-Timing |
| `Test Method` | chỉ `Auto` | `Auto` / `Device` (androidTest) / `Manual`; Evaluation + `Manual`; kết quả tay qua `_work/..._manual_results.json` |
| Traceability | `Verifies` = Method ID | + `unit_id`, `requirement_refs` (FR/NFR/BR/AC của SRS), KDoc tags (`ID:`, `Unit ID:`, `Method ID:`, `Requirement:`); bảng Requirement coverage trong báo cáo |
| Join row -> test | tên hàm Java | tên hàm Kotlin chuẩn hóa HOẶC token `SWUT_..` trong `@DisplayName`/tên parameterized |
| Tài liệu đặc tả | spec khách hàng | Không có: quyết định tự đặt ghi `A-nnn` (QA log `docs/SWE.4/QA/`, template có sẵn `A-001..A-012`) |
| Hướng dẫn test | PowerMock guidebook (22 bẫy) | `UNIT_TEST_GUIDEBOOK.md` viết lại cho Kotlin/MockK/Turbine/coroutines-test/Robolectric/Compose + `references/livedirector-test-guidance.md` (corpus NFR-ACC-001, độ trễ NFR-PERF-001, `FakeAsrEngine`, Clock, Room in-memory, BR-004, BR-006/007) |
| Scripts | Java parser, OOXML | Python stdlib-only, Windows (`py -I`): thư viện `skills/_lib/` + 8 script CLI |

## 3. Created

`CLAUDE.md`, `RUNBOOK.md`, `README.md` (viết lại), `ADAPTATION_REPORT.md`; `skills/_lib/{ld_common,ld_kotlin,ld_sdd,ld_tests,ld_render}.py`; `skills/gen-test-case/scripts/{sdd_parse,scan_source,build_testcases}.py` + `fingerprint.py` (viết lại cho Kotlin) + templates `LD_SWE4_Unit_Testcase_Template.md`, `LD_SWE4_QA_Log_Template.md`, `Mapping_SDD_Testcode_To_Testcase.md` (viết lại); `skills/gen-test-code/scripts/verify_tests_static.py`, `guidelines/kover-config.gradle.kts`, `references/livedirector-test-guidance.md`; `skills/gen-test-report/scripts/{fill_testcase_results,build_report,verify_report}.py` (viết lại cho Markdown/JUnit XML/Kover XML) + `templates/LD_SWE4_Unit_Test_Report_Template.md`; ba `SKILL.md` viết lại; fixture tổng hợp `input/fixture/` và kết quả chạy `output/fixture/`.

### 3b. Bổ sung theo yêu cầu của chủ dự án (sau khi chuyển thể xong)

- `TEXT_PLAYBOOK.txt` (UTF-8, plain text): bộ quy tắc rút gọn để huấn luyện agent nhỏ, dán qua tin nhắn Teams/Outlook; 14 mục `## ` (1, 2, 3, 4, 5.1-5.5, 6-10), mỗi mục <= 6.000 ký tự, khối mẫu giữa `[BLOCK]`/`[/BLOCK]`, không bảng markdown/HTML/ảnh/fence. Tổng 23.403 ký tự (vượt mục tiêu 20.000 nhưng dưới trần 28.000); mục lớn nhất 5.1 = 3.582 ký tự.
- Chuẩn từ vựng UI: `UiState` (StateFlow) / `UiEvent` (UI -> ViewModel, `onEvent`) / `UiEffect` (ViewModel -> UI, một lần). Đã sửa chỗ dùng `UiEvent` cho luồng một lần: `skills/gen-test-case/SKILL.md` (Error handling), `Mapping_SDD_Testcode_To_Testcase.md` (Post-condition), hint ViewModel trong `scan_source.py`, ghi chú T-SEQ trong SDD fixture; thêm mẫu test ViewModel `onEvent` + `effects.test` vào `UNIT_TEST_GUIDEBOOK.md` mục 3.5 và `livedirector-test-guidance.md` mục 9. `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` đã dùng đúng `UiEffect` (không sửa).

## 4. Deleted (không lưu trữ; một dòng mỗi mục)
Toàn bộ dữ liệu của dự án nguồn (ô tô) đã bị XÓA, không lưu trữ lại. Theo chỉ thị của chủ dự án, báo cáo này không chép lại tên riêng của dự án gốc; chỉ ghi loại và số lượng:
- 2 template workbook (Excel) của dự án gốc (test case, báo cáo) -> thay bằng template Markdown.
- 1 script sinh xlsx (OOXML) -> thay bằng `build_testcases.py`.
- 1 cấu hình đo coverage cho Java -> thay bằng `kover-config.gradle.kts`.
- Nội dung hướng dẫn Java/PowerMock và ví dụ của app gốc trong `UNIT_TEST_GUIDEBOOK.md` và 3 `SKILL.md` -> viết lại bằng ví dụ LiveApp.
- Mã Java/OOXML trong 4 script (`fingerprint.py`, `build_report.py`, `verify_report.py`, `fill_testcase_results.py`) -> ghi đè bằng bản Kotlin/Markdown.
- Bản copy không chứa mẫu SDD/mã nguồn/output của app gốc (chỉ `.gitkeep`).

## 5. Dormant

- `[DORMANT: DIAGRAM_MODE=puml]`: bản gốc SWE.4 **không có** bước diagram/PlantUML; công tắc `DIAGRAM_MODE` (mặc định `text`) chỉ được ghi trong `CLAUDE.md`/`README.md`/SKILL.md; ví dụ trung tính ở `gen-test-case/SKILL.md` (sequence `FakeAsrEngine -> LiveSession -> Matcher`). `verify_report.py` chủ động chặn khối ```plantuml/mermaid, link ảnh, file `.puml/.png/.svg/.mmd`.
- Không có thư mục `_dormant/`.

## 6. Cách gọi

```
Follow the skill at skills/gen-test-case/SKILL.md for component <C>.
Follow the skill at skills/gen-test-code/SKILL.md for component <C>.
Follow the skill at skills/gen-test-report/SKILL.md for component <C>.
```

Script: `py -I skills\<skill>\scripts\<script>.py <C> [--root <ws>] [--module <m>] [--out-dir <dir>] [--sdd <file>]` (chi tiết `RUNBOOK.md`). Gradle: `.\gradlew.bat :<m>:test`, `.\gradlew.bat :<m>:koverXmlReport` (tùy chọn).

## 7. Evidence (đã chạy trên fixture tổng hợp `input\fixture`, Python 3.14, `py -I`)

Fixture: SDD 1 unit `ForbiddenPhraseMatcher` (`LD_MATCH_UT_001`, method `LD_MATCH_UT_001_MT_001`), 2 file Kotlin (+1 non-unit `SyllableNormalizer`), 2 test JUnit 5, 1 androidTest, JUnit XML + Kover XML **viết tay** (`input\fixture\src\matcher\FIXTURE_NOTE.txt`: số liệu giả, không phải kết quả Gradle thật).

```
$R = --root input\fixture --out-dir output\fixture\SWE.4\Matcher        (rows mẫu copy vào _work\)
py -I skills\gen-test-case\scripts\sdd_parse.py Matcher $R --check       -> units 1, method 1 (ret 5 / post 3 / err 1), signals 3; "check: OK"
py -I skills\gen-test-case\scripts\scan_source.py Matcher $R             -> 5 class: 1 unit, 1 non-unit, 3 excluded (data holder/enum)
py -I skills\gen-test-case\scripts\build_testcases.py Matcher $R         -> 15 rows hợp lệ (14 Planned, 1 Manual), render .md
py -I skills\gen-test-code\scripts\verify_tests_static.py Matcher $R     -> 13/14 Auto implemented, 1 SKIPPED (3-retry), "RESULT: PASS"
py -I skills\gen-test-report\scripts\fill_testcase_results.py Matcher $R -> Pass 13, Planned 1, Manual 1; JUnit 14/14 matched
py -I skills\gen-test-report\scripts\build_report.py Matcher $R --tester fixture-run --env-note "synthetic fixture evidence ..."
                                                                          -> 15 TC; statement 95.2 %, branch 91.7 %; verdict "FAIL - 1 unit(s) not Pass"
py -I skills\gen-test-report\scripts\verify_report.py Matcher $R         -> 6 nhóm kiểm OK, "RESULT: PASS" (WARN: NFR-ACC-001 chưa có test; 1 row Manual đang chờ)
```

- Báo cáo mẫu: `output\fixture\SWE.4\Matcher\LD_SWE4_UnitTestReport_Matcher.md`; test-case spec: `...\LD_SWE4_UnitTestcase_Matcher.md`; audit trail `_work\*.json`.
- Mutation/negative: sửa tay số trong báo cáo + chèn khối mermaid -> `verify_report` FAIL (3 vấn đề); sửa Kover XML -> FAIL "not reproducible"; test import Mockito + thiếu tag `Requirement:` -> `verify_tests_static` FAIL (2); STATIC mode với rows đã Pass -> `build_report` từ chối; STATIC mode với rows Planned -> verdict `NOT EXECUTED - MANUAL HAND-OVER`, `RESULT: PASS (STATIC/HAND-OVER - no execution evidence)`.
- Incremental: `fingerprint.py snapshot/diff/refresh-tests` trên bản sao có sửa nguồn+SDD -> `modified` đúng khóa, `propagated` từ helper `classify` tới `collect`/`findMatches`; refresh-tests 15 khóa test.
- `py -I -m py_compile` toàn bộ 13 file `.py`: OK; `py -I -W error` import thư viện `_lib`: OK; không còn `__pycache__`.
- Self-check Grep theo danh sách từ khóa của dự án gốc (tên khách hàng, mã dự án, Java, thư viện UI, sơ đồ/ảnh), loại `_COMMON/`: không còn hit nào về dự án gốc. Hit còn lại đều có lý do: (a) `Mockito`/`PowerMock` chỉ trong danh sách CẤM và regex chặn của `verify_tests_static.py`; (b) `JUnit 4` chỉ cho quy ước vintage của Robolectric/Compose; (c) `JaCoCo` chỉ để nói "Kover XML dùng schema JaCoCo"; (d) `plantuml/.puml/.png/mermaid` chỉ trong quy tắc cấm và regex kiểm text-only.

## 8. Known gaps

1. **Chưa chạy Gradle/Kover thật**: máy không có wrapper (JDK 25 có sẵn). Mọi số liệu trong evidence là từ fixture JUnit/Kover XML viết tay; các script đọc đúng schema Gradle JUnit Platform và Kover/JaCoCo nhưng chưa thử với output thật.
2. **Snippet `kover-config.gradle.kts` chưa kiểm chứng** với phiên bản Kover/AGP cụ thể (DSL đổi giữa 0.7/0.8/0.9; tên task theo variant). SKILL hướng dẫn tự dò `:<m>:tasks --all` và ghi `A-nnn`.
3. **Parser Kotlin là heuristic** (regex + đếm ngoặc), không phải parser đầy đủ: class lồng/companion được dồn vào class ngoài; `when`/elvis/safe-call được đếm là decision gần đúng; mã nguồn bất thường (annotation nhiều dòng phức tạp, DSL) có thể bị bỏ sót -> agent phải đọc nguồn thật (SKILL yêu cầu), script chỉ hỗ trợ kiểm kê và fingerprint.
4. **Định dạng SDD của agent SWE.3 anh em được giả định**: parser dựa vào header bảng (§2.2 unit map, `3.x.6.N`, `Method ID`, T-STM/T-SEQ theo `TEXT_ONLY_OUTPUT_POLICY`); nếu SDD thật đặt tên cột khác, `sdd_parse.py --check` sẽ báo và cần chỉnh alias trong `ld_sdd.py`.
5. **Fingerprint chỉ theo dõi** `*Test.kt` (không theo dõi fake/helper dùng chung trong `fakes/`): đổi fake không đánh dấu row `changed` (chạy full suite sẽ phát hiện hồi quy).
6. **HTML evidence** (số dòng trong `build/reports/tests`) là best effort; nếu thiếu, Evidence chỉ trỏ tới JUnit XML (đủ cho verify).
7. **Corpus NFR-ACC-001, ngưỡng matcher p95 50 ms, ngưỡng coverage 90/80** là ASSUMPTION (A-002, A-007, A-008) chờ chủ dự án xác nhận; corpus `guardian_corpus_v1.jsonl` chưa tồn tại (do chủ dự án gán nhãn).
8. Row `Device`/`Manual` luôn `Manual` cho tới khi có `manual_results.json`; Unit Result không phản ánh chúng (A-004) - cần theo dõi §6 của báo cáo.
9. QA log thật (`docs/SWE.4/QA/LD_SWE4_QA_Log.md`) chưa được tạo trong workspace (tạo ở lần chạy đầu từ template, để không ghi vào workspace khi chưa có SDD); fixture tham chiếu `Q-003` chỉ minh họa.
