# QA Log — SWE.3 core (phần F08 LiveGuardian)

> Chạy không tương tác theo `docs/SWE.3/_work/SWE3_GUARDIAN_BRIEF.md`. Câu hỏi chung của F08 nằm ở QA Log của `live-engine`.

## 1. Câu hỏi cho chủ dự án (T.B.D)

| ID | Câu hỏi | Đang làm | Khuyến nghị | Ảnh hưởng | Nhãn |
|---|---|---|---|---|---|
| — | Không có câu riêng cho core | — | — | — | — |

## 2. Giả định và quyết định tự thiết kế

| ID | Phase | Quyết định | Lý do | Phương án bị loại | Ảnh hưởng (§SDD / Unit / Method) | Nhãn |
|---|---|---|---|---|---|---|
| A-001 | A | Module `core` lần này chỉ có phần F08: `ViolationRepository`, hợp đồng DAO, kiểu sự kiện và các port chưa hiện thực | Brief: chỉ làm F08; port là hợp đồng cho Function sau | Đợi thiết kế cả module | §2 | ASSUMPTION |
| A-002 | A | DAO và entity là Kotlin thuần, chưa có annotation Room | Máy không có thư viện Room; database thuộc CMP-CORE-DB | Viết annotation không biên dịch được | §2.3; phải thêm khi làm CMP-CORE-DB | ASSUMPTION |
| A-003 | B | Đọc theo phiên không lọc theo chủ sở hữu | `sessionId` đã xác định phiên; đăng nhập giữa chừng không làm mất sự kiện | Lọc theo ownerId | CMP_CORE_UT_001_MT_003, MT_004 | ASSUMPTION |
| A-004 | B | Đọc bỏ hàng có `deletedAtMs`, sắp theo `atMs` | Dấu hàng A-SP-20 | Giữ thứ tự của DAO | CMP_CORE_UT_001_MT_003, MT_004 | ASSUMPTION |
| A-005 | A | `AppDispatchers` là interface (registry ghi object) | Test tiêm dispatcher giả | Object toàn cục | §2.3 AppDispatchers | ASSUMPTION |
| A-006 | B | `purgeOlderThan` không có bên gọi trong F08 (bên gọi là LocalDataManager, F01) nên không có trong T-SEQ; validator phase B báo WARN | Không bịa scenario | Vẽ lời gọi giả | CMP_CORE_UT_001_MT_005 | ASSUMPTION |
| A-007 | A | Port chỉ khai báo method F08 dùng; chủ sở hữu bổ sung phần còn lại | Xem live-engine A-019 | Khai báo cả port theo shared_ports | §2.3 | ASSUMPTION |
