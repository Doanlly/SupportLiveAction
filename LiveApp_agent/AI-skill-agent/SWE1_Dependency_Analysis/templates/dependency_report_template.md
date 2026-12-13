# BÁO CÁO PHÂN TÍCH DEPENDENCY: [Phạm vi, ví dụ "LiveGuardian + LiveSessionLifecycle"]

**Corpus đã quét:** [danh sách file `LD_SWE1_<Function>_SRS.md`] — [tổng N] Scenario, [K] file; file nguồn giữ nguyên không sửa
**Phạm vi cập nhật:** [file/Feature/UC trong scope; phần còn lại của corpus chỉ đọc]
**Kết quả đã điền vào:** [các file bản sao trong output/]
**Version SRS:** [đúng version ghi trong từng file nguồn; không hard-code]
**Ngày phân tích:** [YYYYMMDD] · **Công cụ:** dep_scan.py, update_dependency_field.py (py -3 -I)

> **Giải thích nhanh các từ dùng trong báo cáo này** (đọc trước khi xem số liệu):
> - **Scenario A phụ thuộc vào Scenario B**: A chỉ chạy đúng khi một điều kiện đầu vào (Given) đã được B tạo ra (qua Then / Output State của B). Ví dụ: cảnh báo Guardian cần phiên đang ở `LIVE` do màn **Bắt đầu Live** tạo ra.
> - **Phụ thuộc NFR**: ngưỡng đo được trong tiêu chí chấp nhận (AC) của scenario nằm đúng phạm vi áp dụng của một yêu cầu phi chức năng (mục 4), ví dụ "cảnh báo hiển thị ≤ 300 ms".
> - **Chưa tìm được nguồn (Coverage Gap)**: một điều kiện đầu vào (dữ liệu/dịch vụ) mà không scenario nào trong corpus tạo ra — cần bổ sung scenario/Function hoặc xác nhận do hệ thống khác cung cấp. Trong ô Dependency ghi `GAP Q-…` (có câu hỏi tương ứng trong QA Log).
> - **Chờ file khác (Pending cross-file)**: nguồn của điều kiện nằm ở một Function chưa viết SRS (ví dụ PreCheck, SessionSetup); sẽ chạy lại một phần khi file xuất hiện.
> - **Dependency đã điền sẵn**: một số scenario nguồn đã có giá trị khác `T.B.D` (điền tay hoặc từ lần phân tích trước, kể cả `None`). Skill luôn kiểm tra lại, không mặc định tin.
> - **Liên kết sai/gán nhầm (over-link)**: Dependency đã điền sẵn nhưng trỏ tới scenario không thực sự tạo ra điều kiện cần — thường do cảm giác "cùng UC/cùng tính năng".
> - **Muốn tra dependency của một scenario?** Xem trực tiếp ô `Dependency` trong file SRS đã cập nhật; báo cáo này tổ chức theo **nguồn**. Đồ thị văn bản ở file Graph riêng.

---

## 1. TÓM TẮT KẾT QUẢ

**Mức độ hoàn thành ô Dependency** (nhóm loại trừ nhau — mỗi scenario đúng một nhóm):

| Nhóm | Ý nghĩa | Số Scenario |
|---|---|---|
| Không cần Dependency | Tự đủ điều kiện, hoặc điều kiện do bối cảnh cung cấp (`None`) | A |
| Đã xác định đầy đủ | Có đủ nguồn cho mọi điều kiện cần; không còn thiếu | B |
| Xác định được một phần | Có link, nhưng còn ít nhất một `GAP Q-…` | C |
| Chưa xác định được | Chỉ có `GAP Q-…`, không link | D |
| Kiểu cũ (chỉ ID) / Chưa xử lý (`T.B.D`, sai định dạng) | Phải bằng 0 khi hoàn tất | L / X |
| | **Tổng** | A+B+C+D+L+X = N |

**Về các Dependency đã điền sẵn** (bỏ bảng này nếu P = 0):

| Mục | Số Scenario |
|---|---|
| Đã có giá trị khác `T.B.D` trong file nguồn | P |
| — Kiểm tra lại: tập đích không đổi (giữ) | P1 |
| — Kiểm tra lại: đã đổi (thêm link thiếu / loại over-link / đổi đích) | P2 |

*(P = P1 + P2)*

**Số liệu khác:**

| Mục | Giá trị |
|---|---|
| Tổng số Scenario | N |
| Link Scenario → Scenario (trong đó chéo file: x) | X |
| Link Scenario → NFR | Y |
| Mục Coverage Gap (theo điều kiện) | G |
| Cạnh mức UC / mức file | U / F |

Toàn bộ số liệu lấy từ `dep_scan graph --sections stats,checks` và `dep_scan compare`; không ước lượng.

---

## 2. DANH SÁCH CÁC CẶP PHỤ THUỘC ĐÃ XÁC NHẬN

Mỗi cặp: Scenario ở "Nguồn" phải chạy trước / đã tạo ra điều kiện mà Scenario phụ thuộc cần. **Liệt kê đủ từng cặp, không gộp nhiều scenario cùng dạng thành một dòng placeholder.** Nhóm theo nguồn; link chéo file ghi rõ file nguồn.

> **Mục lục nguồn** (chỉ khi > 8 nguồn khác nhau, sắp theo số phụ thuộc giảm dần):
> 1. `[SC_ID nguồn 1]` — [N1] scenario

**Nguồn: `[SC_ID hoặc NFR_ID]`** ([Type]; file `[LD_SWE1_…_SRS.md]`) — [N] scenario; điều kiện chung: "[Given đã trích / phạm vi áp dụng nếu nguồn là NFR]"

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `[SC_ID_A]` | [atom Given cụ thể nếu khác điều kiện chung; để trống nếu giống] |

*(lặp lại một nhóm "Nguồn: …" cho mỗi nguồn, sắp theo số scenario phụ thuộc giảm dần)*

---

## 3. DEPENDENCY ĐÃ ĐIỀN SẴN — KẾT QUẢ KIỂM TRA LẠI

*(Chỉ có mục này nếu P > 0.)*

File nguồn có **P scenario** đã điền sẵn Dependency: **P1** giữ nguyên, **P2** đã đổi.

**P1 — giữ nguyên** (chỉ liệt kê SC_ID): `[SC_ID_1]`, …

**P2 — đã đổi — liệt kê ĐẦY ĐỦ từng scenario, mỗi hàng một SC_ID (tổng số hàng = P2).** Nhóm theo dạng thay đổi:

**Dạng: `[tên dạng, ví dụ "Retargeted — sibling over-link trỏ MAIN cùng UC" / "Missing link added — chưa có link chéo file" ]`** — [N] scenario

| Scenario | Giá trị điền sẵn ban đầu | Đã sửa thành | Lý do |
|---|---|---|---|
| `[SC_ID]` | `[giá trị cũ]` | `[ID đích mới]` hoặc "(loại bỏ)" | [lý do ngắn, cụ thể cho scenario này] |

---

## 4. ĐIỀU KIỆN CHƯA CÓ NGUỒN, CHỜ FILE KHÁC, VÀ LƯU Ý RIÊNG

**Coverage Gap** — điều kiện loại **Data existence** hoặc **Service availability** không scenario nào trong corpus tạo ra. (External state / điều kiện do thực thể EXT-… cung cấp **không** vào bảng này; ghi `None`, xem "Lưu ý riêng".)

| Điều kiện chưa có nguồn | Loại | Số Scenario | Q-code | Ghi chú (Function dự kiến tạo ra nó) |
|---|---|---|---|---|
| "[atom]" | Data / Service | [N] | Q-spec-nn | [ví dụ: Function SessionSetup (F02) chưa có SRS] |

**Chờ file khác (Pending cross-file)** *(bỏ bảng nếu không có)*:

| Điều kiện | Scenario bị ảnh hưởng | Function dự kiến / FR nguồn | Hành động khi file xuất hiện |
|---|---|---|---|
| "[atom]" | `[SC_ID]` | [vd F04 PreCheck / FR-LIVE-001] | chạy lại Bước 1–2 cho scenario này |

**Lưu ý riêng (không phải Gap — không tạo link cứng):**

| Điều kiện | Lý do không tạo link | Số Scenario liên quan |
|---|---|---|
| "[atom]" | [ví dụ: Context-provided — từ điển do thực thể EXT-DICT giữ; hoặc External state do hệ điều hành cấp quyền mic] | [N] |

**NFR không áp dụng cho scenario nào** *(bỏ nếu mọi NFR đều có ít nhất một scenario)*:

| NFR | Lý do không áp dụng |
|---|---|
| `[NFR_ID]` | [vd "chưa scenario nào có AC cùng trigger"; hoặc "đã loại vì chỉ trùng con số với [SC_ID], sai phạm vi áp dụng"] |

---

## 5. KẾT QUẢ KIỂM TRA CHẤT LƯỢNG (Validation V1–V7)

| # | Kiểm tra gì | Kết quả |
|---|---|---|
| V1 | Mọi atom Given cần nguồn có link, Gap hoặc `None` có lý do | ✅ [x/x] … |
| V2 | Không vòng ở mức scenario và UC (vòng mức file = thông tin; vòng theo góc nhìn per-file của SWE.2 = cảnh báo) | ✅ … |
| V3 | Mỗi link có trích Given + Then cụ thể; đã chạy phép thử sibling cho link cùng UC | ✅ / ⚠️ … |
| V4 | Mọi ID được trích tồn tại trong corpus, đúng grammar | ✅ … |
| V5 | Danh sách Gap đầy đủ, mỗi Gap có Q-code trong QA Log | ✅ … |
| V6 | Đã đối chiếu NFR (test 2 điều kiện) với mọi scenario có ngưỡng đo được | ✅ … / N/A |
| V7 | `check_srs.py --known-ids`: 0 lỗi/0 W-DEP; không còn `T.B.D`; chỉ dòng Dependency đổi; `get_dependency_graph.py` (SWE.2) chạy được | ✅ … |

Chú thích: ✅ Đạt · ⚠️ Có vấn đề đã xử lý/không chặn · ❌ Lỗi nghiêm trọng, cần xử lý trước khi dùng kết quả. Các dòng I-/W- của `checks` được liệt kê và giải thích ở đây.

---

## 6. Q&A trong quá trình phân tích (nếu có)

*(Chỉ giữ nếu đã dừng hỏi chủ dự án một quyết định thật: chọn nguồn, vòng phụ thuộc, over-link nghi vấn, state đa nguồn. Không tính câu hỏi thủ tục. Không có thì bỏ hẳn mục.)*

| # | Tình huống | Câu hỏi | Quyết định | Áp dụng vào | QA Log |
|---|---|---|---|---|---|
| 1 | [vd Session state = LIVE có 3 nguồn] | [vd "Chọn nguồn nào?"] | [vd "Bắt đầu Live (L1)"] | [SC_ID] | A-nnn / Q-des-nn |

---

## 7. Đồ thị văn bản

Bảng cạnh, adjacency list, cạnh mức UC/Function, tầng xử lý, chuỗi dài nhất mỗi Feature và góc nhìn SWE.2 nằm ở file riêng:

**`LD_SWE1_Dependency_Graph_<YYYYMMDD>.md`** (cùng thư mục `output/`). Không có sơ đồ hình/ảnh (DIAGRAM_MODE=text).
