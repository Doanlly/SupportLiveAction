# LD
Software Requirement Specification — <Function Name>

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | <YYYY-MM-DD> | 0.1 | Initial draft from SRS nguồn v1.0 | <reason> | <creator> | - | - |

# Table of Contents

<!-- TOC:BEGIN -->
<!-- TOC:END -->

# 1 Introduction
<1–2 câu: tài liệu mô tả yêu cầu phần mềm SWE.1 cho chức năng <Function> của LD, suy ra từ SRS nguồn v1.0.>

## 1.1 Purpose
<Mô tả hành vi quan sát được ... để SWE.2/SWE.3 thiết kế & kiểm chứng.>

## 1.2 Scope
<Liệt kê mã nguồn thuộc phạm vi (FR-/BR-/NFR-/AC-). Nêu rõ phần thuộc function khác (tên function).>

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| <term> | <definition> |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) |

## 1.5 Overview
- Section 2 ... Section 3 ... Section 4 ... Section 5 ... Section 6 ...

# 2 System Context
<Mô tả ngắn. TEXT-ONLY: không sơ đồ/ảnh.>

## 2.1 SW Context Diagram
<Ngữ cảnh dạng bảng.>

| Entity ID | Entity | Type | Interaction with <Function> |
| --- | --- | --- | --- |
| EXT-<NAME> | <entity> | Actor / Hardware / Internal service / External service / Data store | <interaction> |

| Interface ID | Direction | Data | Description |
| --- | --- | --- | --- |
| IF-<NAME> | <A → B> | <data> | <description> |

## 2.2 SW Boundary
**In Scope**
- <responsibility> (<source ID>)

**Out of Scope**
- <element> — <function/module sở hữu hoặc lý do> (<source ID>)

## 2.3 Operating Modes
<Mô tả chế độ vận hành liên quan; trích từ SRS nguồn §5.2.>

#### State Machine: SM_<FUNCTION>_MODES — <tên>
Initial: <State> · Final: <State, …>
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | <state> | <event> | — | <state> | <action> | |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given**.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | <condition phrase — dùng nguyên văn trong Given> | <1. … 2. … 3. …> |

## 3.2 <Feature>
Description: <mô tả feature>

### 3.2.1 <Feature> – <UC name>
ID: LD_<Feature>_UC_001<br>
Description: The SW shall <goal của UC>.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 <Scenario title>

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_<Feature>_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | <pre-condition (dùng Condition §3.1)> <br>AND <pre-condition> |
| | When | <đúng 1 trigger> |
| | Then | The SW shall <kết quả 1><br>The SW shall <kết quả 2> |
| Input Data | State | <state trước trigger> |
| | Audio | <mic/ASR/audio hoặc Any> |
| | UI | <màn hình/thành phần hoặc Any> |
| | Data | <dữ liệu hoặc Any> |
| Output Data | State | <state sau> |
| | Audio | <…> |
| | UI | <…> |
| | Data | <…> |
| Acceptance Criteria | | 1. <shall + số + đơn vị><br>2. <…> |
| Verification | | Test |
| Dependency | | None |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — <lý do> |
| Source reference | | <FR-/BR-/AC-/NFR-…>: <trích ngắn> |
| Interfaces | | <IF-… hoặc T.B.D> |

⚠️ Not yet confirmed (Q1): <nếu có số liệu/giả định chưa chốt — kèm ASSUMPTION A-nnn>

Business Rule: <nếu có>

#### 3.2.1.2 Alternate Scenario
None. <lý do không có biến thể hợp lệ nào>

#### 3.2.1.3 Edge Scenario
None. <lý do>

#### 3.2.1.4 Exception Scenario
None. <lý do>

# 4 Non-functional Requirements
## 4.1 Performance Requirements

### 4.1.1 <NFR title>

| ID | LD_NFR_PERFORMANCE_001 |
| --- | --- |
| Type | Non-Functional |
| Product Variant | Common |
| Status | Draft |
| Description | The SW shall <…> <số liệu> <điều kiện đo>. |
| Acceptance Criteria | <đo được> |
| Verification | Test |
| Source reference | NFR-<…>: <trích> |
| Priority | High |

## 4.2 Reliability & Availability Requirements
No applicable requirement for this function was identified.

## 4.3 Security & Privacy Requirements
No applicable requirement for this function was identified.

## 4.4 Usability & Accessibility Requirements
No applicable requirement for this function was identified.

## 4.5 Resource Constraints Requirements
No applicable requirement for this function was identified.

## 4.6 Maintainability & Portability Requirements
No applicable requirement for this function was identified.

# 5 Operating environment impact analysis
## 5.1 Hardware Impact

### 5.1.1 <HW element> (Usage)

| Field | Value |
| --- | --- |
| Requirement ID | LD_<Feature>_UC_001_SC_MAIN_001 |
| HW Element | <Microphone / Speaker / Vibration Motor / Screen / Battery> |
| Impact Type | Usage |
| Impact Description | The SW shall use <HW> to <…>. |
| Severity | Low |
| Risk | <None identified. lý do / hoặc rủi ro cụ thể> |

## 5.2 Operating System Impact
No impact identified. <hoặc block FGS microphone / Audio Focus / Doze-OEM / Thermal theo guideline §7>

## 5.3 Communication Impact
No impact identified. <hoặc block HTTPS/Supabase, Bluetooth media keys>

## 5.4 Memory / Storage Impact
No impact identified. <hoặc block RAM index / Room / model ASR / EncryptedSharedPreferences>

# 6 Traceability

| Source ID | Covered by |
| --- | --- |
| <FR-…> | <LD_<Feature>_UC_001_SC_MAIN_001, …> |
| <FR-… (P2)> | Deferred (P2) — <lý do> |
