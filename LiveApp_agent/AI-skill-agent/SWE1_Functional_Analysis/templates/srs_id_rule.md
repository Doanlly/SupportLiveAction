# SRS ID RULE (LiveApp)
**Version:** 1.0 (LiveApp). Khớp `check_srs.py` và `SWE1_Requirements_Analysis/guideline`.

## 1. Use Case ID
**Format:** `LD_<Feature>_UC_<uid>`

| # | Field | Meaning | Rule |
|---|---|---|---|
| 1 | `LD` | Mã dự án (Trợ lý Đạo diễn Livestream) | Hằng số |
| 2 | Feature | Tên feature chứa UC | CamelCase, không dấu cách, tiếng Anh; lấy từ bảng Feature của Function (mục 5) |
| 3 | `UC` | Hằng số cho Use Case | — |
| 4 | uid | 3 chữ số, bắt đầu `001` | Duy nhất trong cùng Feature |

Ví dụ: `LD_GuardianAlert_UC_001`, `LD_MandatoryPhrase_UC_001`.

## 2. Scenario ID
**Format:** `<UC_ID>_SC_<Type>_<uid>`

| # | Field | Rule |
|---|---|---|
| 1 | UC_ID | Đúng UC chứa scenario |
| 2 | Type | Chỉ `MAIN`, `ALTERNATE`, `EDGE`, `EXCEPTION`; phải khớp heading `#### 3.x.y.z <Type> Scenario` chứa nó |
| 3 | uid | 3 chữ số, bắt đầu `001`, duy nhất trong cùng UC **và cùng Type** |

Ví dụ: `LD_GuardianAlert_UC_001_SC_MAIN_001`, `LD_GuardianAlert_UC_001_SC_EXCEPTION_001`.

## 3. Non-functional Requirement ID (skill NFR sở hữu Section 4; ghi ở đây để Dependency/Source reference trỏ đúng)
**Format:** `LD_NFR_<Category>_<uid>`; Category ∈ `PERFORMANCE | RELIABILITY | SECURITY | PRIVACY | USABILITY | ACCESSIBILITY | RESOURCE | MAINTAINABILITY`; uid 3 chữ số, duy nhất trong cùng Category. Ví dụ: `LD_NFR_PERFORMANCE_001`.

## 4. File và tiêu đề
- File: `LD_SWE1_<Function>_SRS.md` (`<Function>` = tên Function trong `guideline/SWE1_Function_Registry.md`, PascalCase, vd `LiveGuardian`). Thư mục mặc định `docs/SWE.1/`.
- Tiêu đề UC trong SRS: `### 3.x.y <Feature> – <Action> <Object>` (en dash), dòng kế tiếp `ID: ...<br>`.
- Mỗi UC ≤ 13 scenario (checker `W-UC-SIZE`); vượt → xem xét tách UC theo User Goal.

## 5. Bảng Function / Feature (nguồn: `SWE1_Function_Registry.md`; Feature tinh chỉnh ở Step 0)
| Function | Feature gợi ý |
|---|---|
| AccountPrivacy | AccountAuth, ConsentPrivacy, Onboarding |
| SessionSetup | SessionManagement, ProductEntry, TemplateLibrary |
| ScriptAI | ScriptGeneration |
| PreCheck | PreLiveCheck |
| TextMatcher | TextNormalize, PhraseMatch, ScriptAlign |
| TimelinePlanner | TimelinePlan |
| LiveTeleprompter | Teleprompter, ScrollFallback, HandsFree |
| LiveGuardian | GuardianAlert, MandatoryPhrase |
| LiveDirectorClock | DirectorClock, PanicButtons |
| LiveSessionLifecycle | LivePrecheck, LiveInterruption, LiveCheckpoint, Rehearsal |
| PostLiveReport | ReportSummary, ReportHistory |
| DictionarySync | DictSync, DictAdmin |
| BillingEntitlement | PlayBilling, Quota |
| AppSettings | DisplaySettings |

Function lạ (không có trong registry) → thêm vào registry ở umbrella (intake) trước, không tự đặt tên Function trong skill này.

## 6. Mã nguồn được phép trích trong `Source reference`
`FR-<GRP>-nnn`, `NFR-<CAT>-nnn`, `BR-nnn`, `AC-<GRP>-nnn`, `C-n`, mã màn hình `S01..S14`, mục SRS nguồn `§5.2`, phụ lục `Appendix A/B/D`. ID giả định của agent: `A-nnn` (QA Log); câu hỏi: `Q-spec-nn`, `Q-beh-nn`, `Q-prod-nn`; trong SRS dùng nhãn `Qn` theo `⚠️ Not yet confirmed (Qn)`.
