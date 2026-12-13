# Mẫu QA Log — SWE.1 (LD)

File thật: `docs/SWE.1/QA/LD_SWE1_QA_Log.md` (1 file cho toàn SWE.1; cột `Function` phân biệt). Tương thích giao thức `/qa-log` của umbrella.

## Loại mục
| Tiền tố | Dùng khi | Chặn việc viết SRS? |
|---|---|---|
| `A-nnn` ASSUMPTION | Agent tự chọn giá trị/hành vi vì nguồn không nêu (ngưỡng thời gian, tên trạng thái, cách tách scenario, tên interface) | Không — viết cụ thể + ghi log |
| `Q-spec-nn` | Yêu cầu nguồn mơ hồ/mâu thuẫn/thiếu | Không |
| `Q-beh-nn` | Hành vi runtime chưa xác định (lỗi giữa chừng, thứ tự sự kiện) | Không |
| `Q-prod-nn` | Quyết định SẢN PHẨM của chủ dự án (Phụ lục D của SRS nguồn đã được trả lời — xem `_COMMON/LIVEAPP_PROFILE.md` §3A; chỉ quyết định sản phẩm MỚI mới ghi ở đây) | Không — `⏭ T.B.D`, hỏi gộp ở cổng confirm |

Mỗi `A-nnn` gắn với một mã câu hỏi (`Q-spec-nn` hoặc `Q-beh-nn`) để chủ dự án trả lời một lần; trong SRS đánh dấu `⚠️ Not yet confirmed (Qn): ... ASSUMPTION A-nnn (Q-code)`.

## Cách ghi (ngay lập tức, không gom cuối phiên)
1. Đọc file log (nếu có) lấy số kế tiếp; chưa có -> tạo từ mẫu dưới.
2. Thêm dòng vào bảng đúng loại; cập nhật `Last updated`.
3. In 1 dòng: `> ✅ A-012 ghi nhận -> docs/SWE.1/QA/LD_SWE1_QA_Log.md`.
4. Tiếp tục công việc; chỉ `Q-prod` mới hỏi chủ dự án (kèm phương án khuyến nghị đầu tiên).
`Status`: `Open | ✅ Answered | ⏭ T.B.D | Closed`. Khi chủ dự án trả lời: cập nhật `Status` + `Change note`, sửa SRS (mọi chỗ liên quan, xem `prompts/05_resolve.md`) và gỡ `⚠️ Not yet confirmed` tương ứng.

## Mẫu file
```markdown
# Q&A Log — SWE.1 (LD)
**Created:** <YYYY-MM-DD> · **Last updated:** <YYYY-MM-DD>

## Assumptions
| ID | Function | Where (scenario/section) | Assumption | Rationale | Rejected alternatives | Impact | Status |
|---|---|---|---|---|---|---|---|
| A-001 | <Function> | <SC_ID> AC1 | <giá trị/hành vi tự chọn, cụ thể> | <vì sao nguồn không đủ, vì sao chọn> | <phương án đã loại> | <ảnh hưởng nếu sai> | Open |

## Questions
| ID | Function | Where | Question | Basis | Proposed answer | Status | Answer / Change note |
|---|---|---|---|---|---|---|---|
| Q-spec-01 | <Function> | <ID nguồn / SC_ID> | <câu hỏi> | <căn cứ trong nguồn> | <đề xuất> | Open | — |
| Q-beh-01 | <Function> | <SC_ID> | <câu hỏi hành vi> | <căn cứ> | <đề xuất> | Open | — |
| Q-prod-01 | <Function> | <ID nguồn> | <quyết định sản phẩm> | <Phụ lục D / mục> | <khuyến nghị> | ⏭ T.B.D | — |
```

## Tổng kết cuối phiên (in cho chủ dự án)
`Q&A Log — N mục ghi trong phiên (A: x, Q-spec: y, Q-beh: z, Q-prod: w) -> docs/SWE.1/QA/LD_SWE1_QA_Log.md`.
