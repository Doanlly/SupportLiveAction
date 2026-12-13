# Bước 2: Tạo UseCase (LiveApp)

## Nhiệm vụ
Từ sub-requirements đã phân tích và confirm ở Bước 1, tạo UseCase spec đầy đủ. CHƯA tạo Scenario ở bước này.

## ID Rule (bắt buộc)
`LD_<Feature>_UC_<uid>` — VD `LD_GuardianAlert_UC_001` (chi tiết: `templates/srs_id_rule.md` mục 1).

## Naming Rule (SWE.1 Guideline Step 4.2)
```
UseCase name: <Feature> – <Action> <Object> [Optional Context]      (dấu gạch ngang en dash)
Description:  The SW shall [action] [object] whenever [trigger/condition]
```

## Quy tắc tách Scenario (check khi lập "Scenario dự kiến")
2 sub-requirement trong cùng 1 UseCase vẫn có thể cần 2 Scenario riêng nếu trigger/condition khác nhau — KHÔNG mặc định gộp chỉ vì đọc như 2 bước nối tiếp của 1 câu chuyện.

## Quy tắc tách UC cho Toggle/Switch (bắt buộc khi requirement có 2 chiều ON/OFF)
Áp dụng cho mọi setting bật/tắt, enable/disable mà **người dùng chủ động đổi** (không áp dụng cho display state thụ động của thành phần UI — xem `03_scenario.md`, Conditional-Visibility UI Element).

| Then của 2 chiều | Kết quả |
|---|---|
| **Giống hệt**, chỉ khác giá trị của cùng 1 field | **1 UC, 1 Scenario** — gộp 2 state bằng OR trong Given |
| **Khác nhau** (field xuất hiện/biến mất, hoặc chuỗi hệ quả khác) | **2 UC riêng** — 2 chiều = 2 ends = 2 User Goal |

- 2 chiều **KHÔNG BAO GIỜ** là MAIN + ALTERNATE của nhau (ALTERNATE đòi cùng outcome thành công; 2 chiều cho outcome ngược nhau). ALTERNATE chỉ dùng cho biến thể **trong cùng 1 chiều**.
- Cũng không phải 2 peer MAIN trong 1 UC: peer MAIN = nhiều means → 1 end; 2 chiều = 2 ends.
- Đặt tên theo hành động thật (`Enable [X]` / `Disable [X]`), KHÔNG container "Manage [X] State" (category, không phải User Goal).
- Không chiều nào là EXCEPTION — cả 2 là hành vi thành công theo thiết kế.
- Chiều có **bước xác nhận bắt buộc** (hộp thoại xác nhận trong SRS nguồn) → UC chiều đó có nhiều MAIN theo ngoại lệ **Confirmation-Guarded Flow** (`SWE.1_Guideline.md` Step 4.3): 1 MAIN hiện hộp thoại + 1 MAIN mỗi lối thoát có căn cứ nguồn (xác nhận/hủy). Ví dụ LiveApp: bật chế độ rảnh tay (FR-LIVE-012 volume key) → 2 UC khi Then khác nhau; "Kết thúc live?" có xác nhận → MAIN_001 hiện xác nhận, MAIN_002 xác nhận, MAIN_003 hủy (nếu SRS nguồn nêu hủy; không nêu → `A-nnn`).

## Quy tắc gộp UseCase (check trước khi tạo UC mới)
Dự kiến dựa trên Pre-condition/Trigger/Behavior đã confirm ở Bước 1 (MERGE CANDIDATES + User Goal Test): chọn đúng tên UC đã merge, không tạo lại UC đã bị gộp, không tạo UC cho hành vi hỗ trợ. Rà soát đầy đủ (Chained Behavior, Superset/Subset) chạy lại ở "Cross-UC Merge Check" cuối Bước 3, khi Then thật đã có.

### Kiểm tra gộp (Pattern 3.1 từ Bước 1)
Trước khi tạo NHIỀU UC riêng cho mỗi behavior: tất cả behavior cùng trigger? NGAY LẬP TỨC (≤300 ms)? LUÔN LUÔN xảy ra? Cả 3 CÓ → GỘP vào 1 UC.
Sai: 5 UC (viền đỏ / rung / banner / ghi log vi phạm / tăng bộ đếm). Đúng: 1 UC "GuardianAlert – Alert on Prohibited Phrase" với chuỗi hệ quả trong Then.

## Output format
---
# USE CASE SPECIFICATION: [Feature Name]
**Feature:** [tên đã confirm] · **Function:** [registry] · **Based on:** Requirement Analysis Bước 1 (confirmed) · **Version:** 1.0

## USE CASE INDEX
| UC ID | Use Case Name | Source reference | Product Variant | Priority |
|---|---|---|---|---|
| LD_GuardianAlert_UC_001 | GuardianAlert – Alert on Prohibited Phrase | FR-LIVE-005, FR-LIVE-006, AC-LIVE-006 | Common | Critical |

## CHI TIẾT TỪNG USE CASE
### [LD_GuardianAlert_UC_001]: [Feature] – [Action] [Object]
| Field | Content |
|---|---|
| **UC ID** | LD_<Feature>_UC_001 |
| **Use Case Name** | [Feature – Action Object] |
| **Function** | [registry] |
| **Source reference** | FR-xxx, BR-xxx |
| **Product Variant** | Common / Free / Pro |
| **Priority** | Critical / High / Medium / Low (mặc định High; Critical cho tuân thủ/lõi Live) |
| **Status** | Draft |

**Description:** The SW shall [action] [object] whenever [trigger/condition].
> Không dùng Preconditions/Postconditions ở mức UC — đã thể hiện qua Given/Then của từng Scenario (Bước 3).

**NFR liên quan (nếu có):** NFR-ID trong SRS nguồn ảnh hưởng Priority hoặc cách chia Scenario (vd `NFR-PERF-001`).

**Scenario dự kiến:**
- **Main:** [tên] — [mô tả 1 dòng]
- **Alternate:** [tên] — [mô tả]. Nếu không có → Lý do: [căn cứ SRS nguồn — không có valid variation / chỉ 1 success path / logic cố định]
- **Edge:** [tên] — [mô tả]. Nếu không có → Lý do: [không có boundary condition / range đã bao phủ trong MAIN / nguồn không nêu biên]
- **Exception:** [tên] — [mô tả]. Nếu không có → Lý do + đã rà SW → State → External → HW

*(Lặp lại cho UC tiếp theo.)*

## ✅ XÁC NHẬN BƯỚC 2
**Tóm tắt:** Tổng UseCase: X · Source coverage: X/X sub-requirements · Priority: Critical(X) / High(X) / Medium(X) / Low(X)
**Câu hỏi:** 1. UseCase name và description chính xác không? 2. UC nào cần tách nhỏ/gộp lại? 3. Product Variant đúng không? 4. Lý do không có ALTERNATE/EDGE đúng không? 5. Scenario nào chỉ dựa trên suy luận (không có tín hiệu rõ trong nguồn) — chủ dự án có muốn giữ (kèm `A-nnn`) hay bỏ?
*Confirm → chạy Review Checklist → Bước 3.*

## 🔍 REVIEW CHECKLIST BƯỚC 2 (8 item)
Verdict: ✅ Pass | ⚠️ Warning | ❌ Fail. 🔴 = never-skip.
| # | Check | Tiêu chí pass |
|---|---|---|
| U1 | UC name format | [Feature – Action Object]: Action là verb, Object là target cụ thể |
| U2 | Description format | "The SW shall [action] [object] whenever [trigger/condition]" |
| 🔴 U3 | Merge Rule đã áp dụng | Không có 2 UC mà Scenario set dự kiến giống hệt về behavior nhưng bị tách chỉ vì khác 1 biến cụ thể |
| S1 | ALTERNATE logic | Chỉ tạo khi có valid variation trong WHEN, hoặc Given khác nhau **và** Then cũng khác thật (bước bridge — Pattern 4, Cross-UC Merge Check ở `03_scenario.md`); không phải variation của tham số (tăng/giảm, hướng). Given khác nhưng Then giống hệt → không phải Alternate, gộp bằng OR trong Given |
| S2 | ALTERNATE lý do | Nếu không tạo: giải thích cụ thể dựa trên SRS nguồn — không phải "không cần" |
| S3 | EDGE coverage | Mỗi Edge Case từ Bước 1 → ≥1 EDGE scenario dự kiến |
| S4 | EXCEPTION coverage | Mỗi Exception từ Bước 1 → ≥1 EXCEPTION scenario dự kiến |
| S5 | 2 boundary khác nhau | max + min → 2 EDGE riêng, không gộp |

**Bắt buộc duyệt đủ TỪNG item, in 1 dòng verdict cho MỖI item — không chọn mẫu. Tổng `N✅+M⚠️+K❌` phải bằng 8; lệch → rà lại.** Format: `✅ U1 — [dẫn chứng]` / `⚠️ U5 — [vấn đề + gợi ý]` / `❌ S1 — [giải thích sai logic]`. Tổng kết `N✅ M⚠️ K❌`: K>0 → fix UC trước Bước 3; K=0 → sang Bước 3.
