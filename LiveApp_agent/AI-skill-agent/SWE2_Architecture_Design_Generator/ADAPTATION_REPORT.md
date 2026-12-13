# ADAPTATION_REPORT — SWE2_Architecture_Design_Generator (SWE.2 / SAD) → LiveApp (`LD`)

Phạm vi: chuyển bộ agent SWE.2 gốc (dự án ô tô) thành bộ agent cho app cá nhân **Trợ lý Đạo diễn Livestream** (Kotlin + Compose). Chỉ sửa trong thư mục này; bản gốc đã bị xóa sau khi chuyển thể. Theo chỉ thị của chủ dự án: **dữ liệu của app gốc bị XOÁ, không lưu trữ** (không có `_removed_automotive/`, không có `_dormant/`).

## 1. Đã giữ nguyên (cấu trúc/phương pháp)

- Bộ skill và cấu trúc phase/HITL: component-generator, scenario-components-mapping, sequence-generator, sad-dynamic-design, sad-introduction, sad-toc, qa-log, permission-definer, sad-static-review, sad-dynamic-review (+ sad-review-common).
- Phương pháp phân tích: steps 1–5, nhóm bước G1–G6, exception pattern, input/output state (Owner vs User), check IDs (SC/D/R/C/I/REF/A/K/G/M/S/W), UI-first Type 1/2, relay A→B→C, ARCH_REGISTRY.
- Viewpoints review A–H và cơ chế DT/DD, subagent/resume; đánh số mục SAD 2.2/2.3/2.4/3.1.x để SWE.3 vẫn tìm được.
- Quy ước `ClassName.methodName`; ID `LD_<Feature>_UC_nnn[_SC_<TYPE>_nnn]`, `<UC>_SQ_nnn`, `LD_<Function>_INIT_SQ_001`.

## 2. Đã đổi (rewrite cho LiveApp)

| Nhóm | Thay đổi |
|---|---|
| Component model | Bảng component ô tô → registry LiveApp (`CMP-UI/LIVE/ASR/MATCH/DICT/SYNC/BILL/CORE`, `CMP-EF-*`, `PLT-*`, `EXT-*`); 8 layer UI/Presentation/Domain/Data/Core/Backend/Platform/External; luật phụ thuộc UI→Presentation→Domain←Data |
| §2.4 Interface | Từ "tra file spec" → **agent tự thiết kế** (Kotlin interface, Flow/suspend, Edge Function REST/JSON, API Android thật); cột `Origin` (`ANDROID` / `DESIGNED A-nnn` / `EF-CONTRACT A-nnn` / `T.B.D Q-if-nn`); quy tắc thiết kế (ổn định, tối thiểu, kiểm thử được); §2.4.1 Data Types & Contracts |
| Không có spec ngoài | Mọi chỗ "dừng hỏi file" → tự thiết kế + `A-nnn` trong QA Log; `T.B.D` chỉ cho quyết định sản phẩm |
| Đầu ra sơ đồ | Component diagram → **T-CMP** (bảng); mọi "Sequence diagram" → **T-SEQ** (bảng 8 cột); `DIAGRAM_MODE=text` mặc định; mục `[DORMANT: DIAGRAM_MODE=puml]` chỉ còn phương pháp trung lập |
| Trigger | Soft/Hard key → `Touch / MediaKey / Voice / System / Mixed` (check D16) |
| permission-definer | Quyền hệ thống ô tô → quyền Android runtime/manifest (RECORD_AUDIO, FOREGROUND_SERVICE(_MICROPHONE), POST_NOTIFICATIONS, INTERNET, WAKE_LOCK, VIBRATE, BLUETOOTH_CONNECT…) |
| Rules/guideline | `android-api-constraint.md` và `LIVEAPP_MODULE_COMMUNICATION_POLICY.md` thay các rule/policy ô tô; step1–5, grouping, exception, I/O state, hai guideline viết lại với ví dụ LiveApp (Guardian, Teleprompter, ScriptAI, Timeline, Dictionary delta, Billing) |
| Template | `LD_SWE2_SAD_[Function_Name]_Template.md` (T-CMP, T-SEQ, giữ đánh số mục) |
| Review | Viewpoint C: bỏ đối chiếu baseline firmware của khách, thay bằng tính hiện thực Android + nhất quán nội bộ + `Origin` trung thực + `A-nnn` tồn tại (ST-C0…C5); bằng chứng = dòng bảng text; đầu ra `../../docs/REVIEW/` |
| Từ vựng UI | `UiState` / `UiEvent` (người dùng → ViewModel) / `UiEffect` (một lần ViewModel → UI) áp dụng thống nhất |
| Tools | Viết lại/điều chỉnh để chạy Windows `py -3 -I`, stdlib, không mạng; mặc định phân tích T-SEQ; `--mode puml` tối thiểu |
| CLAUDE.md, README.md | Viết lại cho LiveApp |

## 3. Đã xoá (một dòng, lý do)
Toàn bộ dữ liệu của dự án nguồn (ô tô) đã bị XÓA, không lưu trữ lại. Báo cáo này không chép lại tên riêng của dự án gốc; chỉ ghi loại và số lượng:

- Thư mục `input/` của dự án gốc: tài liệu kiến trúc tổng thể + ánh xạ cấp hệ thống của khách, quy tắc đặt tên Function của khách, mã nguồn/đường dẫn kho git của hệ thống gốc, đặc tả chuyển màn hình/thao tác màn hình, đặc tả interface/sequence nguồn (còn lại thư mục rỗng `input/SWE1` cho SRS của app).
- 1 file dữ liệu tham chiếu API của nền tảng gốc (thay bằng tri thức Android + `rules/android-api-constraint.md`).
- 5 tool gắn với hệ thống gốc: tải interface từ kho nội bộ, phân tích source từ git gốc, kiểm call chain trên mã Java gốc, đọc file screen-operation của khách, tô màu participant `.puml`.
- 2 file guideline gốc (chính sách giao tiếp dịch vụ xe, cách đọc transition JSON) và 1 rule ràng buộc API nền tảng gốc (thay bằng `guideline/LIVEAPP_MODULE_COMMUNICATION_POLICY.md` và `rules/android-api-constraint.md`).
- 1 template SAD mang mã dự án gốc (thay bằng template `LD_`).
- Mọi tham chiếu `plantuml.jar` / render PNG; ví dụ RAM/CPU của nền tảng gốc trong README cũ (thay bằng ước lượng thiết bị Android tầm trung).
- Check TD1/SO1 (đối chiếu transition/screen-operation spec của khách) bị loại khỏi skill vì không còn nguồn đối chiếu.

## 4. Chế độ ngủ đông (dormant)

`DIAGRAM_MODE=puml`: chỉ còn (a) các mục `[DORMANT: DIAGRAM_MODE=puml]` cuối `component-generator.md` và `sequence-generator.md` (phương pháp trung lập: nhóm participant, mũi tên, activation, fragment, ref); (b) nhánh `--mode puml` tối thiểu trong `verify_sequence.py` và `get_sequence_index.py` (quét cú pháp chung); (c) `sad_dynamic_tools.py --mode puml` dừng với thông báo rõ ràng. Không có trình render, không dữ liệu của app gốc.

## 5. Cách gọi từng skill (hiện tại)

| Skill | Lệnh | Vào | Ra |
|---|---|---|---|
| component-generator | `/component-generator [Function]` | SRS `../../docs/SWE.1/LD_SWE1_<F>_SRS.md`, registry | SAD §2.1–2.4 + QA Log |
| permission-definer | `/permission-definer` | SAD §2.2.1 (+ `src/` nếu có) | khối Required Permissions |
| scenario-components-mapping | `/scenario-components-mapping` | SRS + SAD (§2) | Matrix §3.1 (qua `write_matrix.py`) |
| sequence-generator | `/sequence-generator` | SAD với matrix READY | T-SEQ (qua `write_sequence.py`, verify `verify_sequence.py`) |
| sad-dynamic-design | `/sad-dynamic-design` | SRS + SAD | §3.2–3.4 |
| sad-introduction | `/sad-introduction` | SAD + SRS | §1 |
| sad-toc | `/sad-toc` | SAD | TOC (`update_sad_toc.py`) |
| qa-log | giao thức dùng chung | — | `../../docs/SWE.2/QA/<F>_QA_Log.md` |
| sad-static-review | `/sad-static-review [SAD]` | SAD, SRS, QA Log, registry | `../../docs/REVIEW/<SAD_stem>/static/` + report |
| sad-dynamic-review | `/sad-dynamic-review [SAD]` | SAD + dữ liệu static | `../../docs/REVIEW/<SAD_stem>/dynamic/` + report |

## 6. Bằng chứng kiểm thử (Windows, `py -3 -I`, stdlib, không mạng)

Chạy lại ở bước cuối trên `sample/docs/` (và bản sao scratch khi cần ghi):

- `py_compile` OK cho cả 13 file `tools/*.py`; `tools/__pycache__/` đã xoá.
- `verify_sequence.py --all --strict` trên SAD mẫu: `LD_LiveGuardian_INIT_SQ_001` OK (5 hàng), `LD_LiveGuardian_UC_001_SQ_001` OK (17 hàng), 2 placeholder PENDING, 0 lỗi, 0 cảnh báo -> **PASS (exit 0)**.
- `get_sequence_index.py`: JSON hợp lệ (INIT + UC_001_SQ_001 với provides/requires/refs).
- `get_dependency_graph.py --format table`: 3 scenario, 2 usecase, UC_002 phụ thuộc UC_001.
- `update_sad_toc.py` (bản sao scratch): 22 mục, chạy lần 2 giống hệt lần 1 (idempotent).
- `sad_dynamic_tools.py build`: DD-01 4 hàng, DD-02 25, DD-03 5, DD-04 4 SEQ/0 ARW, 1 pack; `check-ids` pass trong lượt kiểm của fork.
- `get_sad_main_components.py`: 8 component với layer/type/package/permissions.
- `write_sequence.py --check` (bản sao scratch): INSERT một T-SEQ mới, validator PASS.
- Kiểm thử của các fork trước đó: 17 biến thể T-SEQ hỏng đều bị phát hiện; INSERT/UPDATE `write_sequence`/`write_matrix` round-trip byte-identical cho LF và CRLF; `sad_dynamic_tools` 8 đột biến bị phát hiện; tool quyền/manifest/thread/resource chạy đúng trên dữ liệu giả.
- Grep rò rỉ (không tính `_COMMON/`): các từ khoá cũ chỉ còn trong câu phủ định ("không có tài liệu/thư viện của dự án gốc…"), mục dormant, hoặc cụm "thay cho …". Không còn file `.puml/.png/.svg/.jar`.

## 7. Khoảng trống đã biết / TODO

1. **Chưa có công cụ kiểm tra tự động khớp ma trận ↔ T-SEQ**; skill hướng dẫn đối chiếu thủ công (Level 2 trong `/sequence-generator`).
2. `--mode puml` chỉ tối thiểu; `sad_dynamic_tools.py` chưa phân tích `.puml`. Chỉ cần nếu sau này bật lại `DIAGRAM_MODE=puml`.
3. Tool quét Kotlin (`get_service_threads.py`, `get_resource_hints.py`, `get_component_manifest_permissions.py`) dùng regex; trả `no_source` khi chưa có `../../src/` (không phải lỗi) — cần chạy lại khi có mã.
4. Viewpoint static kết thúc ở ST-C5; mục `ST-C` cũ về baseline firmware của khách đã bỏ. Section 3.2–3.4 chưa thuộc review động (nhóm I, bổ sung sau — giữ như bản gốc).
5. Đề xuất bổ sung cho `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` (tôi không có quyền sửa file này): (a) fragment mở rộng `ref [SEQ_ID]` (không có `opt`); (b) dòng header `Input States:` / `System State:` của khối T-SEQ; (c) cột `Origin` trong bảng §2.4. Các điểm này đã được ghi trong `rules/sad-text-format.md`.
6. Chưa chạy end-to-end một SAD hoàn chỉnh (sample có UC_001 MAIN + INIT; UC_001 ALTERNATE/UC_002 để placeholder có chủ đích).

## 8. Tệp bổ sung

- `TEXT_PLAYBOOK.txt` — bản rút gọn **thuần văn bản** để huấn luyện agent nhỏ (gửi qua Teams/Outlook): 26.155 ký tự (vượt mục tiêu 22.000 vì phải tự đủ nghĩa, dưới trần 30.000; ~29.7 KB UTF-8), 15 mục `## N.` (1, 2, 3, 4, 5.1–5.5, 6.1, 6.2, 7, 8, 9, 10), mục lớn nhất ~2.9k ký tự (< 6.000). Không dùng bảng markdown ngoài khối `[BLOCK]`/`[/BLOCK]`, không backtick, không thẻ HTML (ký hiệu `[H2]`, `[BR]`, `[CMT-OPEN]` thay cho heading/thẻ xuống dòng/comment khi truyền chữ thuần; có bảng ký hiệu ở đầu mục 6.1).
