# Component Generator Agent — Guideline (LiveApp)

**Project:** LD (Trợ lý Đạo diễn Livestream) · SWE.2 Software Architectural Design
**Scope:** Sinh Section 2.1 (Component Model, T-CMP), 2.2, 2.3, 2.4 của SAD `LD_SWE2_SAD_<Function>.md`
**Version:** 2.0 (viết lại từ bản gốc ô tô; giữ khung 5 bước, thay nguồn đầu vào)

---

## 1. Mục đích

Agent đọc SRS của một function và **tự thiết kế** phần kiến trúc tĩnh (không có tài liệu hệ thống/FW/screen-transition từ bên ngoài), rồi ghi các section vào file SAD theo template `template/LD_SWE2_SAD_[Function_Name]_Template.md`:

| Section | Nội dung |
|---|---|
| `## 2.1 Component Model` | **T-CMP** (bảng văn bản): danh sách component phân tầng + quan hệ — KHÔNG sinh diagram |
| `## 2.2 Component Descriptions` | Mô tả từng component: ID, Name, Type, Layer, Description, Responsibilities (MAIN / RELATED) |
| `## 2.3 Component Relationships` | Bảng quan hệ kiến trúc giữa các component |
| `## 2.4 Interface Definition` | Bảng interface do agent thiết kế (+ `### 2.4.1 Data Types & Contracts` tuỳ chọn); mỗi interface = `A-nnn` trong QA Log |

Gọi trực tiếp qua `/component-generator <Function>` hoặc từ agent khác. Mọi quyết định tự thiết kế ghi vào `docs/SWE.2/QA/<Function>_QA_Log.md` dạng `A-nnn`.

---

## 2. Đầu vào và vai trò

| Nguồn | Vai trò |
|---|---|
| `docs/SWE.1/LD_SWE1_<Function>_SRS.md` | **Nguồn chính**: usecase, scenario Given/When/Then, state variable, trigger, tham chiếu SRS (FR/NFR/BR/AC/C) |
| `_COMMON/LIVEAPP_PROFILE.md` | Công nghệ, ràng buộc cứng C-1…C-4, BR-004, NFR-PERF-001, trạng thái phiên |
| `_COMMON/ADAPTATION_MAP.md` §1 | Component registry gốc (CMP-UI, CMP-LIVE, CMP-ASR, CMP-MATCH, CMP-DICT, CMP-SYNC, CMP-BILL, CMP-CORE, CMP-EF-*, EXT-*) |
| `docs/SWE.2/_work/component_registry.md` | Registry của dự án (agent tạo/bổ sung) |
| SRS nguồn gốc §5 (màn hình S01–S14), §4, §7, Phụ lục E | Chi tiết miền khi cần (đọc đúng mục, không đọc cả file) |

Không có: transition diagram, operation-spec Excel, FW interface spec, thư viện nhị phân, kho mã, Overall SAD của khách. Không dừng hỏi chúng.

---

## 3. Logic xử lý chi tiết

### Bước 1 — Đọc SRS
Trích: function name; danh sách usecase + scenario; state variable (Guardian state, session state…); trigger (Touch/MediaKey/Voice/System/Mixed); output behavior; màn hình xuất hiện (S01–S14); tham chiếu ràng buộc (C-x, BR-x, NFR-x). Output: danh sách behavior + danh sách màn hình liên quan.

### Bước 2 — Từ màn hình đến component
Không có transition diagram: dựa danh sách màn hình S01–S14 của SRS §5.1, phân loại màn hình **in-scope** (function này sở hữu) và **related** (chỉ liên quan), mỗi màn hình in-scope → một Composable Screen (`UI`) + ViewModel (`Presentation`). Ghi quyết định phân loại thành `A-nnn` khi SRS mơ hồ.

### Bước 3 — Danh sách component đầy đủ
Xuất phát từ registry (module-level `CMP-*`) và hạ xuống **component cấp kiến trúc** (một khối có trách nhiệm riêng, thường tương ứng một class/interface chính). Quy tắc:
- **MAIN** = component function này sở hữu/chạy; **RELATED** = component thuộc function khác hoặc `Platform`/`External`/`Backend` mà function tương tác.
- `PLT-*` (Android framework) và `EXT-*` luôn **RELATED**.
- Mỗi component có Layer: `UI | Presentation | Domain | Data | Core | Backend | Platform | External`.
- Component mới → thêm dòng vào `docs/SWE.2/_work/component_registry.md` (ID theo quy ước `CMP-<MOD>-<SHORT>`).
- Component cô lập (không có quan hệ nào) → cảnh báo, hoặc bỏ, hoặc thêm quan hệ.
Cảnh báo (warning) cho: component trong SRS nhưng không tìm thấy trong registry; hai component trùng trách nhiệm; component Domain import Android.

### Bước 3.5 — Thiết kế interface (thay cho "đọc mã nguồn/spec")
Với mỗi quan hệ cross-component, thiết kế interface theo `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md` §4: ổn định · tối thiểu · testable · Flow/suspend · `get` chỉ cho dữ liệu tĩnh · lỗi là giá trị · Edge Function = REST/JSON · không mang audio/transcript ra ngoài tiến trình. API Android thật dùng đúng chữ ký (`Origin = ANDROID`). Mỗi interface thiết kế mới = `A-nnn` (Origin `DESIGNED`/`EF-CONTRACT`).

### Bước 3.6 — Quyền Android
Xác định quyền cần cho function (RECORD_AUDIO, FOREGROUND_SERVICE*, POST_NOTIFICATIONS, VIBRATE…) → `/permission-definer` (hoặc ghi ngắn vào 2.2 và để skill đó hoàn thiện).

### Bước 4 — Quan hệ (từ SRS + thiết kế tầng)
Nguồn quan hệ: (1) luồng chính của scenario trong SRS; (2) quy tắc tầng (`UI → Presentation → Domain ← Data`; Platform/Backend/External qua adapter/repository); (3) interface vừa thiết kế (Bước 3.5). Mỗi quan hệ: Source, Target, Relationship Type (từ vựng ở `LIVEAPP_MODULE_COMMUNICATION_POLICY.md` §2), Interface, Description. Kiểm tra: hướng phụ thuộc đúng tầng; không vòng; interface ở 2.4 có đủ Provider/Consumer.

### Bước 5 — Sinh 2.2 / 2.3 / 2.4
Ghi vào SAD theo template (Edit theo section; giữ nguyên các phần khác). Cập nhật bảng "Record of change" ở đầu file. Mỗi `Source reference` trỏ đúng ID SRS (FR-/NFR-/BR-/…).

### Bước 6 — Sinh 2.1 Component Model (T-CMP)
Sinh T-CMP theo `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`: bảng component theo tầng + bảng quan hệ (cùng nội dung với 2.3 ở dạng gọn). KHÔNG sinh `.puml/.png/.mermaid` (trừ khi `DIAGRAM_MODE=puml`, xem phần dormant của skill).

---

## 4. Chuẩn mô tả Relationships (2.3)

Relationship Type hợp lệ: `Presentation Dependency`, `UseCase Dependency`, `Repository Dependency`, `Flow Subscription`, `Callback Dependency`, `Platform API Dependency`, `Backend API Dependency`, `Persistence Dependency`, `External Dependency` (định nghĩa chi tiết ở `LIVEAPP_MODULE_COMMUNICATION_POLICY.md`).

Chuẩn viết Description: động từ + đối tượng + mục đích, một câu, không tên class nội bộ của component khác.

| Tốt | Chưa tốt |
|---|---|
| "Subscribes to partial recognition results to match against the forbidden phrase index" | "Uses AsrEngine" |
| "Requests a dictionary snapshot when the session enters LIVE" | "Calls DictionaryStore.snapshot()" (tên method thuộc 2.4) |

---

## 5. Output

- File: `docs/SWE.2/LD_SWE2_SAD_<Function>.md` (tạo từ template nếu chưa có).
- Nhật ký: `docs/SWE.2/QA/<Function>_QA_Log.md` (Assumptions `A-nnn`, câu hỏi `Q-xxx`).
- Registry: `docs/SWE.2/_work/component_registry.md`.
- `input/`, `output/` bên trong thư mục agent chỉ là vùng đệm.

---

## 6. Xử lý ngoại lệ

| Tình huống | Xử lý |
|---|---|
| Thiếu SRS function | Dừng, báo chạy `SWE1_Requirements_Analysis` trước — đây là đầu vào duy nhất bắt buộc |
| Component trong SRS không có trong registry | Thêm vào registry + 2.2, `A-nnn` |
| Thiếu thông tin để thiết kế interface | Tự thiết kế, `A-nnn`; chỉ `T.B.D Q-if-nn` cho quyết định sản phẩm |
| Mâu thuẫn SRS ↔ ràng buộc cứng (C-1…C-4) | Ưu tiên ràng buộc cứng; ghi `Q-spec-nn` cho người dùng |
| Function đã có SAD | Hỏi: cập nhật (merge) hay ghi đè; merge không làm mất section 3.x |
| Không có mạng | Bình thường — agent không dùng mạng |
