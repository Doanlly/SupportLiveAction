# SWE1 Function Registry — đề xuất chia SRS nguồn thành các file SWE.1

> **Trạng thái: ĐỀ XUẤT** (agent tạo, chưa chủ dự án xác nhận). `/swe1-intake` đưa bảng này cho chủ dự án duyệt/sửa (HITL #1) rồi chốt vào `docs/SWE.1/_work/function_registry.md`.
> Nguyên tắc chia: 1 Function = 1 file `LD_SWE1_<Function>_SRS.md` ≈ một module/khối hành vi mà SWE.2 sẽ thiết kế thành 1 SAD; ≤ ~8 UC / file; ranh giới theo module client của SRS nguồn Phụ lục E (`ui, live-engine, asr, matcher, dict-store, sync, billing`) và backend Edge Functions.

| # | Function (tên file) | Feature prefix gợi ý | FR nguồn | BR / AC / NFR / C liên quan | Màn hình | Module đích (SWE.2/3) |
|---|---|---|---|---|---|---|
| F01 | `AccountPrivacy` | `AccountAuth`, `ConsentPrivacy`, `Onboarding` | FR-ACC-001..003, FR-SET-002 | BR-004, BR-005, AC-ACC-001/002, NFR-PRIV-001/002, NFR-SEC-002 | S01, S02, S12(riêng tư) | `core`, `sync` (+ Supabase Auth) |
| F02 | `SessionSetup` | `SessionManagement`, `ProductEntry`, `TemplateLibrary` | FR-SES-001..003, FR-PRD-001, FR-TPL-001..003 (FR-PRD-002/003 = P2/P3 deferred) | BR-001, BR-002, AC-SES-001 | S03, S04, S05 | `ui`, `core` |
| F03 | `ScriptAI` | `ScriptGeneration` | FR-AI-001..005 | BR-003 (quota AI), AC-AI-001, C-1, NFR-SEC-001/003 | S06 | `sync`, backend `generate-script` |
| F04 | `PreCheck` | `PreLiveCheck` | FR-PRE-001..004 | AC-PRE-002, BR-005 | S07 | `ui`, `matcher` |
| F05 | `TextMatcher` | `TextNormalize`, `PhraseMatch`, `ScriptAlign` | (BR-006/007 là nguồn) | BR-006, BR-007, NFR-ACC-001, BR-001 (nạp luật) | — | `matcher` |
| F06 | `TimelinePlanner` | `TimelinePlan` | FR-TML-001..003 | — | S08 | `ui`, `core` |
| F07 | `LiveTeleprompter` | `Teleprompter`, `ScrollFallback`, `HandsFree` | FR-LIVE-002, 003, 004, 011, 012 (FR-LIVE-013 = P2) | AC-LIVE-002, AC-LIVE-012, NFR-PERF-002 | S10 | `live-engine`, `ui` |
| F08 | `LiveGuardian` | `GuardianAlert`, `MandatoryPhrase` | FR-LIVE-005, 006, 007 | AC-LIVE-006, BR-007, BR-008, NFR-PERF-001 | S10 | `live-engine`, `matcher` |
| F09 | `LiveDirectorClock` | `DirectorClock`, `PanicButtons` | FR-LIVE-008, 009, 010 | — | S10 | `live-engine`, `ui` |
| F10 | `LiveSessionLifecycle` | `LivePrecheck`, `LiveInterruption`, `LiveCheckpoint`, `Rehearsal` | FR-LIVE-001, 014, 015, 016, 017 (phần MVP rút gọn) | C-3, C-4 (không đọc dữ liệu app sàn: phủ bằng Inspection/Out-of-Scope), NFR-PERF-003 (khởi động nguội ≤3 s; tải model ASR ≤5 s), NFR-REL-001/002, NFR-BAT-001, NFR-THERM-001, NFR-OEM-001, SRS §5.2 | S09, S10, S14 | `live-engine`, `asr` |
| F11 | `PostLiveReport` | `ReportSummary`, `ReportHistory` | FR-RPT-001, 003 (FR-RPT-002 = P2) | BG-1, BG-2 | S11 | `ui`, `core` |
| F12 | `DictionarySync` | `DictSync`, `DictAdmin` | FR-DICT-001, 002, FR-ADM-001, 002 (FR-DICT-003 = P2) | BR-001, NFR-SEC-002 | (S12 phụ) | `dict-store`, `sync`, backend `dict-delta` |
| F13 | `BillingEntitlement` | `PlayBilling`, `Quota` | FR-PAY-001..003 | BR-003, C-2 | S13 | `billing`, backend `verify-purchase`, `rtdn-webhook` |
| F14 | `AppSettings` | `DisplaySettings` | FR-SET-001 (FR-SET-003 = P2) | NFR-USE-001, NFR-A11Y-001, NFR-MAINT-001 | S12 | `ui` |

## Ghi chú chia/ghép
- **NFR dùng chung** (NFR-PERF-001, NFR-SEC-002, NFR-PRIV-001…) viết ở function sở hữu; function khác tham chiếu bằng `Dependency`.
- **BR-006/007 (so khớp)**: F05 mô tả hành vi quan sát (chuẩn hóa, ngưỡng khớp, kiểm soát báo giả); F04/F07/F08 chỉ trích kết quả khớp.
- **FR-LIVE-001** (checklist trước khi lên sóng) và trạng thái phiên §5.2 thuộc F10; F07/F08/F09 tham chiếu bằng Condition §3.1.
- Có thể gộp F09 vào F07 nếu số UC nhỏ; có thể tách F10 thành `LiveInterruption` + `LiveCheckpoint` nếu >13 scenario/UC.
- Thứ tự viết đề xuất (rủi ro/độ phụ thuộc): **F05 → F08 (pilot) → F07 → F10 → F09 → F06 → F04 → F03 → F02 → F12 → F11 → F13 → F01 → F14**.
- FR/BR `P2/P3`, `Won't` xử lý theo guideline §9 (Deferred / Prohibition).
- Bất kỳ ID nào của SRS nguồn không nằm trong bảng trên → `/swe1-intake` phải gán function (hoặc đánh dấu Out of scope kèm lý do).
