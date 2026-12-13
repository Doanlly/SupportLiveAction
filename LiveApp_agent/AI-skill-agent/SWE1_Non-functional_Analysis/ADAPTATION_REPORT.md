# ADAPTATION_REPORT - SWE1_Non-functional_Analysis -> LiveApp (LD)

Ngày: 2026-12-13. Phiên bản skill sau chuyển thể: 1.0. Skill viết MỤC 4 (Non-functional Requirements, 4.1-4.6) của `LD_SWE1_<Function>_SRS.md` cho MỘT Function. Agent umbrella `SWE1_Requirements_Analysis` lo intake/registry/review/truy vết toàn cục; skill Functional lo mục 1-3.

## 1. Kept (giữ nguyên phương pháp)

- Quy trình 5 bước và các điểm dừng chờ duyệt: (1) trích phạm vi Function -> (2) phân loại/tham chiếu đầu mục -> (3) đối chiếu nguồn -> (4) soạn requirement -> (5) ghi ra output. Self-check cuối mỗi step.
- Câu hỏi duy nhất của bước phân loại: đầu mục mô tả chất lượng của hành vi mà CHÍNH Function tạo ra (mệnh đề chính) hay của hành vi một Function khác mà Function này chỉ phụ thuộc (mệnh đề điều kiện). Trùng từ khóa bề mặt không đủ.
- 4 nhãn phân loại: Related / Not Related - different function / Not Related - different domain / Uncertain.
- Đối chiếu theo KHÁI NIỆM đo lường: cùng khái niệm thì áp thứ bậc nguồn khi lệch; khác khái niệm thì không gộp.
- Khối 9 trường theo thứ tự cố định (ID ... Priority); template không bao giờ bị sửa, output là file mới.
- Chỉ ghi file qua tool (không Read cả file rồi Edit/Write đè); tool từ chối ghi khi sai và in `ERROR:`.

## 2. Changed

- Nguồn: 3 nhóm tài liệu khách hàng (yêu cầu hiệu năng/chất lượng, báo cáo khả thi KPI, đặc tả hiệu năng tổng thể) -> SRS nguồn riêng của app (§8: 17 NFR-xxx; §2.3: C-1..C-4; BR, AC có số, KPI BG-1..5, §2.2 môi trường, §6, Phụ lục E) + registry + sự thật nền tảng Android (`_COMMON/LIVEAPP_PROFILE.md`) + ASSUMPTION tự thiết kế.
- Thứ bậc nguồn: `C-1..C-4/BR-004 > NFR(§8) > AC > FR > §6/§7/Phụ lục E > KPI BG (chỉ thông tin)`.
- Phạm vi: chỉ mục 4.1 (Performance) -> 4.1-4.6, 8 CATEGORY (PERFORMANCE, RELIABILITY, SECURITY, PRIVACY, USABILITY, ACCESSIBILITY, RESOURCE, MAINTAINABILITY).
- Thiếu dữ kiện: bản gốc dừng nếu thiếu file input -> bản này KHÔNG dừng: tự đặt số cụ thể, ghi `ASSUMPTION A-nnn` + `Qn` (dòng `⚠️ Not yet confirmed (Qn)` dưới bảng). `T.B.D` chỉ cho quyết định sản phẩm (`Q-prod`). Acceptance Criteria luôn đo được (shall + số + đơn vị + điều kiện đo).
- Chênh lệch giữa các nguồn: bản gốc ghi chú chỉ trong chat -> bản này ghi `Q-spec-nn` vào QA Log.
- Cột `SYS.2 reference` -> `Source reference` (mã thật FR-/NFR-/BR-/AC-/C-/BG- kèm trích ngắn; con trỏ `Android:`, `Phụ lục`, `§` được phép). `A-nnn` KHÔNG được ghi trong cột này (xem mục 6).
- ID: `LD_NFR_<CATEGORY>_nnn`; số thứ tự duy nhất toàn dự án, cấp bằng `next-ids`.
- Tên output: `output/LD_SWE1_<Function>_NFR.md` (fragment) rồi `merge-into-srs` vào SRS của Function; thêm `update_toc.py` + `check_srs.py` của umbrella ở cuối.
- Tool `write_nfr_entry.py`: 1 chức năng ghi -> 7 mode (`init-output`, `append-entry`, `set-no-requirement`, `add-note`, `check-fragment`, `next-ids`, `merge-into-srs`) với kiểm tra chặt (thứ tự 9 hàng, enum, mã nguồn có thật trong SRS nguồn, Q/A trùng, text-only).
- Bảng quy tắc mới: Verification (Test/Analysis/Inspection/Demonstration), Priority (Critical/High/Medium/Low), Product Variant (Common/Free/Pro, không bao giờ `T.B.D`), map CATEGORY -> mục 4.x, quy tắc "tham số hành vi (banner 3 giây...) là AC của scenario, không phải NFR".
- Ngôn ngữ: câu chuẩn tắc tiếng Anh ("The SW shall ..."), giải thích/ghi chú/QA tiếng Việt.
- Đầu ra chỉ văn bản/bảng (không sơ đồ/ảnh), theo `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`.

## 3. Created

`CLAUDE.md`, `ADAPTATION_REPORT.md`, `TEXT_PLAYBOOK.txt`, `.claude/commands/swe1-nfr.md` (`/swe1-nfr <Function>`), `_COMMON/` (3 bản sao chỉ đọc của LIVEAPP_PROFILE, TEXT_ONLY_OUTPUT_POLICY, ADAPTATION_MAP), `sample/` (7 entry + worksheet + QA Log + fragment + SRS gộp + EVIDENCE). Viết lại hoàn toàn: `SKILL.md`, `README.md`, `steps/step1..5`, `tools/write_nfr_entry.py`, `input/non_functional_template.md`, `CHANGELOG.md` (5 dòng).

## 4. Deleted (không lưu trữ, không di chuyển đi đâu)

Chỉ ghi theo LOẠI và SỐ LƯỢNG (không ghi tên riêng của dự án/khách hàng gốc):

| Loại | Số lượng | Ghi chú |
|---|---|---|
| Tệp trích xuất đặc tả/báo cáo KPI của khách hàng trong `input/` | 4 tệp (~374 KB) | Xóa hẳn |
| Template gốc (chứa tên dự án/khách hàng/cá nhân) | 1 tệp | Thay bằng template LiveApp viết mới |
| CHANGELOG gốc (lịch sử dự án gốc, ~13 KB) | 1 tệp | Thay bằng bản 5 dòng |
| Tài liệu/tool gốc (SKILL, README, steps, tool) | 8 tệp | Viết lại từ đầu cho LiveApp |
| Quy ước tên file theo tiền tố mã dự án gốc | 1 quy ước | Thay bằng `LD_SWE1_<Function>_NFR.md` |
| Ví dụ/thuật ngữ phần cứng đặc thù của dự án gốc | toàn bộ trong 8 tệp trên | Không còn xuất hiện |
| Thư mục `.git` của bản gốc | 1 | Bản làm việc không sao chép `.git` |

Quét kiểm cuối: không còn tên file/mã tiền tố/tên khách hàng của dự án gốc trong thư mục này (xem mục 7).

## 5. Dormant (có mặt nhưng chưa dùng hoặc chưa được chạy thử)

- Cờ `--force` và `--allow-unconfirmed` của `merge-into-srs`: chỉ dùng khi chủ dự án yêu cầu rõ; chưa chạy.
- `merge-into-srs --in-place`: mới chạy `--out` (bản sao); `--in-place` cùng đường mã nhưng chưa chạy.
- `set-no-requirement` chạy thử trên fragment tạm (N10, P1, N12), chưa dùng trong mẫu LiveGuardian (6 mục đều có entry hoặc ghi chú phạm vi).
- Mẫu LiveGuardian không có khối SECURITY và USABILITY (Guardian chạy offline, không gọi server): hai CATEGORY này chỉ được kiểm bằng template, chưa có ví dụ chạy.
- Điểm mở rộng nếu sau này có tài liệu hệ thống thật (đối tác/khách): thêm 1 dòng nguồn vào bảng thứ bậc ở step 3; hiện không dùng.

## 6. Khác biệt với umbrella (giữ quy tắc chặt hơn; KHÔNG sửa umbrella)

1. ID NFR duy nhất toàn dự án: ID umbrella không chứa tên Function nên hai SRS có thể trùng `LD_NFR_PERFORMANCE_001`; tool này cấp số bằng `next-ids --srs-dir` (đọc mọi `LD_SWE1_*_SRS.md`) và từ chối ID trùng. Ngoại lệ: thay thế đúng ID cũ nằm trong chính mục 4 của SRS đang gộp.
2. Tách NFR nguồn theo khái niệm đo lường: một NFR nguồn gồm nhiều khái niệm thì mỗi Function chỉ viết lát cắt do mình tạo ra (vd NFR-A11Y-001: nhịp nháy + tương phản cho Guardian; TalkBack cho Function khác), kèm Source reference cùng ID. Registry gán cả NFR-REL-001, NFR-A11Y-001, NFR-MAINT-001 cho LiveSessionLifecycle/AppSettings nên mẫu ghi `Q-spec-04` để umbrella xác nhận khi review.
3. Acceptance Criteria: tool KIỂM TỪNG tiêu chí (tách theo `<br>`, bỏ số thứ tự) và coi thiếu `shall` hoặc thiếu chữ số là LỖI (từ chối ghi); `check_srs.py` chỉ cảnh báo (W-AC) ở mức cả ô.
4. `ASSUMPTION A-nnn` KHÔNG ghi trong cột Source reference mà ở dòng `⚠️ Not yet confirmed (Qn): ... ASSUMPTION A-nnn` dưới bảng: guideline (dòng "Hành vi do agent suy ra phải ghi ASSUMPTION A-nnn") nếu hiểu là ghi vào cột này thì `build_traceability.py` đọc `A-nnn` như mã nguồn và báo "cited-but-unknown" (SRS nguồn chỉ có A-1..A-6). Tool từ chối `A-nnn` trong Source reference.
5. Mỗi mục 4.1-4.6 phải được xác nhận rõ: có entry, hoặc `set-no-requirement` kèm lý do tiếng Việt; câu mặc định "No applicable requirement ..." chưa xác nhận bị `merge-into-srs` chặn. Có thêm dòng `Ghi chú phạm vi:` để umbrella truy vết NFR bị giao cho Function khác.
6. `merge-into-srs` chặn: mất NFR ID cũ trong SRS, `Dependency` trỏ tới `LD_NFR_*` không còn, `Qn` trùng với phần Functional, mục chưa xác nhận; giữ nguyên CRLF/LF của SRS.
7. Số `Qn` tính theo từng SRS file, tiếp nối phần Functional (mẫu bắt đầu Q3); số `A-nnn` tiếp nối QA Log (mẫu A-003..A-009); `A-nnn` phải có trong QA Log trước khi được trích.
8. Chênh lệch nguồn ghi `Q-spec-nn` vào QA Log (bản gốc chỉ nói trong chat); quyết định sản phẩm `Q-prod` giữ `T.B.D` và không chặn.
9. Phát hiện cho umbrella (không sửa): registry không gán `NFR-PERF-003` (khởi động nguội/tải model ASR) và `C-4` cho Function nào (`Q-spec-03`).

Soak >= 60 phút -> `Demonstration` và NFR cảm quan -> `Demonstration` là theo guideline (không khác biệt).

## 7. Evidence (chạy thật; chi tiết nguyên văn trong `sample/EVIDENCE.md`)

Python `py -3 -I`, Windows 11, 2026-12-13:

- `write_nfr_entry.py`: `init-output` -> 7 `append-entry` (4.1.1, 4.2.1, 4.3.1, 4.4.1, 4.4.2, 4.5.1, 4.6.1) -> 6 `add-note` -> `check-fragment --strict` (0 lỗi, 0 cảnh báo) -> `merge-into-srs --out` (mục 4: 31 -> 130 dòng, 7 entry).
- `update_toc.py` (TOC 38 mục) rồi `check_srs.py` trên bản SRS gộp: 0 error(s), 0 warning(s). SRS mẫu gốc của umbrella cũng 0/0; SHA256 không đổi sau phiên; bản gộp giữ CRLF (517 CRLF, 0 LF trần).
- `build_traceability.py inventory/check` trên thư mục tạm chỉ chứa SRS gộp: cited-but-unknown = 0; NFR-PERF-001, NFR-REL-001, NFR-A11Y-001, NFR-MAINT-001, BR-004, AC-LIVE-006 đều COVERED. (Exit 1 do 69 ID của Function khác chưa có SRS, đúng thiết kế.)
- 14 ca âm tính bị từ chối đúng lý do, không ghi gì (A-nnn trong Source reference, AC thiếu số/shall, mã nguồn không có thật, ID/Q trùng, Q trùng phần Functional, A-nnn chưa có trong QA Log, code fence, heading trong content, sai thứ tự hàng, thiếu `--note`, merge khi mục chưa xác nhận, merge làm mất ID cũ, ghi vào `input/`); SHA256 fragment không đổi sau 10 lần append bị từ chối.
- Quét dư lượng dự án gốc (script tạm, không lưu): (a) so giao các token dạng mã/viết hoa/có số giữa bản gốc và thư mục này -> 41 token, toàn bộ là thuật ngữ chung (ISO, IEEE, SRS, NFR, KPI, STEP, tên file của skill mới...), không có tên riêng; (b) tìm theo danh sách từ khóa tên dự án/khách hàng/phần cứng đặc thù -> 0 phát hiện (chỉ có quyền Android `BLUETOOTH_CONNECT` trong `_COMMON/ADAPTATION_MAP.md`, bản sao nguyên văn của tài liệu chung). Giới hạn: quét theo từ khóa/token, không thay cho việc người đọc lướt qua.
- Tính toán độ tương phản WCAG 2.x bằng script stdlib tạm (không lưu): 21.00, 12.58, 8.26, 4.35, 4.34, 8.27.
- `TEXT_PLAYBOOK.txt`: script kiểm tạm (không lưu) báo UTF-8 không BOM, không CR/tab/bảng/fence ngoài khối `[BLOCK]`, 2 khối `[BLOCK]` đóng mở đủ, không dòng `## ` trong khối, đúng 10 mục `## 1.`..`## 10.` theo thứ tự; 13,716 ký tự (15,958 byte), mục dài nhất 2,760 ký tự. Còn cảnh báo "possible HTML" ở các placeholder dạng `<ID thật>` và `<br>` trong khối (giống mẫu của umbrella).

## 8. Known gaps (nói thẳng)

- Chưa có agent nhỏ nào chạy thử skill từ `TEXT_PLAYBOOK.txt`; worksheet mẫu do chính agent viết trong phiên chuyển thể.
- Số liệu riêng của Guardian (p95 theo từng thiết bị, >=200 sự kiện, 15 lần soak, cửa sổ 30 phút, 10 MB cho 1.500 mục luật, 0 chuỗi cứng, nháy <=3 lần/giây, tương phản >=7:1) là ASSUMPTION A-003..A-009 đang Open, chưa chủ dự án duyệt.
- Kiến thức nền Android chưa xác minh lại bằng tài liệu: `PowerManager.getCurrentThermalStatus` từ API 29 (Q-beh-01) và việc Android Lint có bắt chuỗi cứng trong Compose (Q-des-01).
- Độ tương phản tính bằng công thức, chưa đo màn hình thật; ngưỡng ≥7:1 của NFR-A11Y-001 vs `#6B7280` (4.34:1) ở teleprompter là `Q-spec-02` (Function khác quyết).
- Mẫu SRS gộp là bản sao tại thời điểm chạy; nếu SRS mẫu của umbrella đổi, phải chạy lại E3-E9.
- Chưa chạy `export_text_bundle.py` của umbrella lên `TEXT_PLAYBOOK.txt`; chỉ tự kiểm kích thước/định dạng bằng script riêng. Playbook 13,716 ký tự: dưới trần 16,000 nhưng VƯỢT mục tiêu 12,000 (giữ danh sách 17 NFR kèm chủ sở hữu để agent nhỏ không cần đọc registry).
- Playbook chưa được agent nhỏ nào chạy thử; chưa biết agent có phân biệt đúng "Ghi chú phạm vi" và dòng `⚠️` khi chỉ có playbook.
- Chưa thử trên Function thật ngoài LiveGuardian và chưa chạy skill trong luồng `/swe1-review` của umbrella.
- Ngưỡng cảnh báo của tool (ví dụ thiếu "measured by" chỉ là cảnh báo) là lựa chọn của người chuyển thể, chưa được chủ dự án duyệt.
