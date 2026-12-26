# PROP-03: giao diện Live và quy tắc so khớp (chủ dự án duyệt cả gói ngày 2026-12-24)

Chỉ làm đúng các mục dưới đây. Mã mục dùng chung cho SRS, SAD, code và bản xem thử.

## Giao diện (U)
- U1: cỡ chữ kịch bản mặc định khi máy dọc là 40sp (người dùng vẫn chỉnh được trong khoảng cũ). Kiểm giá trị mặc định và khoảng hiện có trong SRS trước.
- U2: kết thúc phiên live bằng giữ nút "Kết thúc" 1 giây (có phản hồi tiến độ khi giữ; thả sớm thì không làm gì). Thay cho chạm một lần.
- U3: câu vừa đọc cuộn khuất, không giữ lại dạng xám trên màn Live (chạm nửa trên để lùi vẫn như cũ).
- U4: khi phiên đang LIVE mà cảnh báo từ cấm không hoạt động (cuộn đều), hiện dòng cố định "Cảnh báo từ cấm đang tắt", không che vùng đọc. KIỂM trước trong SRS/SAD là ở cuộn đều cảnh báo thật sự ngừng; nếu không ngừng thì không thêm và báo lại. Nếu còn trạng thái LIVE khác cũng làm cảnh báo ngừng (ví dụ mất micro, giữ tay không có ASR) thì dùng cùng dòng đó và liệt kê trong báo cáo.
- U5: máy ngang: đồng hồ và nút "Kết thúc" ở cột trái.
- U6: banner cảnh báo nằm dưới vùng đọc 1/3 trên và dưới câu đang đọc.
- U7: số giờ to là thời gian đã live.
- U8: khi đề xuất cuộn đều, lựa chọn thứ hai là "Bỏ qua" đúng theo SRS (chỉ bản xem thử đang làm khác).

## So khớp (M)
- M1: số trong cụm cấm phải khớp trọn số. Đầu và cuối của một kết quả khớp không được cắt giữa một số (cả số viết bằng chữ số lẫn số đọc bằng chữ: trăm, nghìn/ngàn, triệu, tỷ, mươi, mười, linh/lẻ, phẩy...). Ví dụ "số 1" không khớp "mã số 100".
- M2: "%" là "phần trăm" và cả hai âm tiết đều bắt buộc. Dung sai lệch âm tiết (nếu có) không áp dụng cho số và "phần trăm". "cam kết 100%" không khớp "cam kết 100 phần quà".
- M3: số viết bằng chữ số khớp cả hai cách đọc: năm/lăm (hàng đơn vị sau hàng chục), một/mốt (từ 21), bốn/tư (sau hàng chục), linh/lẻ, nghìn/ngàn.
- M4: từ khóa riêng trùng một dòng từ điển thì giữ biến thể, ngoại lệ (allowlist) và gợi ý của dòng từ điển; mức cảnh báo lấy mức cao hơn của hai bên.
- M5: vị trí dấu thanh kiểu cũ và kiểu mới là một (hoà = hòa, thuỷ = thủy, khoẻ = khỏe).
- M6: SRS ScriptAlign EDGE_002/004 và SAD SQ_007/009 ghi điểm 0.0, chuỗi 0; theo BR-006 phải là 0.7, chuỗi 1. Sửa SRS và SAD.
- Kèm theo (lỗi tài liệu, pilot phát hiện): SAD F05 §2.4.1 `ForbiddenIndex` thiếu trie allowlist không dấu.

## Ghi nhận
- `docs/SWE.1/PROPOSALS.md`: thêm mục PROP-03 (nội dung trên, trạng thái Approved 2026-12-24).
- QA Log của từng Function bị sửa: một dòng cho mỗi mục, ghi "PROP-03, chủ dự án duyệt".
- Ngoài phạm vi, để nguyên: mâu thuẫn SRS PreCheck (khung giải thích nền đen) với AppSettings (theo chủ đề).
