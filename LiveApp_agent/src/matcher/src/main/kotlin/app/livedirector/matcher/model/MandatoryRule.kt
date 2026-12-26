package app.livedirector.matcher.model

/**
 * Non-Unit Model. A phrase that has to be said during the session.
 *
 * @property sponsoredOnly true for the cooperation disclosure of a sponsored review session.
 */
public data class MandatoryRule(
    val phraseId: String,
    val phrase: String,
    val category: String,
    val trigger: MandatoryTrigger,
    val intervalMin: Int?,
    val platform: String,
    val sponsoredOnly: Boolean = false,
)
