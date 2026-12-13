---
step: 1
name: extract-function-scope
description: Trích phạm vi một Function (Function, ID nguồn của registry, Owned Keywords, Dependency Keywords, NFR đã được scenario nhắc tới) từ registry, SRS nguồn và SRS Function
---

# STEP 1 — Extract Function Scope

## Input của bước này

- **Tên Function** do chủ dự án chỉ (vd `LiveGuardian`) + dòng tương ứng trong registry (`docs/SWE.1/_work/function_registry.md`, hoặc `../SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md` nếu chưa có): mã `Fnn`, FR/BR/AC/NFR/C nguồn, màn hình, module.
- **Nguyên văn các mục nguồn** của Function trong SRS nguồn v1.0 (§4 FR + AC, §7.3 BR, §2.3 C, §5.1 màn hình liên quan).
- **SRS của Function** `docs/SWE.1/LD_SWE1_<Function>_SRS.md` nếu đã tồn tại (đọc §3: UC Description, Acceptance Criteria, cột `Dependency`; §2.2 In/Out of Scope).

Không có "Function ID" phải hỏi: tên Function trong registry **là** định danh (mã `Fnn` chỉ để tra). Function không có trong registry → **dừng**, bảo chủ dự án chạy `/swe1-intake` của umbrella (không tự thêm).

## Nhiệm vụ

Trả lời: **"Function này SỞ HỮU (tạo ra) những hành vi nào, và chỉ PHỤ THUỘC vào những gì?"** — nền tảng để STEP 2 phân loại đúng chiều Reference Item → Function Ownership.

### 1a. Function + ID nguồn
Tên Function, mã `Fnn`, danh sách ID nguồn registry giao cho Function (FR, BR, AC, NFR, C). ID trong registry mà **không tồn tại** trong SRS nguồn → ghi `Q-spec-nn` (lỗi gõ của registry) và bỏ qua ID đó.

### 1b. NFR đã được nhắc tới
Nếu SRS Function đã có: liệt kê mọi `LD_NFR_<CATEGORY>_nnn` xuất hiện trong cột `Dependency`/Section 5 và mọi khối đã có ở mục 4. Các ID này **phải được định nghĩa** (dùng lại đúng ID, không cấp ID mới — STEP 4a).

### 1c. Owned Keywords — hành vi do CHÍNH Function tạo ra
Duyệt toàn bộ FR/AC/BR của Function. Với mỗi câu, tách:
- **Mệnh đề chính** (hành động/trạng thái/năng lực Function thực hiện) → Owned Keyword.
- **Mệnh đề điều kiện** (dấu hiệu: "khi", "nếu", "trong khi", "sau khi", "mà … chưa", "trừ khi", "kể cả khi", "when/if/while") mô tả thứ bên ngoài phải có sẵn → dùng cho 1d, KHÔNG tính là Owned.
Câu **chỉ là điều kiện gating** cho hành vi đã có bullet riêng → chỉ làm Dependency.
Cũng lấy mục tiêu tổng quát của mỗi FR làm 1 Owned Keyword.

### 1d. Dependency Keywords — thứ Function chỉ PHỤ THUỘC vào
- Mọi mệnh đề điều kiện tách ở 1c.
- Trigger bên ngoài trong câu mô tả state-change của chính Function (vd "ASR lỗi ≥3 lần/60 giây" là trigger ngoài của việc Guardian tạm dừng).
- Dữ liệu/dịch vụ do Function khác cấp (ASR text, luật hiệu lực BR-001, kết quả khớp BR-006/007, trạng thái phiên).

### 1e. Ràng buộc áp dụng
Ràng buộc cứng/BR mà Function chạm tới (C-1..C-4, BR-004, BR-003 Free/Pro) — dùng cho Product Variant, Priority và để chọn category ở STEP 2.

## Ví dụ (Function LiveGuardian, F08)

```
FR-LIVE-005: "Guardian: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ. Cảnh báo trong ≤300ms
  từ lúc nhận partial (NFR-PERF-001). Cùng một mục không báo lặp trong 10 giây."
→ Owned: tra từng partial/final; cảnh báo; không báo lặp 10 giây.
→ Dependency: partial/final do ASR cấp (AsrEngine); chỉ mục/luật hiệu lực do DictionarySync/BR-001 cấp.

FR-LIVE-006: severity 3 → viền đỏ #DC2626 nhấp nháy 3 giây (≤3 lần/giây), rung 200ms, banner giữ 5 giây.
→ Owned: cảnh báo theo mức (banner, viền, rung). "≤3 lần/giây" là chất lượng của hành vi Owned → ứng viên NFR-A11Y-001.
```

```
Function: LiveGuardian (F08)
ID nguồn (registry): FR-LIVE-005/006/007; AC-LIVE-006; BR-007; BR-008; NFR-PERF-001
NFR đã được SRS nhắc tới: LD_NFR_PERFORMANCE_001 (Dependency của LD_GuardianAlert_UC_001_SC_MAIN_001)
Owned Keywords: tra partial/final trên chỉ mục trong bộ nhớ; cảnh báo theo severity 1/2/3; không báo lặp 10 giây;
  tạm dừng khi ASR không sẵn sàng; nhắc câu bắt buộc (thẻ xanh, 15 phút, ≥80% âm tiết); ghi sự kiện vi phạm (chỉ cụm khớp)
Dependency Keywords: ASR partial/final được cấp (F10/asr); luật hiệu lực đã nạp (F12, BR-001); kết quả khớp (F05, BR-006/007);
  phiên ở LIVE/FALLBACK (F10); rung/micro/màn hình; FGS microphone (C-3, F10)
Ràng buộc: BR-004 (không lưu âm thanh/transcript); C-3 chỉ là dependency; Free/Pro không đổi hành vi Guardian (BR-003)
```

## Output của bước này (trình bày trước khi xin duyệt)

Khối `Function / ID nguồn / NFR đã được nhắc tới / Owned Keywords / Dependency Keywords / Ràng buộc` như trên, kèm giải thích ngắn tiếng Việt vì sao 1–2 câu đại diện được xếp Owned hay Dependency (nhất là câu vừa có hành động vừa có điều kiện).

## Self-check (trả lời được cả 4 câu bằng chính nội dung nguồn)

1. Function có trong registry và ID nguồn của nó đều tồn tại trong SRS nguồn chưa (ID sai đã ghi `Q-spec`)?
2. Owned Keywords có lấy từ mệnh đề chính của TOÀN BỘ FR/AC/BR của Function, không lẫn mệnh đề điều kiện?
3. Dependency Keywords có lấy từ mệnh đề điều kiện/trigger ngoài/dữ liệu Function khác cấp, không lẫn hành động chính?
4. Câu vừa có hành động vừa có điều kiện đã tách đúng 2 phần chưa; NFR mà scenario đã nhắc tới đã được liệt kê chưa?

Nếu các mục nguồn của Function quá sơ sài (không đủ để tách Owned/Dependency) → ghi `Q-spec-nn`, đề xuất phạm vi khuyến nghị và đi tiếp (không đòi tài liệu ngoài).
