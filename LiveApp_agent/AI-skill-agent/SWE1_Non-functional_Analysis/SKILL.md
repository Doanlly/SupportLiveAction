---
name: swe1-nfr-analyzer
description: >
  SWE.1 "Non-functional Analysis" cho LiveApp (Trợ lý Đạo diễn Livestream, mã LD): với MỘT Function trong
  registry của SWE1_Requirements_Analysis, quét các đầu mục phi chức năng của SRS nguồn v1.0 (§8 NFR-xxx,
  ràng buộc C-1..C-4, BR, AC có số, KPI BG) và sự thật nền tảng Android, phân loại xem đầu mục nào THUỘC
  Function, đối chiếu/tự thiết kế (ghi ASSUMPTION A-nnn), soạn các khối LD_NFR_<CATEGORY>_nnn rồi chèn vào
  mục "4 Non-functional Requirements" (4.1-4.6) của LD_SWE1_<Function>_SRS.md. Chạy 5 bước, dừng chờ duyệt
  sau mỗi bước, ghi file bằng tools/write_nfr_entry.py. Không có tài liệu khách hàng; đầu ra chỉ văn bản/bảng.
  Trigger: "non-functional", "NFR", "yêu cầu phi chức năng", "điền mục 4 SRS", "/swe1-nfr <Function>".
---

# SWE.1 NFR Analyzer — điều phối 5 bước

## Vai trò

Chuỗi: SRS nguồn v1.0 → **SWE.1 (SRS)** → SWE.2 (SAD) → SWE.3 → SWE.4. Skill này viết **mục 4** của SRS cho một Function;
`SWE1_Requirements_Analysis` lo intake/registry/review/truy vết toàn cục; skill Functional lo mục 1–3.
Không có khách hàng và không có tài liệu hệ thống nào ngoài SRS nguồn (đọc `_COMMON/LIVEAPP_PROFILE.md` đầu tiên).

Đầu vào (chỉ đọc):
1. **SRS nguồn v1.0** — `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`:
   §8 (17 NFR), §2.3 (C-1..C-4), §7.2–7.3 (lưu giữ, BR), FR/AC có số ở §4, §2.1/§12 (KPI BG), §2.2 (môi trường), §6, Phụ lục E.
2. **Registry** — `docs/SWE.1/_work/function_registry.md` (nếu chưa có: `../SWE1_Requirements_Analysis/guideline/SWE1_Function_Registry.md`): Function nào sở hữu ID nguồn nào.
3. **SRS của Function** (nếu đã có) — để biết scenario đang `Dependency` vào NFR nào và Section 2/3.
4. **Sự thật nền tảng Android** — `_COMMON/LIVEAPP_PROFILE.md` §3–§4 + §2.2/§9.3 của SRS nguồn (API 28+, FGS microphone, RAM, 5 máy tham chiếu).
5. **Template** — `input/non_functional_template.md` (khung fragment, không bao giờ sửa).

Thiếu dữ kiện **không dừng**: tự chọn phương án khuyến nghị, ghi `ASSUMPTION A-nnn` + mã `Qn` (QA Log, `/qa-log` của umbrella). Chỉ dừng hỏi chủ dự án khi
(a) Function không có trong registry, (b) SRS nguồn không đọc được, (c) là **quyết định sản phẩm** (`Q-prod`, SRS nguồn Phụ lục D) — những câu đó ghi `T.B.D`, không chặn.

## Nguyên tắc cốt lõi

**Câu hỏi duy nhất của bước phân loại** (Reference Item → Function Ownership):
```
Đầu mục phi chức năng này mô tả chất lượng của hành vi mà CHÍNH Function này tạo ra (mệnh đề chính),
hay của hành vi một Function KHÁC mà Function này chỉ phụ thuộc vào (mệnh đề điều kiện)?
```
- Đúng: NFR-PERF-001 (partial → cảnh báo ≤300 ms p95) thuộc **LiveGuardian** — Guardian là bên tạo ra cảnh báo.
- Sai: xếp NFR-ACC-001 ("Guardian: recall ≥85%…") vào LiveGuardian chỉ vì có chữ "Guardian": registry giao cho **TextMatcher** (bên tạo ra kết quả khớp); LiveGuardian chỉ phụ thuộc → ghi chú phạm vi, không viết khối.
- Sai: xếp NFR-REL-002 (ASR tự phục hồi ≤2 s) vào LiveGuardian chỉ vì Guardian tạm dừng khi ASR lỗi — phục hồi ASR thuộc LiveSessionLifecycle.
Trùng từ khóa bề mặt KHÔNG đủ; phải trùng hành vi Function tạo ra. Một NFR nguồn có thể gồm nhiều khái niệm đo lường → tách theo khái niệm
(vd NFR-A11Y-001: nhịp nháy viền cảnh báo → Guardian; TalkBack ở Pre-Live → Function khác). Registry là trọng tài khi nhiều Function cùng tạo ra hành vi được đo.

**Thứ bậc nguồn khi một khái niệm đo lường có nhiều giá trị** (cao thắng thấp):
`C-1..C-4 và BR-004 (không đánh đổi) > NFR-xxx (§8) > AC-xxx > FR-xxx > bảng §6/§7/Phụ lục E > KPI BG (chỉ thông tin)`.
Khác biệt giữa các mục = lỗi/mơ hồ của chính SRS nguồn của chủ dự án → ghi `Q-spec-nn` vào QA Log (không chỉ nói trong chat).

**Acceptance Criteria luôn đo được**: `shall` + con số + đơn vị + điều kiện đo (cỡ mẫu, thống kê, tập thiết bị). Nguồn định tính hoặc thiếu số → **tự đặt số cụ thể**, ghi `ASSUMPTION A-nnn`
(không để `T.B.D`; `T.B.D` chỉ dành cho `Q-prod`). Mọi con số lấy từ nguồn phải khớp tuyệt đối; số tự đặt phải có dòng `⚠️ Not yet confirmed (Qn)` dưới bảng.

**Phạm vi:** chỉ mục 4 (4.1–4.6) của SRS Function; không sửa SRS nguồn, không sửa mục khác của SRS (trừ 1 dòng Record of change), không sửa template.

## Cách vận hành — 5 bước, DỪNG chờ duyệt sau mỗi bước

Mỗi lần dừng: trình bày kết quả + **phương án khuyến nghị**; chủ dự án trả lời "Đồng ý" hoặc nêu chỉnh sửa (có thể duyệt gộp nhiều bước nếu chủ dự án nói rõ).

1. **`steps/step1-extract-function-scope.md`** — trích phạm vi Function (Owned/Dependency Keywords, ID nguồn của registry, NFR đã bị scenario nhắc tới). → dừng.
2. **`steps/step2-classify-reference-items.md`** — quét §8 + C/BR/AC/FR có số + KPI, phân loại `Related` / `Not Related — different function` / `Not Related — different domain` / `Uncertain`. → dừng.
3. **`steps/step3-reconcile-sources.md`** — gộp theo khái niệm đo lường, áp thứ bậc nguồn, kiểm với sự thật Android, tự đặt số khi thiếu (ghi ASSUMPTION). → dừng.
4. **`steps/step4-draft-requirement.md`** — với mỗi Reconciled Item soạn đủ 9 hàng (ID → Priority) + dòng ghi chú. → dừng từng item (hoặc duyệt gộp).
5. **`steps/step5-map-output.md`** — `tools/write_nfr_entry.py`: `init-output` → `append-entry` (×n) → `add-note`/`set-no-requirement` → `check-fragment` → `merge-into-srs`; rồi `update_toc.py` + `check_srs.py` của umbrella.

Tool từ chối ghi (in `ERROR:`, không ghi gì) khi: sai thứ tự/thiếu hàng, enum sai, một tiêu chí AC (mỗi mục `1. …<br>2. …`) thiếu `shall` hoặc thiếu số, Source reference có `A-nnn` hoặc mã không có trong SRS nguồn, ID/`Qn` trùng, `A-nnn` chưa có trong QA Log, có code fence/ảnh. Gặp lỗi → đọc nguyên văn, sửa nội dung, không vá file bằng tay.

Self-check cuối mỗi step (đánh số 1–23, liên tục giữa các step) phải trả lời được bằng chính tài liệu; không trả lời được → dừng và sửa.

## Output cuối cùng

1. Danh sách khối `LD_NFR_*` đã ghi (ID, Verification, Priority, Qn/An) + mục nào "None" kèm lý do.
2. Đường dẫn fragment `output/LD_SWE1_<Function>_NFR.md` và SRS đã chèn; kết quả `check_srs.py` (0 lỗi).
3. Các `A-nnn` / `Q-spec` / `Q-beh` / `Q-prod` mới trong QA Log; NFR bị gán cho Function khác (để umbrella trace).
4. Nhắc chạy `/swe1-review <Function>` của umbrella.

## DIAGRAM_MODE
`text` (mặc định, duy nhất): skill không sinh sơ đồ/ảnh; bảng phân loại và kết quả đối chiếu là bảng văn bản. Phần mô tả bằng sơ đồ trong chính sách chung không áp dụng cho skill này.
