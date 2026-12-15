# SWE.1 Status (LD)

Cập nhật: 2026-12-15 (sau khi áp dụng gói PROP-01 do chủ dự án duyệt ngày 2026-12-14). Trạng thái: `NOT_STARTED | DRAFT | CHECKED | REVIEWED`.

- **CHECKED** = `check_srs` 0 lỗi / 0 cảnh báo (kèm `--known-ids` 650 ID toàn dự án, lấy bằng `dep_scan.py extract`) và có mặt trong kiểm phủ. **Chưa có function nào REVIEWED**: `/swe1-review` chưa chạy cho từng function (`docs/REVIEW/` chưa tạo).
- Dependency: cột D của bảng nói `None / chuẩn / cũ` theo `dep_scan.py graph`. "chuẩn" = đúng ngữ pháp của skill Dependency; "cũ" = ID trần (cảnh báo W-LEGACY, chưa gán `(Type)` và trích Given).
- PROP-01 (15 mục) đã duyệt và áp dụng: xem `PROPOSALS.md` mục 9 và `QA/LD_SWE1_QA_Log.md` (A-020 đến A-028).

| Function | Status | File | UC | SC | NFR | KiB | D: None / chuẩn / cũ | Ghi chú |
|---|---|---|---|---|---|---|---|---|
| F01 AccountPrivacy | CHECKED | LD_SWE1_AccountPrivacy_SRS.md | 20 | 89 | 4 | 348 | 19 / 38 / 32 | NFR phụ PRIVACY_111; A-016 (Edge Function thứ 5); PROP-01: A1 chế độ khách, A2, A3, A4, B6 (LocalData P2), C2 không vào đồng bộ/telemetry; 40 trong 68 W-SWE2-CYCLE |
| F02 SessionSetup | CHECKED | LD_SWE1_SessionSetup_SRS.md | 9 | 42 | 0 | 169 | 7 / 20 / 15 | không sở hữu NFR; A-012/A-014 khớp; PROP-01/C1 nhập kịch bản (`LD_TemplateLibrary_UC_005`), A1 giới hạn Free của khách |
| F03 ScriptAI | CHECKED | LD_SWE1_ScriptAI_SRS.md | 6 | 25 | 3 | 127 | 0 / 2 / 23 | NFR phụ PERFORMANCE_131; ngân sách AI §10.3 chỉ là thông tin; PROP-01/A1 cổng đăng nhập cho khách |
| F04 PreCheck | CHECKED | LD_SWE1_PreCheck_SRS.md | 4 | 27 | 1 | 130 | 0 / 3 / 24 | NFR phụ PERFORMANCE_141; mâu thuẫn mở A-018, A-019; PROP-01/C1 (kịch bản nhập vẫn qua tiền kiểm), C2 (nhãn từ khóa riêng) |
| F05 TextMatcher | CHECKED | LD_SWE1_TextMatcher_SRS.md | 8 | 51 | 3 | 183 | 11 / 40 / 0 | pilot; Dependency đúng ngữ pháp chuẩn; mâu thuẫn mở A-018; PROP-01/C2 `LD_EffectiveRules_UC_002` (P2) |
| F06 TimelinePlanner | CHECKED | LD_SWE1_TimelinePlanner_SRS.md | 3 | 19 | 0 | 81 | 0 / 0 / 19 | không đổi bởi PROP-01 |
| F07 LiveTeleprompter | CHECKED | LD_SWE1_LiveTeleprompter_SRS.md | 6 | 32 | 1 | 154 | 0 / 32 / 0 | Dependency đúng ngữ pháp chuẩn; NFR_PERFORMANCE_151 chỉ trích F05; A-011; PROP-01/B0 (`#9CA3AF`), B3 (màu chữ, giãn dòng) |
| F08 LiveGuardian | CHECKED | LD_SWE1_LiveGuardian_SRS.md | 3 | 27 | 1 | 126 | 0 / 12 / 15 | pilot; đã sửa theo A-011; PROP-01/B0, B5 (rung), C2 (cảnh báo từ khóa riêng) |
| F09 LiveDirectorClock | CHECKED | LD_SWE1_LiveDirectorClock_SRS.md | 6 | 26 | 0 | 110 | 0 / 2 / 24 | A-013 (kiểm panic dính cạnh thuộc F09); PROP-01/B5 (rung và âm "Ting" ở mốc) |
| F10 LiveSessionLifecycle | CHECKED | LD_SWE1_LiveSessionLifecycle_SRS.md | 11 | 47 | 6 | 199 | 0 / 6 / 41 | T-STM 16 dòng; A-012; mâu thuẫn mở A-019; PROP-01/C3 `LD_Rehearsal_UC_002` (P3) |
| F11 PostLiveReport | CHECKED | LD_SWE1_PostLiveReport_SRS.md | 3 | 25 | 2 | 111 | 0 / 2 / 23 | NFR phụ PERFORMANCE_211/212; A-015 khớp; PROP-01/C2 (nhãn "từ do bạn thêm" trong báo cáo); Q-beh-F11-07 về KPI |
| F12 DictionarySync | CHECKED | LD_SWE1_DictionarySync_SRS.md | 5 | 29 | 1 | 155 | 0 / 2 / 27 | NFR SECURITY_004 (trích thêm SECURITY_002); PROP-01/A1 (đồng bộ từ điển cho khách); A-026 mâu thuẫn mở với NFR-SEC-003 |
| F13 BillingEntitlement | CHECKED | LD_SWE1_BillingEntitlement_SRS.md | 5 | 26 | 0 | 115 | 0 / 10 / 16 | PRICE_X1/PRICE_X2 là tham số, không có số tiền; PROP-01/A1: khách luôn Free, mua và khôi phục Pro cần đăng nhập |
| F14 AppSettings | CHECKED | LD_SWE1_AppSettings_SRS.md | 12 | 53 | 9 | 230 | 19 / 25 / 9 | khối NFR dùng chung, thêm `LD_NFR_ACCESSIBILITY_243`; PROP-01: B0–B5, B7, C2 (giao diện), `LD_DisplaySettings_UC_005` (thứ tự mục S12) |
| **Tổng** | | 14 tệp | **101** | **518** | **31** | **2238** | **56 / 194 / 268** | |

Số khối NFR: 31, mỗi ID được định nghĩa đúng một lần (F07 chỉ trích `LD_NFR_PERFORMANCE_151` của F05). So với trước PROP-01 là thêm một khối: `LD_NFR_ACCESSIBILITY_243` (F14).

## Kiểm toàn cục

| Kiểm | Kết quả |
|---|---|
| `check_srs` cả 14 tệp | 0 lỗi, 0 cảnh báo |
| Kiểm phủ nguồn (`coverage_report.md`) | 135 ID nguồn: 117 COVERED, 18 info, 0 UNCOVERED, 0 ID lạ |
| ID khối NFR trùng | Không |
| `dep_scan.py graph` | 0 lỗi mức E; 268 W-LEGACY; 68 W-SWE2-CYCLE (cảnh báo vòng ở mức UC khi SWE.2 gộp; trước PROP-01 là 46) |
| `XREF[...]` còn lại | 0 |
| Bảo toàn ID cũ so với bản trước PROP-01 | 0 ID mất ở cả 14 tệp |
| Từ cấm (số tiền gói, "đã được rà soát pháp lý", sơ đồ) | không có |

## Việc chưa làm (nói thẳng)

1. **Bước Dependency chuẩn của skill chưa làm cho 268/518 scenario** (dạng ID trần). Đồ thị đã sạch vòng và ID treo, nhưng các liên kết chưa có `(Type)` và trích Given. Chạy tiếp bằng skill `SWE1_Dependency_Analysis` (nên chia theo từng Function).
2. **`/swe1-review` chưa chạy** cho 14 function, nên chưa function nào ở trạng thái REVIEWED.
3. **Kích thước**: mỗi SRS 82–348 KiB, vượt mức 70 KB mong muốn của hướng dẫn viết (F01 348 KiB, F14 230 KiB). Tổng 2238 KiB.
4. **Mâu thuẫn và điểm lệch mở** (QA Log): A-018 (thời điểm nạp chỉ mục luật), A-019 (vị trí nút bắt đầu và cổng FR-PRE-004), A-026 (NFR-SEC-003 so với đồng bộ từ điển cho khách), A-027 (telemetry của khách và KPI với sự kiện từ khóa riêng). Chưa sửa trong SRS.
5. Mọi ASSUMPTION còn Open (392 A, 201 Q-spec, 151 Q-beh trong các tệp QA riêng); chưa có chủ dự án xác nhận.
6. Các khẳng định Technical Feasibility (API Android, Supabase, Google Play) viết từ kiến thức chung, chưa đối chiếu tài liệu chính thức; phần PROP-01 nêu ở A-028. Căn cứ pháp lý của "xuất dữ liệu cá nhân" (Q-spec-F01-23) chưa kiểm.
7. Tệp mẫu `sample/` của skill chưa cập nhật theo 6 điểm lệch định dạng mà các agent nêu.
8. **Chờ chủ dự án (không chặn SWE.2):** giá trị các tham số cấu hình (Q-prod-03), nhà cung cấp SMTP (Q-prod-04), nơi đặt trang xóa tài khoản và hộp thư nhận yêu cầu (Q-prod-05), số tiền `PRICE_X1`/`PRICE_X2` (Q-prod-01).
9. **W-SWE2-CYCLE tăng từ 46 lên 68** (40 cảnh báo ở F01): cụm đăng nhập, đồng ý, đồng bộ có phụ thuộc hai chiều ở mức UC; SWE.2 phải quyết thứ tự khi gộp.
