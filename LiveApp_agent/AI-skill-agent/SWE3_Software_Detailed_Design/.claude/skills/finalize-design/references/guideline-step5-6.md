# SWE.3 Guideline — Step 5 + Step 6 (bản tự chứa, LiveApp)

# Step 5: Define Data Dictionary

## Purpose

Nguồn sự thật duy nhất cho mọi Signal mà Interface Specification của Software Unit tham chiếu (Step 3.7). Kết quả hoàn thiện SDD §5.

### Step 5.1: Identify and Define Signals

**Input:** mọi bảng Input/Output/Flow của 3.x.6; SWE.1 Acceptance Criteria (range hợp lệ theo miền).

**Activity:**
1. Thu thập mọi Signal ID được tham chiếu trong bảng Input/Output.
2. Cấp ID `SIG_[Component_Name]_[uid]` (tuần tự, duy nhất; xem id-rules.md).
3. Định nghĩa Type, Range, Unit **theo góc nhìn miền ứng dụng**, không theo kiểu ngôn ngữ lập trình.
4. Signal có range khác nhau theo điều kiện → mỗi điều kiện một row, cùng Signal ID.
5. Cross-check: xoá signal không ai tham chiếu; bổ sung signal được tham chiếu mà thiếu.

**Output:**

| No. | Signal ID | Name | Type | Range | Unit | Condition | Description |
|---|---|---|---|---|---|---|---|
| 1 | SIG_Matcher_002 | severity | Enum | 1 / 2 / 3 | - | always | Mức nghiêm trọng của cụm từ cấm |
| 2 | SIG_Matcher_003 | repeat_suppress_window | Int | 10000 | ms | always | Cửa sổ không báo lặp cùng một mục (FR-LIVE-005) |

**Rules:**
- Range phản ánh miền ứng dụng, không phải giới hạn kỹ thuật của kiểu.
- Signal ID không bao giờ tái sử dụng cho signal khác.
- Enum: Range liệt kê mọi giá trị hợp lệ, Unit là `-`.
- §3 chỉ tham chiếu Signal ID; range/unit không được định nghĩa lại trong Interface Specification của unit.

---

# Step 6: Define Source Code Construction

## Purpose

Định nghĩa cấu trúc thư mục source bắt buộc của component và ánh xạ mỗi Software Unit tới hiện thực vật lý. Kết quả hoàn thiện SDD §6.

### Step 6.1: Define Application Source Code Structure

**Objective:** cấu trúc thư mục nhất quán với MVVM + Clean Architecture và layering SWE.2: ui (Compose), presentation (ViewModel), domain (UseCase), data (Repository impl / DataSource).

**Activity:**
1. Tạo các layer package bắt buộc: `presentation/`, `domain/`, `data/` (+ `ui/`, `di/` khi component có UI/DI).
2. Mỗi Software Unit dạng UseCase → `domain/usecase/`; Unit là Repository implementation → `data/repository/`.
3. Mỗi Non-Unit element (Screen, ViewModel, Module, Mapper, Model…) → `ui/`, `presentation/`, `di/`, `domain/model/`, `data/mapper/` theo bản chất.
4. Subpackage tùy chọn (`local/`, `remote/`, `mapper/`, `service/`) CHỈ tạo khi component cần — không tạo package rỗng.

**Rules:** mọi Unit §2.2 phải thuộc `domain/usecase/` hoặc `data/repository/` đúng vai trò; mọi element §2.3 nằm đúng layer và không chứa domain logic.

> **Điều chỉnh dự án LD:** package base `app.livedirector.<module-không-gạch>`; cây đầy đủ: `source-structure-rules.md`.

### Step 6.2: Map Software Units to Source Code

**Objective:** truy vết từ thiết kế chi tiết (Unit ID / Method ID) tới artifact hiện thực (file và hàm), đáp ứng ASPICE SWE.3.BP6.

**Activity:**
1. Mỗi Unit ID → file hiện thực.
2. Mỗi Method ID ở 3.x.6 → signature hàm tương ứng trong file đó.
3. Xác minh mỗi hàm hiện thực ứng đúng một Method ID và mỗi Method ID có đúng một hàm.

**Output:**

| Unit ID | Unit Name | Source File Path | Function / Method Name | Method ID |
|---|---|---|---|---|
| CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | domain/usecase/DetectForbiddenPhraseUseCase.kt | fun findForbidden(partialText: String, index: PhraseIndex): List<MatchHit> | CMP_MATCH_UT_001_MT_001 |

**Rules:**
- Mọi hàm hiện thực trong source ứng đúng một Method ID của 3.x.6 (ngoại lệ non-unit: `kotlin-coding-rules.md` §I).
- Không hiện thực hàm không được đặc tả ở §3; không bỏ method đã đặc tả mà không có lý do ghi chú.

> **Ngữ nghĩa trong pipeline:** tại PHASE_C code CHƯA tồn tại ⇒ bảng §6.2 là **contract quy định trước**: PHASE_D sinh code đúng bảng; PHASE_CODE_REVIEW verify code thật khớp bảng.
> Đường dẫn tương đối dưới package root `app/livedirector/<pkg>/` của module.
