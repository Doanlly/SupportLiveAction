package app.livedirector.matcher.domain.model

/**
 * Non-Unit Model. Read-only view of the in-memory syllable index of the active dictionary.
 * Implemented by the `dict-store` module.
 */
interface PhraseIndex {
    /** True once the dictionary has been loaded into the index. */
    val isReady: Boolean

    /** Returns the dictionary entries whose phrase occurs in [syllables]. */
    fun candidates(syllables: List<String>): List<MatchHit>
}
