# SWE4 Unit Test Generator - LiveApp

Agent SWE.4 (Software Unit Verification) cho app cá nhân **"Trợ lý Đạo diễn Livestream"** (mã dự án `LD`): Kotlin + Jetpack Compose, MVVM Clean Architecture, Hilt, Room, Coroutines/Flow, Supabase; module `ui, live-engine, asr, matcher, dict-store, sync, billing, core`, package `app.livedirector.<module>.<layer>`.

Từ **SDD của SWE.3** + **mã Kotlin** agent: (1) thiết kế test case, (2) viết test Kotlin (JUnit 5 + MockK + Turbine + kotlinx-coroutines-test + Kover), (3) chạy/thu thập kết quả và sinh **báo cáo Markdown** có truy vết SDD/SRS.

> Đây là bản chuyển thể từ agent SWE.4 của dự án ô tô sang dự án cá nhân. Quy tắc nền: `CLAUDE.md`, `RUNBOOK.md`, `_COMMON/*.md`. Báo cáo chuyển thể: `ADAPTATION_REPORT.md`.

## Các skill

| Skill | Việc | Input | Output |
|---|---|---|---|
| `skills/gen-test-case/SKILL.md` | Thiết kế test case (một dòng = một test) cho mọi class production: software unit (có trong SDD) và non-software-unit (chỉ từ mã nguồn); chế độ planned/mapping, incremental | SDD + nguồn Kotlin (+ test cũ) | `docs/SWE.4/<C>/LD_SWE4_UnitTestcase_<C>.md`, `_work/*_rows.json`, `_fingerprint.json`, `_obsolete.json` |
| `skills/gen-test-code/SKILL.md` | Viết test Kotlin theo rows; chạy Gradle + Kover (tùy chọn) hoặc verify tĩnh + bàn giao MANUAL; quy tắc 3-Retry | rows JSON + nguồn | `src/<module>/src/test/kotlin/**`, `src/<module>/kover-exclude.txt`, (androidTest cho row Device) |
| `skills/gen-test-report/SKILL.md` | Điền Actual result/Evaluation/Tested On, sinh Unit Test Report Markdown và verify | rows JSON + JUnit XML + Kover XML (hoặc STATIC) | `docs/SWE.4/<C>/LD_SWE4_UnitTestReport_<C>.md`, `_work/*_data.json` |

Pipeline: `gen-test-case` -> `gen-test-code` -> `gen-test-report`.

## Cách gọi

Mỗi skill độc lập với harness: chỉ cho agent AI đường dẫn `SKILL.md` và component:

```
Follow the skill at skills/gen-test-case/SKILL.md for component Matcher.
Follow the skill at skills/gen-test-code/SKILL.md for component Matcher.
Follow the skill at skills/gen-test-report/SKILL.md for component Matcher.
```

Script (stdlib-only, Windows; dùng `py -I`):

```powershell
py -I skills\gen-test-case\scripts\sdd_parse.py <C> --check
py -I skills\gen-test-case\scripts\scan_source.py <C> [--write-kover-exclude]
py -I skills\gen-test-case\scripts\build_testcases.py <C>
py -I skills\gen-test-case\scripts\fingerprint.py snapshot|diff|refresh-tests ...
py -I skills\gen-test-code\scripts\verify_tests_static.py <C>
py -I skills\gen-test-report\scripts\fill_testcase_results.py <C>
py -I skills\gen-test-report\scripts\build_report.py <C>
py -I skills\gen-test-report\scripts\verify_report.py <C>
```

Tham số chung: `<C> [--root <workspace>] [--module <dir>] [--out-dir <dir>] [--sdd <file>]`. Chi tiết và quy trình phiên chạy: `RUNBOOK.md`.

## Input / output (quy ước workspace)

`<workspace>` = thư mục chứa `docs/` và `src/` (mặc định: cha của `AI-skill-agent`, hoặc `LD_WORKSPACE`, hoặc `--root`).

```
docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md        input  - SDD
src/<module>/src/main/kotlin/**                          input  - mã production
src/<module>/src/test/kotlin/**                          output - test JVM (JUnit 5)
src/<module>/src/androidTest/kotlin/**                   output - test thiết bị (row Device)
src/<module>/kover-exclude.txt                           output - phạm vi Kover
docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<C>.md       output - test-case spec
docs/SWE.4/<Component>/LD_SWE4_UnitTestReport_<C>.md     output - báo cáo
docs/SWE.4/<Component>/_work/                            trung gian (rows JSON, fingerprint, obsolete, manual_results, data)
docs/SWE.4/QA/LD_SWE4_QA_Log.md                          QA log: Assumptions / Questions / Defects
```

Thư mục `input/` và `output/` của repo agent chỉ là **scratch/placeholder**; thư mục `input/fixture/` là workspace mini **tổng hợp** để chạy thử script (xem `RUNBOOK.md` mục 5), kết quả chạy thử nằm ở `output/fixture/`.

## Quy tắc quan trọng

- **Không có tài liệu đặc tả khách hàng.** SDD (SWE.3) + SRS v1.0 là nguồn duy nhất; mọi quyết định thiết kế test chưa có căn cứ (ngưỡng coverage, kỹ thuật chọn test, tỷ lệ Manual, kích thước corpus, budget độ trễ...) ghi vào QA log `docs/SWE.4/QA/LD_SWE4_QA_Log.md` dạng `A-nnn` (`ASSUMPTION`).
- **Text-only (`DIAGRAM_MODE=text`, mặc định).** Đầu ra là Markdown (bảng + văn bản), không `.puml/.png/mermaid`. Phương pháp luận liên quan sơ đồ (nếu có) giữ dạng `[DORMANT: DIAGRAM_MODE=puml]` - SWE.4 không có bước vẽ hình nào; chỉ bật khi chủ dự án nói rõ.
- **Chạy Gradle là tùy chọn.** Có `gradlew.bat` + JDK 17+ + build file của module: RUN mode (`.\gradlew.bat :<module>:test`, `:<module>:koverXmlReport`). Không có: STATIC mode - sinh test, verify tĩnh bằng `verify_tests_static.py`, báo cáo `NOT EXECUTED - MANUAL HAND-OVER`; không bao giờ giả vờ đã chạy.
- **Spec đóng**: một row = một test; tests cho mọi class production (không chỉ unit trong SDD); quy tắc 3-Retry; incremental không đánh số lại tên.
- **Row Device/Manual** (độ trễ thật NFR-PERF-001, pin, nhiệt, OEM, TalkBack) luôn `Manual` cho tới khi chủ dự án ghi kết quả vào `_work/..._manual_results.json`.

## Stack test

JUnit 5 (Jupiter) + MockK + Turbine (Flow) + kotlinx-coroutines-test (`runTest`, `StandardTestDispatcher`, virtual time) + Kover (coverage, XML cùng định dạng JaCoCo). Robolectric và Compose UI Test (JUnit 4, qua `junit-vintage-engine`) chỉ khi Android framework không tránh được. Cấm Mockito/PowerMock, `Thread.sleep`, `runBlocking`, `GlobalScope`. Mục tiêu coverage (giả định, thông tin): LINE >= 90 %, BRANCH >= 80 % trên class thuộc phạm vi test.

## Tài liệu tham chiếu trong repo

| File | Nội dung |
|---|---|
| `skills/gen-test-case/templates/Mapping_SDD_Testcode_To_Testcase.md` | Rule cho từng field của test case (Name, Description, TDM, Test Type, Verifies...) |
| `skills/gen-test-case/templates/LD_SWE4_Unit_Testcase_Template.md` | Template Markdown của test-case spec |
| `skills/gen-test-case/templates/LD_SWE4_QA_Log_Template.md` | Template QA log (đã seed các `A-001..A-012`) |
| `skills/gen-test-code/guidelines/UNIT_TEST_GUIDEBOOK.md` | Pattern viết test Kotlin/MockK/Turbine/Robolectric/Compose + bẫy thường gặp |
| `skills/gen-test-code/guidelines/kover-config.gradle.kts` | Snippet cấu hình test + Kover (chưa kiểm chứng với phiên bản cụ thể) |
| `skills/gen-test-code/references/livedirector-test-guidance.md` | Đặc thù LiveApp: corpus accuracy (NFR-ACC-001), độ trễ (NFR-PERF-001), `FakeAsrEngine`, clock, Room in-memory, BR-004 |
| `skills/gen-test-report/templates/LD_SWE4_Unit_Test_Report_Template.md` | Template báo cáo (8 mục) |

## Cấu trúc repo

```
_COMMON/                       profile, text-only policy, adaptation map
skills/_lib/                   ld_common, ld_kotlin, ld_sdd, ld_tests, ld_render (Python stdlib)
skills/gen-test-case/          SKILL.md, templates/, scripts/ (sdd_parse, scan_source, fingerprint, build_testcases)
skills/gen-test-code/          SKILL.md, guidelines/, references/, scripts/ (verify_tests_static)
skills/gen-test-report/        SKILL.md, templates/, scripts/ (fill_testcase_results, build_report, verify_report)
input/  output/                placeholder/scratch + fixture tổng hợp để chạy thử
CLAUDE.md  RUNBOOK.md  ADAPTATION_REPORT.md
```

## Đóng góp / bảo trì

1. Mọi skill mới/sửa: cập nhật `SKILL.md` đầy đủ input/output và `README.md`.
2. Giữ truy vết SDD -> test case -> test code -> kết quả/coverage -> báo cáo.
3. Sửa script: `py -I -m py_compile`, chạy lại smoke test (`RUNBOOK.md` mục 5) tới `RESULT: PASS`.
4. Không commit/push từ agent; không dùng mạng; bản gốc ô tô đã bị xóa.
