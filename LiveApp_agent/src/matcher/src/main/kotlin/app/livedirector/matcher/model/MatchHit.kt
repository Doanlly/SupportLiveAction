package app.livedirector.matcher.model

/**
 * Non-Unit Model. One occurrence of a banned term in a text.
 *
 * @property startChar first character of the occurrence in the original text.
 * @property endChar end of the occurrence in the original text, exclusive.
 * @property allowlisted always false in a returned list: allowlisted occurrences are dropped.
 */
public data class MatchHit(
    val entryId: String,
    val severity: Int,
    val matchedText: String,
    val startChar: Int?,
    val endChar: Int?,
    val replacement: String?,
    val source: SourceLabel,
    val allowlisted: Boolean,
    val basis: MatchBasis,
)
