---
description: Giao thức Q&A Log dùng chung (ASSUMPTION / câu hỏi mở / quyết định sản phẩm) cho mọi skill SWE.1. Không gọi trực tiếp.
allowed-tools: Read, Write, Edit, AskUserQuestion
---

# Q&A Log — Shared Protocol (SWE.1, LiveApp)

Áp dụng cho mọi skill SWE.1. Mục đích: **không dừng** khi thiếu dữ kiện — agent tự quyết (ASSUMPTION), ghi lại để chủ dự án rà sau; chỉ hỏi ngay khi là **quyết định sản phẩm**.

File: `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (1 file toàn SWE.1; cột `Function` phân biệt).

## Loại mục

| Tiền tố | Dùng khi | Ví dụ |
|---|---|---|
| `A-nnn` **ASSUMPTION** | Agent tự chọn giá trị/hành vi vì nguồn không nêu (ngưỡng thời gian, tên trạng thái, cách phân loại scenario) | "Chuyển FALLBACK trong ≤1 s" |
| `Q-spec-nn` | Yêu cầu nguồn mơ hồ/mâu thuẫn, cần làm rõ | FR-LIVE-017 phần MVP rút gọn gồm gì |
| `Q-beh-nn` | Hành vi runtime chưa xác định | Khi ASR lỗi trong lúc Smart Pause |
| `Q-prod-nn` | **Quyết định sản phẩm** của chủ dự án (Phụ lục D của SRS nguồn đã trả lời — xem `_COMMON/LIVEAPP_PROFILE.md` §3A; chỉ quyết định sản phẩm MỚI mới ghi ở đây) | Số tiền thật của PRICE_X1/PRICE_X2 |

`Q-prod` không chặn việc viết SRS; trạng thái mặc định `⏭ T.B.D`.

## Khi nào ghi
- Mọi giá trị trong scenario/AC không có trong SRS nguồn → `A-nnn` + `Q<n>` trong SRS (`⚠️ Not yet confirmed (Qn)`).
- Mọi quyết định chia/gộp function, phân loại scenario gây tranh cãi, hoặc diễn giải nguồn không hiển nhiên.

## Cách ghi (ngay lập tức, không gom cuối phiên)
1. Đọc file log (nếu có) để lấy số kế tiếp; chưa có → tạo từ mẫu dưới.
2. Thêm dòng vào bảng đúng loại; cập nhật `Last updated`.
3. In một dòng: `> ✅ A-012 ghi nhận → docs/SWE.1/QA/LD_SWE1_QA_Log.md`.
4. Tiếp tục công việc; **chỉ** với `Q-prod` mới dùng `AskUserQuestion` (kèm phương án khuyến nghị đầu tiên).

## Mẫu file

```markdown
# Q&A Log — SWE.1 (LD)
**Created:** <YYYY-MM-DD> · **Last updated:** <YYYY-MM-DD>

## Assumptions
| ID | Function | Where (scenario/section) | Assumption | Rationale | Rejected alternatives | Impact | Status |
|---|---|---|---|---|---|---|---|
| A-001 | LiveGuardian | LD_GuardianAlert_UC_001_SC_EXCEPTION_001 AC1 | FALLBACK trong ≤1 s | SRS nguồn chỉ nêu ngưỡng 3 lỗi/60 s | 2 s | Thời gian kiểm thử | Open |

## Questions
| ID | Function | Where | Question | Basis | Proposed answer | Status | Answer / Change note |
|---|---|---|---|---|---|---|---|
| Q-prod-01 | BillingEntitlement | FR-PAY-001 | Số tiền thật của PRICE_X1 (Pro tháng) và PRICE_X2 (Pro năm)? | PD-01 | Điền sau; SRS dùng tham số, không hard-code | ⏭ T.B.D | — |
```

`Status`: `Open | ✅ Answered | ⏭ T.B.D | Closed`. Khi chủ dự án trả lời một `A-nnn`: cập nhật `Status`, ghi `Change note`, sửa SRS (toàn cục) và gỡ `⚠️ Not yet confirmed` tương ứng.

## Tổng kết cuối phiên
`Q&A Log — N mục ghi trong phiên (A: x, Q-spec: y, Q-beh: z, Q-prod: w) → docs/SWE.1/QA/LD_SWE1_QA_Log.md`.
