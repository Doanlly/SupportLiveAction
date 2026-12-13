---
description: (Re)generate the Table of Contents of a SWE.2 SAD file from its actual headings. Usage: /sad-toc [SAD_FILE]
allowed-tools: Read, Glob, Bash, AskUserQuestion
---

# SWE.2 SAD — Table of Contents Generator

Sinh (hoặc làm mới) khối `# Table of Contents` của file SAD từ các heading thực sự có trong file. Chạy **sau khi mọi section SAD đã sinh xong**, và chạy lại mỗi khi thêm/đổi tên/xoá heading.

Nội dung ghi vào file viết bằng **tiếng Anh**; chat với người dùng bằng tiếng Việt. Skill này chỉ dùng công cụ cục bộ (Python 3, không mạng).

---

## Invocation

```
/sad-toc
/sad-toc ../../docs/SWE.2/LD_SWE2_SAD_<Function>.md
```

---

## TOC Format (cố định)

Danh sách link lồng nhau, 2 khoảng trắng mỗi cấp, không số trang:

```markdown
# Table of Contents

- [1 Introduction](#1-introduction)
  - [1.1 Purpose](#11-purpose)
- [2 Static Architecture](#2-static-architecture)
  - [2.2 Component Descriptions](#22-component-descriptions)
    - [2.2.1 MAIN Components](#221-main-components)
- [3 Dynamic Architecture](#3-dynamic-architecture)
  - [3.1 Scenario Realization](#31-scenario-realization)
    - [3.1.2 Raise alert on forbidden phrase](#312-raise-alert-on-forbidden-phrase)
```

Quy tắc:
- Chỉ liệt kê heading có số tới **3 cấp** (`1`, `1.1`, `2.2.1`, `3.1.2`). Heading sâu hơn (`2.2.1.1`, `3.1.2.1.1.1`) KHÔNG liệt kê.
- Link text = heading nguyên văn (số + tiêu đề).
- Anchor kiểu GitHub: chữ thường, bỏ dấu câu, khoảng trắng → `-`.
- Bản thân heading `Table of Contents` không được liệt kê; heading trong code fence bị bỏ qua; heading `#### Sequence: <ID> — ...` của khối T-SEQ KHÔNG phải heading có số nên không vào TOC.
- Vị trí: sau bảng Record of change, ngay trước `# 1 Introduction`.

---

## Step 0 — Chọn file SAD

Nếu đã truyền đường dẫn thì dùng. Nếu không:
1. Glob `../../docs/SWE.2/LD_SWE2_SAD_*.md` (nếu không có thì `output/**/*SAD*.md`).
2. Hỏi bằng **một AskUserQuestion** (header: `SAD file`, question: `Sinh Table of Contents cho file SAD nào?`): tối đa 3 ứng viên (mới sửa gần nhất = Recommended) + `Custom path`. (AskUserQuestion cần 2–4 lựa chọn; "Other" tự thêm — KHÔNG thêm tay.)

---

## Step 1 — Kiểm tra SAD đã đủ chưa

Đọc heading của SAD (Grep `^#{1,6} \d`) và kiểm tra:

| ID | Kiểm tra | Hành động |
|---|---|---|
| T1 | Có đủ `# 1`, `# 2`, `# 3` | Thiếu → cảnh báo, hỏi có tiếp tục không |
| T2 | Không còn placeholder `*To be completed.*` (hoặc marker `<!-- MATRIX: ... -->` / `<!-- SEQUENCE: ... -->`) | Cảnh báo (script báo số lượng) — TOC vẫn sinh; người dùng quyết định tiếp tục hay hoàn thiện section trước |

---

## Step 2 — Sinh TOC

Chạy (script giữ nguyên kiểu xuống dòng của file và idempotent):

```bash
py -3 -I tools/update_sad_toc.py "<SAD_PATH>" --max-depth 3
```

(Trên Windows dùng `py -3`; `python` có thể là stub của Microsoft Store. Trên macOS/Linux dùng `python3 -I`.)

Script thay theo thứ tự ưu tiên: khối `# Table of Contents` → khối `Contents` dạng text cũ → hoặc chèn khối mới trước `# 1 …`. In ra JSON: `mode` (`replaced` / `inserted`), `entries`, `to_be_completed_placeholders`.

Nếu script lỗi (`no numbered headings found` / `no '# 1 ...' top-level heading found`) → hiển thị lỗi và dừng; KHÔNG sửa tay.

---

## Step 3 — Xác minh

1. Đọc ~60 dòng đầu của SAD, xác nhận khối nằm giữa bảng Record of change và `# 1 Introduction`.
2. Số dòng TOC = `entries` trong tóm tắt.
3. Kiểm tra mẫu 3 anchor ở 3 section khác nhau khớp heading (chữ thường, bỏ dấu câu, khoảng trắng → `-`).

## Step 4 — Tóm tắt (tiếng Việt)

```
✅ Đã cập nhật Table of Contents: [SAD_PATH]
- Số mục: [entries] (tối đa 3 cấp)
- Chế độ: [replaced / inserted]
- ⚠️ Còn [N] mục "To be completed" — chạy lại /sad-toc sau khi hoàn thành   ← chỉ hiện nếu N > 0
```
