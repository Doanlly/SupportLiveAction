package app.livedirector.core.keywords

import app.livedirector.matcher.model.PersonalKeyword
import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of F14 AppSettings (SP-15).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface PersonalKeywordStore {
    /** Personal keywords of the current owner; they never leave the device. */
    public fun current(): StateFlow<List<PersonalKeyword>>
}
