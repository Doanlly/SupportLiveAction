# Dynamic Design Review — LD_SWE2_SAD_BillingEntitlement.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_BillingEntitlement.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_BillingEntitlement_SRS.md (version 0.2; SAD §1.4 ghi 0.1, chỉ là sai metadata) |
| QA Log | ../../docs/SWE.2/QA/BillingEntitlement_QA_Log.md (37 assumptions A-F13-101..137, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_BillingEntitlement/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_BillingEntitlement_static_review_20261217.md (bảng DT-01, 03, 07, 08, 10, 12, 13 trong ../../docs/REVIEW/LD_SWE2_SAD_BillingEntitlement/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 1 | 1 | 2 |
| Medium | 0 | 0 | 0 | 3 | 3 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 0 | 0 | 1 | 4 | 5 |

27 scenario (26 của SRS và INIT) đều có ma trận và T-SEQ đầy đủ, không có placeholder; 390 step đều có owner, interface và quan hệ, 27 sequence khớp ma trận. Năm điểm cần quyết định nằm ở bốn chỗ: các bên ghi `current` và cache chạy xen kẽ mà Mutex chỉ bao resolve và refresh nên kết quả cũ có thể ghi đè kết quả mới (F01); màn S13 không có đường vào ở bất kỳ SAD hay SRS nào nên luồng mua không tới được (F02); đường lỗi khi đọc `subscriptions` lúc online (F03) và vòng đời `PurchaseProgress` cùng nút mua (F04) chưa có sequence; hạ cấp chờ khi phiên rời LIVE lúc thiết bị đã online chưa vẽ thứ tự với lần làm mới bù (F05).

Bốn việc static chuyển sang dynamic đã kiểm bằng step và sequence:

- Race xuyên luồng: F01 (bốn đường chồng nhau, DD-07 CNC-01 .. CNC-04) và F05; CNC-05 .. CNC-09 đạt (Mutex, StateFlow, kênh đệm, tệp mã hóa tự tuần tự ghi).
- `current` = Free trước lần giải quyết đầu với phiên khôi phục: không finding. A-F13-117 đã chốt giá trị đầu Free; sau khi process chết trong LIVE, phiên ở RECOVERABLE (`isLive` = false) và chỉ tiếp tục khi người dùng chạm, F10 đọc `liveLimitMinutes` lúc `resume` (T-SEQ khôi phục phiên của SAD F10, SAD LiveSessionLifecycle từ L3244, step #11) rồi kiểm lại gói khi job giới hạn nổ (SAD LiveSessionLifecycle L3501), nên Free tạm thời không kết thúc phiên Pro (DD-05 STM-01, DD-06 TRX-03).
- Đường lỗi EntitlementCache: không thêm finding ngoài static F01 (DD-05 STM-06). Quan sát bổ sung cho static F01: `EntitlementCache.write` ở `LD_PlayBilling_UC_002_SQ_001` #1.2.7.2 nằm trước acknowledge (A-F13-119); nếu lỗi ghi lặp lại ở mọi lần khởi động thì giao dịch không bao giờ được acknowledge và Google Play tự hoàn tiền sau khoảng 3 ngày (Q-beh-F13-18).
- Quy tắc Pro cho bản ghi `active` có hay không xét `expires_at`: không finding mới, gộp vào static F06; danh sách các nơi lệch giữa sequence ở phần H.

## Đã báo ở static review

- F01 (static) — Kho mã hóa của cache entitlement không có đường xử lý khi tạo hoặc giải mã thất bại — ảnh hưởng 36 step / 11 sequence (STP-0103 … STP-0104, STP-0163, STP-0165, STP-0183, STP-0185, STP-0202 … STP-0203, STP-0206, STP-0216 … STP-0217, STP-0224 … STP-0225, STP-0228, STP-0238 … STP-0239, STP-0246 … STP-0247, STP-0250, STP-0261 … STP-0262, STP-0274 … STP-0275, STP-0278, STP-0288 … STP-0289, STP-0298 … STP-0299, STP-0302, STP-0309 … STP-0310, STP-0313, STP-0317 … STP-0318, STP-0332 … STP-0333; SEQ-09, SEQ-13, SEQ-14, SEQ-16, SEQ-17, SEQ-18, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24)
- F02 (static) — Vòng phụ thuộc EntitlementRepository ↔ LiveEngine — ảnh hưởng 2 step / 1 sequence (STP-0001 … STP-0002; SEQ-01)
- F03 (static) — Domain gọi trực tiếp lớp Data cụ thể, không qua port của Domain — ảnh hưởng 34 step / 12 scenario (các step có `REL-11` hoặc `REL-13` ghi "KHÔNG ĐẠT" ở cột quan hệ của DD-02; F03 liệt kê `REL-` nên tool không đếm theo `MAP-`)
- F04 (static) — Lượng dùng AI kiểu `Int` trong khi `ai_scripts_used` là số thập phân — ảnh hưởng 10 step / 3 sequence (STP-0348, STP-0350 … STP-0351, STP-0355, STP-0367, STP-0369 … STP-0370, STP-0374, STP-0386 … STP-0387; SEQ-25, SEQ-26, SEQ-27)
- F05 (static) — Thử lại xác minh giao dịch của PurchaseCoordinator không có cổng LIVE — ảnh hưởng 3 step / 2 sequence (STP-0005, STP-0128, STP-0138; SEQ-01, SEQ-11)
- F06 (static) — Quy tắc "Pro" từ bản ghi máy chủ khác nhau giữa 2.4.1 và các sequence — ảnh hưởng 10 step / 5 sequence (STP-0161, STP-0163, STP-0181, STP-0183, STP-0207, STP-0209, STP-0229, STP-0231, STP-0279, STP-0281; SEQ-13, SEQ-14, SEQ-16, SEQ-17, SEQ-21)
- F07 (static) — Bốn dòng 2.3 ghi ngược chiều Source / Target — không ảnh hưởng step nào (chỉ là chiều ghi ở 2.3; F07 liệt kê `REL-` và `PAIR-`)
- F08 (static) — SyncEngine gọi EntitlementRepository.refresh mâu thuẫn với phân module — ảnh hưởng 4 step / 2 sequence (STP-0348, STP-0350, STP-0367, STP-0369; SEQ-25, SEQ-26)
- F09 (static) — Hợp đồng đọc `subscriptions` / `usage_quotas` trả một dòng nhưng không có quy tắc chọn dòng — ảnh hưởng 21 step / 7 sequence (STP-0163 … STP-0164, STP-0171, STP-0183 … STP-0184, STP-0191, STP-0209 … STP-0210, STP-0215, STP-0231 … STP-0232, STP-0237, STP-0281 … STP-0282, STP-0287, STP-0350 … STP-0351, STP-0355, STP-0369 … STP-0370, STP-0374; SEQ-13, SEQ-14, SEQ-16, SEQ-17, SEQ-21, SEQ-25, SEQ-26)
- F10 (static) — Mô hình sản phẩm Google Play: SAD giả định một product cho mỗi gói — ảnh hưởng 34 step / 10 sequence (STP-0055 … STP-0056, STP-0058, STP-0093 … STP-0094, STP-0097 … STP-0099, STP-0114 … STP-0115, STP-0118 … STP-0119, STP-0128 … STP-0129, STP-0134, STP-0146 … STP-0149, STP-0156 … STP-0159, STP-0176 … STP-0179, STP-0344 … STP-0345, STP-0347, STP-0363 … STP-0364, STP-0382 … STP-0383; SEQ-05, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-25, SEQ-26, SEQ-27)

Số hiệu F01 .. F05 dưới đây là finding của báo cáo dynamic này, không trùng với F01 .. F10 của báo cáo static; trong DD-02, dòng nào có finding dynamic ghi "Fnn (…)" còn dòng đã báo static ghi "Đã báo static Fnn".

## E. Scenario coverage

Không có finding riêng. SD-E1 và SD-E2 đã xét đủ 27 dòng của DD-01 (SCN-001 .. SCN-027): mỗi scenario SRS có đúng một ma trận đã điền và một T-SEQ cùng ID, đúng UC và loại; Given khớp Input State (điều kiện chung LIVE hoặc offline của SRS không bị báo thiếu theo DD5), When khớp bước 1 (component và interface), Then khớp Output State cuối. SD-E3: mọi collector và listener của F13 có bước đăng ký ở `LD_BillingEntitlement_INIT_SQ_001` (#1 .. #3) và bước hủy ở bước 5 của INIT (#5, `PlanViewModel`); thứ tự đăng ký theo A-F13-117 không gây thiếu giá trị đầu vì `current` có giá trị đầu Free (STM-01). Các điểm liên quan INIT được ghi ở F01 (`isOnline` và `purchaseUpdates`) và F02 (bước vào S13).

## F. Step realization

Phần còn lại của 390 step (DD-02) đúng owner, interface, chiều và quan hệ ST-B4; dòng nào dính finding static thì ghi "Đã báo static Fnn" (không báo lại, theo DD2). Hai finding dưới đây là đường bất thường chưa có step.

### F03 — Đọc `subscriptions` thất bại khi đang online (401, 5xx, hết thời gian) không có step nào, kết quả cuối không xác định

Dữ liệu: SCN-013, SCN-014, SCN-016, SCN-017, SCN-021, SCN-025, SCN-026, STP-0163, STP-0164, STP-0183, STP-0184, STP-0209, STP-0210, STP-0231, STP-0232, STP-0281, STP-0282, STP-0350, STP-0351, STP-0369, STP-0370, SEQ-13, SEQ-14, SEQ-16, SEQ-17, SEQ-21, SEQ-25, SEQ-26, TRX-15

```text
Severity: Medium
Type: Request
Description: [SD-F6] `BillingApiClient.readSubscription()` trả `Result` nhưng mọi sequence chỉ vẽ nhánh thành công; không có step cho lỗi mạng hoặc JWT hết hạn khi đang online, nên gói và cache sau lỗi không xác định.
  Chi tiết: 2.4 #38 khai `readSubscription(): Result<SubscriptionRecord?>` (null khi không có dòng). Các sequence gọi hàm này chỉ ghi kết quả bản ghi hoặc null: `LD_Quota_UC_001_SQ_001` #1.7, `LD_Quota_UC_001_SQ_002` #1.7, `LD_Quota_UC_001_SQ_006` #1.6, `LD_PlayBilling_UC_003_SQ_002` #2.3, `LD_PlayBilling_UC_003_SQ_003` #2.3, và hai sequence mở S13 (`LD_Quota_UC_002_SQ_001`, `LD_Quota_UC_002_SQ_002`, #1.1.4 qua `refresh`). Step kế tiếp luôn là `QuotaService.resolveFromServer(record?, nowMs)`, hàm này chỉ nhận bản ghi hoặc null (null hoặc hết hạn: Free, SERVER_NONE, rồi `EntitlementCache.clear`, `LD_Quota_UC_001_SQ_002` #1.9, #1.10). A-F13-131 chỉ liệt kê ba lý do `refresh` trả `Result.failure` (LIVE, offline, khách); lỗi HTTP khi đang online không được nêu và SAD không có kiểu `RefreshDeferred` ở 2.4.1. SRS không có scenario cho lỗi này.
  Vị trí: 2.4 #38 (L524); `LD_Quota_UC_001_SQ_001` #1.7 (L1345); `LD_Quota_UC_001_SQ_002` #1.7 (L1394); `LD_Quota_UC_001_SQ_006` #1.6 (L1543); `LD_PlayBilling_UC_003_SQ_002` #2.3 (L1202); `LD_PlayBilling_UC_003_SQ_003` #2.3 (L1250); `LD_Quota_UC_002_SQ_001` #1.1.4 (L1731).
  Bằng chứng: QA Log A-F13-131 (L79); A-F13-105 (hợp đồng `BillingApiClient`); SRS `LD_Quota_UC_001_SC_ALTERNATE_001` (Pro hết đăng ký thì Free, chỉ khi máy chủ trả lời không có đăng ký); quy tắc SD-F6 (lỗi trả qua `Result`, có nhánh và kết thúc ở state xác định).
  Hậu quả runtime: người dùng Pro mở app khi JWT đã hết hạn hoặc máy chủ trả 5xx: nếu người hiện thực ánh xạ lỗi thành "không có dòng" thì người đã trả tiền bị hạ xuống Free và cache Pro bị xóa chỉ vì một lỗi tạm thời; nếu ánh xạ thành giữ nguyên thì không có quy tắc nào cho lần thử lại. S13 cũng không biết hiển thị gì cho dòng dùng AI khi `readUsage` lỗi (`LD_Quota_UC_002_SQ_001` #1.1.5.3).
Suggestion: Thêm một nhánh `alt [Result.failure]` vào các sequence trên (hoặc một sequence riêng ref từ đó) và ghi ở A-F13-131: lỗi đọc khi online giữ nguyên `current` và cache, không phát thông báo, không gọi `resolveFromServer` với null; nêu lần thử lại (lần làm mới kế tiếp: mở app, mở S13, mạng đổi); ghi rõ S13 hiển thị gì khi `readUsage` lỗi.
```

### F04 — Vòng đời `PurchaseProgress` và nút mua không đủ nhánh: LAUNCHED không thoát khi mở luồng Play thất bại, nút mua vẫn bật khi đang xác minh, FAILED và REJECTED không về IDLE

Dữ liệu: SCN-002, SCN-003, SCN-006, SCN-010, SCN-011, SCN-025, STP-0029, STP-0030, STP-0034, STP-0040, STP-0041, STP-0045, STP-0069, STP-0124, STP-0136, STP-0137, STP-0357, SEQ-02, SEQ-03, SEQ-06, SEQ-10, SEQ-11, SEQ-25, STM-08, STM-09, STM-11, STM-18, TRX-12, CNC-08

```text
Severity: Medium
Type: Request
Description: [SD-F6] Sequence mua chỉ vẽ `launchBillingFlow` thành công rồi công bố LAUNCHED vô điều kiện; các trạng thái VERIFYING, PENDING, FAILED, REJECTED không có bước về IDLE và nút mua không xét `progress`.
  Chi tiết: (a) `LD_PlayBilling_UC_001_SQ_001` #1.1.1.3.1 và `LD_PlayBilling_UC_001_SQ_002` #1.1.1.3.1 chỉ ghi "result OK = flow shown", rồi #1.1.1.4 công bố LAUNCHED. Kiểu `PurchaseLaunch` và `PurchaseStart` có UNAVAILABLE (2.4.1) nhưng không step nào sinh hoặc dùng giá trị đó; khi `launchBillingFlow` trả mã khác OK thì theo API Android không có `onPurchasesUpdated`, nên `progress` kẹt ở LAUNCHED và "one in-flight purchase flow" của adapter (3.3) không có bước xóa cờ. (b) A-F13-133 chỉ cho nút mua tắt khi gói là Pro hoặc thiếu `ProductDetails`; `LD_Quota_UC_002_SQ_001` #1.1.6 đặt `buyEnabled = true` không xét `progress`, `PurchaseStart` không có giá trị "đang bận". Ở VERIFYING (`LD_PlayBilling_UC_002_SQ_001`) và PENDING (`LD_PlayBilling_UC_002_SQ_003`), người dùng chạm lần hai thì `beginPurchase` ghi đè progress bằng LAUNCHED và mở luồng Play lần nữa. (c) REJECTED (`LD_PlayBilling_UC_002_SQ_002` #1.2.3.1) và FAILED (`LD_PlayBilling_UC_001_SQ_005` #1.1.2.1) là trạng thái cuối không có bước về IDLE; `progress` là StateFlow nên PlanViewModel mới (mở S13 lại) thu ngay giá trị cũ và hiện lại thông báo `plan_verify_rejected` hoặc `plan_purchase_failed`.
  Vị trí: `LD_PlayBilling_UC_001_SQ_001` #1.1.1.3.1, #1.1.1.4 (L724, L726); `LD_PlayBilling_UC_001_SQ_002` (L762); 2.4.1 `PurchaseLaunch` / `PurchaseStart` (L566-L567); 2.3 R-08 (L148); 3.3 (L1862); QA A-F13-133 (L81); `LD_Quota_UC_002_SQ_001` #1.1.6 (L1741); `LD_PlayBilling_UC_002_SQ_002` #1.2.3.1 (L1060); `LD_PlayBilling_UC_001_SQ_005` #1.1.2.1 (L874).
  Bằng chứng: SRS `LD_PlayBilling_UC_001_SC_EXCEPTION_002` (lỗi từ Google Play: đóng luồng, về S13, báo mua lỗi, không gửi xác minh); SAD `LD_PlayBilling_UC_001_SQ_005` (FAILED giữ cả hai nút bật); QA Log A-F13-121 (ánh xạ messageKey chỉ cho REJECTED, PENDING, FAILED), A-F13-119; Play Billing Library: `BillingClient.launchBillingFlow` trả `BillingResult`, chỉ mã OK mới mở luồng và gọi `PurchasesUpdatedListener` (kiến thức API, chưa đối chiếu phiên bản thư viện của dự án).
  Hậu quả runtime: nếu Play Services ngắt kết nối hoặc sản phẩm đã sở hữu ở thiết bị khác (`ITEM_ALREADY_OWNED`), người dùng chạm mua mà không thấy gì; nếu cờ "in-flight" của adapter không được xóa thì các lần chạm sau cũng không mở được luồng cho tới khi process khởi động lại. Chạm hai lần lúc đang xác minh có thể mở hai luồng mua; thông báo lỗi cũ hiện lại mỗi lần vào S13.
Suggestion: Thêm vào sequence mua một nhánh `alt [BillingResult khác OK]`: adapter trả `PurchaseLaunch.UNAVAILABLE`, coordinator công bố FAILED (hoặc IDLE kèm message) và xóa cờ in-flight; thêm bước xóa cờ in-flight cho cả Canceled, Failed, Purchased. Chốt A-F13-133: `buyEnabled = false` khi `progress` là LAUNCHED, VERIFYING hoặc PENDING (hoặc thêm `PurchaseStart.BUSY`). Nêu khi nào `progress` về IDLE sau REJECTED và FAILED (khi PlanViewModel đã hiện thông báo một lần, hoặc khi rời S13).
```

## G. Sequence (T-SEQ)

Không có finding riêng. SD-G1 .. SD-G4 đã xét 27 SEQ và 120 ARW của DD-04: participant của 27 sequence khớp cột component của ma trận và 2.2; fragment `alt` khớp điều kiện của ma trận; 4 `ref` đều trỏ tới sequence có thật và tạo đúng điều kiện (`LD_PlayBilling_UC_002_SQ_003` #2.3 tới `LD_PlayBilling_UC_002_SQ_001`; `LD_Quota_UC_001_SQ_009` #1.4.3 tới `LD_Quota_UC_001_SQ_008`; `LD_Quota_UC_002_SQ_001` #1.1.4.1 tới `LD_Quota_UC_001_SQ_002`; `LD_Quota_UC_002_SQ_002` tới `LD_Quota_UC_001_SQ_001`). Trong 120 dòng ARW: 108 dòng là ma trận có Output State nhưng T-SEQ không lặp lại dòng `Output:` (quy ước ghi, không phải lỗi thiết kế); 8 dòng là `Input States:` của T-SEQ có thêm EntitlementRepository hoặc NetworkMonitor mà ma trận không có (tiền điều kiện phụ, DD5); 4 dòng là return row `Result.success` / `Result.failure` (kiểu trả về Kotlin, không phải message). Nhánh lỗi thiếu trong sequence đã ghi ở F03 và F04.

## H. Tương tác giữa các scenario

Đã xét trên DD-05 .. DD-09 và DD-02:

- SD-H1 (DD-05, STM-01 .. STM-18): mọi giá trị state được giả định đều có scenario đặt; `AuthState.Authenticating` không scenario nào tạo ra hay xử lý (STM-14, thuộc F01 AccountPrivacy, không ảnh hưởng F13). Hai chỗ lệch ghi ở F04 (STM-08, STM-11, STM-18) và F05 (STM-05).
- SD-H2 (DD-06, TRX-01 .. TRX-17): trigger mở app, mạng trở lại, `isLive` đổi, hẹn giờ 7 ngày, đăng nhập và đăng xuất, kết quả mua, RTDN nhất quán giữa các scenario, trừ TRX-07 (F05), TRX-12 (F04), TRX-15 (F03), TRX-17 (F02). TRX-03 (mở app sau khi process chết trong LIVE khi cache đã quá 7 ngày) là tổ hợp rất hiếm, SRS không phân biệt process chết với rời LIVE: ghi nhận, không finding.
- SD-H3 (DD-07, CNC-01 .. CNC-09): F01 cho CNC-01 .. CNC-04.
- SD-H4 (DD-08, LFC-01 .. LFC-10): collector, listener, kết nối Play, kênh đệm thông báo và hẹn giờ 7 ngày đều có bước tạo và hủy (INIT #5, sign-out, giải quyết lại); F13 không dùng FGS, `AudioRecord`, audio focus, wake lock. Hẹn giờ là một `delay` trên đồng hồ đơn điệu; nếu thiết bị ngủ sâu thì việc phát hiện cache quá hạn lùi tới lần giải quyết kế, ghi nhận (LFC-04).
- SD-H5 (cột "Nhất quán với scenario khác" của DD-02): cùng cách đọc máy chủ rồi ghi cache ở SCN-013, SCN-014, SCN-016, SCN-017, SCN-021 (chỉ khác cách ghi quy tắc Pro, theo static F06); cách gọi `refresh` giống nhau ở S13 và ở lúc mở app.
- SD-H6 (DD-09, SGR-01 .. SGR-09): F02.
- SD-H7: F13 không đổi state chung của F10; chỉ phát cờ gói qua `EntitlementRepository.current` và hàm `liveLimitMinutes()`. Việc F10 kiểm lại gói khi job giới hạn nổ nằm ngoài F13 (xem "Không kiểm tra được").

Quy tắc Pro (static F06) lệch giữa sequence, bổ sung cho static F06 (không phải finding mới): `LD_Quota_UC_001_SQ_001` #1.9 và `LD_Quota_UC_001_SQ_006` #1.8 ghi "active and expires_at after now: Pro"; `LD_PlayBilling_UC_003_SQ_002` #2.5 ghi "canceled and expires_at after now: Pro"; `LD_PlayBilling_UC_003_SQ_003` #2.5 ghi "expired: Free"; `LD_Quota_UC_001_SQ_002` #1.9 ghi "record null or expired: Free" (không có kết quả cho bản ghi `active` nhưng `expires_at` đã qua); `LD_PlayBilling_UC_002_SQ_001` #1.2.7 `applyVerified` không kiểm gì; 2.4 #20 (L506) và 2.4.1 (L606) chỉ nói "active" cho trường hợp Pro. SRS Condition 11 yêu cầu `expires_at` trong tương lai. Khi sửa static F06 nên chốt một quy tắc và áp cho cả sáu chỗ trên.

### F01 — Các bên ghi `current` và cache không được tuần tự hóa; kết quả cũ có thể ghi đè kết quả mới

Dữ liệu: SCN-001, SCN-009, SCN-011, SCN-013, SCN-014, SCN-016, SCN-017, SCN-020, SCN-021, SCN-024, STP-0002, STP-0005, STP-0103, STP-0137, STP-0138, STP-0163, STP-0183, STP-0209, STP-0220, STP-0231, STP-0242, STP-0261, STP-0265, STP-0281, STP-0294, SEQ-01, SEQ-09, SEQ-11, SEQ-13, SEQ-14, SEQ-16, SEQ-17, SEQ-20, SEQ-21, SEQ-24, STM-03, STM-15, TRX-04, TRX-05, CNC-01, CNC-02, CNC-03, CNC-04

```text
Severity: Serious
Type: Request
Description: [SD-H3] Mutex chỉ bao resolve và refresh; `applyVerified`, `clearCache` và bước công bố sau lời gọi mạng chạy xen kẽ nên kết quả cũ ghi đè kết quả mới.
  Chi tiết: 3.3 (L1861) và A-F13-126 chỉ nêu "one Mutex per repository serializes resolve and refresh"; collector của EntitlementRepository và PurchaseCoordinator chạy trên cùng scope `Dispatchers.Default` (không một luồng). Bốn đường có sequence chồng nhau mà không có cơ chế. (a) Mạng trở lại: hai collector `isOnline` (`LD_BillingEntitlement_INIT_SQ_001` #1.2 và #2.2) cùng chạy; `refresh` đọc `subscriptions` (`LD_Quota_UC_001_SQ_001` #1.7) trong lúc PurchaseCoordinator gọi `verify-purchase` rồi `applyVerified` (`LD_PlayBilling_UC_002_SQ_003` #2, `LD_PlayBilling_UC_002_SQ_001` #1.2.7) ghi cache và công bố Pro không qua Mutex. Nếu phản hồi đọc (đã bắt đầu trước khi dòng mới được ghi) về sau `applyVerified`, `resolveFromServer` nhận null thì công bố Free và gọi `EntitlementCache.clear` (`LD_Quota_UC_001_SQ_002` #1.9, #1.10), ghi đè Pro vừa xác minh. (b) `isLive` được đọc trước lời gọi HTTPS (`LD_Quota_UC_001_SQ_001` #1.6, `LD_Quota_UC_001_SQ_002` #1.6, `LD_Quota_UC_001_SQ_006` #1.5) và không đọc lại ở bước công bố (#1.11, #1.11, #1.10): lượt làm mới bắt đầu lúc chưa LIVE có thể công bố Free hoặc ghi cache sau khi LIVE đã bắt đầu, trái A-F13-116 và `LD_Quota_UC_001_SC_EXCEPTION_002`. (c) PurchaseCoordinator có bốn nguồn (liệt kê giao dịch chưa acknowledge ở `start()`, collector `isOnline`, collector `purchaseUpdates`, `beginPurchase` trên Main) dùng chung hàng đợi xác minh, mốc giờ giới hạn 10 yêu cầu mỗi phút và `progress`; 3.3 không nêu cơ chế loại trừ, nên một token có thể bị xác minh và acknowledge hai lần ở hai coroutine. (d) Đăng xuất: `clearCache` (SignOutService, Main; `LD_Quota_UC_001_SQ_005` #1.1) không hủy lượt làm mới đang bay; kết quả về muộn có thể ghi cache của tài khoản vừa thoát và công bố Pro, trong khi bước `authState` = Guest (#2.2) chỉ "stay Free; no cache access".
  Vị trí: 3.3 bảng luồng dòng Default (L1861); QA A-F13-126 (L74), A-F13-131 (L79); `LD_BillingEntitlement_INIT_SQ_001` #1.2, #1.3, #2.2 (L655, L656, L660); `LD_PlayBilling_UC_002_SQ_001` #1.2.7 (L1000); `LD_PlayBilling_UC_002_SQ_003` #2 (L1111); `LD_Quota_UC_001_SQ_001` #1.6 .. #1.11 (L1344-L1354); `LD_Quota_UC_001_SQ_002` #1.6 .. #1.10 (L1393-L1400); `LD_Quota_UC_001_SQ_006` #1.5 .. #1.10 (L1542-L1552); `LD_Quota_UC_001_SQ_005` #1.1, #2.2 (L1497, L1504).
  Bằng chứng: SRS `LD_Quota_UC_001_SC_EXCEPTION_002` (hạ cấp không áp dụng khi đang LIVE); QA Log A-F13-116 (hạ cấp bị giữ khi `isLive` = true), A-F13-119 (acknowledge sau khi ghi cache), A-F13-123 (đăng xuất chỉ `clearCache` và công bố Free); SharedPorts_QA_Log A-SP-13 (khách luôn FREE); quy tắc SD-H3 (race gây sai hiển thị là Serious; đã tuần tự hóa nhưng thiếu mô tả là Request).
  Hậu quả runtime: (a) người vừa mua Pro thấy Free, cache Pro bị xóa, không có lượt làm mới nào tự chạy lại cho tới lần mở app hoặc mở S13 kế tiếp; (b) gói bị hạ cấp hoặc cache bị ghi giữa phiên LIVE, người dùng không bị ngắt nhưng quy tắc "không đổi gói khi LIVE" không còn đảm bảo; (c) hai lần xác minh cùng token làm hao giới hạn 10 yêu cầu mỗi phút và làm `progress` nhảy VERIFYING rồi IDLE hai lần; (d) khách vẫn thấy Pro cho tới lần giải quyết kế tiếp, và cache của tài khoản đã đăng xuất còn lại trên máy.
Suggestion: Ghi ở 3.3 và A-F13-126 một cơ chế duy nhất cho mọi bên ghi `current` và cache: một `Mutex` (hoặc coroutine tuần tự kiểu actor) bao `resolve`, `refresh`, `applyVerified`, `clearCache`, bước hẹn giờ và bước áp `pendingDowngrade`. Đọc mạng ngoài khóa; khi vào khóa để công bố thì (1) bỏ kết quả đọc đã bắt đầu trước lần `applyVerified` hoặc lần đăng xuất gần nhất (so số thứ tự lượt làm mới hoặc `authState` lúc bắt đầu), (2) đọc lại `isLive` và `authState` rồi mới công bố (nếu `isLive` đã true thì lưu `pendingDowngrade`, không công bố). Cho PurchaseCoordinator một hàng đợi một bên tiêu thụ (Channel) cho mọi nguồn (resume, `isOnline`, `purchaseUpdates`, `beginPurchase`), khóa theo `purchaseToken`. Thêm vào mỗi sequence ở mục Vị trí một step "check epoch / `isLive`" hoặc ghi ở cột Note.
```

### F02 — S13 (route `plan`) không có cạnh điều hướng vào ở bất kỳ SAD nào

Dữ liệu: SCN-001, SCN-025, SCN-026, SCN-027, STP-0014, STP-0339, STP-0358, STP-0377, SEQ-01, SEQ-25, SEQ-26, SEQ-27, SGR-01, SGR-07, TRX-17

```text
Severity: Serious
Type: Question
Description: [SD-H6] Mọi sequence của F13 bắt đầu bằng "người dùng mở S13" nhưng không SAD nào có nút hoặc hành động dẫn tới route `plan`, kể cả khi hết giới hạn Free, nên luồng mua Pro không tới được.
  Chi tiết: `LD_BillingEntitlement_INIT_SQ_001` #4 và bước 1 của `LD_Quota_UC_002_SQ_001`, `LD_Quota_UC_002_SQ_002`, `LD_Quota_UC_002_SQ_003` là "User → PlanScreen: open S13" không có bên gọi nào ở màn khác. Tìm trong toàn bộ SAD và SRS: route `plan` chỉ có ở registry §5 và bảng màn hình SRS nguồn §5.1; SAD AppSettings loại S13 khỏi phạm vi (SRS AppSettings L243); mục "Tài khoản" của S12 chỉ hiện tên gói (SAD AccountPrivacy L3076, `EntitlementRepository.current`) và không có hành động mở S13; thông báo `free_limit_reached` ở SessionSetup (L1006, L2371) và LiveSessionLifecycle (L3524, L3594) là snackbar không có nút; A-SP-34 (nhiệm vụ của `AppNavHost`) không nêu tuyến `plan`. Chiều ra của S13 có (cổng đăng nhập với `returnRoute` = `plan`, nút Back, `LD_PlayBilling_UC_001_SC_EXCEPTION_004`), chiều vào thì không (static DT-01 `TRN-01` ghi "Chưa xác định").
  Vị trí: `LD_BillingEntitlement_INIT_SQ_001` #4 (L669); `LD_Quota_UC_002_SQ_001` #1 (L1723); `LD_Quota_UC_002_SQ_002` #1 (L1773); `LD_Quota_UC_002_SQ_003` #1 (L1821); SAD AccountPrivacy L3076; SAD SessionSetup L1006; SAD LiveSessionLifecycle L3524.
  Bằng chứng: SRS BillingEntitlement mô tả actor "Mở S13" (EXT-USER) và Condition 11 nhưng không nêu từ đâu; SRS AppSettings L243 ("Thanh toán, giá và bảng quyền lợi (S13) — chức năng BillingEntitlement"); A-SP-34 và registry §5.
  Hậu quả runtime: người dùng Free chạm giới hạn 3 kịch bản hoặc 30 phút chỉ thấy snackbar mà không có đường nâng cấp; Quota_UC_002 và mọi luồng mua (`LD_PlayBilling_UC_001_SC_MAIN_001`, `LD_PlayBilling_UC_001_SC_MAIN_002`) chỉ chạy được khi tự gõ route, tức app không bán được gói Pro.
Suggestion: Hỏi chủ sở hữu điều phối: ai sở hữu cạnh vào S13? Đề xuất mặc định: (a) F01 thêm một hàng "Gói / Nâng cấp Pro" ở mục "Tài khoản" của S12 mở route `plan` (kể cả khách); (b) snackbar `free_limit_reached` của F02 (ScriptEditor) và F10 có nút "Nâng cấp" mở `plan`; (c) cập nhật A-SP-34 và registry §5. Nếu chọn khác, ghi vào A-F13-nnn cạnh vào và `returnRoute` tương ứng, rồi thêm một scenario hoặc step "mở S13 từ <màn>" ở SAD của function sở hữu cạnh.
```

### F05 — Hạ cấp chờ (`pendingDowngrade`) khi phiên rời LIVE lúc thiết bị đã online: thứ tự với lần làm mới bù chưa vẽ, có thể Pro → Free → Pro kèm thông báo sai

Dữ liệu: SCN-024, STP-0002, STP-0326, STP-0329, STP-0331, STP-0332, STP-0333, STP-0336, STP-0337, STP-0338, SEQ-24, STM-05, TRX-07, TRX-08

```text
Severity: Medium
Type: Request
Description: [SD-H2] Khi phiên rời LIVE lúc đã online, SAD có hai cách xử lý (áp `pendingDowngrade` ngay, và làm mới bù) nhưng chỉ vẽ cách đầu, nên thứ tự và kết quả không xác định.
  Chi tiết: `LD_Quota_UC_001_SQ_009` (`LD_Quota_UC_001_SC_EXCEPTION_002`) có Input State "NetworkMonitor = Offline"; khi `isLive` thành false (#2), bước #2.1 .. #2.4 áp Free ngay, `markExpired` và phát thông báo `PRO_NOT_VERIFIED`. Còn A-F13-131 (L79) và ghi chú INIT #1.3 (L656) nói thêm: lần làm mới bị bỏ qua vì LIVE sẽ chạy bù khi rời LIVE, và `pendingDowngrade` được áp khi `isLive` = false. Không sequence nào cho trường hợp mạng đã trở lại giữa phiên (hẹn giờ nổ trong LIVE nhưng `refresh` bị hoãn vì LIVE): hai collector (`isLive`, và bước làm mới bù) cùng chạy khi `isLive` thành false, với F01 làm thứ tự càng khó đoán. Nếu hạ cấp chạy trước: Pro → Free kèm thông báo "Không thể xác minh quyền lợi Pro" và cache bị `markExpired`, vài giây sau lần làm mới bù đọc được `active` thì lại Pro. SRS chỉ nói "set the entitlement to Free when the session leaves LIVE" với Given offline.
  Vị trí: `LD_Quota_UC_001_SQ_009` #2 .. #2.4 (L1675-L1683); `LD_BillingEntitlement_INIT_SQ_001` #1.3 (L656); QA A-F13-116 (L64), A-F13-131 (L79); SRS `LD_Quota_UC_001_SC_EXCEPTION_002` (L948-L962).
  Bằng chứng: QA Log A-F13-116, A-F13-131; SRS `LD_Quota_UC_001_SC_EXCEPTION_002` (Given: offline); quy tắc SD-H2 (tổ hợp hợp lệ không scenario nào xử lý là lỗ hổng).
  Hậu quả runtime: người dùng bắt đầu phiên khi offline với cache gần 7 ngày, mạng trở lại giữa phiên, hẹn giờ nổ trong LIVE; khi kết thúc phiên thấy gói nhảy Free với thông báo "không xác minh được" dù đăng ký còn hiệu lực, rồi tự về Pro; trong khoảng đó F10 và F02 đọc Free (ví dụ hạn mức kịch bản AI).
Suggestion: Thêm sequence (hoặc nhánh `alt [online]` trong `LD_Quota_UC_001_SQ_009`) cho "rời LIVE khi có `pendingDowngrade` và đã online": làm mới trước; nếu máy chủ xác nhận `active` thì hủy `pendingDowngrade`, ghi cache, không thông báo; nếu lỗi hoặc không còn `active` thì áp Free, `markExpired` và phát thông báo. Ghi thứ tự này vào A-F13-116 và A-F13-131 để hai collector không chạy song song. Nếu chủ dự án muốn Free ngay khi rời LIVE cả khi đã online, ghi rõ để SWE.1 bổ sung Given "online" cho `LD_Quota_UC_001_SC_EXCEPTION_002`.
```

## Không kiểm tra được

- Hành vi thật của Play Billing Library: mã `BillingResult` không OK của `launchBillingFlow` và việc `onPurchasesUpdated` có được gọi hay không (F04) chỉ dựa trên hiểu biết API Android; SAD chưa chốt phiên bản thư viện (A-F13-109), chưa đối chiếu tài liệu theo phiên bản.
- Cơ chế điều hướng ở các function khác (F01 AccountPrivacy, F02 ScriptAI, F03 SessionSetup, F10 LiveSessionLifecycle, AppSettings): chỉ grep tìm S13, `plan`, `free_limit_reached` và "Nâng cấp", không đọc từng sequence của các SAD đó (F02).
- Hành vi F10 chỉ đọc đúng các dòng được trích (SAD LiveSessionLifecycle L3501, L3519 và T-SEQ khôi phục phiên từ L3244, step #11) cho phần `current` = Free trước lần giải quyết đầu; không dò toàn bộ sequence `resume`.
- Thời gian thực của hẹn giờ 7 ngày (`delay`) khi thiết bị ngủ sâu hoặc OS đóng băng process: không đo được ở mức thiết kế (DD-08 LFC-04).
- Giá trị `AuthState.Authenticating` và thời điểm F01 AccountPrivacy phát nó: không sequence nào của F13 tạo ra, chỉ ghi ở DD-05 STM-14.
- Cột "Nhất quán với scenario khác" (SD-H5) của DD-02 chỉ được rà các dòng có finding và dòng mẫu; 390 dòng của DD-02 không đọc từng dòng.
