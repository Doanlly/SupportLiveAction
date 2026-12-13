# Q&A Log — Shared Protocol (LiveApp)

Mọi skill SWE.2 dùng chung giao thức này để **ghi quyết định tự thiết kế (ASSUMPTION)**, hỏi, và ghi câu hỏi Q&A. Tài liệu viết bằng tiếng Việt (ID, nhãn Status, identifier giữ tiếng Anh).

---

## Mục đích

Dự án cá nhân **không có tài liệu đặc tả ngoài** (không SYS.2, không đặc tả interface firmware, không operation-spec, không thư viện nhị phân/kho mã của khách). Do đó:

1. **Agent tự thiết kế phần còn thiếu** và ghi mỗi quyết định thành một dòng **ASSUMPTION `A-nnn`** vào bảng `Assumptions` — KHÔNG dừng để xin file không tồn tại.
2. **Chỉ hỏi người dùng** (chủ dự án) khi: (a) cần **quyết định sản phẩm** (ngưỡng quota, tính năng mới ngoài SRS… — xem `_COMMON/LIVEAPP_PROFILE.md` §3A; giá/API sàn/kênh web đã chốt hoặc có mặc định) → `T.B.D`; (b) SRS mâu thuẫn hoặc mơ hồ làm đổi kiến trúc đáng kể → `Q-spec`; (c) có ≥2 phương án thiết kế đáng kể và tác động cao → hỏi theo Format 2 kèm phương án khuyến nghị.
3. Ghi realtime vào file `../../docs/SWE.2/QA/<FunctionID>_QA_Log.md` (nguồn sự thật). `output/<FunctionID>_QA_Log.md` trong thư mục agent chỉ là vùng đệm nếu chạy độc lập.

---

## FunctionID Derivation

| Pattern | Ví dụ | FunctionID | File QA Log |
|---|---|---|---|
| `LD_SWE2_SAD_<FunctionID>.md` | `LD_SWE2_SAD_LiveGuardian.md` | `LiveGuardian` | `../../docs/SWE.2/QA/LiveGuardian_QA_Log.md` |

Nếu tên file SAD không khớp mẫu, dùng tên function từ đối số gọi skill.

---

## ID Convention

| Loại | Dạng ID | Dùng khi |
|---|---|---|
| Specs | `Q-spec-XX` | Yêu cầu không rõ, ranh giới phạm vi chưa định, mâu thuẫn với ràng buộc cứng (C-1…C-4, BR-004, NFR) |
| Interface | `Q-if-XX` | Interface phụ thuộc quyết định sản phẩm (T.B.D), chữ ký API Android chưa chắc (`†`), mâu thuẫn chữ ký |
| Design | `Q-des-XX` | Quyền sở hữu component được giả định, quyết định thiết kế cần chủ dự án xác nhận, quan hệ một nguồn |
| Behavior | `Q-beh-XX` | Hành vi runtime được giả định, điều kiện kích hoạt/guard chưa rõ, chuyển trạng thái chưa định nghĩa |
| **Assumption** | `A-nnn` | **Quyết định agent tự thiết kế** (interface, component, luồng, ước lượng tài nguyên…) thay cho tài liệu không tồn tại |

- `XX` 2 chữ số (`01`, `02`…); `nnn` 3 chữ số (`001`…). ID duy nhất theo function qua mọi lần chạy skill — luôn đọc file hiện có trước khi cấp ID.
- Một `Q-xxx` có thể trỏ tới một `A-nnn` (câu hỏi đã được agent quyết tạm: Status `🅰 ASSUMPTION`).

---

## Khi nào ghi ASSUMPTION (không hỏi)

Ghi `A-nnn` ngay, không chờ trả lời, khi agent tự quyết được theo thực tiễn Android/Kotlin chuẩn và ràng buộc cứng:

| Tình huống | Ví dụ ghi `A-nnn` |
|---|---|
| Thiết kế interface mới (Kotlin interface/Flow/suspend/Edge Function contract) | `GuardianEngine.alerts(): SharedFlow<GuardianAlert>` (replay=0) — lý do: sự kiện một lần |
| Thêm component thiếu vào registry/2.2 | Thêm `AlertDispatcher` làm adapter của `AlertSink` |
| Giả định quyền sở hữu state/hành vi | AlertDispatcher sở hữu rung |
| Chọn cơ chế luồng/thread | Collect `AsrEngine.partials` trên `Dispatchers.Default` |
| Ước lượng tài nguyên (RAM/CPU/độ trễ) chưa đo | Trie ~8 MB |
| Quyết định hành vi khi SRS im lặng | Exception không có thông báo → hiện snackbar |
| Chữ ký API Android không chắc | Thêm `†` + "kiểm chứng với developer.android.com" |

Mỗi dòng Assumptions có: Quyết định · Lý do · Phương án bị loại · Ảnh hưởng · Tham chiếu (SAD §…/SRS ID) · Status `🅰 ASSUMPTION`.

Cuối phiên skill in tóm tắt `A-nnn` mới để chủ dự án duyệt; chủ dự án có thể ghi đè bằng cách sửa dòng/yêu cầu "đổi A-005 thành …" rồi chạy lại skill liên quan.

---

## Real-Time Ask Format (chỉ khi thật sự cần hỏi)

Chọn **một trong hai** tùy việc AI có gợi ý được hay không.

### Format 1 — Không có gợi ý (AskUserQuestion)

Dùng khi AI không thể gợi ý câu trả lời cụ thể (quyết định sản phẩm thuần túy; SRS thiếu thông tin quyết định).

```
AskUserQuestion:
  header: "Q&A — <tên loại>"   vd "Q&A — Specs", "Q&A — Interface"
  question: "<câu hỏi>\n\nCăn cứ: <vị trí> — <vì sao là vấn đề>"
  options:
    - label: "T.B.D — ghi vào Q&A Log"
      description: "Chưa có câu trả lời ngay — ghi Q&A Log với status ⏭ T.B.D (chờ quyết định chủ dự án)"
    - label: "Bỏ qua — không ghi"
      description: "Không thêm item này vào Q&A Log"
  (Trường Other tự thêm — người dùng gõ câu trả lời tự do)
```

Ghi nhận phản hồi:
- Chọn **"T.B.D"** → `Status: ⏭ T.B.D`, `Phản hồi: —`
- Gõ ở **Other** → `Status: ✅ Answered`, `Phản hồi: <nội dung>`
- Chọn **"Bỏ qua"** → KHÔNG ghi vào QA_LOG

Sau khi ghi: tiếp tục xử lý ngay.

### Format 2 — Có gợi ý (text block)

Dùng khi AI gợi ý được ≥1 phương án cụ thể kèm lý do. In block trong chat và **chờ user trả lời**:

````
---
**[Q&A — <Loại>]**

**Câu hỏi:** <câu hỏi>

**Căn cứ:** <vị trí> — <vì sao là vấn đề>

**Phương án:**

**A — <Phương án đề xuất>** *(Khuyến nghị)*
> Lý do: <vì sao đúng>
> Ưu điểm: <cải thiện gì>
> Nhược điểm: <đánh đổi / việc theo sau>

**B — <Phương án khác, nếu có>**
> Lý do: <khi nào chọn B thay vì A>
> Ưu / Nhược: ...

**? — T.B.D (ghi vào Q&A Log)**
> Khi chưa xác nhận được phương án nào

**? — Dùng khuyến nghị A như ASSUMPTION**
> Agent chọn A, ghi A-nnn và tiếp tục

**? — Bỏ qua (không ghi)**

→ **Phản hồi của bạn?** (chữ cái phương án hoặc câu trả lời cụ thể)

---
````

Ghi nhận phản hồi (Format 2):
- Chọn phương án → `Status: ✅ Answered`, `Phản hồi: <nội dung phương án>`
- Tự nhập → `Status: ✅ Answered`, `Phản hồi: <text>`
- Chọn **T.B.D** → `Status: ⏭ T.B.D`
- Chọn **"Dùng khuyến nghị A như ASSUMPTION"** → thêm một dòng `A-nnn`, `Status: 🅰 ASSUMPTION`
- Chọn **Bỏ qua** → không ghi
- Nếu AI sửa ngay trong phiên theo câu trả lời → điền `Change note`

**Sau khi ghi nhận — ghi ngay vào file:**
1. Đọc `../../docs/SWE.2/QA/<FunctionID>_QA_Log.md` nếu tồn tại → tìm max của loại tương ứng → cấp ID kế tiếp. Chưa có file → tạo mới với header đầy đủ + 5 bảng rỗng (Specs, Interface, Design, Behavior, Assumptions), bắt đầu từ `01`/`001`.
2. Thêm dòng vào đúng bảng; cập nhật `**Last updated:**`.
3. In một dòng ngắn: `> ✅ Q-if-XX ghi nhận → docs/SWE.2/QA/<FunctionID>_QA_Log.md` (hoặc `> 🅰 A-nnn ghi nhận → ...`).

Sau khi ghi: tiếp tục xử lý ngay.

---

## End-of-Session Summary

Sau phase cuối của skill, nếu có mục ghi trong phiên:

```
Q&A Log — N mục đã ghi trong phiên → docs/SWE.2/QA/<FunctionID>_QA_Log.md
  🅰 ASSUMPTION: X mục (A-0nn … A-0mm) — cần chủ dự án duyệt
  ✅ Answered: Y mục
  ⏭ T.B.D: Z mục (quyết định sản phẩm)
```

Không cần xác nhận ghi thêm — tất cả đã ghi realtime.

---

## Q&A File Format

### Mẫu file mới

````markdown
# Q&A Log — <FunctionName>

**Project:** LD (Livestream Director)
**Function:** <FunctionName>
**Created:** <YYYY-MM-DD>
**Last updated:** <YYYY-MM-DD>

---

## Specs

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Interface

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Design

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Behavior

| # | Origin | Câu hỏi | Căn cứ | Phản hồi | Status | Tham chiếu | Impact | Change note |
|---|---|---|---|---|---|---|---|---|

## Assumptions

> Mọi quyết định do agent tự thiết kế (thay cho tài liệu đặc tả không tồn tại). Chủ dự án có thể ghi đè bằng cách sửa dòng và chạy lại skill liên quan.

| # | Origin | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng | Tham chiếu | Status |
|---|---|---|---|---|---|---|---|
````

### Tham chiếu trường

| Trường | Định dạng | Ghi chú |
|---|---|---|
| `#` | `Q-spec-01`, `Q-if-02`, `A-001` … | Duy nhất theo function; zero-pad |
| `Origin` | Tên skill | vd `component-generator`, `scenario-components-mapping`, `sequence-generator`, `sad-dynamic-design`, `permission-definer` |
| `Câu hỏi` / `Quyết định` | Câu hỏi hoặc quyết định ngắn gọn | Tiếng Việt hoặc Anh |
| `Căn cứ` | `<vị trí> — <lý do>` | vd `LD_LiveGuardian_UC_001_SC_MAIN_001 Step 5 — SRS chỉ nói "máy rung"` |
| `Phản hồi` | Câu trả lời của người dùng | `—` nếu T.B.D |
| `Lý do` / `Phương án bị loại` / `Ảnh hưởng` | (bảng Assumptions) | Ngắn gọn, 1 câu |
| `Status` | `✅ Answered` · `⏭ T.B.D` · `🅰 ASSUMPTION` | Đặt ngay khi ghi |
| `Tham chiếu` | Tài liệu/mục liên kết | vd `SRS FR-LIVE-006`, `SAD §2.4 #3` |
| `Impact` | `High` / `Med` / `Low` | Ước lượng tác động thiết kế |
| `Change note` | Ghi chú nếu câu trả lời gây sửa ngay | |

---

## QA_LOG Item Structure (in-memory)

```
{
  category: "spec" | "if" | "des" | "beh" | "assumption",
  origin: "<skill-name>",
  question_or_decision: "<ngắn gọn>",
  basis: "<vị trí> — <lý do>",
  response: "<câu trả lời>" | "—",
  rationale: "<lý do>",              // chỉ assumption
  rejected_alternatives: "<...>",    // chỉ assumption
  impact_note: "<ảnh hưởng>",        // chỉ assumption
  status: "✅ Answered" | "⏭ T.B.D" | "🅰 ASSUMPTION",
  reference: "<tài liệu/mục>",
  impact: "High" | "Med" | "Low",
  change_note: "<ghi chú>" | ""
}
```
