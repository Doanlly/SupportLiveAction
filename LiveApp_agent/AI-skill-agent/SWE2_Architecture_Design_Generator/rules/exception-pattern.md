# Exception Scenario Decomposition Pattern

## Điểm khác của Exception scenario

Scenario Exception theo mẫu **rút gọn** so với Main. Hệ thống phát hiện điều kiện lỗi và **từ chối thao tác** thay vì hoàn tất. Không có xử lý nghiệp vụ bình thường — thoát sớm sau khi phát hiện lỗi.

---

## Decomposition Pattern

```
Trigger (giống scenario Main)
  ↓ Detect Error Condition  ← thay các bước Validation thường
  ↓ Reject Operation
  ↓ Notify User (thông báo lỗi)
  ↓ UI Update (hiển thị trạng thái lỗi)
```

---

## KHÔNG tạo

Với exception scenario, KHÔNG tạo:
- Bước xử lý nghiệp vụ bình thường (không có `Call generate-script`, `Start Guardian`…)
- Bước cập nhật state cho trạng thái thành công (state phiên KHÔNG đổi sang LIVE; entitlement KHÔNG đổi sang PRO)
- Bước tương tác External System/Backend (không gọi Edge Function khi đã bị chặn ở client)

Ngoại lệ có chủ đích: exception xảy ra **sau** khi đã gọi (vd Edge Function trả lỗi/timeout, Google Play báo hủy mua) — khi đó "Detect Error" chính là nhận kết quả lỗi, và bước gọi đi vẫn thuộc scenario (mô hình như Main đến điểm lỗi, rồi mới tới Reject/Notify).

---

## Số bước điển hình

- Exception: **4–6 step** (Main: 8–12)
- Exception: **3–4 hàng ma trận** (Main: 5+)

---

## Ví dụ: "Generate rejected – weekly AI quota exhausted"

### Input scenario

```
Given:  Free plan, weekly AI quota = 0 remaining
When:   Seller taps "Tạo kịch bản"
Then:   SW rejects the request, shows quota-exhausted message with upgrade option
```

### Step 1 — Decomposition (5 step)

| Step ID | Processing Step |
|---|---|
| STEP-01 | Receive Generate Request |
| STEP-02 | Detect Quota Exhausted |
| STEP-03 | Reject Generate Request |
| STEP-04 | Publish Quota Error |
| STEP-05 | Display Quota Exhausted Message |

### Step Grouping → 3 hàng

```
Hàng 1: ScriptScreen nhận thao tác (G1 riêng)

Hàng 2: ScriptScreen gọi ScriptViewModel → GenerateScriptUseCase phát hiện + từ chối
        (G2 cross-component; STEP-03 nội bộ gộp bằng G3 vào ô GenerateScriptUseCase)

Hàng 3: GenerateScriptUseCase trả lỗi → ScriptViewModel phát UiState/UiEffect → ScriptScreen hiển thị
        (G6 completion)
```

### Ma trận kết quả

**Scenario ID:** LD_ScriptAI_UC_001_SC_EXCEPTION_001<br>
**Sequence ID:** LD_ScriptAI_UC_001_SQ_004<br>
**Description:** Generate request rejected because the weekly quota is exhausted. Trigger: Touch

| Step | ScriptScreen | ScriptViewModel | GenerateScriptUseCase |
|---|---|---|---|
| Input State | — | — | Weekly AI quota = 0 remaining |
| 1. Receive generate request | Capture the generate action from the user | — | — |
| 2. Detect quota exhausted and reject | Forward the generate request to ScriptViewModel<br>*Interface: ScriptViewModel.onGenerateClicked* | 1. Receive the generate request<br>2. Forward it to GenerateScriptUseCase<br>*Incoming Interface: ScriptViewModel.onGenerateClicked*<br>*Outgoing Interface: GenerateScriptUseCase.invoke* | 1. Receive the generate request<br>2. Detect that the weekly quota is exhausted (internal)<br>3. Reject the request (internal)<br>*Interface: GenerateScriptUseCase.invoke* |
| 3. Notify the user | Receive UI state, show quota-exhausted message with upgrade option (internal)<br>*Interface: ScriptViewModel.uiState* | Build error UI state and publish it to ScriptScreen<br>*Interface: ScriptViewModel.uiState* | — |

(Sequence ID số liệu minh họa; trong SAD thật theo thứ tự scenario của usecase.)

---

## Self-Check

- Không có bước nghiệp vụ, cập nhật state thành công, hay tương tác External/Backend thừa (trừ ngoại lệ có chủ đích ở trên).
- Exception điển hình chỉ cho 3–4 hàng ma trận.
- Scenario Exception luôn có hàng thông báo lỗi tới người dùng (UiState/UiEffect hoặc thông báo hệ thống) trừ khi SRS nói im lặng (ghi `A-nnn`).
