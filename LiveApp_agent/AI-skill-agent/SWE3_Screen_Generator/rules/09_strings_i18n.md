# 09 — String resource & i18n

Nguồn: FR-SET-003 + NFR-MAINT-001 ("100% chuỗi trong tài nguyên"; MVP chỉ tiếng Việt, tiếng Anh P2).

## 1. Quy tắc
1. **Mọi chữ hiển thị cho người dùng** (Text, contentDescription, label, placeholder, title, supportingText, nút, thông báo lỗi) lấy từ `stringResource(R.string.<key>)` / `pluralStringResource`. Literal trong Composable = lỗi (checker C04).
2. Tệp: `src/ui/src/main/res/values/strings.xml` = **tiếng Việt (mặc định)**. Chuẩn bị `values-en/strings.xml` khi P2 (không tạo sớm; cấu trúc key đã sẵn sàng). Chuỗi kỹ thuật không dịch: `translatable="false"`.
3. Không ghép chuỗi bằng `+`/template cho câu hoàn chỉnh; dùng format args có thứ tự `%1$s`, `%2$d`. Số nhiều → `plurals`. Thời gian/số → định dạng bằng `Locale` hệ thống (ở VM/formatter), không nhúng vào chuỗi.
4. Dữ liệu người dùng/kịch bản/từ điển (tên phiên, câu thoại, từ cấm, gợi ý thay thế) là **dữ liệu**, không phải chuỗi UI → được nằm trong UiState.
5. Chuỗi UI do VM/domain phát ra (thông báo lỗi…) dùng `UiText` (`sealed interface UiText { data class Res(@StringRes id, args); data class Plain(value) }`) và `Screen` gọi `uiText.asString()`; không để `Context` trong VM.
6. Chuỗi hiển thị cho người dùng tuân tông tiếng Việt thân thiện, ngắn; Live: ≤ 40 ký tự mỗi nút (dài hơn bị xuống dòng, khó đọc khi live).
7. Không viết hoa toàn bộ trong resource (`textAllCaps` không dùng — dấu tiếng Việt); dùng sentence case.

## 2. Đặt key

`<feature>_<role>_<name>[_cd]` — snake_case, `feature` khớp package (`live`, `onboarding`, `script`, `common`…). Ví dụ: `live_panic_quiet` (nhãn nút), `live_panic_quiet_cd` (contentDescription), `live_alert_said_fmt` ("Đã nói: %1$s → Hãy nói: %2$s"), `common_action_cancel`.
Chuỗi dùng chung ≥ 2 màn → `common_*` (khai ở khối `common`).

## 3. Sinh & sở hữu
Bảng `Strings` trong spec (`Key ¦ vi ¦ Note`) là nguồn. `tools/gen_layout.py` ghi vào `strings.xml` theo **khối do màn sở hữu** (qua `tools/strings_block.py`):

```
<!-- BEGIN generated: S10 -->
<string name="live_panic_quiet">Phòng vắng</string>
<!-- END generated: S10 -->
```
Sinh lại chỉ thay khối của màn đó; chuỗi viết tay ngoài khối giữ nguyên; trùng key ngoài khối → dừng. KHÔNG sửa tay trong khối (sửa ở spec rồi sinh lại).

## 4. Checker & review
Checker C04 (literal trong `Text`, `contentDescription`, `label`, `placeholder`, `title`, `supportingText`) + review R05 (mọi `Text key` của bảng component tồn tại trong `strings.xml`; không có key thừa không dùng; plurals/format đúng).
