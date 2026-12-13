# Bước 5: Resolve câu hỏi mở và giả định (LiveApp)

## Nhiệm vụ
Đóng các mục mở trong `docs/SWE.1/QA/LD_SWE1_QA_Log.md` khi chủ dự án trả lời: `A-nnn` (ASSUMPTION agent tự chọn — `Open`), `Q-spec-nn`, `Q-beh-nn` (`Open`), `Q-prod-nn` (`⏭ T.B.D` — quyết định sản phẩm). Đánh giá mức ảnh hưởng, patch đúng chỗ, không re-analysis thừa.

## Input
- QA Log (lọc cột Function = Function đang làm); câu trả lời của chủ dự án (1 hoặc nhiều câu, hoặc lệnh `auto-resolve`).
- SRS nguồn (read-only) khi `auto-resolve`.

---
## Bước 1 — SCAN: liệt kê mục còn mở
Đọc QA Log, hiển thị 2 danh sách riêng:
```
📋 Q-spec / Q-beh / Q-prod còn mở:
──────────────────────────────────────────────
[Q-beh-01] LiveGuardian — khi ASR lỗi trong lúc cảnh báo severity 3
           Tham chiếu: LD_GuardianAlert_UC_001_SC_EXCEPTION_001 — Then / AC
[Q-prod-02] BillingEntitlement — khung giá  (⏭ T.B.D, không chặn)
──────────────────────────────────────────────
Tổng: X mục | Gợi ý auto-resolve từ SRS nguồn: Y mục

🔶 ASSUMPTION đang Open (đã ghi vào SRS bằng giá trị cụ thể, chờ chủ dự án xác nhận):
──────────────────────────────────────────────
[A-001] LiveGuardian — FALLBACK trong ≤1 s  (SC_EXCEPTION_001 AC1)
──────────────────────────────────────────────
Tổng: Z assumption Open
```

## Bước 2 — ASSESS: phân loại Impact Level
**Nhận diện loại câu trả lời:** *Confirmed* (thông tin chắc chắn, chính thức — mặc định nếu chủ dự án không nói rõ) hay *Assumption mới* (chủ dự án nói "tạm coi là", "giả định"...). Không rõ → hỏi trước khi patch, KHÔNG đoán. Loại câu trả lời quyết định Status ghi vào QA Log; không ảnh hưởng cách phân Level.

| Level | Tên | Dấu hiệu | Xử lý |
|---|---|---|---|
| **L1** | Fill | Chỉ thay/điền con số hoặc giá trị — cấu trúc Given/When/Then không đổi | Patch trực tiếp |
| **L2** | Refine | Nội dung field nào đó của SC hiện có đổi (Given/When/Then/Output/AC) nhưng số SC không đổi | Patch + chạy lại Checklist Bước 3 cho SC bị ảnh hưởng |
| **L3** | Restructure | Thêm/xóa Scenario, hoặc đổi Given của nhiều SC, hoặc UC cần Scenario mới | Re-run Bước 2/3/4 cho phần ảnh hưởng |
| **L4** | Invalidate | Câu trả lời mâu thuẫn assumption ở Bước 1 — trigger/logic cốt lõi sai | Re-run từ Bước 1 (hoặc Bước 2 nếu chỉ UC sai) |

Hỏi theo thứ tự, dừng ở câu đầu "Có": Q1 chỉ điền/đổi giá trị, cấu trúc G/W/T giữ nguyên? → L1 · Q2 nội dung field của SC hiện có đổi, số SC không đổi? → L2 · Q3 cần thêm/xóa ≥1 SC? → L3 · Q4 assumption gốc/trigger path sai? → L4.

## Bước 3 — PREVIEW: hiển thị thay đổi trước khi ghi
Header `📝 PATCH PREVIEW [L1 — Fill]`; câu trả lời là assumption mới → thêm tag `[Assumption]` để chủ dự án thấy nội dung sắp ghi chưa phải xác nhận chính thức. Mỗi field: `Trước:` / `Sau:`; cuối ghi `Version: 0.1 → 0.2`.
```
📝 PATCH PREVIEW [L1 — Fill]
Feature: GuardianAlert | File: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md (section 3.2)
SC: LD_GuardianAlert_UC_001_SC_EXCEPTION_001
  Field: Acceptance Criteria
    Trước: "1. The session state shall change to FALLBACK within 1 second ..."
    Sau:   "1. The session state shall change to FALLBACK within 2 seconds ..."
Version: 0.1 → 0.2
```
**L2:** như trên cho nhiều field; thêm dòng `⚠️ Review Checklist Bước 3 sẽ chạy lại cho SC_xxx sau khi patch`.
**L3:** `📝 IMPACT ANALYSIS [L3 — Restructure]` liệt kê `✏️ SC_x cập nhật` / `➕ SC_y thêm mới` / `✏️ UC Scenario dự kiến`, nêu scope re-run (Bước 2 + Bước 3 + Bước 4) và hỏi confirm scope.
**L4:** `🚨 IMPACT ANALYSIS [L4 — Invalidate]`: nêu assumption gốc BỊ SAI (kèm `_(Ref: ID)_` căn cứ thật), ảnh hưởng (SC nào, Given nào), cần re-run từ Bước nào, version major (`0.x → 1.0`), và hỏi: [A] Re-run Bước 1 đầy đủ · [B] Chỉ cập nhật Trigger + Given của SC hiện có · [C] Đánh dấu L4 pending, xử lý sau.

## Bước 4 — CONFIRM & PATCH
Sau khi chủ dự án confirm:
- **L1/L2:** ghi bằng `tools/write_scenario_field.py` — **patch-field là cách chính** (chỉ sửa đúng field đã preview, không đụng note bên dưới). Chỉ dùng `update` khi thay đổi trải rộng nhiều field cùng Scenario (xem rule bên dưới). Trước khi ghi: `Select-String` đếm ID (kỳ vọng đúng 1).
- **L3:** chạy lại Bước 2/3/4 cho phần ảnh hưởng (theo `02/03/04`). **L4:** chạy lại từ Bước 1 hoặc 2 theo lựa chọn.

**Quy tắc patch:** KHÔNG sửa field không liên quan; KHÔNG suy luận thêm ngoài câu trả lời; thiếu thông tin để patch → hỏi trước; sau patch cập nhật dòng note dưới bảng:
- Trả lời **Confirmed** cho mục đang mở → XÓA dòng `⚠️ Not yet confirmed (Qn)` tương ứng (dù nội dung field có đổi hay không).
- Mục là `Q-prod` được chủ dự án trả lời → cập nhật field theo quyết định, XÓA dòng note, QA Log `✅ Answered`.
- Assumption mới thay assumption cũ → sửa dòng note cho khớp giá trị mới, giữ `Open`.
- Dòng note nằm trong block nhiều dòng → chỉ xóa/thay đúng dòng đó, giữ `<br>` các dòng còn lại.
- patch-field chỉ match dòng bảng (`| ... |`); dòng note là plain text → BẮT BUỘC dùng Edit trực tiếp cho dòng note.

**Trước khi dùng `update` (KHÔNG áp dụng cho patch-field):** `update` thay cả block Scenario, không tự giữ note. (1) Kiểm tra Scenario còn dòng `⚠️ Not yet confirmed (Qn)` mở nào không; (2) nếu có và mục đang resolve KHÔNG liên quan → chép nguyên dòng đó vào content-file (đúng vị trí dưới bảng); (3) nếu update chính là để resolve Qn đó → cố ý bỏ dòng note.

**Sau patch — Version:** tên file giữ nguyên (`LD_SWE1_<Function>_SRS.md`); chỉ bump Version trong Record of change và bảng cover (`Version` = mới, `Effective date` = ngày bump ISO).

## Bước 4.5 — CASCADE CHECK (ảnh hưởng cross-feature / cross-Function)
Chạy sau mỗi resolution, trước LOG. Mục đích: tìm Feature/Function khác dùng chung giả định vừa được làm rõ. **Không tự sửa file khác**; chỉ flag.

| Loại fact vừa resolve | Giả định chung có thể bị ảnh hưởng |
|---|---|
| Trigger / đường điều hướng | Feature khác dùng cùng control/trigger chain |
| Ngưỡng thời gian / độ trễ | Feature khác dùng cùng ngưỡng (vd 300 ms, 10 s, 15 phút) |
| Shared state (`Session state`, `Guardian state`, bộ đếm lỗi ASR) | Feature đọc/ghi cùng state (đối chiếu T-STM Section 2.3 và SRS nguồn §5.2) |
| Giá trị dữ liệu (ngưỡng âm tiết, độ phủ câu bắt buộc, quota) | Scenario có Given/Input tương tự |
| Hành vi | Feature có Given tương tự |

Quy trình: (A) xác định loại fact; (B) tìm Feature/Function liên quan — Scan QA Log các Function khác, `Select-String` Given/When/AC trong `docs/SWE.1/LD_SWE1_*_SRS.md`, SRS nguồn; (C) với mỗi cái tìm được đọc Given/When của SC liên quan và hỏi "giả định ở đây có mâu thuẫn fact vừa resolve không?" → không mâu thuẫn/chưa có SRS: `✅ No impact`; có/cần review: `⚠️ Flag: [Feature] [SC_ID] — [field] — [lý do]`, KHÔNG tự sửa, chủ dự án quyết có mở mục QA mới không (mục mới ghi vào QA Log của Function bị ảnh hưởng, Status `Open`/`⏭ T.B.D`).
Output: `🔍 CASCADE CHECK — Resolved: [Q-beh-01] ... / Fact type: ... / [Feature] SC — Field ... ⚠️ Flag/✅ No impact / Cascade flags: N cần review | M no impact`.

## Bước 5 — LOG: cập nhật QA Log
Cập nhật dòng mục (Status, Answer / Change note; thêm cột/ghi chú `Impact: L1..L4` trong Change note):
```
| A-001 | LiveGuardian | LD_..._SC_EXCEPTION_001 AC1 | FALLBACK trong ≤1 s | ... | ... | Thời gian kiểm thử | ✅ Answered (2026-12-13): đổi thành 2 s — L1, patch AC1, v0.1 → v0.2 |
```
**Status** (đồng nhất umbrella): `Open` (assumption/câu hỏi chưa có xác nhận; nội dung ĐÃ nằm trong SRS) · `✅ Answered` (chủ dự án trả lời; nếu có patch thì Change note ghi version) · `⏭ T.B.D` (Q-prod chờ quyết định sản phẩm, không chặn) · `Closed` (không còn áp dụng — ghi lý do). Câu hỏi sinh từ Bước 3 (ngưỡng thời gian tự đề xuất) khi resolved: xóa note dưới bảng, GIỮ cột Rationale/Basis như lúc tạo để giữ traceability.
Cập nhật `Last updated`; in `> ✅ A-001 → Answered (docs/SWE.1/QA/LD_SWE1_QA_Log.md)`.

### Resolve ASSUMPTION → Confirmed
Khi chủ dự án xác nhận chính thức một `A-nnn` đang `Open`:
1. So giá trị xác nhận với nội dung đã patch trong SRS (cột Where).
2. **Giống hệt:** không patch lại; XÓA dòng `⚠️ Not yet confirmed` dưới bảng; QA Log `✅ Answered`, Change note "Confirmed, no content change"; KHÔNG bump version.
3. **Khác:** chạy lại Bước 2 ASSESS theo độ chênh → PREVIEW → CONFIRM & PATCH (ghi đè); XÓA dòng note; QA Log `✅ Answered`, Change note "Updated from <cũ> to <mới>"; bump version theo Level.
4. Chạy CASCADE CHECK nếu có patch nội dung.

## Bước 6 — VERSION BUMP
**1 run = 1 bump, lấy mức cao nhất.** L1/L2 → patch `x.y → x.(y+1)` · L3 → minor `x.y → x.(y+1)`, ghi note "analysis updated" · L4 → major `0.x → 1.0`.
Record of change: **1 row cho mỗi mục resolve, cùng version mới**, cột Date ISO `YYYY-MM-DD`; đồng bộ bảng cover (`Version`, `Effective date`):
```
| 7 | 2026-12-13 | 0.2 | Resolved A-001: FALLBACK time 1 s -> 2 s (SC_EXCEPTION_001 AC1) | Owner answer | | | |
```

## Auto-resolve từ SRS nguồn
Khi chủ dự án gõ `auto-resolve`, cho mỗi mục mở:
- A: trích keyword từ câu hỏi (vd "ngưỡng 3 lỗi/60 giây" → `ASR`, `60 giây`, `FALLBACK`).
- B: `Select-String -Path "<SRS nguồn>" -Pattern "<keyword>"`; đọc đúng mục/ID (kể cả §5.2, Phụ lục A/B/D, bảng NFR).
- C: ✅ tìm thấy giá trị trực tiếp trả lời → đề xuất auto-resolve, ghi nguồn (ID/§/dòng) · ⚠️ có thông tin liên quan nhưng chưa đủ → giữ mục mở, ghi "Partial info from <ID>" · ❌ không có trong nguồn → giữ mục, ghi "not in source spec — cần quyết định của chủ dự án" (Q-prod giữ `⏭ T.B.D`).
Kết quả: `✅ Có thể auto-resolve: [ID] — nguồn: [ID/§]` / `⚠️ Partial info: ...` / `❌ Cần chủ dự án: ...`. Auto-resolve vẫn đi qua PREVIEW và confirm; không tự ghi.

## Output — Tổng kết Bước 5
```
✅ BƯỚC 5 HOÀN THÀNH
Resolved:
  [A-001] — L1 — Patched SC_EXCEPTION_001 (AC) — v0.1 → v0.2
🔶 Assumption mới (đã patch, chờ xác nhận chính thức):
  [A-007] — L2 — Patched SC_EDGE_001 (Then/Output/AC) — v0.2 → v0.3
Còn mở:
  [Q-prod-02] — cần quyết định sản phẩm (không chặn)
QA Log: cập nhật ✅ · Output: docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md (Version 0.3 trong Record of change) ✅
```
Tên file KHÔNG đổi theo version; chỉ Version trong Record of change được bump, và progress notes được cập nhật.
