# FIX LOG — BillingEntitlement (F13)

**Function:** BillingEntitlement (F13), project LD
**SAD:** `docs/SWE.2/LD_SWE2_SAD_BillingEntitlement.md`, phiên bản 1.0.3 (trước đó 1.0.1)
**Ngày sửa:** 2026-12-21
**Căn cứ:** gói đề xuất PROP-02 (quyết định A-SP-48..64, `shared_ports.md` v1.2, mục 4 là câu trả lời của chủ dự án); báo cáo review tĩnh (10 phát hiện) và động (5 phát hiện) ngày 2026-12-17
**Quyết định mới:** `A-F13-200..221` trong `docs/SWE.2/QA/BillingEntitlement_QA_Log.md`

Ghi chú đánh số: cột "Finding" dùng S01..S10 cho báo cáo tĩnh và D01..D05 cho báo cáo động, đúng số F01..F10 và F01..F05 của từng báo cáo.

## Bảng phát hiện

| Finding | Mức | Kiểu | Trạng thái | Sửa ở đâu (mục SAD, scenario, quyết định) | Ghi chú |
|---|---|---|---|---|---|
| S01 | Serious | Request | Đã sửa | §2.2.1 EntitlementCache; §2.1 R-51 (EntitlementCache → TechLogStore); §2.2.2 #25; §2.4 #40..44, #68; §2.4.1 (Entitlement cache entry); LD_Quota_UC_001 SQ_001 (nhánh `alt` đọc lỗi: `remove` và `TechLogStore.append`); registry_additions (dòng TechLogStore); A-F13-201 | Không hàm nào của `EntitlementCache` ném lỗi: `read` xóa mục hỏng và trả null (NO_CACHE), các hàm ghi nuốt lỗi sau một dòng nhật ký; tệp loại khỏi Auto Backup |
| S02 | Serious | Defect | Đã sửa | §1.1; §2.1 (CMP-CORE-LSH, LiveEngine thành consumer); §2.2.2 #14; §2.3 R-24, R-29, R-32; §2.4 #7 (provider LiveStateHolder, Origin DESIGNED A-SP-02); INIT; LD_Quota_UC_001 SQ_001, 002, 006, 008, 009; LD_PlayBilling_UC_003 SQ_002, 003 (cột LiveEngine đổi thành LiveStateHolder); A-F13-200 | Không component nào của F13 nhận `LiveEngine`; phía F10 (`LiveEngine` ghi qua `LiveStateWriter`) ghi ở "Cần điều phối" |
| S03 | Serious | Defect | Đã sửa | §2.1 R-11, R-13; §2.2.1 PurchaseCoordinator (hai cổng `PlayBillingPort`, `VerifyPurchaseClient`); §2.3 #11, #13 (Repository Dependency, "Domain to Data (cổng do Domain sở hữu)"); A-F13-202 | Dòng #18 `EntitlementRepository` → `QuotaService` (Data gọi hàm thuần Domain) được giữ có chủ ý, xem mục "Chưa sửa và lý do" |
| S04 | Serious | Defect | Đã sửa | §1.3 #15 (đơn vị một phần tư lượt); §2.4 #25, #39, #61; §2.4.1 QuotaDecision, UsageRow, UsageSummary, AiLimit, BillingConfig; Rules of QuotaService; LD_Quota_UC_002 SQ_001, SQ_002 (đổi thứ tự `aiLimit` trước `readUsage(period)`, S13 chia 4); A-F13-203 | Free 12 đơn vị mỗi tuần, Pro 400 đơn vị mỗi tháng; `ai_scripts_used` (lượt) nhân 4 ở máy khách; theo A-SP-52 |
| S05 | Medium | Request | Đã sửa | §1.2; §2.2.1 PurchaseCoordinator; §2.3 R-32 (LiveStateHolder → PurchaseCoordinator); §3.2 PURCHASE_UNVERIFIED; INIT bước 2 (collector `isLive`); LD_PlayBilling_UC_002 SQ_003 (kiểm `isLive` trước khi thử lại, bước hẹn giờ); A-F13-204 | Thử lại xác minh chỉ khi `isLive` = false, chạy lại khi cờ về false |
| S06 | Medium | Defect | Đã sửa | §2.2.1 EntitlementRepository, QuotaService; §2.4.1 Rules of QuotaService; LD_PlayBilling_UC_002 SQ_001 (`applyVerified` qua `QuotaService.resolveFromServer`); LD_PlayBilling_UC_003 SQ_002; A-F13-205 | Một quy tắc Pro: `status` active hoặc canceled và `expires_at` sau hiện tại, dùng cho đọc máy chủ và `applyVerified` |
| S07 | Medium | Defect | Đã sửa | §2.1 R-29, R-30, R-31, R-48 (Source và Target đảo về bên gọi → `EntitlementRepository`); §2.3 #29, #30, #31, #48; A-F13-206 | Chỉ sửa chiều ghi, không đổi chữ ký |
| S08 | Medium | Defect | Đã sửa | §1.2 (`SyncEngine` không gọi `refresh`); §2.4 #5 (consumer chỉ còn PlanViewModel); §2.3 #32 dùng lại cho LiveStateHolder → PurchaseCoordinator; danh sách thời điểm làm mới trong A-F13-206 | Thời điểm làm mới: khởi động, `authState` đổi, mạng trở lại, mở S13, rời LIVE |
| S09 | Medium | Request | Đã sửa | §2.4 #38, #39, #60, #61; §2.4.1 Server tables (quy tắc chọn dòng); A-F13-207 | `subscriptions`: active hoặc canceled, `expires_at` lớn nhất; `usage_quotas`: đúng `period_kind`, kỳ mới nhất |
| S10 | Medium | Question | Đã quyết | §2.4 #27, #28; §2.4.1 PlanProduct (`basePlanId`, `offerToken`), BillingConfig, Contract verify-purchase; LD_PlayBilling_UC_001 SQ_001, SQ_002 (`ld_pro_monthly`, `ld_pro_yearly`); A-F13-208 | Hai sản phẩm Play riêng, mỗi cái một base plan (`monthly`, `yearly`) theo trả lời của chủ dự án; số tiền không có trong mã; Q-spec-F13-09 còn Open chỉ ở số tiền |
| D01 | Serious | Request | Đã sửa | §1.3 #16 (epoch làm mới); §2.2.1; §3.3 (một `Mutex`, epoch, `Channel` một bên tiêu thụ khóa theo `purchaseToken`); LD_Quota_UC_001 SQ_001, 002, 005, 006; LD_PlayBilling_UC_002 SQ_001, 002, 003; LD_PlayBilling_UC_003 SQ_002, 003; A-F13-209 | Lần đọc mạng chạy ngoài khóa và bị bỏ nếu epoch hoặc trạng thái đăng nhập đã đổi; `applyVerified` và đăng xuất tăng epoch |
| D02 | Serious | Question | Đã quyết | §1.2; §2.2.1 PlanScreen; §2.4 #14 (`SignInGateDialog.host(returnTarget: NavTarget, callback: GateCallback)`, Origin DESIGNED A-SP-60), #67 (`ReturnTargetStore.remember`); §2.4.1 GateCallback, NavTarget; §2.3 R-50; INIT bước 5 (Note ba cạnh vào); LD_PlayBilling_UC_001 SQ_007; A-F13-210, A-F13-215 | Ba cạnh vào của S13 là: hàng "Gói của tôi" của S12, nút "Nâng cấp" của `free_limit_reached` và hộp thoại hết hạn mức, cổng đăng nhập của khách; việc của F14, F02, F03 ghi ở "Cần điều phối" |
| D03 | Medium | Request | Đã sửa | §2.4 #5, #38, #39 (đọc lỗi là thất bại, không phải null); §2.2.1; LD_Quota_UC_001 SQ_001, 002, 006 (nhánh `alt [đọc thành công]` / `else [đọc lỗi]`); LD_Quota_UC_002 SQ_001, SQ_002 (ẩn dòng lượng dùng khi đọc lỗi); A-F13-211 | Lỗi giữ nguyên gói và cache, không thông báo, lần kích hoạt kế đọc lại |
| D04 | Medium | Request | Đã sửa | §2.4 #28, #35, #70 (`PurchaseCoordinator.clearTerminal(): Unit`, DESIGNED A-F13-212); §2.4.1 PurchaseStart (BUSY), PurchaseProgress (VERIFY_FAILED), PlanUiState, PlanUiEffect; LD_PlayBilling_UC_001 SQ_001, 002 (nhánh UNAVAILABLE), SQ_003, SQ_005; LD_PlayBilling_UC_002 SQ_001, 002; A-F13-212 | Cờ đang mua xóa ở mọi kết quả cuối; REJECTED, FAILED, VERIFY_FAILED hiện một lần dạng snackbar rồi về IDLE; nút mua tắt khi LAUNCHED, VERIFYING, PENDING |
| D05 | Medium | Request | Đã sửa | §2.2.1; §3.2; LD_Quota_UC_001 SQ_009 (thêm NetworkMonitor; `alt` online: đọc máy chủ trước bằng `ref` SQ_001 bước 1.8 đến 1.10, active hoặc canceled thì bỏ hạ cấp; `else`: áp dụng Free và thông báo); A-F13-213 | Offline áp dụng ngay như A-F13-116 |

Tổng: 15 phát hiện: 13 Đã sửa (S01, S02, S03, S04, S05, S06, S07, S08, S09, D01, D03, D04, D05), 2 Đã quyết (S10, D02; các thay đổi trực tiếp đã làm trong SAD), 0 Chưa sửa.

## Câu hỏi đã trả lời

Tất cả hàng Q còn Open đã đóng (Status `Closed`, Change note `2026-12-21: quyết định theo PD-09, A-F13-2nn`), trừ một hàng giữ Open vì chờ chủ dự án.

| Hàng Q | Quyết định |
|---|---|
| Q-spec-F13-10 | Giữ nhãn "chưa kiểm chứng" cho API Play Billing, Play Developer API, Pub/Sub, Supabase và `EncryptedSharedPreferences`; đối chiếu tài liệu chính thức khi cài đặt: A-F13-219 |
| Q-spec-F13-11 | Tuổi bộ nhớ đệm theo đồng hồ đơn điệu (`elapsedRealtime`) cộng quy tắc đồng hồ tường lùi quá 5 phút thì hết hạn ngay: A-F13-217 |
| Q-beh-F13-17 | Sáu khóa thông báo với chữ tiếng Việt do agent đề xuất, thêm `plan_verify_failed` (string chưa có trong SRS): A-F13-218 |
| Q-beh-F13-18 | Chấp nhận; xác minh thử lại 3 lần (30 giây, 5 phút, lần mở app kế tiếp) rồi hiện lỗi kèm dòng liên hệ (VERIFY_FAILED); chưa xác minh thì không có Pro và không acknowledge: A-F13-216, A-F13-221 |
| Q-beh-F13-19 | Xác nhận nâng cấp áp dụng ngay, `refresh()` hoãn khi LIVE và chạy lại khi rời LIVE: A-F13-220 |
| Q-beh-F13-20 | Giải bằng `elapsedRealtime` cộng quy tắc lùi 5 phút: A-F13-217 |

Hàng giữ Open:

| Hàng Q | Lý do |
|---|---|
| Q-spec-F13-09 | Mã sản phẩm `ld_pro_monthly`, `ld_pro_yearly` và base plan `monthly`, `yearly` đã chốt (A-F13-208). Số tiền `PRICE_X1`, `PRICE_X2` liên quan đến tiền nên giữ Open; Phản hồi: "Mặc định đã chọn (A-F13-208), chờ chủ dự án xác nhận". Mã không chứa số tiền |

## Chưa sửa và lý do

Không phát hiện nào ở trạng thái Chưa sửa. Các điểm sau nằm ngoài quyền sửa của F13 hoặc được giữ có chủ ý:

- **Dòng #18 `EntitlementRepository` → `QuotaService` (Data gọi Domain)** (S03): giữ có chủ ý vì `QuotaService` là Kotlin thuần, không I/O, không trạng thái, nên cổng sẽ chỉ thêm một lớp không có lợi ích (A-F13-202). Chờ điều phối quyết một quy tắc chung cho "Data gọi hàm thuần của Domain".
- **Phía các Function khác của cạnh vào S13** (D02): F14 thêm hàng "Gói của tôi" ở S12; F02 và F03 thêm hành động "Nâng cấp" ở snackbar `free_limit_reached` và hộp thoại hết hạn mức (không trong LIVE). SAD của họ không thuộc quyền sửa của F13.
- **Phía F10** (S02): `LiveEngine` ghi trạng thái qua `LiveStateWriter` và đọc `current()`; F10 tự sửa SAD của mình.
- **Số tiền `PRICE_X1`, `PRICE_X2`**: chờ chủ dự án (Q-spec-F13-09).
- **Chưa kiểm chứng**: API Play Billing, Play Developer API, Pub/Sub, Supabase, `EncryptedSharedPreferences` vẫn chưa kiểm chứng (A-F13-219); các con số thời gian là ngân sách thiết kế, chưa đo.

## Đối chiếu liên-SAD (24-Dec-2026) — SAD 1.0.4

| Việc | Đã sửa | ID |
|---|---|---|
| Đọc lượng dùng AI từ `ai_usage.units`, không nhân 4; thay mọi chỗ ghi `ai_scripts_used` x 4 | 2.1, 2.2, 2.3, 2.4 No. 39 và 61, 2.4.1, hai sequence S13 | A-SP-65, Q-spec-F13-12 (Open) |
| Dòng của kỳ đã qua tính là 0 đã dùng | 2.2, 2.4 No. 3, 2.4.1 | A-F13-222 |
| `Plan` khai báo ở `app.livedirector.matcher.model` | 2.4.1 | A-SP-66 |
| Bên đọc gói là `RuleIndexHolder` (không còn `SetupViewModel`) | 2.1 (R-26), 2.2.2, 2.3, 2.4 No. 1; registry_additions | — |
