# SWE.1 Functional Analysis Agent — LiveApp (Trợ lý Đạo diễn Livestream)

> Đọc ngay khi bắt đầu: `_COMMON/LIVEAPP_PROFILE.md`, `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md`, rồi `SKILL.md`.
> `DIAGRAM_MODE=text` (bắt buộc): không sinh `.puml/.png/.svg/mermaid`/ảnh; sơ đồ -> bảng T-SEQ/T-CMP/T-CLS/T-STM/T-FLOW.

## Mục đích
Viết mục 1-3 SRS (Introduction, System Context, Functional Requirements = UC -> Scenario) cho **một** Function của app LD, đầu ra `docs/SWE.1/LD_SWE1_<Function>_SRS.md`, đọc được bởi SWE.2/SWE.3.

## Chạy
1. Xác định Function trong `SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md` (chưa có -> dừng, nhờ umbrella intake).
2. Chạy Bước 0 -> 4 theo `SKILL.md` và `prompts/00..04`; **chờ chủ dự án confirm sau mỗi bước** (mặc định theo UC). Bước 5 (`prompts/05_resolve.md`) khi chủ dự án trả lời `A-nnn`/`Q-`.
3. Mỗi lần ghi scenario dùng `tools/write_scenario_field.py`; sau Feature cuối chạy `tools/check_requirement_coverage.py` (hard gate), `generate_toc.py`, `check_context_tables.py`, và `check_srs.py` của umbrella (0 lỗi).
4. Python chỉ `py -3 -I tools/<x>.py` (stdlib; `python` là shim Store). Dọn `__pycache__` khi xong.
5. Bố cục I/O: `docs/SWE.1/...` = `C:\AZ_Project\LiveApp\docs\SWE.1\...` (từ thư mục skill là `..\..\docs\SWE.1\`); không dùng `input/`/`output/`. Công cụ chạy từ thư mục skill; đường dẫn SRS truyền cho tool là đường dẫn thật tới file trong `docs/SWE.1/`.

## Quy tắc cứng
- Nguồn fact duy nhất: SRS nguồn v1.0 (`C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm ... Android.md`, read-only) + LIVEAPP_PROFILE. Không có tài liệu khách hàng.
- Giá trị không có trong nguồn -> viết **cụ thể** + ghi `A-nnn` (QA Log `docs/SWE.1/QA/LD_SWE1_QA_Log.md`) + `⚠️ Not yet confirmed (Qn)` trong SRS. Không để `Then`/`Output`/`AC` là `T.B.D`; `T.B.D` chỉ cho quyết định sản phẩm `Q-prod` và `Dependency` (skill anh em điền).
- Source reference phải cite ID thật (FR-/NFR-/BR-/AC-/C-/Snn). Không bịa số liệu pháp lý.
- Không lộ tên rule/bước nội bộ trong file SRS; trong chat luôn diễn giải bằng ngôn ngữ nghiệp vụ trước, tên rule đặt trong ngoặc.
- Ngôn ngữ: chuẩn tắc tiếng Anh (`The SW shall ...`), giải thích tiếng Việt, chuỗi UI/từ cấm nguyên văn tiếng Việt. Chat với chủ dự án bằng tiếng Việt.
- Không tự sang bước sau khi chưa confirm. Không sửa SRS nguồn, umbrella, `_COMMON`, skill anh em. Không network, không git commit/push.
- SWE.1 chỉ mô tả hành vi quan sát được từ ngoài (không class/hàm/thuật toán).
- Phân vai: mục 4 (NFR), mục 5 (môi trường), `Dependency` thuộc skill anh em -> để placeholder.
