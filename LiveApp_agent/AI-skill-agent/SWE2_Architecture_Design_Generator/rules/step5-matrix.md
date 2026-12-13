# Step 5 — Generate Scenario Realization Matrix

> **Đây là output có thẩm quyền cho SAD section 3.1 (`Scenario-Components mapping`).**
> Bảng Step 1–4 và phân tích Step Grouping là artefact làm việc nội bộ; chỉ Scenario Realization Matrix được ghi vào SAD. T-SEQ (`3.1.x.x.2`) được sinh SAU từ ma trận này bởi `sequence-generator`.

---

## Output Format

Dùng **markdown table**:

```markdown
| Step | [Component A] | [Component B] | ... | [Component N] |
|---|---|---|---|---|
| 1. [Step name] | [action]<br>*Interface: ...* | — | ... | — |
| ↳ | — | [action]<br>*Interface: ...* | ... | — |
```

Ngữ cảnh scenario và Sequence ID đặt ở **scenario header block** phía trên bảng:

```markdown
**Scenario ID:** [SCENARIO_ID]<br>
**Sequence ID:** [USECASE_ID]_SQ_[nnn]<br>
**Description:** [mô tả scenario]. Trigger: [Touch|MediaKey|Voice|System|Mixed]
```

Ngữ cảnh usecase đặt ở **usecase header block** phía trên các scenario:

```markdown
**Usecase ID:** [USECASE_ID]<br>
**Description:** [mô tả usecase]
```

(Công cụ cũng chấp nhận nhãn cũ `Sequence Diagram ID`, nhưng tài liệu mới dùng `Sequence ID`.)

**Cấu trúc cột:**

| Cột | Quy tắc |
|---|---|
| **Step** | Tên step logic. Dòng con tiếp nối trong cùng step dùng `↳` ở cột Step. Dòng state dùng nhãn `Input State` / `→ Output State` |
| **[Component X]** | Mỗi component tham gia ≥1 dòng có một cột. Ô không tham gia dùng `—` |

---

## Component Column Population Rules

Với mỗi dòng (step):
1. Xác định component tham gia (từ kết quả Step Grouping).
2. Trong ô mỗi component mô tả: xử lý nội bộ / lời gọi đi / yêu cầu nhận / phản hồi trả.
3. Component không tham gia → `—`.
4. KHÔNG tạo cột Caller/Callee/Owner.
5. Chỉ gồm component tham gia ≥1 dòng của scenario.

---

## Action Sub-Row Rules

Mỗi Step logic gồm một hay nhiều **dòng hành động** (một lát cắt tương tác point-to-point hoặc hành động nội bộ).

### Mặc định: một hành động = một dòng

Mỗi Send / Receive / Return / Forward / Execute / Validate / Publish… là một dòng riêng; chỉ điền cột component đang hoạt động, các cột khác `—`.

### Điều kiện gộp

| Rule | Điều kiện | Kết quả |
|---|---|---|
| **AM1** | Các hành động nội bộ liên tiếp giống nhau tại **cùng component** (vd hai validate liên tiếp) | Một dòng; ô liệt kê hành động theo số thứ tự |
| **AM2** | Chuỗi relay: B **nhận từ A** rồi **chuyển ngay cho C**, không có logic nghiệp vụ ở giữa | Một dòng trải 3 cột; ô B có cả Incoming và Outgoing Interface |

**Test AM2:** sau khi B nhận từ A, B có xử lý nghiệp vụ trước khi chuyển cho C không? Không → relay, gộp. Có → tách dòng.

Quy tắc relay áp dụng cho chuỗi trả về (A←B←C): B nhận kết quả từ C và trả thẳng cho A không xử lý → gộp một dòng.

### Nội dung ô relay

Relay xuôi A→B→C:

| Component | Nội dung ô |
|---|---|
| A (nguồn) | `Send/Forward [X] to [B]` + `Interface: B.method` |
| B (relay) | `Receive [X] from [A], Forward [X] to [C]` + `Incoming Interface: B.method` + `Outgoing Interface: C.method` |
| C (đích) | `Receive [X] from [B]` + `Interface: C.method` |

> C = External System: ô B chỉ có Incoming Interface (R10).

Relay ngược A←B←C:

| Component | Nội dung ô |
|---|---|
| C (nguồn) | `Return [result] to [B]` + `Interface: C.method` |
| B (relay) | `Receive [result] from [C], Return [result] to [A]` + `Incoming Interface: C.method` + `Outgoing Interface: B.method` |
| A (đích) | `Receive [result] from [B]` + `Interface: B.method` |

---

## Interface Attachment Rules

Gắn tham chiếu Interface **inline** trong ô component chịu trách nhiệm, ở dòng mới sau mô tả hành động.

### Case 1: Command/Query cross-component
Caller và receiver đều hiện **cùng** Interface (`ClassName.methodName`):
```
Caller cell:   Send partial text to Matcher
               Interface: Matcher.findForbidden

Receiver cell: Receive partial text, search the phrase index
               Interface: Matcher.findForbidden
```

### Case 2: Event (publish/subscribe)
```
Publisher cell:  Publish alert event
                 Interface: GuardianEngine.alerts

Subscriber cell: Receive alert event, build the alert UI state
                 Interface: GuardianEngine.alerts
```
Cùng Interface ở CẢ HAI ô — đúng và mong đợi (R6b).

### Case 3: Internal processing
```
Check the 10-second duplicate window (internal)
Interface: Not needed
```

### Case 4: Interface chưa quyết (chỉ khi chờ chủ sở hữu)
```
Apply the monthly quota rule (pending owner decision)
Interface: T.B.D Q-if-01
```
(Thiếu tài liệu KHÔNG phải lý do dùng T.B.D — hãy thiết kế interface và ghi `A-nnn`.)

### Case 5: Relay node A→B→C
```
Intermediate cell: Receive alert from GuardianEngine, request a 200 ms vibration
                   Incoming Interface: AlertSink.dispatch
                   Outgoing Interface: Vibrator.vibrate
```
C = External System: không có Outgoing Interface (R10).

---

## Sequence ID Assignment

- Dạng: `[USECASE_ID]_SQ_[nnn]` (3 chữ số). Ví dụ `LD_LiveGuardian_UC_001_SQ_001`.
- Mỗi scenario một Sequence ID, dùng chung cho mọi dòng của scenario.
- Initialization: `LD_<Function>_INIT_SQ_001`.

---

## Multiple Actions in One Cell

Khi một ô có **hai hành động trở lên**, dùng danh sách có số, ngăn bằng `<br>`:

```
1. Ignore allowlisted context (internal)<br>2. Check the 10-second duplicate window (internal)<br>*Interface: Not needed*
```

Ô relay (AM2) có cả Incoming + Outgoing:
```
1. Receive alert from GuardianEngine<br>2. Request a 200 ms vibration from Vibrator<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: Vibrator.vibrate*
```

Quy tắc: dòng Interface đặt **sau** mọi dòng hành động; ô một hành động không đánh số; dòng Interface dùng `*italic*`.

## Natural Language Rule

Mô tả hành động bằng **ngôn ngữ tự nhiên**. Không dùng tên sự kiện/API/CamelCase trong phần mô tả (tên kỹ thuật chỉ xuất hiện trong dòng `Interface:`).

| Sai | Đúng |
|---|---|
| Call onPartialResults() | Receive partial recognition result |
| Emit to SharedFlow | Publish alert event |
| Call vibrate(effect) | Request a vibration from the vibrator |
| Call BillingClient.launchBillingFlow | Open the purchase screen of the store |

---

## Column Selection per Scenario

- Chỉ gồm các cột tham gia ≥1 dòng của scenario này; bộ cột có thể khác nhau giữa các scenario cùng feature.
- Không gồm cột chỉ toàn `—`.

## Column Ordering Rule

Sắp cột **trái sang phải** theo tầng:

| Vị trí | Tầng | Ví dụ |
|---|---|---|
| 1 (trái nhất) | UI | LiveScreen, ScriptScreen |
| 2 | Presentation | LiveViewModel, ScriptViewModel |
| 3 | Domain | GuardianEngine, Matcher, GenerateScriptUseCase, LiveEngine |
| 4 | Data | DictionaryStore, ScriptRepository, ViolationLogger |
| 5 | Platform (Android framework — RELATED) | AudioManager, SpeechRecognizer, Vibrator, MediaSession |
| 6 | Backend (Edge Function) | generate-script, verify-purchase, dict-delta |
| 7 (phải nhất) | External System | Google Play, AI provider, User |

Trong cùng tầng, sắp theo **lần xuất hiện đầu tiên trong luồng** (caller trước callee). Ghi chú: ma trận mẫu `sample/` đặt AsrEngine (Data/Domain) sau ViolationLogger vì thứ tự xuất hiện; quy tắc "cùng tầng theo luồng" được ưu tiên khi component cùng tầng.

---

## External System Columns

Cho `EXT-*`/actor (Google Play, AI provider, Supabase DB, User):
- Mô tả hệ thống ngoài **nhận** và **làm** gì (từ góc nhìn của nó).
- Hướng interface: dùng Incoming Interface của component relay cuối cùng trong hệ thống giao tiếp với nó (R10).

---

## Input / Output State Rules

Xem `rules/step-input-output-state.md` (khi nào thêm dòng Input State / Output State, xác định owner state, fallback owner, blockquote System State).

**Placement nhanh:**
- Dòng `Input State`: dòng đầu của ma trận (trước Step 1), mỗi sub-field Input Data khác `Any` một dòng.
- Blockquote `> **Input System State:**`: phía trên bảng (cho state không có cột owner).
- Dòng `→ Output State`: đặt ngay sau step kích hoạt thay đổi state.

---

## Full Example (Guardian alert, rút gọn)

**Scenario ID:** LD_LiveGuardian_UC_001_SC_MAIN_001<br>
**Sequence ID:** LD_LiveGuardian_UC_001_SQ_001<br>
**Description:** Seller says a severity 3 forbidden phrase; Guardian alerts within 300 ms. Trigger: Voice

| Step | AsrEngine | GuardianEngine | Matcher | AlertDispatcher | Vibrator |
|---|---|---|---|---|---|
| Input State | ASR state = Listening | Guardian state = Armed | — | — | — |
| 1. Deliver the partial result | Publish partial result to GuardianEngine<br>*Interface: AsrEngine.partials* | Receive partial result from AsrEngine<br>*Interface: AsrEngine.partials* | — | — | — |
| 2. Search the forbidden phrase | — | Send partial text to Matcher<br>*Interface: Matcher.findForbidden* | 1. Receive partial text<br>2. Normalize text and search the phrase index (internal)<br>*Interface: Matcher.findForbidden* | — | — |
| ↳ | — | Receive matches from Matcher<br>*Interface: Matcher.findForbidden* | Return matches to GuardianEngine<br>*Interface: Matcher.findForbidden* | — | — |
| 3. Decide the alert | — | 1. Ignore allowlisted context (internal)<br>2. Check the 10-second duplicate window (internal)<br>*Interface: Not needed* | — | — | — |
| → Output State | — | Guardian cooldown = Active | — | — | — |
| 4. Alert the device | — | Dispatch alert to AlertDispatcher<br>*Interface: AlertSink.dispatch* | — | 1. Receive alert<br>2. Request a 200 ms vibration<br>*Incoming Interface: AlertSink.dispatch*<br>*Outgoing Interface: Vibrator.vibrate* | Receive vibration request, vibrate the device<br>*Interface: Vibrator.vibrate* |

Ma trận đầy đủ (kèm LiveScreen/LiveViewModel/ViolationLogger/SpeechRecognizer) nằm ở `sample/docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md`, mục 3.1.2.1.1.1.

---

## Self-Check

M1–M13 (định dạng ma trận) và S1–S8 (dòng state) ở `scenario-components-mapping.md` — Phase 3 Self-Check. Không nhân đôi ở đây. Quy tắc dòng state: xem thêm `rules/step-input-output-state.md`.
