# /generate-layout

Sinh **skeleton bố cục Jetpack Compose** (tất định, bằng tool) từ **bảng Component table** của Screen Spec: `<Composable>.kt` (stateless + `@Preview`), `<Base>UiState.kt` (UiState/UiEvent/UiEffect), helper bố cục dùng chung, và khối `strings.xml`. TEXT-ONLY: không mockup/ảnh/diagram; "bố cục" được đọc từ Component table + code.

## ⚙ Cấu hình

| Vai trò | Nơi |
|---|---|
| Hồ sơ | `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` |
| Rule | `rules/00` (§3 đặt tên, §4 định dạng spec), `rules/03` hoặc `04`, `rules/01`, `06 §1`, `09` |
| Tool | `tools/screen_spec.py`, `tools/gen_layout.py`, `tools/gen_theme.py`, `tools/strings_block.py` (do gen_layout gọi), `tools/check_compose_screen.py` |
| Spec | `../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` |
| Output | `../../src/ui/src/main/java/app/livedirector/ui/<feature>/`, `…/ui/common/LdLayoutKit.kt`, `…/ui/theme/`, `…/res/values/strings.xml` |

## Input (`$ARGUMENTS`)
```
<ScreenID | spec_path> [out=../../src/ui] [--force] [--no-state]
```
- Không có spec cho `ScreenID` → **chạy `/design-screen-spec <ScreenID>` trước** (không xin tài liệu ngoài).
- `--force`: ghi đè file đã sinh (mặc định tool bỏ qua file có sẵn để không mất phần viết tay). `--no-state`: không đụng `<Base>UiState.kt`.

## ⚡ EXECUTION DISCIPLINE
1. Đọc rule 1 lần. **Không sửa tay hình học/bố cục trong code sinh** — muốn đổi bố cục → sửa Component table rồi sinh lại (spec là nguồn sự thật).
2. Mỗi file do tool ghi; không đọc lại để "verify" ngoài các lệnh kiểm ở BƯỚC 4.
3. Skeleton chỉ có bố cục: không ViewModel, không nghiệp vụ, không màu/`sp` thô, không literal chuỗi.

## BƯỚC 1 — Spec
`Glob ../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_*.md` → lint:
```
py -I tools/screen_spec.py --lint <spec.md> --qa <QA.md>
```
`gen_layout.py` tự dừng (exit 2) nếu spec còn lỗi lint. Sửa **spec** (ghi QA nếu là quyết định thiết kế), không sửa tool.

## BƯỚC 2 — Theme (một lần cho dự án)
Chưa có `../../src/ui/src/main/java/app/livedirector/ui/theme/Color.kt` → `py -I tools/gen_theme.py --out ../../src/ui`. Nhắc chủ dự án đặt 3 tệp Be Vietnam Pro vào `res/font/` (`rules/02 §1`); **không** tải mạng.

## BƯỚC 3 — Sinh
```
py -I tools/gen_layout.py --spec <spec.md> --out ../../src/ui [--force] [--no-state]
```
Ánh xạ `Kind` → Compose (chi tiết trong docstring tool): `Box/Row/Column`, `AdaptiveRow` (landscape Row ¦ portrait Column), `AdaptiveBar` (panic bar phải/dưới), `Text`, `Button`, `IconButton`, `Icon`, `Banner` (`AlertBanner`), `BlinkBorder` (≤ 3 Hz), `LazyColumn` (TODO item), `Switch/Checkbox/TextField/ProgressBar`, `Custom` (stub `TODO(layout)`).
Mỗi component có `Modifier.testTag("<ScreenID>_<name>")`; `Visible` → `if (…)`; `Event` → `onEvent(<Base>UiEvent.X)`; `Style/Color` → `LdTheme.typography/colors`; `min=64dp` → `LdTheme.dimens.liveTouchMin`.

## BƯỚC 4 — Kiểm
```
py -I tools/check_compose_screen.py ../../src/ui/src/main/java/app/livedirector/ui/<feature> \
    --spec <spec.md> --strings ../../src/ui/src/main/res/values/strings.xml
```
- Phải `PASS`. Lỗi do spec → sửa spec + sinh lại; lỗi `C20–C23` chỉ ra stub/`TODO(layout)` chưa hoàn thiện (thuộc `/generate-screen-from-specs`) → ghi vào báo cáo.

## BƯỚC 5 — Báo cáo (chat, ≤ 20 dòng)
File đã ghi / bỏ qua; số component theo `Kind`; danh sách `TODO(layout)` còn lại (LazyColumn item, Custom); kết quả checker; nhắc: bước kế = `/generate-screen-from-specs` (hoàn thiện) → `/generate-screen-logic`. KHÔNG in lại nội dung file.

## Quy tắc
1. Spec `Status = DRAFT` vẫn sinh được; ghi chú trong báo cáo.
2. Landscape/portrait xử lý trong helper (`AdaptiveRow/AdaptiveBar`), không nhân đôi cây component.
3. Tool không đoán: `Kind` lạ, `Style/Color` ngoài token, `Size` sai cú pháp → dừng (lint).

## `[DORMANT: DIAGRAM_MODE=puml]` / preview ảnh
Không có bước render ảnh/mockup/preview-image ở skill này (xem `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`). Muốn xem trực quan: chủ dự án mở `@Preview` trong IDE.
