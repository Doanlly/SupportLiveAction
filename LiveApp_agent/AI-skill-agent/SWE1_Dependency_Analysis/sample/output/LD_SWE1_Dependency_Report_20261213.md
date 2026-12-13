# BÁO CÁO PHÂN TÍCH DEPENDENCY: LiveGuardian + LiveSessionLifecycle

**Corpus đã quét:** `LD_SWE1_LiveGuardian_SRS.md` (6 Scenario, 1 NFR) và `LD_SWE1_LiveSessionLifecycle_SRS.md` (5 Scenario, 3 NFR) — tổng N = 11 Scenario, 2 file; hai file nguồn trong `sample/input/` giữ nguyên không sửa
**Phạm vi cập nhật:** cả hai file (scope = corpus)
**Kết quả đã điền vào:** `sample/output/LD_SWE1_LiveGuardian_SRS.md`, `sample/output/LD_SWE1_LiveSessionLifecycle_SRS.md`
**Version SRS:** như ghi trong từng file nguồn (bản mẫu; file `LiveSessionLifecycle` là dữ liệu giả lập, xem A-003)
**Ngày phân tích:** 20261213 · **Công cụ:** `dep_scan.py`, `update_dependency_field.py` (`py -3 -I`); lệnh và kết quả thật: `sample/EVIDENCE.md`

> **Giải thích nhanh các từ dùng trong báo cáo này** (đọc trước khi xem số liệu):
> - **Scenario A phụ thuộc vào Scenario B**: A chỉ chạy đúng khi một điều kiện đầu vào (Given) đã được B tạo ra (qua Then / Output State của B). Ví dụ: cảnh báo Guardian cần phiên đang ở `LIVE` do màn **Bắt đầu Live** tạo ra.
> - **Phụ thuộc NFR**: ngưỡng đo được trong tiêu chí chấp nhận (AC) của scenario nằm đúng phạm vi áp dụng của một yêu cầu phi chức năng (mục 4), ví dụ "cảnh báo hiển thị ≤ 300 ms".
> - **Chưa tìm được nguồn (Coverage Gap)**: một điều kiện đầu vào (dữ liệu/dịch vụ) mà không scenario nào trong corpus tạo ra; trong ô Dependency ghi `GAP Q-…` (có câu hỏi tương ứng trong QA Log).
> - **Chờ file khác (Pending cross-file)**: nguồn của điều kiện nằm ở một Function chưa viết SRS (PreCheck, SessionSetup, TimelinePlanner); sẽ chạy lại một phần khi file xuất hiện.
> - **Dependency đã điền sẵn**: một số scenario nguồn đã có giá trị khác `T.B.D` (điền tay hoặc từ lần trước, kể cả `None`). Skill luôn kiểm tra lại.
> - **Liên kết sai/gán nhầm (over-link)**: Dependency đã điền sẵn nhưng trỏ tới scenario không thực sự tạo ra điều kiện cần — thường do cảm giác "cùng UC/cùng tính năng".
> - **Muốn tra dependency của một scenario?** Xem ô `Dependency` trong file SRS đã cập nhật; báo cáo này tổ chức theo **nguồn**. Đồ thị văn bản ở `LD_SWE1_Dependency_Graph_20261213.md`.

---

## 1. TÓM TẮT KẾT QUẢ

| Nhóm | Ý nghĩa | Số Scenario |
|---|---|---|
| Không cần Dependency | Tự đủ điều kiện, hoặc điều kiện do bối cảnh cung cấp (`None`) | 2 |
| Đã xác định đầy đủ | Có đủ nguồn cho mọi điều kiện cần | 8 |
| Xác định được một phần | Có link, còn ít nhất một `GAP Q-…` | 1 |
| Chưa xác định được | Chỉ có `GAP Q-…`, không link | 0 |
| Kiểu cũ (chỉ ID) / Chưa xử lý (`T.B.D`, sai định dạng) | Phải bằng 0 khi hoàn tất | 0 / 0 |
| | **Tổng** | 2+8+1+0+0+0 = 11 |

Theo file: LiveGuardian N = 6 (A 0, B 5, C 1); LiveSessionLifecycle N = 5 (A 2, B 3, C 0).

**Về các Dependency đã điền sẵn:**

| Mục | Số Scenario |
|---|---|
| Đã có giá trị khác `T.B.D` trong file nguồn | 8 |
| — Kiểm tra lại: tập đích không đổi (giữ) | 1 |
| — Kiểm tra lại: đã đổi (thêm link thiếu / loại over-link / đổi đích) | 7 |

*(P = P1 + P2: 8 = 1 + 7)*

**Số liệu khác:**

| Mục | Giá trị |
|---|---|
| Tổng số Scenario | 11 (36 atom Given sau khi mở rộng Condition mục 3.1) |
| Link Scenario → Scenario (chéo file: 7; cùng UC: 2) | 9 |
| Link Scenario → NFR | 5 |
| Mục Coverage Gap (theo điều kiện) | 1 |
| Cạnh mức UC / mức file | 3 / 2 |

Số liệu lấy từ `dep_scan graph --sections stats,checks`, `dep_scan compare`, `dep_scan extract`; không ước lượng.

---

## 2. DANH SÁCH CÁC CẶP PHỤ THUỘC ĐÃ XÁC NHẬN

**Nguồn: `LD_LivePrecheck_UC_001_SC_MAIN_001`** (State; file `LD_SWE1_LiveSessionLifecycle_SRS.md`) — 6 scenario, chéo file; điều kiện chung: "Session state = LIVE AND ASR is running and delivering partial/final text AND The effective dictionary rules (BR-001) are loaded in memory" (Then của Bắt đầu Live: phiên chuyển sang `LIVE`, engine ASR chạy, luật hiệu lực đã nạp). Chọn nguồn theo quy tắc L1 (A-004).

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_GuardianAlert_UC_001_SC_MAIN_001` | |
| `LD_GuardianAlert_UC_001_SC_MAIN_002` | |
| `LD_GuardianAlert_UC_001_SC_ALTERNATE_001` | thêm link cùng UC bên dưới |
| `LD_GuardianAlert_UC_001_SC_EDGE_001` | |
| `LD_GuardianAlert_UC_001_SC_EXCEPTION_001` | |
| `LD_MandatoryPhrase_UC_001_SC_MAIN_001` | còn một `GAP` (mục 4) |

**Nguồn: `LD_GuardianAlert_UC_001_SC_MAIN_001`** (State; cùng UC) — 1 scenario; điều kiện: "an alert for the same term was shown less than 10 seconds ago". MAIN_002 cũng hiển thị cảnh báo nhưng chọn MAIN số nhỏ nhất (A-005).

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_GuardianAlert_UC_001_SC_ALTERNATE_001` | |

**Nguồn: `LD_GuardianAlert_UC_001_SC_EXCEPTION_001`** (State; file `LD_SWE1_LiveGuardian_SRS.md`) — 1 scenario, chéo file; điều kiện: "Session state = FALLBACK AND Guardian state = Paused" (Output của Guardian khi chuyển FALLBACK).

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_LiveInterruption_UC_001_SC_MAIN_001` | Resume Live sau FALLBACK |

**Nguồn: `LD_LivePrecheck_UC_001_SC_ALTERNATE_001`** (State; cùng UC) — 1 scenario; điều kiện: "the override confirmation dialog is displayed".

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_LivePrecheck_UC_001_SC_ALTERNATE_002` | Bắt đầu Live sau khi xác nhận override |

**Nguồn: `LD_NFR_PERFORMANCE_001`** (NFR-Timing) — 2 scenario; phạm vi: cảnh báo hiển thị ≤ 300 ms (p95) sau khi có partial result chứa từ cấm.

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_GuardianAlert_UC_001_SC_MAIN_001` | |
| `LD_GuardianAlert_UC_001_SC_MAIN_002` | |

**Nguồn: `LD_NFR_PERFORMANCE_003`** (NFR-Timing) — 2 scenario; phạm vi: ASR chạy ≤ 5 s sau khi người dùng bấm Bắt đầu (tải model ASR).

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_LivePrecheck_UC_001_SC_MAIN_001` | sau khi bấm Bắt đầu |
| `LD_LivePrecheck_UC_001_SC_ALTERNATE_002` | sau khi xác nhận override |

**Nguồn: `LD_NFR_RELIABILITY_001`** (NFR-Reliability) — 1 scenario; phạm vi: ASR khởi động lại ≤ 2 s sau khi lỗi/ngắt kết thúc.

| Scenario phụ thuộc | Ghi chú khác biệt (nếu có) |
|---|---|
| `LD_LiveInterruption_UC_001_SC_MAIN_001` | |

---

## 3. DEPENDENCY ĐÃ ĐIỀN SẴN — KẾT QUẢ KIỂM TRA LẠI

File nguồn có **8 scenario** đã điền sẵn Dependency: **P1 = 1** giữ nguyên, **P2 = 7** đã đổi.

**P1 — giữ nguyên:** `LD_LivePrecheck_UC_001_SC_EXCEPTION_001` (`None`; Given chỉ có state `PRECHECK` và quyền micro chưa cấp: đều do bối cảnh/Function chưa viết cung cấp, không có nguồn trong corpus).

**P2 — đã đổi (7 scenario, mỗi hàng một SC_ID):**

**Dạng: "Missing link added — chưa có link chéo file tới Bắt đầu Live"** — 6 scenario

| Scenario | Giá trị điền sẵn ban đầu | Đã sửa thành | Lý do |
|---|---|---|---|
| `LD_GuardianAlert_UC_001_SC_MAIN_001` | `LD_NFR_PERFORMANCE_001` | + `LD_LivePrecheck_UC_001_SC_MAIN_001` (giữ NFR) | Given cần `Session state = LIVE` do Bắt đầu Live đặt; ô cũ chỉ có NFR |
| `LD_GuardianAlert_UC_001_SC_MAIN_002` | `LD_NFR_PERFORMANCE_001` | + `LD_LivePrecheck_UC_001_SC_MAIN_001` (giữ NFR) | như trên |
| `LD_GuardianAlert_UC_001_SC_ALTERNATE_001` | `LD_GuardianAlert_UC_001_SC_MAIN_001` | + `LD_LivePrecheck_UC_001_SC_MAIN_001` (giữ link cùng UC) | link cùng UC đúng cho atom "alert shown < 10 s ago"; 3 atom `LIVE`/ASR/luật còn thiếu nguồn chéo file |
| `LD_GuardianAlert_UC_001_SC_EDGE_001` | `None` | `LD_LivePrecheck_UC_001_SC_MAIN_001` | `None` điền tay che mất dependency chéo file |
| `LD_GuardianAlert_UC_001_SC_EXCEPTION_001` | `None` | `LD_LivePrecheck_UC_001_SC_MAIN_001` | như trên |
| `LD_MandatoryPhrase_UC_001_SC_MAIN_001` | `None` | `LD_LivePrecheck_UC_001_SC_MAIN_001` + `GAP Q-spec-01` | như trên; thêm một Gap (mục 4) |

**Dạng: "Retargeted — sibling over-link trỏ MAIN cùng UC"** — 1 scenario

| Scenario | Giá trị điền sẵn ban đầu | Đã sửa thành | Lý do |
|---|---|---|---|
| `LD_LivePrecheck_UC_001_SC_ALTERNATE_002` | `LD_LivePrecheck_UC_001_SC_MAIN_001` | `LD_LivePrecheck_UC_001_SC_ALTERNATE_001` + `LD_NFR_PERFORMANCE_003` | Given "the override confirmation dialog is displayed" do ALTERNATE_001 tạo ra (mở hộp thoại); MAIN_001 chỉ có chung tiền điều kiện PreCheck. Thêm NFR vì AC "ASR chạy ≤ 5 s sau khi xác nhận" |

---

## 4. ĐIỀU KIỆN CHƯA CÓ NGUỒN, CHỜ FILE KHÁC, VÀ LƯU Ý RIÊNG

**Coverage Gap** (Data existence / Service availability không scenario nào tạo ra):

| Điều kiện chưa có nguồn | Loại | Số Scenario | Q-code | Ghi chú |
|---|---|---|---|---|
| "the session category requires the TPBVSK mandatory phrase" | Data | 1 | Q-spec-01 | Loại phiên do Function SessionSetup (F02) chưa có SRS thiết lập |

**Chờ file khác (Pending cross-file):**

| Điều kiện | Scenario bị ảnh hưởng | Function dự kiến / FR nguồn | Hành động khi file xuất hiện |
|---|---|---|---|
| "Session state = PRECHECK" | `LD_LivePrecheck_UC_001_SC_MAIN_001`, `…_ALTERNATE_001`, `…_ALTERNATE_002`, `…_EXCEPTION_001` (4) | F02 SessionSetup / F04 PreCheck (FR-PRE-001..004) | chạy lại Bước 1–2 cho 4 scenario (Q-spec-02) |
| "the pre-check checklist has no blocking item" / "has a severity 3 finding" | `LD_LivePrecheck_UC_001_SC_MAIN_001`, `…_ALTERNATE_001` (2) | F04 PreCheck (FR-LIVE-001, FR-PRE-001..004) | như trên (Q-spec-02) |
| When "the repeat milestone is reached" | `LD_MandatoryPhrase_UC_001_SC_MAIN_001` (1) | F06 TimelinePlanner (FR-TML-003) | thêm link khi F06 có SRS (Q-spec-03) |

**Lưu ý riêng (không phải Gap — không tạo link cứng; ghi `None` hoặc không thêm link cho atom đó):**

| Điều kiện | Lý do không tạo link | Số Scenario liên quan |
|---|---|---|
| Atom từ điển/luật ("The term exists in the effective rules…", "the effective rules contain the severity 2 term…", "…one-syllable term…") | Context-provided: dữ liệu do thực thể `EXT-DICT` (từ điển cục bộ, mục 2.1) giữ; không phải kết quả của scenario (A-006) | 3 (`LD_GuardianAlert_UC_001_SC_MAIN_001`, `…_MAIN_002`, `…_EDGE_001`) |
| "the microphone permission is granted / is not granted" | External state: quyền do hệ điều hành cấp qua hộp thoại hệ thống; nằm ngoài SRS này | 3 (`LD_LivePrecheck_UC_001_SC_MAIN_001`, `…_ALTERNATE_002`, `…_EXCEPTION_001`) |
| "the phrase was not recognized in the last 15 minutes" | Điều kiện thời gian thực do dịch vụ ASR/so khớp đánh giá liên tục trên luồng chữ, không phải Then của một scenario | 1 (`LD_MandatoryPhrase_UC_001_SC_MAIN_001`) |

**NFR không áp dụng cho scenario nào:**

| NFR | Lý do không áp dụng |
|---|---|
| `LD_NFR_PERFORMANCE_002` | Khởi động nguội ≤ 3 s (mở app): chưa scenario nào trong corpus có AC về khởi động app. Đã loại việc gán cho `LD_LivePrecheck_UC_001_SC_MAIN_001`/`…_ALTERNATE_002` vì chúng đo "ASR chạy ≤ 5 s sau khi bấm Bắt đầu" (phạm vi: `LD_NFR_PERFORMANCE_003`), dù cùng nguồn SRS NFR-PERF-003 và cùng đơn vị giây (NFR over-link) |

---

## 5. KẾT QUẢ KIỂM TRA CHẤT LƯỢNG (Validation V1–V7)

| # | Kiểm tra gì | Kết quả |
|---|---|---|
| V1 | Mọi atom Given cần nguồn có link, Gap hoặc `None` có lý do | ✅ 36/36 atom: 22 có link, 1 Gap, 13 `None` có lý do (bảng "Lưu ý riêng" + Pending) |
| V2 | Không vòng ở mức scenario và UC | ✅ 0 vòng scenario, 0 vòng UC. Thông tin: vòng mức file LiveGuardian ↔ LiveSessionLifecycle (`I-CYCLE-FILE`), hợp lệ khi đồ thị UC không có vòng; thứ tự xử lý theo UC (Graph mục 3) |
| V3 | Mỗi link có trích Given + Then cụ thể; đã chạy phép thử sibling cho link cùng UC | ✅ 2 link cùng UC đã kiểm lại (Graph mục 6); 1 over-link bị phát hiện và sửa (`…_ALTERNATE_002`) |
| V4 | Mọi ID được trích tồn tại trong corpus, đúng grammar | ✅ `dep_scan graph`: 0 error (E-FORMAT, E-DANGLING, E-UCREF, E-SELF, E-DUPREF, E-TYPE đều không có) |
| V5 | Danh sách Gap đầy đủ, mỗi Gap có Q-code trong QA Log | ✅ 1 Gap, Q-spec-01 có trong `LD_SWE1_QA_Log_sample.md` |
| V6 | Đã đối chiếu NFR (test 2 điều kiện) | ✅ 4 NFR: 3 có link (5 cặp), 1 không áp dụng (`LD_NFR_PERFORMANCE_002`, `I-NFR-UNUSED`) |
| V7 | Tương thích consumer | ✅ `check_srs.py --known-ids`: 0 lỗi, 0 cảnh báo, cả hai file (không có `--known-ids` thì 6 + 1 cảnh báo W-DEP do ID chéo file); 0 `T.B.D` trong ô Dependency; `OK update 11/11`, trong đó 10 dòng `| Dependency |` đổi giá trị (6 + 4; `LD_LivePrecheck_UC_001_SC_EXCEPTION_001` giữ `None`) và không dòng nào khác đổi; `get_dependency_graph.py` chạy được trên từng file (exit 0) |

⚠️ Cảnh báo thông tin còn lại: `I-SWE2-MERGED-CYCLE` — chỉ xuất hiện nếu hai file được gộp thành một SRS (xem A-008); `get_dependency_graph.py` chỉ thấy cạnh trong cùng một file nên link chéo file không hiện ở đầu ra của nó.

Chú thích: ✅ Đạt · ⚠️ Có vấn đề đã xử lý/không chặn · ❌ Lỗi nghiêm trọng.

---

## 6. Q&A trong quá trình phân tích

| # | Tình huống | Câu hỏi | Quyết định (khuyến nghị, chờ chủ dự án xác nhận) | Áp dụng vào | QA Log |
|---|---|---|---|---|---|
| 1 | `Session state = LIVE` do 3 scenario đặt | Nguồn nào cho Guardian? | Bắt đầu Live (quy tắc L1) | 6 scenario Guardian/MandatoryPhrase | A-004, Q-beh-01 |
| 2 | Hai MAIN cùng UC hiển thị cảnh báo | Chọn MAIN nào cho "alert shown < 10 s ago"? | MAIN số nhỏ nhất | `LD_GuardianAlert_UC_001_SC_ALTERNATE_001` | A-005 |
| 3 | Dữ liệu từ điển/quyền micro | Gap hay `None`? | `None` (Context-provided) | 6 scenario | A-006 |
| 4 | Vòng UC khi gộp file (chỉ SWE.2) | Chấp nhận? | Chấp nhận, ghi chú | Graph mục 7 | A-008, Q-beh-02 |

---

## 7. Đồ thị văn bản

Bảng cạnh, adjacency list, cạnh mức UC/Function, tầng xử lý, chuỗi dài nhất mỗi Feature và góc nhìn SWE.2 nằm ở **`LD_SWE1_Dependency_Graph_20261213.md`** (cùng thư mục `output/`). Không có sơ đồ hình/ảnh (DIAGRAM_MODE=text). Thứ tự xử lý UC khuyến nghị: LivePrecheck > GuardianAlert > MandatoryPhrase > LiveInterruption.
