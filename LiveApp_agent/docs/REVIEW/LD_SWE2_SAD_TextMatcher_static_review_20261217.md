# Static Design Review — LD_SWE2_SAD_TextMatcher.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_TextMatcher.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_TextMatcher_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/TextMatcher_QA_Log.md (32 assumptions A-F05-101..132, 7 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_TextMatcher/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 2 | 0 | 0 | 2 |
| Medium | 1 | 0 | 0 | 3 | 4 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 1 | 2 | 0 | 3 | 6 |

Static design của TextMatcher nhìn chung chặt: module `matcher` là lá thuần Kotlin, 12 component và 20 quan hệ của 2.1 khớp 2.3 hàng 1 đến 20 (không lệch From / To), 13 dòng 2.4 đều là `DESIGNED` và đều dùng ở 3.1, không có dòng `ANDROID`, mọi `A-SP-nn` / `A-F05-nnn` ở cột Origin đều có trong QA Log, tên và Component ID khớp registry. Kiểm vòng phụ thuộc theo gợi ý từ lượt F08: DFS trên đồ thị 2.1 và trên 2.3 cho kết quả không có vòng và không có cặp hai chiều; 2.1 của F05 không chứa LiveEngine nên không có vòng kiểu GuardianEngine / LiveEngine. Vòng duy nhất còn nghi ngờ nằm ở tầng module Gradle, qua vị trí của các kiểu dùng chung trong `RulesQuery` (F01).

Hai điểm Serious đều ở ST-B6: vị trí module của `Platform`, `SessionType`, `Plan` mà `RulesQuery` tham chiếu (F01) và việc bên gọi `resolve` đọc `.value` của gói và từ khóa riêng khi chúng còn là giá trị khởi tạo (F02). Bốn điểm Medium: `java.text.Normalizer` và nơi khai báo DI không được khai báo (F03), không bên nào sở hữu bộ vector kiểm dùng chung với bộ lọc server của F03 (F04), danh sách bên gọi lệch các SAD đã viết sau (F05) và giá trị `Plan = PRO` không có trong enum dùng chung (F06).

## A.1 Xác định đủ block

### F03 — `java.text.Normalizer` và nơi khai báo Hilt `@Module` không có trong khai báo phụ thuộc của SAD

Dữ liệu: DEP-01, DEP-04, REL-26, IFC-14, BLK-18, RSP-09, RSP-10, RSP-11, MAP-0001

```text
Severity: Medium
Type: Request
Description: [ST-A3] TextNormalizer dùng `java.text.Normalizer` (chỉ có trên JVM) mà 2.3 và 2.4 không khai báo, trái mục tiêu tái dùng KMP; nơi khai báo Hilt `@Module` của `matcher` cũng không được nêu.
  Chi tiết: 1.2 ghi phụ thuộc nền duy nhất là Kotlin stdlib và `java.text.Normalizer` (1.3 #8), và A-F05-106 chốt chuẩn hóa NFC / NFD bằng API đó; nhưng 2.3 và 2.4 không có dòng nào cho phụ thuộc này nên không thể truy ra block hay hợp đồng thay thế. `java.text.Normalizer` không có trong Kotlin common stdlib, trong khi A-SP-04 chọn `Matcher` là facade thuần Kotlin "tái dùng KMP (BR-006/007)" và hồ sơ LiveApp ghi `Matcher` "tái dùng cho KMP". Về DI: 3.1.1 (MAP-0001) ghi "Created as a Hilt singleton" và T-SEQ INIT nói "DI graph", nhưng SAD không nói `@Module` / `@InstallIn` nằm ở module nào; D1 cấm Hilt-Android trong Domain / Matcher, nên nếu `@Module` nằm trong `matcher` thì module phải kéo `hilt-android`.
  Vị trí: 1.2 (L72); 1.3 #8 (L108); 2.3 và 2.4 (không có dòng); 3.1.1 MAP-0001 (L384) và T-SEQ LD_TextMatcher_INIT_SQ_001 (L394..L410).
  Bằng chứng: QA Log A-F05-106; SharedPorts_QA_Log A-SP-04 (lý do "tái dùng KMP"); SRS LD_SWE1_TextMatcher_SRS NFR-MAINT-001 (L154); hồ sơ LiveApp dòng Matcher; quyết định D1.
  Hậu quả runtime: khi tái dùng `matcher` trên KMP / iOS, TextNormalizer không biên dịch được và phải viết lại ngoài thiết kế, dễ làm kết quả NFC / NFD lệch bộ lọc server (xem F04); nếu `@Module` nằm trong `matcher`, module bị kéo `hilt-android` trái D1.
Suggestion: Ghi `java.text.Normalizer` là phụ thuộc JVM của TextNormalizer (một dòng ở 2.3 hoặc 2.4, hoặc một A-F05-nnn mới) và nói rõ cách cô lập: hai hàm nội bộ `nfc` / `nfd` mà KMP thay bằng `expect/actual`. Ghi `@Module` nằm ở `app` (hoặc module DI), `matcher` chỉ dùng `javax.inject`. Nếu tác giả quyết định không hỗ trợ KMP thì ghi vào 1.1 và bỏ lý do KMP của A-SP-04.
```

## A.2 Đúng chức năng nhiệm vụ

### F04 — Không bên nào sở hữu hợp đồng hành vi và bộ vector kiểm dùng chung với bộ lọc server FR-AI-003

Dữ liệu: NEED-19, RSP-25, IFC-15, BLK-17

```text
Severity: Medium
Type: Request
Description: [ST-A11] Hợp đồng hành vi và bộ vector kiểm dùng chung giữa matcher Kotlin và bộ lọc Deno phía server (FR-AI-003) chưa có chủ; SAD ghi "No Edge Function" và QA Log không nhắc.
  Chi tiết: SRS 2.1 EXT-EDGE-GEN và A-F05-029 nói bộ lọc server là bản cài ở môi trường khác Kotlin, chạy "cùng hợp đồng hành vi" và giả định kiểm bằng cùng một bộ test chuẩn ở cả hai nơi; câu hỏi Q-spec-F05-05 giao cho SAD quyết định, và SWE.1 QA của F03 (Q-beh-F03-09, A-F03-019) lặp lại "SAD quyết định". SAD F03 đã có `DictionaryFilter` là module TypeScript (CMP-EF-AIG-FILTER) và dựa vào "cùng bộ vector thử" (A-F03-111), nhưng 1.2 của SAD F05 ghi "No Edge Function", không có dòng 2.4 hay A-F05 nào nhận bộ vector, và QA Log F05 không nhắc FR-AI-003 hay bộ test chuẩn. Chuẩn hóa NFC / NFD, đọc số 0..999.999 (BR-006) và allowlist (BR-007) phải giống nhau ở hai bản.
  Vị trí: 1.2 (L72); 2.4.2 SWE.1 Interface Traceability (không có dòng cho FR-AI-003).
  Bằng chứng: SRS TextMatcher 2.1 EXT-EDGE-GEN (L126), A-F05-029 (L588), Technical Feasibility UNKNOWN (L584); SWE.1 QA A-F03-019 và Q-beh-F03-09 (ScriptAI_QA); SAD F03 2.2.1 CMP-EF-AIG-FILTER (L129) và 2.4 #41; QA Log F03 A-F03-111.
  Hậu quả runtime: nếu hai bản lệch (dấu thanh, cách đọc số, allowlist), server không thay cụm severity 3 mà PreCheck trên máy lại báo, hoặc ngược lại: nội dung do AI sinh ra qua bộ lọc server nhưng bị báo cấm khi quét trên máy, và không có bộ vector nào để phát hiện sớm sự lệch.
Suggestion: Thêm một A-F05-nnn và một câu ở 1.2 hoặc 2.4.2: F05 sở hữu bộ vector kiểm chuẩn (văn bản vào, âm tiết có dấu / không dấu, số đọc thành chữ, khớp / không khớp, allowlist) ở một nơi dùng chung, bộ test JVM của `matcher` và bộ test Deno của F03 cùng chạy bộ này; đóng Q-spec-F05-05. Nếu tác giả muốn F03 giữ bộ vector thì ghi ngược lại: F05 chỉ cam kết tuân theo, và F03 ghi nhận ở SAD của mình.
```

## B. Quan hệ

Đã kiểm 2.1 bằng DFS (ST-B6): R-01 .. R-20 khớp 2.3 hàng 1 .. 20 (From, To), cột "Phụ thuộc" của 2.1 bằng tập To của các quan hệ, không có vòng và không có cặp hai chiều giữa component; 2.1 không có LiveEngine nên không có vòng kiểu GuardianEngine / LiveEngine của F08. Các quan hệ rơi vào ô "Cấm" của ST-B4 (SetupViewModel → DictionaryStore / EntitlementRepository / PersonalKeywordStore, tức 2.3 #1 .. #3) được giải thích bởi A-SP-24 và A-SP-23: "Đúng (ngoại lệ A-SP-24)". Dòng đã xét: REL-01 .. REL-26, PAIR-01 .. PAIR-02, INIT-01 .. INIT-11 (DT-12). Hai điểm còn lại ở dưới.

### F01 — `RulesQuery` ở module lá `matcher` dùng `Platform`, `SessionType`, `Plan` mà SAD không nói module chứa chúng; nếu ở `core` hay `billing` thì Gradle có vòng

Dữ liệu: INIT-11, IFC-10, REL-04, REL-05, REL-06

```text
Severity: Serious
Type: Confirm
Description: [ST-B6] `RulesQuery` trong module lá `matcher` dùng `Platform`, `SessionType`, `Plan` của F02 và F13 mà SAD không nêu module chứa chúng; nếu nằm ở `core` hay `billing` thì đồ thị Gradle có vòng.
  Chi tiết: 1.1 ghi `matcher` là lá thuần Kotlin, không phụ thuộc module dự án nào; 2.4.1 đặt `RulesQuery` ở package `app.livedirector.matcher.model` với các trường `platform: Platform`, `sessionType: SessionType`, `plan: Plan`, và dòng cuối của 2.4.1 chỉ ghi "Platform, SessionType, Plan, Entitlement: defined in shared_ports.md section 2 (owners F02, F13)". shared_ports.md không ghi module hay package cho ba kiểu này; SAD F13 liệt kê `Plan` là kiểu dùng chung và SAD F02 liệt kê `Platform` cũng không nêu package. Theo A-SP-26, `core` → `matcher`, `billing` → `core`, `matcher`, và `core` "KHÔNG gọi lên module nào khác". Nếu `Plan` nằm trong `billing` hay `Platform` / `SessionType` nằm trong `core` (nơi F02 dễ đặt chúng) thì `matcher` phải phụ thuộc ngược lên chúng và tạo vòng Gradle (`matcher` → `billing` → `matcher`).
  Vị trí: 1.1 (L57); 2.4 #10 (L316); 2.4.1 hàng RulesQuery (L334) và hàng "Shared types used" (L350).
  Bằng chứng: SharedPorts_QA_Log A-SP-26 (đồ thị Gradle v1.1; "Chiều mới không tạo vòng"); component_registry (module `matcher` không phụ thuộc module nào); shared_ports.md SP-06 (RulesQuery, L257) và hàng Entitlement / Plan (L273) không ghi module; SAD F13 2.4.1 (L556); SAD F02 2.4.1 (L999).
  Hậu quả runtime: lúc dựng, Gradle báo phụ thuộc vòng giữa module hoặc người hiện thực phải tự chọn: sao chép ba kiểu vào `matcher` thành hai bản trùng tên rồi ánh xạ thủ công, dễ lệch giá trị (nhất là `Plan`, xem F06) làm thu hẹp luật theo gói sai.
Suggestion: Hỏi tác giả (cùng F02 và F13): `Platform`, `SessionType`, `Plan` nằm ở module và package nào? Nếu ở `matcher.model` hoặc một module lá khác mà `matcher` phụ thuộc: ghi vào hàng "Shared types used" của 2.4.1, đồng thời F02 và F13 import từ đó, không đổi gì khác. Nếu ở `core` hay `billing`: đổi `RulesQuery.platform / sessionType / plan` thành kiểu do `matcher` sở hữu (ví dụ enum trong `matcher.model`) và để bên gọi ánh xạ từ kiểu của F02 / F13, hoặc đưa ba kiểu vào một module lá mới; trong cả hai nhánh, cập nhật shared_ports.md để nêu module của từng kiểu.
```

### F02 — Bên gọi `resolve` đọc `.value` của gói và từ khóa riêng khi chúng có thể vẫn là giá trị khởi tạo

Dữ liệu: INIT-07, INIT-08, INIT-09, STA-05, STA-06, RSP-23, CND-10, PAIR-02, IFC-12, IFC-13, REL-02, REL-03, REL-16, REL-17, REL-19, REL-20, MAP-0146, MAP-0147, MAP-0148, MAP-0149

```text
Severity: Serious
Type: Confirm
Description: [ST-B6] Bên gọi `resolve` đọc `.value` của `EntitlementRepository.current` và `PersonalKeywordStore.current` mà không chờ giá trị thật; F13 trả FREE đến lần xác định đầu nên người dùng Pro có thể bị thu hẹp luật.
  Chi tiết: A-SP-23 chốt `RulesQuery.plan` luôn lấy từ `EntitlementRepository.current().value.plan`. 2.4 #12 và #13 trả `StateFlow`, và 2.3 hàng 2, 3, 16, 17, 19, 20 cho SetupViewModel, GuardianEngine, PreCheckService đọc chúng ngay trước `resolve`. SAD F13 (2.4 #1 và T-SEQ INIT) ghi "the value is Free until the first resolution at app start"; SAD F14 không nói giá trị đầu của `PersonalKeywordStore.current`. 3.1 chỉ vẽ giá trị cuối ("Return the entitlement with plan PRO", "Return an empty list"), không có step chờ giá trị đầu tiên thật, và T-SEQ INIT của F05 không có tín hiệu sẵn sàng. Một người dùng Pro bấm arm ngay sau khởi động nguội hoặc sau khi khôi phục (RECOVERABLE) có thể đọc FREE: `resolve` khi đó chỉ giữ cụm severity 3 (BR-003, A-F05-128). Từ khóa riêng đọc lúc đó có thể là danh sách rỗng ban đầu.
  Vị trí: 2.3 hàng 2, 3, 16, 17, 19, 20 (L283, L284, L297, L298, L300, L301); 2.4 #12, #13 (L318, L319); 3.1.4.1.1.1 step 2 (L1034, L1035) của LD_PhraseMatch_UC_002_SC_MAIN_001; 3.1.8.1.1.1 step 2 (L1902) của LD_EffectiveRules_UC_001_SC_MAIN_001.
  Bằng chứng: SharedPorts_QA_Log A-SP-23 và A-SP-13; SAD F13 2.4 #1 (L487) và T-SEQ INIT hàng 1.4 (L657); SAD F14 2.4 #37 (L811, không nêu giá trị đầu); QA Log A-F05-128; SRS BR-003.
  Hậu quả runtime: chỉ mục của phiên LIVE được dựng một lần lúc arm từ luật đã thu hẹp, nên cụm severity 1 và 2 và từ khóa riêng bị bỏ trong cả phiên mà không có lỗi nào hiện ra: bỏ sót cảnh báo âm thầm ở người dùng Pro. Kết quả tùy vào chạy đua giữa lần xác định đầu của F13 và lúc arm.
Suggestion: Hỏi tác giả với F13 và F14: bên gọi phải làm gì trước khi đọc `.value`? Nhánh A, F13 và F14 cung cấp tín hiệu "đã có giá trị thật" (ví dụ `StateFlow<Entitlement?>` với null là chưa biết, hoặc một cờ `resolved`) và GuardianEngine, PreCheckService, SetupViewModel chờ giá trị thật (có thời hạn, hết hạn thì dùng bản cache và ghi lại) trước khi gọi `resolve`; thêm step chờ vào 3.1.4 và 3.1.8. Nhánh B, F13 và F14 bảo đảm giá trị đã thật trước khi màn nào có thể gọi `resolve` (ví dụ chặn ở màn khởi động): ghi bảo đảm đó vào 2.4 #12 và #13 và vào một A-F05-nnn, không đổi 3.1.
```

## C. Interface

Đã xét IFC-01 .. IFC-15 (DT-13) và IF-01 .. IF-13 (DT-02): 13 dòng 2.4 đều `DESIGNED` (0 `ANDROID`), mọi interface dùng ở 3.1 đều có ở 2.4 và ngược lại, chữ ký các dòng SP-04, SP-05, SP-06, SP-07, SP-13, SP-15 khớp shared_ports.md (ngoại lệ có A-F05-101, 108, 109, 110 là thêm trường theo quy tắc 3 của shared_ports), `Matcher.coverage` trả `ratio` cho F08 và `covered` cho F04 khớp A-F05-105. Hai điểm còn lại ở dưới.

### F05 — Danh sách bên gọi ở 2.2.2, 2.3, 2.4, 3.1 và 3.3 lệch các SAD đã viết sau

Dữ liệu: BLK-06, BLK-13, BLK-14, BLK-15, BLK-16, REL-01, REL-02, REL-03, REL-04, REL-06, REL-18, REL-19, REL-20, REL-21, REL-22, REL-23, REL-24, REL-25, IFC-01, IFC-04, IFC-05, IFC-10, IFC-11, IFC-12, IFC-13, RSP-22, RSP-24, RSP-26

```text
Severity: Medium
Type: Request
Description: [ST-C2] Bên gọi ở 2.2.2, 2.3, 2.4 và 3.3 không khớp các SAD đã viết sau: SetupViewModel không có ở F02, `coverage` do MandatoryPhraseTracker gọi, F08 không dùng `indexStatus`, `align` chạy ở luồng khác 3.3.
  Chi tiết: (1) SetupViewModel (CMP-UI-SETUPVM; 2.2.2 #1, 2.3 #1 .. #4, 78 dòng MAP của 3.1) không có trong SAD F02: F02 dùng SessionFormViewModel và SessionRulesLoader (CMP-UI-SES-RULES) để gọi `resolve` (SAD F02 L867 #17, L929 #79). (2) `Matcher.coverage` do MandatoryPhraseTracker (CMP-LIVE-GRD-MAND) của F08 gọi (SAD F08 L480 #40, L176 R-27), và F08 không có chữ `indexStatus` nào, trong khi 2.4 #5 và 3.1.4 (L1068 step 1.6) vẽ GuardianEngine gọi `Matcher.indexStatus`. (3) F04 gọi `resolve`, `buildIndex`, `scanWritten`, `coverage` qua RuleIndexHolder (CMP-LIVE-PRE-IDX) và ScriptScanner (CMP-LIVE-PRE-SCAN), không qua PreCheckService (SAD F04 L433 .. L437). (4) DirectorClock gọi `resolve` (SAD F09 L647), TemplateFramePlanner và RepeatMilestoneService (SAD F06 L428) không có trong 2.2.2, 2.3, 2.4; câu hỏi Q-if-F05-01 còn Open và A-F05-123 chỉ vẽ ba bên gọi. (5) 2.3 hàng 6, 18, 19, 20 (PreCheckService → resolver, DictionaryStore, EntitlementRepository, PersonalKeywordStore) không có step nào ở 3.1. (6) 3.3 (L2514) nói `AppDispatchers.matcher` (Default giới hạn 1 luồng) nối tiếp `align`, nhưng SAD F07 (L640) gọi `ScriptAligner.align` trên `Dispatchers.Default` và đã hỏi F05 xác nhận (Q-if-F07-09), SAD F05 chưa trả lời.
  Vị trí: 2.2.2 #1 .. #3 (L270 .. L272); 2.3 hàng 1 .. 4, 6, 18 .. 20 (L282 .. L285, L287, L299 .. L301); 2.4 #1, #4, #5, #10 .. #13 (cột Consumer); 3.3 hàng Matcher (L2514); 3.1.4 (L1068).
  Bằng chứng: QA Log A-F05-123 và Q-if-F05-01 (Open); SAD F02 (L216 .. L219, L795 .. L798, L867, L929); SAD F08 (L176, L480); SAD F04 (L433 .. L437); SAD F09 (L647); SAD F06 (L428); SAD F07 (L640) và Q-if-F07-09; registry_additions/TextMatcher.md (CMP-UI-SETUPVM chỉ đăng ký bởi F05).
  Hậu quả runtime: người hiện thực F02 không tìm thấy SetupViewModel nên không biết ai gọi `resolve`; hợp đồng gọi `coverage` và `indexStatus` do hai bên thật (F08, F04) không được F05 thiết kế khớp; nếu `align` thật chạy ở `Default` song song với Guardian ở `matcher`, lập luận "tuần tự hóa một luồng" của 3.3 không còn đúng và thiết kế phải dựa hoàn toàn vào việc các component không giữ trạng thái (A-F05-117).
Suggestion: Cập nhật cột Consumer của 2.4 và các dòng 2.2.2 / 2.3 theo SAD đã chốt: thay SetupViewModel bằng SessionRulesLoader (hoặc yêu cầu F02 đưa SetupViewModel vào SAD), thêm MandatoryPhraseTracker, RuleIndexHolder, ScriptScanner, DirectorClock, TemplateFramePlanner, RepeatMilestoneService; đóng Q-if-F05-01 và sửa A-F05-123; thêm step cho các quan hệ PreCheckService hoặc bỏ chúng. Ở 3.3 ghi rằng `ScriptAligner.align` và `step` an toàn khi gọi từ `Default` hoặc `matcher` vì không giữ trạng thái, và trả lời Q-if-F07-09. Đề nghị F08 và F04 ghi lại `indexStatus` nếu họ dùng.
```

### F06 — SAD dùng `Plan = PRO` nhưng kiểu `Plan` dùng chung không có giá trị PRO

Dữ liệu: CND-03, CND-04, RSP-18, IFC-10

```text
Severity: Medium
Type: Defect
Description: [ST-C2] Ma trận 3.1, T-SEQ và bảng 3.2 dùng `Plan = PRO` và `RulesQuery.plan = PRO`, nhưng kiểu `Plan` dùng chung chỉ có FREE, PRO_MONTH, PRO_YEAR; không có giá trị PRO.
  Chi tiết: shared_ports.md và SAD F13 định nghĩa `Plan enum FREE, PRO_MONTH, PRO_YEAR` (kèm `Entitlement.isPro`). SAD F05 viết "Plan = PRO" hoặc "plan PRO" ở 46 dòng của ma trận và T-SEQ (ví dụ L1031, ghi chú `RulesQuery.plan = PRO` ở L1060, L1899), ở bảng 3.2 (hàng "Plan PRO", L2506: "`RulesQuery.plan` is PRO") và A-F05-128 ("PRO không thu hẹp"). Điều kiện thu hẹp của `resolve` vì vậy chưa được viết bằng giá trị thật của enum, không rõ PRO_MONTH và PRO_YEAR cùng một đường đi.
  Vị trí: 3.1.4.1.1.1 (L1031), T-SEQ LD_PhraseMatch_UC_002_SQ_001 hàng 1.4 (L1060); 3.1.8.1.1.1 (L1899) của LD_EffectiveRules_UC_001_SC_MAIN_001; 3.2 hàng "Plan PRO" (L2506); QA Log A-F05-128.
  Bằng chứng: shared_ports.md hàng Entitlement / Plan / QuotaDecision (L273); SAD F13 2.4.1 (L556); SharedPorts_QA_Log A-SP-13.
  Hậu quả runtime: người hiện thực viết `plan == Plan.PRO` thì không biên dịch được; nếu chỉ so với một trong hai giá trị PRO_MONTH / PRO_YEAR thì gói còn lại bị thu hẹp như FREE và mất cảnh báo severity 1, 2 (xem F02).
Suggestion: Sửa ma trận 3.1, T-SEQ, 3.2 và A-F05-128 theo giá trị thật: ví dụ "Plan = PRO_MONTH" ở input state và điều kiện của `resolve` viết `plan != FREE` (cả PRO_MONTH và PRO_YEAR không thu hẹp); nếu muốn kiểm cả hai gói Pro thì thêm một dòng input PRO_YEAR ở 3.2.
```

## Không kiểm tra được

- Các con số hiệu năng (≤ 50 ms p95 mỗi lần gọi, chỉ mục khoảng 3 MB cho 300 mục, ngân sách 10 MB cho 1.500 mục, dựng ≤ 1 s) — QA Log A-F05-119 và A-F05-120 ghi "CHƯA ĐO"; static không thể kiểm.
- Thuật toán cụ thể (đọc số 0..999.999 theo BR-006, trie âm tiết, tính điểm căn chỉnh) và hành vi `java.text.Normalizer` với các ký tự tiếng Việt tổ hợp — chỉ kiểm được ở dynamic và bằng test, không kiểm được bằng đọc SAD.
- Hilt scope của các component `matcher` — SAD không ghi scope (chỉ "singleton" ở 3.1.1), nên ST-A15 chỉ kiểm được tên, package, layer, Component ID.
- Giá trị khởi tạo thật của `PersonalKeywordStore.current` — SAD F14 không nêu (xem F02); không đủ nguồn để kết luận.
- Module / package thật của `Platform`, `SessionType`, `Plan` — shared_ports.md không nêu (xem F01).
- Registry: dòng CMP-DICT ("implements RawRulesSource") và CMP-CORE-PKW ("implements PersonalKeywordSource") trong component_registry.md còn cũ so với A-SP-06 (cổng đã bị bỏ); đây là ghi chú cho điều phối, không phải finding của SAD này.
