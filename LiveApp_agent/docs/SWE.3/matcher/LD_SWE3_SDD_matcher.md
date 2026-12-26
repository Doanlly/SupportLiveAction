---
component: matcher
module: matcher
component_id: CMP-MATCH
project_code: LD
diagram_mode: text
pipeline_status:
  PHASE_A: DONE
  PHASE_B: DONE
  PHASE_C: DONE
  PHASE_DD_REVIEW: DONE
  PHASE_BASELINE_ALIGN: SKIPPED
  PHASE_D: DONE
  PHASE_CODE_REVIEW: DONE
last_skill: design-code-review
last_updated: 2026-12-24
dd_reviewed_hash: a27af0f1c2c1cea723ea92c7cd3ea343766629ec5970c0bffad3ce5c39763386
phase_a_overview: APPROVED
item_interaction: {}
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_TextMatcher_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_TextMatcher.md
---
Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — matcher

**Project Code: LD**

| Version | 0.2 |
| --- | --- |
| Effective date | 2026-12-24 |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-24 | 0.1 | Initial detailed design of module matcher (F05 TextMatcher): 5 units, 51 sequences | SWE.3 pilot | AI agent (SWE.3) |  |  |
| 2 | 2026-12-24 | 0.2 | PROP-03 M1..M6: number boundaries, "%" read as phần trăm, two readings of a number written in digits, merged personal keyword keeps the dictionary row, one tone mark position; 4 new sequences (55 in total) | PROP-03, chủ dự án duyệt | AI agent (SWE.3) |  |  |

# 1 Introduction
Tài liệu này mô tả thiết kế chi tiết của module `matcher` (CMP-MATCH, function F05 TextMatcher): chuẩn hóa tiếng Việt, tìm cụm từ cấm, đo độ phủ câu bắt buộc, căn chỉnh văn bản ASR với kịch bản và tính luật hiệu lực của phiên.
## 1.1 Purpose
Làm cơ sở cho hiện thực Kotlin, kiểm thử unit (SWE.4) và truy vết từ SRS tới code của module `matcher`.
## 1.2 Scope
Phạm vi: 8 use case, 55 scenario của SRS F05. Ngoài phạm vi: nạp và đồng bộ từ điển (dict-store, sync), quyết định cảnh báo và chống báo lặp (F08), Smart Pause và cuộn chữ (F07), màn hình (module ui), bộ lọc phía server (F03).
Ràng buộc thiết kế:

- Kotlin/JVM thuần, không Android, không coroutine, không I/O, không log, không mạng (A-F05-118, BR-004).
- Mỗi lần gọi ≤ 50 ms ở p95 (LD_NFR_PERFORMANCE_151), nằm trong chuỗi 300 ms của NFR-PERF-001.
- Chỉ mục sẵn sàng trong 1 s với 300 cụm (LD_PhraseMatch_UC_002_SC_MAIN_001); ≤ 10 MB heap cho 1.500 luật (LD_NFR_RESOURCE_151).
- Độ chính xác NFR-ACC-001 (recall ≥ 85%, precision ≥ 90%) cần bộ 200 câu ghi âm; không kiểm được bằng thiết kế này.
- Mode của SAD §3.2 (chỉ mục chưa sẵn sàng / sẵn sàng / đã thả; theo dõi / hết / không có kịch bản; gói FREE) là trạng thái của dữ liệu do bên gọi giữ; không unit nào có state.
## 1.3 Definitions, Acronyms, and Abbreviations
Quy đổi ID: Component ID `CMP-MATCH` thành tiền tố Unit ID `CMP_MATCH`. Component ID chi tiết của SAD ghi ở cột SWE.2 Reference. SEQ ID dùng nguyên văn Use Case ID của SWE.1.

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| 1 | ASR | Nhận dạng tiếng nói; phát văn bản partial (tạm) và final |
| 2 | Âm tiết (syllable) | Đơn vị so khớp: văn bản được tách tại mọi ký tự không phải chữ hay số (BR-006 bước 2); một số được đọc thành một hoặc nhiều âm tiết |
| 3 | Accented / unaccented | Dạng âm tiết có dấu (NFC) và không dấu (NFD bỏ nhóm Mn, đ thành d) |
| 4 | NFC / NFD | Hai dạng chuẩn hóa Unicode: dựng sẵn và tách dấu |
| 5 | Trie | Cây tiền tố theo âm tiết giữ trong bộ nhớ |
| 6 | Wildcard key | Khóa trie có đúng một âm tiết thay bằng ký tự đại diện, dùng cho khớp fuzzy |
| 7 | Ranh giới số | Chỗ bắt đầu hoặc kết thúc của một số viết bằng chữ số hoặc đọc bằng chữ; kết quả khớp không nằm giữa một số |
| 8 | Cách đọc thứ hai | Cách đọc thường dùng khác của một số viết bằng chữ số: năm/lăm, một/mốt, bốn/tư, linh/lẻ, nghìn/ngàn |
| 9 | Fuzzy | Khớp sai đúng 1 âm tiết, chỉ cho cụm từ 4 âm tiết (BR-007) |
| 10 | Variant | Cách viết lỗi nhận dạng do quản trị từ điển khai thêm |
| 11 | Allowlist | Ngữ cảnh được phép làm mất hit, ví dụ "không cam kết 100%" (BR-007) |
| 12 | Coverage | Tỷ lệ âm tiết của câu bắt buộc tìm thấy theo đúng thứ tự |
| 13 | Run | Số âm tiết khớp liên tiếp dài nhất trên đường căn chỉnh |
| 14 | Cursor | Con trỏ đọc (chỉ số câu, số âm tiết đã đọc) |
| 15 | Effective rules | Tập luật áp dụng cho một phiên sau khi lọc theo BR-001, BR-003 và hợp nhất từ khóa riêng |
| 16 | Severity | Mức nghiêm trọng 1 đến 3 |
| 17 | Facade | Lớp cửa vào của module |
| 18 | T-SEQ / T-CLS / T-STM | Bảng văn bản thay cho sequence, class, state diagram |

## 1.4 References

| **No.** | **Document** | **Version** | **Description** |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | BR-001, BR-003, BR-004, BR-006, BR-007, NFR-PERF-001 |
| 2 | LD_SWE1_TextMatcher_SRS.md | v0.3 | 8 use case, 55 scenario, NFR của F05 (đã áp PROP-03) |
| 3 | LD_SWE2_SAD_TextMatcher.md | v1.0.4 | 5 component, interface §2.4, kiểu dữ liệu §2.4.1, sequence §3.1 |
| 4 | shared_ports.md | v1.3 | Chữ ký đóng băng SP-04, SP-05, SP-06 |
| 5 | PROP03_BRIEF.md | - | Quy tắc so khớp M1..M6 chủ dự án duyệt |

## 1.5 Overview
§2 phân rã module thành 5 unit và 32 kiểu non-unit; §3 đặc tả từng unit; §4 có 55 sequence T-SEQ; §5 từ điển dữ liệu; §6 cấu trúc source và bảng ánh xạ unit → code. Quyết định thiết kế và giả định nằm ở `docs/SWE.3/matcher/QA/LD_SWE3_matcher_QA_Log.md` (A-nnn, Q-nnn).

# 2 Software Unit Decomposition
Module `matcher` gồm năm software unit (đúng năm MAIN component của SAD §2.2.1) và các kiểu dữ liệu của gói `model`. Tên lớp và tên gói giữ theo SAD §2.4 và shared_ports (chữ ký đã đóng băng), không đổi sang mẫu `<Verb><Object>UseCase` (A-001).
## 2.1 Software Unit Decomposition (Class Overview — text)

#### Class Overview: CO_matcher — CMP-MATCH TextMatcher: units, models and callers

| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
| --- | --- | --- | --- | --- | --- | --- |
| Matcher | app.livedirector.matcher | domain | CMP_MATCH_UT_001 | Dựng chỉ mục luật cho phiên, tìm cụm từ cấm trong văn bản ASR và văn bản viết, đo độ phủ câu bắt buộc. | — | CoverageResult, EffectiveRules, ForbiddenIndex, IndexStatus, MandatoryRule, MatchBasis, MatchHit, PhraseIndexBuilder, TextNormalizer |
| TextNormalizer | app.livedirector.matcher.normalize | domain | CMP_MATCH_UT_002 | Biến văn bản thành âm tiết NFC chữ thường với dạng có dấu, không dấu và vị trí trong văn bản gốc. | — | MatcherLimits, NormalizedText, NumberShape |
| PhraseIndexBuilder | app.livedirector.matcher.index | domain | CMP_MATCH_UT_003 | Dựng các trie âm tiết, khóa wildcard và allowlist bất biến từ luật hiệu lực (BR-006, BR-007). | — | EffectiveRules, ForbiddenIndex, MatchMode, MatcherLimits, TermRef, TextNormalizer, TrieNode |
| ScriptAligner | app.livedirector.matcher.align | domain | CMP_MATCH_UT_004 | Căn chỉnh văn bản ASR gần nhất với kịch bản và dịch con trỏ đọc; lùi hoặc tiến một câu theo yêu cầu. | — | AlignRequest, AlignResult, MatcherLimits, StepDirection, TextNormalizer |
| EffectiveRulesResolver | app.livedirector.matcher.rules | domain | CMP_MATCH_UT_005 | Tính luật hiệu lực của phiên theo BR-001 và BR-003, hợp nhất từ khóa riêng của chủ phiên. | — | DictionarySnapshot, EffectiveRules, PersonalKeyword, RulesQuery, TextNormalizer |
| RuleEntry | app.livedirector.matcher.model | domain | Model | Một dòng luật từ cấm (từ điển hoặc từ khóa riêng) | — | SourceLabel |
| AllowRule | app.livedirector.matcher.model | domain | Model | Ngữ cảnh được phép của một luật | — | — |
| MandatoryRule | app.livedirector.matcher.model | domain | Model | Câu bắt buộc | — | MandatoryTrigger |
| DictionarySnapshot | app.livedirector.matcher.model | domain | Model | Ảnh chụp từ điển do dict-store điền | — | — |
| PersonalKeyword | app.livedirector.matcher.model | domain | Model | Từ khóa riêng của chủ phiên | — | — |
| RulesQuery | app.livedirector.matcher.model | domain | Model | Điều kiện tính luật của phiên | — | Plan, Platform, SessionType |
| EffectiveRules | app.livedirector.matcher.model | domain | Model | Luật hiệu lực của phiên | — | AllowRule, MandatoryRule, RuleEntry |
| MatchHit | app.livedirector.matcher.model | domain | Model | Một lần trùng khớp | — | SourceLabel |
| CoverageResult | app.livedirector.matcher.model | domain | Model | Độ phủ câu bắt buộc | — | — |
| ForbiddenIndex | app.livedirector.matcher.model | domain | Model | Chỉ mục luật bất biến (Ready) hoặc chưa sẵn sàng (NotReady) | — | — |
| TrieNode | app.livedirector.matcher.model | domain | Supporting | Nút trie bất biến (internal) | — | — |
| TermRef | app.livedirector.matcher.model | domain | Supporting | Tham chiếu tới luật tại nút trie (internal) | — | NumberShape |
| NumberShape | app.livedirector.matcher.model | domain | Supporting | Cách các số của một cụm được cắt (internal) | — | — |
| NormalizedText | app.livedirector.matcher.model | domain | Model | Kết quả chuẩn hóa văn bản | — | NormToken, Syllable |
| Syllable | app.livedirector.matcher.model | domain | Model | Âm tiết với hai dạng so sánh | — | — |
| NormToken | app.livedirector.matcher.model | domain | Model | Token của văn bản vào | — | — |
| SentenceUnit | app.livedirector.matcher.model | domain | Model | Một câu kịch bản | — | — |
| AlignCursor | app.livedirector.matcher.model | domain | Model | Con trỏ đọc do bên gọi giữ | — | — |
| AlignRequest | app.livedirector.matcher.model | domain | Model | Yêu cầu căn chỉnh | — | AlignCursor, SentenceUnit |
| AlignResult | app.livedirector.matcher.model | domain | Model | Kết quả căn chỉnh | — | AlignCursor, AlignStatus, MoveSource |
| Platform | app.livedirector.matcher.model | domain | Model | Nền tảng livestream | — | — |
| SessionType | app.livedirector.matcher.model | domain | Model | Loại phiên | — | — |
| Plan | app.livedirector.matcher.model | domain | Model | Gói của chủ phiên | — | — |
| SourceLabel | app.livedirector.matcher.model | domain | Model | Nguồn của luật | — | — |
| MatchMode | app.livedirector.matcher.model | domain | Model | Chế độ khớp của luật | — | — |
| MatchBasis | app.livedirector.matcher.model | domain | Model | Cơ sở khớp của một hit | — | — |
| MandatoryTrigger | app.livedirector.matcher.model | domain | Model | Thời điểm nhắc câu bắt buộc | — | — |
| IndexStatus | app.livedirector.matcher.model | domain | Model | Trạng thái chỉ mục | — | — |
| AlignStatus | app.livedirector.matcher.model | domain | Model | Trạng thái căn chỉnh | — | — |
| MoveSource | app.livedirector.matcher.model | domain | Model | Nguyên nhân con trỏ dịch chuyển | — | — |
| StepDirection | app.livedirector.matcher.model | domain | Model | Hướng lùi / tiến một câu | — | — |
| MatcherLimits | app.livedirector.matcher.model | domain | Supporting | Hằng số của BR-006, BR-007 (A-F05-115) | — | — |
| GuardianEngine | app.livedirector.live.guardian | — | External | F08: tính luật, dựng chỉ mục khi arm, tra từng partial | — | EffectiveRulesResolver, Matcher |
| MandatoryPhraseTracker | app.livedirector.live.guardian | — | External | F08: đo độ phủ câu bắt buộc | — | Matcher |
| ScriptScanner | app.livedirector.live.precheck | — | External | F04: quét văn bản kịch bản | — | Matcher |
| TeleprompterEngine | app.livedirector.live.teleprompter | — | External | F07: giữ con trỏ đọc | — | ScriptAligner |
| SessionRulesLoader | app.livedirector.ui.session | — | External | F02: tính luật khi tạo hoặc sửa phiên | — | EffectiveRulesResolver |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
| --- | --- | --- | --- | --- | --- |
| Matcher | buildIndex | method | fun buildIndex(rules: EffectiveRules): ForbiddenIndex | public | CMP_MATCH_UT_001_MT_001 |
| Matcher | findForbidden | method | fun findForbidden(text: String, index: ForbiddenIndex): List<MatchHit> | public | CMP_MATCH_UT_001_MT_002 |
| Matcher | scanWritten | method | fun scanWritten(text: String, index: ForbiddenIndex): List<MatchHit> | public | CMP_MATCH_UT_001_MT_003 |
| Matcher | coverage | method | fun coverage(text: String, phrase: MandatoryRule): CoverageResult | public | CMP_MATCH_UT_001_MT_004 |
| Matcher | indexStatus | method | fun indexStatus(index: ForbiddenIndex): IndexStatus | public | CMP_MATCH_UT_001_MT_005 |
| Matcher | search | method | private fun search(text: String, index: ForbiddenIndex.Ready): List<MatchHit> | private | CMP_MATCH_UT_001_MT_006 |
| Matcher | findCandidates | method | private fun findCandidates(syllables: List<Syllable>, index: ForbiddenIndex.Ready): List<Candidate> | private | CMP_MATCH_UT_001_MT_007 |
| Matcher | walk | method | private fun walk(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, basis: MatchBasis, found: MutableList<Candidate>,) | private | CMP_MATCH_UT_001_MT_008 |
| Matcher | walkFuzzy | method | private fun walkFuzzy(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, found: MutableList<Candidate>,) | private | CMP_MATCH_UT_001_MT_009 |
| Matcher | merge | method | private fun merge(found: List<Candidate>, syllables: List<Syllable>, entries: List<RuleEntry>): List<Candidate> | private | CMP_MATCH_UT_001_MT_010 |
| Matcher | contextSpans | method | private fun contextSpans(root: TrieNode, syllables: List<Syllable>, keys: List<List<String>>): List<Candidate> | private | CMP_MATCH_UT_001_MT_011 |
| Matcher | countInOrder | method | private fun countInOrder(wanted: List<Syllable>, spoken: List<Syllable>): Int | private | CMP_MATCH_UT_001_MT_012 |
| TextNormalizer | normalize | method | fun normalize(text: String): NormalizedText | public | CMP_MATCH_UT_002_MT_001 |
| TextNormalizer | nfc | method | internal fun nfc(value: String): String | internal | CMP_MATCH_UT_002_MT_002 |
| TextNormalizer | nfd | method | internal fun nfd(value: String): String | internal | CMP_MATCH_UT_002_MT_003 |
| TextNormalizer | scanTokens | method | private fun scanTokens(text: String): List<IntRange> | private | CMP_MATCH_UT_002_MT_004 |
| TextNormalizer | numberDigits | method | private fun numberDigits(surface: String): String? | private | CMP_MATCH_UT_002_MT_005 |
| TextNormalizer | readNumber | method | private fun readNumber(value: Int): List<Reading> | private | CMP_MATCH_UT_002_MT_006 |
| TextNormalizer | readHundreds | method | private fun readHundreds(value: Int, full: Boolean): List<Reading> | private | CMP_MATCH_UT_002_MT_007 |
| TextNormalizer | unaccent | method | private fun unaccent(accented: String): String | private | CMP_MATCH_UT_002_MT_008 |
| TextNormalizer | placeTone | method | private fun placeTone(word: String): String | private | CMP_MATCH_UT_002_MT_009 |
| TextNormalizer | sameNumber | method | private fun sameNumber(text: String, syllables: List<Syllable>, words: List<String>, i: Int): Boolean | private | CMP_MATCH_UT_002_MT_010 |
| TextNormalizer | joinsWords | method | private fun joinsWords(words: List<String>, i: Int): Boolean | private | CMP_MATCH_UT_002_MT_011 |
| TextNormalizer | shortFormAfterScale | method | private fun shortFormAfterScale(words: List<String>, i: Int): Boolean | private | CMP_MATCH_UT_002_MT_012 |
| TextNormalizer | isScale | method | private fun isScale(words: List<String>, i: Int): Boolean | private | CMP_MATCH_UT_002_MT_013 |
| TextNormalizer | readings | method | internal fun readings(syllables: List<Syllable>): List<List<Syllable>> | internal | CMP_MATCH_UT_002_MT_014 |
| TextNormalizer | shapeOf | method | internal fun shapeOf(syllables: List<Syllable>): NumberShape | internal | CMP_MATCH_UT_002_MT_015 |
| TextNormalizer | fitsNumbers | method | internal fun fitsNumbers(syllables: List<Syllable>, from: Int, to: Int, shape: NumberShape): Boolean | internal | CMP_MATCH_UT_002_MT_016 |
| TextNormalizer | cutsAfterTens | method | private fun cutsAfterTens(syllables: List<Syllable>, i: Int): Boolean | private | CMP_MATCH_UT_002_MT_017 |
| TextNormalizer | isNumberOrPercent | method | internal fun isNumberOrPercent(syllables: List<Syllable>, i: Int): Boolean | internal | CMP_MATCH_UT_002_MT_018 |
| PhraseIndexBuilder | build | method | fun build(rules: EffectiveRules): ForbiddenIndex | public | CMP_MATCH_UT_003_MT_001 |
| PhraseIndexBuilder | insert | method | private fun insert(root: Node, keys: List<String>, term: TermRef) | private | CMP_MATCH_UT_003_MT_002 |
| PhraseIndexBuilder | freeze | method | private fun freeze(node: Node): TrieNode | private | CMP_MATCH_UT_003_MT_003 |
| ScriptAligner | align | method | fun align(request: AlignRequest): AlignResult | public | CMP_MATCH_UT_004_MT_001 |
| ScriptAligner | step | method | fun step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult | public | CMP_MATCH_UT_004_MT_002 |
| ScriptAligner | syllablesOf | method | private fun syllablesOf(sentence: SentenceUnit): List<Syllable> | private | CMP_MATCH_UT_004_MT_003 |
| ScriptAligner | bestAlignment | method | private fun bestAlignment(recent: List<Syllable>, window: List<Syllable>): Alignment | private | CMP_MATCH_UT_004_MT_004 |
| ScriptAligner | pairScore | method | private fun pairScore(heard: Syllable, written: Syllable): Double | private | CMP_MATCH_UT_004_MT_005 |
| ScriptAligner | advance | method | private fun advance(sentences: List<SentenceUnit>, index: Int, consumed: Int): AlignResult | private | CMP_MATCH_UT_004_MT_006 |
| ScriptAligner | firstSpoken | method | private fun firstSpoken(sentences: List<SentenceUnit>, candidates: IntProgression): Int? | private | CMP_MATCH_UT_004_MT_007 |
| EffectiveRulesResolver | resolve | method | fun resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>,): EffectiveRules | public | CMP_MATCH_UT_005_MT_001 |
| EffectiveRulesResolver | keyOf | method | private fun keyOf(syllables: List<Syllable>): String | private | CMP_MATCH_UT_005_MT_002 |
| EffectiveRulesResolver | isValidRow | method | private fun isValidRow(term: Term): Boolean | private | CMP_MATCH_UT_005_MT_003 |
| EffectiveRulesResolver | appliesTo | method | private fun appliesTo(entry: RuleEntry, query: RulesQuery, platform: String): Boolean | private | CMP_MATCH_UT_005_MT_004 |
| EffectiveRulesResolver | dedupe | method | private fun dedupe(terms: List<Term>): List<Term> | private | CMP_MATCH_UT_005_MT_005 |
| EffectiveRulesResolver | mergePersonal | method | private fun mergePersonal(planned: List<Term>, applicable: List<Term>, personal: List<PersonalKeyword>): Merge | private | CMP_MATCH_UT_005_MT_006 |
| EffectiveRulesResolver | rowFor | method | private fun rowFor(keyword: List<Syllable>, bySaying: Map<String, List<Term>>): Term? | private | CMP_MATCH_UT_005_MT_008 |
| EffectiveRulesResolver | personalEntry | method | private fun personalEntry(id: String, phrase: String, level: Int): RuleEntry | private | CMP_MATCH_UT_005_MT_009 |
| EffectiveRulesResolver | mandatoryFor | method | private fun mandatoryFor(rules: List<MandatoryRule>, query: RulesQuery, platform: String): List<MandatoryRule> | private | CMP_MATCH_UT_005_MT_007 |
| EffectiveRulesResolver | sayings | method | private fun sayings(rows: List<Term>): Map<String, List<Term>> | private | CMP_MATCH_UT_005_MT_010 |
| RuleEntry | entryId | field | val entryId: String | public | model |
| RuleEntry | phrase | field | val phrase: String | public | model |
| RuleEntry | variants | field | val variants: List<String> | public | model |
| RuleEntry | severity | field | val severity: Int | public | model |
| RuleEntry | replacement | field | val replacement: String? | public | model |
| RuleEntry | matchMode | field | val matchMode: MatchMode | public | model |
| RuleEntry | source | field | val source: SourceLabel | public | model |
| RuleEntry | rowId | field | val rowId: Long | public | model |
| RuleEntry | platform | field | val platform: String | public | model |
| RuleEntry | category | field | val category: String | public | model |
| RuleEntry | sessionTypes | field | val sessionTypes: List<String>? | public | model |
| RuleEntry | versionAdded | field | val versionAdded: Int | public | model |
| RuleEntry | versionRemoved | field | val versionRemoved: Int? | public | model |
| RuleEntry | rationale | field | val rationale: String? | public | model |
| RuleEntry | sourceRef | field | val sourceRef: String? | public | model |
| AllowRule | entryId | field | val entryId: String | public | model |
| AllowRule | contextPhrase | field | val contextPhrase: String | public | model |
| MandatoryRule | phraseId | field | val phraseId: String | public | model |
| MandatoryRule | phrase | field | val phrase: String | public | model |
| MandatoryRule | category | field | val category: String | public | model |
| MandatoryRule | trigger | field | val trigger: MandatoryTrigger | public | model |
| MandatoryRule | intervalMin | field | val intervalMin: Int? | public | model |
| MandatoryRule | platform | field | val platform: String | public | model |
| MandatoryRule | sponsoredOnly | field | val sponsoredOnly: Boolean | public | model |
| DictionarySnapshot | version | field | val version: Int | public | model |
| DictionarySnapshot | entries | field | val entries: List<RuleEntry> | public | model |
| DictionarySnapshot | allowlist | field | val allowlist: List<AllowRule> | public | model |
| DictionarySnapshot | mandatory | field | val mandatory: List<MandatoryRule> | public | model |
| PersonalKeyword | id | field | val id: String | public | model |
| PersonalKeyword | phrase | field | val phrase: String | public | model |
| PersonalKeyword | severity | field | val severity: Int? | public | model |
| PersonalKeyword | ownerId | field | val ownerId: String | public | model |
| RulesQuery | platform | field | val platform: Platform | public | model |
| RulesQuery | categories | field | val categories: List<String> | public | model |
| RulesQuery | sessionType | field | val sessionType: SessionType | public | model |
| RulesQuery | dictVersion | field | val dictVersion: Int | public | model |
| RulesQuery | plan | field | val plan: Plan | public | model |
| RulesQuery | sponsored | field | val sponsored: Boolean | public | model |
| EffectiveRules | dictVersion | field | val dictVersion: Int | public | model |
| EffectiveRules | entries | field | val entries: List<RuleEntry> | public | model |
| EffectiveRules | allowlist | field | val allowlist: List<AllowRule> | public | model |
| EffectiveRules | mandatory | field | val mandatory: List<MandatoryRule> | public | model |
| EffectiveRules | excludedInvalidRows | field | val excludedInvalidRows: Int | public | model |
| EffectiveRules | excludedByPlan | field | val excludedByPlan: Int | public | model |
| EffectiveRules | excludedInvalidPersonal | field | val excludedInvalidPersonal: Int | public | model |
| MatchHit | entryId | field | val entryId: String | public | model |
| MatchHit | severity | field | val severity: Int | public | model |
| MatchHit | matchedText | field | val matchedText: String | public | model |
| MatchHit | startChar | field | val startChar: Int? | public | model |
| MatchHit | endChar | field | val endChar: Int? | public | model |
| MatchHit | replacement | field | val replacement: String? | public | model |
| MatchHit | source | field | val source: SourceLabel | public | model |
| MatchHit | allowlisted | field | val allowlisted: Boolean | public | model |
| MatchHit | basis | field | val basis: MatchBasis | public | model |
| CoverageResult | phraseId | field | val phraseId: String | public | model |
| CoverageResult | ratio | field | val ratio: Double | public | model |
| CoverageResult | covered | field | val covered: Boolean | public | model |
| CoverageResult | matchedSyllables | field | val matchedSyllables: Int | public | model |
| CoverageResult | phraseLength | field | val phraseLength: Int | public | model |
| ForbiddenIndex | NotReady | field | data object NotReady : ForbiddenIndex | public | model |
| ForbiddenIndex | Ready | field | class Ready : ForbiddenIndex | public | model |
| ForbiddenIndex | Ready.dictVersion | field | val dictVersion: Int | public | model |
| ForbiddenIndex | Ready.termCount | field | val termCount: Int | public | model |
| ForbiddenIndex | Ready.entries | field | val entries: List<RuleEntry> | internal | model |
| ForbiddenIndex | Ready.accentedTrie | field | val accentedTrie: TrieNode | internal | model |
| ForbiddenIndex | Ready.unaccentedTrie | field | val unaccentedTrie: TrieNode | internal | model |
| ForbiddenIndex | Ready.wildcardKeys | field | val wildcardKeys: TrieNode | internal | model |
| ForbiddenIndex | Ready.allowlistTrie | field | val allowlistTrie: TrieNode | internal | model |
| ForbiddenIndex | Ready.allowlistUnaccentedTrie | field | val allowlistUnaccentedTrie: TrieNode | internal | model |
| TrieNode | children | field | val children: Map<String, TrieNode> | internal | model |
| TrieNode | terms | field | val terms: List<TermRef> | internal | model |
| TrieNode | WILDCARD_KEY | field | const val WILDCARD_KEY: String | public | model |
| TermRef | entryIndex | field | val entryIndex: Int | internal | model |
| TermRef | variant | field | val variant: Boolean | internal | model |
| TermRef | shape | field | val shape: NumberShape | internal | model |
| NumberShape | joined | field | val joined: Long | internal | model |
| NumberShape | split | field | val split: Long | internal | model |
| NormalizedText | syllables | field | val syllables: List<Syllable> | public | model |
| NormalizedText | tokens | field | val tokens: List<NormToken> | public | model |
| NormalizedText | spokenLength | field | val spokenLength: Int | public | model |
| Syllable | accented | field | val accented: String | public | model |
| Syllable | unaccented | field | val unaccented: String | public | model |
| Syllable | tokenIndex | field | val tokenIndex: Int | public | model |
| Syllable | startChar | field | val startChar: Int | public | model |
| Syllable | endChar | field | val endChar: Int | public | model |
| Syllable | alternate | field | val alternate: String? | public | model |
| Syllable | alternateUnaccented | field | val alternateUnaccented: String? | public | model |
| Syllable | joinsNext | field | val joinsNext: Boolean | public | model |
| Syllable | fromDigits | field | val fromDigits: Boolean | public | model |
| Syllable | accentedForms | field | val accentedForms: List<String> | internal | model |
| Syllable | unaccentedForms | field | val unaccentedForms: List<String> | internal | model |
| NormToken | index | field | val index: Int | public | model |
| NormToken | startChar | field | val startChar: Int | public | model |
| NormToken | endChar | field | val endChar: Int | public | model |
| NormToken | digitForm | field | val digitForm: String? | public | model |
| NormToken | wordForm | field | val wordForm: List<String>? | public | model |
| SentenceUnit | index | field | val index: Int | public | model |
| SentenceUnit | text | field | val text: String | public | model |
| SentenceUnit | blockId | field | val blockId: String | public | model |
| AlignCursor | sentenceIndex | field | val sentenceIndex: Int | public | model |
| AlignCursor | syllableOffset | field | val syllableOffset: Int | public | model |
| AlignCursor | NONE | field | val NONE: AlignCursor | public | model |
| AlignRequest | recentText | field | val recentText: String | public | model |
| AlignRequest | sentences | field | val sentences: List<SentenceUnit> | public | model |
| AlignRequest | cursor | field | val cursor: AlignCursor | public | model |
| AlignResult | cursor | field | val cursor: AlignCursor | public | model |
| AlignResult | score | field | val score: Double | public | model |
| AlignResult | consecutiveSyllables | field | val consecutiveSyllables: Int | public | model |
| AlignResult | completedSentenceIndex | field | val completedSentenceIndex: Int? | public | model |
| AlignResult | scriptFinished | field | val scriptFinished: Boolean | public | model |
| AlignResult | status | field | val status: AlignStatus | public | model |
| AlignResult | movedBy | field | val movedBy: MoveSource | public | model |
| AlignResult | usedAsrSyllables | field | val usedAsrSyllables: Int | public | model |
| Platform | entries | field | enum class Platform { TIKTOK, SHOPEE, FACEBOOK, OTHER } | public | model |
| SessionType | entries | field | enum class SessionType { SALES, REVIEW, KNOWLEDGE } | public | model |
| Plan | entries | field | enum class Plan { FREE, PRO_MONTH, PRO_YEAR } | public | model |
| SourceLabel | entries | field | enum class SourceLabel { DICTIONARY, PERSONAL } | public | model |
| MatchMode | entries | field | enum class MatchMode { EXACT_SYLLABLE, FUZZY } | public | model |
| MatchBasis | entries | field | enum class MatchBasis { EXACT, VARIANT, UNACCENTED, FUZZY } | public | model |
| MandatoryTrigger | entries | field | enum class MandatoryTrigger { PER_PRODUCT, EVERY_N_MIN, SESSION_START } | public | model |
| IndexStatus | entries | field | enum class IndexStatus { READY, NOT_READY } | public | model |
| AlignStatus | entries | field | enum class AlignStatus { ALIGNED, NOT_ALIGNED, NO_SCRIPT, SCRIPT_FINISHED } | public | model |
| MoveSource | entries | field | enum class MoveSource { NONE, ALIGNMENT, USER_BACK, USER_FORWARD } | public | model |
| StepDirection | entries | field | enum class StepDirection { BACK, FORWARD } | public | model |
| MatcherLimits | UNACCENTED_MIN_SYLLABLES | field | const val UNACCENTED_MIN_SYLLABLES: Int | public | model |
| MatcherLimits | FUZZY_MIN_SYLLABLES | field | const val FUZZY_MIN_SYLLABLES: Int | public | model |
| MatcherLimits | ASR_WINDOW_SYLLABLES | field | const val ASR_WINDOW_SYLLABLES: Int | public | model |
| MatcherLimits | ALIGN_WINDOW_SENTENCES | field | const val ALIGN_WINDOW_SENTENCES: Int | public | model |
| MatcherLimits | MIN_RUN | field | const val MIN_RUN: Int | public | model |
| MatcherLimits | SCORE_ACCENTED | field | const val SCORE_ACCENTED: Double | public | model |
| MatcherLimits | SCORE_UNACCENTED | field | const val SCORE_UNACCENTED: Double | public | model |
| MatcherLimits | SCORE_WRONG | field | const val SCORE_WRONG: Double | public | model |
| MatcherLimits | COVERAGE_SPAN_FACTOR | field | const val COVERAGE_SPAN_FACTOR: Int | public | model |
| MatcherLimits | DEFAULT_PERSONAL_SEVERITY | field | const val DEFAULT_PERSONAL_SEVERITY: Int | public | model |
| MatcherLimits | MIN_SEVERITY | field | const val MIN_SEVERITY: Int | public | model |
| MatcherLimits | MAX_SEVERITY | field | const val MAX_SEVERITY: Int | public | model |
| MatcherLimits | MAX_SPOKEN_NUMBER | field | const val MAX_SPOKEN_NUMBER: Int | public | model |
| MatcherLimits | MAX_ALTERNATE_SYLLABLES | field | const val MAX_ALTERNATE_SYLLABLES: Int | public | model |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| calls | GuardianEngine | Matcher | depend | 1 → 1 | T-SEQ SEQ_LD_PhraseMatch_UC_001_Main_ExactAccentedHit_DD #2; SAD R-11 |
| calls | MandatoryPhraseTracker | Matcher | depend | 1 → 1 | T-SEQ SEQ_LD_PhraseMatch_UC_003_Main_CoverageRatio_DD #2; SAD R-12 |
| calls | ScriptScanner | Matcher | depend | 1 → 1 | T-SEQ SEQ_LD_PhraseMatch_UC_001_Alt_LocateInWrittenText_DD #2; SAD R-13 |
| calls | TeleprompterEngine | ScriptAligner | depend | 1 → 1 | T-SEQ SEQ_LD_ScriptAlign_UC_001_Main_AccentedAdvance_DD #2; SAD R-14 |
| calls | SessionRulesLoader | EffectiveRulesResolver | depend | 1 → 1 | T-SEQ SEQ_LD_EffectiveRules_UC_001_Main_ResolveTikTokSales_DD #6; SAD R-05 |
| calls | GuardianEngine | EffectiveRulesResolver | depend | 1 → 1 | T-SEQ SEQ_LD_PhraseMatch_UC_002_Main_BuildSessionIndex_DD #6; SAD R-10 |
| calls | Matcher | PhraseIndexBuilder | compose | 1 → 1 | 3.1.6.1 buildIndex; SAD R-15 |
| calls | Matcher | TextNormalizer | depend | 1 → 1 | 3.1.6.6 search; SAD R-16 |
| calls | PhraseIndexBuilder | TextNormalizer | depend | 1 → 1 | 3.3.6.1 build; SAD R-17 |
| calls | ScriptAligner | TextNormalizer | depend | 1 → 1 | 3.4.6.1 align; SAD R-18 |
| calls | EffectiveRulesResolver | TextNormalizer | depend | 1 → 1 | 3.5.6.2 keyOf; SAD R-19 |
| uses | Matcher | ForbiddenIndex | depend | 1 → 0..1 | 3.1.6.2 Input index |
| uses | Matcher | MatchHit | depend | 1 → * | 3.1.6.2 Return |
| uses | Matcher | CoverageResult | depend | 1 → 1 | 3.1.6.4 Return |
| uses | Matcher | MandatoryRule | depend | 1 → 1 | 3.1.6.4 Input phrase |
| uses | Matcher | EffectiveRules | depend | 1 → 1 | 3.1.6.1 Input rules |
| uses | Matcher | IndexStatus | depend | 1 → 1 | 3.1.6.5 Return |
| uses | Matcher | MatchBasis | depend | 1 → 1 | 3.1.6.8 walk |
| uses | PhraseIndexBuilder | EffectiveRules | depend | 1 → 1 | 3.3.6.1 Input rules |
| uses | PhraseIndexBuilder | ForbiddenIndex | depend | 1 → 1 | 3.3.6.1 Return |
| uses | PhraseIndexBuilder | MatcherLimits | depend | 1 → 1 | 3.3.5 length thresholds of BR-007 |
| uses | PhraseIndexBuilder | TermRef | depend | 1 → * | 3.3.6.2 insert |
| uses | PhraseIndexBuilder | TrieNode | depend | 1 → * | 3.3.6.3 freeze |
| uses | PhraseIndexBuilder | MatchMode | depend | 1 → 1 | 3.3.6.1 wildcard keys for FUZZY |
| uses | TextNormalizer | NormalizedText | depend | 1 → 1 | 3.2.6.1 Return |
| uses | TextNormalizer | NumberShape | depend | 1 → 1 | 3.2.5 number shape |
| uses | TextNormalizer | MatcherLimits | depend | 1 → 1 | 3.2.5 MAX_SPOKEN_NUMBER, MAX_ALTERNATE_SYLLABLES |
| compose | TermRef | NumberShape | compose | 1 → 1 | field shape |
| compose | NormalizedText | Syllable | compose | 1 → * | field syllables |
| compose | NormalizedText | NormToken | compose | 1 → * | field tokens |
| uses | ScriptAligner | AlignRequest | depend | 1 → 1 | 3.4.6.1 Input |
| uses | ScriptAligner | AlignResult | depend | 1 → 1 | 3.4.6.1 Return |
| uses | ScriptAligner | StepDirection | depend | 1 → 1 | 3.4.6.2 Input |
| uses | ScriptAligner | MatcherLimits | depend | 1 → 1 | 3.4.5 window and scores |
| compose | AlignRequest | SentenceUnit | compose | 1 → * | field sentences |
| compose | AlignRequest | AlignCursor | compose | 1 → 1 | field cursor |
| compose | AlignResult | AlignCursor | compose | 1 → 1 | field cursor |
| uses | AlignResult | AlignStatus | depend | 1 → 1 | field status |
| uses | AlignResult | MoveSource | depend | 1 → 1 | field movedBy |
| uses | EffectiveRulesResolver | RulesQuery | depend | 1 → 1 | 3.5.6.1 Input |
| uses | EffectiveRulesResolver | DictionarySnapshot | depend | 1 → 1 | 3.5.6.1 Input |
| uses | EffectiveRulesResolver | PersonalKeyword | depend | 1 → * | 3.5.6.1 Input |
| uses | EffectiveRulesResolver | EffectiveRules | depend | 1 → 1 | 3.5.6.1 Return |
| uses | RulesQuery | Platform | depend | 1 → 1 | field platform |
| uses | RulesQuery | SessionType | depend | 1 → 1 | field sessionType |
| uses | RulesQuery | Plan | depend | 1 → 1 | field plan |
| compose | EffectiveRules | RuleEntry | compose | 1 → * | field entries |
| compose | EffectiveRules | AllowRule | compose | 1 → * | field allowlist |
| compose | EffectiveRules | MandatoryRule | compose | 1 → * | field mandatory |
| uses | RuleEntry | SourceLabel | depend | 1 → 1 | field source |
| uses | MatchHit | SourceLabel | depend | 1 → 1 | field source |
| uses | MandatoryRule | MandatoryTrigger | depend | 1 → 1 | field trigger |

*Description:* Năm unit đều ở layer domain và là Kotlin thuần: module không phụ thuộc module nào khác và không phụ thuộc Android. `Matcher` là cửa vào duy nhất cho việc dựng chỉ mục và tra cụm; `ScriptAligner` và `EffectiveRulesResolver` được bên gọi dùng trực tiếp. Các lớp `External` thuộc module khác và chỉ xuất hiện trong sequence. Gói của module không có đoạn `.domain` vì SAD đã đóng băng tên gói.

## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | CMP_MATCH_UT_001 | Matcher | Dựng chỉ mục luật cho phiên, tìm cụm từ cấm trong văn bản ASR và văn bản viết, đo độ phủ câu bắt buộc. | CMP-MATCH | LD_PhraseMatch_UC_001, LD_PhraseMatch_UC_002, LD_PhraseMatch_UC_003 |
| 2 | CMP_MATCH_UT_002 | TextNormalizer | Biến văn bản thành âm tiết NFC chữ thường với dạng có dấu, không dấu và vị trí trong văn bản gốc. | CMP-MATCH-NORM | LD_TextNormalize_UC_001 |
| 3 | CMP_MATCH_UT_003 | PhraseIndexBuilder | Dựng các trie âm tiết, khóa wildcard và allowlist bất biến từ luật hiệu lực (BR-006, BR-007). | CMP-MATCH-IDX | LD_PhraseMatch_UC_002 |
| 4 | CMP_MATCH_UT_004 | ScriptAligner | Căn chỉnh văn bản ASR gần nhất với kịch bản và dịch con trỏ đọc; lùi hoặc tiến một câu theo yêu cầu. | CMP-MATCH-ALIGN | LD_ScriptAlign_UC_001, LD_ScriptAlign_UC_002 |
| 5 | CMP_MATCH_UT_005 | EffectiveRulesResolver | Tính luật hiệu lực của phiên theo BR-001 và BR-003, hợp nhất từ khóa riêng của chủ phiên. | CMP-MATCH-RULES | LD_EffectiveRules_UC_001, LD_EffectiveRules_UC_002 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| 1 | RuleEntry | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver; SAD SP-06; NEW |
| 2 | AllowRule | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver; SAD A-F05-110; NEW |
| 3 | MandatoryRule | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: Matcher; SAD SP-04; NEW |
| 4 | DictionarySnapshot | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver; SAD SP-07; NEW |
| 5 | PersonalKeyword | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver; SAD SP-15; NEW |
| 6 | RulesQuery | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver; SAD SP-06; NEW |
| 7 | EffectiveRules | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: EffectiveRulesResolver → Matcher; NEW |
| 8 | MatchHit | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: Matcher; SAD SP-04; NEW |
| 9 | CoverageResult | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: Matcher; SAD SP-04; NEW |
| 10 | ForbiddenIndex | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: PhraseIndexBuilder → Matcher; NEW |
| 11 | TrieNode | Supporting | Kiểu hỗ trợ / hằng số — không có hành vi nghiệp vụ | Owner: ForbiddenIndex; NEW |
| 12 | TermRef | Supporting | Kiểu hỗ trợ / hằng số — không có hành vi nghiệp vụ | Owner: ForbiddenIndex; NEW |
| 13 | NumberShape | Supporting | Kiểu hỗ trợ / hằng số — không có hành vi nghiệp vụ | Owner: TextNormalizer → TermRef; NEW |
| 14 | NormalizedText | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: TextNormalizer; NEW |
| 15 | Syllable | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: TextNormalizer; NEW |
| 16 | NormToken | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: TextNormalizer; NEW |
| 17 | SentenceUnit | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: ScriptAligner; SAD SP-05; NEW |
| 18 | AlignCursor | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: ScriptAligner; SAD SP-05; NEW |
| 19 | AlignRequest | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: ScriptAligner; SAD SP-05; NEW |
| 20 | AlignResult | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: ScriptAligner; SAD SP-05; NEW |
| 21 | Platform | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: RulesQuery (A-F05-200); NEW |
| 22 | SessionType | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: RulesQuery (A-F05-200); NEW |
| 23 | Plan | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: RulesQuery (A-F05-200); NEW |
| 24 | SourceLabel | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: RuleEntry, MatchHit; NEW |
| 25 | MatchMode | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: RuleEntry; NEW |
| 26 | MatchBasis | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: MatchHit; NEW |
| 27 | MandatoryTrigger | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: MandatoryRule; NEW |
| 28 | IndexStatus | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: Matcher; NEW |
| 29 | AlignStatus | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: AlignResult; NEW |
| 30 | MoveSource | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: AlignResult; NEW |
| 31 | StepDirection | Model | Kiểu dữ liệu — không có hành vi nghiệp vụ | Owner: ScriptAligner; NEW |
| 32 | MatcherLimits | Supporting | Kiểu hỗ trợ / hằng số — không có hành vi nghiệp vụ | Owner: mọi unit; NEW |

# 3 Software Unit Specifications
Đặc tả năm unit của module `matcher`. Mọi hàm đều đồng bộ, không dùng coroutine, không I/O, không ghi log.

## 3.1 Matcher
Cửa vào của việc so khớp cụm từ; hiện thực shared port SP-04.

- Unit ID: CMP_MATCH_UT_001
- Description: Single entry point of phrase matching: index, forbidden-term search, coverage and index status.
- SWE.1 Reference: LD_PhraseMatch_UC_001, LD_PhraseMatch_UC_002, LD_PhraseMatch_UC_003
- SWE.2 Reference: CMP-MATCH

### 3.1.1 Responsibility
Unit dựng chỉ mục luật cho phiên qua `PhraseIndexBuilder`, tìm cụm từ cấm trong văn bản ASR hoặc văn bản viết và trả một `MatchHit` cho mỗi lần xuất hiện, loại hit nằm trong ngữ cảnh allowlist. Unit cũng đếm số âm tiết của câu bắt buộc có trong văn bản và cho biết chỉ mục đã sẵn sàng chưa.

### 3.1.2 Internal State
This unit is stateless — no persistent attributes. Chỉ mục (NotReady / Ready / đã thả) do bên gọi giữ (A-F05-117).

### 3.1.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | ForbiddenIndex | sealed interface | NotReady; Ready(dictVersion, termCount, entries, accentedTrie, unaccentedTrie, wildcardKeys, allowlistTrie, allowlistUnaccentedTrie) | Chỉ mục bất biến mà bên gọi giữ và truyền lại. | SWE.3-Defined — Source: SAD §2.4.1. Reason: trie allowlist không dấu thêm theo A-009. |
| 2 | MatchHit | data class | entryId; severity; matchedText; startChar; endChar; replacement; source; allowlisted; basis | Một lần trùng khớp. | Aggregate — Source: SAD §2.4.1 (SP-04). Reason: kết quả của findForbidden và scanWritten. |
| 3 | CoverageResult | data class | phraseId; ratio; covered; matchedSyllables; phraseLength | Độ phủ một câu bắt buộc. | Aggregate — Source: SAD §2.4.1 (SP-04). Reason: kết quả của coverage. |
| 4 | IndexStatus | enum class | READY, NOT_READY | Trạng thái chỉ mục. | SWE.3-Defined — Source: SAD §2.4 hàng 5. |
| 5 | Candidate | private data class | entryIndex; from; to; basis | Một đoạn âm tiết [from, to) trùng một cụm. | SWE.3-Defined — Source: CMP_MATCH_UT_001_MT_007. Reason: trạng thái trung gian của một lần tra. |

### 3.1.4 Global Variable / Shared Data Analysis

| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| 1 | Chỉ mục được truyền vào (ForbiddenIndex.Ready) | ForbiddenIndex | Read | CMP_MATCH_UT_003 (tạo ra) | Bất biến sau khi dựng; không cần khóa. Bên gọi công bố tham chiếu bằng StateFlow hoặc AtomicReference (SAD §3.3) |

### 3.1.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Tra trie theo âm tiết | Tìm mọi cụm cấm trong một văn bản | Chuẩn hóa; từ mỗi vị trí bắt đầu, đi trie có dấu (EXACT hoặc VARIANT), trie không dấu (UNACCENTED) và trie wildcard (FUZZY, mỗi khóa đúng một ký tự đại diện nên chỉ cho sai 1 âm tiết). Ở âm tiết có hai cách đọc thì đi cả hai. Đoạn trùng chỉ được ghi khi không cắt giữa một số (PROP-03 M1, `TextNormalizer.fitsNumbers`). Chi phí O(n × L) với n âm tiết, L độ dài cụm dài nhất. | CMP_MATCH_UT_001_MT_006, CMP_MATCH_UT_001_MT_007, CMP_MATCH_UT_001_MT_008, CMP_MATCH_UT_001_MT_009 |
| 2 | Gộp lần xuất hiện và allowlist | Một hit cho mỗi lần xuất hiện (A-F05-207) | Theo từng entry, chọn tham lam theo cơ sở mạnh nhất rồi đoạn dài nhất, bỏ đoạn chồng lấn (theo vị trí ký tự); sau đó bỏ hit nằm trọn trong một ngữ cảnh allowlist của chính entry đó. Hit UNACCENTED được so thêm với ngữ cảnh không dấu. | CMP_MATCH_UT_001_MT_010, CMP_MATCH_UT_001_MT_011, CMP_MATCH_UT_001_MT_006 |
| 3 | Đo độ phủ bằng dãy con chung dài nhất | Tỷ lệ âm tiết của câu bắt buộc có trong văn bản (FR-LIVE-007) | Trượt một đoạn dài 2 × độ dài câu trên văn bản; với mỗi đoạn tính LCS (âm tiết có dấu, hoặc không dấu khi câu từ 3 âm tiết; số viết bằng chữ số bằng cả hai cách đọc); lấy lớn nhất; ratio làm tròn 0.001. | CMP_MATCH_UT_001_MT_004, CMP_MATCH_UT_001_MT_012 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Aho-Corasick trên âm tiết | Phải dựng liên kết thất bại cho ba trie; văn bản partial ngắn nên duyệt từ mỗi vị trí đã đủ. |
| 2 | Khoảng cách Levenshtein trên toàn văn bản | O(số cụm × độ dài văn bản) và cho phép nhiều hơn 1 âm tiết sai (BR-007). |

### 3.1.6 Interface Specification
#### 3.1.6.1 buildIndex
- Method ID: CMP_MATCH_UT_001_MT_001
- Signature: `fun buildIndex(rules: EffectiveRules): ForbiddenIndex`
- Description: Build the in-memory rule index of a session.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| rules | SIG_Matcher_002 | Luật hiệu lực của phiên |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| index | SIG_Matcher_003 | Chỉ mục Ready |

- Return

| **Type** | **Description** |
| --- | --- |
| ForbiddenIndex | Luôn là ForbiddenIndex.Ready |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | CPU-bound, không suspend; bên gọi chọn Dispatchers.Default (SAD §3.3) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | termCount bằng số entry có ít nhất một âm tiết; 0 luật cho chỉ mục Ready rỗng |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| PHRASE_WITHOUT_SYLLABLE | Cụm của một entry không có chữ hay số | Bỏ qua entry đó | Không cần xử lý |


#### 3.1.6.2 findForbidden
- Method ID: CMP_MATCH_UT_001_MT_002
- Signature: `fun findForbidden(text: String, index: ForbiddenIndex): List<MatchHit>`
- Description: Find the forbidden terms of an ASR text; one MatchHit for every occurrence.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Partial hoặc final của ASR |
| index | SIG_Matcher_003 | Chỉ mục của phiên |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| hits | SIG_Matcher_004 | Danh sách hit |
| severity | SIG_Matcher_007 | Mức của từng hit |
| replacement | SIG_Matcher_008 | Cách nói thay thế của từng hit |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MatchHit> | Rỗng khi không có hit hoặc chỉ mục chưa sẵn sàng |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Pure CPU, not main-safe: the caller picks the dispatcher (GuardianEngine: AppDispatchers.matcher, Default limited to 1 thread); 50 ms at p95 per call (LD_NFR_PERFORMANCE_151) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không hit nào nằm trong allowlist của entry đó; văn bản không bị lưu hay log |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| NOT_READY | index là ForbiddenIndex.NotReady | Trả danh sách rỗng ngay, không tra | Hỏi indexStatus; coi văn bản là chưa kiểm, không coi là sạch (A-SP-51) |


#### 3.1.6.3 scanWritten
- Method ID: CMP_MATCH_UT_001_MT_003
- Signature: `fun scanWritten(text: String, index: ForbiddenIndex): List<MatchHit>`
- Description: Find the forbidden terms of a written text with character offsets on the original text.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản viết (khối kịch bản, văn bản tự do) |
| index | SIG_Matcher_003 | Chỉ mục |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| hits | SIG_Matcher_004 | Danh sách hit có startChar, endChar |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MatchHit> | Cùng quy tắc với findForbidden |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Bên gọi chọn Dispatchers.Default |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | startChar, endChar chỉ đúng vị trí trên chuỗi đầu vào, kể cả khi đầu vào ở dạng NFD |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| NOT_READY | index là ForbiddenIndex.NotReady | Trả danh sách rỗng | Hiển thị "index not ready", đánh dấu chưa kiểm |


#### 3.1.6.4 coverage
- Method ID: CMP_MATCH_UT_001_MT_004
- Signature: `fun coverage(text: String, phrase: MandatoryRule): CoverageResult`
- Description: Count the syllables of a mandatory phrase found in order within a span of the text.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản ASR hoặc kịch bản |
| phrase | SIG_Matcher_005 | Câu bắt buộc |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| result | SIG_Matcher_006 | Số âm tiết khớp và độ dài câu |
| ratio | SIG_Matcher_019 | Tỷ lệ |

- Return

| **Type** | **Description** |
| --- | --- |
| CoverageResult | covered chỉ true khi đủ mọi âm tiết |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Pure CPU, not main-safe: the caller picks the dispatcher (GuardianEngine: AppDispatchers.matcher, Default limited to 1 thread); 50 ms at p95 per call (LD_NFR_PERFORMANCE_151) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Mỗi âm tiết của câu được tính tối đa một lần |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| EMPTY_PHRASE | Câu không có âm tiết | ratio 0.0, covered false, phraseLength 0 | Bỏ qua câu đó |


#### 3.1.6.5 indexStatus
- Method ID: CMP_MATCH_UT_001_MT_005
- Signature: `fun indexStatus(index: ForbiddenIndex): IndexStatus`
- Description: Tell whether an index is ready.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| index | SIG_Matcher_003 | Chỉ mục đang giữ |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| status | SIG_Matcher_009 | Trạng thái |

- Return

| **Type** | **Description** |
| --- | --- |
| IndexStatus | READY hoặc NOT_READY |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Gọi được trên mọi thread |


#### 3.1.6.6 search
- Method ID: CMP_MATCH_UT_001_MT_006
- Signature: `private fun search(text: String, index: ForbiddenIndex.Ready): List<MatchHit>`
- Description: Run one lookup: normalize, collect candidates, merge, drop allowlisted, sort.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản cần tra |
| index | SIG_Matcher_003 | Chỉ mục Ready |

- Return

| **Type** | **Description** |
| --- | --- |
| List<MatchHit> | Sắp theo startChar, rồi severity giảm, rồi entryId |


#### 3.1.6.7 findCandidates
- Method ID: CMP_MATCH_UT_001_MT_007
- Signature: `private fun findCandidates(syllables: List<Syllable>, index: ForbiddenIndex.Ready): List<Candidate>`
- Description: Look up every start position in the three tries.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Candidate> | Mọi đoạn trùng, có thể chồng lấn |


#### 3.1.6.8 walk
- Method ID: CMP_MATCH_UT_001_MT_008
- Signature: `private fun walk(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, basis: MatchBasis, found: MutableList<Candidate>,)`
- Description: Follow one trie from a start position, trying every reading of each syllable, and record every term that ends on the way without cutting a number.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Khớp chính xác một variant được ghi là VARIANT |
| 2 | Không đoạn nào bắt đầu hoặc kết thúc giữa một số (PROP-03 M1) |


#### 3.1.6.9 walkFuzzy
- Method ID: CMP_MATCH_UT_001_MT_009
- Signature: `private fun walkFuzzy(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, found: MutableList<Candidate>,)`
- Description: Follow the wildcard trie, taking the literal children and the wildcard child.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Mọi term đạt tới khác văn bản tối đa 1 âm tiết, và âm tiết đó không thuộc một số hay "phần trăm" của term (PROP-03 M2) |
| 2 | Không đoạn nào bắt đầu hoặc kết thúc giữa một số |


#### 3.1.6.10 merge
- Method ID: CMP_MATCH_UT_001_MT_010
- Signature: `private fun merge(found: List<Candidate>, syllables: List<Syllable>, entries: List<RuleEntry>): List<Candidate>`
- Description: Keep one candidate per occurrence of an entry (strongest basis, then longest span).
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Candidate> | Không còn đoạn chồng lấn của cùng một entry |


#### 3.1.6.11 contextSpans
- Method ID: CMP_MATCH_UT_001_MT_011
- Signature: `private fun contextSpans(root: TrieNode, syllables: List<Syllable>, keys: List<List<String>>): List<Candidate>`
- Description: Return the spans of the text that are allowlist contexts.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Candidate> | Đoạn allowlist kèm entry sở hữu |


#### 3.1.6.12 countInOrder
- Method ID: CMP_MATCH_UT_001_MT_012
- Signature: `private fun countInOrder(wanted: List<Syllable>, spoken: List<Syllable>): Int`
- Description: Longest common subsequence of the phrase and a text span.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Int | 0 .. độ dài câu |


### 3.1.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.1.2).

## 3.2 TextNormalizer
Nền của mọi so khớp và căn chỉnh (BR-006 bước 1 và 2).

- Unit ID: CMP_MATCH_UT_002
- Description: Turn a text into lower-case NFC syllables with accented and unaccented forms, input positions and number marks.
- SWE.1 Reference: LD_TextNormalize_UC_001
- SWE.2 Reference: CMP-MATCH-NORM

### 3.2.1 Responsibility
Unit tách văn bản thành token, chuẩn hóa NFC chữ thường, bỏ dấu câu, đọc số nguyên và "%" thành chữ và giữ cả dạng số. Mỗi âm tiết giữ dạng có dấu, dạng không dấu, khoảng ký tự của token, cách đọc thứ hai (chỉ số viết bằng chữ số), dấu thanh đặt một chỗ, và dấu cho biết nó cùng một số với âm tiết kế tiếp (PROP-03 M1, M2, M3, M5). Unit cũng cung cấp các phép về số cho việc dựng chỉ mục, so khớp và gộp từ khóa.

### 3.2.2 Internal State
This unit is stateless — no persistent attributes (chỉ có bảng hằng số trong companion object).

### 3.2.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | NormalizedText | data class | syllables: List<Syllable>; tokens: List<NormToken>; spokenLength: Int | Kết quả chuẩn hóa. | SWE.3-Defined — Source: SAD §2.4.1. |
| 2 | Syllable | data class | accented; unaccented; tokenIndex; startChar; endChar; alternate?; alternateUnaccented?; joinsNext; fromDigits | Một âm tiết đọc. | SWE.3-Defined — Source: SAD §2.4.1 (A-F05-212, A-F05-213). |
| 3 | NormToken | data class | index; startChar; endChar; digitForm: String?; wordForm: List<String>? | Một token; digitForm chỉ có với số, wordForm có với số được đọc và "%". | SWE.3-Defined — Source: SRS LD_TextNormalize_UC_001_SC_ALTERNATE_001. |
| 4 | NumberShape | internal data class | joined: Long; split: Long | Cách các số của một cụm được cắt. | SWE.3-Defined — Source: CMP_MATCH_UT_002_MT_015 (A-027). |
| 5 | Reading | private data class | word: String; alternate: String? | Một âm tiết đọc số và cách đọc thứ hai. | SWE.3-Defined — Source: CMP_MATCH_UT_002_MT_006. |

### 3.2.4 Global Variable / Shared Data Analysis

This unit does not access any global or shared data.

### 3.2.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Tách token | Giữ vị trí ký tự trong chuỗi gốc | Chữ, số và dấu kết hợp tạo token; "%" là một token riêng, đọc "phần trăm" (PROP-03 M2); ký tự khác ngăn token, trừ dấu chấm hoặc phẩy theo sau bởi đúng 3 chữ số (nhóm nghìn). Đơn vị viết liền sau số có nhóm nghìn ("199.000đ") là token riêng (A-005). | CMP_MATCH_UT_002_MT_004, CMP_MATCH_UT_002_MT_001 |
| 2 | Đọc số | Số và chữ so được với nhau (BR-006 bước 1, PROP-03 M3) | Số nguyên 0 đến 999.999 đọc theo nhóm nghìn và trăm; cách đọc chính là cách chuẩn ("lăm" sau hàng chục, "mốt" từ 21, "linh", "nghìn"), cách thứ hai ("năm", "một", "tư", "lẻ", "ngàn") được giữ cạnh nó (A-025). Chữ viết sẵn giữ nguyên, không sinh cách đọc thứ hai. Số có số 0 đứng đầu hoặc lớn hơn giữ nguyên dạng số. | CMP_MATCH_UT_002_MT_005, CMP_MATCH_UT_002_MT_006, CMP_MATCH_UT_002_MT_007 |
| 3 | Bỏ dấu và đặt dấu thanh | Dạng không dấu; hai kiểu đặt dấu là một (PROP-03 M5) | Không dấu: NFD, bỏ ký tự nhóm Mn, đổi đ thành d. Âm tiết mở kết thúc "oa", "oe", "uy" có thanh ở nguyên âm sau được chuyển thanh về nguyên âm trước ("hoà" thành "hòa"), trừ "u" của "qu" (A-030). Chỉ `nfc` và `nfd` gọi java.text.Normalizer (A-F05-202). | CMP_MATCH_UT_002_MT_002, CMP_MATCH_UT_002_MT_003, CMP_MATCH_UT_002_MT_008, CMP_MATCH_UT_002_MT_009 |
| 4 | Ranh giới số | Một kết quả khớp không cắt giữa một số (PROP-03 M1) | Hai âm tiết cạnh nhau cùng một số khi: cùng một token chữ số; hai token chữ số nối bằng dấu thập phân; hoặc theo ngữ pháp số (đứng trước bậc trăm, nghìn, triệu, tỷ, mươi; sau mười và mươi; linh, lẻ; phẩy; rưỡi; dạng tắt "trăm hai", "hai lăm"). Để không sinh bỏ sót: "mười năm" và "trăm năm" là năm (tuổi); chữ số là số đã trọn, chỉ bậc số, rưỡi, phẩy, linh nối tiếp được; từ đếm sau chữ số của dạng tắt mở số mới ("nghìn bảy ngày"); "triệu chứng", "tỷ lệ", "phần trăm" không là bậc số. Sau bậc số, "một" còn là mạo từ: chỉ nối khi theo sau là bậc số, hết văn bản, "đồng" hoặc từ đệm ("99 nghìn một cặp" là 99 000 một cặp); "một trong những / các" sau "mười", "mươi" là "một trong số" (A-026, A-028). | CMP_MATCH_UT_002_MT_010, CMP_MATCH_UT_002_MT_011, CMP_MATCH_UT_002_MT_012, CMP_MATCH_UT_002_MT_013, CMP_MATCH_UT_002_MT_001 |
| 5 | Khớp hình dạng số | Không để "10 năm" khớp "15" | Mỗi cụm ghi hai mặt nạ bit: cặp âm tiết cùng một số, và cặp hàng chục + đơn vị thuộc hai số có một bên viết bằng chữ số. Đoạn văn bản khớp cụm khi không cắt số ở hai đầu và hai bên không mâu thuẫn ở cặp hàng chục + đơn vị (A-027). | CMP_MATCH_UT_002_MT_015, CMP_MATCH_UT_002_MT_016, CMP_MATCH_UT_002_MT_017 |
| 6 | Mở rộng cách đọc và âm tiết cố định | Lập chỉ mục cho số; fuzzy không nới số (PROP-03 M2, M3) | Sinh mọi tổ hợp hai cách đọc, tối đa MAX_ALTERNATE_SYLLABLES = 6 âm tiết (64 dạng). Âm tiết của số, từ chỉ chữ số (trừ "không"), bậc số và "phần trăm" không được khóa wildcard thay (A-029). | CMP_MATCH_UT_002_MT_014, CMP_MATCH_UT_002_MT_018 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Regex tách từ \\W+ | Mất vị trí ký tự và tách sai chuỗi NFD (dấu kết hợp không phải ký tự chữ). |
| 2 | Bảng bỏ dấu viết tay | Dễ thiếu ký tự; NFD của JVM đã đủ. |
| 3 | Đổi cả số trong văn bản thành giá trị rồi so giá trị | Mất đơn vị âm tiết mà ngưỡng BR-007, khớp không dấu, fuzzy và cửa sổ 12 âm tiết của bộ căn chỉnh cần (A-025). |
| 4 | Đổi chữ "lăm", "mốt", "tư" của văn bản về "năm", "một", "bốn" | "mười lăm" và "mười năm" thành một, tạo báo nhầm mới (A-025). |

### 3.2.6 Interface Specification
#### 3.2.6.1 normalize
- Method ID: CMP_MATCH_UT_002_MT_001
- Signature: `fun normalize(text: String): NormalizedText`
- Description: Normalize a text into syllables with accented and unaccented forms and number marks.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản bất kỳ |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| result | SIG_Matcher_018 | Âm tiết, token và độ dài đọc |

- Return

| **Type** | **Description** |
| --- | --- |
| NormalizedText | spokenLength bằng số âm tiết |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàm thuần, gọi được trên mọi dispatcher (A-F05-208) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không chữ hoa, không dấu câu; chuỗi NFD và NFC cho cùng âm tiết; văn bản không bị lưu |
| 2 | joinsNext của âm tiết cuối luôn false |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| NO_SYLLABLE | Văn bản không có chữ hay số | spokenLength 0, danh sách rỗng | Coi là không có gì để tra |


#### 3.2.6.2 nfc
- Method ID: CMP_MATCH_UT_002_MT_002
- Signature: `internal fun nfc(value: String): String`
- Description: Compose a string to NFC (one of the two JVM normalizer call sites).
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String | Chuỗi NFC |


#### 3.2.6.3 nfd
- Method ID: CMP_MATCH_UT_002_MT_003
- Signature: `internal fun nfd(value: String): String`
- Description: Decompose a string to NFD (one of the two JVM normalizer call sites).
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String | Chuỗi NFD |


#### 3.2.6.4 scanTokens
- Method ID: CMP_MATCH_UT_002_MT_004
- Signature: `private fun scanTokens(text: String): List<IntRange>`
- Description: Return the character ranges of the tokens; "%" is a token.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản |

- Return

| **Type** | **Description** |
| --- | --- |
| List<IntRange> | Theo thứ tự trong chuỗi |


#### 3.2.6.5 numberDigits
- Method ID: CMP_MATCH_UT_002_MT_005
- Signature: `private fun numberDigits(surface: String): String?`
- Description: Return the digits of a number token without group marks.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String? | null khi token không phải số |


#### 3.2.6.6 readNumber
- Method ID: CMP_MATCH_UT_002_MT_006
- Signature: `private fun readNumber(value: Int): List<Reading>`
- Description: Read an integer from 0 to 999 999 as Vietnamese syllables with their second readings.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Reading> | Âm tiết đọc số |


#### 3.2.6.7 readHundreds
- Method ID: CMP_MATCH_UT_002_MT_007
- Signature: `private fun readHundreds(value: Int, full: Boolean): List<Reading>`
- Description: Read a group from 1 to 999.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Reading> | Âm tiết của nhóm |


#### 3.2.6.8 unaccent
- Method ID: CMP_MATCH_UT_002_MT_008
- Signature: `private fun unaccent(accented: String): String`
- Description: Remove the diacritics of a syllable and write đ as d.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String | Dạng không dấu |


#### 3.2.6.9 placeTone
- Method ID: CMP_MATCH_UT_002_MT_009
- Signature: `private fun placeTone(word: String): String`
- Description: Write the tone mark of an open syllable ending in oa, oe or uy on the first vowel.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String | Âm tiết với một chỗ đặt dấu |


#### 3.2.6.10 sameNumber
- Method ID: CMP_MATCH_UT_002_MT_010
- Signature: `private fun sameNumber(text: String, syllables: List<Syllable>, words: List<String>, i: Int): Boolean`
- Description: Tell whether two neighbouring syllables belong to one number.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi cùng một số |


#### 3.2.6.11 joinsWords
- Method ID: CMP_MATCH_UT_002_MT_011
- Signature: `private fun joinsWords(words: List<String>, i: Int): Boolean`
- Description: Apply the Vietnamese number grammar to two neighbouring words.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi từ sau tiếp nối số của từ trước |


#### 3.2.6.12 shortFormAfterScale
- Method ID: CMP_MATCH_UT_002_MT_012
- Signature: `private fun shortFormAfterScale(words: List<String>, i: Int): Boolean`
- Description: Tell whether the word after a scale word continues the number.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | false khi từ đó mở một số mới |


#### 3.2.6.13 isScale
- Method ID: CMP_MATCH_UT_002_MT_013
- Signature: `private fun isScale(words: List<String>, i: Int): Boolean`
- Description: Tell whether a word is a scale of a number.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi là bậc số |


#### 3.2.6.14 readings
- Method ID: CMP_MATCH_UT_002_MT_014
- Signature: `internal fun readings(syllables: List<Syllable>): List<List<Syllable>>`
- Description: Return every way to say the syllables of a term, at most 2 to the 6th.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<List<Syllable>> | Dạng đầu là cách đọc chính |


#### 3.2.6.15 shapeOf
- Method ID: CMP_MATCH_UT_002_MT_015
- Signature: `internal fun shapeOf(syllables: List<Syllable>): NumberShape`
- Description: Record how the numbers of a term are cut.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| NumberShape | Hai mặt nạ bit, tối đa 64 cặp |


#### 3.2.6.16 fitsNumbers
- Method ID: CMP_MATCH_UT_002_MT_016
- Signature: `internal fun fitsNumbers(syllables: List<Syllable>, from: Int, to: Int, shape: NumberShape): Boolean`
- Description: Tell whether a span of syllables may be a term without cutting or regrouping numbers.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi đoạn hợp lệ |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | 0 <= from < to <= số âm tiết; span dài bằng cụm có shape đó |


#### 3.2.6.17 cutsAfterTens
- Method ID: CMP_MATCH_UT_002_MT_017
- Signature: `private fun cutsAfterTens(syllables: List<Syllable>, i: Int): Boolean`
- Description: Tell whether a tens word and a unit word belong to two numbers with digits.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true cho cặp như "10 năm" |


#### 3.2.6.18 isNumberOrPercent
- Method ID: CMP_MATCH_UT_002_MT_018
- Signature: `internal fun isNumberOrPercent(syllables: List<Syllable>, i: Int): Boolean`
- Description: Tell whether a syllable is part of a number or of "phần trăm".
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true thì fuzzy không được thay âm tiết này |


### 3.2.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.2.2).

## 3.3 PhraseIndexBuilder
Tách khỏi Matcher để việc dựng cấu trúc tra cứu kiểm thử được riêng (A-F05-102).

- Unit ID: CMP_MATCH_UT_003
- Description: Build the immutable syllable tries, wildcard keys and allowlist of a session.
- SWE.1 Reference: LD_PhraseMatch_UC_002
- SWE.2 Reference: CMP-MATCH-IDX

### 3.3.1 Responsibility
Unit chuẩn hóa từng cụm, biến thể và ngữ cảnh allowlist của luật hiệu lực, đưa vào trie theo ngưỡng độ dài của BR-007, rồi đóng băng thành chỉ mục bất biến.

### 3.3.2 Internal State
This unit is stateless — no persistent attributes. Trie đang dựng là biến cục bộ của một lần gọi.

### 3.3.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | TrieNode | internal class | children: Map<String, TrieNode>; terms: List<TermRef>; WILDCARD_KEY | Nút trie bất biến. | SWE.3-Defined — Source: CMP_MATCH_UT_003_MT_003. |
| 2 | TermRef | internal data class | entryIndex: Int; variant: Boolean; shape: NumberShape | Luật kết thúc tại một nút. | SWE.3-Defined — Source: CMP_MATCH_UT_003_MT_002 (A-F05-212). |
| 3 | Node | private class | children: HashMap<String, Node>; terms: ArrayList<TermRef> | Nút đang dựng. | SWE.3-Defined — Source: CMP_MATCH_UT_003_MT_001. |

### 3.3.4 Global Variable / Shared Data Analysis

This unit does not access any global or shared data.

### 3.3.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Dựng trie có ngưỡng | Kiểm soát báo nhầm ngay lúc dựng (BR-007) | Mọi cách đọc của mọi dạng vào trie có dấu; dạng từ 3 âm tiết vào thêm trie không dấu; dạng từ 4 âm tiết của luật FUZZY vào trie wildcard, mỗi vị trí không thuộc số hay "phần trăm" một khóa đại diện (PROP-03 M2, M3); allowlist vào hai trie riêng (có dấu, không dấu). Mỗi TermRef giữ hình dạng số của dạng đó. Entry mà cụm chính không có âm tiết bị bỏ. | CMP_MATCH_UT_003_MT_001, CMP_MATCH_UT_003_MT_002, CMP_MATCH_UT_003_MT_003 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Regex cho mỗi cụm | Mỗi lần tra phải chạy hàng trăm regex; không đạt 50 ms chắc chắn khi từ điển lớn. |
| 2 | BK-tree cho fuzzy | Phức tạp hơn; khóa wildcard đủ cho đúng 1 âm tiết sai. |

### 3.3.6 Interface Specification
#### 3.3.6.1 build
- Method ID: CMP_MATCH_UT_003_MT_001
- Signature: `fun build(rules: EffectiveRules): ForbiddenIndex`
- Description: Build the tries, the wildcard keys and the allowlist of the index.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| rules | SIG_Matcher_002 | Luật hiệu lực |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| index | SIG_Matcher_003 | Chỉ mục Ready |

- Return

| **Type** | **Description** |
| --- | --- |
| ForbiddenIndex | Ready |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | CPU-bound; chạy trên dispatcher do bên gọi Matcher.buildIndex chọn |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Chỉ mục bất biến, dùng chung được giữa các thread; không giữ tham chiếu tới Node đang dựng |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| PHRASE_WITHOUT_SYLLABLE | Cụm chính không có chữ hay số | Bỏ entry, không tính vào termCount | Không cần xử lý |


#### 3.3.6.2 insert
- Method ID: CMP_MATCH_UT_003_MT_002
- Signature: `private fun insert(root: Node, keys: List<String>, term: TermRef)`
- Description: Add one key sequence to a trie under construction.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).

#### 3.3.6.3 freeze
- Method ID: CMP_MATCH_UT_003_MT_003
- Signature: `private fun freeze(node: Node): TrieNode`
- Description: Copy a trie under construction into its immutable form.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| TrieNode | Trie bất biến |


### 3.3.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.3.2).

## 3.4 ScriptAligner
Hiện thực shared port SP-05; con trỏ do bên gọi giữ và truyền vào mỗi lần.

- Unit ID: CMP_MATCH_UT_004
- Description: Align recent ASR text with the script window and move the reading pointer.
- SWE.1 Reference: LD_ScriptAlign_UC_001, LD_ScriptAlign_UC_002
- SWE.2 Reference: CMP-MATCH-ALIGN

### 3.4.1 Responsibility
Unit so 12 âm tiết ASR gần nhất với phần chưa đọc của câu hiện tại và câu kế tiếp, chỉ tiến con trỏ khi có ít nhất 3 âm tiết khớp liên tiếp, và lùi hoặc tiến đúng một câu khi người dùng yêu cầu. Câu không có âm tiết được bỏ qua.

### 3.4.2 Internal State
This unit is stateless — no persistent attributes. Trạng thái theo dõi / hết kịch bản / không có kịch bản nằm ở AlignCursor và danh sách câu do TeleprompterEngine giữ.

### 3.4.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | AlignRequest | data class | recentText; sentences: List<SentenceUnit>; cursor | Đầu vào của align. | SWE.3-Defined — Source: SAD §2.4.1 (SP-05). |
| 2 | AlignResult | data class | cursor; score; consecutiveSyllables; completedSentenceIndex; scriptFinished; status; movedBy; usedAsrSyllables | Kết quả của align và step. | Aggregate — Source: SAD §2.4.1 (SP-05). |
| 3 | AlignCursor | data class | sentenceIndex; syllableOffset; NONE | Con trỏ đọc. | SWE.3-Defined — Source: SAD §2.4.1. |
| 4 | Alignment | private data class | score; run; trailing; end | Ô của bảng quy hoạch động. | SWE.3-Defined — Source: CMP_MATCH_UT_004_MT_004. |

### 3.4.4 Global Variable / Shared Data Analysis

This unit does not access any global or shared data.

### 3.4.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Căn chỉnh cục bộ có đếm chuỗi | Tìm đoạn kịch bản đang được đọc (BR-006 bước 3) | Smith-Waterman theo âm tiết: khớp có dấu 1.0, không dấu 0.7, sai / thừa / thiếu -0.5; ô không dương thì đặt lại. Mỗi ô giữ chuỗi khớp liên tiếp dài nhất. Điểm cao nhất thắng; bằng điểm thì chuỗi dài hơn, rồi kết thúc sớm hơn (A-011). Chi phí O(12 × cửa sổ). | CMP_MATCH_UT_004_MT_004, CMP_MATCH_UT_004_MT_005, CMP_MATCH_UT_004_MT_001 |
| 2 | Dịch con trỏ | Con trỏ chỉ tiến; báo câu vừa đọc xong | Đặt con trỏ sau âm tiết khớp cuối; vượt hết câu thì sang câu có âm tiết kế tiếp và báo completedSentenceIndex; hết câu cuối thì SCRIPT_FINISHED (A-013). | CMP_MATCH_UT_004_MT_006, CMP_MATCH_UT_004_MT_007 |
| 3 | Lùi / tiến một câu | Yêu cầu của người dùng (FR-LIVE-002) | BACK: về đầu câu trước có âm tiết (câu đầu thì về offset 0). FORWARD: về đầu câu sau; ở câu cuối thì về cuối kịch bản (A-014). | CMP_MATCH_UT_004_MT_002, CMP_MATCH_UT_004_MT_007, CMP_MATCH_UT_004_MT_003 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Tìm chuỗi con chính xác | Không chịu được một âm tiết nhận dạng sai. |
| 2 | Căn chỉnh trên toàn kịch bản | Có thể nhảy xa khi câu lặp lại; SRS giới hạn cửa sổ 2 câu. |

### 3.4.6 Interface Specification
#### 3.4.6.1 align
- Method ID: CMP_MATCH_UT_004_MT_001
- Signature: `fun align(request: AlignRequest): AlignResult`
- Description: Align the recent ASR text with the script window and move the pointer forward.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| request | SIG_Matcher_010 | Văn bản gần nhất, kịch bản, con trỏ |
| sentences | SIG_Matcher_014 | Kịch bản |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| result | SIG_Matcher_011 | Kết quả căn chỉnh |
| cursor | SIG_Matcher_012 | Con trỏ mới hoặc giữ nguyên |

- Return

| **Type** | **Description** |
| --- | --- |
| AlignResult | score làm tròn 0.001 |

| **Value** | **Description** |
| --- | --- |
| ALIGNED | Con trỏ tiến |
| NOT_ALIGNED | Chuỗi khớp dưới 3; con trỏ giữ nguyên |
| SCRIPT_FINISHED | Đã đọc hết |
| NO_SCRIPT | Không có câu nào; cursor NONE, score 0.0 |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàm thuần trên Dispatchers.Default; TeleprompterEngine xử lý tuần tự từng lệnh (SAD §3.3) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Con trỏ không bao giờ lùi |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| NO_SCRIPT | sentences rỗng | status NO_SCRIPT, cursor NONE | Không hiển thị vị trí đọc |


#### 3.4.6.2 step
- Method ID: CMP_MATCH_UT_004_MT_002
- Signature: `fun step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult`
- Description: Move the pointer one sentence back or forward on the request of the user.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| cursor | SIG_Matcher_012 | Con trỏ hiện tại |
| direction | SIG_Matcher_013 | BACK hoặc FORWARD |
| sentences | SIG_Matcher_014 | Kịch bản |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| result | SIG_Matcher_011 | Con trỏ mới và movedBy |

- Return

| **Type** | **Description** |
| --- | --- |
| AlignResult | score 0.0, consecutiveSyllables 0 |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Cùng thread với align (một actor của F07) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | FORWARD khi đã hết kịch bản không đổi gì, movedBy NONE |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| NO_SCRIPT | sentences rỗng | status NO_SCRIPT, cursor NONE | Bỏ qua yêu cầu |


#### 3.4.6.3 syllablesOf
- Method ID: CMP_MATCH_UT_004_MT_003
- Signature: `private fun syllablesOf(sentence: SentenceUnit): List<Syllable>`
- Description: Return the spoken syllables of a sentence.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Syllable> | Âm tiết của câu |


#### 3.4.6.4 bestAlignment
- Method ID: CMP_MATCH_UT_004_MT_004
- Signature: `private fun bestAlignment(recent: List<Syllable>, window: List<Syllable>): Alignment`
- Description: Local alignment of the recent syllables with the window.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Alignment | Điểm, chuỗi khớp dài nhất, số âm tiết cửa sổ đã dùng |


#### 3.4.6.5 pairScore
- Method ID: CMP_MATCH_UT_004_MT_005
- Signature: `private fun pairScore(heard: Syllable, written: Syllable): Double`
- Description: Score one heard syllable against one script syllable, every reading of a number counted.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Double | 1.0, 0.7 hoặc -0.5 |


#### 3.4.6.6 advance
- Method ID: CMP_MATCH_UT_004_MT_006
- Signature: `private fun advance(sentences: List<SentenceUnit>, index: Int, consumed: Int): AlignResult`
- Description: Place the pointer after the aligned syllables and report the sentence left.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| AlignResult | movedBy ALIGNMENT |


#### 3.4.6.7 firstSpoken
- Method ID: CMP_MATCH_UT_004_MT_007
- Signature: `private fun firstSpoken(sentences: List<SentenceUnit>, candidates: IntProgression): Int?`
- Description: Return the first candidate sentence that has syllables.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Int? | null khi không còn câu nào |


### 3.4.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.4.2).

## 3.5 EffectiveRulesResolver
Hiện thực shared port SP-06; là hàm thuần của ba đầu vào.

- Unit ID: CMP_MATCH_UT_005
- Description: Calculate the effective rules of a session and merge the personal keywords.
- SWE.1 Reference: LD_EffectiveRules_UC_001, LD_EffectiveRules_UC_002
- SWE.2 Reference: CMP-MATCH-RULES

### 3.5.1 Responsibility
Unit loại và đếm dòng lỗi, lọc theo nền tảng, ngành, loại phiên và phiên bản từ điển, giữ một dòng cho mỗi cụm (mức cao nhất rồi id dòng nhỏ nhất), thu hẹp cho gói FREE, hợp nhất từ khóa riêng và lọc câu bắt buộc. Unit không ghi gì và không ghi log.

### 3.5.2 Internal State
This unit is stateless — no persistent attributes. Gói FREE hay trả phí là dữ liệu trong RulesQuery.

### 3.5.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | RulesQuery | data class | platform; categories; sessionType; dictVersion; plan; sponsored | Điều kiện của phiên. | SWE.3-Defined — Source: SAD §2.4.1 (SP-06). |
| 2 | DictionarySnapshot | data class | version; entries; allowlist; mandatory | Ảnh chụp từ điển. | Source-Entity — Source: SAD §2.4.1 (SP-07), SRS §7.1. |
| 3 | PersonalKeyword | data class | id; phrase; severity?; ownerId | Từ khóa riêng. | Source-Entity — Source: SAD §2.4.1 (SP-15). |
| 4 | RuleEntry | data class | entryId; phrase; variants; severity; replacement; matchMode; source; rowId; platform; category; sessionTypes?; versionAdded; versionRemoved?; rationale?; sourceRef? | Một luật. | Source-Entity — Source: SAD §2.4.1, SRS §7.1. |
| 5 | EffectiveRules | data class | dictVersion; entries; allowlist; mandatory; excludedInvalidRows; excludedByPlan; excludedInvalidPersonal | Kết quả. | Aggregate — Source: SAD §2.4.1 (SP-06). |
| 6 | Term, Merge | private data class | key; entry; aliasIds; syllables / terms; invalidCount | Trạng thái trung gian. | SWE.3-Defined — Source: CMP_MATCH_UT_005_MT_005, MT_006. |

### 3.5.4 Global Variable / Shared Data Analysis

This unit does not access any global or shared data.

### 3.5.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Lọc và khử trùng | BR-001 | Khóa của cụm là chuỗi âm tiết có dấu. Loại dòng không âm tiết, severity ngoài 1..3 hoặc platform lạ (đếm); lọc platform, category, sessionTypes, versionAdded ≤ dictVersion < versionRemoved; mỗi khóa giữ mức cao nhất rồi rowId nhỏ nhất; allowlist của các dòng bị thay chuyển sang dòng thắng (A-017). | CMP_MATCH_UT_005_MT_001, CMP_MATCH_UT_005_MT_002, CMP_MATCH_UT_005_MT_003, CMP_MATCH_UT_005_MT_004, CMP_MATCH_UT_005_MT_005 |
| 2 | Thu hẹp và hợp nhất | BR-003, gói FREE; PROP-03 M4 | Gói FREE chỉ giữ severity 3 (đếm số dòng không còn trong kết quả). Từ khóa riêng: mức mặc định 2; không âm tiết, mức sai hoặc trùng từ khóa trước thì đếm và bỏ. Trùng cụm một dòng từ điển áp dụng được (kể cả dòng gói FREE đã bỏ, kể cả chỉ khác cách đọc số) thì giữ nguyên dòng đó (mã, biến thể, allowlist, gợi ý) với mức cao hơn; source = PERSONAL khi mức riêng cao hơn hoặc khi dòng được đưa trở lại (A-031). | CMP_MATCH_UT_005_MT_001, CMP_MATCH_UT_005_MT_006, CMP_MATCH_UT_005_MT_008, CMP_MATCH_UT_005_MT_010, CMP_MATCH_UT_005_MT_009 |
| 3 | Lọc câu bắt buộc | FR-LIVE-007, A-F05-132 | Lọc platform và category; câu sponsoredOnly chỉ giữ khi phiên review có tài trợ; sắp theo phraseId. | CMP_MATCH_UT_005_MT_007 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Truy vấn SQL trong dict-store | Đẩy quy tắc BR-001 ra khỏi module thuần, không kiểm thử được bằng JVM. |
| 2 | Giữ mọi dòng trùng | Một cụm sẽ báo nhiều lần với mức khác nhau. |

### 3.5.6 Interface Specification
#### 3.5.6.1 resolve
- Method ID: CMP_MATCH_UT_005_MT_001
- Signature: `fun resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>,): EffectiveRules`
- Description: Calculate the effective rules of a session and merge the personal keywords.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| query | SIG_Matcher_015 | Điều kiện phiên |
| snapshot | SIG_Matcher_016 | Từ điển |
| personal | SIG_Matcher_017 | Từ khóa riêng |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| rules | SIG_Matcher_002 | Luật hiệu lực và các bộ đếm |

- Return

| **Type** | **Description** |
| --- | --- |
| EffectiveRules | entries theo rowId; sau đó là dòng được từ khóa đưa trở lại và từ khóa riêng mới, theo thứ tự nhập |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàm thuần, bên gọi chọn Dispatchers.Default; snapshot và danh sách từ khóa không bị sửa trong lúc gọi |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Không ném exception vì dữ liệu lỗi; cùng đầu vào cho cùng đầu ra |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| excludedInvalidRows | Dòng từ điển không hợp lệ | Loại dòng và đếm | Ghi nhận số đếm, không ghi nội dung cụm |
| excludedInvalidPersonal | Từ khóa riêng không hợp lệ hoặc lặp | Loại và đếm | Có thể báo số từ khóa bị bỏ |


#### 3.5.6.2 keyOf
- Method ID: CMP_MATCH_UT_005_MT_002
- Signature: `private fun keyOf(syllables: List<Syllable>): String`
- Description: Return the normalized accented form of a phrase.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| String | Khóa nhận dạng cụm |


#### 3.5.6.3 isValidRow
- Method ID: CMP_MATCH_UT_005_MT_003
- Signature: `private fun isValidRow(term: Term): Boolean`
- Description: Check that a row has a syllable, a severity 1 to 3 and a known platform.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi dòng dùng được |


#### 3.5.6.4 appliesTo
- Method ID: CMP_MATCH_UT_005_MT_004
- Signature: `private fun appliesTo(entry: RuleEntry, query: RulesQuery, platform: String): Boolean`
- Description: Apply the filters of BR-001 to a row.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Boolean | true khi dòng áp dụng |


#### 3.5.6.5 dedupe
- Method ID: CMP_MATCH_UT_005_MT_005
- Signature: `private fun dedupe(terms: List<Term>): List<Term>`
- Description: Keep one row per phrase: highest severity, then smallest row id.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<Term> | Sắp theo rowId rồi entryId |


#### 3.5.6.6 mergePersonal
- Method ID: CMP_MATCH_UT_005_MT_006
- Signature: `private fun mergePersonal(planned: List<Term>, applicable: List<Term>, personal: List<PersonalKeyword>): Merge`
- Description: Add the personal keywords, raise the dictionary rows they repeat and count the invalid ones.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Merge | Danh sách luật và số từ khóa bị loại |


#### 3.5.6.7 rowFor
- Method ID: CMP_MATCH_UT_005_MT_008
- Signature: `private fun rowFor(keyword: List<Syllable>, bySaying: Map<String, List<Term>>): Term?`
- Description: Return the dictionary row whose phrase is said like the keyword.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Term? | null khi từ khóa không trùng dòng nào |


#### 3.5.6.8 personalEntry
- Method ID: CMP_MATCH_UT_005_MT_009
- Signature: `private fun personalEntry(id: String, phrase: String, level: Int): RuleEntry`
- Description: Build the rule of a keyword that repeats no dictionary row.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| RuleEntry | EXACT_SYLLABLE, không biến thể, không gợi ý, source PERSONAL |


#### 3.5.6.9 mandatoryFor
- Method ID: CMP_MATCH_UT_005_MT_007
- Signature: `private fun mandatoryFor(rules: List<MandatoryRule>, query: RulesQuery, platform: String): List<MandatoryRule>`
- Description: Filter the mandatory phrases by platform, category and sponsorship.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| List<MandatoryRule> | Sắp theo phraseId |


#### 3.5.6.10 sayings
- Method ID: CMP_MATCH_UT_005_MT_010
- Signature: `private fun sayings(rows: List<Term>): Map<String, List<Term>>`
- Description: Index the rows by every way to say their phrase.
- Type: Sync getter
- Input: internal values only; no data signal crosses the unit boundary (see Signature).
- Return

| **Type** | **Description** |
| --- | --- |
| Map<String, List<Term>> | Khóa là một cách đọc của cụm |


### 3.5.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.5.2).

# 4 Dynamic Design
Mỗi scenario của SRS F05 (55 scenario) có một khối T-SEQ. Cột SWE2 là Sequence ID của SAD. Các unit đều đồng bộ: Kind `sync` là lời gọi hàm thường trên thread của bên gọi. Luồng khởi tạo DI (LD_TextMatcher_INIT_SQ_001) không phải scenario của SRS: năm unit được tạo qua `@Inject constructor`, không đăng ký gì.

## 4.1 Sequence Diagrams (text — T-SEQ)
### 4.1.1 LD_TextNormalize_UC_001: Normalize Text into Syllable Forms
#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_MAIN_001 | LD_TextNormalize_UC_001_SQ_001 | SEQ_LD_TextNormalize_UC_001_Main_NormalizeAsrPartial_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Main_NormalizeAsrPartial_DD — Normalize an ASR partial into 8 syllables   (Scenario: LD_TextNormalize_UC_001_SC_MAIN_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "Hôm nay, mình GIỚI THIỆU sản phẩm mới!" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 8 syllables |
| 2.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | 8 tokens; "," and "!" are separators |
| 2.1.1.2 | TextNormalizer | TextNormalizer | nfc(value) | — | self | | lower case, then NFC for every token |
| 2.1.1.3 | TextNormalizer | TextNormalizer | placeTone(word) | — | self | | no syllable ends in oa, oe or uy: unchanged |
| 2.1.1.4 | TextNormalizer | TextNormalizer | sameNumber(text, syllables, words, i) | — | self | | no number: every joinsNext false |
| 2.1.1.4.1 | TextNormalizer | TextNormalizer | joinsWords(words, i) | — | self | | no number grammar applies |
| 2.1.1.4.1.1 | TextNormalizer | TextNormalizer | isScale(words, i) | — | self | | bậc số |
| 2.1.1.5 | TextNormalizer | TextNormalizer | unaccent(accented) | — | self | | hom, nay, minh, gioi, thieu, san, pham, moi |
| 2.1.1.5.1 | TextNormalizer | TextNormalizer | nfd(value) | — | self | | NFD, then drop Mn marks and map đ to d |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no stored phrase matches |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert | — | self | | alert decision belongs to F08 |

#### 4.1.1.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_ALTERNATE_001 | LD_TextNormalize_UC_001_SQ_002 | SEQ_LD_TextNormalize_UC_001_Alt_KeepNumberForms_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Alt_KeepNumberForms_DD — Keep the digit form and the word form of a number   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: Script loaded, pointer at sentence 1, 0 syllables read
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay có một trăm" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | 9 tokens, spoken length 10 syllables |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | 9 tokens |
| 2.1.1.2 | TextNormalizer | TextNormalizer | numberDigits(surface) | — | self | | "100" and "3" are numbers: digitForm kept |
| 2.1.1.3 | TextNormalizer | TextNormalizer | readNumber(value) | — | self | | "100" → một trăm; "3" → ba |
| 2.1.1.3.1 | TextNormalizer | TextNormalizer | readHundreds(value, full) | — | self | | group 100 and group 3 |
| 2.1.1.4 | TextNormalizer | TextNormalizer | sameNumber(text, syllables, words, i) | — | self | | "một" and "trăm" of "100" are one number |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 syllables hôm nay có một trăm |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | no further sentence in this example |
| 2.4 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | the 5 ASR syllables equal syllables 1 to 5, so 100 and một trăm are equal |
| 2.4.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.5 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | pointer to 5 syllables read |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: 5 syllables read of sentence 1 |
| 3 | TeleprompterEngine | TeleprompterEngine | store the returned pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_ALTERNATE_002 | LD_TextNormalize_UC_001_SQ_003 | SEQ_LD_TextNormalize_UC_001_Alt_ComposeNfdInput_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Alt_ComposeNfdInput_DD — Normalize a decomposed NFD sentence to NFC   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_002)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: Script block saved, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script block "Trị dứt điểm" in NFD form | — | async | | Trigger: System; PreCheck of F04 |
| 2 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default; offsets refer to the original NFD string |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 3 syllables identical to the precomposed input |
| 2.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | combining marks stay inside their token |
| 2.1.1.2 | TextNormalizer | TextNormalizer | nfc(value) | — | self | | compose NFC |
| 2.1.1.3 | TextNormalizer | TextNormalizer | unaccent(accented) | — | self | | tri, dut, diem |
| 2.1.1.3.1 | TextNormalizer | TextNormalizer | nfd(value) | — | self | | NFD, then drop Mn marks and map đ to d |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: matches "trị dứt điểm" |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 2.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, severity 3 |
| 3 | ScriptScanner | ScriptScanner | receive 1 hit with severity 3 | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_ALTERNATE_003 | LD_TextNormalize_UC_001_SQ_006 | SEQ_LD_TextNormalize_UC_001_Alt_KeepBothReadings_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Alt_KeepBothReadings_DD — Keep both usual readings of a number written in digits   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_003)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: Script block saved, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script block "Mã 11, 21, 24, 25, 105 và 1000 đơn" | — | async | | Trigger: System; PreCheck of F04 |
| 2 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 numbers carry 2 readings |
| 2.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | "," after 11, 21, 24 and 25 is a separator: 6 number tokens |
| 2.1.1.2 | TextNormalizer | TextNormalizer | numberDigits(surface) | — | self | | 6 numbers |
| 2.1.1.3 | TextNormalizer | TextNormalizer | readNumber(value) | — | self | | second readings: mốt/một, bốn/tư, lăm/năm, linh/lẻ, nghìn/ngàn; "11" has one |
| 2.1.1.3.1 | TextNormalizer | TextNormalizer | readHundreds(value, full) | — | self | | groups of 11, 21, 24, 25, 105 and 1 |
| 2.1.1.4 | TextNormalizer | TextNormalizer | unaccent(accented) | — | self | | both readings |
| 2.1.1.4.1 | TextNormalizer | TextNormalizer | nfd(value) | — | self | | NFD, then drop Mn marks and map đ to d |
| 2.1.1.5 | TextNormalizer | TextNormalizer | sameNumber(text, syllables, words, i) | — | self | | the syllables of each number are one number |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: every reading of each syllable; no stored phrase matches |
| 2.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | ScriptScanner | ScriptScanner | receive the empty hit list | — | self | |  |

#### 4.1.1.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_EDGE_001 | LD_TextNormalize_UC_001_SQ_004 | SEQ_LD_TextNormalize_UC_001_Edge_MapDAndKeepTones_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Edge_MapDAndKeepTones_DD — Map đ to d and keep tone marks distinct   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "điểm trị trí" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | accented điểm, trị, trí; unaccented diem, tri, tri |
| 2.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | 3 tokens |
| 2.1.1.2 | TextNormalizer | TextNormalizer | unaccent(accented) | — | self | | diem, tri, tri (đ → d) |
| 2.1.1.2.1 | TextNormalizer | TextNormalizer | nfd(value) | — | self | | NFD, then drop Mn marks and map đ to d |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: trị and trí stay distinct; no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: only phrases of 3 or more syllables are stored; no hit |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_EDGE_002 | LD_TextNormalize_UC_001_SQ_005 | SEQ_LD_TextNormalize_UC_001_Edge_NoLetterNoDigit_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Edge_NoLetterNoDigit_DD — Return 0 syllables for text without letters or digits   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_002)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: Script blocks saved, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script blocks "... !?" and "" | — | async | | Trigger: System |
| 2 | — | — | — | — | — | loop [2 texts] | |
| 3 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default |
| 3.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 3.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 0 syllables |
| 3.1.1.1 | TextNormalizer | TextNormalizer | scanTokens(text) | — | self | | 0 tokens: no letter and no digit |
| 3.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | 0 start positions, nothing to search |
| 3.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 4 | — | — | — | — | — | end | |
| 5 | ScriptScanner | ScriptScanner | receive 2 empty hit lists | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_TextNormalize_UC_001_SC_EDGE_003 | LD_TextNormalize_UC_001_SQ_007 | SEQ_LD_TextNormalize_UC_001_Edge_OneTonePosition_DD |

#### Sequence: SEQ_LD_TextNormalize_UC_001_Edge_OneTonePosition_DD — Treat the two tone-mark positions as one   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_003)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hoà thuận thuỷ tinh khoẻ mạnh quý khách" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 8 syllables |
| 2.1.1.1 | TextNormalizer | TextNormalizer | placeTone(word) | — | self | | hoà → hòa, thuỷ → thủy, khoẻ → khỏe; "quý" keeps its mark: the u belongs to qu |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: stored phrases use the same tone position; no hit |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert | — | self | | alert decision belongs to F08 |

#### 4.1.1.4 Exception Scenario

*Not applicable — the SRS defines no exception scenario for LD_TextNormalize_UC_001.*

### 4.1.2 LD_PhraseMatch_UC_001: Detect Prohibited Phrase in Text
#### 4.1.2.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_MAIN_001 | LD_PhraseMatch_UC_001_SQ_001 | SEQ_LD_PhraseMatch_UC_001_Main_ExactAccentedHit_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Main_ExactAccentedHit_DD — Detect the exact accented phrase "trị dứt điểm"   (Scenario: LD_PhraseMatch_UC_001_SC_MAIN_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng trị dứt điểm cho da" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 7 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: term ends at syllable 5: basis EXACT |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: same occurrence, weaker basis |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | overlapping candidates: keep EXACT |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, severity 3, offsets 10 to 22, replacement "hỗ trợ cải thiện"; SIG_Matcher_007, SIG_Matcher_008 |
| 3 | GuardianEngine | GuardianEngine | receive the list with 1 hit | — | self | | alert decision belongs to F08 |

#### 4.1.2.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_001 | LD_PhraseMatch_UC_001_SQ_002 | SEQ_LD_PhraseMatch_UC_001_Alt_VariantHit_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_VariantHit_DD — Detect the phrase through a variant   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng chị dứt điểm cho da" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 7 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: variant "chị dứt điểm": basis VARIANT |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, basis VARIANT |
| 3 | GuardianEngine | GuardianEngine | receive 1 hit with basis variant | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_002 | LD_PhraseMatch_UC_001_SQ_003 | SEQ_LD_PhraseMatch_UC_001_Alt_UnaccentedHit_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_UnaccentedHit_DD — Detect an unaccented phrase of at least 3 syllables   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_002)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng tri dut diem cho da" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | unaccented forms tri, dut, diem |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: 3 syllables: basis UNACCENTED |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context, accented and unaccented |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, basis UNACCENTED |
| 3 | GuardianEngine | GuardianEngine | receive 1 hit with basis unaccented | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_003 | LD_PhraseMatch_UC_001_SQ_004 | SEQ_LD_PhraseMatch_UC_001_Alt_FuzzyHit_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_FuzzyHit_DD — Detect a phrase with one wrong syllable in fuzzy mode   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_003)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "bạn không cần uốn thuốc nhé" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 6 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: no hit (uon differs from uong) |
| 2.1.2.3 | Matcher | Matcher | walkFuzzy(node, syllables, keys, start, at, found) | — | self | | wildcard trie: "không cần * thuốc": basis FUZZY |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, basis FUZZY, offsets 4 to 23 |
| 3 | GuardianEngine | GuardianEngine | receive 1 hit with basis fuzzy | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_004 | LD_PhraseMatch_UC_001_SQ_005 | SEQ_LD_PhraseMatch_UC_001_Alt_DigitTermFromWords_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_DigitTermFromWords_DD — Detect a phrase written with a digit from spoken number words   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_004)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hết mụn sau ba ngày nha" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | "ba" is one syllable |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: term "hết mụn sau 3 ngày" was stored as "... ba ngày" |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit, basis EXACT, offsets 0 to 19 |
| 3 | GuardianEngine | GuardianEngine | receive 1 hit | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_005 | LD_PhraseMatch_UC_001_SQ_006 | SEQ_LD_PhraseMatch_UC_001_Alt_AllowlistSkip_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_AllowlistSkip_DD — Skip an occurrence inside an allowlist context   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_005)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready with allowlist
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "bên mình không cam kết một trăm phần trăm" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 9 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: "cam kết một trăm phần trăm" matches |
| 2.1.2.1.1 | Matcher | TextNormalizer | TextNormalizer.fitsNumbers(syllables, from, to, shape) | List<Syllable>, Int, Int, NumberShape → Boolean | sync | | the span ends between numbers |
| 2.1.2.1.1.1 | TextNormalizer | TextNormalizer | cutsAfterTens(syllables, i) | — | self | | tens + unit written apart with digits |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | context "không cam kết một trăm phần trăm" covers the hit |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 candidate, then dropped as allowlisted |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_ALTERNATE_006 | LD_PhraseMatch_UC_001_SQ_007 | SEQ_LD_PhraseMatch_UC_001_Alt_LocateInWrittenText_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Alt_LocateInWrittenText_DD — Locate a phrase in written script text   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_006)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script text "Sản phẩm này tốt nhất, tốt nhất thị trường nhé!" | — | async | | Trigger: System; PreCheck of F04 |
| 2 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | offsets kept per token |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: 2 occurrences |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 2 separate occurrences stay 2 (A-F05-207) |
| 2.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 2 hits at 13 to 21 and 23 to 31, severity 2 |
| 3 | ScriptScanner | ScriptScanner | receive 2 hits and attach each to its script block | — | self | |  |

#### 4.1.2.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EDGE_001 | LD_PhraseMatch_UC_001_SQ_008 | SEQ_LD_PhraseMatch_UC_001_Edge_OneSyllableExactOnly_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Edge_OneSyllableExactOnly_DD — A one-syllable term matches exactly only   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hàng feik này đẹp lắm" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: "feik" differs from "fake": no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: 1-syllable term is not stored |
| 2.1.2.3 | Matcher | Matcher | walkFuzzy(node, syllables, keys, start, at, found) | — | self | | wildcard trie: 1-syllable term is not stored |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EDGE_002 | LD_PhraseMatch_UC_001_SQ_009 | SEQ_LD_PhraseMatch_UC_001_Edge_TwoSyllableNeedsAccents_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Edge_TwoSyllableNeedsAccents_DD — A two-syllable term rejects unaccented input   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_002)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình chuyen khoan nhé" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 4 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: 2-syllable term is not stored (BR-007) |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EDGE_003 | LD_PhraseMatch_UC_001_SQ_010 | SEQ_LD_PhraseMatch_UC_001_Edge_ShortTermNoFuzzy_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Edge_ShortTermNoFuzzy_DD — A three-syllable fuzzy-mode term rejects a wrong syllable   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_003)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng trị dứt điểu cho da" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 7 syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: dieu differs from diem |
| 2.1.2.3 | Matcher | Matcher | walkFuzzy(node, syllables, keys, start, at, found) | — | self | | wildcard trie: 3-syllable term is not stored (BR-007) |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EDGE_004 | LD_PhraseMatch_UC_001_SQ_012 | SEQ_LD_PhraseMatch_UC_001_Edge_NeverCutANumber_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Edge_NeverCutANumber_DD — Not match a term that would cut a number apart   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_004)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mã số 100 và mã số một trăm tặng một nghìn một trăm phần quà" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | number marks on 100, một trăm and một nghìn một trăm |
| 2.1.1.1 | TextNormalizer | TextNormalizer | sameNumber(text, syllables, words, i) | — | self | | number words that continue each other are marked |
| 2.1.1.1.1 | TextNormalizer | TextNormalizer | joinsWords(words, i) | — | self | | một trăm, một nghìn một trăm |
| 2.1.1.1.1.1 | TextNormalizer | TextNormalizer | isScale(words, i) | — | self | | bậc số |
| 2.1.1.1.1.2 | TextNormalizer | TextNormalizer | shortFormAfterScale(words, i) | — | self | | "nghìn một trăm": a scale follows, same number |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: "số một" and "một trăm phần quà" end or start inside a number: not recorded |
| 2.1.2.1.1 | Matcher | TextNormalizer | TextNormalizer.fitsNumbers(syllables, from, to, shape) | List<Syllable>, Int, Int, NumberShape → Boolean | sync | | false for the 3 spans |
| 2.1.2.1.1.1 | TextNormalizer | TextNormalizer | cutsAfterTens(syllables, i) | — | self | | tens + unit written apart with digits |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EDGE_005 | LD_PhraseMatch_UC_001_SQ_013 | SEQ_LD_PhraseMatch_UC_001_Edge_PercentNeverRelaxed_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Edge_PercentNeverRelaxed_DD — Require "phần trăm" and never relax a number   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_005)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready with a fuzzy term
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình cam kết một trăm phần quà và cam kết hai trăm phần trăm" received | — | async | | Trigger: Voice; 300 ms budget starts (NFR-PERF-001) |
| 2 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher; pure, no I/O; SIG_Matcher_001, SIG_Matcher_003 |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | "phần trăm" is two syllables |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: no hit |
| 2.1.2.2 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | unaccented trie: no hit |
| 2.1.2.3 | Matcher | Matcher | walkFuzzy(node, syllables, keys, start, at, found) | — | self | | wildcard trie: no key replaces "một", "trăm" or "phần trăm": no hit |
| 2.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: empty list |
| 3 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert | — | self | | alert decision belongs to F08 |

#### 4.1.2.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_001_SC_EXCEPTION_001 | LD_PhraseMatch_UC_001_SQ_011 | SEQ_LD_PhraseMatch_UC_001_Exc_IndexNotReady_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_001_Exc_IndexNotReady_DD — Report "index not ready" while the rule index is loading   (Scenario: LD_PhraseMatch_UC_001_SC_EXCEPTION_001)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index = NotReady
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan "mình dùng trị dứt điểm cho da" while the index is being built | — | async | | Trigger: System |
| 2 | ScriptScanner | Matcher | Matcher.indexStatus(index) | ForbiddenIndex → IndexStatus | sync | | SIG_Matcher_003 |
| 2.1 | Matcher | ScriptScanner | return | — → IndexStatus | return | | SIG_Matcher_009 |
| 3 | — | — | — | — | — | alt [NOT_READY] | |
| 4 | ScriptScanner | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | returns an empty list at once; no lookup |
| 4.1 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | Output: empty list; state unchanged |
| 5 | ScriptScanner | ScriptScanner | show "index not ready": the text is not checked, never clean | — | self | |  |
| 6 | — | — | — | — | — | else [READY] | |
| 7 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default |
| 7.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 7.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 7 syllables |
| 7.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 7.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: 1 occurrence |
| 7.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 7.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 1 occurrence |
| 7.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 1 hit |
| 8 | — | — | — | — | — | end | |

### 4.1.3 LD_PhraseMatch_UC_002: Prepare Rule Index for a Session
#### 4.1.3.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_002_SC_MAIN_001 | LD_PhraseMatch_UC_002_SQ_001 | SEQ_LD_PhraseMatch_UC_002_Main_BuildSessionIndex_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_002_Main_BuildSessionIndex_DD — Load the effective rules into the rule index   (Scenario: LD_PhraseMatch_UC_002_SC_MAIN_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=Matcher · P9=PhraseIndexBuilder · P10=TextNormalizer
Input States: phase PRECHECK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | LiveEngine calls arm during the start | — | async | | Trigger: System; phase is PRECHECK; thread=Dispatchers.Default |
| 2 | GuardianEngine | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | active dictionary version |
| 4 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | personal keywords of the owner |
| 6 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017 |
| 6.1 | EffectiveRulesResolver | GuardianEngine | return | — → EffectiveRules | return | | SIG_Matcher_002. 300 terms, 3 mandatory phrases |
| 7 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync | | SIG_Matcher_002; thread=Dispatchers.Default; 1 s for 300 terms |
| 7.1 | Matcher | PhraseIndexBuilder | PhraseIndexBuilder.build(rules) | EffectiveRules → ForbiddenIndex | sync | | CPU-bound, pure |
| 7.1.1 | — | — | — | — | — | loop [300 terms] | |
| 7.1.2 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | phrase, then each variant |
| 7.1.3 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.shapeOf(syllables) | List<Syllable> → NumberShape | sync | | how the numbers of the form are cut |
| 7.1.4 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.readings(syllables) | List<Syllable> → List<List<Syllable>> | sync | | 1 key list, more when a number is written in digits |
| 7.1.5 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.isNumberOrPercent(syllables, i) | List<Syllable>, Int → Boolean | sync | | FUZZY only: positions a wildcard never replaces |
| 7.1.6 | PhraseIndexBuilder | PhraseIndexBuilder | insert(root, keys, term) | — | self | | accented trie; unaccented trie from 3 syllables; wildcard keys from 4 syllables for FUZZY |
| 7.1.7 | — | — | — | — | — | end | |
| 7.1.8 | PhraseIndexBuilder | PhraseIndexBuilder | freeze(node) | — | self | | 5 tries become immutable |
| 7.2 | Matcher | GuardianEngine | return | — → ForbiddenIndex | return | | SIG_Matcher_003 = Ready |
| 8 | GuardianEngine | GuardianEngine | hold the index and return success of arm | — | self | |  |

#### 4.1.3.2 Alternate Scenario

*Not applicable — the SRS defines no alternate scenario for LD_PhraseMatch_UC_002.*

#### 4.1.3.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_002_SC_EDGE_001 | LD_PhraseMatch_UC_002_SQ_002 | SEQ_LD_PhraseMatch_UC_002_Edge_BuildEmptyIndex_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_002_Edge_BuildEmptyIndex_DD — Load an empty effective rule set   (Scenario: LD_PhraseMatch_UC_002_SC_EDGE_001)
Participants: P1=System[ext] · P2=GuardianEngine[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=Matcher · P9=PhraseIndexBuilder · P10=TextNormalizer
Input States: phase PRECHECK
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | LiveEngine calls arm during the start | — | async | | Trigger: System; phase is PRECHECK; thread=Dispatchers.Default |
| 2 | GuardianEngine | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | active dictionary version |
| 4 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | personal keywords of the owner |
| 6 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017 |
| 6.1 | EffectiveRulesResolver | GuardianEngine | return | — → EffectiveRules | return | | SIG_Matcher_002. 0 terms |
| 7 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync | | SIG_Matcher_002; thread=Dispatchers.Default; 1 s for 300 terms |
| 7.1 | Matcher | PhraseIndexBuilder | PhraseIndexBuilder.build(rules) | EffectiveRules → ForbiddenIndex | sync | | CPU-bound, pure |
| 7.1.1 | PhraseIndexBuilder | PhraseIndexBuilder | freeze(node) | — | self | | 5 empty tries, termCount 0 |
| 7.2 | Matcher | GuardianEngine | return | — → ForbiddenIndex | return | | SIG_Matcher_003 = Ready |
| 8 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.matcher |
| 8.1 | Matcher | Matcher | search(text, index) | — | self | | no candidate |
| 8.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | ASR text |
| 8.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 8.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: empty trie |
| 8.2 | Matcher | GuardianEngine | return | — → List<MatchHit> | return | | Output: empty list |
| 9 | GuardianEngine | GuardianEngine | hold the Ready index with 0 terms | — | self | |  |

#### 4.1.3.4 Exception Scenario

*Not applicable — the SRS defines no exception scenario for LD_PhraseMatch_UC_002.*

### 4.1.4 LD_PhraseMatch_UC_003: Measure Mandatory Phrase Coverage
#### 4.1.4.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_003_SC_MAIN_001 | LD_PhraseMatch_UC_003_SQ_001 | SEQ_LD_PhraseMatch_UC_003_Main_CoverageRatio_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_003_Main_CoverageRatio_DD — Report the coverage ratio of a mandatory phrase   (Scenario: LD_PhraseMatch_UC_003_SC_MAIN_001)
Participants: P1=System[ext] · P2=MandatoryPhraseTracker[ext] · P3=Matcher · P4=TextNormalizer
Input States: phrase loaded by the caller
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR text "thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc" received from GuardianEngine | — | async | | Trigger: Voice; thread=AppDispatchers.matcher |
| 2 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync | | SIG_Matcher_001, SIG_Matcher_005; 17-syllable TPBVSK phrase |
| 2.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the mandatory phrase |
| 2.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the ASR text |
| 2.3 | Matcher | Matcher | countInOrder(wanted, spoken) | — | self | | span of 34 syllables; 15 in order |
| 2.4 | Matcher | MandatoryPhraseTracker | return | — → CoverageResult | return | | SIG_Matcher_006. Output: 15 of 17, ratio 0.882 |
| 3 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare 88.2% with 80%: phrase said | — | self | | 80% threshold of FR-LIVE-007 belongs to the caller |

#### 4.1.4.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_003_SC_ALTERNATE_001 | LD_PhraseMatch_UC_003_SQ_002 | SEQ_LD_PhraseMatch_UC_003_Alt_UnaccentedFullCoverage_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_003_Alt_UnaccentedFullCoverage_DD — Report full coverage for an unaccented phrase   (Scenario: LD_PhraseMatch_UC_003_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=MandatoryPhraseTracker[ext] · P3=Matcher · P4=TextNormalizer
Input States: phrase loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR text "thuc pham nay khong phai la thuoc va khong co tac dung thay the thuoc chua benh" received from GuardianEngine | — | async | | Trigger: Voice; thread=AppDispatchers.matcher |
| 2 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync | | SIG_Matcher_001, SIG_Matcher_005; 17-syllable TPBVSK phrase |
| 2.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the mandatory phrase |
| 2.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the ASR text |
| 2.3 | Matcher | Matcher | countInOrder(wanted, spoken) | — | self | | unaccented forms count (phrase of 3 or more syllables); 17 in order |
| 2.4 | Matcher | MandatoryPhraseTracker | return | — → CoverageResult | return | | SIG_Matcher_006. Output: 17 of 17, ratio 1.0, covered |
| 3 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare 100% with 80%: phrase said | — | self | | 80% threshold of FR-LIVE-007 belongs to the caller |

#### 4.1.4.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_PhraseMatch_UC_003_SC_EDGE_001 | LD_PhraseMatch_UC_003_SQ_003 | SEQ_LD_PhraseMatch_UC_003_Edge_RatioBelowThreshold_DD |

#### Sequence: SEQ_LD_PhraseMatch_UC_003_Edge_RatioBelowThreshold_DD — Report a ratio just below 80 percent   (Scenario: LD_PhraseMatch_UC_003_SC_EDGE_001)
Participants: P1=System[ext] · P2=MandatoryPhraseTracker[ext] · P3=Matcher · P4=TextNormalizer
Input States: phrase loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR text "thực phẩm này không phải là thuốc và không có tác dụng thay" received from GuardianEngine | — | async | | Trigger: Voice; thread=AppDispatchers.matcher |
| 2 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync | | SIG_Matcher_001, SIG_Matcher_005; 17-syllable TPBVSK phrase |
| 2.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the mandatory phrase |
| 2.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | the ASR text |
| 2.3 | Matcher | Matcher | countInOrder(wanted, spoken) | — | self | | 13 in order |
| 2.4 | Matcher | MandatoryPhraseTracker | return | — → CoverageResult | return | | SIG_Matcher_006. Output: 13 of 17, ratio 0.765 |
| 3 | MandatoryPhraseTracker | MandatoryPhraseTracker | compare 76.5% with 80%: not said yet | — | self | | 80% threshold of FR-LIVE-007 belongs to the caller |

#### 4.1.4.4 Exception Scenario

*Not applicable — the SRS defines no exception scenario for LD_PhraseMatch_UC_003.*

### 4.1.5 LD_ScriptAlign_UC_001: Track Reading Position from Speech
#### 4.1.5.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_MAIN_001 | LD_ScriptAlign_UC_001_SQ_001 | SEQ_LD_ScriptAlign_UC_001_Main_AccentedAdvance_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Main_AccentedAdvance_DD — Advance the pointer on an accented match   (Scenario: LD_ScriptAlign_UC_001_SC_MAIN_001)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 0)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi người đã vào" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | sentence 1, 9 syllables |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 5.0, run 5 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | pointer (0, 5) |
| 2.7 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: ALIGNED, cursor (0, 5) |
| 3 | TeleprompterEngine | TeleprompterEngine | store the returned pointer | — | self | |  |

#### 4.1.5.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_ALTERNATE_001 | LD_ScriptAlign_UC_001_SQ_002 | SEQ_LD_ScriptAlign_UC_001_Alt_UnaccentedAdvance_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Alt_UnaccentedAdvance_DD — Advance the pointer on an unaccented match   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 0)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chao moi nguoi da vao" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 unaccented syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 3.5, run 5 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | pointer (0, 5) |
| 2.7 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: ALIGNED, cursor (0, 5), score 3.5 |
| 3 | TeleprompterEngine | TeleprompterEngine | store the returned pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_ALTERNATE_002 | LD_ScriptAlign_UC_001_SQ_003 | SEQ_LD_ScriptAlign_UC_001_Alt_SkipIntoNextSentence_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Alt_SkipIntoNextSentence_DD — Move into the next sentence when the speaker skips ahead   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_002)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay mình giới thiệu" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 5) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | unread 4 syllables of sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 5 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 5.0 inside sentence 2 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | completes sentence 1; pointer (1, 5) |
| 2.7 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (1, 5), completed sentence 0 |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer and the completed sentence | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_ALTERNATE_003 | LD_ScriptAlign_UC_001_SQ_004 | SEQ_LD_ScriptAlign_UC_001_Alt_OffScriptSpeech_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Alt_OffScriptSpeech_DD — Keep the pointer when the speech is off-script   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_003)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "dạ bạn ơi mình xin trả lời" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 5) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | unread part of sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 7 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | best run 1, below MIN_RUN 3 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: NOT_ALIGNED, cursor unchanged |
| 3 | TeleprompterEngine | TeleprompterEngine | keep the pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_ALTERNATE_004 | LD_ScriptAlign_UC_001_SQ_005 | SEQ_LD_ScriptAlign_UC_001_Alt_SpokenNumberMatch_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Alt_SpokenNumberMatch_DD — Match a script number spoken as a word   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_004)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (2, 0), last sentence
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "sản phẩm này có ba điểm" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(2, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | 8 syllables; "3" read as "ba" |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 6 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | none: window is 1 sentence |
| 2.4 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 6.0, run 6 |
| 2.4.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.5 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | pointer (2, 6) |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (2, 6), score 6.0 |
| 3 | TeleprompterEngine | TeleprompterEngine | store the returned pointer | — | self | |  |

#### 4.1.5.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_001 | LD_ScriptAlign_UC_001_SQ_006 | SEQ_LD_ScriptAlign_UC_001_Edge_CompleteSentence_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_CompleteSentence_DD — Complete a sentence and start the next one   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_001)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "phòng live của mình" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 5) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | unread part of sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 4 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 4.0, run 4, ends sentence 1 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | completes sentence 1; pointer (1, 0) |
| 2.7 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (1, 0), completed sentence 0 |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer and the completed sentence | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_002 | LD_ScriptAlign_UC_001_SQ_007 | SEQ_LD_ScriptAlign_UC_001_Edge_TwelveSyllableWindow_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_TwelveSyllableWindow_DD — Use only the 12 most recent ASR syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_002)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 0)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi người dạ bạn ơi cảm ơn bạn hỏi xin trả lời nhé nha" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 15 syllables, the last 12 are used |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | best run 1 (dạ against đã without marks) |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: NOT_ALIGNED, used 12 syllables, score 0.7, run 1 (PROP-03 M6) |
| 3 | TeleprompterEngine | TeleprompterEngine | keep the pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_003 | LD_ScriptAlign_UC_001_SQ_008 | SEQ_LD_ScriptAlign_UC_001_Edge_TwoSyllableRunRejected_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_TwoSyllableRunRejected_DD — Reject an alignment with only 2 consecutive matched syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_003)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (0, 0)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(0, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | sentence 1 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 2 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 2.0, run 2, below MIN_RUN 3 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: NOT_ALIGNED, cursor unchanged |
| 3 | TeleprompterEngine | TeleprompterEngine | keep the pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_004 | LD_ScriptAlign_UC_001_SQ_009 | SEQ_LD_ScriptAlign_UC_001_Edge_NoBackwardMove_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_NoBackwardMove_DD — Do not move the pointer back when the speaker repeats text already read   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_004)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (1, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay mình" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(1, 5) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | unread part of sentence 2 only |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 3 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | best run 1 (nay against này without marks) |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: NOT_ALIGNED, cursor unchanged, score 0.7, run 1 (PROP-03 M6) |
| 3 | TeleprompterEngine | TeleprompterEngine | keep the pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_005 | LD_ScriptAlign_UC_001_SQ_010 | SEQ_LD_ScriptAlign_UC_001_Edge_ExactlyThreeRun_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_ExactlyThreeRun_DD — Accept an alignment with exactly 3 consecutive matched syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_005)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (1, 0)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "mình giới thiệu" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(1, 0) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | sentence 2 |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | 3 syllables |
| 2.3 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.4 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | next sentence of the window |
| 2.4.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.5 | ScriptAligner | ScriptAligner | bestAlignment(recent, window) | — | self | | score 3.0, run 3 |
| 2.5.1 | ScriptAligner | ScriptAligner | pairScore(heard, written) | — | self | | accented 1.0, unaccented 0.7, otherwise -0.5 |
| 2.6 | ScriptAligner | ScriptAligner | advance(sentences, index, consumed) | — | self | | pointer (1, 5) |
| 2.7 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: ALIGNED, cursor (1, 5) |
| 3 | TeleprompterEngine | TeleprompterEngine | store the returned pointer | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EDGE_006 | LD_ScriptAlign_UC_001_SQ_011 | SEQ_LD_ScriptAlign_UC_001_Edge_ScriptFinished_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Edge_ScriptFinished_DD — Report that the script is finished   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_006)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (2, 8), end of the script
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "sản phẩm này có" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; cursor=(2, 8) |
| 2.1 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | 8 syllables, all read |
| 2.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.2 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | no sentence after the last one |
| 2.3 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: SCRIPT_FINISHED, cursor unchanged |
| 3 | TeleprompterEngine | TeleprompterEngine | keep the pointer | — | self | |  |

#### 4.1.5.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_001_SC_EXCEPTION_001 | LD_ScriptAlign_UC_001_SQ_012 | SEQ_LD_ScriptAlign_UC_001_Exc_NoScript_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_001_Exc_NoScript_DD — Reject an alignment request when the session has no script   (Scenario: LD_ScriptAlign_UC_001_SC_EXCEPTION_001)
Participants: P1=System[ext] · P2=TeleprompterEngine[ext] · P3=ScriptAligner
Input States: 0 sentences
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi người đã vào" received | — | async | | Trigger: Voice; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync | | SIG_Matcher_010; sentences is empty |
| 2.1 | — | — | — | — | — | alt [NO_SCRIPT] | |
| 2.2 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. cursor NONE, score 0.0, status NO_SCRIPT; state unchanged |
| 2.3 | — | — | — | — | — | end | |
| 3 | TeleprompterEngine | TeleprompterEngine | show no reading position; the forbidden-phrase check continues | — | self | |  |

### 4.1.6 LD_ScriptAlign_UC_002: Reposition Reading Pointer on User Request
#### 4.1.6.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_002_SC_MAIN_001 | LD_ScriptAlign_UC_002_SQ_001 | SEQ_LD_ScriptAlign_UC_002_Main_StepBack_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_002_Main_StepBack_DD — Move the pointer back one sentence   (Scenario: LD_ScriptAlign_UC_002_SC_MAIN_001)
Participants: P1=User · P2=TeleprompterEngine[ext] · P3=ScriptAligner
Input States: pointer (1, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the upper half of the teleprompter pane | — | sync | | Trigger: User; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync | | SIG_Matcher_012, SIG_Matcher_013, SIG_Matcher_014; direction=BACK |
| 2.1 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | previous sentence that has syllables |
| 2.2 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (0, 0), movedBy USER_BACK |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer and show sentence 1 | — | self | |  |

#### 4.1.6.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_002_SC_ALTERNATE_001 | LD_ScriptAlign_UC_002_SQ_002 | SEQ_LD_ScriptAlign_UC_002_Alt_StepForward_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_002_Alt_StepForward_DD — Move the pointer forward one sentence   (Scenario: LD_ScriptAlign_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=TeleprompterEngine[ext] · P3=ScriptAligner
Input States: pointer (0, 5)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | press the next media key | — | sync | | Trigger: User; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync | | SIG_Matcher_012, SIG_Matcher_013, SIG_Matcher_014; direction=FORWARD |
| 2.1 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | next sentence that has syllables |
| 2.2 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (1, 0), completed sentence 0, movedBy USER_FORWARD |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer | — | self | |  |

#### 4.1.6.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_002_SC_EDGE_001 | LD_ScriptAlign_UC_002_SQ_003 | SEQ_LD_ScriptAlign_UC_002_Edge_BackFromFirstSentence_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_002_Edge_BackFromFirstSentence_DD — Stay at the start of the script when moving back from the first sentence   (Scenario: LD_ScriptAlign_UC_002_SC_EDGE_001)
Participants: P1=User · P2=TeleprompterEngine[ext] · P3=ScriptAligner
Input States: pointer (0, 3)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the upper half of the teleprompter pane | — | sync | | Trigger: User; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync | | SIG_Matcher_012, SIG_Matcher_013, SIG_Matcher_014; direction=BACK |
| 2.1 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | no previous sentence: index 0 |
| 2.2 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (0, 0) |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer at the start of sentence 1 | — | self | |  |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_ScriptAlign_UC_002_SC_EDGE_002 | LD_ScriptAlign_UC_002_SQ_004 | SEQ_LD_ScriptAlign_UC_002_Edge_ForwardFromLastSentence_DD |

#### Sequence: SEQ_LD_ScriptAlign_UC_002_Edge_ForwardFromLastSentence_DD — Move to the end of the script when moving forward from the last sentence   (Scenario: LD_ScriptAlign_UC_002_SC_EDGE_002)
Participants: P1=User · P2=TeleprompterEngine[ext] · P3=ScriptAligner · P4=TextNormalizer
Input States: pointer (2, 2)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the lower half of the teleprompter pane | — | sync | | Trigger: User; thread=Dispatchers.Default |
| 2 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync | | SIG_Matcher_012, SIG_Matcher_013, SIG_Matcher_014; direction=FORWARD |
| 2.1 | ScriptAligner | ScriptAligner | firstSpoken(sentences, candidates) | — | self | | no next sentence |
| 2.2 | ScriptAligner | ScriptAligner | syllablesOf(sentence) | — | self | | length of the last sentence: 8 syllables |
| 2.2.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | script sentence |
| 2.3 | ScriptAligner | TeleprompterEngine | return | — → AlignResult | return | | SIG_Matcher_011. Output: cursor (2, 8), SCRIPT_FINISHED |
| 3 | TeleprompterEngine | TeleprompterEngine | store the pointer at the end of the script | — | self | |  |

#### 4.1.6.4 Exception Scenario

*Not applicable — the SRS defines no exception scenario for LD_ScriptAlign_UC_002.*

### 4.1.7 LD_EffectiveRules_UC_001: Resolve Effective Rule Set for a Session
#### 4.1.7.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_MAIN_001 | LD_EffectiveRules_UC_001_SQ_001 | SEQ_LD_EffectiveRules_UC_001_Main_ResolveTikTokSales_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Main_ResolveTikTokSales_DD — Resolve the effective rules for TikTok, TPBVSK and sales   (Scenario: LD_EffectiveRules_UC_001_SC_MAIN_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: dictionary version 12, paid plan
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 6 sample rows, 3 mandatory phrases |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | — | — | — | — | — | loop [6 rows] | |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.5 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.7 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.8 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.9 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 3 terms, 2 mandatory phrases |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 3 terms | — | self | | session stays DRAFT |

#### 4.1.7.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_ALTERNATE_001 | LD_EffectiveRules_UC_001_SQ_002 | SEQ_LD_EffectiveRules_UC_001_Alt_ExcludeSessionType_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Alt_ExcludeSessionType_DD — Exclude a term whose session types do not contain the session type   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: session type knowledge
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for session type "knowledge" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 6 sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | "tốt nhất" has sessionTypes [sales] and is excluded |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 2 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 2 terms, 2 mandatory phrases |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_ALTERNATE_002 | LD_EffectiveRules_UC_001_SQ_003 | SEQ_LD_EffectiveRules_UC_001_Alt_KeepAllCategories_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Alt_KeepAllCategories_DD — Keep the rules of every selected category   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_002)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: two categories selected
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for categories "tpbvsk" and "mỹ phẩm" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 6 sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | rows of both categories and of all are kept |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 4 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A, B and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 4 terms, 3 mandatory phrases |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 4 terms | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_ALTERNATE_003 | LD_EffectiveRules_UC_001_SQ_004 | SEQ_LD_EffectiveRules_UC_001_Alt_HighestSeverityWins_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Alt_HighestSeverityWins_DD — Keep the highest severity when a phrase is duplicated   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_003)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: rows 17 and 21 carry the same phrase
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | rows 17 (severity 2) and 21 (severity 3) |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | — | — | — | — | — | loop [2 rows] | |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | both rows apply |
| 6.5 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | row 21 wins with severity 3 |
| 6.7 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.8 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | none |
| 6.9 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 1 term, replacement of row 21 |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_ALTERNATE_004 | LD_EffectiveRules_UC_001_SQ_005 | SEQ_LD_EffectiveRules_UC_001_Alt_NarrowForFreePlan_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Alt_NarrowForFreePlan_DD — Narrow the effective rules for the Free plan   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_004)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: plan FREE
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" as a Free user | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 6 sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | narrow to severity 3 for plan FREE (internal) | — | self | | A-F05-128 |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.7 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply (mandatory phrases are not narrowed) |
| 6.8 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 2 terms, excludedByPlan 1 |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms | — | self | | session stays DRAFT |

#### 4.1.7.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_EDGE_001 | LD_EffectiveRules_UC_001_SQ_006 | SEQ_LD_EffectiveRules_UC_001_Edge_PlatformKhac_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Edge_PlatformKhac_DD — Keep only the rules for all platforms when the platform is "khac"   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: platform OTHER
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "khac" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 6 sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | rows of one platform are excluded |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 2 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 2 terms |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_EDGE_002 | LD_EffectiveRules_UC_001_SQ_007 | SEQ_LD_EffectiveRules_UC_001_Edge_VersionBoundaries_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Edge_VersionBoundaries_DD — Apply the dictionary version boundaries   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_002)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: dictionary version 12
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | 4 rows with versionAdded and versionRemoved |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | — | — | — | — | — | loop [4 rows] | |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | kept when versionAdded <= 12 and versionRemoved is null or > 12 |
| 6.5 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 2 distinct phrases |
| 6.7 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.8 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | none |
| 6.9 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: "chuyển khoản" and "thay thuốc" |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_EDGE_003 | LD_EffectiveRules_UC_001_SQ_008 | SEQ_LD_EffectiveRules_UC_001_Edge_SmallerRowIdWins_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Edge_SmallerRowIdWins_DD — Keep the row with the smaller id when the severities are equal   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_003)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: rows 17 and 21, both severity 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | rows 21 and 17 in this order |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | — | — | — | — | — | loop [2 rows] | |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | both rows apply |
| 6.5 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | row 17 wins (smaller row id) |
| 6.7 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.8 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | none |
| 6.9 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 1 term of row 17 |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term | — | self | | session stays DRAFT |

#### 4.1.7.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_001_SC_EXCEPTION_001 | LD_EffectiveRules_UC_001_SQ_009 | SEQ_LD_EffectiveRules_UC_001_Exc_InvalidRowsExcluded_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_001_Exc_InvalidRowsExcluded_DD — Exclude and count rows with invalid data   (Scenario: LD_EffectiveRules_UC_001_SC_EXCEPTION_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: 3 of 4 rows are invalid
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules for platform "tiktok", category "tpbvsk", session type "sales" | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | rows 31 to 34 |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | empty phrase, severity 4 and platform zalo are invalid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | row 31 applies |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 1 distinct phrase |
| 6.5 | — | — | — | — | — | alt [excludedInvalidRows > 0] | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | count the excluded rows (internal) | — | self | | no exception is thrown |
| 6.7 | — | — | — | — | — | end | |
| 6.8 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no personal keyword: terms unchanged |
| 6.9 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | none |
| 6.10 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 1 term, excludedInvalidRows = 3; rows are not logged; state unchanged |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term; record only the count 3 | — | self | | session stays DRAFT |

### 4.1.8 LD_EffectiveRules_UC_002: Merge Personal Keywords into the Effective Rule Set
#### 4.1.8.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_002_SC_MAIN_001 | LD_EffectiveRules_UC_002_SQ_001 | SEQ_LD_EffectiveRules_UC_002_Main_MergeDefaultAndChosenLevel_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_002_Main_MergeDefaultAndChosenLevel_DD — Merge personal keywords with the default level 2 and a chosen level 3   (Scenario: LD_EffectiveRules_UC_002_SC_MAIN_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: 2 personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | open or save the session with personal keywords | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | 2 personal terms added with source PERSONAL |
| 6.5.1 | — | — | — | — | — | loop [2 personal keywords] | |
| 6.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | personal phrase |
| 6.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | rowFor(keyword, bySaying) | — | self | | no dictionary row is said like it |
| 6.5.3.1 | EffectiveRulesResolver | EffectiveRulesResolver | sayings(rows) | — | self | | once per resolve, on the first keyword |
| 6.5.3.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.readings(syllables) | List<Syllable> → List<List<Syllable>> | sync | | every way to say each dictionary phrase |
| 6.5.3.2 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.shapeOf(syllables) | List<Syllable> → NumberShape | sync | | shape of the row, for another reading of a number |
| 6.5.3.3 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.fitsNumbers(syllables, from, to, shape) | List<Syllable>, Int, Int, NumberShape → Boolean | sync | | the keyword may be that row |
| 6.5.3.3.1 | TextNormalizer | TextNormalizer | cutsAfterTens(syllables, i) | — | self | | tens + unit written apart with digits |
| 6.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | personalEntry(id, phrase, level) | — | self | | new personal rule |
| 6.5.5 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 5 terms; personal levels 2 and 3 |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of the merged rules | — | self | | session stays DRAFT |

#### 4.1.8.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_002_SC_ALTERNATE_001 | LD_EffectiveRules_UC_002_SQ_002 | SEQ_LD_EffectiveRules_UC_002_Alt_CollisionHigherLevelWins_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_002_Alt_CollisionHigherLevelWins_DD — Resolve collisions with dictionary terms by the higher severity   (Scenario: LD_EffectiveRules_UC_002_SC_ALTERNATE_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: 3 colliding keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | open or save the session with personal keywords | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | equal or lower level keeps the row; higher level raises it and labels it PERSONAL |
| 6.5.1 | — | — | — | — | — | loop [3 personal keywords] | |
| 6.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | personal phrase |
| 6.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | rowFor(keyword, bySaying) | — | self | | each keyword repeats a dictionary row |
| 6.5.3.1 | EffectiveRulesResolver | EffectiveRulesResolver | sayings(rows) | — | self | | once per resolve, on the first keyword |
| 6.5.3.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.readings(syllables) | List<Syllable> → List<List<Syllable>> | sync | | every way to say each dictionary phrase |
| 6.5.3.2 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.shapeOf(syllables) | List<Syllable> → NumberShape | sync | | shape of the row, for another reading of a number |
| 6.5.3.3 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.fitsNumbers(syllables, from, to, shape) | List<Syllable>, Int, Int, NumberShape → Boolean | sync | | the keyword may be that row |
| 6.5.3.3.1 | TextNormalizer | TextNormalizer | cutsAfterTens(syllables, i) | — | self | | tens + unit written apart with digits |
| 6.5.4 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 3 terms; tốt nhất raised to 3 with its variant, context and replacement |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 3 terms | — | self | | session stays DRAFT |

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_002_SC_ALTERNATE_002 | LD_EffectiveRules_UC_002_SQ_003 | SEQ_LD_EffectiveRules_UC_002_Alt_PersonalSourceLabel_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_002_Alt_PersonalSourceLabel_DD — Report the source label in the match result of a personal term   (Scenario: LD_EffectiveRules_UC_002_SC_ALTERNATE_002)
Participants: P1=System[ext] · P2=ScriptScanner[ext] · P3=Matcher · P4=TextNormalizer
Input States: rule index Ready from merged rules
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script text "Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!" | — | async | | Trigger: System |
| 2 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync | | thread=AppDispatchers.default |
| 2.1 | Matcher | Matcher | search(text, index) | — | self | | index is ForbiddenIndex.Ready |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | offsets kept per token |
| 2.1.2 | Matcher | Matcher | findCandidates(syllables, index) | — | self | | every start position, BR-006 step 4 |
| 2.1.2.1 | Matcher | Matcher | walk(node, syllables, keys, start, at, basis, found) | — | self | | accented trie: personal and dictionary term |
| 2.1.3 | Matcher | Matcher | contextSpans(root, syllables, keys) | — | self | | no allowlist context |
| 2.1.4 | Matcher | Matcher | merge(found, syllables, entries) | — | self | | 2 entries, 2 occurrences |
| 2.2 | Matcher | ScriptScanner | return | — → List<MatchHit> | return | | SIG_Matcher_004. Output: 2 hits at 4 to 16 (PERSONAL, no replacement) and 31 to 43 (DICTIONARY) |
| 3 | ScriptScanner | ScriptScanner | receive 2 hits; F04 shows "từ do bạn thêm" only for the PERSONAL hit | — | self | |  |

#### 4.1.8.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_002_SC_EDGE_001 | LD_EffectiveRules_UC_002_SQ_004 | SEQ_LD_EffectiveRules_UC_002_Edge_NoPersonalKeyword_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_002_Edge_NoPersonalKeyword_DD — Return the dictionary rules unchanged when the owner has no personal keywords   (Scenario: LD_EffectiveRules_UC_002_SC_EDGE_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: personal list is empty
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | open or save the session with personal keywords | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | empty list: nothing added |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: equal to the dictionary rules |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary | — | self | | session stays DRAFT |

#### 4.1.8.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_EffectiveRules_UC_002_SC_EXCEPTION_001 | LD_EffectiveRules_UC_002_SQ_005 | SEQ_LD_EffectiveRules_UC_002_Exc_InvalidKeywordsExcluded_DD |

#### Sequence: SEQ_LD_EffectiveRules_UC_002_Exc_InvalidKeywordsExcluded_DD — Exclude and count personal keywords with invalid data   (Scenario: LD_EffectiveRules_UC_002_SC_EXCEPTION_001)
Participants: P1=System[ext] · P2=SessionRulesLoader[ext] · P3=AppStartGate[ext] · P4=DictionaryStore[ext] · P5=EntitlementRepository[ext] · P6=PersonalKeywordStore[ext] · P7=EffectiveRulesResolver · P8=TextNormalizer
Input States: 3 of 4 keywords are invalid
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | open or save the session with personal keywords | — | async | | Trigger: User action in S04 (F02); thread=AppDispatchers.default |
| 2 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync | | A-SP-51, caller side |
| 3 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync | | sample rows |
| 4 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync | | plan for RulesQuery |
| 5 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync | | the list never leaves the device |
| 6 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync | | SIG_Matcher_015, SIG_Matcher_016, SIG_Matcher_017; pure, no I/O, no log |
| 6.1 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | accented normalized form of every row, the identity of BR-001 |
| 6.1.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.2 | EffectiveRulesResolver | EffectiveRulesResolver | isValidRow(term) | — | self | | all rows valid |
| 6.3 | EffectiveRulesResolver | EffectiveRulesResolver | appliesTo(entry, query, platform) | — | self | | platform, category, session type, version |
| 6.4 | EffectiveRulesResolver | EffectiveRulesResolver | dedupe(terms) | — | self | | 3 distinct phrases |
| 6.5 | EffectiveRulesResolver | EffectiveRulesResolver | mergePersonal(planned, applicable, personal) | — | self | | no syllable, level 4 and a repeated phrase are counted |
| 6.5.1 | — | — | — | — | — | loop [4 personal keywords] | |
| 6.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | keyOf(syllables) | — | self | | personal phrase |
| 6.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync | | dictionary or personal phrase |
| 6.5.3 | — | — | — | — | — | opt [excludedInvalidPersonal] | |
| 6.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | count the invalid keyword (internal) | — | self | | no phrase text is logged |
| 6.5.5 | — | — | — | — | — | end | |
| 6.5.6 | — | — | — | — | — | end | |
| 6.6 | EffectiveRulesResolver | EffectiveRulesResolver | mandatoryFor(rules, query, platform) | — | self | | A and C apply |
| 6.7 | EffectiveRulesResolver | SessionRulesLoader | return | — → EffectiveRules | return | | SIG_Matcher_002. Output: 4 terms, excludedInvalidPersonal = 3; state unchanged |
| 7 | SessionRulesLoader | SessionRulesLoader | return the summary of 4 terms; record only the count 3 | — | self | | session stays DRAFT |


# 5 Data Dictionary
Dữ liệu qua biên unit. Ngưỡng và trọng số của BR-006, BR-007 là hằng số biên dịch trong `MatcherLimits` (A-F05-115): không dấu từ 3 âm tiết, fuzzy từ 4 âm tiết, cửa sổ ASR 12 âm tiết, cửa sổ kịch bản 2 câu, chuỗi tối thiểu 3, điểm 1.0 / 0.7 / -0.5, hệ số đoạn đo độ phủ 2, mức từ khóa riêng mặc định 2.

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_Matcher_001 | text | String | 0 ký tự trở lên; không giới hạn trên | - | always | Văn bản ASR (partial hoặc final) hoặc văn bản viết cần chuẩn hóa, tra từ cấm, đo độ phủ. Không lưu, không ghi log (BR-004). |
| 2 | SIG_Matcher_002 | effective_rules | EffectiveRules (structured) | 0 luật trở lên | - | always | Luật hiệu lực của phiên: dictVersion (Int), entries (List<RuleEntry>), allowlist, mandatory, excludedInvalidRows, excludedByPlan, excludedInvalidPersonal (Int, từ 0). |
| 3 | SIG_Matcher_003 | rule_index | ForbiddenIndex (structured) | NotReady / Ready | - | always | Chỉ mục luật của phiên do bên gọi giữ: Ready gồm dictVersion, termCount (từ 0) và các trie bất biến. |
| 4 | SIG_Matcher_004 | match_hits | List<MatchHit> (structured) | 0 phần tử trở lên | - | always | Mỗi phần tử một lần trùng khớp: entryId, severity, matchedText, startChar, endChar (không bao gồm), replacement, source, allowlisted (luôn false), basis (EXACT, VARIANT, UNACCENTED, FUZZY). Sắp theo vị trí rồi severity. |
| 5 | SIG_Matcher_005 | mandatory_phrase | MandatoryRule (structured) | câu 0 âm tiết trở lên | - | always | Câu bắt buộc: phraseId, phrase, category, trigger, intervalMin, platform, sponsoredOnly. |
| 6 | SIG_Matcher_006 | coverage_result | CoverageResult (structured) | matchedSyllables 0 .. phraseLength | - | always | phraseId, ratio, covered (true chỉ khi đủ mọi âm tiết), matchedSyllables, phraseLength (A-F05-105, A-F05-209). |
| 7 | SIG_Matcher_007 | severity | Enum | 1 / 2 / 3 | - | always | Mức nghiêm trọng của luật (FR-LIVE-006). |
| 8 | SIG_Matcher_008 | replacement | String? | null hoặc văn bản gợi ý | - | always | Cách nói thay thế của luật; null với từ khóa riêng không trùng dòng từ điển. |
| 9 | SIG_Matcher_009 | index_status | Enum | READY / NOT_READY | - | always | Phân biệt "index not ready" với "không có hit". |
| 10 | SIG_Matcher_010 | align_request | AlignRequest (structured) | 0 câu trở lên | - | always | recentText (String), sentences (List<SentenceUnit>), cursor (AlignCursor). |
| 11 | SIG_Matcher_011 | align_result | AlignResult (structured) | status: ALIGNED / NOT_ALIGNED / NO_SCRIPT / SCRIPT_FINISHED | - | always | cursor, score, consecutiveSyllables (0 .. 12), completedSentenceIndex (Int?), scriptFinished, status, movedBy (NONE, ALIGNMENT, USER_BACK, USER_FORWARD), usedAsrSyllables (0 .. 12). |
| 12 | SIG_Matcher_012 | cursor | AlignCursor (structured) | NONE (-1, 0) hoặc sentenceIndex từ 0, syllableOffset từ 0 | - | always | Con trỏ đọc: chỉ số câu và số âm tiết đã đọc của câu đó. |
| 13 | SIG_Matcher_013 | step_direction | Enum | BACK / FORWARD | - | always | Yêu cầu lùi hoặc tiến một câu của người dùng. |
| 14 | SIG_Matcher_014 | sentences | List<SentenceUnit> (structured) | 0 câu trở lên | - | always | Toàn bộ câu kịch bản theo thứ tự: index, text, blockId. |
| 15 | SIG_Matcher_015 | rules_query | RulesQuery (structured) | plan: FREE / PRO_MONTH / PRO_YEAR | - | always | platform (TIKTOK, SHOPEE, FACEBOOK, OTHER), categories, sessionType (SALES, REVIEW, KNOWLEDGE), dictVersion, plan, sponsored (Boolean). |
| 16 | SIG_Matcher_016 | dictionary_snapshot | DictionarySnapshot (structured) | 0 dòng trở lên | - | always | version, entries, allowlist, mandatory của phiên bản từ điển đang dùng. |
| 17 | SIG_Matcher_017 | personal_keywords | List<PersonalKeyword> (structured) | severity: null hoặc 1 .. 3 | - | always | id, phrase, severity (null = chưa chọn, hiểu là 2), ownerId. Danh sách không rời thiết bị. |
| 18 | SIG_Matcher_018 | normalized_text | NormalizedText (structured) | spokenLength từ 0 | - | always | syllables (accented, unaccented, tokenIndex, startChar, endChar, alternate?, alternateUnaccented?, joinsNext, fromDigits), tokens (digitForm, wordForm), spokenLength. |
| 19 | SIG_Matcher_019 | coverage_ratio | Double | 0.0 .. 1.0, bước 0.001 | - | always | matchedSyllables / phraseLength; bên gọi áp ngưỡng 80% của FR-LIVE-007. |

# 6 Source Code Construction
Module Gradle `matcher` là thư viện Kotlin/JVM thuần (không plugin Android), bật explicit API mode, phụ thuộc duy nhất `javax.inject`. Không có `di/`: các unit dùng `@Inject constructor` và `@Singleton` (A-F05-202).
## 6.1 Application Source Code Structure

```text
src/matcher/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/matcher/
    ├── Matcher.kt                        - Unit CMP_MATCH_UT_001
    ├── align/
    │   └── ScriptAligner.kt              - Unit CMP_MATCH_UT_004
    ├── index/
    │   └── PhraseIndexBuilder.kt         - Unit CMP_MATCH_UT_003
    ├── model/                            - Non-unit
    │   ├── AlignCursor.kt
    │   ├── AlignRequest.kt
    │   ├── AlignResult.kt
    │   ├── AlignStatus.kt
    │   ├── AllowRule.kt
    │   ├── CoverageResult.kt
    │   ├── DictionarySnapshot.kt
    │   ├── EffectiveRules.kt
    │   ├── ForbiddenIndex.kt
    │   ├── IndexStatus.kt
    │   ├── MandatoryRule.kt
    │   ├── MandatoryTrigger.kt
    │   ├── MatchBasis.kt
    │   ├── MatchHit.kt
    │   ├── MatchMode.kt
    │   ├── MatcherLimits.kt
    │   ├── MoveSource.kt
    │   ├── NormToken.kt
    │   ├── NormalizedText.kt
    │   ├── NumberShape.kt
    │   ├── PersonalKeyword.kt
    │   ├── Plan.kt
    │   ├── Platform.kt
    │   ├── RuleEntry.kt
    │   ├── RulesQuery.kt
    │   ├── SentenceUnit.kt
    │   ├── SessionType.kt
    │   ├── SourceLabel.kt
    │   ├── StepDirection.kt
    │   ├── Syllable.kt
    │   ├── TermRef.kt
    │   └── TrieNode.kt
    ├── normalize/
    │   └── TextNormalizer.kt             - Unit CMP_MATCH_UT_002
    └── rules/
        └── EffectiveRulesResolver.kt     - Unit CMP_MATCH_UT_005
```

| Layer | Package | Role | Software Unit? |
| --- | --- | --- | --- |
| Domain | app.livedirector.matcher | Facade Matcher | Unit |
| Domain | app.livedirector.matcher.normalize / index / align / rules | Bốn unit còn lại | Unit |
| Domain | app.livedirector.matcher.model | Kiểu dữ liệu và hằng số | Non-unit |

## 6.2 Software Unit to Source Code Mapping

| **Unit ID** | **Unit Name** | **Source File Path** | **Function / Method Name** | **Method ID** |
| --- | --- | --- | --- | --- |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | fun buildIndex(rules: EffectiveRules): ForbiddenIndex | CMP_MATCH_UT_001_MT_001 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | fun findForbidden(text: String, index: ForbiddenIndex): List<MatchHit> | CMP_MATCH_UT_001_MT_002 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | fun scanWritten(text: String, index: ForbiddenIndex): List<MatchHit> | CMP_MATCH_UT_001_MT_003 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | fun coverage(text: String, phrase: MandatoryRule): CoverageResult | CMP_MATCH_UT_001_MT_004 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | fun indexStatus(index: ForbiddenIndex): IndexStatus | CMP_MATCH_UT_001_MT_005 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun search(text: String, index: ForbiddenIndex.Ready): List<MatchHit> | CMP_MATCH_UT_001_MT_006 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun findCandidates(syllables: List<Syllable>, index: ForbiddenIndex.Ready): List<Candidate> | CMP_MATCH_UT_001_MT_007 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun walk(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, basis: MatchBasis, found: MutableList<Candidate>,) | CMP_MATCH_UT_001_MT_008 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun walkFuzzy(node: TrieNode, syllables: List<Syllable>, keys: List<List<String>>, start: Int, at: Int, found: MutableList<Candidate>,) | CMP_MATCH_UT_001_MT_009 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun merge(found: List<Candidate>, syllables: List<Syllable>, entries: List<RuleEntry>): List<Candidate> | CMP_MATCH_UT_001_MT_010 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun contextSpans(root: TrieNode, syllables: List<Syllable>, keys: List<List<String>>): List<Candidate> | CMP_MATCH_UT_001_MT_011 |
| CMP_MATCH_UT_001 | Matcher | Matcher.kt | private fun countInOrder(wanted: List<Syllable>, spoken: List<Syllable>): Int | CMP_MATCH_UT_001_MT_012 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | fun normalize(text: String): NormalizedText | CMP_MATCH_UT_002_MT_001 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun nfc(value: String): String | CMP_MATCH_UT_002_MT_002 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun nfd(value: String): String | CMP_MATCH_UT_002_MT_003 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun scanTokens(text: String): List<IntRange> | CMP_MATCH_UT_002_MT_004 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun numberDigits(surface: String): String? | CMP_MATCH_UT_002_MT_005 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun readNumber(value: Int): List<Reading> | CMP_MATCH_UT_002_MT_006 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun readHundreds(value: Int, full: Boolean): List<Reading> | CMP_MATCH_UT_002_MT_007 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun unaccent(accented: String): String | CMP_MATCH_UT_002_MT_008 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun placeTone(word: String): String | CMP_MATCH_UT_002_MT_009 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun sameNumber(text: String, syllables: List<Syllable>, words: List<String>, i: Int): Boolean | CMP_MATCH_UT_002_MT_010 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun joinsWords(words: List<String>, i: Int): Boolean | CMP_MATCH_UT_002_MT_011 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun shortFormAfterScale(words: List<String>, i: Int): Boolean | CMP_MATCH_UT_002_MT_012 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun isScale(words: List<String>, i: Int): Boolean | CMP_MATCH_UT_002_MT_013 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun readings(syllables: List<Syllable>): List<List<Syllable>> | CMP_MATCH_UT_002_MT_014 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun shapeOf(syllables: List<Syllable>): NumberShape | CMP_MATCH_UT_002_MT_015 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun fitsNumbers(syllables: List<Syllable>, from: Int, to: Int, shape: NumberShape): Boolean | CMP_MATCH_UT_002_MT_016 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | private fun cutsAfterTens(syllables: List<Syllable>, i: Int): Boolean | CMP_MATCH_UT_002_MT_017 |
| CMP_MATCH_UT_002 | TextNormalizer | normalize/TextNormalizer.kt | internal fun isNumberOrPercent(syllables: List<Syllable>, i: Int): Boolean | CMP_MATCH_UT_002_MT_018 |
| CMP_MATCH_UT_003 | PhraseIndexBuilder | index/PhraseIndexBuilder.kt | fun build(rules: EffectiveRules): ForbiddenIndex | CMP_MATCH_UT_003_MT_001 |
| CMP_MATCH_UT_003 | PhraseIndexBuilder | index/PhraseIndexBuilder.kt | private fun insert(root: Node, keys: List<String>, term: TermRef) | CMP_MATCH_UT_003_MT_002 |
| CMP_MATCH_UT_003 | PhraseIndexBuilder | index/PhraseIndexBuilder.kt | private fun freeze(node: Node): TrieNode | CMP_MATCH_UT_003_MT_003 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | fun align(request: AlignRequest): AlignResult | CMP_MATCH_UT_004_MT_001 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | fun step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult | CMP_MATCH_UT_004_MT_002 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | private fun syllablesOf(sentence: SentenceUnit): List<Syllable> | CMP_MATCH_UT_004_MT_003 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | private fun bestAlignment(recent: List<Syllable>, window: List<Syllable>): Alignment | CMP_MATCH_UT_004_MT_004 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | private fun pairScore(heard: Syllable, written: Syllable): Double | CMP_MATCH_UT_004_MT_005 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | private fun advance(sentences: List<SentenceUnit>, index: Int, consumed: Int): AlignResult | CMP_MATCH_UT_004_MT_006 |
| CMP_MATCH_UT_004 | ScriptAligner | align/ScriptAligner.kt | private fun firstSpoken(sentences: List<SentenceUnit>, candidates: IntProgression): Int? | CMP_MATCH_UT_004_MT_007 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | fun resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>,): EffectiveRules | CMP_MATCH_UT_005_MT_001 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun keyOf(syllables: List<Syllable>): String | CMP_MATCH_UT_005_MT_002 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun isValidRow(term: Term): Boolean | CMP_MATCH_UT_005_MT_003 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun appliesTo(entry: RuleEntry, query: RulesQuery, platform: String): Boolean | CMP_MATCH_UT_005_MT_004 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun dedupe(terms: List<Term>): List<Term> | CMP_MATCH_UT_005_MT_005 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun mergePersonal(planned: List<Term>, applicable: List<Term>, personal: List<PersonalKeyword>): Merge | CMP_MATCH_UT_005_MT_006 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun rowFor(keyword: List<Syllable>, bySaying: Map<String, List<Term>>): Term? | CMP_MATCH_UT_005_MT_008 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun personalEntry(id: String, phrase: String, level: Int): RuleEntry | CMP_MATCH_UT_005_MT_009 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun mandatoryFor(rules: List<MandatoryRule>, query: RulesQuery, platform: String): List<MandatoryRule> | CMP_MATCH_UT_005_MT_007 |
| CMP_MATCH_UT_005 | EffectiveRulesResolver | rules/EffectiveRulesResolver.kt | private fun sayings(rows: List<Term>): Map<String, List<Term>> | CMP_MATCH_UT_005_MT_010 |
