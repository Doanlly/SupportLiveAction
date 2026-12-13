Trợ lý Đạo diễn Livestream (Livestream Director)
Software Detailed Design — <Component_Name>

**Project Code: LD**

| Version | x.y |
| --- | --- |
| Effective date | yyyy-mm-dd |

# Record of Change

| ***No*** | ***Date*** | ***Version*** | ***Change Description*** | ***Reason*** | ***Author*** | ***Reviewer*** | ***Approver*** |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |  |  |

<Content>

# 1 Introduction
*[Tài liệu mô tả thiết kế chi tiết của một component phần mềm (module Gradle) và các software unit của nó: cách các yêu cầu SWE.1 và kiến trúc SWE.2 được hiện thực ở mức unit.]*
## 1.1 Purpose
*[Mục đích của SDD: đặc tả thiết kế chi tiết các unit trong component; làm cơ sở cho hiện thực (Kotlin), kiểm thử unit (SWE.4) và truy vết.]*
## 1.2 Scope
*[SDD áp dụng cho MỘT component đã định nghĩa ở SWE.2: các unit, interface, hành vi và yêu cầu được cấp phát. Ghi rõ phạm vi loại trừ (scope_note) và ràng buộc thiết kế: thread/dispatcher, ngân sách thời gian (vd NFR-PERF-001), ràng buộc C-1..C-4, BR-004.]*
## 1.3 Definitions, Acronyms, and Abbreviations
*[Thuật ngữ và từ viết tắt THỰC DÙNG trong tài liệu (quét §2~§6). Ghi chú quy đổi: Component ID `CMP-XXX` → tiền tố Unit ID `CMP_XXX` (`-` → `_`).]*

| **No.** | **Term / Acronym** | **Definition** |
| --- | --- | --- |
| *1* | *[Term / Acronym]* | *[Definition of Term / Acronym]* |

## 1.4 References
*[Các tài liệu mà SDD tham chiếu: SRS nguồn v1.0, SWE.1 SRS, SWE.2 SAD, tài liệu nền tảng Android/Kotlin thực sự dùng. Không liệt kê file diagram hay file know-how của agent.]*

| **#** | **Document** | **Version** | **Description** |
| --- | --- | --- | --- |
| *1* | *[Name of document]* | *[Version of document]* | *[Short description about document]* |

## 1.5 Overview
*[Tóm tắt cấu trúc SDD và nội dung các mục §2~§6.]*

# 2 Software Unit Decomposition
*[Xác định các software unit cấu thành component, cấu trúc phân rã và trách nhiệm từng unit.]*
## 2.1 Software Unit Decomposition (Class Overview — text)
*[Phân rã unit ở dạng văn bản chuẩn T-CLS (TEXT_ONLY_OUTPUT_POLICY §3): 3 bảng liên tiếp Classes / Members / Relationships dưới tiêu đề `#### Class Overview: CO_<Component> — ...`. KHÔNG chèn ảnh/diagram.]*

*Description: [Giải thích mục đích của bảng và các quan hệ không tự hiển nhiên.]*
## 2.2 Software Unit Summary
*[Tóm tắt mọi software unit của component. Mỗi unit được đặc tả ở §3.]*

| **No.** | **Unit ID** | **Unit Name** | **Responsibility** | **SWE.2 Reference** | **SWE.1 Reference** |
| --- | --- | --- | --- | --- | --- |
| *1* | *[ID of unit]* | *[Name of Unit]* | *[1–2 câu: chức năng miền nghiệp vụ của unit]* | *[Component ID trong SAD, vd CMP-MATCH]* | *[Use Case ID SWE.1]* |

## 2.3 Non-Unit Structural Elements
*[Các phần tử cấu trúc không phải unit: không mang chức năng nghiệp vụ độc lập (Composable Screen, ViewModel, UiState/UiEvent/UiEffect, Repository interface, DataSource, Mapper, DI Module, Model).]*

| **No.** | **Element Name** | **Stereotype** | **Reason NOT a Software Unit** | **Notes** |
| --- | --- | --- | --- | --- |
| *1* | *[ClassName]Screen* | *Screen* | *View — Composable stateless, chỉ hiển thị UiState, thu UiEffect và chuyển tiếp hành động người dùng qua `onEvent(UiEvent)`* | *Màn hình SRS §5.1 (vd S10); NEW / EXISTS* |
| *2* | *[ClassName]ViewModel* | *ViewModel* | *Chỉ giữ UiState, nhận UiEvent (`onEvent`), phát UiEffect và gọi UseCase; không có logic nghiệp vụ* | *Owner: [UnitName]* |
| *3* | *[ClassName]Module* | *Module* | *Hilt wiring — không hành vi* | |

# 3 Software Unit Specifications
*[Thiết kế chi tiết từng unit: hành vi, dữ liệu nội bộ và hợp đồng interface cần để hiện thực các yêu cầu được cấp phát.]*
## 3.1 [Unit Name]
*[Mô tả unit và trách nhiệm được cấp phát.]*
- Unit ID: *[ID of Unit]*
- Description*: [Short description of Unit]*
- SWE.1 Reference:* [ID of SWE.1 Use case] *
- SWE.2 Reference: *[ID of SWE.2 Component]*
### 3.1.1 Responsibility
*[Chức năng miền nghiệp vụ của unit (2–4 câu, văn chủ động, không dùng "manages/handles/orchestrates/delegates").]*
### 3.1.2 Internal State
*[Dữ liệu nội bộ unit sở hữu độc quyền.]*

| **No.** | **Attribute** | **Type** | **Initial Value** | **Description** |
| --- | --- | --- | --- | --- |
| *1* | *[attributeName]* | *[Kotlin type]* | *[initial value]* | *[Attribute theo dõi điều gì — không truy cập được từ ngoài unit]* |

### 3.1.3 Data Structures Definition
*[Cấu trúc dữ liệu (data class / sealed interface / enum) mà unit định nghĩa hoặc tiêu thụ. Không định nghĩa lại cấu trúc của unit khác — tham chiếu. Origin & Source: Source-Entity (1:1 với bảng/entity SRS §7.1 hoặc DTO Edge Function), Android-Wrapper (bọc 1 kiểu của Android framework/thư viện), Aggregate (gộp ≥2 nguồn) hoặc SWE.3-Defined (không có đối ứng ngoài).]*

| **No.** | **Structure Name** | **Kind** | **Fields / Enum Values** | **Description** | **Origin & Source** |
| --- | --- | --- | --- | --- | --- |
| *1* | *[StructureName]* | *[data class / sealed interface / enum class]* | *[fieldName: type; ...] hoặc [VALUE_1, VALUE_2, ...]* | *[1 câu ngắn: biểu diễn gì và dùng để làm gì — không liệt kê field, không ghi nguồn]* | *[Source-Entity / Android-Wrapper / Aggregate / SWE.3-Defined] — Source: [SRS §7.1 bảng / API Android / Method ID / SWE.1 ID]. Reason: [vì sao cần]* |

*[Nếu unit không định nghĩa cấu trúc mới, viết: 'This unit defines no new data structure — see Internal State (3.x.2) for unit-owned attributes only.']*
### 3.1.4 Global Variable / Shared Data Analysis
*[Dữ liệu dùng chung với unit/thread khác: mỗi truy cập phải nêu cơ chế kiểm soát đồng thời.]*

| **No.** | **Shared Data / Global Variable** | **Type** | **Access** | **Shared With (Unit ID(s))** | **Concurrency Control** |
| --- | --- | --- | --- | --- | --- |
| *1* | *[name]* | *[Kotlin type]* | *[Read / Write / Read-Write]* | *[Unit ID(s)]* | *[Mutex, AtomicReference, StateFlow single-writer, confinement vào 1 dispatcher, none]* |

*[Nếu unit không truy cập dữ liệu dùng chung, viết: 'This unit does not access any global or shared data.']*
### 3.1.5 Algorithm Design
*[Thuật toán chính unit hiện thực và các phương án đã cân nhắc nhưng không dùng (kèm lý do).]*

| **No.** | **Algorithm Name** | **Purpose** | **Description (Key Steps)** | **Used by Method ID(s)** |
| --- | --- | --- | --- | --- |
| *1* | *[Algorithm Name]* | *[Đạt được gì]* | *[Các bước / pseudocode]* | *[Method ID(s) từ 3.x.6]* |

*[Algorithms considered but NOT used:]*

| **No.** | **Candidate Algorithm** | **Reason Not Used** |
| --- | --- | --- |
| *1* | *[Algorithm Name]* | *[vd độ phức tạp, vượt ngân sách NFR, thiếu độ chính xác]* |

*[Nếu unit không có thuật toán riêng, viết: 'This unit implements no distinct algorithm beyond straightforward data access/delegation.']*
### 3.1.6 Interface Specification
*[Hợp đồng từng interface unit cung cấp: dữ liệu qua biên unit và điều kiện của từng thao tác.]*
#### 3.1.6.1 [Method name]
- Method ID: *[ID of method]*
- Signature: *[ `fun methodName(param: Type, ...): ReturnType` — Kotlin; `suspend`/`Flow<T>` ghi nguyên văn ]*
- Description: *[Short description about method]*
- Type: *[Sync getter / Suspend action / Action / Observe (Flow, replay) / Event (Flow, no replay)]*
- Input

| **Input** | **Signal ID** | **Description** |
| --- | --- | --- |
| *[Name of input]* | *[ID of Data Signal]* | *[Short description about input]* |

- Output

| **Output** | **Signal ID** | **Description** |
| --- | --- | --- |
| *[Name of output]* | *[ID of Data Signal]* | *[Short description about output]* |

- Return

| **Type** | **Description** |
| --- | --- |
| *[Return data type]* | *[Short description about return type]* |

| **Value** | **Description** |
| --- | --- |
| *[Return value]* | *[Short description about return value]* |

- Flow / Callbacks (Optional)

| **Flow / Callback** | **Element Type** | **Description** | **Emission Condition** |
| --- | --- | --- | --- |
| *[Name]* | *[T]* | *[Short description]* | *[Điều kiện phát]* |

- Pre-conditions (Optional)

| **No.** | **Condition** |
| --- | --- |
| *1* | *[Điều kiện trạng thái — vd 'Phiên đang ở trạng thái LIVE']* |
| *2* | *[Điều kiện phụ thuộc — vd 'PhraseIndex đã được nạp']* |
| *3* | *[Điều kiện đồng thời/thread — vd 'Gọi trên matcherDispatcher (limitedParallelism(1))']* |

- Post-conditions (Optional)

| **No.** | **Condition** |
| --- | --- |
| *1* | *[Trạng thái được đảm bảo khi thành công]* |
| *2* | *[Khi trả lỗi: trạng thái hệ thống không đổi — không có tác dụng phụ một phần]* |

- Error handling

| **Error Code** | **When It Occurs** | **System Behavior** | **Caller Action** |
| --- | --- | --- | --- |
| *[Giá trị lỗi / kiểu sealed]* | *[Điều kiện phát sinh]* | *[Unit làm gì]* | *[Caller phải làm gì]* |

### 3.1.7 State Machines (Optional)
*[Vòng đời/trạng thái của unit có hành vi phụ thuộc trạng thái. Mandatory → khối T-STM `#### State Machine: SM_<Unit_ID> — ...` (TEXT_ONLY_OUTPUT_POLICY §3). Optional → 1 câu 'Not applicable — ...'.]*
### 3.1.8 Dependency Mapping (UseCase → Repository)
*[Chỉ thêm khi unit gọi repository; nếu không, bỏ hẳn heading. Liệt kê mọi method repository mà unit phụ thuộc.]*

| **No.** | **Repository Interface** | **Method** | **Return Type (Kind)** | **Shared With (Unit ID)** |
| --- | --- | --- | --- | --- |
| *1* | *[I<FeatureDomain>Repository]* | *[methodName()]* | *[T (Sync getter) / Flow<T> (Observe) / Flow<T> (Event) / Result<T> (Action)]* | *[Unit ID khác dùng chung method, hoặc —]* |

# 4 Dynamic Design
*[Cách các unit cộng tác lúc chạy để hiện thực use case được cấp phát: luồng tương tác, thứ tự thực thi và phản hồi cho từng scenario. Mỗi sequence là một khối text T-SEQ.]*
## 4.1 Sequence Diagrams (text — T-SEQ)
*[Sequence cho các scenario của use case, ở dạng bảng T-SEQ chuẩn (TEXT_ONLY_OUTPUT_POLICY §3). Không sinh .puml/.png/mermaid.]*
### 4.1.1 [Use Case Name]
*[Hiện thực runtime của use case bởi các unit trong component.]*
#### 4.1.1.1 Main Scenario
*[Sequence của main scenario: tương tác bình thường giữa các unit và trạng thái kết quả.]*

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| *[LD_LiveGuardian_UC_001_SC_MAIN_001]* | *[LD_LiveGuardian_UC_001_SQ_001]* | *[SEQ_LD_LiveGuardian_UC_001_Main_<FlowName>_DD]* |

*[Ngay dưới bảng: một khối `#### Sequence: <SEQ_ID> — <tên>   (Scenario: <SC_ID>)` + dòng `Participants:` + bảng T-SEQ. Không có Description.]*

#### 4.1.1.2 Alternate Scenario
*[Sequence khi điều kiện thay thế dẫn tới đường chạy hợp lệ khác.]*

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| *[LD_LiveGuardian_UC_001_SC_ALTERNATE_001]* | *[LD_LiveGuardian_UC_001_SQ_002]* | *[SEQ_LD_LiveGuardian_UC_001_Alt_<FlowName>_DD]* |

*[Khối T-SEQ ngay dưới bảng.]*

#### 4.1.1.3 Edge Scenario
*[Sequence cho điều kiện biên: unit nào phát hiện giới hạn và phản ứng ra sao.]*

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| *[LD_LiveGuardian_UC_001_SC_EDGE_001]* | *[LD_LiveGuardian_UC_001_SQ_003]* | *[SEQ_LD_LiveGuardian_UC_001_Edge_<FlowName>_DD]* |

*[Khối T-SEQ ngay dưới bảng.]*

#### 4.1.1.4 Exception Scenario
*[Sequence cho lỗi: phát hiện, lan truyền và xử lý lỗi giữa các unit, cùng trạng thái cuối.]*

| **Scenario ID** | **Sequence Diagram (SWE2)** | **Sequence Diagram (SWE3)** |
| --- | --- | --- |
| *[LD_LiveGuardian_UC_001_SC_EXCEPTION_001]* | *[LD_LiveGuardian_UC_001_SQ_004]* | *[SEQ_LD_LiveGuardian_UC_001_Exc_<FlowName>_DD]* |

*[Khối T-SEQ ngay dưới bảng.]*

# 5 Data Dictionary
*[Định nghĩa mọi signal mà interface của unit tham chiếu: dữ liệu miền nghiệp vụ, miền giá trị hợp lệ, đơn vị vật lý.]*

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| *1* | *[SIG_Matcher_001]* | *[signalName]* | *[Int/Boolean/Enum/struct]* | *[min..max]* | *[ms/%/—]* | *[always / severity=3]* | *[Ý nghĩa miền nghiệp vụ]* |

*[Example entries — Matcher component:]*

| **No.** | **Signal ID** | **Name** | **Type** | **Range** | **Unit** | **Condition** | **Description** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SIG_Matcher_001 | partial_text | String | 0 .. 2000 ký tự | - | always | Văn bản partial/final do ASR đưa vào |
| 2 | SIG_Matcher_002 | severity | Enum | 1 / 2 / 3 | - | always | Mức nghiêm trọng của luật (SRS FR-LIVE-006) |
| 3 | SIG_Matcher_003 | repeat_suppress_window | Int | 10000 | ms | always | Cửa sổ không báo lặp cùng một mục (FR-LIVE-005) |

# 6 Source Code Construction
*[Cấu trúc source theo MVVM + Clean Architecture của SWE.2: ui (Compose), presentation (ViewModel), domain (UseCase), data (Repository impl, DataSource). Module Gradle = component.]*
## 6.1 Application Source Code Structure
*[Cây thư mục bắt buộc của module: `src/<module>/src/main/kotlin/app/livedirector/<pkg>/...`. Liệt kê FILE cụ thể cho mọi unit và non-unit. Thay [module]/[pkg]/[feature] bằng tên thật.]*

```text
src/[module]/
└── src/main/kotlin/app/livedirector/[pkg]/
    ├── di/
    │   └── [Component]Module.kt            - Hilt module
    ├── ui/                                  - Compose (Screen, component) — Non-unit
    │   └── [feature]/[Feature]Screen.kt
    ├── presentation/                        - ViewModel, UiState, UiEvent, UiEffect — Non-unit
    │   └── [feature]/[Feature]ViewModel.kt
    ├── domain/
    │   ├── model/[DomainModel].kt           - Non-unit
    │   ├── repository/I[Feature]Repository.kt  - interface, Non-unit
    │   └── usecase/[Verb][Noun]UseCase.kt   - Unit
    └── data/
        ├── repository/[Feature]RepositoryImpl.kt  - Unit nếu có chức năng data-access riêng
        ├── local/                           - Room Dao/Entity (chỉ khi cần)
        └── remote/                          - Edge Function client (chỉ khi cần)
```

*Mapping of each layer to the Software Unit concept defined in Section 2 and Section 3:*

| **Layer** | **Package** | **Role** | **Software Unit?** |
| --- | --- | --- | --- |
| UI | ui/* | Composable Screen / component | Non-unit |
| Presentation | presentation/* | ViewModel + UiState/UiEvent/UiEffect | Non-unit, trừ khi logic nghiệp vụ lọt vào ViewModel (phải tách thành UseCase) |
| Domain | domain/usecase/* | UseCase — một use case SWE.1 = một class | Primary Unit |
| Domain | domain/model/*, domain/repository/* | Data model + interface contract | Non-unit |
| Data | data/repository/*Impl.kt | Repository implementation | Unit nếu có chức năng data-access riêng; xác nhận theo SWE.2 |
| Infrastructure | di/, core | Wiring + tiện ích | Thường Non-unit |

## 6.2 Software Unit to Source Code Mapping
*[Ánh xạ mọi Unit ID và Method ID ở §3 tới file và method nguồn. Đây là hợp đồng cho hiện thực: mỗi Method ID có đúng một method. Source File Path tương đối với package root của module, ví dụ app/livedirector/[pkg]/ → ghi `domain/usecase/X.kt`.]*

| **Unit ID** | **Unit Name** | **Source File Path** | **Function / Method Name** | **Method ID** |
| --- | --- | --- | --- | --- |
| *[ID of unit]* | *[Name of Unit]* | *[domain/usecase/[Unit].kt]* | *[fun methodName(param: Type, ...): ReturnType]* | *[ID of method]* |
