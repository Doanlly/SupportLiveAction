package app.livedirector.core.settings

import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of F14 AppSettings (SP-15).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface AppSettingsStore {
    /** Vibration and sound settings. */
    public fun feedback(): StateFlow<FeedbackSettings>
}
