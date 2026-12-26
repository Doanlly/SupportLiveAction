package app.livedirector.live.guardian

/**
 * Non-Unit Model.
 * Milestone sent by the director clock.
 */
public data class GuardianMilestone(
    val kind: MilestoneKind,
    val productId: String?,
    val category: String?,
    val phraseId: String?,
)
