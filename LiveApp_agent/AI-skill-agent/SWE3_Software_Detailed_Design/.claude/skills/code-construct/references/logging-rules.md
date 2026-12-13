> **Tài liệu tự chứa** — quy tắc ghi log của code Kotlin sinh ở PHASE_D (KT-38, KT-39). LiveApp có đường thời gian thực (partial ASR → cảnh báo ≤ 300 ms)
> và ràng buộc riêng tư (BR-004), nên log phải **ít, có chủ đích, không chứa nội dung người dùng nói**.

# Logging rules (PHASE_D)

## 1. API: `AppLogger` (module `core`)

Mọi log đi qua interface `AppLogger` (inject bằng Hilt; hiện thực bằng Timber trong `core`). CẤM `android.util.Log`, `println`, `Timber.x(...)` trực tiếp ở module khác (KT-38).

```kotlin
interface AppLogger {
    fun d(tag: String, message: String)
    fun i(tag: String, message: String)
    fun w(tag: String, message: String, throwable: Throwable? = null)
    fun e(tag: String, message: String, throwable: Throwable? = null)
}
```

- Module domain thuần (`matcher`) **không** phụ thuộc `AppLogger` nếu chưa cần — tránh kéo phụ thuộc; log thuộc tầng gọi (live-engine/data). Cần log trong domain → nhận `AppLogger` qua constructor.
- Không có `v`: dùng `d` cho chi tiết gỡ lỗi; build release tắt `d` (Timber tree).

## 2. TAG

Mỗi class có log định nghĩa một hằng: `private companion object { const val TAG = "GuardianEngine" }` (tên class, ≤ 23 ký tự; dài hơn → viết tắt hậu tố `ViewModel`→`VM`, `Repository`→`Repo`).
Tag duy nhất trong module. Class không log thì không cần TAG.

## 3. Format message

`[<methodName>] key=value, key=value` — `methodName` đúng tên hàm chứa dòng log. Tiền tố tuỳ chọn để grep: `#state`, `#event`, `#branch`, `#error`.
Giá trị là mã/số/enum/độ dài/độ trễ — không câu dài, không nội dung văn bản.

## 4. Khi nào log (và khi nào KHÔNG)

| Tình huống | Level | Ghi chú |
|---|---|---|
| Chuyển trạng thái của unit có T-STM (`#state from=ARMED, to=PAUSED`) | `i` | Mỗi transition 1 dòng |
| Sự kiện vòng đời quan trọng (bắt đầu/kết thúc phiên, FGS start/stop, quyền bị từ chối) | `i` | Không kèm dữ liệu người dùng |
| Nhánh nghiệp vụ bất thường có hành vi riêng (`#branch` index chưa sẵn sàng) | `w` | Khớp bảng Error handling 3.x.6 |
| Exception bị bắt (không phải `CancellationException`) | `e` / `w` + throwable | Luôn kèm throwable; xử lý theo KT-15..17 |
| Chi tiết gỡ lỗi cục bộ | `d` | Tắt ở release |
| **Đường nóng** (mỗi partial ASR, mỗi khung audio, vòng lặp matcher) | — | KHÔNG log từng lần; tối đa bộ đếm/độ trễ tổng hợp mỗi N giây ở `d` (KT-38) |
| Getter/hàm thuần/mapper/helper private | — | Không log |

Không bắt buộc `#in/#out` ở mọi hàm. Với hàm có Method ID: log chỉ khi thuộc bảng trên.

## 5. Riêng tư và an toàn (KT-39, KT-40, KT-41)

- CẤM log: transcript/văn bản người dùng nói, nội dung kịch bản, cụm từ cấm trúng, email/ID người dùng, token, khoá, nội dung hoá đơn. Log mã (`entryId`), độ dài, số đếm, `severity`, độ trễ ms.
- CẤM log dữ liệu âm thanh (kích thước buffer được phép, nội dung không).
- Lỗi mạng/Edge Function: log mã HTTP và tên hàm, không log body.
- Validator PHASE_D cảnh báo (WARN) khi chuỗi log tham chiếu biến tên `transcript`/`partialText`/`text`/`phrase`; reviewer kiểm thủ công bằng KT-39.

## 6. Kiểm chứng

`validate_phase_d.py`: FAIL khi có `android.util.Log`/`println`/`Timber.` ngoài module `core`; WARN khi log nằm trong vòng lặp (`for`/`while`/`collect`) hoặc tham chiếu biến văn bản người dùng.
Bảng Rule coverage (báo cáo Bước 4) ghi KT-38/KT-39 Applied/N-A kèm lý do.
