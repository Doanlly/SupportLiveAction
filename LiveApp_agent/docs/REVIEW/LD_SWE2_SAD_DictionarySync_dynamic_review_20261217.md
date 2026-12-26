# Dynamic Design Review — LD_SWE2_SAD_DictionarySync.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_DictionarySync.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_DictionarySync_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/DictionarySync_QA_Log.md (40 assumptions A-F12-101..140, 7 Q-… còn Open: Q-spec-F12-15, Q-spec-F12-16, Q-spec-F12-17, Q-if-F12-02, Q-if-F12-03, Q-beh-F12-11, Q-beh-F12-12) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_DictionarySync/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_DictionarySync_static_review_20261217.md (bảng DT-01, 03, 07, 08, 10, 12, 13 trong ../../docs/REVIEW/LD_SWE2_SAD_DictionarySync/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 0 | 0 | 0 | 1 |
| Medium | 1 | 0 | 1 | 4 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 0 | 1 | 4 | 7 |

Phần hiện thực scenario của DictionarySync khá chặt: 30 scenario (29 của SRS và INIT) đều có ma trận đã điền và T-SEQ, không có placeholder; 342 step (STP-) đều có owner và quan hệ đúng ST-B4; trigger, cổng `isLive` / `isOnline`, một check tại một thời điểm (`Mutex`), kiểm checksum trước khi ghi, giao dịch tất-cả-hoặc-không, và việc không có UI ở phía app đều nhất quán giữa các scenario. Phía admin, 16 sequence (kể cả bảy sequence trước đây mới đối chiếu ở mức interface) đã được đọc từng message.

Điểm đáng chú ý nhất là F01 (Serious): dữ liệu của việc gỡ mục khi phát hành (lý do và trích dẫn cho dòng changelog `remove`) và mối nối giữa `supersedes` với việc gỡ mục cũ không có đường vào ở `DictPublishRequest` và ở bất kỳ sequence phát hành nào. F02 là một đường log không bao giờ chạy: mục nhật ký giữ ở RAM chờ "flush ở lần check kế" nhưng chỉ `start()` gọi `purgeExpired()`, mỗi process một lần. F03 (chuỗi 24 giờ không được gia hạn ở các nhánh check bị chặn) và F04 (12 `ref` không nêu bước: 7 kéo cả sequence đích gồm khóa và REPLACE lần hai, 5 trỏ INIT) là yêu cầu bổ sung. F05 hỏi về RECOVERABLE, F06 về ba dòng của SM_DICTADMIN_ENTRY chưa có thiết kế, F07 về thứ tự công bố `activeVersion` và snapshot. Không có finding Fatal; không finding nào chạm quyết định đã chốt DD1 .. DD5. Bốn việc static chuyển sang được kiểm riêng ở mục "Việc static chuyển sang dynamic — kết quả": không có finding mới cho ba việc đầu (tham chiếu static F01, F06, F05) và bảy sequence admin còn lại đã đọc đủ.

## Đã báo ở static review

- F01 (static) — `enqueueUniqueWork(..., REPLACE, ...)` gọi từ trong `DictSyncWorker` hủy chính work đang chạy — ảnh hưởng 25 step / 11 sequence (STP-0015 … STP-0016, STP-0024, STP-0028, STP-0046 … STP-0048, STP-0055, STP-0059, STP-0068, STP-0072, STP-0084, STP-0088, STP-0120, STP-0124, STP-0133 … STP-0134, STP-0152 … STP-0153, STP-0162 … STP-0163, STP-0186 … STP-0187, STP-0218, STP-0222; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-11, SEQ-13)
- F02 (static) — Kiểu dữ liệu câu bắt buộc không có `platform` dù SRS và SAD F05 cần — ảnh hưởng 75 step / 21 sequence (STP-0007 … STP-0008, STP-0033 … STP-0038, STP-0041 … STP-0043, STP-0077 … STP-0078, STP-0093 … STP-0098, STP-0101 … STP-0103, STP-0129 … STP-0130, STP-0138 … STP-0143, STP-0167 … STP-0172, STP-0175 … STP-0177, STP-0236 … STP-0237, STP-0241 … STP-0242, STP-0246 … STP-0247, STP-0251 … STP-0252, STP-0255 … STP-0256, STP-0258 … STP-0259, STP-0262 … STP-0263, STP-0265 … STP-0266, STP-0269 … STP-0270, STP-0272 … STP-0273, STP-0275 … STP-0276, STP-0278 … STP-0279, STP-0284 … STP-0285, STP-0290 … STP-0291, STP-0306 … STP-0307, STP-0318 … STP-0319, STP-0330 … STP-0331, STP-0335 … STP-0336; SEQ-01, SEQ-02, SEQ-04, SEQ-05, SEQ-07, SEQ-08, SEQ-10, SEQ-15, SEQ-16, SEQ-17, SEQ-19, SEQ-20, SEQ-21, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-26, SEQ-27, SEQ-28, SEQ-29)
- F03 (static) — Danh sách bên gọi / bên dùng của DictionaryStore và sync lệch với SAD thật của các function khác — ảnh hưởng 36 step / 13 sequence (STP-0020, STP-0024 … STP-0025, STP-0046 … STP-0047, STP-0055 … STP-0056, STP-0064, STP-0068 … STP-0069, STP-0080, STP-0084 … STP-0085, STP-0106, STP-0108 … STP-0109, STP-0114 … STP-0116, STP-0120 … STP-0121, STP-0132 … STP-0133, STP-0151 … STP-0152, STP-0161 … STP-0162, STP-0185 … STP-0186, STP-0196, STP-0218 … STP-0219, STP-0225 … STP-0226, STP-0230 … STP-0231; SEQ-02 … SEQ-14)
- F04 (static) — Kho log kỹ thuật riêng (`DictSyncLog`, `dict_sync_log`) trùng với cổng log chung `TechLogStore` — ảnh hưởng 9 step / 3 sequence (STP-0002 … STP-0004, STP-0145 … STP-0147, STP-0179 … STP-0181; SEQ-01, SEQ-08, SEQ-10)
- F05 (static) — "Phiên đã tạo giữ bản cũ" chỉ được bảo đảm ở bản ghi phiên, không ở luật mà phiên chạy — ảnh hưởng 6 step / 2 sequence (STP-0114 … STP-0115, STP-0225 … STP-0226, STP-0230 … STP-0231; SEQ-06, SEQ-14)
- F06 (static) — Thứ tự sẵn sàng của kho khi khởi động: `start()` không suspend, `sync(APP_START)` và các bên đọc không chờ `initialize()` — ảnh hưởng 5 step / 3 sequence (STP-0001, STP-0006 … STP-0007, STP-0020, STP-0114; SEQ-01, SEQ-02, SEQ-06)
- F07 (static) — `DictionarySyncManager` (Data) gọi hàm `DictionaryVerifier.verify` (Domain): ô "Cấm" của ST-B4 — ảnh hưởng 8 step / 4 sequence (STP-0035 … STP-0036, STP-0095 … STP-0096, STP-0140 … STP-0141, STP-0169 … STP-0170; SEQ-02, SEQ-05, SEQ-08, SEQ-10)
- F08 (static) — `DictPublishRequest` không có danh sách mục chọn nên nhánh (d) và (e) của LD_DictAdmin_UC_003_SC_EXCEPTION_001 không xảy ra được — ảnh hưởng 22 step / 4 sequence (STP-0296 … STP-0299, STP-0302 … STP-0303, STP-0308 … STP-0311, STP-0314 … STP-0315, STP-0320 … STP-0323, STP-0326 … STP-0327, STP-0337 … STP-0340; SEQ-26, SEQ-27, SEQ-28, SEQ-30)

## Việc static chuyển sang dynamic — kết quả

Bốn việc được kiểm bằng message của 3.1 (không lặp lại finding static). Chi tiết bảng nằm ở DD-05 .. DD-09.

**1. `enqueueUniqueWork(REPLACE)` có hủy `DictSyncWorker.doWork` đang chạy `sync(TIMER_24H)` không** (DD-06 bảng so sánh, DD-07 CNC-01, DD-08 LFC-03, LFC-05).

| Trigger | Ai đang chạy khi REPLACE | Message | Kết quả theo SAD |
|---|---|---|---|
| APP_START | Coroutine do `Application` gọi `sync`; work cũ đang chờ | LD_DictSync_UC_001_SQ_001 #2.7 (cùng số ở LD_DictSync_UC_001_SQ_003, LD_DictSync_UC_001_SQ_004, LD_DictSync_UC_001_SQ_006) | An toàn: REPLACE thay work đang chờ. Ngoại lệ: process do WorkManager dựng cho work đến hạn, khi `sync(APP_START)` và `doWork` tranh `Mutex` |
| TIMER_24H | Chính `doWork` đang await `sync(TIMER_24H)` (work ở RUNNING) | LD_DictSync_UC_001_SQ_002 #1.1.10, rồi #1.1.13 và #1.2 `Result.success()` | Không xác định: phụ thuộc scope của job. Cả ba sequence ngoại lệ LD_DictSync_UC_001_SQ_007, LD_DictSync_UC_001_SQ_008, LD_DictSync_UC_001_SQ_009 bắt đầu bằng TIMER_24H nên cùng chịu |
| POST_LIVE | Job trong scope của manager; work cũ đang chờ | LD_DictSync_UC_002_SQ_003 #1.3, #1.3.7 | An toàn; SAD ghi rõ "on the manager scope" |
| SESSION_SETUP | Chỉ vẽ nhánh `Skipped(THROTTLED)` | LD_DictSync_UC_002_SQ_004 | Không có REPLACE; nhánh check chạy thật không có sequence |
| Nhánh bị chặn (LIVE, offline, NOT_DUE, THROTTLED, IN_PROGRESS) | — | LD_DictSync_UC_002_SQ_001 #1.1.5 và #1.2; LD_DictSync_UC_001_SQ_005 #2.5 | Không REPLACE, không chuỗi mới (F03 bên dưới) |

Kết luận: chỉ trường hợp TIMER_24H bị ảnh hưởng, và SAD chưa đủ để quyết. Nếu job của check thuộc scope của manager (như LD_DictSync_UC_002_SQ_002 #2.1 hủy job qua handle và #3 trả `Result.failure(Aborted)` cho caller đầu, và LD_DictSync_UC_002_SQ_003 #1.3 gợi ý) thì REPLACE chỉ hủy worker đang await; check vẫn chạy nhưng #1.1.13 và #1.2 vẽ `Result.success()` mà worker đã bị hủy là điều không xảy ra, và process có thể bị thu hồi khi worker đã dừng. Nếu check chạy trong coroutine của worker (như LD_DictSync_UC_001_SQ_001 #2 và LD_DictSync_UC_001_SQ_002 #1.1 gọi `sync` trực tiếp) thì check bị hủy ngay sau `markCheckStarted` (#1.1.9) và trước `fetchDelta` (#1.1.11): mọi check 24 giờ không bao giờ áp dụng, và ba sequence ngoại lệ trên không thể xảy ra như vẽ. Không finding mới; giữ F01 (static), nhưng nên dùng bảng trên làm bằng chứng khi trả lời tác giả.

**2. Thứ tự sẵn sàng của kho lúc khởi động** (DD-06 TRX-01 .. TRX-04, DD-07 CNC-03, DD-08 LFC-02, LFC-07, DD-09 SGR-10). INIT tự nó có thứ tự đúng (purge #1.1, `initialize` #1.2, collector #1.3 .. #1.4, KEEP #1.5), nhưng `start()` là non-suspend (2.4 #28) còn `initialize()` là suspend nên phải có một lần mở coroutine không được vẽ, và LD_DictSync_UC_001_SQ_001 #1 rồi #2, LD_DictSync_UC_001_SQ_006 #2.x, LD_DictSync_UC_001_SQ_005 #3 chỉ ngầm giả định INIT đã xong. Bên đọc `categories()` (OnboardingViewModel, ProductViewModel, MyDataViewModel) không xuất hiện ở sequence nào của 3.1. Có thêm một check-then-act: `initialize` đọc `dict_meta` (#1.2.2) rồi mới ghi bản nền (#1.2.3.3) trong khi `applyDelta` của `sync(APP_START)` có thể commit ở giữa. Không finding mới; giữ F06 (static, Confirm).

**3. "Phiên đã tạo giữ bản cũ" so với `snapshot()` không có tham số phiên bản** (DD-05 STM-12, DD-06 TRX-11). LD_DictSync_UC_002_SQ_004 #1.4 chỉ chứng minh F12 không ghi bản ghi phiên cũ; LD_DictSync_UC_002_SQ_003 #1.3.9 chỉ nói "this function never writes live_sessions". Không sequence nào của F12 cho thấy phiên cũ được arm hay chạy lại sau khi bản 14 đã áp dụng. Các SAD khác cho thấy con số bị ghi lại: SAD F02 `SessionRepository.update(..., dictVersion)` ghim lại ở mọi lần lưu, SAD F04 `RuleIndexHolder` dựng lại chỉ mục khi `activeVersion()` đổi rồi đọc `snapshot()`, SAD F10 `CheckpointStore.markStarted` ghi `activeVersion()` lúc bắt đầu. Vậy chỉ con số được giữ, và chỉ cho phiên không được lưu lại hay chạy lại sau khi từ điển đổi. Không finding mới; giữ F05 (static, Question). Chi tiết thứ tự đọc `activeVersion()` rồi `snapshot()` (hai lời gọi, LD_DictSync_UC_002_SQ_004 #1.2 và #1.3) được đưa vào F07.

**4. Bảy sequence admin chỉ đối chiếu ở mức interface** (LD_DictAdmin_UC_001_SQ_002, LD_DictAdmin_UC_001_SQ_003, LD_DictAdmin_UC_002_SQ_005, LD_DictAdmin_UC_002_SQ_006, LD_DictAdmin_UC_002_SQ_007, LD_DictAdmin_UC_003_SQ_002, LD_DictAdmin_UC_003_SQ_003): đã đọc từng message (DD-02 STP-0238 .. STP-0242, STP-0243 .. STP-0247, STP-0278 .. STP-0295, STP-0308 .. STP-0331). Kết quả: tuần tự đúng owner (Studio → hàm → DictServerDb), RLS và trigger bất biến đúng như 2.4.1, nhánh `alt` mang kết quả ở cột Note là quy ước vẽ (không phải lỗi). Hai điều đáng báo: LD_DictAdmin_UC_003_SQ_002 #1.1.4.1 dựng dòng changelog `remove` kèm lý do và trích dẫn từ nguồn không có (F01); LD_DictAdmin_UC_002_SQ_005 .. LD_DictAdmin_UC_002_SQ_007 kết thúc ở REJECTED mà SM_DICTADMIN_ENTRY dòng 4 và 8 không có đường ra (F06). LD_DictAdmin_UC_001_SQ_002 và LD_DictAdmin_UC_001_SQ_003 nhất quán với LD_DictAdmin_UC_001_SQ_001.

## E. Scenario coverage

SD-E1 và SD-E2 đã xét đủ 30 dòng DD-01 (SCN-001 .. SCN-030): mỗi scenario có ma trận đã điền và T-SEQ cùng ID đúng UC và loại; Given khớp Input State, When khớp bước 1, Then khớp Output State cuối, trừ các chỗ ghi ở cột kết luận (vài ý "0 entries lost", "cột khác không đổi" chỉ ở Output State, thuộc DD1 mức trình bày). Điều kiện chung của SRS (đã đăng nhập admin, thiết bị ở trạng thái nào) không bị báo thiếu theo DD5. SD-E3 (INIT): collector `isLive` và `state()` có bước đăng ký (INIT #1.3, #1.4) và hủy (INIT #2.1, #2.2); thứ tự sẵn sàng của kho thuộc F06 (static). Một finding Serious ở SD-E2.

### F01 — Dữ liệu gỡ mục (lý do, trích dẫn) và `supersedes` không có đường vào bước phát hành

Dữ liệu: SCN-021, SCN-027, SCN-029, STP-0270, STP-0308, STP-0309, STP-0313, STP-0314, STP-0332, STP-0333, STP-0336, STC-140, STC-171, STC-181, STM-17, TRX-15, TRX-18, TRX-19, SEQ-21, SEQ-27, SEQ-29

```text
Severity: Serious
Type: Defect
Description: [SD-E2] Dòng changelog `remove` phải có lý do và trích dẫn của việc gỡ, nhưng `DictPublishRequest` chỉ có danh sách `removals` và `publishedBy`; và `supersedes` (đặt khi gộp hay sửa mục đã published) không được bước phát hành đọc, nên mục cũ không bị gỡ cùng bản có mục thay thế.
  Chi tiết: (1) SRS LD_DictAdmin_UC_003_SC_ALTERNATE_001: Input Data có "Removal: reason ...; citation ..." và Acceptance Criteria 2 đòi changelog "exactly 1 line of the type remove, with a reason and a citation". SAD 2.4.1 `DictPublishRequest` = `removals: List<DictEntryRef>, publishedBy: String` (L494); LD_DictAdmin_UC_003_SQ_002 #1.1 ghi "request = removals and publisher id" (L1709) rồi #1.1.4.1 "one remove line with reason and citation" (L1714) mà không có message nào đưa lý do hay trích dẫn vào; `DictEntryRecord.citation` (L490) là nguồn của mục, không phải lý do gỡ (ví dụ SRS: "the cited source no longer supports the entry"). (2) `supersedes` được đặt ở LD_DictAdmin_UC_002_SQ_003 #1.1.5 (gộp bản trùng, L1476) và ở `DictServerDb.reviseAsDraft` (L458, LD_DictAdmin_UC_003_SQ_004 L1775, L1791); LD_DictAdmin_UC_002_SQ_003 #1.1.6 viết "the release that publishes the merged draft removes it" (L1477) và Description của LD_DictAdmin_UC_003_SC_ALTERNATE_003 viết "stays unchanged and effective until a release removes it" (L1770). Nhưng `grep supersedes` chỉ trúng 2.4 #38, 2.4.1 `DictEntryRecord`, danh sách cột bảng server và năm dòng của hai sequence gộp / sửa nêu trên (L1458, L1476, L1770, L1775, L1791); LD_DictAdmin_UC_003_SQ_001 và LD_DictAdmin_UC_003_SQ_003 (publish bản có mục mới) không có step nào đọc `supersedes` hay thêm mục cũ vào `removals`; LD_DictAdmin_UC_003_SQ_004 #2 còn ghi dict-delta vẫn trả mục cũ.
  Vị trí: 2.4.1 DictPublishRequest (L494), DictEntryRecord (L490); LD_DictAdmin_UC_003_SQ_002 #1.1, #1.1.4.1, #1.1.4.2.1 (L1709-L1716); LD_DictAdmin_UC_002_SQ_003 #1.1.5, #1.1.6 (L1476-L1477); LD_DictAdmin_UC_003_SQ_004 #1.1.2, #2 (L1770, L1791).
  Bằng chứng: SRS LD_DictAdmin_UC_003_SC_ALTERNATE_001 (Input Data, Acceptance Criteria 2) và Business Rule "Khi một mục được thay bằng bản sửa, hàng cũ bị gỡ theo cách này"; FR-ADM-002 ("changelog và nguồn trích dẫn cho từng mục"); BR-001 (mức nghiêm trọng cao nhất thắng); QA Log A-F12-116, A-F12-130, A-F12-131. Khác static F08 (`DictPublishRequest` thiếu danh sách mục chọn để phát hành); finding này nói về dữ liệu của việc gỡ.
  Hậu quả runtime: người phát hành không có chỗ nhập lý do và trích dẫn, nên dòng `remove` bị bỏ trống, điền bừa hoặc lấy từ nguồn của mục cũ, trái AC 2 và trái nguyên tắc "mỗi thay đổi từ điển có nguồn". Với mục sửa hạ mức 3 xuống 2 (ví dụ "thay thuốc"), nếu người phát hành không tự thêm mục cũ vào `removals`, cả hai hàng cùng hiệu lực và mức cao nhất (3) thắng nên sửa không có tác dụng, trong khi changelog không cảnh báo.
Suggestion: Thêm vào `DictPublishRequest` danh sách `removals` có kiểu (id, `reason`, `citation`) thay cho `List<DictEntryRef>`, và để #1.1.4.1 lấy lý do, trích dẫn từ đó; nhờ tác giả gộp cùng lúc với static F08 (thêm danh sách mục chọn) để chỉ đổi kiểu một lần. Với `supersedes`: ghi một quy tắc ở LD_DictAdmin_UC_003_SQ_001 và LD_DictAdmin_UC_003_SQ_003 (publishable check): mục có `supersedes` chỉ phát hành khi mục cũ nằm trong `removals` của cùng bản (hoặc hàm tự thêm mục cũ vào bản với lý do "replaced by <id>"), và sửa câu "the release removes it" ở LD_DictAdmin_UC_002_SQ_003 #1.1.6 cho khớp.
```

## F. Step realization

SD-F1 .. SD-F7 đã xét trên DD-02 (342 dòng STP, chia bốn pack 19, 165, 111, 47 dòng): owner của step khớp BLK- / RSP- của static; layer đúng ST-A9 trừ `DictionaryVerifier` đã báo ở static F07; mọi cặp gọi nằm trong ma trận ST-B4 không có ô "Cấm" ngoài static F07; chuỗi nhân quả (trigger → cổng `isLive` / `isOnline` → `markCheckStarted` → request → verify → re-check `isLive` → `applyDelta`) nhận và phát đúng thứ tự; không có đường LIVE nào gọi mạng (D4): LIVE chỉ ra `Skipped(LIVE)` hoặc hủy request. Phía server, mọi quan hệ Backend ↔ Backend và External → Backend nằm ngoài ma trận ST-B4 theo thiết kế. Các step chịu ảnh hưởng của static F01, F02, F03 được ghi tham chiếu ở DD-02, không báo lại. Hai finding ở SD-F6 và SD-F7.

### F02 — Mục nhật ký giữ ở RAM khi DB không ghi được chỉ có đường flush ở `start()`, nên không bao giờ được ghi

Dữ liệu: SCN-001, SCN-010, STP-0002, STP-0003, STP-0004, STP-0179, STP-0180, STP-0181, STC-088, CNC-12, LFC-09, SEQ-01, SEQ-10

```text
Severity: Medium
Type: Defect
Description: [SD-F6] Khi `insert` log thất bại, mục được giữ ở RAM "để flush ở lần check kế", nhưng chỉ `purgeExpired()` flush và chỉ `start()` gọi nó, mỗi process một lần, nên mục không có đường ghi trước khi process kết thúc.
  Chi tiết: LD_DictSync_UC_001_SQ_009 #1.1.8.1.2 (L1034): "the insert fails; the entry stays in memory and is flushed by the next purgeExpired". 2.4 #27 (L447) và INIT #1.1 (L568): `purgeExpired` "delete log entries older than 30 days; flush entries kept in memory", và LD_DictionarySync_INIT_SQ_001 #1.1 là message duy nhất gọi nó (người gọi là `start()`). Phần trách nhiệm (L327) viết "flush it at the next check", nhưng `sync` không gọi `purgeExpired` ở step nào. `start()` chạy một lần khi khởi động nguội; bộ đệm RAM không qua được lần khởi động đó. Bộ nhớ đệm chỉ sống trong process có lỗi ghi.
  Vị trí: phần trách nhiệm DictSyncLog (L327); 2.4 #27 (L447); LD_DictionarySync_INIT_SQ_001 #1.1 (L568); LD_DictSync_UC_001_SQ_009 #1.1.8.1.2 (L1034).
  Bằng chứng: QA Log A-F12-133 ("giữ mục trong bộ nhớ (tối đa 20) và ghi bù ở lần `purgeExpired()` kế", chỉ nêu rủi ro "mất nếu tiến trình bị kill trước khi ghi bù"; rủi ro thực tế là chắc chắn mất vì không có lần `purgeExpired` nào trong cùng process); SRS LD_DictSync_UC_001_SC_EXCEPTION_003 (đúng một mục nhật ký, giữ 30 ngày, kể cả khi DB không ghi được; Technical Feasibility gợi ý "tệp riêng của app"). Khác static F04 (kho log riêng trùng `TechLogStore`): thay bằng `TechLogStore` cũng phải giải quyết cùng trường hợp DB không ghi được.
  Hậu quả runtime: khi DB đầy hoặc không ghi được (đúng tình huống của LD_DictSync_UC_001_SC_EXCEPTION_003), mục APPLY_FAILED chỉ có trong RAM và mất khi app đóng; SRS yêu cầu "1 log entry", thực tế 0 entry.
Suggestion: Hoặc gọi `purgeExpired()` (hay một `flushPending()` riêng) ở cuối mỗi `sync` và ở mỗi lần xóa cờ `isLive` về false; hoặc ghi mục lỗi vào một kho không phụ thuộc DB đang lỗi (tệp riêng như Technical Feasibility của SRS, hay `TechLogStore` nếu static F04 được chấp nhận) và sửa A-F12-133 cùng 2.4 #27. Ghi rõ ở 3.2 ai flush và khi nào.
```

### F03 — Chuỗi 24 giờ chỉ được gia hạn khi một check bắt đầu; các nhánh bị chặn kết thúc mà không còn work chờ

Dữ liệu: SCN-006, SCN-011, SCN-013, STP-0113, STP-0193, STP-0194, STP-0195, STP-0211, STP-0215, STP-0216, STP-0217, STC-094, STC-107, STM-07, STM-11, TRX-03, TRX-06, TRX-07, TRX-10, TRX-12, TRX-22, CNC-07, LFC-05, LFC-06, SGR-05, SEQ-06, SEQ-11, SEQ-13

```text
Severity: Medium
Type: Request
Description: [SD-F7] Chuỗi 24 giờ (OneTimeWork) chỉ được gia hạn bằng REPLACE ở bước bắt đầu check; mọi nhánh bị chặn ở cổng (LIVE, offline, NOT_DUE, THROTTLED) kết thúc mà worker trả `Result.success()`, nên work kết thúc và không còn work chờ; nhánh POST_LIVE còn xóa cờ `pending` trước cổng mạng.
  Chi tiết: A-F12-108 và 2.4 #30: REPLACE "renews the 24-hour chain" ở mỗi lần check bắt đầu; INIT #1.5 chỉ KEEP (L584). LD_DictSync_UC_002_SQ_001 #1.1.5 trả `Skipped(LIVE)` và #1.2 `Result.success()` (L1084-L1085) không có REPLACE; LD_DictSync_UC_001_SQ_005 #2.5 `Failure(Offline)` "no check start is stored" (L824, L843) không REPLACE. LD_DictSync_UC_002_SQ_003 #1.2 xóa `pending` (L1158) trước cổng `isLive` / `isOnline` (#1.3.2, #1.3.3, L1162-L1163): nếu offline lúc kết thúc phiên thì check POST_LIVE bị chặn, cờ đã xóa, và không REPLACE, nên không còn work chờ và không còn cờ. SAD 3.3 mô tả chuỗi là "Once, 24 hours after the start of the previous check", và A-F12-123 / Q-beh-F12-11 (Open) giả định "lần kế là chu kỳ 24 giờ hoặc khởi động nguội"; ở các nhánh trên chu kỳ 24 giờ không còn. Phục hồi duy nhất là INIT KEEP ở lần khởi động nguội kế (chỉ tạo work mới khi không có).
  Vị trí: INIT #1.5 (L584); LD_DictSync_UC_001_SQ_002 #1.1.10, #1.2 (L699, L703); LD_DictSync_UC_001_SQ_005 #2.5 (L843); LD_DictSync_UC_002_SQ_001 #1.1.5, #1.2 (L1084-L1085); LD_DictSync_UC_002_SQ_003 #1.2, #1.3.2, #1.3.3 (L1158-L1163); 3.3 hàng "WorkManager worker" (L1858).
  Bằng chứng: QA Log A-F12-108, A-F12-122, A-F12-123, Q-beh-F12-11 (Open, đã có assumption); SRS FR-DICT-001 ("khi khởi động và mỗi 24 giờ") và SRS 5.2.1 ("chỉ khi app chạy"); SM_DICTSYNC_MODES dòng 9. Phần "xóa cờ trước cổng mạng" đã là nội dung Q-beh-F12-11, nên chỉ ở mức Request.
  Hậu quả runtime: người dùng kết thúc phiên khi không có mạng, rồi để app chạy nền: không có check bù và không có check 24 giờ cho đến lần khởi động nguội kế; từ điển có thể cũ lâu hơn "24 giờ" mà SRS nêu.
Suggestion: Chọn một trong hai và ghi vào 3.2: (a) enqueue work 24 giờ ở mọi lần `sync` ra (kể cả `Skipped` và `Failure(Offline)`), hoặc ngay trước khi worker trả `Result.success()` (REPLACE hay `enqueueUniqueWork(KEEP)` tùy theo có chuỗi chờ), hoặc (b) giữ như hiện tại và ghi ở A-F12-108 rằng chuỗi chỉ gia hạn khi check bắt đầu, nhánh bị chặn dựa vào khởi động nguội. Với POST_LIVE offline, cân nhắc xóa cờ `pending` sau khi qua cổng mạng (trả lời Q-beh-F12-11).
```

## G. Sequence (T-SEQ)

SD-G1 (participant) và SD-G4 (fragment) đã xét ở DD-04 (SEQ-01 .. SEQ-30): participant của 30 T-SEQ khớp cột của ma trận và 2.2 (actor `User`, `System`, `Admin` là ngoại lệ); mọi `alt / else / end` cân bằng; chuỗi nhánh `alt` ở sequence admin mang kết quả ở cột Note là quy ước vẽ. 100 dòng ARW của DD-04 gồm 66 dòng "Output State ở ma trận không có `Output:` ở T-SEQ", 28 dòng "interface ở ma trận không có message" (message `return` của T-SEQ mang kết quả `Result.success` hay `Result.failure`), 4 dòng "Input States ở T-SEQ không có ở ma trận" và 2 dòng "`Output:` ở T-SEQ không có ở ma trận"; chúng đều là mức trình bày (DD3), không báo; sáu dòng liên quan đến F04 được ghi ở cột kết luận. Một finding ở SD-G3.

### F04 — Mười hai `ref` không nêu bước (bảy trỏ cả sequence có khóa và REPLACE, năm trỏ INIT) làm trùng step, lệch kết quả và Input State của sequence gọi

Dữ liệu: SCN-003, SCN-007, SCN-008, SCN-009, SCN-010, SCN-012, SCN-013, STP-0061, STP-0131, STP-0132, STP-0151, STP-0161, STP-0196, STP-0222, STM-09, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-08, SEQ-09, SEQ-10, SEQ-12, SEQ-13, ARW-037, ARW-038, ARW-053, ARW-054

```text
Severity: Medium
Type: Request
Description: [SD-G3] Bảy `ref [sequence]` trỏ tới cả sequence đích mà không nêu bước nào dùng, và năm `ref` tới INIT cũng không nêu bước; sequence đích có `ref INIT`, trigger `sync(APP_START)`, khóa single-flight, REPLACE và kết quả `Applied` (INIT có cả bước thoát) nên bị kéo cả vào, làm trùng step với phần sequence gọi đã vẽ và làm lệch Input State và kết quả của ba sequence ngoại lệ.
  Chi tiết: 7 `ref` cả sequence: LD_DictSync_UC_001_SQ_002 #1.1.11 và LD_DictSync_UC_001_SQ_006 #2.9 (trỏ LD_DictSync_UC_001_SQ_001, L700, L889); LD_DictSync_UC_001_SQ_007 #1.1.1, LD_DictSync_UC_001_SQ_008 #1.1.1, LD_DictSync_UC_001_SQ_009 #1.1.1 (trỏ LD_DictSync_UC_001_SQ_002, L926, L974, L1014); LD_DictSync_UC_002_SQ_002 #1.1 và LD_DictSync_UC_002_SQ_003 #1.3.8 (trỏ LD_DictSync_UC_001_SQ_001, L1116, L1169). LD_DictSync_UC_001_SQ_001 bắt đầu bằng `ref [LD_DictionarySync_INIT_SQ_001]` (#1), rồi `System → sync(APP_START)` (#2), khóa (#2.1), cổng (#2.2 .. #2.5), `markCheckStarted` (#2.6) và REPLACE (#2.7). Vì vậy LD_DictSync_UC_001_SQ_002 (tự vẽ khóa #1.1.1, cổng, `markCheckStarted` #1.1.9, REPLACE #1.1.10) rồi `ref` thêm lần nữa toàn bộ INIT, khóa (`Mutex` không reentrant) và REPLACE; LD_DictSync_UC_002_SQ_003 cũng vậy (#1.3.1 khóa, #1.3.7 REPLACE, rồi #1.3.8 `ref`). Ba sequence ngoại lệ LD_DictSync_UC_001_SQ_007, LD_DictSync_UC_001_SQ_008, LD_DictSync_UC_001_SQ_009 `ref` cả LD_DictSync_UC_001_SQ_002, vốn kết thúc bằng `Output: active version 14` và `Result.success(Applied(12, 14))` (#1.1.12, #1.1.13), trong khi sequence gọi giả định version 12 và kết quả `Failure(ChecksumMismatch(14))`, `RequestFailed`, `StorageFailed(14)`; Input States của chúng ghi "DictionarySyncManager = Check running" (khóa đã lấy) trong khi step đầu lấy khóa từ trạng thái Idle. Ma trận của LD_DictSync_UC_001_SC_ALTERNATE_001 (LD_DictSync_UC_001_SQ_002) và LD_DictSync_UC_001_SC_ALTERNATE_005 (LD_DictSync_UC_001_SQ_006) không có step tải, verify, apply nhưng vẫn ghi Output State "Active version 14", do chỉ dựa vào `ref` (DD1: ma trận là thiết kế, T-SEQ theo ma trận). Năm `ref` tới LD_DictionarySync_INIT_SQ_001 ở #1 của LD_DictSync_UC_001_SQ_001, LD_DictSync_UC_001_SQ_003, LD_DictSync_UC_001_SQ_004, LD_DictSync_UC_001_SQ_005 và LD_DictSync_UC_001_SQ_006 (L629, L732, L780, L837, L874) chỉ ghi trạng thái "app started" ở cột Note, không nêu bước, trong khi INIT có #2 "process ends or the scope is cancelled" (hủy hai collector) nên nếu `ref` được hiểu là cả sequence thì từng check bắt đầu bằng việc app kết thúc.
  Vị trí: LD_DictSync_UC_001_SQ_002 #1.1.11 (L700); LD_DictSync_UC_001_SQ_006 #2.9 (L889); LD_DictSync_UC_001_SQ_007 #1.1.1 (L926); LD_DictSync_UC_001_SQ_008 #1.1.1 (L974); LD_DictSync_UC_001_SQ_009 #1.1.1 (L1014); LD_DictSync_UC_002_SQ_002 #1.1 (L1116); LD_DictSync_UC_002_SQ_003 #1.3.8 (L1169); LD_DictSync_UC_001_SQ_001 #1 .. #2.7 (L629-L638); `ref` INIT ở L629, L732, L780, L837, L874; LD_DictionarySync_INIT_SQ_001 #2 (L585).
  Bằng chứng: DD-04 cột "ref" của SEQ-02 .. SEQ-10, SEQ-12, SEQ-13; DD-01 SCN-008 .. SCN-010 ("step 1 là trigger TIMER_24H"); ARW-037, ARW-038, ARW-053, ARW-054 (Output / Input State của DictionaryStore chỉ ở T-SEQ). `sad-dynamic-review` G3 yêu cầu `ref` nêu bước dùng. Báo cáo LD_SWE2_SAD_TimelinePlanner_dynamic_review_20261217.md (F04) có finding cùng kiểu với `ref` tới INIT.
  Hậu quả runtime: mã hay test dựng từ sequence theo chữ sẽ lấy khóa hai lần (tự khóa), gọi `start()` và REPLACE hai lần, và với các scenario lỗi sẽ vừa áp dụng version 14 (qua `ref`) vừa kết thúc ở version 12 với lỗi; kiểm thử viết từ ba sequence này mâu thuẫn nhau.
Suggestion: Ghi bước dùng vào cột Note của mỗi `ref` ("Steps 2.8 to 2.13 only: request, verify, apply"; với INIT "Steps 1 to 1.5 only") hoặc tách phần dùng chung thành sequence con (ví dụ "fetch, verify, apply") để `ref`; bỏ `ref INIT` và `sync(APP_START)` ra khỏi phần được `ref`. Thêm vào ma trận của LD_DictSync_UC_001_SC_ALTERNATE_001 và LD_DictSync_UC_001_SC_ALTERNATE_005 các step tải, verify, apply (hoặc bỏ Output State "Active version 14" khỏi ma trận nếu chỉ `ref`), và sửa Input State của LD_DictSync_UC_001_SQ_007 .. LD_DictSync_UC_001_SQ_009 thành "DictionarySyncManager = Idle, last start T0".
```

## H. Tương tác giữa các scenario

Đã xét các nhóm sau trên DD-05 .. DD-09 và DD-02 (không lập từng cặp scenario):

- SD-H1 (DD-05, STM-01 .. STM-17): mọi giá trị state được giả định có scenario đặt hoặc là điểm xuất phát độc lập của SRS (12 và 14 là ví dụ); `activeVersion` bản nền 1 (INIT) và 12 → 14 khớp; `pending`, `lastCheckStartMs` có owner đúng ở DataStore; hai trạng thái REVIEWED và REJECTED không có đường sửa hoặc đường ra theo SM_DICTADMIN_ENTRY dòng 3, 4, 8 (F06); RECOVERABLE không có scenario (F05).
- SD-H2 (DD-06, TRX-01 .. TRX-23): APP_START, TIMER_24H, POST_LIVE, SESSION_SETUP và các trigger admin đều nhất quán về điều kiện (`isLive`, `isOnline`, đến hạn, throttle 15 phút) giữa các scenario; mâu thuẫn chỉ ở các chỗ đã nêu: chuỗi 24 giờ ở nhánh bị chặn (F03), RECOVERABLE (F05), REPLACE (bảng so sánh ở trên). `MANUAL` đã nằm Q-if-F12-02 (Open), không báo.
- SD-H3 (DD-07, CNC-01 .. CNC-12): `Mutex` loại trừ các check chạy chồng (CNC-01, CNC-05, CNC-08); cờ `pending` dùng một lần; Room `@Transaction` và khóa advisory loại trừ ghi chồng (CNC-09, CNC-10); các cặp chưa xác định thuộc F02, F03, F07 hoặc static F06.
- SD-H4 (DD-08, LFC-01 .. LFC-12): F12 không có FGS `microphone`, `AudioRecord`, audio focus, wake lock hay notification; collector, job single-flight, request, unique work và DataStore có đủ cặp tạo / hủy (INIT #1.3, #1.4, #1.5 và #2.1, #2.2); đường bất thường ở F02, F03.
- SD-H5 (cột "Nhất quán với scenario khác" của DD-02): luồng con "cổng → `markCheckStarted` → REPLACE → request → verify → re-check → apply" giống nhau ở mọi scenario có check; luồng con admin "RLS → kiểm → ghi" giống nhau. Chỗ lệch ở các mục F01 (dòng `remove`) và F04.
- SD-H6 (DD-09, SGR-01 .. SGR-11): F12 không có màn hình; đồ thị chỉ có nút trạng thái phiên (TRN-01 .. TRN-07 của DT-01); không có nút không tới được ngoài TRN-05, TRN-06 không có sequence (F05).
- SD-H7 (SAD F02, F04, F08, F10 bằng grep): `SessionRepository.update(..., dictVersion)` ghim lại ở mỗi lần lưu (xem F05 static); `RuleIndexHolder` phát hiện đổi qua `activeVersion()` rồi đọc `snapshot()` (F07); `LiveEngine` cài `LiveActivityGate` (F05).

Đã xét và không báo: khe vài mili giây giữa re-check `isLive` và `applyDelta` (Q-beh-F12-12, Open, có assumption và phiên đang chạy đọc snapshot một lần khi arm); cửa sổ PRECHECK khi check có thể áp dụng khi `isLive` còn false (SRS cho phép, SM_DICTSYNC_MODES dòng 1); mở link nguồn (Q-spec-F12-17, Open); SRS ghi màn S03 còn SAD ghi S04 cho tạo phiên (registry xác nhận S04 là tạo / sửa phiên); hủy `withContext` giữa commit và publish làm RAM cũ hơn DB (tự lành ở check kế vì `sinceVersion` đọc lại `activeVersion`); `sync(SESSION_SETUP)` không có bên gọi (static F03); các ARW và nhiễu của pack (thứ tự STP so với số message, dòng `else` vẽ thành hàng, thiếu `Output:`) là mức trình bày (DD3).

### F05 — Phiên RECOVERABLE không được coi là "live": check APP_START chạy trước khi người dùng chọn "Tiếp tục phiên", SAD không nêu bản từ điển mà phiên tiếp tục dùng

Dữ liệu: SCN-001, SCN-002, SCN-012, STP-0001, STP-0020, STP-0022, STP-0041, STM-04, TRX-04, LFC-01, SGR-07, SGR-08

```text
Severity: Medium
Type: Question
Description: [SD-H1] RECOVERABLE (crash khi đang LIVE) không nằm trong `isLive`, nên check APP_START ở lần khởi động sau crash có thể áp dụng delta trước khi người dùng chọn "Tiếp tục phiên"; SAD không có scenario hay ghi chú cho trường hợp này và không nêu phiên được tiếp tục dùng bản từ điển nào.
  Chi tiết: SP-02: `LiveActivityGate.isLive` true ở LIVE, PAUSED_*, FALLBACK; SRS 3.1 Condition Definitions, điều kiện 6 viết "a session in RECOVERABLE state is not a live session in progress" và SM_DICTSYNC_MODES dòng 10 ("Đồng bộ không bị chặn vì không có phiên đang chạy") dòng 11 ("Tiếp tục phiên: chặn lại; hủy lần đồng bộ đang tải"), với Q2 (A-F12-002, Q-beh-F12-02) ghi RECOVERABLE không bị chặn. Sau crash `LiveEngine` ở trạng thái rỗng (isLive = false) và `sync(APP_START)` luôn chạy (A-F12-134), nên LD_DictSync_UC_001_SQ_001 #2.2 .. #2.13 có thể áp dụng bản 14 trước khi S03 hiện "Tiếp tục phiên". SAD F12 không nhắc RECOVERABLE ở bất kỳ chỗ nào (0 lần); chỉ hủy một check đang tải khi vào LIVE (cơ chế của LD_DictSync_UC_002_SQ_002). SAD F10 `CheckpointStore.markStarted` đã ghi `live_runs.dictVersion` = 12 khi bắt đầu (L2138, `LiveRun` L1348) và F10 `LiveEngine.resume` (L1152; sequence "Tiếp tục phiên" ở L3394-L3410) khôi phục vị trí, thời gian, bộ đếm mà không nhắc từ điển; SAD F08 (L535) nói Guardian "restart after RECOVERABLE" mà không nêu bản luật.
  Vị trí: SRS 2.3 dòng 10, 11, Q2 (L187-L192); SRS 3.1 điều kiện 6 (L222); SAD F12 2.4 #6 `LiveActivityGate.isLive`, LD_DictSync_UC_001_SQ_001 #2.2 (L632); SAD F10 L1152, L2138, L3394-L3410; SAD F08 L535.
  Bằng chứng: shared_ports SP-02; QA Log A-F12-134, SRS A-F12-002 (Q-beh-F12-02); FR-DICT-002 ("bản mới áp dụng từ phiên kế tiếp").
  Hậu quả runtime: phiên được tiếp tục có thể chạy bằng luật bản 14 trong khi `live_runs.dictVersion` còn 12 (báo cáo sau phiên ghi sai bản đã dùng), hoặc ngược lại chạy bằng bản cũ nếu F10 / F08 dựng chỉ mục từ số ghi; chưa thể xác định từ F12 vì không có step nào nêu.
Suggestion: Hỏi tác giả (và chủ sở hữu SWE.1 LD_DictSync_UC_002): (a) giữ A-F12-002 (đồng bộ trong RECOVERABLE là được) và ghi ở 3.2 rằng phiên tiếp tục dùng bản `activeVersion` hiện hành, rồi để F10 cập nhật `live_runs.dictVersion` ở `resume`; hoặc (b) coi RECOVERABLE là "live" cho đến khi người dùng chọn tiếp tục hay bỏ phiên (đổi định nghĩa `isLive` của SP-02, do F10 sở hữu), nên không đồng bộ ở khoảng đó. Dù chọn bên nào, thêm vào SRS (hoặc A-F12 mới) một Then cho dòng 10 / 11.
```

### F06 — Ba dòng của SM_DICTADMIN_ENTRY (sửa mục reviewed hoặc rejected về draft; xóa mục rejected) không có thiết kế, và mục sửa tại chỗ vẫn phát hành được

Dữ liệu: SCN-017, SCN-023, SCN-024, SCN-025, SCN-026, STP-0243, STP-0300, STP-0312, STC-160, STM-14, STM-15, TRX-13, TRX-16, CNC-11, SEQ-17, SEQ-23, SEQ-24, SEQ-25, SEQ-26

```text
Severity: Medium
Type: Request
Description: [SD-H1] SM_DICTADMIN_ENTRY dòng 3 và 4 (sửa mục reviewed hoặc rejected thì về draft và xóa kết quả checklist) và dòng 8 (xóa mục rejected) không có scenario hay cơ chế; mục REVIEWED bị sửa tại chỗ vẫn có status REVIEWED và vẫn qua kiểm của hàm phát hành.
  Chi tiết: SAD 2.4.1 (L515): RLS cho admin `update` và `delete`; trigger bất biến chỉ chặn hàng PUBLISHED (A-F12-131: "chỉ xóa được bản nháp"); `DictServerDb.deleteDraft` chỉ cho DRAFT (2.4 #37; LD_DictAdmin_UC_001_SQ_003 #1.1.2). Không step nào đặt status về DRAFT khi mục REVIEWED hoặc REJECTED bị sửa, và không step nào xóa `dict_review_records`; các sequence LD_DictAdmin_UC_002_SQ_005, LD_DictAdmin_UC_002_SQ_006, LD_DictAdmin_UC_002_SQ_007 kết thúc ở REJECTED mà không có bước tiếp. SRS dòng 8 và Q4 (A-F12-004) nói mục rejected xóa được, còn A-F12-131 của SAD nói chỉ draft. `DictPublishFunction` kiểm lại status REVIEWED, nguồn không rỗng, mức 3 cần bậc 1 (A-F12-128; LD_DictAdmin_UC_003_SQ_001 #1.1.4, STP-0300), không kiểm lại R4 .. R7, R11. Vậy admin sửa nội dung một mục REVIEWED (RLS cho phép) thì mục vẫn REVIEWED và được phát hành mà không qua checklist lần nữa.
  Vị trí: 2.4 #37 (L457); 2.4.1 server tables (L515); LD_DictAdmin_UC_001_SQ_003 #1.1.2 (L1320); LD_DictAdmin_UC_003_SQ_001 #1.1.4 (L1669); LD_DictAdmin_UC_002_SQ_005 .. LD_DictAdmin_UC_002_SQ_007 (L1520 .. L1623).
  Bằng chứng: SRS SM_DICTADMIN_ENTRY dòng 3, 4, 7, 8 và Q4; QA Log A-F12-128, A-F12-131; static DT-10 STA-11.
  Hậu quả runtime: mục từ cấm có thể phát hành với nội dung chưa qua kiểm R5 (fuzzy), R6, R7 hoặc R11 (dữ liệu cá nhân); mục REJECTED nằm mãi không thể xóa hay sửa theo luồng, làm lẫn bảng.
Suggestion: Thêm một trigger (hoặc cột `reviewed_hash`) làm mục về DRAFT và xóa `dict_review_records` khi nội dung đổi, và ghi ở 3.1 hay 3.2 một sequence ngắn "Edit a reviewed entry"; cho `deleteDraft` nhận cả REJECTED (hoặc sửa A-F12-131 và SRS Q4 cho khớp); hoặc để `DictPublishFunction` kiểm lại toàn bộ R1 .. R12 thay vì chỉ bốn điều (A-F12-128).
```

### F07 — Thứ tự công bố `activeVersion` và snapshot trong `applyDelta` không cố định, nên bên đọc có thể ghép version mới với snapshot cũ

Dữ liệu: SCN-001, SCN-002, SCN-005, STP-0007, STP-0042, STP-0102, STM-03, CNC-04, LFC-07

```text
Severity: Medium
Type: Request
Description: [SD-H3] Step áp dụng gộp "publish activeVersion = 14 and replace the snapshot cache" thành một việc (version nêu trước), trong khi các bên đọc dùng `activeVersion()` làm tín hiệu đổi rồi mới đọc `snapshot()`, và `activeVersion()` với `snapshot()` là hai lời gọi riêng.
  Chi tiết: LD_DictSync_UC_001_SQ_001 #2.13.3 (L654), LD_DictSync_UC_001_SQ_004 #2.13.3 (L805) và INIT #1.2.4 (L580): "publish activeVersion ... and replace/fill the snapshot cache". SAD 3.3 hàng IO (L1857) nói snapshot cache được thay sau khi giao dịch commit (tham chiếu nguyên tử), nhưng không nêu thứ tự với `activeVersion`. SAD F04 `RuleIndexHolder` (R-21, 2.4 #28) "read the active dictionary version to detect a change without I/O" rồi đọc `snapshot()`; SAD F10 `PreLiveViewModel` và `LiveEngine` đọc `activeVersion()` để ghi số bản (`CheckpointStore.markStarted`). LD_DictSync_UC_002_SQ_004 #1.2 và #1.3 đọc `activeVersion()` rồi `snapshot()` bằng hai lời gọi trong khi `sync(SESSION_SETUP)` đang chạy ở coroutine riêng (#1.1). 2.4.1 không định nghĩa kiểu `DictionarySnapshot` nên không thấy trường `version` mà A-SP-07 nói snapshot "kèm version".
  Vị trí: LD_DictSync_UC_001_SQ_001 #2.13.3 (L654); LD_DictSync_UC_001_SQ_004 #2.13.3 (L805); INIT #1.2.4 (L580); 3.3 hàng IO (L1857); LD_DictSync_UC_002_SQ_004 #1.1 .. #1.3 (L1202-L1205); 2.4 #1 (L421); SAD F04 2.4 #28 (L439).
  Bằng chứng: QA Log A-SP-07 (snapshot bất biến kèm `version`); SAD F04 R-21; SAD F10 2.4 #111 (L1241); SD-H3, SD-H7.
  Hậu quả runtime: nếu phát `activeVersion` = 14 xảy ra trước khi thay cache, `RuleIndexHolder` thấy 14, đọc snapshot v12 và dựng chỉ mục cũ gắn nhãn 14; vì tưởng đã cập nhật nên nó không dựng lại cho đến lần đổi bản kế. Phiên tạo hay chạy sau đó dùng luật cũ trong khi báo là 14. Xác suất thấp (cửa sổ rất nhỏ) nhưng khó tái hiện.
Suggestion: Ghi ở #2.13.3 (và INIT #1.2.4) thứ tự: thay snapshot cache trước, rồi mới phát `activeVersion`; hoặc phát một `StateFlow<DictionarySnapshot>` có `version` bên trong và để `activeVersion()` suy ra từ đó; định nghĩa `DictionarySnapshot(version, rows, allowlist, mandatoryPhrases)` ở 2.4.1 để bên đọc lấy số bản và luật từ cùng một đối tượng (đồng thời giảm cần đọc `activeVersion()` riêng ở LD_DictSync_UC_002_SQ_004).
```

## Không kiểm tra được

- Hành vi thật của WorkManager với `REPLACE` khi work đang chạy (có hủy coroutine của worker không, thời điểm hủy) và scope của job single-flight: SAD không ghi, chưa chạy thử trên thiết bị (liên quan F01 static và bảng so sánh REPLACE).
- Hành vi Supabase mà SAD tự ghi "chưa kiểm chứng" (A-F12-137): đọc ẩn danh qua `apikey` khi tắt xác minh JWT, giới hạn 10 yêu cầu / phút / IP (Q-spec-F12-16, Open), `pg_advisory_xact_lock`, quyền vai trò chủ của Studio vượt RLS như giả định ở A-F12-118, và việc `dict-delta` chỉ thấy mục đã commit khi phát hành chạy song song (CNC-10).
- Cách nối `DictSyncWorker` với Hilt và scope của hai collector; giá trị đầu của `NetworkMonitor.isOnline` và của `activeVersion` StateFlow lúc khởi động nguội (thuộc F01 core và static F06); thời điểm thật mà bên đọc nhận `StateFlow` (F07).
- RAM / CPU của snapshot và verify (A-F12-125: 11 MB, đỉnh 12 phần trăm): chưa đo, SRS không có NFR-PERF cho function.
- Việc chạy thử tình huống crash khi LIVE rồi khởi động lại (F05): chỉ đối chiếu bằng grep SAD F10 và SAD F08 (không đọc từng step của hai SAD đó); không biết F10 và F08 dùng bản luật nào khi `resume`.
- Cửa sổ vài mili giây giữa re-check `isLive` và giao dịch Room (Q-beh-F12-12, Open): chỉ phân tích thiết kế, không đo.
