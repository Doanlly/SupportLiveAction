package app.livedirector.matcher.model

/**
 * Non-Unit Model. Outcome of an alignment or reposition call.
 *
 * @property consecutiveSyllables longest run of consecutive matched syllables of the best alignment.
 * @property completedSentenceIndex sentence the pointer has just left, or null.
 */
public data class AlignResult(
    val cursor: AlignCursor,
    val score: Double,
    val consecutiveSyllables: Int,
    val completedSentenceIndex: Int?,
    val scriptFinished: Boolean,
    val status: AlignStatus,
    val movedBy: MoveSource,
    val usedAsrSyllables: Int,
)
