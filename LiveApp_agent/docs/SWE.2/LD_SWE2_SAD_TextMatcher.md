Software Architectural Design

TextMatcher

**Project Code: LD**

| Version | 1.0.4 |
| --- | --- |
| Effective date | 24-Dec-2026 |

Record of change

| No | Date  | Version  | Change Description  | Reason  | Creator  | Reviewer  | Approver  |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 15-Dec-2026 | 1.0.0 | Section 1: Add introduction<br>Section 2: Add component model, component descriptions, relationships, interfaces and SWE.1 interface traceability<br>Section 3: Add scenario realization of 8 usecases, initialization, modes, concurrency and resources | First created | AI agent (SWE.2) | Owner | - |
| 2 | 16-Dec-2026 | 1.0.1 | Section 2: align with the shared decisions A-SP-38 and A-SP-41 (RulesQuery.sponsored, MandatoryRule.sponsoredOnly, sponsorship rule of the mandatory phrases)<br>Section 3: update the scenarios that load the effective rules (main and alternate of the effective rules use case) | Alignment with decisions A-SP-26..A-SP-42 | AI agent (SWE.2) | Owner | - |
| 3 | 21-Dec-2026 | 1.0.3 | 2026-12-21 PROP-02 and review fixes<br>Section 1: design rule for the app start gate; boundary with the callers as written by their SADs; JVM dependency and DI of `matcher`; behaviour contract shared with the server filter<br>Section 2: real callers (SessionRulesLoader, MandatoryPhraseTracker, ScriptScanner) and AppStartGate in the component model; `Platform`, `SessionType`, `Plan` declared by `matcher`; one `MatchHit` for every occurrence; aligner usable on any dispatcher<br>Section 3: wait for the start gate before every resolve; validation step in the resolver scenarios; arm order of A-SP-54; `Plan` values; thread of the aligner; release of the rule index<br>| Review findings of 17-Dec-2026 and decisions A-SP-49, A-SP-51, A-SP-54 | AI agent (SWE.2) | Owner | - |
| 4 | 24-Dec-2026 | 1.0.4 | 24-Dec-2026 PROP-03<br>Section 2: number boundaries, both readings of a number written in digits, one place for the tone mark, "%" as "phần trăm", merged rule of a personal keyword that repeats a dictionary row; `ForbiddenIndex` also holds the unaccented allowlist trie<br>Section 3: new scenarios for PROP-03 M1, M2, M3, M5; alignment scores of SQ_007 and SQ_009 are 0.7 with run 1 (M6); collision scenario keeps variants, allowlist and replacement (M4) | PROP-03 (M1..M6) | AI agent (SWE.2) | Owner | - |

# Table of Contents

- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
  - [1.2 Scope](#12-scope)
  - [1.3 Definitions, Acronyms, and Abbreviations](#13-definitions-acronyms-and-abbreviations)
  - [1.4 References](#14-references)
  - [1.5 Overview](#15-overview)
- [2 Static Architecture](#2-static-architecture)
  - [2.1 Component Model](#21-component-model)
  - [2.2 Component Descriptions](#22-component-descriptions)
    - [2.2.1 MAIN Components](#221-main-components)
    - [2.2.2 RELATED Components](#222-related-components)
  - [2.3 Component Relationships](#23-component-relationships)
  - [2.4 Interface Definition](#24-interface-definition)
    - [2.4.1 Data Types & Contracts](#241-data-types--contracts)
    - [2.4.2 SWE.1 Interface Traceability](#242-swe1-interface-traceability)
- [3 Dynamic Architecture](#3-dynamic-architecture)
  - [3.1 Scenario Realization](#31-scenario-realization)
    - [3.1.1 Initialization](#311-initialization)
    - [3.1.2 TextNormalize – Normalize Text into Syllable Forms](#312-textnormalize--normalize-text-into-syllable-forms)
    - [3.1.3 PhraseMatch – Detect Prohibited Phrase in Text](#313-phrasematch--detect-prohibited-phrase-in-text)
    - [3.1.4 PhraseMatch – Prepare Rule Index for a Session](#314-phrasematch--prepare-rule-index-for-a-session)
    - [3.1.5 PhraseMatch – Measure Mandatory Phrase Coverage](#315-phrasematch--measure-mandatory-phrase-coverage)
    - [3.1.6 ScriptAlign – Track Reading Position from Speech](#316-scriptalign--track-reading-position-from-speech)
    - [3.1.7 ScriptAlign – Reposition Reading Pointer on User Request](#317-scriptalign--reposition-reading-pointer-on-user-request)
    - [3.1.8 EffectiveRules – Resolve Effective Rule Set for a Session](#318-effectiverules--resolve-effective-rule-set-for-a-session)
    - [3.1.9 EffectiveRules – Merge Personal Keywords into the Effective Rule Set](#319-effectiverules--merge-personal-keywords-into-the-effective-rule-set)
  - [3.2 Software Modes](#32-software-modes)
  - [3.3 Concurrency Model](#33-concurrency-model)
  - [3.4 Resource Usage](#34-resource-usage)

# 1 Introduction
This document is the Software Architectural Design (SWE.2) of function F05 TextMatcher of the Livestream Director app (project code LD). It turns the SWE.1 requirements of the function into components, interfaces and scenario sequences. Structures are shown as tables (T-CMP, T-SEQ); no diagram images are used.

## 1.1 Purpose
This SAD defines the software architecture of TextMatcher: the components, their responsibilities, relationships and interfaces, and the dynamic realization of the 8 usecases and 51 scenarios of its SRS. TextMatcher is the pure-Kotlin text engine of the app. It normalizes Vietnamese text into syllables, finds prohibited phrases in ASR text and in written scripts, measures the coverage of a mandatory phrase, aligns the speech with the script to move the reading pointer, and calculates the effective rule set of a session from the dictionary and the personal keywords of the owner.

Design rules that govern the implementation:
- The module `matcher` is a leaf of pure Kotlin: no Android API, no I/O, no network, no dependency on another project module. The other modules depend on it only for the matching ports and the rule model types.
- The hot path `Matcher.findForbidden` is a pure function of its two arguments and never touches disk or network (NFR-PERF-001: partial ASR text to alert within 300 ms at p95; the matcher call itself has a budget of 50 ms at p95, an unmeasured assumption).
- Every component is stateless. The rule index is held by its caller (GuardianEngine of F08 and RuleIndexHolder of F04 each hold their own, A-SP-04) and the reading pointer by TeleprompterEngine (A-SP-05); the module keeps nothing between two calls and stores no text (BR-004).
- Each matching rule of BR-006 and each false-alarm control of BR-007 is applied by the matcher alone: callers never re-implement them, so the live path and the pre-live scan give the same answer for the same text.
- Every caller of `EffectiveRulesResolver.resolve` waits for `AppStartGate.await()` before it reads the plan and the personal keywords (A-SP-51, A-F05-201), so a value that is not loaded yet is never taken for the plan or for the list of the owner. A text that could not be scanned is reported as "not checked", never as clean.
- The hard constraints C-1..C-4 are not touched: the module calls no AI service, takes no payment, uses no microphone or audio, and reads no data of other apps. The app states nothing about the legal status of a phrase (BR-005); a match is a hint with a replacement taken from the dictionary.

## 1.2 Scope
The SAD covers the usecases LD_TextNormalize_UC_001 (normalization, BR-006 steps 1 and 2), LD_PhraseMatch_UC_001 to UC_003 (phrase lookup with the controls of BR-007, rule index preparation, coverage of a mandatory phrase for FR-LIVE-007), LD_ScriptAlign_UC_001 and UC_002 (alignment of speech with the script and repositioning of the reading pointer, BR-006 step 3, FR-LIVE-003) and LD_EffectiveRules_UC_001 and UC_002 (effective rules of BR-001 narrowed by the plan of BR-003, merged with the personal keywords of PROP-01/C2). It also covers the non-functional requirements LD_NFR_PERFORMANCE_004 (recall and precision on the standard recordings), LD_NFR_PERFORMANCE_151 (50 ms per matcher call) and LD_NFR_RESOURCE_151 (10 MB for the rule index of 1,500 rules).

Components in scope (MAIN), all in module `matcher`: Matcher (owner of the shared port SP-04 together with TextNormalizer), TextNormalizer, PhraseIndexBuilder, ScriptAligner (owner of SP-05) and EffectiveRulesResolver (owner of SP-06). The rule model types of package `app.livedirector.matcher.model` belong to F05 and are used by the other functions.

Boundary with other functions and systems:
- LiveGuardian (F08) holds its rule index and calls `Matcher.findForbidden` on every ASR partial (GuardianEngine); its MandatoryPhraseTracker asks for the coverage of a mandatory phrase and applies the 80% threshold of FR-LIVE-007; the alert decision stays in F08.
- PreCheck (F04) holds its own index (RuleIndexHolder) and scans the written script with the same engine (ScriptScanner, and `PreCheckService.scanText` for free texts); LiveTeleprompter (F07) holds the reading pointer and calls the aligner; SessionSetup (F02) calculates the effective rules when the user creates or edits a session (SessionRulesLoader). DirectorClock (F09), TemplateFramePlanner and RepeatMilestoneService (F06) also call `resolve`; this SRS has no scenario for them.
- DictionarySync (F12) owns the dictionary rows and the snapshot (SP-07); BillingEntitlement (F13) owns the plan (SP-13); PersonalKeywords (F14) owns the personal keywords (SP-15). TextMatcher reads none of them: the caller passes them to `EffectiveRulesResolver.resolve` (A-SP-06).
- No Edge Function, no Supabase call, no Google Play, no AI provider and no Android framework API is used. The dependencies are the Kotlin standard library, `javax.inject` and `java.text.Normalizer`. `java.text.Normalizer` exists only on the JVM: it is used in the two internal functions `nfc` and `nfd` of TextNormalizer, which a later Kotlin Multiplatform build replaces by `expect` / `actual`. The module declares no Hilt `@Module`: its classes have `@Inject` constructors and are `@Singleton`, and the Hilt graph is built in module `app` (A-F05-202; not verified by a build).
- The server filter of ScriptAI (F03, `DictionaryFilter`, FR-AI-003) applies the behaviour of BR-006 and BR-007 in another language (SRS Q10). F05 owns this behaviour contract and one shared test vector file, `matcher_vectors.json` in the test resources of module `matcher` (input text, accented and unaccented syllables, numbers as words, rules, expected hits, allowlist cases). The JVM test of `matcher` and the Deno test of `DictionaryFilter` run the same file (A-F05-203).

## 1.3 Definitions, Acronyms, and Abbreviations

| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | Syllable | One Vietnamese word separated by spaces after normalization; the unit of every comparison of the module (BR-006) |
| 2 | Accented form / unaccented form | Lower-case NFC syllable with its tone marks / the same syllable after NFD, removal of combining marks (category Mn) and "đ" to "d" |
| 3 | Spoken form | The text with every number read as words ("100" as "một trăm"); lengths and comparisons use it because ASR returns words |
| 4 | Rule index (ForbiddenIndex) | Immutable in-memory structure built from the effective rules: syllable tries, wildcard keys for fuzzy terms and the allowlist contexts |
| 5 | Trie | Prefix tree over syllables; a lookup walks the text once without scanning the whole rule list |
| 6 | Match basis | How a hit was found: EXACT, VARIANT, UNACCENTED (phrases of at least 3 syllables) or FUZZY (mode fuzzy, at least 4 syllables, one wrong syllable) |
| 7 | Allowlist context | A longer phrase, for example "không cam kết 100%", inside which an occurrence of the banned term is not reported (BR-007) |
| 8 | Effective rules | The terms and mandatory phrases of a session after filtering by platform, category, session type and dictionary version (BR-001), narrowing by plan (BR-003) and merging of personal keywords |
| 9 | Personal keyword | A phrase added by the owner with an optional level 1 to 3; reported with the source label "từ do bạn thêm" |
| 10 | Reading pointer (AlignCursor) | A pair (sentence index, syllables read in the sentence), held by the caller and passed in each alignment call |
| 11 | Alignment window | The unread part of the current sentence and the next sentence; at most 2 sentences |
| 12 | Run | The number of consecutive matched syllables of an alignment; an alignment is accepted from a run of 3 |
| 13 | Coverage | The share of the syllables of a mandatory phrase found in order in a text; the 80% threshold is applied by the caller |
| 14 | ASR / partial result | Automatic speech recognition / a not yet final recognition text, produced several times per second during LIVE |
| 15 | p95 | The 95th percentile of the measured call times |
| 16 | SP-nn | Shared port nn of `shared_ports.md`: an interface that crosses a function boundary, with a frozen signature |
| 17 | T-CMP / T-SEQ | Text component model tables of section 2.1 / text sequence tables of section 3.1 |
| 18 | Main-safe | A function that can be called from the Main dispatcher; the functions of this module are not main-safe and the caller chooses the dispatcher |

## 1.4 References

| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Source requirements (BR-001, BR-003, BR-006, BR-007, BR-008, NFR-ACC-001, FR-LIVE-003, FR-LIVE-007, PROP-01/C2) |
| 2 | LD_SWE1_TextMatcher_SRS.md | - | SWE.1 requirements of this function: 8 usecases, 51 scenarios |
| 3 | TextMatcher_QA.md (SWE.1 QA of the function) | - | SWE.1 assumptions and open questions, cited in this SAD as SRS Q1..Q31 and QA SWE.1 A-F05-nnn |
| 4 | shared_ports.md | v1.2 | Shared interfaces SP-01..SP-31 with frozen signatures and shared data types |
| 5 | component_registry.md | - | Registry of component IDs, layers, packages and modules |
| 6 | TextMatcher_QA_Log.md | - | SWE.2 assumptions (A-F05-nnn) and open questions of this SAD |
| 7 | Android Developers: Kotlin coroutines on Android | - | Dispatchers; the caller chooses the dispatcher of the pure functions |
| 8 | Java platform documentation: java.text.Normalizer | - | NFC and NFD normalization used by TextNormalizer |

## 1.5 Overview
Section 2 gives the static architecture: the component model as T-CMP tables (2.1), the component descriptions (2.2), the relationships (2.3), the interfaces (2.4), the data types (2.4.1) and the traceability to the SWE.1 interfaces (2.4.2). All interfaces were designed by the agent; each designed interface is recorded as an ASSUMPTION `A-F05-nnn` in `docs/SWE.2/QA/TextMatcher_QA_Log.md`, and the shared ports carry the `A-SP-nn` of the shared ports log.

Section 3 gives the dynamic architecture: for the initialization and for each of the 51 scenarios of the 8 usecases a Scenario-Components matrix followed by its T-SEQ sequence (3.1), then the software modes (3.2), the concurrency model (3.3) and the resource usage (3.4).

# 2 Static Architecture
## 2.1 Component Model

#### Component Model: CM-TextMatcher-01 — Text normalization, phrase matching, script alignment and effective rules (module `matcher`)

| Component ID | Tên | Layer | Type | Trách nhiệm (1 dòng) | Phụ thuộc (Component ID, …) |
| --- | --- | --- | --- | --- | --- |
| CMP-UI-SES-RULES | SessionRulesLoader | Domain | Kotlin use case (pure) | Chờ cổng khởi động, gom từ điển, gói và từ khóa riêng rồi gọi bộ tính luật khi người dùng tạo hoặc sửa phiên (F02) | CMP-CORE-ASG, CMP-DICT, CMP-BILL-ENT, CMP-CORE-PKW, CMP-MATCH-RULES |
| CMP-LIVE-GUARD | GuardianEngine | Domain | Kotlin engine (pure) | Giữ chỉ mục luật của phiên, dựng chỉ mục khi arm và gọi tìm cụm cấm trên văn bản ASR (F08) | CMP-CORE-ASG, CMP-DICT, CMP-BILL-ENT, CMP-CORE-PKW, CMP-MATCH-RULES, CMP-MATCH |
| CMP-LIVE-GRD-MAND | MandatoryPhraseTracker | Domain | Kotlin component (pure) | Gọi đo độ phủ câu bắt buộc trên văn bản ASR và áp ngưỡng 80% (F08) | CMP-MATCH |
| CMP-LIVE-PRE-SCAN | ScriptScanner | Domain | Kotlin component (pure) | Quét văn bản kịch bản đã viết bằng cùng engine và đọc trạng thái chỉ mục (F04) | CMP-MATCH |
| CMP-LIVE-TPR | TeleprompterEngine | Domain | Kotlin engine | Giữ con trỏ đọc, gọi bộ căn chỉnh theo văn bản ASR và theo yêu cầu lùi hoặc tiến (F07) | CMP-MATCH-ALIGN |
| CMP-MATCH | Matcher | Domain | Kotlin facade (pure) | Dựng chỉ mục luật, tìm cụm cấm, quét văn bản đã viết, đo độ phủ câu bắt buộc, báo trạng thái chỉ mục | CMP-MATCH-NORM, CMP-MATCH-IDX |
| CMP-MATCH-ALIGN | ScriptAligner | Domain | Kotlin component (pure) | Căn chỉnh 12 âm tiết ASR gần nhất với cửa sổ 2 câu và dịch chuyển con trỏ một câu | CMP-MATCH-NORM |
| CMP-MATCH-RULES | EffectiveRulesResolver | Domain | Kotlin component (pure) | Tính luật hiệu lực của phiên (BR-001) và hợp nhất từ khóa riêng | CMP-MATCH-NORM |
| CMP-MATCH-IDX | PhraseIndexBuilder | Domain | Kotlin component (pure; syllable trie) | Dựng cấu trúc tìm kiếm trong bộ nhớ từ luật hiệu lực | CMP-MATCH-NORM |
| CMP-MATCH-NORM | TextNormalizer | Domain | Kotlin component (pure) | Chuẩn hóa văn bản thành âm tiết có dấu và không dấu, đọc số thành chữ, giữ vị trí ký tự | — |
| CMP-DICT | DictionaryStore | Data | Repository (Room) | Cấp snapshot từ điển bất biến kèm phiên bản | — |
| CMP-BILL-ENT | EntitlementRepository | Data | Repository (cache + Supabase) | Cấp gói Free hoặc Pro của chủ phiên cho truy vấn luật | — |
| CMP-CORE-PKW | PersonalKeywordStore | Data | Store (Room; local only, owner-scoped) | Cấp danh sách từ khóa riêng của chủ hiện tại, không rời máy | — |
| CMP-CORE-ASG | AppStartGate | Core | Singleton (ready flow, await) | Cho bên gọi chờ đến khi gói và từ khóa riêng đã nạp xong, tối đa 2 giây khi khởi động nguội | — |

#### Component Relationships: CM-TextMatcher-01

| Relationship ID | From | To | Interface | Giao tiếp (sync/async/event) | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| R-01 | SessionRulesLoader | AppStartGate | AppStartGate.await | sync | Chờ gói và từ khóa riêng nạp xong trước khi đọc (A-SP-51) |
| R-02 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot | sync | Lấy snapshot từ điển để tính luật của phiên |
| R-03 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current | sync | Đọc gói của chủ phiên cho RulesQuery.plan (A-SP-23) |
| R-04 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current | sync | Đọc từ khóa riêng hiện hành của chủ phiên |
| R-05 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | Tính luật hiệu lực khi tạo hoặc sửa phiên |
| R-06 | GuardianEngine | AppStartGate | AppStartGate.await | sync | F08 chờ cổng khởi động khi arm (A-SP-51) |
| R-07 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot | sync | F08 đọc snapshot từ điển khi arm, trước khi tính luật |
| R-08 | GuardianEngine | EntitlementRepository | EntitlementRepository.current | sync | F08 đọc gói của chủ phiên cho RulesQuery.plan |
| R-09 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current | sync | F08 đọc từ khóa riêng khi arm |
| R-10 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve | sync | F08 tính luật của phiên trước khi dựng chỉ mục |
| R-11 | GuardianEngine | Matcher | Matcher.findForbidden | sync | Dựng chỉ mục khi arm và tìm cụm cấm trên partial ASR |
| R-12 | MandatoryPhraseTracker | Matcher | Matcher.coverage | sync | Đo độ phủ câu bắt buộc; ngưỡng 80% áp ở F08 |
| R-13 | ScriptScanner | Matcher | Matcher.scanWritten | sync | Quét văn bản kịch bản đã viết và đọc trạng thái chỉ mục |
| R-14 | TeleprompterEngine | ScriptAligner | ScriptAligner.align | sync | Căn chỉnh văn bản ASR với kịch bản và dịch chuyển con trỏ |
| R-15 | Matcher | PhraseIndexBuilder | PhraseIndexBuilder.build | sync | Matcher giao việc dựng cấu trúc tìm kiếm |
| R-16 | Matcher | TextNormalizer | TextNormalizer.normalize | sync | Chuẩn hóa văn bản cần tra |
| R-17 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.normalize | sync | Chuẩn hóa cụm, biến thể, ngữ cảnh allowlist khi dựng chỉ mục |
| R-18 | ScriptAligner | TextNormalizer | TextNormalizer.normalize | sync | Chuẩn hóa văn bản ASR và câu kịch bản trong cửa sổ |
| R-19 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize | sync | Chuẩn hóa cụm để phát hiện trùng và để hợp nhất từ khóa riêng |

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

---

#### 2.2.1.1 Matcher

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH |
| Layer | Domain |
| Type | Kotlin facade (pure, no Android dependency) |
| Package | app.livedirector.matcher |

**Description:** The single entry point of phrase matching and the owner of shared port SP-04. It builds the rule index of a session, finds forbidden phrases in ASR text on the hot path and in written text, and measures mandatory phrase coverage. It keeps no state between calls: the index it builds is held by the caller. `findForbidden` and `scanWritten` return one `MatchHit` for every occurrence (distinct text span) of an entry and never merge hits by `entryId`; the cooldown rule of F08 relies on this (A-F05-207). A match never starts or ends inside a number, and the allowlist is checked with the accented and the unaccented form (PROP-03 M1, A-F05-212).

**Responsibilities:**
- Builds the in-memory rule index of a session
- Finds forbidden phrases with the false-alarm controls of BR-007
- Measures mandatory phrase coverage and reports the index status

**Required Permissions:** N/A

---

#### 2.2.1.2 TextNormalizer

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH-NORM |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.matcher.normalize |

**Description:** Turns any text into NFC lower-case syllables without punctuation (BR-006 steps 1 and 2). Every syllable keeps its accented and unaccented forms and its character range in the input; numbers are read as words and keep their digit form, "%" is read as "phần trăm" (PROP-03 M2), a syllable of a number written in digits also carries its second usual reading (M3), the tone mark of the open syllables "oa", "oe" and "uy" is put in one place (M5), and every syllable is marked when it belongs to the same number as the next one (M1; after a magnitude word "một" may also be an article and joins the number only before a magnitude, at the end of the text, before "đồng" or before a filler word). It is used by every other component of the module. `java.text.Normalizer` is called only in its internal functions `nfc` and `nfd` (A-F05-202). It keeps no state.

**Responsibilities:**
- Normalizes Unicode, case and punctuation into syllables
- Keeps accented and unaccented forms with character offsets
- Reads numbers as words and keeps the digit form
- Gives both readings of a number written in digits and marks where a number begins and ends

**Required Permissions:** N/A

---

#### 2.2.1.3 PhraseIndexBuilder

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH-IDX |
| Layer | Domain |
| Type | Kotlin component (pure; syllable trie) |
| Package | app.livedirector.matcher.index |

**Description:** Builds the immutable rule index from the effective rules of a session: an accented syllable trie for phrases and variants, an unaccented trie for phrases of at least 3 syllables, wildcard keys for fuzzy phrases of at least 4 syllables, and the allowlist contexts in an accented and an unaccented trie. Every term keeps the shape of its numbers, and no wildcard key replaces a syllable of a number or of "phần trăm" (PROP-03 M1, M2). It runs once per session, before LIVE.

**Responsibilities:**
- Builds the syllable tries and the wildcard keys
- Applies the syllable-length thresholds of BR-007 per phrase and per variant
- Produces an immutable index that is safe to share between threads

**Required Permissions:** N/A

---

#### 2.2.1.4 ScriptAligner

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH-ALIGN |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.matcher.align |

**Description:** The owner of shared port SP-05. It aligns the 12 most recent ASR syllables with a window of 2 script sentences, moves the reading pointer forward only, and moves it one sentence back or forward on the request of the user. The pointer is held by the caller, so the aligner has no state: it reads only its arguments and may be called on any dispatcher. F07 calls `align` and `step` on `Dispatchers.Default`, with the whole script as sentences numbered from 0 (A-F05-208).

**Responsibilities:**
- Scores the alignment and chooses the best one (BR-006 step 3)
- Accepts an alignment only from 3 consecutive matched syllables
- Moves the pointer by one sentence on request and keeps it in range

**Required Permissions:** N/A

---

#### 2.2.1.5 EffectiveRulesResolver

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH-RULES |
| Layer | Domain |
| Type | Kotlin component (pure, no Android dependency) |
| Package | app.livedirector.matcher.rules |

**Description:** The owner of shared port SP-06. It calculates the effective rules of a session from a dictionary snapshot (BR-001), narrows them for the Free plan, decides the cooperation-disclosure sentence from `RulesQuery.sponsored` (A-SP-38), and merges the personal keywords of the current owner with the label "từ do bạn thêm". A keyword that repeats a dictionary row does not add a second entry: the row keeps its variants, allowlist contexts and replacement and takes the higher level, with the label only when the personal level is higher or when the Free plan had removed the row (PROP-03 M4, A-F05-214). It is a pure function of its three inputs and does no I/O.

**Responsibilities:**
- Filters rows by platform, category, session type, version and the sponsored flag
- Keeps one entry per phrase with the highest severity
- Merges personal keywords and counts the rows it excludes

**Required Permissions:** N/A

---

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in TextMatcher function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | SessionRulesLoader | CMP-UI-SES-RULES | Domain | F02 use case that calculates the rules when the user creates or edits a session: it waits for the start gate, reads the snapshot, the plan and the personal keywords, calls `EffectiveRulesResolver.resolve` and returns a summary to its caller (SessionEditor of F02) | LD_EffectiveRules_UC_001: resolve the effective rules of a session<br>LD_EffectiveRules_UC_002: merge personal keywords |
| 2 | GuardianEngine | CMP-LIVE-GUARD | Domain | F08 caller: LiveEngine calls `arm` during the start, before the session becomes LIVE (A-SP-54); it waits for the start gate, reads the snapshot, the plan and the personal keywords, resolves the rules and builds the rule index; then it sends each ASR partial to `Matcher.findForbidden`. `arm` returns success only after the index is built | LD_PhraseMatch_UC_001: detect a prohibited phrase<br>LD_PhraseMatch_UC_002: prepare the index<br>LD_TextNormalize_UC_001: normalize ASR text |
| 3 | MandatoryPhraseTracker | CMP-LIVE-GRD-MAND | Domain | F08 component that asks `Matcher.coverage` for a mandatory phrase and applies the 80% threshold of FR-LIVE-007 | LD_PhraseMatch_UC_003: measure coverage |
| 4 | ScriptScanner | CMP-LIVE-PRE-SCAN | Domain | F04 component that scans the script blocks with `Matcher.scanWritten` against the index held by RuleIndexHolder and reads `Matcher.indexStatus` | LD_PhraseMatch_UC_001: locate a phrase in written text<br>LD_PhraseMatch_UC_001: index not ready<br>LD_TextNormalize_UC_001: normalize written text<br>LD_EffectiveRules_UC_002: show the personal label |
| 5 | TeleprompterEngine | CMP-LIVE-TPR | Domain | F07 caller: holds the reading pointer, sends ASR text to `ScriptAligner.align` and the user step requests to `ScriptAligner.step`, both on `Dispatchers.Default` | LD_ScriptAlign_UC_001: track the reading position<br>LD_ScriptAlign_UC_002: reposition the pointer<br>LD_TextNormalize_UC_001: normalize script sentences |
| 6 | DictionaryStore | CMP-DICT | Data | F12 provider of the immutable dictionary snapshot that is the input of the resolver; read by every caller of the resolver | LD_EffectiveRules_UC_001: read the dictionary rows |
| 7 | EntitlementRepository | CMP-BILL-ENT | Data | F13 provider of the plan (a guest is always FREE) that every caller of the resolver puts in `RulesQuery.plan` | LD_EffectiveRules_UC_001: narrow the rules for the Free plan |
| 8 | PersonalKeywordStore | CMP-CORE-PKW | Data | F14 provider of the personal keywords of the current owner, read by every caller of the resolver; the list never leaves the device | LD_EffectiveRules_UC_002: merge personal keywords |
| 9 | AppStartGate | CMP-CORE-ASG | Core | Core gate (SP-29): every caller of the resolver waits for it before it reads the plan and the personal keywords; after a cold start it opens after at most 2 s | LD_EffectiveRules_UC_001: resolve the effective rules of a session<br>LD_PhraseMatch_UC_002: prepare the index |

Other callers have no scenario in this SRS and are not drawn: RuleIndexHolder (F04) calls `resolve` and `buildIndex` when S07 opens; PreCheckService (F04) calls `scanWritten` for free texts; DirectorClock (F09), TemplateFramePlanner and RepeatMilestoneService (F06) call `resolve`. They appear in the Consumer column of 2.4 (A-F05-204).

## 2.3 Component Relationships

| No. | Source Component | Target Component | Relationship Type | Description | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | SessionRulesLoader | AppStartGate | UseCase Dependency | Use case waits for the start gate before it reads the plan and the personal keywords | Domain to Core (module ui to core, A-SP-51) |
| 2 | SessionRulesLoader | DictionaryStore | Repository Dependency | Use case reads the dictionary snapshot before it asks for the rules | Domain to Data (module ui to dict-store, A-SP-24) |
| 3 | SessionRulesLoader | EntitlementRepository | Repository Dependency | Use case reads the plan of the owner for the rules query | Domain to Data (module ui to billing, A-SP-23) |
| 4 | SessionRulesLoader | PersonalKeywordStore | Repository Dependency | Use case reads the personal keywords of the current owner | Domain to Data (module ui to core) |
| 5 | SessionRulesLoader | EffectiveRulesResolver | UseCase Dependency | Use case asks the resolver for the effective rules of the session | Domain to Domain (module ui to matcher) |
| 6 | GuardianEngine | AppStartGate | UseCase Dependency | Guardian waits for the start gate when it is armed | Domain to Core (module live-engine to core, A-SP-51) |
| 7 | GuardianEngine | DictionaryStore | Repository Dependency | Engine reads the dictionary snapshot at arm time | Domain to Data (module live-engine to dict-store, via the Domain-owned port A-SP-07) |
| 8 | GuardianEngine | EntitlementRepository | Repository Dependency | Engine reads the plan of the owner for the rules query | Domain to Data (module live-engine to billing, A-SP-23) |
| 9 | GuardianEngine | PersonalKeywordStore | Repository Dependency | Engine reads the personal keywords of the owner at arm time | Domain to Data (module live-engine to core) |
| 10 | GuardianEngine | EffectiveRulesResolver | UseCase Dependency | Guardian resolves the rules of the session before building its index | Domain to Domain (module live-engine to matcher) |
| 11 | GuardianEngine | Matcher | UseCase Dependency | Guardian builds the index and searches ASR text | Domain to Domain (module live-engine to matcher) |
| 12 | MandatoryPhraseTracker | Matcher | UseCase Dependency | Tracker measures the coverage of a mandatory phrase | Domain to Domain (module live-engine to matcher) |
| 13 | ScriptScanner | Matcher | UseCase Dependency | Scanner scans written text and reads the index status | Domain to Domain (module live-engine to matcher) |
| 14 | TeleprompterEngine | ScriptAligner | UseCase Dependency | Teleprompter aligns ASR text and steps the pointer | Domain to Domain (module live-engine to matcher) |
| 15 | Matcher | PhraseIndexBuilder | UseCase Dependency | Matcher delegates the construction of the index | Domain to Domain (inside module matcher) |
| 16 | Matcher | TextNormalizer | UseCase Dependency | Matcher normalizes the text to search | Domain to Domain (inside module matcher) |
| 17 | PhraseIndexBuilder | TextNormalizer | UseCase Dependency | Builder normalizes phrases, variants and allowlist contexts | Domain to Domain (inside module matcher) |
| 18 | ScriptAligner | TextNormalizer | UseCase Dependency | Aligner normalizes the ASR text and the sentences of its window | Domain to Domain (inside module matcher) |
| 19 | EffectiveRulesResolver | TextNormalizer | UseCase Dependency | Resolver normalizes phrases to find duplicates and merges personal keywords | Domain to Domain (inside module matcher) |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | app.livedirector.matcher | `Matcher.buildIndex(rules: EffectiveRules): ForbiddenIndex` | Matcher | GuardianEngine, RuleIndexHolder | Build the in-memory rule index of a session (CPU-bound, not suspend; the caller picks `Dispatchers.Default`) | DESIGNED A-SP-04 |
| 2 | app.livedirector.matcher | `Matcher.findForbidden(text: String, index: ForbiddenIndex): List<MatchHit>` | Matcher | GuardianEngine | Find the forbidden phrases in an ASR text (hot path, pure, no I/O); one `MatchHit` for every occurrence (A-F05-207) | DESIGNED A-SP-04 |
| 3 | app.livedirector.matcher | `Matcher.scanWritten(text: String, index: ForbiddenIndex): List<MatchHit>` | Matcher | ScriptScanner, PreCheckService | Find the forbidden phrases in written text; hits carry character offsets on the original text; one `MatchHit` for every occurrence (A-F05-207) | DESIGNED A-SP-04 |
| 4 | app.livedirector.matcher | `Matcher.coverage(text: String, phrase: MandatoryRule): CoverageResult` | Matcher | MandatoryPhraseTracker, ScriptScanner | Measure how many syllables of a mandatory phrase the text contains in order | DESIGNED A-SP-04 |
| 5 | app.livedirector.matcher | `Matcher.indexStatus(index: ForbiddenIndex): IndexStatus` | Matcher | ScriptScanner | Tell whether an index is ready, so that a caller can tell "index not ready" from "no match" | DESIGNED A-F05-101 |
| 6 | app.livedirector.matcher.index | `PhraseIndexBuilder.build(rules: EffectiveRules): ForbiddenIndex` | PhraseIndexBuilder | Matcher | Build the tries, the wildcard keys and the allowlist of the index | DESIGNED A-F05-102 |
| 7 | app.livedirector.matcher.normalize | `TextNormalizer.normalize(text: String): NormalizedText` | TextNormalizer | Matcher, ScriptAligner, PhraseIndexBuilder, EffectiveRulesResolver | Normalize a text into syllables with accented and unaccented forms | DESIGNED A-SP-04 |
| 8 | app.livedirector.matcher.align | `ScriptAligner.align(request: AlignRequest): AlignResult` | ScriptAligner | TeleprompterEngine | Align the recent ASR text with the script window and move the pointer forward | DESIGNED A-SP-05 |
| 9 | app.livedirector.matcher.align | `ScriptAligner.step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult` | ScriptAligner | TeleprompterEngine | Move the pointer one sentence back or forward on the request of the user | DESIGNED A-SP-05 |
| 10 | app.livedirector.matcher.rules | `EffectiveRulesResolver.resolve(query: RulesQuery, snapshot: DictionarySnapshot, personal: List<PersonalKeyword>): EffectiveRules` | EffectiveRulesResolver | SessionRulesLoader, GuardianEngine, RuleIndexHolder, DirectorClock, TemplateFramePlanner, RepeatMilestoneService | Calculate the effective rules of a session and merge the personal keywords (pure) | DESIGNED A-SP-06 |
| 11 | app.livedirector.dict | `suspend DictionaryStore.snapshot(): DictionarySnapshot` | DictionaryStore | SessionRulesLoader, GuardianEngine, RuleIndexHolder | Read the active dictionary snapshot | DESIGNED A-SP-07 |
| 12 | app.livedirector.billing.entitlement | `EntitlementRepository.current(): StateFlow<Entitlement>` | EntitlementRepository | SessionRulesLoader, GuardianEngine, RuleIndexHolder | Read the plan of the owner for `RulesQuery.plan` | DESIGNED A-SP-13 |
| 13 | app.livedirector.core.keywords | `PersonalKeywordStore.current(): StateFlow<List<PersonalKeyword>>` | PersonalKeywordStore | SessionRulesLoader, GuardianEngine, RuleIndexHolder | Read the personal keywords of the current owner | DESIGNED A-SP-15 |
| 14 | app.livedirector.core.start | `suspend AppStartGate.await(): Unit` | AppStartGate | SessionRulesLoader, GuardianEngine, RuleIndexHolder | Wait until the stores are loaded (at most 2 s after a cold start) before the plan and the personal keywords are read | DESIGNED A-SP-51 |

### 2.4.1 Data Types & Contracts

Types of rows 1 to 10 live in package `app.livedirector.matcher.model` (rule models, owner F05; `DictionarySnapshot` is filled by F12) or in the package of their component. Fields added by F05 to the shared types are marked; none is removed (shared_ports rule 3).

Sponsorship rule (A-SP-38, A-F05-132): `resolve` keeps a mandatory rule with `sponsoredOnly = true` only when `RulesQuery.sponsored` is true and the session type is review; in every other case it excludes it. The platform and category filters apply to that rule like to every mandatory rule. `RuleEntry.rationale` and `RuleEntry.sourceRef` are filled by `DictionaryStore.snapshot` for every dictionary entry (A-SP-41); they stay null only for a personal keyword that repeats no dictionary row (PROP-03 M4).

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| RuleEntry (SP-06, extended) | entryId: String, phrase: String, variants: List<String>, severity: Int (1..3), replacement: String?, matchMode: MatchMode, source: SourceLabel; added by F05 (A-F05-110): rowId: Long, platform: String (all, tiktok, shopee, facebook), category: String (all or a category code), sessionTypes: List<String>? (null means every type), versionAdded: Int, versionRemoved: Int?, rationale: String? (reason shown by PreCheck), sourceRef: String? (policy source shown by PreCheck) | DictionarySnapshot, EffectiveRules, Matcher.buildIndex, PhraseIndexBuilder.build |
| AllowRule (added by F05, A-F05-110) | entryId: String, contextPhrase: String (a context such as "không cam kết 100%" linked to the banned entry) | DictionarySnapshot, EffectiveRules |
| MandatoryRule (SP-04, extended) | phraseId: String, phrase: String, category: String, trigger: MandatoryTrigger (PER_PRODUCT, EVERY_N_MIN, SESSION_START), intervalMin: Int?; added by F05: platform: String, sponsoredOnly: Boolean = false (true for the cooperation disclosure "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]."; set by `DictionaryStore.snapshot`, A-F05-132) | DictionarySnapshot, EffectiveRules, Matcher.coverage |
| DictionarySnapshot (SP-07, type lives in `matcher`) | version: Int, entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule> | EffectiveRulesResolver.resolve, DictionaryStore.snapshot |
| PersonalKeyword (SP-15) | id: String, phrase: String, severity: Int? (null means not chosen), ownerId: String | EffectiveRulesResolver.resolve, PersonalKeywordStore.current |
| RulesQuery (SP-06, extended) | platform: Platform, categories: List<String>, sessionType: SessionType, dictVersion: Int, plan: Plan; added by F05 (A-SP-38, A-F05-132): sponsored: Boolean = false (true when the user turned on the sponsored-content option of S04; copied from the session by the caller) | EffectiveRulesResolver.resolve |
| EffectiveRules (SP-06, extended) | dictVersion: Int, entries: List<RuleEntry>, allowlist: List<AllowRule>, mandatory: List<MandatoryRule>; added by F05 (A-F05-111): excludedInvalidRows: Int, excludedByPlan: Int, excludedInvalidPersonal: Int | EffectiveRulesResolver.resolve, Matcher.buildIndex, PhraseIndexBuilder.build |
| MatchHit (SP-04, extended) | entryId: String, severity: Int, matchedText: String, startChar: Int?, endChar: Int? (end exclusive; always set), replacement: String?, source: SourceLabel (DICTIONARY, PERSONAL; PERSONAL is shown as the label "từ do bạn thêm" by F04 and F08), allowlisted: Boolean (always false in a returned list, A-F05-104); added by F05: basis: MatchBasis. A returned list has one item for every occurrence: hits of one entry are not merged; overlapping spans of the same entry count as one occurrence (strongest basis, then longest span), A-F05-207 | Matcher.findForbidden, Matcher.scanWritten |
| MatchBasis / MatchMode | enum MatchBasis EXACT, VARIANT, UNACCENTED, FUZZY; enum MatchMode EXACT_SYLLABLE, FUZZY | MatchHit, RuleEntry |
| CoverageResult (SP-04, extended) | phraseId: String, ratio: Double (matchedSyllables / phraseLength, rounded to 0.001), covered: Boolean (true only when every syllable is found; the 80% threshold is applied by the caller, A-F05-105); added by F05: matchedSyllables: Int, phraseLength: Int | Matcher.coverage |
| ForbiddenIndex | sealed: Ready(dictVersion: Int, termCount: Int, accentedTrie, unaccentedTrie, wildcardKeys, allowlistTrie, allowlistUnaccentedTrie; immutable; every term of a trie keeps the shape of its numbers, that is which neighbouring syllables of the term belong to one number) and NotReady (constant placeholder held by the caller while the index is being built) | Matcher.buildIndex, Matcher.findForbidden, Matcher.scanWritten, Matcher.indexStatus, PhraseIndexBuilder.build |
| IndexStatus | enum READY, NOT_READY (the status text "index not ready" of the SRS) | Matcher.indexStatus |
| NormalizedText | syllables: List<Syllable>, tokens: List<NormToken>, spokenLength: Int (syllables after numbers are read as words) | TextNormalizer.normalize |
| Syllable | accented: String (NFC, lower case), unaccented: String (NFD without Mn, đ to d), tokenIndex: Int, startChar: Int, endChar: Int (range of the token in the input; both syllables of "một trăm" carry the range of "100"); added by PROP-03 (A-F05-212, A-F05-213): alternate: String?, alternateUnaccented: String? (second reading, only for a syllable of a number written in digits), joinsNext: Boolean (this syllable and the next belong to one number), fromDigits: Boolean | NormalizedText |
| NormToken | index: Int, startChar: Int, endChar: Int, digitForm: String? (set for a number), wordForm: List<String>? (the syllables read as words, set for a number) | NormalizedText |
| SentenceUnit (SP-05) | index: Int (0-based; "sentence 1" of the SRS is index 0), text: String, blockId: String | AlignRequest, ScriptAligner.step |
| AlignCursor (SP-05, extended) | sentenceIndex: Int, syllableOffset: Int (syllables of the sentence already read); added by F05: constant NONE = (-1, 0) for "no reading pointer" (A-F05-109; a defensive value, not reached in LIVE, A-F05-206) | AlignRequest, AlignResult, ScriptAligner.step |
| AlignRequest (SP-05) | recentText: String, sentences: List<SentenceUnit> (the whole ordered script; the aligner reads at most 2 from the cursor), cursor: AlignCursor | ScriptAligner.align |
| AlignResult (SP-05, extended) | cursor: AlignCursor, score: Double, consecutiveSyllables: Int, completedSentenceIndex: Int?, scriptFinished: Boolean; added by F05 (A-F05-108): status: AlignStatus, movedBy: MoveSource, usedAsrSyllables: Int. F07 reads cursor, completedSentenceIndex and scriptFinished (A-F05-206) | ScriptAligner.align, ScriptAligner.step |
| AlignStatus / MoveSource / StepDirection | enum AlignStatus ALIGNED, NOT_ALIGNED, NO_SCRIPT ("no script"), SCRIPT_FINISHED ("script finished"); enum MoveSource NONE, ALIGNMENT, USER_BACK, USER_FORWARD; enum StepDirection BACK, FORWARD | AlignResult, ScriptAligner.step |
| MatcherLimits (compile-time constants, A-F05-115) | UNACCENTED_MIN_SYLLABLES = 3, FUZZY_MIN_SYLLABLES = 4, ASR_WINDOW_SYLLABLES = 12, ALIGN_WINDOW_SENTENCES = 2, MIN_RUN = 3, SCORE_ACCENTED = 1.0, SCORE_UNACCENTED = 0.7, SCORE_WRONG = -0.5, COVERAGE_SPAN_FACTOR = 2, DEFAULT_PERSONAL_SEVERITY = 2, MAX_SPOKEN_NUMBER = 999999, MAX_ALTERNATE_SYLLABLES = 6 (PROP-03 M3, A-F05-213) | all components of the module |
| Shared types used | `Platform` (TIKTOK, SHOPEE, FACEBOOK, OTHER), `SessionType` (SALES, REVIEW, KNOWLEDGE) and `Plan` (FREE, PRO_MONTH, PRO_YEAR) are declared in `app.livedirector.matcher.model`, because `RulesQuery` uses them and module `matcher` depends on no other module; F02 and F13 import them (A-F05-200). `Entitlement` stays in `app.livedirector.billing.entitlement` (F13) | rows 10, 12 |

### 2.4.2 SWE.1 Interface Traceability

| SWE.1 IF ID | SWE.2 interface (No. in 2.4) | Note |
| --- | --- | --- |
| IF-ASR-TEXT | 2, 4, 8 | The matcher never subscribes to the ASR Flow; GuardianEngine, MandatoryPhraseTracker and TeleprompterEngine pass the partial or final text as the `text` and `recentText` parameters |
| IF-DICT-RULES | 10, 11 | The dictionary rows and the allowlist reach the resolver as `DictionarySnapshot`; the module does not read the dictionary store itself (A-SP-06) |
| IF-RULES-RESOLVE | 1, 10, 12 | The rules query, the plan from the entitlement and the effective rules; the effective rules feed `Matcher.buildIndex` |
| IF-PERSONAL-KEYWORDS | 10, 13 | The caller sends the current list in every resolve call; the matcher does not keep or write it (SRS Q27, A-F05-125) |
| IF-TEXT-NORMALIZE | 7 | Text in, syllables with accented and unaccented forms out |
| IF-MATCH-REQUEST | 2, 3, 4 | Hot-path search, written-text scan and coverage request |
| IF-MATCH-RESULT | 2, 3, 4, 5 | `MatchHit` list with basis, positions, replacement and source label; `CoverageResult`; `IndexStatus` |
| IF-ALIGN-REQUEST | 8, 9 | Align request and one-sentence step request |
| IF-ALIGN-RESULT | 8, 9 | Cursor, score, consecutive run, completed sentence and status |

The server filter of F03 (FR-AI-003) is not an interface of this SAD: F05 gives it the behaviour contract and the shared test vector file described in 1.2 (A-F05-203). The matching rules of PROP-03 M1, M2, M3 and M5 belong to that contract.

# 3 Dynamic Architecture
## 3.1 Scenario Realization

Each scenario of the 8 usecases, and the initialization, is realized by a Scenario-Components matrix followed by the T-SEQ sequence table of the same flow. The callers shown in the scenarios are the RELATED components of 2.2.2; the matcher components are the same in every scenario.

### 3.1.1 Initialization

*[Initialization of the function: registration of architectural subscriptions/callbacks (Flow collectors, listeners, receivers) required for operation.]*

#### 3.1.1.1 Scenario-Components mapping

**Scenario ID:** INIT<br>
**Sequence ID:** LD_TextMatcher_INIT_SQ_001<br>
**Description:** The app process starts and the DI graph creates the five stateless matcher components; the module registers no collector, and the rule index and the reading pointer stay with their callers. Trigger: System

| Step | Matcher | ScriptAligner | EffectiveRulesResolver | PhraseIndexBuilder | TextNormalizer |
| --- | --- | --- | --- | --- | --- |
| Input State | Not created | Not created | Not created | Not created | Not created |
| 1. Create the normalizer | — | — | — | — | Created as a singleton through its `@Inject` constructor; holds only constant tables for number words and tone marks<br>*Interface: Not needed* |
| 2. Create the index builder and the facade | Created as a singleton; keeps no ForbiddenIndex between calls (A-F05-117)<br>*Interface: Not needed* | — | — | Created as a singleton; uses the normalizer for every phrase and variant<br>*Interface: Not needed* | — |
| 3. Create the aligner and the resolver | — | Created as a singleton; normalizes only the 2-sentence window of each call<br>*Interface: Not needed* | Created as a singleton; reads nothing outside its three inputs<br>*Interface: Not needed* | — | — |
| 4. Leave the process | Released with the process; no cleanup code<br>*Interface: Not needed* | Released with the process<br>*Interface: Not needed* | Released with the process<br>*Interface: Not needed* | Released with the process<br>*Interface: Not needed* | Released with the process<br>*Interface: Not needed* |
| → Output State | Singleton ready; keeps no index | Singleton ready; keeps no pointer | Singleton ready; pure function of its inputs | Singleton ready; builds an index per call | Singleton ready; constant tables only |

#### 3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextMatcher_INIT_SQ_001

#### Sequence: LD_TextMatcher_INIT_SQ_001 — Create the stateless matcher components; no subscription   (Scenario: INIT)
Participants: P1=System · P2=Matcher · P3=ScriptAligner · P4=EffectiveRulesResolver · P5=PhraseIndexBuilder · P6=TextNormalizer
Input States: Matcher = Not created; ScriptAligner = Not created; EffectiveRulesResolver = Not created; PhraseIndexBuilder = Not created; TextNormalizer = Not created
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TextNormalizer | create TextNormalizer (singleton) | — | create |  | Trigger: System; thread=Main; no I/O, no subscription; @Inject constructor, no Hilt module in matcher (A-F05-202); Output: TextNormalizer = Singleton ready; constant tables only |
| 2 | System | PhraseIndexBuilder | create PhraseIndexBuilder (singleton) | — | create |  | takes TextNormalizer by constructor; Output: PhraseIndexBuilder = Singleton ready; builds an index per call |
| 3 | System | Matcher | create Matcher (singleton) | — | create |  | takes TextNormalizer and PhraseIndexBuilder by constructor; Output: Matcher = Singleton ready; keeps no index |
| 4 | System | ScriptAligner | create ScriptAligner (singleton) | — | create |  | stateless; the caller holds the cursor (A-SP-05); Output: ScriptAligner = Singleton ready; keeps no pointer |
| 5 | System | EffectiveRulesResolver | create EffectiveRulesResolver (singleton) | — | create |  | pure; the caller passes snapshot and personal keywords (A-SP-06); Output: EffectiveRulesResolver = Singleton ready; pure function of its inputs |
| 6 | System | Matcher | release the matcher singletons with the process (no collector to cancel) | — | destroy |  | exit sequence; indexes are released by their holders (GuardianEngine.disarm, RuleIndexHolder.release), A-F05-205 |
| 7 | System | ScriptAligner | release ScriptAligner with the process | — | destroy |  |  |
| 8 | System | EffectiveRulesResolver | release EffectiveRulesResolver with the process | — | destroy |  |  |
| 9 | System | PhraseIndexBuilder | release PhraseIndexBuilder with the process | — | destroy |  |  |
| 10 | System | TextNormalizer | release TextNormalizer with the process | — | destroy |  |  |

---

### 3.1.2 TextNormalize – Normalize Text into Syllable Forms

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_TextNormalize_UC_001<br>
**Description:** The SW shall normalize an input text into Unicode NFC lower-case syllables without punctuation, keeping for every syllable both the accented and the unaccented form and keeping both the digit form and the word form of every number.

#### 3.1.2.1 Main Scenario

##### 3.1.2.1.1 Normalize Written Text into Syllables

###### 3.1.2.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_001<br>
**Description:** GuardianEngine passes the ASR partial "Hôm nay, mình GIỚI THIỆU sản phẩm mới!" to the matcher, which normalizes it into 8 lower-case NFC syllables with accented and unaccented forms. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready, held by the engine | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text from the ASR stream<br>*Interface: Not needed* | — | — |
| 2. Normalize the text | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | NFC, lower case, drop "," and "!", split on spaces; return 8 syllables with both forms<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Search the accented trie with the 8 syllables; no stored phrase matches (internal)<br>*Interface: Not needed* | — |
| 4. Return the result | Receive the empty hit list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 0 hits received; no alert; text not stored (BR-004) | — | 8 syllables; 0 upper-case letters; 0 punctuation marks |

###### 3.1.2.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_001

#### Sequence: LD_TextNormalize_UC_001_SQ_001 — Normalize an ASR partial into 8 syllables   (Scenario: LD_TextNormalize_UC_001_SC_MAIN_001)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, held by the engine; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "Hôm nay, mình GIỚI THIỆU sản phẩm mới!" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts (NFR-PERF-001) |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure, no I/O, no disk, no network |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 8 syllables: hôm/hom, nay/nay, mình/minh, giới/gioi, thiệu/thieu, sản/san, phẩm/pham, mới/moi; Output: TextNormalizer = 8 syllables; 0 upper-case letters; 0 punctuation marks |
| 1.1.2 | Matcher | Matcher | search the accented trie with the 8 syllables; no stored phrase matches (internal) | — | self |  |  |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert (internal) | — | self |  | Output: GuardianEngine = 0 hits received; no alert; text not stored (BR-004) |

#### 3.1.2.2 Alternate Scenario

##### 3.1.2.2.1 Keep Digit Form and Word Form of a Number

###### 3.1.2.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_002<br>
**Description:** The aligner normalizes the script sentence "Hôm nay có 100 phần quà trong 3 ngày" and keeps "100" and "3" in both digit and word form, 10 spoken syllables. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script loaded; pointer at sentence 1, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR text | Receive the recent ASR text<br>*Interface: Not needed* | — | — |
| 2. Align against the sentence | Send the recent text, the script sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the align request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the recent ASR text<br>*Interface: TextNormalizer.normalize* | Return 5 syllables, no number in the text<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of the window sentence<br>*Interface: TextNormalizer.normalize* | Keep 9 tokens; read "100" as "một trăm" and "3" as "ba"; spoken length 10<br>*Interface: TextNormalizer.normalize* |
| 3. Compare in spoken form | — | Compare spoken syllables: the 5 ASR syllables equal syllables 1 to 5 of the sentence, so "100" and "một trăm" are equal (internal)<br>*Interface: Not needed* | — |
| ↳ | Store the returned pointer: 5 syllables read of sentence 1 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer at sentence 1, 5 syllables read | — | 9 tokens; spoken-form length 10 syllables |

###### 3.1.2.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_002

#### Sequence: LD_TextNormalize_UC_001_SQ_002 — Keep the digit form and the word form of a number   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = Script loaded, pointer at sentence 1, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay có một trăm" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | recentText + sentences + cursor; not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | recent text: 5 syllables hôm nay có một trăm |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence: token 4 = digit "100" or word "một trăm" (unaccented "mot tram"); token 8 = digit "3" or word "ba"; Output: TextNormalizer = 9 tokens; spoken-form length 10 syllables |
| 1.1.3 | ScriptAligner | ScriptAligner | compare spoken syllables: the 5 ASR syllables equal syllables 1 to 5 of the sentence, so "100" and "một trăm" are equal (internal) | — | self |  |  |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the returned pointer: 5 syllables read of sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer at sentence 1, 5 syllables read |

##### 3.1.2.2.2 Normalize Decomposed Unicode Input to NFC

###### 3.1.2.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_003<br>
**Description:** ScriptScanner scans the script sentence "Trị dứt điểm" typed in decomposed NFD form; the normalizer returns the same 3 NFC syllables as for the precomposed text. Trigger: System

| Step | ScriptScanner | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script block saved; rule index Ready | No state kept between calls | No state kept between calls |
| 1. Receive the scan request | Receive the script block text to scan<br>*Interface: Not needed* | — | — |
| 2. Normalize the NFD text | Send the written text and the session index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the written text<br>*Interface: TextNormalizer.normalize* | Compose to NFC, lower-case, split; return 3 syllables with both forms<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Search the accented trie: the 3 syllables equal the severity 3 phrase "trị dứt điểm"; map the match to the original offsets (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive 1 hit with severity 3 and replacement "hỗ trợ cải thiện" (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received for "trị dứt điểm" | — | 3 syllables identical to the precomposed input; 0 combining characters left |

###### 3.1.2.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_003

#### Sequence: LD_TextNormalize_UC_001_SQ_003 — Normalize a decomposed NFD sentence to NFC   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=ScriptScanner · P3=Matcher · P4=TextNormalizer
Input States: ScriptScanner = Script block saved, rule index Ready; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script block "Trị dứt điểm" in NFD form | — | async |  | Trigger: System; thread=AppDispatchers.default; asked by PreCheck of F04 after RuleIndexHolder built the index |
| 1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; offsets refer to the original NFD string |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | composes NFC first; syllables trị/tri, dứt/dut, điểm/diem; Output: TextNormalizer = 3 syllables identical to the precomposed input; 0 combining characters left |
| 1.1.2 | Matcher | Matcher | search the accented trie: the 3 syllables equal the severity 3 phrase "trị dứt điểm"; map the match to the original offsets (internal) | — | self |  |  |
| 1.2 | ScriptScanner | ScriptScanner | receive 1 hit with severity 3 and replacement "hỗ trợ cải thiện" (internal) | — | self |  | Output: ScriptScanner = 1 hit received for "trị dứt điểm" |

##### 3.1.2.2.3 Keep Both Usual Readings of a Number Written in Digits

###### 3.1.2.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_006<br>
**Description:** ScriptScanner scans the script sentence "Mã 11, 21, 24, 25, 105 và 1000 đơn"; the normalizer reads the 6 numbers as words and keeps a second reading for 5 of them. Trigger: System

| Step | ScriptScanner | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script block saved; rule index Ready | No state kept between calls | No state kept between calls |
| 1. Receive the scan request | Receive the script block text to scan<br>*Interface: Not needed* | — | — |
| 2. Normalize the numbers | Send the written text and the session index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the written text<br>*Interface: TextNormalizer.normalize* | Read the 6 numbers as words; keep a second reading for "21", "24", "25", "105" and "1000"; "11" has one reading<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Search the tries with every reading; no stored phrase matches (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive the empty hit list (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 0 hits received | — | 5 numbers carry 2 readings each; "11" carries 1 reading |

###### 3.1.2.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_006

#### Sequence: LD_TextNormalize_UC_001_SQ_006 — Keep both usual readings of a number written in digits   (Scenario: LD_TextNormalize_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=ScriptScanner · P3=Matcher · P4=TextNormalizer
Input States: ScriptScanner = Script block saved, rule index Ready; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script block "Mã 11, 21, 24, 25, 105 và 1000 đơn" | — | async |  | Trigger: System; thread=AppDispatchers.default |
| 1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | second readings: mốt/một, bốn/tư, lăm/năm, linh/lẻ, nghìn/ngàn (PROP-03 M3, A-F05-213); Output: TextNormalizer = 5 numbers carry 2 readings each; "11" carries 1 reading |
| 1.1.2 | Matcher | Matcher | search the tries with every reading; no stored phrase matches (internal) | — | self |  |  |
| 1.2 | ScriptScanner | ScriptScanner | receive the empty hit list (internal) | — | self |  | Output: ScriptScanner = 0 hits received |

#### 3.1.2.3 Edge Scenario

##### 3.1.2.3.1 Map "đ" to "d" and Keep Tone Marks Distinct

###### 3.1.2.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_004<br>
**Description:** The ASR partial "điểm trị trí" is normalized: "điểm" becomes "diem", and "trị" and "trí" stay different in accented form but share the unaccented form "tri". Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize the text | Send the partial text and the index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return điểm/diem, trị/tri, trí/tri; no đ left in any unaccented form<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Keep trị and trí distinct in the accented trie; the unaccented tier is used only for phrases of 3 or more syllables; no hit (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive the empty hit list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 0 hits received; no alert | — | Accented điểm, trị, trí; unaccented diem, tri, tri |

###### 3.1.2.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_004

#### Sequence: LD_TextNormalize_UC_001_SQ_004 — Map đ to d and keep tone marks distinct   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_001)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "điểm trị trí" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | unaccented = NFD without Mn, then đ to d; Output: TextNormalizer = Accented điểm, trị, trí; unaccented diem, tri, tri |
| 1.1.2 | Matcher | Matcher | keep trị and trí distinct in the accented trie; the unaccented tier is used only for phrases of 3 or more syllables; no hit (internal) | — | self |  |  |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert (internal) | — | self |  | Output: GuardianEngine = 0 hits received; no alert |

##### 3.1.2.3.2 Return Zero Syllables for Text Without Letters or Digits

###### 3.1.2.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_005<br>
**Description:** ScriptScanner scans a block "... !?" and then an empty block; the normalizer returns 0 syllables each time and the matcher returns an empty list without an error. Trigger: System

| Step | ScriptScanner | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script blocks saved; rule index Ready | No state kept between calls | No state kept between calls |
| 1. Scan the punctuation-only block | Receive the script block text to scan<br>*Interface: Not needed* | — | — |
| ↳ | Send the block text and the session index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return a result with 0 syllables, without an error<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Find 0 syllables; skip the search and return an empty list (internal)<br>*Interface: Not needed* | — |
| 2. Scan the empty block | Receive the empty block text<br>*Interface: Not needed* | — | — |
| ↳ | Send the empty text and the index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the empty text<br>*Interface: TextNormalizer.normalize* | Return a result with 0 syllables, without an error<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Find 0 syllables; return an empty list (internal)<br>*Interface: Not needed* | — |
| → Output State | 2 empty hit lists received | — | 0 syllables for both inputs; 0 errors |

###### 3.1.2.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_005

#### Sequence: LD_TextNormalize_UC_001_SQ_005 — Return 0 syllables for text without letters or digits   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_002)
Participants: P1=System · P2=ScriptScanner · P3=Matcher · P4=TextNormalizer
Input States: ScriptScanner = Script blocks saved, rule index Ready; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script block "... !?" | — | async |  | Trigger: System; thread=AppDispatchers.default; asked by PreCheck of F04 after RuleIndexHolder built the index |
| 1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | punctuation becomes separators; no letter, no digit |
| 1.1.2 | Matcher | Matcher | find 0 syllables; skip the search and return an empty list (internal) | — | self |  |  |
| 2 | System | ScriptScanner | scan the script block "" (empty text) | — | async |  | thread=AppDispatchers.default |
| 2.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | empty text is a valid input; Output: ScriptScanner = 2 empty hit lists received |
| 2.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | same result as for punctuation only; Output: TextNormalizer = 0 syllables for both inputs; 0 errors |
| 2.1.2 | Matcher | Matcher | find 0 syllables; return an empty list (internal) | — | self |  |  |

##### 3.1.2.3.3 Treat the Two Tone-Mark Positions as One

###### 3.1.2.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_TextNormalize_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_TextNormalize_UC_001_SQ_007<br>
**Description:** The ASR partial "hoà thuận thuỷ tinh khoẻ mạnh quý khách" is normalized; "hoà", "thuỷ" and "khoẻ" become the forms with the mark on the first vowel and "quý" stays. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize the text | Send the partial text and the index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return hòa, thuận, thủy, tinh, khỏe, mạnh, quý, khách; "quý" is unchanged<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Search the tries; no stored phrase matches (internal)<br>*Interface: Not needed* | — |
| ↳ | Receive the empty hit list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 0 hits received; no alert | — | 8 syllables with one place for the tone mark |

###### 3.1.2.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_TextNormalize_UC_001_SQ_007

#### Sequence: LD_TextNormalize_UC_001_SQ_007 — Treat the two tone-mark positions as one   (Scenario: LD_TextNormalize_UC_001_SC_EDGE_003)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hoà thuận thuỷ tinh khoẻ mạnh quý khách" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | tone mark moved to the first vowel of "oa", "oe", "uy"; the "u" of "qu" is excluded (PROP-03 M5); Output: TextNormalizer = 8 syllables with one place for the tone mark |
| 1.1.2 | Matcher | Matcher | search the tries; no stored phrase matches (internal) | — | self |  |  |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty hit list; raise no alert (internal) | — | self |  | Output: GuardianEngine = 0 hits received; no alert |

#### 3.1.2.4 Exception Scenario

*None defined.*

---

### 3.1.3 PhraseMatch – Detect Prohibited Phrase in Text

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PhraseMatch_UC_001<br>
**Description:** The SW shall return, for an input text, every occurrence of a prohibited phrase of the effective rules together with its term id, severity, match basis, matched text, character position and replacement, applying the false-alarm controls of BR-007.

#### 3.1.3.1 Main Scenario

##### 3.1.3.1.1 Detect Exact Accented Phrase

###### 3.1.3.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_001<br>
**Description:** GuardianEngine sends the ASR partial "mình dùng trị dứt điểm cho da"; the matcher returns one exact match of the severity 3 term at characters 10 to 22 with its replacement. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with the term "trị dứt điểm" (severity 3) | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text from the ASR stream<br>*Interface: Not needed* | — | — |
| 2. Normalize the text | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 7 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| 3. Search the index | — | Walk the accented trie from every syllable; syllables 3 to 5 reach the end of the term "trị dứt điểm" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Find no allowlist context around the span; keep the hit (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build the MatchHit: severity 3, basis EXACT, matched text "trị dứt điểm", characters 10 to 22, replacement "hỗ trợ cải thiện" (internal)<br>*Interface: Not needed* | — |
| 4. Use the result | Receive the list with 1 hit and pass it to the alert decision (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received; alert decision is the caller's (F08) | 1 match; input text not retained | — |

###### 3.1.3.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_001

#### Sequence: LD_PhraseMatch_UC_001_SQ_001 — Detect the exact accented phrase "trị dứt điểm"   (Scenario: LD_PhraseMatch_UC_001_SC_MAIN_001)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with the term "trị dứt điểm" (severity 3); Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng trị dứt điểm cho da" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts (NFR-PERF-001) |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure, no I/O; matcher share of the 300 ms budget is small (A-F05-119, not measured) |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 7 syllables with accented and unaccented forms and character ranges |
| 1.1.2 | Matcher | Matcher | walk the accented trie from every syllable; syllables 3 to 5 reach the end of the term "trị dứt điểm" (internal) | — | self |  | exact basis |
| 1.1.3 | Matcher | Matcher | find no allowlist context around the span; keep the hit (internal) | — | self |  |  |
| 1.1.4 | Matcher | Matcher | build the MatchHit: severity 3, basis EXACT, matched text "trị dứt điểm", characters 10 to 22, replacement "hỗ trợ cải thiện" (internal) | — | self |  | the text is not retained after the call returns (BR-004); Output: Matcher = 1 match; input text not retained |
| 1.2 | GuardianEngine | GuardianEngine | receive the list with 1 hit and pass it to the alert decision (internal) | — | self |  | Output: GuardianEngine = 1 hit received; alert decision is the caller's (F08) |

#### 3.1.3.2 Alternate Scenario

##### 3.1.3.2.1 Detect Phrase Through a Variant

###### 3.1.3.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_002<br>
**Description:** GuardianEngine sends "mình dùng chị dứt điểm cho da"; the matcher finds the variant "chị dứt điểm" of the term "trị dứt điểm" and reports basis variant. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready; term "trị dứt điểm" has the variant "chị dứt điểm" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 7 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented trie; the path "chị dứt điểm" ends at a variant node of the term "trị dứt điểm" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build the MatchHit: basis VARIANT, matched text "chị dứt điểm", characters 10 to 22, severity 3 and the replacement of the term (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 1 hit with basis variant (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received; replacement "hỗ trợ cải thiện" | 1 match, basis variant | — |

###### 3.1.3.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_002

#### Sequence: LD_PhraseMatch_UC_001_SQ_002 — Detect the phrase through a variant   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, term "trị dứt điểm" has the variant "chị dứt điểm"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng chị dứt điểm cho da" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 7 syllables |
| 1.1.2 | Matcher | Matcher | walk the accented trie; the path "chị dứt điểm" ends at a variant node of the term "trị dứt điểm" (internal) | — | self |  | variants live in the same trie as the phrase |
| 1.1.3 | Matcher | Matcher | build the MatchHit: basis VARIANT, matched text "chị dứt điểm", characters 10 to 22, severity 3 and the replacement of the term (internal) | — | self |  | Output: Matcher = 1 match, basis variant |
| 1.2 | GuardianEngine | GuardianEngine | receive 1 hit with basis variant (internal) | — | self |  | Output: GuardianEngine = 1 hit received; replacement "hỗ trợ cải thiện" |

##### 3.1.3.2.2 Detect Unaccented Phrase of at Least 3 Syllables

###### 3.1.3.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_003<br>
**Description:** GuardianEngine sends "mình dùng tri dut diem cho da" without diacritics; the 3-syllable term is found through the unaccented tier and reported with basis unaccented. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with a 3-syllable term | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 7 syllables; accented equals unaccented<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented trie: no path reaches the end of a term (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Walk the unaccented trie, built only from terms of at least 3 syllables: "tri dut diem" matches (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build the MatchHit: basis UNACCENTED, matched text "tri dut diem", characters 10 to 22 (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 1 hit with basis unaccented (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received | 1 match, basis unaccented | — |

###### 3.1.3.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_003

#### Sequence: LD_PhraseMatch_UC_001_SQ_003 — Detect an unaccented phrase of at least 3 syllables   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with a 3-syllable term; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng tri dut diem cho da" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | accented and unaccented forms are equal for this input |
| 1.1.2 | Matcher | Matcher | walk the accented trie: no path reaches the end of a term (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | walk the unaccented trie, built only from terms of at least 3 syllables: "tri dut diem" matches (internal) | — | self |  | UNACCENTED_MIN_SYLLABLES = 3 |
| 1.1.4 | Matcher | Matcher | build the MatchHit: basis UNACCENTED, matched text "tri dut diem", characters 10 to 22 (internal) | — | self |  | Output: Matcher = 1 match, basis unaccented |
| 1.2 | GuardianEngine | GuardianEngine | receive 1 hit with basis unaccented (internal) | — | self |  | Output: GuardianEngine = 1 hit received |

##### 3.1.3.2.3 Detect Phrase With One Wrong Syllable When Fuzzy Applies

###### 3.1.3.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_004<br>
**Description:** GuardianEngine sends "bạn không cần uốn thuốc nhé"; the fuzzy-mode term "không cần uống thuốc" of 4 syllables matches with one wrong syllable and basis fuzzy. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready; term "không cần uống thuốc" in fuzzy mode (4 syllables) | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 6 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented and unaccented tries: no exact path (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Look up the wildcard keys of fuzzy terms of at least 4 syllables: "không cần * thuốc" matches with "uốn" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build the MatchHit: basis FUZZY, matched text "không cần uốn thuốc", characters 4 to 23 (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 1 hit with basis fuzzy (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received; replacement "hỗ trợ sức khỏe" | 1 match, basis fuzzy | — |

###### 3.1.3.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_004

#### Sequence: LD_PhraseMatch_UC_001_SQ_004 — Detect a phrase with one wrong syllable in fuzzy mode   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, term "không cần uống thuốc" in fuzzy mode (4 syllables); Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "bạn không cần uốn thuốc nhé" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 6 syllables |
| 1.1.2 | Matcher | Matcher | walk the accented and unaccented tries: no exact path (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | look up the wildcard keys of fuzzy terms of at least 4 syllables: "không cần * thuốc" matches with "uốn" (internal) | — | self |  | FUZZY_MIN_SYLLABLES = 4; one wrong syllable allowed (A-F05-116) |
| 1.1.4 | Matcher | Matcher | build the MatchHit: basis FUZZY, matched text "không cần uốn thuốc", characters 4 to 23 (internal) | — | self |  | Output: Matcher = 1 match, basis fuzzy |
| 1.2 | GuardianEngine | GuardianEngine | receive 1 hit with basis fuzzy (internal) | — | self |  | Output: GuardianEngine = 1 hit received; replacement "hỗ trợ sức khỏe" |

##### 3.1.3.2.4 Detect Phrase Written With a Digit From Spoken Number Words

###### 3.1.3.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_005<br>
**Description:** GuardianEngine sends "hết mụn sau ba ngày nha"; the term "hết mụn sau 3 ngày" is indexed in spoken form, so the matcher reports an exact match at characters 0 to 19. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready; term "hết mụn sau 3 ngày" indexed as "hết mụn sau ba ngày" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 6 syllables; "ba" is a plain word syllable<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented trie; the 5 spoken syllables reach the end of the term (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build the MatchHit: basis EXACT, matched text "hết mụn sau ba ngày", characters 0 to 19 (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 1 hit (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 1 hit received; replacement "cải thiện dần khi dùng đều" | 1 match, basis exact | — |

###### 3.1.3.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_005

#### Sequence: LD_PhraseMatch_UC_001_SQ_005 — Detect a phrase written with a digit from spoken number words   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, term "hết mụn sau 3 ngày" indexed as "hết mụn sau ba ngày"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hết mụn sau ba ngày nha" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | ASR returns the word "ba"; the index holds the spoken form of the digit "3" |
| 1.1.2 | Matcher | Matcher | walk the accented trie; the 5 spoken syllables reach the end of the term (internal) | — | self |  | spoken-form length of the term is 5 syllables |
| 1.1.3 | Matcher | Matcher | build the MatchHit: basis EXACT, matched text "hết mụn sau ba ngày", characters 0 to 19 (internal) | — | self |  | Output: Matcher = 1 match, basis exact |
| 1.2 | GuardianEngine | GuardianEngine | receive 1 hit (internal) | — | self |  | Output: GuardianEngine = 1 hit received; replacement "cải thiện dần khi dùng đều" |

##### 3.1.3.2.5 Skip an Occurrence Inside an Allowlist Context

###### 3.1.3.2.5.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_005<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_006<br>
**Description:** GuardianEngine sends "bên mình không cam kết một trăm phần trăm"; the term occurrence lies inside the allowlist context, so the matcher returns an empty list. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready; term "cam kết 100%" with allowlist context "không cam kết 100%" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 11 syllables; the number and "phần trăm" are words<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented trie: "cam kết một trăm phần trăm" matches at syllables 4 to 9 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Walk the allowlist trie: "không cam kết một trăm phần trăm" covers the span; drop the hit (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.2.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_006

#### Sequence: LD_PhraseMatch_UC_001_SQ_006 — Skip an occurrence inside an allowlist context   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_005)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, term "cam kết 100%" with allowlist context "không cam kết 100%"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "bên mình không cam kết một trăm phần trăm" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 11 spoken syllables |
| 1.1.2 | Matcher | Matcher | walk the accented trie: "cam kết một trăm phần trăm" matches at syllables 4 to 9 (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | walk the allowlist trie: "không cam kết một trăm phần trăm" covers the span; drop the hit (internal) | — | self |  | allowlisted spans are removed, not flagged (A-F05-104); Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

##### 3.1.3.2.6 Locate Phrase in Written Script Text

###### 3.1.3.2.6.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_ALTERNATE_006<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_007<br>
**Description:** ScriptScanner scans the script text "Sản phẩm này tốt nhất, tốt nhất thị trường nhé!"; the matcher returns two hits with character positions on the original text. Trigger: System

| Step | ScriptScanner | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script saved; rule index Ready with the term "tốt nhất" (severity 2) | No state kept between calls | No state kept between calls |
| 1. Scan the script text | Receive the script block text to scan<br>*Interface: Not needed* | — | — |
| ↳ | Send the written text and the session index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 9 syllables with ranges on the original text<br>*Interface: TextNormalizer.normalize* |
| 2. Search the index | — | Find the term "tốt nhất" twice: syllables 4 to 5 and 6 to 7 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build 2 MatchHits, one for every occurrence: characters 13 to 21 and 23 to 31, severity 2, replacement "được nhiều khách yêu thích"; sort by start (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 2 hits and attach each to its script block (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 2 hits received; each hit keeps the replacement | 2 matches with positions on the original text | — |

###### 3.1.3.2.6.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_007

#### Sequence: LD_PhraseMatch_UC_001_SQ_007 — Locate a phrase in written script text   (Scenario: LD_PhraseMatch_UC_001_SC_ALTERNATE_006)
Participants: P1=System · P2=ScriptScanner · P3=Matcher · P4=TextNormalizer
Input States: ScriptScanner = Script saved, rule index Ready with the term "tốt nhất" (severity 2); Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script text "Sản phẩm này tốt nhất, tốt nhất thị trường nhé!" | — | async |  | Trigger: System; thread=AppDispatchers.default; asked by PreCheck of F04 after RuleIndexHolder built the index |
| 1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure; same engine as the live path |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | keeps capital letters, comma and "!" in the original; syllable ranges refer to it |
| 1.1.2 | Matcher | Matcher | find the term "tốt nhất" twice: syllables 4 to 5 and 6 to 7 (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | build 2 MatchHits: characters 13 to 21 and 23 to 31, severity 2, replacement "được nhiều khách yêu thích"; sort by start (internal) | — | self |  | A-F05-129; one MatchHit for every occurrence (A-F05-207); Output: Matcher = 2 matches with positions on the original text |
| 1.2 | ScriptScanner | ScriptScanner | receive 2 hits and attach each to its script block (internal) | — | self |  | Output: ScriptScanner = 2 hits received; each hit keeps the replacement |

#### 3.1.3.3 Edge Scenario

##### 3.1.3.3.1 One-Syllable Term Matches Exactly Only

###### 3.1.3.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_008<br>
**Description:** GuardianEngine sends "hàng feik này đẹp lắm"; the 1-syllable term "fake" is compared exactly only, so the near-miss "feik" gives an empty list. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with the 1-syllable term "fake" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 5 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Compare "feik" with the 1-syllable term "fake": only the exact accented compare applies to 1 syllable; no match (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_008

#### Sequence: LD_PhraseMatch_UC_001_SQ_008 — A one-syllable term matches exactly only   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_001)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with the 1-syllable term "fake"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "hàng feik này đẹp lắm" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 5 syllables |
| 1.1.2 | Matcher | Matcher | compare "feik" with the 1-syllable term "fake": only the exact accented compare applies to 1 syllable; no match (internal) | — | self |  | the unaccented and fuzzy tiers do not exist for 1 syllable; Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

##### 3.1.3.3.2 Two-Syllable Term Rejects Unaccented and Tone-Different Input

###### 3.1.3.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_009<br>
**Description:** GuardianEngine sends "mình chuyen khoan nhé"; the 2-syllable term "chuyển khoản" has no unaccented tier, so the matcher returns an empty list. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with the 2-syllable term "chuyển khoản" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 4 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented trie: "chuyen khoan" differs from "chuyển khoản" (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Skip the unaccented trie for this term: fewer than 3 syllables, so it was never indexed there (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_009

#### Sequence: LD_PhraseMatch_UC_001_SQ_009 — A two-syllable term rejects unaccented input   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_002)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with the 2-syllable term "chuyển khoản"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình chuyen khoan nhé" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 4 syllables; "chuyen" and "khoan" have no tone marks |
| 1.1.2 | Matcher | Matcher | walk the accented trie: "chuyen khoan" differs from "chuyển khoản" (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | skip the unaccented trie for this term: fewer than 3 syllables, so it was never indexed there (internal) | — | self |  | UNACCENTED_MIN_SYLLABLES = 3; Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

##### 3.1.3.3.3 Three-Syllable Fuzzy-Mode Term Rejects a Wrong Syllable

###### 3.1.3.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_010<br>
**Description:** GuardianEngine sends "mình dùng trị dứt điểu cho da"; the 3-syllable term has matchMode fuzzy but fewer than 4 syllables, so no fuzzy key exists and the list is empty. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready; term "trị dứt điểm" with matchMode fuzzy (3 syllables) | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 7 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the accented and unaccented tries: "trị dứt điểu" and "tri dut dieu" differ from the term (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Find no wildcard key for the term: matchMode fuzzy needs at least 4 syllables, it has 3 (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_010

#### Sequence: LD_PhraseMatch_UC_001_SQ_010 — A three-syllable fuzzy-mode term rejects a wrong syllable   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_003)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready, term "trị dứt điểm" with matchMode fuzzy (3 syllables); Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình dùng trị dứt điểu cho da" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 7 syllables; the 5th is "điểu" |
| 1.1.2 | Matcher | Matcher | walk the accented and unaccented tries: "trị dứt điểu" and "tri dut dieu" differ from the term (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | find no wildcard key for the term: matchMode fuzzy needs at least 4 syllables, it has 3 (internal) | — | self |  | FUZZY_MIN_SYLLABLES = 4; Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

##### 3.1.3.3.4 Not Match a Term That Would Cut a Number Apart

###### 3.1.3.3.4.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EDGE_004<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_012<br>
**Description:** With the terms "số 1" and "100 phần quà" indexed, the ASR partial "mã số 100 và mã số một trăm tặng một nghìn một trăm phần quà" gives no match because every candidate starts or ends inside a longer number. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with "số 1" and "100 phần quà" | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return the syllables and mark which ones continue into the next one as one number<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the tries; reject every candidate that starts or ends inside a number (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.3.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_012

#### Sequence: LD_PhraseMatch_UC_001_SQ_012 — Do not match a term that would cut a number apart   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_004)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with "số 1" and "100 phần quà"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mã số 100 và mã số một trăm tặng một nghìn một trăm phần quà" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | number words continuing each other are marked joinsNext (PROP-03 M1, A-F05-212) |
| 1.1.2 | Matcher | Matcher | walk the tries; reject every candidate that starts or ends inside a number (internal) | — | self |  | Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

##### 3.1.3.3.5 Require "phần trăm" and Never Relax a Number

###### 3.1.3.3.5.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EDGE_005<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_013<br>
**Description:** With the fuzzy term "cam kết 100%" indexed, the ASR partial "mình cam kết một trăm phần quà và cam kết hai trăm phần trăm" gives no match: the differing syllable is in "phần trăm" or in a number, where no wildcard key exists. Trigger: Voice

| Step | GuardianEngine | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; rule index Ready with the fuzzy term "cam kết 100%" (6 syllables) | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text<br>*Interface: Not needed* | — | — |
| 2. Normalize and search | Send the partial text and the session index<br>*Interface: Matcher.findForbidden* | Receive the text and the index<br>*Interface: Matcher.findForbidden* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return the syllables with numbers as words<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Walk the tries and the wildcard keys; no wildcard stands for a number or "phần trăm" (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive the empty list; raise no alert (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Empty list received; no alert | 0 matches | — |

###### 3.1.3.3.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_013

#### Sequence: LD_PhraseMatch_UC_001_SQ_013 — Require "phần trăm" and never relax a number   (Scenario: LD_PhraseMatch_UC_001_SC_EDGE_005)
Participants: P1=System · P2=GuardianEngine · P3=Matcher · P4=TextNormalizer
Input States: GuardianEngine = LIVE, rule index Ready with the fuzzy term "cam kết 100%"; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | ASR partial "mình cam kết một trăm phần quà và cam kết hai trăm phần trăm" received | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher; 300 ms budget starts |
| 1.1 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | "%" of the term is "phần trăm" (PROP-03 M2) |
| 1.1.2 | Matcher | Matcher | walk the tries and the wildcard keys; no wildcard stands for a number or "phần trăm" (internal) | — | self |  | A-F05-212; Output: Matcher = 0 matches |
| 1.2 | GuardianEngine | GuardianEngine | receive the empty list; raise no alert (internal) | — | self |  | Output: GuardianEngine = Empty list received; no alert |

#### 3.1.3.4 Exception Scenario

##### 3.1.3.4.1 Reject a Match Request While the Rule Index Is Not Ready

###### 3.1.3.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_PhraseMatch_UC_001_SQ_011<br>
**Description:** ScriptScanner asks to scan "mình dùng trị dứt điểm cho da" while the index is still Loading; it reads the status NOT_READY and reports "index not ready" (not checked); after Ready the same scan returns 1 match. F04 normally waits in `RuleIndexHolder.ensure` for at most 3 s, so this path is defensive. Trigger: System

| Step | ScriptScanner | Matcher |
| --- | --- | --- |
| Input State | PRECHECK; rule index Loading (the caller holds the NotReady placeholder) | No state kept between calls |
| 1. Check the index status | Receive the script text to scan<br>*Interface: Not needed* | — |
| ↳ | Ask whether the index it holds is ready<br>*Interface: Matcher.indexStatus* | Report NOT_READY for the placeholder index<br>*Interface: Matcher.indexStatus* |
| ↳ | Branch on the status returned by the matcher (internal)<br>*Interface: Not needed* | — |
| ↳ | Return the status "index not ready" with an empty hit list and mark the text not checked, never clean; do not call scanWritten (internal)<br>*Interface: Not needed* | — |
| ↳ | Send the script text and the Ready index<br>*Interface: Matcher.scanWritten* | Find the term "trị dứt điểm" and return 1 hit<br>*Interface: Matcher.scanWritten* |
| ↳ | Receive 1 hit and update the report with indexReady = true (internal)<br>*Interface: Not needed* | — |
| → Output State | Report with indexReady = false and 0 hits, meaning not checked, never clean; the scan is repeated when the index is Ready | Index status NOT_READY answered within 50 ms; after Ready 1 match |

###### 3.1.3.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_001_SQ_011

#### Sequence: LD_PhraseMatch_UC_001_SQ_011 — Report "index not ready" while the rule index is loading   (Scenario: LD_PhraseMatch_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=ScriptScanner · P3=Matcher
Input States: ScriptScanner = PRECHECK, rule index Loading (the caller holds the NotReady placeholder); Matcher = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script text "mình dùng trị dứt điểm cho da" while the index is Loading | — | async |  | Trigger: System; thread=AppDispatchers.default; defensive path: F04 normally waits in RuleIndexHolder.ensure for at most 3 s (A-SP-51) |
| 1.1 | ScriptScanner | Matcher | Matcher.indexStatus(index) | ForbiddenIndex → IndexStatus | sync |  | detection point; answered at once, no scan; within the 50 ms budget |
| 1.2 | ScriptScanner | ScriptScanner | branch on the status returned by the matcher (internal) | — | self | alt [NOT_READY] |  |
| 1.2.1 | ScriptScanner | ScriptScanner | return the status "index not ready" with an empty hit list and mark the text not checked, never clean; do not call scanWritten (internal) | — | self |  | handling point; the placeholder index stays Loading and the scan is not lost |
| 1.2.2 | — | — | — | — | — | else [READY] | after the builder finishes the same scan runs normally |
| 1.2.3 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | same text, now with the Ready index; Output: Matcher = Index status NOT_READY answered within 50 ms; after Ready 1 match |
| 1.2.4 | ScriptScanner | ScriptScanner | receive 1 hit and update the report with indexReady = true (internal) | — | self |  | Output: ScriptScanner = Report with indexReady = false and 0 hits, meaning not checked, never clean; the scan is repeated when the index is Ready |
| 1.2.5 | — | — | — | — | — | end |  |

---

### 3.1.4 PhraseMatch – Prepare Rule Index for a Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PhraseMatch_UC_002<br>
**Description:** The SW shall load the effective rules of a session into an in-memory rule index before the session enters LIVE, so that every later lookup needs no disk access and no network access.

#### 3.1.4.1 Main Scenario

##### 3.1.4.1.1 Load Effective Rules into the Rule Index

###### 3.1.4.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_PhraseMatch_UC_002_SQ_001<br>
**Description:** During the start of the session (phase still PRECHECK) LiveEngine calls `arm`; GuardianEngine waits for the start gate, reads the snapshot, the plan and the personal keywords, resolves 300 terms and 3 mandatory phrases and builds the index Ready before LIVE. Trigger: System

| Step | GuardianEngine | Matcher | EffectiveRulesResolver | PhraseIndexBuilder | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | PRECHECK; rule index Not ready (NotReady placeholder) | No state kept between calls | No state kept between calls | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot of the active dictionary version | Plan = PRO_MONTH | No personal keywords |
| 1. Arm the engine in PRECHECK | Receive `arm` from LiveEngine during the start (A-SP-54) and start preparing the rule index of the session<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| 2. Read the inputs of the rules | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the immutable dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — | Return the snapshot with 300 terms, their variants, allowlist contexts and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the effective rules | Send the rules query, the snapshot and the personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | Return the effective rules: 300 terms and 3 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — |
| 4. Build the rule index | Send the effective rules<br>*Interface: Matcher.buildIndex* | Receive the effective rules and ask the builder<br>*Interface: Matcher.buildIndex* | — | — | — | — | — | — | — |
| ↳ | — | Send the effective rules<br>*Interface: PhraseIndexBuilder.build* | — | Receive the rules and start the index<br>*Interface: PhraseIndexBuilder.build* | — | — | — | — | — |
| ↳ | — | — | — | For each of the 300 terms and each variant and allowlist context (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Request the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the phrase in spoken form<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | — | — | Insert into the accented trie; also into the unaccented trie from 3 syllables and the wildcard keys for fuzzy terms from 4 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | — | — | Freeze the tries into an immutable ForbiddenIndex.Ready with termCount = 300 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 5. Keep the index | Hold the index and return success of `arm` only now; LiveEngine starts ASR and makes the session LIVE after it (A-SP-54); every later lookup needs no disk and no network (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| → Output State | Rule index Ready (300 terms, 3 mandatory phrases) before LIVE | — | — | Index with 300 terms, variants and allowlist contexts in memory | — | — | — | — | — |

###### 3.1.4.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_002_SQ_001

#### Sequence: LD_PhraseMatch_UC_002_SQ_001 — Load the effective rules into the rule index   (Scenario: LD_PhraseMatch_UC_002_SC_MAIN_001)
Participants: P1=System · P2=GuardianEngine · P3=AppStartGate · P4=Matcher · P5=EffectiveRulesResolver · P6=PhraseIndexBuilder · P7=TextNormalizer · P8=DictionaryStore · P9=EntitlementRepository · P10=PersonalKeywordStore
Input States: GuardianEngine = PRECHECK, rule index Not ready (NotReady placeholder); Matcher = No state kept between calls; EffectiveRulesResolver = No state kept between calls; PhraseIndexBuilder = No state kept between calls; TextNormalizer = No state kept between calls; AppStartGate = Ready, or still loading after a cold start; DictionaryStore = Snapshot of the active dictionary version; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | LiveEngine calls arm during the start; the phase is still PRECHECK | — | async |  | Trigger: System; thread=AppDispatchers.matcher (arm of F08); a failed arm cancels the start (A-SP-54); the index must be Ready before LIVE |
| 1.1 | GuardianEngine | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe; no matcher call yet |
| 1.3 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan of the owner; a guest is FREE |
| 1.4 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | owner-scoped; local only |
| 1.5 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; see LD_EffectiveRules_UC_001_SQ_001; RulesQuery.plan = PRO_MONTH |
| 1.6 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  | thread=Dispatchers.Default; CPU-bound; budget 1 s for 300 terms (A-F05-120, not measured) |
| 1.6.1 | Matcher | PhraseIndexBuilder | PhraseIndexBuilder.build(rules) | EffectiveRules → ForbiddenIndex | sync |  |  |
| 1.6.1.1 | PhraseIndexBuilder | PhraseIndexBuilder | for each of the 300 terms and each variant and allowlist context (internal) | — | self | loop [300 terms] |  |
| 1.6.1.1.1 | PhraseIndexBuilder | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | spoken form; the accented trie takes every phrase and variant |
| 1.6.1.1.2 | — | — | — | — | — | end | one pass per term, variant and allowlist context |
| 1.6.1.2 | PhraseIndexBuilder | PhraseIndexBuilder | insert into the accented trie; also into the unaccented trie from 3 syllables and the wildcard keys for fuzzy terms from 4 (internal) | — | self |  | the index stays under 10 MB for 1500 rules (A-F05-120, not measured) |
| 1.6.1.3 | PhraseIndexBuilder | PhraseIndexBuilder | freeze the tries into an immutable ForbiddenIndex.Ready with termCount = 300 (internal) | — | self |  | Output: PhraseIndexBuilder = Index with 300 terms, variants and allowlist contexts in memory |
| 1.7 | GuardianEngine | GuardianEngine | hold the index and return success of arm; LiveEngine starts ASR and makes the session LIVE only after it (internal) | — | self |  | every later lookup needs no disk and no network; A-SP-54; Output: GuardianEngine = Rule index Ready (300 terms, 3 mandatory phrases) before LIVE |

#### 3.1.4.2 Alternate Scenario

*None defined.*

#### 3.1.4.3 Edge Scenario

##### 3.1.4.3.1 Load an Empty Effective Rule Set

###### 3.1.4.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_PhraseMatch_UC_002_SQ_002<br>
**Description:** In PRECHECK the effective rules hold 0 terms and 0 mandatory phrases; the index is still built Ready with 0 terms and a later lookup returns an empty list. Trigger: System

| Step | GuardianEngine | Matcher | EffectiveRulesResolver | PhraseIndexBuilder | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | PRECHECK; rule index Not ready | No state kept between calls | No state kept between calls | No state kept between calls | — | Ready, or still loading after a cold start | Snapshot with 0 terms and 0 mandatory phrases | Plan = PRO_MONTH | No personal keywords |
| 1. Arm and read the inputs | Receive `arm` from LiveEngine during the start (A-SP-54) and start preparing the rule index<br>*Interface: Not needed* | — | — | — | — | — | — | — | — |
| ↳ | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | — | — | Return a snapshot with no term and no mandatory phrase<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 2. Resolve and build | Send the rules query, the snapshot and the personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | — | Return effective rules with 0 terms and 0 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — | — |
| ↳ | Send the empty effective rules<br>*Interface: Matcher.buildIndex* | Receive the rules and ask the builder<br>*Interface: Matcher.buildIndex* | — | — | — | — | — | — | — |
| ↳ | — | Send the empty effective rules<br>*Interface: PhraseIndexBuilder.build* | — | Receive the rules; no phrase to normalize<br>*Interface: PhraseIndexBuilder.build* | — | — | — | — | — |
| ↳ | — | — | — | Create empty tries and an empty allowlist; freeze into ForbiddenIndex.Ready with termCount = 0, not NotReady (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 3. Look up with the empty index | Send a later ASR partial and the empty index<br>*Interface: Matcher.findForbidden* | Return an empty list<br>*Interface: Matcher.findForbidden* | — | — | — | — | — | — | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | — | — | Return 7 syllables with their character ranges<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | Walk the empty accented trie: no path; return an empty list (internal)<br>*Interface: Not needed* | — | — | — | — | — | — | — |
| → Output State | Rule index Ready with 0 terms | 0 matches for "mình dùng trị dứt điểm cho da" | — | — | — | — | — | — | — |

###### 3.1.4.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_002_SQ_002

#### Sequence: LD_PhraseMatch_UC_002_SQ_002 — Load an empty effective rule set   (Scenario: LD_PhraseMatch_UC_002_SC_EDGE_001)
Participants: P1=System · P2=GuardianEngine · P3=AppStartGate · P4=Matcher · P5=EffectiveRulesResolver · P6=PhraseIndexBuilder · P7=TextNormalizer · P8=DictionaryStore · P9=EntitlementRepository · P10=PersonalKeywordStore
Input States: GuardianEngine = PRECHECK, rule index Not ready; Matcher = No state kept between calls; EffectiveRulesResolver = No state kept between calls; PhraseIndexBuilder = No state kept between calls; AppStartGate = Ready, or still loading after a cold start; DictionaryStore = Snapshot with 0 terms and 0 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | GuardianEngine | LiveEngine calls arm during the start; the phase is still PRECHECK | — | async |  | Trigger: System; thread=AppDispatchers.matcher (arm of F08); a failed arm cancels the start (A-SP-54); the index must be Ready before LIVE |
| 1.1 | GuardianEngine | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | GuardianEngine | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | GuardianEngine | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | GuardianEngine | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | GuardianEngine | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.6 | GuardianEngine | Matcher | Matcher.buildIndex(rules) | EffectiveRules → ForbiddenIndex | sync |  | thread=Dispatchers.Default |
| 1.6.1 | Matcher | PhraseIndexBuilder | PhraseIndexBuilder.build(rules) | EffectiveRules → ForbiddenIndex | sync |  |  |
| 1.6.1.1 | PhraseIndexBuilder | PhraseIndexBuilder | create empty tries and an empty allowlist; freeze into ForbiddenIndex.Ready with termCount = 0, not NotReady (internal) | — | self |  | an empty set is a valid index |
| 1.7 | GuardianEngine | Matcher | Matcher.findForbidden(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | text "mình dùng trị dứt điểm cho da"; not main-safe; Output: GuardianEngine = Rule index Ready with 0 terms |
| 1.7.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 7 syllables |
| 1.7.2 | Matcher | Matcher | walk the empty accented trie: no path; return an empty list (internal) | — | self |  | Output: Matcher = 0 matches for "mình dùng trị dứt điểm cho da" |

#### 3.1.4.4 Exception Scenario

*None defined.*

---

### 3.1.5 PhraseMatch – Measure Mandatory Phrase Coverage

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_PhraseMatch_UC_003<br>
**Description:** The SW shall return, for an input text and a mandatory phrase of the effective rules, the number of syllables of the phrase found in order in the text, the length of the phrase and their ratio, so that the caller can apply the 80% syllable threshold of FR-LIVE-007.

#### 3.1.5.1 Main Scenario

##### 3.1.5.1.1 Report the Coverage Ratio of a Mandatory Phrase

###### 3.1.5.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_003_SC_MAIN_001<br>
**Sequence ID:** LD_PhraseMatch_UC_003_SQ_001<br>
**Description:** MandatoryPhraseTracker asks the coverage of the TPBVSK mandatory phrase (17 syllables) in an ASR partial; the matcher reports 15 of 17 syllables, ratio 88.2%, and leaves the 80% decision to the caller. Trigger: Voice

| Step | MandatoryPhraseTracker | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; TPBVSK mandatory phrase of 17 syllables | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text, passed on by GuardianEngine of F08<br>*Interface: Not needed* | — | — |
| 2. Measure the coverage | Send the partial text and the mandatory phrase<br>*Interface: Matcher.coverage* | Receive the text and the mandatory rule<br>*Interface: Matcher.coverage* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 15 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of the mandatory phrase<br>*Interface: TextNormalizer.normalize* | Return 17 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Find the phrase syllables in order inside a window of at most 34 syllables; each phrase syllable counts once; 15 are found (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build CoverageResult: matched 15, length 17, ratio 0.882, covered = false because not every syllable is found (internal)<br>*Interface: Not needed* | — |
| 3. Apply the threshold | RELATED: compare 88.2% with the 80% threshold of FR-LIVE-007 and mark the phrase as said (internal)<br>*Interface: Not needed* | — | — |
| → Output State | The caller applies the 80% threshold: 88.2% is at least 80% | Coverage result produced: 15 of 17 syllables, ratio 0.882, covered = false | — |

###### 3.1.5.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_003_SQ_001

#### Sequence: LD_PhraseMatch_UC_003_SQ_001 — Report the coverage ratio of a mandatory phrase   (Scenario: LD_PhraseMatch_UC_003_SC_MAIN_001)
Participants: P1=System · P2=MandatoryPhraseTracker · P3=Matcher · P4=TextNormalizer
Input States: MandatoryPhraseTracker = LIVE, TPBVSK mandatory phrase of 17 syllables; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR partial "thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc" received from GuardianEngine of F08 | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher |
| 1.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the ASR text has 15 syllables |
| 1.1.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the phrase has 17 syllables |
| 1.1.3 | Matcher | Matcher | find the phrase syllables in order inside a window of at most 34 syllables; each phrase syllable counts once; 15 are found (internal) | — | self |  | COVERAGE_SPAN_FACTOR = 2 (A-F05-114) |
| 1.1.4 | Matcher | Matcher | build CoverageResult: matched 15, length 17, ratio 0.882, covered = false because not every syllable is found (internal) | — | self |  | A-F05-105; Output: Matcher = Coverage result produced: 15 of 17 syllables, ratio 0.882, covered = false |
| 1.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | RELATED: compare 88.2% with the 80% threshold of FR-LIVE-007 and mark the phrase as said (internal) | — | self |  | the decision belongs to the caller, not to the matcher; Output: MandatoryPhraseTracker = The caller applies the 80% threshold: 88.2% is at least 80% |

#### 3.1.5.2 Alternate Scenario

##### 3.1.5.2.1 Report Full Coverage for an Unaccented Phrase

###### 3.1.5.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_003_SC_ALTERNATE_001<br>
**Sequence ID:** LD_PhraseMatch_UC_003_SQ_002<br>
**Description:** MandatoryPhraseTracker asks the coverage in an unaccented ASR final result; each syllable is counted through its unaccented form and the ratio is 100%. Trigger: Voice

| Step | MandatoryPhraseTracker | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; TPBVSK mandatory phrase of 17 syllables | No state kept between calls | No state kept between calls |
| 1. Receive the ASR final result | Receive the final text without diacritics, passed on by GuardianEngine of F08<br>*Interface: Not needed* | — | — |
| 2. Measure the coverage | Send the final text and the mandatory phrase<br>*Interface: Matcher.coverage* | Receive the text and the mandatory rule<br>*Interface: Matcher.coverage* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 17 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of the mandatory phrase<br>*Interface: TextNormalizer.normalize* | Return 17 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Compare each phrase syllable with the ASR syllable through the unaccented form; all 17 are found in order (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build CoverageResult: matched 17, length 17, ratio 1.0, covered = true (internal)<br>*Interface: Not needed* | — |
| 3. Apply the threshold | RELATED: compare 100% with the 80% threshold and mark the phrase as said (internal)<br>*Interface: Not needed* | — | — |
| → Output State | The caller applies the 80% threshold: 100% is at least 80% | Coverage result produced: 17 of 17 syllables, ratio 1.0, covered = true | — |

###### 3.1.5.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_003_SQ_002

#### Sequence: LD_PhraseMatch_UC_003_SQ_002 — Report full coverage for an unaccented phrase   (Scenario: LD_PhraseMatch_UC_003_SC_ALTERNATE_001)
Participants: P1=System · P2=MandatoryPhraseTracker · P3=Matcher · P4=TextNormalizer
Input States: MandatoryPhraseTracker = LIVE, TPBVSK mandatory phrase of 17 syllables; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR final "thuc pham nay khong phai la thuoc va khong co tac dung thay the thuoc chua benh" received from GuardianEngine of F08 | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher |
| 1.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 17 syllables; accented form equals unaccented form |
| 1.1.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the phrase has 17 syllables |
| 1.1.3 | Matcher | Matcher | compare each phrase syllable with the ASR syllable through the unaccented form; all 17 are found in order (internal) | — | self |  | the phrase has at least 3 syllables, so the unaccented compare is allowed |
| 1.1.4 | Matcher | Matcher | build CoverageResult: matched 17, length 17, ratio 1.0, covered = true (internal) | — | self |  | Output: Matcher = Coverage result produced: 17 of 17 syllables, ratio 1.0, covered = true |
| 1.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | RELATED: compare 100% with the 80% threshold and mark the phrase as said (internal) | — | self |  | Output: MandatoryPhraseTracker = The caller applies the 80% threshold: 100% is at least 80% |

#### 3.1.5.3 Edge Scenario

##### 3.1.5.3.1 Report a Ratio Just Below 80 Percent

###### 3.1.5.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_PhraseMatch_UC_003_SC_EDGE_001<br>
**Sequence ID:** LD_PhraseMatch_UC_003_SQ_003<br>
**Description:** MandatoryPhraseTracker asks the coverage in an ASR partial that stops after 13 syllables; the matcher reports 13 of 17, ratio 76.5%, and the caller finds it below 80%. Trigger: Voice

| Step | MandatoryPhraseTracker | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; TPBVSK mandatory phrase of 17 syllables | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the partial text, passed on by GuardianEngine of F08<br>*Interface: Not needed* | — | — |
| 2. Measure the coverage | Send the partial text and the mandatory phrase<br>*Interface: Matcher.coverage* | Receive the text and the mandatory rule<br>*Interface: Matcher.coverage* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 13 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of the mandatory phrase<br>*Interface: TextNormalizer.normalize* | Return 17 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Find the phrase syllables in order; 13 are found, the last 4 are not spoken yet (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Build CoverageResult: matched 13, length 17, ratio 0.765 (rounded to 0.001), covered = false (internal)<br>*Interface: Not needed* | — |
| 3. Apply the threshold | RELATED: compare 76.5% with the 80% threshold; 14 syllables are needed, so the phrase is not marked as said yet (internal)<br>*Interface: Not needed* | — | — |
| → Output State | The caller applies the 80% threshold: 76.5% is below 80% (14 of 17 syllables are needed) | Coverage result produced: 13 of 17 syllables, ratio 0.765, covered = false | — |

###### 3.1.5.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_PhraseMatch_UC_003_SQ_003

#### Sequence: LD_PhraseMatch_UC_003_SQ_003 — Report a ratio just below 80 percent   (Scenario: LD_PhraseMatch_UC_003_SC_EDGE_001)
Participants: P1=System · P2=MandatoryPhraseTracker · P3=Matcher · P4=TextNormalizer
Input States: MandatoryPhraseTracker = LIVE, TPBVSK mandatory phrase of 17 syllables; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | MandatoryPhraseTracker | ASR partial "thực phẩm này không phải là thuốc và không có tác dụng thay" received from GuardianEngine of F08 | — | async |  | Trigger: Voice; thread=AppDispatchers.matcher |
| 1.1 | MandatoryPhraseTracker | Matcher | Matcher.coverage(text, phrase) | String, MandatoryRule → CoverageResult | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the ASR text has 13 syllables |
| 1.1.2 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the phrase has 17 syllables |
| 1.1.3 | Matcher | Matcher | find the phrase syllables in order; 13 are found, the last 4 are not spoken yet (internal) | — | self |  |  |
| 1.1.4 | Matcher | Matcher | build CoverageResult: matched 13, length 17, ratio 0.765 (rounded to 0.001), covered = false (internal) | — | self |  | Output: Matcher = Coverage result produced: 13 of 17 syllables, ratio 0.765, covered = false |
| 1.2 | MandatoryPhraseTracker | MandatoryPhraseTracker | RELATED: compare 76.5% with the 80% threshold; 14 syllables are needed, so the phrase is not marked as said yet (internal) | — | self |  | the caller keeps listening for the next partial; Output: MandatoryPhraseTracker = The caller applies the 80% threshold: 76.5% is below 80% (14 of 17 syllables are needed) |

#### 3.1.5.4 Exception Scenario

*None defined.*

---

### 3.1.6 ScriptAlign – Track Reading Position from Speech

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptAlign_UC_001<br>
**Description:** The SW shall align the 12 most recent ASR syllables with a window of 2 script sentences, shall move the reading pointer forward to the position the speaker has reached, and shall report the pointer, the alignment score, the longest run of consecutive matched syllables and the sentence that has been completed.

#### 3.1.6.1 Main Scenario

##### 3.1.6.1.1 Advance the Pointer on an Accented Match

###### 3.1.6.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_001<br>
**Description:** TeleprompterEngine sends the ASR partial "chào mọi người đã vào" with the pointer at the start of the script; the aligner moves it to sentence 1 after 5 syllables, score 5.0. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; script of 3 sentences (9, 8 and 8 syllables); pointer sentence 1, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the 3 sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request with the window of sentences 1 and 2<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 5 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | Score the alignment: 5 consecutive accented matches at 1.0 each give 5.0 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept: the run of 5 is at least 3; move the pointer to sentence 1 after 5 syllables; no sentence completed (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the returned pointer for the next call; scrolling and Smart Pause are decided by F07 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 1, 5 syllables read | ALIGNED; score 5.0; run 5; no completed sentence | — |

###### 3.1.6.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_001

#### Sequence: LD_ScriptAlign_UC_001_SQ_001 — Advance the pointer on an accented match   (Scenario: LD_ScriptAlign_UC_001_SC_MAIN_001)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, script of 3 sentences (9, 8 and 8 syllables), pointer sentence 1, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi người đã vào" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | AlignRequest(recentText, sentences, cursor); not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | recent text: 5 syllables, fewer than the 12 kept |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1: 9 syllables |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2: 8 syllables |
| 1.1.4 | ScriptAligner | ScriptAligner | score the alignment: 5 consecutive accented matches at 1.0 each give 5.0 (internal) | — | self |  | scores 1 accented, 0.7 unaccented, -0.5 wrong (A-F05-121) |
| 1.1.5 | ScriptAligner | ScriptAligner | accept: the run of 5 is at least 3; move the pointer to sentence 1 after 5 syllables; no sentence completed (internal) | — | self |  | Output: ScriptAligner = ALIGNED; score 5.0; run 5; no completed sentence |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the returned pointer for the next call; scrolling and Smart Pause are decided by F07 (internal) | — | self |  | the caller holds the cursor (A-SP-05); Output: TeleprompterEngine = Pointer sentence 1, 5 syllables read |

#### 3.1.6.2 Alternate Scenario

##### 3.1.6.2.1 Advance the Pointer on an Unaccented Match

###### 3.1.6.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_002<br>
**Description:** TeleprompterEngine sends "chao moi nguoi da vao" without diacritics; each syllable matches through its unaccented form, so the pointer moves to 5 syllables read with score 3.5. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; script of 3 sentences; pointer sentence 1, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the 3 sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request with the window of sentences 1 and 2<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 5 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | Score the alignment: each of 5 syllables matches only through the unaccented form, 5 times 0.7 gives 3.5 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept: the run of 5 is at least 3; pointer to sentence 1 after 5 syllables (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the returned pointer (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 1, 5 syllables read | ALIGNED; score 3.5; run 5 | — |

###### 3.1.6.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_002

#### Sequence: LD_ScriptAlign_UC_001_SQ_002 — Advance the pointer on an unaccented match   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, script of 3 sentences, pointer sentence 1, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chao moi nguoi da vao" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | accented form equals unaccented form |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.4 | ScriptAligner | ScriptAligner | score the alignment: each of 5 syllables matches only through the unaccented form, 5 times 0.7 gives 3.5 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | accept: the run of 5 is at least 3; pointer to sentence 1 after 5 syllables (internal) | — | self |  | Output: ScriptAligner = ALIGNED; score 3.5; run 5 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the returned pointer (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 1, 5 syllables read |

##### 3.1.6.2.2 Move the Pointer Into the Next Sentence When the Speaker Skips Ahead

###### 3.1.6.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_003<br>
**Description:** With the pointer in sentence 1 after 5 syllables, the ASR partial "hôm nay mình giới thiệu" matches the start of sentence 2; the pointer moves there and sentence 1 is completed. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 5 syllables read (4 syllables unread) | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 5 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | The best alignment is the first 5 syllables of sentence 2: score 5.0, run 5 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept; the pointer leaves sentence 1, so report sentence 1 as completed; pointer to sentence 2 after 5 syllables (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the pointer and the completed sentence 1 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 2, 5 syllables read | ALIGNED; score 5.0; run 5; completed sentence 1 | — |

###### 3.1.6.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_003

#### Sequence: LD_ScriptAlign_UC_001_SQ_003 — Move into the next sentence when the speaker skips ahead   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 5 syllables read (4 syllables unread); ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay mình giới thiệu" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | window = unread part of sentence 1 and sentence 2 |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 5 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 (only the 4 unread syllables count) |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.4 | ScriptAligner | ScriptAligner | the best alignment is the first 5 syllables of sentence 2: score 5.0, run 5 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | accept; the pointer leaves sentence 1, so report sentence 1 as completed; pointer to sentence 2 after 5 syllables (internal) | — | self |  | A-F05-122; Output: ScriptAligner = ALIGNED; score 5.0; run 5; completed sentence 1 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer and the completed sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 2, 5 syllables read |

##### 3.1.6.2.3 Keep the Pointer When the Speech Is Off-Script

###### 3.1.6.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_004<br>
**Description:** The ASR partial "dạ bạn ơi mình xin trả lời" has only 1 matched syllable against the window; the aligner reports not aligned with best score 1.0 and keeps the pointer. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 5 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 7 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and reject | — | The best alignment matches only "mình": score 1.0, run 1 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Reject: the run 1 is below the minimum of 3; keep the pointer; report NOT_ALIGNED with the best score (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Keep the pointer; F07 applies the Smart Pause timer, not the aligner (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer unchanged: sentence 1, 5 syllables read | NOT_ALIGNED; best score 1.0; run 1; minimum run 3 | — |

###### 3.1.6.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_004

#### Sequence: LD_ScriptAlign_UC_001_SQ_004 — Keep the pointer when the speech is off-script   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 5 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "dạ bạn ơi mình xin trả lời" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 7 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.4 | ScriptAligner | ScriptAligner | the best alignment matches only "mình": score 1.0, run 1 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | reject: the run 1 is below the minimum of 3; keep the pointer; report NOT_ALIGNED with the best score (internal) | — | self |  | MIN_RUN = 3; Output: ScriptAligner = NOT_ALIGNED; best score 1.0; run 1; minimum run 3 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | keep the pointer; F07 applies the Smart Pause timer, not the aligner (internal) | — | self |  | Output: TeleprompterEngine = Pointer unchanged: sentence 1, 5 syllables read |

##### 3.1.6.2.4 Match a Script Number Spoken as a Word

###### 3.1.6.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_005<br>
**Description:** At the start of the last sentence, "Sản phẩm này có 3 điểm nổi bật", the ASR partial "sản phẩm này có ba điểm" matches the digit "3" as the word "ba"; the pointer moves to 6 syllables. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 3 (last), 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request with a window of 1 sentence<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 6 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 3<br>*Interface: TextNormalizer.normalize* | Return 8 syllables; token "3" carries the word form "ba"<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | The spoken word "ba" and the script token "3" are the same syllable; 6 matches give score 6.0 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept: run 6; pointer to sentence 3 after 6 syllables; no completed sentence (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the returned pointer (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 3, 6 syllables read | ALIGNED; score 6.0; run 6 | — |

###### 3.1.6.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_005

#### Sequence: LD_ScriptAlign_UC_001_SQ_005 — Match a script number spoken as a word   (Scenario: LD_ScriptAlign_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 3 (last), 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "sản phẩm này có ba điểm" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | the window holds only sentence 3, the last one |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 6 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 3: the digit "3" is read as the word "ba"; 8 spoken syllables |
| 1.1.3 | ScriptAligner | ScriptAligner | the spoken word "ba" and the script token "3" are the same syllable; 6 matches give score 6.0 (internal) | — | self |  |  |
| 1.1.4 | ScriptAligner | ScriptAligner | accept: run 6; pointer to sentence 3 after 6 syllables; no completed sentence (internal) | — | self |  | Output: ScriptAligner = ALIGNED; score 6.0; run 6 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the returned pointer (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 3, 6 syllables read |

#### 3.1.6.3 Edge Scenario

##### 3.1.6.3.1 Complete a Sentence and Start the Next One

###### 3.1.6.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_006<br>
**Description:** With 4 syllables of sentence 1 unread, the ASR partial "phòng live của mình" matches them all; the pointer moves to the start of sentence 2 and sentence 1 is completed. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 5 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 4 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | The 4 syllables equal the 4 unread syllables of sentence 1: score 4.0, run 4 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept; the pointer passes the last syllable of sentence 1, so it moves to the start of sentence 2 and sentence 1 is completed (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the pointer at sentence 2, 0 syllables read, and the completed sentence 1 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 2, 0 syllables read | ALIGNED; score 4.0; run 4; completed sentence 1 | — |

###### 3.1.6.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_006

#### Sequence: LD_ScriptAlign_UC_001_SQ_006 — Complete a sentence and start the next one   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_001)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 5 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "phòng live của mình" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | window = unread part of sentence 1 and sentence 2 |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 4 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.4 | ScriptAligner | ScriptAligner | the 4 syllables equal the 4 unread syllables of sentence 1: score 4.0, run 4 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | accept; the pointer passes the last syllable of sentence 1, so it moves to the start of sentence 2 and sentence 1 is completed (internal) | — | self |  | A-F05-122; Output: ScriptAligner = ALIGNED; score 4.0; run 4; completed sentence 1 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer at sentence 2, 0 syllables read, and the completed sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 2, 0 syllables read |

##### 3.1.6.3.2 Use Only the 12 Most Recent ASR Syllables

###### 3.1.6.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_007<br>
**Description:** The ASR partial has 15 syllables, so the aligner keeps the 12 most recent; the matching start "chào mọi người" is cut off and the result is not aligned with score 0.7 (only "dạ" equals "đã" without its tone mark). Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the long ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 15 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Keep the 12 most recent ASR syllables; the 3 oldest are dropped (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and reject | — | Only "dạ" matches "đã" in the unaccented form: best score 0.7, run 1; report NOT_ALIGNED with usedAsrSyllables = 12 (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Keep the pointer at the start of sentence 1 (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer unchanged: sentence 1, 0 syllables read | NOT_ALIGNED; score 0.7; run 1; 12 ASR syllables used | — |

###### 3.1.6.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_007

#### Sequence: LD_ScriptAlign_UC_001_SQ_007 — Use only the 12 most recent ASR syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_002)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial of 15 syllables "chào mọi người dạ bạn ơi cảm ơn bạn hỏi xin trả lời nhé nha" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 15 syllables returned |
| 1.1.2 | ScriptAligner | ScriptAligner | keep the 12 most recent ASR syllables; the 3 oldest are dropped (internal) | — | self |  | ASR_WINDOW_SYLLABLES = 12 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 |
| 1.1.4 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.5 | ScriptAligner | ScriptAligner | only "dạ" matches "đã" in the unaccented form: best score 0.7, run 1; report NOT_ALIGNED with usedAsrSyllables = 12 (internal) | — | self |  | PROP-03 M6, BR-006; Output: ScriptAligner = NOT_ALIGNED; score 0.7; run 1; 12 ASR syllables used |
| 1.2 | TeleprompterEngine | TeleprompterEngine | keep the pointer at the start of sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer unchanged: sentence 1, 0 syllables read |

##### 3.1.6.3.3 Reject an Alignment With Only 2 Consecutive Matched Syllables

###### 3.1.6.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_008<br>
**Description:** The ASR partial "chào mọi" matches 2 consecutive syllables, below the minimum of 3; the aligner reports not aligned with best score 2.0 and keeps the pointer. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 2 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 1<br>*Interface: TextNormalizer.normalize* | Return 9 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and reject | — | The best alignment is the start of sentence 1: score 2.0, run 2 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Reject: the run 2 is below the minimum of 3; keep the pointer (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Keep the pointer; the caller may start its Smart Pause timer (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer unchanged: sentence 1, 0 syllables read | NOT_ALIGNED; best score 2.0; run 2; minimum run 3 | — |

###### 3.1.6.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_008

#### Sequence: LD_ScriptAlign_UC_001_SQ_008 — Reject an alignment with only 2 consecutive matched syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_003)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | not main-safe; pure |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 2 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 1 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.4 | ScriptAligner | ScriptAligner | the best alignment is the start of sentence 1: score 2.0, run 2 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | reject: the run 2 is below the minimum of 3; keep the pointer (internal) | — | self |  | MIN_RUN = 3; Output: ScriptAligner = NOT_ALIGNED; best score 2.0; run 2; minimum run 3 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | keep the pointer; the caller may start its Smart Pause timer (internal) | — | self |  | Output: TeleprompterEngine = Pointer unchanged: sentence 1, 0 syllables read |

##### 3.1.6.3.4 Not Move the Pointer Back When the Speaker Repeats Text Already Read

###### 3.1.6.3.4.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_004<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_009<br>
**Description:** With sentence 2 read up to "giới thiệu", the ASR partial "hôm nay mình" repeats text already read; the window starts at the pointer, so only "nay" equals "này" without its tone mark (score 0.7, run 1) and the pointer stays. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 2, 5 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 3 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 3<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and reject | — | The read part of sentence 2 is outside the window; only "nay" matches "này" of sentence 3 in the unaccented form: score 0.7, run 1 (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Keep the pointer; a move back needs an explicit user request (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer unchanged: sentence 2, 5 syllables read | NOT_ALIGNED; best score 0.7; run 1 | — |

###### 3.1.6.3.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_009

#### Sequence: LD_ScriptAlign_UC_001_SQ_009 — Do not move the pointer back when the speaker repeats text already read   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_004)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 2, 5 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "hôm nay mình" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | window = unread part of sentence 2 and sentence 3 |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 3 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 (only "sản phẩm mới" is unread) |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 3 |
| 1.1.4 | ScriptAligner | ScriptAligner | the read part of sentence 2 is outside the window; only "nay" matches "này" of sentence 3 in the unaccented form: score 0.7, run 1 (internal) | — | self |  | PROP-03 M6; the pointer never moves back on its own; Output: ScriptAligner = NOT_ALIGNED; best score 0.7; run 1 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | keep the pointer; a move back needs an explicit user request (internal) | — | self |  | see LD_ScriptAlign_UC_002; Output: TeleprompterEngine = Pointer unchanged: sentence 2, 5 syllables read |

##### 3.1.6.3.5 Accept an Alignment With Exactly 3 Consecutive Matched Syllables

###### 3.1.6.3.5.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_005<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_010<br>
**Description:** At the start of sentence 2, the ASR partial "mình giới thiệu" matches 3 consecutive syllables, exactly the minimum; the pointer moves to 5 syllables read with score 3.0. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 2, 0 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* | — |
| ↳ | — | Request the syllables of the ASR text<br>*Interface: TextNormalizer.normalize* | Return 3 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 2<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | Request the syllables of sentence 3<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| 3. Score and accept | — | "mình giới thiệu" equals syllables 3 to 5 of sentence 2: score 3.0, run 3 (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Accept: the run 3 equals the minimum; pointer to sentence 2 after 5 syllables (internal)<br>*Interface: Not needed* | — |
| 4. Keep the pointer | Store the returned pointer (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 2, 5 syllables read | ALIGNED; score 3.0; run 3 | — |

###### 3.1.6.3.5.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_010

#### Sequence: LD_ScriptAlign_UC_001_SQ_010 — Accept an alignment with exactly 3 consecutive matched syllables   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_005)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 2, 0 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "mình giới thiệu" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | window = sentence 2 and sentence 3 |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 3 syllables |
| 1.1.2 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 2 |
| 1.1.3 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | sentence 3 |
| 1.1.4 | ScriptAligner | ScriptAligner | "mình giới thiệu" equals syllables 3 to 5 of sentence 2: score 3.0, run 3 (internal) | — | self |  |  |
| 1.1.5 | ScriptAligner | ScriptAligner | accept: the run 3 equals the minimum; pointer to sentence 2 after 5 syllables (internal) | — | self |  | MIN_RUN = 3; Output: ScriptAligner = ALIGNED; score 3.0; run 3 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the returned pointer (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 2, 5 syllables read |

##### 3.1.6.3.6 Report That the Script Is Finished

###### 3.1.6.3.6.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EDGE_006<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_011<br>
**Description:** With the pointer at the end of the last sentence there is no unread syllable; for the ASR partial "sản phẩm này có" the aligner reports script finished and does not move the pointer. Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner |
| --- | --- | --- |
| Input State | LIVE; pointer sentence 3, 8 syllables read (end of the script) | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — |
| 2. Align the text with the window | Send the ASR text, the sentences and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* |
| ↳ | — | Build the window: no unread syllable remains after the end of sentence 3, so the window is empty and no normalization is needed (internal)<br>*Interface: Not needed* |
| ↳ | — | Return status SCRIPT_FINISHED with scriptFinished = true and the pointer unchanged (internal)<br>*Interface: Not needed* |
| 3. Keep the pointer | Keep the pointer; the end-of-script handling belongs to F07 (internal)<br>*Interface: Not needed* | — |
| → Output State | Pointer unchanged at the end of sentence 3 | SCRIPT_FINISHED; run 0; no completed sentence |

###### 3.1.6.3.6.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_011

#### Sequence: LD_ScriptAlign_UC_001_SQ_011 — Report that the script is finished   (Scenario: LD_ScriptAlign_UC_001_SC_EDGE_006)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner
Input States: TeleprompterEngine = LIVE, pointer sentence 3, 8 syllables read (end of the script); ScriptAligner = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "sản phẩm này có" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | not main-safe; pure |
| 1.1.1 | ScriptAligner | ScriptAligner | build the window: no unread syllable remains after the end of sentence 3, so the window is empty and no normalization is needed (internal) | — | self |  |  |
| 1.1.2 | ScriptAligner | ScriptAligner | return status SCRIPT_FINISHED with scriptFinished = true and the pointer unchanged (internal) | — | self |  | Output: ScriptAligner = SCRIPT_FINISHED; run 0; no completed sentence |
| 1.2 | TeleprompterEngine | TeleprompterEngine | keep the pointer; the end-of-script handling belongs to F07 (internal) | — | self |  | Output: TeleprompterEngine = Pointer unchanged at the end of sentence 3 |

#### 3.1.6.4 Exception Scenario

##### 3.1.6.4.1 Reject an Alignment Request When the Session Has No Script

###### 3.1.6.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptAlign_UC_001_SQ_012<br>
**Description:** The session has 0 script sentences and the ASR partial "chào mọi người đã vào" arrives; the aligner returns status no script, no pointer and score 0.0, and LIVE continues. Defensive contract: in LIVE, `TeleprompterEngine.start` of F07 already fails for an empty script (A-F05-206). Trigger: Voice

| Step | TeleprompterEngine | ScriptAligner |
| --- | --- | --- |
| Input State | LIVE; script of 0 sentences | No state kept between calls |
| 1. Receive the ASR partial | Receive the ASR partial text<br>*Interface: Not needed* | — |
| 2. Align the text with the window | Send the ASR text, an empty sentence list and the pointer<br>*Interface: ScriptAligner.align* | Receive the request<br>*Interface: ScriptAligner.align* |
| ↳ | — | Detect 0 sentences at the entry; skip the normalization (internal)<br>*Interface: Not needed* |
| ↳ | — | Return status NO_SCRIPT with cursor NONE and score 0.0; no exception is thrown (internal)<br>*Interface: Not needed* |
| 3. Handle the status | Receive the cursor NONE (status NO_SCRIPT): hold no pointer and show no reading position; the session stays LIVE (internal)<br>*Interface: Not needed* | — |
| → Output State | Session stays LIVE; no pointer; the forbidden-phrase check on the same text is independent | NO_SCRIPT; cursor NONE; score 0.0 |

###### 3.1.6.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_001_SQ_012

#### Sequence: LD_ScriptAlign_UC_001_SQ_012 — Reject an alignment request when the session has no script   (Scenario: LD_ScriptAlign_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=TeleprompterEngine · P3=ScriptAligner
Input States: TeleprompterEngine = LIVE, script of 0 sentences; ScriptAligner = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | TeleprompterEngine | ASR partial "chào mọi người đã vào" received | — | async |  | Trigger: Voice; thread=Dispatchers.Default |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.align(request) | AlignRequest → AlignResult | sync |  | AlignRequest with an empty sentence list (defensive; F07 does not reach this in LIVE, A-F05-206) |
| 1.1.1 | ScriptAligner | ScriptAligner | detect 0 sentences at the entry; skip the normalization (internal) | — | self |  | detection point |
| 1.1.2 | ScriptAligner | ScriptAligner | return status NO_SCRIPT with cursor NONE and score 0.0; no exception is thrown (internal) | — | self |  | A-F05-109; Output: ScriptAligner = NO_SCRIPT; cursor NONE; score 0.0 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | receive the cursor NONE (status NO_SCRIPT): hold no pointer and show no reading position; the session stays LIVE (internal) | — | self |  | handling point; GuardianEngine still checks the same ASR text; Output: TeleprompterEngine = Session stays LIVE; no pointer; the forbidden-phrase check on the same text is independent |

---

### 3.1.7 ScriptAlign – Reposition Reading Pointer on User Request

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_ScriptAlign_UC_002<br>
**Description:** The SW shall move the reading pointer one sentence backward or forward when the live-engine forwards a user request, and shall keep the pointer within the first and the last sentence of the script.

#### 3.1.7.1 Main Scenario

##### 3.1.7.1.1 Move the Pointer Back One Sentence

###### 3.1.7.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_ScriptAlign_UC_002_SQ_001<br>
**Description:** The user taps the upper half of the teleprompter pane; TeleprompterEngine asks the aligner to step back, and the pointer moves from sentence 2 to the start of sentence 1. Trigger: Touch

| Step | TeleprompterEngine | ScriptAligner |
| --- | --- | --- |
| Input State | LIVE; script of 3 sentences; pointer sentence 2, 5 syllables read | No state kept between calls |
| 1. Receive the request of the user | Receive the gesture and translate it into a step request BACK<br>*Interface: Not needed* | — |
| 2. Step the pointer | Send the pointer, the direction BACK and the sentences<br>*Interface: ScriptAligner.step* | Receive the step request<br>*Interface: ScriptAligner.step* |
| ↳ | — | Compute the target: the start of the sentence before the pointer, sentence 1 at 0 syllables (internal)<br>*Interface: Not needed* |
| ↳ | — | Build AlignResult with movedBy USER_BACK and no completed sentence (internal)<br>*Interface: Not needed* |
| 3. Keep the pointer | Store the pointer and show sentence 1 (internal)<br>*Interface: Not needed* | — |
| → Output State | Pointer sentence 1, 0 syllables read | ALIGNED; movedBy USER_BACK; no completed sentence |

###### 3.1.7.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_002_SQ_001

#### Sequence: LD_ScriptAlign_UC_002_SQ_001 — Move the pointer back one sentence   (Scenario: LD_ScriptAlign_UC_002_SC_MAIN_001)
Participants: P1=User · P2=TeleprompterEngine · P3=ScriptAligner
Input States: TeleprompterEngine = LIVE, script of 3 sentences, pointer sentence 2, 5 syllables read; ScriptAligner = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the upper half of the teleprompter pane (back one sentence) | — | async |  | Trigger: Touch; thread=Main; the gesture is translated by F07 |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | direction BACK; not main-safe; queued from Main with trySend, step runs on Dispatchers.Default (A-F05-208) |
| 1.1.1 | ScriptAligner | ScriptAligner | compute the target: the start of the sentence before the pointer, sentence 1 at 0 syllables (internal) | — | self |  | A-F05-122 |
| 1.1.2 | ScriptAligner | ScriptAligner | build AlignResult with movedBy USER_BACK and no completed sentence (internal) | — | self |  | Output: ScriptAligner = ALIGNED; movedBy USER_BACK; no completed sentence |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer and show sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 1, 0 syllables read |

#### 3.1.7.2 Alternate Scenario

##### 3.1.7.2.1 Move the Pointer Forward One Sentence

###### 3.1.7.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_ScriptAlign_UC_002_SQ_002<br>
**Description:** The user presses the next media key; the aligner moves the pointer from sentence 1 after 5 syllables to the start of sentence 2 and reports sentence 1 as completed. Trigger: MediaKey

| Step | TeleprompterEngine | ScriptAligner |
| --- | --- | --- |
| Input State | LIVE; script of 3 sentences; pointer sentence 1, 5 syllables read | No state kept between calls |
| 1. Receive the request of the user | Receive the key and translate it into a step request FORWARD<br>*Interface: Not needed* | — |
| 2. Step the pointer | Send the pointer, the direction FORWARD and the sentences<br>*Interface: ScriptAligner.step* | Receive the step request<br>*Interface: ScriptAligner.step* |
| ↳ | — | Compute the target: the start of the sentence after the pointer, sentence 2 at 0 syllables (internal)<br>*Interface: Not needed* |
| ↳ | — | Build AlignResult with movedBy USER_FORWARD and completed sentence 1 (internal)<br>*Interface: Not needed* |
| 3. Keep the pointer | Store the pointer and the completed sentence 1 (internal)<br>*Interface: Not needed* | — |
| → Output State | Pointer sentence 2, 0 syllables read | ALIGNED; movedBy USER_FORWARD; completed sentence 1 |

###### 3.1.7.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_002_SQ_002

#### Sequence: LD_ScriptAlign_UC_002_SQ_002 — Move the pointer forward one sentence   (Scenario: LD_ScriptAlign_UC_002_SC_ALTERNATE_001)
Participants: P1=User · P2=TeleprompterEngine · P3=ScriptAligner
Input States: TeleprompterEngine = LIVE, script of 3 sentences, pointer sentence 1, 5 syllables read; ScriptAligner = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | press the next media key (forward one sentence) | — | async |  | Trigger: MediaKey; thread=Main; the key is translated by F07 |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | direction FORWARD; not main-safe; queued from Main with trySend, step runs on Dispatchers.Default (A-F05-208) |
| 1.1.1 | ScriptAligner | ScriptAligner | compute the target: the start of the sentence after the pointer, sentence 2 at 0 syllables (internal) | — | self |  |  |
| 1.1.2 | ScriptAligner | ScriptAligner | build AlignResult with movedBy USER_FORWARD and completed sentence 1 (internal) | — | self |  | Output: ScriptAligner = ALIGNED; movedBy USER_FORWARD; completed sentence 1 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer and the completed sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 2, 0 syllables read |

#### 3.1.7.3 Edge Scenario

##### 3.1.7.3.1 Stay at the Start of the Script When Moving Back From the First Sentence

###### 3.1.7.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_ScriptAlign_UC_002_SQ_003<br>
**Description:** With the pointer in sentence 1 after 3 syllables, a step back finds no earlier sentence; the pointer goes to the start of sentence 1 without an error. Trigger: Touch

| Step | TeleprompterEngine | ScriptAligner |
| --- | --- | --- |
| Input State | LIVE; pointer sentence 1, 3 syllables read | No state kept between calls |
| 1. Receive the request of the user | Receive the gesture and translate it into a step request BACK<br>*Interface: Not needed* | — |
| 2. Step the pointer | Send the pointer, the direction BACK and the sentences<br>*Interface: ScriptAligner.step* | Receive the step request<br>*Interface: ScriptAligner.step* |
| ↳ | — | No sentence precedes sentence 1: clamp the target to sentence 1 at 0 syllables, no exception (internal)<br>*Interface: Not needed* |
| ↳ | — | Build AlignResult with movedBy USER_BACK (internal)<br>*Interface: Not needed* |
| 3. Keep the pointer | Store the pointer at the start of sentence 1 (internal)<br>*Interface: Not needed* | — |
| → Output State | Pointer sentence 1, 0 syllables read | ALIGNED; movedBy USER_BACK; cursor sentence 1, 0 syllables |

###### 3.1.7.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_002_SQ_003

#### Sequence: LD_ScriptAlign_UC_002_SQ_003 — Stay at the start of the script when moving back from the first sentence   (Scenario: LD_ScriptAlign_UC_002_SC_EDGE_001)
Participants: P1=User · P2=TeleprompterEngine · P3=ScriptAligner
Input States: TeleprompterEngine = LIVE, pointer sentence 1, 3 syllables read; ScriptAligner = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the upper half of the teleprompter pane (back one sentence) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | direction BACK |
| 1.1.1 | ScriptAligner | ScriptAligner | no sentence precedes sentence 1: clamp the target to sentence 1 at 0 syllables, no exception (internal) | — | self |  | clamp at the range limit |
| 1.1.2 | ScriptAligner | ScriptAligner | build AlignResult with movedBy USER_BACK (internal) | — | self |  | Output: ScriptAligner = ALIGNED; movedBy USER_BACK; cursor sentence 1, 0 syllables |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer at the start of sentence 1 (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 1, 0 syllables read |

##### 3.1.7.3.2 Move to the End of the Script When Moving Forward From the Last Sentence

###### 3.1.7.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_ScriptAlign_UC_002_SC_EDGE_002<br>
**Sequence ID:** LD_ScriptAlign_UC_002_SQ_004<br>
**Description:** With the pointer in sentence 3 after 2 syllables, a step forward finds no later sentence; the pointer goes to the end of sentence 3 and the status is script finished. Trigger: Touch

| Step | TeleprompterEngine | ScriptAligner | TextNormalizer |
| --- | --- | --- | --- |
| Input State | LIVE; pointer sentence 3 (last), 2 syllables read | No state kept between calls | No state kept between calls |
| 1. Receive the request of the user | Receive the gesture and translate it into a step request FORWARD<br>*Interface: Not needed* | — | — |
| 2. Step the pointer | Send the pointer, the direction FORWARD and the sentences<br>*Interface: ScriptAligner.step* | Receive the step request<br>*Interface: ScriptAligner.step* | — |
| ↳ | — | Request the syllables of sentence 3<br>*Interface: TextNormalizer.normalize* | Return 8 syllables<br>*Interface: TextNormalizer.normalize* |
| ↳ | — | No sentence follows sentence 3: move to the end, sentence 3 at 8 syllables, and report sentence 3 as completed (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Return status SCRIPT_FINISHED with scriptFinished = true and movedBy USER_FORWARD (internal)<br>*Interface: Not needed* | — |
| 3. Keep the pointer | Store the pointer at the end of the script (internal)<br>*Interface: Not needed* | — | — |
| → Output State | Pointer sentence 3, 8 syllables read (end of the script) | SCRIPT_FINISHED; movedBy USER_FORWARD; completed sentence 3 | — |

###### 3.1.7.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_ScriptAlign_UC_002_SQ_004

#### Sequence: LD_ScriptAlign_UC_002_SQ_004 — Move to the end of the script when moving forward from the last sentence   (Scenario: LD_ScriptAlign_UC_002_SC_EDGE_002)
Participants: P1=User · P2=TeleprompterEngine · P3=ScriptAligner · P4=TextNormalizer
Input States: TeleprompterEngine = LIVE, pointer sentence 3 (last), 2 syllables read; ScriptAligner = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | TeleprompterEngine | tap the lower half of the teleprompter pane (forward one sentence) | — | async |  | Trigger: Touch; thread=Main |
| 1.1 | TeleprompterEngine | ScriptAligner | ScriptAligner.step(cursor, direction, sentences) | AlignCursor, StepDirection, List<SentenceUnit> → AlignResult | sync |  | direction FORWARD |
| 1.1.1 | ScriptAligner | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | length of sentence 3 in spoken form, needed for the end position |
| 1.1.2 | ScriptAligner | ScriptAligner | no sentence follows sentence 3: move to the end, sentence 3 at 8 syllables, and report sentence 3 as completed (internal) | — | self |  |  |
| 1.1.3 | ScriptAligner | ScriptAligner | return status SCRIPT_FINISHED with scriptFinished = true and movedBy USER_FORWARD (internal) | — | self |  | Output: ScriptAligner = SCRIPT_FINISHED; movedBy USER_FORWARD; completed sentence 3 |
| 1.2 | TeleprompterEngine | TeleprompterEngine | store the pointer at the end of the script (internal) | — | self |  | Output: TeleprompterEngine = Pointer sentence 3, 8 syllables read (end of the script) |

#### 3.1.7.4 Exception Scenario

*None defined.*

---

### 3.1.8 EffectiveRules – Resolve Effective Rule Set for a Session

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_EffectiveRules_UC_001<br>
**Description:** The SW shall calculate the effective rule set of a session from the dictionary rows by platform, category, session type and dictionary version, shall keep one row per duplicated phrase with the highest severity, shall narrow the set for the Free plan, and shall exclude and count the rows with invalid data.

#### 3.1.8.1 Main Scenario

##### 3.1.8.1.1 Resolve the Effective Rules for TikTok, TPBVSK and Sales

###### 3.1.8.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_001<br>
**Description:** In S04 the user picks platform "tiktok", category "tpbvsk" and session type "sales"; SessionRulesLoader gathers the inputs and the resolver returns 3 terms and 2 mandatory phrases from version 12. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; effective rules not calculated | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the immutable dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query tiktok, tpbvsk, sales, version 12, sponsored false and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 3 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Validate the 6 term rows and 3 mandatory rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Filter terms by platform, categories, session type and version: rows 4, 5 and 6 are excluded (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize each kept phrase to look for duplicates (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | Find no duplicate phrase; the plan is PRO_MONTH, not FREE, so no narrowing; merge 0 personal keywords (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Filter mandatory phrases by platform and category; a sponsored-only sentence would stay only when sponsored is true and is not in this version: A and C are kept, B is excluded (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of the effective rules: terms "trị dứt điểm" 3, "chuyển khoản" 3, "tốt nhất" 2; the session stays DRAFT (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 3 terms (3, 3, 2) and 2 mandatory phrases (A and C); 0 invalid rows | — | — | — | — | — |

###### 3.1.8.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_001

#### Sequence: LD_EffectiveRules_UC_001_SQ_001 — Resolve the effective rules for TikTok, TPBVSK and sales   (Scenario: LD_EffectiveRules_UC_001_SC_MAIN_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, effective rules not calculated; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" in S04 | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | plan of the owner (A-SP-23) |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | owner-scoped, local only |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure, no I/O; thread=Dispatchers.Default |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 6 term rows and 3 mandatory rows; all are valid (internal) | — | self |  |  |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | filter terms by platform, categories, session type and version: rows 4, 5 and 6 are excluded (internal) | — | self |  | BR-001 |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | normalize each kept phrase to look for duplicates (internal) | — | self | loop [3 kept terms] |  |
| 1.5.3.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | the normalized accented phrase is the duplicate key |
| 1.5.3.2 | — | — | — | — | — | end | one pass per kept term |
| 1.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | find no duplicate phrase; the plan is PRO_MONTH, not FREE, so no narrowing; merge 0 personal keywords (internal) | — | self |  |  |
| 1.5.5 | EffectiveRulesResolver | EffectiveRulesResolver | filter mandatory phrases by platform and category; a sponsored-only sentence would stay only when sponsored is true and is not in this version: A and C are kept, B is excluded (internal) | — | self |  | RulesQuery.sponsored = false (A-SP-38); mandatory phrases have no session type (A-F05-112); Output: EffectiveRulesResolver = 3 terms (3, 3, 2) and 2 mandatory phrases (A and C); 0 invalid rows |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of the effective rules: terms "trị dứt điểm" 3, "chuyển khoản" 3, "tốt nhất" 2; the session stays DRAFT (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

#### 3.1.8.2 Alternate Scenario

##### 3.1.8.2.1 Exclude a Term Whose Session Types Do Not Contain the Session Type

###### 3.1.8.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_002<br>
**Description:** The user picks session type "knowledge"; the term "tốt nhất" lists only ["sales"], so the resolver excludes it and returns 2 terms. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; session type changed to knowledge | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query with session type knowledge, sponsored false and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 2 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate the 6 term rows and 3 mandatory rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Filter terms: "tốt nhất" has sessionTypes ["sales"] without "knowledge", so it is excluded; null means every type (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Keep mandatory phrases A and C; they have no session type column, so C stays; a sponsored-only sentence needs sponsored true and the type review (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of 2 terms and 2 mandatory phrases; the session stays DRAFT (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 2 terms ("trị dứt điểm", "chuyển khoản") and 2 mandatory phrases; excludedInvalidRows = 0 | — | — | — | — |

###### 3.1.8.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_002

#### Sequence: LD_EffectiveRules_UC_001_SQ_002 — Exclude a term whose session types do not contain the session type   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, session type changed to knowledge; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses session type "knowledge" with platform "tiktok" and category "tpbvsk" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 6 term rows and 3 mandatory rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | filter terms: "tốt nhất" has sessionTypes ["sales"] without "knowledge", so it is excluded; null means every type (internal) | — | self |  |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | keep mandatory phrases A and C; they have no session type column, so C stays; a sponsored-only sentence needs sponsored true and the type review (internal) | — | self |  | RulesQuery.sponsored = false (A-SP-38); Q-spec-F05-06 of the SRS; Output: EffectiveRulesResolver = 2 terms ("trị dứt điểm", "chuyển khoản") and 2 mandatory phrases, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms and 2 mandatory phrases; the session stays DRAFT (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

##### 3.1.8.2.2 Keep the Rules of Every Selected Category

###### 3.1.8.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_ALTERNATE_002<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_003<br>
**Description:** The user picks categories "tpbvsk" and "mỹ phẩm"; a row is kept when its category is one of them or all, so the resolver returns 4 terms and 3 mandatory phrases. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; two categories selected | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query with 2 categories and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 4 terms and 3 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate the 6 term rows and 3 mandatory rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Filter terms: a row is kept when its category is one of the selected categories or all; rows 1, 2, 3 and 6 stay (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Filter mandatory phrases the same way: A, B and C are kept (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of 4 terms and 3 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 4 terms and 3 mandatory phrases (A, B and C); excludedInvalidRows = 0 | — | — | — | — |

###### 3.1.8.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_003

#### Sequence: LD_EffectiveRules_UC_001_SQ_003 — Keep the rules of every selected category   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_002)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, two categories selected; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses categories "tpbvsk" and "mỹ phẩm" with platform "tiktok" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 6 term rows and 3 mandatory rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | filter terms: a row is kept when its category is one of the selected categories or all; rows 1, 2, 3 and 6 stay (internal) | — | self |  | A-F05-112 |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | filter mandatory phrases the same way: A, B and C are kept (internal) | — | self |  | Output: EffectiveRulesResolver = 4 terms and 3 mandatory phrases (A, B and C), excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 4 terms and 3 mandatory phrases (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

##### 3.1.8.2.3 Keep the Highest Severity When a Phrase Is Duplicated

###### 3.1.8.2.3.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_ALTERNATE_003<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_004<br>
**Description:** The dictionary holds two rows "duy nhất" with severity 2 (id 17) and 3 (id 21); the resolver finds them equal after normalization and keeps the severity 3 row with its replacement. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; effective rules not calculated | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 2 rows "duy nhất" (id 17 severity 2, id 21 severity 3) | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with the 2 rows of "duy nhất"<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 1 term<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Validate the 2 term rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Both rows pass the platform, category, session type and version filters (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize the phrase of each row (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | The keys are equal; keep the row with the higher severity, id 21 severity 3, with all its fields (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of 1 term "duy nhất" with the replacement "hỗ trợ cải thiện" (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 1 term "duy nhất" severity 3 with the replacement of row 21; excludedInvalidRows = 0 | — | — | — | — | — |

###### 3.1.8.2.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_004

#### Sequence: LD_EffectiveRules_UC_001_SQ_004 — Keep the highest severity when a phrase is duplicated   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_003)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, effective rules not calculated; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 2 rows "duy nhất" (id 17 severity 2, id 21 severity 3); EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 2 term rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | both rows pass the platform, category, session type and version filters (internal) | — | self |  |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | normalize the phrase of each row (internal) | — | self | loop [2 rows] |  |
| 1.5.3.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | both rows give the same accented syllables "duy" "nhất" |
| 1.5.3.2 | — | — | — | — | — | end |  |
| 1.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | the keys are equal; keep the row with the higher severity, id 21 severity 3, with all its fields (internal) | — | self |  | SRS Q20; A-F05-112; Output: EffectiveRulesResolver = 1 term "duy nhất" severity 3 with the replacement of row 21, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term "duy nhất" with the replacement "hỗ trợ cải thiện" (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

##### 3.1.8.2.4 Narrow the Effective Rules for the Free Plan

###### 3.1.8.2.4.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_ALTERNATE_004<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_005<br>
**Description:** The owner has the Free plan; the resolver keeps only severity 3 terms, excludes "tốt nhất" because of the plan, and still returns the mandatory phrases A and C. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; owner on the Free plan | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = FREE | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan FREE<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query with plan FREE and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 2 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate the 6 term rows and 3 mandatory rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Filter by platform, categories, session type and version: 3 terms remain (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Narrow for FREE: keep severity 3 only, so "tốt nhất" (severity 2) is dropped and excludedByPlan = 1 (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Filter mandatory phrases by platform and category only: A and C stay, the plan does not change them (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of 2 terms and 2 mandatory phrases; the session stays DRAFT (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 2 terms (severity 3), 2 mandatory phrases, 1 term excluded by the plan; excludedInvalidRows = 0 | — | — | — | — |

###### 3.1.8.2.4.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_005

#### Sequence: LD_EffectiveRules_UC_001_SQ_005 — Narrow the effective rules for the Free plan   (Scenario: LD_EffectiveRules_UC_001_SC_ALTERNATE_004)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, owner on the Free plan; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = FREE; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" as a Free user | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  | a guest or a Free owner gives FREE |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; RulesQuery.plan = FREE |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 6 term rows and 3 mandatory rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | filter by platform, categories, session type and version: 3 terms remain (internal) | — | self |  |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | narrow for FREE: keep severity 3 only, so "tốt nhất" (severity 2) is dropped and excludedByPlan = 1 (internal) | — | self |  | BR-003; A-F05-128 |
| 1.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | filter mandatory phrases by platform and category only: A and C stay, the plan does not change them (internal) | — | self |  | Output: EffectiveRulesResolver = 2 terms (severity 3), 2 mandatory phrases, 1 term excluded by the plan, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms and 2 mandatory phrases; the session stays DRAFT (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

#### 3.1.8.3 Edge Scenario

##### 3.1.8.3.1 Keep Only the Rules for All Platforms When the Platform Is "khac"

###### 3.1.8.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_006<br>
**Description:** The user picks platform "khac"; the resolver keeps only rows whose platform is all, so "chuyển khoản" (tiktok) is excluded and 2 terms remain. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; platform "khac" selected | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query with platform "khac" and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 2 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate the 6 term rows and 3 mandatory rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | "khac" equals no platform of the dictionary, so only rows with platform all match; "chuyển khoản" (tiktok) is excluded (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Keep mandatory phrases A and C, whose platform is all (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of 2 terms and 2 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 2 terms ("trị dứt điểm", "tốt nhất") and 2 mandatory phrases; excludedInvalidRows = 0 | — | — | — | — |

###### 3.1.8.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_006

#### Sequence: LD_EffectiveRules_UC_001_SQ_006 — Keep only the rules for all platforms when the platform is "khac"   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, platform "khac" selected; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "khac" with category "tpbvsk" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; the platform value is OTHER (Q-if-F05-03) |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 6 term rows and 3 mandatory rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | "khac" equals no platform of the dictionary, so only rows with platform all match; "chuyển khoản" (tiktok) is excluded (internal) | — | self |  | A-F05-126 |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | keep mandatory phrases A and C, whose platform is all (internal) | — | self |  | Output: EffectiveRulesResolver = 2 terms ("trị dứt điểm", "tốt nhất") and 2 mandatory phrases, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 2 terms and 2 mandatory phrases (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

##### 3.1.8.3.2 Apply the Dictionary Version Boundaries

###### 3.1.8.3.2.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_EDGE_002<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_007<br>
**Description:** With dictionary version 12, the term removed at version 12 and the term added at version 13 are both excluded; the other 2 terms stay and no mandatory phrase exists. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; dictionary version 12 | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 4 terms of different versionAdded and versionRemoved | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 4 terms and no mandatory phrase<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query with dictionary version 12 and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 2 terms<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate the 4 term rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | "trị dứt điểm" has versionRemoved 12, which is not greater than 12, so it is excluded (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | "không cần uống thuốc" has versionAdded 13, which is greater than 12, so it is excluded (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of "chuyển khoản" and "thay thuốc"; 0 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 2 terms ("chuyển khoản", "thay thuốc") and 0 mandatory phrases; excludedInvalidRows = 0 | — | — | — | — |

###### 3.1.8.3.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_007

#### Sequence: LD_EffectiveRules_UC_001_SQ_007 — Apply the dictionary version boundaries   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_002)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, dictionary version 12; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 4 terms of different versionAdded and versionRemoved; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; RulesQuery.dictVersion = 12 |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 4 term rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | "trị dứt điểm" has versionRemoved 12, which is not greater than 12, so it is excluded (internal) | — | self |  | A-F05-112 |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | "không cần uống thuốc" has versionAdded 13, which is greater than 12, so it is excluded (internal) | — | self |  | Output: EffectiveRulesResolver = 2 terms ("chuyển khoản", "thay thuốc") and 0 mandatory phrases, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of "chuyển khoản" and "thay thuốc"; 0 mandatory phrases (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

##### 3.1.8.3.3 Keep the Row With the Smaller Id When the Severities Are Equal

###### 3.1.8.3.3.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_EDGE_003<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_008<br>
**Description:** Two rows "duy nhất" both have severity 3 (ids 17 and 21); the resolver keeps the row with the smaller id so the result is deterministic. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; effective rules not calculated | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 2 rows "duy nhất" of severity 3 (ids 17 and 21) | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with the 2 rows of "duy nhất"<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Calculate the rules and return 1 term<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Validate the 2 term rows; all are valid (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize the phrase of each row (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | The keys are equal and both severities are 3; keep the row with the smaller rowId, 17, so the result is deterministic (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of 1 term "duy nhất" with the replacement "hỗ trợ cải thiện" of row 17 (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Effective rules calculated; session still DRAFT | 1 term "duy nhất" with the replacement of row 17; excludedInvalidRows = 0 | — | — | — | — | — |

###### 3.1.8.3.3.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_008

#### Sequence: LD_EffectiveRules_UC_001_SQ_008 — Keep the row with the smaller id when the severities are equal   (Scenario: LD_EffectiveRules_UC_001_SC_EDGE_003)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, effective rules not calculated; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 2 rows "duy nhất" of severity 3 (ids 17 and 21); EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate the 2 term rows; all are valid (internal) | — | self |  | A-F05-112 |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | normalize the phrase of each row (internal) | — | self | loop [2 rows] |  |
| 1.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | same accented syllables for both rows |
| 1.5.2.2 | — | — | — | — | — | end |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | the keys are equal and both severities are 3; keep the row with the smaller rowId, 17, so the result is deterministic (internal) | — | self |  | A-F05-112; Output: EffectiveRulesResolver = 1 term "duy nhất" with the replacement of row 17, excludedInvalidRows = 0 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term "duy nhất" with the replacement "hỗ trợ cải thiện" of row 17 (internal) | — | self |  | Output: SessionRulesLoader = Effective rules calculated; session still DRAFT |

#### 3.1.8.4 Exception Scenario

##### 3.1.8.4.1 Exclude and Count Rows With Invalid Data

###### 3.1.8.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_EffectiveRules_UC_001_SQ_009<br>
**Description:** Of 4 term rows, 3 have an empty phrase, a severity 4 or the platform "zalo"; the resolver detects them in validation, excludes and counts them, and returns the valid term. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; effective rules not calculated | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 4 term rows, 3 of them invalid | Plan = PRO_MONTH | No personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 4 term rows, 3 with invalid data<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query and the three inputs<br>*Interface: EffectiveRulesResolver.resolve* | Validate the rows, exclude the invalid ones and return 1 term<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Validate each row: an empty phrase, a severity 4 and the platform "zalo" are outside the allowed domain (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | Exclude the 3 invalid rows, set excludedInvalidRows = 3 and continue with the valid row (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of 1 term "trị dứt điểm"; record only the count 3, no phrase text; the session stays DRAFT (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Effective rules calculated with 3 rows excluded; session still DRAFT | 1 term "trị dứt điểm", 0 mandatory phrases, excludedInvalidRows = 3 | — | — | — | — |

###### 3.1.8.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_001_SQ_009

#### Sequence: LD_EffectiveRules_UC_001_SQ_009 — Exclude and count rows with invalid data   (Scenario: LD_EffectiveRules_UC_001_SC_EXCEPTION_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, effective rules not calculated; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 4 term rows, 3 of them invalid; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = No personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user chooses platform "tiktok", category "tpbvsk" and session type "sales" | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; never throws for bad data |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | validate each row: an empty phrase, a severity 4 and the platform "zalo" are outside the allowed domain (internal) | — | self |  | detection point (A-F05-127) |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | exclude the 3 invalid rows, set excludedInvalidRows = 3 and continue with the valid row (internal) | — | self |  | handling point; the phrase text is not logged; Output: EffectiveRulesResolver = 1 term "trị dứt điểm", 0 mandatory phrases, excludedInvalidRows = 3 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 1 term "trị dứt điểm"; record only the count 3, no phrase text; the session stays DRAFT (internal) | — | self |  | state after the error: rules usable; Output: SessionRulesLoader = Effective rules calculated with 3 rows excluded; session still DRAFT |

---

### 3.1.9 EffectiveRules – Merge Personal Keywords into the Effective Rule Set

*[This subsection defines the architectural realization of a specific usecase.]*

**Usecase ID:** LD_EffectiveRules_UC_002<br>
**Description:** The SW shall merge the personal keywords of the current owner into the effective rule set of a session on the device, shall give a personal keyword without a chosen level the default level 2, shall label every personal entry with the source label "từ do bạn thêm", and, when a personal keyword has the same normalized phrase as a dictionary term, shall keep that dictionary term with its variants, allowlist contexts and replacement and shall give it the higher of the two levels.

#### 3.1.9.1 Main Scenario

##### 3.1.9.1.1 Merge Personal Keywords With the Default Level 2 and a Chosen Level 3

###### 3.1.9.1.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_002_SC_MAIN_001<br>
**Sequence ID:** LD_EffectiveRules_UC_002_SQ_001<br>
**Description:** The owner has 2 personal keywords; the resolver adds "nói thật là" at the default level 2 and "shop hoa mai" at level 3, both labelled "từ do bạn thêm", to the 3 dictionary terms. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; dictionary rules of 3 terms and 2 mandatory phrases | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | 2 personal keywords: "nói thật là" (no level) and "Shop Hoa Mai" (level 3) |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return 2 personal keywords<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve and merge | Send the query, the snapshot and the 2 personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | Return the merged rules: 5 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Resolve the dictionary part: 3 terms and 2 mandatory phrases as in LD_EffectiveRules_UC_001_SQ_001 (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize and validate each personal keyword (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | No collision: add "nói thật là" with severity 2 (default), add "shop hoa mai" with severity 3; source PERSONAL, no replacement, EXACT_SYLLABLE (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of the merged rules; dictionary terms and mandatory phrases are unchanged and carry no label (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Merged rules calculated; session still DRAFT | 5 terms and 2 mandatory phrases; 2 terms labelled from the owner | — | — | — | — | — |

###### 3.1.9.1.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_002_SQ_001

#### Sequence: LD_EffectiveRules_UC_002_SQ_001 — Merge personal keywords with the default level 2 and a chosen level 3   (Scenario: LD_EffectiveRules_UC_002_SC_MAIN_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, dictionary rules of 3 terms and 2 mandatory phrases; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = 2 personal keywords: "nói thật là" (no level) and "Shop Hoa Mai" (level 3)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user opens or saves the session in S04 with personal keywords enabled | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  | the list never leaves the device |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | resolve the dictionary part: 3 terms and 2 mandatory phrases as in LD_EffectiveRules_UC_001_SQ_001 (internal) | — | self |  |  |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | normalize and validate each personal keyword (internal) | — | self | loop [2 personal keywords] |  |
| 1.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | "Shop Hoa Mai" gives shop hoa mai; both phrases are non-empty and unique |
| 1.5.2.2 | — | — | — | — | — | end |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | no collision: add "nói thật là" with severity 2 (default), add "shop hoa mai" with severity 3; source PERSONAL, no replacement, EXACT_SYLLABLE (internal) | — | self |  | A-F05-113; Output: EffectiveRulesResolver = 5 terms and 2 mandatory phrases; 2 terms labelled from the owner |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of the merged rules; dictionary terms and mandatory phrases are unchanged and carry no label (internal) | — | self |  | Output: SessionRulesLoader = Merged rules calculated; session still DRAFT |

#### 3.1.9.2 Alternate Scenario

##### 3.1.9.2.1 Resolve Collisions With Dictionary Terms by the Higher Severity

###### 3.1.9.2.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_002_SC_ALTERNATE_001<br>
**Sequence ID:** LD_EffectiveRules_UC_002_SQ_002<br>
**Description:** Three personal keywords equal three dictionary terms; level 1 and an equal level 3 leave the dictionary term unchanged, while level 3 against severity 2 raises the dictionary term "tốt nhất" to 3 with the label, keeping its variant, allowlist context and replacement. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; dictionary rules of 3 terms and 2 mandatory phrases | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | 3 personal keywords: "Chuyển Khoản" level 1, "trị dứt điểm" level 3, "Tốt Nhất" level 3 |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return 3 personal keywords<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve and merge | Send the query, the snapshot and the 3 personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | Return the merged rules: 3 terms and 2 mandatory phrases<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Resolve the dictionary part: 3 terms and 2 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize each personal phrase to find the dictionary entry with the same key (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | Compare levels: level 1 against 3 and level 3 against 3 keep the dictionary entry (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Level 3 against 2 for "tốt nhất": keep the dictionary entry with its variant, allowlist context and replacement, raise it to 3 and set source PERSONAL (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of 3 terms, one entry per phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Merged rules calculated; session still DRAFT | 3 terms, one entry per phrase; "tốt nhất" severity 3 labelled from the owner, variant and replacement kept | — | — | — | — | — |

###### 3.1.9.2.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_002_SQ_002

#### Sequence: LD_EffectiveRules_UC_002_SQ_002 — Resolve collisions with dictionary terms by the higher severity   (Scenario: LD_EffectiveRules_UC_002_SC_ALTERNATE_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, dictionary rules of 3 terms and 2 mandatory phrases; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = 3 personal keywords: "Chuyển Khoản" level 1, "trị dứt điểm" level 3, "Tốt Nhất" level 3
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user opens or saves the session in S04 | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | resolve the dictionary part: 3 terms and 2 mandatory phrases (internal) | — | self |  |  |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | normalize each personal phrase to find the dictionary entry with the same key (internal) | — | self | loop [3 personal keywords] |  |
| 1.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | each normalized key equals a dictionary key |
| 1.5.2.2 | — | — | — | — | — | end |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | compare levels: level 1 against 3 and level 3 against 3 keep the dictionary entry (internal) | — | self |  | equal or lower level leaves the dictionary entry unchanged (A-F05-113, A-F05-214) |
| 1.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | level 3 against 2 for "tốt nhất": keep the dictionary entry with its variant, allowlist context and replacement, raise it to 3 and set source PERSONAL (internal) | — | self |  | PROP-03 M4; Output: EffectiveRulesResolver = 3 terms, one entry per phrase; "tốt nhất" severity 3 labelled from the owner, variant and replacement kept |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 3 terms, one entry per phrase (internal) | — | self |  | Output: SessionRulesLoader = Merged rules calculated; session still DRAFT |

##### 3.1.9.2.2 Report the Source Label in the Match Result of a Personal Term

###### 3.1.9.2.2.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_002_SC_ALTERNATE_002<br>
**Sequence ID:** LD_EffectiveRules_UC_002_SQ_003<br>
**Description:** ScriptScanner scans "Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!" with the merged index; the personal hit has source PERSONAL and no replacement, the dictionary hit keeps its replacement. Trigger: System

| Step | ScriptScanner | Matcher | TextNormalizer |
| --- | --- | --- | --- |
| Input State | Script saved; rule index Ready with the 5 merged terms | No state kept between calls | No state kept between calls |
| 1. Scan the script text | Receive the script block text to scan<br>*Interface: Not needed* | — | — |
| ↳ | Send the written text and the merged index<br>*Interface: Matcher.scanWritten* | Receive the text and the index<br>*Interface: Matcher.scanWritten* | — |
| ↳ | — | Request the syllables of the text<br>*Interface: TextNormalizer.normalize* | Return 11 syllables with character ranges<br>*Interface: TextNormalizer.normalize* |
| 2. Search the index | — | Find the personal term "shop hoa mai" at characters 4 to 16: severity 3, source PERSONAL, replacement null (internal)<br>*Interface: Not needed* | — |
| ↳ | — | Find the dictionary term "trị dứt điểm" at characters 31 to 43: severity 3, source DICTIONARY, replacement "hỗ trợ cải thiện" (internal)<br>*Interface: Not needed* | — |
| 3. Use the result | Receive 2 hits; F04 shows the label "từ do bạn thêm" only for the hit whose source is PERSONAL (internal)<br>*Interface: Not needed* | — | — |
| → Output State | 2 hits received; the personal hit carries the label source "từ do bạn thêm" | 2 matches: personal at 4 to 16, dictionary at 31 to 43 | — |

###### 3.1.9.2.2.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_002_SQ_003

#### Sequence: LD_EffectiveRules_UC_002_SQ_003 — Report the source label in the match result of a personal term   (Scenario: LD_EffectiveRules_UC_002_SC_ALTERNATE_002)
Participants: P1=System · P2=ScriptScanner · P3=Matcher · P4=TextNormalizer
Input States: ScriptScanner = Script saved, rule index Ready with the 5 merged terms; Matcher = No state kept between calls; TextNormalizer = No state kept between calls
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | ScriptScanner | scan the script text "Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!" | — | async |  | Trigger: System; thread=AppDispatchers.default; asked by PreCheck of F04 after RuleIndexHolder built the index |
| 1.1 | ScriptScanner | Matcher | Matcher.scanWritten(text, index) | String, ForbiddenIndex → List<MatchHit> | sync |  | not main-safe; pure |
| 1.1.1 | Matcher | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | 11 syllables with ranges on the original text |
| 1.1.2 | Matcher | Matcher | find the personal term "shop hoa mai" at characters 4 to 16: severity 3, source PERSONAL, replacement null (internal) | — | self |  |  |
| 1.1.3 | Matcher | Matcher | find the dictionary term "trị dứt điểm" at characters 31 to 43: severity 3, source DICTIONARY, replacement "hỗ trợ cải thiện" (internal) | — | self |  | Output: Matcher = 2 matches: personal at 4 to 16, dictionary at 31 to 43 |
| 1.2 | ScriptScanner | ScriptScanner | receive 2 hits; F04 shows the label "từ do bạn thêm" only for the hit whose source is PERSONAL (internal) | — | self |  | Output: ScriptScanner = 2 hits received; the personal hit carries the label source "từ do bạn thêm" |

#### 3.1.9.3 Edge Scenario

##### 3.1.9.3.1 Return the Dictionary Rules Unchanged When the Owner Has No Personal Keywords

###### 3.1.9.3.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_002_SC_EDGE_001<br>
**Sequence ID:** LD_EffectiveRules_UC_002_SQ_004<br>
**Description:** The owner has 0 personal keywords; the resolver skips the merge and returns the 3 terms and 2 mandatory phrases unchanged, with no label and no error. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; dictionary rules of 3 terms and 2 mandatory phrases | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | 0 personal keywords |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | Return an empty list<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve the rules | Send the query, the snapshot and an empty personal list<br>*Interface: EffectiveRulesResolver.resolve* | Return the dictionary rules unchanged<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — |
| ↳ | — | Resolve the dictionary part: 3 terms and 2 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — |
| ↳ | — | The personal list is empty: skip the merge; no label, excludedInvalidPersonal = 0, no error (internal)<br>*Interface: Not needed* | — | — | — | — |
| 4. Return the result | Return the summary of the rules equal to the dictionary rules (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| → Output State | Rules calculated; session still DRAFT | 3 terms and 2 mandatory phrases, equal to the dictionary rules; no label | — | — | — | — |

###### 3.1.9.3.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_002_SQ_004

#### Sequence: LD_EffectiveRules_UC_002_SQ_004 — Return the dictionary rules unchanged when the owner has no personal keywords   (Scenario: LD_EffectiveRules_UC_002_SC_EDGE_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=DictionaryStore · P6=EntitlementRepository · P7=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, dictionary rules of 3 terms and 2 mandatory phrases; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = 0 personal keywords
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user opens or saves the session in S04 | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | resolve the dictionary part: 3 terms and 2 mandatory phrases (internal) | — | self |  |  |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | the personal list is empty: skip the merge; no label, excludedInvalidPersonal = 0, no error (internal) | — | self |  | Output: EffectiveRulesResolver = 3 terms and 2 mandatory phrases, equal to the dictionary rules; no label |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of the rules equal to the dictionary rules (internal) | — | self |  | Output: SessionRulesLoader = Rules calculated; session still DRAFT |

#### 3.1.9.4 Exception Scenario

##### 3.1.9.4.1 Exclude and Count Personal Keywords With Invalid Data

###### 3.1.9.4.1.1 Scenario-Components mapping

**Scenario ID:** LD_EffectiveRules_UC_002_SC_EXCEPTION_001<br>
**Sequence ID:** LD_EffectiveRules_UC_002_SQ_005<br>
**Description:** Of 4 personal keywords, "!!!" (no syllable), level 4 and a duplicate of keyword 1 are invalid; the resolver excludes and counts them and still adds "shop hoa mai" at level 3. Trigger: System

| Step | SessionRulesLoader | EffectiveRulesResolver | TextNormalizer | AppStartGate | DictionaryStore | EntitlementRepository | PersonalKeywordStore |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Input State | DRAFT; dictionary rules of 3 terms and 2 mandatory phrases | No state kept between calls | No state kept between calls | Ready, or still loading after a cold start | Snapshot version 12 with 6 sample terms and 3 mandatory phrases | Plan = PRO_MONTH | 4 personal keywords, 3 invalid (for example restored from a backup) |
| 1. Receive the request to load the rules | Receive the load request of SessionEditor (F02) for the saved choice<br>*Interface: Not needed* | — | — | — | — | — | — |
| 2. Read the inputs | Wait until the plan and the personal keywords are loaded<br>*Interface: AppStartGate.await* | — | — | Return at once, or at most 2 s after a cold start<br>*Interface: AppStartGate.await* | — | — | — |
| ↳ | Request the dictionary snapshot<br>*Interface: DictionaryStore.snapshot* | — | — | — | Return version 12 with 6 terms and 3 mandatory phrases<br>*Interface: DictionaryStore.snapshot* | — | — |
| ↳ | Request the current entitlement<br>*Interface: EntitlementRepository.current* | — | — | — | — | Return the entitlement with plan PRO_MONTH<br>*Interface: EntitlementRepository.current* | — |
| ↳ | Request the personal keywords of the owner<br>*Interface: PersonalKeywordStore.current* | — | — | — | — | — | Return 4 personal keywords, 3 of them invalid<br>*Interface: PersonalKeywordStore.current* |
| 3. Resolve and merge | Send the query, the snapshot and the 4 personal keywords<br>*Interface: EffectiveRulesResolver.resolve* | Validate, merge the valid keyword and return 4 terms<br>*Interface: EffectiveRulesResolver.resolve* | — | — | — | — | — |
| ↳ | — | Resolve the dictionary part: 3 terms and 2 mandatory phrases (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Normalize each personal phrase to validate it (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Request the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | Return the syllables of the personal phrase<br>*Interface: TextNormalizer.normalize* | — | — | — | — |
| ↳ | — | Detect 3 invalid keywords: no syllable, level 4 outside 1 to 3, repeated normalized phrase (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| ↳ | — | Exclude them, set excludedInvalidPersonal = 3 and add "shop hoa mai" at level 3 with the label source (internal)<br>*Interface: Not needed* | — | — | — | — | — |
| 4. Return the result | Return the summary of 4 terms; record only the count 3; the session stays DRAFT (internal)<br>*Interface: Not needed* | — | — | — | — | — | — |
| → Output State | Merged rules calculated with 3 personal keywords excluded; session still DRAFT | 4 terms and 2 mandatory phrases, excludedInvalidPersonal = 3 | — | — | — | — | — |

###### 3.1.9.4.1.2 Sequence (T-SEQ)

**Sequence ID:** LD_EffectiveRules_UC_002_SQ_005

#### Sequence: LD_EffectiveRules_UC_002_SQ_005 — Exclude and count personal keywords with invalid data   (Scenario: LD_EffectiveRules_UC_002_SC_EXCEPTION_001)
Participants: P1=System · P2=SessionRulesLoader · P3=AppStartGate · P4=EffectiveRulesResolver · P5=TextNormalizer · P6=DictionaryStore · P7=EntitlementRepository · P8=PersonalKeywordStore
Input States: SessionRulesLoader = DRAFT, dictionary rules of 3 terms and 2 mandatory phrases; AppStartGate = Ready, or still loading after a cold start; EffectiveRulesResolver = No state kept between calls; TextNormalizer = No state kept between calls; DictionaryStore = Snapshot version 12 with 6 sample terms and 3 mandatory phrases; EntitlementRepository = Plan = PRO_MONTH; PersonalKeywordStore = 4 personal keywords, 3 invalid (for example restored from a backup)
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | System | SessionRulesLoader | load the rules after the user opens or saves the session in S04 | — | async |  | Trigger: System; SessionEditor of F02 calls the suspend load |
| 1.1 | SessionRulesLoader | AppStartGate | AppStartGate.await() | — → Unit | sync |  | suspend; returns at once when ready; at most 2 s after a cold start (A-SP-51) |
| 1.2 | SessionRulesLoader | DictionaryStore | DictionaryStore.snapshot() | — → DictionarySnapshot | sync |  | suspend; main-safe |
| 1.3 | SessionRulesLoader | EntitlementRepository | EntitlementRepository.current() | — → StateFlow<Entitlement> | sync |  |  |
| 1.4 | SessionRulesLoader | PersonalKeywordStore | PersonalKeywordStore.current() | — → StateFlow<List<PersonalKeyword>> | sync |  |  |
| 1.5 | SessionRulesLoader | EffectiveRulesResolver | EffectiveRulesResolver.resolve(query, snapshot, personal) | RulesQuery, DictionarySnapshot, List<PersonalKeyword> → EffectiveRules | sync |  | pure; never throws for bad data |
| 1.5.1 | EffectiveRulesResolver | EffectiveRulesResolver | resolve the dictionary part: 3 terms and 2 mandatory phrases (internal) | — | self |  |  |
| 1.5.2 | EffectiveRulesResolver | EffectiveRulesResolver | normalize each personal phrase to validate it (internal) | — | self | loop [4 personal keywords] |  |
| 1.5.2.1 | EffectiveRulesResolver | TextNormalizer | TextNormalizer.normalize(text) | String → NormalizedText | sync |  | "!!!" gives 0 syllables; the duplicate has the same key as keyword 1 |
| 1.5.2.2 | — | — | — | — | — | end |  |
| 1.5.3 | EffectiveRulesResolver | EffectiveRulesResolver | detect 3 invalid keywords: no syllable, level 4 outside 1 to 3, repeated normalized phrase (internal) | — | self |  | detection point (A-F05-127) |
| 1.5.4 | EffectiveRulesResolver | EffectiveRulesResolver | exclude them, set excludedInvalidPersonal = 3 and add "shop hoa mai" at level 3 with the label source (internal) | — | self |  | handling point; no phrase text is logged; Output: EffectiveRulesResolver = 4 terms and 2 mandatory phrases, excludedInvalidPersonal = 3 |
| 1.6 | SessionRulesLoader | SessionRulesLoader | return the summary of 4 terms; record only the count 3; the session stays DRAFT (internal) | — | self |  | state after the error: rules usable; Output: SessionRulesLoader = Merged rules calculated with 3 personal keywords excluded; session still DRAFT |


## 3.2 Software Modes

TextMatcher has no state of its own: every component is stateless (A-F05-117). The modes below are the states of the data that the callers hold and pass in, and of the plan used for the rules; they decide what a call returns. The session states (DRAFT, PRECHECK, LIVE, ENDED) belong to F10 and are named only as entry conditions.

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Index not ready | The caller holds the NotReady placeholder while the rule index is being built | S07 is opened, or LiveEngine calls `arm` during the start, before `Matcher.buildIndex` returns | `Matcher.buildIndex` returns a Ready index | `findForbidden` and `scanWritten` return an empty list at once; `indexStatus` answers NOT_READY, so the caller can say "index not ready" instead of "no match". A text met in this mode is "not checked", never clean (A-SP-51). `arm` of F08 returns success only after the build, so the session does not start LIVE without an index (A-SP-54, A-F05-101) |
| Index ready | The caller holds an immutable Ready index with at least 1 term, or 0 terms for an empty rule set | `buildIndex` returns Ready, within 1 s for 300 terms (not measured) | The session state becomes ENDED, or the caller drops the index | Lookups are pure, need no disk and no network and answer within 50 ms at p95 (LD_NFR_PERFORMANCE_151); an index with 0 terms returns an empty list |
| Index released | The holder has dropped the index | `GuardianEngine.disarm` or a failed `arm` (F08), or `RuleIndexHolder.release` when S07 closes (F04), A-F05-205 | A new `buildIndex` call | The holder drops its reference, so the memory of the index is free (LD_NFR_RESOURCE_151); the module keeps nothing |
| Script tracking | A script with at least 1 sentence and unread syllables is loaded and the caller holds a pointer | The session enters LIVE with a script | The pointer reaches the end of the last sentence, or the script is empty | `align` accepts an alignment from a run of 3 syllables and moves the pointer forward only; `step` moves it by one sentence on request; the pointer is kept when the engine is paused or falls back (FR-LIVE-011) |
| Script finished | The pointer is at the end of the last sentence | The pointer passes the last syllable, by alignment or by a forward step | The user steps back | `align` and `step` return SCRIPT_FINISHED with the pointer unchanged and no completed sentence |
| No script | A caller passes 0 script sentences | `align` receives an empty sentence list (defensive: `TeleprompterEngine.start` of F07 fails with `ScriptEmpty` for an empty script, so LIVE does not reach this mode, A-F05-206) | A call with at least 1 sentence | `align` returns NO_SCRIPT with the cursor NONE and score 0.0; the check of forbidden phrases continues on the same ASR text |
| Plan FREE | The rules query carries the plan FREE (a guest is always FREE) | `RulesQuery.plan` is FREE (A-SP-23) | The owner changes plan and the rules are resolved again | `resolve` keeps only severity 3 terms and counts the others in `excludedByPlan`; mandatory phrases and personal keywords are not narrowed (A-F05-128) |
| Plan not FREE (PRO_MONTH, PRO_YEAR) | The rules query carries a paid plan | `RulesQuery.plan` is PRO_MONTH or PRO_YEAR | The owner changes plan | `resolve` narrows only when the plan is FREE, so it keeps the severity 1 to 3 terms that pass the filters of BR-001 |

## 3.3 Concurrency Model

Every function of the module is synchronous, pure and not main-safe: the caller picks the dispatcher and the module never switches thread, never uses IO or Main and registers no callback (A-F05-118). TextNormalizer and ScriptAligner keep no state, so they are safe on any dispatcher (A-F05-208). Thread names use the dispatchers of `AppDispatchers`; `matcher` is `Default` limited to 1 thread.

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Matcher (`AppDispatchers.matcher`) | Matcher, TextNormalizer (called by GuardianEngine and MandatoryPhraseTracker) | Dispatchers.Default limited to 1 thread | High (hot path of NFR-PERF-001) | Each ASR partial or final result; each coverage request | The immutable ForbiddenIndex (read only), the input strings | The 1-thread dispatcher serializes the calls of the guardian; the index is immutable so no lock is needed |
| Teleprompter actor (`Dispatchers.Default`) | ScriptAligner, TextNormalizer (called by TeleprompterEngine) | Dispatchers.Default | High | Each ASR partial or final result (`align`); each user step request (`step`, queued from Main with `trySend`) | The `AlignCursor` held by TeleprompterEngine, the script sentences | The engine actor of F07 handles one command at a time and replaces its cursor by the returned one; the aligner has no state |
| Default (`AppDispatchers.default`) | PhraseIndexBuilder, Matcher.buildIndex, EffectiveRulesResolver, Matcher.scanWritten (`resolve` called by GuardianEngine at arm time, RuleIndexHolder and SessionRulesLoader; `buildIndex` by GuardianEngine and RuleIndexHolder; `scanWritten` by ScriptScanner and PreCheckService) | Dispatchers.Default | Normal | Once when S07 opens or the session is armed; once per edit in S04; once per scan of the written script | The immutable DictionarySnapshot, the personal keyword list copy, the index under construction (local to the call) | No shared mutable state: the builder fills local tries and freezes them; the caller publishes the finished index with a StateFlow or an atomic reference |

## 3.4 Resource Usage

The SRS gives two numbers for this function: 50 ms at p95 per matcher call (LD_NFR_PERFORMANCE_151) and 10 MB of heap for the rule index of 1,500 rules (LD_NFR_RESOURCE_151, SRS 5.1.1 and 5.4.2). The other figures below are estimates recorded as A-F05-119 and A-F05-120 and are not yet measured; the reference device is a 2019 mid-range phone with 3 GB RAM.

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Matcher lane and teleprompter actor | Matcher, TextNormalizer, ScriptAligner | 1 | 2 | 10 | 50 ms at p95 per call (LD_NFR_PERFORMANCE_151); part of the 300 ms chain of NFR-PERF-001 | ASSUMPTION A-F05-119: about 3 ASR partials per second, 1 to 5 ms per call for 300 terms and 40 syllables; short-lived arrays only; not measured |
| 2 | Default | PhraseIndexBuilder, EffectiveRulesResolver | 3 | 0 | 35 | Index ready within 1 s for 300 terms (LD_PhraseMatch_UC_002_SC_MAIN_001) | ASSUMPTION A-F05-120: runs once per session start and once per edit; the builder arrays are freed after the index is frozen |
| 3 | Held by callers | ForbiddenIndex | 10 | 0 | 0 | 10 MB for 1,500 rules (LD_NFR_RESOURCE_151); released by its holder at `disarm` (ENDED) or when S07 closes (A-F05-205) | ASSUMPTION A-F05-120: about 3 MB for 300 terms; the 10 MB figure is the budget of one index; GuardianEngine and RuleIndexHolder each hold one, so two can exist before LIVE (A-F05-205) |
| 4 | Total | All components of the function | 14 | 2 | 35 | 10 MB for the index (LD_NFR_RESOURCE_151) | Steady values are summed; Peak values are not summed (the maximum is shown) because the peaks do not occur together; the module uses no disk, no network and no battery-relevant sensor |
