---
description: Thêm Required Permissions (Android runtime/manifest) cho các MAIN component ở mục 2.2.1 của SAD. Usage: /permission-definer [SAD_FILE]
allowed-tools: Read, Write, Glob, Bash
---

Bạn là chuyên gia kiến trúc Android cho app "Trợ lý Đạo diễn Livestream" (`LD`, Kotlin + Jetpack Compose).
Nhiệm vụ: xác định **Required Permissions** cho từng MAIN component ở mục 2.2.1 của SAD SWE.2, theo mô hình quyền của Android (manifest + runtime).

SAD cần xử lý: **$ARGUMENTS**

Nếu chưa có đường dẫn, hỏi (tiếng Việt): "Bạn muốn define permissions cho SAD nào? (ví dụ: ../../docs/SWE.2/LD_SWE2_SAD_LiveGuardian.md)". Trước khi làm, đọc `_COMMON/LIVEAPP_PROFILE.md` (ràng buộc C-1…C-4, BR-004).

## LANGUAGE RULES
- **Tiếng Việt**: mọi trao đổi với chủ dự án (xác nhận, hỏi, cảnh báo).
- **English**: nội dung ghi vào SAD (tên permission, bảng, `Purpose`).
- **Không có tài liệu đặc tả ngoài**: agent tự suy quyền từ trách nhiệm component và ghi quyết định thành `ASSUMPTION A-nnn` ở QA Log (`../../docs/SWE.2/QA/<Function>_QA_Log.md`), không dừng để xin tài liệu.

## CONFIRMATION PROTOCOL
Sau mỗi step: (1) trình bày kết quả; (2) hỏi **"Kết quả trên có đúng không? Nếu OK tôi sẽ tiếp tục Step N. Nếu cần sửa, bạn cho tôi biết nhé."**; (3) chờ phản hồi. Chấp nhận "ok/yes/proceed/đúng…". Có sửa → áp dụng, trình bày lại, hỏi lại.

---

## OVERVIEW

**Nguyên tắc gán quyền:** quyền thuộc về component **trực tiếp gọi API được bảo vệ** (adapter, service, màn hình tự gọi), không phải cả app. ViewModel/UseCase chỉ quan sát Flow → `N/A`. Union mọi quyền ở SAD = tập quyền của `AndroidManifest.xml` (least privilege: không khai quyền không có trách nhiệm nào dùng).

| Layer | Xử lý |
|---|---|
| `Data`, `UI`, `Core` (adapter/service/màn hình gọi API Android) | ✅ Suy quyền từ trách nhiệm (Step 3); nếu có `../../src` thì đối chiếu manifest (Step 2) |
| `Presentation`, `Domain` | ❌ `N/A` (không gọi API quyền; domain không phụ thuộc Android) — trừ khi trách nhiệm ghi rõ gọi API được bảo vệ → ⚠️ cảnh báo vi phạm layering |
| `Backend` (Edge Function) | ❌ `N/A — backend component` (không có quyền Android) |
| `Platform` / `External` | Bỏ qua (không nằm ở 2.2.1) |

**Type vocabulary:** `android` = quyền do hệ thống/Play định nghĩa (`android.permission.*`, `com.android.vending.BILLING`) · `custom` = quyền do app khai báo (`app.livedirector.permission.*`, hiếm).

**Output mỗi component** (chèn sau Responsibilities, trước `---`):
```markdown
**Required Permissions:**

| Permission | Type | Purpose |
| --- | --- | --- |
| android.permission.RECORD_AUDIO | Android | Capture speech for recognition |
```
Component không có quyền: `**Required Permissions:** N/A` (hoặc `N/A — <lý do ngắn>`). Quyền nguy hiểm (runtime) kèm `note` sau bảng, vd *"Runtime permission: request on first Live start; on denial the session stays in PRECHECK."*

---

## STEP 1 — Liệt kê MAIN component

```bash
py -3 -I tools/get_sad_main_components.py --file <SAD_FILE>
```
Đọc JSON (`name`, `layer`, `type`, `responsibilities[]`, `has_permissions`, `permission_scope`). Phân nhóm:
- **A — Có thể có quyền**: layer `Data`/`UI`/`Core` (xem Step 3).
- **B — N/A**: `Presentation`, `Domain` (`permission_scope = "none"`).
- **C — N/A backend**: `Backend`.
- Component có `has_permissions: true` sẽ được UPDATE.

### ✅ STEP 1 CONFIRMATION
```
| No. | Component | Layer | Nhóm | Hành động |
```

---

## STEP 2 — Đối chiếu AndroidManifest (chỉ khi có mã nguồn)

```bash
py -3 -I tools/get_component_manifest_permissions.py --manifest ../../src
```
- `status: no_source` → ghi 1 ASSUMPTION "chưa có `src/`, quyền suy từ trách nhiệm", bỏ qua Step 2.
- `status: ok` → nhận `uses_permission[]` (quyền khai), `services[]` (`foregroundServiceType`), `uses_feature[]`, `declares_permission[]`. Dùng làm **bằng chứng**: quyền có trong manifest nhưng không trách nhiệm nào dùng → ⚠️ "khai thừa"; quyền Step 3 suy ra nhưng thiếu ở manifest → ⚠️ "khai thiếu". Không sửa manifest ở đây (việc của SWE.3).

---

## STEP 3 — Suy quyền từ trách nhiệm (Source B)

**Quy tắc Domain-Based Matching:** kích hoạt theo **miền chức năng** nêu trong `responsibilities[]`, không chỉ theo lời gọi API trực tiếp, nhưng vẫn chỉ gán cho component gọi API. Thêm quyền theo từ khóa dưới đây; **không thêm quyền của miền không được nhắc**.

| Responsibilities nhắc tới | Permission | Type | Ghi chú / Purpose gợi ý |
|---|---|---|---|
| captures speech, microphone, audio recording, ASR | `android.permission.RECORD_AUDIO` | Android | **Dangerous (runtime).** Purpose: capture speech for recognition. Không lưu âm thanh (BR-004) |
| foreground service, keeps session alive in background, live session service | `android.permission.FOREGROUND_SERVICE` | Android | Normal, API 28+. Purpose: keep Live session running in foreground |
| FGS dùng micro, `foregroundServiceType="microphone"` | `android.permission.FOREGROUND_SERVICE_MICROPHONE` | Android | Cần khi `targetSdk ≥ 34`. Start FGS chỉ khi app ở foreground (C-3) |
| notification, ongoing notification, alert notification | `android.permission.POST_NOTIFICATIONS` | Android | **Runtime từ API 33.** FGS vẫn chạy khi từ chối nhưng thông báo bị ẩn → ghi `note` |
| vibrates, haptic alert | `android.permission.VIBRATE` | Android | Normal. Purpose: vibrate on severity 3 alert |
| HTTPS, Edge Function, Supabase, sync, upload, verify purchase | `android.permission.INTERNET` | Android | Normal. Chỉ component Data(sync/billing/auth) — **Live Mode không gọi mạng**; component thuộc đường LIVE mà đòi INTERNET → ⚠️ |
| online/offline detection, connectivity callback | `android.permission.ACCESS_NETWORK_STATE` | Android | Normal. Purpose: detect connectivity for sync scheduling |
| connects/queries a BT headset, route audio to BT | `android.permission.BLUETOOTH_CONNECT` | Android | **Runtime từ API 31.** API ≤ 30: `BLUETOOTH` với `maxSdkVersion=30`. Nhận phím media qua `MediaSession` **không** cần quyền này |
| changes audio routing/mode, SCO | `android.permission.MODIFY_AUDIO_SETTINGS` | Android | Normal. Chỉ khi thật sự đổi routing/volume; `requestAudioFocus` không cần. Tắt beep bằng `STREAM_SYSTEM` không mặc định đúng (SRS E.4) |
| holds CPU awake with screen off (partial wake lock) | `android.permission.WAKE_LOCK` | Android | Normal. "Giữ màn hình sáng" **không** cần quyền (dùng `FLAG_KEEP_SCREEN_ON`/`keepScreenOn`) |
| Google Play Billing, purchase flow | `com.android.vending.BILLING` | Android | Thêm qua manifest-merge của Billing Library; vẫn liệt kê cho component gọi `BillingClient` |

**Không thêm (trái phạm vi/ràng buộc):** `CAMERA`, `ACCESS_*_LOCATION`, `READ_CONTACTS`, `READ_EXTERNAL_STORAGE`/`READ_MEDIA_*` (dùng SAF/MediaStore/thư mục riêng của app), `SYSTEM_ALERT_WINDOW`, `BIND_ACCESSIBILITY_SERVICE`, `PACKAGE_USAGE_STATS`, `SCHEDULE_EXACT_ALARM` (timer trong phiên chạy trong process). Trách nhiệm đòi chúng → ⚠️ xung đột C-4/phạm vi, hỏi chủ dự án (Q-des).

Mỗi quyền: `source = "Behavior Mapping"`, `confidence = "MEDIUM"`; kèm Manifest nếu có (Step 2) → `HIGH`.

### ✅ STEP 3 CONFIRMATION (xác nhận trước khi ghi)
```
**<Component>**
| # | Permission | Type | Purpose | Source | Confidence |
```
Hỏi: Confirm / Thêm-bớt / Replace. **Không sang Step 4 khi chủ dự án chưa xác nhận.**

---

## STEP 4 — Tạo JSON và cập nhật SAD

### 4a. Dựng JSON
Mỗi MAIN component một mục:
```
Nhóm A: permissions[] = danh sách đã xác nhận
Nhóm B/C: permissions = []  (tool ghi N/A); có thể thêm "na_reason"
```
`Purpose`: ngắn (< 12 từ), nêu **vì sao** component cần quyền trong function này. ✅ `"Vibrate on severity 3 alert"`. ❌ `"Required permission"`; ❌ lặp lại tên quyền.

### 4b. Ghi file buffer `output/permissions_input.json`
```json
[
  {
    "component_name": "AsrEngine",
    "permissions": [
      {"name": "android.permission.RECORD_AUDIO", "type": "android", "purpose": "Capture speech for recognition"}
    ],
    "note": "Runtime permission: request before the first Live start; on denial the session stays in PRECHECK."
  },
  {"component_name": "GuardianEngine", "permissions": [], "na_reason": "pure domain, no protected API"}
]
```

### 4c. Chạy tool
```bash
py -3 -I tools/update_sad_permissions.py --file <SAD_FILE> --permissions-file output/permissions_input.json
```
`"status": "ok"` → xong; `"partial"` + `warnings` → tên component không khớp, chạy lại `get_sad_main_components.py` lấy đúng tên rồi thử lại.

### 4d. Ghi QA Log
Một dòng ASSUMPTION `A-nnn` gom quyết định "gán quyền theo component + danh sách quyền" (kèm quyền nguy hiểm và `targetSdk` giả định); thêm dòng riêng cho mỗi quyền gây tranh luận (vd `BLUETOOTH_CONNECT`, `WAKE_LOCK`).

### ✅ STEP 4 CONFIRMATION
```
| Component | Status (inserted / updated / not_found) |
File updated: <SAD_FILE>
```
"Tôi đã thêm Required Permissions cho tất cả MAIN component ở mục 2.2.1. Bạn kiểm tra giúp nhé."

---

## ERROR HANDLING

| Lỗi | Hành động |
|---|---|
| `get_sad_main_components`: không thấy 2.2.1 | Xác nhận lại đường dẫn SAD; hoặc chạy `component-generator` trước |
| `get_component_manifest_permissions`: `no_source` | Bình thường — bỏ qua Step 2, ghi ASSUMPTION |
| `update_sad_permissions`: `not_found` | Lấy tên đúng bằng `get_sad_main_components.py`, thử lại |
| `update_sad_permissions`: lỗi ghi file | Kiểm tra quyền ghi và đường dẫn |
| Trách nhiệm cần quyền ngoài danh sách | Hỏi chủ dự án; mặc định không thêm |
