> **Tài liệu tự chứa** — quy tắc ID của SDD LiveApp (`LD`) SWE.3. Bản sao giống hệt nằm ở 4 skill
> (unit-decompose-specify, dynamic-design, finalize-design, code-construct) — sửa thì sửa cả bốn.

# LD_SWE3_SDD_ID_Rule

## 1. Unit ID

Format: `[Component_ID]_UT_[uid]`

| # | Field | Meaning | Rule |
| --- | --- | --- | --- |
| 1 | Component_ID | ID của component SWE.2 sở hữu unit | Đúng Component ID trong SAD (`CMP-MATCH`, `CMP-LIVE`, `CMP-ASR`, `CMP-DICT`, `CMP-SYNC`, `CMP-BILL`, `CMP-UI`, `CMP-CORE`...). **Chuẩn hóa `-` → `_`** trong Unit ID (`CMP-MATCH` → `CMP_MATCH`); cột "SWE.2 Reference" vẫn ghi nguyên văn `CMP-MATCH` |
| 2 | UT | Hằng cho Unit | - |
| 3 | uid | Số thứ tự 3 chữ số trong cùng component, từ 001 | Duy nhất trong component |

Ví dụ: `CMP_MATCH_UT_001`, `CMP_LIVE_UT_003`.

## 2. Method ID

Format: `[Unit_ID]_MT_[uid]` — Unit_ID đúng nguyên văn; uid 3 chữ số từ 001, duy nhất trong unit.
Ví dụ: `CMP_MATCH_UT_001_MT_001`. Mọi hàm của file unit (kể cả private) có đúng 1 Method ID.

## 3. Sequence ID

Format: `SEQ_[UC_ID]_[Type]_[FlowName]_DD`

| # | Field | Rule |
| --- | --- | --- |
| 1 | UC_ID | **Nguyên văn** Use Case ID của SWE.1 (vd `LD_LiveGuardian_UC_001`), không rút gọn |
| 2 | Type | Đúng 1 trong 4: `Main` / `Alt` / `Edge` / `Exc` |
| 3 | FlowName | PascalCase ngắn (1–3 từ), vd `PartialHit`, `AllowlistSuppressed` |
| 4 | DD | Hằng đánh dấu sequence SWE.3, phân biệt với SQ của SWE.2 |

Ví dụ: `SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD`. Một Scenario ID = một SEQ ID = một khối T-SEQ.

## 4. Signal ID

Format: `SIG_[Component_Name]_[uid]` — Component_Name là tên miền ngắn (`Matcher`, `Live`, `Asr`, `Dict`, `Billing`),
uid 3 chữ số, duy nhất trong cả dự án. Ví dụ: `SIG_Matcher_001`.

## 5. ID phụ trợ (text mode)

| Loại | Format | Ví dụ |
| --- | --- | --- |
| Class Overview (T-CLS) | `CO_[Component]` (có thể thêm hậu tố nhóm) | `CO_matcher` |
| State Machine (T-STM) | `SM_[Unit_ID]` | `SM_CMP_LIVE_UT_002` |
| Quyết định tự thiết kế (QA Log) | `A-nnn` ASSUMPTION; `Q-nnn` câu hỏi chủ dự án (T.B.D) | `A-007` |
| Finding review | `RV-DD-###` / `RV-BL-###` / `RV-CD-###` | `RV-DD-012` |
