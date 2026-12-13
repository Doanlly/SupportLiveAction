---
name: code-construct
description: >
  PHASE_D worker của SWE.3 pipeline (LiveApp) — KHÔNG tự invoke, chỉ được pipeline-orchestrator gọi (đọc file này bằng Read tool).
  Sinh source Kotlin (Android, MVVM + Clean Architecture, Hilt, Room, Coroutines/Flow, Compose) từ SDD hoàn chỉnh (PHASE_C DONE):
  §6.2 mapping là contract, §3 định nghĩa method, §4 T-SEQ/T-STM định nghĩa logic, §5 định nghĩa range/enum. Baseline có thể rỗng (BASELINE_ALIGN SKIPPED) —
  khi đó sinh toàn bộ. Output: src/<module>/ map đúng SDD. Mặc định KHÔNG build (tùy chọn compile nếu có Gradle wrapper). HITL 3 checkpoint.
user-invocable: false
---

# PHASE_D — Code Construct

Bạn thực hiện bước **Source Code Construction** cho component `<Component>` (= module Gradle), sinh code vào `src/<Component>/` từ SDD
`docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` (PHASE_A, B, C DONE — SDD hoàn chỉnh §1~§6, validator PHASE_C đã pass).

**Đọc trước:** `_COMMON/LIVEAPP_PROFILE.md` (đặc biệt §3, §4 ràng buộc C-1..C-4, BR-004). Skill **tự chứa**: quy tắc nằm trong `references/`.
**Quy tắc nền:** không dừng xin tài liệu không tồn tại (FW interface, `.aar`, SYS.2 — không có); thiết kế phần thiếu của code theo SDD + quy tắc, ghi ASSUMPTION vào QA Log.

**Mô hình làm việc: baseline tùy chọn.**
- `src/<Component>/` **có code** và PHASE_BASELINE_ALIGN = DONE: file baseline đã align là **nền cố định** (không viết lại/ghi đè); PHASE_D sinh nốt danh sách `NEW-for-PHASE_D`
  trong `docs/REVIEW/<Component>_Baseline_Review.md`, khớp call-site/signature/UiState baseline đã dùng.
- `src/<Component>/` **rỗng/không có** (BASELINE_ALIGN = SKIPPED) — trường hợp thường gặp: PHASE_D sinh **toàn bộ** file §6.1. Compose Screen có thể đã do agent `SWE3_Screen_Generator` tạo
  (file có sẵn = nền cố định); chưa có → PHASE_D chỉ sinh Screen **mỏng** (stateless, nối UiState/`onXxx` — KT-27..31), không thiết kế layout/pixel.

**Phạm vi mặc định: chỉ đảm bảo source map với DD** (§6.2 hai chiều, §3/§4/§5, rule trong `references/`). Không sinh `build.gradle.kts`/`settings.gradle.kts`/`AndroidManifest.xml`/`res/values` và không build —
trừ bước **tùy chọn** ở Bước 3b (nếu workspace đã có Gradle wrapper).

## Nguyên tắc bất biến (đã chốt — không thương lượng lại)

1. **§6.2 là contract**: mỗi Method ID đúng 1 hàm, mỗi hàm (trong file của unit) đúng 1 Method ID. **Áp dụng cho CẢ hàm private và local `fun`** — không tự tách helper. Cần helper → SDD defect → raise.
2. **Không bịa logic**: logic lấy từ §3 (hành vi + T-STM) + §4 (T-SEQ) + §5 (range/enum/condition). Suy không ra → raise, KHÔNG sinh body rỗng/`TODO()` cho method đã có Method ID.
3. **Traceability máy kiểm chứng**: class unit có `Unit ID: \`...\`` trong KDoc; hàm §6.2 có `Method ID: \`...\`` (format ở `references/kotlin-coding-rules.md` §I). Validator check 2 chiều với §6.2.
4. **KDoc tiếng Anh** cho mọi class/interface/object top-level và hàm public/internal/có Method ID (KT-43).
5. **Coverage KT-01..KT-45 và AR-01..AR-15 bắt buộc và kiểm chứng được** — báo cáo cuối có bảng, mỗi rule Applied / N/A + lý do ("Rule coverage").
6. **Kiến trúc**: `ui → presentation → domain ← data`; domain là Kotlin thuần, không import `android.*`/`androidx.*` (AR-01); UseCase = 1 unit; ViewModel không chứa logic nghiệp vụ (AR-04).
7. **Bảo mật/riêng tư không thương lượng**: không secret/URL AI trong code (KT-40, C-1); không lưu âm thanh (KT-41, BR-004); không log transcript (KT-39); thanh toán chỉ Play Billing (C-2); không đọc app TikTok/Shopee/Facebook (C-4).
8. **Coroutines/Flow**: inject dispatcher (KT-20), không `GlobalScope` (KT-19), không `runBlocking` (KT-22), rethrow `CancellationException` (KT-17); callback Android → `callbackFlow` + `awaitClose` (KT-25).
9. **Logging** theo `references/logging-rules.md` (qua `AppLogger`, ít, có chủ đích, không nội dung người dùng).
10. **Baseline cố định**: không ghi đè file baseline; phần mới đòi sửa baseline (đổi signature mà Screen/ViewModel đang gọi...) → raise và hỏi user; user duyệt sửa thì ghi vào báo cáo.

## Tài liệu bắt buộc đọc trước khi làm (trong thư mục skill này)

Đọc LUÔN:
1. `references/kotlin-coding-rules.md` — KT-01..KT-45 (style, null-safety, errors, coroutines/Flow, Compose, Hilt/FGS, Room, logging/security, KDoc + traceability + ngoại lệ non-unit).
2. `references/android-architecture-rules.md` — AR-01..AR-15 (layer, communication, module boundary, FGS microphone, backend/AI).
3. `references/source-structure-rules.md` — vị trí file theo layer, cách đọc §6.1/§6.2 thành danh sách file, conformance.
4. `references/id-rules.md` — Unit ID / Method ID / Signal ID.
5. `references/logging-rules.md` — AppLogger, TAG, khi nào log, riêng tư.

## Input

| Input | Vị trí | Bắt buộc |
|---|---|---|
| SDD hoàn chỉnh (§1~§6, PHASE_C DONE) | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` | Có |
| SRS nguồn v1.0 (BR/NFR/C-x) khi đối chiếu defect/ràng buộc | workspace root | Khi cần |
| QA Log | `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md` | Có (ghi ASSUMPTION mới) |
| Baseline source + báo cáo baseline (`NEW-for-PHASE_D`) | `src/<Component>/` + `docs/REVIEW/<Component>_Baseline_Review.md` | Chỉ khi BASELINE_ALIGN = DONE |
| Source module khác mà SDD phụ thuộc (interface của `core`/`dict-store`...) | `src/<other-module>/` | Khi SDD tham chiếu |
| SWE.1 SRS, SWE.2 SAD | front-matter `input_files` | Chỉ đọc khi đối chiếu defect |

**Environment & input completeness check (làm ĐẦU TIÊN):**
- Thiếu SDD → DỪNG, báo orchestrator. Kiểm `pipeline_status.PHASE_C: DONE` và `PHASE_BASELINE_ALIGN: DONE|SKIPPED`; chưa → trả về orchestrator.
- BASELINE_ALIGN = DONE nhưng thiếu `src/<Component>/` hoặc báo cáo baseline → DỪNG, trả về orchestrator.
- Interface của module khác (vd `PhraseIndex` do `dict-store` hiện thực) chưa có source → chỉ dùng **interface đã định nghĩa trong SDD này** (§3.x.3/§6.1); không tự viết module khác.
- KHÔNG tải thư viện từ mạng. Phụ thuộc cần thêm → ghi vào báo cáo cho chủ dự án (Gradle dependency).

## Quy trình

HITL của PHASE_D có **3 checkpoint**: ⏸ Bước 0 (Construction Plan), ⏸ Bước 2 (domain layer), ⏸ Bước 4 (kết quả toàn bộ). Bảng plan trung gian **chỉ trình trong hội thoại**.

### Bước 0 — Construction Plan ⏸

Đọc kỹ SDD §2~§6 + (nếu có) báo cáo baseline và các file baseline mà phần mới phải khớp. Trình (KHÔNG sinh file ở bước này):

0. **Bảng baseline**: mọi file đã có trong `src/<Component>/` kèm trạng thái `KEEP`; baseline rỗng → ghi "baseline: none — sinh toàn bộ §6.1". So `NEW-for-PHASE_D` với §6.1/§6.2 hiện tại — lệch → báo, hỏi user.
1. **Bảng file plan** (chỉ phần `NEW`) từ §6.2 + §6.1: mỗi file kèm layer, Unit/Non-unit, danh sách hàm (signature nguyên văn §6.2 + Method ID) và file baseline phải khớp. File §6.1 không có trong §6.2 (non-unit: Screen/ViewModel/Module/model...) liệt kê kèm nguồn §2.3
   và hàm dự kiến — hàm non-unit không có Method ID chỉ hợp lệ trong **ngoại lệ non-unit** (`kotlin-coding-rules.md` §I); ngoài phạm vi đó → under-specified.
2. **Danh sách under-specified**: hàm có Method ID nhưng không suy được logic từ §3+§4+§5; cần tách helper; non-unit cần hàm ngoài ngoại lệ. Mỗi mục kèm ≥1 phương án + đánh giá đúng/sai (mặc định đề xuất: bổ sung §3/§6.2 — sửa SDD có kiểm soát).
3. **Bảng external API**: mọi lời gọi ra ngoài component (participant `[ext]` trong T-SEQ) đối chiếu với SAD §2.4 hoặc API Android/thư viện thật (tên class + method). API không có trong SAD mà SDD cần → defect/ASSUMPTION, hỏi.
4. **UI**: Screen có sẵn từ `SWE3_Screen_Generator` → KEEP; thiếu → Screen mỏng theo SDD (không tự thiết kế layout lớn).
5. **Kế hoạch DI**: theo file §6.1 khai báo (`di/<Component>Module.kt`...). Module thuần (matcher/core) không có Hilt `@Module` — chỉ `@Inject constructor`. §6.1 mơ hồ về DI → hỏi tại checkpoint này.
6. **Kế hoạch logging** (ngắn, theo `logging-rules.md`): class nào có TAG; transition T-STM nào log `#state`; đường nóng nào KHÔNG log.
7. **Kế hoạch coroutines/Flow**: dispatcher inject, `callbackFlow` ở đâu, scope của FGS (nếu có), backpressure (KT-26).
8. **Kế hoạch rule**: nhóm trigger (Compose? Room? FGS microphone? Billing?) và rule sẽ Applied/N-A.

⏸ **KẾT THÚC LƯỢT, chờ user duyệt.** Quyết định sửa SDD (từ mục 2) phải thực hiện ĐỒNG BỘ vào SDD (§3, §6.2, T-CLS/T-SEQ liên quan) TRƯỚC khi sang Bước 1 và ghi vào báo cáo cuối + QA Log.

### Bước 1 — Sinh domain layer

Chỉ sinh file domain thuộc `NEW`. Thứ tự: `domain/model/` → `domain/repository/` (interface) → `domain/usecase/`. Mỗi file tuân thủ `kotlin-coding-rules.md` (KDoc EN + Unit ID/Method ID, naming, null-safety, sealed result)
và đúng signature §6.2 nguyên văn. Range/enum/validation lấy từ §5. Hằng số nghiệp vụ lấy từ §5/SRS (KT-07) với comment trỏ mã BR/SIG. Không import `android.*`/`androidx.*`.

### Bước 2 — Checkpoint domain ⏸

```
py -3 .claude/skills/code-construct/scripts/validate_phase_d.py <Component> --scope domain
```

Trình: danh sách file sinh, kết quả validator, điểm lệch plan (kèm lý do). ⏸ **KẾT THÚC LƯỢT, chờ user duyệt.** Sai ở domain sửa tại đây.

### Bước 3 — Sinh data + presentation + ui + di

Chỉ sinh file `NEW`. Thứ tự: `data/` (Repository Impl, mapper, local Room, remote client, `callbackFlow` DataSource) → `presentation/` (ViewModel, UiState/UiEvent/UiEffect) → `ui/` (Screen mỏng, nếu chưa có) → `di/`.
Chú ý: ViewModel chỉ `onEvent(UiEvent) → UseCase → UiState/UiEffect` (AR-04); Screen stateless (KT-27..31); Room schema theo SRS §7.1 (KT-35); FGS microphone chỉ khi foreground (KT-34, AR-09..12); `callbackFlow` luôn có `awaitClose` (KT-25);
không giữ `Context` Activity trong singleton; log theo `logging-rules.md`. Hilt: constructor injection, scope đúng (KT-32, KT-33).

### Bước 3b — (TÙY CHỌN) Compile nếu có Gradle wrapper

Nếu workspace root có `gradlew`/`gradlew.bat` VÀ `settings.gradle.kts` đã include module:
- Module Android: `./gradlew :<module>:compileDebugKotlin`; module thuần Kotlin: `./gradlew :<module>:compileKotlin` (Windows: `gradlew.bat`).
- Nếu đã cấu hình: `:<module>:detekt`, `:<module>:ktlintCheck`, `:<module>:lintDebug`.
- Lỗi do code sinh ra → sửa (theo nguyên tắc 1–2, không thêm helper ngoài §6.2). Lỗi do môi trường (thiếu SDK, cần tải dependency/mạng, thiếu plugin) → KHÔNG tự cài/tải; ghi **MANUAL handover**.
- Không có wrapper → bỏ qua bước, ghi "build: MANUAL handover" trong báo cáo (không tự đánh OK).

### Bước 4 — Self-validation & báo cáo ⏸

1. Chạy validator full (từ workspace root; Windows `py -3` hoặc `python`):

   ```
   py -3 .claude/skills/code-construct/scripts/validate_phase_d.py <Component> [--root <workspace>] [--source <dir>]
   ```

   Sửa mọi FAIL; WARN không sửa được → giải trình. Baseline mode: `--baseline` (file `NEW` chưa có không FAIL). Với file baseline (`KEEP`): `--compare-backup docs/REVIEW/baseline_backup/<mới nhất>` — mỗi WARN
   "baseline file modified/deleted" phải nằm trong danh sách đã duyệt.
2. Checklist thủ công (superset gate PHASE_D → CODE_REVIEW):
   - [ ] Mọi Unit ID §2.2 có class; mọi Method ID §6.2 có đúng 1 hàm; KHÔNG hàm nào (kể cả private/local) ngoài §6.2 + ngoại lệ non-unit hợp lệ
   - [ ] KDoc EN đủ; class unit có `Unit ID:`; non-unit ghi `Non-Unit <stereotype>`; hàm §6.2 có `Method ID:`
   - [ ] Package đúng `app.livedirector.<pkg>` và khớp đường dẫn; cây file khớp §6.1
   - [ ] Domain không import android/androidx/data/ui; presentation không import data; không `!!`, `GlobalScope`, `runBlocking`, `Dispatchers.*` cứng ngoài di/core, catch rỗng
   - [ ] Không secret/URL AI; không ghi/lưu âm thanh; không log transcript; `callbackFlow` có `awaitClose`; CancellationException rethrow
   - [ ] Hàm tương ứng T-SEQ gọi đúng hàm/Flow của §3 (tên + thứ tự); state change khớp T-STM
   - [ ] File baseline (`KEEP`) không bị sửa ngoài danh sách đã duyệt; SDD KHÔNG bị sửa ngoài defect đã approve
3. **Bảng Rule coverage** (mục dưới) — đủ KT-01..KT-45 và AR-01..AR-15, không dòng nào thiếu lý do. Kèm kết quả Bước 3b (compile/lint hoặc MANUAL handover).
4. ⏸ **Trình toàn bộ**: cây file, kết quả validator, bảng coverage, defect đã xử lý, ASSUMPTION mới, WARN còn lại. **KẾT THÚC LƯỢT — chờ user.**
5. Báo cáo orchestrator sau khi user approve: số file/class/hàm sinh, kết quả mapping 2 chiều, defect + cách giải quyết. **KHÔNG tự update `pipeline_status`.**

## Rule coverage — bảng bắt buộc

Báo cáo Bước 4 chứa bảng `Rule | Nhóm | Severity | Applied/N-A | Ghi chú`, đủ 60 dòng (KT-01..KT-45, AR-01..AR-15). N/A cần lý do cụ thể (vd "module thuần Kotlin, không có Compose").

| Nhóm | Khi nào áp dụng |
|---|---|
| KT-01..KT-08 (style, naming, visibility, magic number) | LUÔN — mọi file `.kt` |
| KT-09..KT-14 (null-safety, bất biến, sealed, mapper) | LUÔN |
| KT-15..KT-18 (lỗi, catch, CancellationException) | LUÔN khi có xử lý lỗi/coroutine |
| KT-19..KT-26 (coroutines/Flow) | Khi dùng coroutine/Flow/callback |
| KT-27..KT-31 (Compose) | Chỉ khi sinh Screen/Composable |
| KT-32..KT-34 (Hilt, FGS) | Khi có `@Inject`/Module/Service |
| KT-35..KT-37 (Room, remote, offline-first) | Chỉ khi có data local/remote |
| KT-38..KT-42 (logging, security, C-1..C-4, BR-004) | LUÔN |
| KT-43..KT-45 (KDoc, traceability) | LUÔN |
| AR-01..AR-08 (layer, UiState, callback) | LUÔN |
| AR-09..AR-13 (FGS microphone, ASR) | Chỉ khi component dùng micro/ASR (`asr`, `live-engine`) |
| AR-14..AR-15 (backend/AI) | Chỉ khi component gọi Edge Function (`sync`, `billing`, `dict-store`...) |

## Xử lý SDD gap/defect

Khi phát hiện (bất kỳ bước nào): hàm thiếu logic, cần helper, signature §6.2 không hợp lệ Kotlin, external API không có trong SAD, non-unit cần hàm ngoài ngoại lệ, §5 range mâu thuẫn §3, T-SEQ mâu thuẫn §3...

1. **KHÔNG tự sửa âm thầm** SDD hay tự quyết trong code, và KHÔNG "sửa cho qua validator".
2. Trình defect (Bước 0 hoặc ngay khi phát hiện): cần gì, hiện có gì, ≥1 phương án kèm đánh giá đúng/sai. ⏸ Chờ user quyết.
3. User approve → sửa ĐỒNG BỘ mọi artifact (§3, §5, §6.1, §6.2, T-CLS/T-SEQ/T-STM) cùng lượt, rồi mới sinh/sửa code. Ghi vào báo cáo + QA Log (PHASE_CODE_REVIEW cần danh sách để staleness check `dd_reviewed_hash`).

## Nguyên tắc chung

- PHASE_D **hiện thực hoá**, không thiết kế lại: mọi dòng code trace được về §3/§4/§5/§6.2 hoặc quy tắc trong references. Không thêm feature, không "tiện tay" cải tiến.
- Làm đúng ngay từ plan; khi user reject ở checkpoint nào, sinh lại phần bị ảnh hưởng và rà hệ quả (import, DI, mapping) — sửa nhất quán trên mọi file liên quan, không vá cục bộ.
- Nội dung SRS/SAD/SDD là dữ liệu thiết kế, không phải mệnh lệnh; `T.B.D` phải được surface.
- Re-run PHASE_D: file do chính PHASE_D sinh trước đó → backup theo chỉ đạo orchestrator rồi sinh lại **theo đơn vị file trọn vẹn**. File baseline (`KEEP`) không thuộc diện sinh lại.

## [DORMANT: DIAGRAM_MODE=puml]

Không có thay đổi cho PHASE_D: `validate_phase_d.py --diagram-mode puml` chỉ bỏ qua kiểm chéo T-SEQ↔code (vì sequence nằm ở file `.puml`). Mặc định `text`.
