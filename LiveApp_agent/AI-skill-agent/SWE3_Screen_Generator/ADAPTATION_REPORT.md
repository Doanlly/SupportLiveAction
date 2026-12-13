# ADAPTATION_REPORT — SWE3_Screen_Generator -> LiveApp (Trợ lý Đạo diễn Livestream, `LD`)

Ngày: 2026-12-12. Thư mục: `AI-skill-agent/SWE3_Screen_Generator/`. Theo yêu cầu chủ dự án: **dữ liệu của app gốc đã bị XÓA, không lưu trữ** (không có `_removed_automotive/`).

## 1. Kept (giữ ý tưởng/khung)
| Mục | Giữ gì |
|---|---|
| Tên lệnh + pha | `/generate-layout`, `/generate-screen-from-specs`, `/generate-screen-full`, `/generate-screen-logic`, `/review-screen` (spec -> layout -> screen -> logic -> review) |
| Kỷ luật skill | Khung "Cấu hình / Input / EXECUTION DISCIPLINE / BƯỚC / checklist"; cổng dừng review-first, confirm-then-edit; review read-only |
| `tools/strings_block.py` | Cơ chế khối `BEGIN/END generated: <ScreenID>` trong một `strings.xml` (đã làm sạch tên/ghi chú cũ) |
| Danh mục review | 17 item review gốc được ánh xạ sang Compose (R01–R17) |

## 2. Changed / New
| Mục | Nội dung |
|---|---|
| `.claude/commands/` (6) | Viết lại cả 5 lệnh cho Compose + SRS S01–S14; **mới** `/design-screen-spec` (HITL H1: đề xuất -> chủ dự án duyệt) |
| `rules/` (12 file) | Bộ rule LiveApp gọn: 00 pipeline + định dạng spec, 01 theme token, 02 typography/teleprompter, 03 Live layout, 04 Pre-Live editor/màn, 05 navigation, 06 state/ViewModel, 07 preview, 08 a11y, 09 strings/i18n, 10 performance, 11 review items (R01–R19 = 17 gốc + R18 SRS conformance + R19 a11y) |
| `tools/screen_spec.py` | **Mới** — parse + lint Screen Spec Markdown (S01–S14) |
| `tools/gen_layout.py` | **Viết lại** — Component table (Markdown) -> Compose skeleton + UiState/UiEvent/UiEffect + `LdLayoutKit.kt` + khối strings; stdlib |
| `tools/gen_theme.py` | **Mới** — `Color/Type/Theme.kt` Pure Black + bảng tương phản WCAG |
| `tools/check_compose_screen.py` | **Mới** — checker C01–C15 + đối chiếu spec C20–C23 (token, `!!`, 64 dp Live, stringResource, @Preview, import domain/data, flash <= 3 Hz...) |
| `tools/read_sdd_tseq.py` | **Mới** (thay `read_sdd.py`) — digest bảng T-SEQ từ SWE.3 SDD cho `/generate-screen-logic` |
| `README.md`, `CLAUDE.md` | Viết mới; `.gitignore` bỏ mục spec Excel |
| `sample/` | Ví dụ S10 Live Mode (spec, QA Log, code, fixture vi phạm, SDD fragment, `EVIDENCE.md`) |
| Nguồn quyết định | `_COMMON/` (không sửa): LIVEAPP_PROFILE, TEXT_ONLY_OUTPUT_POLICY, ADAPTATION_MAP |

## 3. Deleted (một dòng — lý do)
Toàn bộ dữ liệu của dự án nguồn (ô tô) đã bị XÓA, không lưu trữ lại. Theo chỉ thị của chủ dự án, báo cáo này không chép lại tên riêng của dự án gốc; chỉ ghi loại và số lượng:
- 42 file quy tắc gốc (thư viện UI của khách, quy ước id/prefix, khung ứng dụng nền, chuẩn bảo mật/coding Java, đọc Excel của khách, pipeline XML/ConstraintLayout, sinh LiveData theo mẫu Java, 17 mục review gắn với Java/XML/phần cứng gốc + 5 mục review tích hợp); thay bằng 12 file quy tắc mới (rules/00..11).
- 16 tool gốc (nạp thư viện UI của khách, xuất asset theo dpi gốc, đọc Excel/spec của khách, hình học/nhóm widget XML, review build/XML/text-fit, đọc SDD dạng sơ đồ, sinh XML layout kèm render ảnh); thay bằng 6 tool mới (`screen_spec.py`, `gen_layout.py`, `gen_theme.py`, `check_compose_screen.py`, `read_sdd_tseq.py`, `strings_block.py`).
- 1 lệnh review tích hợp build/thư viện của dự án gốc; README gốc (44 KB); 1 tài liệu quan điểm review của dự án gốc.
- Mọi bước render ảnh/mockup (chính sách TEXT-ONLY).

## 4. Dormant
`[DORMANT: DIAGRAM_MODE=puml]` ở `rules/00 §9`: chỉ khi chủ dự án nói "bật puml" thì được kết xuất 1 sơ đồ chuyển màn dẫn xuất từ bảng T-FLOW / đọc sơ đồ sequence thay bảng T-SEQ (ví dụ trung tính LiveApp); nhắc ngắn ở `CLAUDE.md`, `generate-screen-logic.md`. Mặc định `DIAGRAM_MODE=text`. Không có file `.puml/.png/.svg` nào trong thư mục.

## 5. Invocation
```
/design-screen-spec S10     /generate-layout S10     /generate-screen-from-specs S10
/generate-screen-full S10   /generate-screen-logic S10 <sdd.md>     /review-screen S10 [items=R03,R05]
py -I tools/screen_spec.py --lint <spec> --qa <QA>        py -I tools/gen_theme.py --out src/ui [--contrast]
py -I tools/gen_layout.py --spec <spec> --out src/ui      py -I tools/check_compose_screen.py <dir> --spec <spec> --strings <strings.xml>
```
(`python` Store shim không chạy trên máy này; dùng `py -I`.)

## 6. Checker evidence (chi tiết: `sample/EVIDENCE.md`)
| Kiểm | Kết quả |
|---|---|
| `screen_spec.py --lint` spec S10 + QA | 0 error, 1 warn (Status = DRAFT) |
| `check_compose_screen.py sample/src/ui… --spec … --strings …` | 6 file, **0 error, 0 warn -> PASS**; spec conformance PASS |
| Lần chạy đầu (stub chưa hoàn thiện) | 3 lỗi C22 (component có Event nhưng Screen không phát) -> sửa -> PASS |
| Fixture vi phạm `sample/negative/BadLiveScreen.kt` | **17 error, 2 warn, FAIL** (C01x4, C02, C03x2, C04, C05, C06x2, C07x3, C08x2, C09, C12) |
| `read_sdd_tseq.py` trên fixture T-SEQ | 2 op (PanicClicked, PanicDismissed), exit 0 |
| `py -I -m py_compile tools/*.py` | 6/6 OK |
| Self-check từ khoá tự động/ảnh | xem §7 |

## 7. Self-check Grep (loại `_COMMON/`)
Đã quét tự động toàn bộ thư mục (trừ `_COMMON/`) theo danh sách từ khóa của dự án gốc (tên khách hàng, mã dự án, thư viện UI, DPI cố định, thiết bị trên xe, định dạng sơ đồ/ảnh): không còn hit nào về dự án gốc. Hit còn lại đều hợp lệ:
| Hit | Lý do giữ |
|---|---|
| `Figma` (design-screen-spec, CLAUDE, README, rules/00) | Câu phát biểu quy tắc "không có Figma/Excel/thư viện UI của khách — không dừng để xin" (NO-SPEC-DOC RULE) |
| `.png/.puml/mermaid` (CLAUDE, rules/00 §8–9, review-screen, design-screen-spec checklist) | Câu phát biểu chính sách TEXT-ONLY ("không tạo...") và mục DORMANT |
| `tools/screen_spec.py` (regex cấm diagram/ảnh) | Lint S09 **cấm** diagram/ảnh nhúng trong spec |

Không có file ảnh/diagram nào (`*.png/svg/puml/mmd/jpg` = rỗng).

## 8. Known gaps / cần chủ dự án quyết
1. **Tương phản** (đo bằng `gen_theme.py --contrast`): danger `#DC2626` trên `#000` = 4.35:1; readLine `#6B7280` = 4.34:1; chữ trắng trên nền danger = 4.83:1 -> không đạt 7:1 của Live. Cách xử lý hiện tại: banner Sev3 = nền đen + viền đỏ + chữ trắng (A-UI-THEME-03, A-S10-01); readLine = FINDING A-UI-THEME-02, T.B.D (đề xuất `#9CA3AF` = 8.27:1).
2. **Đặt tên `UiEvent`/`UiEffect`**: ĐÃ THỐNG NHẤT toàn bộ `_COMMON` và các agent: `UiEvent` = UI->VM (`onEvent`), `UiEffect` = VM->UI một lần.
3. `severity1 #B39852` (A-UI-THEME-01) và icon Pause (cần `material-icons-extended`) là ASSUMPTION `proposed`.
4. Font Be Vietnam Pro (`.ttf`) phải do chủ dự án cung cấp (không có mạng); `Type.kt` tham chiếu `R.font.*`.
5. Checker là heuristic (regex + tách token tối giản), không thay detekt/ktlint/Android Lint; Kotlin sample **chưa biên dịch** (không có Android toolchain).
6. `/generate-screen-logic` chưa test end-to-end (chỉ `read_sdd_tseq.py` trên fixture); chưa có SDD thật.
7. Đã bỏ `/review-integration`; không có review tích hợp Gradle-module thay thế.
8. Sample: còn 1 `TODO(perf)`, PreviewData 6 câu (< 20 theo rule 07), spec Status DRAFT, T.B.D A-S10-11 (hết quota -> S11 hay S13).
9. Mới có 1/14 màn (S10) được thiết kế; S01–S09, S11–S14 chạy qua `/design-screen-spec` khi cần.
