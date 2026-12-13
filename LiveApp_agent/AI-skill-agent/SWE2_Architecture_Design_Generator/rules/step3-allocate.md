# Step 3 — Allocate Steps to Component Owner

## Objective

Giao mỗi step cho **một** component trong mô hình component (SAD 2.2/2.3, registry `docs/SWE.2/_work/component_registry.md`) là bên **sở hữu hành vi hoặc state**. Chọn owner theo sở hữu, không theo giống tên.

## Allocation Rules

| Rule | Responsibility | Tiêu chí chọn |
|---|---|---|
| R1 | UI | Composable screen / component hiển thị (`LiveScreen`) |
| R2 | Application | ViewModel hoặc UseCase điều phối (`LiveViewModel`, `GenerateScriptUseCase`) |
| R3 | Service | Component Domain/Data sở hữu quy tắc, hành vi hoặc state (`GuardianEngine`, `DictionaryStore`) |
| R4 | Platform | Component `PLT-*` đại diện API Android (`AudioManager`, `Vibrator`, `SpeechRecognizer`) |
| R5 | Backend | Component `CMP-EF-*` (`generate-script`, `verify-purchase`, `dict-delta`) |
| R6 | External System | Component `EXT-*` hoặc actor (`Google Play`, `AI provider`, `User`) |

## Candidate Selection Priority

1. Component **sở hữu state** bị thay đổi.
2. Component **thực thi hành vi** trực tiếp.
3. Orchestrator (chỉ cho step điều phối).
4. Component UI (chỉ cho hành động UI — không bao giờ cho validation/nghiệp vụ).

Component không tồn tại trong mô hình: KHÔNG tự thêm im lặng. Thêm vào registry/SAD 2.2 (RELATED nếu thuộc Platform/External/function khác), ghi ASSUMPTION `A-nnn` trong QA Log, và báo người dùng ở Phase 2.

## Output Format

```markdown
| Step ID | Processing Step | Functional Responsibility | Component Owner |
|---|---|---|---|
| STEP-01 | Receive Generate Request | UI | ScriptScreen |
| STEP-02 | Validate Weekly Quota | Service | GenerateScriptUseCase |
| STEP-03 | Call generate-script Edge Function | Service | ScriptRepository |
| STEP-04 | Execute Script Generation | Backend | generate-script |
| STEP-05 | Generate Script Text | External System | AI provider |
```

## Chain Note (A → B → C)

`ScriptRepository (caller) → generate-script (owner=Backend) → AI provider (owner=External)`: mỗi bước Caller ≠ Owner nên bước đầu cần interface (hợp đồng REST của Edge Function); bước cuối là biên External System (R10 — không định nghĩa interface). Step Grouping gộp thành một hàng (G5).

## Rejection Criteria

Từ chối nếu: step không có owner; nhiều owner (quay lại Step 1); owner không có trong mô hình; owner chọn theo cơ chế hiện thực (Room, DataStore, Flow); component UI sở hữu bước validation nghiệp vụ.

## Self-Check

C1–C5 ở `scenario-components-mapping.md` — Phase 2 Self-Check.
