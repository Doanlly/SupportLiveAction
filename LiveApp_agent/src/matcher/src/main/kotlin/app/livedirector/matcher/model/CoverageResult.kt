package app.livedirector.matcher.model

/**
 * Non-Unit Model. Share of a mandatory phrase found in a text.
 *
 * @property ratio matched syllables divided by phrase length, rounded to 0.001.
 * @property covered true only when every syllable was found; the 80% threshold belongs to the caller.
 */
public data class CoverageResult(
    val phraseId: String,
    val ratio: Double,
    val covered: Boolean,
    val matchedSyllables: Int,
    val phraseLength: Int,
)
