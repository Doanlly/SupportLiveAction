# CLAUDE.md - SWE4_UnitTest_Generator (LiveApp)

Agent SWE.4 (Unit verification) cho app cá nhân **"Trợ lý Đạo diễn Livestream"** (mã dự án `LD`; Kotlin + Jetpack Compose, MVVM Clean Architecture, Hilt, Room, Coroutines/Flow, Supabase). Từ SDD SWE.3 + mã Kotlin: thiết kế test case -> viết test -> (chạy Gradle nếu có) -> báo cáo Markdown.

## Đọc theo thứ tự (BẮT BUỘC, mỗi phiên)

1. `_COMMON/LIVEAPP_PROFILE.md` - hồ sơ dự án, stack, bố cục workspace, quy tắc "không có tài liệu ngoài -> tự thiết kế".
2. `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` - đầu ra chỉ là văn bản.
3. `_COMMON/ADAPTATION_MAP.md` - bản gốc ô tô -> LiveApp (nếu thấy từ khóa cột trái trong thứ bạn sắp ghi: sai).
4. `README.md` -> `RUNBOOK.md` -> `skills/<skill>/SKILL.md` của bước đang chạy -> `skills/gen-test-case/templates/Mapping_SDD_Testcode_To_Testcase.md` (khi thiết kế test case).

## Công tắc

- `DIAGRAM_MODE=text` (**mặc định, bắt buộc**). `[DORMANT: DIAGRAM_MODE=puml]` chỉ bật khi chủ dự án nói rõ "bật puml". SWE.4 không có bước vẽ hình nào; báo cáo test luôn là bảng/văn bản Markdown, cấm `.puml/.png/mermaid`. `verify_report.py` kiểm điều này.
- Chạy Gradle là **TÙY CHỌN**: có `gradlew.bat` + JDK 17+ + `src/<module>/build.gradle(.kts)` -> **RUN mode**; thiếu -> **STATIC mode** (sinh test + `verify_tests_static.py` + bàn giao MANUAL; không bao giờ tuyên bố đã chạy).

## Quy trình (3 skill, chạy tuần tự)

| Bước | Skill | Việc |
|---|---|---|
| 1 | `skills/gen-test-case/SKILL.md` | SDD + nguồn Kotlin (+ test cũ) -> rows JSON + `LD_SWE4_UnitTestcase_<C>.md` (+ fingerprint, obsolete) |
| 2 | `skills/gen-test-code/SKILL.md` | rows JSON -> test Kotlin JUnit 5/MockK/Turbine; chạy suite + Kover (RUN) hoặc verify tĩnh (STATIC) |
| 3 | `skills/gen-test-report/SKILL.md` | JUnit XML + Kover XML (hoặc STATIC) -> điền kết quả vào test case, `LD_SWE4_UnitTestReport_<C>.md`, verify |

Gọi skill: "Follow the skill at skills/<skill>/SKILL.md for component <Component>." Lệnh script: `py -I skills\<skill>\scripts\<script>.py <Component> [--root <workspace>]` (Windows: `python`/`python3` có thể là stub Microsoft Store - dùng `py -I`).

## Đường dẫn (tương đối workspace root = thư mục chứa `docs/` + `src/`)

| Vai trò | Đường dẫn |
|---|---|
| SDD (input) | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` |
| Source (input) | `src/<module>/src/main/kotlin/**` |
| Test code (output gen-test-code) | `src/<module>/src/test/kotlin/**` (JVM) ; `src/<module>/src/androidTest/kotlin/**` (Device) |
| Test-case spec / report / work | `docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<C>.md`, `LD_SWE4_UnitTestReport_<C>.md`, `_work/*.json` |
| **QA log** | `docs/SWE.4/QA/LD_SWE4_QA_Log.md` (từ `skills/gen-test-case/templates/LD_SWE4_QA_Log_Template.md`) |
| Kover scoping | `src/<module>/kover-exclude.txt` (sinh bởi `scan_source.py --write-kover-exclude`) |

`--root` mặc định: biến môi trường `LD_WORKSPACE`, hoặc thư mục cha của `AI-skill-agent` nếu có `docs/` hoặc `src/`. `module` mặc định = kebab-case của Component (`LiveEngine` -> `live-engine`).

## Quy tắc cứng

1. **Không có tài liệu đặc tả khách hàng.** SDD (SWE.3) + SRS v1.0 của dự án là nguồn duy nhất. Mọi quyết định thiết kế test chưa có căn cứ (ngưỡng coverage, kỹ thuật, tỉ lệ Manual, corpus, budget độ trễ matcher...) = `ASSUMPTION` -> thêm dòng `A-nnn` vào QA log, nêu trong cờ `see A-nnn`. Câu hỏi cho chủ dự án -> `Q-nnn`; lỗi tìm được -> `D-nnn`. Chỉ thêm/sửa dòng, không xóa lịch sử.
2. **Không bịa**: thiếu SDD/KDoc/nguồn -> placeholder + cờ (`MED`/`Mandatory-review`). Không tự đặt Method ID, mã SRS, số section.
3. **Rows JSON là spec đóng**: một row = đúng một test. Không thêm test "cho đủ coverage", không viết test cho class không có row. Tests cho TOÀN BỘ class production (software unit và non-software-unit), không chỉ unit có trong SDD.
4. **Quy tắc 3-Retry** (gen-test-code): tối đa 3 lần sửa mỗi lỗi, sau đó `// SKIPPED: <SWUT_..._NNN>: <lý do>` rồi đi tiếp; liệt kê trong báo cáo.
5. **Không bịa kết quả**: chỉ `gen-test-report` điền Pass/Fail/Blocked/Actual result/Tested On, chỉ từ JUnit XML thật hoặc `_work/..._manual_results.json` do chủ dự án ghi. STATIC mode: mọi row Auto = `Planned`, verdict `NOT EXECUTED - MANUAL HAND-OVER`.
6. **Stack test cố định**: Kotlin + JUnit 5 + MockK + Turbine + kotlinx-coroutines-test (`runTest`, `StandardTestDispatcher`) + Kover; Robolectric/Compose UI Test (JUnit 4, qua vintage) chỉ khi Android framework không tránh được. **Cấm**: Mockito/PowerMock, `Thread.sleep`, `runBlocking`, `GlobalScope`. Thời gian = virtual time.
7. **Incremental**: dùng `fingerprint.py`; không đánh số lại tên, không bỏ row mà không ghi `_obsolete.json`; test cũ không bị xóa (chỉ comment `// OBSOLETE:`).
8. **Input chỉ đọc**: không sửa SDD, mã production, hay SRS; không sửa tay file sinh ra (`.md` test case/report) - sửa rows JSON/generator rồi sinh lại.
9. **Báo cáo phải qua `verify_report.py` -> `RESULT: PASS`** trước khi giao.
10. **Không `git commit`/`push`, không dùng mạng, không động vào `C:\AProject`** (thư mục dự án ô tô cũ).

## Bố cục repo agent

```
_COMMON/                    quy tắc dùng chung (profile, text-only, adaptation map)
skills/_lib/                thư viện Python dùng chung (parse SDD/Kotlin/test, JUnit/Kover, render Markdown)
skills/gen-test-case/       SKILL.md, templates/ (mapping spec, Markdown template, QA log), scripts/
skills/gen-test-code/       SKILL.md, guidelines/ (guidebook, kover snippet), references/, scripts/
skills/gen-test-report/     SKILL.md, templates/, scripts/
input/fixture/              workspace mini tổng hợp để chạy thử script (xem RUNBOOK.md mục 5)
output/fixture/             kết quả chạy thử trên fixture (sinh lại được)
```
