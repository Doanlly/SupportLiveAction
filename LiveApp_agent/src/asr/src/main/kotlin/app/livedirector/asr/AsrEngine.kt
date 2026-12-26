package app.livedirector.asr

import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of the ASR component (SP-01).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface AsrEngine {
    /** Cumulative partial results of the current utterance. */
    public fun partials(): Flow<AsrPartial>

    /** Final result of each utterance. */
    public fun finals(): Flow<AsrFinal>

    /** State of the recognizer. */
    public fun state(): StateFlow<AsrState>
}
