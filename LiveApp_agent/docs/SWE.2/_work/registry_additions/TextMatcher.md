# Registry additions — F05 TextMatcher (TAG MAT)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-SES-RULES | SessionRulesLoader | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.setup.domain | F02 / F05 (caller of `EffectiveRulesResolver.resolve`) | Not a new component: defined by F02 in `registry_additions/SessionSetup.md`. Repeated only so that `check_sad` resolves the ID of this SAD (real caller of `resolve`, A-F05-204); F02 owns it. It replaces the row `CMP-UI-SETUPVM` that F05 added before. |
| CMP-LIVE-GRD-MAND | MandatoryPhraseTracker | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.guardian | F08 / F05 (caller of `Matcher.coverage`) | Not a new component: defined by F08 in `registry_additions/LiveGuardian.md`. Repeated only so that `check_sad` resolves the ID of this SAD; F08 owns it. |
| CMP-LIVE-PRE-SCAN | ScriptScanner | live-engine | Domain | Kotlin component (pure) | app.livedirector.live.precheck | F04 / F05 (caller of `Matcher.scanWritten`, `Matcher.indexStatus`) | Not a new component: defined by F04 in `registry_additions/PreCheck.md`. Repeated only so that `check_sad` resolves the ID of this SAD; F04 owns it. |
