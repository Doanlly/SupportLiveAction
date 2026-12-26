# Dynamic Design Review — LD_SWE2_SAD_AccountPrivacy.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_AccountPrivacy.md (version 1.0.2, 17-Dec-2026; 6308 dòng) |
| SRS | ../../docs/SWE.1/LD_SWE1_AccountPrivacy_SRS.md (version 0.3) |
| QA Log | ../../docs/SWE.2/QA/AccountPrivacy_QA_Log.md (75 assumption A-F01-101..175; 22 câu hỏi Q-…, 10 còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_AccountPrivacy/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_AccountPrivacy_static_review_20261217.md (bảng: ../../docs/REVIEW/LD_SWE2_SAD_AccountPrivacy/static/) |
| Date | 2026-12-21 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 2 | 1 | 0 | 0 | 3 |
| Medium | 2 | 1 | 0 | 4 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 4 | 2 | 0 | 4 | 10 |

Phạm vi: 90 sequence (INIT `LD_AccountPrivacy_INIT_SQ_001` và 89 scenario của sáu use case nhóm AccountAuth, ConsentPrivacy, Onboarding, UserDataSync, LocalData) đối chiếu 90 ma trận, 1781 step (STP-0001 .. STP-1781), 804 dòng chuỗi trạng thái (DD-03), 272 dòng bất thường do 4 subagent trích từ 5 pack (150 KB mỗi pack), 23 trạng thái (DD-05), 14 trigger (DD-06), 10 điểm đồng thời (DD-07), 11 tài nguyên (DD-08), 18 cạnh màn hình (DD-09). Cả 89 scenario của SRS đều có ma trận và sequence, không có placeholder (DD-01).

Ba điểm nặng nhất: F01 (Serious): `UserTableDao.reassignOwnerless` chuyển cả `consent_records` của khách sang tài khoản vì bảng này nằm trong danh sách bảng đồng bộ (2.4.1 L1397), trái SRS (khách giữ nguyên bản ghi đồng ý không chủ) và trái ghi chú của chính T-SEQ (L2498). F02 (Serious): hai đường đăng nhập bằng email và Google đọc `takeReturnRoute()` rồi luôn `Navigate(route = sessions)` (L1678-L1681, L1747-L1750), còn hai sequence đồng ý đi tới "sessions or the return route"; tuyến không bị xóa khi người dùng bỏ S02. F03 (Serious, Confirm): `markSynced(table, ids)` xóa cờ `dirty` theo id, không so `updated_at`, và lượt đồng bộ đang chạy không bị hủy khi đăng xuất / xóa dữ liệu.

Nhiều điểm static chuyển sang đã kiểm bằng step / sequence của 3.1; kết quả ở mục dưới. Mẫu chung của cả SAD (85 sequence): `ref [LD_AccountPrivacy_INIT_SQ_001]` không giới hạn step (F08, mẫu chung nhiều SAD, sửa cơ học được).

## Đã báo ở static review

- F01 (static) — Tuyến quay lại sau đăng nhập: đường S09 không ghi tuyến, và tuyến chỉ là chuỗi không có `sessionId` — ảnh hưởng 17 step / 9 sequence (STP-0095 … STP-0096, STP-0132 … STP-0133, STP-0335 … STP-0336, STP-0348 … STP-0349, STP-0606 … STP-0607, STP-0684 … STP-0685, STP-0714 … STP-0715, STP-0725, STP-0753 … STP-0754; SEQ-03, SEQ-04, SEQ-16, SEQ-18, SEQ-34, SEQ-39, SEQ-40, SEQ-41, SEQ-42)
- F02 (static) — Đường xóa dữ liệu của chủ bỏ sót hàng `users` (email), tệp riêng của ứng dụng và `tech_log` của F10 — ảnh hưởng 14 step / 4 sequence (STP-0087 … STP-0088, STP-0124 … STP-0125, STP-0263 … STP-0268, STP-0279 … STP-0280, STP-0512 … STP-0513; SEQ-03, SEQ-04, SEQ-12, SEQ-27)
- F03 (static) — Giá trị đầu và tín hiệu "đã nạp" của `authState`, `ownerId`, `ConsentStore.state / decided`, `guestChosen`, `onboardingCompleted` không được nêu — ảnh hưởng 166 step / 59 sequence (STP-0003 … STP-0010, STP-0015 … STP-0016, STP-0019 … STP-0020, STP-0028 … STP-0029, STP-0034 … STP-0035, STP-0204 … STP-0205, STP-0220 … STP-0221, STP-0232 … STP-0233, STP-0241 … STP-0242, STP-0252 … STP-0253, STP-0300 … STP-0301, STP-0324 … STP-0325, STP-0327 … STP-0328, STP-0332 … STP-0333, STP-0359 … STP-0360, STP-0378 … STP-0379, STP-0403 … STP-0404, STP-0414 … STP-0415, STP-0423 … STP-0424, STP-0445 … STP-0446, STP-0486 … STP-0487, STP-0497 … STP-0498, STP-0531 … STP-0532, STP-0577 … STP-0578, STP-0593 … STP-0594, STP-0670 … STP-0671, STP-0722 … STP-0723, STP-0741 … STP-0742, STP-0802 … STP-0803, STP-0829 … STP-0830, STP-0832 … STP-0833, STP-0852 … STP-0853, STP-0856 … STP-0857, STP-0866 … STP-0867, STP-0875 … STP-0876, STP-0888 … STP-0889, STP-0894 … STP-0897, STP-0904 … STP-0907, STP-0914 … STP-0915, STP-0957 … STP-0964, STP-0969 … STP-0974, STP-0977 … STP-0978, STP-0990 … STP-0991, STP-0995 … STP-0996, STP-1002 … STP-1003, STP-1026 … STP-1027, STP-1045 … STP-1046, STP-1057 … STP-1058, STP-1078 … STP-1079, STP-1095 … STP-1096, STP-1100 … STP-1101, STP-1105 … STP-1106, STP-1192 … STP-1193, STP-1204 … STP-1205, STP-1211 … STP-1212, STP-1229 … STP-1230, STP-1246 … STP-1247, STP-1289 … STP-1290, STP-1322 … STP-1323, STP-1357 … STP-1358, STP-1399 … STP-1400, STP-1441 … STP-1442, STP-1468 … STP-1469, STP-1495 … STP-1496, STP-1525 … STP-1526, STP-1565 … STP-1566, STP-1613 … STP-1614, STP-1659 … STP-1660, STP-1691 … STP-1692, STP-1707 … STP-1708, STP-1722 … STP-1723, STP-1742 … STP-1743, STP-1758 … STP-1759; SEQ-01, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-14, SEQ-15, SEQ-16, SEQ-19, SEQ-20, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-27, SEQ-29, SEQ-32, SEQ-33, SEQ-39, SEQ-41, SEQ-42, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-50, SEQ-51, SEQ-52, SEQ-55, SEQ-56, SEQ-58, SEQ-59, SEQ-60, SEQ-61, SEQ-62, SEQ-63, SEQ-64, SEQ-65, SEQ-69, SEQ-70, SEQ-71, SEQ-73, SEQ-74, SEQ-76, SEQ-77, SEQ-78, SEQ-79, SEQ-80, SEQ-81, SEQ-82, SEQ-83, SEQ-84, SEQ-85, SEQ-86, SEQ-87, SEQ-88, SEQ-89)
- F04 (static) — `UserTableDao` chạy SQL theo bốn cột chuẩn và tên bảng cố định, nhưng `personal_keywords`, `panic_templates`, `milestone_results` và bảng phiên của F10 khác cột hoặc khác tên — ảnh hưởng 66 step / 24 sequence (STP-0265 … STP-0266, STP-0365 … STP-0366, STP-0382 … STP-0383, STP-0407 … STP-0408, STP-0429 … STP-0430, STP-0451 … STP-0452, STP-0490 … STP-0491, STP-0512 … STP-0513, STP-0535 … STP-0536, STP-0708 … STP-0709, STP-1013 … STP-1014, STP-1017 … STP-1018, STP-1021 … STP-1022, STP-1032 … STP-1033, STP-1036 … STP-1037, STP-1040 … STP-1041, STP-1065 … STP-1066, STP-1069 … STP-1070, STP-1073 … STP-1074, STP-1084 … STP-1085, STP-1088 … STP-1091, STP-1111 … STP-1112, STP-1252 … STP-1253, STP-1295 … STP-1296, STP-1328 … STP-1329, STP-1368 … STP-1369, STP-1410 … STP-1411, STP-1506 … STP-1507, STP-1532 … STP-1533, STP-1580 … STP-1581, STP-1626 … STP-1627, STP-1666 … STP-1667; SEQ-12, SEQ-19, SEQ-20, SEQ-22, SEQ-24, SEQ-25, SEQ-27, SEQ-29, SEQ-40, SEQ-59, SEQ-60, SEQ-62, SEQ-63, SEQ-65, SEQ-74, SEQ-76, SEQ-77, SEQ-78, SEQ-79, SEQ-82, SEQ-83, SEQ-84, SEQ-85, SEQ-86)
- F06 (static) — `CredentialManager.getCredential(context, request)` cần Activity context nhưng không có nguồn Activity trong thiết kế — ảnh hưởng 12 step / 2 sequence (STP-0105 … STP-0106, STP-0109 … STP-0110, STP-0113 … STP-0114, STP-0188 … STP-0189, STP-0192 … STP-0193, STP-0196 … STP-0197; SEQ-04, SEQ-08)
- F07 (static) — Tên sự kiện telemetry không bị ràng buộc vào 5 tên cho phép của SRS — ảnh hưởng 4 step / 2 sequence (STP-1190 … STP-1191, STP-1202 … STP-1203; SEQ-69, SEQ-70)
- F08 (static) — `SignInService` và `MergeService` giữ state trong RAM dùng chung nhiều ViewModel nhưng không khai Hilt scope — ảnh hưởng 36 step / 13 sequence (STP-0040 … STP-0041, STP-0095 … STP-0098, STP-0132 … STP-0135, STP-0348 … STP-0349, STP-0371 … STP-0372, STP-0376 … STP-0377, STP-0386 … STP-0387, STP-0396 … STP-0397, STP-0401 … STP-0402, STP-0435 … STP-0436, STP-0606 … STP-0607, STP-0682 … STP-0685, STP-0712 … STP-0715, STP-0753 … STP-0754; SEQ-01, SEQ-03, SEQ-04, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-24, SEQ-34, SEQ-39, SEQ-40, SEQ-42)
- F09 (static) — `UserTableDao` ghi 11 bảng thuộc repository của function khác mà không qua repository chủ — ảnh hưởng 28 step / 11 sequence (STP-0365 … STP-0366, STP-0429 … STP-0430, STP-0451 … STP-0452, STP-0708 … STP-0709, STP-1017 … STP-1018, STP-1021 … STP-1022, STP-1036 … STP-1037, STP-1040 … STP-1041, STP-1069 … STP-1070, STP-1073 … STP-1074, STP-1088 … STP-1089, STP-1368 … STP-1369, STP-1410 … STP-1411, STP-1506 … STP-1507; SEQ-19, SEQ-24, SEQ-25, SEQ-40, SEQ-59, SEQ-60, SEQ-62, SEQ-63, SEQ-78, SEQ-79, SEQ-82)
- F10 (static) — `RetentionWorker` được giao việc tự lên lịch ở `Application.onCreate` — ảnh hưởng 2 step / 1 sequence (STP-0036 … STP-0037; SEQ-01)
- F11 (static) — Presentation gọi thẳng Data không phải Repository: `MyDataViewModel → LocalDataManager`, `AccountViewModel → ExternalLauncher` — ảnh hưởng 4 step / 2 sequence (STP-0617 … STP-0618, STP-0631 … STP-0632; SEQ-35, SEQ-37)
- F12 (static) — Hai dòng 2.3 sai loại hoặc sai đầu mút: #58 (`WorkManager → RetentionWorker`) và #130 (`Credential Manager → Supabase`) — ảnh hưởng 4 step / 2 sequence (STP-0113 … STP-0114, STP-0196 … STP-0197; SEQ-04, SEQ-08)
- F13 (static) — Hợp đồng `delete-account` không nêu cách phục hồi khi máy chủ đã xóa mà máy khách không nhận được phản hồi — ảnh hưởng 8 step / 2 sequence (STP-0254 … STP-0255, STP-0258 … STP-0259, STP-0302 … STP-0303, STP-0306 … STP-0307; SEQ-12, SEQ-14)
- F15 (static) — 2.4 #76 `TechLogStore.append` thiếu Consumer `PreCheckService` mà A-SP-32 và shared_ports đã quyết — ảnh hưởng 2 step / 1 sequence (STP-1116 … STP-1117; SEQ-65)

### Các điểm static chuyển sang: kết quả kiểm bằng step / sequence của 3.1

Các điểm dưới đây không thành finding dynamic riêng (trừ nơi ghi finding); chỉ ghi điều 3.1 cho thấy thêm so với static.

- Thứ tự nạp lúc khởi động (static F03). INIT `LD_AccountPrivacy_INIT_SQ_001` bước 1 (L1481-L1552) gọi `StartupService.startDestination` rồi thu `AccountPrefs.onboardingCompleted`, `AccountPrefs.guestChosen`, `AuthRepository.authState` (lồng `AccountPrefs.readSession`), `ConsentStore.decided` và `AccountDao.observeConsent` trong cùng bước, không có tín hiệu "đã nạp"; `AuthRepository.ownerId` trả `guest` cho tới khi `readSession` xong (STP-0019, STP-0020, STP-0028, STP-0029). Các sequence của 89 scenario đều bắt đầu từ "collectors registered" (85 `ref` INIT, F08). Không thêm bằng chứng mới ngoài static F03: giữ nguyên finding static. Bản ghi bị đóng dấu `guest` khi ghi trước lúc `readSession` xong và giá trị đầu của `AuthState` (STM-01 … STM-03, DD-05) cùng một nguyên nhân với static F03.
- Mất phản hồi / thử lại `delete-account` (static F13). `LD_AccountAuth_UC_003_SQ_001` (L2143-L2171) và `LD_AccountAuth_UC_003_SQ_003` (L2247) chỉ có nhánh "error 500 or 503 or a timeout: a failed Result" (L2262); không có nhánh "máy chủ đã xóa, máy khách không nhận được phản hồi" và không có bước thử lại. Giữ nguyên static F13 (STP-0254, STP-0255, STP-0258, STP-0259, STP-0302, STP-0303, STP-0306, STP-0307). Đường đăng xuất có cùng dạng lỗ hổng: xem F07.
- Lịch `RetentionWorker` (static F10). INIT bước 3 (#3, `WorkManager.enqueueUniquePeriodicWork`, STP-0036, STP-0037) do `RetentionWorker` tự đặt; lần chạy đầu "follows the app start" (3.3 L6293). Giữ nguyên static F10. Điểm dynamic mới là nhánh LIVE giữa chừng: F05.
- Đường S09 (khách dùng micro lần đầu) (static F01). `LD_ConsentPrivacy_UC_001_SQ_004` và `LD_ConsentPrivacy_UC_001_SQ_005` (SCN-041, SCN-042; SEQ-41, SEQ-42) không có `SignInService.rememberReturnRoute`, nhưng `takeReturnRoute()` được gọi ở SEQ-42 (STP-0753, STP-0754) và trả `prelive` theo ghi chú; DD-05 STM-12 ghi giá trị `prelive` không scenario nào đặt. Giữ nguyên static F01.
- `CredentialManager.getCredential` cần Activity context (static F06). `LD_AccountAuth_UC_001_SQ_003` (SEQ-04) bước gọi `CredentialManager.getCredential` (STP-0105, STP-0106, STP-0109, STP-0110, STP-0113, STP-0114) và bước tương ứng của SEQ-08 (STP-0188 … STP-0197) không có nguồn Activity; không thêm gì: giữ nguyên static F06 và F12.
- `UserTableDao` ghi 11 bảng của repository khác trong giao dịch gộp, với bảng không đủ bốn cột chuẩn (static F04, F09). Dynamic thêm ba hậu quả cụ thể từ bước 3.1: F01 (đổi chủ `consent_records`), F03 (`markSynced` / `applyRemote` theo id) và F09 (`countDirty` tính `personal_keywords`).
- Cổng đăng nhập F01 ↔ F03: bấm "Để sau" không gọi `GateCallback.onDismiss`, "Đăng nhập" luôn kết thúc ở `Navigate(sessions)`. Đã báo ở dynamic review của SAD F03 (ScriptAI, finding F01, L95-L102 của `LD_SWE2_SAD_ScriptAI_dynamic_review_20261217.md`); ở đây chỉ dùng làm bằng chứng cho F02, không tính hai lần.
- `violation_events` tải lên so với A-SP-40: Q-spec-F01-27 còn Open, không báo.
- 10 hàng 2.3 không có cạnh trong T-SEQ (#50, #114, #123 … #126, #128, #129, #130, #135): #50 và #130 đã nằm ở static F14 và F12; các hàng còn lại là cạnh cấu trúc (khai báo `Provider` / `Consumer`, không có message), không có step nào đòi chúng; không báo thêm.
- Đua giữa `SyncEngine` đang chạy và `MergeService.merge` / `reassignOwnerless`: CNC-03 đạt (SQLite tuần tự hóa các giao dịch Room, `markSynced` theo id nên dòng đã gộp không bị xóa cờ trước khi giao dịch xong). Đua giữa lượt chạy và đăng xuất: F03. Thứ tự `armPrompt` → `requestSync(SIGN_IN)` (PAIR-03): TRX-07 và TRX-08 khớp T-SEQ.
- Tuyến quay lại trong RAM khi process bị dừng lúc S02 mở (TRG-028): LFC-09; `takeReturnRoute() = null` rồi S03, nhất quán với SRS; không có finding riêng ngoài F02 (không xóa tuyến khi bỏ S02).

## E. Scenario coverage

### F01 — `UserTableDao.reassignOwnerless` chuyển cả `consent_records` của khách sang tài khoản, trái SRS và trái ghi chú T-SEQ

Dữ liệu: SCN-019, SCN-020, SCN-022, SCN-024, SCN-025, SEQ-19, SEQ-20, SEQ-22, SEQ-24, SEQ-25, STP-0361, STP-0362, STP-0365, STP-0366, STP-0380, STP-0381, STP-0382, STP-0383, STP-0405, STP-0406, STP-0407, STP-0408, STP-0425, STP-0426, STP-0429, STP-0430, STP-0447, STP-0448, STP-0451, STP-0452, STM-07, STM-08, STM-13, TRX-10

```text
Severity: Serious
Type: Defect
Description: [SD-E2] Khi chọn "Thêm", `reassignOwnerless` đổi chủ mọi bảng đồng bộ gồm `consent_records`; SRS đòi giữ bản ghi đồng ý của khách không chủ.
  Chi tiết: 2.4.1 (L1397, L1400) liệt kê `consent_records` trong danh sách bảng đồng bộ; 2.4 #106 (L1294) và ma trận `LD_AccountAuth_UC_005_SC_MAIN_001` (SCN-019, bước 3, L2470-L2472: "Update owner, updated_at and dirty in every synced table") đổi chủ và đặt `dirty = true` ở mọi bảng đó. Chính T-SEQ `LD_AccountAuth_UC_005_SQ_001` ghi ngược lại: "transcripts and consent rows stay with the guest owner" (L2498), và `LD_ConsentPrivacy_UC_001_SQ_005` lưu quyết định của khách với owner `guest`, `dirty = false` (L3623). SAD 3.2 CONSENT_PENDING (L6270) còn nói màn đồng ý của tài khoản "not copied from the decision of the guest". `countOwnerless` (#105, L1293) cũng đếm các dòng này.
  Vị trí: 2.4 #105 L1293, #106 L1294; 2.4.1 L1397, L1400; ma trận SCN-019 L2470-L2472; T-SEQ `LD_AccountAuth_UC_005_SQ_001` L2498; lặp lại ở `LD_AccountAuth_UC_005_SQ_006` (SCN-024) và `LD_AccountAuth_UC_005_SQ_007` (SCN-025).
  Bằng chứng: SRS `LD_AccountAuth_UC_005_SC_MAIN_001`: Then "The SW shall keep the transcripts and the consent records of the guest without an owner" (L922), Output Data "the 3 consent records of the guest still without an owner" (L930), Acceptance Criteria 4 "0 moved" (L931); Q29 (L940) nêu lý do: tài khoản có quyết định đồng ý riêng và transcript chỉ lưu khi mục (b) của đúng chủ đã đồng ý (BR-004). Điều kiện 35 (L319) của SRS tính bản ghi đồng ý không chủ vào "máy có bản ghi không chủ", nên số đếm của lời nhắc gộp là đúng; chỉ phần chuyển chủ sai.
  Hậu quả runtime: hộp thoại gộp chỉ hiện sau bước đồng ý của tài khoản ("Arm the merge prompt after the consent step", L1645, L1712), nên lúc chọn "Thêm" tài khoản đã có đủ dòng đồng ý của chính nó. Theo A-F01-118 mỗi mục một dòng theo chủ, đổi chủ 3 dòng của khách vào tài khoản gây trùng (chủ, mục): hoặc giao dịch một lần thất bại (nhánh SCN-025 hủy cả lượt gộp dù chỉ vì dòng đồng ý), hoặc thành hai bộ dòng và `applyRemote` ghi đè quyết định thật của tài khoản theo `updated_at`; SAD không nói trường hợp nào. Với (b) / (c) khách đã bật, quyết định của khách thành quyết định của tài khoản, trái BR-004 và PROP-01/A1.
Suggestion: Sửa 2.4.1 và 2.4 #106 để `reassignOwnerless` bỏ `consent_records` (giữ trong danh sách bảng đồng bộ của `SyncEngine`, nhưng loại khỏi `countOwnerless` hoặc đếm riêng nếu muốn nhắc gộp khi chỉ có dòng đồng ý), sửa dòng ma trận L2472 và SCN-020 / SCN-022 / SCN-024 / SCN-025 cho khớp ghi chú T-SEQ L2498; hoặc, nếu tác giả chủ ý chuyển, nêu rõ trong A-F01 và xin chủ dự án đổi SRS L922 / L931. Cần quyết định một phía.
```

### F02 — Hai đường đăng nhập trực tiếp bỏ tuyến quay lại; tuyến không bị xóa khi người dùng bỏ S02

Dữ liệu: SCN-003, SCN-004, SCN-017, SEQ-03, SEQ-04, SEQ-17, STP-0095, STP-0099, STP-0100, STP-0101, STP-0132, STP-0136, STP-0137, STP-0138, STP-0342, STP-0343, STP-0344, STM-10, TRX-07, TRX-08, LFC-09, SGR-06, SGR-07, SGR-10, SGR-11

```text
Severity: Serious
Type: Defect
Description: [SD-E2] Đăng nhập email / Google đọc `takeReturnRoute()` rồi luôn `Navigate(sessions)`; SRS đòi về "S03, hoặc màn nơi đăng nhập bắt đầu". Hai sequence đồng ý đã làm đúng, nên T-SEQ tự mâu thuẫn.
  Chi tiết: `LD_AccountAuth_UC_001_SQ_002` (SCN-003, SEQ-03): 2.1.3 `SignInService.takeReturnRoute()` (L1678) rồi 2.1.5 "clear busy and build Navigate(route = sessions)" (L1680); `LD_AccountAuth_UC_001_SQ_003` (SCN-004, SEQ-04) giống hệt (L1747, L1749). Ở `LD_ConsentPrivacy_UC_001_SQ_002` (L3464-L3465) và `LD_ConsentPrivacy_UC_001_SQ_003` (L3527-L3528) cùng bước ghi "Navigate(route = sessions or the return route)". Tuyến do `rememberReturnRoute` đặt ở `LD_AccountAuth_UC_004_SQ_004` (L2429-L2434) và ở `LD_AccountAuth_UC_007_SQ_003`. Không có `LoginUiEvent` hủy (L1372) và không có step xóa tuyến khi người dùng quay lại từ S02 mà không đăng nhập, nên tuyến cũ còn trong RAM tới lần đăng nhập sau (LFC-09). Về cổng: `LD_AccountAuth_UC_004_SQ_003` (SEQ-17, L2396) "emit Dismiss and call nothing", còn 2.4.1 (L1373) ghi `GateCallback.onDismiss` "called when the user taps `Để sau`" (A-SP-33, A-F01-170).
  Vị trí: L1678-L1681, L1747-L1750, L3464-L3465, L3527-L3528, L2396, L1372-L1373; STP-0095 … STP-0101, STP-0132 … STP-0138, STP-0342 … STP-0344.
  Bằng chứng: SRS L409 / L437 (UI: "the next screen is chosen by LD_ConsentPrivacy_UC_001_SC_MAIN_001 or LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001 (S03, or the screen from which the sign-in was started)"), L958, L1016, L1554, L1580 ("the sign-in gate or the Account section of S12"). Phía F03 đã báo cổng `Để sau` / `Đăng nhập` ở dynamic review của SAD F03 (finding F01, L95-L102).
  Hậu quả runtime: người dùng đăng nhập từ cổng (S06, S13) hoặc từ mục Tài khoản của S12 bằng email OTP hoặc Google và kết thúc ở S03, không về màn đã mở; `takeReturnRoute` đọc rồi xóa tuyến mà kết quả bị bỏ. Ngoài ra, khi người dùng mở S02 từ cổng rồi quay lại không đăng nhập, tuyến vẫn nằm trong RAM; lần đăng nhập sau đi trực tiếp từ màn chào sẽ nhận tuyến cũ (ở đường đồng ý, nơi `takeReturnRoute` được dùng) thay vì S03.
Suggestion: Sửa `LD_AccountAuth_UC_001_SQ_002` và `LD_AccountAuth_UC_001_SQ_003` thành "sessions or the return route" như hai sequence đồng ý (cùng mẫu ở L3465); thêm một message xóa tuyến (ví dụ `SignInService.clearReturnRoute`, hoặc xóa khi `LoginViewModel` bị hủy) cho thoát S02 không đăng nhập; thống nhất với SAD F03 về `GateCallback.onDismiss` theo đề xuất của finding F01 ở dynamic review của SAD F03 (một lần qua điều phối).
```

## F. Step realization

### F04 — `SyncEngine` và `TelemetryQueue` chỉ có nhánh "không phản hồi"; thiếu nhánh máy chủ từ chối (401 / 4xx), lặp theo lô 200 dòng và bước thử lại

Dữ liệu: SCN-065, SCN-073, SEQ-65, SEQ-73, STP-1113, STP-1114, STP-1115, STP-1122, STP-1233, STP-1234, STP-1235, STM-17, TRX-05

```text
Severity: Medium
Type: Defect
Description: [SD-F6] SRS nêu "từ chối hoặc không phản hồi"; T-SEQ chỉ mô hình "No answer", không có nhánh từ chối, 401, vòng lô 200 dòng hay bước thử lại.
  Chi tiết: `LD_UserDataSync_UC_001_SQ_008` (SCN-065, L4726) có `pushRows` → "No answer from the server" (STP-1113, STP-1114) rồi "the push failed: do not call markSynced … set state = FAILED" (L4739) và "stop the run … the retry waits for" lần kích hoạt kế (STP-1122). `LD_UserDataSync_UC_003_SQ_005` (SCN-073, L5094) làm tương tự cho `insertTelemetry` (STP-1233 … STP-1235). Không có: (a) `pushRows` trả lỗi từ máy chủ (4xx / 401 làm mới token qua `AuthRepository.accessToken` một lần rồi thử lại); (b) vòng "tối đa 200 hàng mỗi bảng mỗi lượt, lặp tới khi hết" của A-F01-152 (không có `loop` ở SCN-065; `loop [for each synced table]` ở SEQ-59 và SEQ-62 chỉ lặp theo bảng); (c) lô thất bại giữa chừng khi các lô trước đã `markSynced`; (d) bước đặt lịch thử lại, 3.3 L6291 ghi "no timer and no polling".
  Vị trí: L4700-L4739, L5073-L5094, 3.3 L6291; QA Log A-F01-152 (dòng 103), A-F01-151 (dòng 102).
  Bằng chứng: SRS `LD_UserDataSync_UC_001_SC_EXCEPTION_001` When "The server rejects or does not answer the upload request" (L2399); `LD_UserDataSync_UC_003_SC_EXCEPTION_001` (L2657); SRS bảng chuyển trạng thái dòng 5 (L270).
  Hậu quả runtime: một phản hồi 401 hoặc 5xx không có đường kết thúc xác định trong T-SEQ (trạng thái `FAILED` hay `OFFLINE`, có làm mới token không); người dùng có nhiều hơn 200 dòng chỉ được đẩy một lô mỗi lần kích hoạt nếu cài đặt không lặp. Lỗi mạng giữa lượt còn lại `FAILED` tới khi có kích hoạt mới (đổi mạng, ghi cục bộ), có thể không bao giờ nếu thiết bị đứng yên.
Suggestion: Thêm sequence hoặc nhánh `alt` cho phản hồi bị từ chối (kèm nhánh 401 làm mới token một lần), thêm `loop [more than 200 rows]` vào sequence đồng bộ chính và ghi rõ điều kiện kích hoạt lại sau `FAILED` (ví dụ `CONNECTIVITY` hoặc `APP_START` đủ hay cần retry có `backoff`); xin tác giả xác nhận rằng "không polling" là chủ ý.
```

### F05 — LIVE bắt đầu giữa lượt đồng bộ / tải telemetry / lượt dọn: hủy lượt chỉ có ở 3.3 và 3.4, không có trong T-SEQ

Dữ liệu: SCN-061, SCN-066, SCN-067, SCN-068, SEQ-61, SEQ-66, SEQ-67, SEQ-68, STP-1047, STP-1123, STP-1125, STP-1145, STP-1147, STP-1167, STP-1169, STP-1227, STM-15, STM-18, STM-21, TRX-02, CNC-07, LFC-04, LFC-05, LFC-06

```text
Severity: Medium
Type: Request
Description: [SD-F6] 3.3 nói `isLive` true hủy lượt đồng bộ và `RetentionWorker` trả SKIPPED_LIVE; mọi T-SEQ chỉ kiểm `isLive` ở đầu lượt, không sequence nào có LIVE bắt đầu giữa chừng.
  Chi tiết: SAD L72 và 3.2 (L6278): khi LIVE "no sync run, no telemetry upload, no retention pass and no token refresh start". 3.3 L6291: "`isLive` true cancels the run, and `markSynced` runs only after a push returns"; L6293: worker "returns SKIPPED_LIVE when `isLive` is true". Nhưng `LD_UserDataSync_UC_001_SQ_004` (SCN-061, L4545, STP-1047) chỉ kiểm `isLive` ở bước 2 rồi đặt `SUSPENDED_LIVE` (STP-1049); ba sequence dọn (SCN-066, SCN-067, SCN-068; L4758, L4809, L4860) chỉ có nhánh chạy hết, dù ma trận ghi "Run the pass unless a session is LIVE" (STP-1123, STP-1145, STP-1167); không sequence nào cho `isLive` đổi sang true khi một lô đang đẩy, một lô telemetry đang tải hoặc worker đang xóa. SRS có chuyển trạng thái dòng 6 "SYNC_RUNNING, phiên vào LIVE → SYNC_PENDING" (L271) và `LD_UserDataSync_UC_001_SC_ALTERNATE_003` (L2272).
  Vị trí: L72, L6278, L6291-L6293, L6304-L6306; STP-1047 … STP-1049, STP-1123 … STP-1126, STP-1145 … STP-1148, STP-1167 … STP-1170, STP-1227.
  Bằng chứng: SRS L271 (SM_ACCOUNTPRIVACY_SYNC, dòng 6); NFR-BAT-001 và NFR-THERM-001 được 3.4 L6304-L6306 dẫn làm cơ sở.
  Hậu quả runtime: điểm kiểm thử cho "0 yêu cầu mạng sau khi phiên vào LIVE" không có trong 3.1; người cài đặt chỉ dựa 3.3. Nếu lượt đang chạy không hủy ngay, một lô có thể tiếp tục tải lên trong phiên LIVE (D4: không mạng trên đường LIVE), và `SyncState` có thể kẹt `SYNCING` tới khi lượt kết thúc.
Suggestion: Thêm một sequence ngoại lệ cho từng loại lượt (đồng bộ, telemetry, retention) trong đó `LiveActivityGate.isLive` phát true giữa chừng: hủy lô, không `markSynced` cho lô chưa xong, `SyncState` về `SUSPENDED_LIVE`; hoặc ghi rõ trong 3.1 rằng LIVE chỉ được kiểm ở đầu lượt và sửa 3.3, 3.4 cho khớp.
```

### F06 — Xuất dữ liệu: cờ `localOnly` không được chuyển từ `MyDataService` sang kết quả, và `SyncEngine.syncNow` không có giới hạn thời gian

Dữ liệu: SCN-084, SCN-085, SEQ-84, SEQ-85, STP-1568, STP-1569, STP-1575, STP-1597, STP-1616, STP-1617, STP-1620, STP-1643

```text
Severity: Medium
Type: Request
Description: [SD-F5] `MyDataService` đặt `localOnly = true` rồi `exportTo` trả `localOnly = false`, không step nào mang cờ về ViewModel; `syncNow` chờ vô hạn không hủy.
  Chi tiết: `LD_LocalData_UC_003_SQ_003` (SCN-085, L5921): sync lỗi thì "continue with the data on the device and mark the summary localOnly = true" (L5941, L5944: Output MyDataService), nhưng `LocalDataManager.exportTo` luôn "return ExportSummary(recordsPerGroup, formatVersion = 1, localOnly = false)" (L5781, L5823, L5867, L5912, L5955); không có step đặt lại hoặc chuyển cờ (STP-1620 → STP-1643). `SyncEngine.syncNow()` là hàm chờ kết quả (2.4 #60, L1248; "the export waits for the end of the pass", L5849, L5938) không có thời hạn, không có `ref` tới sequence đồng bộ nào và không nói cách hủy khi người dùng bỏ màn; khi offline trả "a failed result without a request" (STP-1620).
  Vị trí: L1248, L5742, L5781, L5823, L5849, L5867, L5900, L5912, L5938-L5944, L5955; 3.3 L6291.
  Bằng chứng: SRS `LD_LocalData_UC_003_SC_EXCEPTION_001` Then (L3049): "display 1 message stating that the file contains only the data on the device and may lack newer data of the server"; SAD 3.3 L6291 (`syncNow` là một trigger của lượt).
  Hậu quả runtime: thông báo "chỉ có dữ liệu trên máy" có thể không hiện (ViewModel đọc `localOnly` từ kết quả `exportTo`); người dùng nghĩ tệp xuất gồm cả dữ liệu máy chủ. Mạng chập chờn làm "Xuất dữ liệu" treo, vì LIVE khóa mục này (L6278) nhưng không có timeout cho trường hợp mạng không phản hồi.
Suggestion: Chọn một nơi đặt cờ: để `MyDataService` sao chép `ExportSummary(localOnly = true)` sau `exportTo` (thêm message), hoặc truyền `localOnly` vào `exportTo(uri, ownerId, localOnly)`. Ghi thời hạn cho `syncNow` (ví dụ giới hạn vài giây, hết hạn thì coi như lỗi sync) hoặc nêu rõ người dùng có thể hủy.
```

### F07 — Đăng xuất kèm xóa dữ liệu: xóa phiên trước rồi mới xóa dữ liệu, không có dấu bền và không có nhánh lỗi

Dữ liệu: SCN-027, SEQ-27, STP-0497, STP-0499, STP-0500, STP-0507, STP-0509, STP-0510, STP-0511, STP-0512, STP-0513, TRX-11, LFC-11

```text
Severity: Medium
Type: Request
Description: [SD-F6] `LD_AccountAuth_UC_006_SQ_002` xóa phiên và publish `Guest` (2.1.3.1.3) trước `deleteOwnerData` (2.1.3.1.4) mà không có dấu bền; nếu process chết giữa hai bước, dữ liệu tài khoản ở lại máy.
  Chi tiết: `ownerId` chỉ được đọc vào RAM (2.1.3.1.2, L2887); `AuthRepository.signOut()` (L2888) xóa phiên (`clearSession`, L2892) và publish `AuthState.Guest` (L2893); sau đó `LocalDataManager.deleteOwnerData(ownerId)` (L2894) và `EntitlementRepository.clearCache` (L2897). Kết quả `Result<Int>` của `deleteOwnerData` không có nhánh lỗi, và không có bước xóa lại ở lần khởi động sau (INIT không biết "việc xóa còn dở"). `RetentionWorker` chỉ dọn theo mốc thời gian và theo chủ hiện hành, không dọn dữ liệu của chủ đã đăng xuất. Q-spec-F01-24 (Open) chỉ hỏi dữ liệu còn lại trên máy chủ, không về xóa cục bộ.
  Vị trí: L2880-L2900 (`LD_AccountAuth_UC_006_SQ_002`, SEQ-27, SCN-027 ma trận L2834).
  Bằng chứng: SRS `LD_AccountAuth_UC_006_SC_ALTERNATE_001` (đăng xuất và xóa dữ liệu của tài khoản trên máy); static F13 và F02 đã nêu cùng dạng lỗ hổng cho `delete-account`.
  Hậu quả runtime: người dùng chọn "Xóa dữ liệu trên máy", app chết hoặc `deleteOwnerData` lỗi giữa chừng: thiết bị đã ở chế độ khách (không thấy dữ liệu), nhưng sessions, products, scripts, transcripts của tài khoản vẫn nằm trên máy dưới `owner_id` của tài khoản; không đường nào xóa sau đó, trừ đăng nhập lại cùng tài khoản.
Suggestion: Đổi thứ tự: ghi dấu bền "pending wipe(ownerId)" trước `signOut`, xóa dữ liệu rồi mới xóa dấu; INIT kiểm dấu này khi khởi động; thêm nhánh lỗi cho `deleteOwnerData`. Nếu muốn giữ thứ tự hiện tại thì ghi lý do và cách xử lý dữ liệu mồ côi trong 3.2.
```

## G. Sequence (T-SEQ)

### F08 — `ref [LD_AccountPrivacy_INIT_SQ_001]` không giới hạn step ở 85 sequence (mẫu chung nhiều SAD); 5 sequence không có `ref`

Dữ liệu: SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32, SEQ-33, SEQ-34, SEQ-35, SEQ-37, SEQ-38, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-50, SEQ-51, SEQ-53, SEQ-54, SEQ-57, SEQ-58, SEQ-59, SEQ-60, SEQ-61, SEQ-62, SEQ-63, SEQ-64, SEQ-65, SEQ-66, SEQ-67, SEQ-68, SEQ-69, SEQ-70, SEQ-71, SEQ-72, SEQ-73, SEQ-74, SEQ-75, SEQ-76, SEQ-77, SEQ-78, SEQ-79, SEQ-80, SEQ-81, SEQ-82, SEQ-83, SEQ-84, SEQ-85, SEQ-86, SEQ-87, SEQ-88, SEQ-89, SEQ-90, SEQ-36, SEQ-52, SEQ-55, SEQ-56, STM-02, TRX-06, LFC-02, LFC-08

```text
Severity: Medium
Type: Request
Description: [SD-G3] 85 sequence có dòng 1 `ref [LD_AccountPrivacy_INIT_SQ_001]` không ghi `Step n`; INIT có 4 bước (collector, telemetry, WorkManager, merge dialog). 5 sequence không có `ref`.
  Chi tiết: mẫu "| 1 | — | … | ref [LD_AccountPrivacy_INIT_SQ_001] | S02 is open and the collectors of the initialization sequence are registered |" (ví dụ L1602, L1659, L1726, L2359, L4229). Mỗi Note thực tế chỉ cần một phần của INIT (ví dụ `LD_Onboarding_UC_001_SQ_002` cần bước 1, `LD_Onboarding_UC_001_SQ_003` cần các collector của `OnboardingViewModel`), nhưng `ref` không nói bước nào. Phần `Output:` của INIT (L1515) liệt kê `MergeDialogViewModel`, `StartupService`, `ConsentStore`..., trong khi nhiều Note giả định thêm "S02 is open", "S12 is open", "a session is LIVE" là điều kiện của scenario, không phải đầu ra INIT. Năm sequence không có `ref` tới INIT: `LD_AccountPrivacy_INIT_SQ_001` (chính nó), `LD_AccountAuth_UC_008_SQ_002` (SEQ-36), `LD_Onboarding_UC_001_SQ_001` (SEQ-52), `LD_Onboarding_UC_001_SQ_004` (SEQ-55), `LD_Onboarding_UC_001_SQ_005` (SEQ-56); riêng `LD_UserDataSync_UC_001_SQ_004` (SEQ-61) có thêm `ref` tới `LD_UserDataSync_UC_001_SQ_002` cũng không giới hạn step (L4560).
  Vị trí: dòng "| 1 | — | — | — | — | — | ref [LD_AccountPrivacy_INIT_SQ_001] |" của 85 sequence; DD-04 cột `ref`.
  Bằng chứng: SD-G3 (ID `ref` tồn tại và tạo đúng điều kiện đầu cho step sau); INIT `LD_AccountPrivacy_INIT_SQ_001` L1481-L1552; mẫu chung trong báo cáo dynamic các SAD khác (đề nghị xử lý hàng loạt).
  Hậu quả runtime: người viết test hoặc sinh code không biết bước INIT nào cần chạy trước mỗi scenario; khi INIT đổi (thêm bước đăng ký collector) mọi sequence bị ảnh hưởng không rõ ràng.
Suggestion: Ghi `Step n` hoặc `Steps 1 to n` vào Note của hàng `ref` (sửa cơ học, mẫu chung nhiều SAD, đề nghị điều phối xử lý hàng loạt cho tất cả SAD); thêm `ref` vào SEQ-36, SEQ-52, SEQ-55, SEQ-56 hoặc ghi lý do không cần.
```

Các nhóm G còn lại: không có finding riêng. Đã kiểm DD-04: 90 sequence đều khớp ma trận tương ứng (participant, thứ tự); 132 dòng ARW gồm 3 dòng `Application.onCreate` ở SEQ-01 (điểm vào của framework Android, ngoài 2.4), 1 dòng hàm Compose `OnboardingScreen.Content(replay)` (SEQ-52), 124 dòng thành 62 cặp "Output State của X ↔ `Output: X`" cho cùng component (công cụ không ghép được ghi chú có nhiều `Output:` trong một message, đã đối chiếu SAD ở SEQ-02 L1597-L1616: cả hai đầu đều có), 3 dòng `Output: MyDataViewModel` của SEQ-77, SEQ-86, SEQ-88 đã có trong T-SEQ (L5353 và tương tự) và 1 dòng ARW-128 (SEQ-89: `AuthRepository` giữ "Guest mode", T-SEQ không ghi `Output:` cho thành phần không đổi, không có hậu quả). Quan hệ cho phép (SD-G4): các cặp có message đều có quan hệ ở 2.3 (DT-12), trừ các hàng đã nằm ở static F11, F12 và F14.

## H. Tương tác giữa các scenario

### F03 — `markSynced(table, ids)` xóa cờ theo id không so `updated_at`, và lượt đồng bộ đang chạy không bị hủy khi đăng xuất hoặc xóa dữ liệu

Dữ liệu: SCN-027, SCN-059, SCN-060, SCN-062, SCN-063, SEQ-27, SEQ-59, SEQ-60, SEQ-62, SEQ-63, STP-0512, STP-0513, STP-0708, STP-0709, STP-1017, STP-1018, STP-1021, STP-1022, STP-1036, STP-1037, STP-1040, STP-1041, STP-1069, STP-1070, STP-1073, STP-1074, STP-1088, STP-1089, CNC-01, CNC-02, LFC-04

```text
Severity: Serious
Type: Confirm
Description: [SD-H3] Lượt đồng bộ đọc `dirtyRows`, đẩy rồi `markSynced` theo id; sửa cục bộ xen vào bị mất cờ. Lượt đang chạy khi đăng xuất không bị hủy nên `applyRemote` có thể ghi lại dòng đã xóa.
  Chi tiết: (a) 2.4 #110 (L1298) "Clear the dirty flag of uploaded rows" theo `ids`, không có điều kiện `updated_at`; A-F01-152 "`markSynced` cả lô khi lời gọi đẩy lên thành công". Giữa `dirtyRows` (STP-1013) và `markSynced` (STP-1017) có lời gọi mạng; một ghi cục bộ của người dùng vào cùng dòng trong lúc đó (trigger LOCAL_WRITE) đổi `updated_at` và đặt `dirty = true`, rồi bị `markSynced` xóa cờ, lần sửa mới không được tải lên. Cơ chế chính là `Channel(CONFLATED)` chỉ đảm bảo có lượt tiếp theo, không đảm bảo dòng còn `dirty`. (b) 3.3 L6291: `ownerId` đổi chỉ là một trigger; `LD_AccountAuth_UC_006_SQ_002` (L2871-L2900) và `LD_AccountAuth_UC_003_SQ_001` (L2143-L2171) không có bước hủy `SyncEngine`, nên lượt đang ở `pullRows` → `applyRemote` (L4470 và tương tự, STP-1021) vẫn ghi cho chủ cũ sau `deleteOwnedBy` (STP-0512, STP-0513).
  Vị trí: L1298, L1299, L4470, L4516, L2880-L2900, L6291; QA Log A-F01-152.
  Bằng chứng: CNC-01, CNC-02 (DD-07); SRS bảng trạng thái đồng bộ dòng 1 "ghi cục bộ trước, đánh dấu chờ đồng bộ" (L266); SRS Business Rule L942 ("không bao giờ ghi đè dữ liệu sẵn có").
  Hậu quả runtime: (a) hiếm nhưng mất dữ liệu im lặng: chỉnh sửa đúng lúc đồng bộ không được đẩy cho tới lần sửa sau; (b) dòng của tài khoản đã xóa quay lại bảng sau khi xóa, dữ liệu riêng tư còn trên máy chủ thiết bị khách. Chưa kiểm được thứ tự thật của Room với `Mutex`.
Suggestion: Xin tác giả xác nhận: (a) `markSynced` có kèm điều kiện `updated_at = giá trị đã đẩy` (hoặc đọc lại `updated_at` của dòng) không; (b) lượt đồng bộ có kiểm lại `ownerId` trước `applyRemote` và bị hủy khi `signOut` / `deleteOwnerData` bắt đầu không. Nếu có thì thêm vào T-SEQ và 3.3; nếu không thì sửa 2.4 #110, #111 và `SignOutService` (hủy lượt, chờ lượt dừng rồi mới xóa).
```

### F09 — `countDirty` tính cả dòng `personal_keywords` không bao giờ được `markSynced`, nên cảnh báo đăng xuất và trạng thái đồng bộ chờ không bao giờ hết

Dữ liệu: SCN-027, SCN-029, SCN-030, SEQ-27, SEQ-29, SEQ-63, STP-0488, STP-0489, STP-0490, STP-0491, STP-0535, STP-0536, STM-19, TRX-11

```text
Severity: Medium
Type: Defect
Description: [SD-H1] `countDirty` đếm mọi bảng đồng bộ gồm `personal_keywords`; `dirtyRows` không bao giờ trả bảng này nên `markSynced` không bao giờ xóa cờ. Cờ `dirty` đó giữ SYNC_PENDING và cảnh báo đăng xuất mãi.
  Chi tiết: 2.4.1 L1397: `personal_keywords` nằm trong danh sách bảng đồng bộ; "`dirtyRows` never returns the rows of `personal_keywords` (A-F01-153)". L1400: `countDirty` đếm bảng đồng bộ, nên tính cả bảng này. A-F01-153: hàng vừa chuyển chủ bởi `reassignOwnerless` có `dirty = true` nhưng không được chọn. `LD_UserDataSync_UC_001_SQ_006` (SCN-063, L4640): "return 0 rows of personal_keywords although 1 row is dirty" và sau đó không có `markSynced` cho dòng này. Ở đường đăng xuất, `pendingChangeCount` → `countDirty` (STP-0488 … STP-0491, L2880-L2883) quyết định hiện cảnh báo (SCN-029, SEQ-29).
  Vị trí: L1397, L1400, L4640-L4660, L2880-L2883; STM-19 (DD-05).
  Bằng chứng: SRS `LD_UserDataSync_UC_001_SC_ALTERNATE_005` (từ khóa riêng không rời máy, kể cả sau khi đăng nhập); SRS bảng trạng thái đồng bộ dòng 1 và 2 (dòng chờ đồng bộ).
  Hậu quả runtime: người dùng có ít nhất một từ khóa riêng (chuyển chủ khi gộp, hoặc được tạo khi đã đăng nhập nếu repository ghi `dirty = true`) luôn thấy "có thay đổi chưa tải lên" khi đăng xuất và `SyncState` ánh xạ SYNC_PENDING mãi theo A-F01-151; cảnh báo mất ý nghĩa. Kiểm tra thêm với static F04 (cột chuẩn của `personal_keywords` khác).
Suggestion: Loại `personal_keywords` khỏi `countDirty` (hoặc đặt `dirty = false` cho các dòng này khi chuyển chủ và khi ghi); ghi rõ trong 2.4 #107 và A-F01-153 để số đếm và danh sách `dirtyRows` dùng chung một bộ bảng.
```

### F10 — Dọn tay (`deleteReportsEndedBefore`, 90 ngày) và dọn tự động (`purgeViolationSnapshots`, 12 tháng) không thống nhất về `session_reports`

Dữ liệu: SCN-088, SCN-089, SEQ-88, SEQ-89, STP-1730, STP-1731, STP-1766, STP-1767

```text
Severity: Medium
Type: Confirm
Description: [SD-H5] 2.4 #116 ghi "delete the report data" nhưng T-SEQ chỉ xóa `violation_events`; `session_reports` chỉ bị dọn ở lượt 12 tháng của `RetentionWorker`, nên "Đã xóa N báo cáo" có thể không đúng với dữ liệu còn lại.
  Chi tiết: 2.4 #116 (L1304) `UserTableDao.deleteReportsEndedBefore` mô tả "the report data of sessions that ended before the cutoff"; T-SEQ `LD_LocalData_UC_004_SQ_002` (L6148) và `LD_LocalData_UC_004_SQ_003` (L6214) ghi "delete the violation events of the sessions that ended before the cutoff" và kết quả `deletedReports`. Phía retention, `ReportRepository.purgeViolationSnapshots(cutoffMs)` (2.4 #154, L1342; L4773, L4798) chỉ gọi ở `LD_UserDataSync_UC_002_SQ_001`. Dọn tay không gọi `ReportRepository` và dòng `session_reports` (bảng cục bộ, L1398) giữ số liệu vi phạm tới 12 tháng.
  Vị trí: L1304, L1342, L1398, L4773, L4798, L6148, L6214.
  Bằng chứng: SRS `LD_LocalData_UC_004_SC_ALTERNATE_001` (Then: "delete the violation events of every session that ended more than 90 days ago", Acceptance 2: "0 violation events of sessions that ended more than 90 days ago"); thông báo "số báo cáo đã xóa" của cùng scenario.
  Hậu quả runtime: nếu người dùng hiểu "báo cáo" gồm bản chụp trong `session_reports`, số liệu vi phạm của phiên 90-365 ngày vẫn hiện ở màn báo cáo (F11) sau khi đã "dọn báo cáo"; nếu chủ ý giữ bản chụp, thông báo và 2.4 #116 dùng chữ "report data" gây hiểu nhầm. Chưa rõ phía F11 hiển thị gì khi `violation_events` đã xóa.
Suggestion: Hỏi tác giả: dọn tay chỉ xóa sự kiện vi phạm (ghi rõ trong 2.4 #116 "violation events" và đổi tên `deletedReports` / thông báo), hay cũng phải gọi `ReportRepository.purgeViolationSnapshots` cho ngưỡng người dùng chọn; ghi A-F01 cho lựa chọn.
```

## Không kiểm tra được

- Cài đặt thật (Room, `Mutex`, `Channel`, Credential Manager, WorkManager) và thứ tự giữa Room Flow với `Mutex`: chỉ đọc từ T-SEQ, ma trận, 3.2-3.4 (F03 và F05 cần xác nhận từ tác giả).
- Hành vi của máy chủ (`delete-account`, `pushRows` từ chối / 401, `insertTelemetry`) và các sequence của SAD khác (F03 ScriptAI, F13, F11, F10): chỉ đối chiếu bằng Grep ở nơi báo cáo dẫn; dòng của SAD khác trích lại lúc viết.
- Một số ô của pack bị cắt "…": các nghi ngờ được ghi trong `_parts/anomalies.md` và đã đối chiếu SAD khi liên quan finding; phần còn lại là nhắc lặp mẫu hoặc đúng theo thiết kế, không đưa vào báo cáo.
- Q-spec-F01-24, Q-spec-F01-27, Q-beh-F01-25 còn Open: không báo như lỗi; Q-spec-F01-27 (`violation_events` tải lên so với A-SP-40) không báo theo hướng dẫn điều phối.
