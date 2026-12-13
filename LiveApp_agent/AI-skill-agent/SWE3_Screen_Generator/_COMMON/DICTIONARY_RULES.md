# DICTIONARY_RULES — Quy tắc nội dung và review từ điển (từ cấm + câu bắt buộc)

> Skill-rule dùng chung (PD-04, PD-05 trong `LIVEAPP_PROFILE.md` §3A). Đây là QUY TẮC, không phải dữ liệu: file này KHÔNG chứa mục từ điển thật. Bảng từ điển mẫu ở Phụ lục A/B của SRS nguồn chỉ minh họa, do đội ngũ đề xuất và chưa kiểm chứng.
> Không có biên tập viên người. AI tìm kiếm và phân tích để dựng từ điển; bước `reviewed` được thực hiện bằng cách chạy checklist ở mục 6 của file này.

## 1. Khi nào dùng file này
- Agent AI dựng hoặc cập nhật `banned_terms` và `mandatory_phrases` (qua Edge Function `dict-delta` hoặc công cụ phía chủ dự án; không bao giờ trong APK — C-1).
- Agent SWE.1/2/3/4 khi viết yêu cầu, thiết kế, mã, test cho các Function liên quan: DictionarySync, LiveGuardian, PreCheck, ScriptAI (chèn câu bắt buộc vào prompt), TextMatcher.
- Nội dung pháp lý hiển thị trong app (tuyên bố miễn trừ BR-005, thông báo xử lý dữ liệu) cũng lấy theo mục 2–3 và 8, không tự bịa.

## 2. Nguồn được phép (xếp bậc)
- **Bậc 1 — chính thống, được làm căn cứ:** văn bản pháp luật đăng trên cổng/cơ sở dữ liệu của Nhà nước hoặc trang của cơ quan ban hành; trang chính sách chính thức của sàn (TikTok Shop, Shopee, Meta/Facebook) và của Google Play (Help, Developer Policy).
- **Bậc 2 — chỉ để tìm đường:** báo chính thống, đơn vị tư vấn pháp lý uy tín dẫn lại bậc 1. KHÔNG đủ làm căn cứ một mình; phải truy về bậc 1.
- **Bậc 3 — cấm làm căn cứ:** blog "danh sách từ cấm", diễn đàn, mạng xã hội, video, nội dung do AI sinh không kèm trích dẫn, thư viện/công cụ không chính thức.
- Không có danh sách từ khóa cấm nói chính thức của sàn (A-5 của nguồn). Chỉ khẳng định "sàn cấm X" khi trang chính sách nói rõ; nếu suy ra từ nguyên tắc chung thì ghi "suy ra từ …".

## 3. Quy trình tìm kiếm (agent AI tự thực hiện trên mạng)
1. Với mỗi chủ đề ở bước 5, dùng công cụ tìm kiếm web; ưu tiên nguồn bậc 1.
2. Mở trang thật và đọc đúng điều/khoản/mục. Ghi lại: tên văn bản hoặc trang, URL, điều/khoản, ngày hiệu lực (với luật), ngày truy cập.
3. Diễn giải ngắn bằng lời của mình. Chỉ trích nguyên văn khi là câu bắt buộc (mục 5.8). Không bịa số điều, số nghị định, số hiệu.
4. Không tìm được, không mở được trang, hoặc các nguồn mâu thuẫn → KHÔNG tạo mục; ghi `UNKNOWN` + lý do vào `review_notes`; đi tiếp, không chặn.
5. Chủ đề cần tra (chỉ là danh sách chủ đề, nội dung do agent tìm): quảng cáo; bảo vệ quyền lợi người tiêu dùng; thương mại điện tử và livestream bán hàng; quảng cáo thực phẩm bảo vệ sức khỏe; quảng cáo mỹ phẩm; bảo vệ dữ liệu cá nhân (thông báo xử lý dữ liệu, dữ liệu sinh trắc học/giọng nói); chính sách nền tảng (thông tin gây hiểu nhầm, tuyên bố sức khỏe/làm đẹp, điều hướng giao dịch ra ngoài sàn, hàng giả/sở hữu trí tuệ, so sánh đối thủ); chính sách Google Play (thanh toán, Foreground Service microphone, dữ liệu người dùng).
6. Các số hiệu văn bản nêu trong SRS nguồn (R1–R5, §9) là lời nguồn nêu, CHƯA được xác minh trong bộ agent này. Agent phải mở trang thật để xác minh; lệch với nguồn → ghi `Q-spec`, dùng điều đã xác minh.

## 4. Trường của một mục (khớp bảng §7 của nguồn)
- `banned_terms`: id, version_added, version_removed, platform {all, tiktok, shopee, facebook}, category, session_types (null = mọi loại phiên), phrase, variants, severity 1..3, replacement, rationale, source_ref, match_mode {exact_syllable, fuzzy}.
- `mandatory_phrases`: id, category, platform, phrase, legal_basis, trigger {per_product, every_n_min, session_start}, interval_min.
- **Bản ghi review (phía server/pipeline, KHÔNG bắt buộc xuống Room của app):** status {draft, reviewed, published, rejected}, source_tier, source_title, source_url, source_clause, source_effective_date, accessed_at, confidence {high, medium, low}, review_notes. Muốn đưa các trường này vào schema nguồn §7 thì ghi `A-nnn` + `Q-spec` (đổi schema), không tự đổi.

## 5. Quy tắc nội dung từng trường
1. `phrase`: tiếng Việt có dấu, chữ thường, Unicode NFC, không dấu câu cuối; là cụm NGƯỜI NÓI (không phải câu văn viết). Phải khớp được theo BR-006.
2. `variants`: biến thể lỗi nhận dạng giọng nói hoặc cách nói khác của cùng ý. Không thêm biến thể làm tăng báo động giả (RK-3).
3. `match_mode` theo BR-007: cụm 1 âm tiết chỉ khớp chính xác; khớp không dấu chỉ cho cụm ≥ 3 âm tiết; `fuzzy` chỉ cho cụm ≥ 4 âm tiết.
4. `severity`:
   - 3 (nghiêm trọng): CHỈ khi có căn cứ bậc 1 nêu rõ hành vi bị cấm/vi phạm, kèm điều/khoản.
   - 2 (cảnh báo): căn cứ bậc 1 mang tính khuyến nghị, hoặc suy ra hợp lý từ nguyên tắc chung (ghi rõ là suy ra). Mục chỉ có nguồn bậc 2 tối đa severity 2.
   - 1 (lưu ý): chỉ ghi vào báo cáo.
   - Văn bản chưa có hiệu lực hoặc đã hết hiệu lực: không đặt severity 3; ghi ngày hiệu lực.
5. `replacement`: câu thay thế an toàn, dùng ngôn ngữ "hỗ trợ", "tùy cơ địa"; không dùng "cam kết", "đảm bảo" (RK-6). Câu thay thế không được tự chứa cụm bị cảnh báo severity ≥ 2 và không tạo ra khẳng định sai mới.
6. `rationale`: 1–2 câu tiếng Việt, không khẳng định pháp lý vượt quá nguồn (dùng "có thể bị xem là …" khi nguồn không nói chắc).
7. Allowlist ngữ cảnh (BR-007): chỉ thêm khi có cụm phủ định/ngữ cảnh rõ ràng (ví dụ cụm "không cam kết …"), kèm lý do. Không thêm allowlist chỉ để giảm số báo động.
8. `mandatory_phrases`: `phrase` phải NGUYÊN VĂN đúng theo văn bản pháp luật/chính sách, không diễn giải lại; `legal_basis` = điều/khoản cụ thể. Câu chỉ là khuyến nghị (không bắt buộc) thì `legal_basis` = "khuyến nghị" + nguồn.
9. Nền tảng Facebook: chính sách chi tiết chưa được trích dẫn trong nguồn; dùng `all` hoặc `UNKNOWN` cho tới khi tìm được nguồn bậc 1.

## 6. Checklist review (thay vai biên tập viên; chuyển `draft` → `reviewed`)
Mỗi mục phải đạt TẤT CẢ. Một điều không đạt → `rejected` + `review_notes` (không chặn các mục khác).
- R1. Có `source_url` mở được và `accessed_at`.
- R2. Có `source_clause` cụ thể (điều/khoản/mục), không chỉ tên trang.
- R3. `source_tier` = 1 nếu severity = 3, hoặc nếu là câu bắt buộc theo luật.
- R4. `phrase` đúng chuẩn mục 5.1; không trùng (cùng phrase + platform + category) với mục đang hiệu lực; trùng thì hợp nhất và lấy severity cao nhất (BR-001).
- R5. `match_mode` đúng độ dài âm tiết (mục 5.3).
- R6. `replacement` đạt mục 5.5.
- R7. `rationale` không vượt nguồn (mục 5.6).
- R8. Hiệu lực văn bản đã kiểm (mục 5.4).
- R9. Không có mâu thuẫn chưa giải quyết giữa các nguồn.
- R10. Không dùng nguồn bậc 3 làm căn cứ.
- R11. Không chứa dữ liệu cá nhân của người cụ thể.
- R12. Changelog ghi: thêm/sửa/gỡ + lý do + nguồn (FR-ADM-002).
- Mục không có nguồn trích dẫn KHÔNG ĐƯỢC publish (FR-ADM-002).
- Khi publish: tạo `dict_versions` (version, checksum SHA-256, changelog) — FR-ADM-002, FR-DICT-001.
- Bộ phát hành phải đủ: toàn bộ mục severity 3 + câu bắt buộc cho gói Free (BR-003).

## 7. Cập nhật định kỳ
- Sàn đổi chính sách (RK-2): chạy lại tìm kiếm, so với bản đang hiệu lực; có thay đổi → tạo bản `draft` mới; không sửa trực tiếp bản `published`.
- Gỡ một mục = đặt `version_removed`, không xóa lịch sử.
- Không đồng bộ xuống app khi phiên đang `LIVE`; bản mới áp dụng từ phiên kế tiếp (FR-DICT-002).

## 8. Giới hạn trung thực
- Không viết hoặc hiển thị "đã được luật sư/cơ quan nhà nước rà soát", "đảm bảo tuân thủ pháp luật/chính sách sàn" (PD-05, BR-005, RK-6). Từ điển là "khuyến nghị an toàn".
- Không tự tạo dữ liệu từ điển trong thư mục agent; dữ liệu thật do pipeline sinh khi phát triển app.

## 9. Cách các agent dùng
- SWE.1: ghi quy tắc nguồn trích dẫn và độ dài khớp vào Section 2/Constraints của DictionarySync, LiveGuardian, PreCheck; NFR "nguồn trích dẫn từng mục" kiểm bằng Inspection; scenario kiểm: mục thiếu `source_ref` bị từ chối khi publish.
- SWE.2/SWE.3: `dict-delta` chỉ phát hành mục có status `published`; validator publish thực hiện checklist mục 6; các trường review nằm phía server.
- SWE.4: test cho validator publish (thiếu nguồn bị từ chối, severity 3 thiếu nguồn bậc 1 bị từ chối, trùng mục được hợp nhất theo severity cao nhất).
