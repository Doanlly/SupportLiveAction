# SWE.2 SAD — Dynamic Design (3.2 Software Modes · 3.3 Concurrency Model · 3.4 Resource Usage)

Sinh 3 mục động của SAD: **3.2 Software Modes**, **3.3 Concurrency Model**, **3.4 Resource Usage** cho app Android Kotlin + Jetpack Compose "Trợ lý Đạo diễn Livestream" (`LD`).

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md` (ràng buộc C-1…C-4, BR-004, NFR-PERF-001, quyết định công nghệ) và `rules/sad-text-format.md` (định dạng bảng).

**Quy tắc nền (áp dụng mọi phase):**
- Chat với chủ dự án: **tiếng Việt**. Nội dung ghi vào SAD: câu chuẩn tắc, tên mode/thread/component/interface tiếng **Anh**; diễn giải ngắn tiếng Việt chỉ ở cột `Notes`.
- **KHÔNG có tài liệu hệ thống cấp trên để chờ.** Mọi con số/quyết định thiếu căn cứ → agent tự đề xuất và ghi `ASSUMPTION A-nnn` vào QA Log. `T.B.D` chỉ dùng khi đó là quyết định sản phẩm của chủ dự án.
- Output chỉ là bảng Markdown (TEXT-ONLY). Không sinh sơ đồ state/thread (xem `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`).

---

## Invocation

```
/sad-dynamic-design
```
hoặc chỉ định đường dẫn:
```
/sad-dynamic-design
- SRS: ../../docs/SWE.1/LD_SWE1_<Function>_SRS.md
- SAD: ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
```
SAD được sửa tại chỗ (in place). Vùng đệm `input/`, `output/` chỉ dùng khi chủ dự án chỉ định.

---

## Step 0 — Quét thư mục trước khi hỏi

Chạy song song 3 Glob: `../../docs/SWE.1/LD_SWE1_*_SRS.md`, `../../docs/SWE.2/LD_SWE2_SAD_*.md`, `../../src/**/build.gradle.kts` (để biết có mã nguồn hay chưa). Fallback: `input/**/*.md`.

Hỏi **trong một lần AskUserQuestion** (nếu đủ 1 ứng viên cho mỗi mục thì chỉ xác nhận, không hỏi lại):
- **SAD file** (có sẵn 2.2/2.3/2.4/3.1; ứng viên đầu = Recommended) + `Custom path`
- **SRS file** (ứng viên đầu = Recommended) + `Custom path`

> AskUserQuestion cần 2–4 lựa chọn; "Other" tự thêm, KHÔNG tự thêm.

---

## Output Format Rules

- Checklist hiển thị dạng Markdown thường (không bọc code block). Icon: ✅ OK · ❌ NG (đã tự sửa) · ⚠️ Warning (cần người xem).
- Compact: OK chỉ đếm trong dòng tổng; NG/Warning liệt kê ID + mô tả. Mọi checklist kết thúc bằng `**Result: X ✅ OK | Y ❌ NG | Z ⚠️ Warning**`.

## Session State

| Biến | Ý nghĩa |
|---|---|
| `SRS_PATH`, `SAD_PATH`, `FUNCTION_NAME` | Đường dẫn và tên function (dòng 3 header SAD, PascalCase) |
| `QA_LOG_PATH` | `../../docs/SWE.2/QA/<Function>_QA_Log.md` (tạo nếu chưa có theo `qa-log.md`) |
| `COMPONENTS` | MAIN từ 2.2.1 `{id, name, layer, type}` + RELATED từ 2.2.2 |
| `SCENARIOS` | Scenario/Usecase từ SAD 3.1 (ID, trigger, Input/Output State) |
| `NFR_LIST` | Ràng buộc hiệu năng/tài nguyên lấy từ SRS (NFR-PERF-*, C-*, BR-*) |
| `MODES_DRAFT`, `CONCURRENCY_DRAFT`, `RESOURCES_DRAFT` | Nháp từng mục |
| `APPROVED_SECTIONS` | Mục đã duyệt |
| `SRC_MODULE_PATHS`, `THREAD_DATA`, `RESOURCE_HINTS` | Chỉ có khi `../../src` tồn tại (status ≠ `no_source`) |

---

## Phase 1 — Phân tích đầu vào

1. **Đọc SAD**: 2.2.1/2.2.2 (component + layer), 2.3 (quan hệ: `Flow Subscription`, `Callback Dependency`, `Platform API Dependency`, `Backend API Dependency` cho biết ranh giới luồng), 2.4 (interface có `suspend`/Flow), 3.1 (cột `Note: thread=...` trong T-SEQ, Input/Output State của ma trận), và 3.2–3.4 nếu đã có.
2. **Đọc SRS function** (`SRS_PATH`) và tìm trong nguồn gốc (đường dẫn ở LIVEAPP_PROFILE §1) các mục cần: máy trạng thái phiên §5.2, NFR hiệu năng/pin/bộ nhớ §6, ràng buộc C-*. Gom vào `NFR_LIST` (ID + giá trị nguyên văn). Không có giá trị → ghi `—`, quyết định ở Phase 4.
3. **Nguồn mã (chỉ khi có `../../src`)**: xác định module (`ui`, `live-engine`, `asr`, `matcher`, `dict-store`, `sync`, `billing`) ứng với MAIN component, rồi chạy:
   ```
   py -3 -I tools/get_service_threads.py --src ../../src/<module>
   py -3 -I tools/get_resource_hints.py --src ../../src/<module>
   ```
   Cả hai trả JSON gọn (không đọc `.kt` thô). `status: no_source` → ghi 1 ASSUMPTION "chưa có mã nguồn, mọi số liệu 3.3/3.4 là ước lượng thiết kế" và đi tiếp, **không dừng**.
4. **Nguồn hiệu chỉnh (thứ tự ưu tiên)**: SRS/NFR → SAD → `THREAD_DATA`/`RESOURCE_HINTS` → hiểu biết Android chuẩn (developer.android.com: SpeechRecognizer chạy trên main thread, FGS type `microphone`, Doze/App Standby…). Không cần truy cập mạng.

**Self-check Phase 1**

| ID | Check | Auto-fix |
|---|---|---|
| SC-1 | SAD có ≥1 MAIN component ở 2.2.1 | ❌ dừng, báo thiếu 2.2 |
| SC-2 | SAD 3.1 có ≥1 scenario (nếu không: chỉ dùng SRS, Warning) | ⚠️ |
| SC-3 | SRS đọc được (hoặc ghi rõ "dùng nguồn gốc") | ⚠️ |
| SC-4 | `NFR_LIST` có ≥1 ràng buộc; không có → ASSUMPTION | ⚠️ ghi A-nnn |
| SC-5 | Trạng thái mã nguồn (`ok` / `no_source`) đã ghi | tự ghi |

Hiển thị tóm tắt: function, số MAIN/RELATED, số scenario, `NFR_LIST`, trạng thái mã nguồn. Hỏi: "Đúng chưa? Gõ **proceed** hoặc nêu chỉnh sửa."

---

## Phase 2 — 3.2 Software Modes

**Cột:** `Mode | Description | Entry Condition | Exit Condition | Behavior`.

### Chiều chế độ của LiveApp (chọn chiều mà function THỰC SỰ phụ thuộc)

| Chiều | Giá trị gợi ý | Nguồn |
|---|---|---|
| Trạng thái phiên | `DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE` (giữ nguyên mã) | SRS §5.2 |
| Quyền lợi (entitlement) | `Free` (30 phút/phiên, BR-003), `Pro`, `Pro (offline cached ≤ 7 ngày)` (FR-PAY-002) | SRS |
| Kết nối | `Online`, `Offline` (Live Mode chạy hoàn toàn offline, NFR-PERF-001) | SRS |
| ASR | `Primary`, `Fallback` (lỗi liên tiếp → đổi engine) | SRS |
| Vòng đời app | `Foreground`, `Background` (FGS chỉ start khi foreground, C-3) | SRS C-3 |

ID/giá trị trên lấy từ SRS nguồn làm ví dụ — **luôn đối chiếu SRS của function đang làm**.

### Quy tắc

| ID | Quy tắc |
|---|---|
| M1 | Mode = trạng thái hành vi bền vững của phần mềm khiến hành vi function đổi, KHÔNG phải màn hình/animation. Chỉ liệt kê mode ảnh hưởng function này (không chép nguyên máy trạng thái phiên) |
| M2 | Mỗi mode có `Entry` và `Exit` cụ thể: tên sự kiện/state/interface (vd "LiveEngine publishes `LIVE`", `AsrEngine.partials` lỗi ≥3 lần/60 s), không dùng "khi cần" |
| M3 | Mode trạng thái phiên giữ nguyên mã SRS (UPPER_SNAKE); mode chiều khác đặt tên PascalCase ngắn |
| M4 | `Behavior` nêu cái gì bật/tắt/đổi (component nào hoạt động, tính năng nào bị chặn), đo kiểm được |
| M5 | Có mode khởi tạo (ghi trong `Entry`: "App start"/"mặc định"); không mode mồ côi — mọi mode (trừ cuối vòng đời) đều có đường thoát |
| M6 | Mode ghép (vd `LIVE` + `Offline`) không tạo dòng riêng nếu hành vi không đổi; chỉ tạo khi `Behavior` khác |
| M7 | Điều kiện mơ hồ: agent tự chọn phương án phổ biến + ASSUMPTION. Chỉ hỏi (Q-beh, `T.B.D`) khi là quyết định sản phẩm |

### Ví dụ (LiveGuardian)

| Mode | Description | Entry Condition | Exit Condition | Behavior |
| --- | --- | --- | --- | --- |
| Armed | Guardian nghe partial result | `LiveEngine` arms Guardian khi phiên vào `LIVE` | Phiên rời `LIVE` | Mỗi partial được match; cảnh báo theo severity |
| Cooldown (per entry) | Một entry vừa cảnh báo | Cảnh báo cho entry | Sau 10 s | Entry đó bị bỏ qua; entry khác vẫn cảnh báo |
| FallbackAsr | ASR chuyển engine dự phòng | Lỗi ASR ≥3 lần trong 60 s | Người dùng/engine phục hồi | Guardian vẫn chạy trên kết quả của engine mới |

**Self-check Phase 2:** M1 mỗi mode có Entry+Exit · M2 không placeholder · M3 tên mode không trùng · M4 mã trạng thái phiên khớp SRS · M5 mỗi mode mơ hồ có ASSUMPTION · M6 Behavior không rỗng.

Hiển thị bảng → AskUserQuestion (single-select): **Approve** · **Edit** (gõ sửa ở Other) · **Skip section**. Lưu `MODES_DRAFT`.

---

## Phase 3 — 3.3 Concurrency Model

**Cột:** `Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism`.

**Step 3.0 — Gieo từ nguồn:** nếu `THREAD_DATA` có (`Dispatchers.*`, `newSingleThreadContext`, `limitedParallelism`, HandlerThread, Executors, Service `foregroundServiceType`, scope `viewModelScope`/`CoroutineScope(`) → mỗi mục là một dòng ứng viên. Nếu `no_source` → gieo từ 2.3 (mỗi `Flow Subscription`/`Callback Dependency`/`Platform API Dependency` là dấu hiệu một ranh giới luồng) và từ T-SEQ (`Note: thread=…`).

### Quy tắc

| ID | Quy tắc |
|---|---|
| T1 | **Main thread**: một dòng. Compose, `viewModelScope` (`Dispatchers.Main.immediate`), `StateFlow` UiState. Cấm I/O, cấm matching, cấm `runBlocking` trên Main |
| T2 | **Worker dispatcher**: `Default` (CPU: matcher, parser), `IO` (Room, file, mạng). Trạng thái mutable dùng chung giữa nhiều coroutine → **confine** vào 1 luồng bằng `limitedParallelism(1)` (vd Matcher thread giữ cooldown map) |
| T3 | **Foreground Service + audio**: FGS `foregroundServiceType=microphone` (chỉ start khi foreground, C-3) chạy lifecycle trên Main. `AudioRecord` đọc trên luồng riêng ưu tiên `URGENT_AUDIO`. `SpeechRecognizer` PHẢI tạo/gọi trên Main và callback cũng về Main → ghi rõ hop sang Matcher thread. `SherpaOnnxAdapter`: luồng inference riêng |
| T4 | **Callback delivery**: callback framework (`RecognitionListener`, `AudioManager` focus, `MediaSession`, `NetworkCallback`, `BillingClient` listener) tới trên luồng nào của framework → ghi thread nhận + dispatcher được chuyển sang. Mỗi ranh giới luồng = một dòng `async` trong T-SEQ |
| T5 | **Flow/Channel xuyên luồng**: khai báo `capacity` + `BufferOverflow` trong cột `Sync Mechanism`. Quy ước: partial result = `DROP_OLDEST` (bản mới thay bản cũ); alert/violation event = `SUSPEND` hoặc buffer đủ lớn (không được mất); UiState = `StateFlow` (conflated). Không dùng buffer vô hạn ở đường nóng |
| T6 | **Đồng bộ**: thứ tự ưu tiên *confinement* > snapshot bất biến > `Atomic*` > `Mutex` > `synchronized`. Không giữ lock qua điểm suspend. Mỗi `Shared Resources` có đúng 1 `Sync Mechanism` |
| T7 | **Gộp**: 1 dòng cho mỗi bối cảnh luồng/dispatcher của một nhóm component; không liệt kê từng coroutine. Thread timer/period (checkpoint 5 s, FR-LIVE-015) thuộc dòng IO nhưng ghi `Trigger/ Period` |

**Tên thread:** `[Component][Role] thread` (vd `Matcher thread`, `AudioCapture thread`, `AsrInference thread`); dispatcher chuẩn giữ nguyên tên (`Main`, `IO`).

### Ví dụ

| Thread | Owning Component | Type | Priority | Trigger/ Period | Shared Resources | Sync Mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| Main | LiveScreen, LiveViewModel | Main dispatcher | UI | UiState update | UiState | StateFlow (single writer) |
| AudioCapture thread | AsrEngine | Dedicated thread (AudioRecord) | URGENT_AUDIO | Liên tục khi phiên LIVE | PCM ring buffer | Confined; không chia sẻ |
| Matcher thread | GuardianEngine, Matcher | Dispatchers.Default (limitedParallelism(1)) | Normal | Mỗi partial result | Phrase index (read-only), cooldown map | Confined to one thread; partials: Flow `DROP_OLDEST`, capacity 8 |
| IO | ViolationLogger | Dispatchers.IO | Background | Mỗi violation; checkpoint 5 s | Room database | Room transaction |

**Self-check Phase 3:**

| ID | Check |
|---|---|
| T1 | Có đúng 1 dòng Main; không component nào làm I/O/matching trên Main |
| T2 | Mọi component MAIN có thread hoặc nằm trong dòng của thread nào đó |
| T3 | Mỗi `Shared Resources` có `Sync Mechanism`; trạng thái mutable không bị 2 luồng ghi |
| T4 | Mọi Flow xuyên luồng có capacity + BufferOverflow |
| T5 | Callback framework có ghi thread nhận (đặc biệt `SpeechRecognizer` = Main) |
| T6 | Không dòng trùng bối cảnh luồng; tên thread theo quy ước |

Quyết định thiết kế chưa chắc (vd capacity, có cần luồng riêng không) → ASSUMPTION A-nnn; chỉ Q-des khi lựa chọn đổi hành vi nhìn thấy được. Hiển thị bảng → approve/edit/skip. Lưu `CONCURRENCY_DRAFT`.

---

## Phase 4 — 3.4 Resource Usage

**Cột:** `No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes`. Mỗi dòng của 3.3 có một dòng ở đây (cùng tên thread); thêm dòng "Task" cho việc nặng không chiếm thread riêng (nạp trie, tải model ASR).

### Gợi ý từ mã nguồn (`RESOURCE_HINTS`, nếu có)

| Gợi ý | Dùng để |
|---|---|
| `*_MS`/`*_INTERVAL`/`*_PERIOD` | CPU steady (chu kỳ ngắn → cao hơn) |
| `*_TIMEOUT_MS` | Thời gian peak |
| `MAX_*`, `*_SIZE`, `*_CAPACITY` | RAM buffer/cache |
| `mutableMapOf`, `ArrayDeque`, `LruCache`, `ConcurrentHashMap` | Áp lực heap |
| Số HandlerThread/Executor | Số stack luồng (≈0.5 MB resident/luồng) |

### Ước lượng nền (thiết bị tham chiếu: tầm trung 4 GB RAM, 8 nhân, API 31+; ghi thành **một** ASSUMPTION `A-nnn`)

| Loại luồng | RAM (MB) | CPU steady | CPU peak |
|---|---|---|---|
| Main (Live screen, phần incremental) | 1–2 | 3–8 % | 20 % |
| Dispatchers.Default / Matcher (trie ~5k mục) | 2–10 | 1–3 % | 5–10 % |
| Dispatchers.IO (Room, checkpoint) | 1–4 | < 1 % | 5–10 % |
| AudioCapture (16 kHz, PCM16) | ~1 | 1–2 % | 3 % |
| ASR `SpeechRecognizer` (phần app) | ~2 | 1–2 % | 5 % |
| ASR on-device (Sherpa-ONNX, nếu chọn) | 50–150 (theo model) | 15–30 % | 50 % |

**Quy tắc cộng:** RAM tính **process-aware** — luồng cùng process dùng chung heap, cộng RAM sở hữu riêng + stack; KHÔNG tính baseline process (Compose, Hilt, Room runtime). CPU: mỗi luồng độc lập, `% của một nhân tham chiếu`; dòng tổng **cộng Steady**, **không cộng Peak** (peak không xảy ra đồng thời — nói rõ trong Notes nếu có ngoại lệ).

**Hệ số điều chỉnh:** kích thước model/index (số mục từ điển × ~100 B/nút trie); tần suất partial (~2–5 lần/s → số lần match/s); độ dài phiên (không rò rỉ: heap không tăng theo thời gian phiên); pin (FGS microphone + màn hình bật nên CPU steady thấp là mục tiêu).

**Constraint Reference:** dạng `<NFR-ID>: <RESOURCE> ≤ <VALUE>` lấy từ SRS (vd `NFR-PERF-001: partial → alert ≤ 300 ms p95`). Không có ràng buộc SRS → agent đề xuất ngân sách `CPU steady ≤ 15 % (ASSUMPTION A-nnn)`. `T.B.D Q-spec` chỉ khi ngân sách là quyết định sản phẩm (vd mục tiêu hao pin/giờ).

### Ví dụ

| No. | Thread / Task | Component | RAM (MB) | CPU % (Steady) | CPU % (Peak) | Constraint Reference | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Matcher thread | Matcher | 8 | 1 | 5 | NFR-PERF-001: alert ≤ 300 ms p95 | ASSUMPTION A-009: trie ~5k mục |
| 2 | Dictionary delta sync (Task) | DictionaryStore | 4 | 0 | 10 | FR-DICT-002: không sync khi LIVE | ASSUMPTION A-0nn: chỉ chạy ngoài LIVE |

**Self-check Phase 4:**

| ID | Check |
|---|---|
| R1 | Mỗi thread ở 3.3 có dòng ở 3.4 (tên khớp) |
| R2 | RAM/CPU là số hoặc khoảng đã chọn 1 giá trị; không để trống |
| R3 | CPU Peak ≥ CPU Steady |
| R4 | Dòng nặng (model, index) có ghi nguồn con số (hint/ASSUMPTION) |
| R5 | `Constraint Reference` đúng định dạng hoặc ASSUMPTION; ID NFR/C/BR có trong SRS |
| R6 | Có dòng tổng (Steady cộng, Peak không cộng) trong Notes hoặc dòng cuối |
| R7 | Không mâu thuẫn ràng buộc cứng: không mạng khi LIVE, không lưu âm thanh (BR-004) |
| R8 | Chỉ một ASSUMPTION thiết bị tham chiếu, các dòng dùng chung |

Hiển thị bảng → approve/edit/skip. Lưu `RESOURCES_DRAFT`.

---

## Phase 5 — Ghi vào SAD

Dùng **Edit tool**. Với mỗi mục đã duyệt:
- Tìm `## 3.2 Software Modes`, `## 3.3 Concurrency Model`, `## 3.4 Resource Usage`; thay nội dung từ sau heading tới heading kế tiếp, giữ heading.
- Chèn đúng 1 dòng trống giữa heading và bảng, 1 dòng trống sau bảng. Tiêu đề cột đúng nguyên văn như trên (tool và review đọc theo tiêu đề).
- Xóa placeholder in nghiêng `*[...]*`.

**Self-check ghi:** W1 cả 3 mục có ≥1 dòng dữ liệu · W2 tiêu đề cột đúng · W3 không còn placeholder · W4 tên thread/component khớp 2.2/3.3 · W5 mọi ASSUMPTION đã có dòng trong QA Log.

**Tổng kết cuối:** function, các mục ✅/⏭️, số ASSUMPTION mới (A-nnn…A-mmm), mục cần người xem.

---

## Q&A / ASSUMPTION Log

Giao thức: `.claude/commands/qa-log.md`. Ghi NGAY vào `QA_LOG_PATH` (bảng Assumptions, mã `A-` kế tiếp sau mã lớn nhất hiện có) — không gom cuối phiên.

| Trigger | Xử lý |
|---|---|
| Phase 2, M7: điều kiện mode là quyết định sản phẩm | Q-beh, `T.B.D`, hỏi chủ dự án |
| Phase 2/3/4: agent tự chọn mode, số luồng, capacity, ngân sách | ASSUMPTION (không hỏi) |
| Phase 3, T-rule: lựa chọn đổi hành vi người dùng thấy | Q-des, đề xuất sẵn phương án khuyến nghị |
| Phase 4: ngân sách tài nguyên là quyết định sản phẩm | Q-spec, `T.B.D` |

## Error Handling

| Tình huống | Xử lý |
|---|---|
| SAD/SRS không tìm thấy | Báo lỗi, xin đường dẫn lại |
| SAD thiếu 2.2.1 | Dừng, báo cần chạy `component-generator` trước |
| Tool trả `no_source` | Ghi ASSUMPTION, tiếp tục |
| Edit thất bại | Hiện lỗi, đưa nội dung để dán tay |
| Mục 3.2–3.4 đã có dữ liệu | Hỏi "Ghi đè?" trước khi thay |

## Mẹo phân tích

- Đi theo đường nóng NFR-PERF-001: audio → ASR → partial queue → Matcher → UiState/UiEffect; mỗi mũi tên là một ranh giới luồng cần dòng ở 3.3.
- Sync/billing/dictionary delta là tác vụ ngoài LIVE (WorkManager/IO); đừng đưa vào mode `LIVE`.
- Không mặc định đúng: on-device Vietnamese sẵn trên mọi máy, tắt beep bằng `STREAM_SYSTEM` (SRS E.4).
