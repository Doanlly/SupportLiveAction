Trợ lý Đạo diễn Livestream — module matcher
Software Detailed Design (EXCERPT - synthetic fixture for the SWE.4 smoke test, not a real SDD)

**Project Code: LD**

| Version | 0.1-fixture |
| --- | --- |
| Effective date | 2026-12-12 |

# 1 Introduction
Excerpt chỉ giữ các mục mà SWE.4 đọc: §2.2, §2.3, §3.1 (1 unit), §4 (1 T-SEQ), §5, §6.2.

# 2 Software Unit Decomposition
## 2.2 Software Unit Summary

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **Source reference** |
| --- | --- | --- | --- | --- | --- |
| 1 | LD_MATCH_UT_001 | ForbiddenPhraseMatcher | Khớp cụm từ cấm theo âm tiết trên một đoạn transcript và kiểm soát báo động giả. | CMP-MATCH | FR-LIVE-005, BR-006, BR-007, NFR-ACC-001 |

## 2.3 Non-Unit Structural Elements

| **No.** | **Element Name** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- |
| 1 | SyllableNormalizer | Hàm tiện ích thuần (chuẩn hóa BR-006 (1)(2)), không mang ngữ nghĩa miền riêng | Được kiểm thử từ mã nguồn (non-software-unit) |

# 3 Software Unit Specifications
## 3.1 ForbiddenPhraseMatcher
- Unit ID: *LD_MATCH_UT_001*
- Description: *Khớp cụm từ cấm theo âm tiết (BR-006 (4)) với kiểm soát báo động giả (BR-007).*
- Source reference: *FR-LIVE-005, BR-006, BR-007*
- SWE.2 Reference: *CMP-MATCH*
### 3.1.1 Responsibility
Tra từng transcript (partial/final) trên danh sách mục từ cấm đã chuẩn hóa; trả về danh sách khớp có loại khớp và vị trí âm tiết.
### 3.1.2 Internal State

| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| 1 | indexed | List<Indexed> | một phần tử cho mỗi mục từ cấm, đã chuẩn hóa | Chỉ mục mục từ cấm (cụm + variants) |
| 2 | allowed | List<List<Syllable>> | một phần tử cho mỗi cụm allowlist, đã chuẩn hóa | Cụm ngữ cảnh được phép (vd "không cam kết 100%") |

### 3.1.5 Algorithm Design

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| 1 | Cửa sổ trượt theo âm tiết | Tìm cụm cấm trong transcript | 1. Chuẩn hóa transcript. 2. Với mỗi mục, trượt cửa sổ bằng độ dài cụm. 3. Phân loại khớp: EXACT (có dấu), PLAIN (không dấu, cụm >= 3), FUZZY (sai 1 âm tiết, cụm >= 4), VARIANT. 4. Loại các khớp chạm vùng allowlist. | LD_MATCH_UT_001_MT_001 |

### 3.1.6 Interface Specification
#### 3.1.6.1 findMatches
- Method ID: *LD_MATCH_UT_001_MT_001*
- Signature: *findMatches(transcript: String): List<PhraseMatch>*
- Description: *Trả về mọi khớp cụm cấm trong transcript, sắp theo vị trí âm tiết.*
- Type: *Sync*
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| transcript | SIG_003 | Văn bản ASR (partial hoặc final), có thể rỗng |

- Return

| **Type** | **Description** |
| --- | --- |
| List<PhraseMatch> | Danh sách khớp, rỗng nếu không có |

| **Value** | **Description** |
| --- | --- |
| Empty list | Transcript rỗng/không chứa cụm cấm, hoặc vùng khớp thuộc allowlist |
| PhraseMatch(kind = EXACT) | Cụm khớp chính xác dạng có dấu (BR-006 (4)) |
| PhraseMatch(kind = PLAIN) | Cụm >= 3 âm tiết khớp ở dạng không dấu (BR-007) |
| PhraseMatch(kind = FUZZY) | Cụm >= 4 âm tiết sai đúng 1 âm tiết (BR-007) |
| PhraseMatch(kind = VARIANT) | Khớp một trong variants của mục (BR-006 (4)) |

- Post-conditions

| **No.** | **Condition** |
| --- | --- |
| 1 | Kết quả sắp xếp tăng dần theo startSyllable |
| 2 | Cụm 1-2 âm tiết chỉ có thể cho kind = EXACT (BR-007) |
| 3 | Matcher không đổi trạng thái sau lời gọi (stateless, an toàn đa luồng) |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| (none) | transcript rỗng hoặc chỉ gồm dấu câu | Trả về danh sách rỗng, không ném ngoại lệ | Không cần xử lý |

# 4 Dynamic Design
## 4.1 Sequence Diagrams
### 4.1.1 Guardian quét partial
#### 4.1.1.1 Main Scenario

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| UC_LIVE_005_SC_Main_001 | SEQ_LIVE_005_Main | SEQ_LD_MATCH_001 |

#### Sequence: SEQ_LD_MATCH_001 — Guardian quét partial   (Scenario: UC_LIVE_005_SC_Main_001)
Participants: P1=GuardianEngine · P2=ForbiddenPhraseMatcher · P3=AlertBus

| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | ForbiddenPhraseMatcher | findMatches(transcript) | String → List<PhraseMatch> | sync | | |
| 2 | — | — | — | — | — | alt [có khớp] | |
| 2.1 | GuardianEngine | AlertBus | emit(GuardianAlert) | PhraseMatch → Unit | async | | UiEffect |
| 2.2 | — | — | — | — | — | else [không khớp] | |
| 2.3 | — | — | — | — | — | end | đóng alt |

# 5 Data Dictionary

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_001 | severity | Int | 1 .. 3 | - | always | Mức độ nghiêm trọng của mục từ cấm (3 = nặng nhất) |
| 2 | SIG_002 | match_kind | MatchKind | EXACT / PLAIN / VARIANT / FUZZY | - | always | Loại khớp |
| 3 | SIG_003 | transcript | String | any | - | always | Văn bản ASR đầu vào |

# 6 Source Code Construction
## 6.2 Software Unit to Source Code Mapping

| **Unit ID** | **Unit Name** | **Source File Path** | **Function / Method Name** | **Method ID** |
| --- | --- | --- | --- | --- |
| LD_MATCH_UT_001 | ForbiddenPhraseMatcher | domain/ForbiddenPhraseMatcher.kt | findMatches(transcript: String): List<PhraseMatch> | LD_MATCH_UT_001_MT_001 |
