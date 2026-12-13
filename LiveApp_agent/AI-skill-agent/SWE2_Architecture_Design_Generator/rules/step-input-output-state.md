# Input/Output State Rows — Ánh xạ dữ liệu SWE.1 vào ma trận

## Purpose

Scenario SWE.1 có **Input Data** (state hệ thống trước trigger) và **Output Data** (state sau khi hoàn tất). Chúng được ánh xạ vào Scenario Realization Matrix dưới dạng dòng *snapshot state* — không phải dòng tương tác.

---

## Matrix Row Placement

| Nhãn dòng | Vị trí | Nguồn SWE.1 |
|---|---|---|
| `Input State` | **Dòng đầu** — trước Step 1 | `Input Data` của scenario SRS |
| `→ Output State` | **Inline** — ngay sau step kích hoạt thay đổi state (không phải dòng cuối ma trận) | `Output Data` của scenario SRS |

Cả hai là **snapshot state**, **không mang Interface**.

---

## Khi nào thêm / bỏ

| Điều kiện | Hành động |
|---|---|
| `Input Data` có ≥1 giá trị khác `Any`/`Unchanged` | Thêm dòng `Input State` đầu ma trận |
| Mọi sub-field `Input Data` là `Any`/`Unchanged` | Bỏ hẳn dòng `Input State` |
| `Output Data` có ≥1 giá trị khác `Any`/`Unchanged` | Thêm `→ Output State` inline ngay sau step kích hoạt |
| Mọi sub-field `Output Data` là `Any`/`Unchanged` | Bỏ hẳn |
| Scenario không có `Input Data`/`Output Data` | Bỏ cả hai |

---

## Sub-field → Component Mapping

| Sub-field SRS | Ánh xạ tới | Nhận diện |
|---|---|---|
| **UI** | Component UI / Presentation | SAD 2.2: "screen", "composable", "banner", "overlay", "UiState" |
| **State** | Component SỞ HỮU miền state đó | Áp dụng State Domain Identification |
| **Audio** | Component điều phối âm thanh/ASR | SAD 2.2: "audio focus", "ASR", "microphone", "foreground service" |
| **Data** | Component quản lý/lưu loại dữ liệu đó | Áp dụng Data Domain Identification |
| `Any` / `Unchanged` | `—` | Luôn bỏ — không đưa vào ô nào |

---

## State Domain Identification

### Step 0 — Phân biệt Owner và User (BẮT BUỘC TRƯỚC TIÊN)

Trước khi khớp state với component, xác định component là **Owner** hay **User** của state đó.

| Vai trò | Định nghĩa | Từ khóa SAD 2.2 |
|---|---|---|
| **Owner** | Tạo, kiểm soát, có quyền đổi state. State không tồn tại nếu thiếu quyết định của component này | *"manages [X] state"*, *"controls [X]"*, *"decides [X]"*, *"reports [X]"* (nguồn gốc), *"maintains [X]"* |
| **User** | Nhận thông báo về state từ Owner và cache/phản chiếu. Giá trị do nơi khác tạo | *"monitors [X] via [Component]"*, *"receives [X] from"*, *"subscribes to [X]"*, *"collects [X]"*, *"publishes [X]"* (re-broadcast giá trị phản chiếu) |

**Quy tắc: luôn gán state cho Owner, không gán cho User.**

Nếu state thuộc hệ thống ngoài (vd trạng thái giao dịch do Google Play quyết định) → gán cho component External System đó. Không có cột trong ma trận → dùng Step 3 fallback qua SAD 2.3.

> **Lỗi thường gặp:** gán "Session state = LIVE" cho `LiveViewModel` vì nó expose `uiState`. ViewModel chỉ **phản chiếu** (User); owner của session state là `LiveEngine` (state machine phiên). Tương tự "Entitlement = PRO": owner là `EntitlementRepository`/`BillingManager` sau khi `verify-purchase` xác nhận, không phải màn hình Paywall.

### Step 1 — Đọc SAD Section 2.2
Quét mô tả component, chỉ dùng động từ **sở hữu**:
- **Dùng:** *"manages [X] state"* / *"maintains [X]"* / *"controls [X]"* / *"reports [X]"* (nguồn gốc)
- **KHÔNG dùng để gán ownership:** *"monitors [X]"* / *"receives [X]"* / *"subscribes to [X]"* / *"publishes [X]"* (re-broadcast)

### Step 2 — Khớp state với nhóm

| Nhóm state | Owner thật | Nhận diện trong SAD 2.2 |
|---|---|---|
| Trạng thái phiên (DRAFT/READY/PRECHECK/LIVE/PAUSED_*/FALLBACK/ENDED…) | `LiveEngine` / session state machine | *"manages session state"* |
| Trạng thái thực thi chức năng nội bộ (Guardian Armed/Cooldown, Teleprompter Scrolling/Paused) | Component thực thi chức năng | *"controls scrolling"*, *"manages guard state"* |
| Trạng thái thực thi trên hệ thống ngoài (giao dịch Play, kết quả AI) | External System / Backend component | SAD 2.2 của component đó: *"reports purchase state"*, *"returns script"* |
| Lỗi/sự cố | Component **phát hiện và sinh** lỗi (không phải nơi chuyển tiếp) | *"detects"*, *"generates error"* |
| Trạng thái ASR (Listening/Degraded/FALLBACK engine) | `AsrEngine` | *"manages recognition engine state"* |
| Tài nguyên nền tảng (audio focus, micro, mạng) | Component Platform cấp/định tuyến tài nguyên (`AudioManager`) | *"grants audio focus"* |
| Cấu hình / cài đặt người dùng | Component Settings/Preferences | *"stores settings"* |
| Entitlement / quota | `EntitlementRepository` (Data) | *"manages entitlement and quota"* |
| Trạng thái hiển thị UI (banner, viền đỏ, nút) | Component UI/Presentation | *"renders"*, *"UiState"* |

### Step 3 — Fallback (Owner không có trong ma trận)

**Branch A — Có đối tác interface trực tiếp trong ma trận:**
1. Tìm component trong ma trận **giao tiếp trực tiếp** với owner (theo SAD 2.3).
2. Tìm thấy → gán state cho component đó (dòng Component State).

**Branch B — Không có đối tác trực tiếp:**
1. Phân loại là **System State**.
2. Hiển thị bằng blockquote **phía trên** bảng, không phải dòng bảng:
   > **Input System State:** [mô tả state]

---

## Data Domain Identification

| Trường hợp | Hành động |
|---|---|
| `Any`/`Unchanged` | Luôn `—` |
| Giá trị dữ liệu được đặt tên và đổi | Tìm component Service/Data có SAD 2.2: *"stores [X]"*, *"persists [X]"*, *"reads/writes [X]"* |
| Không có component persist riêng | Gán component thực hiện đọc/ghi loại dữ liệu đó trong luồng scenario |
| Lưu trữ nền tảng (Room, DataStore) | Gán component Service **sở hữu miền dữ liệu**, không gán cho lớp lưu trữ chung |

---

## Cell Format

```
[State Name] = [Value]
```

Nhiều state trong cùng ô: `1. [State A] = [Value A]<br>2. [State B] = [Value B]`. Ô không liên quan: `—`.

---

## Column Scope Rule

Dòng state theo **cùng phạm vi cột** với dòng tương tác: chỉ component xuất hiện ở ≥1 dòng tương tác mới là cột state. Owner không có dòng tương tác → áp dụng Fallback (Step 3).

## Liên hệ với T-SEQ

Khi sinh T-SEQ: dòng `Input State` → dòng header `Input States: <Comp> = <state>; …`; state hệ thống (blockquote) → `System State: …`; dòng `→ Output State` → `Note: Output: <Comp> = <state>` trên hàng T-SEQ kích hoạt.

---

## Self-Check

| ID | Check | Nếu fail |
|----|-------|----------|
| S1 | SRS Input Data có giá trị khác `Any`/`Unchanged` → `Input State` là dòng đầu ma trận | Auto-fix: thêm dòng Input State |
| S2 | State hệ thống (owner không có trong ma trận, không có đối tác) → blockquote `> **Input System State:** ...` phía trên bảng | Auto-fix: đổi sang blockquote |
| S3 | `→ Output State` đặt **inline** ngay sau step kích hoạt (không ở cuối ma trận) | Auto-fix: chuyển vị trí |
| S4 | Sub-field `Any`/`Unchanged` hiển thị `—` (không copy text) | Auto-fix: thay bằng — |
| S5 | Dòng state không có Interface | Auto-fix: bỏ Interface |
| S6 | Fallback áp dụng đúng khi owner không có trong ma trận: Branch A (đối tác trực tiếp) → gán đối tác; Branch B → System State blockquote | Auto-fix: áp nhánh đúng |
| S7 | Dòng state chỉ dùng cột đã có (không thêm cột mới) | Auto-fix: áp fallback để gán lại cột đã có |
| S8 | State gán cho OWNER THẬT (động từ sở hữu trong SAD 2.2), không gán cho User. Kiểm tra: (a) state External → component External nếu có cột, không thì fallback; (b) session state → `LiveEngine`, không phải ViewModel; (c) component chỉ "monitors/publishes [X]" là User | Auto-fix: gán lại Owner (hoặc fallback) |
