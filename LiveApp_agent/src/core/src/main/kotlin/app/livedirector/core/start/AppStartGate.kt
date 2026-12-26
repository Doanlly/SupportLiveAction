package app.livedirector.core.start

/**
 * Non-Unit Interface.
 * Port of module core (SP-29).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface AppStartGate {
    /** Returns when owner id, plan, personal keywords and settings are loaded, or after 2 s. */
    public suspend fun await()
}
