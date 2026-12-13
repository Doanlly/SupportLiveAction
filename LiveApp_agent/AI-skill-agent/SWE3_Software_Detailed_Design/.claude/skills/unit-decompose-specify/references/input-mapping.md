# Input Mapping — Guideline giả định vs tài liệu thật của LiveApp

Guideline Step 1–3 (`guideline-steps-1-3.md`) được viết theo cấu trúc SAD/SRS tổng quát. Tài liệu thật do hai agent trước sinh ra
(`SWE1_Requirements_Analysis`, `SWE2_Architecture_Design_Generator`) có heading cụ thể dưới đây. **Tìm section theo NỘI DUNG, không theo số mục** —
function khác có thể lệch số mục.

Đã đối chiếu với `docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md` và `docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md` (mẫu LD, 2026-12).

## SWE.2 SAD (`docs/SWE.2/LD_SWE2_SAD_<Function>.md`)

| Guideline giả định | Thực tế | Ghi chú |
|---|---|---|
| Component Description | `2 Static Architecture → 2.2 Component Descriptions → 2.2.1 MAIN Components → 2.2.1.n <Name>` | Mỗi component một sub-heading với bảng `Component ID / Layer / Type / Package` + `Description` + `Responsibilities`. Component ID dạng `CMP-MATCH`, `CMP-LIVE-GUARD` (có gạch ngang). **Layer** ∈ UI / Presentation / Domain / Data / Platform. |
| Component ngoài scope | `2.2.2 RELATED Components` | Bảng `Component Name / Component ID / Layer / Role / Related Use Cases` — dùng làm **External** (Layer `—`) trong T-CLS / T-SEQ khi UseCase tương tác trực tiếp (vd `LiveEngine`, `SpeechRecognizer`, `Vibrator`). |
| Quan hệ component | `2.3 Component Relationships` | Cột `Relationship Type` (Presentation Dependency / Flow Subscription / UseCase Dependency / Repository Dependency / Platform API Dependency / Callback Dependency) — nguồn hợp lệ cho quan hệ trong T-CLS (AR-01). |
| Interface Definition | `2.4 Interface Definition` | Bảng `Package / Interface Specification (full Kotlin signature) / Provider / Consumer / Purpose / Origin`. **Origin** = `DESIGNED A-nnn` (agent SWE.2 tự thiết kế) hoặc `ANDROID` (API framework thật). Nguồn **method/Flow** cho 3.x.6. |
| Kiểu dữ liệu giao diện | `2.4.1 Data Types & Contracts` | Bảng `Type / Fields (name: Type) / Used by` — nguồn field cho 3.x.3 (Origin `Source-Entity`/`Aggregate`/`SWE.3-Defined` tuỳ khớp SRS §7.1) và §5 draft. |
| Use Case / Scenario ↔ Components | `3 Dynamic Architecture → 3.1 Scenario Realization → 3.1.x <UseCase>` rồi `#### 3.1.x.y Main/Alternate/Edge/Exception Scenario → ##### <Scenario name> → ###### Scenario-Components mapping` | Dòng `**Usecase ID:**`, `**Scenario ID:**`, `**Sequence ID:**` (vd `LD_LiveGuardian_UC_001_SQ_001`); marker `<!-- MATRIX: <Scenario_ID> -->` đánh dấu bảng mapping (khi chưa hoàn thiện: `*To be completed.*`). Bảng có **1 cột / component** — step của target component nằm ở cột mang tên nó; mỗi cell ghi hành động + dòng `*Interface: ...*`. Hàng `Input State` / `→ Output State` cho trạng thái. |
| Sequence SWE.2 | `###### Sequence (T-SEQ)` ngay dưới mapping | Khối T-SEQ của SAD (`#### Sequence: <SQ_ID> — ...`) — nguồn trình tự cấp component; SWE.3 viết lại ở mức unit. |
| Software Modes / Concurrency | `3.2 Software Modes`, `3.3 Concurrency Model`, `3.4 Resource Usage` | Nguồn cho dispatcher/thread (3.x.6 pre-conditions, 3.x.4 shared data) và ngân sách thời gian. |

> Nếu SAD thiếu một bảng (`*To be completed.*`, `None defined`) — KHÔNG dừng: thiết kế phần thiếu từ SRS, ghi ASSUMPTION vào QA Log, và nêu trong báo cáo.

## SWE.1 SRS (`docs/SWE.1/LD_SWE1_<Function>_SRS.md`)

| Guideline giả định | Thực tế | Ghi chú |
|---|---|---|
| Use Case | `3 Functional Requirements → 3.x <Feature> → 3.x.y <Use case name>` | Dòng `ID: <UC_ID>` (vd `LD_LiveGuardian_UC_001`) + `Description:` ngay dưới heading; mã FR/NFR/BR nguồn nằm trong ngoặc cuối Description. |
| Scenario | Bảng dọc `| Field | Sub-field | Content |` dưới heading `#### <tên scenario>` | Field: `ID`, `Given`, `When`, `Then`, `Input Data`, `Output Data`, `Dependency`. Scenario ID `<UC_ID>_SC_(MAIN\|ALTERNATE\|EDGE\|EXCEPTION)_nnn`. **Loại scenario lấy theo token trong ID, không theo heading.** Chỉ chặn khi `Then = T.B.D`. |
| Điều kiện dùng chung | `3.1 Condition Definitions` | Nguồn tốt cho Internal State và Range của Signal (vd phiên `LIVE`, Live Mode offline). |
| Ngưỡng đo được | Acceptance Criteria / NFR trong Description (vd 300 ms p95, 10 s) | Nguồn Range/Condition của Signal draft §5 và pre/post-conditions 3.x.6. |

## Nguồn gốc SRS v1.0 (workspace root, tiếng Việt)

Chỉ đọc khi cần trace sâu hơn mã trong ngoặc: §4 Yêu cầu chức năng (FR-LIVE-xxx, FR-PRE-xxx...), §5 giao diện (5.1 danh sách màn hình S01–S14, 5.2 máy trạng thái phiên),
§7 mô hình dữ liệu (7.1 bảng/entity — nguồn `Source-Entity`), Phụ lục E (module, Edge Function, ASR). Không copy nguyên văn sang SDD — chỉ trích mã tham chiếu.

## Lưu ý trace

- `SWE.2 Sequence` trong Component Responsibility List = giá trị `**Sequence ID:**` của block mapping (vd `LD_LiveGuardian_UC_001_SQ_001`).
- Cột `SWE.1 Reference` (§2.2/§3) = Use Case ID nguyên văn; không viết tắt.
- Mã FR/BR/NFR đặt trong Responsibility/Algorithm/Note làm bằng chứng trace; không thay cho UC/Scenario ID.
