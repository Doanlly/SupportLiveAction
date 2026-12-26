package app.livedirector.matcher.model

/**
 * Non-Unit Model. Immutable content of one dictionary version, filled by the dictionary store.
 */
public data class DictionarySnapshot(
    val version: Int,
    val entries: List<RuleEntry>,
    val allowlist: List<AllowRule>,
    val mandatory: List<MandatoryRule>,
)
