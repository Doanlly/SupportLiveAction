# PROP01 APPLY BRIEF — áp dụng gói PROP-01 vào SRS SWE.1 (dành cho agent con)

Chủ dự án đã duyệt **toàn bộ 15 mục của PROP-01 ngày 2026-12-14** ("Áp dụng tất cả PROP-01 vào SRS"). PROP-01 từ nay là yêu cầu đã duyệt (nhãn "Đổi nguồn" / "Cần chủ dự án" xem §0 G6). Bạn **sửa và viết thêm** vào file SRS đã có (không viết lại từ đầu) cho (các) Function được giao ở §7, rồi tự kiểm.

Đây là tài liệu **bổ sung** cho `WRITING_BRIEF.md` (cùng thư mục): mọi quy tắc ở WRITING_BRIEF §2–§7 (TEXT-ONLY, định dạng scenario, ngôn ngữ, Dependency, QA, tự kiểm, báo cáo) vẫn áp dụng. Mâu thuẫn → tài liệu này thắng. Không có chủ dự án để hỏi: thiếu dữ kiện → tự quyết + ghi `ASSUMPTION` (§9). Tuyệt đối không dùng `AskUserQuestion`, không gửi gì ra ngoài, không dùng mạng, không đọc/ghi `C:\AProject\AI-Agents`.

Đường dẫn: `OUT` = `C:\AZ_Project\LiveApp\docs\SWE.1`; `AGENT` = `C:\AZ_Project\LiveApp\AI-skill-agent`; `SCR` = thư mục tạm của phiên điều phối (script kiểm tra và bản sao lưu trước khi sửa; không nằm trong gói gửi đi).

## 0. Quy tắc chung (G1–G14)

- **G1 Sở hữu file.** Chỉ sửa file SRS và file QA part (`OUT\QA\_parts\<Function>_QA.md`) của Function bạn được giao. KHÔNG sửa: SRS nguồn, `OUT\QA\LD_SWE1_QA_Log.md`, `OUT\PROPOSALS.md`, `OUT\_work\*`, `AGENT\*`, file của agent khác. Đọc được mọi file.
- **G2 Không đổi ID có sẵn.** Không xóa/đổi tên/đánh số lại UC, scenario, NFR, Condition, Entity, Interface, T-STM đã có (đã được file khác và đồ thị phụ thuộc tham chiếu). Chỉ thêm mới hoặc sửa nội dung. Scenario mới trong UC có sẵn: dùng số tiếp theo lớn nhất của loại đó (kể cả khi chèn giữa file). UC mới: dùng **đúng ID ở §3**. **Mọi UC mới phải có `…_SC_MAIN_001`** (file khác sẽ trích nó). Một UC không quá 13 scenario (W-UC-SIZE): nếu đầy, tạo UC mới với số kế tiếp trong cùng Feature và nêu trong báo cáo (chỉ được nếu file khác không phải trích nó).
- **G3 Định dạng.** File SRS dùng **CRLF**; QA part và QA Log dùng **LF**. Giữ cách viết ô trống của chính file (`| |` hoặc `|  |`). Sau mỗi đợt sửa chạy `py -3 -I SCR\eol.py fix <file>` rồi `py -3 -I SCR\eol.py check <file>` (phải `OK`). Công cụ Edit có thể chèn LF trần vào file CRLF; `eol.py fix` sửa lại. Script Python có chuỗi tiếng Việt: viết bằng công cụ Write, chạy `py -3 -I -X utf8`. Không dùng lệnh `python` (shim của Microsoft Store).
- **G4 UC P2/P3 viết gọn nhưng đầy đủ** (chủ dự án muốn áp dụng tất cả). Mỗi UC P2/P3: dòng `Description: The SW shall …` (một câu); ngay dưới các tiêu đề thêm dòng tiếng Việt `Business Rule: Phát hành P2 (PROP-01/B2) — không thuộc MVP; không chặn việc phát hành MVP.` (P3 tương tự); 3–5 scenario (MAIN + ALTERNATE/EDGE/EXCEPTION chỉ khi có hành vi thật; loại trống ghi `None. <lý do>`); mọi scenario của UC P2/P3 có `Priority` = `Low`. UC MVP chọn `Critical/High/Medium` theo guideline §4. §6 thêm hàng `| PROP-01/B2 (Release P2) | <UC ID> |`.
- **G5 Source reference.** Mỗi scenario mới hoặc sửa phải trích ≥1 mã nguồn thật (FR-/NFR-/BR-/AC-/C-… mã gần nhất, xem `OUT\_work\source_inventory.md`) kèm trích ngắn, **và** một dòng `PROP-01/<mục>: <ý ngắn> (chủ dự án duyệt 2026-12-14)`. KHÔNG đặt mã `A-nnn` hay `A-Fnn-nnn` trong Source reference (trùng mã A-1..A-6 của nguồn, làm hỏng kiểm phủ).
- **G6 Nhãn "Đổi nguồn".** A1 (đăng nhập không còn là cổng bắt buộc) và B0 (bảng màu §6) khác SRS nguồn; PROP-01 đã duyệt thắng nguồn. Ghi `Business Rule: Đổi nguồn (PROP-01/A1: …)` ở UC chính của mục đó, và một dòng `A-Fnn-nnn` trong QA part. Không sửa SRS nguồn. Nhãn "Cần chủ dự án" (A2, A4, B7): ghi `Q-spec-Fnn-nn` hoặc dùng tham số cấu hình §5; không chặn việc.
- **G7 Trung thực kỹ thuật.** Chỉ ghi dữ kiện Android/Supabase/Play bạn biết chắc; không chắc → `UNKNOWN` + `Q-spec-Fnn-nn`. Không bịa số hiệu luật/điều khoản; không viết "đã được rà soát pháp lý", "đảm bảo tuân thủ" (PD-05). Không nêu giá tiền (PD-01). Tỷ lệ tương phản ghi ở §6 là do điều phối tính bằng công thức độ chói WCAG: `Verification` = `Analysis`; ngưỡng 4,5:1 (AA chữ thường) và 3:1 (thành phần không phải chữ) là kiến thức chung, ghi `ASSUMPTION` + `UNKNOWN` ở nơi cần.
- **G8 Số mới.** Không đổi số của nguồn (P7e). Số mới (trần, mức rung, độ dài…) → `ASSUMPTION`. Số đã chốt trong tài liệu này (300 câu, 3 kịch bản, 1,0/1,3/1,6, mã màu) dùng nguyên.
- **G9 Tham số cấu hình** (đặt tên, KHÔNG viết địa chỉ/URL thật): xem §5.
- **G10 Chuỗi UI** dùng đúng nguyên văn ở §4 ở mọi file (dấu nháy kép, tiếng Việt). Chuỗi mới ngoài bảng do agent sở hữu UC đặt; nếu một chuỗi xuất hiện ở ≥2 file, nó phải có trong §4 (nếu bạn cần chuỗi chung mới, ghi vào báo cáo cuối để điều phối thêm; đừng tự trùng lặp khác nhau).
- **G11 Cụm Given chuẩn** (dùng đúng nguyên văn tiếng Anh để Dependency khớp): `the user is in guest mode (no signed-in account)` và `the user is signed in`.
- **G12 Hướng tham chiếu chéo (tránh vòng).**
  - Chủ cài đặt/nguồn (F01, F14, F02-import, F05) chỉ trích **ID có sẵn** của file khác (không trích scenario mới của bên tiêu thụ).
  - Bên tiêu thụ (F03, F04, F07, F08, F09, F10, F12, F13, F05→F14…) trích `<UC mới>_SC_MAIN_001` của chủ (§3) — luôn tồn tại. Không trích scenario khác (không phải MAIN_001) của UC mới thuộc file khác.
  - Dependency của scenario mới dùng ngữ pháp **chuẩn** (xem Dependency playbook): `None` hoặc `<SC_ID> (State|Data|Activation|Service) — <một dòng Given của CHÍNH scenario này, nguyên văn>`; mục ngăn bởi `; `; NFR: `<NFR_ID> (NFR-<Cat>) — …`. Đừng sửa ô Dependency kiểu cũ (ID trần) của scenario có sẵn, trừ khi bạn sửa chính scenario đó.
- **G13 Mã Q.** Ghi chú `⚠️ Not yet confirmed (Qn)` mới dùng số = (lớn nhất đang có trong file) + 1 dù chèn giữa file (không cần đánh số lại; thứ tự theo vị trí không bắt buộc ở lần sửa này). Ghi chú Q chỉ tồn tại vì Q-spec-01 (màu) hoặc vì hành vi vừa được PROP-01 chốt → đổi thành dòng `Đã chốt (PROP-01/<mục>): <kết quả>` KHÔNG mang mã Qn; để trống số Qn cũ (không đánh số lại), và đánh dấu dòng tương ứng trong QA part là `Closed (PROP-01/…)`.
- **G14 Tối thiểu hóa thay đổi.** Chỉ sửa chỗ PROP-01 buộc phải sửa; không "cải thiện" nội dung không liên quan, không thay đổi số liệu nguồn, không phình số scenario. Nếu phát hiện lỗi cũ không liên quan, ghi vào báo cáo, đừng sửa.

## 1. Đọc theo thứ tự (BẮT BUỘC; đọc có chọn lọc để tiết kiệm)
1. `OUT\_work\WRITING_BRIEF.md` (đọc hết) và tài liệu này (đọc hết).
2. `OUT\PROPOSALS.md` mục 3 (đặc tả từng mục A1…C3, dòng 38–114) và mục 2 (điều tra) — chỉ để hiểu lý do.
3. `AGENT\_COMMON\LIVEAPP_PROFILE.md` §3A (PD-01..PD-09) và §4 (ràng buộc cứng C-1..C-4, BR-004, BR-005); `AGENT\_COMMON\TEXT_ONLY_OUTPUT_POLICY.md` (nhanh).
4. File SRS bạn sở hữu: đọc **mục lục, Section 1–2 (Entity/Interface/T-STM), danh sách UC/Condition**, rồi đọc kỹ từng UC bạn sẽ sửa (dùng `Grep -n` + `Read` có `offset/limit`; không cần đọc hết các UC không liên quan). Đọc file QA part của bạn (cột và số `A-Fnn-nnn` hiện có).
5. Các mục nguồn liên quan (đọc nguyên văn): `C:\AZ_Project\LiveApp\Đặc tả yêu cầu phần mềm Trợ lý Đạo diễn Livestream v1.0_ Tuân thủ, ASR và lộ trình MVP Android.md` — FR/AC/BR/NFR của function bạn, §5.1 (S01–S14), §5.2, §6, BR-003 (dòng ~381).
6. `AGENT\SWE1_Requirements_Analysis\guideline\SWE1_SRS_Writing_Guideline.md` §4 (phân loại scenario) và §6 khi cần; bắt chước cấu trúc UC/scenario của **chính file bạn sở hữu** (sao một UC tương tự rồi sửa).

## 2. Mô hình chung của PROP-01 (mọi agent phải hiểu)

**Hai chế độ dùng app:** *guest* (chưa đăng nhập, dùng cục bộ) và *signed in* (đã đăng nhập). Chế độ khách là mặc định lựa chọn ở S02 ("Dùng thử không cần đăng nhập"), **không** phải đăng nhập ẩn danh của Supabase: không có bản ghi nào trên máy chủ cho khách, không có JWT.

| | Khách (guest) | Đã đăng nhập |
|---|---|---|
| Phiên, sản phẩm, kịch bản (tay / mẫu / nhập tệp / dán), tiền kiểm, timeline, Live, báo cáo, luyện tập, cài đặt | **Dùng được**, mọi thứ lưu cục bộ | Dùng được; đồng bộ theo F01 UserDataSync |
| Đồng bộ từ điển (dữ liệu công khai, chỉ đọc) | **Dùng được** (không cần JWT; F12 xác nhận) | Dùng được |
| Sinh kịch bản AI (F03) | **Cần đăng nhập** (JWT + hạn mức ở máy chủ) | Dùng được |
| Mua/khôi phục gói Pro (F13) | **Cần đăng nhập** (quyền lợi gắn tài khoản) | Dùng được |
| Đồng bộ dữ liệu người dùng lên máy chủ | Không có (không gì rời khỏi máy) | Có |
| Gói | **Free** (BR-003 áp dụng cục bộ: 30 phút/phiên, lưu 3 kịch bản, luật Free…) | Free hoặc Pro |

**Quy tắc sở hữu dữ liệu cục bộ (G-DATA, để máy dùng chung không lộ dữ liệu):**
- Mọi bản ghi cục bộ (phiên, kịch bản, báo cáo, từ khóa riêng…) có chủ: một tài khoản, hoặc "khách" (không chủ). Mỗi chế độ chỉ thấy bản ghi của chủ hiện tại (khách thấy bản không chủ; tài khoản X thấy bản của X).
- Khi khách đăng nhập (UC `LD_AccountAuth_UC_005`) mà có bản ghi không chủ: hỏi `"Thêm dữ liệu trên máy vào tài khoản này?"` → `"Thêm"`: bản ghi chuyển chủ sang tài khoản, **không bao giờ ghi đè** dữ liệu sẵn có của tài khoản (trùng → giữ cả hai); `"Không thêm"`: giữ nguyên không chủ, chỉ thấy khi ở chế độ khách. Không có bản ghi không chủ → không hỏi.
- Đăng xuất (UC `LD_AccountAuth_UC_006`) hỏi `"Giữ dữ liệu trên máy"` (mặc định: bản ghi của tài khoản ở lại máy nhưng ẩn cho tới khi chính tài khoản đó đăng nhập lại) hoặc `"Xóa dữ liệu trên máy"` (xóa bản ghi cục bộ của tài khoản; bản trên máy chủ không đổi). Đăng xuất cũng xóa bộ nhớ đệm quyền lợi Pro của tài khoản đó khỏi máy.
- Giới hạn Free (BR-003) tính theo chủ. Khi gộp (UC_005) làm vượt giới hạn: giữ tất cả bản ghi, chặn **tạo mới** tới khi dưới giới hạn (tái dùng hành vi "vượt giới hạn/hạ gói" đã có ở F02/F13; F01 trích ID sẵn có, ghi `ASSUMPTION`).

**Màu (B0, áp dụng cho Live Mode — nền `#000000`):** dòng đã đọc `#9CA3AF` (8,27:1); chữ nguy hiểm `#FF6B6B` (7,57:1); viền, vạch, nền KHÔNG chứa chữ của màu nguy hiểm giữ `#DC2626` (4,35:1, thành phần không phải chữ, ngưỡng 3:1); không bao giờ để chữ nằm trên nền `#DC2626` trong Live. `#FFFFFF` 21,00:1; `#FBBF24` 12,58:1; `#60A5FA` 8,26:1 giữ nguyên. Mã `#6B7280` **không còn** là token của SRS (chỉ được nhắc trong Business Rule "Đổi nguồn" ở F14 và trong QA part để giải thích việc thay). Màn S07 (Pre-Live, không phải Live) vẫn dùng `#DC2626` làm nền đánh dấu severity 3 (FR-PRE-002), chữ trên đó tối thiểu 4,5:1.

**Màn hình theo chủ đề (B1):** S10 (Live) và S14 (Luyện tập, mô phỏng Live) luôn **Pure Black**, không đổi theo chủ đề; mọi màn còn lại (S01–S09, S11–S13) theo chủ đề "Theo hệ thống/Sáng/Tối".

## 3. ID mới đã chốt (bảng hợp đồng giữa các file)

| UC mới (đều có `_SC_MAIN_001`) | Mục | Mục tiêu một câu | Owner (file) | Release |
|---|---|---|---|---|
| `LD_AccountAuth_UC_004` | A1 | Dùng app ở chế độ khách (S02 → S03), gồm cổng đăng nhập cho tính năng cần tài khoản | F01 | MVP |
| `LD_AccountAuth_UC_005` | A1 | Khách đăng nhập: gộp dữ liệu cục bộ vào tài khoản | F01 | MVP |
| `LD_AccountAuth_UC_006` | A3 | Đăng xuất (giữ/xóa dữ liệu trên máy) | F01 | MVP |
| `LD_AccountAuth_UC_007` | A3 | Xem mục "Tài khoản" trong S12 (email/phương thức, gói, đăng xuất, xóa, đồng ý) | F01 | MVP |
| `LD_AccountAuth_UC_008` | A4 | Mở trang web xin xóa tài khoản | F01 | MVP |
| `LD_LocalData_UC_001` | B6 | Sao lưu dữ liệu ra tệp JSON | F01 | P2 |
| `LD_LocalData_UC_002` | B6 | Khôi phục dữ liệu từ tệp JSON | F01 | P2 |
| `LD_LocalData_UC_003` | B6 | Xuất dữ liệu cá nhân | F01 | P2 |
| `LD_LocalData_UC_004` | B6 | Xem dung lượng và dọn dữ liệu cũ | F01 | P2 |
| `LD_AppTheme_UC_001` | B1 | Chọn chủ đề Theo hệ thống/Sáng/Tối | F14 | MVP |
| `LD_AppTheme_UC_002` | B2 | Chọn bảng màu / "Màu theo hình nền" | F14 | P2 |
| `LD_DisplaySettings_UC_004` | B3 | Chọn màu chữ teleprompter và giãn dòng | F14 | P2 |
| `LD_AppLanguage_UC_001` | B4 | Chọn ngôn ngữ giao diện (Tiếng Việt/English) | F14 | P2 |
| `LD_AlertFeedback_UC_001` | B5 | Bật/tắt rung (3 mức) và âm "Ting" | F14 | P2 |
| `LD_AboutSupport_UC_001` | B7 | Xem "Về ứng dụng" (phiên bản, chính sách, điều khoản, giấy phép, xem lại hướng dẫn) | F14 | MVP |
| `LD_AboutSupport_UC_002` | B7 | Gửi phản hồi qua email soạn sẵn | F14 | MVP |
| `LD_PersonalKeywords_UC_001` | C2 | Quản lý từ khóa riêng (thêm/sửa/xóa) | F14 | P2 |
| `LD_TemplateLibrary_UC_005` | C1 | Nhập kịch bản bằng dán hoặc chọn tệp `.md`/`.txt` | F02 | MVP |
| `LD_EffectiveRules_UC_002` | C2 | Hợp nhất từ khóa riêng vào bộ luật hiệu lực | F05 | P2 |
| `LD_Rehearsal_UC_002` | C3 | Nghe thử kịch bản bằng giọng đọc của máy | F10 | P3 |

Feature mới (tên duy nhất toàn dự án): `LocalData` (F01), `AppTheme`, `AppLanguage`, `AlertFeedback`, `AboutSupport`, `PersonalKeywords` (F14). Mỗi Feature mới là một mục `3.x` mới; cập nhật bảng registry trong Section 1/2 của file nếu file có nhắc.

Tên chuẩn của Interface dùng chung (dùng lại khi cần): `IF-FILE-PICKER` (bộ chọn tệp của Android, không cần quyền lưu trữ), `IF-CLIPBOARD`, `IF-BROWSER`, `IF-EMAIL-CLIENT` (ứng dụng email của máy), `IF-TTS`, `IF-CREDENTIAL-MANAGER`, `IF-SMTP`, `IF-DELETION-WEB`.

## 4. Chuỗi UI đã chốt (nguyên văn, dấu nháy kép)

| Ngữ cảnh | Chuỗi |
|---|---|
| S02 nút chế độ khách | "Dùng thử không cần đăng nhập" |
| Cổng đăng nhập (khách chạm tính năng cần tài khoản) | thông báo "Cần đăng nhập để dùng tính năng này"; nút "Đăng nhập" và "Để sau"; sau khi đăng nhập xong app quay lại đúng màn trước đó |
| Mục S12 cho khách | "Bạn đang dùng chế độ khách" + nút "Đăng nhập" |
| Gộp dữ liệu khi khách đăng nhập | "Thêm dữ liệu trên máy vào tài khoản này?" — nút "Thêm", "Không thêm" |
| Đăng xuất | tiêu đề "Đăng xuất?"; lựa chọn "Giữ dữ liệu trên máy" (mặc định), "Xóa dữ liệu trên máy"; nút "Đăng xuất", "Hủy" |
| Liên kết xin xóa qua web (A4) | "Xin xóa tài khoản qua web" |
| Các mục S12 (thứ tự) | "Tài khoản", "Giao diện", "Phản hồi cảnh báo", "Ngôn ngữ", "Từ khóa riêng", "Dữ liệu của tôi", "Quyền riêng tư", "Về ứng dụng" |
| Chủ đề | "Theo hệ thống" (mặc định), "Sáng", "Tối" |
| Màu theo hình nền | "Màu theo hình nền" |
| Màu chữ teleprompter | "Trắng" `#FFFFFF`, "Vàng nhạt" `#FFF59D`, "Xanh lá nhạt" `#A5D6A7` |
| Giãn dòng | "Gọn" 1,0; "Vừa" 1,3; "Rộng" 1,6 |
| Ngôn ngữ | "Tiếng Việt", "English" |
| Phản hồi cảnh báo | "Rung", "Âm Ting"; mức "Nhẹ", "Vừa", "Mạnh" |
| Về ứng dụng | "Chính sách riêng tư", "Điều khoản sử dụng", "Giấy phép mã nguồn mở", "Xem lại hướng dẫn nhanh", "Gửi phản hồi" |
| Nhập kịch bản (C1) | nút "Nhập kịch bản"; hai lựa chọn "Dán văn bản", "Chọn tệp" |
| Lỗi nhập kịch bản | "Tệp trống", "Tệp quá lớn", "Không đọc được tệp (sai mã hóa)", "Vượt giới hạn gói Free" |
| Từ khóa riêng | nhãn "từ do bạn thêm" (hiển thị ở tiền kiểm và cảnh báo Live); mục S12 "Từ khóa riêng" |
| Nghe thử (C3) | nút "Nghe thử" và "Dừng" |
| Sao lưu / khôi phục / xuất | "Sao lưu dữ liệu", "Khôi phục dữ liệu", "Xuất dữ liệu cá nhân", "Dung lượng và dọn dữ liệu" |

## 5. Tham số cấu hình (do chủ dự án cung cấp sau; viết tên, KHÔNG viết giá trị)
`FEEDBACK_EMAIL` (nhận phản hồi, B7), `PRIVACY_POLICY_URL`, `TERMS_URL` (B7), `ACCOUNT_DELETION_URL` (trang web xóa tài khoản, A4), `DELETION_REQUEST_EMAIL` (hộp thư nhận yêu cầu xóa, A4), `SMTP_PROVIDER` (nhà cung cấp SMTP của email OTP, A2), `PRICE_X1`/`PRICE_X2` (đã có). Trong SRS: ghi là tham số, kèm `Q-spec` "chủ dự án cung cấp giá trị trước khi phát hành" (không chặn việc).

## 6. Đặc tả từng mục (15 mục)

**A1 Chế độ khách (MVP, Đổi nguồn; F01, F02, F03, F12, F13).** Theo §2. F01: T-STM thêm trạng thái khách (đặt tên trạng thái do bạn quyết, đủ lối vào/ra: S02 → khách; khách → đăng nhập; đăng xuất → S02; khởi động lại khi đang khách → S03); mở app lần đầu: onboarding (S01) → S02 → khách hoặc đăng nhập; màn đồng ý riêng (FR-ACC-003) vẫn hiện trước lần dùng micro đầu tiên, quyết định lưu cục bộ, không gì gửi lên máy chủ; sau khi đăng nhập quyết định được ghi lên tài khoản chỉ khi người dùng xác nhận ở màn đồng ý của tài khoản. `Business Rule: Đổi nguồn` ở UC_004. UserDataSync: khách không đồng bộ gì (kịch bản EDGE/Inspection: 0 lời gọi bảng người dùng). F02: giới hạn Free áp dụng như nhau cho khách (một scenario hoặc AC + trích BR-003). F03: scenario cổng đăng nhập ở UC tạo kịch bản (không gọi `generate-script`). F13: scenario cổng đăng nhập ở UC mua/khôi phục; quyền lợi của khách = Free; đăng xuất xóa bộ nhớ đệm quyền lợi. F12: đồng bộ từ điển không cần đăng nhập — sửa Given "đã đăng nhập" ở các UC đồng bộ của app (admin vẫn phải đăng nhập) và ghi `Q-spec` về chính sách đọc ẩn danh phía máy chủ.

**A2 Cách đăng nhập khả thi (MVP, Cần chủ dự án; F01).** Giữ hai cách (email OTP, Google). Google qua Credential Manager (Android); email OTP gửi bằng SMTP riêng (`SMTP_PROVIDER`), giới hạn gửi mặc định của Supabase khi dùng SMTP riêng là 30 email/giờ cho cả dự án và chỉnh được (nguồn: PROPOSALS §2 mục 2, chưa kiểm chứng trực tiếp trong lần này → `UNKNOWN` ở Technical Feasibility cho số liệu, `FEASIBLE` cho cơ chế). Thêm scenario EXCEPTION "máy chủ từ chối gửi email OTP vì quá giới hạn" (người dùng thấy thông báo thử lại sau, 0 mã gửi; không tạo trạng thái đăng nhập), Interface `IF-CREDENTIAL-MANAGER`, `IF-SMTP`, khối Section 5 (Credential Manager cần Google Play services và tài khoản Google trên máy; email OTP cần mạng). Không thêm SMS/Zalo/Facebook/passkey (đã loại, §4 PROPOSALS).

**A3 Đăng xuất và mục Tài khoản (MVP; F01, F14).** UC_006: xác nhận → đăng xuất cục bộ luôn thành công kể cả offline; lỗi thu hồi phiên phía máy chủ không giữ người dùng ở trạng thái đã đăng nhập; còn thay đổi chưa đồng bộ mà chọn "Xóa dữ liệu trên máy" → cảnh báo mất N thay đổi (EDGE); không khả dụng khi có phiên đang `LIVE` (nêu sự kiện làm điều khiển vô hiệu theo guideline §4; S12 không mở được từ Live). UC_007: hiển thị email hoặc phương thức đăng nhập, gói hiện tại (Free/Pro), nút đăng xuất, xóa tài khoản (UC_003 có sẵn), "Xin xóa tài khoản qua web" (UC_008), quản lý đồng ý (ConsentPrivacy có sẵn); chế độ khách: "Bạn đang dùng chế độ khách" + "Đăng nhập", gói hiển thị Free. F14 chỉ ghi vị trí/thứ tự mục "Tài khoản" trong S12 (bảng §4) và trích `LD_AccountAuth_UC_007_SC_MAIN_001`.

**A4 Trang web xin xóa tài khoản (MVP, Cần chủ dự án; F01).** UC_008: app mở `ACCOUNT_DELETION_URL` bằng trình duyệt (`IF-BROWSER`); không có mạng → thông báo, không crash; liên kết cũng nằm ở mục Dữ liệu của S12 hoặc mục Tài khoản (chọn một, ghi giả định). Yêu cầu về nội dung trang (là sản phẩm ngoài app → mục 2.2/Interface `IF-DELETION-WEB` + một scenario `Inspection`): nêu tên app, cách xin xóa, dữ liệu bị xóa, thời hạn ≤30 ngày (FR-ACC-002), xác minh yêu cầu bằng email gửi tới `DELETION_REQUEST_EMAIL`; liên kết khai trong biểu mẫu Data safety của Google Play (mục phát hành, không phải hành vi phần mềm → Out of Scope + hàng §6). Điều kiện hiện hành của Play chưa kiểm chứng → `UNKNOWN` + `Q-spec`.

**B0 Chốt màu (MVP, Đổi nguồn; F14 chủ, F07/F08/F09/F10 theo).** Theo §2. F14: bảng token Pure Black (Section 1/2 + UC `DisplaySettings_UC_003`), AC của NFR-A11Y-001 (`LD_NFR_ACCESSIBILITY_001`): `#9CA3AF` 8,27:1, `#FF6B6B` 7,57:1, `#DC2626` thành phần không chữ 4,35:1 (≥3:1); thay mọi ghi chú Q-spec-01 bằng dòng `Đã chốt (PROP-01/B0)` (G13); `Business Rule: Đổi nguồn (PROP-01/B0: bảng màu §6 …)`. F07: mọi `#6B7280` (dòng đã đọc) → `#9CA3AF`, và sửa các AC/ghi chú nhắc 4,34:1. F08: các banner đã dùng chữ trắng trên nền đen có khung `#DC2626` nên giữ; chỉ sửa ghi chú Q5 và Business Rule nhắc Q-spec-01. F09, F10: kiểm từng chỗ nhắc `#DC2626`/`#6B7280` (xem lệnh grep ở §8) và sửa theo quy tắc màu; nếu không có chỗ nào cần sửa, nói rõ trong báo cáo.

**B1 Chủ đề (MVP; F14).** `AppTheme_UC_001`: mặc định "Theo hệ thống"; ba lựa chọn "Theo hệ thống", "Sáng", "Tối"; áp dụng ngay cho mọi màn trừ S10 và S14 (Pure Black luôn); "Theo hệ thống" đổi theo cài đặt sáng/tối của Android khi người dùng đổi ở hệ thống; lưu cục bộ; chữ thường ≥4,5:1 ở cả sáng và tối (Analysis; ASSUMPTION). Giữ màu ngữ nghĩa severity (FR-PRE-002, Phụ lục A) ở các chủ đề.

**B2 Bảng màu (P2; F14).** `AppTheme_UC_002`: "Màu theo hình nền" (Android 12+; máy cũ hơn → ẩn lựa chọn) + 4 bảng màu sẵn (tên bạn đặt, mã màu không bắt buộc); chỉ ngoài Live; bảng nào có chữ/nền <4,5:1 → tự về bảng mặc định.

**B3 Màu chữ teleprompter và giãn dòng (P2; F14 chủ, F07 tiêu thụ).** `DisplaySettings_UC_004`: bảng §4; ba màu chữ đều ≥7:1 trên `#000000` (21,00 / 18,80 / 12,78); dòng đã đọc vẫn mờ hơn chữ chính (`#9CA3AF`); giãn dòng ba mức; mặc định: màu "Trắng", giãn dòng theo giả định của F07 nếu có, ngược lại "Vừa" (`ASSUMPTION`); đổi ở S12 (không đổi giữa phiên Live). F07: scenario mới ở UC render teleprompter nêu màu/giãn dòng đã chọn, trích `LD_DisplaySettings_UC_004_SC_MAIN_001`.

**B4 Ngôn ngữ (P2; F14).** `AppLanguage_UC_001`: "Tiếng Việt" (mặc định), "English"; dùng API ngôn ngữ riêng từng app của Android 13+ và AppCompat cho máy cũ (chưa kiểm chứng trong lần này → `UNKNOWN` + `Q-spec`); chọn ngay trong app; từ điển, kịch bản và nhận dạng giọng nói vẫn là tiếng Việt (Out of Scope: dịch nội dung); mọi chuỗi giao diện nằm trong tệp tài nguyên (FR-SET-003); bản dịch tiếng Anh là sản phẩm phát hành P2, chuỗi quy chiếu trong SRS vẫn là tiếng Việt.

**B5 Phản hồi cảnh báo (P2; F14 chủ, F08/F09 tiêu thụ).** `AlertFeedback_UC_001`: bật/tắt "Rung" và chọn mức "Nhẹ"/"Vừa"/"Mạnh" ("Vừa" = rung 200 ms của FR-LIVE-006; mức khác là `ASSUMPTION`), bật/tắt "Âm Ting"; **mặc định = hành vi hiện tại của SRS** (rung bật mức "Vừa", Ting theo F09 hiện có); viền, banner và nhấp nháy (≤3 lần/giây) luôn bật, không tắt được. F08: AC/scenario của cảnh báo severity 3 nêu rung theo cài đặt (tắt → 0 rung, vẫn đủ viền + banner); F09: "Ting" và rung tại mốc timeline theo cài đặt. Cả hai trích `LD_AlertFeedback_UC_001_SC_MAIN_001`.

**B6 Dữ liệu của tôi (P2; F01).** Feature `LocalData`. UC_001 sao lưu: một tệp JSON qua `IF-FILE-PICKER` (người dùng chọn nơi lưu), gồm phiên, sản phẩm, kịch bản, báo cáo (sự kiện vi phạm), cài đặt; **không** gồm âm thanh, token đăng nhập, chuỗi bí mật; không transcript (A-015). UC_002 khôi phục: chọn tệp, kiểm phiên bản và cấu trúc; thành công → thêm vào dữ liệu hiện có của chủ hiện tại, không ghi đè; tệp hỏng/phiên bản mới hơn app → báo lỗi, 0 thay đổi; mục vượt giới hạn Free bị bỏ qua và đếm lại cho người dùng. UC_003 xuất dữ liệu cá nhân: tệp JSON liệt kê dữ liệu app đang giữ về người dùng (cục bộ; đã đăng nhập thì sau khi đồng bộ); **căn cứ pháp lý chưa kiểm chứng** → `Business Rule` nói đây là tiện ích người dùng, không khẳng định nghĩa vụ luật + `Q-spec` (PD-05; không trích điều luật). UC_004: xem dung lượng theo nhóm (phiên, báo cáo, bộ nhớ đệm từ điển) và dọn báo cáo cũ hơn ngưỡng người dùng chọn; không xóa kịch bản/phiên nếu không xác nhận từng mục; không khả dụng khi `LIVE`. Mục S12 "Dữ liệu của tôi" (bảng §4).

**B7 Về ứng dụng và hỗ trợ (MVP, Cần chủ dự án; F14).** `AboutSupport_UC_001`: phiên bản, "Chính sách riêng tư" và "Điều khoản sử dụng" (mở `PRIVACY_POLICY_URL`/`TERMS_URL` qua `IF-BROWSER`; không mạng → thông báo), "Giấy phép mã nguồn mở" (danh sách ngoại tuyến trong app), "Xem lại hướng dẫn nhanh" (phát lại ba bước giải thích của S01; không chọn lại ngành, không đổi trạng thái tài khoản — `ASSUMPTION`). `AboutSupport_UC_002`: "Gửi phản hồi" mở ứng dụng email (`IF-EMAIL-CLIENT`) tới `FEEDBACK_EMAIL`, soạn sẵn tiêu đề và nội dung chứa phiên bản app, phiên bản Android, kiểu máy (người dùng sửa/xóa được và **tự bấm gửi**; app không tự gửi, không đính kèm nhật ký); không có app email → thông báo + chép địa chỉ.

**C1 Nhập kịch bản (MVP; F02 chủ, F04 tiêu thụ).** `TemplateLibrary_UC_005`: nút "Nhập kịch bản" → "Dán văn bản" (đọc clipboard khi app ở foreground) hoặc "Chọn tệp" (`.md`/`.txt` qua `IF-FILE-PICKER`; Drive hiện sẵn trong bộ chọn nên không có chức năng dán link). `.md`: mỗi dòng tiêu đề `##` bắt đầu một khối (tiêu đề = tên khối, phần còn lại = nội dung); văn bản trước `##` đầu tiên và văn bản không có `##` → một khối mặc định (`ASSUMPTION` tên khối); UTF-8 có hoặc không BOM; xuống dòng CRLF/LF chuẩn hóa; trần 300 câu (khớp ngưỡng A-F04-005) và trần kích thước tệp (`ASSUMPTION`, gợi ý 1 MiB); kịch bản tạo ra mở ở S07 ở trạng thái bản nháp và **luôn qua tiền kiểm F04** (không có đường vòng bỏ qua quét từ cấm). Giới hạn Free 3 kịch bản như soạn tay. Lỗi (chuỗi §4): "Tệp trống", "Tệp quá lớn", "Không đọc được tệp (sai mã hóa)", "Vượt giới hạn gói Free" — mỗi lỗi một scenario EXCEPTION, 0 kịch bản được tạo. Hủy bộ chọn tệp / clipboard rỗng → ALTERNATE/EDGE, 0 thay đổi. F04: ≥1 scenario (ALTERNATE) rằng kịch bản nhập vào bị quét y hệt kịch bản gõ tay; trích `LD_TemplateLibrary_UC_005_SC_MAIN_001`.

**C2 Từ khóa riêng (P2; F14 quản lý, F05 hợp nhất, F04/F08 hiển thị).** `PersonalKeywords_UC_001` (F14): thêm/sửa/xóa cụm cần tránh; lưu cục bộ theo G-DATA, không bao giờ rời máy (kể cả khi đã đăng nhập; không vào bộ lọc phía máy chủ của F03); trần số mục và độ dài (`ASSUMPTION`); mức mặc định 2 (vàng), người dùng chọn 1/2/3; trùng/rỗng/vượt trần → lỗi. `EffectiveRules_UC_002` (F05): bộ luật hiệu lực = bộ luật theo nền tảng × ngành × loại phiên + từ khóa riêng; mục riêng mang nhãn nguồn "từ do bạn thêm", chuẩn hóa bằng cùng bộ chuẩn hóa văn bản; không đè mục từ điển trùng (mức cao hơn thắng — `ASSUMPTION`). F04: tiền kiểm đánh dấu và ghi nhãn "từ do bạn thêm" (không có gợi ý thay thế của từ điển). F08: cảnh báo Live cho mục riêng theo mức người dùng chọn, hiện nhãn "từ do bạn thêm". Cả nhãn lẫn thông báo **không** nói đây là vi phạm pháp lý (PD-05). F04/F08 trích `LD_EffectiveRules_UC_002_SC_MAIN_001`; F05 trích `LD_PersonalKeywords_UC_001_SC_MAIN_001`.

**C3 Nghe thử bằng giọng đọc của máy (P3; F10).** `Rehearsal_UC_002`: trong S14, nút "Nghe thử" đọc kịch bản bằng bộ đọc văn bản của Android (`IF-TTS`), đánh dấu câu đang đọc, hiện ước lượng thời lượng; "Dừng"; chạy cục bộ, **không lưu âm thanh** (BR-004), không dùng micro nên không cần quyền micro (khác UC_001); không chạy cùng lúc với chế độ bám giọng của UC_001 (bật cái này tắt cái kia); mất audio focus (cuộc gọi) → dừng; máy không có giọng tiếng Việt chạy được → ẩn nút "Nghe thử" (chưa kiểm chứng giọng ngoại tuyến → `UNKNOWN` + `Q-spec`). Tiền điều kiện: phiên `READY` đã có kịch bản. Không chấm điểm (vẫn P2 của FR-LIVE-017).

## 7. Giao việc (mỗi agent sở hữu đúng các file ghi dưới đây)

| Agent | File SRS sở hữu | QA part | Mục phải làm | Ghi chú |
|---|---|---|---|---|
| **A-F01** | `LD_SWE1_AccountPrivacy_SRS.md` | `AccountPrivacy_QA.md` | A1, A2, A3, A4, B6 (+ T-STM, Section 2 Interface, Section 5, §6) | File lớn nhất (≈156 KB) và nhiều phát biểu "đăng nhập là cổng đầu tiên" (98 chỗ nhắc đăng nhập): tìm bằng `Grep` các câu khẳng định cổng bắt buộc (Section 1/2, T-STM, Onboarding, UC_001) và sửa chúng; các Given "đã đăng nhập" ở UC chỉ dành cho người đã đăng nhập thì giữ. Làm theo thứ tự MVP (A1–A4) → checkpoint xanh → B6 (P2). |
| **A-F14** | `LD_SWE1_AppSettings_SRS.md` | `AppSettings_QA.md` | B0, B1, B2, B3 (chủ), B4, B5 (chủ), B7, C2 (chủ phần quản lý), thứ tự mục S12 | Làm MVP (B0, B1, B7) → checkpoint → P2. Cập nhật NFR-A11Y-001 và NFR-USE-001 (nếu cần) và §6. |
| **A-F02F03F13** | `LD_SWE1_SessionSetup_SRS.md`, `LD_SWE1_ScriptAI_SRS.md`, `LD_SWE1_BillingEntitlement_SRS.md` | `SessionSetup_QA.md`, `ScriptAI_QA.md`, `BillingEntitlement_QA.md` | F02: C1 (+A1 giới hạn Free); F03: A1 cổng; F13: A1 cổng, quyền lợi khách, xóa bộ nhớ đệm quyền lợi khi đăng xuất | Làm lần lượt từng file; xong file này mới sang file kế. |
| **A-F12F05F04** | `LD_SWE1_DictionarySync_SRS.md`, `LD_SWE1_TextMatcher_SRS.md`, `LD_SWE1_PreCheck_SRS.md` | `DictionarySync_QA.md`, `TextMatcher_QA.md`, `PreCheck_QA.md` | F12: A1; F05: C2 `EffectiveRules_UC_002`; F04: C1 (quét kịch bản nhập), C2 (nhãn) | F05 và F04 trích `LD_PersonalKeywords_UC_001_SC_MAIN_001` / `LD_EffectiveRules_UC_002_SC_MAIN_001` / `LD_TemplateLibrary_UC_005_SC_MAIN_001` (đã có trong `known_ids_provisional.txt`). |
| **A-F07F08F09F10** | `LD_SWE1_LiveTeleprompter_SRS.md`, `LD_SWE1_LiveGuardian_SRS.md`, `LD_SWE1_LiveDirectorClock_SRS.md`, `LD_SWE1_LiveSessionLifecycle_SRS.md` | `LiveTeleprompter_QA.md`, `LiveGuardian_QA.md`, `LiveDirectorClock_QA.md`, `LiveSessionLifecycle_QA.md` | F07: B0 (28 chỗ `#6B7280`), B3; F08: B0 (ghi chú), B5, C2; F09: B0, B5; F10: B0 (kiểm), C3 `Rehearsal_UC_002`, ghi chú S14 Pure Black | Trích `LD_DisplaySettings_UC_004_SC_MAIN_001`, `LD_AlertFeedback_UC_001_SC_MAIN_001`, `LD_EffectiveRules_UC_002_SC_MAIN_001`. |

F06 (TimelinePlanner) và F11 (PostLiveReport) **không** có agent: điều phối kiểm sau.

## 8. Tự kiểm (chạy từ `AGENT\SWE1_Requirements_Analysis`, dùng `py -3 -I`)
```
py -3 -I tools\update_toc.py ..\..\docs\SWE.1\LD_SWE1_<Function>_SRS.md
py -3 -I tools\check_srs.py ..\..\docs\SWE.1\LD_SWE1_<Function>_SRS.md --known-ids SCR\known_ids_provisional.txt
py -3 -I SCR\eol.py check ..\..\docs\SWE.1\LD_SWE1_<Function>_SRS.md ..\..\docs\SWE.1\QA\_parts\<Function>_QA.md
py -3 -I tools\build_traceability.py check --inventory ..\..\docs\SWE.1\_work\source_inventory.json --srs-dir ..\..\docs\SWE.1 --deferred ..\..\docs\SWE.1\_work\deferred.md --out SCR\out_<agent>\coverage.md
$f = (Get-ChildItem C:\AZ_Project\LiveApp\docs\SWE.1\LD_SWE1_*_SRS.md).FullName
py -3 -I ..\SWE1_Dependency_Analysis\tools\dep_scan.py graph --files $f > SCR\out_<agent>\graph.txt
Select-String -Path SCR\out_<agent>\graph.txt -Pattern "E-" | Select-Object -First 60
```
(ba lệnh đầu chạy cho **từng** file bạn sở hữu; `SCR` ở trên là đường dẫn đầy đủ ở phần đầu tài liệu — thay bằng đường dẫn thật khi gõ lệnh; tạo thư mục `SCR\out_<agent>` nếu chưa có. Với `dep_scan`, ghi kết quả ra file rồi mới tìm trong file; đừng dẫn ống trực tiếp vào `Select-Object -First`, vì đóng ống sớm làm mã thoát thành 255.)
- `check_srs`: **0 lỗi E-\*, 0 cảnh báo W-\***, trừ khi bạn giải trình được từng cảnh báo trong báo cáo. W-DEP với ID của UC mới thuộc file khác đã nằm trong `known_ids_provisional.txt`.
- `dep_scan graph`: chỉ xét dòng `E-*` liên quan ID của bạn. ID UC mới của agent khác có thể chưa tồn tại lúc bạn chạy (báo `dangling`): chấp nhận được nếu ID nằm trong bảng §3; mọi E-FORMAT/E-CYCLE liên quan scenario bạn thêm phải sửa.
- Grep file của bạn: không còn ` ```mermaid`, ` ```plantuml`, `![`; không có giá tiền; không có "đã được rà soát pháp lý"; mọi chuỗi ở §4 mà bạn dùng đúng nguyên văn.
- Tìm sót màu (Function có màu): `Grep` `#6B7280` và `#DC2626` trong file; mỗi chỗ còn lại phải thuộc loại hợp lệ (§2): viền/vạch/nền không chữ, hoặc nhắc trong Business Rule "Đổi nguồn".
- **Điểm dừng (checkpoint):** hoàn tất nhóm MVP của một file, chạy đủ các lệnh trên (xanh) rồi mới làm nhóm P2/P3. Nếu sắp hết ngữ cảnh, dừng ở checkpoint xanh gần nhất và báo rõ phần còn lại — không bao giờ để file ở trạng thái lỗi định dạng.

## 9. QA part (file riêng của bạn)
Thêm hàng mới vào đúng bảng của file `QA\_parts\<Function>_QA.md` (giữ cột hiện có, giữ LF): `A-Fnn-nnn` (số kế tiếp lớn nhất đang có) cho mọi ASSUMPTION mới (kể cả "Đổi nguồn": A1, B0), `Q-spec-Fnn-nn`/`Q-beh-Fnn-nn` cho câu hỏi mở. Đánh dấu `Closed (PROP-01/B0)` ở hàng cũ nhắc Q-spec-01 nếu có. Không hỏi lại quyết định đã chốt (PD-01..PD-09, PROP-01). Không tạo `Q-prod` mới trừ khi thật sự mới (tham số §5 chỉ là `Q-spec`).

## 10. Báo cáo cuối (ngắn, tiếng Việt, KHÔNG dán nội dung SRS)
Với mỗi file: đường dẫn; số UC mới và UC sửa; số scenario mới/sửa theo loại; số `A-Fnn`/`Q-spec`/`Q-beh` mới; kết quả `check_srs` (E/W còn lại + lý do từng W), `eol.py check`, coverage (có UNCOVERED nào của ID bạn sở hữu không), `dep_scan` (E-* liên quan bạn); danh sách UC ngoài bảng §3 bạn buộc phải thêm; chuỗi UI mới bạn đặt mà file khác cũng cần; chỗ bạn không chắc hoặc thấy brief mâu thuẫn; phần chưa làm (nếu dừng ở checkpoint).
