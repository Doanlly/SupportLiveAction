# Bước 1: Extract & Classify Given Conditions

## Nhiệm vụ
Với mỗi Scenario trong scope, tách Given thành các **atom** (điều kiện nguyên tử) rồi phân loại từng atom. `dep_scan extract --atoms` đã in sẵn bảng atom (mở rộng Condition) — việc của bước này là **phân loại** và đánh dấu.

## Cách tách Given thành atom
Given có dạng:
```
The session is in LIVE state <br>AND the effective rules contain the severity 2 term "tốt nhất"
```
1. Tách theo `<br>` và `AND` (chữ hoa) → mỗi vế một atom.
2. **Mở rộng Condition (mục 3.1):** nếu một vế đúng bằng tên một Condition ở mục 3.1, thay nó bằng các mục đánh số trong cột Description của Condition đó. Ví dụ Condition "The session is in LIVE state" = `1. Session state = LIVE. 2. ASR is running and delivering partial/final text. 3. The effective dictionary rules (BR-001) are loaded in memory` → **3 atom**, không phải 1. (Một Condition thường gộp nhiều loại điều kiện: trạng thái phiên + dịch vụ ASR + dữ liệu luật.)
3. EDGE/EXCEPTION có thêm điều kiện biên/lỗi → tách riêng, đánh dấu `(boundary)`/`(failure)`. Thường self-contained, **trừ khi gọi tên một state/data có tên riêng** mà có đúng một scenario khác tạo ra nó.
4. **Kiểm When-trigger (bổ sung cho app hướng sự kiện):** nếu When là sự kiện do dịch vụ/scenario khác phát ra (vd "The system receives an ASR partial result" ← dịch vụ ASR; "the repeat milestone is reached" ← Timeline) mà Given chưa nêu nguồn đó, thêm atom loại Service (vd "ASR is running and delivering partial/final text"). Sự kiện do người dùng hoặc "hệ thống phát hiện" mà không scenario nào phát ra → không tạo atom.
5. Đối chiếu atom với `Input Data / State` của chính scenario; lệch nhau (Given nói LIVE, Input State nói PRECHECK) → ghi nhận xét cho tác giả SRS (`Q-spec`), không tự sửa.

## Phân loại từng atom

| Loại | Ý nghĩa | Cần match? |
|---|---|---|
| Self-contained | Môi trường/thiết lập chung không do scenario nào tạo (vd "Operating mode = Normal", "Live Mode screen displayed") | ❌ |
| External state | Một trạng thái cụ thể do hành động nào đó tạo (vd `Session state = LIVE`, `Guardian state = Listening`, `ASR state = Running`) | ✅ |
| Data existence | Một dữ liệu/giá trị đã được lưu/tạo (vd "a saved script exists", "the effective rules are loaded in memory") | ✅ |
| Service availability | Một dịch vụ/giao diện/nguồn sự kiện đã sẵn sàng (vd "ASR is running and delivering partial/final text", "the Play Billing connection is available") | ✅ |
| Context-provided | Atom do **thực thể trong mục 2.1** (EXT-… Data store/Hardware/Actor/External service) cung cấp, không phải scenario (vd "the dictionary contains the severity 3 term …" ← `EXT-DICT`) | ❌ (ghi EXT-id) |

Quy tắc nhanh: chế độ vận hành chung → Self-contained · "Feature/State X đã ở trạng thái Y" → External state · "[data] exists/saved/loaded" → Data existence · "[service] is running/available/delivering" → Service availability · nội dung do thực thể 2.1 giữ → Context-provided.

**Mutable / multi-source state:** nếu một External state có thể do **nhiều scenario** đặt (điển hình `Session state = LIVE`: đặt bởi *Bắt đầu Live* từ PRECHECK, bởi *Resume sau FALLBACK*, bởi *Resume sau PAUSED_INTERRUPTED*) → vẫn là External state (✅) nhưng đánh `(mutable)` để Bước 2 áp quy tắc đa nguồn (quy tắc L1).

## Output Bước 1
Bảng cho từng Scenario (giữ số thứ tự atom đúng như `dep_scan extract --atoms` — Bước 3 tham chiếu atom theo số này):

| SC ID | # | Atom | Loại | Cần match? |
|---|---|---|---|---|
| LD_GuardianAlert_UC_001_SC_MAIN_001 | 1 | Session state = LIVE | External state (mutable) | ✅ |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | 2 | ASR is running and delivering partial/final text | Service availability | ✅ |
| LD_GuardianAlert_UC_001_SC_MAIN_001 | 4 | The term exists in the effective rules of the session … | Context-provided (EXT-DICT) | ❌ |

Tổng kết: "X atom tổng, Y self-contained/context-provided, Z cần match với Then của scenario khác."

**Chờ chủ dự án xác nhận bảng phân loại → sang Bước 2 (Match).** Quyết định phân loại do agent tự đề xuất (không có tài liệu ngoài để hỏi); ghi `A-nnn` nếu phân loại không hiển nhiên.
