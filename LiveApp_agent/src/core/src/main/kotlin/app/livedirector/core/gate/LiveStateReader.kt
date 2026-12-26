package app.livedirector.core.gate

import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of F10 LiveSessionLifecycle (SP-28).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface LiveStateReader {
    /** Current live session and its phase. */
    public fun state(): StateFlow<LiveSessionState>
}
