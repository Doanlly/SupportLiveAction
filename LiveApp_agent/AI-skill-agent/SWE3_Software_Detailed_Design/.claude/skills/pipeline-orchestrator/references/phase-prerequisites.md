# Phase Prerequisites (LiveApp, text mode)

Đường dẫn tính từ **workspace root** (thư mục chứa `docs/` và `src/`; mặc định `C:\AZ_Project\LiveApp`).
Không phase nào yêu cầu: screen-spec Excel, FW interface spec, `.aar`, SYS.2, Figma. Phần thiếu → agent tự thiết kế + ASSUMPTION (QA Log).

## PHASE_A — unit-decompose-specify

**Required Input:**
- SWE.1 SRS — `docs/SWE.1/LD_SWE1_<Function>_SRS.md` (use case, scenario Given/When/Then, Acceptance Criteria). Nguồn gốc của SRS: file SRS v1.0 (mã FR-/NFR-/BR-/AC-/C-).
- SWE.2 SAD — `docs/SWE.2/LD_SWE2_SAD_<Function>.md` (§2.2 Component Descriptions kèm Component ID `CMP-*`, §2.2.2 RELATED/EXT components, §2.4 Interface Definition,
  §3.1 Scenario Realization với `<!-- MATRIX: <Scenario_ID> -->`). Đọc toàn bộ ngay đầu phase.
- `_COMMON/LIVEAPP_PROFILE.md` (công nghệ, ràng buộc cứng, bố cục workspace).
- Target component = module Gradle + Component ID trong SAD. Không xác định được Component ID → dùng ID của SAD §2.2, hoặc hỏi user (chỉ câu này).
- `src/<module>/` (nếu đã có code) — chỉ để lập inventory dùng lại (Bước 2); KHÔNG bắt buộc, có thể rỗng.

**Prerequisite Phases:** None

**Prompt:**
> "Để bắt đầu PHASE_A, tôi cần xác nhận: (1) SRS `docs/SWE.1/LD_SWE1_*_SRS.md`, (2) SAD `docs/SWE.2/LD_SWE2_SAD_*.md`, (3) target component (module + Component ID).
> Giao diện UseCase/Repository mà SAD chưa nêu tôi sẽ tự thiết kế và ghi ASSUMPTION vào QA Log — không cần bạn cung cấp thêm tài liệu.
> Trước khi duyệt từng unit, tôi trình 1 class overview (T-CLS: UseCase + Repository + method draft) để bạn review cấu trúc tổng thể."

---

## PHASE_B — dynamic-design

**Required Input:**
- SDD (§2, §3 đã điền) — output PHASE_A
- SRS + SAD (đường dẫn trong front-matter `input_files`): scenario Given/When/Then nằm trong SRS; MATRIX mapping + Sequence Diagram ID (SQ) nằm trong SAD
- SAD sequence (T-SEQ của SWE.2, nằm trong SAD) — để cross-reference cột "Sequence Diagram (SWE2)"
- `src/<module>/` (nếu có) — nguồn tên cho các khối non-unit (Screen/ViewModel/Repository) khi code đã tồn tại; không có → tên là NEW (ASSUMPTION)
- Hành vi UI: SRS §5.1 (S01–S14), §5.2 và FR của màn hình — xem `ui-behaviour-rules.md`; không cần spec bổ sung

**Prerequisite Phases:** PHASE_A = DONE

**Prompt:**
> "PHASE_B dùng lại SRS/SAD theo `input_files`, SDD §2/§3, và (nếu có) code trong `src/<module>/`. Hành vi màn hình tôi suy ra từ SRS §5 + scenario; mọi UI-event tôi tự thiết kế
> sẽ có ASSUMPTION trong QA Log. Bạn chỉ cần duyệt từng use case × scenario (T-SEQ) và chọn Interaction (CONFIRMED / OPTIMISTIC) cho item gửi request."

---

## PHASE_C — finalize-design

**Required Input:** SDD §2~§4 đã điền (A+B); SRS (Acceptance Criteria để verify range §5); SAD (§2.4 → danh sách external hợp lệ cho §2.1);
class overview T-CLS đã BASELINE (nếu còn trong hội thoại/QA — dùng làm danh sách ứng viên relationship).

**Prerequisite Phases:** PHASE_A = DONE, PHASE_B = DONE

**Prompt:**
> "PHASE_C hoàn thiện §2.1 (T-CLS đầy đủ: Classes/Members/Relationships), §5 (verify rồi bỏ draft), §6.1/§6.2, §1 + header. Có thông tin bổ sung nào không?"

---

## PHASE_DD_REVIEW — design-code-review (mode=dd)

**Required Input:** SDD hoàn chỉnh (validator PHASE_C pass); SRS + SAD (nguồn đối chiếu coverage: SAD §2.2/§2.3/§2.4/§3.x; SRS Acceptance Criteria; SRS §5 cho hành vi UI).

**Prerequisite Phases:** PHASE_A..C = DONE

**Prompt:**
> "PHASE_DD_REVIEW review SDD đối chiếu SWE.2/SWE.1: coverage 2 chiều + consistency nội bộ. Tôi report findings trước, bạn approve rồi tôi mới fix. Pass thì SDD được đánh dấu reviewed (hash) trước khi sinh code."

---

## PHASE_BASELINE_ALIGN — design-code-review (mode=baseline) — TÙY CHỌN

**Điều kiện chạy:** `src/<module>/` đã có file `.kt` của component. Không có → `SKIPPED` (ghi QA Log: "no baseline").

**Required Input (khi chạy):** code baseline trong `src/<module>/` (Compose Screen từ `SWE3_Screen_Generator` hoặc code viết tay đều được — không bắt buộc có UI);
SDD hoàn chỉnh (DD review pass) + `dd_reviewed_hash`; rule Kotlin của code-construct (`kotlin-coding-rules.md`, `android-architecture-rules.md`).

**Prerequisite Phases:** PHASE_A..C = DONE, PHASE_DD_REVIEW = DONE

**Prompt:**
> "PHASE_BASELINE_ALIGN review code có sẵn trong `src/<module>/` đối chiếu SDD: mapping file/method, trace logic, UI trigger (Screen → ViewModel → UseCase) và rule KT/AR. Mỗi chỗ lệch SDD tôi hỏi bạn từng trường hợp (sửa code / sửa SDD / chấp nhận). Phần còn thiếu bàn giao cho PHASE_D."

---

## PHASE_D — code-construct

**Required Input:**
- SDD hoàn chỉnh (§1~§6, validator PHASE_C pass); §6.2 là contract
- Baseline đã align + `docs/REVIEW/<Component>_Baseline_Review.md` (mục `NEW-for-PHASE_D`) — nếu BASELINE_ALIGN không SKIPPED; SKIPPED → phạm vi = toàn bộ §6.1/§6.2
- SAD §2.4 (hợp đồng với component khác, Edge Function REST contract, API Android) — nguồn external API; API không có trong SAD/SDD → defect, hỏi
- Thư viện: dependency khai báo trong `build.gradle.kts`/version catalog của dự án host (nếu có). KHÔNG tự tải; KHÔNG sinh/sửa build script, manifest, `res/values` (trừ khi user yêu cầu)

**Prerequisite Phases:** PHASE_A..C = DONE, PHASE_DD_REVIEW = DONE, PHASE_BASELINE_ALIGN = DONE hoặc SKIPPED

**Prompt:**
> "PHASE_D sinh code Kotlin vào `src/<module>/src/main/kotlin/app/livedirector/<pkg>/` theo contract §6.2 (strict mapping, KDoc Unit ID/Method ID), tuân thủ KT-xx/AR-xx.
> Mặc định không build; nếu có Gradle wrapper tôi chạy thêm `./gradlew :<module>:compileDebugKotlin`. Có lib/rule bổ sung nào ngoài chuẩn dự án không?"

---

## PHASE_CODE_REVIEW — design-code-review (mode=code)

**Required Input:** source `src/<module>/`; SDD + `dd_reviewed_hash`; báo cáo PHASE_D (bảng Rule coverage KT/AR, danh sách SDD change đã approve).

**Prerequisite Phases:** PHASE_DD_REVIEW = DONE, PHASE_D = DONE

**Prompt:**
> "PHASE_CODE_REVIEW: staleness check DD → semantic trace 100% Method ID (không thừa/không thiếu) → checklist + spot-check KT/AR. Tôi report findings (kèm mục MANUAL bàn giao), bạn approve trước khi tôi fix."
