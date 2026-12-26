# matcher — Code Review Report

- Date: 2026-12-24. Mode: code. SDD hash đã verify: `ffe68c97872acd9b97d230319ef756eb4b32069aaffbcf3bf41974077f8e37b5` (khớp dd_reviewed_hash). DIAGRAM_MODE: text.
- Input: SDD 0.1; SAD v1.0.3; SRS v0.2; QA Log SWE.3 matcher; source `src/matcher/`. Không có commit (không phải git).
- **Tính độc lập: đây là tự review** — cùng agent viết SDD, code và test. Test và code có thể chung một cách hiểu sai.

## 1. Verdict

PASS. validate_phase_d.py: 0 FAIL, 0 WARN. JUnit: 70/70 (51 test theo scenario SRS, 17 test thiết kế, 2 test vector). Findings: 0 Critical, 1 Major (ACCEPTED), 2 Minor (1 FIXED, 1 ACCEPTED). Còn MANUAL: mục 5.

Hai lỗi agent tự tìm khi đọc lại code trong lúc dựng, đã sửa trước review và có test: giá "199.000đ" bị tách sai; câu kịch bản không có âm tiết làm ScriptAligner báo sai câu đã đọc xong.

## 2. Findings

| ID | Severity | Category | Location | Evidence | Mô tả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-CD-001 | Minor | Trace (DEVIATION) | align/ScriptAligner.kt, align và step | A-015 nói con trỏ ngoài phạm vi được kéo vào kịch bản, nhưng align (khi NOT_ALIGNED hoặc SCRIPT_FINISHED) và step (khi đã hết) trả lại nguyên con trỏ của bên gọi, ví dụ (7, 40) trên kịch bản 3 câu | Chỉ xảy ra với con trỏ cũ hoặc sai, F07 không tạo ra trong luồng thường | Trả con trỏ đã kéo vào phạm vi; thêm test outOfRangeCursorIsPulledIntoTheScript | FIXED (A-024) |
| RV-CD-002 | Major | Convention-KT-05 / AR-02 | Tên 5 unit; src/matcher/src/test | Không dùng <Verb><Object>UseCase, không có thư mục domain/usecase; test JUnit4 thay vì JUnit5 | Lệch quy ước của bộ agent | Giữ: chữ ký đã đóng băng giữa các SAD; JUnit4 theo brief pilot | ACCEPTED (A-001, A-019; chờ chủ dự án) |
| RV-CD-003 | Minor | Convention-KT-33 | @Singleton trên 5 unit | KT-33 khuyên không scope use case không state; SAD INIT ghi 5 singleton (A-F05-202) | Hai nguồn lệch nhau | Giữ theo SAD | ACCEPTED (A-003) |

## 3. Trace Matrix

| Method ID | File:line | Kết quả | Evidence / Note |
|---|---|---|---|
| CMP_MATCH_UT_001_MT_001 | Matcher.kt:40 buildIndex | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_002 | Matcher.kt:48 findForbidden | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_003 | Matcher.kt:59 scanWritten | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_004 | Matcher.kt:71 coverage | MATCH | §3.1.5 #3: đoạn 2 × độ dài câu, LCS, làm tròn 0.001 |
| CMP_MATCH_UT_001_MT_005 | Matcher.kt:90 indexStatus | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_006 | Matcher.kt:99 search | MATCH | §3.1.5 #1, #2; thứ tự normalize → candidates → contexts → merge khớp T-SEQ |
| CMP_MATCH_UT_001_MT_007 | Matcher.kt:134 findCandidates | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_008 | Matcher.kt:152 walk | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_009 | Matcher.kt:169 walkFuzzy | MATCH | Mỗi khóa có đúng 1 wildcard nên đệ quy sâu tối đa bằng độ dài cụm |
| CMP_MATCH_UT_001_MT_010 | Matcher.kt:182 merge | MATCH | A-008: chồng lấn theo vị trí ký tự, cơ sở mạnh nhất rồi đoạn dài nhất |
| CMP_MATCH_UT_001_MT_011 | Matcher.kt:202 contextSpans | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_001_MT_012 | Matcher.kt:214 countInOrder | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_001 | normalize/TextNormalizer.kt:28 normalize | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_002 | normalize/TextNormalizer.kt:52 nfc | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_003 | normalize/TextNormalizer.kt:59 nfd | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_004 | normalize/TextNormalizer.kt:68 scanTokens | MATCH | §3.2.5: nhóm nghìn đúng 3 chữ số; đơn vị sau số nhóm là token riêng |
| CMP_MATCH_UT_002_MT_005 | normalize/TextNormalizer.kt:100 numberDigits | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_006 | normalize/TextNormalizer.kt:111 readNumber | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_007 | normalize/TextNormalizer.kt:129 readHundreds | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_002_MT_008 | normalize/TextNormalizer.kt:156 unaccent | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_003_MT_001 | index/PhraseIndexBuilder.kt:31 build | MATCH | Ngưỡng 3 / 4 âm tiết theo từng dạng (BR-007) |
| CMP_MATCH_UT_003_MT_002 | index/PhraseIndexBuilder.kt:85 insert | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_003_MT_003 | index/PhraseIndexBuilder.kt:96 freeze | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_004_MT_001 | align/ScriptAligner.kt:35 align | MATCH | Sửa RV-CD-001; chuỗi < 3 giữ con trỏ |
| CMP_MATCH_UT_004_MT_002 | align/ScriptAligner.kt:74 step | MATCH | Sửa RV-CD-001; A-014 |
| CMP_MATCH_UT_004_MT_003 | align/ScriptAligner.kt:101 syllablesOf | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_004_MT_004 | align/ScriptAligner.kt:109 bestAlignment | MATCH | Công thức quy hoạch động và phá hòa theo A-011 |
| CMP_MATCH_UT_004_MT_005 | align/ScriptAligner.kt:142 pairScore | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_004_MT_006 | align/ScriptAligner.kt:154 advance | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_004_MT_007 | align/ScriptAligner.kt:182 firstSpoken | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_005_MT_001 | rules/EffectiveRulesResolver.kt:37 resolve | MATCH | Thứ tự keyOf → valid → applies → dedupe → plan → personal → mandatory khớp T-SEQ |
| CMP_MATCH_UT_005_MT_002 | rules/EffectiveRulesResolver.kt:76 keyOf | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_005_MT_003 | rules/EffectiveRulesResolver.kt:83 isValidRow | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_005_MT_004 | rules/EffectiveRulesResolver.kt:93 appliesTo | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_005_MT_005 | rules/EffectiveRulesResolver.kt:109 dedupe | MATCH | Khớp signature §6.2 và §3.x.6 |
| CMP_MATCH_UT_005_MT_006 | rules/EffectiveRulesResolver.kt:126 mergePersonal | MATCH | A-018 |
| CMP_MATCH_UT_005_MT_007 | rules/EffectiveRulesResolver.kt:169 mandatoryFor | MATCH | Khớp signature §6.2 và §3.x.6 |

File non-unit (31, gói `model`): AlignCursor, AlignRequest, AlignResult, AlignStatus, AllowRule, CoverageResult, DictionarySnapshot, EffectiveRules, ForbiddenIndex, IndexStatus, MandatoryRule, MandatoryTrigger, MatchBasis, MatchHit, MatchMode, MatcherLimits, MoveSource, NormToken, NormalizedText, PersonalKeyword, Plan, Platform, RuleEntry, RulesQuery, SentenceUnit, SessionType, SourceLabel, StepDirection, Syllable, TermRef, TrieNode. Kết quả: MATCH với §2.3 và §3.x.3 (khai báo dữ liệu, không có logic; `MatcherLimits` giữ đúng giá trị của SAD §2.4.1).

## 4. Checklist result

| # | Kết quả | Evidence / lý do |
|---|---|---|
| 1.1 | N-A | Workspace không phải git repository |
| 1.2 | OK | Không có Gradle wrapper; đã biên dịch bằng kotlinc 2.3.20 (explicit API strict, -Werror), main và test PASS |
| 1.3 | MANUAL | detekt, ktlint, Android Lint chưa chạy (không có tool, không tải mạng) |
| 1.4 | OK | validate_phase_d.py 0 FAIL 0 WARN; bảng Rule coverage bên dưới |
| 1.5 | OK | 36/36 file có KDoc ở kiểu top-level; 37/37 hàm có KDoc kèm Method ID |
| 1.6 | OK | Đối chiếu KDoc với body khi trace (tự review) |
| 1.7 | OK | Không tab; đếm ký tự mọi file .kt (main và test): 0 dòng > 120 |
| 1.8 | N-A | Code mới hoàn toàn, không có baseline |
| 2.1 | OK | Trace Matrix: 37/37 MATCH sau khi sửa RV-CD-001 |
| 2.2 | OK | Sửa RV-CD-001 đưa code về đúng A-015; SDD không đổi (hash khớp) |
| 2.3 | OK | QA Log A-001 đến A-024 |
| 3.1 | OK | Gói app.livedirector.matcher.* khớp thư mục; không có đoạn .domain (A-001) |
| 3.2 | OK | Theo §2.2 |
| 3.3 | OK | findForbidden và scanWritten cùng thân hàm do SP-04 đòi hai tên; cả hai gọi search |
| 3.4 | N-A | Không có lớp util / helper |
| 3.5 | OK | Ngưỡng và trọng số ở MatcherLimits; không secret, không từ khóa thật trong main |
| 3.6 | N-A | Module không log (A-003) |
| 3.7 | N-A | Không có tài nguyên cần mở hay đóng |
| 3.8 | N-A | Không gọi external interface; dữ liệu lỗi được loại và đếm, không ném exception |
| 3.9 | N-A | Không callback, không Flow |
| 3.10 | OK | grep `!!`, `lateinit`: 0 kết quả |
| 3.11 | N-A | Không có Android |
| 3.12 | OK | when trên ForbiddenIndex và Platform đầy đủ, không else |
| 3.13 | OK | grep GlobalScope, runBlocking, Thread.sleep, Dispatchers: 0 kết quả |
| 3.14 | OK | Không thấy nhánh chết khi trace; chưa đo coverage bằng công cụ |
| 3.15 | N-A | Không log |
| 3.16 | N-A | Không Compose |
| 3.17 | OK | Không import android, data, ui |
| 3.18 | N-A | Backpressure thuộc F08; unit đồng bộ, không chặn I/O |
| 4.1 | OK | Không API âm thanh, không ghi file |
| 4.2 | OK | Không có lời gọi log |
| 4.3 | OK | Không secret, không URL |
| 4.4 | N-A | Không Room, không Supabase |
| 4.5 | N-A | Không FGS |
| 4.6 | OK | Không thanh toán, không đọc app khác |
| 4.7 | OK | Từ điển và từ khóa riêng được kiểm (severity, platform, âm tiết) trước khi dùng |
| 4.8 | OK | Không thông điệp hay từ khóa pháp lý trong main; test ghi rõ là dữ liệu giả lập |
| 5.1 | MANUAL | Phụ thuộc: javax.inject:javax.inject:1 (main), junit:junit:4.13.2 (test) |
| 5.2 | MANUAL | Chưa đọc metadata license trong môi trường này; người review xác nhận |
| 5.3 | OK | build.gradle.kts không phụ thuộc module nào |

### Rule coverage KT-01..KT-45, AR-01..AR-15

| Rule | Applied / N-A |
|---|---|
| KT-01 | Applied; validator |
| KT-02 | Applied |
| KT-03 | Applied |
| KT-04 | Applied |
| KT-05 | Lệch, ACCEPTED (RV-CD-002) |
| KT-06 | Applied; TrieNode, TermRef là internal |
| KT-07 | Applied; hằng có tên trong MatcherLimits, không phải signal nên KDoc ghi BR |
| KT-08 | Applied |
| KT-09 | Applied; 0 `!!` |
| KT-10 | Applied |
| KT-11 | Applied |
| KT-12 | Applied |
| KT-13 | Applied |
| KT-14 | N/A: module không có Repository |
| KT-15 | Applied |
| KT-16 | Applied |
| KT-17 | N/A: module không có Coroutine / Flow |
| KT-18 | N/A: module không có UI, ViewModel, UiState |
| KT-19 | N/A: module không có Coroutine / Flow |
| KT-20 | N/A: module không có Coroutine / Flow |
| KT-21 | N/A: module không có Coroutine / Flow |
| KT-22 | N/A: module không có Coroutine / Flow |
| KT-23 | N/A: module không có Coroutine / Flow |
| KT-24 | N/A: module không có Coroutine / Flow |
| KT-25 | N/A: module không có Coroutine / Flow |
| KT-26 | N/A: module không có Coroutine / Flow |
| KT-27 | N/A: module không có Compose |
| KT-28 | N/A: module không có Compose |
| KT-29 | N/A: module không có Compose |
| KT-30 | N/A: module không có Compose |
| KT-31 | N/A: module không có Compose |
| KT-32 | Applied |
| KT-33 | Lệch theo SAD (RV-CD-003) |
| KT-34 | N/A: module không có Micro / FGS / ASR |
| KT-35 | N/A: module không có Room / mạng / đồng bộ |
| KT-36 | N/A: module không có Room / mạng / đồng bộ |
| KT-37 | N/A: module không có Room / mạng / đồng bộ |
| KT-38 | N/A: không log |
| KT-39 | Applied: không log văn bản |
| KT-40 | Applied |
| KT-41 | Applied |
| KT-42 | Applied |
| KT-43 | Applied |
| KT-44 | Applied; validator |
| KT-45 | Applied; 31/31 file model mở đầu Non-Unit |
| AR-01 | Applied; không import Android |
| AR-02 | Lệch, ACCEPTED (RV-CD-002) |
| AR-03 | N/A: module không có Repository |
| AR-04 | N/A: module không có UI, ViewModel, UiState |
| AR-05 | N/A: module không có UI, ViewModel, UiState |
| AR-06 | N/A: module không có UI, ViewModel, UiState |
| AR-07 | N/A: module không có UI, ViewModel, UiState |
| AR-08 | N/A: module không có Callback Android |
| AR-09 | N/A: module không có Micro / FGS / ASR |
| AR-10 | N/A: module không có Micro / FGS / ASR |
| AR-11 | N/A: module không có Micro / FGS / ASR |
| AR-12 | N/A: module không có Micro / FGS / ASR |
| AR-13 | N/A: module không có Micro / FGS / ASR |
| AR-14 | N/A: module không có Backend / AI |
| AR-15 | N/A: module không có Backend / AI |

## 5. MANUAL handover

- Chưa có `settings.gradle.kts`, Gradle wrapper và phiên bản plugin Kotlin ở gốc: cần tạo rồi chạy `:matcher:test`.
- detekt, ktlint, Android Lint; license của hai thư viện.
- Đo LD_NFR_PERFORMANCE_151 (50 ms p95) và LD_NFR_RESOURCE_151 (10 MB) trên 5 máy tham chiếu; số hiện có là trên PC.
- Đo LD_NFR_PERFORMANCE_004 (recall ≥ 85%, precision ≥ 90%) trên 200 câu ghi âm, chưa có bộ ghi âm.
- Một reviewer độc lập đọc code.
