# SWE.1 SRS Writing Guideline — LiveApp (v1.0)

> Quy tắc để biến **SRS nguồn** (ISO 29148: FR/NFR/BR/AC) thành **SWE.1 SRS** dạng Use Case → Scenario (Given/When/Then) mà SWE.2 / SWE.3 đọc được bằng máy lẫn bằng người.
> Đọc trước: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`. Kiểm bằng `tools/check_srs.py`.

## 0. SWE.1 khác SRS nguồn ở đâu

| SRS nguồn (v1.0) | SWE.1 SRS (đầu ra) |
|---|---|
| Câu yêu cầu `FR-LIVE-006` + `AC-LIVE-006` (1 gạch đầu dòng) | **Use Case** có **Scenario** MAIN/ALTERNATE/EDGE/EXCEPTION, mỗi scenario là 1 bảng Field/Subfield/Content đầy đủ Input/Output |
| Gom theo nhóm FR-xxx | Gom theo **Function → Feature → UC → Scenario** (xem `SWE1_Function_Registry.md`) |
| Tiêu chí nghiệm thu rải rác | `Acceptance Criteria` đo được ngay trong từng scenario |
| Pháp lý/chính sách là phần phân tích | Chỉ giữ dưới dạng **ràng buộc quan sát được** (câu bắt buộc, ngưỡng, mức severity); lý giải pháp lý ở lại SRS nguồn, SWE.1 chỉ **trích mã tham chiếu** |
| Mermaid/ảnh | **Không** — dùng bảng T-STM / bảng thực thể (TEXT-ONLY) |

SWE.1 mô tả **hành vi nhìn từ ngoài** của phần mềm (trigger → kết quả quan sát được). Không mô tả class, thuật toán nội bộ, hay tên hàm — đó là SWE.2/SWE.3.

## 1. Cấu trúc tài liệu (mỗi Function = 1 file `LD_SWE1_<Function>_SRS.md`)

```
# LD  /  Software Requirement Specification — <Function>
Version, Record of change, # Table of Contents (update_toc.py)
# 1 Introduction            1.1 Purpose · 1.2 Scope · 1.3 Definitions · 1.4 References · 1.5 Overview
# 2 System Context          2.1 SW Context (bảng Entity + bảng Interface) · 2.2 SW Boundary (In/Out of Scope) · 2.3 Operating Modes (T-STM)
# 3 Functional Requirements 3.1 Condition definition · 3.x Feature → 3.x.y UC → 3.x.y.1..4 Main/Alternate/Edge/Exception → 3.x.y.z.k <Scenario>
# 4 Non-functional Requirements   4.1 Performance · 4.2 Reliability & Availability · 4.3 Security & Privacy · 4.4 Usability & Accessibility · 4.5 Resource Constraints (battery/thermal/memory) · 4.6 Maintainability & Portability
# 5 Operating environment impact analysis   5.1 Hardware · 5.2 Operating System · 5.3 Communication · 5.4 Memory / Storage
# 6 Traceability            bảng Source ID → Covered by (kể cả mục Deferred / Out of scope)
```
Đánh số heading đúng như trên: SWE.2/SWE.3 tìm theo `3.x.y` (UC) và `3.x.y.z` (loại scenario). Mẫu đầy đủ: `template/LD_SWE1_[Function_Name]_SRS_Template.md`; ví dụ đã qua checker: `sample/LD_SWE1_LiveGuardian_SRS.md`.

### 1.1 Section 2 (System Context) — TEXT-ONLY
- 2.1: bảng **Entity** (Entity ID `EXT-…`, Entity, Type Actor/Hardware/Internal service/External service/Data store, Interaction) + bảng **Interface** (Interface ID `IF-…`, Direction, Data, Description). Thay hoàn toàn "SW Context Diagram".
- 2.2: **In Scope / Out of Scope** — mỗi gạch đầu dòng trích mã nguồn (FR-/BR-/C-). Mọi FR `Won't` (vd FR-PAY-003) và ràng buộc C-1..C-4 liên quan phải xuất hiện ở đây hoặc ở scenario.
- 2.3: bảng **T-STM** các chế độ/trạng thái phiên liên quan (trích SRS nguồn §5.2 — không chép mermaid). Chọn tập con trạng thái mà function hoạt động.
- Section 2 và 3.1 dùng chung giữa các file: sinh từ `docs/SWE.1/_work/common_blocks.md` rồi dán nguyên (self-contained), `check_srs.py` không kiểm trùng nhưng review phải kiểm đồng bộ.

## 2. ID

| Đối tượng | Mẫu | Ví dụ |
|---|---|---|
| Feature prefix | CamelCase, không dấu cách, duy nhất toàn dự án | `GuardianAlert`, `Teleprompter` |
| Use Case | `LD_<Feature>_UC_<nnn>` | `LD_GuardianAlert_UC_001` |
| Scenario | `LD_<Feature>_UC_<nnn>_SC_<MAIN\|ALTERNATE\|EDGE\|EXCEPTION>_<nnn>` | `LD_GuardianAlert_UC_001_SC_MAIN_001` |
| NFR | `LD_NFR_<CATEGORY>_<nnn>` (CATEGORY: PERFORMANCE, RELIABILITY, SECURITY, PRIVACY, USABILITY, ACCESSIBILITY, RESOURCE, MAINTAINABILITY) | `LD_NFR_PERFORMANCE_001` |
| Entity / Interface | `EXT-…` / `IF-…` | `EXT-MIC`, `IF-ASR-TEXT` |
| Câu hỏi mở | `Q<n>` (trong SRS) + chi tiết ở QA Log | `Q1` |
| Giả định của agent | `A-<nnn>` (QA Log) | `A-001` |

- Số UC tăng liên tục theo thứ tự tài liệu **trong 1 Feature**; số scenario tăng liên tục **trong 1 loại của 1 UC**. Khi bỏ scenario: ghi `Retired ID: <id> (not reused)` ngay dưới UC, **không dùng lại số**, nhưng renumber để không còn lỗ hổng khi chưa phát hành (chọn một cách và ghi vào Record of change).
- ID không bao giờ chứa tên màn hình/biến thể; đổi tên feature = đổi toàn bộ ID (hiếm; ghi vào Record of change).

## 3. Quy tắc Use Case

1. **1 UC = 1 mục tiêu của người dùng/hệ thống** (goal). Trigger khác nhau cùng mục tiêu → cùng UC nhưng scenario riêng.
2. **≤ 13 scenario/UC** (cảnh báo `W-UC-SIZE`): vượt thì tách UC hoặc Feature (ghi lý do ở Record of change).
3. Mỗi UC có dòng `ID: <UC_ID><br>` và `Description: The SW shall …` ngay dưới heading (SWE.3 đọc 2 dòng này).
4. Tên heading UC: `<Feature> – <Tên UC>` (dấu gạch en); không lặp tên Feature thừa trong tên UC.
5. Mỗi UC có đủ 4 heading loại scenario `Main / Alternate / Edge / Exception`; loại không có scenario ghi **`None. <lý do ngắn>`** (không để trống).

## 4. Phân loại scenario (tiêu chí bắt buộc)

| Loại | Dùng khi | Không dùng khi |
|---|---|---|
| **MAIN** | Luồng thành công chính đạt mục tiêu UC với một trigger riêng | — |
| **ALTERNATE** | Biến thể **hợp lệ và thành công**: trigger/đường đi/trạng thái đầu khác, kết quả vẫn thành công hoặc là hành vi nghiệp vụ bình thường (vd: bỏ qua báo lặp, chế độ Free khác Pro) | Lỗi/từ chối → EXCEPTION |
| **EDGE** | Điều kiện biên **hợp lệ**: ngưỡng, giới hạn số lượng, thời gian chạm mốc, giá trị lớn nhất/nhỏ nhất, cụm 1 âm tiết, đúng 3 giây… | Lỗi thật → EXCEPTION |
| **EXCEPTION** | Lỗi/từ chối **thật sự**: thiếu quyền micro, mất mạng, ASR lỗi, vượt quota, dữ liệu sai schema, token hết hạn, hết pin | Thao tác hợp lệ nhưng ít gặp (đó là ALTERNATE/EDGE) |

Quy tắc phụ:
- **Nhiều cơ chế cùng hành động logic và cùng Then → gộp một scenario (OR); cơ chế có tiền điều kiện môi trường riêng (tai nghe/remote BT đã ghép, phím âm lượng khi bật tùy chọn) → tách.** Quy tắc chi tiết của skill `SWE1_Functional_Analysis` (Scenario Separation Rule, Multiple Peer Main, Cross-UC Merge) là chuẩn khi mâu thuẫn với mục này.
- Một thao tác hợp lệ bị từ chối chỉ vì điều kiện ngoại cảnh (offline, hết quota) là EXCEPTION; thao tác hợp lệ bị bỏ qua có chủ đích theo luật nghiệp vụ (cùng từ cấm trong 10 giây) là ALTERNATE.
- **Điều khiển bị vô hiệu (disabled) không thể được bấm** → đừng viết scenario "bấm nút đang disabled"; viết scenario của **sự kiện làm nút bị vô hiệu** (và Output nêu trạng thái disabled).
- Mỗi chuyển trạng thái quan trọng (active → inactive) phải được nêu ở scenario gây ra nó.
- Khi một hành vi vừa thuộc 2 UC: viết ở UC sở hữu mục tiêu, UC kia **tham chiếu bằng đầy đủ ID** trong `Dependency` (không sao chép scenario).

## 5. Bảng scenario — định nghĩa từng dòng

Header cố định: `| Field | Subfield | Content |`. Dòng tiếp theo của cùng Field để trống cột Field.

| Field / Subfield | Quy tắc |
|---|---|
| `ID` | Đúng mẫu §2; khớp UC và loại heading chứa nó (checker `E-SC-ID`) |
| `Type` | `Functional` |
| `Product Variant` | `Common` \| `Free` \| `Pro` (thay "biến thể xe"; gói theo SRS nguồn BR-003) |
| `Status` | `Draft` → `Reviewed` → `Approved` |
| `Description / Given` | **Chỉ tiền điều kiện (trạng thái)**, nối bằng `<br>AND `. Ưu tiên dùng Condition của §3.1 (đúng nguyên văn). **Không lặp trigger** của When (checker `W-GWT-DUP`) |
| `Description / When` | **Đúng 1 trigger** (sự kiện người dùng hoặc hệ thống phát hiện). Dạng "The user …" / "The system detects/receives …" |
| `Description / Then` | Mỗi kết quả quan sát được 1 dòng "The SW shall …". **Không bao giờ `T.B.D`** (`E-THEN`) |
| `Input Data / State` | Trạng thái phần mềm trước trigger (giá trị cụ thể, vd `Session state = LIVE`) |
| `Input Data / Audio` | Micro/ASR đầu vào, audio focus, âm lượng — `Any` nếu không liên quan |
| `Input Data / UI` | Màn hình/thành phần đang hiển thị — `Any` nếu không liên quan |
| `Input Data / Data` | Dữ liệu liên quan (mức severity, độ dài kịch bản, quota còn lại…) |
| `Output Data / State|Audio|UI|Data` | **Giá trị kết quả**, không viết `Unchanged` nếu scenario làm thay đổi giá trị đó; `Unchanged` chỉ khi thật sự không đổi. MAIN mà cả 4 ô đều `Unchanged` bị cảnh báo. Rung/âm "Ting"/banner: ghi ở `UI` (rung) hoặc `Audio` (âm báo) |
| `Acceptance Criteria` | Danh sách đánh số; mỗi mục: `shall` + **con số + đơn vị** + điều kiện đo. Số liệu chưa chốt ghi giá trị giả định + gắn `Q-code` (xem §8). Số liệu lấy từ SRS nguồn phải khớp tuyệt đối |
| `Verification` | `Test` \| `Analysis` \| `Inspection` \| `Demonstration` (NFR cảm quan/soak → Demonstration) |
| `Dependency` | ID scenario/NFR đầy đủ mà scenario này phụ thuộc, hoặc `None`. Ngữ pháp mở rộng, tương thích ngược, do skill `SWE1_Dependency_Analysis` dùng: thêm loại phụ thuộc, trích nguyên văn mệnh đề Given liên quan, NFR liên quan, và `GAP Q-xxx` khi chưa có scenario nguồn (xem skill đó) |
| `Priority` | `Critical` (an toàn/tuân thủ/lõi Live) \| `High` \| `Medium` \| `Low` |
| `Operating mode` | `Normal` \| `Degraded` \| `Offline` \| `Recovery` (theo §2.3) |
| `Technical Feasibility` | `FEASIBLE — <lý do>` \| `UNKNOWN — <điều chưa biết + Q-code>` \| `INFEASIBLE — <lý do>`. Dùng kiến thức nền Android/Kotlin; ràng buộc đã biết: FGS micro chỉ start ở foreground (C-3), ASR on-device không bảo đảm mọi máy |
| `Source reference` | **Bắt buộc ≥1 mã nguồn** (`FR-/NFR-/BR-/AC-/C-/S..`) + trích ngắn nội dung (thay "SYS.2 reference"). Không bịa mã. Hành vi do agent suy ra phải ghi `ASSUMPTION A-nnn` |
| `Interfaces` | Danh sách `IF-…` của §2.1 hoặc tên API ngoài quan sát được; `T.B.D` cho phép (cảnh báo, SWE.2 sẽ thiết kế) |

Ghi chú dưới bảng (không nằm trong bảng, theo thứ tự): `⚠️ Not yet confirmed (Qn): …` → `Business Rule: …` → `Retired ID: …`.

## 6. Viết Given / When / Then (lỗi hay gặp, rút từ các vòng review thật)

1. Given = trạng thái, When = sự kiện. Nếu Given và When cùng nói một điều → xóa khỏi Given.
2. Scenario "trạng thái tự đổi" (vd hết 3 giây, quota về 0, pin <30%) → When là **"hệ thống phát hiện …"** và Input State nêu giá trị **trước** khi đổi.
3. Khi một trigger có hai nhánh (vừa vào trạng thái, vừa đang ở trạng thái) → tách 2 scenario với Dependency trỏ scenario sinh ra trạng thái.
4. Output UI nêu **màu theo token** (`#DC2626`, `#FBBF24`, `#60A5FA`), thời lượng (3 s/5 s), tần số nháy (≤3 Hz) đúng như SRS nguồn §4.8/§6 — SWE.3 dùng các số này làm hằng số.
5. Không viết tên class, hàm, thư viện nội bộ trong When/Then (được phép nêu API nền tảng khi nó là *điều kiện môi trường*, vd "audio focus bị mất").
6. Một Then không chứa hơn 1 hành vi độc lập nếu hành vi đó có trigger riêng — tách scenario.
7. **Ngôn ngữ**: câu chuẩn tắc (Description của UC, Given/When/Then, Acceptance Criteria, NFR, tên Condition ở §3.1) viết **tiếng Anh** dạng `The SW shall …` / `The system detects …`; diễn giải (Section 1, 2, mô tả feature, ghi chú `⚠️`, `Business Rule`, lý do `None.`, cột trích `Source reference`) viết **tiếng Việt**; chuỗi UI, từ cấm, câu bắt buộc trích **nguyên văn tiếng Việt** từ SRS nguồn trong dấu nháy kép. Không trộn Việt–Anh trong cùng một mệnh đề Given/When/Then.

## 7. NFR và Section 5

- **Mỗi NFR nguồn (NFR-xxx)** thành ≥1 block 2 cột `| ID | LD_NFR_… |` (mẫu trong template); phát biểu `The SW shall … <số liệu> … measured by …`; `Acceptance Criteria` đo được; `Source reference` = mã NFR nguồn. NFR dùng chung nhiều function: viết ở function sở hữu, function khác trích trong `Dependency`.
- Mục NFR không có yêu cầu: `No applicable requirement for this function was identified.` (không để trống).
- **Section 5** (tác động lên môi trường vận hành) cho từng tài nguyên mà scenario thật sự dùng: 5.1 Hardware (Microphone, Speaker/Headset BT, Vibration Motor, Screen, Battery), 5.2 OS (Foreground Service microphone, Audio Focus, Power/Doze/OEM kill, Thermal), 5.3 Communication (HTTPS tới Supabase, Bluetooth media keys), 5.4 Memory/Storage (RAM index, Room/SQLite, model ASR ≥500 MB, EncryptedSharedPreferences). Mỗi block bảng `| Field | Value |` với `Requirement ID` (liệt kê scenario ID, ngăn nhóm MAIN/khác bằng `<hr>`), `Impact Type` (Usage/Constraint), `Impact Description`, `Severity` (Low/Medium/High), `Risk`.

## 8. Câu hỏi mở (Q-code) và giả định

- Khi dữ kiện thiếu: **không dừng**. Chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + `Q<n>` trong QA Log (`/qa-log`), dán `⚠️ Not yet confirmed (Qn)` dưới scenario. Chỉ hỏi chủ dự án khi là **quyết định sản phẩm** (các câu của SRS nguồn Phụ lục D đã chốt hoặc có mặc định — `_COMMON/LIVEAPP_PROFILE.md` §3A; chỉ quyết định sản phẩm MỚI mới ghi `T.B.D`) — những câu đó giữ trạng thái `T.B.D` trong QA Log và *không chặn* viết SRS.
- Đánh số Q liên tục trong 1 file SRS; không tái sử dụng khi đã đóng (ghi `Closed` ở QA Log).
- Không bịa số liệu pháp lý/chính sách sàn: chỉ trích mã `R1…R5`/`[n]`/`FR-`/`BR-` của SRS nguồn; nếu cần thông tin chưa có → `UNKNOWN` + Q-code.

## 9. Phủ (coverage) và truy vết

- **Mọi** ID thuộc loại FR (MVP), NFR, BR, AC, C của SRS nguồn phải được trích trong ≥1 `Source reference` hoặc mục §6 Traceability (kèm lý do nếu `Deferred (P2/P3)` / `Out of scope` / `Prohibition`). `tools/build_traceability.py check` kiểm điều này (UNCOVERED = lỗi).
- FR `Won't` (vd FR-PAY-003) là **ràng buộc cấm**: viết thành scenario EXCEPTION/Inspection ("không có điều hướng VietQR trong app") hoặc nêu ở 2.2 Out of Scope + §6.
- FR `P2`/`P3` không viết scenario; liệt kê ở §6 là `Deferred (P2)`/`Deferred (P3)`. FR hỗn hợp (vd FR-LIVE-017: "NÊN, P2; MVP có bản rút gọn không chấm điểm") chỉ viết phần MVP, phần còn lại `Deferred`.
- BG/RK/A (mục tiêu kinh doanh, rủi ro, giả định) là thông tin; trích khi liên quan nhưng không bắt buộc phủ.

## 10. Quy trình self-review trước khi bàn giao 1 file SRS

1. `py -3 -I tools/update_toc.py <file>`
2. `py -3 -I tools/check_srs.py <file>` → 0 lỗi; xử lý hết cảnh báo hoặc ghi lý do.
3. `py -3 -I tools/build_traceability.py check …` → không UNCOVERED cho các ID thuộc function này.
4. Rà loại scenario (§4), Given/When (§6.1–6.3), Output ≠ `Unchanged` (§5), AC có số + đơn vị.
5. Grep không còn ` ```mermaid|```plantuml|!\[` (TEXT-ONLY).
6. Cập nhật Record of change + QA Log + đồng bộ Section 2/3.1 với các SRS khác.
