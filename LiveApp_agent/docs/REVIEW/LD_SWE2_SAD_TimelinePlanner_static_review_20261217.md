# Static Design Review — LD_SWE2_SAD_TimelinePlanner.md

| Item | Value |
|---|---|
| SAD | ../../docs/SWE.2/LD_SWE2_SAD_TimelinePlanner.md (version 1.0.2, 17-Dec-2026) |
| SRS | ../../docs/SWE.1/LD_SWE1_TimelinePlanner_SRS.md (version 0.1) |
| QA Log | ../../docs/SWE.2/QA/TimelinePlanner_QA_Log.md (48 assumptions A-F06-101..148, 9 Q-… còn Open) + ../../docs/SWE.2/QA/SharedPorts_QA_Log.md (A-SP-nn) |
| Viewpoints | AI-skill-agent/SWE2_Architecture_Design_Generator/rules/SWE2_Static_Design_Review_Viewpoints.md |
| Intermediate data | ../../docs/REVIEW/LD_SWE2_SAD_TimelinePlanner/static/ |
| Date | 2026-12-17 |

## Tóm tắt

| Severity \ Type | Defect | Confirm | Question | Request | Tổng |
|---|---|---|---|---|---|
| Fatal | 0 | 0 | 0 | 0 | 0 |
| Serious | 0 | 0 | 0 | 0 | 0 |
| Medium | 0 | 0 | 0 | 2 | 2 |
| Cosmetic | 0 | 0 | 0 | 0 | 0 |
| Tổng | 0 | 0 | 0 | 2 | 2 |

Static design của TimelinePlanner nhất quán và tuân phân tầng: 22 block khớp registry (DT-08), 39 quan hệ 2.1 khớp 2.3 và không có ô "Cấm" nào chưa giải thích (DT-12), 40 dòng 2.4 đều là `DESIGNED` với `A-nnn` có thật trong QA Log hoặc SharedPorts_QA_Log, chữ ký các dòng SP khớp shared_ports.md (DT-02, DT-13). Không có dòng `ANDROID`, không có Platform block, không có quyền Android: đúng với SRS (không micro, không mạng, không FGS).

Hai điểm cần làm rõ đều ở mức Medium / Request: nguồn duy nhất của danh sách loại hành động (F01) và ô "Related Use Cases" của DirectorClock (F02). Hai ngoại lệ được ghi nhận là đúng vì đã có quyết định đóng: Presentation thu Flow của repository (A-SP-24, A-F06-134) và `SyncEngine` giữ tên cho cổng `SyncRequester` (A-SP-14).

## A.1 Xác định đủ block

Không có finding riêng. Các dòng đã xét: BLK-01 .. BLK-22 (DT-08) đều "Đủ"; DEP-01 .. DEP-06 (DT-05) và PLT-01 .. PLT-05 (DT-06) không đòi block Platform nào; TRG-01 .. TRG-09, CND-01 .. CND-11 (DT-07) đều có component phát hiện và component chuyển. Ba block `DirectorClock`, `SessionDuplicator`, `PreCheckPanel` / `AppNavHost` / `PreLiveViewModel` là RELATED ở vai trò bên dùng hoặc bên cung cấp của luồng ngoài F06, đúng D8; riêng ô Related Use Cases của `DirectorClock` ở F02.

## A.2 Đúng chức năng nhiệm vụ

### F01 — Danh sách loại hành động theo loại phiên không có một nguồn duy nhất

Dữ liệu: BLK-03, BLK-04, RSP-09, RSP-14, STA-08, MAP-0006, MAP-0158, MAP-0180, MAP-0214, MAP-0236, MAP-0258, MAP-0280

```text
Severity: Medium
Type: Request
Description: [ST-A12] TimelineEditor và TemplateFramePlanner cùng cần tên các khối theo loại phiên (Hook, Body, Mở, Q&A…) nhưng SAD không chỉ rõ bên nào giữ danh sách, nên có thể sinh hai bản.
  Chi tiết: 2.2.1.3 giao cho TimelineEditor việc "Provides action types ... of the form" và INIT hàng 2 ghi "Build action types by session type (internal)"; còn tỷ lệ và tên khối của khung nằm trong hằng số `FrameCatalog` của Domain (QA Log A-F06-120), mà 2.2.1.4 và 2.1 không nêu `FrameCatalog` là thứ TimelineEditor đọc. Hai bản danh sách (một cho ô chọn của biểu mẫu, một cho khung mẫu) có thể lệch tên.
  Vị trí: 2.2.1.3 (L243-248), 2.2.1.4 (L263-268), 3.1.1.1 INIT hàng 2 (L508), 3.1.3 các step "Compute the frame" (L977 và các ma trận LD_TimelinePlan_UC_002 tương ứng).
  Bằng chứng: SRS Q2 (loại hành động chọn từ danh sách theo loại phiên, tên khối của BR-002, cộng "Nhắc câu bắt buộc"); QA Log A-F06-120 (hằng số `FrameCatalog` trong Domain); SAD 2.4.1 `TimelineContext.actionTypes`.
  Hậu quả runtime: khung mẫu tạo mốc có loại hành động (ví dụ "Ưu-nhược") mà ô chọn của biểu mẫu không có; khi người dùng sửa mốc đó, biểu mẫu không chọn được giá trị cũ hoặc ghi sai; đổi tên một khối phải sửa hai nơi.
Suggestion: Ghi ở 2.2.1.3 và 2.2.1.4 rằng `FrameCatalog` (object Domain, package `app.livedirector.ui.timeline.domain`) là nguồn duy nhất của tên khối theo loại phiên; `TimelineEditor.context().actionTypes` = tên khối của `FrameCatalog` cho loại phiên + "Nhắc câu bắt buộc"; INIT hàng 2 ghi "read FrameCatalog" thay cho "build". Nếu tác giả đã định như vậy thì chỉ cần bổ sung câu này, không đổi thiết kế.
```

### F02 — Ô "Related Use Cases" của DirectorClock gán cho LD_TimelinePlan_UC_001 một việc mà UC đó không có

Dữ liệu: BLK-18, REL-30

```text
Severity: Medium
Type: Request
Description: [ST-A14] Bảng 2.2.2 ghi DirectorClock tham gia LD_TimelinePlan_UC_001 ("read the stored milestones in Live Mode") trong khi chính ô Role nói nó không xuất hiện trong sequence nào của SAD.
  Chi tiết: LD_TimelinePlan_UC_001 của SRS chỉ gồm thêm / sửa / xóa / đổi âm báo mốc trên S08; không scenario nào của LD_TimelinePlan_UC_001 có việc đọc mốc ở Live Mode, và không ma trận hay T-SEQ nào có cột DirectorClock. Hàng #12 (SessionDuplicator) ghi đúng "No usecase of this SRS covers the copy"; hàng #11 nên ghi tương tự.
  Vị trí: 2.2.2 hàng 11 (L349); 2.3 #30 (L388); 2.4 #11 (L413).
  Bằng chứng: SRS LD_TimelinePlan_UC_001 (Description L188: chỉ có thêm, sửa, xóa mốc và danh sách trên S08); SRS §2.2 IF-TIMELINE-DATA; SAD LiveDirectorClock 2.2.2 hàng 9 (đọc mốc thuộc use case đọc mốc của F09).
  Hậu quả runtime: truy vết sai: người đọc LD_TimelinePlan_UC_001 tìm step của DirectorClock không thấy, hoặc cho rằng F06 đã phủ việc đọc mốc ở Live Mode trong khi việc đó chỉ được dựng ở SAD của F09.
Suggestion: Sửa ô thành "No usecase of this SRS covers the read in Live Mode (consumer of SP-11; realized in use case đọc mốc của F09 of F09)", cùng cách viết với hàng 12 và 13.
```

## B. Quan hệ

Không có finding riêng. Các dòng đã xét: REL-01 .. REL-39, PAIR-01 .. PAIR-06, INIT-01 .. INIT-06 (DT-12). Mọi cặp có đủ hai chiều và loại đúng; hai quan hệ rơi vào ô "Cấm" của ST-B4 (Presentation thu Flow của repository: REL-06, REL-07 = 2.3 #6, #7, tại L364-365) được giải thích bởi A-SP-24 và A-F06-134 nên kết luận "Đúng (ngoại lệ A-SP-24)". Chưa có dòng nào "Cần xét". Hai điểm lệch về thứ tự sẵn sàng (INIT-01, PAIR-04, PAIR-05: UiState đầu chưa chờ giá trị đầu của `observePhase` và `observe`) là lỗi dòng chảy ở INIT, được báo ở dynamic review (F01 của báo cáo dynamic) chứ không phải lỗi quan hệ.

## C. Interface

Không có finding riêng. Các dòng đã xét: IFC-01 .. IFC-40 (DT-13), IF-01 .. IF-40 (DT-02): 0 dòng `ANDROID`, 40 dòng `DESIGNED`; mọi `A-F06-nnn` có trong QA Log TimelinePlanner, mọi `A-SP-nn` có trong SharedPorts_QA_Log; các chữ ký SP-03, 06, 07, 11, 13, 14, 18, 27 trùng shared_ports.md; ba dòng 2.4 #36, #37, #38 trùng SAD F10 (2.4 hàng 1, 3, 14). Dòng #28 mang tên `SyncEngine` dù `core` gọi qua `SyncRequester`: đúng theo A-SP-14. Các dòng #33, #34, #36, #38, #39, #40 không có step ở 3.1 vì SRS F06 không có scenario sao chép / nút "Bắt đầu" (Q-spec-F06-17 và SRS Q1 Open); chúng gắn với `REL-` nên không phải dòng thừa.

## Không kiểm tra được

- Phiên bản Room của dự án để biết `@Upsert` (Room 2.5.0 trở lên) dùng được hay phải dùng `@Insert(onConflict = REPLACE)` — QA Log A-F06-116 đã ghi "chưa kiểm chứng"; không ảnh hưởng thiết kế.
- Hilt scope của ba use case Domain và ViewModel — SAD không ghi scope nên ST-A15 chỉ kiểm được tên, package, layer, Component ID.
- Việc đóng hộp xác nhận và hủy callback `GateDialogCallback.onResult` (PAIR-06) — dựng ở SAD của F04 / F10, không có trong F06.
