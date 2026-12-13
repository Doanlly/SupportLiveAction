# T-SEQ — định dạng sequence dạng văn bản trong SDD §4 (normative)

Thay thế `.puml` sequence (xem `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` §3). Phương pháp phân tích (participant, thứ tự message, fragment, layer) giữ nguyên — chỉ khác dạng kết xuất.
`validate_phase_b.py --diagram-mode text` (mặc định) parse đúng định dạng này.

## 1. Khối T-SEQ

```text
#### Sequence: <SEQ_ID> — <tên flow>   (Scenario: <SC_ID>)
Participants: P1=User · P2=<Name> · P3=<Name>[ext] · …
Input States: <tuỳ chọn — lấy từ Input Data của SRS; vd LiveEngine = LIVE; PhraseIndex = Loaded>
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | tap "Bắt đầu" | — | sync | | S10 |
…
```

- Heading đúng chữ `#### Sequence:`, `<SEQ_ID>` theo `SEQ_[UC_ID]_[Type]_[FlowName]_DD`, dấu `—` (em dash) ngăn tên, `(Scenario: <SC_ID>)` đúng Scenario ID ở bảng 3 cột phía trên.
- `Participants:` một dòng, phần tử cách nhau ` · `, mỗi phần tử `P<n>=<Tên>`; `<Tên>` giữ **nguyên văn**:
  - Unit → Unit Name §2.2 (vd `DetectForbiddenPhraseUseCase`); non-unit → Element Name §2.3 (vd `LiveScreen`, `LiveViewModel`, `IPhraseIndexRepository`).
  - Tác nhân người dùng → `User`.
  - Thành phần ngoài component (component SWE.2 khác, API Android, Supabase/Play) → thêm hậu tố **`[ext]`** (`LiveEngine[ext]`, `SpeechRecognizer[ext]`); tên phải có trong SAD §2.2.2/§2.4 hoặc là API Android thật.
  - Thứ tự: `User`, UI, Presentation, Domain (unit), Repository, DataSource, External (trái → phải, như layer).
- Mỗi participant khai báo **phải được dùng** (≥1 lần ở From/To); mọi From/To phải được khai báo. Trong bảng dùng tên **không** có `[ext]`.
- Bảng đúng 8 cột, header cố định như trên; một dòng = một message hoặc một dòng fragment; không gộp ô; không HTML `<br>`; không ký tự `|` trong ô (dùng `¦` hoặc `/`).

## 2. Cột

| Cột | Quy tắc |
|---|---|
| `#` | Đánh số dotted tăng dần (1, 2, 2.1, 2.1.1, 2.2, 3 …); số con mô tả lồng nhau / kích hoạt trong xử lý của message cha |
| From / To | Tên participant; `—` ở dòng fragment. `self` message: From = To |
| Message (Interface.method) | Tên method/Flow **nguyên văn 3.x.6** khi `To` là unit (`methodName(args)` hoặc `Unit.methodName(args)`); với non-unit/ext dùng tên code thật (`onStartClicked()`, `SpeechRecognizer.startListening(intent)`, `send(UiEffect.ShowAlert)`). Hành động người dùng: `tap "<nhãn>"`, `speak "<nguyên văn>"` |
| Args → Return | `ArgType → ReturnType` (chỉ kiểu, không giá trị; `—` nếu không có). Flow: `— → Flow<T>`; emission: `— → T` |
| Kind | `sync` (gọi, chờ kết quả) / `async` (launch, emit Flow, callback) / `return` (chỉ khi cần nêu giá trị trả về quan trọng, vd nhánh `Failure`) / `self` / `create` / `destroy` |
| Fragment | `alt [cond]` · `else [cond]` · `opt [cond]` · `loop [cond]` · `par` · `break [cond]` · `end` · `ref [<SEQ_ID hoặc SQ_ID>]`; để trống nếu là message thường. Dòng fragment: From/To/Message/Args/Kind = `—` |
| Note | Thread/dispatcher (`thread=Dispatchers.Default`), Signal ID (§5), mã FR/BR/NFR, mã màn hình (`S10`), kết quả (`Output: …`), `state unchanged`, ASSUMPTION `A-nnn` |

Fragment: mỗi `alt/opt/loop/par/break` có `end` tương ứng (stack cân bằng); `else` chỉ trong `alt`; `ref` đứng riêng một dòng, không cần `end`. Điều kiện `[cond]` bằng ngôn ngữ miền hoặc tên enum/sealed của scenario
(vd `[DetectionResult.Hit]`, `[no match ¦ allowlisted ¦ duplicate within 10 s]`) — chỉ nhánh thuộc scenario này + nhánh `else` còn lại (code-mapping-rules §3).

## 3. Quy tắc nội dung

1. Mỗi message trace về SRS Then / SAD mapping step / 3.x.6 / policy; không thêm dòng "cho đẹp".
2. **Presentation** (ui/presentation) viết đúng luồng code: `User → Screen (tap) → ViewModel.onXxx() → UseCase.method() → … → ViewModel cập nhật UiState → Screen render` (`ui-behaviour-rules.md`).
3. Callback Android → Flow: `External → DataSource (async, callback) → Repository (async, emit Flow) → UseCase (async) → ViewModel (async) → Screen (async, UiState)`; mỗi callback độc lập là một chuỗi riêng (interaction-policy §7).
4. Message tới unit: Message khớp method/Flow của unit trong §3; message tới non-unit không cần khớp §3 nhưng phải khớp tên trong source hoặc bảng code mapping (NEW/EXISTS).
5. Exception: dòng `alt [<ERROR_CODE>]` khớp bảng Error Handling; dòng cuối có Note `state unchanged`.
6. Item `OPTIMISTIC` (interaction-policy §3): bước cập nhật UiState ngay khi request được chấp nhận phải có Note `Interaction=OPTIMISTIC (user choice)`.
7. Không tham chiếu ảnh/diagram: bảng này **là** sequence.

## 4. Ví dụ hoàn chỉnh (rút gọn)

```text
#### Sequence: SEQ_LD_LiveGuardian_UC_001_Main_SeverityThreeHit_DD — Severity 3 forbidden phrase detected   (Scenario: LD_LiveGuardian_UC_001_SC_MAIN_001)
Participants: P1=GuardianEngine[ext] · P2=DetectForbiddenPhraseUseCase · P3=IPhraseIndexRepository
Input States: PhraseIndex = Loaded
| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | GuardianEngine | DetectForbiddenPhraseUseCase | findForbidden(partialText, index) | String, PhraseIndex → List<MatchHit> | sync | | thread=matcherDispatcher; latency budget 300 ms (NFR-PERF-001) |
| 1.1 | DetectForbiddenPhraseUseCase | IPhraseIndexRepository | currentIndex() | — → PhraseIndex? | sync | | SIG_Matcher_004 |
| 1.2 | DetectForbiddenPhraseUseCase | DetectForbiddenPhraseUseCase | normalize syllables and search trie (internal) | — | self | | BR-006 |
| 1.3 | — | — | — | — | — | alt [hit severity 3] | |
| 1.4 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → List<MatchHit> | return | | Output: 1 hit, severity 3 |
| 1.5 | — | — | — | — | — | else [no hit] | |
| 1.6 | DetectForbiddenPhraseUseCase | GuardianEngine | return | — → List<MatchHit> | return | | Output: empty list |
| 1.7 | — | — | — | — | — | end | |
```

## [DORMANT: DIAGRAM_MODE=puml]

Ánh xạ sang PlantUML khi bật `puml`: participant → `participant`/`actor` trong `box` theo layer; message `sync` → `->`, `async` → `->>`, `return` → `-->`, `self` → `->` về chính nó; fragment → `alt/else/opt/loop/par/break/end`; `ref` → `ref over`.
Chi tiết quy ước: `_dormant/README.md`. Mặc định KHÔNG dùng.
