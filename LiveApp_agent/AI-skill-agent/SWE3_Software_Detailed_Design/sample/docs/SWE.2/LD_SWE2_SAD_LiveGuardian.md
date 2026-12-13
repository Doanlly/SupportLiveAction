# Software Architectural Design — LiveGuardian (trích mẫu cho agent SWE.3)

> Trích rút gọn từ mẫu của agent SWE.2: chỉ phần liên quan tới component `matcher`. Dùng làm dữ liệu mẫu cho `sample/`.

# 2 Static Architecture

## 2.2 Component Descriptions

### 2.2.1 MAIN Components

#### 2.2.1.4 Matcher

| Item | Value |
| --- | --- |
| Component ID | CMP-MATCH |
| Layer | Domain |
| Type | Kotlin module (pure) |
| Package | app.livedirector.matcher |

**Description:** Normalizes text and searches forbidden phrases on an in-memory syllable trie (BR-006, BR-007).

**Responsibilities:**
- Normalizes Unicode, diacritics and numbers
- Finds forbidden phrases and their variants

**Required Permissions:** N/A

### 2.2.2 RELATED Components

| No. | Component Name | Component ID | Layer | Role in LiveGuardian function | Related Use Cases |
| --- | --- | --- | --- | --- | --- |
| 1 | GuardianEngine | CMP-LIVE-GUARD | Domain | Calls the matcher for every ASR partial result | LD_LiveGuardian_UC_001 |

## 2.4 Interface Definition

| No. | Package Name | Interface Specification | Provider Component | Consumer Component | Purpose | Origin |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | app.livedirector.matcher | `Matcher.findForbidden(partialText: String, index: PhraseIndex): List<MatchHit>` | Matcher | GuardianEngine | Find forbidden phrases in a partial text | DESIGNED A-005 |

### 2.4.1 Data Types & Contracts

| Type | Fields (name: Type) | Used by |
| --- | --- | --- |
| MatchHit | entryId: String, severity: Int, replacement: String, allowlisted: Boolean | Matcher.findForbidden |

# 3 Dynamic Architecture

## 3.1 Scenario Realization

### 3.1.2 Raise alert on forbidden phrase

**Usecase ID:** LD_LiveGuardian_UC_001<br>
**Description:** The SW shall raise an alert within 300 ms (p95) from the ASR partial result whenever a forbidden phrase of the active dictionary is heard during a live session. (FR-LIVE-005, FR-LIVE-006, NFR-PERF-001)

#### 3.1.2.1 Main Scenario

###### 3.1.2.1.1.1 Scenario-Components mapping

<!-- MATRIX: LD_LiveGuardian_UC_001_SC_MAIN_001 -->
**Scenario ID:** LD_LiveGuardian_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LiveGuardian_UC_001_SQ_001<br>

| Step | GuardianEngine | Matcher |
| --- | --- | --- |
| 3. Search the forbidden phrase | Send partial text to Matcher<br>*Interface: Matcher.findForbidden* | 1. Receive partial text from GuardianEngine<br>2. Normalize text and search the phrase index (internal)<br>*Interface: Matcher.findForbidden* |

#### 3.1.2.2 Alternate Scenario

<!-- MATRIX: LD_LiveGuardian_UC_001_SC_ALTERNATE_001 -->
**Scenario ID:** LD_LiveGuardian_UC_001_SC_ALTERNATE_001<br>
**Sequence ID:** LD_LiveGuardian_UC_001_SQ_002<br>

#### 3.1.2.3 Edge Scenario

<!-- MATRIX: LD_LiveGuardian_UC_001_SC_EDGE_001 -->
**Scenario ID:** LD_LiveGuardian_UC_001_SC_EDGE_001<br>
**Sequence ID:** LD_LiveGuardian_UC_001_SQ_003<br>

#### 3.1.2.4 Exception Scenario

<!-- MATRIX: LD_LiveGuardian_UC_001_SC_EXCEPTION_001 -->
**Scenario ID:** LD_LiveGuardian_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_LiveGuardian_UC_001_SQ_004<br>
