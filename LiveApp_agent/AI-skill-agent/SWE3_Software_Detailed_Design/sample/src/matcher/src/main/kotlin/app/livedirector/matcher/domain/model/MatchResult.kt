package app.livedirector.matcher.domain.model

/**
 * Non-Unit Model. Outcome of one forbidden-phrase search.
 */
sealed interface MatchResult {
    /** The search ran; [hits] may be empty. */
    data class Hits(val hits: List<MatchHit>) : MatchResult

    /** The search could not run; the reason is in [code]. */
    data class Failure(val code: MatchErrorCode) : MatchResult
}
