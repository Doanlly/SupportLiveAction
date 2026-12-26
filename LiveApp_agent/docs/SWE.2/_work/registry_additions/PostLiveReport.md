# Registry additions — F11 PostLiveReport (TAG RPT)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-REPORT | ReportScreen | ui | UI | Compose Screen | app.livedirector.ui.report | F11 / AppNavHost | Screen S11 (route `report`); the registry has the screen only in its screen map, without a component row. |
| CMP-UI-REPORTVM | ReportViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.report | F11 / ReportScreen | ViewModel of S11 (A-SP-21); the registry has the screen only in its screen map. |
| CMP-UI-RPT-VIEW | ReportViewBuilder | ui | Domain | Kotlin use case (no Android dependency) | app.livedirector.ui.report.domain | F11 / ReportViewModel | Builds the display model of one report (stored replacements, labels, formatted figures, 12-month rule); a display use case of the screen, so it lives in `ui` (A-SP-24). It makes no dictionary call (A-SP-49, A-F11-201). |
| CMP-UI-RPT-TREND | TrendBuilder | ui | Domain | Kotlin use case (pure, no Android dependency) | app.livedirector.ui.report.domain | F11 / ReportViewModel | Builds the history list and the violations-per-hour trend with the 12-month rule; the registry has no component for the trend. |
| CMP-CORE-RPT-CALC | ReportCalculator | core | Domain | Kotlin component (pure, no Android dependency) | app.livedirector.core.report | F11 / ReportRepository | Pure figures of the report (violation figures, Execution Rate, block and mandatory-sentence coverage); split from ReportRepository so each rule is testable. |
| CMP-CORE-RPT-DAO | ReportDao | core | Data | Room DAO | app.livedirector.core.report | F11 / ReportRepository | Room access to the table `session_reports` (the report snapshot per session); separates persistence from ReportRepository. |
| CMP-CORE-CLK-RES | MilestoneResultRepository | core | Data | Repository (Room) | app.livedirector.core.clock | F09 / F11 (ReportRepository calls `resultsFor`) | Not a new component: defined by F09 in `registry_additions/LiveDirectorClock.md`. Repeated only so that `check_sad` resolves the ID of this SAD. It replaces the port `MilestoneResultSource` (`CMP-CORE-RPT-MRS`) that this file defined before: F11 calls the F09 class directly (A-SP-35, A-F11-131). |
