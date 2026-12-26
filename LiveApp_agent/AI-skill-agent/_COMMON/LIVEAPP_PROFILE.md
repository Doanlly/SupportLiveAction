# LIVEAPP_PROFILE — Hồ sơ dự án (đọc ĐẦU TIÊN trước mọi skill)

> File này thay thế toàn bộ bối cảnh của dự án nguồn (lĩnh vực ô tô, khách hàng, tài liệu hệ thống, giao diện nền tảng); mọi dữ liệu của dự án nguồn đã bị xóa, không lưu trữ lại.
> Mọi agent trong thư mục `AI-skill-agent` PHẢI đọc file này trước, và KHÔNG được yêu cầu người dùng cung cấp bất kỳ tài liệu đặc tả ngoài nào (xem §6).
> Quyết định sản phẩm của chủ dự án nằm ở §3A — đọc kỹ trước khi viết bất cứ gì về giá, từ điển, pháp lý, API sàn, chi phí, rủi ro. Từ điển: xem thêm `DICTIONARY_RULES.md`.

## 1. Sản phẩm

| Mục | Giá trị |
|---|---|
| Tên | **Trợ lý Đạo diễn Livestream** (Livestream Director) — mã dự án **`LD`** |
| Loại | Dự án **cá nhân**, 1–2 người, không có khách hàng/OEM, không có tài liệu yêu cầu/kiến trúc cấp hệ thống do khách cấp |
| Nền tảng MVP | Android (API 28+, khuyến nghị 31+), chạy trên thiết bị thứ 2 đặt cạnh camera chính |
| Không làm | KHÔNG phát livestream; KHÔNG can thiệp app TikTok/Shopee/Facebook |
| 3 giai đoạn | Pre-Live (kịch bản AI, tiền kiểm, timeline) → Live (teleprompter theo giọng nói, guardian từ cấm, nhắc câu bắt buộc, đồng hồ đạo diễn, panic) → Post-Live (báo cáo) |
| Nguồn yêu cầu gốc | `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md` (ISO/IEC/IEEE 29148, mã FR-/NFR-/BR-/AC-/BG-/RK-/C-/A-) |
| Vai trò nguồn gốc | Tương đương "System Requirements" (SYS.2) trong quy trình ASPICE — là **đầu vào** của SWE.1, KHÔNG phải SWE.1 |

## 2. Quy trình (ASPICE rút gọn cho dự án cá nhân)

| Bước | Tên | Agent (thư mục) | Đầu ra chính |
|---|---|---|---|
| SWE.1 | Software Requirements Analysis (**SRS**) | `SWE1_Requirements_Analysis` | `docs/SWE.1/LD_SWE1_<Function>_SRS.md` |
| SWE.2 | Software Architectural Design (**SAD**) | `SWE2_Architecture_Design_Generator` | `docs/SWE.2/LD_SWE2_SAD_<Function>.md` |
| SWE.3 | Detailed Design + Code (**SDD / CD**) | `SWE3_Software_Detailed_Design` (+ `SWE3_Screen_Generator` cho UI Compose) | `docs/SWE.3/<Component>/LD_SWE3_SDD_<Component>.md` + `src/` |
| SWE.4 | Unit verification | `SWE4_UnitTest_Generator` | test code + báo cáo test |

Chuẩn nội dung tài liệu: **ISO/IEC/IEEE 29148** cho SRS; cấu trúc Use Case → Scenario (Given/When/Then) kế thừa từ SWE.1 gốc.

## 3. Quyết định công nghệ (đã chốt cho thiết kế; nguồn: SRS §11.3, Phụ lục E)

| Hạng mục | Quyết định | Ghi chú |
|---|---|---|
| Ngôn ngữ / UI | **Kotlin + Jetpack Compose (Material 3)** | Chủ dự án đã chốt Kotlin native (PD-02, trả lời câu hỏi D2); Flutter bị loại |
| Kiến trúc client | MVVM + Clean Architecture; `UiState` (StateFlow) · `UiEvent` (hành động người dùng UI→ViewModel, vào qua `onEvent`) · `UiEffect` (sự kiện MỘT LẦN ViewModel→UI: điều hướng/rung/snackbar; `Channel(BUFFERED).receiveAsFlow()`); Coroutines + Flow | Thay `LiveData`/`navigationEvent` của bản ô tô |
| DI | Hilt | |
| DB cục bộ | Room (SQLite), schema = SRS §7.1 | Offline-first |
| Backend | Supabase: Auth, Postgres (RLS), Edge Functions | Edge Functions: `generate-script`, `verify-purchase`, `rtdn-webhook`, `dict-delta` |
| AI | Chỉ gọi từ Edge Function (C-1); tên model cấu hình trong `app_config.ai_model` | |
| ASR | Interface `AsrEngine` + 2 adapter: `SpeechRecognizerAdapter`, `SherpaOnnxAdapter` | Chọn engine bằng POC tuần 1–2 |
| Dịch vụ nền | Foreground Service loại `microphone`, chỉ start khi app ở tiền cảnh (C-3) | |
| Thanh toán | Google Play Billing + xác minh server + RTDN (C-2); KHÔNG VietQR trong app | |
| Matcher | Module Kotlin thuần (BR-006/007), không phụ thuộc Android, tái dùng cho KMP | |
| Module client (Gradle) | `ui`, `live-engine`, `asr`, `matcher`, `dict-store`, `sync`, `billing` (+ `core` dùng chung) | Theo SRS Phụ lục E.1 |
| Phân tích tĩnh | detekt + ktlint + Android Lint | Thay công cụ phân tích tĩnh thương mại |
| Test | JUnit5 + MockK + Turbine + Robolectric; Compose UI Test; coverage Kover | Thay JUnit4/Mockito/JaCoCo |
| Build | Gradle Kotlin DSL, version catalog | |
| Package gốc | **`app.livedirector`** → `app.livedirector.<module>.<layer>` | Mặc định; đổi MỘT chỗ ở đây nếu cần |
| Ngôn ngữ tài liệu | **Song ngữ có quy ước**: câu chuẩn tắc (Description/Given/When/Then/Acceptance Criteria/NFR, `The SW shall …`, tên Interface/Method/Field, ID) viết **tiếng Anh** để máy và agent kế tiếp parse ổn định; phần diễn giải, ghi chú, lý do, câu hỏi QA viết **tiếng Việt**; chuỗi UI/từ cấm/câu bắt buộc trích **nguyên văn tiếng Việt** từ SRS nguồn | Chat với chủ dự án: tiếng Việt |

## 3A. Quyết định sản phẩm của chủ dự án (trả lời ngày 2026-12-13 cho 6 câu hỏi mở ở SRS nguồn Phụ lục D)

| Mã | Câu hỏi nguồn | Quyết định | Hệ quả bắt buộc cho agent | Trạng thái Q-prod |
|---|---|---|---|---|
| PD-01 | D1 Giá gói | Giá tạm đặt là tham số: **`PRICE_X1` = Pro tháng, `PRICE_X2` = Pro năm** (hai SKU Pro). Số tiền thật chưa chốt, điền sau | Không hard-code số tiền; 49k/69k/99k/590k và phép thử A/B của nguồn chỉ là đề xuất tham khảo, không phải yêu cầu. Giá hiển thị lấy từ `ProductDetails` của Play Billing. Entitlement chỉ phân biệt Free/Pro; id SKU là cấu hình | `✅ Answered` (số tiền là tham số điền sau, không chặn) |
| PD-02 | D2 Kotlin hay Flutter | **Kotlin native + Jetpack Compose**; Flutter bị loại | Lớp âm thanh/ASR viết native, không dùng plugin speech_to_text | `✅ Answered` |
| PD-03 | D3 Kênh bán web/mã kích hoạt (P2) | Chủ dự án chưa trả lời | Mặc định (ghi `ASSUMPTION`): KHÔNG có kênh web/mã kích hoạt trong phạm vi hiện tại, khớp C-2, FR-PAY-003 và PD-05; không hỏi lại trừ khi chủ dự án nêu | `⏭ T.B.D` (dùng mặc định, không hỏi lại) |
| PD-04 | D4 Ai biên tập từ điển | **Không có biên tập viên người; dùng AI tìm kiếm và phân tích** để dựng/cập nhật từ điển | (a) AI chạy ngoài APK (Edge Function `dict-delta` hoặc công cụ phía chủ dự án), tuân C-1. (b) FR-ADM-001/002 giữ nguyên workflow draft → reviewed → published; changelog và **nguồn trích dẫn cho từng mục là bắt buộc** (điểm tựa an toàn duy nhất khi không có người biên tập). (c) Mỗi mục từ có: nguồn (tên chính sách/URL), ngày kiểm tra, độ tin cậy, severity đề xuất. (d) Mục không có nguồn trích dẫn không được publish (FR-ADM-002); mục chỉ có nguồn bậc 2 tối đa severity 2. (e) Bước "reviewed" = chạy checklist trong `DICTIONARY_RULES.md` (không cần người). (f) FR-DICT-001/002 (delta, checksum, không đồng bộ khi LIVE) không đổi. Nội dung cần có, nguồn được phép, checklist: `DICTIONARY_RULES.md` | `✅ Answered` |
| PD-05 | D5 Luật sư rà soát | **Bỏ**, không thuê luật sư. Chuẩn pháp lý do agent **tự tìm trên mạng, chỉ từ nguồn chính thống, rồi thêm vào kèm trích dẫn** | Tuyên bố miễn trừ, thông báo xử lý dữ liệu (PDPL) và căn cứ pháp lý của từ điển lấy từ nguồn bậc 1 (`DICTIONARY_RULES.md` §2–3), ghi nguồn; không tìm được → `UNKNOWN`, không bịa. TUYỆT ĐỐI không viết "đã được luật sư/cơ quan rà soát" hay "đảm bảo tuân thủ pháp luật/chính sách sàn"; từ điển là "khuyến nghị an toàn" (A-5 của nguồn). NFR "Review pháp lý" kiểm bằng Inspection | `✅ Answered` |
| PD-06 | D6 API livestream Shopee | **Không đăng ký đối tác**. Khi thật sự cần API ngoài, agent tự tìm hiểu và chỉ dùng API chính thức, **miễn phí**, tài liệu công khai | Chưa xác minh được → `UNKNOWN` + Q-code, không tự khẳng định API tồn tại. Cấm thư viện không chính thức/reverse-engineering (SRS §11.4). C-4 vẫn hiệu lực. MVP không phụ thuộc API của sàn | `✅ Answered` |
| PD-07 | (nguyên tắc chung do chủ dự án nêu) | **Miễn phí trước (free-first), chạy trên máy trước (local-first), dùng bộ nhớ máy để mượt** | Xem các quy tắc P7a–P7e ngay dưới bảng | Quy tắc, không phải câu hỏi |
| PD-08 | (nguyên tắc chung do chủ dự án nêu) | **Rủi ro tạm bỏ qua; khi có người dùng thật mới tính** | Xem quy tắc P8 ngay dưới bảng | Quy tắc, không phải câu hỏi |
| PD-09 | (nguyên tắc chung do chủ dự án nêu, 2026-12-14) | **Chủ dự án chỉ lên ý tưởng; agent là người quyết định phương án thiết kế tốt nhất** (tự nghiên cứu, tự chọn). Chủ dự án duyệt theo gói: áp dụng tất cả hoặc không | Xem quy tắc P9 ngay dưới | Quy tắc, không phải câu hỏi |

Quy tắc PD-07 (áp dụng cho mọi agent):
- **P7a Free-first:** chỉ thiết kế với dịch vụ có gói miễn phí (Supabase free tier, API miễn phí, thư viện mã nguồn mở). Không đưa vào thiết kế thứ cần phí cố định; nếu buộc phải có thì ghi `Q-prod`.
- **P7b Local-first:** xử lý trên máy (Room, ASR on-device nếu máy có, matcher, từ điển, kịch bản đã tải). Dịch vụ từ xa chỉ cho Auth, đồng bộ, AI sinh kịch bản và xác minh mua hàng. Live Mode chạy hoàn toàn offline (đã có trong nguồn).
- **P7c Dùng bộ nhớ máy để mượt:** nạp từ điển vào cấu trúc tìm kiếm trong RAM (nguồn §7 đã dùng trie theo âm tiết) trước khi vào LIVE; cache LRU cho kịch bản/khối đã dựng; giữ trạng thái phiên trong RAM kèm checkpoint 5 giây; tránh cấp phát đối tượng trong vòng lặp matcher; xử lý `onTrimMemory`. **Ngân sách RAM chưa có số** → agent đề xuất một `ASSUMPTION` kèm nhãn "đo lại khi có thiết bị/người dùng thật"; không bịa số "đã đo"; không cần `Q-des`.
- **P7d Âm thanh:** bộ đệm âm thanh chỉ tồn tại tạm trong RAM, không ghi đĩa (BR-004).
- **P7e Hạn mức AI:** AI qua gói miễn phí có thể không đạt các con số của nguồn (Free 3 kịch bản/tuần, Pro 100/tháng, thời gian AI ≤30 giây p90, chi phí ≤17.000đ/user Pro). GIỮ số của nguồn, không tự đổi số, không hỏi/ghi `Q-spec` về khả năng đạt (thuộc P8).
- **P8 Rủi ro tạm bỏ qua (PD-08):** chưa có người dùng thật nên các rủi ro vận hành/quy mô (hạn mức AI gói miễn phí, ngân sách RAM, tải, chi phí, độ chính xác của từ điển AI, báo động giả ở quy mô lớn, OEM diệt tiến trình…) KHÔNG được dùng làm lý do để thêm yêu cầu, thêm scenario, dừng việc hay hỏi chủ dự án. Cách xử lý: RK-1..RK-6 của nguồn chỉ được liệt kê trong Traceability với nhãn `Deferred-Risk (PD-08)` (giữ kiểm phủ 0 UNCOVERED); không viết UC/scenario riêng cho RK; tối đa một dòng `Deferred-Risk` trong QA Log khi cần. KHÔNG thuộc diện hoãn: ràng buộc cứng C-1..C-4, BR-004, BR-005, mọi FR/NFR/AC/BR của nguồn (đó là yêu cầu, không phải rủi ro) và quy tắc trung thực của PD-05. Khi có người dùng thật, chủ dự án sẽ yêu cầu mở lại.

Quy tắc PD-09 (áp dụng cho mọi agent) — vai trò của chủ dự án và của agent:
- **P9a Ý tưởng → quyết định của agent.** Khi chủ dự án nêu ý tưởng hay chức năng mới (kể cả ý mơ hồ, ví dụ "chức năng hay có ở app Trung Quốc"), agent tự nghiên cứu (web, tài liệu chính thức của nền tảng, app tương tự), tự chọn phương án tốt nhất và nêu lý do. KHÔNG hỏi lại từng chi tiết, KHÔNG trả về danh sách câu hỏi lựa chọn cho chủ dự án.
- **P9b Trình bày thành MỘT gói đề xuất** ghi ở `docs/SWE.1/PROPOSALS.md` (mã `PROP-nn`, trạng thái `Proposed`). Mỗi mục có: quyết định của agent (ADOPT, hoặc ADOPT-LATER cho P2/P3), ưu tiên (MVP/P2/P3), lý do, nguồn, chi phí và rủi ro, ràng buộc bị chạm, Function bị ảnh hưởng. Mục agent loại được liệt kê riêng kèm lý do ngắn; chúng không thuộc gói cần duyệt.
- **P9c Chủ dự án duyệt cả gói** (áp dụng tất cả hoặc không; được phép loại bớt mục, agent không cần hỏi). Khi còn `Proposed`: KHÔNG sửa SRS, QA Log hay thiết kế vì gói đó. Khi được duyệt: đổi trạng thái thành `Approved`, cập nhật SRS (UC/scenario mới hoặc sửa), ghi `A-nnn` trong QA Log ("chủ dự án duyệt PROP-nn ngày …") và cập nhật `status.md`.
- **P9d Căn cứ.** Khẳng định về nền tảng, luật hay dịch vụ phải có nguồn đã mở, hoặc ghi rõ "chưa kiểm chứng"; không bịa. Trang giới thiệu của app khác chỉ chứng minh tính năng tồn tại, không chứng minh chất lượng. Pháp lý theo PD-05 (nguồn chính thống).
- **P9e Giới hạn quyền quyết định.** Agent KHÔNG tự quyết mà phải đánh dấu "Cần chủ dự án" ngay trong gói: (1) số tiền/giá (PD-01); (2) đổi ràng buộc cứng C-1..C-4, BR-004, BR-005 hoặc các quyết định PD-01..PD-08 (mặc định đề xuất phải tuân theo chúng; mục nào buộc phải đổi thì ghi rõ "Đổi ràng buộc"); (3) việc phát sinh chi phí cố định hoặc đưa dữ liệu người dùng ra dịch vụ bên ngoài ngoài phạm vi SRS đã cho phép; (4) hành động không thể đảo ngược (xóa dữ liệu, xuất bản, gửi thư/tin). Mục sửa yêu cầu của tài liệu nguồn (ví dụ đổi mã màu §6) ghi "Đổi nguồn".
- **P9f Không gửi gì.** Gói đề xuất chỉ là văn bản cục bộ; việc dán/gửi do chủ dự án tự làm.

## 4. Ràng buộc cứng lấy từ SRS (mọi thiết kế PHẢI tuân thủ)

- **C-1** Không nhúng API key AI trong APK. **C-2** Thanh toán số chỉ qua Play Billing. **C-3** Micro FGS chỉ start khi foreground. **C-4** Không đọc dữ liệu từ app TikTok/Shopee/Facebook.
- **BR-004** Không lưu âm thanh dưới mọi hình thức; không gửi transcript lên server khi chưa có đồng ý FR-ACC-003(b).
- **NFR-PERF-001** partial ASR → cảnh báo từ cấm ≤ 300 ms (p95). Live Mode chạy hoàn toàn offline.
- **Danh sách "KHÔNG mặc định là đúng"** (SRS Phụ lục E.4): tắt beep bằng `STREAM_SYSTEM`; tiếng Việt on-device có sẵn trên mọi máy; có API comment của TikTok; được dùng VietQR trong app.
- Mã trạng thái phiên: `DRAFT, READY, PRECHECK, LIVE, PAUSED_MANUAL, PAUSED_INTERRUPTED, FALLBACK, ENDED, REPORTED, RECOVERABLE`.

## 5. Bố cục workspace (quy ước thống nhất cho mọi agent)

```
C:\AZ_Project\LiveApp\
├── Đặc tả yêu cầu ... .md             ← nguồn gốc (read-only)
├── SESSION_HANDOFF.md                 ← tri thức liên session
├── AI-skill-agent\                    ← bộ agent/skill (thư mục này)
├── docs\
│   ├── SWE.1\   LD_SWE1_<Function>_SRS.md ; _work\ (inventory, traceability) ; QA\
│   ├── SWE.2\   LD_SWE2_SAD_<Function>.md ; QA\
│   ├── SWE.3\<Component>\  LD_SWE3_SDD_<Component>.md ; QA\
│   └── REVIEW\  <Component>_DD_Review.md …
└── src\                               ← dự án Android (Gradle multi-module)
```

Mỗi agent làm việc trong thư mục của nó (`AI-skill-agent\<agent>\`) và đọc/ghi `docs\` + `src\` của workspace qua đường dẫn tương đối `../../docs`, `../../src`
(hoặc đường dẫn tuyệt đối do người dùng chỉ định). `input/`, `output/` bên trong agent chỉ là **vùng đệm**, nguồn sự thật là `docs\`.

## 6. Quy tắc "KHÔNG CÓ TÀI LIỆU ĐẶC TẢ NGOÀI → TỰ NGHĨ VÀ THIẾT KẾ"

Các agent nguồn luôn dừng lại hỏi người dùng cung cấp: đặc tả thao tác dạng Excel, sơ đồ chuyển màn hình, đặc tả giao diện nền tảng, thư viện nhị phân của khách, kho mã của khách, tài liệu yêu cầu cấp hệ thống, quy tắc đặt tên feature của khách. **Dự án này không có những thứ đó.** Quy tắc thay thế:

1. **Không dừng để xin tài liệu không tồn tại.** Nguồn duy nhất cần có: SRS nguồn gốc (§1) → SWE.1 → SWE.2 → SWE.3, cộng với `LIVEAPP_PROFILE.md`.
2. **Tự thiết kế** phần còn thiếu (giao diện, signature, luồng màn hình, tên component, cấu trúc package), dựa trên SRS + quyết định công nghệ §3 + thực tiễn Android/Kotlin chuẩn.
3. Mỗi quyết định tự thiết kế phải được ghi vào **QA Log** dưới dạng `ASSUMPTION` (mã `A-nnn`: quyết định, lý do, phương án bị loại, ảnh hưởng). Giữ giao thức `qa-log` gốc, đổi nhãn `T.B.D` → `ASSUMPTION` khi agent tự quyết được; chỉ giữ `T.B.D` khi đó là **quyết định sản phẩm chưa được chủ dự án trả lời** (hiện gần như không còn: 5/6 câu Phụ lục D đã trả lời; kênh bán web PD-03 chưa trả lời nhưng đã có mặc định; số tiền thật của PRICE_X1/PRICE_X2 là tham số điền sau — xem §3A, KHÔNG hỏi lại).
4. Người dùng (chủ dự án) duyệt ở các điểm HITL như quy trình gốc; agent đề xuất sẵn phương án khuyến nghị thay vì hỏi mở.
5. Không bịa số liệu pháp lý/chính sách sàn: trích đúng mã tham chiếu `R1…R5`, `[n]` của SRS nguồn, hoặc ghi "chưa xác minh".

## 7. Chính sách đầu ra: TEXT-ONLY

Xem `TEXT_ONLY_OUTPUT_POLICY.md`. Tóm tắt: mọi tài liệu sinh ra là **Markdown thuần văn bản/bảng**; KHÔNG sinh `.puml/.png/.svg/mermaid`. Phương pháp luận về sequence/class/component/state **vẫn giữ trong skill** nhưng kết xuất ở dạng bảng văn bản.
