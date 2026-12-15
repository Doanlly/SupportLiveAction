# Source Inventory

Source: `Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md`  
Total IDs: **135** — A: 6, AC: 8, BG: 5, BR: 8, C: 4, FR: 55, G: 12, NFR: 17, RK: 6, S: 14

| ID | Kind | MoSCoW | Release | Source section | Line | Text (first 220 chars) |
|---|---|---|---|---|---|---|
| BG-1 | BG |  |  | 2.1 Mục tiêu kinh doanh & KPI | 55 | Giảm vi phạm ngôn từ khi live · Mỗi người dùng giảm ≥40% số lần vi phạm/giờ giữa phiên thứ 1 và phiên thứ 5 |
| BG-2 | BG |  |  | 2.1 Mục tiêu kinh doanh & KPI | 56 | Giảm "bí từ", giữ nhịp · ≥60% phiên có tỷ lệ hoàn thành mốc Timeline ≥70% |
| BG-3 | BG |  |  | 2.1 Mục tiêu kinh doanh & KPI | 57 | Chuẩn bị kịch bản nhanh · Thời gian từ tạo phiên đến kịch bản sẵn sàng ≤10 phút (trung vị) |
| BG-4 | BG |  |  | 2.1 Mục tiêu kinh doanh & KPI | 58 | Kích hoạt & giữ chân · ≥30% người dùng beta đi hết luồng tạo kịch bản → live → báo cáo; còn hoạt động sau 4 tuần ≥25% |
| BG-5 | BG |  |  | 2.1 Mục tiêu kinh doanh & KPI | 59 | Doanh thu bền vững · Chuyển đổi Free→Pro ≥3%; chi phí AI ≤10% doanh thu Pro |
| C-1 | C |  |  | 2.3 Ràng buộc thiết kế | 77 | Không nhúng API key AI trong APK; mọi lời gọi AI đi qua Supabase Edge Function. |
| C-2 | C |  |  | 2.3 Ràng buộc thiết kế | 78 | Thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3). |
| C-3 | C |  |  | 2.3 Ràng buộc thiết kế | 79 | Dịch vụ micro chỉ được khởi chạy khi app đang ở tiền cảnh. Android ghi rõ: "you cannot create a microphone foreground service while your app is in the background".\[12\]\[13\] |
| C-4 | C |  |  | 2.3 Ràng buộc thiết kế | 80 | Không đọc dữ liệu từ app TikTok/Shopee/Facebook trên cùng thiết bị. |
| A-1 | A |  |  | 2.4 Giả định & phụ thuộc | 83 | Cấu trúc SRS theo ISO/IEC/IEEE 29148:2018. |
| A-2 | A |  |  | 2.4 Giả định & phụ thuộc | 84 | MVP chỉ làm Android; iOS để ở P2. |
| A-3 | A |  |  | 2.4 Giả định & phụ thuộc | 85 | "Các dạng live chia sẻ" gồm: chia sẻ kiến thức, review, talkshow/tư vấn, thương hiệu cá nhân, đấu giá/xả kho, co-host. |
| A-4 | A |  |  | 2.4 Giả định & phụ thuộc | 86 | Người dùng mục tiêu: người bán solo, KOC nhỏ, chủ shop truyền thống tại Việt Nam. |
| A-5 | A |  |  | 2.4 Giả định & phụ thuộc | 87 | Từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn từ chính sách công khai, KHÔNG phải danh sách chính thức của sàn. Không sàn nào công bố danh sách từ khóa kiểm duyệt giọng nói. |
| A-6 | A |  |  | 2.4 Giả định & phụ thuộc | 88 | Tỷ giá dùng trong tính toán: 1 USD ≈ 26.000đ (giả định). |
| RK-1 | RK |  |  | 2.5 Rủi ro chính | 93 | ASR tiếng Việt kém trong phòng ồn hoặc với giọng địa phương · Cao · Lớp trừu tượng ASR, POC 2 engine, fallback WPM |
| RK-2 | RK |  |  | 2.5 Rủi ro chính | 94 | Sàn thay đổi chính sách · Cao · Từ điển có phiên bản, cập nhật từ server |
| RK-3 | RK |  |  | 2.5 Rủi ro chính | 95 | Báo động giả gây phân tâm · Trung bình · 3 mức độ, ngưỡng riêng cho cụm ngắn (BR-007) |
| RK-4 | RK |  |  | 2.5 Rủi ro chính | 96 | OEM diệt tiến trình (Xiaomi/Oppo/Vivo) · Trung bình · FGS microphone, màn hình luôn sáng, hướng dẫn tắt tối ưu pin |
| RK-5 | RK |  |  | 2.5 Rủi ro chính | 97 | Vi phạm chính sách Play về thanh toán/FGS · Cao · §9.3, khai báo FGS kèm video |
| RK-6 | RK |  |  | 2.5 Rủi ro chính | 98 | Người dùng tin app "đảm bảo không vi phạm" · Trung bình · Tuyên bố miễn trừ; dùng ngôn ngữ "hỗ trợ", không "cam kết" |
| G1 | G |  |  | 3. Phân tích PRD & cải tiến | 117 | VietQR (PayOS/SePay) song song với Play Billing · Vi phạm. Google Play Help (answer/11174377) chỉ cho phép thanh toán thay thế ở EEA, Úc, Brazil, Ấn Độ, Indonesia, Nhật, Nam Phi, Hàn Quốc, Mỹ, Anh; không có Việt Nam · FR |
| G2 | G |  |  | 3. Phân tích PRD & cải tiến | 118 | "Tắt STREAM_SYSTEM để triệt tiêu beep" · Lỗi thời. Một câu trả lời trên StackOverflow ("Continues Speech Recognition beep sound after Google Search update") ghi: "In the update they switched the output of the 'beep' to t |
| G3 | G |  |  | 3. Phân tích PRD & cải tiến | 119 | `SpeechRecognizer` nghe liên tục · Rủi ro cao. README speech_to_text 7.5.0 (pub.dev) ghi: "Android speech recognition has a very short timeout when the speaker pauses… none have had a pause longer than 5 seconds. Unfortu |
| G4 | G |  |  | 3. Phân tích PRD & cải tiến | 120 | "Gói offline tiếng Việt của Android" · Chưa xác minh được tiếng Việt on-device trên mọi máy\[11\] · FR-LIVE-002 kiểm tra `isOnDeviceRecognitionAvailable` lúc chạy; không có thì chuyển engine |
| G5 | G |  |  | 3. Phân tích PRD & cải tiến | 121 | Levenshtein ký tự ngưỡng 75% · Không phù hợp cho cụm ngắn: 75% ở 4 ký tự = cho phép sai 1 ký tự → báo nhầm. Bỏ dấu gây trùng ("trị"/"trí") · BR-006/BR-007: so khớp theo âm tiết, cửa sổ trượt, căn chỉnh token; ngưỡng theo |
| G6 | G |  |  | 3. Phân tích PRD & cải tiến | 122 | "Gemini 2.5 Flash, dưới 50đ/phiên" · Theo bảng giá tổng hợp (nguồn thứ cấp), 2.5 Flash đã deprecated và chuyển hướng sang model khác từ 01/12/2026; chi phí thực tế cao hơn 50đ\[15\]\[16\] · Model cấu hình ở server; ngân  |
| G7 | G |  |  | 3. Phân tích PRD & cải tiến | 123 | Roadmap 10 tuần mâu thuẫn với ước lượng 8–12 tuần; dòng "Supabase" lặp 2 lần · Không nhất quán, lạc quan; lỗi biên tập · §11: beta tuần 10–12, launch tuần 14–16; đã gộp dòng lặp |
| G9 | G |  |  | 3. Phân tích PRD & cải tiến | 124 | Thiếu bảo mật/quyền riêng tư · Thiếu nghiêm trọng (micro, transcript) · NFR-SEC, NFR-PRIV, FR-ACC-003, chế độ riêng tư |
| G10 | G |  |  | 3. Phân tích PRD & cải tiến | 125 | Chỉ có mô hình "bán hàng" · Không phục vụ live chia sẻ · Bảng `session_types` (BR-002) |
| G11 | G |  |  | 3. Phân tích PRD & cải tiến | 126 | Gói Free chỉ có 50 từ cấm · Đặt tính năng an toàn sau tường phí gây rủi ro uy tín · Free có đủ mục severity 3; Pro có bộ chuyên sâu theo ngành (BR-003) |
| G12 | G |  |  | 3. Phân tích PRD & cải tiến | 127 | `banned_words` không có phiên bản, thiếu câu bắt buộc · Không cập nhật delta được · `dict_versions`, `mandatory_phrases` (§7) |
| G13 | G |  |  | 3. Phân tích PRD & cải tiến | 128 | "Bắt >85% từ cấm" chưa định nghĩa cách đo · Không kiểm thử được · NFR-ACC-001: bộ ghi âm chuẩn 200 câu, đo recall và precision |
| FR-ACC-001 | FR | PHẢI | MVP | 4.1 Tài khoản & gói (ACC) | 135 | Đăng nhập bằng email OTP hoặc Google qua Supabase Auth. Live Mode PHẢI dùng được khi offline với các phiên đã tải về. |
| AC-ACC-001 | AC |  |  | 4.1 Tài khoản & gói (ACC) | 136 | Given đã đăng nhập và đã tải phiên; When tắt mạng và mở Live Mode; Then phiên chạy đầy đủ teleprompter và guardian. |
| FR-ACC-002 | FR | PHẢI | MVP | 4.1 Tài khoản & gói (ACC) | 137 | Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày. |
| AC-ACC-002 | AC |  |  | 4.1 Tài khoản & gói (ACC) | 138 | Given tài khoản có 3 phiên; When chọn "Xóa tài khoản" và xác nhận; Then dữ liệu cục bộ bị xóa ngay và API trả về 0 bản ghi của user sau tác vụ xóa. |
| FR-ACC-003 | FR | PHẢI | MVP | 4.1 Tài khoản & gói (ACC) | 139 | Màn hình đồng ý riêng, không gộp với điều khoản chung. Người dùng PHẢI rút lại được từng mục. Các mục: |
| FR-SES-001 | FR | PHẢI | MVP | 4.2 Phiên live & loại phiên (SES) | 145 | Tạo phiên. Hệ thống PHẢI nạp từ điển theo nền tảng × ngành × loại phiên (BR-001). Đầu vào: |
| AC-SES-001 | AC |  |  | 4.2 Phiên live & loại phiên (SES) | 151 | Given chọn TikTok + TPBVSK + Bán hàng; When lưu phiên; Then luật hiệu lực gồm các mục platform ∈ {tiktok, all} và category ∈ {tpbvsk, all}, và có ≥1 câu bắt buộc TPBVSK. |
| FR-SES-002 | FR | PHẢI | MVP | 4.2 Phiên live & loại phiên (SES) | 152 | Mỗi loại phiên PHẢI quy định cấu trúc block mặc định, khung timeline, bộ panic buttons và bộ luật bổ sung. |
| FR-SES-003 | FR | NÊN | MVP | 4.2 Phiên live & loại phiên (SES) | 155 | Nhân bản phiên cũ thành phiên mới. |
| FR-PRD-001 | FR | PHẢI | MVP | 4.3 Sản phẩm (PRD) | 158 | Trường dữ liệu: mã ghim (SP1..), tên, ngành, giá niêm yết, giá live, quà tặng, 2–3 USP, số lượng deal (tùy chọn), có giấy xác nhận quảng cáo (bool, bắt buộc với TPBVSK). Dưới 2 USP thì chặn lưu. |
| FR-PRD-002 | FR | NÊN | P2 | 4.3 Sản phẩm (PRD) | 159 | Dán link sản phẩm từ sàn để điền sẵn tên/giá. Chỉ đọc metadata công khai (OpenGraph); thất bại thì nhập tay; không scrape trái điều khoản của sàn. |
| FR-PRD-003 | FR | CÓ THỂ | P3 | 4.3 Sản phẩm (PRD) | 160 | Chụp ảnh bao bì → OCR on-device → gợi ý tên/công dụng đã công bố. |
| FR-AI-001 | FR | PHẢI | MVP | 4.4 AI tạo kịch bản (AI) | 163 | Client gửi {session, products, tone, session_type} tới Edge Function `generate-script`. Edge Function kiểm tra JWT và quota, gọi model, trả JSON theo schema (Phụ lục C). |
| AC-AI-001 | AC |  |  | 4.4 AI tạo kịch bản (AI) | 164 | Given còn quota; When bấm "Tạo kịch bản AI"; Then trong ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên. |
| FR-AI-002 | FR | PHẢI | MVP | 4.4 AI tạo kịch bản (AI) | 165 | Dùng chế độ structured output/JSON schema của model và validate lại phía server. Sai schema thì thử lại tối đa 1 lần; vẫn lỗi thì trả `AI_SCHEMA_ERROR` và không trừ quota. |
| FR-AI-003 | FR | PHẢI | MVP | 4.4 AI tạo kịch bản (AI) | 166 | Server chạy bộ lọc từ điển (cùng engine BR-006) lên đầu ra, tự thay mục severity 3 bằng gợi ý thay thế và gắn cờ `auto_replaced`. Prompt PHẢI yêu cầu chèn câu bắt buộc theo ngành. |
| FR-AI-004 | FR | PHẢI | MVP | 4.4 AI tạo kịch bản (AI) | 167 | Edge Function ghi `usage_quotas` nguyên tử. Free: 3 kịch bản/tuần (reset 00:00 thứ Hai, giờ VN). Pro: tối đa 100/tháng (BR-003). |
| FR-AI-005 | FR | NÊN | MVP | 4.4 AI tạo kịch bản (AI) | 168 | Tạo lại một block; mỗi lần tính 0,25 lượt quota. |
| FR-PRE-001 | FR | PHẢI | MVP | 4.5 Bộ lọc tiền kiểm (PRE) | 171 | Quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300ms). Engine dùng chung với Guardian (BR-006). |
| FR-PRE-002 | FR | PHẢI | MVP | 4.5 Bộ lọc tiền kiểm (PRE) | 172 | Đánh dấu theo mức độ. Chạm vào chỗ đánh dấu thì hiện popover gồm lý do, nguồn chính sách, gợi ý thay thế và nút thay 1 chạm. |
| AC-PRE-002 | AC |  |  | 4.5 Bộ lọc tiền kiểm (PRE) | 176 | Given kịch bản chứa "cam kết khỏi 100%"; When quét; Then cụm bị đánh dấu severity 3, và khi bấm thay 1 chạm thì đổi thành "hỗ trợ cải thiện, hiệu quả tùy cơ địa". |
| FR-PRE-003 | FR | PHẢI | MVP | 4.5 Bộ lọc tiền kiểm (PRE) | 177 | Nếu ngành của phiên yêu cầu câu bắt buộc (vd TPBVSK) mà kịch bản không có thì cảnh báo và hiện nút "Chèn vào Block". |
| FR-PRE-004 | FR | PHẢI | MVP | 4.5 Bộ lọc tiền kiểm (PRE) | 178 | Bấm "Bắt đầu Live" khi còn mục severity 3 hoặc thiếu câu bắt buộc thì hiện hộp xác nhận; cho phép override và ghi log. |
| FR-TPL-001 | FR | PHẢI | MVP | 4.6 Template (TPL) | 181 | Lưu/sửa/xóa kịch bản; sửa nội dung từng block. |
| FR-TPL-002 | FR | PHẢI | MVP | 4.6 Template (TPL) | 182 | Kéo thả để đổi thứ tự block sản phẩm. |
| FR-TPL-003 | FR | PHẢI | MVP | 4.6 Template (TPL) | 183 | Thư viện mẫu có sẵn: ≥2 mẫu cho mỗi loại phiên MVP (chế độ người mới). |
| FR-TML-001 | FR | PHẢI | MVP | 4.7 Timeline đạo diễn (TML) | 186 | Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}. |
| FR-TML-002 | FR | PHẢI | MVP | 4.7 Timeline đạo diễn (TML) | 187 | Khung mẫu 30/60/90/120 phút cho từng loại phiên, áp dụng 1 chạm, tự co giãn theo thời lượng. |
| FR-TML-003 | FR | PHẢI | MVP | 4.7 Timeline đạo diễn (TML) | 188 | Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút và mỗi lần đổi sản phẩm TPBVSK. |
| FR-LIVE-001 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 191 | Checklist trước khi lên sóng: |
| FR-LIVE-002 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 197 | Teleprompter cuộn theo giọng nói. Partial result từ ASR được đưa vào bộ căn chỉnh (BR-006). Khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình). |
| AC-LIVE-002 | AC |  |  | 4.8 Live Mode (LIVE) | 198 | Given kịch bản 20 câu, phòng yên tĩnh (<45 dBA); When đọc tuần tự; Then ≥90% câu được cuộn đúng và không cuộn vượt quá 1 câu. |
| FR-LIVE-003 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 199 | Smart Pause: dừng cuộn khi ≥3 giây không có token khớp kịch bản, kể cả khi vẫn có tiếng nói (người bán đang trả lời bình luận). Khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục. |
| FR-LIVE-004 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 200 | Fallback: |
| FR-LIVE-005 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 205 | Guardian: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ. Cảnh báo trong ≤300ms từ lúc nhận partial (NFR-PERF-001). Cùng một mục không báo lặp trong 10 giây. |
| FR-LIVE-006 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 206 | Cảnh báo theo mức: |
| AC-LIVE-006 | AC |  |  | 4.8 Live Mode (LIVE) | 210 | Given đang live; When người nói "trị dứt điểm"; Then trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung và banner hiện gợi ý thay thế. |
| FR-LIVE-007 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 211 | Nhắc câu bắt buộc. Điều kiện kích hoạt: đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc, mà ASR chưa ghi nhận câu đó (khớp ≥80% âm tiết) trong 15 phút gần nhất. Khi đó hiện thẻ xanh dương "Nhắc: hãy n |
| FR-LIVE-008 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 212 | Đồng hồ đạo diễn: thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp. |
| FR-LIVE-009 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 213 | Đến mốc timeline: banner lớn, âm "Ting" tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung. Người dùng bấm "Xong"/"Bỏ qua"; kết quả được ghi lại cho Execution Rate. |
| FR-LIVE-010 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 214 | Panic buttons: 3 nút cạnh màn hình, nội dung theo loại phiên. Pro được tự soạn; nội dung panic PHẢI đã qua tiền kiểm. |
| FR-LIVE-011 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 217 | Đóng popup panic thì quay lại đúng câu đang đọc; bộ căn chỉnh tiếp tục từ vị trí đó. |
| FR-LIVE-012 | FR | NÊN | MVP | 4.8 Live Mode (LIVE) | 218 | Điều khiển rảnh tay qua phím media của tai nghe/remote BT (play/pause → tạm dừng/tiếp tục; next/prev → tiến/lùi câu) và phím âm lượng khi bật tùy chọn. |
| AC-LIVE-012 | AC |  |  | 4.8 Live Mode (LIVE) | 219 | Given remote BT đã ghép; When bấm Next; Then cuộn tiến 1 câu trong ≤200ms. |
| FR-LIVE-013 | FR | CÓ THỂ | P2 | 4.8 Live Mode (LIVE) | 220 | Lệnh giọng nói có từ đánh thức riêng ("Trợ lý ơi, tiếp"), chỉ với engine offline. |
| FR-LIVE-014 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 221 | Xử lý gián đoạn: cuộc gọi đến, mất audio focus, rút/cắm tai nghe, hoặc micro bị app khác chiếm. |
| FR-LIVE-015 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 225 | Checkpoint mỗi 5 giây (vị trí câu, thời gian, bộ đếm vi phạm) vào SQLite. Mở lại sau crash thì đề nghị "Tiếp tục phiên". |
| FR-LIVE-016 | FR | PHẢI | MVP | 4.8 Live Mode (LIVE) | 226 | Giữ màn hình sáng (`FLAG_KEEP_SCREEN_ON`). FGS loại microphone khởi chạy lúc người dùng bấm Bắt đầu. |
| FR-LIVE-017 | FR | NÊN | MVP/P2 | 4.8 Live Mode (LIVE) | 227 | Rehearsal mode, chấm điểm theo: bám kịch bản (%), số vi phạm, tốc độ nói (âm tiết/phút), độ phủ câu bắt buộc. |
| FR-RPT-001 | FR | PHẢI | MVP | 4.9 Báo cáo sau live (RPT) | 230 | Báo cáo gồm: |
| FR-RPT-002 | FR | NÊN | P2 | 4.9 Báo cáo sau live (RPT) | 237 | Gợi ý cải thiện bằng AI. Chỉ gửi thống kê ẩn danh; không gửi transcript trừ khi người dùng bật. |
| FR-RPT-003 | FR | NÊN | MVP | 4.9 Báo cáo sau live (RPT) | 238 | Lịch sử phiên và xu hướng vi phạm qua các phiên. |
| FR-DICT-001 | FR | PHẢI | MVP | 4.10 Từ điển (DICT) | 241 | Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền. |
| FR-DICT-002 | FR | PHẢI | MVP | 4.10 Từ điển (DICT) | 242 | Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp. |
| FR-DICT-003 | FR | NÊN | P2 | 4.10 Từ điển (DICT) | 243 | Người dùng báo cáo từ cấm mới (cụm từ, nền tảng, bằng chứng tùy chọn) → hàng đợi kiểm duyệt. |
| FR-PAY-001 | FR | PHẢI | MVP | 4.11 Thanh toán (PAY) | 246 | Google Play Billing cho gói Pro tháng/năm; xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN). |
| FR-PAY-002 | FR | PHẢI | MVP | 4.11 Thanh toán (PAY) | 247 | Entitlement được cache offline tối đa 7 ngày; quá hạn thì về Free nhưng không gián đoạn phiên đang live. |
| FR-PAY-003 | FR | Won't | OUT | 4.11 Thanh toán (PAY) | 248 | Không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app. |
| FR-SET-001 | FR | PHẢI | MVP | 4.12 Cài đặt (SET) | 251 | Cỡ chữ 24–64sp (bước 4); hướng ngang/dọc/tự động; lật gương (mirror) cho kính teleprompter; độ sáng riêng trong Live. |
| FR-SET-002 | FR | PHẢI | MVP | 4.12 Cài đặt (SET) | 252 | Chế độ riêng tư, mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ). |
| FR-SET-003 | FR | NÊN | P2 | 4.12 Cài đặt (SET) | 253 | Giao diện tiếng Anh. MVP chỉ có tiếng Việt nhưng mọi chuỗi PHẢI đặt trong file tài nguyên. |
| FR-ADM-001 | FR | PHẢI | MVP | 4.13 Quản trị (ADM) | 256 | Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published. |
| FR-ADM-002 | FR | PHẢI | MVP | 4.13 Quản trị (ADM) | 257 | Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục. |
| S01 | S |  |  | 5.1 Danh sách màn hình | 266 | Onboarding (3 bước + chọn ngành) |
| S02 | S |  |  | 5.1 Danh sách màn hình | 267 | Đăng nhập |
| S03 | S |  |  | 5.1 Danh sách màn hình | 268 | Danh sách phiên |
| S04 | S |  |  | 5.1 Danh sách màn hình | 269 | Tạo/sửa phiên |
| S05 | S |  |  | 5.1 Danh sách màn hình | 270 | Sản phẩm |
| S06 | S |  |  | 5.1 Danh sách màn hình | 271 | Tạo kịch bản AI |
| S07 | S |  |  | 5.1 Danh sách màn hình | 272 | Biên tập kịch bản + tiền kiểm |
| S08 | S |  |  | 5.1 Danh sách màn hình | 273 | Timeline |
| S09 | S |  |  | 5.1 Danh sách màn hình | 274 | Checklist trước khi live |
| S10 | S |  |  | 5.1 Danh sách màn hình | 275 | Live Mode |
| S11 | S |  |  | 5.1 Danh sách màn hình | 276 | Báo cáo |
| S12 | S |  |  | 5.1 Danh sách màn hình | 277 | Cài đặt/Quyền riêng tư |
| S13 | S |  |  | 5.1 Danh sách màn hình | 278 | Nâng cấp Pro |
| S14 | S |  |  | 5.1 Danh sách màn hình | 279 | Rehearsal |
| BR-001 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 371 | Luật hiệu lực = (platform ∈ {phiên, all}) ∧ (category ∈ {phiên, all}) ∧ (session_types null hoặc chứa loại phiên) ∧ chưa bị gỡ ở `dict_version` hiện tại. Trùng cụm thì lấy severity cao nhất. |
| BR-002 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 372 | Loại phiên: |
| BR-003 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 381 | Quota: |
| BR-004 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 392 | Không lưu âm thanh dưới mọi hình thức. Không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b). |
| BR-005 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 393 | Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật." |
| BR-006 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 394 | Chuẩn hóa & so khớp (thay Levenshtein 75% của PRD): |
| BR-007 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 399 | Kiểm soát báo động giả: |
| BR-008 | BR |  |  | 7.3 Quy tắc nghiệp vụ | 404 | Câu bắt buộc TPBVSK: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (NĐ 15/2018 Điều 27 khoản 3).\[17\] |
| NFR-PERF-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 411 | Từ partial result đến cảnh báo từ cấm ≤300ms (p95) · Log thời điểm trên 5 thiết bị tham chiếu |
| NFR-PERF-002 | NFR |  |  | 8. Yêu cầu phi chức năng | 412 | Từ khớp hết câu đến cuộn xong ≤500ms (p95) · Như trên |
| NFR-PERF-003 | NFR |  |  | 8. Yêu cầu phi chức năng | 413 | Khởi động nguội ≤3 giây; tải model ASR ≤5 giây · Benchmark |
| NFR-REL-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 414 | Phiên 120 phút: 0 crash, ASR không hoạt động ≤1% thời gian · 3 lần × 5 thiết bị |
| NFR-REL-002 | NFR |  |  | 8. Yêu cầu phi chức năng | 415 | ASR tự phục hồi ≤2 giây sau lỗi/ngắt · Kiểm thử chèn lỗi |
| NFR-BAT-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 416 | Tiêu hao ≤20% pin/60 phút ở độ sáng 50% (mục tiêu, kiểm chứng ở POC) · Battery Historian |
| NFR-THERM-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 417 | Khi `THERMAL_STATUS_SEVERE` trở lên: giảm hiệu ứng, gợi ý cắm sạc/tháo ốp · `PowerManager` thermal API |
| NFR-OEM-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 418 | Hướng dẫn tắt tối ưu pin/tự khởi chạy cho Xiaomi, Samsung, Oppo, Vivo; kiểm tra `isIgnoringBatteryOptimizations` · Checklist S09 |
| NFR-ACC-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 419 | Guardian: recall ≥85%, precision ≥90% trên bộ 200 câu ghi âm (Bắc–Trung–Nam, 2 mức ồn) · Bộ test chuẩn |
| NFR-SEC-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 420 | Không có secret trong APK; quét secret trong CI · CI |
| NFR-SEC-002 | NFR |  |  | 8. Yêu cầu phi chức năng | 421 | RLS cho mọi bảng người dùng (`user_id = auth.uid()`); từ điển chỉ admin ghi · Test policy |
| NFR-SEC-003 | NFR |  |  | 8. Yêu cầu phi chức năng | 422 | Edge Function giới hạn 10 req/phút/user; xác minh JWT · Kiểm thử tải |
| NFR-PRIV-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 423 | Tuân thủ PDPL 91/2025 và NĐ 356/2025: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu · Review pháp lý |
| NFR-PRIV-002 | NFR |  |  | 8. Yêu cầu phi chức năng | 424 | Không tạo voiceprint hay định danh người nói · Review code |
| NFR-USE-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 425 | Người mới từ cài đặt đến Live Mode diễn tập ≤5 phút với mẫu có sẵn · Test 5 người dùng |
| NFR-A11Y-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 426 | Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây · Kiểm tra |
| NFR-MAINT-001 | NFR |  |  | 8. Yêu cầu phi chức năng | 427 | Từ điển, prompt tách khỏi code, có phiên bản; ASR qua interface; logic so khớp là module dùng lại được cho iOS; 100% chuỗi trong tài nguyên · Review kiến trúc |
