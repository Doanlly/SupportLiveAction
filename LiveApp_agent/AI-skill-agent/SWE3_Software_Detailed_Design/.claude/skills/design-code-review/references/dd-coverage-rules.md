# DD Coverage Rules — SWE.2/SWE.1 ↔ SWE.3 (mode `dd`)

> Quy tắc scope và cách build coverage matrix. "Vắt kiệt SWE.2" áp dụng theo scope dưới đây —
> KHÔNG áp dụng nguyên văn cho RELATED components (SDD không re-specify thành phần bên ngoài).
> Mọi sơ đồ trong SDD là **bảng text** (T-CLS / T-SEQ / T-STM, DIAGRAM_MODE=text); không có file hình/.puml để đối chiếu.

## 1. Scope coverage SWE.2 → SWE.3

Heading SAD theo cấu trúc thực tế (`docs/SWE.2/LD_SWE2_SAD_<Function>.md`). Heading có thể lệch nhẹ giữa các SAD —
match theo ngữ nghĩa, ghi heading thật vào matrix.

| # | Nguồn SWE.2 (SAD) | Element đếm được | Phải có mặt trong SDD tại | Mức | Severity khi MISSING |
|---|---|---|---|---|---|
| 1 | §2.2.1 MAIN Components | từng component/sub-block được allocate cho component đang thiết kế | §2.2 Unit Summary / §2.3 Non-Unit | 100% | Critical |
| 2 | §2.2.2 RELATED Components | chỉ component MAIN tương tác với (thấy ở §2.4 / §3.1 SAD) | external participant `[ext]` trong §3.x.6 và/hoặc T-SEQ §4 | 100% trong phạm vi tương tác | Major |
| 3 | Relationship (SAD §2.3 nếu có, hoặc quan hệ suy từ §2.4/§3.1) có đầu MAIN | từng relationship | §2.1 T-CLS (bảng Relationships) + §3.x.6 | 100% | Critical |
| 4 | §2.4 Interface Definition | từng method/Flow/signal MAIN provide hoặc consume (từng dòng bảng) | §3.x.6 Interface Specification + §5 Data Dictionary (range/enum) | 100%, từng dòng | Critical |
| 5 | §3.1 Scenario Realization | từng scenario con (MAIN/ALTERNATE/EDGE/EXCEPTION) | §4: một T-SEQ cho mỗi scenario, ghi `(Scenario: <SC_ID>)`; mapping 1-1 với Sequence ID SWE.2 (`..._SQ_nnn`) | 100% | Critical |
| 6 | §3.2 Software Modes (nếu có) | từng mode/transition liên quan MAIN | §3.x.7 T-STM / §3.x.2 Internal State / §4 | 100% | Major |
| 7 | §3.3 Concurrency Model (nếu có) | từng quy tắc luồng/dispatcher | §3.x.4 Shared Data + §2.3 (dispatcher/executor element) + Pre-conditions §3.x.6 (thread/dispatcher của method) | 100% | Major |
| 8 | §3.4 Resource Usage / NFR budget (vd 300 ms, NFR-PERF-001) | từng ràng buộc áp lên MAIN | §3 (unit chịu ràng buộc) hoặc §1.5/§2 ghi chú | 100% | Minor |
| 9 | §1 Introduction, định nghĩa/viết tắt | thuật ngữ SDD có dùng | §1.3 Definitions | chỉ thuật ngữ có dùng | Minor |

Quy tắc chung:
- **Granularity**: đơn vị nhỏ nhất đếm được (một dòng bảng interface, một scenario con, một relationship), không đếm theo section lớn.
- Mỗi element: `COVERED (§x.y SDD)` / `PARTIAL` (có mặt nhưng mất thông tin: signal mất range, scenario có T-SEQ nhưng thiếu alt flow) / `MISSING`.
  PARTIAL lấy severity của hàng, hạ 1 bậc nếu thông tin mất là phụ (ghi lý do hạ).
- SAD ghi `T.B.D` → element vẫn vào matrix, kết quả `N/A (T.B.D at source)` — surface, không tính MISSING, không tự điền.
- SAD thiếu một mục (không có §3.3...) → dòng matrix ghi `N/A (không có ở SAD)`.

## 2. Reverse trace SWE.3 → SWE.2/SWE.1

Mỗi element SDD phải thuộc đúng một diện:

**(a) Trace được về nguồn** — bắt buộc với:
- Mọi external interface/participant `[ext]` trong §3.x.6/§4 → SAD §2.4/§2.2.2 (hoặc SRS §7/Phụ lục E cho Room/Edge Function).
- Mọi use case §4 → SAD §3.1 (Sequence ID) và/hoặc SRS use case.
- Mọi signal/data §5 → SAD §2.4 hoặc SRS Acceptance Criteria / BR / NFR.
- Mọi mode/state cấp component → SAD §3.2 / SRS §5.2.

**(b) Design decision hợp lệ của SWE.3** (không cần nguồn SWE.2 nhưng phải phục vụ ít nhất một element diện (a)):
- Unit decomposition (§2.2), non-unit (§2.3), internal state (§3.x.2), data structure nội bộ (§3.x.3), private method, bước algorithm nội bộ (§3.x.5).
- Phần UI/interface do agent **tự thiết kế** (không có spec khách hàng) — hợp lệ NẾU có dòng `A-nnn` trong QA Log
  (`docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`) với nhãn `ASSUMPTION`. Không có dòng QA → coi là diện (c).
- Lựa chọn `OPTIMISTIC` của item (`item_interaction`) — nguồn là quyết định của user ở HITL PHASE_B, ghi ở Note của T-SEQ
  "Interaction of <Screen> <Item> = OPTIMISTIC (user choice)".

**(c) Không thuộc (a) và (b)** → finding `ReverseTrace` (bịa/thừa):
- External API/Flow không có trong SAD §2.4 → Critical; use case/scenario không nguồn → Critical.
- Signal/range tự đặt không nguồn và không có `A-nnn` → Major.
- Element diện (b) không phục vụ element (a) nào (unit mồ côi) → Major.
- Nội dung vi phạm ràng buộc SRS (lưu âm thanh, gọi AI từ client, bịa chính sách pháp lý) → Critical.

## 3. Đối chiếu SWE.1 (xác nhận lại, không thay PHASE_C)

- §5 range/unit/enum vs SRS Acceptance Criteria — lệch → Critical.
- Mỗi SRS use case thuộc scope component có mặt trong §4 (qua mapping SAD §3.1) và đủ 4 loại scenario theo
  `scenario-types.md` (loại nào SRS không có thì phải có `A-nnn` giải thích) — thiếu → Critical.

## 4. Đối chiếu hành vi UI (SRS S01–S14)

LiveApp **không có** tài liệu thao tác màn hình của khách hàng. Nguồn hành vi UI = SRS §5.1 (S01–S14) + scenario `When/Then` + bảng item PHASE_B
(`dynamic-design/references/ui-behaviour-rules.md`). Scope = các màn hình mà UC của component chạm tới; element đếm được là **một item × một điều kiện**.

| # | Element | Phải có mặt trong SDD tại | Severity khi MISSING / sai |
|---|---|---|---|
| U1 | Màn hình (Screen S01–S14) mà UC tương tác | §2.3 Screen element (Notes ghi mã S..) + Note `S..` ở dòng user action của T-SEQ | Major |
| U2 | Mỗi `When` của scenario là thao tác người dùng | dòng `User → Screen` + `Screen → ViewModel.onEvent/onXxx` | Major |
| U3 | Mỗi `Then` có hiển thị (UiState/UiEffect, giá trị miền như màu/độ dài rung từ SRS) | dòng `ViewModel → Screen` (UiState/UiEffect) + dòng self render của Screen có Note giá trị miền | Major (thiếu giá trị miền → Minor) |
| U4 | Điều kiện Active/Inactive, trạng thái phiên (SRS §5.2) | nhánh `alt`/`opt` hoặc scenario Alt/Edge/Exc | Major |
| U5 | Điều hướng giữa màn hình | `UiEffect.Navigate(<Route>)` + Note màn hình đích | Major |
| U6 | Thông điệp lỗi/trạng thái hiển thị cho người dùng (tiếng Việt, KT-18) | `UiEffect.ShowError`/UiState field + Note | Minor |

Quy tắc:
- Item/điều kiện không thuộc UC nào trong scope → `OUT-OF-SCOPE (no SWE.1 scenario)` trong matrix (không phải MISSING).
- SRS nguồn / SWE.1 / SDD nói khác nhau về cùng hành vi → finding `SpecConflict` (Major) nêu cả các nguồn; KHÔNG tự chọn bên đúng.
- User action/control trên T-SEQ không có nguồn ở SRS/scenario → `ReverseTrace` (Major) trừ khi có `A-nnn` ASSUMPTION hoặc user đã quyết `UI-only behavior` ở PHASE_B.
- Dòng Screen trong T-SEQ phải là bản dịch "code mapping" theo `dynamic-design/references/code-mapping-rules.md`: `onEvent/onXxx`, `uiState: <X>UiState`, `send(UiEffect.…)`. Lệch → Minor (Major nếu che mất một `Then`).
- Flow request–confirm (`interaction-policy` §3): mọi T-SEQ có item gửi request phải khớp `item_interaction` (mặc định `CONFIRMED`: UiState chỉ đổi sau kết quả UseCase;
  `OPTIMISTIC`: có dòng cập nhật UiState tức thì + nhánh rollback khi Failure). Lệch map hoặc lệch giữa các T-SEQ → Major. Nhánh `Failure` không đổi UiState miền, chỉ phát `UiEffect` báo lỗi (AR-07).
- Thiết kế UI không có file Compose thật (`SWE3_Screen_Generator` chưa chạy): chấp nhận tên Screen/tham số ở trạng thái `NEW`; ghi nhận trong report, không phải finding.

## 5. Format Coverage Matrix trong report

```markdown
### Matrix 1 — SWE.2 → SWE.3
| # | SWE.2 element (heading + tên) | Loại | SWE.3 vị trí | Kết quả | Finding |
### Matrix 2 — SWE.3 → nguồn
| # | SWE.3 element (§ + tên) | Diện (a/b/c) | Nguồn (hoặc A-nnn) | Kết quả | Finding |
### Matrix 3 — Hành vi UI (SRS S01–S14 / scenario) → SWE.3
| # | Screen + Item | Nguồn (FR/AC/Scenario) + điều kiện | Hành động / hiển thị | SWE.3 vị trí (§2.3 / T-SEQ:#) | Kết quả | Finding |
```

Cả 3 matrix phải **đủ mọi element** — không sample, không "các mục còn lại tương tự".
