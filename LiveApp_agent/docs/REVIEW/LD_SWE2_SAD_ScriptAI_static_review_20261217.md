# Static Design Review — LD_SWE2_SAD_ScriptAI.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_ScriptAI.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_ScriptAI_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/ScriptAI_QA_Log.md (33 assumption A-F03-101..133, các Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_ScriptAI/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 3 | 0 | 0 | 3 |
| Medium | 0 | 1 | 1 | 5 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 0 | 4 | 1 | 5 | 10 |

Cấu trúc của ScriptAI nhất quán: 25 block khớp registry (DT-08), 31 quan hệ 2.1 khớp 2.3 và không có vòng phụ thuộc (DT-12), 42 dòng 2.4 đều dùng ở T-SEQ và ngược lại (DT-13), 0 dòng `ANDROID`, không có khóa AI trong APK (C-1: chỉ `ScriptGenClient` → `generate-script` → `AiProvider`). Ba điểm Serious đều là chỗ hai bên của một đường chạy không khớp nhau: S06 mở lại sau đăng nhập không có `sessionId` (F01), rời S06 lúc đang chờ làm mất hạn mức không có kịch bản (F02), và hợp đồng JWT của Edge Function mâu thuẫn với mã `AUTH_INVALID` (F03). Bảy điểm Medium gồm engine luật BR-001/BR-006/BR-007 viết lần hai ở TypeScript (F04), luật gói Pro không thống nhất giữa hai SAD (F05), callback `Để sau` và dispatcher thiếu quan hệ / interface (F06, F08), đọc `.value` trước khi nạp xong (F07), Origin lỗi thời của hai dòng từ điển (F09) và đơn vị hạn mức `Int` theo ¼ lượt so với cột `numeric` (F10).

Kết quả theo các gợi ý đã nêu trong yêu cầu: (a) `ReportRepository` không có trong SAD này; (b) không có vòng Hilt: các cặp ngược chiều 2.3 #1 ↔ #29 và #4 ↔ #28 là cặp gọi / Flow chuẩn; (c) không có mẫu Data gọi hàm thuần của Domain; (d) kiểu `Int` cho quota: F10; (e) `.value` đọc trước khi nạp: F07; (f) C-1 đúng, hợp đồng EF-CONTRACT: F03, F10; bộ lọc Deno so với bộ khớp F05: F04.

## A.1 Xác định đủ block

### F01 — `returnRoute` của cổng đăng nhập không mang `sessionId`, S06 mở lại sau đăng nhập không có phiên

Dữ liệu: SCR-01, SCR-04, TRN-03, TRN-04, NEED-22, RSP-20, STA-05, BLK-02, REL-35, INIT-05, IFC-42, MAP-0268, MAP-0269

```text
Severity: Serious
Type: Confirm
Description: [ST-A1] S06 truyền `returnRoute = "script_ai"` cho cổng đăng nhập nhưng route S06 cần `sessionId`; F01 chỉ giữ chuỗi route nên sau đăng nhập S06 mở lại không biết phiên nào.
  Chi tiết: 2.2.1.1 và 2.4 #42 ghi `SignInGateDialog.host("script_ai", callback)`; INIT bước 1 mở S06 bằng "route script_ai, argument sessionId"; 3.2 GUEST_GATED ghi "F01 returns the app to the route `script_ai` (S06)". Ở SAD F01, `SignInService.rememberReturnRoute(route: String)` và `takeReturnRoute(): String?` chỉ giữ một chuỗi, không có chỗ cho đối số riêng. Không step nào trong SAD này nói ai điền `sessionId` vào route.
  Vị trí: 2.2.1.1 (L188, L193); INIT bước 1 (L475); 2.4 #42 (L370); 3.1 LD_ScriptGeneration_UC_001_SQ_009 step 1.1.2.1.1 (L1042); 3.2 GUEST_GATED (L1925); SAD F01 2.4 #27, #28 (L1215-1216).
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 Acceptance Criteria 4 (quay lại S06, "the screen before the notice", giữ giọng đã chọn); component_registry.md L141 (đối số điều hướng đi bằng `sessionId`); A-SP-33 (chữ ký `host(returnRoute: String, callback)`), A-F03-120, A-F03-133.
  Hậu quả runtime: khách đăng nhập xong, F01 gọi `takeReturnRoute()` và mở `script_ai` không kèm `sessionId`; `AiGenViewModel` không có đối số bắt buộc của INIT, S06 không dựng được hoặc mở phiên rỗng, người dùng mất ngữ cảnh phiên và giọng đã chọn (Acceptance Criteria 4 không đạt).
Suggestion: Hỏi tác giả: route lưu cho F01 có gồm `sessionId` không? Nếu không, truyền route đầy đủ của S06 cho phiên hiện tại (ví dụ `script_ai` kèm `sessionId`) ở 2.2.1.1, 2.4 #42 và INIT, hoặc để F01 đóng S02 bằng pop back stack về S06. Nếu F01 đã giữ cả đối số, chỉ cần ghi câu đó vào 2.4 #42.
```

Các dòng khác đã xét ở nhóm này: BLK-01 .. BLK-25 (DT-08) đều "Đủ"; SCR-01 .. SCR-04, TRN-01 .. TRN-11 (DT-01), DEP-01 .. DEP-11 (DT-05), PLT-01 .. PLT-06 (DT-06), PRM-01 .. PRM-04 (DT-11) không đòi block nào thêm; không có block Platform (0 dòng `ANDROID`, quyền `INTERNET` và `ACCESS_NETWORK_STATE` thuộc F01 / core). TRG-01 .. TRG-13 và CND-01 .. CND-12 (DT-07) đều có component phát hiện và component chuyển; ba điểm lệch (TRG-05, TRG-09, TRG-13) được gộp vào F06, F03, F02.

## A.2 Đúng chức năng nhiệm vụ

### F02 — Rời S06 khi đang GENERATING huỷ yêu cầu ở máy khách trong khi máy chủ vẫn trừ hạn mức

Dữ liệu: SCR-01, SCR-03, TRN-07, TRN-10, TRG-06, TRG-13, NEED-26, BLK-03, RSP-05, RSP-22, STA-01, STA-07, PAIR-07, MAP-0006, MAP-0007

```text
Severity: Serious
Type: Confirm
Description: [ST-A9] Yêu cầu AI nằm trong `viewModelScope`, còn back và lối S07 luôn mở; rời S06 lúc GENERATING huỷ lời gọi nhưng máy chủ vẫn trừ hạn mức.
  Chi tiết: 3.3 ghi `AiGenViewModel` chạy yêu cầu trong `viewModelScope`; INIT bước 2 (rời S06 bằng back hoặc mở S07) "Clear the ViewModel" và huỷ collector. 2.2.1.1 buộc "keep the way to S07 reachable in every state"; mode GENERATING chỉ có ba điều kiện thoát (kết quả hợp lệ, lỗi, 60 giây), không có "rời màn hình", và không có quy tắc chặn back. Máy chủ chỉ trừ hạn mức sau kết quả hợp lệ (A-F03-122) và chạy tiếp tới `chargeUsage` dù client đã bỏ (A-F03-116 chỉ nói `withTimeout` huỷ lời gọi HTTPS của client).
  Vị trí: 2.2.1.1 (L192); INIT bước 2 (L463, L481-485); 3.2 GENERATING (L1922); 3.3 (L1933-1934).
  Bằng chứng: SRS FR-AI-004 (trừ hạn mức nguyên tử ở máy chủ), SRS Q5 (chỉ chấp nhận mất hạn mức khi người dùng chủ động chờ hết 60 giây); A-F03-116, A-F03-122, A-F03-127.
  Hậu quả runtime: người dùng bấm back hoặc mở S07 trong lúc chờ (tới 60 giây): máy khách bỏ kết quả, không lưu vào Room, không báo gì; máy chủ vẫn trừ 1 lượt (hoặc 0,25 lượt cho một block). Free chỉ có 3 lượt mỗi tuần nên mất một lượt mà không có kịch bản; đây không phải trường hợp SRS Q5 đã chấp nhận.
Suggestion: Hỏi tác giả chọn một trong hai và ghi vào 2.2.1.1, 3.2 (mode GENERATING) và INIT bước 2: (a) chạy yêu cầu và bước lưu trong phạm vi ứng dụng (không gắn ViewModel) để kết quả luôn được lưu vào Room dù người dùng rời S06; hoặc (b) chặn back và `ManualEditClicked` khi GENERATING và thêm điều kiện thoát tương ứng. Nếu đã định (b) ngầm thì chỉ cần ghi.
```

### F04 — `RuleResolver` và `DictionaryFilter` là bản engine thứ hai của BR-001 / BR-006 / BR-007, thiếu `plan` và `sponsored` của F05, bộ vector chung chưa có chủ

Dữ liệu: BLK-19, BLK-20, RSP-10, RSP-14, NEED-13, NEED-17, REL-19, REL-24, IFC-36, IFC-41, STA-10, MAP-0035, MAP-0037, MAP-0045

```text
Severity: Medium
Type: Request
Description: [ST-A10] `RuleResolver.resolve` không nhận gói và cờ tài trợ như `EffectiveRulesResolver` của F05; bộ vector chung của hai engine chưa có chủ.
  Chi tiết: 2.4 #36 và 2.4.1 `GenSession(sessionType, platform, categories, plannedMinutes)` không mang gói hay cờ tài trợ. SAD F05 `EffectiveRulesResolver.resolve` nhận `RulesQuery` có `plan` và `sponsored` (A-SP-38, F05 chủ) và `MandatoryRule.sponsoredOnly` (lịch sử sửa đổi 1.0.1 của SAD F05). 2.4 #41 và 2.4.2 IF-AI-MATCH nói bộ lọc là bản TypeScript "with shared test vectors" (A-F03-111) nhưng SAD F05 không có deliverable hay chủ cho bộ vector. Câu hỏi "cùng engine BR-006 trên Deno" là SRS Q14 (A-F03-019, Q-beh-F03-09), còn Open.
  Vị trí: 2.2.2 (L281-282); 2.4 #36, #41 (L364, L369); 2.4.1 GenSession (L378); 2.4.2 IF-AI-MATCH (L441); SAD F05 R-04..R-06 (L142-144) và lịch sử sửa đổi (L16).
  Bằng chứng: SRS ScriptAI §2.2 IF-AI-MATCH (L141) và ghi chú Q14 (L713, L750); A-F03-111, A-F03-112; A-SP-38; SAD F05 2.4 `EffectiveRulesResolver.resolve`.
  Hậu quả runtime: với phiên tài trợ hoặc gói Free, câu bắt buộc và luật dùng khi tạo kịch bản AI có thể khác luật mà tiền kiểm trên máy (F04, F05) áp cho cùng văn bản; không có bộ vector nào bắt lệch khi F05 đổi luật so khớp.
Suggestion: Hỏi tác giả và điều phối (một lần, chung cho F03 và F05): (a) `RuleResolver.resolve` có cần `plan` (từ `GenerationDb.planOf`) và `sponsored` không; nếu có, thêm vào `GenSession` hoặc tham số và vào hợp đồng EF 2.4.1; nếu không, ghi quyết định bỏ qua và hệ quả cho câu bắt buộc `sponsoredOnly`; (b) giao bộ vector thử chung cho một chủ (đề nghị F05) và ghi vào 2.4.2 IF-AI-MATCH.
```

### F05 — Luật xác định gói Pro của `GenerationDb.planOf` không thống nhất giữa 2.4, QA Log, SAD F13 và SRS

Dữ liệu: IFC-30, REL-16, RSP-08, STA-09, CND-10, NEED-12, BLK-11, BLK-22, MAP-0363, MAP-0364, MAP-0369, MAP-0370

```text
Severity: Medium
Type: Confirm
Description: [ST-A10] Dòng 2.4 #30 coi `active` còn hạn là Pro, còn A-F03-114 và SAD F13 coi cả `canceled` còn hạn là Pro; hai nơi có thể ra hai gói cho một người.
  Chi tiết: 2.4 #30 (đọc `subscriptions`): "active and not expired is Pro, otherwise Free". A-F03-114: "đăng ký active hoặc canceled còn hạn là Pro". SAD F13 2.4 #20 `QuotaService.resolveFromServer`: "Pro when the record is active, or canceled with expires_at in the future" (và L307). SRS LD_ScriptGeneration_UC_005_SC_ALTERNATE_001 Acceptance Criteria 3: Pro "only when the subscription record on the server is active with an expiry in the future".
  Vị trí: 2.4 #30 (L358); SAD F13 2.4 #20 (L506) và L307.
  Bằng chứng: SRS LD_ScriptGeneration_UC_005_SC_ALTERNATE_001 Acceptance Criteria 3; A-F03-114; A-SP-13 (EntitlementRepository là nguồn hạn mức, máy chủ quyết định cuối); SAD F13 2.4 #20.
  Hậu quả runtime: người dùng đã huỷ nhưng gói còn hạn: máy khách (F13) hiển thị Pro và `canGenerateAi` cho phép, còn máy chủ theo 2.4 #30 coi là Free nên trả `QUOTA_EXCEEDED` sau 12 đơn vị mỗi tuần; hoặc ngược lại nếu cài theo A-F03-114, kiểm thử Acceptance Criteria 3 của SRS (chỉ `active`) không đạt.
Suggestion: Hỏi tác giả luật nào đúng cho `canceled` còn hạn. Nếu theo F13 (đề nghị, một nguồn duy nhất), sửa 2.4 #30 cho khớp A-F03-114 và báo SRS Acceptance Criteria 3 cần đổi; nếu theo SRS, sửa A-F03-114 và để F13 đổi `resolveFromServer`. Ghi rõ nguồn dùng chung (hàm Postgres hoặc cùng một bộ test) để hai SAD không lệch.
```

## B. Quan hệ

### F06 — Callback `GateCallback.onDismiss` → `GateDismissed` không có quan hệ 2.3, dòng 2.4 hay step 3.1

Dữ liệu: BLK-01, BLK-02, SCR-04, TRN-05, TRG-05, NEED-23, REL-31, REL-32, PAIR-06, IFC-23, IFC-42, IFC-43, MAP-0268, MAP-0269

```text
Severity: Medium
Type: Request
Description: [ST-B1] Đường `Để sau` (`GateCallback.onDismiss` → `GateDismissed`) chỉ có trong mô tả: 2.3 chỉ có chiều AiGenScreen → SignInGateDialog, 2.4 không có dòng, 3.1 dừng ở bước hiện cổng.
  Chi tiết: 2.2.1.1, 2.4.1 (GateCallback) và 3.2 GUEST_GATED mô tả callback; 2.3 #31 và 2.1 R-31 chỉ có chiều AiGenScreen → SignInGateDialog; không có dòng 2.4 `GateCallback.onDismiss`; LD_ScriptGeneration_UC_001_SQ_009 kết thúc ở step 1.1.2.1.1 (`host`), không có step đóng cổng. Cùng chỗ trống cho `ErrorDismissed` và `ManualEditClicked` (SRS không có scenario, ghi ở TRN-07, TRN-09). Mẫu giống ở SAD F01 và SAD F13 (cùng dùng `host`).
  Vị trí: 2.2.1.1 (L193); 2.1 R-31 (L171); 2.3 #31 (L323); 2.4 (L329-370, không có dòng); 2.4.1 GateCallback (L385); 3.1 LD_ScriptGeneration_UC_001_SQ_009 (L1032-1042); 3.2 GUEST_GATED (L1925).
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 Acceptance Criteria 3 ("Để sau" đóng thông báo, S06 giữ nguyên, request state Idle); A-SP-33, A-F03-133.
  Hậu quả runtime: người hiện thực không có quan hệ hay interface để cài `onDismiss`; cổng không đóng hoặc `showSignInGate` vẫn true sau `Để sau` (Acceptance Criteria 3 không đạt) và không có step để kiểm thử.
Suggestion: Thêm dòng 2.3 / 2.1 SignInGateDialog → AiGenScreen (`Callback Dependency`, `GateCallback.onDismiss`), dòng 2.4 `GateCallback.onDismiss(): Unit` (Provider AiGenScreen, Consumer SignInGateDialog, `DESIGNED A-F03-133`) và một step "Để sau" cho LD_ScriptGeneration_UC_001_SC_EXCEPTION_006. `ErrorDismissed` và `ManualEditClicked` có thể giữ như hiện tại vì SRS không có scenario.
```

### F07 — Đọc `.value` của `authState`, `isOnline`, `ownerId` khi bấm mà không nêu giá trị đầu và không xử lý `AuthState.Authenticating`

Dữ liệu: BLK-03, BLK-04, BLK-12, BLK-13, REL-02, REL-05, REL-09, INIT-01, INIT-02, INIT-03, CND-01, CND-02, NEED-02, NEED-03, STA-05, STA-06, IFC-06, IFC-07, IFC-09, MAP-0013

```text
Severity: Medium
Type: Question
Description: [ST-B6] ViewModel đọc `authState().value` và `isOnline().value` khi bấm, use case đọc `ownerId().value`; SAD không nêu giá trị đầu và không có nhánh `AuthState.Authenticating`.
  Chi tiết: A-F03-117: `isOnline()` được đọc một lần khi người dùng bấm; 3.1 LD_ScriptGeneration_UC_001_SQ_001 bước 2 đọc `authState` rồi `isOnline`. `AuthState` (2.4.1) có `Guest`, `SignedIn`, `Authenticating`, nhưng 3.2 chỉ phân biệt khách và đã đăng nhập. Giá trị đầu của hai StateFlow do F01 / core giữ (A-SP-14, A-SP-18), SAD này không biết lúc cold start hay giữa chừng đăng nhập chúng mang giá trị gì.
  Vị trí: 2.4.1 AuthState (L376); 2.3 #2, #5, #9 (L294, L297, L301); A-F03-117; 3.1 LD_ScriptGeneration_UC_001_SQ_001 bước 2 (L510).
  Bằng chứng: A-SP-14 (`ownerId` là id hoặc `guest`), A-SP-18 (NetworkMonitor); shared_ports SP-14, SP-18 (không nêu giá trị đầu); SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_001 và LD_ScriptGeneration_UC_001_SC_EXCEPTION_006.
  Hậu quả runtime: bấm khi đang `Authenticating` có thể bị coi là khách (hiện cổng dù đang đăng nhập) hoặc là đã đăng nhập mà JWT chưa có (gọi EF với `accessToken()` null); giá trị đầu `false` của `isOnline` lúc cold start hiện `ai_error_offline` sai, hoặc `true` rồi gọi mạng khi đang offline.
Suggestion: Hỏi tác giả: (a) bấm khi `Authenticating` xử lý thế nào (đề nghị bỏ qua nút, hoặc chờ trạng thái cuối, ghi ở 3.2); (b) StateFlow của F01 / core luôn có giá trị thật tại lúc bấm không (A-SP-14, A-SP-18)? Nếu có, ghi ở INIT; nếu không, dùng `first()` trên Flow đã có giá trị đầu hoặc xin F01 / core ghi giá trị đầu.
```

### F08 — 3.3 và A-F03-127 dùng `AppDispatchers.main` và Default, nhưng 2.3 / 2.4 / T-SEQ chỉ có `AppDispatchers.io()`

Dữ liệu: BLK-03, BLK-04, BLK-14, REL-13, REL-33, REL-34, NEED-27, RSP-23, DEP-10, IFC-10, IFC-44, IFC-45

```text
Severity: Medium
Type: Request
Description: [ST-B7] 3.3 dùng `AppDispatchers.main` và Default, nhưng 2.3 chỉ có R-13 (`io` của ScriptGenClient) và 2.4 chỉ có dòng `AppDispatchers.io()`.
  Chi tiết: 3.3 và A-F03-127 nêu Main, Default, IO; 2.1 / 2.3 không có quan hệ AiScriptGenerator → AppDispatchers hay AiGenViewModel → AppDispatchers; 2.4 #10 chỉ `AppDispatchers.io()`; shared_ports SP-18 có đủ `main()`, `io()`, `default()`, `matcher()`. T-SEQ chỉ có step chọn `io`.
  Vị trí: 3.3 (L1929, L1933-1934); 2.3 #13 (L305); 2.4 #10 (L338); A-F03-127.
  Bằng chứng: shared_ports SP-18 (`AppDispatchers.main()` / `default()`); A-SP-18; A-F03-127.
  Hậu quả runtime: người hiện thực không biết use case có phải tiêm `AppDispatchers.default` và ViewModel `AppDispatchers.main` hay dùng `Dispatchers.Default` / `viewModelScope` trực tiếp; kiểm thử không thay được dispatcher; ánh xạ nháp có thể chạy nhầm trên Main.
Suggestion: Hoặc thêm quan hệ AiScriptGenerator → AppDispatchers (`default()`) và AiGenViewModel → AppDispatchers (`main()`) ở 2.1 / 2.3 cùng hai dòng 2.4 sao từ SP-18; hoặc sửa 3.3 và A-F03-127 thành "Dispatchers.Default / viewModelScope của nền tảng, không tiêm" nếu đó là ý định.
```

## C. Interface

### F03 — Hợp đồng EF ghi "JWT verification on" trong khi thiết kế trả `AUTH_INVALID` tự định nghĩa cho bốn kiểu JWT sai

Dữ liệu: IFC-03, IFC-08, IFC-28, REL-12, REL-14, REL-15, NEED-07, NEED-10, RSP-06, TRG-09, CND-06, INIT-04, DEP-02, MAP-0226, MAP-0229, MAP-0230, MAP-0231

```text
Severity: Serious
Type: Confirm
Description: [ST-C4] Hợp đồng 2.4.1 ghi "JWT verification on" nhưng SRS cần thân `AUTH_INVALID` riêng; 401 của cổng nền tảng có thân khác sẽ bị client xếp `BadResponse`.
  Chi tiết: 2.4.1 ghi `Authorization: Bearer <user JWT>` "(JWT verification on)" và lỗi `{"error":{"code":"AUTH_INVALID"}}` với HTTP 401; client "reads the code of the error body and ignores the status", thân không đúng dạng là `BadResponse` hiện như `AI_SCHEMA_ERROR`. A-F03-115 loại phương án "bỏ qua kiểm JWT vì Supabase đã bật `verify_jwt`" với lý do vẫn cần `verifyJwt` để báo `AUTH_INVALID` đúng mã, tức giữ cả hai lớp. Nếu cổng bật, JWT thiếu / sai / hết hạn / sai khóa bị cổng trả 401 trước khi hàm chạy, thân do nền tảng định; `SupabaseAuth.verifyJwt` và mã `AUTH_INVALID` không tới được. Thêm: `AuthRepository.accessToken()` null cho người đã đăng nhập (phiên hết hạn chưa làm mới) không được nêu, 2.4 #8 chỉ nói null cho khách.
  Vị trí: 2.4.1 dòng "Request headers" (L413), "Error" (L417), "Client mapping" (L420); 2.4 #3, #8, #28 (L331, L336, L356); A-F03-115, A-F03-129.
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 Acceptance Criteria 1 (4 kiểu JWT: thiếu, sai định dạng, hết hạn, sai khóa đều trả `AUTH_INVALID`) và 3 (client hiện đường tới S02); endpoint ghi "unverified, A-F03-129".
  Hậu quả runtime: người dùng đã đăng nhập mà JWT hết hạn nhận thông báo `ai_error_schema` thay vì `ai_error_sign_in` và không có đường tới S02; kiểm thử LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 phía thiết bị không đạt. Hành vi thật của cổng chưa kiểm chứng được ngoại tuyến nên để Confirm.
Suggestion: Hỏi tác giả: `generate-script` chạy với `verify_jwt` bật hay tắt? Nếu muốn mã `AUTH_INVALID` tự định nghĩa, ghi ở 2.4.1 là `verify_jwt = false` cho hàm này và việc kiểm hoàn toàn do `SupabaseAuth.verifyJwt` (bỏ chữ "JWT verification on"); nếu giữ cổng nền tảng, thêm vào "Client mapping" rằng mọi HTTP 401 (kể cả thân không có `error.code`) là `AuthInvalid`. Ghi thêm xử lý khi `accessToken()` null nhưng `AuthState` là `SignedIn`.
```

### F09 — Origin `T.B.D Q-if-F03-03` của 2.4 #21 / #22 đã lỗi thời: F12 đã thiết kế hai hàm (`DESIGNED A-F12-111`)

Dữ liệu: IFC-21, IFC-22, IF-21, IF-22, REL-18, BLK-23, NEED-13, CND-08, STA-10, DEP-06, MAP-0035, MAP-0036

```text
Severity: Medium
Type: Request
Description: [ST-C3] Origin `T.B.D Q-if-F03-03` giữ hai dòng 2.4 #21 / #22 ở trạng thái chờ chủ dự án, trong khi SAD F12 đã chốt cùng chữ ký bằng `DESIGNED A-F12-111`.
  Chi tiết: 2.4 #21 `DictServerDb.latestVersion(): DictVersionRecord?` và #22 `DictServerDb.effectiveContent(version: Int): DictContent` ghi `T.B.D Q-if-F03-03`; chính Q-if-F03-03 nói hai hàm "do SAD của F12 thiết kế (A-F12-111)". SAD F12 2.4 #34 và #43 có đúng hai chữ ký này, Consumer là dict-delta và DictPublishFunction; `generate-script` không được liệt kê. Đây là quyết định kỹ thuật của agent chứ không phải quyết định của chủ dự án, nên Origin `T.B.D` không đúng.
  Vị trí: 2.4 #21, #22 (L349-350); 2.3 #18 (L310); SAD F12 2.4 #34 (L454) và #43 (L463).
  Bằng chứng: QA Log ScriptAI Q-if-F03-03; A-F12-111; SAD F12 2.4 #34, #43.
  Hậu quả runtime: người đọc tưởng chữ ký chưa chốt và chờ chủ dự án; F12 không biết `generate-script` là bên tiêu thụ (đọc bằng service-role) nên có thể đổi chữ ký hoặc RLS mà không báo F03.
Suggestion: Đổi Origin của #21 / #22 thành `DESIGNED A-F12-111`, đóng Q-if-F03-03 trong QA Log và cùng điều phối thêm `generate-script` vào cột Consumer của hai dòng ở SAD F12.
```

### F10 — Hợp đồng `usage_quotas` / `GenerationDb` dùng số nguyên theo đơn vị ¼ lượt, cột `ai_scripts_used` là `numeric` theo lượt, không có quy tắc quy đổi

Dữ liệu: IFC-04, IFC-31, IFC-32, IFC-33, IFC-35, REL-16, REL-17, RSP-09, STA-07, NEED-12, CND-05, BLK-21, BLK-22, MAP-0032, MAP-0033, MAP-0366, MAP-0367

```text
Severity: Medium
Type: Request
Description: [ST-C4] `usageOf`, `chargeUsage`, `AiConfig` và `QuotaPolicy.verdict` dùng `Int` theo đơn vị (1 kịch bản = 4), còn `usage_quotas.ai_scripts_used` là `numeric` theo lượt; thiếu quy tắc quy đổi, đơn vị của `app_config.quota` và khóa upsert.
  Chi tiết: 2.4 #32 `usageOf(...): Int`, #33 `chargeUsage(..., costUnits: Int, limitUnits: Int)`, #35 `usedUnits: Int`, `AiConfig.freeLimitUnits` và `proLimitUnits: Int` (2.4.1). 2.4.1 "Server data" nói `usage_quotas` (`user_id`, `period_kind`, `period_start`, `ai_scripts_used`, `live_minutes_used`) "as in SRS 7.1"; SRS §7.1 có `ai_scripts_used numeric` tính theo lượt (SRS tăng "from 40 to 41") và không có cột `period_kind`. Không có dòng nào nói `ai_scripts_used` = đơn vị ÷ 4, `app_config.quota` lưu lượt (3 / 100) hay đơn vị (12 / 400), hay khóa upsert là (`user_id`, `period_kind`, `period_start`). T-SEQ viết "11 units (2.75 scripts)" nhưng không có bước quy đổi. `QuotaDecision.remaining: Int?` là kiểu dùng chung đã đóng băng (Q-des-F03-01), chỉ ghi nhận.
  Vị trí: 2.4 #32, #33, #35 (L360-361, L363); 2.4.1 "Order and cost" (L421), "Server data" (L423), "Rules in short" (L425), AiConfig; A-F03-113, A-F03-114.
  Bằng chứng: tài liệu SRS nguồn §7.1 (L342, `usage_quotas ... ai_scripts_used numeric`); SRS FR-AI-005 (0,25 lượt cho một block), BR-003; SRS LD_ScriptGeneration_UC_005_SC_ALTERNATE_001 Acceptance Criteria 1; báo cáo static của SAD BillingEntitlement (mục Lượng dùng AI kiểu `Int` và mục hợp đồng đọc `usage_quotas`, cùng cặp đơn vị / cột và cột `period_kind`).
  Hậu quả runtime: nếu cột lưu theo lượt mà `chargeUsage` cộng số nguyên đơn vị, mỗi kịch bản cộng 4 thay vì 1 (hạn mức Free bị đầy sau 1 kịch bản), hoặc F13 đọc 11 như 11 lượt; nếu `app_config.quota` là lượt mà `limitUnits` đọc như đơn vị, giới hạn lệch 4 lần. Lỗi này không báo lỗi lúc chạy, chỉ lệch số liệu.
Suggestion: Ghi quy tắc: cột `ai_scripts_used` là `numeric` theo lượt, `usedUnits = round(ai_scripts_used × 4)`, `chargeUsage` cộng `costUnits ÷ 4`; nêu đơn vị của `app_config.quota`; ghi `period_kind` là cột F03 thêm và khóa upsert `(user_id, period_kind, period_start)`. Thống nhất cùng SAD F13 (hai bên đọc / ghi cùng cột); `QuotaDecision.remaining` giữ nguyên, hiển thị số dư lẻ do F13 làm từ `usage_quotas`.
```

## Không kiểm tra được

- Hành vi thật của cổng Supabase Edge Functions khi `verify_jwt` bật (mã và thân phản hồi 401), của `SupabaseAuth.verifyJwt` (thư viện hay REST, A-F03-129), khóa tư vấn (advisory lock) và câu lệnh upsert có điều kiện của `GenerationDb`: không kiểm được ngoại tuyến; F03 để `Confirm`.
- API structured-output của nhà cung cấp AI (nhà cung cấp, model và khóa chưa chọn: Q-spec-F03-13); `AiProvider.generateContent` chỉ kiểm chữ ký nội bộ.
- Giá trị đầu của `AuthRepository.authState`, `AuthRepository.ownerId` và `NetworkMonitor.isOnline` lúc cold start (do F01 / core giữ, F07), và việc `LoginViewModel` của F01 điều hướng theo chuỗi route hay pop back stack (chỉ thấy phần SAD F01 ở 2.4 #27, #28; F01).
- ST-C1 (API Android): không có dòng `ANDROID` trong 42 dòng 2.4 nên không có gì để kiểm; quyền `INTERNET` / `ACCESS_NETWORK_STATE` thuộc `ScriptGenClient` / `NetworkMonitor` (PRM-01, PRM-02) và không đổi.
- Hilt scope của ba Domain / ViewModel và module Gradle chi tiết: SAD không ghi, ST-A15 chỉ kiểm tên, package, layer, Component ID với registry.
