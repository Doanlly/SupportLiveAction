# EVIDENCE — chạy thật các tool của skill trên `sample/`

Ngày chạy: 2026-12-13 · Python 3.14.5 · Windows 11 · cwd = thư mục skill `SWE1_Functional_Analysis` · mọi lệnh dạng `py -3 -I` (stdlib).
`<SRS_NGUON>` = `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md` (read-only).
Các lệnh GHI (write_scenario_field, generate_toc) chạy trên bản sao trong thư mục tạm của skill (đã xóa sau khi chạy); file `LD_SWE1_LiveGuardian_SRS.md` KHÔNG bị ghi trong lần chạy này (mục lục của nó đã được `generate_toc` sinh ở bước dựng mẫu; E5e xác nhận còn mới).
Kết quả dưới đây do một script thu thập chạy đúng các lệnh này và dán nguyên văn stdout/stderr + exit code (script thu thập không thuộc skill, không lưu lại). Không có bước nào được tả mà chưa chạy.

## E1. Kiểm kê ID nguồn (Bước 0, 2b)

### E1a. Tổng số ID trong SRS nguồn

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --list-ids
```
Output (dòng cuối của danh sách, exit code 0):
```text
Total: 135 ID(s) - A=6, AC=8, BG=5, BR=8, C=4, FR=55, G=12, NFR=17, RK=6, S=14
```

### E1b. Liệt kê ID trong phạm vi Function LiveGuardian

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --list-ids --scope-ids FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001
```
Output (exit code 0):
```text
# Source IDs in Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md (scope: FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001)

| # | ID | Kind | Release | Text (from source spec) |
|---|---|---|---|---|
| 1 | FR-LIVE-005 | FR | MVP | Guardian: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ. Cảnh báo t... |
| 2 | FR-LIVE-006 | FR | MVP | Cảnh báo theo mức: |
| 3 | AC-LIVE-006 | AC | - | Given đang live; When người nói "trị dứt điểm"; Then trong ≤300ms (p95) viền đỏ nhấp nh... |
| 4 | FR-LIVE-007 | FR | MVP | Nhắc câu bắt buộc. Điều kiện kích hoạt: đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc n... |
| 5 | BR-007 | BR | - | Kiểm soát báo động giả: |
| 6 | BR-008 | BR | - | Câu bắt buộc TPBVSK: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế t... |
| 7 | NFR-PERF-001 | NFR | - | Từ partial result đến cảnh báo từ cấm ≤300ms (p95) · Log thời điểm trên 5 thiết bị tham... |

Total: 7 ID(s) - AC=1, BR=2, FR=3, NFR=1
Step 0: map every ID above to a Feature/UC candidate (or to 'out of this Function' with the owner's OK).
```

## E2. Coverage (Bước 3/4) — phủ ID nguồn bởi cột Source reference

### E2a. Kết quả thật trên sample (kỳ vọng PASS)

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --srs sample\LD_SWE1_LiveGuardian_SRS.md --scope-ids FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001
```
Output (exit code 0):
```text
# Coverage report (CV5) - Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md vs LD_SWE1_LiveGuardian_SRS.md - scope: FR-LIVE-005..007,AC-LIVE-006,BR-007,BR-008,NFR-PERF-001

| # | ID | Text | Status | Cited in |
|---|---|---|---|---|
| 1 | FR-LIVE-005 | Guardian: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ. Cảnh báo t... | ✅ Cited | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_003 |
| 2 | FR-LIVE-006 | Cảnh báo theo mức: | ✅ Cited | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002 |
| 3 | AC-LIVE-006 | Given đang live; When người nói "trị dứt điểm"; Then trong ≤300ms (p95) viền đỏ nhấp nh... | ✅ Cited | LD_GuardianAlert_UC_001_SC_MAIN_001 |
| 4 | FR-LIVE-007 | Nhắc câu bắt buộc. Điều kiện kích hoạt: đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc n... | ✅ Cited | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| 5 | BR-007 | Kiểm soát báo động giả: | ✅ Cited | LD_GuardianAlert_UC_001_SC_EDGE_001 |
| 6 | BR-008 | Câu bắt buộc TPBVSK: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế t... | ✅ Cited | LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 |
| 7 | NFR-PERF-001 | Từ partial result đến cảnh báo từ cấm ≤300ms (p95) · Log thời điểm trên 5 thiết bị tham... | ✅ Cited | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001 |

Summary: ✅ Cited: 7  ⚠️ §6 only: 0  ❌ NOT CITED: 0  ⏭ Deferred: 0  ⏭ Excluded: 0  · Out of scope: 128  · Informational: 0

PASS (CV5-Lite) - every in-scope ID is cited, deferred or excluded.
```

### E2b. Negative: thêm FR-LIVE-008 (chưa có scenario) vào phạm vi — kỳ vọng FAIL exit 1

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --srs sample\LD_SWE1_LiveGuardian_SRS.md --scope-ids FR-LIVE-005..008,BR-007
```
Output (exit code 1):
```text
| 4 | FR-LIVE-008 | Đồng hồ đạo diễn: thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp. | ❌ NOT CITED | - |
| 5 | BR-007 | Kiểm soát báo động giả: | ✅ Cited | LD_GuardianAlert_UC_001_SC_EDGE_001 |

Summary: ✅ Cited: 4  ⚠️ §6 only: 0  ❌ NOT CITED: 1  ⏭ Deferred: 0  ⏭ Excluded: 0  · Out of scope: 130  · Informational: 0

FAIL (CV5-Lite) - 1 ID(s) not fully accounted for. Resolve each: add a Scenario / add the ID to the Source reference of an existing Scenario (multicase: 'ID (case N of M): ...') / defer or exclude WITH the owner's confirmation.
```

### E2c. Cùng phạm vi nhưng loại trừ FR-LIVE-008 (giả định chủ dự án đã confirm loại trừ) — kỳ vọng PASS

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --srs sample\LD_SWE1_LiveGuardian_SRS.md --scope-ids FR-LIVE-005..008,BR-007 --exclude-ids FR-LIVE-008
```
Output (exit code 0):
```text

Summary: ✅ Cited: 4  ⚠️ §6 only: 0  ❌ NOT CITED: 0  ⏭ Deferred: 0  ⏭ Excluded: 1  · Out of scope: 130  · Informational: 0

PASS (CV5-Lite) - every in-scope ID is cited, deferred or excluded.
```

### E2d. Negative: bỏ BR-007 khỏi Source reference (chỉ còn ở mục 6) — kỳ vọng PASS kèm cảnh báo '§6 only'

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --srs _scratch/cov_neg.md --scope-ids FR-LIVE-005..007,BR-007
```
Output (exit code 0):
```text
| 4 | BR-007 | Kiểm soát báo động giả: | ⚠️ Cited (§6 only) | §6: LD_GuardianAlert_UC_001_SC_EDGE_001 |

Summary: ✅ Cited: 3  ⚠️ §6 only: 1  ❌ NOT CITED: 0  ⏭ Deferred: 0  ⏭ Excluded: 0  · Out of scope: 131  · Informational: 0

PASS (CV5-Lite) - every in-scope ID is cited, deferred or excluded. 1 ID(s) only in §6: add them to a Source reference row.
```

### E2e. Như E2d với --strict — kỳ vọng FAIL exit 1

Command:
```
py -3 -I tools/check_requirement_coverage.py --source-spec "<SRS_NGUON>" --srs _scratch/cov_neg.md --scope-ids FR-LIVE-005..007,BR-007 --strict
```
Output (exit code 1):
```text
Summary: ✅ Cited: 3  ⚠️ §6 only: 0  ❌ NOT CITED: 1  ⏭ Deferred: 0  ⏭ Excluded: 0  · Out of scope: 131  · Informational: 0

FAIL (CV5-Lite) - 1 ID(s) not fully accounted for. Resolve each: add a Scenario / add the ID to the Source reference of an existing Scenario (multicase: 'ID (case N of M): ...') / defer or exclude WITH the owner's confirmation.
```

## E3. Screen coverage (soft) — đối chiếu S01-S14 của SRS nguồn

### E3a. --expect S10

Command:
```
py -3 -I tools/check_screen_coverage.py --source-spec "<SRS_NGUON>" --srs sample\LD_SWE1_LiveGuardian_SRS.md --expect S10
```
Output (exit code 0):
```text
# Screen coverage (soft) - LD_SWE1_LiveGuardian_SRS.md

| Screen | Name | Mentioned in | Status |
|---|---|---|---|
| S10 | Live Mode | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_003, LD_GuardianAlert_UC_001_SC_EDGE_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 | OK |

Summary: used=1 expected-missing=0 format-problems=0 (soft check, exit 0)
```

### E3b. Negative: --expect S10,S11 (S11 không dùng trong Function này) — soft check, vẫn exit 0

Command:
```
py -3 -I tools/check_screen_coverage.py --source-spec "<SRS_NGUON>" --srs sample\LD_SWE1_LiveGuardian_SRS.md --expect S10,S11
```
Output (exit code 0):
```text
| Screen | Name | Mentioned in | Status |
|---|---|---|---|
| S10 | Live Mode | LD_GuardianAlert_UC_001_SC_MAIN_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_GuardianAlert_UC_001_SC_ALTERNATE_002, LD_GuardianAlert_UC_001_SC_ALTERNATE_003, LD_GuardianAlert_UC_001_SC_EDGE_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_MandatoryPhrase_UC_001_SC_MAIN_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_001, LD_MandatoryPhrase_UC_001_SC_ALTERNATE_002, LD_MandatoryPhrase_UC_001_SC_EDGE_001 | OK |
| S11 | Báo cáo | - | MISSING (expected by this Function) |

Summary: used=1 expected-missing=1 format-problems=0 (soft check, exit 0)
```

## E4. check_context_tables (mục 2 System Context)

### E4a. Trên sample

Command:
```
py -3 -I tools/check_context_tables.py sample\LD_SWE1_LiveGuardian_SRS.md
```
Output (exit code 0):
```text
check_context_tables: 0 error(s), 0 warning(s) in sample\LD_SWE1_LiveGuardian_SRS.md
```

### E4b. Negative: xóa dòng IF-HAPTIC khỏi bảng 2.1 (scenario vẫn tham chiếu) — kỳ vọng lỗi E-IFREF

Command:
```
py -3 -I tools/check_context_tables.py _scratch/ctx_neg.md
```
Output (exit code 1):
```text
ERROR E-IFREF LD_GuardianAlert_UC_001_SC_MAIN_001: interface IF-HAPTIC is not defined in the 2.1 interface table
check_context_tables: 1 error(s), 0 warning(s) in _scratch/ctx_neg.md
```

## E5. generate_toc (mục lục) và so với update_toc.py của umbrella

### E5a. --check khi mục lục rỗng — kỳ vọng OUT OF DATE exit 1

Command:
```
py -3 -I tools/generate_toc.py --file _scratch/toc_a.md --check
```
Output (exit code 1):
```text
OUT OF DATE: ToC differs from the current headings -- run without --check to refresh
```

### E5b. Ghi mục lục

Command:
```
py -3 -I tools/generate_toc.py --file _scratch/toc_a.md
```
Output (exit code 0):
```text
OK refreshed ToC between markers (29 entries)
```

### E5c. --check sau khi ghi — kỳ vọng up to date exit 0

Command:
```
py -3 -I tools/generate_toc.py --file _scratch/toc_a.md --check
```
Output (exit code 0):
```text
OK ToC up to date (29 entries)
```

### E5d. So với `update_toc.py` của umbrella (chạy trên bản sao thứ hai, exit code 0)

- So sánh từng dòng (sau khi chuẩn hóa xuống dòng): **GIỐNG HỆT** (513 dòng mỗi file).
- Khác biệt duy nhất ở mức byte: `update_toc.py` ghi CRLF trên Windows, `generate_toc.py` giữ nguyên kiểu xuống dòng của file (file mẫu là LF). Mục lục sinh ra khớp nhau từng dòng.

### E5e. Chạy lại trên `sample/LD_SWE1_LiveGuardian_SRS.md` (mục lục đã sinh trước đó bằng chính tool này: kỳ vọng no-op)
```text
OK ToC already up to date (29 entries) - file unchanged  (exit 0)
OK ToC up to date (29 entries)  (exit 0)
```

## E6. write_scenario_field (ghi/sửa 1 Scenario) — chạy trên bản sao

### E6a. patch-field Dependency với --dry-run (content-file có BOM) — không ghi gì

Command:
```
py -3 -I tools/write_scenario_field.py --mode patch-field --id LD_GuardianAlert_UC_001_SC_ALTERNATE_003 --field Dependency --file _scratch/srs_w.md --content-file _scratch/dep.txt --dry-run
```
Output (exit code 0):
```text
DRY-RUN: would write 32334 chars to _scratch/srs_w.md (nothing written)
OK patch-field LD_GuardianAlert_UC_001_SC_ALTERNATE_003 :: Dependency
```

File không đổi sau dry-run: **True**

### E6b. patch-field Dependency (ghi thật trên bản sao)

Command:
```
py -3 -I tools/write_scenario_field.py --mode patch-field --id LD_GuardianAlert_UC_001_SC_ALTERNATE_003 --field Dependency --file _scratch/srs_w.md --content-file _scratch/dep.txt
```
Output (exit code 0):
```text
OK patch-field LD_GuardianAlert_UC_001_SC_ALTERNATE_003 :: Dependency
```

Dòng Dependency sau khi vá: `| Dependency | | LD_GuardianAlert_UC_001_SC_MAIN_001 |` · ký tự BOM lọt vào ô: **False**

### E6c. patch-field Output Data / UI

Command:
```
py -3 -I tools/write_scenario_field.py --mode patch-field --id LD_GuardianAlert_UC_001_SC_EDGE_001 --field "Output Data" --subfield UI --file _scratch/srs_w.md --content-file _scratch/ui.txt
```
Output (exit code 0):
```text
OK patch-field LD_GuardianAlert_UC_001_SC_EDGE_001 :: Output Data / UI
```

### E6d. append Scenario mới sau ALTERNATE_003

Command:
```
py -3 -I tools/write_scenario_field.py --mode append --id LD_GuardianAlert_UC_001_SC_ALTERNATE_004 --after LD_GuardianAlert_UC_001_SC_ALTERNATE_003 --file _scratch/srs_w.md --content-file _scratch/new.md
```
Output (exit code 0):
```text
OK append LD_GuardianAlert_UC_001_SC_ALTERNATE_004 after LD_GuardianAlert_UC_001_SC_ALTERNATE_003
```

### E6e. update (thay cả block ALTERNATE_004: Priority Medium -> Low)

Command:
```
py -3 -I tools/write_scenario_field.py --mode update --id LD_GuardianAlert_UC_001_SC_ALTERNATE_004 --file _scratch/srs_w.md --content-file _scratch/new2.md
```
Output (exit code 0):
```text
OK update LD_GuardianAlert_UC_001_SC_ALTERNATE_004
```

### E6f. Negative: append ID đã tồn tại — kỳ vọng exit 1

Command:
```
py -3 -I tools/write_scenario_field.py --mode append --id LD_GuardianAlert_UC_001_SC_ALTERNATE_004 --after LD_GuardianAlert_UC_001_SC_ALTERNATE_003 --file _scratch/srs_w.md --content-file _scratch/new.md
```
Output (exit code 1):
```text
ERROR: Scenario ID already exists in file -- use --mode update instead of append: LD_GuardianAlert_UC_001_SC_ALTERNATE_004
```

### E6g. Negative: ID không tồn tại — kỳ vọng exit 1

Command:
```
py -3 -I tools/write_scenario_field.py --mode patch-field --id LD_GuardianAlert_UC_001_SC_NOPE_001 --field Then --file _scratch/srs_w.md --content-file _scratch/ui.txt
```
Output (exit code 1):
```text
ERROR: Scenario ID not found in file: LD_GuardianAlert_UC_001_SC_NOPE_001
```

### E6h. Negative: Output Data thiếu --subfield — kỳ vọng exit 1

Command:
```
py -3 -I tools/write_scenario_field.py --mode patch-field --id LD_GuardianAlert_UC_001_SC_EDGE_001 --field "Output Data" --file _scratch/srs_w.md --content-file _scratch/ui.txt
```
Output (exit code 1):
```text
ERROR: --subfield required (one of ['State', 'Audio', 'UI', 'Data']) when --field is "Output Data"
```

### E6i. Negative: update bằng block của scenario khác — kỳ vọng exit 1

Command:
```
py -3 -I tools/write_scenario_field.py --mode update --id LD_GuardianAlert_UC_001_SC_EDGE_001 --file _scratch/srs_w.md --content-file _scratch/new.md
```
Output (exit code 1):
```text
ERROR: content-file ID row is 'LD_GuardianAlert_UC_001_SC_ALTERNATE_004' but --id is 'LD_GuardianAlert_UC_001_SC_EDGE_001'
```

### E6j. check_srs.py (umbrella) trên bản sao đã sửa — kỳ vọng 0 lỗi

Command:
```
py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py _scratch\srs_w.md
```
Output (exit code 0):
```text
== srs_w.md: 0 error(s), 0 warning(s)
```

### E6k. File CRLF: patch-field + append + update liên tiếp
Trước: CRLF=512 · sau 3 lần ghi: CRLF=540, LF trần=0 (kỳ vọng LF trần = 0, kiểu xuống dòng được giữ).

### E6l. check_srs.py trên file CRLF đã sửa — kỳ vọng 0 lỗi

Command:
```
py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py _scratch\srs_crlf.md
```
Output (exit code 0):
```text
== srs_crlf.md: 0 error(s), 0 warning(s)
```

### E6m-1. append cả Feature mới (content-file bắt đầu bằng `## 3.4 ...`) sau scenario cuối của MandatoryPhrase

Command:
```
py -3 -I tools/write_scenario_field.py --mode append --id LD_NewFeature_UC_001_SC_MAIN_001 --after LD_MandatoryPhrase_UC_001_SC_EDGE_001 --file _scratch/srs_h.md --content-file _scratch/feat.md
```
Output (exit code 0):
```text
OK append LD_NewFeature_UC_001_SC_MAIN_001 after LD_MandatoryPhrase_UC_001_SC_EDGE_001
```

### E6m-2. append cả UC mới (content-file bắt đầu bằng `### 3.3.2 ...`) sau cùng scenario đó

Command:
```
py -3 -I tools/write_scenario_field.py --mode append --id LD_MandatoryPhrase_UC_002_SC_MAIN_001 --after LD_MandatoryPhrase_UC_001_SC_EDGE_001 --file _scratch/srs_h.md --content-file _scratch/uc.md
```
Output (exit code 0):
```text
OK append LD_MandatoryPhrase_UC_002_SC_MAIN_001 after LD_MandatoryPhrase_UC_001_SC_EDGE_001
```

Thứ tự heading sau 2 lần append (số dòng: heading) — kỳ vọng: Exception của UC_001 → UC mới 3.3.2 → Feature mới 3.4 → mục 4:
```text
459: #### 3.3.1.4 Exception Scenario
462: ### 3.3.2 MandatoryPhrase – Demo Second UC
474: ## 3.4 NewFeature
492: # 4 Non-functional Requirements
```

## E7. Validator cấu trúc của umbrella trên file mẫu

### E7a. check_srs.py trên `sample/LD_SWE1_LiveGuardian_SRS.md` — kỳ vọng 0 lỗi 0 cảnh báo

Command:
```
py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py sample\LD_SWE1_LiveGuardian_SRS.md
```
Output (exit code 0):
```text
== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)
```

### E7b. check_context_tables.py trên sample (lặp lại sau khi có mục lục)

Command:
```
py -3 -I tools/check_context_tables.py sample\LD_SWE1_LiveGuardian_SRS.md
```
Output (exit code 0):
```text
check_context_tables: 0 error(s), 0 warning(s) in sample\LD_SWE1_LiveGuardian_SRS.md
```

## E8. Kiểm text-only trên thư mục skill

- File `.puml/.png/.svg/.jpg/.mmd/.drawio` trong thư mục skill: **0**
- File `.md/.txt` chứa khối mã plantuml/mermaid/dot/uml hoặc liên kết ảnh Markdown: **0** (không quét `_COMMON/` — bản sao chính sách của chủ dự án, chỉ nhắc các dạng bị cấm — và chính EVIDENCE.md)
