# 00 — Pipeline, quy ước đặt tên & định dạng Screen Spec (MASTER)

> Đọc `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` trước. File này là **chuẩn chung** của mọi skill trong thư mục này;
> khi các file rule mâu thuẫn: skill (`.claude/commands/*.md`) > file 00 > file 01–11.

## 1. Pipeline

```
SRS nguồn §4.8/§5/§6 (+ docs/SWE.1/LD_SWE1_*_SRS.md nếu có)
      │  /design-screen-spec  (HITL: đề xuất → chủ dự án duyệt; ghi ASSUMPTION vào QA Log)
      ▼
docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md   (Screen Spec — Markdown thuần, parse được bằng script)
      │  /generate-layout          → <Name>Screen.kt (skeleton bố cục) + strings
      │  /generate-screen-from-specs → + <Name>UiState.kt (UiState/UiEvent/UiEffect) + @Preview đủ variant
      │  /generate-screen-full     → chạy cả chuỗi (spec nếu thiếu → layout → screen → check → review)
      │  /generate-screen-logic    → <Name>Route.kt + <Name>ViewModel.kt (binding theo SDD T-SEQ)
      ▼
check_compose_screen.py + screen_spec.py --lint  →  /review-screen  →  docs/REVIEW/LD_UI_<ScreenID>_Review.md
```

Mọi bước ghi quyết định tự thiết kế vào **QA Log**: `docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` (§6).

## 2. Quy tắc "KHÔNG CÓ TÀI LIỆU ĐẶC TẢ UI" (LIVEAPP_PROFILE §6)

Không có Figma, không có bảng thao tác Excel, không có thư viện UI của khách. **Không dừng để xin** chúng. Nguồn hợp lệ duy nhất:
1. SRS nguồn §4 (FR/AC), §5 (S01–S14, §5.2 trạng thái phiên), §6 (token thiết kế), §8 (NFR-A11Y/USE/PERF/THERM);
2. SWE.1 SRS `docs/SWE.1/LD_SWE1_<Function>_SRS.md` (Use Case/Scenario Given-When-Then) — nếu có;
3. SWE.2 SAD, SWE.3 SDD (T-SEQ) — chỉ cho `/generate-screen-logic`;
4. `rules/01–10` của thư mục này.
Phần UI còn thiếu (bố cục chi tiết, chữ, thứ tự, trạng thái rỗng/lỗi) → agent tự thiết kế, ghi `ASSUMPTION`. Chỉ giữ `T.B.D` cho **quyết định sản phẩm** của chủ dự án (giá gói, câu hỏi mở SRS Phụ lục D).

## 3. Registry màn hình (SRS §5.1) & đặt tên

| ScreenID | Name (EN, PascalCase) | Feature package `app.livedirector.ui.<feature>` | Composable (stateless) | Mode | Nguồn chính |
|---|---|---|---|---|---|
| S01 | Onboarding | `onboarding` | `OnboardingScreen` | prelive | FR-ACC-003, FR-SES-001, NFR-USE-001 |
| S02 | Login | `auth` | `LoginScreen` | prelive | FR-ACC-001 |
| S03 | SessionList | `sessions` | `SessionListScreen` | prelive | FR-SES-003, FR-RPT-003 |
| S04 | SessionEditor | `sessions` | `SessionEditorScreen` | prelive | FR-SES-001/002 |
| S05 | Products | `products` | `ProductsScreen` | prelive | FR-PRD-001 |
| S06 | ScriptGenerator | `script` | `ScriptGeneratorScreen` | prelive | FR-AI-001..005 |
| S07 | ScriptEditor | `script` | `ScriptEditorScreen` | prelive | FR-PRE-001..004, FR-TPL-001..003 |
| S08 | Timeline | `timeline` | `TimelineScreen` | prelive | FR-TML-001..003 |
| S09 | PreLiveChecklist | `prelive` | `PreLiveChecklistScreen` | prelive | FR-LIVE-001, NFR-OEM-001 |
| S10 | LiveMode | `live` | `LiveScreen` | **live** | FR-LIVE-002..016, FR-SET-001, NFR-A11Y-001 |
| S11 | Report | `report` | `ReportScreen` | prelive | FR-RPT-001..003 |
| S12 | Settings | `settings` | `SettingsScreen` | prelive | FR-SET-001..003, FR-ACC-002/003 |
| S13 | UpgradePro | `billing` | `UpgradeProScreen` | prelive | FR-PAY-001..003 |
| S14 | Rehearsal | `rehearsal` | `RehearsalScreen` | **live** (dùng chung luật Live — A-UI-LIVE-REHEARSAL) | FR-LIVE-017 |

Mode `live` ⇒ áp dụng `rules/03_live_mode_layout.md` + kiểm 64 dp/flash/contrast; `prelive` ⇒ touch ≥ 48 dp, TalkBack đầy đủ.

| Đối tượng | Quy ước | Ví dụ (S10) |
|---|---|---|
| Module / thư mục | `src/ui/` (Gradle module `ui`) | `src/ui/src/main/java/app/livedirector/ui/live/` |
| Package | `app.livedirector.ui.<feature>`; theme: `app.livedirector.ui.theme` | `app.livedirector.ui.live` |
| File Compose | `<Name>Screen.kt` (stateless), `<Name>Route.kt` (stateful), `<Name>UiState.kt` (UiState + UiEvent + UiEffect), `<Name>ViewModel.kt` | `LiveScreen.kt`, `LiveRoute.kt`, `LiveUiState.kt`, `LiveViewModel.kt` |
| Class | `<Name>UiState`, `<Name>UiEvent` (sealed interface, UI → VM), `<Name>UiEffect` (sealed interface, VM → UI một lần) | `LiveUiState`, `LiveUiEvent`, `LiveUiEffect` |
| Preview | `<Name>Preview_<Variant>` | `LivePreview_AlertSev3Landscape` |
| testTag (hợp đồng bố cục ↔ test) | `"<ScreenID>_<componentName>"` | `S10_panicQuiet` |
| String key | `<feature>_<role>_<name>` (§ rules/09) | `live_panic_quiet` |
| Spec | `docs/SWE.3/ui/LD_SWE3_UI_<ScreenID>_<Name>.md` | `LD_SWE3_UI_S10_LiveMode.md` |
| QA Log | `docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md` | `LD_SWE3_UI_S10_QA.md` |
| Review | `docs/REVIEW/LD_UI_<ScreenID>_Review.md` | `LD_UI_S10_Review.md` |

> `<Name>` trong tên file/class Compose = `<Base>` = tên Composable bỏ hậu tố `Screen` (S10: `LiveScreen` → `Live`); cột `Name` của Metadata (`LiveMode`) chỉ dùng cho tên file spec.
>
> Cảnh báo thuật ngữ: `LIVEAPP_PROFILE §3` gọi "UiEvent (SharedFlow/Channel)" là luồng một-lần VM→UI. Ở thư mục này luồng đó tên **`UiEffect`**; **`UiEvent`** = hành động UI→VM (`onEvent(UiEvent)`).
> Quyết định ghi ở A-UI-NAMING; SWE.3 SDD agent phải dùng cùng tên khi mô tả Presentation unit.

## 4. Định dạng Screen Spec (normative — script `tools/screen_spec.py` parse theo đây)

Heading `## n. <tên>` xác định bảng (script match theo **từ khóa** trong tên, không theo số). Bảng GFM (tên cột đúng; chú thích cuối dạng `(…)` được bỏ qua, vd `Emitted by (Component ID)`), 1 dòng/phần tử, không gộp ô, **không dùng `|` trong ô** (dùng `¦`), không `<br>`, không ảnh, không khối diagram.

| Mục (từ khóa heading) | Cột (đúng thứ tự, đúng tên) |
|---|---|
| `Metadata` | `Key ¦ Value` — khóa bắt buộc: `Screen ID`, `Name`, `Feature`, `Composable`, `Mode` (`live`/`prelive`), `Orientation` (`landscape+portrait`/`portrait`/`landscape`), `Status` (`DRAFT`/`APPROVED`), `Source` |
| `Traceability` | `Source ID ¦ Requirement (tóm tắt) ¦ Covered by (Component ID, …)` |
| `Component table` | `ID ¦ Parent ¦ Kind ¦ Name ¦ Text ¦ Binds ¦ Event ¦ Visible ¦ Style ¦ Color ¦ Size ¦ Note` |
| `UiState` | `Field ¦ Type ¦ Default ¦ Source ¦ Note` |
| `UiEvent` | `Event ¦ Payload ¦ Emitted by (Component ID) ¦ Handled by ¦ Note` |
| `UiEffect` | `Effect ¦ Payload ¦ Produced when ¦ UI reaction ¦ Note` |
| `UI variants` | `Variant ¦ Condition (UiState) ¦ Visible components ¦ Note` |
| `T-FLOW` | `# ¦ From Screen ¦ Trigger ¦ Guard ¦ To Screen ¦ Note` |
| `Strings` | `Key ¦ vi ¦ Note` |
| `Preview matrix` | `Preview ¦ Variant ¦ Fixture ¦ Device/Orientation` |

### 4.1 Component table — ngữ nghĩa cột

| Cột | Giá trị |
|---|---|
| `ID` | `C01`, `C02`, … duy nhất trong spec |
| `Parent` | ID cha hoặc `root`. Thứ tự dòng = thứ tự con trong cha |
| `Kind` | `Box` `Row` `Column` `AdaptiveRow` `AdaptiveBar` `Text` `Button` `IconButton` `Icon` `Banner` `BlinkBorder` `Divider` `Spacer` `Switch` `Checkbox` `TextField` `ProgressBar` `LazyColumn` `Custom` |
| `Name` | camelCase, duy nhất → `testTag("<ScreenID>_<Name>")` |
| `Text` | **key string resource** (phải có trong bảng `Strings`) hoặc `-`. Với `Icon`/`IconButton` = key của contentDescription. Có cả `Binds` ⇒ `Text` là format-string nhận `Binds` làm đối số |
| `Binds` | biểu thức Kotlin chỉ đọc trên `uiState` (vd `uiState.currentSentence`) hoặc `-`. Cấm `!!`, cấm gọi hàm nghiệp vụ |
| `Event` | `UiEvent` phát khi chạm (vd `PanicClicked(slot = 1)`; object: `PauseClicked`) hoặc `-` |
| `Visible` | biểu thức Boolean trên `uiState` hoặc `always` |
| `Style` | token typography: `title body label button banner caption clock teleprompter` hoặc `-` |
| `Color` | token màu: `background onBackground accent onAccent danger onDanger info onInfo readLine severity1` hoặc `-` |
| `Size` | danh sách `;`: `fill` `fillW` `fillH` `weight=<f>` `min=<N>dp` (vùng chạm tối thiểu cả 2 chiều) `minH=` `minW=` `h=` `w=` `pad=` `bar=<N>dp` (độ dày AdaptiveBar) `border=<N>dp` `hz=<N>` (BlinkBorder) |
| `Note` | tự do; `icon=<TênIcon>` cho Icon/IconButton (Material Icons; icon ngoài tập core cần dependency `material-icons-extended`); `align=<TopStart¦TopCenter¦TopEnd¦CenterStart¦Center¦CenterEnd¦BottomStart¦BottomCenter¦BottomEnd>` khi Parent là Box/root; `mirror=<biểu thức Boolean>` lật gương; `ASSUMPTION A-<ScreenID>-nn` khi là quyết định tự thiết kế |

Con của `AdaptiveRow`/`AdaptiveBar` có `weight=` ⇒ nhận `itemModifier` do container cấp (xem `rules/03`).

### 4.2 Quy ước khác
- **T-FLOW** theo `TEXT_ONLY_OUTPUT_POLICY §3`; `From/To Screen` ∈ `S01..S14` hoặc `EXTERNAL:<tên>` hoặc `BACK`. Trigger ghi `UiEvent.<X>` hoặc `UiEffect.<Y>`.
- **UI variants** liệt kê MỌI biến thể hiển thị (kể cả Loading/Empty/Error với Pre-Live; NORMAL/PAUSED/ALERT… với Live) — mỗi variant ↔ ≥1 `@Preview`.
- Spec `Status = DRAFT` → skill sinh code được nhưng review báo `Confirm` cho đến khi chủ dự án chuyển `APPROVED`.

## 5. Cổng HITL

| Cổng | Skill | Nội dung chờ duyệt |
|---|---|---|
| H1 | `/design-screen-spec` | Spec đề xuất + danh sách ASSUMPTION (đề xuất sẵn phương án khuyến nghị, không hỏi mở) |
| H2 | `/generate-screen-logic` STOP-1 | Bảng mapping `UiEvent → ViewModel method → UseCase` + dispatcher |
| H3 | `/generate-screen-logic` STOP-2 | Diff đề xuất |
Còn lại chạy liền; chỗ mơ hồ nhỏ → ASSUMPTION, không dừng.

## 6. QA Log (`docs/SWE.3/ui/QA/LD_SWE3_UI_<ScreenID>_QA.md`)

```
| ID | Loại | Component/Mục | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng | Trạng thái |
```
- `ID` = `A-<ScreenID>-nn` (vd `A-S10-01`; tiền tố màn để không trùng mã `A-nn` của SRS §2.4). Quyết định xuyên màn (theme, naming) = `A-UI-<TÊN>`.
- `Loại` ∈ `ASSUMPTION` (agent tự quyết) | `T.B.D` (chỉ quyết định sản phẩm của chủ dự án) | `FINDING` (mâu thuẫn SRS cần chủ dự án biết).
- `Trạng thái` ∈ `proposed` → `approved`/`rejected` (chủ dự án). File không bao giờ xóa dòng; đổi quyết định = dòng mới tham chiếu dòng cũ.
- Không bịa số liệu pháp lý/chính sách: trích mã SRS (`R1…R5`, `[n]`) hoặc ghi "chưa xác minh".

## 7. Đường dẫn

Chạy từ `AI-skill-agent/SWE3_Screen_Generator/`. `docs/` = `../../docs`, `src/` = `../../src` (hoặc tuyệt đối do người dùng chỉ định). `input/`, `output/` chỉ là vùng đệm (digest, log chạy tool); nguồn sự thật là `docs/` + `src/`.
Python trên Windows: `py -I tools/<tool>.py …` (hoặc `python -I …` nếu `python` thật đã cài; shim Microsoft Store không chạy được).

## 8. Output TEXT-ONLY

Đầu ra = Kotlin + `strings.xml` + Markdown (bảng). Không mockup PNG, không `.puml`, không mermaid, không bước render ảnh/preview-image. "Xem màn hình" = đọc bảng component + `@Preview` trong Android Studio do chủ dự án mở (agent không chụp/xuất ảnh).

## 9. `[DORMANT: DIAGRAM_MODE=puml]`

Chỉ bật khi chủ dự án nói rõ "bật puml". Khi bật, ngoài bảng text, `/design-screen-spec` có thể kết xuất thêm **một** sơ đồ chuyển màn từ bảng T-FLOW (mỗi dòng T-FLOW = 1 mũi tên `From --> To : Trigger [Guard]`), và `/generate-screen-logic` có thể đọc sơ đồ sequence thay cho bảng T-SEQ. Bảng text vẫn là nguồn sự thật; sơ đồ chỉ là bản dẫn xuất. Ví dụ trung tính:

```
S03 --> S04 : UiEvent.NewSessionClicked
S09 --> S10 : UiEffect.NavigateToLive [checklist OK ¦ override]
S10 --> S11 : UiEffect.NavigateToReport
```
Mặc định `DIAGRAM_MODE=text` (xem `CLAUDE.md`): bỏ qua hoàn toàn mục này.
