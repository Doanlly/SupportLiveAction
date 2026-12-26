package app.livedirector.core.session

/**
 * Non-Unit Interface.
 * Port of F02 SessionSetup (SP-03).
 * Declared by SWE.3 F08 with only the members F08 uses; the owner implements and extends it.
 */
public interface SessionRepository {
    /** Configuration of one session; throws NoSuchElementException when the session does not exist. */
    public suspend fun config(sessionId: String): SessionConfig
}
