# EVIDENCE — sample S10 Live Mode

Chạy từ `AI-skill-agent/SWE3_Screen_Generator/` bằng `py -I` (Python 3.14, Windows, stdlib). Ngày chạy: 2026-12-12. Không có mạng, không có Android toolchain (Kotlin **chưa biên dịch** — chỉ kiểm tĩnh).

## 1. Tạo artifact
| Bước | Lệnh | Kết quả |
|---|---|---|
| Spec + QA Log | tay (theo `/design-screen-spec`) | `docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md` (34 component), `docs/SWE.3/ui/QA/LD_SWE3_UI_S10_QA.md` (A-S10-01…11) |
| Theme | `gen_theme.py --out sample/src/ui` | `Color.kt`, `Type.kt`, `Theme.kt` |
| Skeleton | `gen_layout.py --spec <spec> --out sample/src/ui` | `LiveScreen.kt`, `LiveUiState.kt`, `common/LdLayoutKit.kt`, `res/values/strings.xml` (khối S10, 21 chuỗi) |
| Hoàn thiện | tay (theo `/generate-screen-from-specs`) | `FallbackGestures` (pointerInput/detectTapGestures), `LazyColumn` items, `LivePreviewData.base` (6 câu tiếng Việt) |

## 2. Lint spec
```
py -I tools/screen_spec.py --lint sample/docs/SWE.3/ui/LD_SWE3_UI_S10_LiveMode.md --qa sample/docs/SWE.3/ui/QA/LD_SWE3_UI_S10_QA.md
-> S02 warn: Status = DRAFT ...
-> screen_spec lint: 0 error, 1 warn   (exit 0)
```

## 3. Checker — sample (PASS)
```
py -I tools/check_compose_screen.py sample/src/ui/src/main/java --spec <spec> --strings sample/src/ui/src/main/res/values/strings.xml
-> 6 file: LdLayoutKit, LiveScreen (mode=live), LiveUiState (mode=live), Color, Theme, Type — mỗi file PASS
-> spec conformance (LD_SWE3_UI_S10_LiveMode.md): PASS
-> check_compose_screen: 6 file, 0 error, 0 warn -> PASS   (exit 0)
```
Lịch sử: lần chạy đầu (khi `FallbackGestures` mới là stub) báo 3 lỗi **C22** (component có Event nhưng `LiveScreen.kt` không phát `.<Event>`) -> hoàn thiện stub -> PASS. Đây là lỗi thật mà checker bắt được giữa spec và code.

## 4. Checker — fixture vi phạm (FAIL có chủ đích)
`sample/negative/BadLiveScreen.kt`, `--mode live` -> **17 error, 2 warn, exit 1**:
C01 x4 (màu thô), C02 (`!!`), C03 x2 (vùng chạm < 64 dp / thiếu kích thước), C04 (chuỗi literal), C05 (thiếu @Preview), C06 x2 (import domain/data), C07 x3 (ViewModel trong Screen), C08 x2 (nhấp nháy 5 Hz), C09 (Toast), C12 (sp thô); warn C11 (Icon thiếu contentDescription), C13 (thiếu testTag). `!!` trong comment/chuỗi không bị báo.

## 5. SDD digest (`/generate-screen-logic` BƯỚC 1)
```
py -I tools/read_sdd_tseq.py sample/docs/SWE.3/Live/LD_SWE3_SDD_Live_fragment.md --screen LiveScreen --viewmodel LiveViewModel
-> SEQ_LIVE_PANIC: PanicClicked -> GetPanicTextUseCase.invoke(...) -> emit(UiState.panicPopupText); PanicDismissed -> emit(null)   (exit 0)
```
Chỉ có fixture 2 op; `/generate-screen-logic` chưa chạy end-to-end (chưa có SDD thật).

## 6. Tương phản palette (`gen_theme.py --contrast`, nền `#000000`)
| Cặp | Tương phản | >= 7:1 |
|---|---|---|
| `#FFFFFF` | 21.00 | đạt |
| accent `#FBBF24` | 12.58 | đạt |
| info `#60A5FA` | 8.26 | đạt |
| severity1 `#B39852` (ASSUMPTION A-UI-THEME-01) | 7.53 | đạt |
| danger `#DC2626` | 4.35 | **không** -> chỉ viền/khối, chữ trắng trên nền đen (A-UI-THEME-03, A-S10-01) |
| readLine `#6B7280` | 4.34 | **không** -> FINDING A-UI-THEME-02 (T.B.D: đề xuất `#9CA3AF` = 8.27) |
| trắng trên danger | 4.83 | không (đạt AA) |

## 7. Còn lại
`TODO(perf)` x1 trong `LiveScreen.kt`; PreviewData 6 câu (< 20 theo rule 07); spec Status = DRAFT; T.B.D A-S10-11 (hết quota -> S11 hay S13).
