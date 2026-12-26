# Registry additions — F14 AppSettings (TAG STG)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-SETTINGS | SettingsScreen | ui | UI | Compose Screen | app.livedirector.ui.settings | F14 / - | Screen S12 is listed only in registry section 4 (screen map), not in the component table, so `check_sad` cannot resolve its ID. The sections of F01 are hosted in slots (see CMP-UI-STG-ACCSLOT). |
| CMP-UI-SETTINGSVM | SettingsViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.settings | F14 / - | ViewModel of S12, same reason as CMP-UI-SETTINGS. Consumer of SP-15 (`display`, `feedback`, `theme`, `locale`, `update`, `current`, `pulse`, `isAvailable`, `playTing`, `openUrl`, `composeEmail`), SP-13, SP-14 and SP-18. |
| CMP-UI-STG-THEME | AppThemeHost | ui | UI | Compose theme host | app.livedirector.ui.theme | F14 / F10 (S10, S14), Core (AppNavHost) | Root theme composables of the app: `AppTheme` for the 12 themed screens and `PureBlackTheme` for S10 and S14 (UC AppTheme_001, DisplaySettings_003). No registry row covers the theme host. |
| CMP-UI-STG-APPEARVM | AppearanceViewModel | ui | Presentation | Hilt ViewModel (activity scoped) | app.livedirector.ui.theme | F14 / - | Resolves the theme, palette and language of the whole app from the stored settings and the system facts. The registry lists AppNavHost as consumer of `theme()` and `locale()`, but a ViewModel is the right place for this logic. |
| CMP-UI-STG-WINCTRL | LiveWindowController | ui | Presentation | Activity-scoped controller | app.livedirector.ui.settings.window | F14 / - | Applies the Live orientation lock and the Live brightness while the session is live and restores them afterwards (UC DisplaySettings_002). |
| CMP-UI-STG-SECTIONS | SettingsSectionPlanner | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.settings.domain | F14 / - | Fixed order and release filter of the 8 S12 sections (UC DisplaySettings_005); pure, so it lives in the Domain of module `ui` (A-SP-24). |
| CMP-UI-STG-PALETTE | PalettePolicy | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.settings.domain | F14 / - | Palette catalog, WCAG contrast check and default fallback (UC AppTheme_002). |
| CMP-UI-STG-KWEDIT | PersonalKeywordEditor | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.settings.domain | F14 / - | Validation (empty, 50 characters, duplicate, cap 100) and orchestration of the personal keyword writes (UC PersonalKeywords_001); used only by S12. |
| CMP-UI-STG-LIVESTD | LiveDisplayStandards | ui | Domain | Kotlin object (pure) | app.livedirector.ui.settings.domain | F14 (AppearanceViewModel) / F08 (GuardianPresenter), F07 (TeleprompterPresenter) | Pure Black tokens and the app-wide flash limit (UC DisplaySettings_003); pure data and functions, no Android type. |
| CMP-UI-STG-APPINFO | AppInfoProvider | ui | Data | Adapter (PackageManager, raw resources) | app.livedirector.ui.settings.platform | F14 / - | App version, Android version, device model, the 3 configured links and the packaged licence list (UC AboutSupport_001, 002). |
| CMP-UI-STG-APPEARADAPT | AppearanceAdapter | ui | Data | Adapter (SystemTheme, AppCompatDelegate) | app.livedirector.ui.settings.platform | F14 / - | Keeps the Android appearance services (night mode, wallpaper colors, per-app language) behind one adapter so the Domain stays pure. |
| CMP-UI-STG-WINADAPT | LiveWindowAdapter | ui | Data | Adapter (Activity, Window) | app.livedirector.ui.settings.platform | F14 / - | Sets the orientation and the window brightness and keeps the previous brightness; keeps `android.view` out of the controller. |
| CMP-CORE-STG-PKWDAO | PersonalKeywordDao | core | Data | Room DAO | app.livedirector.core.keywords | F14 / - | Room access to the table `personal_keywords` (always filtered by owner_id); separates persistence from `PersonalKeywordStore`. |
| CMP-UI-STG-ACCSLOT | AccountSectionSlot | ui | UI | Composable slot (content owned by F01) | app.livedirector.ui.settings | F01 / F14 | RELATED placeholder for the content of the sections "Tài khoản", "Dữ liệu của tôi" and "Quyền riêng tư" that F01 owns; F14 only reserves the slot and passes read-only inputs. The coordinator should replace this ID with the ID chosen by F01 (Q-des-F14-06). |
| CMP-LIVE-PRE-IDX | RuleIndexHolder | live-engine | Domain | Kotlin component (holds the rule index of the open session) | app.livedirector.live.precheck | F04 / F14 (consumer of `current`) | Not a new component: defined by F04 in `registry_additions/PreCheck.md`. Repeated only so that `check_sad` resolves the ID of this SAD. |
| PLT-STG-ACT | Activity | - | Platform | Android framework API | android.app | F14 | `Activity.setRequestedOrientation` for the Live orientation lock; `PLT-WINDOW` covers only the `Window` class. |
| PLT-STG-PKG | PackageManager | - | Platform | Android framework API | android.content.pm | F14 | `PackageManager.getPackageInfo` for the app version shown in "Về ứng dụng". |
| PLT-STG-RES | Resources | - | Platform | Android framework API | android.content.res | F14 | `Resources.openRawResource` for the packaged open-source licence list. |

## Name notes (no new row)

The registry names of these platform rows contain a `/` or a bracket, which the sequence tool does not accept in participant names. The SAD of F14 uses the class name that the SAD calls, keeping the Component ID of the registry:

- PLT-DATASTORE: "Jetpack DataStore" is written DataStore.
- PLT-SOUND: "SoundPool / audio output for the Ting cue" is written SoundPool.
- PLT-BROWSER: "Custom Tabs / ACTION_VIEW" is written CustomTabsIntent.
- PLT-EMAIL: "ACTION_SENDTO email intent" is written Context (the call is `Context.startActivity` with an `ACTION_SENDTO` intent).
- PLT-THEME: "Dynamic color / UiModeManager" is written SystemTheme (representative; its rows are DESIGNED and unverified, A-F14-140).
- PLT-LOCALE: "Per-app locale (AppCompatDelegate)" is written AppCompatDelegate.
- PLT-WINDOW: "Window / display (keep screen on, orientation, brightness)" is written Window.

## Notes for the SAD 1.0.3 (PROP-02, no new row)

- CMP-APP-INIT (AppStartInitializer) and CMP-CORE-ASG (AppStartGate) are in `component_registry.md` already (A-SP-51); the SAD of F14 only uses them.
- CMP-CORE-LSH (LiveStateHolder) is in the registry; F14 names it in text only (it implements `LiveActivityGate`, A-SP-48) and has no row for it.
- CMP-UI-ALERTPRES (GuardianPresenter, F08) replaces the former row for AlertOverlay in the T-CMP of F14: the presenter, not the Composable, asks `LiveDisplayStandards.flashSchedule` (A-F14-205).
- Interface rows added by F14 to 2.4 (no new component): `AudioCuePlayer.prepare`, `AudioCuePlayer.release` (DESIGNED A-F14-210) and the ANDROID rows `SoundPool.load`, `SoundPool.setOnLoadCompleteListener`, `SoundPool.release`. PLT-SOUND stays written as SoundPool.
- `SystemTheme` (PLT-THEME) maps to `Configuration.uiMode`, `WallpaperManager.getWallpaperColors` and `OnColorsChangedListener` (A-F14-212); the rows stay DESIGNED.
- `PersonalKeywordDao.insert` now takes `(entity, cap)` and returns `InsertOutcome` (A-F14-208); `AppInfoProvider.appInfo` is `suspend` (A-F14-220). Both are inside F14.
