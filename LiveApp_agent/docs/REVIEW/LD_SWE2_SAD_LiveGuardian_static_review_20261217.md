# Static Design Review — LD_SWE2_SAD_LiveGuardian.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveGuardian_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveGuardian_QA_Log.md (47 assumptions A-F08-101..147, 15 Q-… còn Open đều đã có giả định, 3 Closed) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveGuardian/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 2 | 1 | 0 | 0 | 3 |
| Medium | 0 | 0 | 3 | 3 | 6 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 1 | 3 | 3 | 9 |

Phần tĩnh của LiveGuardian chặt về định danh và interface: 28 block khớp registry (DT-08), 37 quan hệ 2.1 khớp 2.3, 49 dòng 2.4 đều `DESIGNED` với `A-nnn` có thật, 38 chữ ký thuộc SP-nn khớp từng chữ với shared_ports.md (DT-02, DT-13), 28 khối T-SEQ chỉ dùng interface và cặp quan hệ có trong 2.4 / 2.3. Ba điểm nặng nhất nằm ở quan hệ và chuỗi kết thúc phiên: `ReportRepository` (core) thu Flow của `GuardianEngine` (F02), vòng phụ thuộc Hilt giữa `LiveEngine` và `GuardianEngine` (F03), và việc ghi `missed` lúc ENDED có thể mất vì `disarm` huỷ collector pha trước khi `finish` chạy (F01). Sáu điểm Medium là thiếu bước vòng đời hàng đợi, điều kiện sẵn sàng của giá trị `StateFlow` lúc `arm`, thời điểm dọn log 30 ngày, thẻ nhắc đơn, và hai chỗ chưa nối với cổng chung của F14 / F01. Chưa làm dynamic review (chạy riêng).

## A.1 Xác định đủ block

Không có finding riêng. Các dòng đã xét: BLK-01 .. BLK-28 (DT-08) đều "Đủ" về sự hiện diện; BLK-29 (`LiveDisplayStandards`) và BLK-30 (`TechLogStore`) là block kỳ vọng nhưng vắng, báo ở F06 và F07 vì đó là vấn đề trách nhiệm chứ không phải thiếu block của function; BLK-31 (`AppDatabase`) và BLK-32 (Vibrator) không cần block riêng (quy ước chung của 14 SAD, và HapticPlayer ở RELATED đại diện cho Platform theo D8). DEP-01 .. DEP-09 (DT-05) và PLT-01 .. PLT-07 (DT-06) không đòi block Platform nào ngoài HapticPlayer; TRG-01 .. TRG-13 và CND-01 .. CND-14 (DT-07) đều có component phát hiện và component chuyển tới function. Quyền (DT-11): các block MAIN ghi "N/A" đúng, quyền `VIBRATE` do SAD F14 khai báo.

## A.2 Đúng chức năng nhiệm vụ

### F01 — Ghi `missed` lúc ENDED có thể mất vì `disarm` huỷ collector pha trước khi `finish` chạy

Dữ liệu: BLK-03, BLK-04, RSP-08, STA-02, IFC-02, IFC-23

```text
Severity: Serious
Type: Confirm
Description: [ST-A11] Việc ghi `missed` ở LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 chạy trong collector pha của GuardianEngine, nhưng `disarm` (do LiveEngine gọi khi phiên kết thúc) huỷ chính collector đó và SAD không nói `disarm` chờ `finish`; không có gì bảo đảm `finish` chạy trước.
  Chi tiết: A-F08-130 quy định khi pha là ENDED engine vào chế độ Finished (gọi `tracker.finish()`, xếp sự kiện `missed`), "LiveEngine gọi `disarm` sau đó" và bác phương án "ghi missed trong disarm". Nhưng hợp đồng `disarm` ở 2.4 #2 chỉ ghi "Disarm the Guardian and cancel its collectors"; ở LD_LiveGuardian_INIT_SQ_001 bước 3 .. 3.1.2 phiên kết thúc đi thẳng tới `GuardianEngine.disarm()` rồi huỷ collector ASR và collector `LiveEngine.state`, không có bước chờ Finished; ma trận INIT bước 6 cũng vậy. Còn LD_MandatoryPhrase_UC_001_SQ_006 cho ENDED đi qua collector pha trên matcher thread (bước 2.1 .. 2.1.1.6) và không có `disarm`. Hai chuỗi không khớp nhau về thứ tự. Ghi chú chéo cho dynamic (SD-H7): SAD F10 (LD_SWE2_SAD_LiveSessionLifecycle.md L3465-3469) publish pha ENDED (bước 1.1.1.4) rồi bốn bước sau gọi `GuardianEngine.disarm()` (bước 1.1.1.8) và ghi "the Guardian records missed", trái A-F08-130.
  Vị trí: 2.4 #2 (L442); 3.2 hàng Finished (L2018); INIT ma trận bước 6 (L562) và T-SEQ LD_LiveGuardian_INIT_SQ_001 bước 3 .. 3.1.2 (L604-607); LD_MandatoryPhrase_UC_001_SQ_006 (L1798-1826); 2.2.2 hàng 3 (L377).
  Bằng chứng: SRS 2.3 dòng 8; SRS LD_MandatoryPhrase_UC_001_SC_ALTERNATE_005 AC1 (L965: đúng 1 sự kiện `missed` cho mỗi cụm có trạng thái cuối `reminded`); QA Log A-F08-130.
  Hậu quả runtime: nếu `disarm` huỷ collector pha trước khi ENDED được xử lý trên matcher thread, `finish` không chạy; cụm đang REMINDED không được ghi `missed`, AC1 không đạt và báo cáo sau live (F11) thiếu sự kiện `missed`. Thứ tự thật còn phụ thuộc lịch chạy của coroutine nên lỗi sẽ chập chờn.
Suggestion: Chọn một chuỗi duy nhất rồi ghi vào 2.4 #2, INIT và A-F08-130: hoặc `disarm` tự chạy `finish` khi mode là Listening / Paused rồi mới huỷ collector, hoặc LiveEngine chỉ gọi `disarm` sau khi GuardianEngine báo Finished. Báo F10 cập nhật bước 1.1.1.8 theo chuỗi đã chọn.
```

### F04 — Log kỹ thuật 30 ngày chỉ được dọn ở đầu lần ghi, mà lần ghi chỉ xảy ra khi ghi sự kiện lỗi

Dữ liệu: BLK-07, NEED-22, RSP-14, STA-11, IFC-19

```text
Severity: Medium
Type: Request
Description: [ST-A8] Mục 2.2.1.7 giao cho GuardianTechLog việc xoá tệp quá 30 ngày nhưng không nêu thời điểm; 3.3 chỉ ghi xoá ở đầu một lần ghi, trong khi lần ghi chỉ có khi ghi sự kiện thất bại, nên tệp cũ không được dọn nếu sau đó không có lỗi nào nữa.
  Chi tiết: 2.2.1.7 "Deletes log files older than 30 days"; A-F08-117 đặt việc xoá bên trong `GuardianTechLog.write`; 3.3 hàng IO: "files older than 30 days are deleted at the start of a write". `write` chỉ được ViolationLogger gọi khi ViolationRepository ghi lỗi (2.2.1.6, LD_GuardianAlert_UC_001_SC_EXCEPTION_003), tức là hiếm. Không có điểm dọn nào ở `arm`, theo lịch hay ở LocalDataManager (F01).
  Vị trí: 2.2.1.7 (L313-331); 3.3 hàng IO (L2029); 2.4 #19.
  Bằng chứng: SRS 5.4.4 (L1226: giữ log kỹ thuật 30 ngày); SRS LD_GuardianAlert_UC_001_SC_EXCEPTION_003 AC3; QA Log A-F08-117, A-F08-126.
  Hậu quả runtime: một lần ghi lỗi tạo tệp log; nếu không có lỗi tiếp theo, tệp nằm lại quá 30 ngày (trái SRS 5.4.4). Tệp chỉ có nguồn, mã lỗi, thời điểm nên không lộ nội dung, nhưng yêu cầu giữ 30 ngày không được thực thi.
Suggestion: Ghi thêm điểm dọn thứ hai vào 2.2.1.7 và 2.4 #19: ví dụ gọi dọn lúc `GuardianEngine.arm` (mỗi phiên) hoặc để LocalDataManager gọi; nếu chuyển sang `TechLogStore` (F07) thì dùng việc dọn của F01.
```

### F05 — `AlertUiState` chỉ có một thẻ nhắc trong khi luật áp dụng cho mọi cụm bắt buộc

Dữ liệu: BLK-02, NEED-20, RSP-03, STA-08

```text
Severity: Medium
Type: Question
Description: [ST-A11] `AlertUiState.card` là một `ReminderCardUi?` nhưng SRS cho phép nhiều cụm bắt buộc trong luật hiệu lực của phiên, và SAD không nói khi hai cụm cùng REMINDED thì thẻ nào hiện.
  Chi tiết: 2.4.1 `AlertUiState(border, banner, card: ReminderCardUi?)` với `ReminderCardUi(phraseId, phrase, checked…)`. SRS 3.3.1.1 Business Rule (L815): quy tắc áp dụng cho mọi câu bắt buộc của luật hiệu lực, chu kỳ câu khác TPBVSK lấy từ `interval_min`. A-F08-128 chỉ chặn mốc mới cho cùng một câu đang có thẻ mở, không xử lý hai câu khác nhau. `MandatoryStatus` là danh sách nên engine có thể có hai câu REMINDED một lúc; pane chỉ biểu diễn được một thẻ.
  Vị trí: 2.4.1 (L506); 2.2.1.2 (L214-232); 2.2.1.4.
  Bằng chứng: SRS 3.3.1.1 (L815); QA Log A-F08-128; SAD 2.4 #25 `GuardianPresenter.state`.
  Hậu quả runtime: nếu có từ hai cụm bắt buộc cùng đến hạn, cụm thứ hai được ghi `reminded` nhưng không bao giờ hiện thẻ; cuối phiên nó bị ghi `missed` dù người bán chưa từng được nhắc.
Suggestion: Tác giả cho biết: (a) mỗi phiên chỉ có một cụm bắt buộc hiển thị tại một thời điểm (ghi thành `A-F08-nnn` kèm cách chọn khi hai cụm trùng hạn), hay (b) `card` phải là danh sách / hàng đợi và AlertOverlay vẽ nhiều thẻ.
```

### F06 — AlertOverlay tự giữ nhịp nhấp nháy và màu, cổng chung `LiveDisplayStandards` của F14 không xuất hiện trong 2.2.2 / 2.3 / 2.4

Dữ liệu: BLK-01, BLK-29, NEED-21, RSP-02, IFC-50

```text
Severity: Medium
Type: Request
Description: [ST-A12] AlertOverlay giới hạn nhấp nháy 3 lần/giây và giữ màu ở theme của riêng pane, trong khi shared_ports.md mục 4 có cổng chung `LiveDisplayStandards.tokens` / `flashSchedule` do F14 sở hữu để các pane dùng cùng một chuẩn; SAD của F08 không nhắc tới cổng này.
  Chi tiết: 2.2.1.1 "Limits the border flashing to 3 times per second"; A-F08-103 (hoạt ảnh trong Composable, tối đa 3 lần/giây) và A-F08-131 (màu `#DC2626`, `#FBBF24`, `#60A5FA` ở theme); 2.4.1 (L523) cũng ghi cứng màu và thời gian. A-SP-37 ghi `LiveDisplayStandards.tokens/flashSchedule/maxLineChars` là hợp đồng chung của F14, đã đưa vào shared_ports.md mục 4. SAD F14 đã liệt kê AlertOverlay là bên dùng (kiểm chéo bằng grep, đầy đủ ở dynamic SD-H7). Không có quan hệ 2.3, dòng 2.4 hay block RELATED nào nối AlertOverlay với `LiveDisplayStandards` (DT-13 IFC-50 "Không có").
  Vị trí: 2.2.1.1 (L207); 2.2.2 (không có dòng); 2.3 (không có); 2.4.1 (L523).
  Bằng chứng: shared_ports.md mục 4 (L300); QA Log SharedPorts A-SP-37; SRS 4.4 (L1141: NFR-A11Y-001 thuộc AppSettings, giới hạn ≤ 3 lần/giây nằm ở AC của LD_GuardianAlert_UC_001_SC_MAIN_001 và LD_GuardianAlert_UC_001_SC_ALTERNATE_001); QA Log A-F08-103, A-F08-131.
  Hậu quả runtime: hai nơi giữ chuẩn nhấp nháy / màu (AlertOverlay và F14 / các pane khác); khi F14 đổi chuẩn (tương phản, nhấp nháy), pane Guardian không đổi theo và NFR-A11Y-001 có thể lệch giữa các pane.
Suggestion: Hoặc thêm `LiveDisplayStandards` vào 2.2.2 và 2.3 và 2.4 (AlertOverlay gọi `flashSchedule` và đọc `tokens`), hoặc ghi một `A-F08-nnn` nêu lý do pane tự giữ chuẩn và giá trị phải trùng với F14.
```

### F07 — GuardianTechLog là kho log riêng, trong khi A-SP-32 gom log kỹ thuật vào `TechLogStore.append` của F01

Dữ liệu: BLK-07, BLK-30, RSP-14, IFC-19

```text
Severity: Medium
Type: Question
Description: [ST-A12] F08 tự có kho log kỹ thuật (`GuardianTechLog`, A-F08-117) dù A-SP-32 / SP-20 định `TechLogStore.append` của F01 là cổng chung và loại phương án "mỗi Function tự có kho log"; SAD không ghi lý do ngoại lệ hay ai dọn các tệp này.
  Chi tiết: A-SP-32: "F04 ghi dòng override, F08 và các nơi khác ghi log kỹ thuật không chứa nội dung kịch bản", phương án bị loại "Mỗi Function tự có kho log". A-F08-117 lại chọn tệp riêng cho Guardian và không nhắc A-SP-32. Có thể lý do là Room đang lỗi trong LD_GuardianAlert_UC_001_SC_EXCEPTION_003 (ghi tệp vẫn chạy được), nhưng chưa được viết ra. F01 sẽ không dọn / xoá tệp của Guardian khi xoá dữ liệu cục bộ. A-SP-32 chỉ liệt kê F01 và F04 là SAD phải đổi, nên có thể điều phối đã chấp nhận ngoại lệ; cần xác nhận.
  Vị trí: 2.2.1.7 (L313-331); 2.4 #19 (L459); 3.3 hàng IO (L2029).
  Bằng chứng: QA Log SharedPorts A-SP-32; QA Log A-F08-117; shared_ports.md SP-20.
  Hậu quả runtime: hai nơi ghi log kỹ thuật với quy tắc giữ khác nhau; tệp của Guardian có thể sót khi người dùng xoá dữ liệu, và log chẩn đoán bị phân tán khi cần gỡ lỗi.
Suggestion: Ghi một `A-F08-nnn` nêu lý do giữ `GuardianTechLog` (và ai dọn, ai xoá khi xoá dữ liệu), hoặc đổi `ViolationLogger` sang gọi `TechLogStore.append` (SP-20) và bỏ block `GuardianTechLog`.
```

## B. Quan hệ

### F02 — `ReportRepository` (core, Data) thu Flow `GuardianEngine.mandatoryStatus` của Domain: gọi lên trên đồ thị module và không có bên dùng thật

Dữ liệu: REL-03, BLK-25, NEED-16, RSP-16

```text
Severity: Serious
Type: Defect
Description: [ST-B4] Quan hệ 2.3 #3 (R-03) cho `ReportRepository` thu `GuardianEngine.mandatoryStatus`, tức Data (module `core`) phụ thuộc Domain (module `live-engine`): rơi vào ô "Cấm" của ST-B4 và trái A-SP-26; đồng thời không có step nào dùng.
  Chi tiết: 2.3 #3 ghi GuardianEngine → ReportRepository, Flow Subscription, "Domain to Data"; 2.4 #4 liệt kê ReportRepository là Consumer; 2.2.2 hàng 16 ghi ReportRepository "reads ... the mandatory status" và "appears in no sequence". ReportRepository (CMP-CORE-RPT) nằm ở module `core`, `GuardianEngine` ở `live-engine`; A-SP-26 quy định `core` không gọi lên module nào khác ngoài kiểu luật của `matcher`. ST-B4: Data → Domain chỉ được cài port của Domain hoặc phát Flow mà Domain thu, không thu Flow của Domain. SAD tự áp nguyên tắc này ở 2.2.1.8: `ViolationRepository` ở `core` "so that PostLiveReport can read it without a call upward" (L341). Báo cáo sau live đọc sự kiện qua `ViolationRepository.eventsFor` / `mandatoryEventsFor` (R-08), đã đủ; `mandatoryStatus` là luồng sống chỉ có ý nghĩa trong phiên. Cột Consumers của SP-08 chỉ mang tính tham khảo (shared_ports quy tắc 0), nên có thể sửa. A-F08-147 lặp lại ý này.
  Vị trí: 2.3 #3 (L401); 2.1 R-03 (L152); 2.4 #4 cột Consumer (L444); 2.2.2 hàng 16 (L390); A-F08-147.
  Bằng chứng: QA Log SharedPorts A-SP-26; SRS 2.2 (Out of Scope: báo cáo sau live thuộc F11); shared_ports.md SP-08; DT-12 REL-03, DT-13 IFC-04.
  Hậu quả runtime: để `ReportRepository` thu được `mandatoryStatus`, module `core` phải phụ thuộc `live-engine` (vòng module Gradle `core` ↔ `live-engine`), hoặc người hiện thực bỏ quan hệ tại chỗ mà không có hướng dẫn; F11 có thể nhầm là đọc trạng thái sống thay vì `mandatory_events`.
Suggestion: Bỏ ReportRepository khỏi Consumer của 2.4 #4, xoá 2.3 #3 / R-03 và sửa mô tả 2.2.2 hàng 16 thành chỉ đọc qua `ViolationRepository` (R-08); sửa A-F08-147 tương ứng. Nếu F11 thật sự cần trạng thái sống thì cổng phải do `core` sở hữu và GuardianEngine đẩy vào.
```

### F03 — Vòng phụ thuộc Hilt giữa LiveEngine và GuardianEngine

Dữ liệu: REL-01, REL-19, BLK-03, BLK-12, INIT-08

```text
Severity: Serious
Type: Defect
Description: [ST-B6] GuardianEngine phụ thuộc LiveEngine (thu `LiveEngine.state`) và LiveEngine phụ thuộc GuardianEngine (gọi `arm` / `disarm`), cả hai cùng module `live-engine`, nên đồ thị Hilt có vòng.
  Chi tiết: 2.1 hàng GuardianEngine (L119) có CMP-LIVE-ENGINE trong cột Phụ thuộc; hàng LiveEngine (L128) có CMP-LIVE-GUARD. Ở 2.3: #1 LiveEngine → GuardianEngine (UseCase Dependency, `GuardianEngine.arm`, L399) và #19 LiveEngine → GuardianEngine (Flow Subscription, GuardianEngine thu `LiveEngine.state`, L417). Hai chữ ký bị đóng băng (SP-02: `LiveEngine.state` có Consumer là GuardianEngine; SP-08: `arm` / `disarm` có Consumer là LiveEngine) nên không đổi được từ phía F08. ST-B5: nối bằng constructor injection (Hilt); hai đối tượng `@Singleton` nhận nhau qua constructor làm Dagger báo "dependency cycle" lúc biên dịch.
  Vị trí: 2.1 (L119, L128, R-01 L150, R-19 L168); 2.3 #1 (L399), #19 (L417).
  Bằng chứng: shared_ports.md SP-02, SP-08; QA Log SharedPorts A-SP-26 (đồ thị module); DT-12 REL-01, REL-19, INIT-08.
  Hậu quả runtime: không biên dịch được (KSP / Hilt), hoặc người hiện thực tự cắt vòng bằng `Lazy` / setter mỗi nơi một kiểu. Mẫu "engine của live-engine thu `LiveEngine.state` còn LiveEngine gọi engine đó" có thể lặp ở F07, F09 (kiểm chéo ở dynamic), nên cần quyết định một lần.
Suggestion: Ghi vào 2.1 một cách cắt vòng áp dụng chung: ví dụ LiveEngine nhận `Provider<GuardianEngine>` (hoặc `dagger.Lazy`) cho `arm` / `disarm`, giữ nguyên chữ ký; đề nghị coordinator chọn một cách cho F07, F08, F09, F10.
```

### F08 — Hàng đợi mốc và hàng đợi ghi sự kiện không có bước bắt đầu và dừng bên nhận

Dữ liệu: PAIR-06, PAIR-07, STA-06, STA-07, MAP-0024, MAP-0027

```text
Severity: Medium
Type: Request
Description: [ST-B1] Có hai `Channel` (mốc, sự kiện ghi) mà bên nhận là coroutine riêng, nhưng INIT chỉ đăng ký và huỷ ba collector (ASR partial, ASR final, pha phiên); không có step bắt đầu hay dừng hai coroutine nhận này.
  Chi tiết: 3.3 hàng Matcher (L2027) và A-F08-125: mốc `trySend` vào `Channel` rồi được tiêu thụ trên matcher thread; hàng IO (L2029), A-F08-126 và A-F08-130: ViolationLogger xếp sự kiện vào `Channel(UNLIMITED)` và một coroutine ghi trên IO lấy ra, còn được ghi hết sau khi phiên kết thúc "trên scope riêng". INIT ma trận bước 5 (L561) và T-SEQ LD_LiveGuardian_INIT_SQ_001 bước 2.1.14 .. 2.1.16 (L600-602) chỉ đăng ký ba collector; bước 3.1.1, 3.1.2 (L606-607) chỉ huỷ ba collector đó. LD_MandatoryPhrase_UC_001_SQ_001 bước 3 (L1543) giả định bên nhận mốc đã chạy.
  Vị trí: INIT ma trận bước 5 (L561), bước 6 (L562); T-SEQ LD_LiveGuardian_INIT_SQ_001 (L600-607); 3.3 (L2027, L2029).
  Bằng chứng: QA Log A-F08-125, A-F08-126, A-F08-130; DT-12 PAIR-06, PAIR-07; DT-10 STA-06, STA-07.
  Hậu quả runtime: nếu người hiện thực không khởi động bên nhận ở `arm`, mốc và sự kiện không bao giờ được xử lý; nếu không dừng ở `disarm`, bên nhận của phiên trước còn sống sang phiên sau (mốc cũ phát lại, nhận kép) hoặc rò rỉ coroutine. Không có quy tắc đóng hàng đợi khi ghi xong.
Suggestion: Thêm vào INIT các step "start milestone consumer" (trên matcher thread) và "start event writer" khi `arm`, và step dừng khi `disarm` (kèm việc làm rỗng mốc; writer thì đóng `Channel` và ghi hết hàng đợi, rồi tự kết thúc); ghi vào 3.3 ai sở hữu scope của writer sau Finished.
```

### F09 — `arm` và AlertDispatcher đọc `.value` của StateFlow mà không có điều kiện đã nạp xong

Dữ liệu: IFC-35, IFC-36, IFC-41, INIT-02, INIT-03, INIT-04, STA-12, STA-13

```text
Severity: Medium
Type: Question
Description: [ST-B6] Lúc `arm`, GuardianEngine lấy từ khoá riêng và gói bằng `.value` của `PersonalKeywordStore.current()` / `EntitlementRepository.current()`, và AlertDispatcher đọc `AppSettingsStore.feedback().value`, nhưng SAD không nêu giá trị đó đã nạp xong; thứ tự sẵn sàng không được bảo đảm.
  Chi tiết: T-SEQ LD_LiveGuardian_INIT_SQ_001 bước 2.1.5, 2.1.6 (L589-590) đọc `.value` ngay; 2.4 #35, #36 trả `StateFlow`; A-F08-139 chỉ nói `plan` lấy từ `EntitlementRepository.current().value.plan` và lỗi đọc trả `Result.failure`. 2.2.1.5: AlertDispatcher đọc cài đặt từ RAM không chạm đĩa. shared_ports.md mục 4 cho thấy F14 đã thêm `AppSettingsStore.awaitLoaded`, nhưng SAD F08 không dùng. Trường hợp xấu nhất là ngay sau khi tiếp tục phiên từ RECOVERABLE (TRN-08, A-F08-129) hoặc mở app rồi vào LIVE nhanh, khi DataStore / Room chưa nạp xong.
  Vị trí: INIT T-SEQ 2.1.5, 2.1.6 (L589-590); 2.4 #35, #36, #41 (L475-476, L481); 2.2.1.5 (L274-291).
  Bằng chứng: QA Log A-F08-139; shared_ports.md mục 4 (L300) về `AppSettingsStore.awaitLoaded`; DT-12 INIT-02, INIT-03, INIT-04.
  Hậu quả runtime: từ khoá riêng bị bỏ khỏi luật hiệu lực của phiên mà không báo lỗi, gói hiện là FREE trong lúc người dùng là Pro (lọc sai mức / số luật), hoặc cảnh báo mức 3 đầu tiên không rung vì cài đặt chưa nạp; chỉ lộ ra ở thiết bị chậm hoặc ngay sau crash.
Suggestion: Tác giả trả lời bảo đảm nào đã có: nếu `PersonalKeywordStore` / `EntitlementRepository` luôn có giá trị đã nạp (F14 / F13), ghi vào 2.4 #35, #36; nếu không, `arm` chờ `first()` / `awaitLoaded` (và `AppSettingsStore.awaitLoaded` cho feedback) trước khi dựng luật, và ghi vào INIT.
```

## C. Interface

Không có finding riêng. Các dòng đã xét: IFC-01 .. IFC-50 (DT-13), IF-01 .. IF-49 (DT-02): 0 dòng `ANDROID`, 49 dòng `DESIGNED` (ST-C1 không có dòng để kiểm; API Android gián tiếp được ghi ở DT-02: HapticPlayer bọc Vibrator, Room DAO, tệp riêng của app). Mọi `A-F08-nnn` ở cột Origin có trong QA Log LiveGuardian, mọi `A-SP-nn` có trong SharedPorts_QA_Log; 38 dòng thuộc SP-nn khớp chữ ký từng chữ với shared_ports.md, 11 dòng còn lại là nội bộ F08 (#8, #10, #14 .. #24) và hợp đồng pane A-SP-21 (#25 .. #28). Provider / Consumer của mọi dòng khớp quan hệ 2.3 (cả hai chiều), mọi message trong 28 khối T-SEQ có ở 2.4. Bốn dòng 2.4 không có step (#11 `eventsFor`, #13 `purgeOlderThan`, #16 `violationsFor`, #18 `GuardianEventDao.purgeOlderThan`) là cổng cho F11 / F01 và 2.2.2 đã nói rõ, không phải dòng thừa. Các điểm liên quan interface nhưng báo ở nhóm khác: IFC-04 (Consumer `ReportRepository`) ở F02; IFC-02, IFC-23 ở F01; IFC-19 ở F07 và F04; IFC-35, IFC-36, IFC-41 ở F09; IFC-50 ("Không có", `LiveDisplayStandards.flashSchedule`) ở F06.

## Không kiểm tra được

- Nội dung `MatchHit.matchedText` (cụm khớp hay đoạn lời nói) và nhãn BR-004: thuộc F05, không đọc SAD của F05 — ảnh hưởng RSP-19 (chỉ đánh dấu "Đúng" theo SAD của F08).
- SAD F05, F10, F14, F11, F01 chỉ được grep vài dòng để kiểm chéo chữ ký, bên dùng và ghi chú về `disarm`, `LiveDisplayStandards`, `awaitLoaded`; kiểm đầy đủ thuộc dynamic (SD-H7).
- Cách `PersonalKeywordStore`, `EntitlementRepository`, `AppSettingsStore` quản lý trạng thái "đã nạp" (SAD F14 / F13) — cần để trả lời F09.
- Phiên bản Room của dự án và `@Transaction` cho `GuardianEventDao.purgeOlderThan` (A-F08-112, A-F08-116 ghi "chưa kiểm chứng").
- Độ trễ binder và hành vi OEM của `HapticPlayer.pulse` gọi trên matcher thread (Q-if-F08-05 còn Open, có giả định; `VibrationEffect` thuộc F14).
- Hành vi: bản ghi partial cộng dồn cùng cooldown theo thời gian có thể báo lại cùng một câu sau 10 giây; tranh chấp luồng `AppDispatchers.matcher` giữa các engine live (F07, F09) không thấy ở 3.4 của F08 — để dynamic.
