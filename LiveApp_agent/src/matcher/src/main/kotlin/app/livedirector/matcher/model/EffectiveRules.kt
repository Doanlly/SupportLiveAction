package app.livedirector.matcher.model

/**
 * Non-Unit Model. Rules of one session after filtering and merging.
 *
 * @property excludedInvalidRows dictionary rows dropped because their data is out of range.
 * @property excludedByPlan terms dropped by the Free plan.
 * @property excludedInvalidPersonal personal keywords dropped because their data is invalid.
 */
public data class EffectiveRules(
    val dictVersion: Int,
    val entries: List<RuleEntry>,
    val allowlist: List<AllowRule>,
    val mandatory: List<MandatoryRule>,
    val excludedInvalidRows: Int,
    val excludedByPlan: Int,
    val excludedInvalidPersonal: Int,
)
