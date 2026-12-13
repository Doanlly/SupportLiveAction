> **Bản sao tự chứa** — cấu trúc source chuẩn của LiveApp (Gradle multi-module, MVVM + Clean Architecture, package base `app.livedirector`) và quy tắc điền SDD §6.
> Bản sao giống hệt ở `finalize-design/references/` và `code-construct/references/` — sửa thì sửa cả hai.

# Quy tắc điền §6 Source Code Construction

## 0. Module Gradle và package

Module = component SWE.2 (xem `_COMMON/LIVEAPP_PROFILE.md` §3): `ui`, `live-engine`, `asr`, `matcher`, `dict-store`, `sync`, `billing` (+ `core` dùng chung).

| Mục | Quy tắc |
|---|---|
| Thư mục module | `src/<module>/` (tên kebab-case: `live-engine`, `dict-store`) |
| Source root | `src/<module>/src/main/kotlin/` |
| Package base | `app.livedirector.<pkg>` với `<pkg>` = tên module **bỏ `-`** (`live-engine` → `liveengine`, `dict-store` → `dictstore`) |
| Package root path | `app/livedirector/<pkg>/` — đường dẫn ở §6.2 tương đối với thư mục này |
| Test | `src/<module>/src/test/kotlin/...` (SWE.4 — không thuộc SDD) |
| Tài nguyên (module `ui`) | `src/<module>/src/main/res/` |

## 6.1 Application Source Code Structure

### Cấu trúc bắt buộc (điền tên thật của component/feature)

```text
src/[module]/
├── build.gradle.kts
└── src/main/kotlin/app/livedirector/[pkg]/
    ├── di/                                    - Hilt wiring
    │   └── [Component]Module.kt
    ├── ui/                                    - Compose (Screen, component) — Non-unit
    │   └── [feature]/[Feature]Screen.kt
    ├── presentation/                          - ViewModel, UiState, UiEvent, UiEffect — Non-unit
    │   └── [feature]/
    │       ├── [Feature]ViewModel.kt
    │       └── [Feature]UiState.kt            - UiState + UiEvent + UiEffect
    ├── domain/
    │   ├── model/[DomainModel].kt             - Non-unit
    │   ├── repository/I[Feature]Repository.kt - interface, Non-unit
    │   └── usecase/[Verb][Object]UseCase.kt   - Unit
    └── data/
        ├── repository/[Feature]RepositoryImpl.kt  - Unit nếu có chức năng data-access riêng
        ├── mapper/[Entity]Mapper.kt           - Non-unit (extension to*())
        ├── local/                             - Room Dao/Entity (chỉ khi cần)
        └── remote/                            - Edge Function client (chỉ khi cần)
```

### Activity (Guideline Step 6.1)

1. Ba layer bắt buộc: `presentation/`, `domain/`, `data/` — module chỉ domain thuần (vd `matcher`) có thể chỉ có `domain/` (+ `di/`); không tạo layer rỗng.
2. Mỗi Software Unit UseCase → `domain/usecase/`; Unit là Repository implementation → `data/repository/`.
3. Mỗi Non-Unit (Screen, ViewModel, UiState/UiEvent/UiEffect, Module, Mapper, Model, Supporting…) → `ui/`, `presentation/`, `di/`, `domain/model/`, `data/mapper/`… theo ownership trong §2.3 (ghi rõ).
4. Subpackage tùy chọn (`local/`, `remote/`, `mapper/`, `service/`) CHỈ khi component thực sự cần — không tạo package rỗng, không chép nguyên cây mẫu.

### Rules

- Mọi Software Unit §2.2 phải xuất hiện trong cây đúng layer; mọi element §2.3 phải xuất hiện; element không được chứa domain logic.
- Cây ghi trong SDD liệt kê **file cụ thể** (không chỉ folder), kèm chú thích ngắn như template. Một file = một top-level type chính (tên file = tên type, UpperCamelCase `.kt`).
- Phụ thuộc giữa module theo `android-architecture-rules.md` (AR-xx): module `matcher`, `core` không phụ thuộc Android; `ui` chỉ gọi `presentation` + `core`; không vòng phụ thuộc.
- Module `ui` (Compose) có thể do agent `SWE3_Screen_Generator` tạo file Screen: ghi `Non-unit Screen — do SWE3_Screen_Generator` ở chú thích; không viết lại layout.

## 6.2 Software Unit to Source Code Mapping

Heading `## 6.2 Software Unit to Source Code Mapping` đặt SAU cây 6.1, bảng:

| Unit ID | Unit Name | Source File Path | Function / Method Name | Method ID |
|---|---|---|---|---|
| CMP_MATCH_UT_001 | DetectForbiddenPhraseUseCase | domain/usecase/DetectForbiddenPhraseUseCase.kt | fun findForbidden(partialText: String, index: PhraseIndex): List<MatchHit> | CMP_MATCH_UT_001_MT_001 |

### Rules

- **Ngữ nghĩa**: PHASE_C code chưa tồn tại → bảng là **contract quy định trước**; PHASE_D sinh code đúng bảng; PHASE_CODE_REVIEW verify code thật khớp bảng.
- Mỗi Method ID trong 3.x.6 xuất hiện **đúng một** row (Flow/callback cũng là method của interface → có row). Mỗi Unit ID xuất hiện ≥1 row; Unit Name nguyên văn §2.2.
- Source File Path **tương đối với package root** (`domain/usecase/X.kt`) và nhất quán với cây 6.1.
- Function / Method Name chép nguyên văn Signature Kotlin từ 3.x.6. Hàm private/internal của file unit (vd chuẩn hoá) cũng cần Method ID + row (strict mapping; code-construct SKILL).
- KHÔNG đưa function không được đặc tả ở §3; Method §3 nào không map được phải có ghi chú lý do dưới bảng.
- Ngoại lệ không cần Method ID (liệt kê ở `kotlin-coding-rules.md` §I): override, `@Composable`/`@Preview`, `@Provides/@Binds`, câu `@Query` của Dao, abstract fun của interface,
  `onXxx`/helper private ở ui/presentation, extension `to*` ở file mapper, hàm sinh bởi data class, constructor/init.

## Mapping layer ↔ Unit (bảng giữ trong SDD, điền theo component thật)

| Layer | Package | Role | Software Unit? |
|---|---|---|---|
| UI | ui/* | Composable Screen / component | Non-unit |
| Presentation | presentation/* | ViewModel + UiState/UiEvent/UiEffect | Non-unit, trừ khi logic nghiệp vụ lọt vào ViewModel (phải tách thành UseCase) |
| Domain | domain/usecase/* | UseCase — một use case = một class | Primary Unit |
| Domain | domain/model/*, domain/repository/* | Data model + interface contract | Non-unit |
| Data | data/repository/*Impl.kt | Repository implementation | Unit nếu có chức năng data-access riêng; xác nhận theo SWE.2 |
| Infrastructure | di/, core | Wiring + tiện ích | Thường Non-unit |

## Dọn template

- Xoá mọi ví dụ/placeholder của template §6 ([module]/[pkg]/[feature]). Bảng Layer↔Unit GIỮ LẠI và điền theo component thật.
