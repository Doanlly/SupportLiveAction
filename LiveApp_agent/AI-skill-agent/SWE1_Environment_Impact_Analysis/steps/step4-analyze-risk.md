---
step: 4
name: analyze-risk
description: Xác định Risk cho 1 entry, suy trực tiếp từ Impact Type + Impact Description + Resource (STEP 2-3), có căn cứ trong scenario hoặc luật nền tảng Android
---

# STEP 4 — Analyze Risk

## Input của bước này

Output STEP 2 đã xác nhận (`Environment Group`, `Resource`) + output STEP 3 đã xác nhận (`Impact Type`, `Impact Description`, `Severity`) + cột **Android gate** của Resource trong `input/operating-environment-fields-reference.md`. Không tự sửa output STEP 1–3 — cần sửa thì hỏi chủ dự án.

## Nhiệm vụ

### 4a. Hai "lăng kính" Risk được phép

> **Chiều Risk mặc định vẫn là Scenario → Environment (Lens 1):** Risk mô tả **hậu quả mà việc THỰC THI scenario gây ra CHO Resource/môi trường** (hao pin, nóng máy, quá tải, tồn đọng, tranh chấp, trạng thái không nhất quán, dữ liệu nhạy cảm lọt xuống bộ nhớ) — không phải đánh giá "nếu Resource không đủ khả năng thì hành động thất bại" (đó là Environment → Scenario, thuộc mục *Technical Feasibility* của scenario, không thuộc Section 5).

**Lens 1 (mặc định):**

| Impact Type | Severity | Khung hậu quả do THỰC THI scenario gây ra cho Resource |
|---|---|---|
| Usage | Low | Dùng lặp lại/liên tục theo yêu cầu có thể gây hao mòn, tồn đọng, tăng tải hoặc nhiễu lên chính Resource đó |
| Constraint | Medium / High | Giữ ngân sách/tính liên tục/giới hạn trong thời gian dài có thể gây nóng máy, hao pin, tranh chấp tài nguyên, hoặc trạng thái không nhất quán tại thời điểm chuyển; vi phạm giới hạn cứng làm dữ liệu không được phép nằm lại trong bộ nhớ |

**Lens 2 (luật nền tảng Android — dùng CÓ ĐIỀU KIỆN):** Android chủ động chặn/giết/trì hoãn (Doze, OEM kill, FGS không start được từ nền, audio focus bị lấy, quyền bị thu hồi). Khi `Impact Description` tự tạo ra phơi nhiễm trước luật đó (ví dụ "for the whole LIVE session", "while the screen is off", "from a background trigger"), Risk được viết là **hậu quả lên Resource/hợp đồng với môi trường nếu hành vi không khớp luật**, và PHẢI nêu luật nền tảng trong mệnh đề lý do. Chỉ dùng Lens 2 khi đủ cả 3 điều kiện: (i) luật có trong cột Android gate của Resource đó; (ii) chính Impact Description nêu điều kiện tạo phơi nhiễm; (iii) hậu quả viết cụ thể, không chung chung. KHÔNG dùng Lens 2 để viết "máy đời cũ có thể không hỗ trợ" hay ước lượng tiêu thụ (đó là feasibility/resource estimation).

> **Không tự bịa tần suất/quy mô:** chỉ viện dẫn "lặp lại/liên tục/cả phiên" khi **chính Impact Description/Behavior/AC đã nêu** tính chất đó (ví dụ "for the whole LIVE session" nằm trong yêu cầu; ALTERNATE "không báo lặp trong 10 giây" là căn cứ giới hạn tần suất). Không thêm "nếu người dùng bấm liên tục", "nếu nhiều từ cấm liên tiếp" khi scenario chỉ mô tả MỘT lần. Case một lần, đơn giản, không lặp/không chuyển trạng thái/không dài hạn → mặc định `None identified.` kèm lý do.

### 4b. Cách viết Risk (ghi vào SRS, tiếng Anh)

Đúng 1 trong 2 dạng:

- **Có rủi ro thật** → `[risk content] - [reason why risk occurs]`: nêu **hậu quả cụ thể trước**, rồi mệnh đề lý do/điều kiện sau dấu ` - `. Không viết ngược (điều kiện trước, hậu quả sau) và không chỉ nêu điều kiện.
- **Không có rủi ro thật** → `None identified. <lý do ngắn, bám vào chính scenario>` — không ghi trơn "None identified." và không bịa rủi ro cho đủ ô.

Không dùng nguyên một câu mẫu chung cho mọi entry cùng Impact Type; câu Risk phải nhắc đúng Resource và hành vi của entry.

Ví dụ (không phải câu để chép nguyên):

- Vibration Motor (Usage; scenario nêu Output Audio "Microphone remains active"): `Mechanical noise from the vibration pulse may be picked up by the active microphone and degrade the next ASR partial results - because the vibration motor shares the device body with the built-in microphone, which stays active during the pulse.` *(Lens 1; hậu quả lên micro. "Built-in" là giả định A-nnn nếu SRS cho chọn micro ngoài.)*
- Room / SQLite database (Constraint, BR-004): `Audio or full transcript text could be persisted in local storage and breach BR-004 - because the violation record is written during LIVE while the ASR text stream contains the entire spoken sentence, not only the matched phrase.` *(Lens 1.)*
- CPU (Constraint, 300 ms): `Sustained real-time processing may raise device temperature and trigger thermal throttling that lengthens alert latency - because lookup and alert dispatch share the same SoC with continuous ASR and screen rendering for the whole LIVE session.` *(Lens 1; căn cứ "whole LIVE session" trong Description.)*
- Foreground Service (microphone) (Constraint, C2, function Lifecycle): `Holding the microphone service for the whole session may be ended by vendor battery management or by the Doze restrictions on background work - because a long-running service with the screen off is the pattern that battery optimizers target.` *(Lens 2: đủ (i)(ii)(iii); gate "Power management".)*
- Room / SQLite database (Usage, một lần ghi mỗi sự kiện): `None identified. Each scenario records a single small event row, and the 10-second suppression of the same term bounds repeated writes for that term.`

Nếu Resource quá chung để xác định hậu quả → ghi `ASSUMPTION A-nnn` (cách hiểu khuyến nghị) + Q-code và đi tiếp.

## Output của bước này (trình bày cho chủ dự án trước khi hỏi xác nhận)

```
Risk: ...
```
Kèm giải thích ngắn tiếng Việt: dùng Lens 1 hay Lens 2, căn cứ trong scenario là dòng nào, vì sao câu Risk bám đúng Resource + Impact Description này.

## Self-check (bắt buộc trả lời được cả 4 câu)

9. Risk có bám đúng Resource + Impact Description của entry này, hay đang chép một câu mẫu chung?
10. Risk đúng chiều Scenario → Environment (Lens 1), hoặc nếu là Lens 2 thì đã đủ 3 điều kiện (i)(ii)(iii) và nêu luật nền tảng ở mệnh đề lý do — không trượt thành "máy không đủ khả năng"/ước lượng tiêu thụ?
11. Căn cứ "lặp lại/liên tục/cả phiên" (nếu có) có nằm trong Impact Description/Behavior/AC không, hay là tình huống tự bịa? Không có căn cứ → phải là `None identified.`
12. Nếu Risk = `None identified.` — đã kèm lý do bám scenario chưa? Nếu có rủi ro — đã theo dạng `[hậu quả] - [lý do]` chưa?
