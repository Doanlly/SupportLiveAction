# SWE3_Screen_Generator — LiveApp (Trợ lý Đạo diễn Livestream)

Bộ **skill + rule + tool** cho Claude Code để sinh và review **màn hình Jetpack Compose** của app cá nhân *Livestream Director* (mã `LD`; Kotlin, MVVM + Clean Architecture, Hilt, Material 3), từ SRS màn hình **S01–S14** và token thiết kế **SRS §6** (Pure Black).
Đầu ra là **Kotlin Compose + Markdown text/bảng** (TEXT-ONLY): không ảnh, không mockup, không sơ đồ.

> Chi tiết lệnh/quy tắc cho agent: `CLAUDE.md`. Nguồn quyết định chung: `_COMMON/`. Báo cáo chuyển đổi từ bản gốc: `ADAPTATION_REPORT.md`.

## 1. Luồng

```
SRS §4.8/§5/§6 (+ SWE.1 SRS)
   │ /design-screen-spec  ── HITL H1 ──► docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md  (+ QA Log ASSUMPTION)
   │ /generate-layout ──► skeleton  *Screen.kt + *UiState.kt + strings
   │ /generate-screen-from-specs ──► màn hoàn chỉnh (mọi UI variant, @Preview)
   │ /generate-screen-logic <sdd> ── H2/H3 ──► *Route.kt + *ViewModel.kt   (SWE.3 SDD, bảng T-SEQ)
   ▼ check_compose_screen.py + screen_spec.py --lint ──► /review-screen ──► docs/REVIEW/LD_UI_<ScreenID>_Review.md
```
`/generate-screen-full <ScreenID>` chạy cả chuỗi. Không có spec → agent **tự thiết kế** và ghi `ASSUMPTION` (không cần Figma/Excel/thư viện UI của khách — các thứ này không tồn tại).

## 2. Cấu trúc

| Thư mục/file | Nội dung |
|---|---|
| `.claude/commands/` | 6 skill: `design-screen-spec`, `generate-layout`, `generate-screen-from-specs`, `generate-screen-full`, `generate-screen-logic`, `review-screen` |
| `rules/` | 12 file rule LiveApp (00 pipeline & định dạng spec, 01 theme, 02 typography, 03 Live layout, 04 Pre-Live, 05 navigation, 06 state/ViewModel, 07 preview, 08 a11y, 09 strings, 10 performance, 11 review items R01–R19) |
| `tools/` | `screen_spec.py`, `gen_layout.py`, `gen_theme.py`, `check_compose_screen.py`, `read_sdd_tseq.py`, `strings_block.py` (stdlib, không mạng) |
| `_COMMON/` | Hồ sơ LiveApp, chính sách TEXT-ONLY, bảng map chuyển đổi (dùng chung nhiều agent) |
| `sample/` | Ví dụ chạy được cho **S10 Live Mode** (spec, QA Log, code sinh ra, fixture vi phạm, bằng chứng) |
| `input/`, `output/` | Vùng đệm (digest/log), không phải nguồn sự thật |

## 3. Đầu vào / đầu ra

| | Đường dẫn (từ `AI-skill-agent/SWE3_Screen_Generator/`) |
|---|---|
| Spec (Markdown, parse được) | `../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` |
| QA Log | `../../docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` |
| Code | `../../src/ui/src/main/java/app/livedirector/ui/<feature>/` |
| Theme | `…/ui/theme/{Color,Type,Theme}.kt` (sinh bằng `gen_theme.py`) |
| Strings | `../../src/ui/src/main/res/values/strings.xml` |
| Review | `../../docs/REVIEW/LD_UI_<ScreenID>_Review.md` |

## 4. Cách chạy

Trong Claude Code, mở thư mục này làm workspace rồi gọi:

```
/design-screen-spec S10
/generate-screen-full S10
/generate-screen-logic S10 ../../docs/SWE.3/Live/LD_SWE3_SDD_Live.md
/review-screen S10
```
Tool độc lập (Windows dùng `py -I`; nơi khác `python3 -I`):

```
py -I tools/screen_spec.py --lint <spec.md> --qa <QA.md>
py -I tools/gen_theme.py --out ../../src/ui            # token Pure Black + --contrast
py -I tools/gen_layout.py --spec <spec.md> --out ../../src/ui [--force] [--dry-run]
py -I tools/check_compose_screen.py ../../src/ui/src/main/java --spec <spec.md> --strings <strings.xml>
py -I tools/read_sdd_tseq.py <sdd.md> --screen LiveScreen --viewmodel LiveViewModel
```

## 5. Nguyên tắc nổi bật

- **Token, không giá trị thô**: `#000000` nền, `#FFFFFF` chữ, `#FBBF24` accent, `#DC2626` danger, `#60A5FA` info, `#6B7280` đường đọc; Be Vietnam Pro; chữ teleprompter 24–64 sp.
- **Live Mode**: vùng chạm ≥ 64 dp, nhấp nháy ≤ 3 Hz, tương phản ≥ 7:1, nút panic cố định (phải khi landscape / dưới khi portrait), vùng đọc ở 1/3 trên, màn hình luôn sáng, không dialog/snackbar.
- **Stateless Screen + Route/ViewModel**; không `!!`; không import `domain/data` trong Composable; mọi chữ qua `stringResource`.
- **HITL**: H1 duyệt spec; H2/H3 duyệt mapping và diff của `/generate-screen-logic`.
- **DIAGRAM_MODE** mặc định `text`; `puml` là `[DORMANT: DIAGRAM_MODE=puml]` (chỉ bật khi chủ dự án yêu cầu).

## 6. Giới hạn đã biết
Checker là heuristic (regex + bộ tách token Kotlin tối giản), không thay detekt/ktlint/Android Lint; sample Kotlin chưa được biên dịch trong Android Studio; font Be Vietnam Pro (`.ttf`) do chủ dự án cung cấp. Xem `ADAPTATION_REPORT.md` mục "Known gaps".
