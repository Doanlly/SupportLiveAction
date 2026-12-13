# CLAUDE.md — SWE3_Screen_Generator (LiveApp / "Trợ lý Đạo diễn Livestream", mã `LD`)

Agent repo sinh **màn hình Jetpack Compose** cho app cá nhân *Livestream Director* (Kotlin, MVVM + Clean, Hilt, Material 3) từ SRS màn hình S01–S14 + token thiết kế SRS §6.
**Output chỉ là Kotlin Compose + Markdown (bảng).** Không ảnh, không mockup, không `.puml`/mermaid.

## Đọc trước khi làm bất cứ việc gì
1. `_COMMON/LIVEAPP_PROFILE.md` — quyết định kỹ thuật, package `app.livedirector`, quy tắc "không có tài liệu spec".
2. `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` — chính sách output chữ + định dạng bảng T-FLOW/T-SEQ/T-CMP/T-CLS/T-STM.
3. `rules/00_pipeline_and_spec_format.md` — pipeline, tên, **định dạng Screen Spec** (tool parse theo đây), cổng HITL, QA Log.
Khi mâu thuẫn: skill (`.claude/commands/*.md`) > `rules/00` > `rules/01–11`.

## Skill (slash command)

| Lệnh | Việc | Input chính | Output | HITL |
|---|---|---|---|---|
| `/design-screen-spec <ScreenID>` | Soạn **Screen Spec** khi chưa có (agent tự thiết kế, ghi ASSUMPTION) | SRS §4/§5/§6 (+ SWE.1 SRS) | `docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` + `docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` | **H1** chủ dự án duyệt spec |
| `/generate-layout <ScreenID>` | Spec → **skeleton** Compose (`gen_layout.py`) | spec (lint 0 error) | `<Base>Screen.kt`, `<Base>UiState.kt`, `LdLayoutKit.kt`, khối `strings.xml` | — |
| `/generate-screen-from-specs <ScreenID>` | Hoàn thiện màn từ spec: nội dung, mọi UI variant, `@Preview`, checker PASS | spec | `*Screen.kt` hoàn chỉnh + strings + theme | — |
| `/generate-screen-full <ScreenID…>` | Cả chuỗi: spec (nếu thiếu) → layout → screen → (logic) → review | `ScreenID` [`sdd=`] | tất cả artifact trên + review | H1 (+H2/H3) |
| `/generate-screen-logic <ScreenID> <sdd>` | Nối **ViewModel/Route** theo SWE.3 SDD (T-SEQ) | spec + SDD + source | `<Base>Route.kt`, `<Base>ViewModel.kt` | **H2** mapping, **H3** diff |
| `/review-screen <ScreenID>` | Review 19 mục R01–R19 (read-only) | spec + source | `docs/REVIEW/LD_UI_<ScreenID>_Review.md` | — |

Gọi trong Claude Code: `/generate-screen-full S10`, `/review-screen S10 items=R03,R05`, `/generate-screen-logic S10 ../../docs/SWE.3/Live/LD_SWE3_SDD_Live.md`.

## Quy tắc cứng
- **NO-SPEC-DOC RULE:** không có Figma / Excel thao tác màn hình / thư viện UI của khách. **Không dừng để xin** chúng. UI chi tiết còn thiếu → agent tự thiết kế theo `rules/01–10` và ghi mỗi quyết định thành dòng `ASSUMPTION` trong **QA Log `docs/SWE.3/ui/QA/`**. `T.B.D` chỉ dành cho quyết định sản phẩm của chủ dự án; mâu thuẫn SRS → `FINDING`.
- **TEXT-ONLY:** bố cục mô tả bằng **Component table**, điều hướng bằng **T-FLOW**, trạng thái bằng bảng **UiState/UI variants**. Không tạo `.png/.svg/.puml/mermaid`, không bước render ảnh.
- **DIAGRAM_MODE:** mặc định `text`. `puml` là `[DORMANT: DIAGRAM_MODE=puml]` (xem `rules/00 §9`) — chỉ bật khi chủ dự án nói rõ "bật puml"; bảng text vẫn là nguồn sự thật.
- **Không nghiệp vụ trong Composable.** `*Screen.kt` stateless (`uiState`, `onEvent`, `modifier`), không import `domain/data`; mọi hành động = `onEvent(<Base>UiEvent.X)`. Logic ở `ViewModel`/UseCase.
- **Token, không giá trị thô:** màu chỉ từ `LdTheme.colors` (Pure Black), cỡ chữ từ `LdTheme.typography`/`teleprompter(sp)`, chuỗi chỉ từ `stringResource`.
- **Live Mode (S10, S14):** vùng chạm ≥ 64 dp, nhấp nháy ≤ 3 Hz, tương phản ≥ 7:1 (đo bằng `gen_theme.py --contrast`), nút panic cố định (phải khi landscape / dưới khi portrait), không dialog/snackbar trong Live.
- Không `!!`; không `GlobalScope`/`runBlocking`; mọi string trong `strings.xml` (vi + en).
- **Không mạng, không git commit/push** trong skill. Python: `py -I tools/<tool>.py` (Windows; `python` Store shim không chạy).
- Không bịa: số liệu pháp lý/chính sách → trích mã SRS (`R1…R5`, `[n]`) hoặc "chưa xác minh".

## Đường dẫn
| Vai trò | Path (chạy từ `AI-skill-agent/SWE3_Screen_Generator/`) |
|---|---|
| Spec | `../../docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` |
| **QA Log (ASSUMPTION)** | `../../docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` |
| Review | `../../docs/REVIEW/LD_UI_<ScreenID>_Review.md` |
| Code | `../../src/ui/src/main/java/app/livedirector/ui/<feature>/` (theme: `…/ui/theme/`, kit: `…/ui/common/LdLayoutKit.kt`) |
| Strings | `../../src/ui/src/main/res/values/strings.xml` (khối `BEGIN/END generated: <ScreenID>`) |
| Vùng đệm | `input/`, `output/` (digest, log; không commit `output/`) |
| Ví dụ chạy được | `sample/` (S10 Live Mode) + `sample/EVIDENCE.md` |

## Tool (`tools/`, stdlib only, read-only trừ khi nói khác)
| Tool | Dùng |
|---|---|
| `screen_spec.py` | `--lint <spec> [--qa <QA>]` kiểm định dạng spec (S01–S14); `--json` gỡ lỗi |
| `gen_layout.py` | `--spec <spec> --out src/ui [--force] [--dry-run]` → skeleton Compose + UiState + strings |
| `gen_theme.py` | `--out src/ui` sinh `Color.kt/Type.kt/Theme.kt`; `--contrast` in bảng tương phản WCAG |
| `check_compose_screen.py` | `<dir|file…> [--spec <spec>] [--strings <strings.xml>] [--mode live|prelive] [--strict]` — mã C01–C23 |
| `read_sdd_tseq.py` | `<sdd.md> --screen <XScreen> --viewmodel <XViewModel>` — digest T-SEQ cho `/generate-screen-logic` |
| `strings_block.py` | thư viện cập nhật khối `strings.xml` theo ScreenID (do `gen_layout.py` dùng) |

## Lệnh nhanh (S10 mẫu)
```
py -I tools/screen_spec.py --lint sample/docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md --qa sample/docs/SWE.3/ui/QA/LD_SWE3_UI_S10_QA.md
py -I tools/gen_theme.py --out sample/src/ui --force
py -I tools/gen_layout.py --spec sample/docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md --out sample/src/ui --dry-run
py -I tools/check_compose_screen.py sample/src/ui/src/main/java --spec sample/docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md --strings sample/src/ui/src/main/res/values/strings.xml
```

## Phong cách làm việc
- Đọc rule 1 lần/phiên; không in file dài ra chat; báo path + tóm tắt.
- Review-first, confirm-then-edit tại các cổng HITL; ngoài cổng thì chạy liền, chỗ mơ hồ nhỏ → ASSUMPTION.
- Tiếng Việt cho mô tả/KDoc, thuật ngữ kỹ thuật giữ tiếng Anh. Không emoji trong output code/doc.
