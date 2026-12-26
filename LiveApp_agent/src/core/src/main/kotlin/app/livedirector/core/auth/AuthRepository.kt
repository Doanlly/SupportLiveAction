package app.livedirector.core.auth

import kotlinx.coroutines.flow.StateFlow

/**
 * Non-Unit Interface.
 * Port of F01 AccountPrivacy (SP-14).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface AuthRepository {
    /** User id, or the constant `guest`: the owner column of every local record. */
    public fun ownerId(): StateFlow<String>
}
