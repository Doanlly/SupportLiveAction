> **Bản sao tự chứa** — quy tắc hoàn thiện §2.1 Software Unit Decomposition. Ở `DIAGRAM_MODE=text` (mặc định) §2.1 là **bảng T-CLS** (3 bảng liên tiếp), không phải ảnh/`.puml`.
> Phương pháp (nội dung diagram: node, member, external, relationship, evidence rule) giữ nguyên Guideline; chỉ khác dạng kết xuất.

# Quy tắc hoàn thiện §2.1 Software Unit Decomposition (T-CLS) — PHASE_C

## Bối cảnh trong pipeline

PHASE_A đã dựng **class overview T-CLS draft** (hội thoại; `unit-decompose-specify/references/class-overview-rules.md`) và xác định §2.2/§2.3/§3. PHASE_B đã viết các T-SEQ.
PHASE_C **ghi §2.1** = một khối T-CLS hoàn chỉnh `CO_<Component>` trong SDD: đủ class (unit + non-unit + model + external), member, quan hệ có bằng chứng.

Diagram/T-CLS chỉ mô tả **cấu trúc thiết kế logic**, không phải tổ chức file source (cái đó là §6).
Reviewer và PHASE_D dùng §2.1 làm bản đồ class của component: thiếu member/external thì phải lục lại §3/§4.

## Mục đích (Guideline)

- Thể hiện toàn bộ Software Unit trong component; ownership của các supporting element; dependency giữa unit và supporting element.
- Định nghĩa structural scope của SWE.3, làm cơ sở cho §3 và §4.

## Định dạng khối T-CLS trong §2.1

```text
#### Class Overview: CO_<Component> — <Component_ID> <Component_Name>: Software Unit Decomposition
| Class | Package | Layer | Stereotype | Trách nhiệm | Implements/Extends | Phụ thuộc vào (Uses) |
|---|---|---|---|---|---|---|
| DetectForbiddenPhraseUseCase | app.livedirector.matcher.domain.usecase | domain | CMP_MATCH_UT_001 | Tìm cụm từ cấm trong partial ASR | — | IPhraseIndexRepository |
| IPhraseIndexRepository | app.livedirector.matcher.domain.repository | domain | Repository | Cung cấp chỉ mục cụm từ cấm | — | — |
| MatchHit | app.livedirector.matcher.domain.model | domain | Model | Một lần trùng khớp | — | — |
| SpeechRecognizer | android.speech | — | External | API nhận dạng giọng nói | — | — |

| Class | Member | Kind (field/method) | Signature (Kotlin) | Visibility | Method ID / Ghi chú |
|---|---|---|---|---|---|
| DetectForbiddenPhraseUseCase | lastAlertAt | field | MutableMap<String, Long> | private | 3.1.2 |
| DetectForbiddenPhraseUseCase | findForbidden | method | fun findForbidden(partialText: String, index: PhraseIndex): List<MatchHit> | public | CMP_MATCH_UT_001_MT_001 |

| Quan hệ | From | To | Kiểu (inherit/implement/compose/aggregate/depend) | Multiplicity | Ghi chú |
|---|---|---|---|---|---|
| uses | DetectForbiddenPhraseUseCase | IPhraseIndexRepository | depend | 1 → 1 | §3.1.8; SEQ_…_Main_…_DD #1.1 |

*Description:* …
```

- Ba bảng **liên tiếp** (một dòng trống giữa các bảng), dưới heading `#### Class Overview: CO_<Component> — …` (ID đúng `id-rules.md` §5); mỗi bảng đúng header như trên (không đổi tên cột). Không HTML `<br>`, không ký tự `|` trong ô.
- Dòng cuối: `*Description:*` giải thích relationship không tự hiển nhiên, **không** nhắc file diagram.

### Bảng Classes — phủ đủ

| Phần tử | Quy tắc |
|---|---|
| Mọi Unit §2.2 | Tên nguyên văn; Layer đúng (`domain` cho UseCase; `data` cho Impl unit); **Stereotype = Unit ID** |
| Mọi Non-unit §2.3 | Tên nguyên văn; Stereotype = Stereotype ở §2.3 (`Screen`, `ViewModel`, `Repository`, `DataSource`, `Mapper`, `Module`, `Model`, `UiState`, `UiEvent`, `UiEffect`, `Supporting`); Layer theo AR-01 |
| Model/DTO | Kiểu data class/sealed/enum định nghĩa ở 3.x.3 (Layer `domain`, Stereotype `Model`) — mỗi kiểu một dòng |
| External | Layer `—`, Stereotype `External`; chỉ dòng/member component **thực dùng**; nguồn: SAD §2.2.2/§2.4, participant `[ext]` trong T-SEQ, API Android thật |

### Bảng Members — mức chi tiết

- Unit: mọi attribute 3.x.2 (`field`) + **mọi Signature 3.x.6** (`method`, cột cuối = Method ID).
- Non-unit: member theo T-SEQ / §2.3 / source (chỉ những gì SEQ dùng); Repository: method theo 3.x.8; Model: field theo 3.x.3.
- Mỗi class nội bộ có ≥1 member (trừ marker/object không field). Class `External`: chỉ method/callback được dùng.

### Bảng Relationships — nhãn và kiểu

- **Quan hệ** (nhãn chức năng): `uses` (unit/vm → repository/unit), `calls` (impl → API/external), `depends on` (đăng ký/nhận Flow), `reads/writes` (truy cập dữ liệu), `subscribes` (collect Flow), `inherit`/`implement`/`compose`/`aggregate` (cấu trúc).
- **Kiểu** (UML): `inherit` / `implement` / `compose` / `aggregate` / `depend`. Hai nhóm hàng: (1) quan hệ chức năng có nhãn (uses/calls/depends on/reads/writes/subscribes); (2) quan hệ UML cấu trúc (inherit/implement).
- **Evidence rule (bắt buộc cho mỗi hàng):** Ghi chú trỏ tới (a) một dòng của T-SEQ có From/To đúng cặp (vd `SEQ_…_DD #1.1`) hoặc (b) một dòng 3.x.8 / 3.x.3 / §2.3 (owner). Edge không bằng chứng → không đưa vào.
  Ngược lại: **mỗi cặp block nội bộ có message trong T-SEQ** (khác `return`/`self`) phải có hàng quan hệ tương ứng (validator FAIL nếu thiếu).
- **Layer rule (AR-01):** From→To phải thuộc `ui → presentation → domain ← data`, `core` dùng chung; hàng vi phạm = FAIL (vd domain → android, ui → domain).
- External nằm ngoài component (Layer `—`) chỉ xuất hiện ở cột To của hàng `calls`/`depends on` hoặc cột From của hàng `uses` khi External gọi unit.

## Quy trình (tóm tắt các bước PHASE_C Bước 0–1)

1. Lập danh sách ứng viên: class overview T-CLS (nếu có) + §2.2/§2.3 + participant/message T-SEQ + 3.x.3/3.x.8. Loại ứng viên thiếu bằng chứng (liệt kê cho user).
2. Trình kế hoạch ở Bước 0 (bảng edge + external + model).
3. Sau approve: viết 3 bảng vào §2.1, giữ nguyên tên unit/non-unit/stereotype của PHASE_A, xoá dòng hướng dẫn template, viết `*Description:*`.

## Nội dung ghi vào SDD §2.1

Heading `## 2.1 Software Unit Decomposition (Class Overview — text)` giữ nguyên; dưới đó **khối T-CLS** + `*Description:*`. Không chèn ảnh, không tham chiếu `.puml/.png`.

## [DORMANT: DIAGRAM_MODE=puml]

Khi front-matter `diagram_mode: puml`, §2.1 là diagram PlantUML `<Component>_unit_decomposition.puml` (+ PNG nhúng), dựng cùng nội dung như trên:

- Khuôn file: `@startuml <Component>_unit_decomposition` + `title` → skinparam/bảng màu stereotype → package **external** (trước boundary) → `package "<Component_ID> : <Component_Name>" <<Component>>` chứa package layer →
  nhóm edge có nhãn → nhóm edge UML (generalization `--|>`, realization `..|>`, dependency `..>`).
- Node: `class <UnitName> <<<Unit_ID>>>`, `interface I<Feature>Repository <<Repository>>`, `class <ElementName> <<Loại>>`; member đầy đủ như bảng Members; external gom package theo nguồn.
- Evidence rule và Layer rule giữ nguyên. Chi tiết ký hiệu + render: `_dormant/README.md`, `_dormant/scripts/render_puml.py`.
