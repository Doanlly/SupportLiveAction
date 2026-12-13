# SWE.2 SAD — Introduction Writer (Section 1)

Sinh **mục 1 Introduction** (1.1–1.5) của SAD bằng cách đọc thân SAD (mục 2–3) và SRS của function, rồi điền ngắn gọn, chính xác.

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md` (bối cảnh LD, bố cục workspace) và `rules/sad-text-format.md`.

**Quy tắc viết:**
- Chat với chủ dự án: tiếng Việt. Nội dung ghi vào SAD: tiếng Anh chuẩn tắc; tên component/interface/ID chép nguyên văn từ SAD/SRS.
- Súc tích, không câu đệm ("This section describes…", "Note that…"). Danh sách dùng gạch đầu dòng `-`, mỗi dòng một ý; không đánh số trừ khi thứ tự quan trọng. Câu dẫn tối đa 1–2 câu.
- **Không có tài liệu khách hàng/hệ thống.** Mục 1.4 chỉ liệt kê tài liệu dự án thật sự dùng (xem Step 2.4). Thiếu thông tin → để `T.B.D` chỉ khi đó là quyết định sản phẩm, ngược lại tự điền và ghi `ASSUMPTION` vào QA Log.
- Output TEXT-ONLY (bảng/bullet Markdown).

---

## Invocation

```
/sad-introduction
```
hoặc:
```
/sad-introduction
- SAD: ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
- SRS: ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
```
Mặc định ghi tại chỗ vào SAD.

---

## Step 0 — Quét thư mục trước khi hỏi

Chạy song song: `../../docs/SWE.2/LD_SWE2_SAD_*.md`, `../../docs/SWE.1/LD_SWE1_*_SRS.md`, `../../docs/SWE.2/*.md` (các SAD khác của dự án, cho 1.4). Fallback `input/**/*.md`, `output/**/*.md`.

Hỏi **một lần** AskUserQuestion: **SAD file** (Recommended = ứng viên đầu) + **SRS file** (hoặc `Không có SRS — suy từ SAD`). Output = chính file SAD.

## Output Format Rules

Checklist ở dạng Markdown thường: ✅ OK · ❌ NG (tự sửa) · ⚠️ Warning. OK chỉ đếm; NG/Warning liệt kê. Kết thúc: `**Result: X ✅ OK | Y ❌ NG | Z ⚠️ Warning**`.

## Session State

| Biến | Nguồn |
|---|---|
| `SAD_PATH`, `SRS_PATH`, `OUTPUT_PATH` | Step 0 |
| `FUNCTION_NAME` | Dòng 3 header SAD (PascalCase, vd `LiveGuardian`); nếu còn placeholder → lấy từ tên file `LD_SWE2_SAD_<Function>.md` |
| `FEATURE_PREFIX` | Tiền tố Usecase ID trong SAD/SRS, dạng `LD_<Feature>` (vd `LD_LiveGuardian`) |
| `PROJECT_CODE` | Dòng `**Project Code: ...**` (luôn `LD`) |
| `SOURCE_REQS` | Mã yêu cầu nguồn mà SRS phủ (FR-/NFR-/BR-/C-…) |
| `MAIN_COMPONENTS`, `RELATED_COMPONENTS` | SAD 2.2.1 `{name, layer, type, id}` / 2.2.2 |
| `USECASES` | SAD 3.1 `{id, title}` |
| `IF_TABLE` | SAD 2.4 `{no, package, spec, provider, consumer, origin}` |
| `DEFINITIONS_SRS` | Bảng thuật ngữ trong SRS (mục Definitions/Glossary, §1.2 của SRS nguồn hoặc 1.x của SRS function) |
| `SECTIONS_PRESENT` | Danh sách heading `## N.x` thực có trong SAD |
| `DRAFT` | `{1.1, 1.2, 1.3, 1.4, 1.5}` |

---

## Phase 1 — Đọc và trích

### 1.1 Đọc SAD
- Header: dòng 3 → `FUNCTION_NAME`; `**Project Code**` → `PROJECT_CODE`.
- 2.2.1 → `MAIN_COMPONENTS`; 2.2.2 → `RELATED_COMPONENTS`.
- 2.3 → ghi các `Relationship Type` có mặt (để đoán 1.5/1.3).
- 2.4 → `IF_TABLE` + danh sách package duy nhất (cho 1.3).
- 3.1 → `USECASES`; ghi có Initialization (3.1.1) hay không. 3.2/3.3/3.4 → ghi có/không.
- `SECTIONS_PRESENT` = mọi heading `##` thấy trong file.

### 1.2 Đọc SRS (nếu có)
- Mục phạm vi/giới thiệu → mô tả function, mã yêu cầu nguồn (`SOURCE_REQS`).
- Bảng thuật ngữ → `DEFINITIONS_SRS`.
- Danh sách tài liệu tham chiếu của SRS → ứng viên cho 1.4.

### 1.3 Self-check Phase 1

| ID | Check | Auto-fix |
|---|---|---|
| SC-1 | `FUNCTION_NAME` đã xác định (không còn placeholder) | Lấy từ tên file; không được → hỏi (Q-des) |
| SC-2 | ≥1 MAIN component ở 2.2.1 | ❌ không sinh được 1.2 — báo cần `component-generator` |
| SC-3 | ≥1 usecase ở 3.1 | ⚠️ 1.2 sẽ thiếu danh sách usecase |
| SC-4 | `DEFINITIONS_SRS` có nội dung (nếu có SRS) | ⚠️ |
| SC-5 | `FEATURE_PREFIX` khớp giữa SAD và SRS | ⚠️ |

Hiển thị tóm tắt (function, project, số MAIN/RELATED, usecase, interface, mục hiện có) rồi hỏi: "Đúng chưa? Gõ **proceed** hoặc nêu chỉnh sửa."

---

## Phase 2 — Sinh 5 mục (một lượt)

### 2.1 § 1.1 Purpose
```
This SAD defines the software architecture of the <FUNCTION_NAME> function of the Livestream Director app (LD),
covering the following design aspects:

- Component structure and responsibilities
- Component interactions and dependencies
- Software interfaces (designed for this project; each recorded as an ASSUMPTION in the QA Log)
- Dynamic behavior: scenario realization, software modes, concurrency model and resource usage
```
Nếu SAD chỉ phủ một nhóm yêu cầu (vd FR-LIVE-005/006) → thêm 1 câu nêu nhóm đó và NFR chính (vd NFR-PERF-001).

### 2.2 § 1.2 Scope
Câu dẫn: `This SAD covers the <FUNCTION_NAME> function (<PROJECT_CODE>).`

```
**Source requirements:**
- <FR-/NFR-/BR- ID>: <tên ngắn>

**Usecases covered:**
- <UC_ID>: <title>

**MAIN components:**
- <Name> (<Layer>) — <vai trò một dòng từ 2.2.1>

**RELATED components (out of scope, interact with MAIN):**
- <Name> (<Layer>) — <vai trò từ 2.2.2>

**Out of scope:**
- <phần thuộc function/SAD khác, vd "Session state machine (LiveEngine) — SAD LiveEngine">
```
Bỏ khối rỗng. `Out of scope` lấy từ RELATED + phần SRS nói rõ không thuộc function.

### 2.3 § 1.3 Definitions, Acronyms, and Abbreviations
Ghép theo thứ tự: (1) thuật ngữ SRS (nguyên văn), (2) thuật ngữ kiến trúc xuất hiện trong SAD, (3) viết tắt component dùng trong ma trận/T-SEQ.

Bộ thuật ngữ kiến trúc chuẩn — **chỉ thêm khi thực sự xuất hiện trong SAD**:

| Term | Definition |
|---|---|
| SAD / SRS | Software Architectural Design / Software Requirements Specification |
| SWE.1 / SWE.2 | Software Requirements Analysis / Software Architectural Design (ASPICE) |
| MAIN Component | Component trong phạm vi SAD này |
| RELATED Component | Component ngoài phạm vi, tương tác với MAIN |
| ASR / Partial result | Nhận dạng giọng nói / kết quả trung gian khi người nói chưa dứt câu |
| FGS | Foreground Service |
| Flow / StateFlow / SharedFlow | Luồng dữ liệu bất đồng bộ của Kotlin coroutines |
| UiState / UiEvent / UiEffect | Trạng thái hiển thị (StateFlow) / hành động người dùng UI→ViewModel / sự kiện MỘT LẦN ViewModel→UI (điều hướng, rung, snackbar) của màn hình Compose |
| Edge Function | Hàm serverless của Supabase (Deno) |
| T-SEQ / T-CMP | Định dạng bảng văn bản cho sequence / component |
| ASSUMPTION | Quyết định thiết kế do agent đưa ra, ghi trong QA Log |

Format:
```markdown
| No | Term / Acronym | Definition |
| --- | --- | --- |
| 1 | <term> | <definition> |
```
`No` đánh lại 1, 2, 3… sau khi ghép.

### 2.4 § 1.4 References
**Chỉ liệt kê tài liệu dự án thật sự được dùng để viết SAD.** Không tài liệu khách hàng, không tài liệu nội bộ của agent.

Nguồn: (1) tài liệu yêu cầu gốc `Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream` (đúng tên + version trong file); (2) SRS function `LD_SWE1_<Function>_SRS.md`; (3) SAD khác mà SAD này tham chiếu/`ref`; (4) tài liệu Android thực sự dùng để chốt thiết kế (vd "Foreground service types — developer.android.com", "SpeechRecognizer — developer.android.com").

**Loại trừ:** `.claude/`, `guideline/`, `rules/`, `_COMMON/`, QA Log (không phải tài liệu tham chiếu), mọi thứ không dùng.

Cột: `#` (1, 2, 3…) · `Document` (tên file/tài liệu nguyên văn) · `Version` (từ file/nội dung: `v1.0`, `1.0`; không có → `-`) · `Description` (loại tài liệu + mã yêu cầu dùng).
```markdown
| # | Document | Version | Description |
| --- | --- | --- | --- |
| 1 | <tên> | <version/-> | <mô tả> |
```
Tài liệu Android chỉ nêu tên trang, không chép URL nếu không chắc đúng; không bịa số hiệu/ngày.

### 2.5 § 1.5 Overview
Liệt kê mục SAD **thực có** (`SECTIONS_PRESENT`), bullet lồng nhau, mỗi con một dòng; mục còn placeholder → bỏ.
```
This SAD is organized as follows:

- **Section 2 — Static Architecture:**
  - 2.1 Component Model (T-CMP tables)
  - 2.2 Component Descriptions (MAIN and RELATED components)
  - 2.3 Component Relationships
  - 2.4 Interface Definition (designed interfaces, with Origin)

- **Section 3 — Dynamic Architecture:**
  - 3.1 Scenario Realization (Initialization, <UC titles>)   ← nêu cụ thể usecase
  - 3.2 Software Modes          ← chỉ khi đã điền
  - 3.3 Concurrency Model       ← chỉ khi đã điền
  - 3.4 Resource Usage          ← chỉ khi đã điền
```

---

## Phase 3 — Self-check

| ID | Check | Auto-fix |
|---|---|---|
| I1 | 1.1 không còn placeholder `*[...]*` | Regenerate |
| I2 | 1.2 có `FUNCTION_NAME`; danh sách MAIN khớp `MAIN_COMPONENTS` | Auto-correct |
| I3 | 1.2 usecase khớp `USECASES` | Auto-correct |
| I4 | 1.3 có mọi thuật ngữ xuất hiện ở tên component/tiêu đề bảng | ⚠️ liệt kê thiếu |
| I5 | 1.4 `#` tuần tự; không có `.claude/`/`rules/`/QA Log; mọi dòng có Document + Description | Xóa + đánh lại số |
| I6 | 1.4 Version dạng `vX.Y`/`-`, không bịa | Thay `-` |
| I7 | 1.5 chỉ nêu mục có trong `SECTIONS_PRESENT` | Xóa mục thừa |
| I8 | Tên component không sai chính tả so với `MAIN_COMPONENTS` | Auto-correct |

Hiển thị cả 5 mục (ngăn bằng `---`), rồi AskUserQuestion: **Approve all — write** · **Edit before writing** · **Review section by section** (lặp 1.1→1.5: approve/edit/skip).

---

## Phase 4 — Ghi vào SAD

Dùng **Edit tool**, ghi tuần tự 1.1 → 1.5 (không gộp), mỗi mục kiểm xong rồi mới ghi mục sau. Thay nội dung giữa heading của mục và heading kế (`## 1.2`, `## 1.3`, `## 1.4`, `## 1.5`, `# 2`), giữ heading.

- Mục 1.3/1.4: đúng 1 dòng trống giữa heading và bảng, 1 dòng trống sau bảng (bảng dính heading sẽ mất cột ở một số preview).
- Xóa toàn bộ placeholder in nghiêng và ví dụ mẫu của template.
- Nếu mục 1 đã có nội dung thật → hỏi "Ghi đè?" trước.

**Self-check ghi:** W1–W2 1.1/1.2 không còn placeholder · W3–W4 1.3/1.4 có ≥1 dòng bảng · W5 1.5 có bullet · W6 có dòng trống giữa heading và bảng (tự chèn).

**Tổng kết:** function, file ghi, mục ✅/⏭️, mục cần xem (⚠️, ASSUMPTION mới).

---

## Error Handling

Không thấy SAD → báo lỗi, xin đường dẫn · Không có SRS → cảnh báo, vẫn tiếp tục (1.3/1.4 ít mục hơn) · SAD thiếu 2.2/3.1 → cảnh báo, danh sách tương ứng để trống kèm ghi chú · Edit lỗi → hiện lỗi, đưa nội dung để dán tay.

## Q&A / ASSUMPTION Log

Giao thức: `.claude/commands/qa-log.md`; QA Log: `../../docs/SWE.2/QA/<Function>_QA_Log.md`; ghi NGAY khi có quyết định.

| Trigger | Loại | Xử lý |
|---|---|---|
| I4: thuật ngữ dùng nhưng chưa có trong 1.3, và agent tự định nghĩa được | ASSUMPTION (Low) | Tự định nghĩa, ghi A-nnn |
| I6: tài liệu không rõ version | ASSUMPTION | Ghi `-` |
| `FUNCTION_NAME` không suy ra được | Q-des | Hỏi chủ dự án (đề xuất sẵn tên) |
