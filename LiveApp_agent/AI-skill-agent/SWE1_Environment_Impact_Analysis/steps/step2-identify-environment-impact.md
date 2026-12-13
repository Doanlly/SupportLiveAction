---
step: 2
name: identify-environment-impact
description: Xác định Environment Group và Resource Android cụ thể bị tác động, dựa trên Behavior đã xác nhận ở STEP 1
---

# STEP 2 — Identify Environment Impact

## Input của bước này

Output STEP 1 đã xác nhận (`Behavior`, `Action`, `Data`) + `Input Data` / `Given` / `Dependency` của scenario (để biết resource nào là tiền điều kiện do function khác sở hữu). Không tự sửa output STEP 1 — cần sửa thì hỏi chủ dự án, không âm thầm đổi.

## Nhiệm vụ

Trả lời: **"Behavior này sẽ làm thay đổi, sử dụng, hoặc phụ thuộc vào thành phần nào của Operating Environment (thiết bị Android)?"** (chiều Scenario → Environment, xem `SKILL.md`). Xác định `Environment Group` và `Resource`.

### 2a. Environment Group — 4 category cố định

| Environment Group | Subsection SRS | Behavior/Action tương ứng | Ví dụ LiveApp |
|---|---|---|---|
| **Hardware** | 5.1 Hardware Impact | Điều khiển/đọc phần cứng vật lý | vibrate, capture audio, play the Ting cue, keep the screen on, read battery level |
| **Operating System** | 5.2 Operating System Impact | Dùng dịch vụ/khả năng của Android, kể cả IPC cục bộ và phần mềm xử lý profile Bluetooth | foreground service microphone, audio focus, Doze/OEM, thermal status, permission, MediaSession |
| **Communication** | 5.3 Communication Impact | Dữ liệu rời thiết bị qua mạng IP hoặc kết nối Google Play | HTTPS tới Supabase Edge Function, Play Billing |
| **Memory / Storage** | 5.4 Memory / Storage Impact | Đọc/ghi/giữ dữ liệu | RAM index, Room, file model ASR, EncryptedSharedPreferences |

> **Communication vs Operating System:** gọi ra mạng IP (HTTPS, tải model) → Communication. Giao tiếp giữa các tiến trình trên cùng máy (IPC của Android tới dịch vụ nhận dạng, tới Play Store app) và phần mềm xử lý phím media/profile Bluetooth (profile phím media của Bluetooth) là phần mềm của hệ điều hành → **Operating System**, không phải Communication.

**Một Behavior có thể chạm nhiều Environment Group** — ví dụ "Record Violation Event" chạm Memory/Storage (Room); "Download Dictionary Delta" chạm Communication (HTTPS) và Memory/Storage (ghi Room). Mỗi group bị chạm → 1 entry riêng, đi qua STEP 3/4/5 độc lập với xác nhận riêng.

### 2b. Resource — tên cụ thể trong Environment Group đã chọn

Tra `input/operating-environment-fields-reference.md` để dùng đúng tên chuẩn (cột Resource) và đọc cột Description để chọn đúng. Không đủ căn cứ chọn tên cụ thể → dùng chính tên Environment Group làm giá trị mặc định, không bịa chi tiết.

| Environment Group | Cột đích khi ghi vào SRS | Ví dụ Resource |
|---|---|---|
| Hardware | `HW Element` | Microphone, Vibration Motor, Screen, Battery, CPU (SoC compute) |
| Operating System | `Resource Type` | Foreground Service (microphone), Audio Focus, Power management, MediaSession |
| Communication | `Resource Type` | HTTPS network (Wi-Fi or cellular), Google Play Billing |
| Memory / Storage | `Resource Type` | RAM, Room / SQLite database, Internal storage (app-private files) |

> **Lưu ý đặt tên:** `Resource Type` là TÊN CỘT chứa `Resource` (ví dụ "Room / SQLite database"), không phải `Environment Group` (ví dụ "Memory / Storage"). Hai khái niệm khác nhau dù trùng chữ.

Resource xác định được **không có trong file reference** → vẫn dùng tên thực tế (không ép vào dòng sai), nêu rõ "Resource mới chưa có trong reference" khi trình bày và đề xuất bổ sung dòng (Description / Responsibility / Android gate); chủ dự án quyết định có thêm vào file reference hay không.

### 2c. Scenario no-op — không chạm Environment Group nào

Then chỉ giữ nguyên trạng thái ("shall not raise an alert", "retain the current state") **và** mọi hạng mục Output Data (State/Audio/UI/Data) đều `Unchanged`/không đổi → no-op thật sự. Không tạo entry. Ghi vào danh sách "no-impact" của lượt chạy (QA Log) với lý do; không suy diễn impact giả. (Lưu ý: scenario không đổi gì ở Output nhưng vẫn *xử lý* đầu vào — ví dụ EDGE "Single-Syllable Term Matches Exactly Only" vẫn tra cứu chỉ mục trong RAM theo `Description` của UC và `When` — thì Behavior xử lý đó được tính ở 2g; chỉ khi KHÔNG có hành vi xử lý nào mới là no-op.)

### 2d. Hiển thị/cập nhật UI của chính app — không tính impact

Behavior chỉ **vẽ, cập nhật, bật/tắt thành phần UI của chính app trên chính màn hình** (banner, viền đỏ nhấp nháy ≤3 lần/giây, thẻ nhắc xanh, popover, enable/disable nút) → **không phải impact** lên bất kỳ group nào, kể cả Hardware: đó là đầu ra nội tại của SW trên UI nó tự quản lý, không phải đòi hỏi mới lên môi trường. Ngoại lệ: khi scenario yêu cầu khả năng màn hình ngoài việc vẽ UI — giữ sáng màn hình (`FLAG_KEEP_SCREEN_ON`), độ sáng cố định, khóa hướng ngang — thì đó là impact lên `Screen`.

### 2e. Tài nguyên do function khác sở hữu — không ghi lặp

Resource là **tiền điều kiện** (xuất hiện ở `Given`/`Input Data`, được chức năng khác bật — theo mục 2.2 Out of Scope của chính SRS) và scenario đang xét không làm gì thêm trên nó thì không tạo entry; ghi "Owned elsewhere: <Resource> → <Function>" vào danh sách tóm tắt (ví dụ Microphone và Foreground Service (microphone) của LiveGuardian thuộc LiveSessionLifecycle). Nếu scenario có Then/Output Data tự dùng thêm resource đó (ví dụ tự yêu cầu giữ micro) thì lại tính impact.

### 2f. Yêu cầu phủ định

Scenario nói SW KHÔNG làm gì ("shall not vibrate the device") → không tạo entry cho hành vi bị cấm đó. Nhưng nếu yêu cầu phủ định là **luật cứng** đặt giới hạn lên một resource (BR-004: không lưu âm thanh/toàn bộ transcript; C-3: không start FGS micro ở nền) → đó là impact loại Constraint lên resource bị giới hạn (STEP 3a).

### 2g. RAM — chỉ ghi khi SW *giữ* một tập dữ liệu

Biến trạng thái thông thường của một lần xử lý KHÔNG phải impact lên RAM. Chỉ ghi RAM khi scenario (hoặc Condition ở §3.1, FR nguồn) bắt SW **giữ một tập dữ liệu trong bộ nhớ trong suốt phiên hoặc một khoảng dài**: chỉ mục từ cấm (FR-LIVE-005), bộ đệm partial, model ASR đã nạp, trạng thái theo dõi nhiều phút (câu bắt buộc 15 phút). Không dự đoán dung lượng.

### 2h. CPU — chỉ ghi khi có ngân sách thời gian thực trong nguồn

`CPU (SoC compute)` chỉ trở thành Resource khi scenario có **ngân sách thời gian thực viết ra** trong AC hoặc NFR qua `Dependency` (≤300 ms p95, ≤500 ms p95, hồi phục ≤2 giây). Khi đó entry luôn là Constraint loại C1 (STEP 3a) và con số lấy nguyên văn từ nguồn. Không có ngân sách viết ra → không tạo entry CPU, không ước lượng "% CPU".

## Ví dụ (LD_GuardianAlert_UC_001_SC_MAIN_001, từ bảng STEP 1)

| Behavior | Kết quả STEP 2 |
|---|---|
| Flash Screen Border, Display Alert Banner | Không impact (2d: UI của chính app) |
| Vibrate Device | Hardware → `Vibration Motor` |
| Record Violation Event | Memory / Storage → `Room / SQLite database` (hai entry: Usage và Constraint do BR-004, xem STEP 3) |
| Detect phrase in the rule index (UC Description + Condition "rules loaded in memory") | Memory / Storage → `RAM` (2g) |
| AC "within 300 ms (p95)" + Dependency NFR-PERF-001 | Hardware → `CPU (SoC compute)` (2h) |
| Microphone active (Input Data) | Owned elsewhere: Microphone → LiveSessionLifecycle (2e) |

## Output của bước này (trình bày cho chủ dự án — 1 lần cho mỗi entry)

```
Environment Group: ...
Resource: ...
```
Kèm giải thích ngắn tiếng Việt: vì sao Behavior chạm group đó, vì sao chọn Resource đó; liệt kê riêng các Behavior bị loại (2c–2g) kèm lý do. Nếu tách nhiều entry, xin xác nhận cho **tất cả** entry trước khi entry nào đi tiếp.

## Self-check (bắt buộc cho MỖI entry/group)

4. Behavior này chạm Environment Group nào (liệt kê đủ) — hay là no-op (2c), chỉ vẽ UI của app (2d), tài nguyên do function khác sở hữu (2e), yêu cầu phủ định thuần (2f), biến trạng thái thường không giữ tập dữ liệu (2g) nên KHÔNG chạm group nào? CPU chỉ khi có ngân sách thời gian thực viết ra (2h)?
5. Resource cụ thể là gì, đã tra file reference chưa (nếu không xác định được, dùng tên group)?

Nếu không xác định được Environment Group phù hợp → nêu rõ đang thiếu gì, ghi `ASSUMPTION A-nnn` với cách phân loại khuyến nghị rồi đi tiếp (không dừng chờ).
