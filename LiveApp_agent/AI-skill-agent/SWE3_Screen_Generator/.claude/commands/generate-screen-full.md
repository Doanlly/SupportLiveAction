# /generate-screen-full

Chạy **trọn chuỗi** cho 1 màn hình: spec (nếu chưa có) → layout → màn hình hoàn chỉnh → (logic nếu có SDD) → kiểm tự động → review. Điều phối các skill con; giữ nguyên các cổng HITL của chúng. TEXT-ONLY.

## ⚙ Cấu hình
Hồ sơ `_COMMON/*`; rule `rules/00`; skill con: `/design-screen-spec`, `/generate-layout`, `/generate-screen-from-specs`, `/generate-screen-logic`, `/review-screen` (mỗi skill có cấu hình riêng); tool `check_compose_screen.py`, `screen_spec.py`.

## Input (`$ARGUMENTS`)
```
<ScreenID> [sdd=<LD_SWE3_SDD_<Component>.md>] [out=../../src/ui] [stop=spec|layout|screen|logic|review]
```
- `ScreenID` ∈ S01..S14. `stop=` dừng sau pha chỉ định (mặc định chạy tới `review`; `logic` chỉ chạy khi có `sdd=`).
- Nhiều màn (vd `S03 S04 S05`) → chạy lần lượt từng màn; theme/kit sinh một lần.

## ⚡ EXECUTION DISCIPLINE
1. **Mỗi pha = đúng skill con tương ứng**; không viết lại quy trình ở đây. Đọc rule đúng 1 lần cho cả chuỗi.
2. Cổng bắt buộc: **H1** (spec) và, nếu chạy logic, **H2/H3** (STOP-1/STOP-2 của `/generate-screen-logic`). Chủ dự án chưa duyệt → dừng, không đi tiếp pha phụ thuộc.
3. Không có tài liệu ngoài → tự thiết kế + ASSUMPTION (LIVEAPP_PROFILE §6); không dừng để xin tài liệu UI của khách (không tồn tại).
4. Không in nội dung file ra chat; chỉ báo path + tóm tắt.

## Pha
| # | Pha | Skill con | Điều kiện chạy | Kết quả |
|---|---|---|---|---|
| 1 | SPEC | `/design-screen-spec <ScreenID>` | chưa có spec; hoặc `Status ≠ APPROVED` và chủ dự án yêu cầu duyệt | spec + QA Log, lint 0 error → **H1** |
| 2 | LAYOUT | `/generate-layout <ScreenID>` | spec lint OK | skeleton + UiState + strings |
| 3 | SCREEN | `/generate-screen-from-specs <ScreenID>` | sau pha 2 | màn hoàn chỉnh, checker `PASS` |
| 4 | LOGIC | `/generate-screen-logic <ScreenID> <sdd>` | có `sdd=` có bảng T-SEQ | `*Route.kt` + `*ViewModel.kt` → **H2/H3** |
| 5 | REVIEW | `/review-screen <ScreenID>` | sau pha 3 (và 4 nếu có) | `docs/REVIEW/LD_UI_<ScreenID>_Review.md` |

- Spec đã `APPROVED` → bỏ qua pha 1 (chỉ lint).
- Chưa có SDD → bỏ qua pha 4 và nêu rõ trong báo cáo ("logic chưa nối — cần SWE.3 SDD của component tương ứng").
- Checker `FAIL` ở pha 3 → sửa tới `PASS` (tối đa 3 vòng); vẫn lỗi → dừng, báo nguyên nhân.

## Báo cáo cuối (chat, ≤ 25 dòng)
Bảng `Pha | Trạng thái (done/skipped/blocked) | Artifact`; checker (error/warn); số NG/Confirm của review; ASSUMPTION `proposed` đang chờ duyệt; việc còn lại. Không tự lặp lại vòng khi chưa được yêu cầu.
