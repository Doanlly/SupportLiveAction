# Dynamic Design Review — LD_SWE2_SAD_TextMatcher.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_TextMatcher.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_TextMatcher_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/TextMatcher_QA_Log.md (32 assumptions A-F05-101..132, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_TextMatcher_static_review_20261217.md (6 finding F01 .. F06) + ../../docs/REVIEW/LD_SWE2_SAD_TextMatcher/static/ (DT-00 .. DT-13) |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_TextMatcher/dynamic/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 1 | 0 | 0 | 1 |
| Medium | 0 | 1 | 1 | 1 | 3 |
| Cosmetic | 1 | 0 | 0 | 0 | 1 |
| Tổng | 1 | 2 | 1 | 1 | 5 |

3.1 của TextMatcher đủ và nhất quán nội bộ: 51 scenario SRS đều có ma trận đã điền và T-SEQ cùng ID, không placeholder; `verify_sequence` không còn gì để báo, DD-04 không có dòng `ARW-` nào; mọi lời gọi giữa hai component đều có message ngược lại trong T-SEQ. Vì module không giữ state (A-F05-117) và `ForbiddenIndex` / `AlignCursor` bất biến, không có race bộ nhớ nào giữa `matcher` và Default (DD-07). Các vấn đề thật nằm ở chỗ F05 nối với function khác.

Vấn đề nặng nhất (F01, Serious / Confirm): SCN-018 giả định chỉ mục "Ready trước LIVE" (SRS AC 2), nhưng SAD F10 ghi LIVE và start ASR rồi mới gọi `GuardianEngine.arm`, và F08 đặt trigger của `arm` là "session enters LIVE": đường LIVE có khoảng không có chỉ mục. Ba điểm Medium: không step nào thả chỉ mục ở ENDED dù SRS đòi (F02); chỉ SCN-039 và SCN-047 có step validate của `resolve` (F03); nhánh NO_SCRIPT / `AlignCursor.NONE` chưa có bên nhận ở F07 (F04). Một điểm Cosmetic: số âm tiết trong ví dụ SCN-050 (F05).

## Đã báo ở static review

- F01 (static, `RulesQuery` ở module lá `matcher` dùng `Platform`, `SessionType`, `Plan` chưa rõ module chứa) — ảnh hưởng 30 step / 15 sequence (STP-0150 … STP-0151, STP-0171 … STP-0172, STP-0375 … STP-0376, STP-0392 … STP-0393, STP-0404 … STP-0405, STP-0416 … STP-0417, STP-0431 … STP-0432, STP-0444 … STP-0445, STP-0456 … STP-0457, STP-0468 … STP-0469, STP-0482 … STP-0483, STP-0494 … STP-0495, STP-0509 … STP-0510, STP-0533 … STP-0534, STP-0545 … STP-0546; SEQ-18, SEQ-19, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-51, SEQ-52)
- F02 (static, bên gọi `resolve` đọc `.value` của gói và từ khóa riêng khi có thể còn là giá trị khởi tạo) — ảnh hưởng 60 step / 15 sequence (STP-0146 … STP-0149, STP-0167 … STP-0170, STP-0371 … STP-0374, STP-0388 … STP-0391, STP-0400 … STP-0403, STP-0412 … STP-0415, STP-0427 … STP-0430, STP-0440 … STP-0443, STP-0452 … STP-0455, STP-0464 … STP-0467, STP-0478 … STP-0481, STP-0490 … STP-0493, STP-0505 … STP-0508, STP-0529 … STP-0532, STP-0541 … STP-0544; SEQ-18, SEQ-19, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-51, SEQ-52)
- F03 (static, `java.text.Normalizer` và `@Module` Hilt không có trong khai báo phụ thuộc) — ảnh hưởng 1 step / 1 sequence (STP-0001; SEQ-01)
- F05 (static, danh sách bên gọi ở 2.2.2, 2.3, 2.4, 3.1, 3.3 lệch các SAD viết sau) — ảnh hưởng 134 step / 19 sequence (STP-0136 … STP-0137, STP-0144 … STP-0153, STP-0161 … STP-0162, STP-0165 … STP-0174, STP-0184 … STP-0185, STP-0194 … STP-0195, STP-0204 … STP-0205, STP-0369 … STP-0376, STP-0386 … STP-0393, STP-0398 … STP-0405, STP-0410 … STP-0417, STP-0425 … STP-0432, STP-0438 … STP-0445, STP-0450 … STP-0457, STP-0462 … STP-0469, STP-0476 … STP-0483, STP-0488 … STP-0495, STP-0503 … STP-0510, STP-0527 … STP-0534, STP-0539 … STP-0546; SEQ-17, SEQ-18, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-51, SEQ-52)
- F06 (static, `Plan = PRO` không có trong kiểu `Plan` dùng chung) — ảnh hưởng 30 step / 15 sequence (STP-0150 … STP-0151, STP-0171 … STP-0172, STP-0375 … STP-0376, STP-0392 … STP-0393, STP-0404 … STP-0405, STP-0416 … STP-0417, STP-0431 … STP-0432, STP-0444 … STP-0445, STP-0456 … STP-0457, STP-0468 … STP-0469, STP-0482 … STP-0483, STP-0494 … STP-0495, STP-0509 … STP-0510, STP-0533 … STP-0534, STP-0545 … STP-0546; SEQ-18, SEQ-19, SEQ-39, SEQ-40, SEQ-41, SEQ-42, SEQ-43, SEQ-44, SEQ-45, SEQ-46, SEQ-47, SEQ-48, SEQ-49, SEQ-51, SEQ-52)
- F04 (static, hợp đồng hành vi và bộ vector kiểm dùng chung với bộ lọc server FR-AI-003 chưa có chủ) — không gắn step nào của 3.1

### Kiểm các việc static chuyển sang (bằng step / sequence của 3.1)

| Việc static chuyển sang | Kết quả kiểm ở 3.1 | Xử lý |
|---|---|---|
| REL-06, REL-18 .. REL-20 (`PreCheckService` → `EffectiveRulesResolver`, `DictionaryStore`, `EntitlementRepository`, `PersonalKeywordStore`) không có step | Xác nhận: không dòng DD-02 nào mang các `REL-` này, cột "3.1" của DT-12 ghi 0 scenario. Bốn scenario của `PreCheckService` (SCN-004 `LD_TextNormalize_UC_001_SC_ALTERNATE_002`, SCN-006 `LD_TextNormalize_UC_001_SC_EDGE_002`, SCN-013 `LD_PhraseMatch_UC_001_SC_ALTERNATE_006`, SCN-017 `LD_PhraseMatch_UC_001_SC_EXCEPTION_001`) bắt đầu từ Input State "rule index Ready" (hoặc NotReady) do `PreCheckService` giữ, không step nào dựng nó. Đường dựng chỉ mục duy nhất của 3.1 là SCN-018 và SCN-019, và là của `GuardianEngine`. Chỉ mục của PreCheck thật do F04 `RuleIndexHolder.ensure` dựng (SAD F04 2.4 #22 `Matcher.buildIndex` do `RuleIndexHolder` gọi, L433; `RuleIndexHolder.ensure` chờ bản dựng mà "open" đã khởi động, L1271) | Khẳng định static F05; không finding mới (DD2). Chi tiết bổ sung: nhánh NOT_READY của SCN-017 không có bên gọi ở F04 (SAD F04 không có `NOT_READY`, chờ bằng `ensure`) |
| F07 không dùng `AlignResult.status` và `AlignCursor.NONE` | Xác nhận: SAD F07 không có `status`, `movedBy`, `usedAsrSyllables`, `NO_SCRIPT`, `NONE` (0 kết quả); F07 dùng cờ `scriptFinished` (L475, L478, L699, L818) và con trỏ trả về. NOT_ALIGNED và SCRIPT_FINISHED vẫn chạy đúng vì con trỏ trả về không đổi và cờ `scriptFinished` còn đó (SCN-026, SCN-029 .. SCN-031, SCN-033, SCN-038: "Keep the pointer"). Lỗ hổng thật chỉ là NO_SCRIPT với `AlignCursor.NONE` = (-1, 0) | Finding F04 (Medium, Question) |
| Caller của `LD_PhraseMatch_UC_001_SC_EXCEPTION_001` (SRS nói S09, SAD dùng `PreCheckService`) | SCN-017 step 1 (STP-0135, T-SEQ `LD_PhraseMatch_UC_001_SQ_011` #1): System → `PreCheckService` (Trigger: System, `thread=AppDispatchers.default`); S09 không là participant (DD-01). SAD F04: S09 là checklist do F10 sở hữu, việc quét xảy ra ở S07 do `ScriptScanner` sau `RuleIndexHolder.ensure` | Khẳng định static F05 (bên gọi sai: ScriptScanner, không phải PreCheckService; `indexStatus` chỉ ScriptScanner dùng). "In.UI = S09" của SRS F05 không khớp nơi quét thật (S07): ghi cho điều phối, thuộc SWE.1, không lập finding ở SAD |
| Bên gọi `resolve` đọc `.value` của `EntitlementRepository.current` và `PersonalKeywordStore.current` không chờ giá trị thật | Xác nhận bằng step: ở mọi sequence có `resolve` (SEQ-18, SEQ-19, SEQ-39 .. SEQ-49, SEQ-51, SEQ-52) hai lời gọi `current()` là `sync` trả `StateFlow`, step kế tiếp dùng ngay giá trị; không step nào chờ phần tử đầu tiên thật hay đăng ký collector (DD-02: 60 step gắn static F02; DD-05 STM-10 .. STM-12). SCN-051 (`LD_EffectiveRules_UC_002_SC_EDGE_001`, STP-0532, STP-0536) "danh sách rỗng" không phân biệt rỗng thật với chưa nạp. Đường rủi ro cao nhất không có trong static: luồng "Resume the session from the checkpoint" của F10 (L3265) gọi `GuardianEngine.arm` ngay sau khởi động nguội, và `arm` đọc gói ở F08 2.1.6 (L590), trong khi F13 giữ `current = Free` đến lần xác định đầu (SAD F13 L642) | Khẳng định và mở rộng phạm vi static F02; không finding mới (DD2) |
| `align` chạy tuần tự trên một luồng matcher (3.3) so với F07 gọi trên Default | Xác nhận: 13 T-SEQ có `ScriptAligner.align` (SEQ-03 và SEQ-23 .. SEQ-34) ghi trigger `thread=AppDispatchers.matcher` ở message 1; SEQ-35 và SEQ-36 (`ScriptAligner.step`) ghi trigger `thread=Main` rồi "not main-safe, called on AppDispatchers.matcher" mà không có step chuyển luồng (SEQ-37, SEQ-38 không ghi luồng). F07 gọi `align` và `step` trên `Dispatchers.Default` (SAD F07 L640, L1560; A-F07-122), có chủ ý. Không có race: `TextNormalizer`, `ScriptAligner`, `Matcher` không giữ state, `ForbiddenIndex` và `AlignCursor` bất biến (DD-07 CNC-01, CNC-05) | Khẳng định static F05 (mục 6): sai ở mô tả 3.3 (L2514), không sai về kết quả; không finding mới |

## E. Scenario coverage

### F05 — Số âm tiết trong ví dụ của SCN-050 sai

Dữ liệu: SCN-050, STP-0522, SEQ-50

```text
Severity: Cosmetic
Type: Defect
Description: [SD-E3] Step normalize của SCN-050 ghi "10 syllables" cho câu "Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!", câu này có 11 âm tiết.
  Chi tiết: Ma trận ghi "Return 10 syllables with character ranges" và T-SEQ ghi "10 syllables with ranges on the original text". Đếm âm tiết của chuỗi SRS: Ghé, Shop, Hoa, Mai, nhé, hàng, này, trị, dứt, điểm, luôn = 11. Các vị trí ký tự 4 đến 16 ("Shop Hoa Mai") và 31 đến 43 ("trị dứt điểm") đúng với chuỗi, nên chỉ con số âm tiết sai. SRS của scenario không nêu số âm tiết.
  Vị trí: 3.1.9.2.2 ma trận của LD_EffectiveRules_UC_002_SC_ALTERNATE_002, STP-0522 (L2381); T-SEQ LD_EffectiveRules_UC_002_SQ_003 #1.1.1 (L2398).
  Bằng chứng: SRS LD_EffectiveRules_UC_002_SC_ALTERNATE_002 When (L1725) cho chuỗi nguyên văn; đếm âm tiết theo A-F05-106 (tách theo khoảng trắng và dấu câu).
  Hậu quả runtime: người viết test từ SAD lấy 10 làm giá trị kỳ vọng sẽ có test sai; thuật toán không đổi.
Suggestion: Sửa "10" thành "11" ở STP-0522 và ở #1.1.1 của LD_EffectiveRules_UC_002_SQ_003.
```

Các viewpoint khác của nhóm E: SD-E1: 51 / 51 scenario SRS có ma trận đã điền và T-SEQ cùng ID (DD-01, không placeholder; ba ID `LD_DictSync_…` / `LD_PersonalKeywords_…` trong SRS là Dependency của function khác). SD-E2: Given ↔ Input State, When ↔ step 1, Then ↔ Output State khớp ở 52 hàng DD-01; các chênh lệch còn lại là SAD nêu thêm chi tiết (ví dụ Plan = PRO, từ khóa riêng rỗng, nhánh READY của SCN-017) hoặc cách chia giữa các step, không làm thiếu Then nào. SD-E3: INIT (`LD_TextMatcher_INIT_SQ_001`) tạo và hủy 5 singleton, không có collector hay listener ở F05; việc đăng ký collector ASR / listener chạm / phím media ở step 1 của các scenario Voice, Touch, MediaKey thuộc INIT của F07 và F08.

## F. Step realization

Không có finding riêng. Đã xét 553 step (DD-02): owner khớp DT-08 / DT-09 (không có step nào của Domain gọi Android; `java.text.Normalizer` đã báo static F03); mọi interface ở step là một dòng 2.4; chiều Provider / Consumer đúng; kết quả `sync` về ở cột `Args → Return`; D4 (không mạng trên đường LIVE), D6 (BR-004: SCN-002 STP-0017 "text not stored") giữ. 406 step "Đúng", 134 step đã báo static F05, 60 step đã báo static F02, 30 step đã báo static F01 và F06, 1 step đã báo static F03 (một step có thể thuộc nhiều finding static).

## G. Sequence (T-SEQ)

Không có finding riêng. 52 `SEQ-` khớp ma trận (participant, thứ tự message, `Kind`, `Args → Return`); DD-04 không có `ARW-` nào (không message thiếu hay thừa, không `Args → Return` lệch 2.4, fragment cân). Không T-SEQ nào dùng `ref`, nên các Dependency (State / Data) của SRS chỉ thể hiện bằng Input State (ví dụ Input State của SCN-048 .. SCN-052 nêu "snapshot v12" và quy tắc đã tính mà không dẫn chiếu scenario tạo ra chúng); đã xét và không coi là lỗi vì Input State của từng T-SEQ tự khai đủ giá trị cần.

## H. Tương tác giữa các scenario

### F01 — Chỉ mục Ready trước LIVE (SRS) không khớp trình tự arm của F10 và F08

Dữ liệu: SCN-018, SCN-019, STP-0143, STP-0161, STP-0162, STP-0163, STP-0164, SEQ-18, SEQ-19, STM-13, TRX-02, TRX-08, CNC-02, SGR-04

```text
Severity: Serious
Type: Confirm
Description: [SD-H1] SCN-018 giả định `GuardianEngine.arm` dựng chỉ mục khi phiên vào PRECHECK, Ready trước LIVE; SAD F10 và F08 gọi `arm` sau khi đã ghi và phát LIVE và đã start ASR.
  Chi tiết: (1) F05: T-SEQ LD_PhraseMatch_UC_002_SQ_001 #1 (STP-0143) "session enters PRECHECK; arm the engine ... the index must be Ready before LIVE", #1.6 (STP-0161, STP-0162) `Matcher.indexStatus` "confirms READY before the state changes to LIVE"; 3.2 hàng "Index not ready" ghi "the caller does not start LIVE (A-F05-101)". SRS LD_PhraseMatch_UC_002_SC_MAIN_001 Then: "set the rule index state to Ready before the session state changes to LIVE"; AC 2: "Ready before the session state changes to LIVE (0 lookups served in LIVE with a rule index that is not ready)". (2) F10: sequence "Enter LIVE after the checklist passes" của 3.1 ghi theo thứ tự `AsrEngine.start` (1.1.4.10, L2204), `SessionRepository.updatePhase` PRECHECK → LIVE (1.1.4.11, L2205), publish LIVE (1.1.4.12, L2206), rồi `GuardianEngine.arm` (1.1.4.13, L2207); luồng "Resume the session from the checkpoint" cũng gọi `arm` sau `ref` tới sequence đó (L3265). (3) F08: INIT sequence hàng 2 "session enters LIVE" (L583) → 2.1 `GuardianEngine.arm` (L584) → 2.1.7 `resolve` (L591) → 2.1.9 `Matcher.buildIndex` (L593) → 2.1.14 đăng ký collector `AsrEngine.partials` (L600); 2.4 #1 "Arm the Guardian when the session enters LIVE: load the rules, build the index, register collectors" (L441), R-01 (L150). Riêng 3.4 hàng 3 của F08 lại ghi "the build runs before LIVE (A-F08-141)" (L2039), tự mâu thuẫn với T-SEQ của nó. F08 không gọi `Matcher.indexStatus` (đã báo static F05).
  Vị trí: 3.1.4.1.1.1 step 1 (STP-0143, L1056) và step 5 (STP-0161 .. STP-0163, L1068 .. L1069) của LD_PhraseMatch_UC_002_SC_MAIN_001; 3.2 hàng "Index not ready" (L2499); SCN-019 STP-0164.
  Bằng chứng: SRS LD_PhraseMatch_UC_002_SC_MAIN_001 Then và AC 2 (L722, L731); QA Log A-F05-101, A-F05-120 ("dựng ≤ 1 s", chưa đo); SAD F10 (L2204 .. L2207, L3265); SAD F08 (L150, L441, L583 .. L600, L2039).
  Hậu quả runtime: từ lúc ASR chạy đến khi `arm` xong (đọc cấu hình, tính luật, dựng chỉ mục; ngân sách 1 s cho 300 mục), GuardianEngine chưa có chỉ mục và chưa đăng ký collector: partial tới trong khoảng đó bị rơi hoặc xử lý muộn (tùy bộ đệm của `AsrEngine.partials`, SP-01 chỉ ghi `Flow<AsrPartial>`), và nếu gọi `findForbidden` trên chỉ mục NotReady thì trả danh sách rỗng, không báo lỗi (A-F05-101). Cụm cấm (kể cả severity 3) nói trong khoảng đó không được cảnh báo, trái AC 2 của SRS.
Suggestion: Hỏi tác giả F05, F08, F10 (quyết một lần). Nhánh A (theo SRS): F10 gọi `GuardianEngine.arm` và chờ `Result` trước `SessionRepository.updatePhase(LIVE)` và trước `AsrEngine.start`, `arm` lỗi thì không vào LIVE; F08 sửa trigger của hàng 2 INIT từ "session enters LIVE" thành bước của PRECHECK; F05 giữ SCN-018 và STP-0161. Nhánh B (arm ở LIVE): đổi AC 2 của SRS thành "partial tới trước khi chỉ mục sẵn sàng được giữ lại và quét khi Ready", F10 / F08 thêm đệm partial (hoặc đăng ký collector trước khi dựng chỉ mục) và F05 sửa SCN-018 step 1 thành "session enters LIVE".
```

### F02 — Không step nào thả `ForbiddenIndex` của GuardianEngine khi phiên ENDED

Dữ liệu: SCN-001, SCN-018, STP-0006, STP-0007, STP-0008, STP-0009, STP-0010, STP-0163, STM-04, TRX-12, LFC-02, SGR-07

```text
Severity: Medium
Type: Confirm
Description: [SD-H4] SRS đòi chỉ mục thả ở ENDED và 3.2 / 3.4 ghi "released at ENDED", nhưng 3.1 không có step thả, và `GuardianEngine.disarm` của F08 chỉ huỷ collector.
  Chi tiết: SRS LD_NFR_RESOURCE_151 AC 2: "The rule index of a session shall be released when the session state becomes ENDED (0 rule indexes of earlier sessions retained)". SAD F05: 3.2 hàng "Index released" (L2501) và 3.4 hàng 3 (L2525) ghi thả ở ENDED, giao cho bên gọi. 3.1: SCN-001 (INIT) chỉ hủy 5 singleton "with the process" (STP-0006 .. STP-0010); SCN-018 STP-0163 giao `GuardianEngine` giữ chỉ mục và không có step thả. SAD F08: `GuardianEngine.disarm` (2.4 #2, L442; T-SEQ rows 3 .. 3.1.2, L604 .. L607) chỉ huỷ collector partials / finals và collector state, Output State "Disarmed"; Phía F04 có `RuleIndexHolder.release` khi đóng S07 (SAD F04 L426, L543), nên chỉ phía F08 thiếu.
  Vị trí: 3.1.1 STP-0006 .. STP-0010; 3.1.4.1.1.1 step 5 STP-0163 (L1069); 3.2 (L2501); 3.4 hàng 3 (L2525); SAD F08 L604 .. L607.
  Bằng chứng: SRS LD_NFR_RESOURCE_151 AC 2 (L1869); SAD F05 3.2 hàng "Index released" (Entry: "S07 is closed for the index of F04"; chỉ F04 có bước thả); SAD F04 L426, L543.
  Hậu quả runtime: nếu `GuardianEngine` là singleton Hilt giữ tham chiếu `ForbiddenIndex` sau ENDED, bộ nhớ của chỉ mục phiên cũ (khoảng 3 MB cho 300 mục, tới 10 MB cho 1.500 mục, A-F05-120) nằm lại đến lần `arm` kế tiếp: trái "0 rule indexes of earlier sessions retained". Không gây crash.
Suggestion: Hỏi tác giả F08: `disarm` có đặt tham chiếu chỉ mục về placeholder hay null không, hay chỉ mục nằm trong scope hủy theo phiên? Nếu có: thêm một dòng vào T-SEQ của F08 ở 3.1 và F05 ghi A-F05-nnn rằng việc thả thuộc F08. Nếu không: thêm bước thả vào `disarm`; F05 thêm một dòng "bên gọi thả tham chiếu" ở Exit của 3.1.1 hoặc ở SCN-018.
```

### F03 — Chỉ SCN-039 và SCN-047 có step validate dòng từ điển của `resolve`

Dữ liệu: SCN-039, SCN-040, SCN-041, SCN-042, SCN-043, SCN-044, SCN-045, SCN-046, SCN-047, STP-0377, STP-0392, STP-0404, STP-0416, STP-0431, STP-0444, STP-0456, STP-0468, STP-0484

```text
Severity: Medium
Type: Request
Description: [SD-H5] Bảy scenario SCN-040 .. SCN-046 gọi `resolve` và SRS đều ghi "excluded invalid rows 0", nhưng chỉ SCN-039 và SCN-047 có step validate dòng; Output State của bảy scenario không nêu số dòng bị loại.
  Chi tiết: A-F05-112 chốt thứ tự `resolve`: "kiểm hợp lệ và đếm dòng sai" là bước đầu, rồi mới lọc. LD_EffectiveRules_UC_001_SC_MAIN_001 có step "Validate the 6 term rows and 3 mandatory rows; all are valid" (STP-0377; T-SEQ LD_EffectiveRules_UC_001_SQ_001 #1.4.1, L1928) và Output State "0 invalid rows" (L1912); LD_EffectiveRules_UC_001_SC_EXCEPTION_001 có "Validate each row" (STP-0484; T-SEQ LD_EffectiveRules_UC_001_SQ_009 #1.4.1, L2261). Bảy scenario còn lại, cùng gọi `resolve` ở STP-0392, STP-0404, STP-0416, STP-0431, STP-0444, STP-0456, STP-0468, đi thẳng từ lời gọi sang bước lọc và không nêu validate. SRS Out.Data của cả bảy ghi "excluded invalid rows 0" (L1422, L1452, L1482, L1512, L1543, L1573, L1603).
  Vị trí: ma trận và T-SEQ của LD_EffectiveRules_UC_001_SC_ALTERNATE_001, LD_EffectiveRules_UC_001_SC_ALTERNATE_002, LD_EffectiveRules_UC_001_SC_ALTERNATE_003, LD_EffectiveRules_UC_001_SC_ALTERNATE_004, LD_EffectiveRules_UC_001_SC_EDGE_001, LD_EffectiveRules_UC_001_SC_EDGE_002, LD_EffectiveRules_UC_001_SC_EDGE_003 (3.1.8.2 .. 3.1.8.3).
  Bằng chứng: QA Log A-F05-112; SRS Out.Data của bảy scenario nêu trên; SAD 3.1.8 (L1912, L1928, L2261).
  Hậu quả runtime: người hiện thực theo từng scenario có thể chỉ validate khi dữ liệu sai, và người viết test không có step để đối chiếu giá trị "0"; hành vi `excludedInvalidRows = 0` ở đường thường không được thiết kế.
Suggestion: Thêm vào mỗi scenario một step internal "Validate the rows; all are valid" như STP-0377 và nêu `excludedInvalidRows = 0` ở Output State, hoặc ghi một câu ở 3.1.8 (hay A-F05-112) rằng validate là phần chung của mọi lời gọi `resolve` để bảy scenario kế thừa.
```

### F04 — NO_SCRIPT, `AlignCursor.NONE` và `AlignResult.status` chưa có bên nhận ở F07

Dữ liệu: SCN-034, STP-0339, STP-0340, STP-0341, SEQ-34, STM-07, TRX-03

```text
Severity: Medium
Type: Question
Description: [SD-H7] SCN-034 giả định F07 đọc `AlignResult.status` và coi `AlignCursor.NONE` (-1, 0) là "không có con trỏ"; SAD F07 không có nhánh script rỗng và không nhắc `status` hay `NONE`.
  Chi tiết: SCN-034 (LD_ScriptAlign_UC_001_SC_EXCEPTION_001, T-SEQ LD_ScriptAlign_UC_001_SQ_012): STP-0340 `ScriptAligner` trả NO_SCRIPT, cursor NONE, score 0.0; STP-0341 `TeleprompterEngine` "Receive NO_SCRIPT: hold no pointer and show no reading position; the session stays LIVE" (L1706 .. L1708, L1722). A-F05-108 ghi "F07 đọc `status` thay vì đoán từ điểm"; A-F05-109 ghi "F07 coi `sentenceIndex = -1` là không có con trỏ" và Q-des-F05-02 (Open) chờ F07 xác nhận. SAD F07: không có `AlignResult.status`, `movedBy`, `usedAsrSyllables`, `NO_SCRIPT` hay `NONE`; F07 dùng cờ `scriptFinished` (`TeleprompterStatus`, `TeleprompterUiState`, L475, L478) và `TeleprompterUiState.currentIndex: Int`; F07 không có sequence nào cho kịch bản 0 câu.
  Vị trí: 3.1.6 LD_ScriptAlign_UC_001_SC_EXCEPTION_001 (STP-0336 .. STP-0341); 3.2 hàng "No script" (L2504); 2.4.1 hàng `AlignCursor` và `AlignResult`.
  Bằng chứng: QA Log A-F05-108, A-F05-109, Q-des-F05-02 (Open); SAD F07 (L475, L478, L701, L820; F07 gọi `align` và `step` ở L640, L1560 mà không nêu `status`); SRS LD_ScriptAlign_UC_001_SC_EXCEPTION_001 (L1212 trở đi) và câu "kịch bản rỗng đã xử lý ở LD_ScriptAlign_UC_001_SC_EXCEPTION_001" (L1360).
  Hậu quả runtime: nếu kịch bản 0 câu đến được LIVE (SRS coi là có thể), F07 lưu con trỏ (-1, 0) và publish `currentIndex = -1`; pane có thể truy cập `sentences[-1]` (IndexOutOfBounds trong Compose) hoặc, nếu F07 / F10 lưu con trỏ, ghi checkpoint chứa chỉ số -1. Nếu không đến được LIVE thì nhánh NO_SCRIPT là chết nhưng 3.2 vẫn mô tả như một chế độ.
Suggestion: Hỏi tác giả F05 và F07. (a) F07 hoặc F10 có chặn kịch bản 0 câu trước LIVE (ví dụ `TeleprompterEngine.start` trả lỗi)? Nếu có: ghi vào 3.2 hàng "No script" rằng bên gọi không bao giờ thấy NO_SCRIPT và đóng Q-des-F05-02. (b) Nếu không chặn: F07 thêm nhánh "kịch bản 0 câu: không gọi `align`, ẩn con trỏ, `scriptFinished = false`" hoặc đọc `status`, và F05 sửa A-F05-108 / A-F05-109 cho khớp việc F07 thật sự đọc gì.
```

## Không kiểm tra được

- Các con số hiệu năng (50 ms p95 mỗi lần gọi, dựng chỉ mục ≤ 1 s cho 300 mục, phần của 300 ms) — QA Log A-F05-119 và A-F05-120 ghi "CHƯA ĐO"; 3.1 không có step hay điểm đo cho 50 ms (chỉ ghi chú), không kiểm được bằng đọc SAD.
- Cách `AsrEngine.partials` xử lý partial khi chưa có collector (rơi hay đệm) — shared_ports SP-01 chỉ ghi `Flow<AsrPartial>`; quyết định mức ảnh hưởng thật của F01.
- Thuật toán chấm điểm căn chỉnh (A-F05-121: điểm 1 / 0,7 / -0,5, "best score" của một đoạn khớp), đọc số 0..999.999 và NFC / NFD bằng `java.text.Normalizer` — chỉ kiểm được bằng test.
- Phần bị cắt cụt ("…") của vài ô Then SRS và nhãn message trong các pack (nhiều nhất ở pack 4): chưa đối chiếu được phần bị cắt.
- F08 giữ `ForbiddenIndex` ở scope nào (có hủy theo phiên hay không) và F07 có chặn kịch bản 0 câu hay không: SAD không nêu; đã nêu thành Confirm / Question ở F02 và F04.
- Section 3.2 / 3.3 / 3.4 (nhóm I): ngoài phạm vi, chỉ dùng làm bằng chứng.

## Đã xét và không lập finding

- SEQ-18: `loop [300 terms]` đóng ở #1.5.1.1.2 trước #1.5.1.2 (insert vào trie) nên thân loop chỉ có normalize; ghi chú #1.5.1.1.2 ghi "one pass per term, variant and allowlist context" nên không đổi hiện thực.
- SEQ-01 và SEQ-19: thứ tự liệt kê component ở ma trận khác thứ tự message ở T-SEQ (STP-0002 / STP-0003; STP-0179 .. STP-0182): chỉ là cách trình bày (DD3).
- SCN-020: `Matcher.coverage` trả `ratio` 0.882 (phân số) trong khi SRS ghi 88.2%, và `covered = false` vì chưa đủ âm tiết (15 / 17): đúng theo A-F05-105; ngưỡng 80% do `GuardianEngine` áp ở bước 1.2 của SEQ-20.
- SCN-017: bước chuyển NOT_READY → READY không có step: F04 thật không đi nhánh này (chờ bằng `RuleIndexHolder.ensure`), đã nằm trong static F05.
- Các ghi chú luồng của `resolve` chỉ có ở SEQ-39 (`Dispatchers.Default`) và "[pure]" ở SEQ-40 .. SEQ-47: không đổi hiện thực (3.3 đã nêu `resolve` chạy ở Default).
