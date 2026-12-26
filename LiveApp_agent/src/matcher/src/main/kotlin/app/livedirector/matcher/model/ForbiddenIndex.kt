package app.livedirector.matcher.model

/**
 * Non-Unit Model. Rule index of one session, held by the caller.
 */
public sealed interface ForbiddenIndex {

    /** Placeholder held by the caller while the index is being built. */
    public data object NotReady : ForbiddenIndex

    /**
     * Immutable index that can be shared between threads.
     *
     * @property dictVersion dictionary version of the rules.
     * @property termCount number of indexed terms.
     */
    public class Ready internal constructor(
        public val dictVersion: Int,
        public val termCount: Int,
        internal val entries: List<RuleEntry>,
        internal val accentedTrie: TrieNode,
        internal val unaccentedTrie: TrieNode,
        internal val wildcardKeys: TrieNode,
        internal val allowlistTrie: TrieNode,
        internal val allowlistUnaccentedTrie: TrieNode,
    ) : ForbiddenIndex
}
