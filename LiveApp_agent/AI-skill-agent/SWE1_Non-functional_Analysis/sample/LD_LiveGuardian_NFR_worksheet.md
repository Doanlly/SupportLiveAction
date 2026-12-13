# Worksheet mẫu — 5 bước cho Function LiveGuardian (F08)

> Đây là nội dung agent trình bày cho chủ dự án ở mỗi điểm duyệt. Nguồn: SRS nguồn v1.0 + registry `SWE1_Function_Registry.md` (đã tra) + `LIVEAPP_PROFILE`. Số liệu tương phản đã tính thật bằng script stdlib (công thức độ chói WCAG 2.x). Kết quả ghi file: `LD_SWE1_LiveGuardian_NFR.md` và `LD_SWE1_LiveGuardian_SRS_merged.md`; bằng chứng lệnh: `EVIDENCE.md`.

## STEP 1 — Function Scope

```
Function: LiveGuardian (F08)
ID nguồn (registry): FR-LIVE-005/006/007; AC-LIVE-006; BR-007; BR-008; NFR-PERF-001
NFR đã được SRS nhắc tới: LD_NFR_PERFORMANCE_001 (Dependency của LD_GuardianAlert_UC_001_SC_MAIN_001/_002) → phải định nghĩa, dùng lại đúng ID
Owned Keywords: tra partial/final trên chỉ mục trong bộ nhớ; cảnh báo theo severity 1/2/3 (banner, viền nháy, rung); không báo lặp 10 giây;
  tạm dừng khi ASR không sẵn sàng; nhắc câu bắt buộc (thẻ xanh, mốc 15 phút, ≥80% âm tiết); ghi sự kiện vi phạm (chỉ cụm khớp)
Dependency Keywords: ASR partial/final được cấp (F10/asr); luật hiệu lực đã nạp (F12, BR-001); kết quả khớp (F05, BR-006/007);
  phiên ở LIVE/FALLBACK (F10); FGS microphone (C-3, F10); rung/màn hình
Ràng buộc: BR-004 (không lưu âm thanh/transcript); Free/Pro không đổi hành vi Guardian (BR-003)
```

## STEP 2 — Phân loại đầu mục (17 NFR + C/BR/AC/FR/KPI)

| Source | Item | Category → Section | Registry owner | Nhãn | Lý do |
|---|---|---|---|---|---|
| SPEC-NFR | NFR-PERF-001 | PERFORMANCE → 4.1 | F08 | Related | Đo "partial → cảnh báo" do Guardian tạo ra |
| SPEC-NFR | NFR-PERF-002 | PERFORMANCE → 4.1 | F07 | Not Related — different function | Cuộn teleprompter (LiveTeleprompter) |
| SPEC-NFR | NFR-PERF-003 | PERFORMANCE → 4.1 | (chưa gán) | Uncertain | Khởi động nguội / tải model ASR; registry không gán → Q-spec-03 |
| SPEC-NFR | NFR-REL-001 | RELIABILITY → 4.2 | F10 | Related (tách khái niệm) | Phần "Guardian không crash và vẫn cảnh báo kịp trong phiên 120 phút" do Guardian tạo ra; "ASR không hoạt động ≤1%" thuộc F10 → Q-spec-04 |
| SPEC-NFR | NFR-REL-002 | RELIABILITY → 4.2 | F10 | Not Related — different function | ASR tự phục hồi ≤2 s (LiveSessionLifecycle) |
| SPEC-NFR | NFR-BAT-001 | RESOURCE → 4.5 | F10 | Not Related — different function | Pin ở mức phiên |
| SPEC-NFR | NFR-THERM-001 | RESOURCE → 4.5 | F10 | Not Related — different function | Nhiệt ở mức phiên; tương tác với nháy viền Guardian → Q-beh-01 |
| SPEC-NFR | NFR-OEM-001 | RELIABILITY → 4.2 | F10 | Not Related — different function | Hướng dẫn tắt tối ưu pin (checklist S09) |
| SPEC-NFR | NFR-ACC-001 | PERFORMANCE → 4.1 | F05 | Not Related — different function | recall/precision do bộ so khớp (TextMatcher) tạo ra, dù câu chữ nói "Guardian" |
| SPEC-NFR | NFR-SEC-001 | SECURITY → 4.3 | F03 | Not Related — different function | Không secret trong APK (ScriptAI/C-1); Guardian không gọi AI |
| SPEC-NFR | NFR-SEC-002 | SECURITY → 4.3 | F01/F12 | Not Related — different domain | RLS phía server |
| SPEC-NFR | NFR-SEC-003 | SECURITY → 4.3 | F03 | Not Related — different domain | Giới hạn Edge Function; Live Mode chạy offline |
| SPEC-NFR | NFR-PRIV-001 | PRIVACY → 4.3 | F01 | Not Related — different function | Đồng ý riêng/rút lại/xóa dữ liệu (AccountPrivacy) |
| SPEC-NFR | NFR-PRIV-002 | PRIVACY → 4.3 | F01 | Not Related — different function | Không voiceprint; Guardian chỉ xử lý văn bản |
| SPEC-NFR | NFR-USE-001 | USABILITY → 4.4 | F14 | Not Related — different function | Onboarding ≤5 phút |
| SPEC-NFR | NFR-A11Y-001 | ACCESSIBILITY → 4.4 | F14 | Related (tách khái niệm) | Nhịp nháy ≤3 lần/giây và tương phản chữ ≥7:1 áp cho banner/viền do Guardian tạo ra; TalkBack ở Pre-Live thuộc Function khác → Q-spec-04 |
| SPEC-NFR | NFR-MAINT-001 | MAINTAINABILITY → 4.6 | F14 | Related (tách khái niệm) | Phần "từ điển/câu bắt buộc tách khỏi code, chuỗi trong tài nguyên" áp cho Guardian; "matcher dùng lại cho iOS", "ASR qua interface" thuộc Function khác → Q-spec-04 |
| SPEC-BR | BR-004 | PRIVACY → 4.3 | F01 | Related | Guardian ghi sự kiện vi phạm: chỉ cụm khớp, không âm thanh/transcript |
| SPEC-FR | FR-LIVE-005 (chỉ mục trong bộ nhớ) | RESOURCE → 4.5 | F08 | Related | Không có NFR §8 về bộ nhớ → tự đặt ngân sách (STEP 3d) |
| SPEC-AC | AC-LIVE-006 | PERFORMANCE → 4.1 | F08 | Related | Cùng khái niệm với NFR-PERF-001 (gộp ở STEP 3) |
| SPEC-BR | BR-007 (cụm ngắn chỉ khớp chính xác) | — | F05 | Not Related — different function | Luật so khớp, hành vi (TextMatcher) |
| SPEC-C | C-1 | SECURITY → 4.3 | F03 | Not Related — different function | Guardian không gọi AI |
| SPEC-C | C-2 | — | F13 | Not Related — different function | Thanh toán |
| SPEC-C | C-3 | — | F10 | Not Related — different function | FGS micro chỉ start khi foreground là dependency của Guardian (Out of Scope §2.2) |
| SPEC-C | C-4 | PRIVACY → 4.3 | (chưa gán) | Not Related — different domain | Guardian chỉ đọc văn bản ASR của chính app; registry chưa gán C-4 → Q-spec-03 |
| SPEC-KPI | BG-1..BG-5, §12 Beta | — | — | Not Related — different domain | KPI kinh doanh đo 90 ngày; riêng §12 "Kỹ thuật" nêu NFR-REL-001/ACC-001/PERF-001 là cổng phát hành → Priority Critical |

Ghi chú: số trong FR/AC đã loại khỏi bảng vì là **tham số hành vi** (thuộc scenario của Functional skill, không phải NFR): FR-LIVE-006 (banner 3 s, viền 3 s, rung 200 ms, banner 5 s), FR-LIVE-005 (không báo lặp 10 giây), FR-LIVE-007 (mốc 15 phút, ≥80% âm tiết).

## STEP 3 — Reconciled Items

| # | Concept | Category → Section | Chosen Target (mức nguồn) | Contributing Sources | Conflict / Platform check | Assumption |
|---|---|---|---|---|---|---|
| 1 | Guardian alert latency | PERFORMANCE → 4.1 | ≤300 ms p95 từ lúc nhận partial (NFR) | NFR-PERF-001, AC-LIVE-006, FR-LIVE-005, Phụ lục E.2 | AC-LIVE-006 "khi người nói" mơ hồ mốc đo → chốt theo NFR + E.2 (Q-spec-01 Closed). FEASIBLE nếu chỉ mục trong RAM; đo trên máy yếu nhất | A-003 / Q3 |
| 2 | Guardian stability and timeliness in 120-minute session | RELIABILITY → 4.2 | 0 crash; p95 ≤300 ms mỗi cửa sổ 30 phút (NFR-REL-001 + NFR-PERF-001) | NFR-REL-001, NFR-PERF-001, BR-003 | Free dừng ở 30 phút/phiên nên 120 phút chỉ Pro → Variant = Pro | A-004 / Q4 |
| 3 | No audio or transcript persistence | PRIVACY → 4.3 | 0 file âm thanh, 0 chuỗi ASR ngoài cụm khớp, 0 request mang dữ liệu giọng (BR-004) | BR-004, FR-SET-002, FR-ACC-003 | Ràng buộc cứng, không đánh đổi; Live chạy offline | A-005 / Q5 |
| 4 | Alert flash rate limit | ACCESSIBILITY → 4.4 | ≤3 lần/giây (NFR) | NFR-A11Y-001, FR-LIVE-006 | Cùng con số ở hai nguồn, không conflict | A-006 / Q6 |
| 5 | Alert text contrast | ACCESSIBILITY → 4.4 | ≥7:1 cho chữ (NFR) | NFR-A11Y-001, FR-LIVE-006/007, §6 | Tính thật trên token §6: trắng/đen 21.00; `#FBBF24`/đen 12.58; `#60A5FA`/đen 8.26; `#DC2626`/đen 4.35; `#6B7280`/đen 4.34 → đỏ và xám KHÔNG làm màu chữ trên nền đen; `#6B7280` của "dòng đã đọc" vi phạm 7:1 ở teleprompter → Q-spec-02 (Function khác) | A-007 / Q7 |
| 6 | Guardian rule index memory footprint | RESOURCE → 4.5 | ≤10 MB heap cho 1,500 mục (ASSUMPTION; nguồn không có số) | FR-LIVE-005, Phụ lục E.2, §2.2 | RAM ≥4GB nên khả thi; kiểm chứng ở POC | A-008 / Q8 |
| 7 | Guardian terms and strings outside code | MAINTAINABILITY → 4.6 | 0 cụm cấm/câu bắt buộc cứng, 0 chuỗi UI cứng trong mã Guardian | NFR-MAINT-001, FR-SET-003, FR-DICT-001 | Công cụ quét chuỗi trong Compose chưa xác minh → Q-des-01 | A-009 / Q9 |

## STEP 4 — Drafts (9 hàng đầy đủ ở `entries/`)

| ID | Title | Variant | Verification | Priority | Lý do chọn |
|---|---|---|---|---|---|
| LD_NFR_PERFORMANCE_001 | Guardian Alert Latency | Common | Test | Critical | Log định lượng; NFR-PERF-001 là cổng §12 |
| LD_NFR_RELIABILITY_001 | Guardian Stability and Alert Timeliness in a 120-minute Session | Pro | Demonstration | Critical | Soak ≥60 phút (guideline SWE.1 §5); NFR-REL-001 là cổng §12; chỉ Pro đạt 120 phút |
| LD_NFR_PRIVACY_001 | No Audio or Transcript Persistence by Guardian | Common | Inspection | Critical | Dò kho lưu trữ + bắt gói mạng; BR-004 là ràng buộc cứng |
| LD_NFR_ACCESSIBILITY_001 | Alert Flash Rate Limit | Common | Test | High | Đo bằng quay màn hình |
| LD_NFR_ACCESSIBILITY_002 | Alert Text Contrast | Common | Analysis | High | Tính tỷ lệ từ màu hiển thị |
| LD_NFR_RESOURCE_001 | Guardian Rule Index Memory Footprint | Common | Test | Medium | Số tự đặt (ASSUMPTION), kiểm ở POC |
| LD_NFR_MAINTAINABILITY_001 | Guardian Terms and Strings Outside Code | Common | Inspection | Medium | Quét tĩnh, kiểm nhị phân |

Mục không có khối: 4.1 thêm ghi chú phạm vi (NFR-ACC-001 → TextMatcher, NFR-PERF-002 → LiveTeleprompter, NFR-PERF-003 chưa gán); 4.2 (NFR-REL-002/OEM-001, phần ASR ≤1% → LiveSessionLifecycle); 4.3 (NFR-SEC-* không áp dụng, NFR-PRIV-001/002 → AccountPrivacy); 4.4 (NFR-USE-001 và TalkBack → AppSettings); 4.5 (NFR-BAT/THERM → LiveSessionLifecycle); 4.6 (phần matcher dùng lại/ASR interface → Function khác).
