> **Tài liệu tự chứa** — giao thức QA Log của SWE.3 (rút gọn từ `qa-log` gốc; theo `_COMMON/LIVEAPP_PROFILE.md` §6).

# QA Log protocol — ASSUMPTION thay cho "xin tài liệu không tồn tại"

**Vị trí:** `docs/SWE.3/<Component>/QA/LD_SWE3_<Component>_QA_Log.md` (tạo lúc khởi tạo pipeline; mọi worker append).

**Khi nào ghi:** mỗi lần agent tự thiết kế phần mà dự án KHÔNG có tài liệu đặc tả — luôn thuộc các loại:
giao diện thiếu (signature UseCase/Repository, UI-event của màn hình), tên component/class/package,
luồng màn hình, cấu trúc source, chọn gom/tách unit, chọn ngưỡng/giá trị mặc định không có trong SRS,
cách bọc API Android. **Không dừng lại để xin** operation-spec Excel, FW interface spec, `.aar`, SYS.2... — các thứ đó không tồn tại.

**Nhãn:**

| Nhãn | Dùng khi |
|---|---|
| `ASSUMPTION` (`A-nnn`) | Agent tự quyết được dựa trên SRS + `LIVEAPP_PROFILE.md` + thực tiễn Android/Kotlin. Mặc định |
| `T.B.D` (`Q-nnn`) | CHỈ khi là quyết định sản phẩm của chủ dự án (các câu của SRS Phụ lục D đã chốt hoặc có mặc định — `_COMMON/LIVEAPP_PROFILE.md` §3A; chỉ quyết định sản phẩm MỚI mới T.B.D). Agent nêu phương án khuyến nghị, KHÔNG tự điền |
| `CONFIRMED` | Chủ dự án đã duyệt ASSUMPTION ở một điểm HITL |
| `REVERSED` | Bị đổi sau review; ghi A-nnn thay thế |

**Format bảng:**

```markdown
| ID | Phase | Quyết định | Lý do (nguồn: SRS §/FR/BR) | Phương án bị loại | Ảnh hưởng (§SDD / Unit / Method) | Nhãn |
|---|---|---|---|---|---|---|
| A-001 | A | `IPhraseIndexRepository.getIndex(sessionType)` là getter đồng bộ trả `PhraseIndex` trong bộ nhớ | BR-006(4), NFR-PERF-001: không IO trên đường 300 ms | `Flow<PhraseIndex>` (thừa, index chỉ đổi khi dict-delta) | §3.1.8, CMP_MATCH_UT_001_MT_001 | ASSUMPTION |
```

**Quy tắc:**
1. Mỗi quyết định = 1 dòng; không gộp. Dòng phải trace được tới §SDD/Unit/Method bị ảnh hưởng.
2. Không bịa số liệu pháp lý/chính sách sàn: chỉ trích mã tham chiếu `R1…R5`, `[n]` của SRS nguồn, hoặc ghi "chưa xác minh".
3. Cuối mỗi phase worker nêu danh sách ASSUMPTION mới trong báo cáo HITL để chủ dự án duyệt hàng loạt; được duyệt → `CONFIRMED`.
4. ASSUMPTION bị bác → sửa MỌI artifact bị ảnh hưởng trong cùng lượt, ghi `REVERSED` + dòng thay thế.
5. Đổi SDD sau DD review (FIX-SDD / SDD defect) phải kèm 1 dòng QA Log + cập nhật `dd_reviewed_hash`.
