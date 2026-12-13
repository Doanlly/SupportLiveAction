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
  PHASE_DD_REVIEW: NOT_STARTED
  PHASE_BASELINE_ALIGN: NOT_STARTED
  PHASE_D: NOT_STARTED
  PHASE_CODE_REVIEW: NOT_STARTED
last_skill: finalize-design
last_updated: 2026-12-12
dd_reviewed_hash: null
phase_a_overview: APPROVED
item_interaction: {}
input_files:
  swe1_srs: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md
  swe2_sad: docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md
---
Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — matcher

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | 2026-12-12 |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-12 | 0.1 | Initial version (worked sample: one unit, four scenarios) | First created | AI agent (SWE.3) | | |

# 1 Introduction
Tài liệu này mô tả thiết kế chi tiết của component `matcher` (module Gradle, CMP-MATCH): một unit `DetectForbiddenPhraseUseCase` tìm cụm từ cấm trong văn bản partial của ASR.
## 1.1 Purpose
Đặc tả thiết kế chi tiết unit của component `matcher` làm cơ sở cho hiện thực Kotlin, kiểm thử unit (SWE.4) và truy vết từ SRS tới code. Đây là **bản mẫu rút gọn** minh họa định dạng text-only (T-CLS, T-SEQ).
## 1.2 Scope
Phạm vi: use case `LD_LiveGuardian_UC_001` (phát hiện cụm từ cấm trong một partial). Ngoài phạm vi: nạp từ điển (`dict-store`), chống báo lặp 10 s và phát cảnh báo (`live-engine`).
Ràng buộc thiết kế: NFR-PERF-001 (≤ 300 ms p95 từ partial tới cảnh báo — matcher chiếm phần CPU thuần, không I/O); matcher là module Kotlin thuần, không phụ thuộc Android (AR-01);
BR-004 (không lưu âm thanh/transcript — matcher không ghi log nội dung văn bản, KT-39). Dispatcher: `findForbidden` là CPU thuần, do caller (GuardianEngine) gọi trên dispatcher tính toán của nó; unit không tự chọn dispatcher.
## 1.3 Definitions, Acronyms, and Abbreviations
Quy đổi ID: Component ID `CMP-MATCH` → tiền tố Unit ID `CMP_MATCH`. SEQ ID dùng nguyên văn Use Case ID của SWE.1 (không rút gọn).

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| 1 | Partial | Kết quả nhận dạng tạm thời (partial result) mà ASR phát khi người bán đang nói |
| 2 | Syllable trie | Cây tiền tố theo âm tiết dùng để tìm cụm từ cấm trong bộ nhớ (BR-006) |
| 3 | Allowlist | Danh sách ngữ cảnh được phép để tránh báo nhầm (BR-007), ví dụ "không cam kết 100%" |
| 4 | T-SEQ / T-CLS / T-STM | Định dạng bảng văn bản thay cho sequence / class / state diagram (TEXT_ONLY_OUTPUT_POLICY) |

## 1.4 References

| **#** | **Document** | **Version** | **Description** |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | Yêu cầu nguồn: FR-LIVE-005/006, BR-006/007, NFR-PERF-001 |
| 2 | LD_SWE1_LiveGuardian_SRS.md | - | SRS của function LiveGuardian: use case và scenario của §4 |
| 3 | LD_SWE2_SAD_LiveGuardian.md | - | SAD: component CMP-MATCH, interface Matcher.findForbidden |

## 1.5 Overview
§2 phân rã component thành 1 unit và 4 non-unit (model); §3 đặc tả unit; §4 mô tả 4 sequence T-SEQ cho Main/Alternate/Edge/Exception của `LD_LiveGuardian_UC_001`;
§5 từ điển dữ liệu; §6 cấu trúc source Kotlin và bảng ánh xạ unit → code.

# 2 Software Unit Decomposition
Component `matcher` có một software unit (UseCase) và các kiểu dữ liệu miền (non-unit).
## 2.1 Software Unit Decomposition (Class Overview — text)

#### Class Overview: CO_matcher — CMP-MATCH Matcher: Software Unit Decomposition
| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
|---|---|---|---|---|---|---|
| DetectForbiddenPhraseUseCase | app.livedirector.matcher.domain.usecase | domain | CMP_MATCH_UT_001 | Tìm cụm từ cấm trong partial ASR theo chỉ mục âm tiết và luật chống báo nhầm | — | PhraseIndex, MatchHit, MatchResult |
| PhraseIndex | app.livedirector.matcher.domain.model | domain | Model | Chỉ mục âm tiết của từ điển hiện hành (đã nạp hay chưa) | — | — |
| MatchHit | app.livedirector.matcher.domain.model | domain | Model | Một lần trùng khớp cụm từ cấm kèm mức nghiêm trọng | — | — |
| MatchResult | app.livedirector.matcher.domain.model | domain | Model | Kết quả tìm kiếm: danh sách hit hoặc lỗi | — | MatchHit, MatchErrorCode |
| MatchErrorCode | app.livedirector.matcher.domain.model | domain | Model | Mã lỗi của thao tác tìm kiếm | — | — |
| GuardianEngine | app.livedirector.live.guardian | — | External | Component gọi matcher cho mỗi partial của ASR | — | — |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
|---|---|---|---|---|---|
| DetectForbiddenPhraseUseCase | findForbidden | method | fun findForbidden(partialText: String, index: PhraseIndex): MatchResult | public | CMP_MATCH_UT_001_MT_001 |
| DetectForbiddenPhraseUseCase | normalizeSyllables | method | private fun normalizeSyllables(text: String): List<String> | private | CMP_MATCH_UT_001_MT_002 |
| DetectForbiddenPhraseUseCase | applyFalseAlarmRules | method | private fun applyFalseAlarmRules(candidates: List<MatchHit>, syllables: List<String>): List<MatchHit> | private | CMP_MATCH_UT_001_MT_003 |
| PhraseIndex | isReady | field | val isReady: Boolean | public | 3.1.3 |
| PhraseIndex | candidates | method | fun candidates(syllables: List<String>): List<MatchHit> | public | 3.1.3 (abstract, hiện thực ở dict-store) |
| MatchHit | severity | field | val severity: Int | public | 3.1.3 |
| MatchHit | syllableCount | field | val syllableCount: Int | public | 3.1.3 (A-002) |
| MatchResult | Hits / Failure | field | sealed interface MatchResult | public | 3.1.3 |
| MatchErrorCode | values | field | enum class MatchErrorCode { INDEX_NOT_READY, TEXT_TOO_LONG } | public | 3.1.3 |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
|---|---|---|---|---|---|
| uses | GuardianEngine | DetectForbiddenPhraseUseCase | depend | 1 → 1 | SAD 2.4 row 5; T-SEQ SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD #1 |
| uses | DetectForbiddenPhraseUseCase | PhraseIndex | depend | 1 → 1 | 3.1.6.1 Input `index` |
| uses | DetectForbiddenPhraseUseCase | MatchResult | depend | 1 → 1 | 3.1.6.1 Return |
| uses | DetectForbiddenPhraseUseCase | MatchHit | depend | 1 → * | 3.1.6.3 applyFalseAlarmRules |
| compose | MatchResult | MatchHit | compose | 1 → * | 3.1.3 MatchResult.Hits.hits |
| depends on | MatchResult | MatchErrorCode | depend | 1 → 1 | 3.1.3 MatchResult.Failure.code |

*Description:* Một UseCase duy nhất; `GuardianEngine` là bên gọi thuộc component khác (External, Layer `—`). Các kiểu `MatchHit`/`MatchResult` là model miền thuần Kotlin (không phụ thuộc Android).
## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | Tìm các cụm từ cấm trong văn bản partial của ASR theo chỉ mục âm tiết, áp luật chống báo nhầm BR-007 và trả kết quả có mức nghiêm trọng 1–3 hoặc mã lỗi | CMP-MATCH | LD_LiveGuardian_UC_001 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| 1 | PhraseIndex | Model | Data holder — không có hành vi nghiệp vụ | Owner: DetectForbiddenPhraseUseCase; NEW |
| 2 | MatchHit | Model | Data holder | Owner: DetectForbiddenPhraseUseCase; NEW |
| 3 | MatchResult | Model | Sealed result — không có hành vi | Owner: DetectForbiddenPhraseUseCase; NEW |
| 4 | MatchErrorCode | Model | Enum mã lỗi | Owner: DetectForbiddenPhraseUseCase; NEW |

# 3 Software Unit Specifications
Đặc tả chi tiết unit `DetectForbiddenPhraseUseCase`.
## 3.1 DetectForbiddenPhraseUseCase
- Unit ID: CMP_MATCH_UT_001
- Description: Tìm cụm từ cấm trong một partial của ASR.
- SWE.1 Reference: LD_LiveGuardian_UC_001
- SWE.2 Reference: CMP-MATCH
### 3.1.1 Responsibility
Chuẩn hoá văn bản partial thành chuỗi âm tiết, tìm các cụm từ cấm trong chỉ mục âm tiết của từ điển hiện hành, loại các trùng khớp nằm trong ngữ cảnh được phép hoặc vi phạm luật chống báo nhầm BR-007,
và trả về danh sách hit (mức nghiêm trọng 1–3) hoặc mã lỗi khi chỉ mục chưa sẵn sàng hay văn bản vượt giới hạn.
### 3.1.2 Internal State
This unit is stateless — no persistent attributes.
### 3.1.3 Data Structures Definition

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| 1 | MatchHit | data class | entryId: String; severity: Int; replacement: String; allowlisted: Boolean; syllableCount: Int; matchedWithoutDiacritics: Boolean | Một lần trùng khớp cụm từ cấm. | Aggregate — Source: SRS §7.1 bảng `phrase_entry`; SAD §2.4.1 MatchHit. Reason: trộn dữ liệu từ điển và kết quả kiểm tra ngữ cảnh; hai field cuối do SWE.3 thêm để kiểm BR-007 (A-002). |
| 2 | MatchResult | sealed interface | Hits(hits: List<MatchHit>); Failure(code: MatchErrorCode) | Kết quả của một lần tìm kiếm. | SWE.3-Defined — Source: CMP_MATCH_UT_001_MT_001. Reason: biểu diễn lỗi mà SAD (List<MatchHit>) chưa mô hình hoá (A-001). |
| 3 | MatchErrorCode | enum class | INDEX_NOT_READY, TEXT_TOO_LONG | Mã lỗi của thao tác tìm kiếm. | SWE.3-Defined — Source: CMP_MATCH_UT_001_MT_001. Reason: Error handling của Action. |
| 4 | PhraseIndex | interface | isReady: Boolean; candidates(syllables: List<String>): List<MatchHit> | Chỉ mục âm tiết của từ điển (hiện thực ở dict-store). | SWE.3-Defined — Source: SAD §2.4 `index: PhraseIndex`. Reason: tham số của findForbidden, định nghĩa kiểu tối thiểu. |

### 3.1.4 Global Variable / Shared Data Analysis
This unit does not access any global or shared data.
### 3.1.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Syllable trie search with window scoring | Tìm cụm từ cấm trong partial trong ngân sách CPU | (1) chuẩn hoá và tách âm tiết; (2) tra trie theo cửa sổ N=12 âm tiết, 2 câu (BR-006); (3) chấm điểm khớp 1 / 0.7 / −0.5 | CMP_MATCH_UT_001_MT_001, CMP_MATCH_UT_001_MT_002 |
| 2 | False-alarm rules | Giảm báo nhầm (BR-007) | match không dấu chỉ khi ≥ 3 âm tiết; fuzzy chỉ khi ≥ 4 âm tiết; cụm 1 âm tiết chỉ khớp chính xác; loại hit nằm trong allowlist; loại hit dài hơn văn bản (sanity) | CMP_MATCH_UT_001_MT_003 |

*Algorithms considered but NOT used:*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| 1 | Levenshtein trên toàn văn bản | O(n·m) vượt ngân sách 300 ms (NFR-PERF-001) |

### 3.1.6 Interface Specification
#### 3.1.6.1 findForbidden
- Method ID: CMP_MATCH_UT_001_MT_001
- Signature: `fun findForbidden(partialText: String, index: PhraseIndex): MatchResult`
- Description: Tìm cụm từ cấm trong partial dựa trên chỉ mục hiện hành.
- Type: Action
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| partialText | SIG_Matcher_001 | Văn bản partial do ASR đưa vào |
| index | SIG_Matcher_003 | Chỉ mục âm tiết của từ điển hiện hành |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| result | SIG_Matcher_004 | Kết quả tìm kiếm (hits hoặc lỗi) |
| hit severity | SIG_Matcher_002 | Mức nghiêm trọng 1–3 của từng hit |

- Return

| **Type** | **Description** |
| --- | --- |
| MatchResult | Hits (có thể rỗng) hoặc Failure(code) |

| **Value** | **Description** |
| --- | --- |
| MatchResult.Hits | Tìm kiếm thành công; danh sách hit sau luật chống báo nhầm (rỗng nếu không có) |
| MatchResult.Failure | Không thực hiện được; `code` nêu lý do |

- Pre-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Hàm CPU thuần, không chặn: gọi từ dispatcher tính toán của caller (GuardianEngine); không tự chuyển dispatcher |
| 2 | `index` được nạp bởi dict-store trước khi gọi |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Khi `Hits`: không có hit nào nằm trong allowlist hoặc vi phạm BR-007 |
| 2 | Khi `Failure`: trạng thái hệ thống không đổi (unit stateless, không tác dụng phụ) |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| INDEX_NOT_READY | `index.isReady == false` | Trả `Failure(INDEX_NOT_READY)`, không tìm kiếm | Bỏ qua partial này, thử lại ở partial kế tiếp |
| TEXT_TOO_LONG | `partialText` dài hơn 2000 ký tự (SIG_Matcher_001) | Trả `Failure(TEXT_TOO_LONG)`, không tìm kiếm | Cắt văn bản theo cửa sổ rồi gọi lại |

#### 3.1.6.2 normalizeSyllables
- Method ID: CMP_MATCH_UT_001_MT_002
- Signature: `private fun normalizeSyllables(text: String): List<String>`
- Description: Chuẩn hoá văn bản (Unicode NFC, chữ thường, số → chữ) và tách thành âm tiết.
- Type: Sync getter
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| text | SIG_Matcher_001 | Văn bản cần chuẩn hoá |

- Return

| **Type** | **Description** |
| --- | --- |
| List<String> | Chuỗi âm tiết đã chuẩn hoá |

#### 3.1.6.3 applyFalseAlarmRules
- Method ID: CMP_MATCH_UT_001_MT_003
- Signature: `private fun applyFalseAlarmRules(candidates: List<MatchHit>, syllables: List<String>): List<MatchHit>`
- Description: Loại các ứng viên vi phạm luật chống báo nhầm BR-007.
- Type: Sync getter
- Return

| **Type** | **Description** |
| --- | --- |
| List<MatchHit> | Các hit còn lại sau khi áp allowlist và ngưỡng âm tiết |

### 3.1.7 State Machines (Optional)
Not applicable — unit is stateless; see Internal State (3.1.2).

# 4 Dynamic Design
Mỗi scenario của use case được cấp phát cho component là một khối T-SEQ.
## 4.1 Sequence Diagrams (text — T-SEQ)
### 4.1.1 LD_LiveGuardian_UC_001: Raise alert on forbidden phrase
#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_LiveGuardian_UC_001_SC_MAIN_001 | LD_LiveGuardian_UC_001_SQ_001 | SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD |

#### Sequence: SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD — Severity 3 forbidden phrase detected   (Scenario: LD_LiveGuardian_UC_001_SC_MAIN_001)
Participants: P1=GuardianEngine[ext] · P2=DetectForbiddenPhraseUseCase
Input States: PhraseIndex = Loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | DetectForbiddenPhraseUseCase | findForbidden(partialText, index) | String, PhraseIndex → MatchResult | sync | | thread=caller compute dispatcher; budget 300 ms (NFR-PERF-001); SIG_Matcher_001, SIG_Matcher_003 |
| 1.1 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | normalizeSyllables(partialText) | String → List<String> | self | | BR-006 |
| 1.2 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | search syllable trie of PhraseIndex (internal) | — | self | | BR-006 window N=12 syllables |
| 1.3 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | applyFalseAlarmRules(candidates, syllables) | List<MatchHit>, List<String> → List<MatchHit> | self | | BR-007 |
| 1.4 | — | — | — | — | — | alt [one or more hits remain] | |
| 1.5 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → MatchResult | return | | Output: Hits(1 hit, severity 3 "trị dứt điểm") |
| 1.6 | — | — | — | — | — | else [no hit remains] | |
| 1.7 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → MatchResult | return | | Output: Hits(empty) |
| 1.8 | — | — | — | — | — | end | |

#### 4.1.1.2 Alternate Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_LiveGuardian_UC_001_SC_ALTERNATE_001 | LD_LiveGuardian_UC_001_SQ_002 | SEQ_LD_LiveGuardian_UC_001_Alt_AllowlistedPhrase_DD |

#### Sequence: SEQ_LD_LiveGuardian_UC_001_Alt_AllowlistedPhrase_DD — Phrase allowed in its context is not reported   (Scenario: LD_LiveGuardian_UC_001_SC_ALTERNATE_001)
Participants: P1=GuardianEngine[ext] · P2=DetectForbiddenPhraseUseCase
Input States: PhraseIndex = Loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | DetectForbiddenPhraseUseCase | findForbidden(partialText, index) | String, PhraseIndex → MatchResult | sync | | partialText = "không cam kết 100%" |
| 1.1 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | normalizeSyllables(partialText) | String → List<String> | self | | BR-006 |
| 1.2 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | search syllable trie of PhraseIndex (internal) | — | self | | candidate "cam kết 100%" found |
| 1.3 | — | — | — | — | — | alt [candidate inside an allowlisted context] | divergence point from Main |
| 1.4 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | applyFalseAlarmRules(candidates, syllables) | List<MatchHit>, List<String> → List<MatchHit> | self | | BR-007 allowlist removes the candidate |
| 1.5 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → MatchResult | return | | Output: Hits(empty) — no alert |
| 1.6 | — | — | — | — | — | end | |

#### 4.1.1.3 Edge Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_LiveGuardian_UC_001_SC_EDGE_001 | LD_LiveGuardian_UC_001_SQ_003 | SEQ_LD_LiveGuardian_UC_001_Edge_ShortNoDiacritics_DD |

#### Sequence: SEQ_LD_LiveGuardian_UC_001_Edge_ShortNoDiacritics_DD — Two-syllable no-diacritics match is ignored   (Scenario: LD_LiveGuardian_UC_001_SC_EDGE_001)
Participants: P1=GuardianEngine[ext] · P2=DetectForbiddenPhraseUseCase
Input States: PhraseIndex = Loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | DetectForbiddenPhraseUseCase | findForbidden(partialText, index) | String, PhraseIndex → MatchResult | sync | | partialText has 2 syllables, no diacritics |
| 1.1 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | normalizeSyllables(partialText) | String → List<String> | self | | |
| 1.2 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | search syllable trie of PhraseIndex (internal) | — | self | | candidate matches only after stripping diacritics |
| 1.3 | — | — | — | — | — | alt [no-diacritics match with fewer than 3 syllables] | boundary detected by the unit |
| 1.4 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | applyFalseAlarmRules(candidates, syllables) | List<MatchHit>, List<String> → List<MatchHit> | self | | BR-007 threshold = 3 syllables |
| 1.5 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → MatchResult | return | | Output: Hits(empty) |
| 1.6 | — | — | — | — | — | end | |

#### 4.1.1.4 Exception Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| LD_LiveGuardian_UC_001_SC_EXCEPTION_001 | LD_LiveGuardian_UC_001_SQ_004 | SEQ_LD_LiveGuardian_UC_001_Exc_IndexNotReady_DD |

#### Sequence: SEQ_LD_LiveGuardian_UC_001_Exc_IndexNotReady_DD — Phrase index not loaded   (Scenario: LD_LiveGuardian_UC_001_SC_EXCEPTION_001)
Participants: P1=GuardianEngine[ext] · P2=DetectForbiddenPhraseUseCase
Input States: PhraseIndex = Not loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | DetectForbiddenPhraseUseCase | findForbidden(partialText, index) | String, PhraseIndex → MatchResult | sync | | index.isReady = false |
| 1.1 | — | — | — | — | — | alt [INDEX_NOT_READY] | error detected by this unit (3.1.6.1 Error handling) |
| 1.2 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → MatchResult | return | | Output: Failure(INDEX_NOT_READY); state unchanged |
| 1.3 | — | — | — | — | — | else [index ready] | |
| 1.4 | — | — | — | — | — | ref [SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD] | continue as the main flow |
| 1.5 | — | — | — | — | — | end | |

# 5 Data Dictionary

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_Matcher_001 | partial_text | String | 0 .. 2000 ký tự | - | always | Văn bản partial/final do ASR đưa vào |
| 2 | SIG_Matcher_002 | severity | Enum | 1 / 2 / 3 | - | always | Mức nghiêm trọng của cụm từ cấm (FR-LIVE-006) |
| 3 | SIG_Matcher_003 | phrase_index | PhraseIndex (structured) | isReady = true ¦ false | - | always | Chỉ mục âm tiết của từ điển hiện hành; field: isReady (Boolean) |
| 4 | SIG_Matcher_004 | match_result | MatchResult (structured) | Hits ¦ Failure(INDEX_NOT_READY ¦ TEXT_TOO_LONG) | - | always | Kết quả tìm kiếm; field: hits (List của MatchHit) hoặc code (MatchErrorCode) |

# 6 Source Code Construction
Cấu trúc source theo MVVM + Clean Architecture; component `matcher` là module Kotlin thuần nên chỉ có tầng `domain`.
## 6.1 Application Source Code Structure

```text
src/matcher/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/matcher/
    └── domain/
        ├── model/
        │   ├── MatchErrorCode.kt             - Non-unit (enum)
        │   ├── MatchHit.kt                   - Non-unit (data class)
        │   ├── MatchResult.kt                - Non-unit (sealed interface)
        │   └── PhraseIndex.kt                - Non-unit (interface)
        └── usecase/
            └── DetectForbiddenPhraseUseCase.kt   - Unit CMP_MATCH_UT_001
```

*Mapping of each layer to the Software Unit concept defined in Section 2 and Section 3:*

| **Layer** | **Package** | **Role** | **Software Unit?** |
| --- | --- | --- | --- |
| Domain | domain/usecase/* | UseCase — một use case SWE.1 = một class | Primary Unit |
| Domain | domain/model/* | Data model | Non-unit |

## 6.2 Software Unit to Source Code Mapping

| **Unit ID** | **Unit Name** | **Source File Path** | **Function / Method Name** | **Method ID** |
| --- | --- | --- | --- | --- |
| CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | domain/usecase/DetectForbiddenPhraseUseCase.kt | fun findForbidden(partialText: String, index: PhraseIndex): MatchResult | CMP_MATCH_UT_001_MT_001 |
| CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | domain/usecase/DetectForbiddenPhraseUseCase.kt | private fun normalizeSyllables(text: String): List<String> | CMP_MATCH_UT_001_MT_002 |
| CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | domain/usecase/DetectForbiddenPhraseUseCase.kt | private fun applyFalseAlarmRules(candidates: List<MatchHit>, syllables: List<String>): List<MatchHit> | CMP_MATCH_UT_001_MT_003 |
