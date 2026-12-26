package app.livedirector.matcher.model

/**
 * Non-Unit Model. Session attributes for which the effective rules are calculated.
 *
 * @property categories category codes of the session.
 * @property sponsored true when the user turned on the sponsored-content option.
 */
public data class RulesQuery(
    val platform: Platform,
    val categories: List<String>,
    val sessionType: SessionType,
    val dictVersion: Int,
    val plan: Plan,
    val sponsored: Boolean = false,
)
