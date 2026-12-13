# QA Log — SWE.3 matcher (worked sample)

> Giao thức: `pipeline-orchestrator/references/qa-log-protocol.md`. Mỗi quyết định tự thiết kế = một dòng ASSUMPTION; `T.B.D` chỉ cho quyết định sản phẩm của chủ dự án.

| ID | Phase | Quyết định | Lý do (nguồn: SRS §/FR/BR) | Phương án bị loại | Ảnh hưởng (§SDD / Unit / Method) | Nhãn |
|---|---|---|---|---|---|---|
| A-001 | A | `findForbidden` trả `MatchResult` (sealed: `Hits`/`Failure(code)`) thay vì `List<MatchHit>` của SAD §2.4 | Scenario EXCEPTION cần biểu diễn lỗi `INDEX_NOT_READY` mà không im lặng; rule Return Type A.3 (Action phải trả kết quả kiểu) | Giữ `List<MatchHit>` và trả list rỗng khi lỗi (silent failure) | §3.1.3, §3.1.6.1, CMP_MATCH_UT_001_MT_001; phản hồi cho SWE.2 (sửa SAD §2.4 row 5) | ASSUMPTION |
| A-002 | A | `MatchHit` có thêm `syllableCount` và `matchedWithoutDiacritics` | BR-007: match không dấu chỉ hợp lệ khi ≥ 3 âm tiết — cần dữ liệu để kiểm | Tính lại số âm tiết trong unit (lặp lại logic của index) | §3.1.3, CMP_MATCH_UT_001_MT_003 | ASSUMPTION |
| A-003 | B | Scenario EDGE/EXCEPTION của UC_001 là dữ liệu mẫu do `sample/` thêm vào SRS | SRS nguồn chưa có scenario biên/lỗi cho matcher | Đánh dấu "Not applicable" (mất độ phủ) | §4.1.1.3, §4.1.1.4; đề xuất SWE.1 bổ sung | ASSUMPTION |
| A-004 | C | Module `matcher` thuần Kotlin nên không có `di/` Hilt module; UseCase dùng `@Inject constructor()` (`javax.inject`) và được `live-engine` cung cấp qua DI | LIVEAPP_PROFILE §3 (matcher không phụ thuộc Android, tái dùng KMP) | Hilt `@Module` trong matcher (kéo phụ thuộc Android/Hilt) | §6.1 | ASSUMPTION |
