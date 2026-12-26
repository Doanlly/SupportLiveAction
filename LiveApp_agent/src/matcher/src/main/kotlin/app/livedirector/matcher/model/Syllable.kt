package app.livedirector.matcher.model

/**
 * Non-Unit Model. One spoken syllable with both comparison forms.
 *
 * @property startChar start of the token in the input text.
 * @property endChar end of the token in the input text, exclusive.
 * @property alternate second accented reading, set only for a syllable of a number written in digits.
 * @property alternateUnaccented unaccented form of [alternate].
 * @property joinsNext true when this syllable and the next one belong to the same number.
 * @property fromDigits true when the syllable comes from a number written in digits.
 */
public data class Syllable(
    val accented: String,
    val unaccented: String,
    val tokenIndex: Int,
    val startChar: Int,
    val endChar: Int,
    val alternate: String? = null,
    val alternateUnaccented: String? = null,
    val joinsNext: Boolean = false,
    val fromDigits: Boolean = false,
) {
    /** Accented readings accepted for this syllable. */
    internal val accentedForms: List<String> = listOfNotNull(accented, alternate)

    /** Unaccented readings accepted for this syllable. */
    internal val unaccentedForms: List<String> = listOfNotNull(unaccented, alternateUnaccented).distinct()
}
