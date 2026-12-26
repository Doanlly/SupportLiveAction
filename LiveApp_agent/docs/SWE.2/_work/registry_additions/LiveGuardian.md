# Registry additions — F08 LiveGuardian (TAG GRD)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-LIVE-GRD-MAND | MandatoryPhraseTracker | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.guardian | F08 / - | Keeps the state of each mandatory phrase (last recognition, open reminder) and decides remind, said and missed; split from GuardianEngine so the 15-minute and 80 % rules are testable without the hot path (A-F08-124). |
| CMP-LIVE-GRD-TLOG | GuardianTechLog | live-engine | Data | File logger (app-private directory) | app.livedirector.live.log | F08 / - | Technical log entry (kept 30 days) required when a violation event cannot be stored (SRS UC_001 EXCEPTION_003, 5.4.4). |
| CMP-CORE-GRD-DAO | GuardianEventDao | core | Data | Room DAO | app.livedirector.core.violation | F08 / - | Room access to `violation_events` and `mandatory_events`; separates persistence from ViolationRepository (row stamps, retention). |
| CMP-UI-STG-LIVESTD | LiveDisplayStandards | ui | Domain | Kotlin object (pure) | app.livedirector.ui.settings.domain | F14 / F08 (AlertOverlay), F10 | Not a new row: defined by F14 in `registry_additions/AppSettings.md`. Repeated only so that `check_sad` resolves the ID in this SAD; F08 calls `LiveDisplayStandards.flashSchedule` for the flash timing of the border (A-F08-208). The coordinator keeps one row. |
