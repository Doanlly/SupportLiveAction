# LD
Software Requirement Specification — <Function Name>

**Project Code: LD**

| Version | 0.1 |
| --- | --- |
| Effective date | |

Record of change

| No | Date | Version | Change Description | Reason | Creator | Reviewer | Approver |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | <YYYY-MM-DD> | 0.1 | Initial draft (Sections 1-3) from the source spec v1.0 | <reason> | <creator> | - | - |

# Table of Contents

<!-- TOC:BEGIN -->
<!-- TOC:END -->

<!--
HUONG DAN DUNG TEMPLATE (xoa khoi chu thich nay khi xuat file):
- Skill nay viet Section 1, 2, 3. Section 4 (NFR) va 5 (tac dong moi truong van hanh) giu heading de check_srs.py pass;
  noi dung do skill SWE1_Non-functional_Analysis / SWE1_Environment_Impact_Analysis viet sau.
  Section 6 do umbrella (build_traceability) tong hop; skill nay chi dien ban tam cac ID cua Function.
- Ngon ngu: cau chuan tac (Description UC, Given/When/Then, AC, ten Condition) tieng Anh; dien giai/ghi chu tieng Viet;
  chuoi UI / tu cam / cau bat buoc nguyen van tieng Viet tu SRS nguon. Ngay ISO YYYY-MM-DD.
- TEXT-ONLY: khong so do, khong anh, khong khoi plantuml/mermaid. Ngu canh = bang; state machine = bang T-STM.
- Moi cho trong ngoac nhon phai duoc thay bang noi dung cu the; khong de T.B.D o Then / Output Data / AC.
-->

# 1 Introduction
<1-2 câu: tài liệu mô tả yêu cầu phần mềm SWE.1 cho chức năng <Function> của ứng dụng Trợ lý Đạo diễn Livestream (LD), suy ra từ Đặc tả yêu cầu nguồn v1.0.>

## 1.1 Purpose
<Mô tả hành vi quan sát được từ bên ngoài của Function dưới dạng Use Case/Scenario có truy vết về SRS nguồn, để SWE.2/SWE.3 thiết kế và kiểm chứng mà không cần đoán.>

## 1.2 Scope
<Liệt kê mã nguồn thuộc phạm vi (FR-/BR-/NFR-/AC-/C-). Nêu rõ phần thuộc Function khác (tên Function). Điền đầy đủ khi xong feature cuối (Step 4).>

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
| --- | --- |
| <term> | <definition — tiếng Việt> |

## 1.4 References

| No | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream | v1.0 | SRS nguồn (ISO/IEC/IEEE 29148) — nguồn của mọi Source reference |
| 2 | LD_SWE1_QA_Log.md | <date> | Nhật ký giả định A-nnn và câu hỏi Q-spec / Q-beh / Q-prod |

## 1.5 Overview
- Section 2: ngữ cảnh hệ thống (thực thể ngoài, giao diện, phạm vi, chế độ vận hành).
- Section 3: Use Case/Scenario theo feature (3.2 ... 3.n) và Condition definition (3.1).
- Section 4: yêu cầu phi chức năng; Section 5: tác động môi trường vận hành; Section 6: truy vết.

# 2 System Context
<Mô tả ngắn bối cảnh vận hành của Function. Dạng văn bản — không dùng sơ đồ.>

## 2.1 SW Context Diagram
<Ngữ cảnh dạng bảng (thay sơ đồ ngữ cảnh).>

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
- <element> — <Function/module sở hữu hoặc lý do> (<source ID>)

## 2.3 Operating Modes
<Chế độ vận hành liên quan; trích từ SRS nguồn §5.2 — dạng bảng T-STM, không chép khối mermaid.>

#### State Machine: SM_<FUNCTION>_MODES — <tên>
Initial: <State> · Final: <State, ...>
| # | From State | Event / Trigger | Guard | To State | Action / Output | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | <state> | <event> | — | <state> | <action> | |

# 3 Functional Requirements
## 3.1 Condition definition
*Chuẩn hóa các điều kiện nguyên tử dùng lại trong mệnh đề **Given** để mọi Scenario dùng cùng một cách diễn đạt.*

| # | Condition | Description |
| --- | --- | --- |
| 1 | <condition phrase — dùng nguyên văn trong Given> | <1. ... 2. ... 3. ...> |

## 3.2 <Feature>
Description: <mô tả feature — tiếng Việt>

### 3.2.1 <Feature> – <Action> <Object>
ID: LD_<Feature>_UC_001<br>
Description: The SW shall <goal của UC> whenever <trigger family>.

#### 3.2.1.1 Main Scenario
##### 3.2.1.1.1 <Scenario title>

| Field | Subfield | Content |
| --- | --- | --- |
| ID | | LD_<Feature>_UC_001_SC_MAIN_001 |
| Type | | Functional |
| Product Variant | | Common |
| Status | | Draft |
| Description | Given | <pre-condition (Condition §3.1)> <br>AND <pre-condition> |
| | When | <The user/The system + đúng 1 trigger> |
| | Then | The SW shall <kết quả 1><br>The SW shall <kết quả 2> |
| Input Data | State | <state trước trigger> |
| | Audio | <mic/ASR/audio hoặc Any> |
| | UI | <Screen = Snn (tên) hoặc Any> |
| | Data | <dữ liệu hoặc Any> |
| Output Data | State | <state sau hoặc Unchanged> |
| | Audio | <... hoặc Unchanged> |
| | UI | <Screen = Snn (tên) / thành phần / rung, hoặc Unchanged> |
| | Data | <... hoặc Unchanged> |
| Acceptance Criteria | | 1. <shall + số + đơn vị — 1:1 với Output Data><br>2. <...> |
| Verification | | Test |
| Dependency | | T.B.D |
| Priority | | High |
| Operating mode | | Normal |
| Technical Feasibility | | FEASIBLE — <lý do> |
| Source reference | | <FR-/BR-/AC-/NFR-...>: <trích ngắn><br><ID>: <trích ngắn> |
| Interfaces | | <IF-... hoặc T.B.D> |

⚠️ Not yet confirmed (Q1): <nếu có số liệu/giả định chưa chốt — ASSUMPTION A-nnn + mã Q-code trong QA Log>

Business Rule: <nếu có>

#### 3.2.1.2 Alternate Scenario
None. <lý do không có biến thể hợp lệ nào>

#### 3.2.1.3 Edge Scenario
None. <lý do>

#### 3.2.1.4 Exception Scenario
None. <lý do — phải nêu đã rà SW → State → External → HW>

# 4 Non-functional Requirements
<Section 4 do skill SWE1_Non-functional_Analysis viết. Chưa phân tích.>

## 4.1 Performance Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.2 Reliability & Availability Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.3 Security & Privacy Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.4 Usability & Accessibility Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.5 Resource Constraints Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

## 4.6 Maintainability & Portability Requirements
Chưa phân tích — chờ skill SWE1_Non-functional_Analysis.

# 5 Operating environment impact analysis
<Section 5 do skill SWE1_Environment_Impact_Analysis viết. Chưa phân tích.>

## 5.1 Hardware Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.2 Operating System Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.3 Communication Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

## 5.4 Memory / Storage Impact
Chưa phân tích — chờ skill SWE1_Environment_Impact_Analysis.

# 6 Traceability
<Bản tạm do skill này điền ở Step 4; umbrella tổng hợp toàn cục.>

| Source ID | Covered by |
| --- | --- |
| <FR-...> | <LD_<Feature>_UC_001_SC_MAIN_001, ...> |
| <FR-... (P2)> | Deferred (P2) — <lý do> |
