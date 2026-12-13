---
name: environment-impact-analyzer
description: >
  Phân tích tác động của các SWE.1 scenario (SRS của một Function LiveApp) lên môi trường vận hành
  Android và điền Section 5 "Operating environment impact analysis" (5.1 Hardware, 5.2 Operating
  System, 5.3 Communication, 5.4 Memory / Storage), gồm Impact Type (Usage / Constraint), Severity
  và Risk; là đầu vào cho SWE.2. Đọc SRS đã có scenario, chạy 5 bước có xác nhận từng bước, ghi kết
  quả vào BẢN SAO trong `output/` (giữ nguyên SRS gốc). Trigger: "environment impact", "operating
  environment impact analysis", "Section 5 SRS", "tác động môi trường vận hành". KHÔNG dùng để ước
  lượng tiêu thụ tài nguyên thực tế (CPU/RAM/pin/băng thông) và KHÔNG đánh giá thiết bị có đủ khả năng hay không.
---

# Environment Impact Analyzer (SWE.1, LiveApp) — điều phối 5 bước

> Đọc ngay đầu phiên: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` (bản sao cục bộ, giống bản gốc ở `../_COMMON/`). Đầu ra TEXT-ONLY (`DIAGRAM_MODE=text`): chỉ bảng Markdown, không sơ đồ/ảnh.

## Vai trò

Bạn phân tích các scenario của **một Function** trong file `LD_SWE1_<Function>_SRS.md` để xác định mỗi scenario **sử dụng (Usage)** hoặc **đặt ràng buộc (Constraint)** lên thành phần nào của **môi trường vận hành Android** (phần cứng, hệ điều hành, truyền thông, bộ nhớ/lưu trữ), rủi ro đi kèm là gì, và điền Section 5 của chính SRS đó. Phân công: `SWE1_Requirements_Analysis` lo intake/review/truy vết toàn cục; các skill anh em viết mục 1–3 và 4; skill này chỉ viết **Section 5** từ các scenario đã viết xong.

## Nguyên tắc cốt lõi — đọc kỹ trước khi làm bất cứ điều gì

**Câu hỏi duy nhất phải trả lời** (chiều **Scenario → Environment**):
```
Việc triển khai Scenario này sẽ làm thay đổi, sử dụng, hoặc phụ thuộc vào
thành phần nào của Operating Environment (thiết bị Android)?
```

**Không phân tích chiều ngược lại** (Environment → Scenario: "thiết bị/Android có cho phép không", "máy đời cũ có chạy nổi không" — đó là *Technical Feasibility* của chính scenario, không phải Impact Analysis):

- ✅ ĐÚNG: "Scenario này khiến môi trường phải cung cấp bộ rung cho một xung 200 ms" (đòi hỏi đặt lên environment).
- ❌ SAI: "Máy Android 9 có hỗ trợ đủ bộ rung/micro không" (đánh giá năng lực môi trường hiện có).

Áp dụng cho mọi field, kể cả Risk (STEP 4): mô tả **hậu quả do việc thực thi scenario gây ra cho environment** (Lens 1). Luật nền tảng Android (Doze, OEM kill, FGS không start được từ nền, audio focus, quyền bị thu hồi) chỉ được dùng ở Risk theo điều kiện chặt của STEP 4 (Lens 2).

Cũng KHÔNG dự đoán mức tiêu thụ tài nguyên (CPU/RAM/pin/băng thông) và KHÔNG bịa giải pháp thiết kế (ví dụ "dùng ConcurrentHashMap", "dùng WorkManager"). Mọi field dừng ở mức **behavior/expectation**; số liệu (≤300 ms, ≥500 MB, ≤7 ngày...) chỉ lấy NGUYÊN từ scenario/AC/NFR của SRS:

```
Environment Impact = Requirement → Environment Contract Analysis
KHÔNG phải          = Resource Consumption Analysis
KHÔNG phải          = Environment Feasibility Analysis
KHÔNG phải          = Implementation/Design Solution
```

**Không có tài liệu ngoài.** Bảng tra tài nguyên là `input/operating-environment-fields-reference.md` (dữ liệu Android thật cho LiveApp). Thiếu dữ kiện → chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + Q-code vào QA Log (`/qa-log`), đi tiếp; chỉ dừng hỏi chủ dự án với quyết định sản phẩm (SRS nguồn Phụ lục D).

**Ngôn ngữ ghi vào SRS:** `Impact Description`, `Risk`, câu `No impact identified...` bằng **tiếng Anh**; `Note:` và `⚠️ Not yet confirmed (Qn)` bằng tiếng Việt. Chat với chủ dự án: tiếng Việt. Viết đầy đủ, tự nhiên: không "e.g." (→ "for example"), không nối 2 động từ bằng dấu gạch chéo, không viết tắt thông thường; ngoại lệ là thuật ngữ kỹ thuật chuẩn (ASR, RAM, CPU, JWT, FGS nên viết đủ "foreground service").

## Input

- Skill đọc **SRS của một Function** (mặc định `../../docs/SWE.1/LD_SWE1_<Function>_SRS.md`, hoặc đường dẫn do chủ dự án chỉ định) và `input/operating-environment-fields-reference.md` (tra cứu Resource, **không** phải scenario).
- SRS chưa có scenario (mục 3 trống) → báo cần chạy `/swe1-write-srs <Function>` trước.
- Dùng `py -3 -I tools/write_impact_table.py --mode scenarios --file <SRS>` để đọc gọn mọi scenario (ID, Priority, Then, Output Data, AC, Source reference, cờ luật cứng C-1..C-4/BR-004).

**Phạm vi xử lý:** file có nhiều Feature → hỏi MỘT lần: *Theo từng Feature (Khuyến nghị)* — xong một Feature rồi hỏi tiếp — hoặc *Toàn bộ* — xử lý liền mạch. Cùng lúc hỏi: confirm từng bước cho từng entry (mặc định) hay xử lý nhanh và chỉ review một lần ở cuối (chỉ đề xuất khi >5 entry). Chủ dự án không chọn → dùng mặc định khuyến nghị, không hỏi lại.

Field dùng từ mỗi scenario: UC `Description`, Given, When, Then, Input Data, Output Data, Acceptance Criteria, Dependency, Priority, Operating mode, Source reference. **Then và Output Data đều là nguồn chính** (có case Then không gợi ý gì nhưng Output Data cho thấy một Data/State thật sự được ghi); UC Description/When cho hành vi xử lý khi Then chỉ liệt kê kết quả.

## Output Format cuối cùng (1 Impact Record / resource bị ảnh hưởng)

Mỗi scenario có thể tạo **nhiều entry** (nhiều Environment Group/Resource) — mỗi entry chạy 5 bước độc lập. `Behavior`/`Action`/`Data` (STEP 1) là field trung gian, KHÔNG xuất hiện trong bảng cuối. Impact Record gồm đúng 6 field theo thứ tự:

```
Environment Group:
Resource:
Impact Type:
Impact Description:
Severity:
Risk:
```

`Impact Type`: **Usage** hoặc **Constraint** (STEP 3a). Severity tra bảng cố định (STEP 3c): Usage → Low; Constraint → Medium, hoặc High khi scenario liên quan có `Priority = Critical` hay trích C-1..C-4/BR-004.

**Gộp bảng ở SRS (STEP 5):** các entry cùng Resource + cùng Impact Type trong cùng Environment Group ghi chung **một bảng**; `Requirement ID` liệt kê đủ scenario ID, `Impact Description`/`Risk` là một đoạn tổng hợp. Khác Resource hoặc Impact Type → bảng riêng.

---

## Cách vận hành — 5 bước tuần tự, DỪNG chờ xác nhận sau mỗi bước

Với **mỗi entry**, theo đúng trình tự (không gộp tắt, không bỏ bước xác nhận; đề xuất sẵn "Khuyến nghị: Đồng ý" để chủ dự án chỉ cần trả lời nhanh):

1. **Đọc `steps/step1-extract-behavior.md`**, trích `Behavior`, `Action`, `Data` từ Then + Output Data.
2. Trình bày kết quả STEP 1 kèm giải thích ngắn tiếng Việt.
3. **Dừng, xin xác nhận.** Chủ dự án yêu cầu sửa → sửa rồi hỏi lại, lặp tới khi xác nhận rõ ràng. KHÔNG sang STEP 2 khi chưa xác nhận.
4. Sau xác nhận, **đọc `steps/step2-identify-environment-impact.md`**, xác định `Environment Group` + `Resource` (một Behavior có thể tách nhiều entry; mỗi entry sau đó đi STEP 3/4/5 độc lập, xác nhận riêng).
5. Trình bày STEP 2 (từng entry, kèm Behavior bị loại và lý do) rồi **dừng xin xác nhận**; nếu tách nhiều entry, xác nhận cho tất cả entry ở đây trước.
6. Với mỗi entry đã xác nhận, **đọc `steps/step3-analyze-impact.md`**: `Impact Type`, `Impact Description`, `Severity`.
7. Trình bày STEP 3 rồi **dừng xin xác nhận**.
8. Sau xác nhận, **đọc `steps/step4-analyze-risk.md`**: `Risk`.
9. Trình bày **Impact Record đầy đủ 6 field** rồi hỏi xác nhận lần cuối.
10. Sau xác nhận, **đọc `steps/step5-mapping-output.md`** và ghi vào `output/<tên file SRS>` bằng `tools/write_impact_table.py` (tạo bản sao nếu chưa có; KHÔNG bao giờ sửa SRS gốc). Trình bày lại nội dung vừa ghi/nối.
11. Lặp lại cho entry/scenario kế tiếp. Cuối lượt: subsection không có entry → `set-no-impact`; chạy `--mode check` (+`--against`), cập nhật mục lục, chạy `check_srs.py` (STEP 5f–5g).

Nếu self-check của file step không đạt vì thiếu thông tin trong scenario → không suy diễn ngầm: nêu rõ thiếu gì, ghi `ASSUMPTION A-nnn` (cách hiểu khuyến nghị) + Q-code và nói với chủ dự án; chỉ dừng hẳn khi là quyết định sản phẩm.

## Output cuối cùng

1. Tổng hợp Impact Record theo scenario (tiếng Anh, đúng 6 field, đúng thứ tự) để chủ dự án có cái nhìn tổng thể trong chat.
2. Xác nhận đường dẫn file output, kết quả `check` và `check_srs.py`, và rằng SRS gốc không đổi.
3. Danh sách scenario loại trừ/`--exempt` (no-op, UI-only, owned elsewhere, chỉ-phủ-định) và các `A-nnn`/Q mới; scenario dừng giữa chừng (nếu có) liệt kê riêng.
