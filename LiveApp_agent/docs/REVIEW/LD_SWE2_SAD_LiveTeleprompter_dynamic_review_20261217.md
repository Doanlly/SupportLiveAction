# Dynamic Design Review — LD_SWE2_SAD_LiveTeleprompter.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_LiveTeleprompter.md (version 1.0.1, 16-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_LiveTeleprompter_SRS.md (version 0.2) |
| QA Log | ../../docs/SWE.2/QA/LiveTeleprompter_QA_Log.md (29 assumption A-F07-101..129, 22 câu hỏi Q-…: 16 Open, 6 Closed) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-01..47) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Dynamic_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_LiveTeleprompter/dynamic/ |
| Static data | ../../docs/REVIEW/LD_SWE2_SAD_LiveTeleprompter_static_review_20261217.md (bảng DT-03, DT-08, DT-12, DT-13 trong ../../docs/REVIEW/LD_SWE2_SAD_LiveTeleprompter/static/) |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 1 | 0 | 0 | 0 | 1 |
| Medium | 1 | 0 | 1 | 5 | 7 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 2 | 0 | 1 | 5 | 8 |

3.1 của LiveTeleprompter đầy đủ: 33 dòng DD-01 (32 scenario của SRS và INIT) đều có ma trận và T-SEQ cùng ID, không có placeholder; các collector của TeleprompterEngine và Presenter có đăng ký và huỷ ở INIT; mọi gesture, text ASR, tín hiệu pha và timer đi vào cùng một hàng đợi của một consumer nên trạng thái engine không cần khoá (A-F07-122). Bốn việc static chuyển sang đã kiểm bằng step: hai việc thành finding mới (F01, F07), hai việc xác nhận finding static (F06, F08) và không có finding mới (xem mục "Việc static chuyển sang dynamic").

Điểm nặng nhất là F01 (Serious): LD_ScrollFallback_UC_001_SQ_001 dừng ASR (#3.1.1) trước khi pha FALLBACK được ghi (#3.1.8.2), nên một lỗi ASR phục hồi được mà F10 đã xử lý theo pha LIVE sẽ khiến vòng khởi động lại của F10 bật ASR lại sau lệnh dừng của F07. Các điểm Medium: ma trận không mô hình state của component sở hữu Given / Then (F02), vòng cuộn đều không có điều kiện dừng ở câu cuối và tín hiệu advance cũ không bị loại (F03), LD_Teleprompter_UC_001_SQ_006 dừng ở `ScriptAligner.align` với kết quả mâu thuẫn (F04), 32 `ref` tới INIT kéo theo cả bước thoát nên end state là Stopped / Detached (F05), T-SEQ thiếu `Output:` cho 80 Output State của ma trận (F06), đổi chế độ cuộn liên tiếp không có trạng thái yêu cầu đang chờ (F07) và cuộc gọi khi người dùng đang giữ thủ công không có đường xử lý (F08, Question). Không có finding nào chạm các quyết định đã chốt DD1 .. DD5 hay C-1 .. C-4.

## Đã báo ở static review

- F01 (static) — bên thu `TeleprompterEngine.position()` sai (ReportRepository gọi lên live-engine; thiếu CheckpointWriter, RehearsalViewModel) — ảnh hưởng 52 step / 22 sequence (STP-0003 … STP-0004, STP-0025 … STP-0026, STP-0042 … STP-0043, STP-0052 … STP-0053, STP-0061 … STP-0062, STP-0071 … STP-0072, STP-0082 … STP-0083, STP-0092 … STP-0093, STP-0119 … STP-0120, STP-0130 … STP-0131, STP-0139, STP-0141, STP-0147 … STP-0148, STP-0153, STP-0155, STP-0171 … STP-0172, STP-0182 … STP-0183, STP-0206 … STP-0207, STP-0238 … STP-0239, STP-0248 … STP-0249, STP-0259 … STP-0260, STP-0270 … STP-0271, STP-0288 … STP-0289, STP-0291 … STP-0292, STP-0302 … STP-0303, STP-0314 … STP-0315, STP-0321 … STP-0322, STP-0330 … STP-0331; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-09, SEQ-10, SEQ-12, SEQ-13, SEQ-15, SEQ-18, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-27, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32)
- F02 (static) — giải mã phím media bỏ qua ACTION_DOWN / ACTION_UP — ảnh hưởng 18 step / 7 sequence (STP-0015, STP-0018, STP-0292, STP-0295, STP-0297, STP-0303, STP-0306, STP-0308, STP-0315, STP-0317, STP-0319, STP-0322, STP-0324, STP-0327 … STP-0329, STP-0339 … STP-0340; SEQ-01, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32, SEQ-33)
- F03 (static) — phím âm lượng: không block nào bắt KeyEvent và gọi `TeleprompterPane.onVolumeKey` — ảnh hưởng 2 step / 2 sequence (STP-0328, STP-0339; SEQ-32, SEQ-33)
- F04 (static) — quy tắc tách câu không xử lý dấu chấm trong số và viết tắt — ảnh hưởng 2 step / 1 sequence (STP-0010 … STP-0011; SEQ-01)
- F05 (static) — vòng phụ thuộc LiveEngine <-> TeleprompterEngine trong đồ thị Hilt — ảnh hưởng 60 step / 23 sequence (STP-0003 … STP-0004, STP-0007 … STP-0008, STP-0014 … STP-0015, STP-0025 … STP-0026, STP-0042 … STP-0043, STP-0052 … STP-0053, STP-0061 … STP-0062, STP-0071 … STP-0072, STP-0082 … STP-0083, STP-0092 … STP-0093, STP-0096 … STP-0097, STP-0100 … STP-0101, STP-0119 … STP-0120, STP-0130 … STP-0131, STP-0139, STP-0141, STP-0147 … STP-0148, STP-0153, STP-0155, STP-0171 … STP-0172, STP-0182 … STP-0183, STP-0206 … STP-0207, STP-0238 … STP-0239, STP-0248 … STP-0249, STP-0259 … STP-0260, STP-0270 … STP-0271, STP-0288 … STP-0289, STP-0291 … STP-0292, STP-0302 … STP-0303, STP-0314 … STP-0315, STP-0321 … STP-0322, STP-0330 … STP-0331; SEQ-01, SEQ-02, SEQ-03, SEQ-04, SEQ-05, SEQ-06, SEQ-07, SEQ-09, SEQ-10, SEQ-12, SEQ-13, SEQ-15, SEQ-18, SEQ-22, SEQ-23, SEQ-24, SEQ-25, SEQ-27, SEQ-28, SEQ-29, SEQ-30, SEQ-31, SEQ-32)
- F06 (static) — đường bắt đầu ở cuộn đều khi ASR hỏng (A-SP-46) thiếu bước ở INIT — ảnh hưởng 2 step / 1 sequence (STP-0007 … STP-0008; SEQ-01)
- F07 (static) — Callback Dependency của MediaKeyHandler ngược quy ước — ảnh hưởng 8 step / 4 sequence (STP-0295, STP-0297, STP-0306, STP-0308, STP-0317, STP-0319, STP-0324, STP-0327; SEQ-28, SEQ-29, SEQ-30, SEQ-31)
- F08 (static) — `MediaKeyHandler.activate()` gọi `MediaSession.setCallback` từ luồng Default — ảnh hưởng 6 step / 1 sequence (STP-0015, STP-0018, STP-0021, STP-0028, STP-0031, STP-0033; SEQ-01)

Số step của F01 và F05 (static) tính theo mọi step dùng interface có trong "Dữ liệu:" của finding (IFC-03, IFC-01), nên lớn hơn phần thực sự sai.

## Việc static chuyển sang dynamic

| Việc | Kết quả kiểm bằng step / sequence | Finding |
|---|---|---|
| `AsrEngine.stop()` (LD_ScrollFallback_UC_001_SQ_001 #3.1.1) chạy trước khi pha FALLBACK được ghi | Xác nhận: #3.1.1 (L1235) đứng trước #3.1.8.2 (L1244) `updatePhase`; vòng khởi động lại của F10 chỉ bị chặn bởi điều kiện pha FALLBACK (T-SEQ "Restart ASR after a recoverable ASR error" của SAD F10 (L2791) #3 .. #6) | F01 (dynamic) |
| Quy tắc bỏ echo khi đổi chế độ nhanh | Quy tắc chỉ so pha với chế độ hiện tại (#3.1.8.3.1, #3.1.7.3.1); nhánh "khác nhau" không có step, A-F07-126 và 3.2 cho LIVE hai cách đọc | F07 (dynamic) |
| Bắt đầu ở cuộn đều khi ASR FAILED (A-SP-46) | Xác nhận F06 (static), có thêm bằng chứng: INIT #2.1.5 (L565) đặt Following vô điều kiện, #2.1.15 (L577) đặt cửa sổ 3 giây; F10 công bố LIVE (T-SEQ "Enter LIVE after the checklist passes" của SAD F10 (L2172) bước 1.1.4.12, L2206 của SAD F10) trước `TeleprompterEngine.start` (1.1.4.14, L2208) nên collector `LiveEngine.state()` của INIT #2.1.9 (L569) nhận LIVE ngay khi đăng ký, trái chế độ TIMER_FALLBACK; 3.2 (L2068) liệt "return to LIVE from FALLBACK" là điều kiện vào Following. Không có T-SEQ cho nhánh này (A-F07-129) | Đã báo ở static F06; không finding mới (DD2) |
| `MediaKeyHandler.activate()` luồng Default so với `MediaSession.setCallback` thread=Main | Xác nhận F08 (static): `TeleprompterEngine.start` do LiveEngine gọi (LiveEngine chạy trên Default, SAD F10 mục 3.3, L4192; vòng engine lấy `AppDispatchers.default()` ở INIT #2.1.1, L561), #2.1.13 (L573) là `sync` không có bước chuyển, #2.1.13.1 (L574) ghi thread=Main; chỉ Presenter có bước `AppDispatchers.main()` (#1.1.3.1) | Đã báo ở static F08; không finding mới (DD2) |

## E. Scenario coverage

SD-E1: 33 dòng DD-01 đều có ma trận đã điền, Sequence ID và khối T-SEQ cùng ID, đúng UC và loại; không có placeholder, không có ma trận hay T-SEQ thừa. SD-E3: INIT có đăng ký và huỷ cho mọi collector của TeleprompterEngine (đăng ký #2.1.6 .. #2.1.12, huỷ #4.1.1 .. #4.1.5) và của Presenter (đăng ký #1.1.3.3 .. #1.1.3.6, huỷ #5.1.1.1). SD-E2: When khớp step 1 ở cả 32 scenario (trigger đúng component: chạm → TeleprompterPane, giọng → AsrEngine, phím → MediaSession / LiveScreen, event hệ thống → LiveEngine); điều kiện chung "phiên LIVE" không báo thiếu (DD5). Một finding về state.

### F02 — Ma trận không mô hình state của component sở hữu Given / Then (UI pane, ASR và micro chạy, popup, con trỏ)

Dữ liệu: SCN-002, SCN-005, SCN-007, SCN-012, SCN-013, SCN-014, SCN-015, SCN-017, SCN-024, SCN-031, SCN-033, DD-01 cột "Kết luận" (27 scenario)

```text
Severity: Medium
Type: Request
Description: [SD-E2] Ở 27 scenario, Input / Output State của ma trận không có state của component sở hữu Given / Then của SRS (pane, ASR và micro chạy, popup, con trỏ), hoặc ghi state khác với Then; các Then này không kiểm được bằng ma trận.
  Chi tiết: Ví dụ đã đối chiếu dòng SAD (số dòng của ma trận là dòng tiêu đề "Scenario-Components mapping"). (1) LD_HandsFree_UC_001_SC_ALTERNATE_005 (ma trận L2023): chỉ có cột LiveScreen và TeleprompterPane (L2029); Input State (L2031) không có LIVE, kịch bản và con trỏ câu 2 sau 5 âm tiết; Output State (L2033) không có state của TeleprompterEngine, trong khi SRS Out.State đòi "reading pointer = sentence 2, 5 syllables read". (2) LD_ScrollFallback_UC_002_SC_ALTERNATE_002 (ma trận L1616, Output State L1627): AsrEngine "ASR running" có ở TeleprompterEngine, nhưng "microphone" (Then "keep the microphone and the ASR running") chỉ có ở ghi chú T-SEQ #5 (L1654), không có Output State nào. (3) LD_Teleprompter_UC_003_SC_MAIN_001 (ma trận L1060), LD_Teleprompter_UC_003_SC_ALTERNATE_001 (L1112), LD_Teleprompter_UC_003_SC_ALTERNATE_002 (L1147): có cột PanicController nhưng Output State là "—" (L1071, L1122, L1158), trong khi Then "remove the panic popup" / Out.State "popup Displayed" của SRS cần state này. (4) Màu pane: LD_Teleprompter_UC_001_SC_MAIN_001 (L613) Input State (L621) không có S10 và `#FFFFFF` / `#9CA3AF` / nền `#000000` của In.UI; LD_Teleprompter_UC_001_SC_EDGE_001 (L753) và LD_HandsFree_UC_001_SC_ALTERNATE_003 (L1936) không có cột TeleprompterPane nên Out.UI (`#FFFFFF`, `#9CA3AF` của câu 1) không có Output State. (5) Output State cuối lệch Out.State của SRS vì ma trận kéo dài quá Then: LD_Teleprompter_UC_003_SC_MAIN_001 (Output State TeleprompterEngine "sentence 3 after 0 syllables" ở L1071, SRS "sentence 2, 5 syllables read"; câu 3 là kết quả của AC 3), LD_Teleprompter_UC_001_SC_EXCEPTION_001 (L844 "Held then Following again", SRS Out.State Held và PAUSED_INTERRUPTED, và không có Output State của LiveEngine), LD_ScrollFallback_UC_001_SC_MAIN_001 (L1218: pane "then sentence 3 after 4.0 seconds" nhưng TeleprompterEngine "sentence 2" trong cùng hàng). (6) Input State không có ScriptAligner "Script of 3 sentences" dù ScriptAligner có step ở LD_Teleprompter_UC_001_SC_EDGE_001 (L761), LD_Teleprompter_UC_001_SC_EXCEPTION_001, LD_Teleprompter_UC_003_SC_MAIN_001 (L1068). (7) LD_ScrollFallback_UC_001_SC_ALTERNATE_002: Then "keep LIVE and ASR running" chỉ có ở Output State của TeleprompterEngine, T-SEQ (SEQ-17) không có LiveEngine và AsrEngine. Nguyên nhân chung: cột ma trận chọn theo component có step. Không tính LD_ScrollFallback_UC_001_SC_ALTERNATE_001, LD_ScrollFallback_UC_001_SC_EDGE_001, LD_ScrollFallback_UC_002_SC_MAIN_001, LD_ScrollFallback_UC_002_SC_ALTERNATE_001, LD_HandsFree_UC_001_SC_ALTERNATE_004 vì chỉ thiếu điều kiện chung "phiên LIVE" (DD5); danh sách 27 scenario ở DD-01 cột "Kết luận".
  Vị trí: 3.1.2 .. 3.1.7, các ma trận và hàng "Input State" / "→ Output State" (L2031, L2033, L1627, L1071, L1122, L1158, L844, L1218); T-SEQ #5 của LD_ScrollFallback_UC_002_SQ_003 (L1654).
  Bằng chứng: SRS Then và Out.State / Out.UI của LD_HandsFree_UC_001_SC_ALTERNATE_005, LD_ScrollFallback_UC_002_SC_ALTERNATE_002, LD_Teleprompter_UC_003_SC_MAIN_001 (Panic popup; AC 3 "sản phẩm mới" hoàn tất câu 2), LD_Teleprompter_UC_001_SC_EXCEPTION_001 (Out.State Held, PAUSED_INTERRUPTED); SD-E2 mục 1 và 3.
  Hậu quả runtime: không đổi mã chạy; người dựng test hoặc SWE.3 từ ma trận không có state kỳ vọng cho micro / ASR chạy, popup đã gỡ, màu pane; các Then này chỉ kiểm được nếu đọc kỹ ghi chú của T-SEQ.
Suggestion: Thêm vào ma trận cột (hoặc giá trị Input / Output State) cho TeleprompterEngine (LD_HandsFree_UC_001_SC_ALTERNATE_005), PanicController (ba scenario LD_Teleprompter_UC_003), TeleprompterPane / TeleprompterPresenter (màu), AsrEngine / LiveEngine và ScriptAligner ở các scenario đã nêu, giá trị lấy từ Given / Then của SRS; với scenario có ma trận kéo dài quá Then, ghi rõ state sau step Then và state sau step cuối, hoặc cắt ma trận ở step Then.

## F. Step realization

SD-F1: step của từng component khớp RSP- và layer ở ST-A9 (UI chỉ vẽ và gửi event, Presenter reduce, engine quyết định, LiveEngine ghi pha, mọi truy cập Room qua repository). SD-F2: mọi interface của step là một dòng 2.4; `AsrEngine.start` / `stop` là lệnh `sync` / `suspend`, kết quả bất đồng bộ về bằng event (`status`, `position`, `notices`). SD-F4: không step nào vi phạm ST-B4 (không mạng trên đường LIVE, không lưu âm thanh hay transcript). SD-F6: nhánh ASR không chạy (LD_ScrollFallback_UC_001_SQ_007), gián đoạn (LD_Teleprompter_UC_001_SQ_006), lỗi thứ ba ngoài cửa sổ 60 giây (LD_ScrollFallback_UC_001_SQ_005) đều kết thúc ở state xác định. SD-F7: ngoài F03, các đường 500 ms và 200 ms của engine không có I/O mạng hay đĩa; đọc `ScriptRepository.blocks` và `CheckpointStore.latest` chỉ ở INIT #2.1.2 và #2.1.4. Hai finding.

### F03 — Vòng cuộn đều: không có điều kiện dừng ở câu cuối và tín hiệu `FixedPaceScroller.advances` cũ không bị loại

Dữ liệu: SCN-015, SCN-027, SCN-013, STP-0183, STP-0184, STP-0289, STP-0290, STM-05, TRX-12, CNC-04, LFC-05, IFC-19

```text
Severity: Medium
Type: Request
Description: [SD-F7] Timer của FixedPaceScroller không có step cho câu cuối của kịch bản, và tín hiệu advance đã xếp hàng không mang số thế hệ nên bước tay hoặc tạm dừng chen vào có thể đặt con trỏ sai.
  Chi tiết: (a) Câu cuối: ở LD_ScrollFallback_UC_001_SQ_001 #5 .. #6.1 (L1253 .. L1256) và LD_ScrollFallback_UC_002_SQ_006 #5 .. #6.1 (L1776 .. L1779) timer hết giờ câu 2 rồi phát chỉ số câu 3; alt #6 chỉ có nhánh "a next sentence exists" và không có step cho timer của câu 3 (câu cuối của kịch bản 3 câu) hay cho advance khi không còn câu kế. 2.4 #19 (L435) chỉ nói "emit the index of the next sentence"; 3.2 FixedPace (L2072) không có lối ra khi hết kịch bản; SRS Q1 (L187) và LD_Teleprompter_UC_001_SC_EDGE_002 chỉ nêu việc hết kịch bản ở Following. (b) Advance cũ: advance đi vào cùng hàng đợi với cử chỉ (A-F07-122, 3.3 L2083) và mang chỉ số câu tuyệt đối (#5.1 "the index of sentence 3"); 3.2 FixedPace (L2072) nói "steps by tap or key restart the time of the new sentence" nhưng không T-SEQ nào có bước tay ở FixedPace. Một advance đã xếp hàng trước bước tay (hoặc trước chạm giữ) vẫn tới sau: #6.1 "set the cursor to sentence 3" đặt con trỏ về câu 3 dù người dùng vừa bước tới câu 3 (nhảy thêm) hoặc lùi về câu 1 (kéo lại); alt #6 chỉ nêu nhánh run = FixedPace, không nêu việc bỏ advance khi run là FixedPacePaused.
  Vị trí: 3.1.5 LD_ScrollFallback_UC_001_SQ_001 #5 .. #6.1 (L1253 .. L1256); 3.1.6 LD_ScrollFallback_UC_002_SQ_006 #5 .. #6.1 (L1776 .. L1779); 2.4 #19 (L435); 3.2 FixedPace (L2072); 3.3 (L2083).
  Bằng chứng: SD-F7 (mỗi timer có điều kiện dừng), SRS Q1 tại ../../docs/SWE.1/LD_SWE1_LiveTeleprompter_SRS.md L187 ("ở cuối kịch bản teleprompter không cuộn thêm"), QA Log A-F07-106 (L65), A-F07-122 (L81).
  Hậu quả runtime: (a) ở câu cuối engine có thể nhận chỉ số ngoài danh sách (lỗi chỉ số) hoặc timer chạy tiếp không dừng; (b) hiếm, nhưng khi người dùng bước tay trong cửa sổ vài mili giây quanh lúc hết giờ thì vị trí lệch 1 .. 2 câu so với ý người dùng.
Suggestion: Thêm nhánh `else` cho alt #6: advance không có câu kế thì timer dừng, `scriptFinished = true`, câu cuối ở lại vùng đọc (như LD_Teleprompter_UC_001_SC_EDGE_002), ghi ở 3.2 và 2.4 #19. Cho `advances()` phát kèm số thế hệ (hoặc engine bỏ advance có chỉ số khác `cursor + 1`), mỗi `start` / `resume` / bước tay / popup tăng thế hệ; ghi rõ advance bị bỏ khi run là FixedPacePaused hoặc PopupHold.
```

### F04 — LD_Teleprompter_UC_001_SQ_006 dừng ở `ScriptAligner.align`; kết quả "câu 2 sau 8 âm tiết" mâu thuẫn với hai scenario cùng đầu vào

Dữ liệu: SCN-007, SCN-002, SCN-004, STP-0104, STP-0105, STP-0039, STP-0068, SEQ-07, IFC-39

```text
Severity: Medium
Type: Request
Description: [SD-F3] Sequence LD_Teleprompter_UC_001_SQ_006 kết thúc ở `ScriptAligner.align` (#7.1.2) mà không có step áp kết quả, và kết quả "câu 2 sau 8 âm tiết" khác "câu 3 sau 0 âm tiết" của hai scenario cùng con trỏ và cùng văn bản.
  Chi tiết: STP-0105 (ma trận step 3, L843) trả "sentence 2 after 8 syllables, 0 sentences lost" cho con trỏ câu 2 sau 5 âm tiết và partial "sản phẩm mới"; STP-0039 (LD_Teleprompter_UC_001_SC_MAIN_001) và STP-0068 (LD_Teleprompter_UC_001_SC_ALTERNATE_002) cùng con trỏ và cùng văn bản trả "cursor sentence 3 after 0 syllables, completed sentence 2"; câu 2 có 8 âm tiết (L757), nên 5 + 3 hoàn tất câu 2. Cũng ở LD_Teleprompter_UC_001_SC_EXCEPTION_001: T-SEQ #7.1.2 (L875) là hàng cuối, sau đó không có step TeleprompterEngine đặt con trỏ, đặt lại cửa sổ 3 giây hay phát `position` / `status`; Output State cuối (L844) ghi "cursor sentence 2 after 5 syllables", tức con trỏ trước khi căn chỉnh.
  Vị trí: ma trận 3.1.2.4.1.1 của LD_Teleprompter_UC_001_SC_EXCEPTION_001 (tiêu đề L832), step 3 (L843) và Output State (L844); T-SEQ LD_Teleprompter_UC_001_SQ_006 #7.1.1 .. #7.1.2 (L874 .. L875); so với LD_Teleprompter_UC_001_SC_MAIN_001 và LD_Teleprompter_UC_001_SC_ALTERNATE_002.
  Bằng chứng: SRS LD_Teleprompter_UC_001_SC_EXCEPTION_001 Acceptance Criteria 3 ("the first accepted alignment shall start from sentence 2 after 5 syllables read, with 0 sentences lost", SRS L439); SD-F3 (kết quả bất đồng bộ có step nhận), SD-H5 (cùng interface, cùng đầu vào, cùng kết quả).
  Hậu quả runtime: không đổi mã chạy; test dựng từ ma trận cho `ScriptAligner.align` của scenario này kỳ vọng kết quả khác với LD_Teleprompter_UC_001_SC_MAIN_001 trên cùng đầu vào, và không có tiêu chí kiểm "0 sentences lost" nào được thực thi (không có step áp kết quả).
Suggestion: Sửa STP-0105 cho cùng quy ước với STP-0039 (hoặc đổi văn bản mẫu thành một cụm không hoàn tất câu 2 và ghi đúng số âm tiết), thêm step áp kết quả (TeleprompterEngine đặt con trỏ, `SmartPauseMonitor.restart`, `position`) vào ma trận và T-SEQ, và đặt Output State cuối bằng giá trị sau căn chỉnh.
```

## G. Sequence (T-SEQ)

SD-G1: participant của 33 T-SEQ khớp cột ma trận và 2.2, thứ tự trái sang phải đúng, Platform chỉ xuất hiện sau Data adapter (`MediaSession` sau MediaKeyHandler). SD-G4: mọi cặp có message nằm trong DT-12 / 2.3; hai quan hệ chiều sai ở 2.3 đã báo ở static F07. Fragment (`alt`, `loop`) cân, điều kiện `alt` khớp ghi chú ma trận; ngoại lệ nhánh `else` của `alt [a next sentence exists]` thuộc F03. Hai finding.

### F05 — 32 `ref` tới LD_LiveTeleprompter_INIT_SQ_001 không giới hạn step nên kéo theo cả bước thoát (TeleprompterEngine = Stopped, Presenter = Detached)

Dữ liệu: SEQ-01, SEQ-02 .. SEQ-33, SCN-002 .. SCN-033, STM-07

```text
Severity: Medium
Type: Defect
Description: [SD-G3] Mọi sequence của UC mở bằng `ref [LD_LiveTeleprompter_INIT_SQ_001]` không giới hạn step, nên bao gồm cả bước kết thúc phiên và rời S10, làm TeleprompterEngine = Stopped và Presenter = Detached trước khi chạy scenario.
  Chi tiết: 32 sequence (LD_Teleprompter_UC_001_SQ_001 .. LD_Teleprompter_UC_001_SQ_006, LD_Teleprompter_UC_002_SQ_001 .. LD_Teleprompter_UC_002_SQ_004, LD_Teleprompter_UC_003_SQ_001 .. LD_Teleprompter_UC_003_SQ_003, LD_ScrollFallback_UC_001_SQ_001 .. LD_ScrollFallback_UC_001_SQ_007, LD_ScrollFallback_UC_002_SQ_001 .. LD_ScrollFallback_UC_002_SQ_006, LD_HandsFree_UC_001_SQ_001 .. LD_HandsFree_UC_001_SQ_006) đều có hàng #1 `ref [LD_LiveTeleprompter_INIT_SQ_001]` với Note như "Pane attached, teleprompter started, collectors registered" và không có "Step n". LD_LiveTeleprompter_INIT_SQ_001 gồm #1 .. #3.1.2.1 (mở S10, start, đăng ký, vẽ khung đầu) rồi #4 .. #4.1.5 (`TeleprompterEngine.stop()`, "Output: TeleprompterEngine = Stopped") và #5 .. #5.1.1.1 ("Output: TeleprompterPresenter = Detached"). Đọc `ref` nguyên văn thì scenario bắt đầu sau khi engine đã Stopped và pane Detached; end state tool đọc từ `Output:` cuối là Stopped / Detached (DD-04 SEQ-02 .. SEQ-33), trái nhãn của `ref` và trái `Input States:` của scenario (Following, FixedPace, Held, MediaSession Active...). Ma trận INIT ghi đúng "Following at sentence 1, after exit Stopped" (L537), nên chỉ các `ref` thiếu giới hạn là sai (DD1: T-SEQ phải bám ma trận). Nguyên nhân chung với finding F04 của LD_SWE2_SAD_TimelinePlanner (cùng cách dùng `ref` tới INIT).
  Vị trí: hàng #1 của 32 T-SEQ (L636, L678, L734, L775, L811, L855, L912, L953, L994, L1033, L1082, L1133, L1169, L1229, L1291, L1330, L1369, L1418, L1451, L1495, L1554, L1597, L1638, L1686, L1727, L1764, L1831, L1875, L1916, L1957, L2000, L2044); INIT #4 .. #5.1.1.1 (L586 .. L598); Output State ma trận INIT (L537).
  Bằng chứng: DD1; ma trận INIT "Following at sentence 1, after exit Stopped" (L537); SD-G3 (`ref` phải tạo đúng điều kiện scenario giả định).
  Hậu quả runtime: người dựng test hoặc SWE.3 chạy cả đường thoát trước scenario, hoặc phải tự đoán đoạn nào của INIT thuộc `ref`; ở SD-H1 (DD-05) chuỗi state Stopped / Detached trở thành giá trị đầu vào của 32 scenario.
Suggestion: Ghi ở cột Note của hàng `ref` "Steps 1 to 3" (tức #1 .. #3.1.2.1, giới hạn step mà tool đọc từ Note), hoặc tách LD_LiveTeleprompter_INIT_SQ_001 thành khối vào và khối thoát với hai ID.
```

### F06 — T-SEQ thiếu `Output:` cho 80 Output State của ma trận

Dữ liệu: ARW-001 .. ARW-082, SEQ-01 .. SEQ-33

```text
Severity: Medium
Type: Request
Description: [SD-G2] DD-04 ghi 82 chỗ lệch giữa Output State của ma trận và `Output:` của T-SEQ, có ở cả 33 sequence: 80 Output State không có `Output:` tương ứng và 2 `Output:` đặt ở participant khác.
  Chi tiết: ARW-001 .. ARW-082: 80 dòng "có ở matrix, không có `Output:` trong T-SEQ" (ví dụ LD_LiveTeleprompter_INIT_SQ_001 thiếu `Output:` cho LiveScreen và MediaKeyHandler, ARW-001 và ARW-002; LD_Teleprompter_UC_001_SQ_001 thiếu cho SmartPauseMonitor, TeleprompterEngine và TeleprompterPane, ARW-003 .. ARW-005) và 2 dòng lệch chỗ: ARW-079 (LD_HandsFree_UC_001_SQ_005 #2.1.1.2, L2006): `Output: media volume steps changed = 0` đặt ở TeleprompterPane trong khi ma trận (L1989) gán "Media volume steps changed = 0" cho LiveScreen; ARW-082 (LD_HandsFree_UC_001_SQ_006 #2.2, L2050): `Output:` của LiveScreen khác chữ với Output State của ma trận (L2033).
  Vị trí: 3.1.1 .. 3.1.7 (toàn bộ 33 T-SEQ), danh sách ARW- ở DD-04.
  Bằng chứng: DD1 (T-SEQ phải bám ma trận); SD-G2 (`Output:` khớp Output State của ma trận).
  Hậu quả runtime: không đổi mã chạy; test dựng từ T-SEQ không có state kỳ vọng cho các component này.
Suggestion: Thêm `Output:` vào step cuối của từng component có Output State ở ma trận (hoặc bỏ Output State thừa khỏi ma trận); đặt `Output: media volume steps changed = 0` ở step của LiveScreen và thống nhất chữ của ARW-082 với ma trận.
```

## H. Tương tác giữa các scenario

SD-H1 (DD-05, STM-01 .. STM-10): mọi giá trị pha và run được giả định đều có scenario hoặc INIT đặt, trừ cạnh "bắt đầu ở FALLBACK" (static F06) và cạnh PAUSED_INTERRUPTED từ giữ thủ công (F08). SD-H2 (DD-06, TRX-01 .. TRX-15): lỗ hổng ở TRX-02 (F08), TRX-11 (F07), TRX-12 (F03). SD-H4 (DD-08, LFC-01 .. LFC-10): đủ cặp tạo / huỷ cho MediaSession, collector, cửa sổ Smart Pause; thiếu ở timer cuộn đều (F03) và coroutine khởi động ASR (F07). SD-H5: kết quả của `ScriptAligner.align` lệch giữa hai scenario (F04). SD-H6 (DD-09): hai nút không tới được, cả hai đã có finding. SD-H7: F08 (Guardian) tạm dừng theo pha FALLBACK (T-SEQ "Pause the Guardian when the session enters FALLBACK" của SAD F08 (L1163)) nên ASR bật lại ở F01 không gây cảnh báo, chỉ dùng micro. Ba finding.

### F01 — `AsrEngine.stop()` chạy trước khi pha FALLBACK được ghi: vòng khởi động lại ASR của F10 có thể bật ASR lại khi đã vào cuộn đều

Dữ liệu: SCN-015, SEQ-15, STP-0171, STP-0172, STP-0176, STP-0177, STM-03, STM-08, CNC-01, LFC-07, IFC-36, IFC-42, IFC-03

```text
Severity: Serious
Type: Defect
Description: [SD-H3] Trong LD_ScrollFallback_UC_001_SQ_001 ASR bị dừng ở #3.1.1 trước khi pha FALLBACK được ghi ở #3.1.8.2; trong khoảng đó vòng khởi động lại ASR của F10 vẫn thấy pha LIVE và có thể bật ASR lại.
  Chi tiết: Thứ tự trong LD_ScrollFallback_UC_001_SQ_001: #3.1.1 `AsrEngine.stop()` (sync, trên vòng engine), #3.1.2 `SmartPauseMonitor.cancel`, #3.1.3 `AsrErrorWindow.reset`, #3.1.5 `FixedPaceScroller.start`, #3.1.6 đặt run FixedPace và mode TIMER_FALLBACK, #3.1.7 `status`, #3.1.8 `TeleprompterEngine.position()` tới collector của LiveEngine, #3.1.8.2 `SessionRepository.updatePhase` (ghi Room), #3.1.8.3 `LiveEngine.state()` phát FALLBACK. Phía F10, T-SEQ "Restart ASR after a recoverable ASR error" của SAD F10 (L2791) xử lý một lỗi ASR phục hồi được bằng: đọc `LiveEngine.state()` (#3), chỉ khi pha là FALLBACK mới bỏ (#4, #4.1), nếu không thì `AsrEngine.stop()` rồi `AsrEngine.start(config)` (#5, #6). Điều kiện duy nhất chặn khởi động lại là "pha là FALLBACK" (A-SP-29; F10 mục 3.2 dòng FALLBACK; 3.2 của F07 dòng FixedPace cũng nêu "F10 does not restart it while the phase is FALLBACK"), mà pha chỉ được ghi sau khi ASR đã dừng. Một lỗi ASR phục hồi được (SpeechRecognizer kết thúc sau mỗi quãng ngừng của người nói: T-SEQ khởi động lại ASR của SAD F10 #1 .. #1.1.1.1) mà F10 đã đọc pha LIVE ở #3 trước khi FALLBACK được ghi, và `AsrEngine.start` của F10 (#6) đến sau `AsrEngine.stop()` của F07 (#3.1.1), sẽ bật ASR lại; sau đó pha thành FALLBACK, F10 không khởi động lại nữa và F07 không dừng lần nữa. Khoảng nguy cơ kéo dài từ #3.1.1 tới khi pha FALLBACK được ghi (#3.1.8.2, một lần ghi Room): F10 chỉ cần đọc pha (#3) trước thời điểm đó và gọi `AsrEngine.start` (#6) sau #3.1.1. Người dùng chọn cuộn đều đúng lúc ASR đang lỗi liên tục (hoặc chấp nhận đề xuất sau 3 lỗi trong 60 giây, LD_ScrollFallback_UC_001_SQ_002) nên khả năng một lần khởi động lại đang diễn ra không nhỏ (chưa đo được, xem "Không kiểm tra được"). Thêm nữa #3.1.1 là `sync` trên vòng engine, đứng trước `status` / `position` (#3.1.7, #3.1.8) trong ngân sách 500 ms của SRS Q13, và `SpeechRecognizerAdapter.stop()` chạy ở Main (T-SEQ khởi động lại ASR của SAD F10 #5.1), nên thời gian dừng ASR cộng vào độ trễ thấy được của việc chuyển chế độ.
  Vị trí: LD_ScrollFallback_UC_001_SQ_001 #3.1.1 (L1235), #3.1.6 (L1240), #3.1.8 (L1242), #3.1.8.2 (L1244), #3.1.8.3 (L1245); T-SEQ khởi động lại ASR của SAD F10 (L2791) #3 .. #6 (L2802 .. L2810); mục 3.2 dòng FALLBACK (L4176); SAD LiveTeleprompter 3.2 dòng FixedPace (L2072).
  Bằng chứng: SharedPorts_QA_Log A-SP-29 (L45), QA Log A-F07-111 (L70), Q-if-F07-03 (L26): F07 tự dừng ASR khi vào FALLBACK, F10 không khởi động lại khi pha là FALLBACK; Output State AsrEngine "Stopped, no recognition runs" của LD_ScrollFallback_UC_001_SC_MAIN_001 (L1218); API Android `RecognitionListener.onError` (ERROR_NO_MATCH, ERROR_SPEECH_TIMEOUT) khi người nói ngừng, như SAD F10 ghi ở T-SEQ khởi động lại ASR của SAD F10 #1.1.
  Hậu quả runtime: ASR và micro chạy trong pha FALLBACK, trái A-SP-29 và Output State của scenario; Guardian (F08) tạm dừng theo pha nên bỏ văn bản, chỉ tốn micro và pin; lần chọn "theo giọng" sau đó gọi `AsrEngine.start` trên engine đang chạy.
Suggestion: Đổi thứ tự: đặt run FixedPace và mode, phát `position` (#3.1.6 .. #3.1.8) trước, rồi gọi `AsrEngine.stop()` khi echo FALLBACK về (nhánh "bằng nhau" của #3.1.8.3.1, lúc đó pha đã ghi nên các lần khởi động lại sau đó của F10 bị bỏ qua). Để đóng cả khoảng còn lại (F10 đã đọc LIVE trước đó), điều phối viên thêm một dấu "dừng có chủ đích" (cờ trong `AsrEngine` hoặc LiveEngine) hoặc F10 đọc lại pha ngay trước `AsrEngine.start` ở #6 (đổi cổng chung, qua điều phối viên). Ghi lựa chọn vào A-F07-111 và A-SP-29, sửa T-SEQ và Output State của LD_ScrollFallback_UC_001_SC_MAIN_001.
```

### F07 — Đổi chế độ cuộn liên tiếp: echo `LiveEngine.state()` chỉ so với chế độ hiện tại, khởi động ASR bằng coroutine con không có trạng thái "đang chờ", `stop` không huỷ coroutine con

Dữ liệu: SCN-015, SCN-018, SCN-021, SCN-024, SCN-025, SCN-030, SCN-031, SEQ-15, SEQ-18, SEQ-21, STP-0171, STP-0172, STP-0206, STP-0207, STP-0227, STP-0228, CNC-02, CNC-03, TRX-11, LFC-07, IFC-38

```text
Severity: Medium
Type: Request
Description: [SD-H3] Quy tắc bỏ echo chỉ so pha với chế độ hiện tại và coroutine khởi động ASR không có trạng thái "đang chờ", nên đổi chế độ lần hai trước khi lần một xong không cho kết quả xác định.
  Chi tiết: (a) Echo: #3.1.8.3.1 (LD_ScrollFallback_UC_001_SQ_001, L1246), #3.1.7.3.1 (LD_ScrollFallback_UC_001_SQ_004, L1385), #3.1.4.3.1 của LD_ScrollFallback_UC_002_SQ_003 (L1651), #3.1.5.3.1 của LD_ScrollFallback_UC_002_SQ_004 (L1700), #3.1.4.3.1 của LD_HandsFree_UC_001_SQ_003 (L1930), #3.1.5.3.1 của LD_HandsFree_UC_001_SQ_004 (L1972) đều là "compare the phase X with the own scroll mode: equal, ignore". Echo đi qua `position` → LiveEngine → `SessionRepository.updatePhase` (Room) → `LiveEngine.state` → hàng đợi engine nên đến sau một khoảng, trong khi cử chỉ mới có thể đã đổi chế độ. Nhánh "khác nhau" không có step: A-F07-126 nói LIVE đưa về Following và mọi giá trị pha khác bị bỏ; 3.2 (L2068) liệt "return to LIVE from FALLBACK" là điều kiện vào Following. Echo FALLBACK hoặc PAUSED_MANUAL cũ vô hại vì bị bỏ; một echo LIVE cũ tới khi engine đã vào FixedPace lần hai có thể đọc là "về Following", mà ASR đã bị dừng ở #3.1.1, nên Following không có văn bản. Cửa sổ là một lần ghi Room (vài chục ms, lâu hơn khi IO bận): hiếm với chạm, có thể với tai nghe bấm đôi. (b) Khởi động ASR: LD_ScrollFallback_UC_001_SQ_004 #3.1.1 (L1375) chạy `AsrEngine.start` trong coroutine con tới 2 giây và "the fixed pace keeps running meanwhile"; không có status "đang khởi động" nên pane vẫn hiện nút "theo giọng" cho tới #3.1.6, người dùng chạm lần hai; guard #3.1 (L1374) chỉ xét run FixedPace / FixedPacePaused nên khởi động lần hai. LD_ScrollFallback_UC_001_SQ_007 #3.1.3 (L1503) gọi `AsrEngine.stop()` khi coroutine hết hạn và #3.1.4 (L1504) "keep the run FixedPace" không kiểm run hiện tại: nếu lần đầu đã thành công (run Following), `stop()` của lần hai dừng ASR đang chạy; #3.1.3 chỉ có mục đích "cancels a start that may still complete late". (c) Kết thúc phiên: INIT #4.1.1 (L588) chỉ huỷ collector; coroutine con khởi động ASR không được nêu; nếu `AsrEngine.start` hoàn tất sau `AsrEngine.stop()` của F10 (thứ tự A-F10-146: pha trước, rồi dừng engine; F10 mục 3.2 L4177) thì ASR chạy khi FGS đã dừng (C-3). SAD không nói `stop()` huỷ scope nên (c) chưa chắc.
  Vị trí: như (a) .. (c); 3.2 (L2068, L2072); 3.3 (L2083).
  Bằng chứng: QA Log A-F07-111 (L70), A-F07-112 (L71), A-F07-122 (L81), A-F07-126 (L85); SharedPorts_QA_Log A-SP-29 (L45); F10 mục 3.2 dòng ENDED (L4177); C-3.
  Hậu quả runtime: Following mà không có ASR (teleprompter đứng, Guardian của F08 cũng không nghe) trong khi pha vẫn LIVE, hoặc hai lần khởi động ASR; hiếm nhưng khó phát hiện vì không có lỗi nào được báo.
Suggestion: (1) Thêm vào engine trạng thái yêu cầu đang chờ (loại và số thứ tự): cử chỉ đổi chế độ khi có yêu cầu chờ thì bỏ hoặc xếp hàng; echo chỉ bị bỏ khi khớp yêu cầu gần nhất. (2) Viết nhánh "khác nhau" của #3.1.8.3.1, #3.1.7.3.1 và các bước cùng mẫu: echo cũ bị bỏ; LIVE chỉ đưa về Following khi run là Held by interruption (đúng A-F07-126); sửa dòng "return to LIVE from FALLBACK" ở 3.2. (3) Ở LD_ScrollFallback_UC_001_SQ_007 #3.1.2 .. #3.1.4 và LD_ScrollFallback_UC_001_SQ_004 #3.1.2 .. #3.1.7 kiểm "run vẫn là FixedPace" trước khi áp kết quả hoặc gọi `AsrEngine.stop()`. (4) Ghi ở INIT #4.1.1 rằng `stop()` huỷ coroutine con trước khi trả về.
```

### F08 — Cuộc gọi hoặc mất micro khi người dùng đang giữ thủ công (PAUSED_MANUAL): không scenario, F10 chỉ ghi PAUSED_INTERRUPTED từ LIVE

Dữ liệu: TRX-02, TRX-03, STM-04, SGR-09, SCN-007, SEQ-07, STA-02, TRN-08, TRN-15

```text
Severity: Medium
Type: Question
Description: [SD-H2] 3.2 và A-F07-126 cho engine vào Held by interruption từ mọi run, nhưng F10 chỉ ghi PAUSED_INTERRUPTED từ LIVE; cuộc gọi khi đang giữ thủ công (ASR vẫn chạy) không có đường xử lý.
  Chi tiết: 3.2 Held by the user (L2070): "The ASR keeps running"; Held by interruption (L2071): vào khi "LiveEngine publishes PAUSED_INTERRUPTED"; A-F07-126: engine chỉ dùng PAUSED_INTERRUPTED → Held, LIVE → Following, ENDED → dừng; các giá trị pha khác bị bỏ qua. Phía F10: `LiveEngine.markInterrupted` là "Commit LIVE to PAUSED_INTERRUPTED" (2.4 #24, F10 L1154); SRS F10 Q13 (../../docs/SWE.1/LD_SWE1_LiveSessionLifecycle_SRS.md L824, L863): xử lý gián đoạn chỉ áp dụng khi ASR đang chạy (LIVE) và "ngoài LIVE không có ASR để tạm dừng". Nhưng ở PAUSED_MANUAL ASR vẫn chạy (3.2 của F07, SRS F07 Q2 L189), và bảng chuyển trạng thái của F10 (../../docs/SWE.1/LD_SWE1_LiveSessionLifecycle_SRS.md, dòng 4 .. 6 ở L216 .. L218) chỉ có LIVE → PAUSED_INTERRUPTED, không có PAUSED_MANUAL → PAUSED_INTERRUPTED. Sequence duy nhất cho gián đoạn là LD_Teleprompter_UC_001_SQ_006 với Input State Following. Khi người dùng đã tạm dừng thủ công rồi có cuộc gọi hoặc mất micro, F10 gọi `AsrEngine.stop()` (T-SEQ "Pause when the microphone is lost" của SAD F10 (L2607) #1.1.2.2, L2617) rồi `LiveEngine.markInterrupted` (#1.1.2.3, L2620); `updatePhase` kiểm bảng chuyển trạng thái (#1.1.2.3.1) nên có thể từ chối cạnh không có trong bảng: pha còn PAUSED_MANUAL, ASR đã dừng, banner "Mất micro" không đi cùng pha (chưa chắc, tùy cách `markInterrupted` xử lý kết quả). Câu trả lời có thể đi hai hướng nên chưa kết luận lỗi.
  Vị trí: 3.2 (L2070, L2071); F10 2.4 #24 (L1154); T-SEQ LD_Teleprompter_UC_001_SQ_006 (L850 .. L875).
  Bằng chứng: QA Log A-F07-126 (L85); SRS LiveSessionLifecycle Q13 (L824, L863); SRS F10 bảng chuyển trạng thái dòng 6 (L218); SD-H2 (tổ hợp trigger × điều kiện không có scenario).
  Hậu quả runtime: nếu không quyết định, người đang tạm dừng teleprompter khi có cuộc gọi gặp trạng thái ASR dừng mà pha không đổi (hoặc F07 và F10 hiểu khác nhau); đường này xảy ra thường (tạm dừng rồi nhận cuộc gọi).
Suggestion: Hỏi điều phối viên / SWE.1 (F10): (a) nếu PAUSED_MANUAL cũng phải chuyển PAUSED_INTERRUPTED (và quay về PAUSED_MANUAL hay LIVE khi hết gián đoạn): thêm cạnh vào SRS 5.2, scenario cho F07 và F10, sửa `markInterrupted` và 3.2; (b) nếu chỉ LIVE chuyển: ghi A-F07 mới "engine bỏ PAUSED_INTERRUPTED khi run là Held by the user, FixedPace, PopupHold", sửa A-F07-126 và ghi chú ở 3.2, và F10 nêu việc dừng / khởi động lại ASR khi PAUSED_MANUAL không đổi pha.
```

## Không kiểm tra được

- Độ trễ thật của `SessionRepository.updatePhase` (Room) và tần suất lỗi ASR lúc chọn cuộn đều: quyết định xác suất của cửa sổ ở F01 và F07 (a); chỉ xét ở mức thiết kế.
- `SpeechRecognizer.stopListening` / `destroy` có phát `onError` hay làm `AsrEngine.errors` phát trong cửa sổ của F01 trên máy thật hay không: chưa kiểm chứng ("không chắc"); F01 vẫn đúng với lỗi ASR phục hồi được xảy ra tự nhiên (sau mỗi quãng ngừng của người nói).
- Vòng đời collector `position()` và `sentences()` của LiveEngine ở phía thoát (SAD F10 mục EXIT), và việc `stop()` của TeleprompterEngine huỷ coroutine con (F07 (c)): SAD không nêu; chỉ đối chiếu F10 ở các bước dẫn trong báo cáo.
- Chính sách tràn đệm `SharedFlow` của luồng phím (đệm thêm không nêu kiểu tràn): DD-07 CNC-08.
- Hành vi nhận phím media khi S10 ở nền (Q-beh-F07-10, Open) và `MediaSession` có nhận phím khi chưa có PlaybackState (Q-beh-F07-09, Open): đã nêu ở static.
- Các ghi chú dài của pack bị cắt "…": các finding chỉ dựa vào dòng SAD đã đối chiếu, anomaly chỉ dựa vào phần hiển thị không được dùng.
- Section 3.2, 3.3, 3.4 (nhóm I): ngoài phạm vi lượt này; DD-05, DD-07, DD-08 đã chuẩn bị sẵn.
- SAD LiveGuardian chỉ đọc dòng FALLBACK (T-SEQ "Pause the Guardian when the session enters FALLBACK" của SAD F08 (L1163)) cho SD-H7; không đối chiếu từng sequence của F08.
