# RUNBOOK - SWE4_UnitTest_Generator (LiveApp)

Sổ tay vận hành cho chủ dự án và cho agent. Mọi lệnh chạy từ thư mục agent `AI-skill-agent\SWE4_UnitTest_Generator\` (PowerShell). Quy tắc nền: `CLAUDE.md`, `_COMMON\*.md`.

## 1. Kiểm môi trường (một lần mỗi phiên)

```powershell
py -I --version                                   # Python 3.9+ ; "python"/"python3" có thể là stub Microsoft Store -> dùng "py -I"
java -version                                     # JDK 17+ (tùy chọn - chỉ cần cho RUN mode)
Test-Path <workspace>\gradlew.bat                 # Gradle wrapper (tùy chọn)
Test-Path <workspace>\src\<module>\build.gradle.kts
Test-Path <workspace>\docs\SWE.3\<Component>\LD_SWE3_SDD_<Component>.md
```

- `<workspace>` = thư mục chứa `docs\` và `src\` (mặc định: cha của `AI-skill-agent`, hoặc biến `LD_WORKSPACE`, hoặc `--root`).
- Có `gradlew.bat` + JDK + `build.gradle(.kts)` của module -> **RUN mode**. Thiếu bất kỳ -> **STATIC mode** (sinh test + verify tĩnh + bàn giao MANUAL). Ghi quyết định vào QA log (`A-003`, `Q-001`).
- Script chỉ dùng thư viện chuẩn Python; không cần `pip install`.

## 2. Phiên chạy điển hình (một component)

Thay `<C>` = Component (vd `Matcher`), `<m>` = module (vd `matcher`; mặc định tự suy ra bằng kebab-case).

```powershell
# 0. QA log (lần đầu)
New-Item -ItemType Directory -Force <workspace>\docs\SWE.4\QA | Out-Null
Copy-Item skills\gen-test-case\templates\LD_SWE4_QA_Log_Template.md <workspace>\docs\SWE.4\QA\LD_SWE4_QA_Log.md   # nếu chưa có

# 1. gen-test-case  (agent thiết kế rows JSON theo SKILL.md; script hỗ trợ)
py -I skills\gen-test-case\scripts\sdd_parse.py <C> --check            # SDD đọc được chưa
py -I skills\gen-test-case\scripts\scan_source.py <C>                  # kiểm kê class: unit / non-unit / excluded
#    ... agent ghi docs\SWE.4\<C>\_work\LD_SWE4_UnitTestcase_<C>_rows.json ...
py -I skills\gen-test-case\scripts\build_testcases.py <C>              # validate + render LD_SWE4_UnitTestcase_<C>.md
py -I skills\gen-test-case\scripts\fingerprint.py snapshot <C>         # ghi baseline (full run)

# 2. gen-test-code  (agent viết src\<m>\src\test\kotlin\**\*Test.kt theo rows)
py -I skills\gen-test-case\scripts\scan_source.py <C> --write-kover-exclude    # RUN mode: giới hạn Kover vào class SUT
py -I skills\gen-test-code\scripts\verify_tests_static.py <C>                  # luôn chạy; STATIC mode: kết thúc ở đây
.\gradlew.bat :<m>:test --console=plain                                         # RUN mode (module Android library: :<m>:testDebugUnitTest)
.\gradlew.bat :<m>:koverXmlReport --console=plain                               # RUN mode (xem lưu ý Kover bên dưới)
py -I skills\gen-test-case\scripts\fingerprint.py refresh-tests <C>

# 3. gen-test-report
py -I skills\gen-test-report\scripts\fill_testcase_results.py <C>              # (RUN) điền kết quả vào rows + .md
py -I skills\gen-test-report\scripts\build_report.py <C> [--tester <name>]      # --mode auto: có XML -> run, không -> static
py -I skills\gen-test-report\scripts\verify_report.py <C>                       # phải in RESULT: PASS
```

Kết quả: `docs\SWE.4\<C>\LD_SWE4_UnitTestcase_<C>.md`, `LD_SWE4_UnitTestReport_<C>.md`, `_work\*.json`.

Gradle gotchas:
- Kover task tên có thể khác theo phiên bản/Android variant (`koverXmlReportDebug`). Xem `.\gradlew.bat :<m>:tasks --all | Select-String kover`. File XML: `src\<m>\build\reports\kover\report.xml` (hoặc `reportDebug.xml`) - script tự dò.
- Nhiều thư mục `build\test-results\<task>\` -> truyền `--results-dir`.
- Cấu hình Gradle cần có: xem `skills\gen-test-code\guidelines\kover-config.gradle.kts` (chưa kiểm chứng với phiên bản Kover cụ thể - ghi `A-nnn` nếu phải sửa).

## 3. Chạy incremental (khi SDD / mã / test đổi)

```powershell
py -I skills\gen-test-case\scripts\fingerprint.py snapshot <C> --out docs\SWE.4\<C>\_work\LD_SWE4_UnitTestcase_<C>_fingerprint.new.json
py -I skills\gen-test-case\scripts\fingerprint.py diff docs\SWE.4\<C>\_work\LD_SWE4_UnitTestcase_<C>_fingerprint.json docs\SWE.4\<C>\_work\LD_SWE4_UnitTestcase_<C>_fingerprint.new.json
```

Diff rỗng = không cần làm gì. Có thay đổi -> `gen-test-case` SKILL.md bước 3I (chỉ row bị ảnh hưởng; không đánh số lại; row bỏ -> `_obsolete.json`). Sau đó `gen-test-code` chỉ viết `new`/`changed`, vẫn chạy full suite (regression). Khi xong: đổi tên `..._fingerprint.new.json` thành `..._fingerprint.json`.

## 4. Row Device / Manual

Row `Device` (androidTest: độ trễ thật NFR-PERF-001, FGS, pin...) và `Manual` (checklist) có `Evaluation = Manual` cho tới khi chủ dự án chạy xong và ghi kết quả:

```powershell
.\gradlew.bat :<m>:connectedDebugAndroidTest --tests "<FQCN>"      # cần thiết bị/emulator
# ghi docs\SWE.4\<C>\_work\LD_SWE4_UnitTestcase_<C>_manual_results.json  (định dạng: gen-test-report\SKILL.md)
py -I skills\gen-test-report\scripts\fill_testcase_results.py <C>
py -I skills\gen-test-report\scripts\build_report.py <C>
py -I skills\gen-test-report\scripts\verify_report.py <C>
```

## 5. Smoke test với fixture tổng hợp (không cần Gradle)

`input\fixture\` là workspace mini giả lập (SDD một unit `Matcher`, 2 file Kotlin, test JUnit 5, JUnit XML + Kover XML viết tay) - **số liệu là giả**, chỉ để chứng minh script chạy được. Rows mẫu ở `input\fixture\sample\`.

```powershell
$R = @('--root','input\fixture','--out-dir','output\fixture\SWE.4\Matcher')
New-Item -ItemType Directory -Force output\fixture\SWE.4\Matcher\_work | Out-Null
Copy-Item input\fixture\sample\LD_SWE4_UnitTestcase_Matcher_rows.json output\fixture\SWE.4\Matcher\_work\
py -I skills\gen-test-case\scripts\sdd_parse.py Matcher @R --check
py -I skills\gen-test-case\scripts\scan_source.py Matcher @R
py -I skills\gen-test-case\scripts\build_testcases.py Matcher @R
py -I skills\gen-test-code\scripts\verify_tests_static.py Matcher @R
py -I skills\gen-test-report\scripts\fill_testcase_results.py Matcher @R
py -I skills\gen-test-report\scripts\build_report.py Matcher @R --tester fixture-run --env-note "synthetic fixture evidence (hand-written JUnit/Kover XML) - not a real Gradle run"
py -I skills\gen-test-report\scripts\verify_report.py Matcher @R
```

Kỳ vọng: `check: OK`; `RESULT: PASS` ở `verify_tests_static.py` và `verify_report.py`; báo cáo: 15 TC (13 Pass, 1 Planned, 1 Manual), Unit `ForbiddenPhraseMatcher` = Fail vì còn 1 Planned (bị bỏ theo 3-Retry), `SyllableNormalizer` = Pass; verdict `FAIL - 1 unit(s) not Pass`. STATIC mode trên fixture: đặt rows ban đầu (chưa điền kết quả), chạy `build_report.py ... --mode static` -> verdict `NOT EXECUTED - MANUAL HAND-OVER`.

## 6. Xử lý sự cố

| Triệu chứng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| `workspace root not found` | Không có `docs\`/`src\` cạnh `AI-skill-agent` | Truyền `--root <workspace>` hoặc đặt `LD_WORKSPACE` |
| `rows JSON not found` | Chưa chạy gen-test-case | Chạy bước 1 |
| `sdd_parse --check` báo thiếu Method ID/bảng | SDD chưa đủ chi tiết (việc của SWE.3) | Ghi `Q-nnn`; row bị ảnh hưởng gắn `Mandatory-review`; không sửa SDD ở đây |
| `verify_tests_static` FAIL "missing KDoc tag" | Test thiếu `ID:`/`Unit ID:`/`Method ID:`/mã SRS | Bổ sung KDoc theo `gen-test-code\SKILL.md` bước 2b |
| `build_report` báo `static mode ... rows already hold executed results` | Rows JSON có Pass/Fail nhưng không có JUnit XML | Chạy lại Gradle để có XML, hoặc đặt lại rows về `Planned` (chạy lại `build_testcases`); không bịa evidence |
| `several test-result folders` | Cả `test` và `testDebugUnitTest` đều có | `--results-dir <đường dẫn>` |
| Row `Planned` dù test tồn tại | Tên test/`@DisplayName` không có token `SWUT_<method>_<NNN>` | Sửa tên test theo guidebook (không sửa row) |
| Tiếng Việt lỗi ký tự trên console | Console cp1252 | Script đã ép UTF-8; dùng `chcp 65001` nếu terminal vẫn lỗi |
| `verify_report` FAIL "not reproducible" | XML/Kover/rows đổi sau khi build | Chạy lại `build_report.py` rồi verify |
| Coverage `n/a` | Không có Kover XML | Chạy `koverXmlReport` hoặc chấp nhận STATIC |

## 7. Bảo trì repo agent

- Thêm/sửa skill: cập nhật `SKILL.md` + `README.md`; giữ mapping spec là nguồn rule duy nhất cho các field.
- Sửa script: `py -I -m py_compile <file>` cho mọi `.py`, rồi chạy lại smoke test mục 5 (phải `RESULT: PASS`).
- Không commit/push từ agent. Không tham chiếu `C:\AProject`.
