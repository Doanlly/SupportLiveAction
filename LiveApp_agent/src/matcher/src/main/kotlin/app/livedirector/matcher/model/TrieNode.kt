package app.livedirector.matcher.model

/**
 * Non-Unit Model. Immutable node of a syllable trie.
 */
internal class TrieNode(val children: Map<String, TrieNode>, val terms: List<TermRef>) {
    companion object {
        /** Key of the wildcard child. A syllable only holds letters and digits, so it cannot collide with one. */
        const val WILDCARD_KEY: String = "*"
    }
}
