# /design-screen-spec

Tự **thiết kế Screen Spec** (Markdown thuần) cho 1 màn hình LiveApp khi chưa có tài liệu UI (LIVEAPP_PROFILE §6: không Figma, không bảng thao tác, không thư viện UI của khách).
Đề xuất → chủ dự án duyệt (cổng **H1**). Đầu ra: spec + QA Log. Không sinh ảnh/mockup/diagram (TEXT-ONLY).

## ⚙ Cấu hình

| Vai trò | Nơi |
|---|---|
| Hồ sơ dự án (đọc ĐẦU TIÊN) | `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md` |
| Rule | `rules/00_pipeline_and_spec_format.md` (định dạng spec — bắt buộc), `rules/03` (Live) hoặc `rules/04` (Pre-Live), `rules/01`, `02`, `08`, `09` |
| Nguồn yêu cầu | SRS nguồn (`C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm … .md`) §4, §5, §6, §8; `../../docs/SWE.1/LD_SWE1_*_SRS.md` nếu có |
| Tool | `tools/screen_spec.py` (lint) |
| Output | `../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` + `../../docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` |

## Input (`$ARGUMENTS`)
```
<ScreenID> [--revise] [refs=<đường dẫn SWE.1 SRS>]
```
- `ScreenID` ∈ S01..S14 (registry `rules/00 §3`). Thiếu → HỎI (1 câu).
- `--revise`: sửa spec đã có theo phản hồi của chủ dự án (giữ ID component; thêm dòng QA mới, không xóa dòng cũ).

## ⚡ EXECUTION DISCIPLINE
1. Đọc mỗi file rule **một lần**. Không dừng để xin tài liệu không tồn tại; **tự thiết kế** + ghi `ASSUMPTION`.
2. Chỉ đề xuất sẵn phương án khuyến nghị (kèm phương án bị loại); không hỏi mở. `T.B.D` chỉ cho quyết định sản phẩm (SRS Phụ lục D).
3. Không bịa số liệu pháp lý/chính sách sàn — trích mã SRS (`R1…R5`, `[n]`) hoặc ghi "chưa xác minh".
4. Không in nguyên spec ra chat; chat chỉ in tóm tắt (BƯỚC 6).

## BƯỚC 0 — Đọc
Hồ sơ `_COMMON/*` → `rules/00` → rule theo Mode của registry (Live: `03`; Pre-Live: `04`) → `01`, `02` (token/typography), `08` (a11y), `09` (string).

## BƯỚC 1 — Thu nguồn
1. Registry: lấy `Name`, `Feature`, `Composable`, `Mode`, "Nguồn chính" của `ScreenID`.
2. SRS nguồn: đọc đúng các FR/AC trong "Nguồn chính" + §5.2 (trạng thái phiên) + §6 (token) + NFR-A11Y/USE. Ghi lại mã FR vào bảng Traceability.
3. SWE.1 SRS (`Glob ../../docs/SWE.1/LD_SWE1_*_SRS.md`): nếu có, đọc Use Case/Scenario liên quan (Given/When/Then) → mỗi scenario ≥ 1 UI variant.
4. Spec lân cận (`Glob ../../docs/SWE.3/ui/LD_SWE3_UI_*.md`): đồng bộ `common_*` strings, và các dòng T-FLOW có `From`/`To` là màn này.

## BƯỚC 2 — Soạn spec theo đúng khung `rules/00 §4`
Thứ tự: Metadata → Traceability → Component table → UiState (+ Models) → UiEvent → UiEffect → UI variants → T-FLOW → Strings → Preview matrix → Assumptions.
- **Bố cục** mô tả bằng Component table (không sơ đồ/ảnh): cây `Parent`, `Kind`, `Style`/`Color` là **token** (không màu/cỡ chữ thô), `Size` theo ngữ pháp; vùng chạm Live `min=64dp`, Pre-Live ≥ 48 dp.
- **Live (S10, S14)**: áp luật L1–L11 `rules/03` (panic bar `AdaptiveBar`, banner/viền ≤ 3 Hz, vùng đọc ⅓ trên, không dialog/snackbar, tương phản ≥ 7:1).
- **Pre-Live**: mỗi màn có biến thể `Content/Loading/Empty/Error` (trừ khi nêu lý do); mẫu `rules/04 §3` làm điểm khởi đầu.
- **UiState** có default đủ để dựng `UiState()`; **UiEvent** = hành động UI→VM; **UiEffect** = một lần VM→UI (điều hướng, rung, snackbar). Điều hướng đi ra phải có dòng T-FLOW.
- **Strings**: toàn bộ chữ tiếng Việt, key `<feature>_<role>_<name>`; không literal ngoài bảng.
- **Preview matrix**: ≥ 1 preview / UI variant; Live thêm cỡ chữ 24 & 64, landscape & portrait.

## BƯỚC 3 — QA Log
Tạo/cập nhật `docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` (khung `rules/00 §6`): mỗi quyết định không có trong SRS = 1 dòng `ASSUMPTION A-<ScreenID>-nn` (quyết định, lý do, phương án bị loại, ảnh hưởng, `proposed`). Mâu thuẫn SRS (vd tương phản `#6B7280`/`#DC2626` < 7:1 — `rules/01 §1`) = `FINDING`. Quyết định sản phẩm = `T.B.D`. Mỗi `A-…` nhắc trong spec phải có trong QA Log.

## BƯỚC 4 — Lint
```
py -I tools/screen_spec.py --lint <spec.md> --qa <QA.md>
```
Sửa spec đến khi `0 error` (warn đọc & xử lý hoặc ghi lý do). Lint kiểm: bảng/header, ID/Parent/Kind/Name, key Strings, Event↔UiEvent, field `uiState.*`, vùng chạm, token, T-FLOW, UI variants↔Preview, không diagram/ảnh, QA Log.

## BƯỚC 5 — **H1: chờ chủ dự án duyệt**
In tóm tắt ≤ 25 dòng: số component, số variant, danh sách ASSUMPTION (khuyến nghị + phương án loại), FINDING, T.B.D, đường dẫn spec + QA Log. **STOP**.
- Duyệt → đặt `Status = APPROVED` trong Metadata, QA dòng `approved`.
- Sửa → `--revise`, vòng lại BƯỚC 2–4.
Spec `DRAFT` vẫn dùng được cho `/generate-layout`, nhưng review báo `Confirm`.

## Checklist
- [ ] `screen_spec.py --lint` = 0 error. [ ] Không `.puml/.png/.svg`, không khối mermaid/plantuml, không `![](…)`.
- [ ] Mọi `Text` key có trong Strings; mọi Event có trong UiEvent; mọi T-FLOW xuất phát từ màn này có Trigger hợp lệ.
- [ ] Live: mọi nút `min=64dp`, panic bar `AdaptiveBar`, không Dialog/Snackbar, `hz ≤ 3`.

## `[DORMANT: DIAGRAM_MODE=puml]`
Chỉ khi chủ dự án nói "bật puml": ngoài spec, kết xuất thêm 1 sơ đồ chuyển màn dẫn xuất từ T-FLOW (`rules/00 §9`). Mặc định `text` → bỏ qua.
