# Gói đề xuất của agent (PD-09)

Quy tắc (PD-09, ghi ở `AI-skill-agent/_COMMON/LIVEAPP_PROFILE.md`, P9a–P9f): chủ dự án chỉ lên ý tưởng; agent tự nghiên cứu, tự chọn phương án tốt nhất và trình bày thành MỘT gói. Chủ dự án duyệt cả gói (áp dụng tất cả hoặc không; được phép loại bớt mục). Khi gói còn `Proposed`, SRS và QA Log CHƯA bị sửa. Khi `Approved`, agent mới cập nhật SRS và ghi `A-nnn` trong QA Log. Agent không tự quyết: số tiền, đổi ràng buộc cứng (C-1..C-4, BR-004, BR-005, PD-01..PD-08), chi phí cố định hoặc đưa dữ liệu người dùng ra dịch vụ ngoài, hành động không đảo ngược; các mục chạm vào đó mang nhãn "Cần chủ dự án", "Đổi ràng buộc" hoặc "Đổi nguồn". Không có gì được gửi đi; việc dán/gửi do chủ dự án làm tay.

| Gói | Chủ đề | Trạng thái | Ngày |
|---|---|---|---|
| PROP-01 | Tài khoản, giao diện/cài đặt và tiện ích (tham khảo app Trung Quốc) | **Approved — đã áp dụng vào SRS** (cả 15 mục, không loại mục nào) | Đề xuất và duyệt 2026-12-14; áp dụng xong 2026-12-15 |

Các mục 1–8 bên dưới giữ nguyên nội dung của bản đề xuất (mô tả tình trạng SRS **trước** khi áp dụng). Kết quả áp dụng nằm ở mục 9.

---

## PROP-01 — Tài khoản, giao diện/cài đặt và tiện ích

### 1. SRS hiện có gì

| Hỏi | Trả lời |
|---|---|
| Có đăng nhập chưa? | **Có.** F01 AccountAuth: UC_001 đăng nhập bằng email OTP hoặc Google qua Supabase Auth; UC_002 dùng phiên đã tải khi không có mạng; UC_003 xóa tài khoản. Kèm đồng ý riêng tư, onboarding, đồng bộ offline-first. |
| Đăng nhập đang ở đâu trong luồng? | Là **cổng đầu tiên**: lần đầu mở app → onboarding → S02 đăng nhập → màn đồng ý → S03 (T-STM của F01). Chưa dùng được gì khi chưa đăng nhập. |
| Thiếu gì ở phần tài khoản? | Chưa có **đăng xuất**, chưa có **chế độ khách**, chưa có **trang web xin xóa tài khoản** (Google Play đòi, xem mục 2). |
| Có đổi giao diện không? | Chỉ có cỡ chữ 24–64 sp, hướng màn hình, lật gương, độ sáng trong Live (F14). Live Mode luôn Pure Black. **Không có** đổi chủ đề cho các màn ngoài Live; tiếng Anh là P2 (FR-SET-003). |
| Màu và tương phản | Còn mở: Q-spec-01 (`#DC2626` 4,35:1 và `#6B7280` 4,34:1 trên nền đen, trong khi NFR đòi ≥7:1). |

### 2. Điều tra cho thấy gì (ảnh hưởng tới quyết định)

1. **Android không cho hai app cùng nhận micro.** Khi hai app thu âm cùng lúc, chỉ một app nhận âm thanh, app còn lại nhận im lặng; thường là app đang hiện giao diện phía trên [S1]. Cộng với việc nguồn đã chốt app chạy trên **thiết bị thứ hai** và không can thiệp app livestream (§1.1, C-4), cửa sổ nổi kiểu app nhắc lời Trung Quốc (bám giọng, phủ lên app livestream) **không dùng được** cho sản phẩm này.
2. **Email OTP của Supabase cần SMTP riêng khi phát hành.** SMTP có sẵn của Supabase giới hạn 2 email/giờ mỗi dự án và không dành cho production; chỉ gửi tới thành viên dự án theo hướng dẫn của Brevo. Với SMTP riêng, mặc định 30 email/giờ và chỉnh được [S2][S3]. Đây là điều kiện để đăng nhập chạy được với người dùng thật, **không** thuộc diện "rủi ro tạm bỏ qua" của PD-08.
3. **Đăng nhập bằng số điện thoại/SMS cần nhà cung cấp SMS bên ngoài** (Twilio, MessageBird, Vonage, TextLocal) và chi phí do bên phát triển trả [S4]. Trái nguyên tắc miễn phí trước (PD-07). Cơ chế "một chạm theo nhà mạng" của app Trung Quốc dựa vào xác thực của nhà mạng và cần phương án dự phòng khi không có SIM/dữ liệu di động [S5].
4. **Đăng nhập Google:** Google hướng dẫn chuyển từ Google Sign-In cũ sang Credential Manager [S6].
5. **Google Play yêu cầu xóa tài khoản ở hai nơi:** trong app **và** một trang web nơi người dùng xin xóa (liên kết khai trong biểu mẫu Data safety). Các mốc thời hạn tôi đọc được là 2023–2024; cần kiểm lại điều kiện hiện hành khi nộp [S7].
6. **Supabase hỗ trợ sẵn Google, Facebook, Apple, Kakao… nhưng không có Zalo**; muốn Zalo phải dùng Custom OAuth/OIDC (chưa xác minh Zalo tương thích) [S8][S9]. Supabase có đăng nhập ẩn danh (anonymous sign-in) và chuyển thành tài khoản thật bằng cách liên kết danh tính, nhưng cần bật liên kết thủ công, phải tự xử lý xung đột khi gộp, và có báo cáo lỗi khi chuyển bằng email OTP [S10].
7. **App nhắc lời (Trung Quốc và Android) thường có:** cửa sổ nổi, bám giọng, nhập kịch bản bằng dán hoặc tệp (TXT/Word, có app nhận cả `.md`/`.rtf`), lật gương, chỉnh cỡ chữ/màu chữ/màu nền/giãn dòng, đếm ngược, điều khiển từ xa [S11][S12][S13]. SRS đã có bám giọng, lật gương, cỡ chữ, điều khiển bằng tai nghe; **chưa có** nhập kịch bản, màu chữ, giãn dòng.
8. **Công cụ kiểm từ cấm Trung Quốc** có từ điển theo ngành, đánh dấu vị trí và gợi ý thay thế (SRS đã có), cộng **từ điển tùy chỉnh** của người dùng, và chia sẻ từ điển trong nhóm kèm tài khoản phụ [S14][S15]. SRS chưa có từ điển do người dùng tự thêm.
9. **Hướng dẫn thiết kế cài đặt của Android:** không nhân đôi hay ghi đè các cài đặt đã có của hệ thống, vì chúng có thể là nhu cầu trợ năng [S16]. Vì vậy tôi không đề xuất "chế độ chăm sóc mắt" hay "chế độ người lớn tuổi" riêng.
10. **Ngôn ngữ riêng cho từng app** có sẵn từ Android 13, và AppCompat có API tương đương cho máy cũ [S17]. **Chủ đề sáng/tối** dùng `AppCompatDelegate` với ba lựa chọn: theo hệ thống, sáng, tối [S18].

Ghi chú nguồn gốc: các mục "app Trung Quốc thường có" như chế độ khách, mục tài khoản, dọn bộ nhớ đệm, "chăm sóc mắt", "chế độ thiếu niên", điểm danh/tích điểm là kiến thức chung của tôi; lần tìm này không tìm được nguồn cụ thể cho từng mục.

### 3. Gói đề xuất áp dụng (15 mục)

| Mã | Mục | Quyết định | Nhãn | Function bị ảnh hưởng |
|---|---|---|---|---|
| A1 | Chế độ khách: dùng cục bộ không cần đăng nhập | ADOPT · MVP | Đổi nguồn | F01, F02, F03, F12, F13 |
| A2 | Cách đăng nhập khả thi: Google qua Credential Manager, email OTP qua SMTP riêng | ADOPT · MVP | Cần chủ dự án | F01 |
| A3 | Đăng xuất và trang Tài khoản trong S12 | ADOPT · MVP | — | F01, F14 |
| A4 | Trang web xin xóa tài khoản, liên kết từ app và từ Data safety | ADOPT · MVP | Cần chủ dự án | F01 |
| B0 | Chốt màu tương phản (Q-spec-01) | ADOPT · MVP | Đổi nguồn | F14, F07, F08 |
| B1 | Chủ đề giao diện: theo hệ thống / sáng / tối (ngoài Live) | ADOPT · MVP | — | F14 |
| B2 | Bảng màu chủ đề và màu theo hình nền (Material You) | ADOPT-LATER · P2 | — | F14 |
| B3 | Màu chữ teleprompter chọn sẵn và giãn dòng | ADOPT-LATER · P2 | — | F14, F07 |
| B4 | Ngôn ngữ: tiếng Anh theo API ngôn ngữ từng app | ADOPT-LATER · P2 | — | F14 |
| B5 | Phản hồi cảnh báo: rung và âm "Ting" bật/tắt | ADOPT-LATER · P2 | — | F14, F08, F09 |
| B6 | Dữ liệu của tôi: sao lưu/khôi phục ra tệp, xuất dữ liệu, xem dung lượng | ADOPT-LATER · P2 | — | F01, F14 |
| B7 | Về ứng dụng và hỗ trợ (chính sách, điều khoản, phản hồi qua email soạn sẵn) | ADOPT · MVP | Cần chủ dự án | F14 |
| C1 | Nhập kịch bản: dán hoặc chọn tệp `.md`/`.txt` | ADOPT · MVP | — | F02, F04 |
| C2 | Từ khóa riêng của tôi (từ do người dùng tự thêm, lưu trên máy) | ADOPT-LATER · P2 | — | F05, F04, F08 |
| C3 | Nghe thử kịch bản bằng giọng đọc của máy (TTS) trong màn luyện tập | ADOPT-LATER · P3 | — | F10 |

#### A1 Chế độ khách
- **Chốt:** mở app dùng ngay, không đăng nhập: tạo phiên, soạn kịch bản tay hoặc từ mẫu, tiền kiểm, Live, báo cáo; mọi thứ lưu trên máy. Chỉ yêu cầu đăng nhập khi dùng AI sinh kịch bản, đồng bộ lên máy chủ, hoặc mua Pro (Play Billing gắn với tài khoản). Khi khách đăng nhập, dữ liệu trên máy được nhập vào tài khoản và không ghi đè dữ liệu cũ của tài khoản đó.
- **Vì sao:** chủ dự án muốn đăng nhập là chức năng phụ, làm sau chức năng chính; khớp free-first/local-first (PD-07); người dùng mới thử ngay không bị chặn; dễ kiểm thử lõi.
- **Không chọn đăng nhập ẩn danh của Supabase** vì mỗi khách sẽ là một người dùng trên máy chủ (khó chặn lạm dụng hạn mức AI, phải dọn tài khoản rác, chuyển sang email OTP có báo lỗi) [S10]. Khách "không có tài khoản" đơn giản hơn: hạn mức AI nằm trên máy chủ nên không lách được.
- **Rủi ro chấp nhận:** giới hạn Free ở máy (3 kịch bản, 30 phút) có thể lách bằng xóa dữ liệu (PD-08). Dữ liệu khách mất khi gỡ app: app cảnh báo và có sao lưu thủ công (B6).
- **SRS sẽ đổi:** F01 (thêm trạng thái khách, onboarding đi thẳng tới S03, UC chuyển khách sang tài khoản); F03 và F13 (AI và mua Pro cần đăng nhập); F02 (giới hạn Free áp dụng như nhau); F12 (cho phép đồng bộ từ điển khi chưa đăng nhập, cần kiểm lại điều kiện).

#### A2 Cách đăng nhập khả thi
- **Chốt:** giữ hai cách có sẵn (email OTP, Google); ghi vào SRS rằng Google dùng Credential Manager và email OTP cần SMTP riêng với giới hạn gửi chỉnh được. Không thêm SMS, Zalo, Facebook, passkey (xem mục 4).
- **Cần chủ dự án:** chọn nhà cung cấp SMTP. Mức miễn phí của nhà cung cấp tôi chưa kiểm chứng; nếu vượt gói miễn phí thì là chi phí cố định (P9e).

#### A3 Đăng xuất và trang Tài khoản
- **Chốt:** mục "Tài khoản" trong S12: email hoặc phương thức đăng nhập, gói hiện tại (Free/Pro), Đăng xuất, Xóa tài khoản, quản lý đồng ý. Khi đăng xuất, hỏi giữ hay xóa dữ liệu trên máy (mặc định giữ), để máy dùng chung không lộ dữ liệu.
- **Vì sao:** SRS hiện không có đăng xuất; đây là lỗ hổng cơ bản của mọi app có tài khoản.

#### A4 Trang web xin xóa tài khoản
- **Chốt:** một trang web tĩnh, có tên app, nêu cách xin xóa tài khoản và dữ liệu (xác minh bằng email rồi xử lý trong ≤30 ngày, khớp FR-ACC-002). App có liên kết tới trang này ở màn Tài khoản; liên kết khai trong Data safety.
- **Cần chủ dự án:** nơi đặt trang (nên chọn nơi miễn phí) và địa chỉ email nhận yêu cầu. Kiểm lại điều kiện hiện hành của Google Play trước khi nộp.

#### B0 Chốt màu tương phản (Q-spec-01)
- **Chốt:** dòng đã đọc `#6B7280` → `#9CA3AF` (8,27:1). Màu nguy hiểm dùng cho **chữ** → `#FF6B6B` (7,57:1); viền và vùng màu không phải chữ vẫn giữ `#DC2626` (4,35:1, vượt ngưỡng 3:1 của WCAG cho thành phần không phải chữ, kiến thức chung chưa mở nguồn). Các tỷ lệ do tôi tính bằng công thức độ chói WCAG.
- **Đổi nguồn:** sửa bảng màu §6 của tài liệu nguồn.

#### B1 Chủ đề sáng/tối/hệ thống
- **Chốt:** mặc định "Theo hệ thống"; áp dụng cho Pre-Live, Báo cáo, Cài đặt. **Live Mode luôn Pure Black**, không đổi (chống hắt sáng, §6 nguồn).

#### B2 Bảng màu chủ đề
- **Chốt:** "Màu theo hình nền" (Material You, Android 12+) và 4 bảng màu có sẵn; chỉ ngoài Live; mọi bảng màu phải đạt tối thiểu 4,5:1 cho chữ thường (mức AA của WCAG, kiến thức chung).

#### B3 Màu chữ teleprompter và giãn dòng
- **Chốt:** màu chữ chính chọn sẵn trên nền đen: trắng `#FFFFFF` (21,00:1), vàng nhạt `#FFF59D` (18,80:1), xanh lá nhạt `#A5D6A7` (12,78:1); giãn dòng 3 mức (1,0 / 1,3 / 1,6). Cả ba màu đều ≥7:1. Dòng đã đọc vẫn mờ hơn chữ chính.

#### B4 Ngôn ngữ
- **Chốt:** tiếng Việt (MVP) và tiếng Anh (P2, FR-SET-003 có sẵn), dùng API ngôn ngữ riêng từng app của Android 13+ và AppCompat cho máy cũ, có chọn ngay trong app [S17].

#### B5 Phản hồi cảnh báo
- **Chốt:** bật/tắt rung (và 3 mức mạnh nhẹ) và âm "Ting". Viền và banner cảnh báo luôn bật. Lý do: người đặt máy cạnh micro hoặc camera có thể không muốn rung; đây là suy luận của tôi, chưa kiểm chứng trên thiết bị.

#### B6 Dữ liệu của tôi
- **Chốt:** sao lưu ra một tệp JSON và khôi phục từ tệp (qua bộ chọn tệp của Android, người dùng tự chọn nơi lưu); xuất dữ liệu cá nhân; xem dung lượng và dọn báo cáo/phiên cũ. Không bao giờ có âm thanh (BR-004).
- **Căn cứ pháp lý của "xuất dữ liệu":** chưa kiểm chứng. Một nguồn cho biết Luật Bảo vệ dữ liệu cá nhân 2025 có hiệu lực từ 2026-01-01 và Nghị định 13/2023 có thể đã đổi; agent phải mở văn bản chính thống trước khi ghi vào SRS (PD-05) [S19].

#### B7 Về ứng dụng và hỗ trợ
- **Chốt:** phiên bản, Chính sách riêng tư, Điều khoản, giấy phép mã nguồn mở, "Xem lại hướng dẫn nhanh", và "Gửi phản hồi" mở email soạn sẵn kèm phiên bản app và kiểu máy, người dùng tự bấm gửi (app không tự gửi).
- **Cần chủ dự án:** địa chỉ email nhận phản hồi, và nội dung/đường dẫn chính sách riêng tư (viết theo PD-05).

#### C1 Nhập kịch bản
- **Chốt:** (1) dán từ clipboard; (2) chọn tệp `.md`/`.txt` bằng bộ chọn tệp của Android (Drive hiện sẵn trong đó, nên không làm "dán link Drive" riêng). Với `.md`, mỗi tiêu đề `##` là một khối, phần còn lại là nội dung; nhận UTF-8 có hoặc không BOM, xuống dòng CRLF/LF; trần 300 câu (khớp ngưỡng tiền kiểm A-F04-005). Văn bản nhập vào **luôn qua tiền kiểm** như kịch bản AI; giới hạn Free 3 kịch bản như soạn tay; lỗi: tệp rỗng, quá lớn, sai mã hóa, vượt giới hạn.
- Đã nêu ở tin nhắn trước; gộp vào gói này.

#### C2 Từ khóa riêng của tôi
- **Chốt:** người dùng tự thêm cụm cần tránh (tên đối thủ, từ thương hiệu không muốn nói…), lưu trên máy, hợp nhất vào bộ luật hiệu lực; mặc định mức 2 (vàng), nhãn "từ do bạn thêm" và **không** nói là vi phạm pháp lý (PD-05). Không chia sẻ theo nhóm (không có kênh web/nhóm).
- **Vì sao:** công cụ kiểm từ cấm Trung Quốc có từ điển tùy chỉnh [S14][S15]; chi phí thấp, hoàn toàn cục bộ.

#### C3 Nghe thử kịch bản bằng giọng đọc của máy
- **Chốt:** trong màn Luyện tập (S14), nút "Nghe thử" đọc kịch bản bằng bộ đọc văn bản của Android để cảm nhận nhịp và ước lượng thời lượng. Chạy cục bộ, không lưu âm thanh; không bật cùng lúc với chế độ bám giọng.
- **Chưa kiểm chứng:** máy có sẵn giọng tiếng Việt chạy offline hay không. Nếu không có, tính năng tự ẩn.

### 4. Đã cân nhắc và loại (không thuộc gói cần duyệt)

| Mục | Lý do loại |
|---|---|
| Cửa sổ nổi phủ lên app livestream | Ngược khái niệm "thiết bị thứ hai, không can thiệp app livestream" và C-4; Android chỉ cho một app nhận micro khi hai app cùng thu [S1]; chỉ còn cuộn đều, giá trị thấp. Quy định Play về quyền vẽ phủ chưa kiểm chứng. |
| Đăng nhập bằng số điện thoại/SMS, "một chạm theo nhà mạng" | Cần nhà cung cấp SMS trả phí [S4]; một chạm dựa vào nhà mạng Trung Quốc [S5]. Trái PD-07. |
| Đăng nhập Zalo | Có SDK Android nhưng Supabase không hỗ trợ sẵn, phải dùng Custom OAuth/OIDC (chưa xác minh) [S8][S9]. Theo dõi, không làm bây giờ. |
| Đăng nhập Facebook | Không có lợi ích cho nhu cầu của app; thêm bước xét duyệt ứng dụng của Facebook (kiến thức chung). |
| Passkey | Credential Manager hỗ trợ [S6] nhưng chưa xác minh Supabase Auth có hỗ trợ; hoãn. |
| Quản lý thiết bị đăng nhập, đăng xuất từ xa | Đồng bộ một thiết bị và offline-first; đồng bộ nhiều thiết bị là P3 trong nguồn. |
| Chế độ chăm sóc mắt, chế độ người lớn tuổi | Android khuyên không nhân đôi cài đặt hệ thống [S16]; Live đã nền đen và chỉnh cỡ chữ 24–64 sp. |
| Điểm danh, tích điểm, mời bạn nhận thưởng | Không phục vụ giá trị cốt lõi; thưởng tốn chi phí, trái PD-07. |
| Dán link bài viết hoặc video để trích văn bản | Dễ trái điều khoản của sàn; FR-PRD-002 (dán link sản phẩm) đã hoãn P2. |
| Thu âm để nghe lại | Cấm bởi BR-004. |
| Chế độ thiếu niên | Quy định đặc thù thị trường Trung Quốc, không áp dụng. |
| Từ điển chia sẻ theo nhóm, tài khoản phụ | Không có kênh web hoặc nhóm trong phạm vi hiện tại (PD-03) [S15]. |
| Đếm ngược trước khi cuộn | Giá trị thấp vì chế độ chính bám theo giọng; có thể thêm sau. |

### 5. Thứ tự làm đề xuất (đăng nhập làm sau chức năng chính)

1. **Lõi ở chế độ khách:** phiên, kịch bản tay và nhập tệp (C1), tiền kiểm, Live, báo cáo; kèm B0, B1, B7.
2. **Tài khoản:** A2, A3, A4, đồng bộ dữ liệu, đồng bộ từ điển.
3. **AI và Pro:** sinh kịch bản AI (cần đăng nhập), Play Billing.
4. **P2/P3:** B2–B6, C2, C3.

### 6. Nếu duyệt, agent sẽ làm gì

- Thêm khoảng 14 UC mới và sửa UC/scenario hiện có ở F01, F02, F03, F12, F13, F14, F05, F04, F07, F08, F09, F10 (theo cột "Function bị ảnh hưởng").
- Chạy lại `check_srs` và kiểm phủ; sửa các nơi tham chiếu (T-STM của F01, Section 6).
- Ghi `A-nnn` trong QA Log ("chủ dự án duyệt PROP-01"), cập nhật `status.md`, đổi trạng thái gói thành `Approved`.
- Đóng lại các gói của Function bị sửa và PK20 để chuyển sang máy khác.

### 7. Chưa kiểm chứng

- Các tính năng của app Trung Quốc đọc từ trang giới thiệu hoặc cửa hàng ứng dụng; chưa dùng thử.
- Mức miễn phí của nhà cung cấp SMTP; chi phí SMS thực tế (chỉ biết cần nhà cung cấp trả phí).
- Giọng TTS tiếng Việt chạy offline trên các máy mục tiêu.
- Điều kiện hiện hành của Google Play về xóa tài khoản (tài liệu đọc qua kết quả tìm kiếm, mốc 2023–2024).
- Căn cứ pháp lý của "xuất dữ liệu cá nhân" và hiệu lực hiện nay của Nghị định 13/2023.
- Hành vi trên thiết bị thật của rung, TTS và chọn tệp; chưa chạy thử bất kỳ thứ gì trên Android.
- Ngưỡng WCAG 4,5:1 và 3:1 là kiến thức chung, chưa mở nguồn trong lần này.

### 8. Nguồn

- [S1] Android — Sharing audio input: https://developer.android.com/media/platform/sharing-audio-input
- [S2] Supabase — Auth rate limits: https://supabase.com/docs/guides/auth/rate-limits ; custom SMTP: https://supabase.com/docs/guides/auth/auth-smtp
- [S3] Supabase — Production checklist: https://supabase.com/docs/guides/deployment/going-into-prod ; Brevo — Supabase SMTP: https://developers.brevo.com/docs/supabase-smtp-integration
- [S4] Supabase — Phone login: https://supabase.com/docs/guides/auth/phone-login
- [S5] Woshipm — APP手机号一键登录产品流程设计: https://www.woshipm.com/?p=6243971
- [S6] Android — Migrate from legacy Google Sign-In to Credential Manager: https://developer.android.com/identity/sign-in/legacy-gsi-migration
- [S7] Google Play — Account deletion requirements: https://support.google.com/googleplay/android-developer/answer/13327111
- [S8] Supabase — Social sign-in: https://supabase.com/docs/guides/auth/social-sign-in
- [S9] Supabase — Custom OAuth/OIDC providers: https://supabase.com/docs/guides/auth/custom-oauth-providers ; Zalo SDK (wrapper, thứ cấp): https://www.loginradius.com/authenticate/android/zalo
- [S10] Supabase — Anonymous sign-ins: https://supabase.com/docs/guides/auth/auth-anonymous ; chuyển thành tài khoản thật: https://supabase.com/docs/guides/auth/auth-anonymous/convert
- [S11] 直播拍摄提词器 (Tencent 应用宝): https://sj.qq.com/appdetail/com.bolanw1.pstcq
- [S12] 掘金 — 5款免费提词APP: https://juejin.cn/post/7550151424332759080
- [S13] Google Play — Scripta https://play.google.com/store/apps/details?id=scripta.aigd ; FloatPrompt https://play.google.com/store/apps/details?id=com.floatprompt ; Teleprompter – Video Recorder https://play.google.com/store/apps/details?id=com.kopach.base
- [S14] 违禁查 — 抖音违禁词检测: https://weijincha.com/douyin/
- [S15] 句无忧 — 团队共享词库: https://www.check51.com/news/info/65799.html
- [S16] Android — Settings design guide: https://developer.android.com/design/ui/mobile/guides/patterns/settings
- [S17] Android — Per-app language preferences: https://developer.android.com/guide/topics/resources/app-languages
- [S18] Android — AppCompatDelegate: https://developer.android.com/reference/androidx/appcompat/app/AppCompatDelegate
- [S19] Nghị định 13/2023/NĐ-CP: https://thuvienphapluat.vn/van-ban/cong-nghe-thong-tin/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-465185.aspx ; Luật BVDLCN hiệu lực 2026 (nguồn thứ cấp): https://lsvn.vn/06-quyen-cua-chu-the-du-lieu-theo-luat-bao-ve-du-lieu-ca-nhan-tu-01-01-2026-a162604.html

### 9. Kết quả áp dụng (2026-12-15)

Chủ dự án duyệt cả gói ngày 2026-12-14 ("Áp dụng tất cả PROP-01 vào SRS"). 13 trong 14 SRS có thêm một dòng "Áp dụng PROP-01" trong bảng lịch sử tài liệu (phiên bản 0.2; riêng F01 lên 0.3); F06 không đổi. Tài liệu nguồn không bị sửa; chỗ khác nguồn có nhãn "Đổi nguồn" ở Business Rule.

| Mã | Áp dụng ở đâu | Phát hành |
|---|---|---|
| A1 | F01: trạng thái GUEST trong T-STM, `LD_AccountAuth_UC_004` (chế độ khách, cổng đăng nhập), `LD_AccountAuth_UC_005` (gộp dữ liệu khi khách đăng nhập). F02: giới hạn Free của khách. F03: cổng đăng nhập khi sinh kịch bản AI. F12: đồng bộ từ điển không cần đăng nhập. F13: mua và khôi phục Pro cần đăng nhập, khách luôn ở gói Free | MVP |
| A2 | F01 `LD_AccountAuth_UC_001`: Google qua Credential Manager, email OTP qua SMTP riêng và giới hạn gửi (tham số `SMTP_PROVIDER`) | MVP |
| A3 | F01 `LD_AccountAuth_UC_006` (đăng xuất, giữ hoặc xóa dữ liệu trên máy), `LD_AccountAuth_UC_007` (mục "Tài khoản" ở S12) | MVP |
| A4 | F01 `LD_AccountAuth_UC_008` (mở trang web xin xóa tài khoản, tham số `ACCOUNT_DELETION_URL`) | MVP |
| B0 | F14 (bảng màu mới, đóng Q-spec-01, `LD_NFR_ACCESSIBILITY_243`), F07 (12 scenario đổi `#6B7280` thành `#9CA3AF`), F08 (màu banner giữ nguyên) | MVP |
| B1 | F14 `LD_AppTheme_UC_001` (Theo hệ thống/Sáng/Tối; Live và Luyện tập luôn Pure Black) | MVP |
| B2 | F14 `LD_AppTheme_UC_002` (bảng màu, "Màu theo hình nền") | P2 |
| B3 | F14 `LD_DisplaySettings_UC_004`; F07 (màu chữ chính và giãn dòng) | P2 |
| B4 | F14 `LD_AppLanguage_UC_001` (Tiếng Việt/English; FR-SET-003 không còn Deferred) | P2 |
| B5 | F14 `LD_AlertFeedback_UC_001`; F08 (rung khi cảnh báo mức 3); F09 (rung và âm "Ting" ở mốc) | P2 |
| B6 | F01 `LD_LocalData_UC_001..004` (sao lưu, khôi phục, xuất dữ liệu cá nhân, dung lượng và dọn dữ liệu); mục "Dữ liệu của tôi" ở S12 do F14 sắp thứ tự | P2 |
| B7 | F14 `LD_AboutSupport_UC_001` (về ứng dụng), `_UC_002` (gửi phản hồi qua email soạn sẵn; tham số `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL`) | MVP |
| C1 | F02 `LD_TemplateLibrary_UC_005` (dán văn bản hoặc chọn tệp `.md`/`.txt`, 13 scenario); F04 (kịch bản nhập vào vẫn qua tiền kiểm) | MVP |
| C2 | F14 `LD_PersonalKeywords_UC_001`; F05 `LD_EffectiveRules_UC_002`; F04, F08, F11 (nhãn "từ do bạn thêm", không có câu thay thế); không vào đồng bộ và telemetry | P2 |
| C3 | F10 `LD_Rehearsal_UC_002` (nút "Nghe thử" và "Dừng") | P3 |

Số liệu: 80 → 101 UC, 388 → 518 scenario, 30 → 31 khối NFR. Kiểm bằng công cụ: `check_srs` 0 lỗi và 0 cảnh báo ở cả 14 tệp; kiểm phủ 0 UNCOVERED; đồ thị Dependency 0 lỗi mức E. Ghi chép giả định và câu hỏi mới: `QA/LD_SWE1_QA_Log.md` (A-020 đến A-028, Q-prod-03 đến Q-prod-05) và các tệp QA riêng của F01, F14, F02, F03, F04, F05, F07, F08, F09, F10, F11, F12, F13.

Việc còn chờ chủ dự án (không chặn SWE.2): giá trị các tham số cấu hình (Q-prod-03), nhà cung cấp SMTP (Q-prod-04), nơi đặt trang xóa tài khoản và hộp thư nhận yêu cầu (Q-prod-05), chính sách đọc từ điển ẩn danh (A-026), xác nhận hai điểm lệch nhỏ về telemetry của khách và KPI (A-027). Các khẳng định về Android, Supabase, Google Play và căn cứ pháp lý của "xuất dữ liệu" vẫn chưa đối chiếu tài liệu chính thức (A-028).
