# matcher — DD Review Report

- Date: 2026-12-24. Mode: dd. SDD hash (sau review): `a27af0f1c2c1cea723ea92c7cd3ea343766629ec5970c0bffad3ce5c39763386`. DIAGRAM_MODE: text.
- Lượt: delta PROP-03 (M1..M6) trên báo cáo trước (bản cũ được đổi tên, giữ trong `docs/REVIEW/`).
- Input: SDD 0.2; SAD TextMatcher v1.0.4; SRS TextMatcher v0.3; PROP03_BRIEF; shared_ports v1.3; QA Log SWE.3 matcher. Không có repo git.
- **Tính độc lập: đây là tự review** — cùng một agent viết SDD và review. Chưa có người hay agent thứ hai đọc lại.

## 1. Verdict

PASS. Findings: 0 Critical, 2 Major (1 FIXED, 1 CLOSED), 4 Minor (2 FIXED, 1 CLOSED, 1 ACCEPTED). Không còn finding mở. Coverage SWE.2 → SWE.3: 110 phần tử, 0 MISSING.

Validator trước review: `validate_phase_b.py` 0 FAIL / 0 WARN; `validate_phase_c.py` 0 FAIL / 37 WARN (gói không có đoạn `.domain`, do SAD đã đóng băng tên gói, A-001).

## 2. Findings

| ID | Severity | Category | Location | Evidence | Mô tả | Đề xuất | Trạng thái |
|---|---|---|---|---|---|---|---|
| RV-DD-001 | Minor | Consistency | §4 SEQ_..._Alt_AllowlistSkip_DD dòng 2.1.1 | Câu "bên mình không cam kết một trăm phần trăm" có 9 âm tiết, Note ghi 10 | Số âm tiết sai | Sửa thành 9 | FIXED |
| RV-DD-002 | Minor | Consistency | §1.3 mục Âm tiết | Định nghĩa nói tách theo khoảng trắng; CMP_MATCH_UT_002_MT_004 tách tại mọi ký tự không phải chữ / số và đọc số thành nhiều âm tiết | Định nghĩa lệch thiết kế | Viết lại định nghĩa | FIXED |
| RV-DD-003 | Major | SpecConflict | §4 SEQ ScriptAlign UC_001 Edge (EDGE_002, EDGE_004) | Lượt trước: SRS và SAD ghi score 0.0, run 0; BR-006 cho 0.7, run 1. Nay SRS v0.3 và SAD v1.0.4 ghi 0.7, run 1 | Mâu thuẫn đã hết | Đóng (PROP-03 M6) | CLOSED |
| RV-DD-004 | Minor | ReverseTrace | §3.1.3 ForbiddenIndex | Lượt trước: SAD §2.4.1 thiếu trie allowlist không dấu. SAD v1.0.4 đã có allowlistUnaccentedTrie | Đã khớp SAD | Đóng (PROP-03) | CLOSED |
| RV-DD-005 | Minor | SpecConflict | §3.1 và §3.2 khớp không dấu; SRS LD_TextNormalize_UC_001_SC_ALTERNATE_003 AC3 | AC3: "11" không bằng "mười mốt". Cụm từ 3 âm tiết trở lên chứa "11" vẫn khớp "mười mốt" qua khớp không dấu (BR-007) | Hai quy tắc chồng nhau ở một trường hợp không gây báo nhầm | Giữ BR-007; SWE.1 có thể ghi rõ AC3 nói về dạng có dấu | ACCEPTED (A-038) |
| RV-DD-006 | Major | Correctness | §3.2 mục Ranh giới số; CMP_MATCH_UT_002_MT_011, MT_012 | Lượt delta, so hit của bản trước và sau PROP-03: "giá 99 nghìn một trong những…" không còn khớp "giá 99 nghìn"; "top mười một trong những…" không khớp "top mười" | "một" sau bậc số bị đọc là chữ số tiếp theo, tạo bỏ sót mới | Sau bậc số, "một" chỉ nối trước bậc số, hết văn bản hoặc từ đệm; "một trong những / các" không nối sau mười, mươi | FIXED |

## 3. Coverage Matrix

### Matrix 1 — SWE.2 → SWE.3

| # | SWE.2 element | Loại | SWE.3 vị trí | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2.1 Matcher (CMP-MATCH) | MAIN component | §2.2, §3 | COVERED | — |
| 2 | §2.2.1 ScriptAligner (CMP-MATCH-ALIGN) | MAIN component | §2.2, §3 | COVERED | — |
| 3 | §2.2.1 EffectiveRulesResolver (CMP-MATCH-RULES) | MAIN component | §2.2, §3 | COVERED | — |
| 4 | §2.2.1 PhraseIndexBuilder (CMP-MATCH-IDX) | MAIN component | §2.2, §3 | COVERED | — |
| 5 | §2.2.1 TextNormalizer (CMP-MATCH-NORM) | MAIN component | §2.2, §3 | COVERED | — |
| 6 | §2.2.2 SessionRulesLoader (CMP-UI-SES-RULES) | RELATED component | §4: participant [ext] ở 13 sequence | COVERED | — |
| 7 | §2.2.2 GuardianEngine (CMP-LIVE-GUARD) | RELATED component | §4: participant [ext] ở 16 sequence | COVERED | — |
| 8 | §2.2.2 MandatoryPhraseTracker (CMP-LIVE-GRD-MAND) | RELATED component | §4: participant [ext] ở 3 sequence | COVERED | — |
| 9 | §2.2.2 ScriptScanner (CMP-LIVE-PRE-SCAN) | RELATED component | §4: participant [ext] ở 6 sequence | COVERED | — |
| 10 | §2.2.2 TeleprompterEngine (CMP-LIVE-TPR) | RELATED component | §4: participant [ext] ở 17 sequence | COVERED | — |
| 11 | §2.2.2 DictionaryStore (CMP-DICT) | RELATED component | §4: participant [ext] ở 15 sequence | COVERED | — |
| 12 | §2.2.2 EntitlementRepository (CMP-BILL-ENT) | RELATED component | §4: participant [ext] ở 15 sequence | COVERED | — |
| 13 | §2.2.2 PersonalKeywordStore (CMP-CORE-PKW) | RELATED component | §4: participant [ext] ở 15 sequence | COVERED | — |
| 14 | §2.2.2 AppStartGate (CMP-CORE-ASG) | RELATED component | §4: participant [ext] ở 15 sequence | COVERED | — |
| 15 | §2.1 R-05 SessionRulesLoader → EffectiveRulesResolver (EffectiveRulesResolver.resolve) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 16 | §2.1 R-10 GuardianEngine → EffectiveRulesResolver (EffectiveRulesResolver.resolve) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 17 | §2.1 R-11 GuardianEngine → Matcher (Matcher.findForbidden) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 18 | §2.1 R-12 MandatoryPhraseTracker → Matcher (Matcher.coverage) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 19 | §2.1 R-13 ScriptScanner → Matcher (Matcher.scanWritten) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 20 | §2.1 R-14 TeleprompterEngine → ScriptAligner (ScriptAligner.align) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 21 | §2.1 R-15 Matcher → PhraseIndexBuilder (PhraseIndexBuilder.build) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 22 | §2.1 R-16 Matcher → TextNormalizer (TextNormalizer.normalize) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 23 | §2.1 R-17 PhraseIndexBuilder → TextNormalizer (TextNormalizer.normalize) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 24 | §2.1 R-18 ScriptAligner → TextNormalizer (TextNormalizer.normalize) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 25 | §2.1 R-19 EffectiveRulesResolver → TextNormalizer (TextNormalizer.normalize) | Relationship | §2.1 bảng Relationships | COVERED | — |
| 26 | §2.4 #1 Matcher.buildIndex | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 27 | §2.4 #2 Matcher.findForbidden | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 28 | §2.4 #3 Matcher.scanWritten | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 29 | §2.4 #4 Matcher.coverage | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 30 | §2.4 #5 Matcher.indexStatus | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 31 | §2.4 #6 PhraseIndexBuilder.build | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 32 | §2.4 #7 TextNormalizer.normalize | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 33 | §2.4 #8 ScriptAligner.align | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 34 | §2.4 #9 ScriptAligner.step | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 35 | §2.4 #10 EffectiveRulesResolver.resolve | Interface (MAIN) | §3.x.6, §6.2 | COVERED | — |
| 36 | §2.4 #11 DictionaryStore.snapshot | Interface consumed by callers | §4 message của caller | COVERED | — |
| 37 | §2.4 #12 EntitlementRepository.current | Interface consumed by callers | §4 message của caller | COVERED | — |
| 38 | §2.4 #13 PersonalKeywordStore.current | Interface consumed by callers | §4 message của caller | COVERED | — |
| 39 | §2.4 #14 AppStartGate.await | Interface consumed by callers | §4 message của caller | COVERED | — |
| 40 | §3.1 LD_TextMatcher_INIT_SQ_001 (INIT) | Sequence | §4 đoạn mở đầu (không đăng ký gì; không phải scenario SRS) | COVERED | — |
| 41 | §3.1 LD_TextNormalize_UC_001_SQ_001 / LD_TextNormalize_UC_001_SC_MAIN_001 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Main_NormalizeAsrPartial_DD | COVERED | — |
| 42 | §3.1 LD_TextNormalize_UC_001_SQ_002 / LD_TextNormalize_UC_001_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Alt_KeepNumberForms_DD | COVERED | — |
| 43 | §3.1 LD_TextNormalize_UC_001_SQ_003 / LD_TextNormalize_UC_001_SC_ALTERNATE_002 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Alt_ComposeNfdInput_DD | COVERED | — |
| 44 | §3.1 LD_TextNormalize_UC_001_SQ_006 / LD_TextNormalize_UC_001_SC_ALTERNATE_003 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Alt_KeepBothReadings_DD | COVERED | — |
| 45 | §3.1 LD_TextNormalize_UC_001_SQ_004 / LD_TextNormalize_UC_001_SC_EDGE_001 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Edge_MapDAndKeepTones_DD | COVERED | — |
| 46 | §3.1 LD_TextNormalize_UC_001_SQ_005 / LD_TextNormalize_UC_001_SC_EDGE_002 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Edge_NoLetterNoDigit_DD | COVERED | — |
| 47 | §3.1 LD_TextNormalize_UC_001_SQ_007 / LD_TextNormalize_UC_001_SC_EDGE_003 | Scenario | §4 SEQ_LD_TextNormalize_UC_001_Edge_OneTonePosition_DD | COVERED | — |
| 48 | §3.1 LD_PhraseMatch_UC_001_SQ_001 / LD_PhraseMatch_UC_001_SC_MAIN_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Main_ExactAccentedHit_DD | COVERED | — |
| 49 | §3.1 LD_PhraseMatch_UC_001_SQ_002 / LD_PhraseMatch_UC_001_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_VariantHit_DD | COVERED | — |
| 50 | §3.1 LD_PhraseMatch_UC_001_SQ_003 / LD_PhraseMatch_UC_001_SC_ALTERNATE_002 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_UnaccentedHit_DD | COVERED | — |
| 51 | §3.1 LD_PhraseMatch_UC_001_SQ_004 / LD_PhraseMatch_UC_001_SC_ALTERNATE_003 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_FuzzyHit_DD | COVERED | — |
| 52 | §3.1 LD_PhraseMatch_UC_001_SQ_005 / LD_PhraseMatch_UC_001_SC_ALTERNATE_004 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_DigitTermFromWords_DD | COVERED | — |
| 53 | §3.1 LD_PhraseMatch_UC_001_SQ_006 / LD_PhraseMatch_UC_001_SC_ALTERNATE_005 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_AllowlistSkip_DD | COVERED | — |
| 54 | §3.1 LD_PhraseMatch_UC_001_SQ_007 / LD_PhraseMatch_UC_001_SC_ALTERNATE_006 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Alt_LocateInWrittenText_DD | COVERED | — |
| 55 | §3.1 LD_PhraseMatch_UC_001_SQ_008 / LD_PhraseMatch_UC_001_SC_EDGE_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Edge_OneSyllableExactOnly_DD | COVERED | — |
| 56 | §3.1 LD_PhraseMatch_UC_001_SQ_009 / LD_PhraseMatch_UC_001_SC_EDGE_002 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Edge_TwoSyllableNeedsAccents_DD | COVERED | — |
| 57 | §3.1 LD_PhraseMatch_UC_001_SQ_010 / LD_PhraseMatch_UC_001_SC_EDGE_003 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Edge_ShortTermNoFuzzy_DD | COVERED | — |
| 58 | §3.1 LD_PhraseMatch_UC_001_SQ_012 / LD_PhraseMatch_UC_001_SC_EDGE_004 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Edge_NeverCutANumber_DD | COVERED | — |
| 59 | §3.1 LD_PhraseMatch_UC_001_SQ_013 / LD_PhraseMatch_UC_001_SC_EDGE_005 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Edge_PercentNeverRelaxed_DD | COVERED | — |
| 60 | §3.1 LD_PhraseMatch_UC_001_SQ_011 / LD_PhraseMatch_UC_001_SC_EXCEPTION_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_001_Exc_IndexNotReady_DD | COVERED | — |
| 61 | §3.1 LD_PhraseMatch_UC_002_SQ_001 / LD_PhraseMatch_UC_002_SC_MAIN_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_002_Main_BuildSessionIndex_DD | COVERED | — |
| 62 | §3.1 LD_PhraseMatch_UC_002_SQ_002 / LD_PhraseMatch_UC_002_SC_EDGE_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_002_Edge_BuildEmptyIndex_DD | COVERED | — |
| 63 | §3.1 LD_PhraseMatch_UC_003_SQ_001 / LD_PhraseMatch_UC_003_SC_MAIN_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_003_Main_CoverageRatio_DD | COVERED | — |
| 64 | §3.1 LD_PhraseMatch_UC_003_SQ_002 / LD_PhraseMatch_UC_003_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_003_Alt_UnaccentedFullCoverage_DD | COVERED | — |
| 65 | §3.1 LD_PhraseMatch_UC_003_SQ_003 / LD_PhraseMatch_UC_003_SC_EDGE_001 | Scenario | §4 SEQ_LD_PhraseMatch_UC_003_Edge_RatioBelowThreshold_DD | COVERED | — |
| 66 | §3.1 LD_ScriptAlign_UC_001_SQ_001 / LD_ScriptAlign_UC_001_SC_MAIN_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Main_AccentedAdvance_DD | COVERED | — |
| 67 | §3.1 LD_ScriptAlign_UC_001_SQ_002 / LD_ScriptAlign_UC_001_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Alt_UnaccentedAdvance_DD | COVERED | — |
| 68 | §3.1 LD_ScriptAlign_UC_001_SQ_003 / LD_ScriptAlign_UC_001_SC_ALTERNATE_002 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Alt_SkipIntoNextSentence_DD | COVERED | — |
| 69 | §3.1 LD_ScriptAlign_UC_001_SQ_004 / LD_ScriptAlign_UC_001_SC_ALTERNATE_003 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Alt_OffScriptSpeech_DD | COVERED | — |
| 70 | §3.1 LD_ScriptAlign_UC_001_SQ_005 / LD_ScriptAlign_UC_001_SC_ALTERNATE_004 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Alt_SpokenNumberMatch_DD | COVERED | — |
| 71 | §3.1 LD_ScriptAlign_UC_001_SQ_006 / LD_ScriptAlign_UC_001_SC_EDGE_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_CompleteSentence_DD | COVERED | — |
| 72 | §3.1 LD_ScriptAlign_UC_001_SQ_007 / LD_ScriptAlign_UC_001_SC_EDGE_002 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_TwelveSyllableWindow_DD | COVERED | — |
| 73 | §3.1 LD_ScriptAlign_UC_001_SQ_008 / LD_ScriptAlign_UC_001_SC_EDGE_003 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_TwoSyllableRunRejected_DD | COVERED | — |
| 74 | §3.1 LD_ScriptAlign_UC_001_SQ_009 / LD_ScriptAlign_UC_001_SC_EDGE_004 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_NoBackwardMove_DD | COVERED | — |
| 75 | §3.1 LD_ScriptAlign_UC_001_SQ_010 / LD_ScriptAlign_UC_001_SC_EDGE_005 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_ExactlyThreeRun_DD | COVERED | — |
| 76 | §3.1 LD_ScriptAlign_UC_001_SQ_011 / LD_ScriptAlign_UC_001_SC_EDGE_006 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Edge_ScriptFinished_DD | COVERED | — |
| 77 | §3.1 LD_ScriptAlign_UC_001_SQ_012 / LD_ScriptAlign_UC_001_SC_EXCEPTION_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_001_Exc_NoScript_DD | COVERED | — |
| 78 | §3.1 LD_ScriptAlign_UC_002_SQ_001 / LD_ScriptAlign_UC_002_SC_MAIN_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_002_Main_StepBack_DD | COVERED | — |
| 79 | §3.1 LD_ScriptAlign_UC_002_SQ_002 / LD_ScriptAlign_UC_002_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_002_Alt_StepForward_DD | COVERED | — |
| 80 | §3.1 LD_ScriptAlign_UC_002_SQ_003 / LD_ScriptAlign_UC_002_SC_EDGE_001 | Scenario | §4 SEQ_LD_ScriptAlign_UC_002_Edge_BackFromFirstSentence_DD | COVERED | — |
| 81 | §3.1 LD_ScriptAlign_UC_002_SQ_004 / LD_ScriptAlign_UC_002_SC_EDGE_002 | Scenario | §4 SEQ_LD_ScriptAlign_UC_002_Edge_ForwardFromLastSentence_DD | COVERED | — |
| 82 | §3.1 LD_EffectiveRules_UC_001_SQ_001 / LD_EffectiveRules_UC_001_SC_MAIN_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Main_ResolveTikTokSales_DD | COVERED | — |
| 83 | §3.1 LD_EffectiveRules_UC_001_SQ_002 / LD_EffectiveRules_UC_001_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Alt_ExcludeSessionType_DD | COVERED | — |
| 84 | §3.1 LD_EffectiveRules_UC_001_SQ_003 / LD_EffectiveRules_UC_001_SC_ALTERNATE_002 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Alt_KeepAllCategories_DD | COVERED | — |
| 85 | §3.1 LD_EffectiveRules_UC_001_SQ_004 / LD_EffectiveRules_UC_001_SC_ALTERNATE_003 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Alt_HighestSeverityWins_DD | COVERED | — |
| 86 | §3.1 LD_EffectiveRules_UC_001_SQ_005 / LD_EffectiveRules_UC_001_SC_ALTERNATE_004 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Alt_NarrowForFreePlan_DD | COVERED | — |
| 87 | §3.1 LD_EffectiveRules_UC_001_SQ_006 / LD_EffectiveRules_UC_001_SC_EDGE_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Edge_PlatformKhac_DD | COVERED | — |
| 88 | §3.1 LD_EffectiveRules_UC_001_SQ_007 / LD_EffectiveRules_UC_001_SC_EDGE_002 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Edge_VersionBoundaries_DD | COVERED | — |
| 89 | §3.1 LD_EffectiveRules_UC_001_SQ_008 / LD_EffectiveRules_UC_001_SC_EDGE_003 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Edge_SmallerRowIdWins_DD | COVERED | — |
| 90 | §3.1 LD_EffectiveRules_UC_001_SQ_009 / LD_EffectiveRules_UC_001_SC_EXCEPTION_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_001_Exc_InvalidRowsExcluded_DD | COVERED | — |
| 91 | §3.1 LD_EffectiveRules_UC_002_SQ_001 / LD_EffectiveRules_UC_002_SC_MAIN_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_002_Main_MergeDefaultAndChosenLevel_DD | COVERED | — |
| 92 | §3.1 LD_EffectiveRules_UC_002_SQ_002 / LD_EffectiveRules_UC_002_SC_ALTERNATE_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_002_Alt_CollisionHigherLevelWins_DD | COVERED | — |
| 93 | §3.1 LD_EffectiveRules_UC_002_SQ_003 / LD_EffectiveRules_UC_002_SC_ALTERNATE_002 | Scenario | §4 SEQ_LD_EffectiveRules_UC_002_Alt_PersonalSourceLabel_DD | COVERED | — |
| 94 | §3.1 LD_EffectiveRules_UC_002_SQ_004 / LD_EffectiveRules_UC_002_SC_EDGE_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_002_Edge_NoPersonalKeyword_DD | COVERED | — |
| 95 | §3.1 LD_EffectiveRules_UC_002_SQ_005 / LD_EffectiveRules_UC_002_SC_EXCEPTION_001 | Scenario | §4 SEQ_LD_EffectiveRules_UC_002_Exc_InvalidKeywordsExcluded_DD | COVERED | — |
| 96 | §3.2 Index not ready | Software mode | §1.2, §3.1.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 97 | §3.2 Index ready | Software mode | §1.2, §3.1.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 98 | §3.2 Index released | Software mode | §1.2, §3.1.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 99 | §3.2 Script tracking | Software mode | §1.2, §3.4.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 100 | §3.2 Script finished | Software mode | §1.2, §3.4.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 101 | §3.2 No script | Software mode | §1.2, §3.4.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 102 | §3.2 Plan FREE | Software mode | §1.2, §3.5.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 103 | §3.2 Plan not FREE (PRO_MONTH, PRO_YEAR) | Software mode | §1.2, §3.5.2 (dữ liệu do bên gọi giữ; không có T-STM) | COVERED | — |
| 104 | §3.3 Matcher (`AppDispatchers.matcher`) | Thread | §3.x.6 Pre-conditions, §4 Note | COVERED | — |
| 105 | §3.3 Teleprompter actor (`Dispatchers.Default`) | Thread | §3.x.6 Pre-conditions, §4 Note | COVERED | — |
| 106 | §3.3 Default (`AppDispatchers.default`) | Thread | §3.x.6 Pre-conditions, §4 Note | COVERED | — |
| 107 | §3.4 #1 50 ms mỗi lần gọi (p95) | Resource budget | §1.2, §3.x.6 | COVERED | — |
| 108 | §3.4 #2 chỉ mục sẵn sàng trong 1 s | Resource budget | §1.2, §3.x.6 | COVERED | — |
| 109 | §3.4 #3 10 MB cho 1.500 luật | Resource budget | §1.2, §3.x.6 | COVERED | — |
| 110 | §3.4 #4 không dùng đĩa, mạng | Resource budget | §1.2, §3.x.6 | COVERED | — |

### Matrix 2 — SWE.3 → nguồn

Diện a: trace được về SWE.2 / SWE.1. Diện b: quyết định thiết kế của SWE.3 phục vụ phần tử diện a.

| # | SWE.3 element | Diện | Nguồn | Kết quả | Finding |
|---|---|---|---|---|---|
| 1 | §2.2 CMP_MATCH_UT_001 Matcher | a | SAD §2.2.1 CMP-MATCH; SRS LD_PhraseMatch_UC_001, LD_PhraseMatch_UC_002, LD_PhraseMatch_UC_003 | OK | — |
| 2 | §2.2 CMP_MATCH_UT_002 TextNormalizer | a | SAD §2.2.1 CMP-MATCH-NORM; SRS LD_TextNormalize_UC_001 | OK | — |
| 3 | §2.2 CMP_MATCH_UT_003 PhraseIndexBuilder | a | SAD §2.2.1 CMP-MATCH-IDX; SRS LD_PhraseMatch_UC_002 | OK | — |
| 4 | §2.2 CMP_MATCH_UT_004 ScriptAligner | a | SAD §2.2.1 CMP-MATCH-ALIGN; SRS LD_ScriptAlign_UC_001, LD_ScriptAlign_UC_002 | OK | — |
| 5 | §2.2 CMP_MATCH_UT_005 EffectiveRulesResolver | a | SAD §2.2.1 CMP-MATCH-RULES; SRS LD_EffectiveRules_UC_001, LD_EffectiveRules_UC_002 | OK | — |
| 6 | CMP_MATCH_UT_001_MT_001 Matcher.buildIndex | a | SAD §2.4 | OK | — |
| 7 | CMP_MATCH_UT_001_MT_002 Matcher.findForbidden | a | SAD §2.4 | OK | — |
| 8 | CMP_MATCH_UT_001_MT_003 Matcher.scanWritten | a | SAD §2.4 | OK | — |
| 9 | CMP_MATCH_UT_001_MT_004 Matcher.coverage | a | SAD §2.4 | OK | — |
| 10 | CMP_MATCH_UT_001_MT_005 Matcher.indexStatus | a | SAD §2.4 | OK | — |
| 11 | CMP_MATCH_UT_001_MT_006 Matcher.search | b | A-F05-207, BR-007 | OK | — |
| 12 | CMP_MATCH_UT_001_MT_007 Matcher.findCandidates | b | BR-006 bước 4 | OK | — |
| 13 | CMP_MATCH_UT_001_MT_008 Matcher.walk | b | BR-006 bước 4 | OK | — |
| 14 | CMP_MATCH_UT_001_MT_009 Matcher.walkFuzzy | b | BR-007, A-007 | OK | — |
| 15 | CMP_MATCH_UT_001_MT_010 Matcher.merge | b | A-F05-207, A-008 | OK | — |
| 16 | CMP_MATCH_UT_001_MT_011 Matcher.contextSpans | b | BR-007, A-009 | OK | — |
| 17 | CMP_MATCH_UT_001_MT_012 Matcher.countInOrder | b | A-010 | OK | — |
| 18 | CMP_MATCH_UT_002_MT_001 TextNormalizer.normalize | a | SAD §2.4 | OK | — |
| 19 | CMP_MATCH_UT_002_MT_002 TextNormalizer.nfc | b | A-F05-202 | OK | — |
| 20 | CMP_MATCH_UT_002_MT_003 TextNormalizer.nfd | b | A-F05-202 | OK | — |
| 21 | CMP_MATCH_UT_002_MT_004 TextNormalizer.scanTokens | b | BR-006 bước 2, A-005 | OK | — |
| 22 | CMP_MATCH_UT_002_MT_005 TextNormalizer.numberDigits | b | A-005 | OK | — |
| 23 | CMP_MATCH_UT_002_MT_006 TextNormalizer.readNumber | b | A-004 | OK | — |
| 24 | CMP_MATCH_UT_002_MT_007 TextNormalizer.readHundreds | b | A-004 | OK | — |
| 25 | CMP_MATCH_UT_002_MT_008 TextNormalizer.unaccent | b | BR-006 bước 2 | OK | — |
| 26 | CMP_MATCH_UT_002_MT_009 TextNormalizer.placeTone | b | PROP-03/M5, A-030 | OK | — |
| 27 | CMP_MATCH_UT_002_MT_010 TextNormalizer.sameNumber | b | PROP-03/M1, A-F05-212, A-026, A-028 | OK | — |
| 28 | CMP_MATCH_UT_002_MT_011 TextNormalizer.joinsWords | b | PROP-03/M1, A-026 | OK | — |
| 29 | CMP_MATCH_UT_002_MT_012 TextNormalizer.shortFormAfterScale | b | PROP-03/M1, A-026 | OK | — |
| 30 | CMP_MATCH_UT_002_MT_013 TextNormalizer.isScale | b | PROP-03/M1, A-026 | OK | — |
| 31 | CMP_MATCH_UT_002_MT_014 TextNormalizer.readings | b | PROP-03/M3, A-F05-213, A-025 | OK | — |
| 32 | CMP_MATCH_UT_002_MT_015 TextNormalizer.shapeOf | b | PROP-03/M1, A-F05-212, A-027 | OK | — |
| 33 | CMP_MATCH_UT_002_MT_016 TextNormalizer.fitsNumbers | b | PROP-03/M1, A-F05-212, A-027 | OK | — |
| 34 | CMP_MATCH_UT_002_MT_017 TextNormalizer.cutsAfterTens | b | PROP-03/M1, A-027 | OK | — |
| 35 | CMP_MATCH_UT_002_MT_018 TextNormalizer.isNumberOrPercent | b | PROP-03/M2, A-029 | OK | — |
| 36 | CMP_MATCH_UT_003_MT_001 PhraseIndexBuilder.build | a | SAD §2.4 | OK | — |
| 37 | CMP_MATCH_UT_003_MT_002 PhraseIndexBuilder.insert | b | BR-006 bước 4 | OK | — |
| 38 | CMP_MATCH_UT_003_MT_003 PhraseIndexBuilder.freeze | b | SAD §2.2.1.3 (chỉ mục bất biến) | OK | — |
| 39 | CMP_MATCH_UT_004_MT_001 ScriptAligner.align | a | SAD §2.4 | OK | — |
| 40 | CMP_MATCH_UT_004_MT_002 ScriptAligner.step | a | SAD §2.4 | OK | — |
| 41 | CMP_MATCH_UT_004_MT_003 ScriptAligner.syllablesOf | b | BR-006 bước 3 | OK | — |
| 42 | CMP_MATCH_UT_004_MT_004 ScriptAligner.bestAlignment | b | BR-006 bước 3, A-011 | OK | — |
| 43 | CMP_MATCH_UT_004_MT_005 ScriptAligner.pairScore | b | BR-006 bước 3, A-F05-121 | OK | — |
| 44 | CMP_MATCH_UT_004_MT_006 ScriptAligner.advance | b | A-013 | OK | — |
| 45 | CMP_MATCH_UT_004_MT_007 ScriptAligner.firstSpoken | b | A-015 | OK | — |
| 46 | CMP_MATCH_UT_005_MT_001 EffectiveRulesResolver.resolve | a | SAD §2.4 | OK | — |
| 47 | CMP_MATCH_UT_005_MT_002 EffectiveRulesResolver.keyOf | b | BR-001 | OK | — |
| 48 | CMP_MATCH_UT_005_MT_003 EffectiveRulesResolver.isValidRow | b | SRS EffectiveRules EXCEPTION, A-016 | OK | — |
| 49 | CMP_MATCH_UT_005_MT_004 EffectiveRulesResolver.appliesTo | b | BR-001 | OK | — |
| 50 | CMP_MATCH_UT_005_MT_005 EffectiveRulesResolver.dedupe | b | BR-001, A-017 | OK | — |
| 51 | CMP_MATCH_UT_005_MT_006 EffectiveRulesResolver.mergePersonal | b | SRS EffectiveRules UC_002, A-018 | OK | — |
| 52 | CMP_MATCH_UT_005_MT_008 EffectiveRulesResolver.rowFor | b | PROP-03/M4, A-F05-214, A-031 | OK | — |
| 53 | CMP_MATCH_UT_005_MT_009 EffectiveRulesResolver.personalEntry | b | PROP-03/M4, A-F05-214, A-031 | OK | — |
| 54 | CMP_MATCH_UT_005_MT_007 EffectiveRulesResolver.mandatoryFor | b | FR-LIVE-007, A-F05-132 | OK | — |
| 55 | CMP_MATCH_UT_005_MT_010 EffectiveRulesResolver.sayings | b | PROP-03/M4, A-031 | OK | — |
| 56 | §2.3 RuleEntry | a | SAD §2.4.1 / §3 | OK | — |
| 57 | §2.3 AllowRule | a | SAD §2.4.1 / §3 | OK | — |
| 58 | §2.3 MandatoryRule | a | SAD §2.4.1 / §3 | OK | — |
| 59 | §2.3 DictionarySnapshot | a | SAD §2.4.1 / §3 | OK | — |
| 60 | §2.3 PersonalKeyword | a | SAD §2.4.1 / §3 | OK | — |
| 61 | §2.3 RulesQuery | a | SAD §2.4.1 / §3 | OK | — |
| 62 | §2.3 EffectiveRules | a | SAD §2.4.1 / §3 | OK | — |
| 63 | §2.3 MatchHit | a | SAD §2.4.1 / §3 | OK | — |
| 64 | §2.3 CoverageResult | a | SAD §2.4.1 / §3 | OK | — |
| 65 | §2.3 ForbiddenIndex | a | SAD §2.4.1 / §3 | OK | — |
| 66 | §2.3 TrieNode | b | Kiểu nội bộ của chỉ mục (§3.3.3), phục vụ CMP_MATCH_UT_003 | OK | — |
| 67 | §2.3 TermRef | b | Kiểu nội bộ của chỉ mục (§3.3.3), phục vụ CMP_MATCH_UT_003 | OK | — |
| 68 | §2.3 NumberShape | b | Kiểu nội bộ của chỉ mục (§3.3.3), phục vụ CMP_MATCH_UT_003 | OK | — |
| 69 | §2.3 NormalizedText | a | SAD §2.4.1 / §3 | OK | — |
| 70 | §2.3 Syllable | a | SAD §2.4.1 / §3 | OK | — |
| 71 | §2.3 NormToken | a | SAD §2.4.1 / §3 | OK | — |
| 72 | §2.3 SentenceUnit | a | SAD §2.4.1 / §3 | OK | — |
| 73 | §2.3 AlignCursor | a | SAD §2.4.1 / §3 | OK | — |
| 74 | §2.3 AlignRequest | a | SAD §2.4.1 / §3 | OK | — |
| 75 | §2.3 AlignResult | a | SAD §2.4.1 / §3 | OK | — |
| 76 | §2.3 Platform | a | SAD §2.4.1 / §3 | OK | — |
| 77 | §2.3 SessionType | a | SAD §2.4.1 / §3 | OK | — |
| 78 | §2.3 Plan | a | SAD §2.4.1 / §3 | OK | — |
| 79 | §2.3 SourceLabel | a | SAD §2.4.1 / §3 | OK | — |
| 80 | §2.3 MatchMode | a | SAD §2.4.1 / §3 | OK | — |
| 81 | §2.3 MatchBasis | a | SAD §2.4.1 / §3 | OK | — |
| 82 | §2.3 MandatoryTrigger | a | SAD §2.4.1 / §3 | OK | — |
| 83 | §2.3 IndexStatus | a | SAD §2.4.1 / §3 | OK | — |
| 84 | §2.3 AlignStatus | a | SAD §2.4.1 / §3 | OK | — |
| 85 | §2.3 MoveSource | a | SAD §2.4.1 / §3 | OK | — |
| 86 | §2.3 StepDirection | a | SAD §2.4.1 / §3 | OK | — |
| 87 | §2.3 MatcherLimits | a | SAD §2.4.1 / §3 | OK | — |
| 88 | §5 SIG_Matcher_001 text | a | SAD §2.4 #2, #3, #4, #7 | OK | — |
| 89 | §5 SIG_Matcher_002 effective_rules | a | SAD §2.4.1 EffectiveRules | OK | — |
| 90 | §5 SIG_Matcher_003 rule_index | a | SAD §2.4.1 ForbiddenIndex | OK | — |
| 91 | §5 SIG_Matcher_004 match_hits | a | SAD §2.4.1 MatchHit | OK | — |
| 92 | §5 SIG_Matcher_005 mandatory_phrase | a | SAD §2.4.1 MandatoryRule | OK | — |
| 93 | §5 SIG_Matcher_006 coverage_result | a | SAD §2.4.1 CoverageResult | OK | — |
| 94 | §5 SIG_Matcher_007 severity | a | FR-LIVE-006; SAD §2.4.1 RuleEntry | OK | — |
| 95 | §5 SIG_Matcher_008 replacement | a | SAD §2.4.1 RuleEntry | OK | — |
| 96 | §5 SIG_Matcher_009 index_status | a | SAD §2.4.1 IndexStatus | OK | — |
| 97 | §5 SIG_Matcher_010 align_request | a | SAD §2.4.1 AlignRequest | OK | — |
| 98 | §5 SIG_Matcher_011 align_result | a | SAD §2.4.1 AlignResult | OK | — |
| 99 | §5 SIG_Matcher_012 cursor | a | SAD §2.4.1 AlignCursor | OK | — |
| 100 | §5 SIG_Matcher_013 step_direction | a | SAD §2.4.1 StepDirection | OK | — |
| 101 | §5 SIG_Matcher_014 sentences | a | SAD §2.4.1 SentenceUnit | OK | — |
| 102 | §5 SIG_Matcher_015 rules_query | a | SAD §2.4.1 RulesQuery | OK | — |
| 103 | §5 SIG_Matcher_016 dictionary_snapshot | a | SAD §2.4.1 DictionarySnapshot | OK | — |
| 104 | §5 SIG_Matcher_017 personal_keywords | a | SAD §2.4.1 PersonalKeyword | OK | — |
| 105 | §5 SIG_Matcher_018 normalized_text | a | SAD §2.4.1 NormalizedText | OK | — |
| 106 | §5 SIG_Matcher_019 coverage_ratio | a | SAD §2.4.1 CoverageResult; FR-LIVE-007 | OK | — |
| 107 | §4 participant AppStartGate[ext] | a | SAD §2.2.2 | OK | — |
| 108 | §4 participant DictionaryStore[ext] | a | SAD §2.2.2 | OK | — |
| 109 | §4 participant EntitlementRepository[ext] | a | SAD §2.2.2 | OK | — |
| 110 | §4 participant GuardianEngine[ext] | a | SAD §2.2.2 | OK | — |
| 111 | §4 participant MandatoryPhraseTracker[ext] | a | SAD §2.2.2 | OK | — |
| 112 | §4 participant PersonalKeywordStore[ext] | a | SAD §2.2.2 | OK | — |
| 113 | §4 participant ScriptScanner[ext] | a | SAD §2.2.2 | OK | — |
| 114 | §4 participant SessionRulesLoader[ext] | a | SAD §2.2.2 | OK | — |
| 115 | §4 participant System[ext] | a | Tác nhân kích hoạt của SAD §3.1 | OK | — |
| 116 | §4 participant TeleprompterEngine[ext] | a | SAD §2.2.2 | OK | — |

### Matrix 3 — Hành vi UI → SWE.3

Module `matcher` không có màn hình, ViewModel hay UiState. Các hành vi dưới đây do module khác hiển thị.

| # | Screen + Item | Nguồn | Hành động / hiển thị | SWE.3 vị trí | Kết quả | Finding |
|---|---|---|---|---|---|---|
| 1 | S10 chạm nửa trên / phím previous | LD_ScriptAlign_UC_002_SC_MAIN_001, FR-LIVE-004, FR-LIVE-012 | Lùi một câu | §4 ...UC_002 Main: TeleprompterEngine → ScriptAligner.step(BACK) | OUT-OF-SCOPE (matcher không có UI) | — |
| 2 | S10 chạm nửa dưới / phím next | LD_ScriptAlign_UC_002_SC_ALTERNATE_001 | Tiến một câu | §4 ...UC_002 Alt: step(FORWARD) | OUT-OF-SCOPE (matcher không có UI) | — |
| 3 | S10 cảnh báo cụm cấm | LD_PhraseMatch_UC_001 (hiển thị thuộc F08) | Báo hit, mức, cách nói thay thế | §4 ...PhraseMatch_UC_001: chỉ trả List<MatchHit> | OUT-OF-SCOPE (matcher không có UI) | — |
| 4 | S10 nhãn "từ do bạn thêm" | LD_EffectiveRules_UC_002_SC_ALTERNATE_002 (hiển thị thuộc F04, F08) | Nguồn PERSONAL | §4 ...UC_002 Alt: MatchHit.source | OUT-OF-SCOPE (matcher không có UI) | — |
| 5 | S09 "index not ready" | LD_PhraseMatch_UC_001_SC_EXCEPTION_001 (hiển thị thuộc F04) | Trạng thái chỉ mục | §4 ...Exc_IndexNotReady: ScriptScanner đọc indexStatus | OUT-OF-SCOPE (matcher không có UI) | — |

## 4. Quyết định BASELINE_ALIGN

`PHASE_BASELINE_ALIGN = SKIPPED` (A-020): không có code có trước thiết kế. Lượt PROP-03 sửa thiết kế và code cùng nhau.

## 5. MANUAL handover

- Khác biệt cố ý so với SAD v1.0.4 (đối chiếu sau review, không đổi SDD): QA Log A-040.
- Q-001 đến Q-006 đã đóng bằng PROP-03. Còn Q-007, Q-008 trong QA Log chờ chủ dự án.
- Một người khác (hoặc agent review riêng) đọc lại SDD, vì đây là tự review.
- LD_NFR_PERFORMANCE_004 (recall / precision trên 200 câu ghi âm) không kiểm được ở review thiết kế.
