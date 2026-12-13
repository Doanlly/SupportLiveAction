# EVIDENCE — chạy thật trên `sample/` (2026-12-13)

Mọi kết quả dưới đây là **đầu ra thật** của các lệnh đã chạy trong thư mục skill này (Windows 11, `py -3 -I`, Python 3.14.5, stdlib, không mạng, không git). Không có mục nào được suy ra mà chưa chạy; phần chưa kiểm ghi ở mục 9. Viết tắt trong lệnh:

```
IN  = sample/input/LD_SWE1_LiveGuardian_SRS.md  sample/input/LD_SWE1_LiveSessionLifecycle_SRS.md
OUT = sample/output/LD_SWE1_LiveGuardian_SRS.md sample/output/LD_SWE1_LiveSessionLifecycle_SRS.md
W   = sample/output/_work
U   = ../SWE1_Requirements_Analysis         (chỉ chạy đọc; không sửa)
S2  = ../SWE2_Architecture_Design_Generator (chỉ chạy đọc; không sửa)
```

`LD_SWE1_LiveGuardian_SRS.md` trong `sample/input/` là bản sao **byte-giống** mẫu của umbrella; `LD_SWE1_LiveSessionLifecycle_SRS.md` là dữ liệu giả lập (A-003). Dữ liệu thô đầy đủ của từng lệnh: `sample/output/_work/*_output.txt`.

## 1. Tự kiểm công cụ
`py -3 -I tools/dep_scan.py selftest` (hồi quy tổng hợp: vòng, ID treo, kiểu cũ, trích sai, ID trong trích, công cụ ghi, từ chối `T.B.D`…):
```

selftest: 21 passed, 0 failed
exit=0
```
Chỉ chứng minh công cụ đúng trên dữ liệu tổng hợp; không thay cho kiểm trên SRS thật (mục 2–7).

## 2. Bước 0–1: extract trên đầu vào thô
`py -3 -I tools/dep_scan.py extract --files $IN --atoms --json $W/store.json --ids-out $W/known_ids.txt` (toàn văn: `$W/extract_input.txt`: bảng Step 0, NFR, thực thể 2.1, 36 atom Given). Phần đầu:
```
[extract] 19 IDs -> sample/output/_work/known_ids.txt (for: check_srs.py --known-ids)
## Summary (2 file(s))
| File | UC | Scenario | MAIN/ALT/EDGE/EXC | NFR | ID rows | Dependency rows | Conditions 3.1 | EXT 2.1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LD_SWE1_LiveGuardian_SRS.md | 2 | 6 | 3/1/1/1 | 1 | 6 | 6 | 2 | 5 |
| LD_SWE1_LiveSessionLifecycle_SRS.md | 2 | 5 | 2/2/0/1 | 3 | 5 | 5 | 2 | 4 |

Current Dependency fields: A=4, B=0, C=0, D=0, L=4, X=3  (A none, B links, C links+GAP, D GAP only, L legacy ID-only, X T.B.D/invalid; total 11)
Pre-filled (P, not T.B.D/empty): 8; to analyse from scratch: 3

## Structure checks
- none (ID rows = Dependency rows in every file, no duplicate IDs, all IDs well formed)
```
Nghĩa: 11 scenario / 2 file / 4 NFR; không lỗi cấu trúc; trước phân tích có 8 ô đã điền (4 `None`, 4 kiểu cũ chỉ-ID = L) và 3 ô `T.B.D` (X).

## 3. Bước 3: decisions -> mapping -> ghi Dependency
`py -3 -I tools/dep_scan.py build-mapping --files $IN --decisions $W/decisions.json --out $W/mapping.json`
```
[build-mapping] 11 entr(y/ies) -> sample/output/_work/mapping.json; next: update_dependency_field.py --mapping sample/output/_work/mapping.json
exit=0
```

`py -3 -I tools/update_dependency_field.py --files $IN --mapping $W/mapping.json --dry-run`
```
  LD_SWE1_LiveGuardian_SRS.md: 6 dong Dependency doi
  LD_SWE1_LiveSessionLifecycle_SRS.md: 4 dong Dependency doi
OK update 11/11 dong 'Dependency' trong 2 file (dry-run, khong ghi)
exit=0
```

`py -3 -I tools/update_dependency_field.py --files $IN --mapping $W/mapping.json --outdir sample/output`
```
  LD_SWE1_LiveGuardian_SRS.md: 6 dong Dependency doi
  LD_SWE1_LiveSessionLifecycle_SRS.md: 4 dong Dependency doi
OK update 11/11 dong 'Dependency' trong 2 file -> sample/output
exit=0
```
Kiểm toàn vẹn (so `sample/input` với `sample/output` bằng `diff`):
- SHA-256 (16 ký tự đầu) mẫu gốc của umbrella = `c20a102652be3c9e`; bản trong `sample/input` = `c20a102652be3c9e`.
- LiveGuardian: 12 dòng khác nhau (6 dòng cũ + 6 dòng mới); số dòng khác nhau **không phải** `| Dependency |` = 0.
- LiveSessionLifecycle: 8 dòng khác nhau (4 + 4); số dòng khác nhau không phải `| Dependency |` = 0.
- Số dòng `| Dependency |` còn chứa `T.B.D` trong 2 file output = 0.
- Ghi chú: `OK update 11/11` là số ô được xử lý; 10 ô đổi giá trị vì `LD_LivePrecheck_UC_001_SC_EXCEPTION_001` giữ `None`.

## 4. So pre-filled trước/sau
`py -3 -I tools/dep_scan.py compare --before $IN --after $OUT`
```
P (pre-filled, not T.B.D) = 8; P1 (same target set, kept) = 1; P2 (target set changed) = 7; check P = P1 + P2: True

| Scenario | Before (IDs) | After (IDs) | Kind |
| --- | --- | --- | --- |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_NFR_PERFORMANCE_001 | LD_LivePrecheck_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 | missing link added |
| LD_GuardianAlert_UC_001_SC_MAIN_002 | LD_NFR_PERFORMANCE_001 | LD_LivePrecheck_UC_001_SC_MAIN_001; LD_NFR_PERFORMANCE_001 | missing link added |
| LD_GuardianAlert_UC_001_SC_ALTERNATE_001 | LD_GuardianAlert_UC_001_SC_MAIN_001 | LD_GuardianAlert_UC_001_SC_MAIN_001; LD_LivePrecheck_UC_001_SC_MAIN_001 | missing link added |
| LD_GuardianAlert_UC_001_SC_EDGE_001 | None | LD_LivePrecheck_UC_001_SC_MAIN_001 | missing link added |
| LD_GuardianAlert_UC_001_SC_EXCEPTION_001 | None | LD_LivePrecheck_UC_001_SC_MAIN_001 | missing link added |
| LD_MandatoryPhrase_UC_001_SC_MAIN_001 | None | LD_LivePrecheck_UC_001_SC_MAIN_001 | missing link added |
| LD_LivePrecheck_UC_001_SC_ALTERNATE_002 | LD_LivePrecheck_UC_001_SC_MAIN_001 | LD_LivePrecheck_UC_001_SC_ALTERNATE_001; LD_NFR_PERFORMANCE_003 | retargeted |
exit=0
```

## 5. check_srs.py (validator của umbrella, chạy trên file output; W-DEP kiểm mọi ID trong ô Dependency)
`py -3 -I $U/tools/check_srs.py $OUT --known-ids $W/known_ids.txt [--strict]` và các biến thể (toàn văn: `$W/check_srs_output.txt`):
```
$ check_srs.py <both outputs> --known-ids known_ids.txt
== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)
== LD_SWE1_LiveSessionLifecycle_SRS.md: 0 error(s), 0 warning(s)
exit=0

$ check_srs.py <both outputs> --known-ids known_ids.txt --strict
== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)
== LD_SWE1_LiveSessionLifecycle_SRS.md: 0 error(s), 0 warning(s)
exit=0

$ check_srs.py LD_SWE1_LiveGuardian_SRS.md (WITHOUT --known-ids)
== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 6 warning(s)
  [W] L150 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
  [W] L178 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
  [W] L207 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
  [W] L236 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
  [W] L265 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
  [W] L303 W-DEP: cited ID LD_LivePrecheck_UC_001_SC_MAIN_001 not found in this file or --known-ids
exit=0

$ check_srs.py LD_SWE1_LiveSessionLifecycle_SRS.md (WITHOUT --known-ids)
== LD_SWE1_LiveSessionLifecycle_SRS.md: 0 error(s), 1 warning(s)
  [W] L261 W-DEP: cited ID LD_GuardianAlert_UC_001_SC_EXCEPTION_001 not found in this file or --known-ids
exit=0

$ check_srs.py <both inputs> (raw, before)
== LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)
== LD_SWE1_LiveSessionLifecycle_SRS.md: 0 error(s), 0 warning(s)
exit=0
```
Nghĩa: với `--known-ids` (19 ID của corpus) cả hai file 0 lỗi/0 cảnh báo, kể cả `--strict`; không có `--known-ids` thì ID chéo file bị cảnh báo W-DEP (6 ở LiveGuardian, 1 ở LiveSessionLifecycle) — đúng thiết kế, nên Bước 3 luôn truyền `--known-ids`.

## 6. dep_scan graph (số liệu của Report/Graph; `--strict` = cảnh báo tính là lỗi)
`py -3 -I tools/dep_scan.py graph --files $OUT --sections stats,checks`
```
### Statistics (every number in the report comes from this block)
| File | N | A none | B full | C partial | D gap only | L legacy | X unprocessed/invalid |
| --- | --- | --- | --- | --- | --- | --- | --- |
| LD_SWE1_LiveGuardian_SRS.md | 6 | 0 | 5 | 1 | 0 | 0 | 0 |
| LD_SWE1_LiveSessionLifecycle_SRS.md | 5 | 2 | 3 | 0 | 0 | 0 | 0 |
| TOTAL | 11 | 2 | 8 | 1 | 0 | 0 | 0 |

A+B+C+D+L+X = 11 (N = 11); scenario links = 9; NFR links = 5; gap items = 1; UC-level edges = 3; file-level edges = 2

### Checks
- [I] I-CYCLE-FILE file: LD_SWE1_LiveGuardian_SRS.md -> LD_SWE1_LiveSessionLifecycle_SRS.md -> LD_SWE1_LiveGuardian_SRS.md (aggregated; fine while the UC graph is acyclic)
- [I] I-NFR-UNUSED LD_NFR_PERFORMANCE_002: no scenario cites this NFR (goes to the 'NFR not applicable' table)
- [I] I-SWE2-MERGED-CYCLE corpus: LD_GuardianAlert_UC_001 -> LD_LiveInterruption_UC_001 -> LD_GuardianAlert_UC_001 (only if the files were merged into one SRS: MAIN Output state of one UC equals MAIN Input state of another)

Result: 0 error(s), 0 warning(s), 3 info
exit=0
```
`--strict`: exit=0. Toàn văn bảng cạnh/adjacency/UC/file/chuỗi/SWE.2: `sample/output/_work/graph_tool_output.txt` và `sample/output/LD_SWE1_Dependency_Graph_20261213.md`.

## 7. Consumer: get_dependency_graph.py của SWE.2 (chạy đọc, một file mỗi lần)
`py -3 -I $S2/tools/get_dependency_graph.py --file <file> --format table` (và `--format json`) trên từng file output và trên `$W/merged_all_in_one.md` (file giả lập do agent dựng bằng cách ghép phần thân của hai file output: mục 3.2–3.3 của LiveGuardian + hai Feature của LiveSessionLifecycle đánh lại số 3.4–3.5, NFR gộp ở mục 4; chỉ để thử, không phải đầu ra của skill). Toàn văn: `$W/swe2_table_output.txt`, `$W/swe2_*.json`. Phần đáng chú ý:
```
1:$ get_dependency_graph.py --file sample/output/LD_SWE1_LiveGuardian_SRS.md --format table
14:Total: 6 scenarios across 2 usecases
15:exit=0
17:$ get_dependency_graph.py --file sample/output/LD_SWE1_LiveSessionLifecycle_SRS.md --format table
29:Total: 5 scenarios across 2 usecases
30:exit=0
32:$ get_dependency_graph.py --file sample/output/_work/merged_all_in_one.md --format table
42:   5  LD_MandatoryPhrase_UC_001_SC_MAIN_001                       MAIN        requires: LD_LivePrecheck_UC_001
43:   6  LD_GuardianAlert_UC_001_SC_MAIN_001                         MAIN        requires: LD_LiveInterruption_UC_001, LD_LivePrecheck_UC_001
44:   7  LD_GuardianAlert_UC_001_SC_MAIN_002                         MAIN        requires: LD_LiveInterruption_UC_001, LD_LivePrecheck_UC_001
48:  11  LD_LiveInterruption_UC_001_SC_MAIN_001                      MAIN        requires: LD_GuardianAlert_UC_001
51:  • LD_MandatoryPhrase_UC_001: depends on → LD_LivePrecheck_UC_001
52:  • LD_GuardianAlert_UC_001: depends on → LD_LiveInterruption_UC_001, LD_LivePrecheck_UC_001
53:  • LD_LiveInterruption_UC_001: depends on → LD_GuardianAlert_UC_001
55:⚠ 1 cycle(s) detected — broken at most-general UC:
56:  cycle: LD_LiveInterruption_UC_001 → LD_GuardianAlert_UC_001 → LD_LiveInterruption_UC_001
58:Total: 11 scenarios across 4 usecases
59:exit=0
```
Nghĩa: (1) công cụ SWE.2 chạy được (exit 0) trên cả hai file; (2) nó **chỉ thấy cạnh trong cùng một file** nên cột Dependency của từng file chỉ hiện `← MAIN (same UC)` hoặc `— (no dependency)` (vd `LD_GuardianAlert_UC_001_SC_MAIN_001` hiện không có dependency dù đã có link chéo file) — link chéo file chỉ thấy ở Graph của skill này; (3) khi gộp file giả lập, công cụ còn thêm cạnh suy luận từ `Input State`/`Output State` của scenario MAIN và báo 1 vòng (`LD_LiveInterruption_UC_001` <-> `LD_GuardianAlert_UC_001`), đã ghi nhận ở A-008.

Đối chiếu bản "mirror" trong `dep_scan` với đầu ra thật của công cụ SWE.2 (`$W/swe2_mirror_compare.py`, đọc JSON của cả hai):
```
LD_SWE1_LiveGuardian_SRS.md: graph equal=True; UC order equal=True; cycles equal (as node sets)=True; real cycles=0
LD_SWE1_LiveSessionLifecycle_SRS.md: graph equal=True; UC order equal=True; cycles equal (as node sets)=True; real cycles=0
ALL FILES (hypothetical merge): graph equal=True; UC order equal=True; cycles equal (as node sets)=True; real cycles=1
ALL EQUAL
exit=0
```

## 8. Tóm tắt
| Kiểm tra | Kết quả |
|---|---|
| `dep_scan selftest` | 21 passed, 0 failed |
| Ghi Dependency (`update_dependency_field.py`) | OK update 11/11; chỉ các dòng Dependency đổi; 0 `T.B.D` |
| `check_srs.py --known-ids` (cả `--strict`) | 0 lỗi, 0 cảnh báo, 2 file |
| `dep_scan graph` | 0 error, 0 warning, 3 info (I-CYCLE-FILE, I-NFR-UNUSED, I-SWE2-MERGED-CYCLE) |
| `compare` | P = 8, P1 = 1, P2 = 7 |
| SWE.2 `get_dependency_graph.py` | exit 0 trên 2 file; 1 vòng chỉ trong bản gộp giả lập |

## 9. Chưa kiểm / giới hạn (không được hiểu là đã đạt)
- `LiveSessionLifecycle` là dữ liệu giả lập; chưa chạy trên SRS thật của các Function khác (chưa có).
- Công cụ SWE.2 chỉ nhận một file: việc nó "tiêu thụ" link chéo file chưa được kiểm chứng (và không thể với bản hiện tại); thứ tự chéo file lấy từ Graph của skill này.
- `candidates` chỉ là gợi ý; quyết định match là phán đoán của agent/chủ dự án. `selftest` là dữ liệu tổng hợp.
- Chưa kiểm dependency không dựa trên state (vd tái sử dụng chức năng như bộ so khớp từ cấm).
