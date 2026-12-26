package app.livedirector.matcher.model

/**
 * Non-Unit Model. One token of the input text.
 *
 * @property digitForm the digits as written, set for a number.
 * @property wordForm the syllables of the number read as words, set for a number that is read.
 */
public data class NormToken(
    val index: Int,
    val startChar: Int,
    val endChar: Int,
    val digitForm: String?,
    val wordForm: List<String>?,
)
