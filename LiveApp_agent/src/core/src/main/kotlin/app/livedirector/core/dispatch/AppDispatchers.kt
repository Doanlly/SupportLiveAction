package app.livedirector.core.dispatch

import kotlinx.coroutines.CoroutineDispatcher

/**
 * Non-Unit Interface.
 * Port of module core (SP-18).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface AppDispatchers {
    /** Main thread. */
    public fun main(): CoroutineDispatcher

    /** Blocking I/O. */
    public fun io(): CoroutineDispatcher

    /** CPU-bound work. */
    public fun default(): CoroutineDispatcher

    /** Single thread used by the matcher and the Guardian state. */
    public fun matcher(): CoroutineDispatcher
}
