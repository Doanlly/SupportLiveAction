# Static Design Review — LD_SWE2_SAD_BillingEntitlement.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_BillingEntitlement.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_BillingEntitlement_SRS.md (version 0.2; SAD §1.4 ghi 0.1, chỉ là sai metadata) |
| QA Log | ../../docs/SWE.2/QA/BillingEntitlement_QA_Log.md (37 assumptions A-F13-101..137, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_BillingEntitlement/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 3 | 0 | 0 | 1 | 4 |
| Medium | 3 | 0 | 1 | 2 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 6 | 0 | 1 | 3 | 10 |

SAD F13 đủ block (32 block, 24 ở 2.1 và 8 RELATED còn lại; khớp registry), 49 quan hệ 2.1 khớp 2.3, 64 dòng 2.4 đều có Origin và `A-nnn` thật, 14 chữ ký `A-SP-…` trùng shared_ports.md, 9 dòng `ANDROID` là API thật. Các điểm nặng nằm ở bốn chỗ: kiểu `Int` cho lượng dùng AI trong khi `ai_scripts_used` là số thập phân (F04), vòng phụ thuộc `EntitlementRepository` ↔ `LiveEngine` (F02), kho cache mã hóa không có đường xử lý khi tạo hoặc giải mã thất bại (F01), và hai quan hệ Domain → Data không đi qua port của Domain (F03).

Sáu điểm Medium: thử lại xác minh giao dịch không có cổng LIVE (F05), quy tắc Pro từ bản ghi máy chủ khác nhau giữa 2.4.1 và các sequence (F06), bốn dòng 2.3 ghi ngược chiều (F07), `SyncEngine` gọi `refresh` mâu thuẫn phân module (F08), hợp đồng đọc một dòng từ bảng nhiều dòng (F09), mô hình product / base plan của Google Play (F10, Question vì Q-spec-F13-09 còn Open). Các ngoại lệ đã có quyết định đóng được ghi nhận là đúng: Presentation thu Flow của repository và gọi interface Repository (A-SP-24), cổng đăng nhập của F01 do S13 dựng (A-SP-33), `LiveActivityGate` ở `core` do `LiveEngine` cài (A-SP-02), tên `SyncEngine` (A-SP-14).

## A.1 Xác định đủ block

### F05 — Thử lại xác minh giao dịch của PurchaseCoordinator không có cổng LIVE

Dữ liệu: BLK-07, TRG-03, CND-05, REL-16, PAIR-05, INIT-07, MAP-0005, MAP-0128, MAP-0138

```text
Severity: Medium
Type: Request
Description: [ST-A6] PurchaseCoordinator tự thử lại xác minh (HTTPS tới `verify-purchase`) khi mạng trở lại và khi mở app nhưng không có phụ thuộc nào tới cờ LIVE, trong khi EntitlementRepository và các bộ làm mới khác đều kiểm cờ này.
  Chi tiết: 2.2.1.5 giao cho PurchaseCoordinator "Resume pending verification at app start and when the network returns, at most 10 requests per minute". 2.1 hàng PurchaseCoordinator chỉ phụ thuộc CMP-BILL-PLAY, CMP-BILL-BIL-API, CMP-BILL-ENT, CMP-CORE-AUTH, CMP-CORE-NET, CMP-CORE-TIME; không có `LiveActivityGate`, và không dòng nào của 2.3 (49 dòng) nối PurchaseCoordinator với cổng này (PAIR-05). Ngược lại EntitlementRepository thu `isLive` (2.3 #24) và `refresh()` trả `RefreshDeferred` khi LIVE (A-F13-131) theo mẫu A-SP-02 "đồng bộ/refresh chỉ chạy khi không LIVE". SRS chỉ yêu cầu thử lại khi mạng trở lại và mỗi lần mở app, không nói gì về LIVE.
  Vị trí: 2.2.1.5 (L275-293); 2.1 hàng PurchaseCoordinator (L118); 2.3 #16 (L448); INIT hàng 2 (L638); LD_PlayBilling_UC_002_SQ_003 (L1086-1118).
  Bằng chứng: SRS LD_PlayBilling_UC_002_SC_EXCEPTION_002 (L537: thử lại mỗi lần mạng trở lại và mỗi lần mở app); SharedPorts_QA_Log A-SP-02 (L18); SAD §1.1 L55 ("The live path itself needs no network").
  Hậu quả runtime: người dùng có giao dịch chưa xác minh, đang LIVE, mạng chập chờn: mỗi lần mạng trở lại app gửi tới 10 yêu cầu HTTPS mỗi phút ngay giữa phiên; `applyVerified` có thể đổi gói giữa phiên. Không sai chức năng nhưng SAD không quyết định, nên người hiện thực tự chọn.
Suggestion: Chọn một trong hai và ghi ở 2.2.1.5: (a) thêm `LiveActivityGate` vào phụ thuộc của PurchaseCoordinator, bước thử lại chỉ chạy khi `isLive` = false và chạy bù khi rời LIVE (cùng mẫu A-F13-131); (b) ghi rõ thử lại được phép trong LIVE vì là một yêu cầu nhỏ ngoài đường LIVE, kèm lý do. Nếu chọn (a) phải gộp với cách phá vòng ở F02 để không tạo vòng thứ hai.
```

Các dòng còn lại đã xét, không có finding: BLK-01 .. BLK-32 (DT-08) đều "Đủ" (khớp registry; block không ở sequence nào đều là phía người dùng của SP-13 / SP-19 hoặc `SyncEngine`, `DeleteAccountService`, vẫn có dòng ở 2.1 và 2.2.2); DEP-01 .. DEP-09 (DT-05) và PLT-01 .. PLT-08 (DT-06) đều có block; TRG-01 .. TRG-13 và CND-01 .. CND-09 (DT-07) đều có component phát hiện và component chuyển (TRG-01 là "System" gọi `start` ở lớp Application, đúng quy ước các SAD khác); NEED-01 .. NEED-26 (DT-04) đều có block + interface; SCR-01 .. SCR-06, TRN-01 .. TRN-09 (DT-01). Không có block Platform thừa.

## A.2 Đúng chức năng nhiệm vụ

### F01 — Kho mã hóa của cache entitlement không có đường xử lý khi tạo hoặc giải mã thất bại

Dữ liệu: BLK-13, RSP-24, STA-02, DEP-02, REL-41, PAIR-08, INIT-05, IFC-40, IFC-41, IFC-42, IFC-43, IFC-44, IFC-45, MAP-0104, MAP-0165, MAP-0185, MAP-0203, MAP-0217, MAP-0225, MAP-0239, MAP-0247, MAP-0262, MAP-0275, MAP-0289, MAP-0299, MAP-0310, MAP-0318, MAP-0333

```text
Severity: Serious
Type: Request
Description: [ST-A8] Trách nhiệm ngầm "khôi phục khi kho mã hóa không tạo hoặc không giải mã được" không có owner: năm hàm của EntitlementCache không có kênh lỗi trong khi EncryptedSharedPreferences có thể ném ngoại lệ ở `create` và ở `getString`.
  Chi tiết: 2.4 #40 `read(userId): CachedEntitlement?` và #41..#44 (`write`, `markExpired`, `clear`, `clearAll`) trả giá trị hoặc `Unit`, không `Result`; 2.2.1.10 chỉ nêu đọc, ghi, đánh dấu hết hạn, xóa. 2.4 #45 ghi `getString` nhưng không nói ngoại lệ. Nội dung SAD và QA Log về kho này chỉ có A-F13-106, A-F13-107 và Q-spec-F13-10 (Open: thư viện chưa kiểm chứng, có thể ngừng phát triển); không có chỗ nào nói tệp mã hóa không đọc được (sau khôi phục từ bản sao lưu, đổi thiết bị, khóa Keystore bị mất) sẽ làm gì. `EntitlementRepository.start()` đọc cache ngay khi mở app (INIT hàng 1, và mọi sequence LD_Quota_UC_001 offline).
  Vị trí: 2.2.1.10 (L383-400); 2.4 #40-#45 (L526-L531); INIT hàng 1 (L637); LD_Quota_UC_001_SQ_003 (L1426), LD_Quota_UC_001_SQ_008 (L1618).
  Bằng chứng: Android `EncryptedSharedPreferences.create(...)` khai báo `GeneralSecurityException`, `IOException`; `getString` ném `SecurityException` khi không giải mã được (tài liệu thư viện); SRS 5.4.1 (L1179: lưu cache trong kho mã hóa) và A-F13-107.
  Hậu quả runtime: người dùng Pro mở app sau khi khôi phục máy: nếu ngoại lệ thoát ra khỏi collector của `start()` mà scope không có `CoroutineExceptionHandler` (SAD không nêu scope), app dừng ngay khi mở và lặp lại mỗi lần mở vì tệp hỏng vẫn còn; nếu bị nuốt thì không có quy tắc (Free, xóa tệp, thử lại) nên mỗi người hiện thực tự chọn.
Suggestion: Ghi ở 2.2.1.10 và 2.4 #40-#44: mọi lỗi tạo / giải mã được bắt ngay trong EntitlementCache; `read` trả null và xóa tệp hỏng rồi tạo lại kho (EntitlementRepository coi null là NO_CACHE); `write` / `markExpired` / `clear` trả `Result` hoặc nuốt lỗi và ghi `TechLogStore`; ghi quy định loại tệp này khỏi Auto Backup. Quy tắc giữ nguyên nếu sau này đổi sang AES-GCM với Keystore theo Q-spec-F13-10.
```

### F06 — Quy tắc "Pro" từ bản ghi máy chủ khác nhau giữa 2.4.1 và các sequence

Dữ liệu: BLK-06, RSP-22, CND-08, IFC-20, MAP-0207, MAP-0209, MAP-0229, MAP-0231, MAP-0279, MAP-0281

```text
Severity: Medium
Type: Defect
Description: [ST-A8] 2.4 #20 và quy tắc ở 2.4.1 coi bản ghi `status = active` là Pro mà không xét `expires_at`, còn các sequence mô tả cùng hàm `QuotaService.resolveFromServer` là "active and expires_at after now: Pro"; SRS định nghĩa "active" gồm `expires_at` ở tương lai.
  Chi tiết: 2.4 #20: "Pro when the record is active, or canceled with expires_at in the future; otherwise Free"; 2.4.1 "Rules of QuotaService": "Pro when `status` is active, or canceled with `expires_at` after now". Hai sequence ghi bước 1.9 / 1.8 của `resolveFromServer`: "active and expires_at after now: Pro (SERVER_ACTIVE)" và bước `TimeSource.nowMs` "now for the expires_at comparison". Hàm nhận `nowMs` nhưng quy tắc 2.4.1 chỉ dùng nó cho `canceled`.
  Vị trí: 2.4 #20 (L506); 2.4.1 Rules (L606); LD_Quota_UC_001_SQ_001 (L1348-1350); LD_Quota_UC_001_SQ_006 (L1546-1548); A-F13-102 (QA L50).
  Bằng chứng: SRS Condition 11 (L214: "status active (plan pro_month or pro_year, expires_at in the future)"); SRS LD_Quota_UC_001_SC_MAIN_001 Data (L713: "status = active, expires_at in the future"); SAD ScriptAI A-F03-114 (`planOf`: "active hoặc canceled còn hạn là Pro") dùng cùng bảng `subscriptions`.
  Hậu quả runtime: nếu code theo 2.4.1, bản ghi `active` đã quá `expires_at` (RTDN đến trễ hoặc mất) vẫn là Pro, và cache 7 ngày được làm mới liên tục với Pro; nếu code theo sequence thì về Free. Người viết test từ sequence và người viết code từ 2.4.1 ra hai hành vi, và F13 có thể khác `GenerationDb.planOf` của F03 về cùng người dùng.
Suggestion: Chọn một quy tắc và ghi giống nhau ở 2.4 #20, 2.4.1 và hai sequence. Theo SRS Condition 11: Pro khi `status` ∈ {active, canceled} và `expires_at` > now. Nếu muốn dung sai cho RTDN trễ thì ghi thời lượng dung sai. Đối chiếu cùng quy tắc với `planOf` của F03.
```

## B. Quan hệ

### F02 — Vòng phụ thuộc EntitlementRepository ↔ LiveEngine

Dữ liệu: BLK-09, BLK-10, REL-24, REL-29, PAIR-04, INIT-01, INIT-02, STA-12, MAP-0001, MAP-0002

```text
Severity: Serious
Type: Defect
Description: [ST-B6] EntitlementRepository phụ thuộc cổng `LiveActivityGate` do LiveEngine cài, và LiveEngine phụ thuộc EntitlementRepository (`liveLimitMinutes`): đồ thị Hilt có vòng và SAD không nói cách phá.
  Chi tiết: cạnh 1 (EntitlementRepository → LiveEngine): 2.1 hàng CMP-BILL-ENT liệt kê CMP-LIVE-ENGINE; R-24 và 2.3 #24 (LiveEngine phát `isLive`, EntitlementRepository thu); 2.4 #7; INIT hàng 1 và LD_BillingEntitlement_INIT_SQ_001 bước 1.3 ("EntitlementRepository → LiveEngine LiveActivityGate.isLive()"). Cạnh 2 (LiveEngine → EntitlementRepository): SAD LiveSessionLifecycle 2.3 #83 (L1080), 2.4 #109 (L1239), R-146 (L342) `EntitlementRepository.liveLimitMinutes`; F13 2.3 #29 ghi lại cùng quan hệ (ngược chiều, xem F07). Script duyệt toàn bộ cạnh 2.3 (đã sửa chiều của #29, #30, #31, #48) cộng dòng F10 #83 chỉ tìm thấy đúng vòng này (INIT-02). A-SP-02 giải quyết vòng module Gradle (cổng đặt ở `core`) nhưng không giải quyết vòng đối tượng: khi `LiveActivityGate` được gắn vào đúng `LiveEngine` singleton, constructor của EntitlementRepository cần LiveEngine còn constructor của LiveEngine cần EntitlementRepository.
  Vị trí: 2.1 (L121, L164); 2.3 #24 (L456), #29 (L461); 2.4 #4, #7 (L490, L493); INIT bước 1.3 (L656); SAD LiveSessionLifecycle L342, L1080, L1239.
  Bằng chứng: viewpoint ST-B6 ("Có vòng → Defect"); SharedPorts_QA_Log A-SP-02 (L18); SAD F13 §1.1 L55 (hạ cấp được hoãn khi LIVE).
  Hậu quả runtime: Hilt / Dagger báo "cyclic dependency" khi build; nếu người hiện thực phá bằng `Lazy` / `Provider` tại chỗ ngẫu nhiên, thứ tự sẵn sàng của `isLive` ở `start()` không xác định và EntitlementRepository có thể hạ cấp ngay khi phiên đang LIVE.
Suggestion: Ghi một cách phá vòng ở 2.2.1.7 và INIT: hoặc đặt `LiveActivityGate` thành một holder nhỏ ở `core` (singleton) mà LiveEngine ghi vào và EntitlementRepository chỉ tiêm holder (khi đó bỏ CMP-LIVE-ENGINE khỏi phụ thuộc của CMP-BILL-ENT ở 2.1, R-24 và 2.3 #24 đổi Source thành holder), hoặc EntitlementRepository nhận `Provider<LiveActivityGate>` và chỉ gọi trong `start()` sau khi đồ thị dựng xong. Quyết định thuộc tác giả; cần đồng bộ ghi chú ở SAD của F10.
```

### F03 — Domain gọi trực tiếp lớp Data cụ thể, không qua port của Domain

Dữ liệu: BLK-07, BLK-10, BLK-11, BLK-12, REL-11, REL-13, REL-18, PAIR-03, PAIR-17

```text
Severity: Serious
Type: Defect
Description: [ST-B4] PurchaseCoordinator (Domain) phụ thuộc PlayBillingAdapter và BillingApiClient (Data) bằng loại `Service Dependency`, đích là lớp Data cụ thể; ma trận chỉ cho phép Domain → Data qua port do Domain sở hữu (`Repository Dependency`).
  Chi tiết: 2.3 #11 và #13 ghi "Domain to Data" với loại `Service Dependency`; không interface nào do Domain khai báo. Chính SAD ScriptAI mô hình cùng nhu cầu (use case Domain gọi client Edge Function) là `Repository Dependency` tới port `ScriptGenClient` (SAD ScriptAI 2.3 #11, L303); F13 là SAD duy nhất dùng `Service Dependency` kiểu Domain to Data (script đếm 14 SAD). Cùng gốc: 2.3 #18 EntitlementRepository (Data) gọi QuotaService (Domain) bằng `UseCase Dependency`, "Data to Domain", trong khi ma trận cho Data → Domain chỉ cài port hoặc phát Flow; mẫu này có ở nhiều SAD khác (SAD PostLiveReport `ReportRepository → ReportCalculator` L355, SAD DictionarySync `DictionarySyncManager → DictionaryVerifier` L390) và tác giả F13 chọn có chủ ý (A-F13-102 loại phương án đặt quy tắc ở repository), nên phần này chỉ ghi nhận để điều phối viên quyết chung.
  Vị trí: 2.3 #11 (L443), #13 (L445), #18 (L450); 2.1 R-11 (L151), R-13 (L153), R-18 (L158); 2.2.1.5 (L275-293).
  Bằng chứng: viewpoint ST-B4 (Domain → Data chỉ qua port do Domain sở hữu; D1, D2); SharedPorts_QA_Log A-SP-24 (L40: "Repository là interface do Domain sở hữu (Data triển khai)"); SAD ScriptAI 2.3 #11.
  Hậu quả runtime: chạy được, nhưng PurchaseCoordinator giữ nhiều quy tắc cần kiểm thử (giới hạn 10 yêu cầu/phút, acknowledge chỉ sau khi áp Pro, REJECTED không acknowledge) mà không thay được adapter / client bằng bản giả nếu chúng là lớp cụ thể; Domain "thuần Kotlin" (mục tiêu của A-F13-103) chỉ còn dựa vào kỷ luật của người viết.
Suggestion: Khai báo hai interface do PurchaseCoordinator sở hữu ở package `app.livedirector.billing.purchase` (tên do tác giả chọn, ví dụ cho `productDetails` / `launchPurchase` / `purchaseUpdates` / `acknowledge` / `unacknowledged` và cho `verifyPurchase`), PlayBillingAdapter và BillingApiClient cài chúng; đổi 2.3 #11 và #13 (và R-11, R-13) thành `Repository Dependency`. Với #18 nên giữ nguyên và nhờ điều phối viên quyết một quy tắc chung cho mẫu "Data gọi hàm thuần của Domain".
```

### F07 — Bốn dòng 2.3 ghi ngược chiều Source / Target

Dữ liệu: BLK-09, BLK-28, BLK-29, BLK-31, REL-29, REL-30, REL-31, REL-48, PAIR-04, PAIR-10

```text
Severity: Medium
Type: Defect
Description: [ST-B3] Bốn dòng `Repository Dependency` có Source = EntitlementRepository và Target = bên gọi (LiveEngine, AiScriptGenerator, ScriptEditor, SessionDuplicator), ngược với mọi dòng `Repository Dependency` còn lại của SAD (Source = bên gọi).
  Chi tiết: 2.3 #29, #30, #31, #48 ghi "EntitlementRepository → LiveEngine / AiScriptGenerator / ScriptEditor / SessionDuplicator", ô Notes "Data to Domain", trong khi cột Description của chính các dòng đó nói bên gọi là Target (ví dụ #29 "LiveEngine reads the session limit of the plan"). Các dòng cùng loại #5, #14, #21, #33, #49 ghi bên gọi ở Source ("Presentation to Data", "Domain to Data"); SAD ScriptAI 2.3 #10 ghi `AiScriptGenerator → EntitlementRepository` và SAD LiveSessionLifecycle 2.3 #83 ghi `LiveEngine → EntitlementRepository`. Interface ở 2.4 (#1, #2, #3, #4) có Consumer đúng.
  Vị trí: 2.3 #29 (L461), #30 (L462), #31 (L463), #48 (L480); 2.1 R-29 (L169), R-30 (L170), R-31 (L171), R-48 (L188).
  Bằng chứng: viewpoint ST-B3 / ST-B4 (Source là bên gọi với `Repository Dependency`; Data gọi lên Domain bị cấm); sad-text-format §2.3; SAD ScriptAI 2.3 #10 (L302); SAD LiveSessionLifecycle 2.3 #83 (L1080); SAD F13 §1.2 L65 (bên gọi thuộc module `ui`).
  Hậu quả runtime: đọc đúng chữ thì Data gọi lên Domain (ô Cấm của ST-B4) và `billing` phụ thuộc `live-engine` / `ui`, trái A-SP-26; công cụ dựng đồ thị phụ thuộc từ 2.3 cho ra chiều sai và làm vòng ở F02 khó thấy (ở 2.3 chỉ còn một cạnh LiveEngine ↔ EntitlementRepository thay vì hai).
Suggestion: Đảo Source / Target của bốn dòng (và R-29, R-30, R-31, R-48 ở 2.1) thành `LiveEngine → EntitlementRepository`, `AiScriptGenerator → EntitlementRepository`, `ScriptEditor → EntitlementRepository`, `SessionDuplicator → EntitlementRepository`, Notes "Domain to Data".
```

### F08 — SyncEngine gọi EntitlementRepository.refresh mâu thuẫn với phân module

Dữ liệu: BLK-30, REL-32, PAIR-09, TRG-10, IFC-05

```text
Severity: Medium
Type: Defect
Description: [ST-B7] 2.1, 2.3, 2.4 và 2.2.2 cho `SyncEngine` (module `sync`) gọi `EntitlementRepository.refresh()` (module `billing`), trong khi §1.2 của chính SAD và A-SP-26 nói không có lớp `sync` nào gọi `billing`.
  Chi tiết: R-32, 2.3 #32 ("SyncEngine asks for a plan refresh in its sync pass"), 2.4 #5 (Consumer: SyncEngine, PlanViewModel), 2.2.2 #14 ("Calls `refresh()` in its sync pass when online and not live (F01)"), A-F13-131 ("SyncEngine yêu cầu"). §1.2: "no `core` or `sync` class calls `billing` (A-SP-26, A-F13-134)". A-SP-26: `sync` → `core`, `dict-store`, `matcher`; không có `billing`. SAD AccountPrivacy (F01, chủ của SyncEngine) không có lời gọi `EntitlementRepository.refresh`. 2.2.2 #14 ghi chính SyncEngine "appears in no sequence of this SAD". Cột Consumers của SP-13 là chỉ báo, không phải caller thật.
  Vị trí: 2.1 R-32 (L172); 2.2.2 #14 (L419); 2.3 #32 (L464); 2.4 #5 (L491); §1.2 (L65); QA A-F13-131 (L79).
  Bằng chứng: SharedPorts_QA_Log A-SP-26 (L42) và shared_ports.md (L295: "`sync`, `billing`, `dict-store` may depend on `core`"); SAD F13 §1.2; SAD AccountPrivacy (không có dòng tương ứng).
  Hậu quả runtime: người hiện thực F01 không có gì để gọi (module `sync` không thấy `billing`) hoặc thêm phụ thuộc Gradle `sync` → `billing` trái đồ thị đã chốt; nhu cầu "làm mới khi đồng bộ" thực tế đã được các trigger khác của A-F13-131 phủ (mở app, đổi đăng nhập, mạng trở lại, mở S13, rời LIVE).
Suggestion: Bỏ R-32 / 2.3 #32, bỏ `SyncEngine` khỏi Consumer của 2.4 #5 và hàng #14 của 2.2.2; ghi rằng làm mới do các trigger của A-F13-131. Nếu muốn giữ lời gọi từ lượt đồng bộ thì phải đổi A-SP-26 và §1.2 (qua cổng ở `core` giống `SyncRequester`), việc này thuộc điều phối viên vì SP-13 đã đóng băng.
```

Các dòng còn lại đã xét, không có finding: REL-01 .. REL-49, PAIR-01 .. PAIR-20, INIT-01 .. INIT-08 (DT-12). 49 dòng 2.1 khớp 2.3 về From / To (script). Các ô ST-B4 rơi vào "Cấm" mà có giải thích: REL-05 (Presentation → interface Repository, A-SP-24), REL-02 (cổng đăng nhập của F01, A-SP-33), REL-24 (cổng `LiveActivityGate`, A-SP-02), REL-18 (xem F03). Thứ tự sẵn sàng của `current` trước lần giải quyết đầu (A-F13-117, INIT-04) có xử lý; hệ quả với phiên khôi phục sau process death sẽ xét ở dynamic nếu có.

## C. Interface

### F04 — Lượng dùng AI kiểu `Int` trong khi `ai_scripts_used` là số thập phân

Dữ liệu: BLK-06, BLK-12, RSP-31, STA-10, REL-20, IFC-17, IFC-23, IFC-39, IFC-61, MAP-0348, MAP-0350, MAP-0351, MAP-0355, MAP-0367, MAP-0369, MAP-0370, MAP-0374, MAP-0386, MAP-0387

```text
Severity: Serious
Type: Defect
Description: [ST-C4] `UsageRow.aiScriptsUsed`, `UsageSummary.used` và `UsageLine.used` là `Int`, nhưng cột `usage_quotas.ai_scripts_used` là `numeric` (một lần tạo lại khối tính 0,25 lượt) và SRS yêu cầu hiển thị tối đa 2 chữ số thập phân.
  Chi tiết: 2.4.1 L562 `UsageRow(periodKind, periodStartMs, aiScriptsUsed: Int)`, `UsageSummary(period, used: Int, limit: Int)`; L572 `UsageLine(used: Int, limit: Int, period)`; 2.4 #17 `usage(): Result<UsageSummary?>`, #23 `decideAi(plan, usage: UsageSummary?)`, #39 `readUsage(): Result<UsageRow?>`, #61 `readOwnUsage(): UsageRow?`. A-F13-113 chỉ liệt kê cột, không nêu kiểu. `QuotaDecision.remaining: Int?` là kiểu dùng chung đã đóng băng (shared_ports §2) nên chỉ ghi nhận.
  Vị trí: 2.4.1 (L562, L572); 2.4 #17 (L503), #23 (L509), #39 (L525), #61 (L547); LD_Quota_UC_002_SQ_001 (L1733-1739), LD_Quota_UC_002_SQ_002 (L1783-1789).
  Bằng chứng: tài liệu SRS nguồn §7.1 dòng 342 (`usage_quotas ... ai_scripts_used numeric`); SRS F13 L1011 (Q18: "ai_scripts_used là số thập phân (FR-AI-005: 0,25 lượt)"); SRS LD_Quota_UC_002_SC_ALTERNATE_001 Acceptance Criteria 3 (L1035: "displayed as ai_scripts_used out of 100 with at most 2 decimal places").
  Hậu quả runtime: người dùng đã dùng 2,75 / 3 lượt thấy "2 / 3" và `decideAi` tính còn 1 lượt trong khi còn 0,25; nếu bộ giải mã JSON đọc số `2.75` vào `Int` thì `readUsage()` thất bại và dòng lượng dùng biến mất đúng với người dùng có lượng dùng lẻ.
Suggestion: Dùng `Double` / `BigDecimal` (hoặc số nguyên theo đơn vị 0,25 lượt) cho `aiScriptsUsed`, `UsageSummary.used`, `UsageLine.used`; hiển thị làm tròn 2 chữ số thập phân; `limit` giữ `Int`. Đề nghị điều phối viên xem lại `QuotaDecision.remaining: Int?` (dùng chung) vì cùng lý do.
```

### F09 — Hợp đồng đọc `subscriptions` / `usage_quotas` trả một dòng nhưng không có quy tắc chọn dòng

Dữ liệu: BLK-12, BLK-23, RSP-21, STA-09, REL-20, REL-37, IFC-38, IFC-39, IFC-60, IFC-61, MAP-0164, MAP-0171, MAP-0184, MAP-0191, MAP-0210, MAP-0215, MAP-0232, MAP-0237, MAP-0282, MAP-0287

```text
Severity: Medium
Type: Request
Description: [ST-C4] `readSubscription()` / `readOwnSubscription()` trả một `SubscriptionRecord?` và `readUsage()` / `readOwnUsage()` trả một `UsageRow?`, không tham số, trong khi cả hai bảng có thể có nhiều dòng cho một người dùng; SAD không nêu dòng nào được chọn.
  Chi tiết: 2.4 #38 "Read the own subscription row (null when none)"; #39 "Read the own usage row of the current period"; #60, #61 cùng chữ. Nguồn SRS §7.1: `subscriptions(id, user_id FK, ..., play_purchase_token, ...)` (`user_id` không duy nhất, mỗi purchase token một dòng); SAD 2.4.1 xác nhận `purchase_token` duy nhất và `status` active / canceled / expired. `usage_quotas` có một dòng mỗi kỳ (Free theo tuần, Pro theo tháng); sequence chỉ ghi chú "period WEEK" / "period MONTH" mà không nói ai chọn. Cột `period_kind` được A-F13-113 ghi "như SRS 7.1" nhưng không có trong SRS §7.1 (chỉ SAD F13 và F03 thêm).
  Vị trí: 2.4 #38 (L524), #39 (L525), #60 (L546), #61 (L547); 2.4.1 Server tables (L602); LD_Quota_UC_002_SQ_001 (L1739), LD_Quota_UC_002_SQ_002 (L1789); A-F13-105, A-F13-113.
  Bằng chứng: tài liệu SRS nguồn §7.1 (dòng 336-344); SAD F13 L602; SAD ScriptAI L423 (`period_kind` cũng do SAD thêm).
  Hậu quả runtime: người dùng nâng cấp tháng → năm hoặc mua lại sau khi hết hạn có ≥ 2 dòng `subscriptions` (một `expired`, một `active`); nếu truy vấn lấy dòng đầu không có thứ tự thì trả Free cho người đang Pro hoặc ngược lại. Với `usage_quotas`, sau khi nâng cấp tồn tại dòng tuần cũ và dòng tháng mới nên "kỳ hiện tại" có thể trả sai dòng.
Suggestion: Ghi quy tắc chọn ở 2.4 #38 / #39 và A-F13-105: `subscriptions` lấy dòng `status` ∈ {active, canceled} có `expires_at` lớn nhất (hoặc trả danh sách để QuotaService chọn); `usage_quotas` lấy dòng có `period_kind` khớp gói (Free = week, Pro = month) và `period_start` mới nhất, cùng quy tắc kỳ với `GenerationDb.chargeUsage` của F03. Sửa A-F13-113 ghi `period_kind` là cột bổ sung ngoài SRS §7.1.
```

### F10 — Mô hình sản phẩm Google Play: SAD giả định một product cho mỗi gói

Dữ liệu: BLK-11, BLK-21, RSP-03, RSP-34, REL-36, IFC-27, IFC-37, IFC-57, IFC-59, IFC-63, MAP-0056, MAP-0058, MAP-0094, MAP-0097, MAP-0099, MAP-0345, MAP-0347

```text
Severity: Medium
Type: Question
Description: [ST-C4] Kiểu dữ liệu và hợp đồng `verify-purchase` chỉ mang `productId`, không mang `basePlanId` hay `offerToken`; thiết kế chỉ đúng nếu Pro tháng và Pro năm là hai subscription product riêng.
  Chi tiết: `PlanProduct(plan, productId, formattedPrice, billingPeriod)`, `VerifyPurchaseRequest.productId`, `PlaySubscriptionState.productId`, `SubscriptionUpsert.productId`, thân yêu cầu `product_id`; sequence ghi "take the product pro_month of the plan from the loaded product details". Với Play Billing 5 trở lên, một subscription product có thể có nhiều base plan và offer: `ProductDetails.subscriptionOfferDetails` trả danh sách offer, `launchBillingFlow` cần `offerToken`, `Purchase.getProducts()` chỉ trả product id, còn base plan nằm ở dữ liệu của Developer API phía server. Nếu chủ dự án tạo một product với hai base plan (tháng, năm) thì ánh xạ `product_id` → `plan` ở `verify-purchase` không phân biệt được tháng / năm. Q-spec-F13-09 (Open, High) nói rõ mã product và base plan chưa có; A-F13-114 giả định chỉ cần mã product.
  Vị trí: 2.4.1 (L558, L564, L568, L570, L585); 2.4 #27 (L513), #37, #57, #59, #63; LD_PlayBilling_UC_001_SQ_001 (L722), LD_PlayBilling_UC_001_SQ_002 (L760); QA Log Q-spec-F13-09 (L16), A-F13-114.
  Bằng chứng: Q-spec-F13-09; API Play Billing Library (`ProductDetails.SubscriptionOfferDetails`, `BillingFlowParams.ProductDetailsParams.setOfferToken`) và Developer API (`basePlanId`) theo hiểu biết hiện có, chưa kiểm chứng (A-F13-127).
  Hậu quả runtime: chưa xác định; nếu cấu hình là một product hai base plan thì không mở được luồng mua đúng gói hoặc lưu sai `subscriptions.plan`, phát hiện muộn khi cấu hình Play Console.
Suggestion: Khi trả lời Q-spec-F13-09 ghi thêm: hai product riêng (giữ thiết kế) hay một product + hai base plan. Nếu chọn base plan: thêm `basePlanId` / `offerToken` vào `PlanProduct`, `PlaySubscriptionState`, `SubscriptionUpsert` và hợp đồng `verify-purchase`, ánh xạ `basePlanId` → `plan`. Nếu chọn hai product thì ghi điều đó vào A-F13-114.
```

Các dòng còn lại đã xét, không có finding: IFC-01 .. IFC-64 (DT-13), IF-01 .. IF-64 (DT-02). 64 dòng 2.4: 53 `DESIGNED`, 9 `ANDROID`, 2 `EF-CONTRACT`; mọi `A-nnn` có trong QA Log BillingEntitlement hoặc SharedPorts_QA_Log; 14 chữ ký `A-SP-…` (SP-02, SP-13, SP-14, SP-18, SP-19, SP-20) trùng shared_ports.md nguyên văn (script). Chín dòng `ANDROID` (IFC-32, IFC-45 .. IFC-47, IFC-52 .. IFC-56) là API thật, quyền `com.android.vending.BILLING` do thư viện gộp và `android.permission.INTERNET` đã có ở 2.2.1.9 (PRM-01, PRM-02); `putString` / `remove` là cách viết gọn đã ghi ở A-F13-107; `launchBillingFlow` phải gọi trên Main và SAD đã ghi. Hai hợp đồng Edge Function (IFC-57, IFC-58) có phương thức, đường dẫn, JSON, mã lỗi, xác thực, `verify-purchase` idempotent, không có trường chứa khóa AI hay nội dung kịch bản. Các dòng 2.4 #2, #3, #4, #13, #22, #23, #24 không ở sequence nào vì là phía người dùng của SP-13 / SP-19, đã gắn REL- nên không phải dòng thừa. Consumer "System" của `start` (IFC-15, IFC-33) đúng quy ước các SAD khác.

## Không kiểm tra được

- Phiên bản Play Billing Library không ghi trong SAD: chữ ký của `queryProductDetailsAsync` và `queryPurchasesAsync` (IFC-53, IFC-56) đã đối chiếu với các bản 5 đến 7; với bản chính mới hơn chưa kiểm chứng (không truy cập mạng). Các hành vi `obfuscatedAccountId`, giao dịch PENDING, tự hoàn tiền sau khoảng 3 ngày nếu không acknowledge (A-F13-118, A-F13-119, Q-beh-F13-18 Open) đều theo A-F13-127 "chưa kiểm chứng".
- Trạng thái hỗ trợ của `androidx.security:security-crypto` (IFC-45 .. IFC-47): đã nằm trong Q-spec-F13-10 (Open), SAD để đổi phía sau EntitlementCache nên không ảnh hưởng thiết kế.
- Google Play Developer API (`GooglePlay.getSubscription`), xác thực OIDC của Pub/Sub push (A-F13-128) và RLS / Edge Function của Supabase: SAD tự ghi "unverified"; chỉ kiểm được độ đầy đủ của hợp đồng ở 2.4.1.
- Hilt scope của các class F13 (ST-A15): SAD không ghi, chỉ kiểm được tên, package, layer, Component ID.
- Điểm vào S13 (TRN-01): SRS và SAD của F13 không nêu màn nào dẫn tới S13; thuộc điều hướng của function khác.
- Hành vi xuyên luồng của các collector và thử lại (thứ tự `start()`, race giữa `refresh` và `applyVerified`, `current` = Free trước lần giải quyết đầu với phiên khôi phục): thuộc dynamic review.
