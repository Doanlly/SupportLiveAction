# Interaction Policy — quy tắc giao tiếp và thứ tự trong T-SEQ (LiveApp)

Áp dụng cho mọi khối T-SEQ ở SDD §4. `validate_phase_b.py` kiểm §1, §2 (một phần), §3 (WARN). Kiến trúc nền: `android-architecture-rules.md` (AR-01..AR-15).

## 1. Policy giao tiếp giữa block

Phân loại participant: **actor** (`User`) · **ui** (Stereotype `Screen`) · **vm** (`ViewModel`) · **usecase** (unit §2.2) · **repo** (`Repository`) · **ds** (`DataSource`/`Mapper`/`Supporting` thuộc data) · **ext** (`[ext]`).

| Từ → Đến | Cho phép | Ghi chú |
|---|---|---|
| actor → ui | Có | Hành động người dùng (`tap "…"`, `longPress`, `swipe`, `type`) |
| actor → ext | Có | Chỉ `speak "…"` tới micro/ASR (`SpeechRecognizer[ext]`, `AudioRecord[ext]`) |
| ui → vm | Có | **Chỉ** `onEvent(UiEvent)` hoặc `onXxx(...)` (AR-04) |
| vm → ui | Có, **async** | **Chỉ** phát `UiState` (StateFlow) / `UiEffect` (Channel → Flow); Message phải chứa `UiState`/`UiEffect` |
| vm → usecase | Có | Method đúng 3.x.6 |
| usecase → usecase | Có | Method đúng 3.x.6 của bên được gọi |
| usecase → repo | Có | Method của `I<Feature>Repository` ghi ở 3.x.8 |
| usecase → vm | Có, **async** | Chỉ là phát `Flow` (Observe/Event) mà vm đang collect |
| repo → ds | Có | Impl gọi DataSource/Room Dao/Edge Function client |
| repo → usecase | Có, **async** | Chỉ là phát `Flow` |
| ds → repo | Có, **async** | Phát Flow sau `callbackFlow` / kết quả truy vấn |
| repo, ds, usecase → ext | Có | Android API / thành phần SWE.2 khác / Supabase / Play Billing (usecase → ext chỉ cho thành phần SWE.2 khác có interface domain, KHÔNG cho API Android — AR-01) |
| ext → usecase | Có | Component khác gọi unit (vd `LiveEngine` gọi `findForbidden`) |
| ext → ds, ext → repo | Có, **async** | Callback Android (`RecognitionListener`, `BillingClientStateListener`…) |
| ext → ext | Có | Luồng nằm ngoài component (nên dùng `ref`) |
| **ui → usecase / repo / ds / ext** | **CẤM** | Composable không gọi UseCase/Repository (KT-29) |
| **usecase → ui** | **CẤM** | Domain không biết UI |
| **repo/ds → vm, repo/ds → ui** | **CẤM** | |
| **vm → repo / ds / ext** | **CẤM** | ViewModel chỉ gọi UseCase (AR-04) |
| **usecase → ds**, **usecase → Android API** | **CẤM** | Qua Repository interface / domain không import Android (AR-01) |
| **ui/vm → data**, **domain → data/ui** | **CẤM** | Chiều phụ thuộc AR-01 |

`return` rows không kiểm policy. `self` chỉ From = To. Message tới unit PHẢI khớp tên method/Flow trong §3 (validator kiểm).

## 2. Thứ tự thao tác người dùng: request → notify

User action gửi lệnh tới domain luôn theo thứ tự:

1. `User → Screen` (tap) → `Screen → ViewModel.onXxx()`;
2. `ViewModel → UseCase.method()` (request thật) — **trước** mọi thay đổi `UiState` cho trạng thái miền;
3. **Notify**: ViewModel cập nhật `UiState` khi nhận kết quả/Flow từ UseCase (mặc định, `CONFIRMED`) → `ViewModel → Screen (UiState)`.

Được phép trước bước 2: chỉ cập nhật trạng thái **thuần hiển thị** của chính Screen (ripple, ghi `Note: visual only`) — không thay `UiState` miền. Cấm self-message mô tả "tự cập nhật trạng thái miền trước khi có kết quả" trừ khi item được chọn `OPTIMISTIC` (§3).

## 3. Interaction của item: `CONFIRMED` (mặc định) vs `OPTIMISTIC`

Quyết định của chủ dự án — agent chỉ **đề xuất** ở Bước 0 và ghi `item_interaction` vào front-matter.

| Giá trị | Ý nghĩa | T-SEQ |
|---|---|---|
| `CONFIRMED` (mặc định) | `UiState` miền chỉ đổi khi UseCase/Repository báo kết quả (kết quả `Success`/phần tử Flow) | Dòng cập nhật `UiState` nằm SAU dòng kết quả của UseCase; không có Note OPTIMISTIC |
| `OPTIMISTIC` | `UiState` đổi ngay khi request được **chấp nhận** (`Accepted`), không chờ Flow xác nhận; nếu sau đó Flow báo khác → `UiState` theo Flow (nguồn sự thật) | Dòng cập nhật `UiState` nằm trong nhánh `alt [Accepted]`, Note `Interaction=OPTIMISTIC (user choice)`; vẫn có chuỗi Flow xác nhận theo report sau đó |

- **Không** có cơ chế lock / timeout / revert giả lập: UI luôn phản ánh nguồn sự thật cuối (AR-07). Nhánh `else`/`Failure` không đổi `UiState` miền (chỉ phát `UiEffect` báo lỗi).
- Item gửi request mà `item_interaction` chưa có khoá → vẽ `CONFIRMED`, đưa vào báo cáo kèm đề xuất.
- Khoá map: `<Screen> <Item>` (vd `S10 BtnPanic: OPTIMISTIC`). Màn hình lấy từ SRS §5.1 (S01–S14).

## 4. Điều kiện chặn thao tác (blocking conditions)

Điều kiện chặn của LiveApp là **trạng thái/quyền** và do **UseCase** quyết định (pre-condition 3.x.6), không do Screen:

- Phiên không ở trạng thái cho phép (vd Pre-check chưa xong, `ENDED`) → UseCase trả `Failure(<reason>)`; ViewModel phát `UiEffect` giải thích; Screen có thể vô hiệu hoá nút từ `UiState` (`enabled=false`) nhưng KHÔNG tự quyết.
- Thiếu quyền `RECORD_AUDIO` / không ở tiền cảnh khi cần start FGS microphone (C-3) → luồng xin quyền do ViewModel + `UiEffect.RequestPermission`; UseCase chỉ trả `Failure(PERMISSION_DENIED)`.
- Mâu thuẫn "scenario yêu cầu thao tác khi điều kiện chặn đang đúng" → surface như design defect, không vẽ.

## 5. Cache & nguồn sự thật

- Nguồn sự thật của dữ liệu miền: Repository (Room/Flow) hoặc StateFlow do UseCase/Repository sở hữu; ViewModel/Screen không giữ bản sao nghiệp vụ.
- Observe có replay (`StateFlow`); Event không replay (interface-design-rules A.2.1). T-SEQ không vẽ ViewModel đọc cache của Screen.
- Chỉ UseCase quyết định state miền; trạng thái unit chỉ đổi theo kết quả/`Flow` tầng dưới (AR-07).

## 6. Điều hướng màn hình

`ViewModel` phát `UiEffect.Navigate(<Route>)` (hoặc `UiState` chứa route) → Screen/NavHost thực hiện `navController.navigate(<route>)`. T-SEQ vẽ từ Screen/Nav host tới Route đích; không có Activity/Fragment transaction.
Màn hình đích ghi bằng mã SRS (`S10 Live Mode`) ở Note. Điều hướng có điều kiện = `alt` theo UiState/kết quả UseCase.

## 7. Callback / Flow độc lập — không tự correlate

Mỗi callback Android hoặc phần tử Flow độc lập là **một trigger riêng** với chuỗi publish riêng (ds → repo → usecase → vm → ui). KHÔNG vẽ bước chờ/gộp/debounce/dedupe/coalesce giữa các nguồn nếu SRS/SAD không nêu
(kèm mã FR/BR nguồn trong Note, vd dedupe 10 s: FR-LIVE-005). Scenario có ≥2 nguồn độc lập → mỗi nguồn một chuỗi.
**Nhãn message** cho Flow/UiState: `observeXxx()`/`xxxEvents()` (UseCase), `send(UiEffect.…)` / `uiState: <X>UiState` (ViewModel → Screen); Signal ID (§5) ở cột Note.

## 8. Chuẩn hoá hành động người dùng

`tap "<nhãn>"`, `longPress "<nhãn>"`, `swipe <hướng>`, `speak "<nguyên văn>"`, `type "<nội dung>"`. Mỗi hành động ghi nhãn đúng như SRS §5/Scenario (tiếng Việt nguyên văn).
