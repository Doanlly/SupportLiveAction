---
step: 1
name: extract-behavior
description: Trích xuất Behavior, Action, Data từ Then + Output Data của scenario
---

# STEP 1 — Extract Behavior

## Input của bước này

Trường `Then` và `Output Data` (State / Audio / UI / Data) — **cả 2 đều là nguồn chính**, không phải Output Data chỉ để bổ sung tên khi Then viết chung chung. Có case Then không gợi ý thao tác dữ liệu nào nhưng Output Data lại cho thấy một Data/State thực sự được ghi (ví dụ Then chỉ nói "raise the alert", Output Data/Data nói "One violation event recorded") — đây là Behavior chỉ phát hiện được qua Output Data. Luôn đọc cả 2 trước khi kết luận.

Đọc thêm: `Description` của UC (dòng `Description: The SW shall ...`) và `When` — khi Then chỉ liệt kê kết quả quan sát được, **hành vi xử lý** (ví dụ tra cứu chỉ mục từ cấm cho mỗi partial) nằm ở UC Description/When, và scenario "không báo" (ALTERNATE/EDGE) vẫn có hành vi xử lý đó dù Output không đổi. Đọc thêm `Given`, `Input Data`, `Acceptance Criteria`, `Dependency`, `Source reference`, `Priority` chỉ để hiểu ngữ cảnh: chúng dùng ở STEP 2 (loại trừ) và STEP 3 (Constraint/Severity).

Dùng `py -3 -I tools/write_impact_table.py --mode scenarios --file <SRS>` để in gọn mọi scenario (ID, Priority, Then, Output Data, AC, Source reference) thay vì đọc cả file.

## Nhiệm vụ

Trả lời: **"Then + Output Data mô tả hành vi hệ thống nào, qua thao tác gì, trên dữ liệu/entity nào?"** — phân rã thuần túy nội dung, CHƯA xác định environment/resource nào bị ảnh hưởng (việc đó ở STEP 2). Một scenario thường có nhiều Behavior độc lập (hiển thị UI, rung, ghi sự kiện, đổi trạng thái...): liệt kê **từng Behavior một**, mỗi Behavior trích đúng 3 field.

### 1a. Behavior (System Behavior)

Tên ngắn dạng `[Verb] [Object]` tóm tắt một hành vi mà Then/Output Data mô tả (ví dụ "Vibrate Device", "Record Violation Event", "Display Alert Banner").

### 1b. Action

Loại thao tác cụ thể lên resource — căn cứ chọn Impact Type ở STEP 3. Suy từ động từ chính trong Then:

| Động từ trong Then / Output Data | Action |
|---|---|
| store, save, persist, record, checkpoint, log, cache, write | Write Data |
| load, restore, read, resume | Read Data |
| send, request, sync, download, upload, verify, purchase | Transmit Data |
| vibrate, play, capture, keep the screen on, drive an output | Control Hardware |
| start, stop, pause, acquire, release, register, switch state | Change State |
| hold, keep loaded, retain for the session | Hold Data |
| check, read the state of, observe (battery, thermal, connectivity, permission) | Observe State |
| display, show, flash, highlight (chỉ vẽ UI của app) | Display UI |

Không khớp dòng nào → dùng dạng `[Verb] Data` hoặc `[Verb] State` ngắn nhất, bám đúng động từ trong Then, không ép vào dòng có sẵn nếu sai nghĩa. `Display UI` được ghi nhận để STEP 2d loại trừ có chủ đích, không bị bỏ sót ngầm.

### 1c. Data

Tên cụ thể của dữ liệu/entity bị thao tác, lấy trực tiếp từ Then hoặc Output Data (ví dụ "Violation Event", "Alert Banner", "ASR Error Count"). Then chung chung mà Output Data rõ hơn → ưu tiên tên trong Output Data.

## Ví dụ (scenario `LD_GuardianAlert_UC_001_SC_MAIN_001`, rút gọn)

```
Then:  The SW shall flash the screen border red
       The SW shall vibrate the device
       The SW shall display the banner "Đã nói: trị dứt điểm → Hãy nói: hỗ trợ cải thiện"
Output Data / Data: One violation event recorded (term id, severity 3, elapsed time, matched text only)
```

| Behavior | Action | Data |
|---|---|---|
| Flash Screen Border | Display UI | Red Border Flash |
| Display Alert Banner | Display UI | Alert Banner |
| Vibrate Device | Control Hardware | 200 ms Vibration Pulse |
| Record Violation Event | Write Data | Violation Event |

## Output của bước này (trình bày cho chủ dự án trước khi hỏi xác nhận)

```
Behavior: ...
Action: ...
Data: ...
```
(lặp lại cho từng Behavior) kèm giải thích ngắn tiếng Việt: động từ nào trong Then/Output Data dẫn tới Action đó; Behavior nào chỉ thấy được qua Output Data. Kết thúc bằng câu đề xuất: "Khuyến nghị: Đồng ý — sang STEP 2".

## Self-check (bắt buộc trả lời được cả 3 câu bằng chính nội dung scenario)

1. Then + Output Data mô tả những hành vi hệ thống nào (Behavior) — đã đọc Output Data chứ không chỉ Then chưa?
2. Mỗi hành vi ứng với loại Action nào?
3. Dữ liệu/entity cụ thể nào bị thao tác (Data)?

Nếu Then + Output Data quá mơ hồ để xác định một trong 3 field (ví dụ chỉ ghi T.B.D) → ghi `ASSUMPTION A-nnn` (cách hiểu khuyến nghị) + Q-code vào QA Log, nêu rõ cho chủ dự án rồi đi tiếp; chỉ dừng hẳn khi là quyết định sản phẩm.
