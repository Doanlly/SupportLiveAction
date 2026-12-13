# Step Grouping — Chuyển STEP-XX thành hàng ma trận

## Objective

Cầu nối giữa phân tích Step 1–4 và ma trận Step 5: quy định khi nào nhiều STEP-XX gộp thành một hàng, khi nào giữ hàng riêng.

**Ý chính:** thứ tự hàng = thứ tự thực thi theo đồ thị phụ thuộc component, KHÔNG phải thứ tự số STEP. STEP-ID chỉ là nhãn phân tích theo chủ đề. Ma trận phải phản ánh cách component thật sự tương tác lúc chạy.

> Ví dụ: STEP-05 "Receive Generate Request" (ViewModel) có thể chạy *trước* STEP-02 "Validate Weekly Quota" (UseCase) vì Screen gọi ViewModel TRƯỚC rồi ViewModel mới gọi UseCase kiểm tra quota. Hàng ma trận theo thứ tự thực thi.

---

## Grouping Rules

| Rule | Điều kiện | Kết quả |
|---|---|---|
| **G1 – UI trigger = hàng đầu riêng** | STEP-01 (Receive [X] Request / thao tác người dùng / sự kiện giọng nói / sự kiện hệ thống) luôn là hàng đầu | Một hàng, chỉ component kích hoạt (UI, Platform, hoặc System actor) |
| **G2 – Cross-component call = ranh giới hàng** | STEP-XX có Caller ≠ Owner (cần interface) tạo hàng riêng | Hàng hiện CẢ component gọi VÀ component nhận |
| **G3 – Bước nội bộ liên tiếp, cùng owner = gộp được** | Hai hay nhiều STEP-XX liên tiếp cùng Owner và Interface = N/A (ô ghi `Interface: Not needed`) | CÓ THỂ gộp thành danh sách đánh số trong ô owner |
| **G4 – Tương tác External System = ranh giới hàng** | STEP-XX trách nhiệm External System đứng một mình | Hàng riêng |
| **G5 – Chuỗi gọi = một hàng** | Hai hay nhiều lời gọi cross-component liên tiếp tạo một hành động logic (A→B→C), kể cả External System là nút cuối | CÓ THỂ gộp một hàng hiện mọi component |
| **G6 – Giai đoạn hoàn tất = gộp được** | Cập nhật state cuối (nội bộ) + publish event + UI subscriber làm mới tạo thành một "completion" | CÓ THỂ gộp vào hàng cuối |

---

## G4 vs G5

**G5 thắng G4** khi bước External System là nút cuối của chuỗi A→B→C. Chỉ áp dụng G4 khi bước External System không có lời gọi cross-component đứng trước để nối chuỗi.

> `ScriptRepository → generate-script → AI provider` là một hành động logic "sinh kịch bản" → **G5** (một hàng, ba component).
> Nếu `Google Play` tự gửi kết quả mua hàng về độc lập → **G4** (hàng riêng).

---

## Grouping Decision Summary

```
STEP là trigger (UI/Voice/System)            → Hàng riêng (G1)
STEP có lời gọi cross-component              → Ranh giới hàng (G2), hiện cả hai phía
STEP nội bộ, cùng owner với bước kề          → Gộp vào hàng kề (G3)
STEP là chuỗi A→B→C                          → Có thể một hàng (G5; G5 > G4)
STEP là cập nhật state cuối + thông báo      → Gộp vào hàng cuối (G6)
```

---

## Example: 9 STEP-XX → 5 hàng ma trận (ScriptAI generate-script)

```
STEP-01  Receive Generate Request (ScriptScreen, UI trigger)
         → Hàng 1 riêng (G1)

STEP-02  Receive Generate Request from ScriptScreen (ScriptViewModel)
STEP-03  Show Loading State (ScriptViewModel/ScriptScreen)
         → Hàng 2: cross-component ScriptScreen → ScriptViewModel (G2);
           entry step cùng owner với bước sau được gộp (G3)

STEP-04  Validate Weekly Quota (GenerateScriptUseCase, nội bộ)
STEP-05  Send Generate Request to ScriptRepository (GenerateScriptUseCase → ScriptRepository)
         → Hàng 3: validate nội bộ (G3) + gọi repository (G2)

STEP-06  Call generate-script Edge Function (ScriptRepository → generate-script)
STEP-07  Generate Script Text (generate-script → AI provider)
         → Hàng 4: chuỗi A→B→C (G5); `generate-script` chỉ có Incoming IF, không có Outgoing tới AI provider (R10)

STEP-08  Update Script Draft State (ScriptViewModel, nội bộ)
STEP-09  Refresh Script Editor (ScriptScreen nhận UiState)
         → Hàng 5: completion (G6): cập nhật state + publish + UI refresh
```

Kết quả: 5 hàng — trigger (G1) · Screen→ViewModel (G2) · validate + gọi repo (G3+G2) · Repo→Edge Function→AI (G5) · completion (G6).

## Ví dụ chuỗi phản ứng Platform (Guardian)

`SpeechRecognizer → AsrEngine → GuardianEngine` (partial result đẩy lên) là chuỗi sự kiện bất đồng bộ: mỗi mũi tên là một hàng riêng (G2) vì mỗi hop có interface khác (`RecognitionListener.onPartialResults`, `AsrEngine.partials`), không gộp thành G5 (G5 chỉ cho một hành động logic có relay thuần).

---

## Self-Check

G1–G7 ở `scenario-components-mapping.md` — Phase 3 Self-Check. Không nhân đôi ở đây.
