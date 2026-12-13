# SWE.3 Guideline — Step 4: Define Dynamic Design (bản tự chứa, LiveApp)

## Purpose

Xác định các Software Unit (Step 3) cộng tác lúc chạy ra sao để hiện thực từng SWE.1 use case được cấp phát cho component. Kết quả hoàn thiện SDD §4 Dynamic Design.
Dynamic Design tổ chức **theo SWE.1 Use Case**, không theo unit: mỗi use case = một subsection `4.1.x` bao phủ đủ 4 loại scenario Main / Alternate / Edge / Exception.
Mỗi sequence là một khối **T-SEQ** (text — `text-sequence-format.md`).

## Step 4.1: Define Sequences

### Objective

Với mỗi SWE.1 use case: sự kiện kích hoạt, các lời gọi giữa block (dùng đúng tên method/Flow trong 3.x.6), giá trị trả về, và post-condition quan sát được.

### Input

- Unit List + Unit ID (§2.2), Non-unit (§2.3); Interface Specification mọi unit liên quan (3.x.6) — tên method/signature chính xác
- SWE.1 scenarios (Main / Alternate / Edge / Exception); SWE.2 Sequence ID (cross-reference)
- SRS màn hình S01–S14 (khi use case chạm UI) — `ui-behaviour-rules.md`

### Activity

1. **Main**: trace mọi **Then** của SWE.1 Main Scenario về một message cụ thể giữa các block; ghi Args → Return từng call và post-condition cuối. Cấp `SEQ_[UC_ID]_Main_<FlowName>_DD`.
2. **Alternate**: xác định điểm phân kỳ so với Main (unit nào phát hiện điều kiện alternate); luồng rẽ nhánh, kết quả trả khác. Cấp `SEQ_[UC_ID]_Alt_<FlowName>_DD`.
3. **Edge**: xác định unit phát hiện boundary (pre-condition hoặc range §5); phản ứng + kết quả truyền về caller. Cấp `SEQ_[UC_ID]_Edge_<FlowName>_DD`.
4. **Exception**: lỗi được phát hiện, lan truyền và xử lý qua các unit; xác nhận unit phát hiện + error code khớp bảng Error Handling (3.x.6); chứng minh state không đổi khi trả lỗi
   (no partial side effects). Cấp `SEQ_[UC_ID]_Exc_<FlowName>_DD`.

### Output (ví dụ rút gọn — dạng T-SEQ đầy đủ ở `text-sequence-format.md`)

```text
4.1.1 LD_LiveGuardian_UC_001: Raise alert on forbidden phrase
4.1.1.1 Main — LD_LiveGuardian_UC_001_SC_MAIN_001
  SWE2: LD_LiveGuardian_UC_001_SQ_001   SWE3: SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD
  Flow: GuardianEngine[ext] -> DetectForbiddenPhraseUseCase.findForbidden(partialText, index) -> List<MatchHit>
4.1.1.4 Exception — LD_LiveGuardian_UC_001_SC_EXCEPTION_001
  SWE3: SEQ_LD_LiveGuardian_UC_001_Exc_IndexNotReady_DD
  Flow: ... findForbidden(...) -> DetectionResult.Failure(INDEX_NOT_READY); Post-condition: dedupe state unchanged
```

### Rules

- Mỗi use case của component có đúng một subsection 4.1.x, đủ 4 loại scenario; loại thiếu = "Not applicable" + justification, không bỏ im lặng.
- Tên method trong T-SEQ copy **chính xác** từ 3.x.6; lệch → sửa ở một trong hai artifact trước khi baseline (chọn artifact nào là quyết định của user).
- T-SEQ không được thêm lời gọi giữa unit mà Interface Specification của bên gọi/bên được gọi không có.
- Mọi message phải hợp lệ theo bảng policy giao tiếp (`interaction-policy.md` §1) và AR-01.
