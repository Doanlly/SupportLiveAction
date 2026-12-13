---
step: 3
name: analyze-impact
description: Xác định Impact Type (Usage / Constraint), Impact Description, Severity cho 1 entry (Environment Group + Resource đã xác nhận ở STEP 2)
---

# STEP 3 — Analyze Impact

## Input của bước này

Output STEP 1 đã xác nhận (`Behavior`, `Action`, `Data`) + output STEP 2 đã xác nhận (`Environment Group`, `Resource`) + các trường scenario cần cho Constraint: `Acceptance Criteria`, `Dependency` (NFR), `Source reference`, `Priority`. Không tự sửa output STEP 1/2 — cần sửa thì hỏi chủ dự án.

## Nhiệm vụ

Xác định bản chất tác động của Behavior lên Resource (Impact Type), mô tả ở mức behavior/expectation (Impact Description), và tra Severity theo bảng cố định — không tự đánh giá cảm tính.

### 3a. Impact Type — đúng 1 trong 2 loại

> **Câu hỏi duy nhất:** *"Requirement này chỉ **dùng lại đúng khả năng sẵn có** của Resource (kể cả khi phải đổi trạng thái/tham số lúc chạy), hay **đòi Resource đáp ứng thêm một ngưỡng/bảo đảm/giới hạn** vượt hành vi mặc định?"* Bật/tắt/start/stop/acquire/request/vibrate/write/send bằng khả năng sẵn có vẫn là **Usage**; tham số của hành động (rung 200 ms, banner 5 giây) cũng là Usage vì không phải giới hạn đặt lên Resource.

| Impact Type | Định nghĩa | Dấu hiệu nhận biết (cần BẰNG CHỨNG viết trong scenario: AC, NFR qua Dependency, hoặc Source reference) | Ví dụ |
|---|---|---|---|
| **Usage** | Dùng khả năng sẵn có của Resource, kể cả đổi trạng thái/tham số runtime | Start/stop, acquire/release, vibrate, write/read/send, hold a data set | "Vibrate the device with one 200 ms pulse." |
| **Constraint** | Requirement bắt Resource đáp ứng một **ngân sách**, **tính liên tục**, hoặc **lệnh cấm/giới hạn cứng** vượt mặc định | **C1 Budget:** giới hạn số đo được đặt lên Resource (độ trễ tối đa, dung lượng tối thiểu, thời gian lưu giữ, mức tiêu hao, tần suất tối đa: ≤300 ms p95, ≥500 MB trống, ≤7 ngày, ≤20% pin/60 phút, 10 request/phút). **C2 Continuity:** Resource phải duy trì qua sự kiện vòng đời hệ điều hành hoặc suốt thời gian dài (cả phiên LIVE kể cả tắt màn hình; phục hồi ≤2 giây sau gián đoạn). **C3 Prohibition:** luật cứng cấm/giới hạn cách dùng Resource (C-1..C-4, BR-004, Live Mode offline) | "Complete the lookup within 300 ms (p95)."; "Store only the matched phrase, never audio." |

**Thứ tự quyết định** (từ trên xuống, dừng ở loại đầu tiên khớp):

1. Có ít nhất 1 trong C1, C2, C3 với bằng chứng trong scenario/NFR/Source? → **Constraint**.
2. Không → **Usage** (mặc định cho mọi tác động còn lại).

Không có bằng chứng viết ra (suy từ kinh nghiệm Android thôi) → KHÔNG được chọn Constraint; ghi nhận xét "có thể cần ngân sách X" vào QA Log (`Q-beh-nn`) thay vì nâng loại.

### 3b. Impact Description

Mô tả requirement đang yêu cầu environment làm gì, dựa trên Behavior + Resource. **Tra cột Responsibility của Resource trong `input/operating-environment-fields-reference.md`** để lấy động từ chức năng cụ thể; bám vào đó thay vì suy diễn tự do. Resource không có trong reference (case mới, xem STEP 2b) → viết dựa trên Behavior/Data đã có.

Luôn viết theo hướng `Scenario behavior → Environment expectation`, **SW làm chủ ngữ**, và **cả 2 loại đều mở bằng `The SW shall use [Resource] to ...`**:

| Impact Type | Cấu trúc câu |
|---|---|
| Usage | `The SW shall use [Resource] to [verb theo Responsibility] ...` |
| Constraint | `The SW shall use [Resource] to [verb] ... [giới hạn: within N ms (p95) / for the whole LIVE session / only ... and shall not ...]` — mọi con số lấy NGUYÊN từ AC/NFR/Source reference của scenario |

Không mô tả giải pháp thiết kế; không dự đoán mức tiêu thụ; không đánh giá thiết bị có đủ khả năng hay không.

- ✅ GOOD (Usage): `The SW shall use the Vibration Motor to vibrate the device with one 200 ms pulse when a severity 3 alert is raised.`
- ✅ GOOD (Usage): `The SW shall use the Room / SQLite database to record one violation event for each alert that is raised.`
- ✅ GOOD (Constraint, C1): `The SW shall use the CPU (SoC compute) to complete the prohibited-phrase lookup and alert dispatch within 300 ms (p95) after each ASR partial result is received.`
- ✅ GOOD (Constraint, C3): `The SW shall use the Room / SQLite database to store only the matched phrase, severity, term identifier and elapsed time of a violation, and shall not store audio or the full transcript.`
- ✅ GOOD (Constraint, C2): `The SW shall use the Foreground Service (microphone) to keep the microphone capture running for the whole LIVE session while the screen is off.`
- ❌ BAD: `Use Room to write SQLite.` (không có chủ ngữ "The SW shall"; nêu công nghệ thay vì tác động)
- ❌ BAD: `The SW shall use the CPU to run fast.` (không số, mơ hồ — Constraint phải có số từ nguồn)
- ❌ BAD: `The SW shall use RAM, about 40 MB, to hold the index.` (dự đoán tiêu thụ; con số bịa)
- ❌ BAD: `The SW shall use the Microphone only on Android 14 or later.` (đánh giá khả thi/phiên bản thiết bị, không phải Impact)
- ❌ BAD: `... to switch from the current state to X.` ("current state" mơ hồ — chỉ dùng "from Y" khi Y là giá trị cụ thể lấy từ Given/Data thật)

**Văn phong (ghi vào SRS, tiếng Anh):** viết đầy đủ, tự nhiên — không "e.g." (→ "for example"), không nối 2 động từ bằng dấu gạch chéo (→ "store and retain"), không viết tắt thông thường; thuật ngữ kỹ thuật chuẩn (ASR, RAM, CPU, JWT) giữ nguyên.

### 3c. Severity — tra bảng cố định (không tự đánh giá)

| Impact Type | Điều kiện | Severity |
|---|---|---|
| Usage | luôn | **Low** |
| Constraint | mặc định | **Medium** |
| Constraint | **hoặc** (H-a) bất kỳ scenario trong `Requirement ID` có `Priority = Critical`, **hoặc** (H-b) bất kỳ scenario đó có `Source reference` trích `C-1..C-4` hoặc `BR-004` | **High** |

STEP 3 cho Severity **tạm thời** theo scenario đang xét; Severity **chốt ở STEP 5** khi danh sách Requirement ID của bảng đã đủ (gộp thêm scenario Critical → nâng lên High bằng `patch-field`). `write_impact_table.py --mode check` kiểm lại quy tắc này trên toàn file. Không xét thêm "feature mất hoàn toàn hay không".

## Ví dụ

```
Impact Type: Constraint
Impact Description: The SW shall use the CPU (SoC compute) to complete the prohibited-phrase lookup and alert dispatch within 300 ms (p95) after each ASR partial result is received.
Severity: High   (scenario MAIN_001 có Priority = Critical → H-a)
```

## Output của bước này (trình bày cho chủ dự án trước khi hỏi xác nhận)

```
Impact Type: ...
Impact Description: ...
Severity: ...
```
Kèm giải thích ngắn tiếng Việt: vì sao chọn Impact Type đó (bằng chứng C1/C2/C3 nằm ở đâu trong scenario), và Severity là tra bảng 3c (H-a/H-b nếu nâng High).

## Self-check (bắt buộc trả lời được cả 3 câu bằng chính nội dung đã có)

6. Theo thứ tự quyết định 3a, Impact Type nào khớp trước? Nếu Constraint: bằng chứng C1/C2/C3 là dòng nào của scenario (AC, NFR, Source reference)?
7. Impact Description có đúng chiều "Behavior → Environment expectation", mở bằng `The SW shall use ...`, không lẫn giải pháp thiết kế/dự đoán tiêu thụ/đánh giá khả thi không? Có bám đúng Responsibility đã tra không? Mọi con số có nằm nguyên văn trong nguồn không?
8. Severity đã tra đúng bảng 3c chưa (Usage → Low; Constraint → Medium, hoặc High theo H-a/H-b)?

Nếu không xác định được Impact Type rõ ràng → chọn Usage (mặc định), ghi `ASSUMPTION A-nnn` + Q-code, đi tiếp.
