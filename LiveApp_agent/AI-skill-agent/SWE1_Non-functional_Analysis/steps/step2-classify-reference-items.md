---
step: 2
name: classify-reference-items
description: Quét các đầu mục phi chức năng của SRS nguồn (§8 NFR, C, BR, AC/FR có số, KPI) và phân loại từng đầu mục theo Function Scope đã duyệt ở STEP 1
---

# STEP 2 — Classify Reference Items

## Input của bước này

Output STEP 1 đã duyệt (`Function`, `ID nguồn`, `Owned Keywords`, `Dependency Keywords`, `Ràng buộc`) + SRS nguồn v1.0 + registry (cột Function ↔ ID nguồn).
Không tự sửa STEP 1 ở bước này — thấy cần sửa thì quay lại hỏi, không âm thầm đổi.

## Nhiệm vụ

### 2a. Vùng quét (SRS nguồn là nguồn duy nhất — không có file khách hàng)

| Nhóm | Vị trí trong SRS nguồn | Vai trò |
|---|---|---|
| A. NFR | §8, bảng `Mã / Yêu cầu / Đo lường` (17 dòng `NFR-xxx`) | Đầu mục chính |
| B. Ràng buộc & BR | §2.3 C-1..C-4; §7.3 BR có tính phi chức năng (BR-004; BR-007 kiểm soát báo giả); §7.2 bảng lưu giữ | Đầu mục |
| C. AC/FR có số | Các `AC-xxx`, `FR-xxx` chứa con số chất lượng (ms, %, giây, p90/p95) ở §4 | Đầu mục có điều kiện (xem 2c-ii) |
| D. KPI | §2.1 BG-1..BG-5; §12 Tiêu chí thành công | Thông tin; riêng §12 "Kỹ thuật" cho biết NFR nào là cổng phát hành (→ Priority) |
| E. Sự thật nền tảng | `_COMMON/LIVEAPP_PROFILE.md` §3–§4; SRS nguồn §2.2 (API 28+, RAM ≥4GB, 5 máy tham chiếu), §6, §9.3 (FGS), Phụ lục E | KHÔNG phân loại; dùng ở STEP 3 để kiểm khả thi |

Loại khỏi phạm vi quét: §9.1–9.2 (bảng chính sách/pháp lý — chỉ để hiểu BR), Phụ lục A/B/C (dữ liệu mẫu; có thể dùng làm kích thích đo), mục Sources, phần phân tích PRD §3.
Không tìm thấy bảng §8 hoặc đọc không được SRS nguồn → dừng, hỏi chủ dự án đường dẫn (điều kiện dừng duy nhất của bước này).

### 2b. Parse từng đầu mục

**Nhóm A** (mỗi dòng bảng §8):
```
Source: SPEC-NFR
Item ID: NFR-PERF-001
Requirement: Từ partial result đến cảnh báo từ cấm ≤300ms (p95)
Measurement: Log thời điểm trên 5 thiết bị tham chiếu
Target Value: ≤300ms (p95)            (định tính / thiếu số → ghi "Qualitative" hoặc "No number")
LD Category → Section: PERFORMANCE → 4.1   (bảng 2c-i)
Registry owner: F08 LiveGuardian       (tra registry; "unassigned" nếu không có)
```
**Nhóm B/C/D:** cùng khuôn, `Source: SPEC-C | SPEC-BR | SPEC-AC | SPEC-FR | SPEC-KPI`, `Context` = mục nguồn (vd "§7.3", "§4.8 FR-LIVE-005").

### 2c. Phân loại — đúng 1 trong 4 nhãn

**2c-i. Category suy ra từ tiền tố** (dùng cho cột `LD Category → Section`):

| Đầu mục nguồn | LD category | Mục SRS |
|---|---|---|
| NFR-PERF-xxx; NFR-ACC-xxx (độ chính xác phát hiện, coi là hiệu năng) | PERFORMANCE | 4.1 |
| NFR-REL-xxx; NFR-OEM-xxx (chống bị hệ điều hành diệt tiến trình) | RELIABILITY | 4.2 |
| NFR-SEC-xxx; C-1 | SECURITY | 4.3 |
| NFR-PRIV-xxx; BR-004; C-4 | PRIVACY | 4.3 |
| NFR-USE-xxx | USABILITY | 4.4 |
| NFR-A11Y-xxx | ACCESSIBILITY | 4.4 |
| NFR-BAT-xxx; NFR-THERM-xxx; ngân sách bộ nhớ/lưu trữ | RESOURCE | 4.5 |
| NFR-MAINT-xxx | MAINTAINABILITY | 4.6 |
C-2, C-3 là ràng buộc nền tảng/chính sách: không tạo khối NFR; ghi vào cột "ghi chú" để Functional skill đưa vào §2.2/scenario.

**2c-ii. Hành vi hay chất lượng?** Con số trong FR/AC có thể là *tham số hành vi* ("banner 3 giây", "không báo lặp 10 giây", "checkpoint 5 giây", "30 phút/phiên", "mốc 15 phút") → thuộc scenario của Functional skill, **không** thành NFR. Con số là *chất lượng thực thi* (độ trễ, thông lượng, độ chính xác, ngân sách tài nguyên, p90/p95) → ứng viên NFR. Ứng viên nhóm C chỉ thành khối NFR khi: (a) đo bằng thống kê/trên tập thiết bị VÀ (b) §8 chưa có NFR cùng khái niệm VÀ (c) chưa là AC của một scenario cùng Function. Ngược lại để nguyên ở scenario (ghi "đã phủ bởi AC scenario").

**2c-iii. Nhãn** — so khớp hành vi chính của đầu mục với Owned/Dependency Keywords, theo thứ tự:
1. Khớp trực tiếp **Owned Keyword** (cùng hành động, cùng đối tượng Function tạo ra) → **Related**. Một NFR nguồn có thể gồm NHIỀU khái niệm đo lường: **tách theo khái niệm**, mỗi khái niệm thuộc Function tạo ra hành vi được đo (vd NFR-A11Y-001: nhịp nháy của viền Guardian → Guardian; TalkBack ở Pre-Live → Function khác), kể cả khi registry giao cả NFR cho Function khác (ghi "tách khái niệm" ở cột lý do).
2. Khớp **Dependency Keyword**, hoặc hành vi được đo do Function khác tạo ra, hoặc registry giao NFR cho Function khác và khái niệm không tách được → **Not Related — different function** (nêu Function sở hữu). Registry là trọng tài khi nhiều Function cùng tạo ra hành vi được đo hoặc chưa rõ.
3. Không khớp cả hai và thuộc lĩnh vực khác hẳn (vd NFR-SEC-003 giới hạn Edge Function với Function chạy offline; KPI kinh doanh BG-x) → **Not Related — different domain**.
4. Không đủ căn cứ (vd NFR chưa được registry gán cho Function nào và nội dung có thể thuộc nhiều Function) → **Uncertain** — không tự đoán; đề xuất khuyến nghị + ghi `Q-spec`.

**Cảnh báo trùng từ khóa bề mặt:** luôn hỏi lại câu cốt lõi của `SKILL.md`. NFR-ACC-001 mang chữ "Guardian" nhưng registry giao TextMatcher → *different function*. Khi registry và nội dung đầu mục mâu thuẫn → theo registry, ghi `Q-spec`.

## Ví dụ (Function LiveGuardian)

```
[NFR] NFR-PERF-001 (§8)  → Related. Hành vi đo "partial → cảnh báo" do Guardian tạo ra; registry F08.
[NFR] NFR-A11Y-001 (§8)  → Related (tách khái niệm). Nhịp nháy ≤3 lần/giây và tương phản chữ ≥7:1 áp cho banner/viền do Guardian tạo ra
                           → 2 khái niệm, 2 khối; phần "TalkBack ở Pre-Live" thuộc Function khác (registry: AppSettings) → ghi chú phạm vi.
[NFR] NFR-ACC-001 (§8)   → Not Related — different function (TextMatcher F05): độ chính xác khớp do matcher tạo ra.
[NFR] NFR-REL-002 (§8)   → Not Related — different function (LiveSessionLifecycle F10): tự phục hồi ASR.
[NFR] NFR-SEC-003 (§8)   → Not Related — different domain: giới hạn Edge Function; Live Mode chạy offline.
[NFR] NFR-PERF-003 (§8)  → Uncertain: registry không gán cho Function nào → đề xuất F10/F14, ghi Q-spec.
[BR]  BR-004 (§7.3)      → Related (PRIVACY): Guardian ghi sự kiện vi phạm — chỉ cụm khớp, không âm thanh/transcript.
[FR]  FR-LIVE-006 "banner 3 giây" → tham số hành vi → scenario của Functional skill, không phải NFR.
[KPI] BG-1 (§2.1)        → Not Related — different domain: KPI kinh doanh đo trong 90 ngày.
```

## Output của bước này (trình bày trước khi xin duyệt — bảng đầy đủ mọi đầu mục đã quét)

```
| Source | Item (ID/Title) | Context | Category→Section | Registry owner | Nhãn phân loại | Lý do ngắn |
```
Liệt kê **toàn bộ** đầu mục nhóm A–D đã quét (17 NFR luôn có mặt đủ), không chỉ `Related`. Các dòng `Related`, `Uncertain`, `different function` ghi riêng từng dòng kèm lý do cụ thể; có thể gộp các dòng *different domain* cùng nhóm rõ ràng (vẫn nêu tên từng ID). Dưới bảng thêm ghi chú: đầu mục nhóm C đã loại vì "tham số hành vi" hoặc "đã phủ bởi AC scenario".

## Self-check (trả lời được cả 3 câu cho MỖI đầu mục)

5. Đầu mục khớp Owned hay Dependency Keyword cụ thể nào (không chỉ trùng từ khóa), và registry nói gì về chủ sở hữu?
6. Nếu xếp Not Related: đã nêu rõ lý do (different function — Function nào / different domain) chưa?
7. Nếu không đủ căn cứ: đã xếp Uncertain + `Q-spec` thay vì đoán chưa?

Nếu mọi đầu mục đều Not Related/Uncertain (không có Related nào) → báo rõ, hỏi có muốn xem lại STEP 1 không; nếu chủ dự án xác nhận Function không có NFR riêng → tới thẳng STEP 5d (`set-no-requirement` cho cả 6 mục, kèm lý do), không tự tạo entry không có căn cứ.
