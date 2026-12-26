# Registry additions — F06 TimelinePlanner (TAG TML)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-TIMELINE | TimelineScreen | ui | UI | Compose Screen | app.livedirector.ui.timeline | F06 / - | Screen S08 is listed only in registry section 4 (screen map), not in the component table, so `check_sad` cannot resolve its ID. |
| CMP-UI-TIMELINEVM | TimelineViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.timeline | F06 / - | ViewModel of S08, same reason as CMP-UI-TIMELINE. Consumer of SP-11 `TimelineRepository.observe` and of `SessionRepository.observePhase`. |
| CMP-UI-TML-EDIT | TimelineEditor | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.timeline.domain | F06 / - | Validation and persistence orchestration of one milestone (UC_001). Lives in module `ui` because `core` cannot reach `dict-store` or the `matcher` rules (see A-F06-102). |
| CMP-UI-TML-FRAME | TemplateFramePlanner | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.timeline.domain | F06 / - | Computes the template frame (UC_002) and the default TPBVSK repeat milestone; needs `DictionaryStore` and `EffectiveRulesResolver`, so it cannot live in `core`. |
| CMP-UI-TML-REPEAT | RepeatMilestoneService | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.timeline.domain | F06 / - | Default and validation of the repeat milestone (UC_003); needs the dictionary phrase, same module reason as CMP-UI-TML-FRAME. |
| CMP-CORE-TML-DAO | TimelineDao | core | Data | Room DAO | app.livedirector.core.timeline | F06 / - | Room access to table `timeline_items`; separates persistence from `TimelineRepository` (stamping of owner, time, dirty flag). |
| CMP-UI-SES-DUP | SessionDuplicator | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.setup.domain | F02 / F06 (calls `TimelineRepository.copyItems`) | Not a new component: defined by F02 in `registry_additions/SessionSetup.md`. Repeated only so that `check_sad` resolves the ID of this SAD; F06 lists it as RELATED because it is the real caller of `copyItems` (A-F06-147). |
| CMP-UI-PRECHECK | PreCheckPanel | ui | UI | Compose Composable | app.livedirector.ui.precheck | F04 / F06 (TimelineScreen calls `renderGateDialog`) | Not a new component: defined by F04 in `registry_additions/PreCheck.md`. Repeated only so that `check_sad` resolves the ID of this SAD; F06 lists it as RELATED because S08 hosts its confirmation dialog (A-SP-43, A-F06-148). |

## Notes for the coordinator (not registry rows)

- `CMP-UI-PRELIVEVM` (PreLiveViewModel, F10) is resolved by the screen map of `component_registry.md` section 4 and `CMP-UI-NAV` (AppNavHost) by the component table; F06 lists both as RELATED (A-SP-28) and defines neither.
- `shared_ports.md` SP-11 (v1.2) names `SessionDuplicator` as the caller of `TimelineRepository.copyItems`, which matches the F06 SAD (A-F06-147); nothing to change.
- Closed by A-SP-43 and A-SP-63 (A-F06-148, A-F06-200, Q-if-F06-03): while `PreLiveUiState.gateDialog` is set, S08 hosts the confirmation dialog of F04 (`PreCheckPanel.renderGateDialog`, SP-27) and sends `GateDialogResult` to F10; `CMP-UI-PRECHECK` is defined by F04 and only repeated here.
- `CMP-CORE-ASG` (AppStartGate, A-SP-51) is in `component_registry.md`; F06 lists it as RELATED and defines nothing (A-F06-201).
