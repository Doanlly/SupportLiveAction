package app.livedirector.core.feedback

import app.livedirector.core.settings.HapticLevel

/**
 * Non-Unit Interface.
 * Port of F14 AppSettings (SP-16).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface HapticPlayer {
    /**
     * Starts one pulse and returns without waiting for it to end (A-F08-137). Does nothing on a device without a
     * vibrator and never throws: it is called on the alert path.
     */
    public fun pulse(level: HapticLevel)
}
