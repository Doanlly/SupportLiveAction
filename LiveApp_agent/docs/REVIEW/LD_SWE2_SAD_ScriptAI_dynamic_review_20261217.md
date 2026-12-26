# Dynamic Design Review — LD_SWE2_SAD_ScriptAI.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_ScriptAI.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_ScriptAI_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/ScriptAI_QA_Log.md (33 assumption A-F03-101..133, các Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_ScriptAI/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_ScriptAI_static_review_20261217.md (bảng: ../../docs/REVIEW/LD_SWE2_SAD_ScriptAI/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 1 | 0 | 0 | 1 |
| Medium | 0 | 1 | 0 | 2 | 3 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 0 | 2 | 0 | 2 | 4 |

Phạm vi: 26 sequence (INIT `LD_ScriptAI_INIT_SQ_001` và 25 scenario của sáu use case LD_ScriptGeneration) đối chiếu 26 ma trận, 582 step (STP-0001 .. STP-0582), 94 dòng anomaly do 3 subagent trích từ 4 pack, 16 trạng thái (DD-05), 15 trigger (DD-06), 7 điểm đồng thời (DD-07), 10 vòng đời (DD-08), 10 cạnh màn hình (DD-09). Cả 25 scenario của SRS đều có sequence (DD-01); scenario placeholder không có. Kịch bản `ErrorShown → Idle` (dòng 7 của SM_SCRIPTAI_REQUEST) đã được static DT-01 TRN-09 xét là "Đúng", không đưa lại.

Có hai điểm đáng chú ý. Finding F01 (Serious): hai SAD F01 và F03 giả định mỗi bên làm nửa còn lại của cổng đăng nhập: T-SEQ của SAD F01 cho `Để sau` "call nothing" (L2394-L2398) và cho `Đăng nhập` luôn kết thúc ở `Navigate(route = sessions)` (L1680, L1749), trong khi F03 cần `GateCallback.onDismiss` để về `Idle` và cần quay lại `script_ai`. Finding F04 (Medium): F03 phát `ScriptRepository.savedEvents()` lúc S06 mở, nhưng F04 chỉ thu sự kiện khi S07 đang mở và `savedEvents()` không phát lại (A-SP-31). Hai finding Request (F02, F03) là chỉnh T-SEQ cho khớp ma trận và thêm `ref`.

Sáu điểm static chuyển sang đều đã kiểm bằng step / sequence ở mục dưới: bốn điểm (rời S06 lúc GENERATING, 401, đơn vị hạn mức, `AuthState.Authenticating`) giữ nguyên finding static; hai điểm (`GateCallback.onDismiss` và `sessionId` sau đăng nhập) có thêm bằng chứng phía F01 nên thành finding F01 của báo cáo này.

## Đã báo ở static review

- F01 (static) — `returnRoute` của cổng đăng nhập không mang `sessionId`, S06 mở lại sau đăng nhập không có phiên — ảnh hưởng 2 step / 1 sequence (STP-0268 … STP-0269; SEQ-10)
- F02 (static) — Rời S06 khi đang GENERATING huỷ yêu cầu ở máy khách trong khi máy chủ vẫn trừ hạn mức — ảnh hưởng 2 step / 1 sequence (STP-0006 … STP-0007; SEQ-01)
- F03 (static) — Hợp đồng EF ghi "JWT verification on" trong khi thiết kế trả `AUTH_INVALID` tự định nghĩa cho bốn kiểu JWT sai — ảnh hưởng 63 step / 13 sequence (STP-0024 … STP-0025, STP-0027 … STP-0029, STP-0071 … STP-0072, STP-0074 … STP-0076, STP-0118 … STP-0119, STP-0121 … STP-0123, STP-0171 … STP-0172, STP-0174, STP-0191 … STP-0192, STP-0194 … STP-0196, STP-0226 … STP-0227, STP-0229 … STP-0231, STP-0250 … STP-0251, STP-0253 … STP-0255, STP-0308 … STP-0309, STP-0311 … STP-0313, STP-0408 … STP-0409, STP-0411 … STP-0413, STP-0435 … STP-0436, STP-0438 … STP-0440, STP-0480 … STP-0481, STP-0483 … STP-0485, STP-0525 … STP-0526, STP-0528 … STP-0530, STP-0552 … STP-0553, STP-0555 … STP-0557; SEQ-02, SEQ-03, SEQ-04, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-13, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F04 (static) — `RuleResolver` và `DictionaryFilter` là bản engine thứ hai của BR-001 / BR-006 / BR-007, thiếu `plan` và `sponsored` của F05, bộ vector chung chưa có chủ — ảnh hưởng 38 step / 14 sequence (STP-0035, STP-0037, STP-0045 … STP-0046, STP-0082, STP-0084, STP-0092 … STP-0093, STP-0129, STP-0131, STP-0139 … STP-0140, STP-0202, STP-0205, STP-0278 … STP-0279, STP-0291 … STP-0292, STP-0319, STP-0321, STP-0341, STP-0343, STP-0350 … STP-0351, STP-0354 … STP-0355, STP-0358 … STP-0359, STP-0446, STP-0448, STP-0456 … STP-0457, STP-0491, STP-0493, STP-0501 … STP-0502, STP-0563, STP-0565; SEQ-02, SEQ-03, SEQ-04, SEQ-07, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-23, SEQ-24, SEQ-26)
- F05 (static) — Luật xác định gói Pro của `GenerationDb.planOf` không thống nhất giữa 2.4, QA Log, SAD F13 và SRS — ảnh hưởng 28 step / 13 sequence (STP-0032 … STP-0033, STP-0079 … STP-0080, STP-0126 … STP-0127, STP-0199 … STP-0200, STP-0316 … STP-0317, STP-0363 … STP-0364, STP-0369 … STP-0370, STP-0375 … STP-0376, STP-0378 … STP-0379, STP-0416 … STP-0417, STP-0443 … STP-0444, STP-0488 … STP-0489, STP-0533 … STP-0534, STP-0560 … STP-0561; SEQ-02, SEQ-03, SEQ-04, SEQ-07, SEQ-13, SEQ-18, SEQ-19, SEQ-20, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F06 (static) — Callback `GateCallback.onDismiss` → `GateDismissed` không có quan hệ 2.3, dòng 2.4 hay step 3.1 — ảnh hưởng 32 step / 15 sequence (STP-0011 … STP-0012, STP-0058 … STP-0059, STP-0105 … STP-0106, STP-0152 … STP-0153, STP-0159 … STP-0160, STP-0179 … STP-0180, STP-0214 … STP-0215, STP-0238 … STP-0239, STP-0263 … STP-0264, STP-0268 … STP-0269, STP-0296 … STP-0297, STP-0396 … STP-0397, STP-0424 … STP-0425, STP-0469 … STP-0470, STP-0514 … STP-0515, STP-0541 … STP-0542; SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-13, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F07 (static) — Đọc `.value` của `authState`, `isOnline`, `ownerId` khi bấm mà không nêu giá trị đầu và không xử lý `AuthState.Authenticating` — ảnh hưởng 64 step / 16 sequence (STP-0002, STP-0005, STP-0013 … STP-0015, STP-0018, STP-0022, STP-0060 … STP-0062, STP-0065, STP-0069, STP-0107 … STP-0109, STP-0112, STP-0116, STP-0154 … STP-0156, STP-0161 … STP-0163, STP-0165, STP-0169, STP-0181 … STP-0183, STP-0185, STP-0189, STP-0216 … STP-0218, STP-0220, STP-0224, STP-0240 … STP-0242, STP-0244, STP-0248, STP-0265 … STP-0266, STP-0298 … STP-0300, STP-0302, STP-0306, STP-0398 … STP-0400, STP-0402, STP-0406, STP-0426 … STP-0428, STP-0471 … STP-0473, STP-0516 … STP-0518, STP-0543 … STP-0545; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-13, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F08 (static) — 3.3 và A-F03-127 dùng `AppDispatchers.main` và Default, nhưng 2.3 / 2.4 / T-SEQ chỉ có `AppDispatchers.io()` — ảnh hưởng 26 step / 13 sequence (STP-0024, STP-0026, STP-0071, STP-0073, STP-0118, STP-0120, STP-0171, STP-0173, STP-0191, STP-0193, STP-0226, STP-0228, STP-0250, STP-0252, STP-0308, STP-0310, STP-0408, STP-0410, STP-0435, STP-0437, STP-0480, STP-0482, STP-0525, STP-0527, STP-0552, STP-0554; SEQ-02, SEQ-03, SEQ-04, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-13, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)
- F09 (static) — Origin `T.B.D Q-if-F03-03` của 2.4 #21 / #22 đã lỗi thời: F12 đã thiết kế hai hàm (`DESIGNED A-F12-111`) — ảnh hưởng 18 step / 9 sequence (STP-0035 … STP-0036, STP-0082 … STP-0083, STP-0129 … STP-0130, STP-0202 … STP-0203, STP-0319 … STP-0320, STP-0341 … STP-0342, STP-0446 … STP-0447, STP-0491 … STP-0492, STP-0563 … STP-0564; SEQ-02, SEQ-03, SEQ-04, SEQ-07, SEQ-13, SEQ-14, SEQ-23, SEQ-24, SEQ-26)
- F10 (static) — Hợp đồng `usage_quotas` / `GenerationDb` dùng số nguyên theo đơn vị ¼ lượt, cột `ai_scripts_used` là `numeric` theo lượt, không có quy tắc quy đổi — ảnh hưởng 86 step / 20 sequence (STP-0018, STP-0021, STP-0032 … STP-0034, STP-0049 … STP-0050, STP-0065, STP-0068, STP-0079 … STP-0081, STP-0096 … STP-0097, STP-0112, STP-0115, STP-0126 … STP-0128, STP-0143 … STP-0144, STP-0165, STP-0168, STP-0185, STP-0188, STP-0199 … STP-0201, STP-0220, STP-0223, STP-0244, STP-0247, STP-0293 … STP-0294, STP-0302, STP-0305, STP-0316 … STP-0318, STP-0339 … STP-0340, STP-0360 … STP-0361, STP-0366 … STP-0367, STP-0372 … STP-0373, STP-0375 … STP-0382, STP-0384 … STP-0388, STP-0390 … STP-0394, STP-0402, STP-0405, STP-0416 … STP-0418, STP-0443 … STP-0445, STP-0460 … STP-0461, STP-0488 … STP-0490, STP-0505 … STP-0506, STP-0533 … STP-0535, STP-0560 … STP-0562; SEQ-02, SEQ-03, SEQ-04, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-12, SEQ-13, SEQ-14, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26)

### Sáu điểm static chuyển sang: kết quả kiểm bằng step / sequence của 3.1

Các điểm dưới đây không thành finding dynamic riêng (trừ hai điểm gộp vào F01); chỉ ghi điều 3.1 cho thấy thêm so với static.

- Rời S06 lúc GENERATING (static F02). INIT `LD_ScriptAI_INIT_SQ_001` bước 2 (#2, #2.1, L481-L485; STP-0006, STP-0007) là lối rời duy nhất và "Clear the ViewModel"; không sequence nào có dòng "rời S06" khi Request state = Generating (TRX-12, SGR-10, CNC-04). Chuỗi lỗi rộng hơn hai step static nêu: năm sequence có cả `GenerationDb.chargeUsage` ở máy chủ rồi bước lưu của client sau đó: `LD_ScriptGeneration_UC_001_SQ_001` (`chargeUsage` #1.1.4.7.3.15 L567, rồi `ScriptEditor.saveNew` #1.1.4.9 L570; STP-0050, STP-0053), `LD_ScriptGeneration_UC_001_SQ_002` (L650, L653), `LD_ScriptGeneration_UC_001_SQ_003` (L731, L734), `LD_ScriptGeneration_UC_006_SQ_001` (`chargeUsage` #1.1.4.5.3.15 L1685, rồi `ScriptEditor.saveBlock` #1.1.4.7 L1688), `LD_ScriptGeneration_UC_006_SQ_002` (L1768, L1771). Khối 0,25 lượt của hai sequence `LD_ScriptGeneration_UC_006_SQ_001` và `LD_ScriptGeneration_UC_006_SQ_002` cũng bị mất theo cùng cách. Giữ nguyên finding static F02, khi chọn hướng sửa phải áp cho cả năm sequence.
- `SignInGateDialog.host("script_ai", callback)` mất `sessionId` (static F01). `LD_ScriptGeneration_UC_001_SQ_009` dừng ở #1.1.2.1.1 `SignInGateDialog.host(returnRoute, callback)` (L1042; STP-0268, STP-0269) với Note `returnRoute = script_ai`; không có step nào sau cổng. Đối chiếu SAD F01 cho thêm một lớp mới (F01 sau đăng nhập luôn `Navigate(route = sessions)`), nên gộp vào finding F01 của báo cáo này.
- Xử lý 401 của cổng JWT so với `AUTH_INVALID` (static F03). `LD_ScriptGeneration_UC_001_SQ_007` chỉ mô hình hoá bước tự đặt `AUTH_INVALID` trong `generate-script` (#1.1.4.7.3.2, L949) sau `SupabaseAuth.verifyJwt` (#1.1.4.7.3.1, L948) và ánh xạ ở client (#1.1.4.7.4, L950); `AuthRepository.accessToken()` (#1.1.4.7.1, L945) chỉ trả "JWT of the signed-in user". Không có nhánh cho: cổng Supabase trả 401 trước khi vào hàm (thân không phải `AUTH_INVALID`), `accessToken()` trả `null`, token hết hạn lúc gửi. A-F03-119 chuyển việc làm mới token cho F01. Giữ nguyên finding static F03.
- Đơn vị hạn mức ¼ lượt (`Int`) so với cột `numeric` (static F10). Mọi step 3.1 dùng đơn vị `Int` kèm ghi chú số lượt: `usageOf(userId, period) → Int` "used 4 units" (L640), `chargeUsage(userId, period, costUnits, limitUnits)` "used + 4 <= 12" (L567), `LD_ScriptGeneration_UC_006_SQ_001` "charged 1 unit (0.25 script)" (L1685), Output ma trận "Used 5 units (1.25 script)" (L1645). Không step nào quy đổi đơn vị ↔ lượt hay ghi vào cột `ai_scripts_used`; `LD_ScriptGeneration_UC_006_SQ_002` #1.1.5.1 (L1777) ghi "usage now at the weekly limit" nhưng không step nào trước đó chuyển số dư tới `AiGenViewModel`. Giữ nguyên finding static F10.
- Thiếu nhánh `AuthState.Authenticating` (static F07). `AuthRepository.authState()` được đọc ở đầu mọi sequence có người dùng bấm (17 dòng) và note chỉ có `SignedIn(userId)` hoặc `Guest`; `Authenticating` chỉ có trong 2.4.1 (L376). TRX-05 (bấm lúc `Authenticating`) không có sequence. Giữ nguyên finding static F07.
- `GateCallback.onDismiss` không có step (static F06). `LD_ScriptGeneration_UC_001_SQ_009` không có step cho `Để sau` hay `Đăng nhập`; Output "Request state Idle, gate requested" (ma trận L1026) không bao giờ được đặt lại (STM-05). SAD F01 xác nhận phía F01 cũng không gọi callback: gộp vào finding F01.

## E. Scenario coverage

Không có finding riêng. Đã kiểm DD-01: 25 scenario của SRS và INIT (SCN-001 .. SCN-026) đều có cả ma trận lẫn sequence, mỗi sequence đúng một scenario, không có scenario placeholder; cột kết luận "Đủ (matrix + sequence)". Dòng 7 `ErrorShown → Idle` của SM_SCRIPTAI_REQUEST không có scenario riêng: static DT-01 TRN-09 đã xét "Đúng", không đưa lại. Các thiếu hụt liên quan (`Để sau`, rời S06 lúc GENERATING) đã nằm ở finding F01 và static F02, F06.

## F. Step realization

Không có finding riêng. Đã kiểm DD-02 (582 step: 269 "Đúng", các dòng còn lại mang "Đã báo static Fxx" hoặc finding dynamic) và DD-03 (270 dòng chuỗi trạng thái, STC-001 .. STC-270: 32 dòng khác "Đúng", gồm đơn vị `Int` ↔ lượt của `GenerationDb` đã báo static F10, thiếu step đặt lại cổng đã báo static F06 và finding F01, `PreCheckService` chưa có collector khi S06 mở ở finding F04). Phần chưa có ở static (thiếu step `Để sau` / `Đăng nhập`, `savedEvents` tới `PreCheckService`) nằm ở finding F01 và F04 của nhóm H.

## G. Sequence (T-SEQ)

### F02 — `Output:` và `Input States:` của T-SEQ lệch ô trạng thái của ma trận ở cả 26 sequence

Dữ liệu: SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, ARW-001 … ARW-099

```text
Severity: Medium
Type: Request
Description: [SD-G2] Ô `→ Output State` và `Input State` của ma trận có trạng thái mà T-SEQ không ghi bằng `Output:` / `Input States:`: 99 dòng (84 Output State, 15 Input States) ở 26 sequence.
  Chi tiết: Ví dụ SEQ-02 (`LD_ScriptGeneration_UC_001_SQ_001`, ma trận L525): có 9 Output State không có `Output:` trong T-SEQ (`AiGenScreen`, `AiScriptGenerator`, `GenerationDb` = `ai_scripts_used = 1`, `PreCheckService`, `ScriptEditor`, `ScriptGenClient`, `ScriptRepository` (hàng scripts / script_blocks), `SessionRepository`, `generate-script`); T-SEQ chỉ có `Output: AiGenViewModel` (#1.1.3 L540, #1.1.5 L576). SEQ-08 (`LD_ScriptGeneration_UC_001_SQ_007`): dòng `Input States:` (L929) ghi `GenerationDb` "No quota read or written" và `AiProvider` "Not called" nhưng ma trận (L912, L921) không có hai ô này, trong khi SRS EXCEPTION_004 ghi "server ai_scripts_used unchanged". Số dòng lệch theo sequence (Output State / Input States): SEQ-01 4/0, SEQ-02 9/0, SEQ-03 5/0, SEQ-04 5/0, SEQ-05 1/3, SEQ-06 3/1, SEQ-07 3/1, SEQ-08 2/2, SEQ-09 3/0, SEQ-10 1/4, SEQ-11 4/0, SEQ-12 5/0, SEQ-13 3/0, SEQ-14 4/0, SEQ-15 1/1, SEQ-16 1/1, SEQ-17 2/0, SEQ-18 2/0, SEQ-19 2/0, SEQ-20 2/0, SEQ-21 1/0, SEQ-22 3/1, SEQ-23 5/0, SEQ-24 5/0, SEQ-25 4/1, SEQ-26 4/0.
  Vị trí: 3.1 (mọi dòng `Sequence:`, danh sách ở DD-04); ví dụ L525 / L540 / L576 (SEQ-02), L912 / L921 / L929 (SEQ-08).
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_MAIN_001 Output Data (Pre-check notified 1 time; server ai_scripts_used increased by 1); SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_004 Output Data; bảng ARW-001 … ARW-099 ở DD-04.
  Hậu quả runtime: bước kiểm thử và phần sinh code từ T-SEQ đọc `Output:` / `Input States:` làm điểm kiểm; các trạng thái trên (hạn mức tăng 1 lượt, `PreCheckService` đã nhận sự kiện, dòng `scripts` / `script_blocks` đã ghi) không có điểm kiểm tương ứng nên có thể bị bỏ sót khi viết test, dù ma trận đã nêu.
Suggestion: Thêm `Output:` vào message làm đổi từng trạng thái (ví dụ `chargeUsage` → `Output: GenerationDb = ai_scripts_used 1`, `ScriptEditor.saveNew` → `Output: ScriptRepository = ...`) và căn lại `Input States:` theo ma trận. Việc mang tính cơ học, làm theo danh sách ARW-001 … ARW-099 của DD-04; có thể giao một lượt cho tác giả.
```

### F03 — Không sequence nào có `ref`: INIT không có Output lúc vào và sequence của use case thứ sáu giả định đầu ra của sequence đầu tiên mà không dẫn chiếu

Dữ liệu: SCN-001, SCN-023, SCN-024, SCN-025, SCN-026, SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-12, SEQ-13, SEQ-14, SEQ-15, SEQ-16, SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, STM-01, STM-03, STM-10

```text
Severity: Medium
Type: Request
Description: [SD-G3] Không có dòng `ref [...]` trong toàn SAD (DD-04 cột ref = "—"): các scenario dựa vào trạng thái do INIT hoặc scenario khác tạo ra mà T-SEQ không dẫn chiếu.
  Chi tiết: (1) INIT `LD_ScriptAI_INIT_SQ_001`: ma trận (L461-L464) và T-SEQ (L472-L485) chỉ có Output cho bước thoát ("Not displayed after exit", "Cleared on exit", "Collector dropped"), không có Output cho bước vào; 25 scenario còn lại bắt đầu với `AiGenScreen` đã hiện và các collector #1.1.1 .. #1.1.3 đã chạy, nhưng không sequence nào có `ref` tới INIT. (2) `LD_ScriptGeneration_UC_006_SQ_001` Input States (L1653): "Request state Shown", "Script with source ai and 5 blocks", "S06 shows the AI script" là đầu ra của `LD_ScriptGeneration_UC_001_SQ_001` (#1.1.5, L576; ma trận L525) nhưng không có `ref`; tương tự SEQ-24 .. SEQ-26. Khác mẫu thường gặp "ref [INIT] không nói bước": ở đây không có `ref` nào.
  Vị trí: 3.1 INIT (L461-L485); `LD_ScriptGeneration_UC_006_SQ_001` Input States (L1653); toàn bộ T-SEQ của 3.1.
  Bằng chứng: SRS LD_ScriptGeneration_UC_006_SC_MAIN_001 Input Data (Request state = Shown; S06 đang hiện kịch bản 5 block hook, body SP1, body SP2, urgency, outro); DD-05 (STM-01, STM-03, STM-10).
  Hậu quả runtime: người đọc T-SEQ của một scenario không biết trạng thái ban đầu đến từ đâu nên có thể dựng sai điều kiện đầu khi viết test; thay đổi INIT (ví dụ collector thứ tư) không kéo theo review các scenario phụ thuộc.
Suggestion: Thêm Output cho bước vào của INIT và `ref [LD_ScriptAI_INIT_SQ_001]` ở dòng đầu mỗi sequence của 25 scenario kèm Note `Step n` hoặc `Steps n to m` (cách làm có sẵn ở T-SEQ của SAD F01, L2359, như mẫu); thêm `ref [LD_ScriptGeneration_UC_001_SQ_001]` ở `LD_ScriptGeneration_UC_006_SQ_001`.
```

## H. Tương tác giữa các scenario

### F01 — `GateCallback.onDismiss` và `returnRoute` của cổng đăng nhập: SAD F01 không làm nửa mà SAD F03 giao cho F01

Dữ liệu: SCN-010, SEQ-10, STP-0263, STP-0264, STP-0265, STP-0266, STP-0267, STP-0268, STP-0269, STP-0270, STP-0271, STC-122, STC-123, STM-05, STM-06, TRX-04, TRX-06, SGR-03, SGR-04, SGR-05, LFC-08

```text
Severity: Serious
Type: Confirm
Description: [SD-H7] F03 cần F01 (a) gọi `GateCallback.onDismiss` khi `Để sau` để `showSignInGate` về false, và (b) đưa người dùng về `script_ai` sau đăng nhập; T-SEQ của SAD F01 không có cả hai.
  Chi tiết: Phía F03: `LD_ScriptGeneration_UC_001_SQ_009` (SCN-010) dừng ở #1.1.2.1.1 `SignInGateDialog.host(returnRoute, callback)` với `returnRoute = script_ai` (L1042); Output "Request state Idle, gate requested" (ma trận L1026, STM-05) không có step nào đặt lại; 3.2 GUEST_GATED (L1925) ghi `Để sau` "the callback sends `GateDismissed`" và `Đăng nhập` "F01 returns the app to the route `script_ai` (S06)"; A-F03-133. Phía F01: 2.4.1 của SAD F01 (L1373) định nghĩa `GateCallback.onDismiss` "called when the user taps `Để sau` or the gate closes", nhưng T-SEQ của SAD F01 cho `Để sau` (L2394-L2398, bước 2.1.1) "emit Dismiss and call nothing: neither the feature nor any service" và bước 4 chỉ đóng cổng; T-SEQ của SAD F01 cho `Đăng nhập` (L2429-L2434) chỉ `SignInService.rememberReturnRoute(route)` rồi `Navigate(route = login)`; sau đăng nhập T-SEQ của SAD F01 đọc `SignInService.takeReturnRoute()` (L1678, L1747) nhưng bước liền sau luôn dựng `Navigate(route = sessions)` (L1680, L1749; ma trận L1646, L1713). Chuỗi "script_ai" trong SAD F01 chỉ có ở các dòng của cổng (L2345, L2363, L2416, L2429-L2430), không có ở luồng sau đăng nhập.
  Vị trí: SAD F03 L1026, L1032-L1042 (STP-0263 … STP-0271), L1925, 2.4 #42 (L370); SAD F01 L1373, L1374, L1678-L1680, L1747-L1749, L2394-L2398, L2429-L2434.
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_EXCEPTION_006 Acceptance Criteria 3 (`Để sau`: cổng đóng, S06 còn hiện, Request state vẫn Idle) và Acceptance Criteria 4 (đăng nhập xong quay lại S06 với giọng đã chọn; phần này đang ở ⚠️ Q21, A-F03-022); A-F03-120, A-F03-133; A-SP-33 (chữ ký `host(returnRoute, callback)`).
  Hậu quả runtime: (a) `Để sau`: F01 đóng hộp thoại nhưng `showSignInGate` của `AiGenViewModel` vẫn true, nên cổng có thể được dựng lại khi S06 recompose (xoay màn hình, mở lại S06) và `Idle` không còn nhất quán với "gate requested"; (b) `Đăng nhập`: người dùng kết thúc ở `sessions` thay vì S06, không có `sessionId`, mất ngữ cảnh phiên và giọng đã chọn (STM-06) nếu S06 bị rời khỏi back stack khi mở S02. Chưa kiểm được cài đặt thật của F01, chỉ dựa trên T-SEQ.
Suggestion: Hỏi tác giả F01 và F03 (một lần qua điều phối, F13 dùng chung `host`): (a) `Để sau` có gọi `GateCallback.onDismiss` không; nếu có, thêm message vào T-SEQ của F01, nếu không thì sửa 2.4.1 của F01 và 3.2 của F03 để F03 tự đặt lại `showSignInGate`; (b) ai điều hướng về `script_ai` kèm `sessionId` sau đăng nhập: F01 đọc `takeReturnRoute()` rồi điều hướng theo route đó, hoặc F03 chặn bằng pop back stack về S06 thay vì `Navigate(route = sessions)`. Cả hai phía ghi cùng một quy ước.
```

### F04 — `ScriptRepository.savedEvents()` được F03 phát lúc S06 mở, nhưng `PreCheckService` chỉ thu sự kiện khi S07 mở và `savedEvents()` không phát lại

Dữ liệu: SCN-002, SCN-003, SCN-004, SCN-023, SCN-024, SEQ-02, SEQ-03, SEQ-04, SEQ-23, SEQ-24, STP-0054, STP-0055, STP-0101, STP-0102, STP-0148, STP-0149, STP-0465, STP-0466, STP-0510, STP-0511, STC-018, STC-019, STC-038, STC-054, STC-220, STC-221, STC-234, STM-16, CNC-06, LFC-09, TRX-15

```text
Severity: Medium
Type: Confirm
Description: [SD-H7] F03 ghi "ScriptRepository.savedEvents → PreCheckService" như một bước chắc chắn ngay lúc lưu, trong khi SAD F04 chỉ đăng ký collector khi S07 mở và `savedEvents()` không phát lại (A-SP-31).
  Chi tiết: Phía F03: `LD_ScriptGeneration_UC_001_SQ_001` #1.1.4.9.2.2 (L574; cùng mẫu ở L657, L738, và ở hai sequence `LD_ScriptGeneration_UC_006_SQ_001` L1691, `LD_ScriptGeneration_UC_006_SQ_002` L1774) phát `ScriptRepository.savedEvents()` tới `PreCheckService` khi người dùng đang ở S06; Input State của `PreCheckService` là "Idle" (ma trận L533), Output "Notified 1 time" (L525); 2.2 `PreCheckService` (L269) và 2.4 #14 (L342). Phía F04: Description của `PreCheckService` (SAD F04 L209-L210) "While S07 is open it collects `ScriptRepository.savedEvents`"; `PreCheckService.open` đăng ký collector (L536, L570-L571) và huỷ khi đóng (L578); T-SEQ của F04 cho kịch bản AI có Input State "S07 open" (L598-L600, L636). A-SP-31 ghi `savedEvents()` "không phát lại: F04 đọc kịch bản hiện tại qua `observeScript` khi mở panel".
  Vị trí: SAD F03 L525, L533, L574, L657, L738, L1691, L1774; SAD F04 L209-L210, L536, L570-L578, L598-L600, L636; A-SP-31.
  Bằng chứng: SRS LD_ScriptGeneration_UC_001_SC_MAIN_001 Then "The SW shall notify the on-device pre-check that a new script is stored" và Output Data "Pre-check notified 1 time" (cùng câu cho ALTERNATE_001, ALTERNATE_002); A-SP-12 (F04 chủ `PreCheckService`).
  Hậu quả runtime: kịch bản AI vừa lưu ở S06 khi S07 chưa mở: sự kiện không có collector, bị bỏ mà không báo (`savedEvents` không replay); "Pre-check notified 1 time" của SRS không xảy ra ở thời điểm lưu. F04 bù bằng cách quét khi mở S07 (SAD F04 L210), nên người dùng vẫn thấy kết quả khi mở S07, nhưng không có tín hiệu nào cho S06 và đoạn Then/Output của SRS không đúng như viết.
Suggestion: Chọn một (hỏi tác giả F03 và F04): (a) giữ thiết kế F04, đổi dòng và Output ở F03 thành "chỉ phát cho `PreCheckService` khi S07 đang mở; nếu không, F04 quét khi mở S07" và nhờ chủ SRS chỉnh Then / Output của scenario; hoặc (b) F04 đặt collector `savedEvents` ở phạm vi ứng dụng (không gắn vòng đời S07) để sự kiện lúc S06 mở vẫn tới `PreCheckService`.
```

## Không kiểm tra được

- Hành vi thật của cổng Supabase Edge Functions khi `verify_jwt` bật (mã và thân 401), nên điểm 401 chỉ đối chiếu với T-SEQ (static F03).
- Cài đặt thật của `SignInGateDialog` và `LoginViewModel` của F01: chỉ có T-SEQ của SAD F01; có thể F01 gọi `GateCallback.onDismiss` ở chỗ T-SEQ không vẽ (F01).
- Hành vi back stack Android khi mở S02 từ cổng và khi `AiGenViewModel` bị huỷ (INIT bước 2 ghi "ViewModel cleared"): chỉ suy ra từ T-SEQ.
- SD-G4 (quy ước cấm tên / dòng `internal`) ngoài phạm vi công cụ: dựa vào DT-12 và `verify_sequence`, không đọc từng dòng thêm.
- LD_NFR_PERFORMANCE_131 (mốc thời gian) không nằm trong pack; ngân sách thời gian chỉ lấy từ A-F03-128.
- Ô pack bị cắt "…": đã đối chiếu lại với dòng SAD tương ứng, không có thêm lỗi.
