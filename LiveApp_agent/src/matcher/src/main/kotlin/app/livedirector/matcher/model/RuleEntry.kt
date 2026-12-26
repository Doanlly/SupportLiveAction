package app.livedirector.matcher.model

/**
 * Non-Unit Model. One banned term with the columns used to filter it (SAD 2.4.1 RuleEntry).
 *
 * @property sessionTypes lower-case session type names, or null for every type.
 * @property versionRemoved dictionary version that removed the row, or null.
 */
public data class RuleEntry(
    val entryId: String,
    val phrase: String,
    val variants: List<String>,
    val severity: Int,
    val replacement: String?,
    val matchMode: MatchMode,
    val source: SourceLabel,
    val rowId: Long,
    val platform: String,
    val category: String,
    val sessionTypes: List<String>?,
    val versionAdded: Int,
    val versionRemoved: Int?,
    val rationale: String?,
    val sourceRef: String?,
)
