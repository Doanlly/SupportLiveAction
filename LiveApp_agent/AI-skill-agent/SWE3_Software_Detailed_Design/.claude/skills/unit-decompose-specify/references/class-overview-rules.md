# Class Overview Rules — cổng review cấu trúc (PHASE_A Bước 5)

File này định nghĩa **Class Overview (T-CLS, text)**: bản mô tả TOÀN BỘ UseCase candidate + Repository đề xuất + external mà component dùng, kèm method draft,
dựng từ toàn bộ SWE.2 SAD ngay sau Bước 4. Mục đích: user review **cấu trúc tổng thể một lần** (gộp/tách UseCase, gom repository, quan hệ) TRƯỚC khi duyệt
chi tiết từng Unit Card (Bước 6) và specify từng unit (Bước 10).

Định dạng = **T-CLS** của `_COMMON/TEXT_ONLY_OUTPUT_POLICY.md` §3 (3 bảng liên tiếp). KHÔNG sinh `.puml/.png`.

## 1. Vị trí & vòng đời

| Thời điểm | Trạng thái |
|---|---|
| Bước 5 (sau Bước 4) | Tạo bản **DRAFT** (3 bảng T-CLS trong hội thoại, tiêu đề `#### Class Overview: CO_<Component> — DRAFT (PHASE_A review)`) → ⏸ HITL tổng thể → user Approve |
| Bước 6 / 8 / 10 | **Baseline sống**: mọi thay đổi (rename/merge/split/reject unit, gom lại repo, đổi/thêm/bớt method) → cập nhật bảng và báo diff trong lượt HITL đó |
| Bước 11 | Đồng bộ lần cuối với §2.2/§2.3/3.x.6/3.x.8 → đổi `DRAFT` → `BASELINE` |
| PHASE_C Bước 0 | **Tái sử dụng** làm danh sách ứng viên class/edge + external cho §2.1 (vẫn phải có bằng chứng SEQ/§3) |

**Artifact review — KHÔNG nằm trong SDD:** không nhúng vào SDD ở PHASE_A (§2.1 do PHASE_C viết). Lý do: nội dung gần trùng §2.1; DD review / `dd_reviewed_hash` / validator
không phải gánh thêm bản draft. Bản overview chỉ sống trong hội thoại (và QA Log nếu cần chốt quyết định).

Component lớn (> ~12 UseCase): tách lượt trình theo repository domain — bảng Classes liệt kê mọi class (không member), rồi mỗi nhóm một cặp Members + Relationships.

## 2. Nội dung — mô tả gì, lấy từ đâu

### Bảng 1 — Classes (`Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses)`)

| Phần tử | Cách ghi | Nguồn bắt buộc |
|---|---|---|
| UseCase candidate (PASS Bước 4) | Layer `domain`, Stereotype `UseCase` (Bước 7 sau đó thay bằng Unit ID khi ghi SDD) | Bước 3–4 |
| Repository đề xuất | Layer `domain`, Stereotype `Repository`, tên `I<FeatureDomain>Repository` | Gom theo interface-design-rules B.1/B.2 |
| Impl / DataSource của repository (nếu SAD có) | Layer `data`, Stereotype `RepositoryImpl` / `DataSource` | SAD §2.2 Layer = Data |
| ViewModel / Screen liên quan (chỉ khi SAD có) | Layer `presentation` / `ui`; chỉ ghi để chứng minh quan hệ; chi tiết ở §2.3 Bước 8 | SAD §2.2 + §2.3 |
| Component ngoài / API Android thực dùng | Layer `—`, Stereotype `External`; Package = package thật (`android.speech`, `app.livedirector.live`) | SAD §2.2.2 RELATED + §2.4 |
| Model / UiState / UiEvent / UiEffect | KHÔNG ghi thành dòng riêng — chỉ là tên kiểu trong signature (định nghĩa ở 3.x.3) | — |

### Bảng 2 — Members (`Class | Member | Kind | Signature | Visibility | Method ID / Ghi chú`)

- Cột Method ID để `—`; Ghi chú ghi `draft <Kind>` với Kind ∈ `Sync getter | Action | Observe | Event` (Return Type Rule A.2).
- Signature **Kotlin**: `suspend fun detect(transcript: PartialTranscript): DetectionResult`; `fun observeAlerts(): Flow<GuardianAlert>`.
- Tên domain verb + noun (cấm `setX/doX/processX`). Chỉ ghi tham số/kiểu mà nguồn (SAD §2.4/MATRIX/SRS §7.1) cho biết; chưa rõ → `?` + mục OPEN. Không bịa kiểu.
- Method không trace được về step MATRIX / SAD §2.4 / SRS → không ghi. Nếu thiết kế cần mà SAD không có → vẫn ghi kèm `ASSUMPTION A-nnn` (không dừng).
- Draft được đổi ở Bước 10, nhưng đổi thì cập nhật overview và nêu rõ trong lượt HITL của unit đó (vd "overview: đổi `observeTemp` → `observeCoolantTemperature`").
- Không type `LiveData`; không kiểu `android.*` trong class layer `domain`.

### Bảng 3 — Relationships (`Quan hệ | From | To | Kiểu | Multiplicity | Ghi chú`)

- Kiểu ∈ `inherit | implement | compose | aggregate | depend`. Với quan hệ chức năng ghi thêm nhãn trong Ghi chú: `uses` (UseCase→Repository interface), `calls` (Impl→API/External),
  `subscribes` (nhận Flow), `reads/writes`. Dùng đúng bộ nhãn của §2.1 để PHASE_C tái sử dụng không phải đổi.
- Mỗi quan hệ ↔ ≥1 step MATRIX hoặc dòng SAD §2.3/§2.4 (ghi mã trong Ghi chú).
- Tuân thủ AR-01: `ui → presentation → domain ← data`; domain không phụ thuộc Android/data/ui. Quan hệ vi phạm → ghi vào OPEN, không âm thầm bỏ.
- Callback Android → Flow: ghi ở Repository/DataSource (`callbackFlow`), KHÔNG ghi ở UseCase.

### OPEN (danh sách text dưới 3 bảng)

Liệt kê: responsibility chưa cấp phát, `T.B.D`, mâu thuẫn SRS↔SAD, method chưa rõ type, quan hệ vi phạm AR-01, giả định mới (`A-nnn`).

**KHÔNG ghi ở overview:**
- ViewModel / Screen chi tiết / DI Module / Mapper — non-unit xác định ở Bước 8 (§2.3), thể hiện đầy đủ ở §2.1.
- Unit ID / Method ID — chưa cấp (Bước 7 / Bước 10); tên class phải đúng tên sẽ ghi §2.2.
- Cơ chế không có nguồn (correlation, cache, retry...) — interface-design-rules A.7.

## 3. Trình HITL tại Bước 5 ⏸

Một lượt duy nhất, trình:

1. 3 bảng T-CLS + OPEN, và tóm tắt: số UseCase / Repository / External / quan hệ.
2. **Bảng trace** (chỉ trong hội thoại): `| Phần tử / Quan hệ | Responsibility (Bước 1) | Màn hình (S01–S14) | Nguồn (Scenario ID / Sequence ID / SAD §2.4) |` — mọi responsibility Bước 1 xuất hiện ở đúng một UseCase.
3. **Đề xuất gom repository**: `| Nguồn dữ liệu / action | Feature Domain | Repository |` (interface-design-rules B.2 — đây là lượt user confirm cách gom).
4. Candidate bị reject ở Bước 4 (1 dòng lý do) — user có thể cứu lại.
5. Bảng source inventory (nếu có `src/`) + "UI-only behavior" + ASSUMPTION mới.

User trả lời: **Approve** / Rename / Merge / Split / Reject UseCase / gom lại repository / sửa method / sửa quan hệ / trả lời điểm mở. Có thay đổi → cập nhật, trình lại toàn bộ → chờ tiếp.
Chỉ khi Approve mới sang Bước 6. Báo orchestrator ghi `phase_a_overview: APPROVED` vào front-matter (resume không phải review lại).

## 4. Đồng bộ (Bước 11 kiểm)

Khi PHASE_A kết thúc, overview phải khớp SDD:

- Tập UseCase class = tập Unit Name §2.2 (cùng tên).
- Tập Repository = các element Stereotype `Repository` trong §2.3.
- Method của mỗi UseCase = các Signature 3.x.6 của unit đó (tên + return type).
- Method của Repository + quan hệ `uses` = các row 3.x.8.
- External = các external được §3 tham chiếu.
- OPEN chỉ còn mục đã đưa vào báo cáo Bước 11; tiêu đề đổi `DRAFT` → `BASELINE`.

## 5. Tái sử dụng ở PHASE_C

Quan hệ + external của overview là danh sách ứng viên đầu vào cho §2.1; mỗi quan hệ vẫn phải có bằng chứng theo `decomposition-diagram-rules.md`
(message T-SEQ hoặc dependency §3 — vd row 3.x.8). Overview tự nó KHÔNG phải bằng chứng.

## [DORMANT: DIAGRAM_MODE=puml]

Chỉ khi chủ dự án bật `puml`: class overview có thể thêm bản vẽ `.puml` (`@startuml CO_<Component>`; `class <Name> <<UseCase>>`, `interface I<FeatureDomain>Repository <<Repository>>`,
`class "<External>" <<External>>`) theo `_dormant/README.md`. Mặc định KHÔNG tạo.
