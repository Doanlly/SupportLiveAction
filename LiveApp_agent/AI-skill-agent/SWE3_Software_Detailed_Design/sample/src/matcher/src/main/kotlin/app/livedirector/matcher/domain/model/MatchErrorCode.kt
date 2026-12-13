package app.livedirector.matcher.domain.model

/**
 * Non-Unit Model. Failure reasons of a forbidden-phrase search.
 */
enum class MatchErrorCode {
    /** The phrase index has not been loaded yet. */
    INDEX_NOT_READY,

    /** The partial text is longer than the allowed window. */
    TEXT_TOO_LONG,
}
