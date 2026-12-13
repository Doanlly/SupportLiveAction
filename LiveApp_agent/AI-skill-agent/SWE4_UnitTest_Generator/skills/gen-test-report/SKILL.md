---
name: gen-test-report
description: Sinh Unit Test Report Markdown (SWE.4) cho một component LiveApp từ rows JSON + JUnit XML + Kover XML (hoặc báo cáo STATIC/hand-over khi chưa chạy Gradle), điền lại Actual result / Evaluation / Tested On vào test-case spec, rồi verify bằng script
---

## Usage

Dùng khi test đơn vị của component đã được hiện thực (và, nếu có thể, đã chạy) và cần ra **Unit Test Report** dạng Markdown.

**Vị trí pipeline: `gen-test-case` -> `gen-test-code` -> `gen-test-report`.** Skill này không viết test code và không thiết kế test case — chỉ biến bằng chứng của hai bước trước thành báo cáo. **Text-only**: báo cáo là Markdown (bảng + văn bản), không sơ đồ/hình (`DIAGRAM_MODE=text`; `[DORMANT: DIAGRAM_MODE=puml]` không có bước nào ở skill này).

| Vai trò | Đường dẫn | Ghi chú |
|---|---|---|
| Test case rows | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_rows.json` | Output của `gen-test-case`. Một row = một test case → cột `Total TC`. |
| SDD (Unit ID, SRS) | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` §2.2 | Dùng để lấy Unit ID, version, và danh sách SRS ID mà SDD viện dẫn (bảng Requirement coverage). |
| Kết quả thực thi | `src/<module>/build/test-results/<task>/TEST-*.xml` (`test` hoặc `testDebugUnitTest`) | Một JUnit XML cho mỗi test class → Pass / Fail / Blocked. Task tự dò; nhiều thư mục → `--results-dir`. |
| Báo cáo HTML thực thi (tùy chọn) | `src/<module>/build/reports/tests/<task>/classes/<FQCN>.html` | Chỉ để chỉ số dòng cho Evidence (best effort). |
| Coverage | `src/<module>/build/reports/kover/report.xml` (hoặc `reportDebug.xml`) | Kover XML (định dạng giống JaCoCo): LINE → Statement %, BRANCH → Branch %. Tạo bằng `gradlew :<module>:koverXmlReport`. |
| Kết quả Device/Manual | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestcase_<Component>_manual_results.json` | Tùy chọn — chủ dự án ghi kết quả row `Device`/`Manual` (xem bên dưới). |
| Thông tin tool/baseline | `gradle/libs.versions.toml` hoặc `src/<module>/build.gradle.kts` (nếu có), `git rev-parse --short HEAD` (nếu có repo) | Ô "Test tool/framework" và "SW version/baseline". Không có → `n/a`. |
| Template báo cáo (chỉ đọc) | `skills/gen-test-report/templates/LD_SWE4_Unit_Test_Report_Template.md` | 8 mục; đặt placeholder `{{...}}`. |

| Output | Đường dẫn |
|---|---|
| Rows JSON + test-case spec đã điền kết quả (bước 2) | `_work/..._rows.json` (cập nhật tại chỗ) và `docs/SWE.4/<Component>/LD_SWE4_UnitTestcase_<Component>.md` (render lại) |
| Dữ liệu thu thập (audit trail) | `docs/SWE.4/<Component>/_work/LD_SWE4_UnitTestReport_<Component>_data.json` |
| Báo cáo cuối | `docs/SWE.4/<Component>/LD_SWE4_UnitTestReport_<Component>.md` |

## Hai chế độ (`--mode auto|run|static`)

| Chế độ | Khi nào | Báo cáo |
|---|---|---|
| **run** | Có JUnit XML (và Kover XML) thật từ Gradle | Số liệu thật: Pass/Fail/Blocked từ XML; coverage từ Kover; verdict `PASS`/`FAIL ...`. `rows` JSON phải được suy lại từ XML đúng bằng rows JSON đã điền (reproducibility). |
| **static (hand-over)** | Không có XML (chưa có Gradle/JDK) | Mọi row Auto = `Planned`; coverage `n/a`; verdict `NOT EXECUTED - MANUAL HAND-OVER`; §8 liệt kê lệnh để chủ dự án tự chạy. **Lỗi** nếu rows JSON đã chứa Pass/Fail/Blocked mà không có XML (không bịa số). |

`--mode auto` (mặc định): có XML → run, không có → static. Cả hai chế độ đều phải qua `verify_report.py`.

## How to run

Từ thư mục agent (Windows: `py -I`; `--root` mặc định = `LD_WORKSPACE` hoặc thư mục chứa `docs/`/`src/` ở trên `AI-skill-agent`):

```
py -I skills\gen-test-report\scripts\fill_testcase_results.py <Component> [--root <ws>] [--module <dir>] [--results-dir <dir>]
py -I skills\gen-test-report\scripts\build_report.py          <Component> [--root <ws>] [--mode auto|run|static] [--tester <name>] [--exec-date YYYY-MM-DD] [--line-target 90] [--branch-target 80] [--defects total,closed,resolved,in-progress,new] [--defect-id <Unit>=<ID>] [--env-note "<text>"]
py -I skills\gen-test-report\scripts\verify_report.py         <Component> [--root <ws>] [--strict] [--no-recompute]
```

`build_report.py` idempotent: mỗi lần chạy bắt đầu từ template nguyên bản. `verify_report.py` phải in `RESULT: PASS`.

## Steps

1. **Kiểm evidence tồn tại** — rows JSON; nếu RUN: ≥ 1 `TEST-*.xml` + Kover XML. Thiếu cái nào → tuỳ trường hợp: chạy STATIC mode (không có XML), hoặc dừng và báo bước pipeline nào cần chạy (rows JSON thiếu = chạy `gen-test-case`). Không bao giờ điền báo cáo bằng số giả định.
2. **Điền kết quả vào test case** bằng `fill_testcase_results.py <Component>` (xem *Test case results back-fill*). Đây là nơi DUY NHẤT `Test Steps.Actual result` / `Evaluation` / `Tested On` được điền — `gen-test-case` luôn để `Planned`/`Manual` và trống vì test chưa chạy. (Bỏ bước này ở STATIC mode.)
3. **Sinh báo cáo** bằng `build_report.py <Component>`.
4. **Verify** bằng `verify_report.py <Component>` (xem *Verification*). Sửa generator, không sửa tay báo cáo.
5. **Cập nhật QA log** (`docs/SWE.4/QA/LD_SWE4_QA_Log.md`): mọi row Fail → thêm `D-nnn` (và `--defect-id <Unit>=D-nnn` khi build lại); các `A-nnn` mới phát sinh khi đọc kết quả.
6. **Báo cáo cho người dùng**: số unit, số TC (kèm breakdown Evaluation), coverage, đường dẫn output, mọi lệch khỏi template, số SRS ID chưa có test, danh sách row Manual đang chờ. Nếu rows có `change_status`: thêm số `new`/`changed`/`unchanged` và Evaluation của row `new`/`changed`, cộng các row trong `_obsolete.json`.

## Test case results back-fill (mapping spec mục 13)

`fill_testcase_results.py` cập nhật rows JSON tại chỗ và render lại `LD_SWE4_UnitTestcase_<Component>.md` (qua `ld_render`) — file Markdown không bao giờ sửa tay. Quy tắc (`skills/gen-test-case/templates/Mapping_SDD_Testcode_To_Testcase.md` mục 13):

- **Row → test**: `test_ref` (`<TestClass>.<kotlinMethod>`, test cũ đã map) nếu có; nếu không, class `<feature>Test`, method = tên row bỏ `SWUT_` (`<init>` → `init`) — quy tắc đặt tên của `gen-test-code`. Join dùng tên đã chuẩn hóa (bỏ `()`), **hoặc** token `SWUT_<method>_<NNN>` có trong tên/`@DisplayName` hiển thị của testcase (hỗ trợ `@ParameterizedTest`: mọi lần gọi của một row gộp lại: có failure → Fail, có skipped → Blocked, còn lại Pass). `build_report.py` đếm kết quả của một unit trên `<feature>Test` cộng mọi class được `test_ref` của các row của nó nêu tên.
- Kết quả đến từ lần chạy FULL suite của `gen-test-code`, nên một lần chạy incremental vẫn điền lại mọi row; row `unchanged` chỉ nhận kết quả mới.
- **Evaluation**: `<testcase>` sạch → `Pass`; `<failure>`/`<error>` → `Fail`; `<skipped>` (`@Disabled`/`Assumptions`) → `Blocked`; không có `<testcase>` → `Planned`. Row `Device`/`Manual`: có bản ghi trong `manual_results.json` → `Pass`/`Fail` theo bản ghi; không → `Manual`.
- **Tested On**: ngày của `<testsuite timestamp>`, ISO `YYYY-MM-DD`. `Planned`/`Manual` → trống.
- **Test Steps.Actual result**: `Result:` + các dòng đánh số (Pass: các dòng Expected result bỏ chú thích nguồn trong ngoặc; Fail: `1. Test failed: <failure message>`; Blocked: `1. Test skipped (@Disabled) - not executed`) + `Evidence: <đường dẫn XML từ workspace root> (testcase "<tên>", time <t>s[; HTML <path> line <n>])` — HTML chỉ khi tìm được (best effort). `Planned`/`Manual` → trống.
- Thư mục Gradle chứa `build/` được dò tự động dưới `src/<module>/build/test-results/` (đúng một thư mục `test` hoặc `testDebugUnitTest`); có nhiều → `--results-dir`.
- Script FAIL khi không có JUnit XML nào (RUN mode), và WARN về testcase đã chạy mà không khớp row nào (in danh sách).
- Kiểm tay: mở Evidence của 3 row bất kỳ và xác nhận testcase đó có đúng tên/kết quả trong XML.

`manual_results.json` (chủ dự án ghi tay sau khi chạy `androidTest`/checklist):

```json
{
  "SWUT_findMatches_011": {
    "evaluation": "Pass",
    "date": "2026-12-20",
    "result": "p95 = 212 ms on 5 devices (budget 300 ms)",
    "evidence": "docs/SWE.4/Matcher/evidence/latency_2026-12-20.csv"
  }
}
```

## Cấu trúc báo cáo (cell map)

| Mục | Nội dung | Nguồn |
|---|---|---|
| §1 Test information | Project, Test environment, Test tool/framework (+ phiên bản từ catalog nếu có), SW version/baseline, SDD + version, Execution mode, Execution date, Tester, Coverage targets, Evidence | CLI + metadata |
| §2 Test summary | Units, Total TC, Pass, Fail, Blocked, Planned, Manual, Statement/Branch coverage (có trọng số theo SUT), Units Passed/Failed, Units below coverage target, **Verdict** | Tổng hợp từ §3 |
| §3 Detailed info | Một dòng mỗi class SUT theo thứ tự xuất hiện trong rows JSON: No, Unit ID (rỗng cho non-unit), Unit name, Total TC, Pass, Fail, Blocked, Planned, Manual, Statement %, Branch %, Coverage gate, Coverage reference, Unit Result, Defect ID, Remark | Rows JSON + JUnit XML + Kover XML + SDD §2.2 |
| §4 Requirement coverage | Mỗi mã SRS (từ `requirement_refs` + mã SDD viện dẫn): số row, Pass/Fail/Blocked/Planned/Manual, Status (`Verified` / `Partially verified` / `Not verified`), danh sách row; dòng riêng "SRS ID được SDD viện dẫn nhưng CHƯA có test case" | Rows JSON + SDD |
| §5 Failed/blocked/planned | Row không Pass (trừ Manual) kèm lý do (từ message hoặc marker `// SKIPPED:`) | Rows + marker trong test code |
| §6 Manual/device | Row `Device`/`Manual` kèm cách chạy/ghi kết quả | Rows + `manual_results.json` |
| §7 Defect summary | Total/Closed/Resolved/In progress/New & reopen (`--defects`) | CLI + QA log |
| §8 Deviations / assumptions / hand-over | Marker SKIPPED/OBSOLETE, ghi chú phạm vi coverage, định dạng ngày; ở STATIC mode: lệnh chạy cho chủ dự án | Test code + mode |

Không bao giờ sửa template; không thêm cột/mục ngoài template (muốn thêm → sửa template và `build_report.py` cùng lúc, rồi cập nhật `verify_report.py`).

## Cách tính số liệu

- **Pass / Fail / Blocked** từ trạng thái từng row (join bằng `test_of` + token ID, xem trên). **Row-based**: một `@ParameterizedTest` = một row dù có bao nhiêu lần gọi (A-012).
- **Planned** = row Auto mà `gen-test-code` không sinh được test chạy được (comment-out/chưa hiện thực, vd bị bỏ bởi quy tắc 3-retry). Số âm / dư testcase không có row là WARN (rows JSON và code lệch nhau).
- **Manual** = row `Device`/`Manual` chưa có kết quả tay. Không tính vào Unit Result nhưng hiện ở §6 và là WARN "pending".
- **Unit Result**: `Pass` **chỉ khi** unit không có Fail, không có Blocked **và** không có Planned; còn lại `Fail`. (Manual không làm đổi kết quả — A-004.)
- **Coverage**: Statement = `LINE covered / (covered + missed)`, Branch = `BRANCH covered / (covered + missed)`. Cộng cả class lồng/companion (`Foo$Bar`, `Foo$Companion`) vào class ngoài; hàm top-level → facade `<File>Kt`; `<class>` không có counter (interface) bị bỏ qua — không tính là chưa phủ; class không có branch nào → `100` (không có gì để phủ). Chỉ các class SUT (đã giới hạn bởi `kover-exclude.txt`) được tính. **Coverage gate** = `MET` nếu LINE ≥ `--line-target` (mặc định 90) và BRANCH ≥ `--branch-target` (mặc định 80), ngược lại `NOT MET`; thông tin, không đổi Unit Result (A-002).
- **Summary** tính trọng số trên tổng counter (không trung bình cộng của %).
- **Verdict**: `PASS` khi mọi unit `Pass`; `FAIL - <n> unit(s) not Pass` khác; STATIC: `NOT EXECUTED - MANUAL HAND-OVER`.
- **Defect summary** mặc định 0; Fail cần defect ID thật (`--defect-id <Unit>=<ID>`, ghi vào QA log `D-nnn`) — script cảnh báo khi `Fail > 0` mà thiếu.

## Verification (bắt buộc)

`py -I skills\gen-test-report\scripts\verify_report.py <Component>` đọc lại báo cáo từ đĩa và kiểm 6 nhóm:

1. **Template fidelity** — các heading bằng template; không còn `{{placeholder}}`/`[placeholder]`; báo cáo bằng đúng bản render mới của data JSON (= không có sửa tay).
2. **Text-only policy** — không có khối code `plantuml`/`mermaid`/`dot`/`uml`, không link ảnh, không file `.puml/.png/.svg/.mmd` cạnh báo cáo.
3. **Row arithmetic** — mỗi unit: Total TC = Pass + Fail + Blocked + Planned + Manual; quy tắc Unit Result; coverage trong 0..100 hoặc `n/a`; coverage gate nhất quán.
4. **Summary** — mọi số §2 tính lại từ bảng §3; verdict tính lại.
5. **Rows JSON** — hợp lệ theo schema; tổng Evaluation bằng báo cáo.
6. **Reproducibility** — data JSON được suy lại từ evidence THÔ (rows JSON + JUnit XML + Kover XML, cùng tham số) và phải giống hệt (bỏ qua ở STATIC mode hoặc với `--no-recompute`).

WARN (không làm fail trừ khi `--strict`): Fail thiếu defect ID, coverage dưới ngưỡng, testcase không có row, mã SRS không có test, row Manual đang chờ, chế độ STATIC. Báo cáo chỉ được giao khi script in `RESULT: PASS` (STATIC: `RESULT: PASS (STATIC/HAND-OVER - no execution evidence)`).

## Hard rules

1. **Không bịa số.** Mọi con số truy về rows JSON, một JUnit XML hoặc Kover XML; data JSON là audit trail. Không có XML → STATIC mode, không Pass giả.
2. **Template là chỉ-đọc.** Báo cáo ghi vào `docs/SWE.4/<Component>/`. Không sửa template.
3. **Version/ngày hiệu lực/phê duyệt là việc của chủ tài liệu** — script không tự ký/duyệt; `Tester` lấy từ `--tester` (mặc định `git config user.name`, rồi biến môi trường `USERNAME`).
4. **Sinh lại thay vì vá tay.** Báo cáo sai → sửa generator/nguồn và sinh lại; sửa tay làm hỏng kiểm fidelity và mất ở lần chạy sau.
5. **Fail cần defect** — Fail > 0 mà không có defect ID là báo cáo chủ dự án sẽ từ chối; script cảnh báo, skill phải xử lý (QA log `D-nnn`) trước khi giao.
6. **Báo mọi lệch khỏi template** trong tóm tắt cuối.
7. **Text-only** (TEXT_ONLY_OUTPUT_POLICY): không ảnh/sơ đồ/mermaid trong báo cáo hay trong thư mục output.
