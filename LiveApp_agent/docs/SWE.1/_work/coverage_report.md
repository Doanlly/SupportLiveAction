# SWE.1 Coverage Report

SRS files: LD_SWE1_AccountPrivacy_SRS.md, LD_SWE1_AppSettings_SRS.md, LD_SWE1_BillingEntitlement_SRS.md, LD_SWE1_DictionarySync_SRS.md, LD_SWE1_LiveDirectorClock_SRS.md, LD_SWE1_LiveGuardian_SRS.md, LD_SWE1_LiveSessionLifecycle_SRS.md, LD_SWE1_LiveTeleprompter_SRS.md, LD_SWE1_PostLiveReport_SRS.md, LD_SWE1_PreCheck_SRS.md, LD_SWE1_ScriptAI_SRS.md, LD_SWE1_SessionSetup_SRS.md, LD_SWE1_TextMatcher_SRS.md, LD_SWE1_TimelinePlanner_SRS.md

- COVERED: **117**  - DEFERRED: **0**  - UNCOVERED (required): **0**  - cited-but-unknown IDs: **0**

## Full matrix

| ID | Kind | Release | Status | Cited by |
|---|---|---|---|---|
| BG-1 | BG |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_003_SC_ALTERNATE_003, LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_003_SC_MAIN_001, LD_SWE1_PostLiveReport_SRS.md::LD_ReportHistory_UC_001_SC_MAI |
| BG-2 | BG |  | COVERED | LD_SWE1_PostLiveReport_SRS.md::LD_ReportSummary_UC_002_SC_MAIN_001, LD_SWE1_PostLiveReport_SRS.md::§6 LD_ReportSummary_UC_002_SC_MAIN_001, LD_SWE1_TimelinePlanner_SRS.md::LD_TimelinePlan_UC_002_SC_MAI |
| BG-3 | BG |  | info |  |
| BG-4 | BG |  | info |  |
| BG-5 | BG |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_003_SC_ALTERNATE_003, LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_003_SC_MAIN_001 |
| C-1 | C |  | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_NFR_SECURITY_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_EXCEPTION_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_SWE1_ScriptAI_SR |
| C-2 | C |  | COVERED | LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_EXCEPTION_001, LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_EXCEPTION_002, LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_ |
| C-3 | C |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_ |
| C-4 | C |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveInterruption_UC_001_SC_MAIN_001, LD_SWE1_LiveSessionLifecycle_SRS.md::§6 LD_LiveInterruption_UC_001_SC_MAIN_001 |
| A-1 | A |  | info |  |
| A-2 | A |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_NFR_MAINTAINABILITY_242, LD_SWE1_AppSettings_SRS.md::§6 LD_NFR_MAINTAINABILITY_242 |
| A-3 | A |  | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_ALTERNATE_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_002_SC_ALTERNATE_001 |
| A-4 | A |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_MAIN_001 |
| A-5 | A |  | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EDGE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_003_SC_ALTERNATE_002 |
| A-6 | A |  | info |  |
| RK-1 | RK |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::§6 LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_GuardianAlert_UC_001_SC_EXCEPTION_002, LD_SWE1_LiveSessionLifecycle_SRS.md::§6 LD_LivePrecheck_UC_002_SC_ALTERNATE_004, LD_ |
| RK-2 | RK |  | COVERED | LD_SWE1_DictionarySync_SRS.md::§6 LD_DictSync_UC_001_SC_MAIN_001, LD_DictAdmin_UC_003_SC_MAIN_001, LD_SWE1_ScriptAI_SRS.md::§6 LD_ScriptGeneration_UC_004_SC_MAIN_001, LD_ScriptGeneration_UC_003_SC_MAI |
| RK-3 | RK |  | COVERED | LD_SWE1_DictionarySync_SRS.md::§6 LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_SWE1_LiveGuardian_SRS.md::§6 LD_GuardianAlert_UC_002_SC_ALTERNATE_002, LD_GuardianAlert_UC_002_SC_EDGE_002, LD_SWE1_PreCheck_ |
| RK-4 | RK |  | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::§6 Deferred-Risk (PD-08) — OEM diệt tiến trình; khôi phục sau c, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_001_SC_ALTERNATE_003, LD_SWE1_LiveSessionLife |
| RK-5 | RK |  | COVERED | LD_SWE1_BillingEntitlement_SRS.md::§6 LD_PlayBilling_UC_001_SC_EXCEPTION_003, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_002_SC_EXCEPTION_001, LD_SWE1_LiveSessionLifecycle_SRS.md::§6 LD_L |
| RK-6 | RK |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::§6 LD_Onboarding_UC_001_SC_MAIN_002, LD_ConsentPrivacy_UC_004_SC_MAIN_001, LD_SWE1_DictionarySync_SRS.md::§6 LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_SWE1_LiveGuardian_S |
| G1 | G |  | info |  |
| G2 | G |  | info |  |
| G3 | G |  | info |  |
| G4 | G |  | info |  |
| G5 | G |  | info |  |
| G6 | G |  | info |  |
| G7 | G |  | info |  |
| G9 | G |  | info |  |
| G10 | G |  | info |  |
| G11 | G |  | info |  |
| G12 | G |  | info |  |
| G13 | G |  | info |  |
| FR-ACC-001 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EXCEPTION_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EXCEPTION_002, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EX |
| AC-ACC-001 | AC |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_ALTERNATE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_MA |
| FR-ACC-002 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_EXCEPTION_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_MA |
| AC-ACC-002 | AC |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_EXCEPTION_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_MA |
| FR-ACC-003 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_005_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_A |
| FR-SES-001 | FR | MVP | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_002_SC_ALTERNATE_003, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_EDGE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_ |
| AC-SES-001 | AC |  | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_003, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::§6 LD_SessionManagement_UC_001_SC_M |
| FR-SES-002 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_002_SC_ALTERNATE_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_00 |
| FR-SES-003 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_001_SC_ALTERNATE_007, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_003_SC_EXCEPTION_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_003_SC |
| FR-PRD-001 | FR | MVP | COVERED | LD_SWE1_SessionSetup_SRS.md::LD_ProductEntry_UC_001_SC_ALTERNATE_001, LD_SWE1_SessionSetup_SRS.md::LD_ProductEntry_UC_001_SC_EDGE_001, LD_SWE1_SessionSetup_SRS.md::LD_ProductEntry_UC_001_SC_EXCEPTION_ |
| FR-PRD-002 | FR | P2 | COVERED | LD_SWE1_SessionSetup_SRS.md::§6 LD_ProductEntry_UC_001_SC_MAIN_001 |
| FR-PRD-003 | FR | P3 | COVERED | LD_SWE1_SessionSetup_SRS.md::§6 Deferred (P3) — OCR bao bì on-device; không viết scenario |
| FR-AI-001 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_004_SC_ALTERNATE_001, LD_SWE1_ScriptAI_SRS.md::LD_NFR_PERFORMANCE_131, LD_SWE1_ScriptAI_SRS.md::LD_NFR_SECURITY_003, LD_SWE1_ScriptAI_SRS.md::LD_Script |
| AC-AI-001 | AC |  | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_NFR_PERFORMANCE_131, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_ALTERNATE_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_ALTERNATE_002, LD_SWE1_Scr |
| FR-AI-002 | FR | MVP | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_002_SC_ALTERNATE_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_002_SC_EXCEP |
| FR-AI-003 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_001_SC_MAIN_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_002, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_EXCEPTION_003, LD_ |
| FR-AI-004 | FR | MVP | COVERED | LD_SWE1_BillingEntitlement_SRS.md::LD_Quota_UC_002_SC_ALTERNATE_001, LD_SWE1_BillingEntitlement_SRS.md::LD_Quota_UC_002_SC_MAIN_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_002_SC_ALTERNATE_00 |
| FR-AI-005 | FR | MVP | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_006_SC_EDGE_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_006_SC_EXCEPTION_001, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_006_SC_EXCEPTION_ |
| FR-PRE-001 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_002_SC_EXCEPTION_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_ |
| FR-PRE-002 | FR | MVP | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_MAIN_001, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_002_SC_ALTERNATE_001, LD_SWE1_Ap |
| AC-PRE-002 | AC |  | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_003_SC_EXCEPTION_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_002_SC_EDGE_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_002_SC_MAIN_001, LD_ |
| FR-PRE-003 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_002, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_003, LD |
| FR-PRE-004 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_004_SC_ALTERNATE_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_004_SC_ALTERNATE_002, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_004_SC_ALTERNATE_003, LD |
| FR-TPL-001 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_001_SC_ALTERNATE_001, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_002_SC_MAIN_002, LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_003_SC_ALTERNATE_001, LD_SWE1 |
| FR-TPL-002 | FR | MVP | COVERED | LD_SWE1_SessionSetup_SRS.md::LD_TemplateLibrary_UC_003_SC_EXCEPTION_001, LD_SWE1_SessionSetup_SRS.md::LD_TemplateLibrary_UC_003_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::§6 LD_TemplateLibrary_UC_003_S |
| FR-TPL-003 | FR | MVP | COVERED | LD_SWE1_PreCheck_SRS.md::LD_PreLiveCheck_UC_001_SC_ALTERNATE_007, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_EXCEPTION_001, LD_SWE1_ScriptAI_SRS.md::§6 LD_ScriptGeneration_UC_001_SC_EXCEPT |
| FR-TML-001 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_EDGE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC |
| FR-TML-002 | FR | MVP | COVERED | LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_002_SC_ALTERNATE_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_002_SC_ALTERNATE_003, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_ |
| FR-TML-003 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_003_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_003_SC_ALTERNATE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClo |
| FR-LIVE-001 | FR | MVP | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_002_SC_EXCEPTION_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_Li |
| FR-LIVE-002 | FR | MVP | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_EDGE_002, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_002_SC_EDGE_002, LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_004_SC_ALTERNATE_001, LD_SWE1_ |
| AC-LIVE-002 | AC |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_ALTERNATE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_MAIN_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_NFR_PERFORMANCE_002, LD_SWE |
| FR-LIVE-003 | FR | MVP | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_002_SC_ALTERNATE_002, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_ |
| FR-LIVE-004 | FR | MVP | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_EXCEPTION_001, LD_SWE1_LiveGuardian_SRS.md::LD_MandatoryPhrase_UC_001_SC_EXCEPTION_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveInterruption |
| FR-LIVE-005 | FR | MVP | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_AL |
| FR-LIVE-006 | FR | MVP | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_EDGE_001, LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_EXCEPTION_ |
| AC-LIVE-006 | AC |  | COVERED | LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_001_SC_MAIN_001, LD_SWE1_LiveGuardian_SRS.md::LD_NFR_PERFORMANCE_001, LD_SWE1_LiveGuardian_SRS.md::§6 LD_GuardianAlert_UC_001_SC_MAIN_001 |
| FR-LIVE-007 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_003_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_003_SC_ALTERNATE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClo |
| FR-LIVE-008 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClo |
| FR-LIVE-009 | FR | MVP | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_ALTERNATE_002, LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_EDGE_001, LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_MAIN_001,  |
| FR-LIVE-010 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_ |
| FR-LIVE-011 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_002_SC_MAIN_001, LD_SWE1_LiveDirectorClock_SRS.md::§6 LD_PanicButtons_UC_002_SC_MAIN_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_003_S |
| FR-LIVE-012 | FR | MVP | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::LD_HandsFree_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_HandsFree_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveTeleprompter_SRS.md::LD_HandsFree_UC_001_SC_AL |
| AC-LIVE-012 | AC |  | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::LD_HandsFree_UC_001_SC_MAIN_001, LD_SWE1_LiveTeleprompter_SRS.md::§6 LD_HandsFree_UC_001_SC_MAIN_001 |
| FR-LIVE-013 | FR | P2 | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::§6 Deferred (P2) — lệnh giọng nói có từ đánh thức ("Trợ lý ơi,  |
| FR-LIVE-014 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_002_SC_EXCEPTION_001, LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC |
| FR-LIVE-015 | FR | MVP | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_001_SC_EXCEPTION_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_ |
| FR-LIVE-016 | FR | MVP | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveCheckpoint_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_002_SC_ALTERNATE_002, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_Li |
| FR-LIVE-017 | FR | MVP/P2 | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_Rehearsal_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_Rehearsal_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_Rehearsal_ |
| FR-RPT-001 | FR | MVP | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_002_SC_EDGE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_002_SC_MAIN_002, LD_SWE1_LiveDirectorClock_SRS.md::LD_DirectorClock_UC_002_ |
| FR-RPT-002 | FR | P2 | COVERED | LD_SWE1_PostLiveReport_SRS.md::§6 Deferred (P2) — gợi ý cải thiện bằng AI (chỉ gửi thống kê ẩn |
| FR-RPT-003 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_LocalData_UC_004_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_LocalData_UC_004_SC_EDGE_001, LD_SWE1_PostLiveReport_SRS.md::LD_NFR_PERFORMANCE_212, LD_SWE1_Post |
| FR-DICT-001 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_MAIN_003, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_003_SC_ALTERNATE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_003_SC_ALTERNATE_00 |
| FR-DICT-002 | FR | MVP | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_001_SC_MAIN_001, LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_002_SC_ALTERNATE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_002_SC_ALTERNATE_002, L |
| FR-DICT-003 | FR | P2 | COVERED | LD_SWE1_DictionarySync_SRS.md::§6 Deferred (P2) — người dùng báo cáo từ cấm mới và hàng đợi ki |
| FR-PAY-001 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_004_SC_ALTERNATE_001, LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_ALTERNATE_001, LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_0 |
| FR-PAY-002 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_EXCEPTION_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_MA |
| FR-PAY-003 | FR | OUT | COVERED | LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_EXCEPTION_001, LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_EXCEPTION_003, LD_SWE1_BillingEntitlement_SRS.md::§6 LD_PlayBilli |
| FR-SET-001 | FR | MVP | COVERED | LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_001_SC_EDGE_001, LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_001_SC_EDGE |
| FR-SET-002 | FR | MVP | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_003_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_003_SC_EDGE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_003_S |
| FR-SET-003 | FR | P2 | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AppLanguage_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_AppLanguage_UC_001_SC_EDGE_001, LD_SWE1_AppSettings_SRS.md::LD_AppLanguage_UC_001_SC_EXCEPTION_001, L |
| FR-ADM-001 | FR | MVP | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_001_SC_ALTERNATE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_001_SC_ALTERNATE_002, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_001_SC_EXCEPTIO |
| FR-ADM-002 | FR | MVP | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EDGE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EXCEPTION_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EXCEPTION_002 |
| S01 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_ALTERNATE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_EDGE_ |
| S02 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EXCEPTION_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EXCEPTION_003, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_001_SC_EX |
| S03 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_005_SC_ALTERNATE_004, LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_ALTERNATE_002, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC |
| S04 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_001_SC_EDGE_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC_ALTERNATE_004, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_S |
| S05 | S |  | COVERED | LD_SWE1_SessionSetup_SRS.md::LD_ProductEntry_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC_MAIN_001 |
| S06 | S |  | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_EXCEPTION_006, LD_SWE1_ScriptAI_SRS.md::LD_ScriptGeneration_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC_MAIN_ |
| S07 | S |  | COVERED | LD_SWE1_SessionSetup_SRS.md::LD_SessionManagement_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::LD_TemplateLibrary_UC_001_SC_MAIN_001, LD_SWE1_SessionSetup_SRS.md::LD_TemplateLibrary_UC_004_SC_MAIN |
| S08 | S |  | info |  |
| S09 | S |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_001_SC_ALTERNATE_003, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_001_SC_MAIN_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_NFR_RELIA |
| S10 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_EDGE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_LocalData_UC_004_SC_EDGE_002, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_SW |
| S11 | S |  | info |  |
| S12 | S |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_EDGE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_006_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_007_SC_ALTERNATE_00 |
| S13 | S |  | COVERED | LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_001_SC_EXCEPTION_004, LD_SWE1_BillingEntitlement_SRS.md::LD_Quota_UC_002_SC_ALTERNATE_001, LD_SWE1_BillingEntitlement_SRS.md::LD_Quota_UC_002_SC_AL |
| S14 | S |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_002, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_003, LD_SW |
| BR-001 | BR |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_PersonalKeywords_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_PersonalKeywords_UC_001_SC_ALTERNATE_002, LD_SWE1_AppSettings_SRS.md::LD_PersonalKeywords_UC_001 |
| BR-002 | BR |  | COVERED | LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_ALTERNATE_001, LD_SWE1_LiveDirectorClock_SRS.md::LD_PanicButtons_UC_001_SC_MAIN_001, LD_SWE1_LiveDirectorClock_SRS.md::§6 LD_PanicButtons_UC |
| BR-003 | BR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_004_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_005_SC_EDGE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_007_SC_ALTERNATE_00 |
| BR-004 | BR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_005_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_ALTERNATE_003, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_M |
| BR-005 | BR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_Onboarding_UC_001_SC_MAIN_002, LD_SWE1_AccountPrivacy_SRS.md::§6 LD_Onboarding_UC_001_SC_MAIN_001, LD |
| BR-006 | BR |  | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::LD_ScrollFallback_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_ScrollFallback_UC_002_SC_MAIN_001, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_0 |
| BR-007 | BR |  | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_EXCEPTION_003, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_MAIN_001, LD_SWE1_LiveGuardian_SRS.md::LD_GuardianAlert_UC_002_SC_ALTERNATE_0 |
| BR-008 | BR |  | COVERED | LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_001_SC_ALTERNATE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictAdmin_UC_002_SC_ALTERNATE_001, LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_001_SC_ALTERNATE |
| NFR-PERF-001 | NFR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_ALTERNATE_002, LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_002_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_001_SC_ALTERN |
| NFR-PERF-002 | NFR |  | COVERED | LD_SWE1_LiveTeleprompter_SRS.md::LD_NFR_PERFORMANCE_002, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveTeleprompter_SRS.md::LD_Teleprompter_UC_001_SC_MAIN_001,  |
| NFR-PERF-003 | NFR |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_002_SC_ALTERNATE_003, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_002_SC_MAIN_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_NFR_PERFO |
| NFR-REL-001 | NFR |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveInterruption_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveSessionEnd_UC_001_SC_ALTERNATE_002, LD_SWE1_LiveSessionLifecycle_SRS.md::L |
| NFR-REL-002 | NFR |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveInterruption_UC_002_SC_ALTERNATE_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LiveInterruption_UC_002_SC_MAIN_001, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_N |
| NFR-BAT-001 | NFR |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_002_SC_ALTERNATE_004, LD_SWE1_AppSettings_SRS.md::LD_DisplaySettings_UC_002_SC_MAIN_003, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_NFR_RESOURCE_001, LD_ |
| NFR-THERM-001 | NFR |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_NFR_RESOURCE_002, LD_SWE1_LiveSessionLifecycle_SRS.md::§6 LD_NFR_RESOURCE_002 |
| NFR-OEM-001 | NFR |  | COVERED | LD_SWE1_LiveSessionLifecycle_SRS.md::LD_LivePrecheck_UC_001_SC_ALTERNATE_003, LD_SWE1_LiveSessionLifecycle_SRS.md::LD_NFR_RELIABILITY_003, LD_SWE1_LiveSessionLifecycle_SRS.md::§6 LD_LivePrecheck_UC_00 |
| NFR-ACC-001 | NFR |  | COVERED | LD_SWE1_TextMatcher_SRS.md::LD_NFR_PERFORMANCE_004, LD_SWE1_TextMatcher_SRS.md::§6 LD_NFR_PERFORMANCE_004 |
| NFR-SEC-001 | NFR |  | COVERED | LD_SWE1_ScriptAI_SRS.md::LD_NFR_SECURITY_001, LD_SWE1_ScriptAI_SRS.md::§6 LD_NFR_SECURITY_001 |
| NFR-SEC-002 | NFR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_NFR_SECURITY_002, LD_SWE1_AccountPrivacy_SRS.md::LD_UserDataSync_UC_001_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::§6 LD_NFR_SECURITY_002, LD_UserDataSync_UC_00 |
| NFR-SEC-003 | NFR |  | COVERED | LD_SWE1_BillingEntitlement_SRS.md::LD_PlayBilling_UC_002_SC_EXCEPTION_002, LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_001_SC_ALTERNATE_005, LD_SWE1_DictionarySync_SRS.md::LD_DictSync_UC_001_SC_EXCE |
| NFR-PRIV-001 | NFR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_AccountAuth_UC_003_SC_MAIN_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_ALTERNATE_001, LD_SWE1_AccountPrivacy_SRS.md::LD_ConsentPrivacy_UC_001_SC_A |
| NFR-PRIV-002 | NFR |  | COVERED | LD_SWE1_AccountPrivacy_SRS.md::LD_NFR_PRIVACY_002, LD_SWE1_AccountPrivacy_SRS.md::§6 LD_NFR_PRIVACY_002 |
| NFR-USE-001 | NFR |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_NFR_USABILITY_001, LD_SWE1_AppSettings_SRS.md::§6 LD_NFR_USABILITY_001 |
| NFR-A11Y-001 | NFR |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AlertFeedback_UC_001_SC_MAIN_001, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_001, LD_SWE1_AppSettings_SRS.md::LD_AppTheme_UC_001_SC_ALTERNATE_002, LD_SW |
| NFR-MAINT-001 | NFR |  | COVERED | LD_SWE1_AppSettings_SRS.md::LD_AppLanguage_UC_001_SC_EXCEPTION_001, LD_SWE1_AppSettings_SRS.md::LD_NFR_MAINTAINABILITY_001, LD_SWE1_AppSettings_SRS.md::LD_NFR_MAINTAINABILITY_241, LD_SWE1_AppSettings_ |
