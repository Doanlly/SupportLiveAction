# EVIDENCE - bằng chứng chạy thật (SWE.1 Non-functional Analysis, mẫu LiveGuardian)

Ngày chạy: 2026-12-13. Windows 11, Python `py -3 -I` (stdlib). Thư mục làm việc: `SWE1_Non-functional_Analysis/` (đường dẫn tương đối).
Mọi dòng dưới đây là đầu ra NGUYÊN VĂN của lệnh đã chạy (thụt 4 dấu cách). Ba thay thế duy nhất: (1) thư mục tạm của phiên được viết thành `<scratch>\`; (2) trong E5 nội dung ghi chú tiếng Việt được viết gọn là `<1 dòng tiếng Việt, xem file>` (nội dung thật nằm trong `LD_SWE1_LiveGuardian_NFR.md`); (3) trong tên đường dẫn, `<SRS>` = `..\SWE1_Requirements_Analysis\sample\LD_SWE1_LiveGuardian_SRS.md`, `<docs>` = `..\SWE1_Requirements_Analysis\sample`.
Agent umbrella (`SWE1_Requirements_Analysis`) chỉ được ĐỌC; `update_toc.py` và `build_traceability.py` chỉ chạy trên bản sao `LD_SWE1_LiveGuardian_SRS_merged.md` hoặc thư mục tạm. SHA256 của SRS mẫu umbrella trước/sau cả phiên giống nhau (E9b).

Tóm tắt kết quả (đối chiếu với các mục bên dưới):
- Chuỗi chính E3-E9: init-output, 7 append-entry, 6 add-note, check-fragment --strict (0 lỗi, 0 cảnh báo), merge-into-srs, update_toc, check_srs.py trên bản gộp = 0 error(s), 0 warning(s). Bản gốc umbrella (E1) cũng 0/0.
- Bản gộp giữ CRLF như SRS mẫu (E9c: 517 CRLF, 0 LF trần).
- build_traceability: cited-but-unknown = 0; các ID nguồn mà khối NFR mới trích đều ở trạng thái COVERED (E11, E11b). Exit 1 ở E11 là do 69 ID nguồn của các Function khác chưa có SRS (chỉ có một SRS trong thư mục tạm) - đúng thiết kế, không phải lỗi.
- Kiểm thử từ chối (N1-N14): 14 trường hợp sai bị chặn, không ghi gì; SHA256 fragment không đổi sau 10 lần append bị từ chối (N-hash).

### E0 environment

    python (py -3 -I) = 3.14.5

### E1 baseline: check_srs on the umbrella sample (unchanged)

    > py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py ..\SWE1_Requirements_Analysis\sample\LD_SWE1_LiveGuardian_SRS.md
    == LD_SWE1_LiveGuardian_SRS.md: 0 error(s), 0 warning(s)
    (exit=0)

### E2 next-ids (before init)

    > py -3 -I tools\write_nfr_entry.py --mode next-ids --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    NEXT-UID PERFORMANCE 002 (max used 001 in LD_SWE1_LiveGuardian_SRS.md)
    NEXT-UID RELIABILITY 001 (none used yet)
    NEXT-UID SECURITY 001 (none used yet)
    NEXT-UID PRIVACY 001 (none used yet)
    NEXT-UID USABILITY 001 (none used yet)
    NEXT-UID ACCESSIBILITY 001 (none used yet)
    NEXT-UID RESOURCE 001 (none used yet)
    NEXT-UID MAINTAINABILITY 001 (none used yet)
    NEXT-Q Q3 (max used Q2 in LD_SWE1_LiveGuardian_SRS.md; Q numbers are per SRS file)
    NEXT-A A-010 (max used A-009 in LD_SWE1_NFR_QA_Log_sample.md)
    DEFINED LD_NFR_PERFORMANCE_001 in LD_SWE1_LiveGuardian_SRS.md
    (exit=0)

### E3 init-output

    > py -3 -I tools\write_nfr_entry.py --mode init-output --template input\non_functional_template.md --file sample\LD_SWE1_LiveGuardian_NFR.md --function LiveGuardian
    OK init-output: sample\LD_SWE1_LiveGuardian_NFR.md created; 6 sections set to the default sentence (confirm each: append-entry or set-no-requirement)
    (exit=0)

### E4 append-entry 01_PERFORMANCE_001.md

    > Guardian Alert Latency --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Guardian Alert Latency" --content-file sample\entries\01_PERFORMANCE_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.1.1 :: "Guardian Alert Latency" (ID: LD_NFR_PERFORMANCE_001)
    (exit=0)

### E4 append-entry 02_RELIABILITY_001.md

    > Guardian Stability and Alert Timeliness in a 120-minute Session --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Guardian Stability and Alert Timeliness in a 120-minute Session" --content-file sample\entries\02_RELIABILITY_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.2.1 :: "Guardian Stability and Alert Timeliness in a 120-minute Session" (ID: LD_NFR_RELIABILITY_001)
    (exit=0)

### E4 append-entry 03_PRIVACY_001.md

    > No Audio or Transcript Persistence by Guardian --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "No Audio or Transcript Persistence by Guardian" --content-file sample\entries\03_PRIVACY_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.3.1 :: "No Audio or Transcript Persistence by Guardian" (ID: LD_NFR_PRIVACY_001)
    (exit=0)

### E4 append-entry 04_ACCESSIBILITY_001.md

    > Alert Flash Rate Limit --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Alert Flash Rate Limit" --content-file sample\entries\04_ACCESSIBILITY_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.4.1 :: "Alert Flash Rate Limit" (ID: LD_NFR_ACCESSIBILITY_001)
    (exit=0)

### E4 append-entry 05_ACCESSIBILITY_002.md

    > Alert Text Contrast --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Alert Text Contrast" --content-file sample\entries\05_ACCESSIBILITY_002.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.4.2 :: "Alert Text Contrast" (ID: LD_NFR_ACCESSIBILITY_002)
    (exit=0)

### E4 append-entry 06_RESOURCE_001.md

    > Guardian Rule Index Memory Footprint --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Guardian Rule Index Memory Footprint" --content-file sample\entries\06_RESOURCE_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.5.1 :: "Guardian Rule Index Memory Footprint" (ID: LD_NFR_RESOURCE_001)
    (exit=0)

### E4 append-entry 07_MAINTAINABILITY_001.md

    > Guardian Terms and Strings Outside Code --mode append-entry --file sample\LD_SWE1_LiveGuardian_NFR.md --title "Guardian Terms and Strings Outside Code" --content-file sample\entries\07_MAINTAINABILITY_001.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK append-entry 4.6.1 :: "Guardian Terms and Strings Outside Code" (ID: LD_NFR_MAINTAINABILITY_001)
    (exit=0)

### E5 add-note 4.1

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.1 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.1
    (exit=0)

### E5 add-note 4.2

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.2 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.2
    (exit=0)

### E5 add-note 4.3

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.3 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.3
    (exit=0)

### E5 add-note 4.4

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.4 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.4
    (exit=0)

### E5 add-note 4.5

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.5 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.5
    (exit=0)

### E5 add-note 4.6

    > Guardian Terms and Strings Outside Code --mode add-note --file sample\LD_SWE1_LiveGuardian_NFR.md --section 4.6 --note "<1 dòng tiếng Việt, xem file>"
    OK add-note 4.6
    (exit=0)

### E6 check-fragment --strict

    > Guardian Terms and Strings Outside Code --mode check-fragment --file sample\LD_SWE1_LiveGuardian_NFR.md --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md --strict
    == LD_SWE1_LiveGuardian_NFR.md
      4.1 Performance Requirements: 1 entry: LD_NFR_PERFORMANCE_001
      4.2 Reliability & Availability Requirements: 1 entry: LD_NFR_RELIABILITY_001
      4.3 Security & Privacy Requirements: 1 entry: LD_NFR_PRIVACY_001
      4.4 Usability & Accessibility Requirements: 2 entries: LD_NFR_ACCESSIBILITY_001, LD_NFR_ACCESSIBILITY_002
      4.5 Resource Constraints Requirements: 1 entry: LD_NFR_RESOURCE_001
      4.6 Maintainability & Portability Requirements: 1 entry: LD_NFR_MAINTAINABILITY_001
      Result: 0 error(s), 0 warning(s)
    (exit=0)

### E7 merge-into-srs (to a copy; umbrella file untouched)

    > Guardian Terms and Strings Outside Code --mode merge-into-srs --file sample\LD_SWE1_LiveGuardian_NFR.md --srs <SRS> --out sample\LD_SWE1_LiveGuardian_SRS_merged.md --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    OK merge-into-srs: section 4 replaced (31 -> 130 lines), 7 NFR entries -> sample\LD_SWE1_LiveGuardian_SRS_merged.md
    NEXT: py -3 -I ../SWE1_Requirements_Analysis/tools/update_toc.py <srs>  then  py -3 -I ../SWE1_Requirements_Analysis/tools/check_srs.py <srs>
    (exit=0)

### E8 update_toc on the merged copy (umbrella tool, run on the copy only)

    > py -3 -I ..\SWE1_Requirements_Analysis\tools\update_toc.py sample\LD_SWE1_LiveGuardian_SRS_merged.md
    TOC updated: 38 entries -> sample\LD_SWE1_LiveGuardian_SRS_merged.md
    (exit=0)

### E9 check_srs on the merged copy

    > py -3 -I ..\SWE1_Requirements_Analysis\tools\check_srs.py sample\LD_SWE1_LiveGuardian_SRS_merged.md
    == LD_SWE1_LiveGuardian_SRS_merged.md: 0 error(s), 0 warning(s)
    (exit=0)

### E9b umbrella sample SHA256 before/after the whole run

    C20A102652BE3C9E3DD6FFCEF3A8F5AA6119CADE9007DD49FC5FD6981701E498
    C20A102652BE3C9E3DD6FFCEF3A8F5AA6119CADE9007DD49FC5FD6981701E498
    same=True

### E9c line endings of the merged copy (the umbrella sample is CRLF; recorded after E9)

    CRLF=517 bareLF=0

### E10 build_traceability inventory (umbrella tool; output to a scratch folder)

    > py -3 -I ..\SWE1_Requirements_Analysis\tools\build_traceability.py inventory --source <source spec .md> --out <scratch>\source_inventory.md
    inventory: 135 IDs -> <scratch>\trace\work\source_inventory.md (+ source_inventory.json)
      A=6, AC=8, BG=5, BR=8, C=4, FR=55, G=12, NFR=17, RK=6, S=14
    (exit=0)

### E11 build_traceability check (only the merged LiveGuardian SRS present, so other Functions show UNCOVERED by design)

    > py -3 -I ..\SWE1_Requirements_Analysis\tools\build_traceability.py check --inventory <scratch>\source_inventory.json --srs-dir <scratch>\srs --out <scratch>\coverage_report.md
    coverage: covered=18 deferred=5 uncovered=69 unknown=0 -> <scratch>\trace\work\coverage_report.md
      UNCOVERED C-1
      UNCOVERED C-2
      UNCOVERED C-3
      UNCOVERED C-4
      UNCOVERED FR-ACC-001
      UNCOVERED AC-ACC-001
      UNCOVERED FR-ACC-002
      UNCOVERED AC-ACC-002
      UNCOVERED FR-SES-001
      UNCOVERED AC-SES-001
      UNCOVERED FR-SES-002
      UNCOVERED FR-SES-003
      UNCOVERED FR-PRD-001
      UNCOVERED FR-AI-001
      UNCOVERED AC-AI-001
    (exit=1)

### E11b rows of coverage_report.md for the source IDs cited by the new NFR blocks (recorded after E11; the same table also lists 69 UNCOVERED IDs that belong to other Functions)

    | AC-LIVE-006 | AC |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_MAIN_001, LD_SWE1_LiveGuardian_SRS.md::LD_NFR_PERFORMANCE_001, LD_SWE1_LiveGuardian_SRS.md::§6 LD_GuardianAlert_UC_001_SC_MAIN_001 |
    | BR-004 | BR |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_MAIN_001, LD_SWE1_LiveGuardian_SRS.md::LD_NFR_PRIVACY_001 |
    | NFR-PERF-001 | NFR |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_NFR_PERFORMANCE_001, LD_SWE1_LiveGuardian_SRS.md::LD_NFR_RELIABILITY_001, LD_SWE1_LiveGuardian_SRS.md::§6 LD_NFR_PERFORMANCE_001 |
    | NFR-REL-001 | NFR |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_NFR_RELIABILITY_001 |
    | NFR-A11Y-001 | NFR |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_NFR_ACCESSIBILITY_001, LD_SWE1_LiveGuardian_SRS.md::LD_NFR_ACCESSIBILITY_002 |
    | NFR-MAINT-001 | NFR |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_NFR_MAINTAINABILITY_001 |

### N1 refuse: ASSUMPTION id in Source reference

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [W] Source reference line without ID prefix: 'A-003: giả định đo p95'
      [E] Source reference must not contain 'A-nnn'/ASSUMPTION (the traceability tool reads A-nnn as a source ID) — put it in the note under the table
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N2 refuse: Acceptance Criteria item without number or without shall

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] Acceptance Criteria item must contain 'shall' AND a number (+unit, measurement condition): '1. The time from partial-result receipt to the first display'
      [E] Acceptance Criteria item must contain 'shall' AND a number (+unit, measurement condition): '2. The alert should look good.'
    ERROR: 2 error(s) — fix the content file and retry
    (exit=1)

### N2b refuse: only the 2nd Acceptance Criteria item lacks a number

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] Acceptance Criteria item must contain 'shall' AND a number (+unit, measurement condition): '2. The measurement shall be made with all rule terms loaded.'
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N3 refuse: source ID not in the source spec (FR-LIVE-099)

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] source ID FR-LIVE-099 not defined in the source spec (do not invent IDs)
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N4 refuse: duplicate ID and reused Q3

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Guardian Alert Latency Again" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] duplicate ID LD_NFR_PERFORMANCE_001 already in <scratch>\neg\frag.md — ask the owner: overwrite or skip
      [E] Q3 already used in the fragment
    ERROR: 2 error(s) — fix the content file and retry
    (exit=1)

### N5 refuse: Q1 already used in the Functional part of the SRS

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] Q1 already used in the Functional part of LD_SWE1_LiveGuardian_SRS.md — take the next number (run next-ids)
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N6 refuse: A-050 not present in the QA Log

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] A-050 cited but not found in the QA Log — log the ASSUMPTION first
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N7 refuse: diagram code fence in content

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] fenced code / image found (TEXT-ONLY policy)
    ERROR: 1 error(s) — fix the content file and retry
    (exit=1)

### N8 refuse: heading inside content-file

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    ERROR: --content-file must NOT contain a heading line (the tool generates '### 4.x.n <Title>' from --title)
    (exit=1)

### N9 refuse: table rows in wrong order (Verification/Priority swapped)

    > Guardian Terms and Strings Outside Code --mode append-entry --file <scratch>\frag.md --title "Latency Variant" --content-file <variant of entry 01> --srs <SRS> --srs-dir <docs> --qa-log sample\LD_SWE1_NFR_QA_Log_sample.md
    REFUSED append-entry (nothing written):
      [E] row 8 must be 'Verification' (found 'Priority') — keep the 9-row order
      [E] row 10 must be 'Priority' (found 'Verification') — keep the 9-row order
    ERROR: 2 error(s) — fix the content file and retry
    (exit=1)

### N10 refuse: set-no-requirement without --note

    > Guardian Terms and Strings Outside Code --mode set-no-requirement --file <scratch>\f2.md --section 4.1
    ERROR: --note is required
    (exit=1)

### N11 refuse: merge when sections were never confirmed (fresh fragment, all 6 default)

    > Guardian Terms and Strings Outside Code --mode merge-into-srs --file <scratch>\f2.md --srs <SRS> --out <scratch>\m2.md
    REFUSED merge-into-srs (nothing written):
      [E] 4.1: section not confirmed (no entry, no set-no-requirement)
      [E] 4.2: section not confirmed (no entry, no set-no-requirement)
      [E] 4.3: section not confirmed (no entry, no set-no-requirement)
      [E] 4.4: section not confirmed (no entry, no set-no-requirement)
      [E] 4.5: section not confirmed (no entry, no set-no-requirement)
      [E] 4.6: section not confirmed (no entry, no set-no-requirement)
      [E] these NFR IDs exist in the SRS section 4 but not in the fragment (would be lost): LD_NFR_PERFORMANCE_001
      [E] SRS cites NFR IDs that the fragment does not define (dangling Dependency): LD_NFR_PERFORMANCE_001
    ERROR: 8 error(s)
    (exit=1)

### P1 check-fragment on a fragment with all 6 sections confirmed empty

    > Guardian Terms and Strings Outside Code --mode check-fragment --file <scratch>\f2.md
    == f2.md
      4.1 Performance Requirements: NONE-CONFIRMED
      4.2 Reliability & Availability Requirements: NONE-CONFIRMED
      4.3 Security & Privacy Requirements: NONE-CONFIRMED
      4.4 Usability & Accessibility Requirements: NONE-CONFIRMED
      4.5 Resource Constraints Requirements: NONE-CONFIRMED
      4.6 Maintainability & Portability Requirements: NONE-CONFIRMED
      Result: 0 error(s), 0 warning(s)
    (exit=0)

### N12 refuse: merge would delete existing NFR LD_NFR_PERFORMANCE_001 (and leave dangling references)

    > Guardian Terms and Strings Outside Code --mode merge-into-srs --file <scratch>\f2.md --srs <SRS> --out <scratch>\m2.md
    REFUSED merge-into-srs (nothing written):
      [E] these NFR IDs exist in the SRS section 4 but not in the fragment (would be lost): LD_NFR_PERFORMANCE_001
      [E] SRS cites NFR IDs that the fragment does not define (dangling Dependency): LD_NFR_PERFORMANCE_001
    ERROR: 2 error(s)
    (exit=1)

### N13 refuse: init-output into the input folder

    > Guardian Terms and Strings Outside Code --mode init-output --template input\non_functional_template.md --file input\x_NFR.md --function LiveGuardian
    ERROR: --file points into input/ or at the template (input\x_NFR.md); outputs go to output/ only
    (exit=1)

### N14 files present after the refused runs

    m2.md exists in scratch: False   input\x_NFR.md exists: False

### N-hash fragment SHA256 before/after the 10 refused appends

    195B2E3296837DFB4B66456D6A12E3347790321FEFAAC11A65872A7D6C5F748E
    195B2E3296837DFB4B66456D6A12E3347790321FEFAAC11A65872A7D6C5F748E
    same=True

## Chưa kiểm chứng / giới hạn (nói thẳng)

- Các bước 1-4 của quy trình (phân loại, đối chiếu nguồn, soạn nháp) trong `LD_LiveGuardian_NFR_worksheet.md` do chính agent viết trong phiên làm việc này, KHÔNG có một agent nhỏ khác chạy lại từ playbook; chưa đo chất lượng khi agent nhỏ tự chạy.
- Mọi con số riêng của Guardian (p95 theo từng thiết bị, >=200 sự kiện, 15 lần soak, 30 phút/cửa sổ, 10 MB, 1.500 mục luật, 0 chuỗi cứng) là ASSUMPTION A-003..A-009 đang Open trong QA Log, chưa được chủ dự án duyệt.
- Hai điểm kiến thức nền Android chưa xác minh lại bằng tài liệu trong phiên: `PowerManager.getCurrentThermalStatus` từ API 29 (Q-beh-01) và Android Lint có bắt chuỗi cứng trong Compose hay không (Q-des-01).
- Độ tương phản (4.34:1, 8.27:1, 12.58:1...) tính bằng script stdlib theo công thức WCAG 2.x, không có thiết bị thật đo màn hình.
- Chưa chạy `export_text_bundle.py` của umbrella lên TEXT_PLAYBOOK.txt của skill này.
- Mẫu gộp `LD_SWE1_LiveGuardian_SRS_merged.md` là bản sao tại thời điểm chạy; nếu SRS mẫu của umbrella đổi, phải chạy lại E3-E9.

## Chạy lại

Chạy các lệnh E3-E9 theo đúng thứ tự trên (xóa `sample\LD_SWE1_LiveGuardian_NFR.md` và `sample\LD_SWE1_LiveGuardian_SRS_merged.md` trước khi chạy lại; `init-output` không ghi đè). Nội dung 7 entry nằm ở `sample\entries\*.md`, tiêu đề entry ở các lệnh E4.
