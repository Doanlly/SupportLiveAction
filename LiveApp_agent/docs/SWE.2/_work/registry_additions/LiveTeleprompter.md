# Registry additions — F07 LiveTeleprompter (TAG TPR)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-LIVE-TPR-PLAN | SentencePlanner | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.teleprompter | F07 / - | Splits the script blocks into sentences of at most 200 characters and counts their words for ScriptAligner, the pane and the fixed pace; the source gives blocks, not sentences (A-F07-104). |
| CMP-LIVE-TPR-SPM | SmartPauseMonitor | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.teleprompter | F07 / - | Holds the 3-second window of the Smart Pause so that the rule is testable without the engine loop (A-F07-105). |
| CMP-LIVE-TPR-PACE | FixedPaceScroller | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.teleprompter | F07 / - | Timer of the fixed-pace scroll (words x 60 / pace, pause with remaining time, pace change) split from TeleprompterEngine to keep the engine within three responsibilities (A-F07-106). |
| CMP-LIVE-TPR-ERR | AsrErrorWindow | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.teleprompter | F07 / - | Counts the ASR errors of the last 60 seconds for the fallback proposal (A-F07-107). |
