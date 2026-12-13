# ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS) — TRỢ LÝ ĐẠO DIỄN LIVESTREAM (Livestream Director) v1.0

Ứng dụng này làm được và có thể thiết kế tốt hơn PRD, nhưng phải sửa bốn giả định cốt lõi trước khi viết code. Thứ nhất, thu ngân bằng VietQR bên trong app cho gói thuê bao số sẽ vi phạm chính sách Google Play tại Việt Nam. Thứ hai, mục tiêu "dưới 50đ/kịch bản" không đạt với model Flash hiện hành. Thứ ba, `SpeechRecognizer` nghe liên tục 90–120 phút chưa đủ tin cậy, nên phải có lớp trừu tượng ASR và phương án sherpa-onnx. Thứ tư, khung pháp lý đã thay đổi lớn trong năm 2026 (Luật TMĐT 122/2025, Luật Quảng cáo sửa đổi 75/2025, Luật BVDLCN 91/2025). Vì vậy sản phẩm nên chuyển từ "chặn từ cấm" sang "trợ lý tuân thủ", tức là vừa chặn từ cấm vừa nhắc câu bắt buộc phải nói.

## TL;DR
- **Sửa ba điểm và cắt gọn MVP.** Thanh toán trong app chỉ qua Google Play Billing. Trang Google Play Help "Learn about Google Play and alternative billing systems" chỉ liệt kê "European Economic Area (EEA) countries, Australia, Brazil, India, Indonesia, Japan, South Africa, South Korea, United States, United Kingdom" là nơi được dùng hệ thống thanh toán thay thế; Việt Nam không có trong danh sách. ASR được trừu tượng hóa với hai ứng viên là Android `SpeechRecognizer` và sherpa-onnx (zipformer tiếng Việt, offline), chọn bằng POC ở tuần 1–2. Từ điển được tổ chức theo nền tảng × ngành hàng × loại phiên × mức độ, có phiên bản và có "câu bắt buộc". MVP thực tế cho đội 2 người làm 2–3 giờ/ngày là khoảng 14–16 tuần đến public launch, không phải 10 tuần.
- **Tuân thủ là giá trị lõi.** TikTok Shop VN đã thay hệ thống Điểm vi phạm bằng AHR/CHR (thang 0–1.000) từ tháng 7/2026. Shopee Live áp dụng Điểm Quản Lý Nội Dung từ 15/10/2025, và "giao dịch ngoài" bị ngừng livestream ngay. Luật TMĐT 122/2025/QH15 có hiệu lực từ 01/7/2026. NĐ 15/2018 bắt buộc câu khuyến cáo cho thực phẩm bảo vệ sức khỏe.
- **Chi phí và quyền riêng tư.** Một kịch bản AI ước tính tốn khoảng 170–880đ tùy model, nên nâng ngân sách lên ≤1.000đ/kịch bản và đặt quota theo gói. Mặc định không lưu âm thanh, chỉ lưu thống kê vi phạm. Giọng nói có thể là dữ liệu sinh trắc học nhạy cảm theo Luật BVDLCN 2025 và NĐ 356/2025.

---

## 1. Giới thiệu

### 1.1 Mục đích & phạm vi
Tài liệu đặc tả yêu cầu phần mềm cho ứng dụng Android "Trợ lý Đạo diễn Livestream", là đầu vào chính thức cho agent làm SAD → SDD → Coding. Cấu trúc theo ISO/IEC/IEEE 29148:2018 (tham chiếu IEEE 830).

Ứng dụng chạy trên một thiết bị Android thứ hai (điện thoại phụ hoặc máy tính bảng) đặt cạnh camera chính. Ứng dụng KHÔNG phát livestream và KHÔNG can thiệp vào app TikTok/Shopee/Facebook.

Ứng dụng hỗ trợ 3 giai đoạn:
- **Pre-Live:** kịch bản AI, tiền kiểm, timeline.
- **Live:** teleprompter theo giọng nói, guardian từ cấm, nhắc câu bắt buộc, đồng hồ đạo diễn, panic buttons.
- **Post-Live:** báo cáo.

Kiến trúc offline-first: backend Supabase (Auth, Postgres, Edge Functions); gọi AI chỉ qua Edge Function; xử lý giọng nói hoàn toàn trên thiết bị.

### 1.2 Quy ước & thuật ngữ
- **Mức bắt buộc theo MoSCoW:** **PHẢI** = Must, **NÊN** = Should, **CÓ THỂ** = Could; Won't = ngoài phạm vi.
- **Tiền tố mã:** FR-ACC, FR-SES, FR-PRD, FR-AI, FR-PRE, FR-TPL, FR-TML, FR-LIVE, FR-RPT, FR-DICT, FR-PAY, FR-SET, FR-ADM; NFR-xxx; BR-xxx (quy tắc nghiệp vụ); AC-xxx (tiêu chí nghiệm thu); BG-x (mục tiêu kinh doanh).
- **Phát hành:** **MVP / P2 (Phase 2) / P3 (Phase 3)**.
- **Thuật ngữ:**

| Thuật ngữ | Nghĩa |
|---|---|
| ASR | Nhận dạng giọng nói; partial = kết quả tạm, final = chốt câu |
| Guardian | Bộ giám sát từ cấm |
| Severity | 1 = Lưu ý, 2 = Cảnh báo, 3 = Nghiêm trọng |
| AHR/CHR | Account/Creator Health Rating của TikTok Shop |
| TPBVSK | Thực phẩm bảo vệ sức khỏe |
| PDPL | Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 |

### 1.3 Tài liệu tham chiếu (đã kiểm tra đến 12/2026)
- **R1.** Luật TMĐT 122/2025/QH15 (hiệu lực 01/7/2026); NĐ 248/2026/NĐ-CP thay NĐ 52/2013 và 85/2021.\[1\]
- **R2.** Luật Quảng cáo sửa đổi 75/2025/QH15 (hiệu lực 01/01/2026, Điều 15a); NĐ 342/2025/NĐ-CP (hiệu lực 15/02/2026).\[2\]\[3\]
- **R3.** NĐ 15/2018/NĐ-CP (Điều 26–27); PDPL 91/2025/QH15 và NĐ 356/2025/NĐ-CP (hiệu lực 01/01/2026).\[4\]\[5\]
- **R4.** TikTok Shop VN Academy: Misleading Content (10/10/2026); Misleading Claims Health & Beauty (14/09/2026); CHR (19/10/2026); AHR (23/09/2026); Quy chế Livestream.\[6\]\[7\]\[8\]\[9\]\[10\] Shopee VN: "Các hành vi vi phạm Shopee Live và hình thức phạt tương ứng"; Chính sách Giao dịch ngoài.
- **R5.** Meta thông báo ngừng Live Shopping trên Facebook (Search Engine Land và CNN Philippines dẫn lại): "Beginning on October 1, 2022, you will no longer be able to host any new or scheduled Live Shopping events on Facebook… you won't be able to create product playlists or tag products in your Facebook Live videos." Graph API `live_comments`. Android Developers (FGS Android 14); Google Play Payments/Alternative billing/FGS declaration; tài liệu sherpa-onnx.

---

## 2. Mô tả tổng quan

### 2.1 Mục tiêu kinh doanh & KPI
| Mã | Mục tiêu | KPI (đo trong 90 ngày sau launch) |
|---|---|---|
| BG-1 | Giảm vi phạm ngôn từ khi live | Mỗi người dùng giảm ≥40% số lần vi phạm/giờ giữa phiên thứ 1 và phiên thứ 5 |
| BG-2 | Giảm "bí từ", giữ nhịp | ≥60% phiên có tỷ lệ hoàn thành mốc Timeline ≥70% |
| BG-3 | Chuẩn bị kịch bản nhanh | Thời gian từ tạo phiên đến kịch bản sẵn sàng ≤10 phút (trung vị) |
| BG-4 | Kích hoạt & giữ chân | ≥30% người dùng beta đi hết luồng tạo kịch bản → live → báo cáo; còn hoạt động sau 4 tuần ≥25% |
| BG-5 | Doanh thu bền vững | Chuyển đổi Free→Pro ≥3%; chi phí AI ≤10% doanh thu Pro |

### 2.2 Personas & môi trường
**Personas:**

| Persona | Loại phiên | Nền tảng |
|---|---|---|
| P1 Chủ shop truyền thống 35–50 tuổi | Bán hàng, xả kho | Facebook, TikTok |
| P2 KOC nhỏ 20–30 tuổi | Review, bán hàng | TikTok, Shopee |
| P3 Người bán solo TPBVSK, mẹ & bé | Tư vấn, bán hàng | — |
| P4 Chuyên gia xây thương hiệu cá nhân | Chia sẻ kiến thức, co-host | — |

**Môi trường:**
- Android 9 (API 28) trở lên; khuyến nghị Android 12+ (API 31) để dùng `createOnDeviceSpeechRecognizer`.\[11\]
- RAM ≥4GB; ≥500MB trống cho model ASR offline.
- Thiết bị tham chiếu kiểm thử, ít nhất 5 máy: Samsung A-series, Xiaomi/Redmi, Oppo, Vivo, một máy tính bảng.

### 2.3 Ràng buộc thiết kế
- **C-1.** Không nhúng API key AI trong APK; mọi lời gọi AI đi qua Supabase Edge Function.
- **C-2.** Thanh toán nội dung số trong app chỉ dùng Google Play Billing (§9.3).
- **C-3.** Dịch vụ micro chỉ được khởi chạy khi app đang ở tiền cảnh. Android ghi rõ: "you cannot create a microphone foreground service while your app is in the background".\[12\]\[13\]
- **C-4.** Không đọc dữ liệu từ app TikTok/Shopee/Facebook trên cùng thiết bị.

### 2.4 Giả định & phụ thuộc
- **A-1.** Cấu trúc SRS theo ISO/IEC/IEEE 29148:2018.
- **A-2.** MVP chỉ làm Android; iOS để ở P2.
- **A-3.** "Các dạng live chia sẻ" gồm: chia sẻ kiến thức, review, talkshow/tư vấn, thương hiệu cá nhân, đấu giá/xả kho, co-host.
- **A-4.** Người dùng mục tiêu: người bán solo, KOC nhỏ, chủ shop truyền thống tại Việt Nam.
- **A-5.** Từ điển từ cấm là "khuyến nghị an toàn" do đội ngũ biên soạn từ chính sách công khai, KHÔNG phải danh sách chính thức của sàn. Không sàn nào công bố danh sách từ khóa kiểm duyệt giọng nói.
- **A-6.** Tỷ giá dùng trong tính toán: 1 USD ≈ 26.000đ (giả định).

### 2.5 Rủi ro chính
| Mã | Rủi ro | Mức | Giảm thiểu |
|---|---|---|---|
| RK-1 | ASR tiếng Việt kém trong phòng ồn hoặc với giọng địa phương | Cao | Lớp trừu tượng ASR, POC 2 engine, fallback WPM |
| RK-2 | Sàn thay đổi chính sách | Cao | Từ điển có phiên bản, cập nhật từ server |
| RK-3 | Báo động giả gây phân tâm | Trung bình | 3 mức độ, ngưỡng riêng cho cụm ngắn (BR-007) |
| RK-4 | OEM diệt tiến trình (Xiaomi/Oppo/Vivo) | Trung bình | FGS microphone, màn hình luôn sáng, hướng dẫn tắt tối ưu pin |
| RK-5 | Vi phạm chính sách Play về thanh toán/FGS | Cao | §9.3, khai báo FGS kèm video |
| RK-6 | Người dùng tin app "đảm bảo không vi phạm" | Trung bình | Tuyên bố miễn trừ; dùng ngôn ngữ "hỗ trợ", không "cam kết" |

---

## 3. Phân tích PRD & cải tiến

**Điểm mạnh giữ lại:**
- Bài toán rõ ràng.
- Chia 3 giai đoạn Pre/Live/Post.
- Nền Pure Black chống hắt sáng.
- Cấu trúc 4 Block kịch bản.
- Panic buttons.
- Offline khi live.
- Từ điển đồng bộ về SQLite.

**Vấn đề và cách khắc phục:**

| # | Vấn đề trong PRD | Đánh giá | Cách khắc phục trong SRS |
|---|---|---|---|
| G1 | VietQR (PayOS/SePay) song song với Play Billing | Vi phạm. Google Play Help (answer/11174377) chỉ cho phép thanh toán thay thế ở EEA, Úc, Brazil, Ấn Độ, Indonesia, Nhật, Nam Phi, Hàn Quốc, Mỹ, Anh; không có Việt Nam | FR-PAY-001: chỉ Play Billing trong app. Bán qua web chỉ được truyền thông ngoài app (P2, cần rà soát pháp lý) |
| G2 | "Tắt STREAM_SYSTEM để triệt tiêu beep" | Lỗi thời. Một câu trả lời trên StackOverflow ("Continues Speech Recognition beep sound after Google Search update") ghi: "In the update they switched the output of the 'beep' to the media stream. So you'll need to mute the AudioManager.STREAM_MUSIC". Nhưng tắt `STREAM_MUSIC` thì cũng tắt luôn âm "Ting" của app | Ưu tiên engine không phát beep (sherpa-onnx đọc `AudioRecord` trực tiếp). Nếu dùng `SpeechRecognizer`: tắt tiếng media trong phiên, cảnh báo bằng rung hoặc `STREAM_ALARM`, PHẢI khôi phục âm lượng khi thoát (FR-LIVE-014). Cần POC trên từng OEM |
| G3 | `SpeechRecognizer` nghe liên tục | Rủi ro cao. README speech_to_text 7.5.0 (pub.dev) ghi: "Android speech recognition has a very short timeout when the speaker pauses… none have had a pause longer than 5 seconds. Unfortunately there appears to be no way to change that behaviour." | Lớp `AsrEngine` + vòng tự khởi động lại; ứng viên chính là sherpa-onnx streaming/VAD\[14\] |
| G4 | "Gói offline tiếng Việt của Android" | Chưa xác minh được tiếng Việt on-device trên mọi máy\[11\] | FR-LIVE-002 kiểm tra `isOnDeviceRecognitionAvailable` lúc chạy; không có thì chuyển engine |
| G5 | Levenshtein ký tự ngưỡng 75% | Không phù hợp cho cụm ngắn: 75% ở 4 ký tự = cho phép sai 1 ký tự → báo nhầm. Bỏ dấu gây trùng ("trị"/"trí") | BR-006/BR-007: so khớp theo âm tiết, cửa sổ trượt, căn chỉnh token; ngưỡng theo độ dài |
| G6 | "Gemini 2.5 Flash, dưới 50đ/phiên" | Theo bảng giá tổng hợp (nguồn thứ cấp), 2.5 Flash đã deprecated và chuyển hướng sang model khác từ 01/12/2026; chi phí thực tế cao hơn 50đ\[15\]\[16\] | Model cấu hình ở server; ngân sách ≤1.000đ/kịch bản (§10.3) |
| G7 | Roadmap 10 tuần mâu thuẫn với ước lượng 8–12 tuần; dòng "Supabase" lặp 2 lần | Không nhất quán, lạc quan; lỗi biên tập | §11: beta tuần 10–12, launch tuần 14–16; đã gộp dòng lặp |
| G9 | Thiếu bảo mật/quyền riêng tư | Thiếu nghiêm trọng (micro, transcript) | NFR-SEC, NFR-PRIV, FR-ACC-003, chế độ riêng tư |
| G10 | Chỉ có mô hình "bán hàng" | Không phục vụ live chia sẻ | Bảng `session_types` (BR-002) |
| G11 | Gói Free chỉ có 50 từ cấm | Đặt tính năng an toàn sau tường phí gây rủi ro uy tín | Free có đủ mục severity 3; Pro có bộ chuyên sâu theo ngành (BR-003) |
| G12 | `banned_words` không có phiên bản, thiếu câu bắt buộc | Không cập nhật delta được | `dict_versions`, `mandatory_phrases` (§7) |
| G13 | "Bắt >85% từ cấm" chưa định nghĩa cách đo | Không kiểm thử được | NFR-ACC-001: bộ ghi âm chuẩn 200 câu, đo recall và precision |

---

## 4. Yêu cầu chức năng

### 4.1 Tài khoản & gói (ACC)
- **FR-ACC-001** (PHẢI, MVP) Đăng nhập bằng email OTP hoặc Google qua Supabase Auth. Live Mode PHẢI dùng được khi offline với các phiên đã tải về.
  - **AC-ACC-001:** Given đã đăng nhập và đã tải phiên; When tắt mạng và mở Live Mode; Then phiên chạy đầy đủ teleprompter và guardian.
- **FR-ACC-002** (PHẢI, MVP) Xóa tài khoản và toàn bộ dữ liệu ngay trong app; dữ liệu server bị xóa trong ≤30 ngày.
  - **AC-ACC-002:** Given tài khoản có 3 phiên; When chọn "Xóa tài khoản" và xác nhận; Then dữ liệu cục bộ bị xóa ngay và API trả về 0 bản ghi của user sau tác vụ xóa.
- **FR-ACC-003** (PHẢI, MVP) Màn hình đồng ý riêng, không gộp với điều khoản chung. Người dùng PHẢI rút lại được từng mục. Các mục:
  - (a) Xử lý giọng nói trên thiết bị.
  - (b) Lưu transcript (mặc định TẮT).
  - (c) Telemetry ẩn danh (mặc định TẮT).

### 4.2 Phiên live & loại phiên (SES)
- **FR-SES-001** (PHẢI, MVP) Tạo phiên. Hệ thống PHẢI nạp từ điển theo nền tảng × ngành × loại phiên (BR-001). Đầu vào:
  - Tên phiên.
  - Nền tảng {tiktok, shopee, facebook, khac}.
  - Loại phiên (BR-002).
  - Ngành hàng (1..n).
  - Thời lượng {30, 60, 90, 120, tùy chỉnh 10–240 phút}.
  - **AC-SES-001:** Given chọn TikTok + TPBVSK + Bán hàng; When lưu phiên; Then luật hiệu lực gồm các mục platform ∈ {tiktok, all} và category ∈ {tpbvsk, all}, và có ≥1 câu bắt buộc TPBVSK.
- **FR-SES-002** (PHẢI, MVP) Mỗi loại phiên PHẢI quy định cấu trúc block mặc định, khung timeline, bộ panic buttons và bộ luật bổ sung.
  - MVP gồm 3 loại: Bán hàng, Review, Chia sẻ kiến thức.
  - P2 thêm: Talkshow/tư vấn, Đấu giá/xả kho, Co-host.
- **FR-SES-003** (NÊN, MVP) Nhân bản phiên cũ thành phiên mới.

### 4.3 Sản phẩm (PRD)
- **FR-PRD-001** (PHẢI, MVP) Trường dữ liệu: mã ghim (SP1..), tên, ngành, giá niêm yết, giá live, quà tặng, 2–3 USP, số lượng deal (tùy chọn), có giấy xác nhận quảng cáo (bool, bắt buộc với TPBVSK). Dưới 2 USP thì chặn lưu.
- **FR-PRD-002** (NÊN, P2) Dán link sản phẩm từ sàn để điền sẵn tên/giá. Chỉ đọc metadata công khai (OpenGraph); thất bại thì nhập tay; không scrape trái điều khoản của sàn.
- **FR-PRD-003** (CÓ THỂ, P3) Chụp ảnh bao bì → OCR on-device → gợi ý tên/công dụng đã công bố.

### 4.4 AI tạo kịch bản (AI)
- **FR-AI-001** (PHẢI, MVP) Client gửi {session, products, tone, session_type} tới Edge Function `generate-script`. Edge Function kiểm tra JWT và quota, gọi model, trả JSON theo schema (Phụ lục C).
  - **AC-AI-001:** Given còn quota; When bấm "Tạo kịch bản AI"; Then trong ≤30 giây (p90) hiển thị kịch bản đủ các block bắt buộc của loại phiên.
- **FR-AI-002** (PHẢI, MVP) Dùng chế độ structured output/JSON schema của model và validate lại phía server. Sai schema thì thử lại tối đa 1 lần; vẫn lỗi thì trả `AI_SCHEMA_ERROR` và không trừ quota.
- **FR-AI-003** (PHẢI, MVP) Server chạy bộ lọc từ điển (cùng engine BR-006) lên đầu ra, tự thay mục severity 3 bằng gợi ý thay thế và gắn cờ `auto_replaced`. Prompt PHẢI yêu cầu chèn câu bắt buộc theo ngành.
- **FR-AI-004** (PHẢI, MVP) Edge Function ghi `usage_quotas` nguyên tử. Free: 3 kịch bản/tuần (reset 00:00 thứ Hai, giờ VN). Pro: tối đa 100/tháng (BR-003).
- **FR-AI-005** (NÊN, MVP) Tạo lại một block; mỗi lần tính 0,25 lượt quota.

### 4.5 Bộ lọc tiền kiểm (PRE)
- **FR-PRE-001** (PHẢI, MVP) Quét trên thiết bị mỗi khi AI trả kết quả và khi người dùng sửa văn bản (debounce 300ms). Engine dùng chung với Guardian (BR-006).
- **FR-PRE-002** (PHẢI, MVP) Đánh dấu theo mức độ. Chạm vào chỗ đánh dấu thì hiện popover gồm lý do, nguồn chính sách, gợi ý thay thế và nút thay 1 chạm.
  - Severity 1: gạch chân xám-vàng.
  - Severity 2: nền vàng `#FBBF24`.
  - Severity 3: nền đỏ `#DC2626`.
  - **AC-PRE-002:** Given kịch bản chứa "cam kết khỏi 100%"; When quét; Then cụm bị đánh dấu severity 3, và khi bấm thay 1 chạm thì đổi thành "hỗ trợ cải thiện, hiệu quả tùy cơ địa".
- **FR-PRE-003** (PHẢI, MVP) Nếu ngành của phiên yêu cầu câu bắt buộc (vd TPBVSK) mà kịch bản không có thì cảnh báo và hiện nút "Chèn vào Block".
- **FR-PRE-004** (PHẢI, MVP) Bấm "Bắt đầu Live" khi còn mục severity 3 hoặc thiếu câu bắt buộc thì hiện hộp xác nhận; cho phép override và ghi log.

### 4.6 Template (TPL)
- **FR-TPL-001** (PHẢI, MVP) Lưu/sửa/xóa kịch bản; sửa nội dung từng block.
- **FR-TPL-002** (PHẢI, MVP) Kéo thả để đổi thứ tự block sản phẩm.
- **FR-TPL-003** (PHẢI, MVP) Thư viện mẫu có sẵn: ≥2 mẫu cho mỗi loại phiên MVP (chế độ người mới).

### 4.7 Timeline đạo diễn (TML)
- **FR-TML-001** (PHẢI, MVP) Mốc gồm: {thời điểm mm:ss, loại hành động, nội dung, sản phẩm liên quan, âm báo bật/tắt}.
- **FR-TML-002** (PHẢI, MVP) Khung mẫu 30/60/90/120 phút cho từng loại phiên, áp dụng 1 chạm, tự co giãn theo thời lượng.
- **FR-TML-003** (PHẢI, MVP) Mốc lặp mỗi N phút, dùng cho nhắc câu bắt buộc. Mặc định với TPBVSK: mỗi 15 phút và mỗi lần đổi sản phẩm TPBVSK.

### 4.8 Live Mode (LIVE)
- **FR-LIVE-001** (PHẢI, MVP) Checklist trước khi lên sóng:
  - Quyền micro.
  - Test micro 5 giây (đo mức tín hiệu).
  - Pin ≥30% hoặc đang sạc.
  - Gợi ý bật Không làm phiền.
  - Từ điển đã đồng bộ (hiển thị phiên bản).
- **FR-LIVE-002** (PHẢI, MVP) Teleprompter cuộn theo giọng nói. Partial result từ ASR được đưa vào bộ căn chỉnh (BR-006). Khi con trỏ khớp vượt hết câu hiện tại thì câu kế tiếp cuộn lên vùng đọc (1/3 trên màn hình).
  - **AC-LIVE-002:** Given kịch bản 20 câu, phòng yên tĩnh (<45 dBA); When đọc tuần tự; Then ≥90% câu được cuộn đúng và không cuộn vượt quá 1 câu.
- **FR-LIVE-003** (PHẢI, MVP) Smart Pause: dừng cuộn khi ≥3 giây không có token khớp kịch bản, kể cả khi vẫn có tiếng nói (người bán đang trả lời bình luận). Khớp lại ≥3 âm tiết liên tiếp trong cửa sổ 2 câu kế tiếp thì tự tiếp tục.
- **FR-LIVE-004** (PHẢI, MVP) Fallback:
  - Cuộn đều theo WPM (80–200).
  - Chạm nửa trên/dưới màn hình để lùi/tiến một câu.
  - Chạm giữ để tạm dừng.
  - Tự đề xuất fallback khi ASR lỗi ≥3 lần trong 60 giây.
- **FR-LIVE-005** (PHẢI, MVP) Guardian: tra từng partial/final qua chỉ mục trie theo âm tiết trong bộ nhớ. Cảnh báo trong ≤300ms từ lúc nhận partial (NFR-PERF-001). Cùng một mục không báo lặp trong 10 giây.
- **FR-LIVE-006** (PHẢI, MVP) Cảnh báo theo mức:
  - Severity 1: chỉ ghi vào báo cáo.
  - Severity 2: banner vàng 3 giây, không rung.
  - Severity 3: viền đỏ `#DC2626` nhấp nháy 3 giây (≤3 lần/giây), rung 200ms, banner "Đã nói: … → Hãy nói: …" giữ 5 giây.
  - **AC-LIVE-006:** Given đang live; When người nói "trị dứt điểm"; Then trong ≤300ms (p95) viền đỏ nhấp nháy, máy rung và banner hiện gợi ý thay thế.
- **FR-LIVE-007** (PHẢI, MVP) Nhắc câu bắt buộc. Điều kiện kích hoạt: đến mốc lặp, hoặc khi đổi sang sản phẩm thuộc ngành có câu bắt buộc, mà ASR chưa ghi nhận câu đó (khớp ≥80% âm tiết) trong 15 phút gần nhất. Khi đó hiện thẻ xanh dương "Nhắc: hãy nói …"; nói đủ thì đánh dấu ✓.
- **FR-LIVE-008** (PHẢI, MVP) Đồng hồ đạo diễn: thời gian đã trôi qua, thời gian còn lại, mốc kế tiếp.
- **FR-LIVE-009** (PHẢI, MVP) Đến mốc timeline: banner lớn, âm "Ting" tùy chọn (luồng alarm/notification, qua tai nghe BT nếu có) và rung. Người dùng bấm "Xong"/"Bỏ qua"; kết quả được ghi lại cho Execution Rate.
- **FR-LIVE-010** (PHẢI, MVP) Panic buttons: 3 nút cạnh màn hình, nội dung theo loại phiên. Pro được tự soạn; nội dung panic PHẢI đã qua tiền kiểm.
  - Bán hàng: [Phòng vắng] [Khách chê đắt] [Giữ chân người mới].
  - Chia sẻ: [Phòng vắng] [Câu hỏi khó] [Chuyển chủ đề].
- **FR-LIVE-011** (PHẢI, MVP) Đóng popup panic thì quay lại đúng câu đang đọc; bộ căn chỉnh tiếp tục từ vị trí đó.
- **FR-LIVE-012** (NÊN, MVP) Điều khiển rảnh tay qua phím media của tai nghe/remote BT (play/pause → tạm dừng/tiếp tục; next/prev → tiến/lùi câu) và phím âm lượng khi bật tùy chọn.
  - **AC-LIVE-012:** Given remote BT đã ghép; When bấm Next; Then cuộn tiến 1 câu trong ≤200ms.
- **FR-LIVE-013** (CÓ THỂ, P2) Lệnh giọng nói có từ đánh thức riêng ("Trợ lý ơi, tiếp"), chỉ với engine offline.
- **FR-LIVE-014** (PHẢI, MVP) Xử lý gián đoạn: cuộc gọi đến, mất audio focus, rút/cắm tai nghe, hoặc micro bị app khác chiếm.
  - Chuyển trạng thái `PAUSED_INTERRUPTED`; đồng hồ vẫn chạy; hiện banner "Mất micro".
  - Tự khởi động lại ASR trong ≤2 giây khi tài nguyên trở lại.
  - Khi rời phiên PHẢI khôi phục mọi âm lượng/chế độ âm thanh đã đổi.
- **FR-LIVE-015** (PHẢI, MVP) Checkpoint mỗi 5 giây (vị trí câu, thời gian, bộ đếm vi phạm) vào SQLite. Mở lại sau crash thì đề nghị "Tiếp tục phiên".
- **FR-LIVE-016** (PHẢI, MVP) Giữ màn hình sáng (`FLAG_KEEP_SCREEN_ON`). FGS loại microphone khởi chạy lúc người dùng bấm Bắt đầu.
- **FR-LIVE-017** (NÊN, P2; MVP có bản rút gọn không chấm điểm) Rehearsal mode, chấm điểm theo: bám kịch bản (%), số vi phạm, tốc độ nói (âm tiết/phút), độ phủ câu bắt buộc.

### 4.9 Báo cáo sau live (RPT)
- **FR-RPT-001** (PHẢI, MVP) Báo cáo gồm:
  - Thời lượng thực tế so với mục tiêu.
  - Tổng vi phạm theo mức.
  - Top 3 từ vi phạm kèm gợi ý thay thế.
  - Execution Rate = mốc "Xong" đúng hạn (±2 phút) / tổng mốc.
  - Số block được trình bày ≥80% số câu.
  - Độ phủ câu bắt buộc.
- **FR-RPT-002** (NÊN, P2) Gợi ý cải thiện bằng AI. Chỉ gửi thống kê ẩn danh; không gửi transcript trừ khi người dùng bật.
- **FR-RPT-003** (NÊN, MVP) Lịch sử phiên và xu hướng vi phạm qua các phiên.

### 4.10 Từ điển (DICT)
- **FR-DICT-001** (PHẢI, MVP) Đồng bộ delta theo `dict_version` khi khởi động và mỗi 24 giờ, kiểm tra checksum SHA-256. APK đóng gói sẵn bản từ điển nền.
- **FR-DICT-002** (PHẢI, MVP) Không đồng bộ khi đang `LIVE`; bản mới áp dụng từ phiên kế tiếp.
- **FR-DICT-003** (NÊN, P2) Người dùng báo cáo từ cấm mới (cụm từ, nền tảng, bằng chứng tùy chọn) → hàng đợi kiểm duyệt.

### 4.11 Thanh toán (PAY)
- **FR-PAY-001** (PHẢI, MVP) Google Play Billing cho gói Pro tháng/năm; xác minh phía server qua Edge Function và Real-time Developer Notifications (RTDN).
- **FR-PAY-002** (PHẢI, MVP) Entitlement được cache offline tối đa 7 ngày; quá hạn thì về Free nhưng không gián đoạn phiên đang live.
- **FR-PAY-003** (Won't trong app) Không có nút, link hay QR dẫn tới VietQR/PayOS/SePay trong app.

### 4.12 Cài đặt (SET)
- **FR-SET-001** (PHẢI, MVP) Cỡ chữ 24–64sp (bước 4); hướng ngang/dọc/tự động; lật gương (mirror) cho kính teleprompter; độ sáng riêng trong Live.
- **FR-SET-002** (PHẢI, MVP) Chế độ riêng tư, mặc định BẬT: không lưu âm thanh, không lưu transcript, chỉ lưu sự kiện vi phạm (từ khóa, thời điểm, mức độ).
- **FR-SET-003** (NÊN, P2) Giao diện tiếng Anh. MVP chỉ có tiếng Việt nhưng mọi chuỗi PHẢI đặt trong file tài nguyên.

### 4.13 Quản trị (ADM)
- **FR-ADM-001** (PHẢI, MVP) Admin (vai trò `admin`, Supabase Studio + RLS) CRUD mục từ điển và câu bắt buộc theo luồng draft → reviewed → published.
- **FR-ADM-002** (PHẢI, MVP) Phát hành bản từ điển mới thì tạo `dict_versions` kèm changelog và nguồn trích dẫn cho từng mục.

---

## 5. Màn hình & trạng thái

### 5.1 Danh sách màn hình
| Mã | Màn hình |
|---|---|
| S01 | Onboarding (3 bước + chọn ngành) |
| S02 | Đăng nhập |
| S03 | Danh sách phiên |
| S04 | Tạo/sửa phiên |
| S05 | Sản phẩm |
| S06 | Tạo kịch bản AI |
| S07 | Biên tập kịch bản + tiền kiểm |
| S08 | Timeline |
| S09 | Checklist trước khi live |
| S10 | Live Mode |
| S11 | Báo cáo |
| S12 | Cài đặt/Quyền riêng tư |
| S13 | Nâng cấp Pro |
| S14 | Rehearsal |

Luồng chính: S03 → S04 → S05 → S06 → S07 → S08 → S09 → S10 → S11.

### 5.2 Sơ đồ trạng thái phiên live
```mermaid
stateDiagram-v2
  [*] --> DRAFT
  DRAFT --> READY: kịch bản + tiền kiểm xong
  READY --> PRECHECK: Bắt đầu
  PRECHECK --> LIVE: checklist OK/override
  LIVE --> PAUSED_MANUAL: chạm/remote
  PAUSED_MANUAL --> LIVE
  LIVE --> PAUSED_INTERRUPTED: cuộc gọi/mất mic
  PAUSED_INTERRUPTED --> LIVE: ASR phục hồi
  LIVE --> FALLBACK: ASR lỗi ≥3/60s hoặc người dùng chọn
  FALLBACK --> LIVE
  LIVE --> ENDED: Kết thúc / hết quota Free (30')
  ENDED --> REPORTED: tạo báo cáo
  LIVE --> RECOVERABLE: crash
  RECOVERABLE --> LIVE: Tiếp tục
```

---

## 6. Giao diện ngoài
- **Màu (Pure Black):**

| Vai trò | Mã màu |
|---|---|
| Nền | `#000000` |
| Chữ | `#FFFFFF` |
| Nhấn | `#FBBF24` |
| Nguy hiểm | `#DC2626` |
| Thông tin | `#60A5FA` |
| Dòng đã đọc | `#6B7280` |

- **Font:** sans-serif đậm (vd Be Vietnam Pro, đủ dấu tiếng Việt).
- **Bố cục:**
  - Dòng tối đa khoảng 32 ký tự ở 48sp (màn hình ngang).
  - Vùng chạm tối thiểu 64dp trong Live.
  - Không có thành phần màu trắng diện tích lớn.
  - Panic buttons cố định cạnh phải (ngang) hoặc cạnh dưới (dọc).
- **Phần cứng:**
  - Micro tích hợp, hoặc micro cài áo có dây/BT; app PHẢI cho chọn nguồn vào.
  - Rung.
  - Remote/tai nghe BT dạng AVRCP/HID.
- **Phần mềm:**
  - Supabase qua HTTPS, JWT, RLS.
  - AI chỉ gọi từ Edge Function.
  - Google Play Billing Library + xác minh phía server.
  - ASR qua interface `AsrEngine` (`start()`, `stop()`, `onPartial(text, ts)`, `onFinal`, `onError(code)`).
  - Live Mode không cần mạng.

---

## 7. Yêu cầu dữ liệu

### 7.1 Mô hình dữ liệu (mở rộng từ PRD)
| Bảng | Trường chính |
|---|---|
| users | id uuid PK, email unique, display_name, locale, created_at |
| subscriptions | id, user_id FK, plan {free,pro_month,pro_year}, status, play_purchase_token, expires_at, verified_at |
| usage_quotas | user_id, period_start, ai_scripts_used numeric, live_minutes_used |
| session_types | code PK {sales, review, knowledge, talkshow, auction, cohost}, name_vi, default_blocks jsonb, default_timeline jsonb, panic_set_code |
| live_sessions | id, user_id, title, platform, session_type, categories text[], planned_minutes, status (§5.2), dict_version, started_at, ended_at, actual_seconds, execution_rate, privacy_mode bool |
| products | id, session_id, pin_code, name, category, list_price, live_price, gift, usps text[2..3], deal_qty, has_ad_approval bool |
| scripts | id, session_id, tone, source {ai, template, manual}, model_name, created_at |
| script_blocks | id, script_id, order_idx, block_type {hook, body, urgency, outro, knowledge, qa, ...}, product_id null, text, flags jsonb |
| timeline_items | id, session_id, at_seconds, action_type, content, product_id, repeat_every_sec null, sound bool |
| dict_versions | version int PK, published_at, checksum, changelog |
| banned_terms | id, version_added, version_removed null, platform {all, tiktok, shopee, facebook}, category, session_types text[] null, phrase, variants text[], severity 1..3, replacement, rationale, source_ref, match_mode {exact_syllable, fuzzy} |
| mandatory_phrases | id, category, platform, phrase, legal_basis, trigger {per_product, every_n_min, session_start}, interval_min |
| panic_templates | id, owner (null = hệ thống), session_type, button_code, text |
| violation_events | id, session_id, term_id, severity, at_seconds, matched_text (chỉ lưu cụm khớp) |
| mandatory_events | id, session_id, phrase_id, at_seconds, status {said, reminded, missed} |
| term_reports | id, user_id, phrase, platform, note, status |

`blocks_json`/`timeline_json` trong PRD được chuẩn hóa thành `script_blocks`/`timeline_items` để đồng bộ từng dòng và truy vấn báo cáo. Cục bộ dùng SQLite (Room) với cùng schema.

### 7.2 Quy tắc đồng bộ & lưu giữ
- Offline-first: ghi cục bộ trước, đồng bộ khi có mạng. Xung đột giải theo last-write-wins dựa trên `updated_at` (MVP đơn thiết bị).
- Thời hạn lưu giữ:

| Dữ liệu | Lưu giữ |
|---|---|
| Sự kiện vi phạm | 12 tháng |
| Transcript | Chỉ khi người dùng bật; tối đa 30 ngày; chỉ trên thiết bị |
| Âm thanh | Không bao giờ lưu |
| Log kỹ thuật | 30 ngày |

### 7.3 Quy tắc nghiệp vụ
- **BR-001** Luật hiệu lực = (platform ∈ {phiên, all}) ∧ (category ∈ {phiên, all}) ∧ (session_types null hoặc chứa loại phiên) ∧ chưa bị gỡ ở `dict_version` hiện tại. Trùng cụm thì lấy severity cao nhất.
- **BR-002** Loại phiên:

| Loại | Block mặc định | Điểm khác |
|---|---|---|
| sales | Hook/Body×SP/Urgency/Outro | Bộ luật đầy đủ |
| review | Mở/Trải nghiệm/Ưu-nhược/Kết luận | Bắt buộc công khai hợp tác nếu được tài trợ (Luật QC 2025) |
| knowledge | Mở/Kiến thức×N/Q&A/Kết | Không cần giỏ hàng; luật khẳng định y tế vẫn áp dụng |
| talkshow, auction, cohost | P2 | auction cần quy tắc giá (TikTok trừ điểm "auctions and price manipulation")\[10\] |

- **BR-003** Quota:

| Quyền lợi | Free | Pro |
|---|---|---|
| Thời lượng/phiên | 30 phút | Không giới hạn |
| Kịch bản AI | 3/tuần | 100/tháng |
| Lưu kịch bản | 3 | — |
| Luật | Toàn bộ severity 3 + câu bắt buộc | Bộ luật theo ngành đầy đủ |
| Panic | — | Tự soạn |
| Rehearsal chấm điểm | — | Có |

- **BR-004** Không lưu âm thanh dưới mọi hình thức. Không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b).
- **BR-005** Tuyên bố miễn trừ trong onboarding và báo cáo: "Ứng dụng hỗ trợ nhắc, không đảm bảo phiên live tuân thủ tuyệt đối chính sách sàn và pháp luật."
- **BR-006** Chuẩn hóa & so khớp (thay Levenshtein 75% của PRD):
  - (1) Chuẩn hóa Unicode NFC, chữ thường, bỏ dấu câu, đổi số sang chữ ("100" ↔ "một trăm", giữ cả hai dạng).
  - (2) Tách âm tiết theo khoảng trắng. Mỗi âm tiết giữ cả dạng có dấu và không dấu (NFD rồi loại ký tự nhóm Mn; "đ" → "d").
  - (3) Teleprompter: căn chỉnh cục bộ (kiểu Smith-Waterman) giữa N=12 âm tiết ASR gần nhất và cửa sổ 2 câu kế tiếp. Điểm: khớp có dấu = 1, khớp không dấu = 0,7, sai = −0,5. Con trỏ chỉ tiến, trừ khi người dùng lùi.
  - (4) Từ cấm: tìm cụm theo âm tiết trên trie. Khớp chính xác dạng có dấu, hoặc khớp một trong `variants` (biến thể lỗi STT do admin tuyển chọn).
- **BR-007** Kiểm soát báo động giả:
  - Khớp không dấu chỉ áp dụng cho cụm ≥3 âm tiết.
  - Fuzzy (sai 1 âm tiết) chỉ áp dụng cho cụm ≥4 âm tiết.
  - Cụm 1 âm tiết (vd "fake") chỉ khớp chính xác.
  - Có allowlist theo ngữ cảnh, ví dụ "không cam kết 100%" không tính là vi phạm.
- **BR-008** Câu bắt buộc TPBVSK: "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh" (NĐ 15/2018 Điều 27 khoản 3).\[17\]

---

## 8. Yêu cầu phi chức năng
| Mã | Yêu cầu | Đo lường |
|---|---|---|
| NFR-PERF-001 | Từ partial result đến cảnh báo từ cấm ≤300ms (p95) | Log thời điểm trên 5 thiết bị tham chiếu |
| NFR-PERF-002 | Từ khớp hết câu đến cuộn xong ≤500ms (p95) | Như trên |
| NFR-PERF-003 | Khởi động nguội ≤3 giây; tải model ASR ≤5 giây | Benchmark |
| NFR-REL-001 | Phiên 120 phút: 0 crash, ASR không hoạt động ≤1% thời gian | 3 lần × 5 thiết bị |
| NFR-REL-002 | ASR tự phục hồi ≤2 giây sau lỗi/ngắt | Kiểm thử chèn lỗi |
| NFR-BAT-001 | Tiêu hao ≤20% pin/60 phút ở độ sáng 50% (mục tiêu, kiểm chứng ở POC) | Battery Historian |
| NFR-THERM-001 | Khi `THERMAL_STATUS_SEVERE` trở lên: giảm hiệu ứng, gợi ý cắm sạc/tháo ốp | `PowerManager` thermal API |
| NFR-OEM-001 | Hướng dẫn tắt tối ưu pin/tự khởi chạy cho Xiaomi, Samsung, Oppo, Vivo; kiểm tra `isIgnoringBatteryOptimizations` | Checklist S09 |
| NFR-ACC-001 | Guardian: recall ≥85%, precision ≥90% trên bộ 200 câu ghi âm (Bắc–Trung–Nam, 2 mức ồn) | Bộ test chuẩn |
| NFR-SEC-001 | Không có secret trong APK; quét secret trong CI | CI |
| NFR-SEC-002 | RLS cho mọi bảng người dùng (`user_id = auth.uid()`); từ điển chỉ admin ghi | Test policy |
| NFR-SEC-003 | Edge Function giới hạn 10 req/phút/user; xác minh JWT | Kiểm thử tải |
| NFR-PRIV-001 | Tuân thủ PDPL 91/2025 và NĐ 356/2025: đồng ý riêng, rút lại, xóa dữ liệu; thông báo xử lý dữ liệu | Review pháp lý |
| NFR-PRIV-002 | Không tạo voiceprint hay định danh người nói | Review code |
| NFR-USE-001 | Người mới từ cài đặt đến Live Mode diễn tập ≤5 phút với mẫu có sẵn | Test 5 người dùng |
| NFR-A11Y-001 | Tương phản ≥7:1 trong Live; TalkBack ở Pre-Live; nhấp nháy ≤3 lần/giây | Kiểm tra |
| NFR-MAINT-001 | Từ điển, prompt tách khỏi code, có phiên bản; ASR qua interface; logic so khớp là module dùng lại được cho iOS; 100% chuỗi trong tài nguyên | Review kiến trúc |

---

## 9. Tuân thủ nền tảng & pháp lý

### 9.1 Đối chiếu nền tảng
| Chủ đề | TikTok Shop VN | Shopee Live VN | Facebook |
|---|---|---|---|
| Khẳng định tuyệt đối | Cấm "NO.1", "the best", "the only" trừ khi chính xác và kiểm chứng được\[18\] | Cấm thông tin sai lệch, gây hiểu lầm\[19\] | Commerce Policies (chưa trích dẫn chi tiết, cần xác minh) |
| Khẳng định y tế/làm đẹp | Không dùng "heal, cure, treat, remove, eliminate, permanent"; không hứa kết quả theo mốc thời gian ("instantly, overnight, X days"); nên dùng "reduce, help, assist, improve" và "individual results may vary"\[8\] | Áp dụng như hàng cấm/hạn chế | Như trên |
| So sánh đối thủ | Phải có căn cứ, trung lập; trong listing thì cấm so sánh\[6\]\[20\] | "Hiển thị thông tin các nền tảng của đối thủ" là vi phạm Nhẹ\[21\] | Không có quy định riêng cho live |
| Giao dịch ngoài sàn | "Redirecting traffic": cấm link, số điện thoại, QR, kêu gọi rời TikTok Shop\[22\] | Giao dịch ngoài: ngừng livestream + Sao Quả Tạ/khóa tài khoản\[21\] | Không áp dụng (bán qua inbox là thực tế phổ biến) |
| Hàng giả | Quảng bá hàng giả bị trừ tới 40 điểm CHR\[10\] | Cấm | Cấm |
| Cơ chế phạt | CHR/AHR 0–1.000, khởi điểm 200; mốc ≤150/100/50 → mất quyền LIVE 3/7/14 ngày; 0 → mất quyền vĩnh viễn; điểm trừ reset sau 90 ngày\[10\] | Điểm Quản Lý Nội Dung (từ 15/10/2025); "Streamer không nói bất kỳ câu nào" là vi phạm\[21\] | Cộng đồng/Thương mại |
| Điều kiện live bán | Creator: ≥1.000 follower, ≥18 tuổi, đã xác thực danh tính\[7\] | Streamer <18 tuổi bị xử lý\[21\] | Facebook Live vẫn hoạt động; Live Shopping (gắn sản phẩm) đã ngừng từ 01/10/2022\[23\] |
| Hệ quả cho app | Bộ luật y tế/làm đẹp severity 3; nhắc "kết quả tùy cơ địa" | Luật "chuyển khoản/Zalo/số điện thoại" severity 3 | Bộ luật "chung" + luật pháp VN |

Lưu ý: không tìm thấy trang chính thức nào của TikTok Shop VN liệt kê đích danh "chuyển khoản" hay "hàng fake" là từ bị cấm nói; các cụm này được suy ra từ chính sách Redirecting Traffic và hàng giả/IP. Danh sách "từ cấm" trên các blog là nguồn thứ cấp, không dùng làm căn cứ.

### 9.2 Pháp luật Việt Nam → yêu cầu
| Văn bản (hiệu lực) | Nội dung liên quan | Yêu cầu SRS |
|---|---|---|
| Luật TMĐT 122/2025/QH15 (01/7/2026); NĐ 248/2026 | Người livestream phải cung cấp thông tin xác thực danh tính; nền tảng lưu dữ liệu livestream ≥1 năm; nền tảng xác thực điện tử từ 01/01/2027; nền tảng phải cung cấp công cụ để người livestream hiển thị cảnh báo cho hàng có nguy cơ (Điều 12 NĐ 248)\[1\]\[24\]\[25\]\[26\] | Checklist S09 nhắc "đã xác thực danh tính trên sàn"; coi mọi lời nói là có thể bị lưu và tra soát; P2: nhắc bật công cụ cảnh báo của sàn khi bán hàng rủi ro |
| Luật Quảng cáo sửa đổi 75/2025/QH15 (01/01/2026), Điều 15a | Người có ảnh hưởng phải xác minh thông tin sản phẩm, chịu trách nhiệm nếu quảng cáo sai, và công khai việc quảng cáo\[3\]\[27\] | Câu bắt buộc cho phiên review có tài trợ |
| NĐ 342/2025/NĐ-CP (15/02/2026) | Quảng cáo mỹ phẩm không được gây hiểu nhầm là thuốc; không dùng hình ảnh bác sĩ/dược sĩ\[2\] | Bộ luật mỹ phẩm: "điều trị", "đặc trị", "chữa khỏi" ở severity 3 |
| NĐ 15/2018 Điều 26–27 | TPBVSK phải đăng ký nội dung quảng cáo; phải có câu khuyến cáo; quảng cáo trên báo nói/báo hình phải đọc rõ\[28\] | BR-008, FR-LIVE-007, trường `has_ad_approval` |
| Luật BVQLNTD 2023 | Cấm thông tin gian dối về hàng hóa | Prompt AI cấm bịa đặt review/số liệu |
| PDPL 91/2025/QH15 + NĐ 356/2025 (01/01/2026); thay khung NĐ 13/2023 | Dữ liệu sinh trắc học là dữ liệu nhạy cảm; vi phạm liên quan dữ liệu sinh trắc học phải thông báo cho chủ thể ≤72 giờ\[4\]\[29\] | BR-004, NFR-PRIV; không lưu âm thanh để tránh phát sinh dữ liệu nhạy cảm |

### 9.3 Chính sách Google Play
- **Thanh toán:** Google Play cho phép hệ thống thanh toán thay thế chỉ ở EEA, Úc, Brazil, Ấn Độ, Indonesia, Nhật, Nam Phi, Hàn Quốc, Mỹ, Anh. Việt Nam không có trong danh sách, nên mọi giao dịch Pro trong app PHẢI dùng Play Billing.
- **Truyền thông ngoài app:** trang Play Console Help "Understanding Google Play's Payments policy" (answer/10281818) cho phép: "Outside of your app, you are free to communicate with your users about alternative purchase options. You can use email marketing and other channels outside of the app…". Cùng trang đó nêu: "Within an app, developers may not lead users to a payment method other than Google Play's billing system." Bán qua web và mã kích hoạt là phương án P2, cần tư vấn pháp lý/chính sách trước khi triển khai.
- **FGS:** app target Android 14+ PHẢI khai báo loại FGS (microphone) trên Play Console mục App content, kèm mô tả và video minh họa.

---

## 10. Mô hình kiếm tiền

### 10.1 Free vs Pro (đề xuất)
| Quyền lợi | Free | Pro 69.000đ/tháng hoặc 590.000đ/năm (đề xuất) |
|---|---|---|
| Thời lượng/phiên | 30 phút | Không giới hạn |
| Kịch bản AI | 3/tuần | 100/tháng (fair use) |
| Lưu kịch bản | 3 | Không giới hạn |
| Từ điển | Toàn bộ severity 3 + câu bắt buộc | + bộ chuyên sâu theo ngành, severity 1–2 |
| Panic | Mẫu hệ thống | Tự soạn |
| Rehearsal chấm điểm, báo cáo AI | — | Có (P2) |
| Cập nhật từ điển | Như nhau, vì an toàn không phân tầng | Như nhau |

### 10.2 Đánh giá giá 69.000đ
- Mức này hợp lý với người bán nhỏ, nhưng chưa xác minh được giá của đối thủ tại Việt Nam.
- Cần A/B test ở beta: 49k / 69k / 99k.
- Phí dịch vụ Google Play khấu trừ trên doanh thu; mức phí cụ thể cần chủ sản phẩm xác nhận trên Play Console.

### 10.3 Chi phí AI (kiểm chứng mục tiêu "dưới 50đ")
Giả định một kịch bản dùng khoảng 2.500 token vào và 4.000 token ra, chưa tính "thinking tokens". Giá lấy từ các trang tổng hợp (thứ cấp), cần đối chiếu ai.google.dev trước khi chốt.

| Model (giá/1M token vào/ra) | Chi phí/kịch bản |
|---|---|
| Gemini 3.8 Flash ($0,75/$3,75 đến 31/12/2026)\[30\] | khoảng $0,017 ≈ 440đ |
| Gemini 3.8 Flash ($1,50/$7,50 từ 01/01/2027)\[31\] | khoảng $0,034 ≈ 880đ |
| Gemini 3.1 Flash-Lite ($0,25/$1,50)\[16\] | khoảng $0,0066 ≈ 170đ |
| Gemini 2.5 Flash-Lite ($0,10/$0,40; output $0,40 xác nhận trên trang AI Studio, "including thinking tokens"; input $0,10 chỉ từ trang tổng hợp) | khoảng $0,0019 ≈ 48đ |

Kết luận:
- Mục tiêu 50đ chỉ đạt với model Lite rẻ nhất và đầu ra ngắn.
- Đề xuất: mặc định dùng một Flash-Lite hiện hành, ngân sách ≤1.000đ/kịch bản. Đặt model trong cấu hình server (`ai_model`) để đổi model không cần phát hành app.
- Ở 100 kịch bản/tháng, chi phí AI cho một user Pro ≤17.000đ trong trường hợp xấu nhất, tức dưới 25% giá gói.

---

## 11. Phạm vi phát hành & lộ trình

### 11.1 Năng lực đội
2 người × khoảng 2,5 giờ/ngày × 6 ngày ≈ 30 giờ/tuần, khoảng 300 giờ cho 10 tuần. Con số này không đủ cho toàn bộ PRD cộng các cải tiến.

### 11.2 Lộ trình
| Tuần | Nội dung | Cổng quyết định |
|---|---|---|
| 1–2 | POC ASR: `SpeechRecognizer` vs sherpa-onnx (zipformer-vi, 30M int8) chạy 60 phút trên 3 máy; đo độ trễ, pin, nhiệt; thử 30 từ cấm\[32\] | Chọn engine + framework |
| 3–5 | Pre-Live: phiên, sản phẩm, AI (Edge Function), tiền kiểm, template | AC-AI-001, AC-PRE-002 |
| 6–8 | Live Mode lõi: teleprompter, guardian, đồng hồ, timeline, panic, gián đoạn/khôi phục | AC-LIVE-002/006 |
| 9–10 | Báo cáo, đồng bộ từ điển, Play Billing, seed ≥300 mục có nguồn | NFR-ACC-001 |
| 10–12 | Closed testing 20–50 người bán | NFR-REL-001 |
| 13–14 | Sửa lỗi, khai báo FGS, data safety | Duyệt Play |
| 14–16 | Public launch | — |

- **P2 (sau launch 2–4 tháng):**
  - Loại phiên talkshow/đấu giá/co-host.
  - Rehearsal chấm điểm.
  - Báo cáo AI.
  - Dán link sản phẩm.
  - Báo cáo từ cấm từ cộng đồng.
  - Lệnh giọng nói.
  - Giao diện tiếng Anh.
  - iOS.
  - Đọc comment Facebook.
- **P3:**
  - Đồng bộ nhiều thiết bị (điện thoại ↔ máy tính bảng qua LAN).
  - OCR bao bì.
  - Đọc comment TikTok/Shopee (nếu có API chính thức).

### 11.3 Framework
- Khuyến nghị **Kotlin + Jetpack Compose cho MVP**. Tác vụ âm thanh liên tục, FGS, audio focus, phím media và sherpa-onnx (có Android API chính thức) đều là phần native.
- Plugin speech_to_text của Flutter không phù hợp. README trên pub.dev ghi: "The target use cases for this library are commands and short phrases, not continuous spoken conversion or always on listening". Mục "Continuous speech recognition" ghi thêm: "There is not yet a way to achieve this goal using the Android or iOS speech recognition capabilities."
- Nếu buộc phải dùng Flutter, toàn bộ lớp âm thanh PHẢI viết native qua platform channel.
- Logic so khớp viết thành module thuần Kotlin, có thể chuyển sang Kotlin Multiplatform cho iOS.

### 11.4 Khả thi tích hợp comment (P2/P3)
| Nền tảng | Khả thi | Ghi chú |
|---|---|---|
| Facebook | Có API chính thức | `GET /{live-video-id}/comments` và SSE `streaming-graph.facebook.com/{id}/live_comments`; cần Page access token; có tham số `comment_rate` |
| TikTok | Không có API LIVE công khai chính thức | Thư viện không chính thức là reverse-engineering, "not production-ready". Không dùng |
| Shopee | Chưa xác minh được API livestream trên Open Platform | Câu hỏi mở |

Hệ quả: chức năng "tự phát hiện 0 mắt xem" không khả thi trên TikTok. Giữ nút panic thủ công.

---

## 12. Tiêu chí thành công & đo lường
- **Kỹ thuật:** NFR-REL-001; NFR-ACC-001; NFR-PERF-001.
- **Sản phẩm:** KPI BG-1…BG-5, đo bằng telemetry ẩn danh opt-in. Các sự kiện: `session_started`, `violation`, `milestone_done`, `asr_error`, `fallback_entered`, kèm `dict_version` và `asr_engine`.
- **Beta:** SUS ≥70 điểm; ≥50% người tham gia beta dùng ≥3 phiên.

---

## 13. Ma trận truy vết
| BG | Tính năng | FR | AC/NFR |
|---|---|---|---|
| BG-1 | Guardian, tiền kiểm, từ điển | FR-LIVE-005/006, FR-PRE-001..004, FR-DICT-001/002 | AC-LIVE-006, AC-PRE-002, NFR-ACC-001, NFR-PERF-001 |
| BG-1 | Câu bắt buộc | FR-PRE-003, FR-LIVE-007, FR-TML-003 | AC-SES-001, BR-008 |
| BG-2 | Teleprompter, timeline, panic | FR-LIVE-002..004, 008..012, FR-TML-001/002 | AC-LIVE-002, AC-LIVE-012, NFR-PERF-002 |
| BG-2 | Độ ổn định | FR-LIVE-014..016 | NFR-REL-001/002, NFR-BAT-001 |
| BG-3 | AI, template, loại phiên | FR-AI-001..005, FR-TPL-001..003, FR-SES-001..003 | AC-AI-001, NFR-USE-001 |
| BG-4 | Báo cáo, onboarding | FR-RPT-001..003, S01 | KPI BG-4 |
| BG-5 | Thanh toán, quota | FR-PAY-001/002, FR-AI-004, BR-003 | §10.3 |
| Tuân thủ | Quyền riêng tư | FR-ACC-002/003, FR-SET-002, BR-004 | NFR-PRIV-001/002, NFR-SEC-001..003 |

---

## 14. Phụ lục

### A. Từ điển mẫu (seed; mức độ do đội ngũ đề xuất)
| Cụm | Nền tảng | Ngành | Mức | Thay thế | Căn cứ |
|---|---|---|---|---|---|
| trị dứt điểm / chữa khỏi / đặc trị | all | mỹ phẩm, TPBVSK | 3 | hỗ trợ cải thiện | TikTok H&B; NĐ 342/2025 |
| cam kết 100% / hiệu quả 100% | all | all | 3 | nhiều khách phản hồi tích cực | TikTok absolute claims |
| hết mụn sau 3 ngày / trắng sau 1 đêm | tiktok | mỹ phẩm | 3 | cải thiện dần khi dùng đều | TikTok (mốc thời gian) |
| chuyển khoản / inbox Zalo / số điện thoại | tiktok, shopee | all | 3 | bấm giỏ hàng để đặt | TikTok Redirecting; Shopee Giao dịch ngoài |
| hàng fake / hàng replica / like auth | all | thời trang | 3 | hàng có nguồn gốc rõ ràng | Hàng giả/IP |
| hàng xuất dư | all | thời trang | 2 | hàng có xuất xứ ghi trên nhãn | Rủi ro nguồn gốc (cần xác minh) |
| tốt nhất / số 1 / duy nhất | all | all | 2 | được nhiều khách yêu thích | TikTok absolute claims |
| rẻ hơn Shopee / bên kia đắt hơn | tiktok, shopee | all | 2 | giá ưu đãi riêng trong live | So sánh đối thủ |
| thay thuốc / không cần uống thuốc | all | TPBVSK | 3 | hỗ trợ sức khỏe | NĐ 15/2018 |

### B. Câu bắt buộc mẫu
| Ngành/loại | Câu | Căn cứ |
|---|---|---|
| TPBVSK | "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh." | NĐ 15/2018 Điều 27\[17\] |
| Mỹ phẩm | "Hiệu quả có thể khác nhau tùy cơ địa mỗi người." | TikTok H&B (khuyến nghị) |
| Review có tài trợ | "Đây là nội dung hợp tác quảng cáo với [nhãn hàng]." | Luật QC 75/2025 Điều 15a |
| Mọi phiên bán | "Mọi người đặt hàng qua giỏ hàng trên sàn để được bảo vệ quyền lợi nhé." | Chính sách giao dịch ngoài |

### C. Prompt & JSON schema
**Prompt hệ thống (rút gọn):** "Bạn là biên kịch livestream tiếng Việt. Viết theo loại phiên {session_type}, giọng {tone}, nền tảng {platform}. KHÔNG dùng: khẳng định tuyệt đối, khẳng định điều trị/chữa bệnh, mốc thời gian kết quả, so sánh đối thủ, điều hướng ngoài sàn, review/số liệu bịa đặt. BẮT BUỘC chèn các câu: {mandatory_phrases}. Chỉ trả JSON theo schema."

```json
{"type":"object","required":["blocks"],"properties":{
 "blocks":{"type":"array","items":{"type":"object",
  "required":["block_type","sentences"],
  "properties":{"block_type":{"enum":["hook","body","urgency","outro","knowledge","qa","experience","verdict"]},
   "product_pin":{"type":["string","null"]},
   "sentences":{"type":"array","items":{"type":"string","maxLength":200}},
   "suggested_minute":{"type":"integer"}}}},
 "panic":{"type":"object","additionalProperties":{"type":"array","items":{"type":"string"}}}}}
```

### D. Câu hỏi mở cho chủ sản phẩm
1. Chọn khung giá nào (49k/69k/99k) và có gói năm không?
2. Chấp nhận Kotlin native (khuyến nghị) thay Flutter?
3. Có kênh bán qua web/mã kích hoạt ở P2 không (cần tư vấn pháp lý)?
4. Ai biên tập từ điển hằng tuần và nguồn kiểm chứng là gì?
5. Có cần luật sư rà soát tuyên bố miễn trừ và thông báo xử lý dữ liệu theo PDPL không?
6. Shopee Open Platform có API livestream không? Cần đăng ký đối tác để xác minh.

### E. Ghi chú bàn giao cho agent làm SAD
1. Kiến trúc client theo lớp:
   - `ui` (Compose).
   - `live-engine`: state machine §5.2, chạy trong FGS microphone.
   - `asr`: interface + 2 adapter.
   - `matcher`: BR-006/007, thuần Kotlin, có unit test.
   - `dict-store`: SQLite, có phiên bản.
   - `sync`.
   - `billing`.
2. Pipeline thời gian thực: AudioRecord → ASR → hàng đợi partial → Matcher (luồng riêng, chỉ mục trie trong bộ nhớ) → bus sự kiện UI. Ngân sách 300ms tính từ partial result.
3. Backend:
   - Edge Functions: `generate-script`, `verify-purchase`, `rtdn-webhook`, `dict-delta`.
   - Postgres có RLS.
   - Bảng `app_config` (ai_model, quota).
4. Không được mặc định là đúng những điều sau, vì đều đã bị bác bỏ hoặc chưa xác minh:
   - Tắt beep bằng `STREAM_SYSTEM`.
   - Tiếng Việt on-device có sẵn trên mọi máy.
   - Có API comment của TikTok.
   - Được dùng VietQR trong app.

## Sources

1. [Luật Thương mại điện tử 2025: nghĩa vụ người bán, livestream](https://vnen.vn/bai-viet/luat-thuong-mai-dien-tu-2025-nguoi-ban-livestream)
2. [Quảng cáo mỹ phẩm: bốn thông tin bắt buộc theo Nghị định 342](https://actvn.org/kien-thuc/quang-cao-my-pham-phai-neu-du-bon-thong-tin-bat-buoc-khong-dung-hinh-anh-bac-si)
3. [7 điểm mới của Luật Quảng cáo sửa đổi 2025](https://luatvietnam.vn/linh-vuc-khac/diem-moi-cua-luat-quang-cao-sua-doi-2025-883-102813-article.html)
4. [Đừng đùa với dữ liệu sinh trắc học người dùng](https://hmplaw.vn/vi/dung-dua-voi-du-lieu-sinh-trac-hoc-nguoi-dung)
5. [Nghị định 356/2025/NĐ-CP hướng dẫn Luật Bảo vệ dữ liệu cá nhân mới nhất](https://trolyluat.vn/van-ban/nghi-dinh-3562025nd-cp-quy-dinh-chi-tiet-mot-so-dieu-va-bien-phap-thi-hanh-luat-bao-ve-du-lieu-ca-44630)
6. [Tổng quan về nội dung gây hiểu lầm](https://seller-vn.tiktok.com/university/essay?knowledge_id=6837791128323842)
7. [TikTok Shop Việt Nam - Quy chế Livestream](https://seller-vn.tiktok.com/university/essay?knowledge_id=2447213424297748)
8. [Misleading Claims (Health & Beauty Products)](https://seller-vn.tiktok.com/university/essay?knowledge_id=7416598017820417&lang=en)
9. [Account Health Rating](https://seller-vn.tiktok.com/university/essay?knowledge_id=8055182777779984&lang=en)
10. [Creator Health Rating](https://seller-vn.tiktok.com/university/essay?knowledge_id=5320538579699457&lang=en)
11. [feat(ai): voice input, review batch 2 (#629-#631) by mayankmahavar1mg · Pull Request #636 · tata1mg/catalyst-core · GitHub](https://github.com/tata1mg/catalyst-core/pull/636)
12. [Foreground service types are required | Android Developers](https://developer.android.com/about/versions/14/changes/fgs-types-required)
13. [Restrictions on starting a foreground service from the background | Background work | Android Developers](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start)
14. [Speech Recognition in Flutter: Complete Guide to Offline and Continuous Speech-to-Text in 2026](https://copyprogramming.com/howto/flutter-dart-speech-to-text-offline-and-continuous-for-any-language)
15. [Gemini API Pricing in 2026: Every Model, Tier, and Hidden Cost](https://geotoolbox.ai/blog/gemini-api-pricing)
16. [Gemini API Pricing 2026: Per-Token Costs and Free Tier](https://aibusinessweekly.net/p/gemini-api-pricing)
17. [“Thực phẩm này không phải là thuốc và không có tác dụng ...](https://dichvucong.gov.vn/p/home/dvc-chi-tiet-cau-hoi.html?id=15780&row_limit=1)
18. [Hướng dẫn đăng bán sản phẩm tại TikTok Shop](https://seller-vn.tiktok.com/university/essay?knowledge_id=10008395&lang=en)
19. [Hướng dẫn cách bán hàng livestream trên Shopee cho người mới bắt đầu](https://gostudio.co/vi/huong-dan-cach-ban-hang-livestream-tren-shopee-cho-nguoi-moi-bat-dau.54.html)
20. [Making Comparisons in Product Listings](https://seller-vn.tiktok.com/university/essay?knowledge_id=7213979803125505)
21. [Các hành vi vi phạm Shopee Live và hình thức phạt tương ứng | Shopee Trung tâm trợ giúp](https://help.shopee.vn/portal/10/article/151629-C%C3%A1c%20h%C3%A0nh%20vi%20vi%20ph%E1%BA%A1m%20Shopee%20Live%20v%C3%A0%20h%C3%ACnh%20th%E1%BB%A9c%20ph%E1%BA%A1t%20t%C6%B0%C6%A1ng%20%E1%BB%A9ng)
22. [Chuyển hướng lưu lượng truy cập](https://seller-vn.tiktok.com/university/essay?knowledge_id=6837787798587138&lang=en)
23. [Facebook puts an end to live shopping feature](https://www.bizcommunity.com/Article/1/394/230347.html)
24. [Nghị định số 248/2026/NĐ-CP - Bước chuyển quan trọng trong quản lý Thương mại điện tử - Chi cục Quản lý thị trường Hà Tĩnh - Trang thông tin điện tử Cục Quản lý và Phát triển thị trường trong nước](https://hatinh.dms.gov.vn/tin-chi-tiet/-/chi-tiet/nghi-dinh-so-2482026nd-cp-buoc-chuyen-quan-trong-trong-quan-ly-thuong-mai-dien-tu-17905-2013.html)
25. [Livestream bán hàng phải xác thực danh tính từ 1/7: Thị trường bán hàng online sẽ thanh lọc?](https://danviet.vn/livestream-ban-hang-phai-xac-thuc-danh-tinh-tu-1-7-thi-truong-ban-hang-online-se-thanh-loc-d1437195.html)
26. [Người livestream phải xác thực danh tính, chịu trách nhiệm với nội dung quảng cáo - Báo Tiền Phong](https://baomoi.com/nguoi-livestream-phai-xac-thuc-danh-tinh-chiu-trach-nhiem-voi-noi-dung-quang-cao-c55691023.epi)
27. [Hướng đến thị trường quảng cáo minh bạch và sáng tạo](https://tphcm.chinhphu.vn/huong-den-thi-truong-quang-cao-minh-bach-va-sang-tao-101251112154343353.htm)
28. [Nghị định 15/2018/NĐ-CP hướng dẫn Luật An toàn thực phẩm](https://elib.vn/tai-lieu/nghi-dinh-152018nd-cp-811.html)
29. [Nghị Định 356/2025/NĐ-CP Về Bảo Vệ Dữ Liệu Cá Nhân Tại Việt Nam - Studocu](https://www.studocu.vn/vn/document/truong-dai-hoc-kinh-te-luat-dai-hoc-quoc-gia-thanh-pho-ho-chi-minh/luat-bao-ve-du-lieu-ca-nhan/nghi-dinh-3562025nd-cp-ve-bao-ve-du-lieu-ca-nhan-tai-viet-nam/152518618)
30. [Gemini API Pricing in 2026: Gemini 4 Carbon Doubles Dec 1, Plus Flash, Free Tier and Batch Rates - DEV Community](https://dev.to/nilesharma0108/gemini-api-pricing-in-2026-gemini-4-carbon-doubles-dec-1-plus-flash-free-tier-and-batch-rates-50ni)
31. [Gemini API Pricing 2026: Every Model + the Jan 1 Increase](https://justinmckelvey.com/blog/gemini-api-pricing)
32. [Zipformer-transducer-based Models - sherpa-onnx](https://k2-fsa.github.io/sherpa/onnx/pretrained_models/offline-transducer/zipformer-transducer-models.html)
