# Unit Naming & Grouping Rules (LiveApp / LD)

> **OVERRIDE NOTICE**: File này thay thế mục "Naming Pattern" và tiêu chí gộp của Step 2.1.2 trong
> `guideline-steps-1-3.md`. Khi hai nguồn lệch nhau về **tên unit** hoặc **tiêu chí gộp/tách**, file này thắng.
> Mọi phần khác (activity, rule trace, reject list...) vẫn áp dụng.

## 1. Naming Pattern

```
<Verb><Object>UseCase
```

- `<Verb>` = **động từ nghiệp vụ** (Detect, Advance, Raise, Suppress, Arm, Verify, Restore, Sync, Export...), không phải động từ kỹ thuật (Save, Process, Do, Handle).
- `<Object>` = **đối tượng nghiệp vụ chịu tác động** (ForbiddenPhrase, TeleprompterPosition, GuardianAlert, PurchaseReceipt...).
- Suffix `UseCase` **bắt buộc** — tên unit đồng thời là tên class trong `domain/usecase/`.

### Ví dụ đúng

```
DetectForbiddenPhraseUseCase
AdvanceTeleprompterOnMatchUseCase
RaiseGuardianAlertUseCase
SuppressDuplicateAlertUseCase
EnterSmartPauseUseCase
VerifyPurchaseReceiptUseCase
SyncDictionaryDeltaUseCase
```

### Ví dụ sai

```
PhraseMatcherUseCase         → danh từ thuần, thiếu động từ nghiệp vụ
GuardianAlertHistoryUseCase  → tiền tố là danh từ entity
TeleprompterScrollingUseCase → danh-từ-hóa ("Scrolling"), không phải động từ
ControlUseCase               → thiếu <Object>
SaveToRoomUseCase            → quá kỹ thuật, không phải intent nghiệp vụ
DetectForbiddenPhrase           → thiếu suffix UseCase
```

Ngoại lệ có kiểm soát: chỉ MỘT entry-point công khai → được dùng `operator fun invoke(...)`; Method ID vẫn bắt buộc.

## 2. Tiêu chí gộp / tách

Đơn vị gộp = cặp **(Business Intent, Primary Aggregate)**:

- Behavior **cùng intent** trên **cùng aggregate** → mặc định gộp **một** UseCase (nhiều method). Không tách vì khác mode, mức độ (severity 1/2/3),
  giá trị tham số, scenario variation, hay Main/Alt/Edge/Exc.
- Behavior **khác intent** → tách UseCase riêng dù chung aggregate (vd `DetectForbiddenPhrase` / `SuppressDuplicateAlert` / `RaiseGuardianAlert` cùng chạm `GuardianAlert`
  nhưng là 3 intent → 3 UseCase; nếu SAD đã gom vào một component thì vẫn tách ở mức unit nếu intent khác).

**Override để tách thêm** trong cùng một cặp (intent, aggregate) — chỉ khi có ít nhất một điều kiện thật, có nguồn tài liệu:

1. Có **Cancel/Reset riêng** được yêu cầu độc lập.
2. **Outcome bulk khác về chất** so với outcome đơn lẻ.
3. **Màn hình riêng** (SRS §5.1 S01–S14) được tài liệu định nghĩa.

**KHÔNG tạo UseCase** cho calculation / validation / processing step không có intent + outcome độc lập (vd chuẩn hoá âm tiết, tính điểm Smith-Waterman,
map DTO) → đưa vào Non-Unit Structural Elements (§2.3) hoặc 3.x.5 Algorithm với owner tương ứng.

## 3. Unit Card (công cụ HITL — không lưu vào SDD)

```
### Candidate: <Verb><Object>UseCase
- Business Intent   : <người dùng/hệ thống muốn đạt điều gì>
- Trigger           : <sự kiện nghiệp vụ khởi phát>
- Primary Aggregate : <đối tượng domain trung tâm>
- Related Domain Objects: <các object liên quan>
- Business Outcome  : <kết quả quan sát được sau khi hoàn thành>
- Behaviors         : <danh sách behavior gộp vào unit, mỗi dòng 1 behavior>
- Requirement nguồn : <UC ID / Scenario ID SWE.1 + Sequence ID SWE.2 + mã FR/BR/NFR>
- Lý do gộp/tách    : <áp tiêu chí mục 2 như thế nào>
- Overview          : <repository dùng + method draft như trong class overview T-CLS đã duyệt;
                       hoặc "thay đổi so với overview: ...">
- ASSUMPTION mới    : <A-nnn đã/ sẽ ghi vào QA Log, hoặc —>
```

User trả lời: **Approve / Rename / Merge / Split / Reject** (hoặc sửa nội dung card).

## 4. Unit ID — quy tắc chuẩn hóa

Format: `[Component_ID]_UT_[###]`. Component ID trong SAD chứa `-` (vd `CMP-MATCH`) → **chuẩn hóa `-` → `_`** trong Unit ID:

```
Component ID (SAD) : CMP-MATCH
Unit ID (SWE.3)    : CMP_MATCH_UT_001
```

Cột "SWE.2 Reference" trong §2.2/§3 vẫn ghi Component ID **nguyên văn SAD** (`CMP-MATCH`) để trace ngược không cần bảng quy đổi.
