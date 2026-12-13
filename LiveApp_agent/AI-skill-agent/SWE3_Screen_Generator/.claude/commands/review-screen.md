# /review-screen

Review source Compose của 1 màn hình (`*Screen.kt`, `*Route.kt`, `*UiState.kt`, `*ViewModel.kt`, `strings.xml`) đối chiếu **Screen Spec** + SRS nguồn + `rules/01–10`, theo **19 review item R01–R19** (`rules/11`). **Read-only**: chỉ sinh report, không sửa source/spec. TEXT-ONLY.

## ⚙ Cấu hình

| Vai trò | Nơi |
|---|---|
| Hồ sơ | `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` |
| Rule | `rules/11_review_items.md` (**chính**: item, Result, khung report) + rule nguồn của item được chọn (`01`–`10`) |
| Tool | `tools/check_compose_screen.py` (C01–C23), `tools/screen_spec.py --lint` |
| Input | Spec `docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_*.md`, QA Log, source `src/ui/…`, (tuỳ chọn) SDD |
| Output | `../../docs/REVIEW/LD_UI_<ScreenID>_Review.md` |

## Input (`$ARGUMENTS`)
```
<ScreenID> [src=../../src/ui] [items=R01,R03,…] [sdd=<LD_SWE3_SDD_*.md>]
```
- `items` mặc định = R01–R19 (R15 = N/A nếu màn Pre-Live; R12/R13 chỉ nghiêm khi đã có `Route`/VM). Thiếu `ScreenID` → HỎI.
- Không có spec → báo "chưa có spec — chạy `/design-screen-spec`"; vẫn có thể review R04/R05/R06/R09/R16/R19 bằng checker nhưng ghi rõ không so được với spec.

## ⚡ EXECUTION DISCIPLINE
- Đọc rule 1 lần; dòng code lấy từ **Grep có số dòng** (không ước lượng).
- **Read-only:** chỉ ghi `docs/REVIEW/LD_UI_<ScreenID>_Review.md`.
- Chuẩn = spec + rule dự án; source lệch rule là finding, không tự thích nghi (không đoán component theo tên/vị trí khi thiếu `testTag`).
- Spec mơ hồ / spec `DRAFT` / ASSUMPTION `proposed` → `Confirm` (gom ở "Danh sách Confirm"), không dừng giữa chừng để hỏi.
- 1 cổng dừng duy nhất: **BƯỚC 2** (không định vị được file theo rule).
- Không in bảng review dài ra chat; chat chỉ in tóm tắt (BƯỚC 6).

## BƯỚC 0 — Đọc rule (1 lần)
`rules/11` + rule nguồn của item được chọn.

## BƯỚC 1 — Spec & QA
`py -I tools/screen_spec.py --lint <spec.md> --qa <QA.md>`; lấy `Status`, Mode (live/prelive), Component table, UiState/UiEvent/UiEffect, UI variants, T-FLOW, Preview matrix. Lỗi lint = finding của spec (ghi vào report, `Confirm`).

## BƯỚC 2 — Định vị file (cổng dừng nếu thiếu)
`<src>/src/main/java/app/livedirector/ui/<feature>/{<Composable>.kt, <Base>Route.kt, <Base>UiState.kt, <Base>ViewModel.kt}`, `…/ui/common/LdLayoutKit.kt`, `…/ui/theme/*`, `…/res/values/strings.xml`. Tìm đủ → in bảng file 1 lần. Thiếu/lệch tên → HỎI đường dẫn thực tế (1 câu, gộp); phần lệch vẫn ghi `NG – không có file theo rule`.

## BƯỚC 3 — Chạy checker (bằng chứng tự động)
```
py -I tools/check_compose_screen.py <feature dir> ../../src/ui/src/main/java/app/livedirector/ui/theme \
    --spec <spec.md> --strings ../../src/ui/src/main/res/values/strings.xml
```
Giữ nguyên đầu ra (mã luật + dòng) làm chứng cứ; mỗi `error` → ít nhất 1 dòng `NG` ở item tương ứng (`rules/11 §3`).

## BƯỚC 4 — Review từng item (R01–R19)
Với mỗi item làm đúng cột "Kiểm" của `rules/11 §2`, theo thứ tự component của spec. Mỗi dòng: `Component ID | Spec requirement | Source (file L<dòng> + đoạn code ngắn) | Result | Description`. Component nhiều nhánh (UI variant) → liệt kê từng nhánh; thiếu xử lý → "**không có xử lý**" + khối code đã quét. Phía lỗi `(Screen)/(Route)/(VM)/(Theme)` + hậu quả + dòng spec cho mỗi `NG`. R18: duyệt bảng Traceability ↔ SRS nguồn (mã FR/AC còn hiệu lực?). R03 (Live): đối chiếu L1–L11 `rules/03`, kèm số đo tương phản `py -I tools/gen_theme.py --contrast` khi có màu mới.

## BƯỚC 5 — Ghi report
Đúng khung `rules/11 §4` (1 lần Write): đầu report (spec + status, kết quả checker, ngày), mỗi item 1 bảng + Tổng kết (OK/NG/Confirm/N/A), "Danh sách Confirm". Không sơ đồ/ảnh/mermaid.

## BƯỚC 6 — Tóm tắt trong chat
Đường dẫn report; bảng đếm theo item (OK/NG/Confirm/N/A); liệt kê ngắn các NG (component + 1 câu hậu quả); số Confirm cần chủ dự án quyết.

## Checklist trước khi kết thúc
- [ ] R01: mọi dòng Component table có 1 dòng kết quả (hoặc gộp hợp lệ); `testTag` khớp.
- [ ] R03 (Live): L1–L11 đủ; vùng chạm, blink, tương phản, panic bar, vùng đọc, keep-screen-on, offline.
- [ ] R05: mọi `Text` key ↔ `strings.xml` hai chiều; không literal.
- [ ] R07/R13: mỗi `UiEvent`/`UiEffect` của spec có nơi phát/xử lý; không logic tại chỗ.
- [ ] R11: mỗi UI variant có render + `@Preview`.
- [ ] R12: mỗi dòng T-FLOW ↔ 1 điểm điều hướng; Live có `BackHandler`.
- [ ] R16/R17: không import `domain/data`, Screen stateless, UiState `@Immutable` + default.
- [ ] R18/R19: Traceability phủ; a11y đủ.
- [ ] Mọi tham chiếu có tên file + `L<dòng>` từ Grep; mọi `Confirm` nằm trong danh sách cuối.
- [ ] Không sửa file nào ngoài `docs/REVIEW/LD_UI_<ScreenID>_Review.md`.
