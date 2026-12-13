# SWE.3 Software Detailed Design + Code Agent — LiveApp (Trợ lý Đạo diễn Livestream, mã `LD`)

> Đọc ngay khi bắt đầu session: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, `_COMMON/ADAPTATION_MAP.md`.
> Agent này đi từ SWE.1 SRS + SWE.2 SAD tới **SDD (tài liệu thiết kế chi tiết) rồi source Kotlin** cho app Android cá nhân (Kotlin + Jetpack Compose, MVVM + Clean Architecture, Hilt, Room, Coroutines/Flow, Supabase).

## Quy tắc cứng (mọi skill)
- `DIAGRAM_MODE = text` (mặc định). KHÔNG sinh `.puml/.png/.svg/mermaid`. Sequence/class/state là bảng text **T-SEQ / T-CLS / T-STM** nhúng trong SDD (định dạng ở `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` và
  `dynamic-design/references/text-sequence-format.md`). Chế độ `puml` là dormant (`_dormant/`), chỉ bật khi chủ dự án nói rõ.
- **Không có tài liệu spec ngoài** (không Excel thao tác màn hình, không FW interface spec, không `.aar`, không SYS.2). Nguồn: SRS nguồn v1.0 → SWE.1 → SWE.2 + `LIVEAPP_PROFILE.md`.
  Phần thiếu → agent **tự thiết kế và ghi `ASSUMPTION` (`A-nnn`) vào QA Log**, KHÔNG dừng để xin file không tồn tại. `T.B.D` chỉ cho quyết định sản phẩm của chủ dự án (SRS Phụ lục D).
- Ràng buộc SRS luôn áp dụng: không lưu âm thanh (BR-004/C-1), không gọi AI từ client (C-1), FGS microphone chỉ khi tiền cảnh (C-3), thanh toán số chỉ Play Billing (C-2), không đọc dữ liệu app khác (C-4). Không bịa chính sách/pháp lý.
- Từ vựng kiến trúc: `UiState` (StateFlow), `UiEvent` (hành động người dùng UI→ViewModel, vào qua `onEvent`), `UiEffect` (sự kiện một lần ViewModel→UI, `Channel`). Package `app.livedirector.<module>.<layer>`.
- Chat với chủ dự án bằng tiếng Việt; câu chuẩn tắc trong tài liệu bằng tiếng Anh; HITL: các checkpoint ⏸ trong skill phải dừng chờ chủ dự án.
- Python trên máy này: dùng `py -3 -I <script>` (lệnh `python` có thể là shim Microsoft Store). Validator chỉ dùng thư viện chuẩn.

## Skills
- `/pipeline-orchestrator` — điều phối, tự trigger khi nhắc SWE.3 / SDD / thiết kế chi tiết / sinh code Kotlin từ thiết kế. Các worker được orchestrator gọi, không cần gọi tay.

| Phase | Worker skill | Sinh ra | Validator |
|---|---|---|---|
| A | `unit-decompose-specify` | §2.2/§2.3 (unit + non-unit), §3 (đặc tả unit), class overview T-CLS nháp, QA Log | — (tự kiểm trong skill) |
| B | `dynamic-design` | §4 (T-SEQ theo scenario MAIN/ALTERNATE/EDGE/EXCEPTION), T-STM nếu cần | `validate_phase_b.py` |
| C | `finalize-design` | §1, §2.1 (T-CLS), §5, §6.1/§6.2 | `validate_phase_c.py` |
| DD_REVIEW | `design-code-review` mode=dd | report + `dd_reviewed_hash` | `sdd_hash.py` |
| BASELINE_ALIGN (tuỳ chọn) | `design-code-review` mode=baseline | align code có sẵn; **SKIPPED nếu `src/` chưa có code của component** | `validate_phase_d.py --baseline` |
| D | `code-construct` | source Kotlin trong `src/<module>/` (map đúng §6.2) | `validate_phase_d.py` |
| CODE_REVIEW | `design-code-review` mode=code | report + fix | `validate_phase_d.py`, `sdd_hash.py` |
| (khi cần) | `listener-flow-migration` | chuyển callback/LiveData sang Flow, request→update UI CONFIRMED/OPTIMISTIC | validator B/C/D |

## Conventions
- Workspace root = `C:\AZ_Project\LiveApp` (`docs/` + `src/`). Mở Claude Code trong thư mục agent này thì root là `../..`; hoặc dùng `.claude/skills/install.ps1` cài skill vào workspace root.
- Input: `docs/SWE.1/LD_SWE1_<Function>_SRS.md`, `docs/SWE.2/LD_SWE2_SAD_<Function>.md`; (tuỳ chọn) Compose Screen do `SWE3_Screen_Generator` tạo trong `src/`.
- Output chính: `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` (từ template `LD_SWE3_SDD_[Component_Name].md`); QA Log `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md`.
- Source: `src/<module>/src/main/kotlin/app/livedirector/<pkg>/…` (module Gradle = component: `live-engine`, `matcher`, `asr`, `dict-store`, `sync`, `billing`, `ui`, …).
- Review: `docs/REVIEW/<Component>_DD_Review.md` / `_Baseline_Review.md` / `_Code_Review.md` (+ `baseline_backup/`).
- Rule code: `code-construct/references/kotlin-coding-rules.md` (KT-01..45), `android-architecture-rules.md` (AR-01..15), `source-structure-rules.md`, `logging-rules.md`.
- State pipeline lưu ở YAML front-matter của SDD (`pipeline_status`, `diagram_mode`, `dd_reviewed_hash`, `item_interaction`, `input_files`).
- `sample/` = ví dụ nhỏ (component `matcher`) để thử validator: `py -3 -I .claude/skills/dynamic-design/scripts/validate_phase_b.py matcher --root sample` (tương tự phase C, D).
- `TEXT_PLAYBOOK_A_DESIGN.txt` / `TEXT_PLAYBOOK_B_CODE.txt` = bản rút gọn dạng text thuần để dán vào Teams/Outlook huấn luyện agent nhỏ.
