package app.livedirector.matcher.model

/**
 * Non-Unit Model. Reference from a trie node to an indexed term.
 *
 * @property entryIndex position of the entry in the index.
 * @property variant true when the syllables spell a variant instead of the phrase.
 * @property shape how the numbers of the indexed form are cut.
 */
internal data class TermRef(val entryIndex: Int, val variant: Boolean, val shape: NumberShape)
