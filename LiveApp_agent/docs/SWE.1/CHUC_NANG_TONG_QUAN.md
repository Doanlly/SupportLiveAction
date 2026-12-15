# Tổng quan chức năng — Trợ lý Đạo diễn Livestream (LD)

Nguồn: 14 tệp SRS trong `docs/SWE.1/` (cập nhật 2026-12-14, đã áp dụng gói đề xuất PROP-01 mà chủ dự án duyệt cùng ngày). Bảng này chỉ tóm tắt cho dễ nhìn; chi tiết nằm ở SRS của từng Function (cột "Mã").
Ký hiệu: **MVP** = làm ở bản đầu. **P2** / **P3** = làm sau MVP; đã có UC gọn trong SRS (mức ưu tiên Low) nhưng không chặn việc phát hành MVP. Các tham số do chủ dự án cung cấp sau nằm ở mục 7.

## 1. Chuẩn bị phiên live

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Tạo phiên | Đặt tên, chọn sàn (TikTok / Facebook / Shopee), loại phiên (bán hàng / review / kiến thức), ngành hàng, thời lượng dự kiến | MVP | F02 · SessionManagement UC_001 |
| Mặc định theo loại phiên | Tự gán khối kịch bản, khung thời gian, bộ nút panic theo loại phiên | MVP | F02 · UC_002 |
| Nhân bản phiên | Copy phiên cũ thành phiên mới | MVP | F02 · UC_003 |
| Nhập sản phẩm | Mã ghim, tên, giá, quà, 2–3 điểm mạnh, số lượng deal | MVP | F02 · ProductEntry UC_001 |
| Soạn kịch bản tay | Lưu, sửa từng khối. Gói Free lưu tối đa 3 kịch bản (khách cũng là Free) | MVP | F02 · TemplateLibrary UC_001 |
| Xóa kịch bản, kéo thả đổi thứ tự khối | Dọn và sắp lại kịch bản | MVP | F02 · TemplateLibrary UC_002, UC_003 |
| Kịch bản từ mẫu | Có sẵn ít nhất 2 mẫu cho mỗi loại phiên | MVP | F02 · TemplateLibrary UC_004 |
| **Nhập kịch bản có sẵn** | Nút "Nhập kịch bản": "Dán văn bản" từ clipboard hoặc "Chọn tệp" `.md`/`.txt` (tệp ở Google Drive hiện sẵn trong bộ chọn tệp của Android). Với `.md`, mỗi tiêu đề `##` là một khối. Tối đa 300 câu. Luôn qua tiền kiểm như kịch bản gõ tay | MVP | F02 · TemplateLibrary UC_005 |
| Kịch bản bằng AI | Tạo kịch bản, kiểm đầu ra (thử lại 1 lần), ép luật tuân thủ, lọc từ cấm, tính hạn mức, tạo lại riêng một khối. **Cần đăng nhập** | MVP | F03 · ScriptGeneration UC_001–006 |
| Kế hoạch thời gian (timeline) | Thêm/sửa/xóa mốc, áp khung mẫu bằng một chạm, mốc lặp (nhắc câu bắt buộc mỗi N phút) | MVP | F06 · TimelinePlan UC_001–003 |
| Tiền kiểm kịch bản | Quét từ cấm và đánh dấu, xem lý do và câu thay thế, cảnh báo thiếu câu bắt buộc (có nút chèn), hộp xác nhận nếu vẫn bắt đầu khi còn lỗi nặng. Từ khóa riêng của bạn hiện kèm nhãn "từ do bạn thêm" (P2) | MVP (+P2) | F04 · PreLiveCheck UC_001–004 |
| **Luyện tập (Rehearsal)** | Đọc thử kịch bản bằng giọng nói, kịch bản tự cuộn theo giọng bạn. **Không chấm điểm, không lưu gì** | MVP rút gọn | F10 · Rehearsal UC_001 |
| **Nghe thử** | Trong màn Luyện tập, nút "Nghe thử" cho máy đọc kịch bản để cảm nhận nhịp và ước lượng thời lượng; "Dừng". Chạy trên máy, không lưu âm thanh; ẩn nếu máy không có giọng tiếng Việt chạy được | P3 | F10 · Rehearsal UC_002 |
| Checklist trước live | Kiểm quyền micro, thử micro 5 giây, pin, gợi ý Không làm phiền… rồi mới vào live | MVP | F10 · LivePrecheck UC_001, UC_002 |

## 2. Trong lúc live

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Teleprompter theo giọng | Màn hình cuộn kịch bản theo câu bạn đang đọc (nghe qua micro) | MVP | F07 · Teleprompter UC_001 |
| Màu chữ và giãn dòng | Chọn màu chữ "Trắng" / "Vàng nhạt" / "Xanh lá nhạt" và giãn dòng "Gọn" / "Vừa" / "Rộng" (đặt ở Cài đặt, không đổi giữa phiên) | P2 | F14 · DisplaySettings UC_004; F07 · Teleprompter UC_001 |
| Tạm dừng thông minh | Nói lạc kịch bản 3 giây thì dừng cuộn, đọc lại đúng thì chạy tiếp | MVP | F07 · UC_002 |
| Giữ vị trí khi mở popup | Mở nút panic xong quay lại đúng câu cũ | MVP | F07 · UC_003 |
| Cuộn đều (không cần nhận giọng) | Chuyển sang cuộn tốc độ cố định khi nhận giọng kém; bạn tự chọn chuyển | MVP | F07 · ScrollFallback UC_001 |
| Điều khiển bằng chạm | Chạm nửa trên/dưới để lùi/tiến một câu, chạm để dừng/chạy | MVP | F07 · ScrollFallback UC_002 |
| Điều khiển bằng tai nghe / phím | Dùng phím media của tai nghe Bluetooth hoặc phím âm lượng | MVP | F07 · HandsFree UC_001 |
| Cảnh báo từ cấm | Nói từ vi phạm thì viền đỏ + banner + gợi ý câu thay thế (≤300 ms); rung theo cài đặt | MVP | F08 · GuardianAlert UC_001, UC_002 |
| Cảnh báo từ khóa riêng | Từ khóa bạn tự thêm cũng cảnh báo khi nói, kèm nhãn "từ do bạn thêm"; không nói đó là vi phạm pháp lý | P2 | F08 · GuardianAlert UC_001 |
| Nhắc câu bắt buộc | Nhắc khi chưa nói câu bắt buộc và đánh dấu khi đã nói | MVP | F08 · MandatoryPhrase UC_001 |
| Đồng hồ đạo diễn | Thời gian đã trôi, còn lại, mốc kế tiếp | MVP | F09 · DirectorClock UC_001 |
| Báo mốc timeline | Banner lớn, âm "Ting" tùy chọn, rung; bấm Xong/Bỏ qua. Rung và "Âm Ting" theo cài đặt | MVP (+P2) | F09 · UC_002, UC_003 |
| Nút panic | 3 nút cố định ở cạnh màn hình, bấm ra câu xử lý nhanh; gói Pro tự soạn câu riêng | MVP | F09 · PanicButtons UC_001–003 |
| Xử lý gián đoạn | Có cuộc gọi/mất micro thì tạm dừng, tự khôi phục; trả lại âm lượng khi thoát | MVP | F10 · LiveInterruption UC_001–003 |
| Lưu tiến độ | Ghi điểm lưu mỗi 5 giây; app sập thì có "Tiếp tục phiên" | MVP | F10 · LiveCheckpoint UC_001, UC_002 |
| Kết thúc phiên | Kết thúc tay hoặc hết 30 phút (gói Free), chuyển sang báo cáo | MVP | F10 · LiveSessionEnd UC_001, UC_002 |

Màn Live (S10) và màn Luyện tập (S14) luôn nền đen thuần, không đổi theo chủ đề sáng/tối. Màu dòng đã đọc là `#9CA3AF`, chữ cảnh báo nguy hiểm là `#FF6B6B` (đạt ≥7:1 trên nền đen); viền và vạch cảnh báo vẫn là `#DC2626`.

## 3. Sau live

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Báo cáo sau live | Thời lượng thực tế so với kế hoạch, số lần vi phạm theo mức, top 3 từ vi phạm. Mục từ khóa riêng hiện kèm nhãn "từ do bạn thêm", không có câu thay thế | MVP (+P2) | F11 · ReportSummary UC_001 |
| Tỷ lệ thực hiện | % mốc làm xong, số khối nói đủ ≥80%, độ phủ câu bắt buộc | MVP | F11 · UC_002 |
| Lịch sử và xu hướng | Danh sách các phiên, vi phạm mỗi giờ qua các phiên | MVP | F11 · ReportHistory UC_001 |
| Gợi ý cải thiện bằng AI | Sau báo cáo, AI gợi ý | P2 (hoãn) | ghi ở §6 của F11 |

## 4. Tài khoản, gói và cài đặt

### 4a. Tài khoản (đăng nhập là chức năng phụ; lõi chạy được ở chế độ khách)

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Đăng nhập | Email + mã một lần (qua SMTP riêng), hoặc Google (Credential Manager) | MVP | F01 · AccountAuth UC_001 |
| **Chế độ khách** | "Dùng thử không cần đăng nhập": dùng cục bộ mọi chức năng lõi (gói Free). Chỉ cần đăng nhập khi dùng AI, đồng bộ lên máy chủ hoặc mua Pro; chạm các tính năng đó sẽ hiện "Cần đăng nhập để dùng tính năng này" | MVP | F01 · AccountAuth UC_004 |
| **Gộp dữ liệu khi khách đăng nhập** | Hỏi "Thêm dữ liệu trên máy vào tài khoản này?"; "Thêm" không bao giờ ghi đè dữ liệu của tài khoản | MVP | F01 · AccountAuth UC_005 |
| **Đăng xuất** | Hỏi "Giữ dữ liệu trên máy" (mặc định) hay "Xóa dữ liệu trên máy"; đăng xuất xóa quyền lợi Pro đã lưu tạm trên máy | MVP | F01 · AccountAuth UC_006 |
| **Mục Tài khoản (S12)** | Email hoặc phương thức đăng nhập, gói hiện tại, đăng xuất, xóa tài khoản, quản lý đồng ý; khách thấy "Bạn đang dùng chế độ khách" | MVP | F01 · AccountAuth UC_007 |
| Dùng offline | Phiên đã tải về vẫn live được khi không có mạng | MVP | F01 · UC_002 |
| Xóa tài khoản | Xóa toàn bộ dữ liệu trên máy và máy chủ | MVP | F01 · UC_003 |
| **Xin xóa tài khoản qua web** | "Xin xóa tài khoản qua web" mở trang web của app (Google Play đòi có trang này); xử lý ≤30 ngày | MVP | F01 · AccountAuth UC_008 |
| Đồng ý quyền riêng tư | 3 mục đồng ý riêng; rút lại từng mục; xem thông báo xử lý dữ liệu | MVP | F01 · ConsentPrivacy UC_001–004 |
| Làm quen lần đầu | 3 bước, kèm tuyên bố "app hỗ trợ nhắc, không đảm bảo tuân thủ" | MVP | F01 · Onboarding UC_001 |
| Lưu cục bộ trước, đồng bộ sau | Ghi vào máy trước, có mạng mới đồng bộ (bản ghi người dùng chỉ đồng bộ khi đã đăng nhập); xóa dữ liệu quá hạn; telemetry ẩn danh nếu đồng ý mục (c), kể cả khi đang ở chế độ khách (cần chủ dự án xác nhận, QA Log A-027) | MVP | F01 · UserDataSync UC_001–003 |
| **Dữ liệu của tôi** | "Sao lưu dữ liệu" ra một tệp JSON và "Khôi phục dữ liệu" từ tệp; "Xuất dữ liệu cá nhân"; "Dung lượng và dọn dữ liệu" | P2 | F01 · LocalData UC_001–004 |

### 4b. Gói và từ điển

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Mua gói Pro | Qua Google Play (Pro tháng = `PRICE_X1`, Pro năm = `PRICE_X2`), xác thực rồi mới bật Pro. Khách phải đăng nhập trước khi mua | MVP | F13 · PlayBilling UC_001–003 |
| Quyền Free / Pro | Xác định gói (có cache offline), hiển thị quyền lợi và giới hạn; khách luôn là Free | MVP | F13 · Quota UC_001, UC_002 |
| Đồng bộ từ điển từ cấm | Tải bản cập nhật mỗi 24 giờ; không cập nhật khi đang live; khách cũng đồng bộ được | MVP | F12 · DictSync UC_001, UC_002 |
| Quản trị từ điển | Quản trị viên soạn nháp, rà soát theo checklist, phát hành phiên bản mới | MVP | F12 · DictAdmin UC_001–003 |

### 4c. Giao diện và cài đặt (màn S12, thứ tự mục cố định)

Các mục theo thứ tự: "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng".

| Chức năng | Làm gì (nói đơn giản) | Giai đoạn | Mã |
|---|---|---|---|
| Cài đặt hiển thị | Cỡ chữ 24–64 sp, hướng màn hình, chế độ gương, nền đen, giới hạn nhấp nháy | MVP | F14 · DisplaySettings UC_001–003 |
| Thứ tự các mục S12 | Mục "Tài khoản" ở đầu, "Về ứng dụng" ở cuối | MVP | F14 · DisplaySettings UC_005 |
| **Chủ đề sáng/tối** | "Theo hệ thống" (mặc định) / "Sáng" / "Tối" cho mọi màn trừ Live và Luyện tập | MVP | F14 · AppTheme UC_001 |
| Bảng màu | "Màu theo hình nền" (Android 12+) và 4 bảng màu có sẵn; chữ luôn đọc được (≥4,5:1) | P2 | F14 · AppTheme UC_002 |
| Màu chữ teleprompter, giãn dòng | Xem mục 2 | P2 | F14 · DisplaySettings UC_004 |
| Ngôn ngữ | "Tiếng Việt" hoặc "English" (giao diện; kịch bản, từ điển và nhận giọng vẫn tiếng Việt) | P2 | F14 · AppLanguage UC_001 |
| Phản hồi cảnh báo | Bật/tắt "Rung" (mức "Nhẹ"/"Vừa"/"Mạnh") và "Âm Ting"; viền và banner cảnh báo luôn bật | P2 | F14 · AlertFeedback UC_001 |
| Từ khóa riêng | Thêm/sửa/xóa cụm bạn muốn tránh (lưu trên máy, mặc định mức 2, tối đa 100 từ, không bao giờ rời máy) | P2 | F14 · PersonalKeywords UC_001; F05 · EffectiveRules UC_002 |
| **Về ứng dụng** | Phiên bản, "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh" | MVP | F14 · AboutSupport UC_001 |
| **Gửi phản hồi** | "Gửi phản hồi" mở email soạn sẵn (phiên bản app, Android, kiểu máy); bạn tự bấm gửi, app không tự gửi | MVP | F14 · AboutSupport UC_002 |
| Dịch vụ lõi (người dùng không thấy) | Chuẩn hóa tiếng Việt, khớp cụm từ cấm, bám vị trí đọc theo giọng, tính bộ luật hiệu lực | MVP | F05 · TextNormalize, PhraseMatch, ScriptAlign, EffectiveRules UC_001 |

## 5. Hỏi nhanh: luyện tập, phát văn bản, thu âm, nghe nhạc, nhập văn bản

| Bạn muốn | SRS có chưa? | Chi tiết |
|---|---|---|
| Luyện tập với bản thảo, máy nghe giọng mình và cuộn văn bản | **Có, bản rút gọn (MVP)** | F10 Rehearsal UC_001 (màn S14). Cần phiên READY, đã có kịch bản và đã cấp quyền micro. Không cảnh báo từ cấm, không chấm điểm, không lưu sự kiện, không đổi trạng thái phiên, không dùng hạn mức 30 phút |
| Chấm điểm luyện tập (bám kịch bản %, số vi phạm, tốc độ nói, độ phủ câu bắt buộc) | Hoãn (P2, gói Pro) | Chưa có scenario |
| Máy đọc kịch bản thành tiếng cho bạn nghe | **Có (P3)** | F10 Rehearsal UC_002 "Nghe thử": giọng đọc của máy, chạy trên máy, không lưu âm thanh; ẩn nếu máy không có giọng tiếng Việt chạy được |
| Thu âm lại để nghe lại | **Chưa có, và đang bị cấm** | Nguồn quy định app không bao giờ lưu âm thanh (BR-004). Thêm thu âm là đổi quy tắc riêng tư, cần quyết định riêng |
| Nghe nhạc | **Chưa có** | Chỉ có âm "Ting" tùy chọn khi tới mốc timeline và rung. Không có trình phát nhạc |
| Đưa kịch bản có sẵn vào app: gõ tay, dán, chọn tệp `.md`/`.txt` | **Có (MVP)** | Gõ tay: F02 UC_001. Dán và chọn tệp: F02 UC_005. Không có "dán link Drive" riêng: chọn tệp Drive qua bộ chọn tệp của Android |
| Dùng thử ngay không cần tài khoản | **Có (MVP)** | F01 UC_004 chế độ khách |

Lưu ý về luyện tập: nguồn chỉ ghi "bản rút gọn không chấm điểm". Việc luyện tập "bám theo giọng nói, không cảnh báo từ cấm" là giả định của người viết SRS (A-F10-026, Q-spec-F10-12, còn Open), chưa được chủ dự án xác nhận.

## 6. Chế độ khách và chế độ đã đăng nhập

| Chức năng | Khách | Đã đăng nhập |
|---|---|---|
| Phiên, sản phẩm, kịch bản (tay, mẫu, nhập tệp, dán), tiền kiểm, timeline, Live, báo cáo, luyện tập, cài đặt | Dùng được, lưu cục bộ | Dùng được, đồng bộ lên máy chủ |
| Đồng bộ từ điển từ cấm | Dùng được | Dùng được |
| Tạo kịch bản bằng AI | Cần đăng nhập | Dùng được |
| Mua hoặc khôi phục gói Pro | Cần đăng nhập | Dùng được |
| Đồng bộ dữ liệu người dùng lên máy chủ | Không có (không đồng bộ bản ghi nào; chỉ telemetry ẩn danh nếu khách đồng ý mục (c), mặc định tắt) | Có |
| Gói | Free (giới hạn tính cục bộ) | Free hoặc Pro |

Mỗi bản ghi trên máy có chủ (một tài khoản, hoặc "khách"); mỗi chế độ chỉ thấy bản ghi của chủ hiện tại, nên máy dùng chung không lộ dữ liệu.

## 7. Tham số chủ dự án cung cấp sau (SRS chỉ ghi tên, không có giá trị)

`PRICE_X1` (Pro tháng), `PRICE_X2` (Pro năm), `FEEDBACK_EMAIL`, `PRIVACY_POLICY_URL`, `TERMS_URL`, `ACCOUNT_DELETION_URL`, `DELETION_REQUEST_EMAIL`, `SMTP_PROVIDER`. Chưa có giá trị nào; không chặn việc viết SRS, nhưng cần đủ trước khi phát hành.
