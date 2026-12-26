package app.livedirector.live.guardian

/**
 * Non-Unit Model.
 * Why [GuardianEngine.arm] failed.
 */
public sealed class GuardianError(message: String) : Exception(message) {
    /** The rules or the session data could not be read; [reason] is the type of the failure, without user data. */
    public class RulesUnavailable(public val reason: String) : GuardianError("rules unavailable: $reason")

    /** The session does not exist. */
    public class SessionNotFound : GuardianError("session not found")
}
