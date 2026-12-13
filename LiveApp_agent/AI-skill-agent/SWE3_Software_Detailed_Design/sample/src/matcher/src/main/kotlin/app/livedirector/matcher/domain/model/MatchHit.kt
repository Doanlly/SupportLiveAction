package app.livedirector.matcher.domain.model

/**
 * Non-Unit Model. One forbidden phrase found in a partial transcript.
 *
 * @property entryId identifier of the dictionary entry.
 * @property severity severity 1..3 of the entry (FR-LIVE-006).
 * @property replacement the phrase the seller should say instead.
 * @property allowlisted true when the hit lies inside an allowlisted context (BR-007).
 * @property syllableCount number of syllables of the matched phrase.
 * @property matchedWithoutDiacritics true when the match needed diacritics to be stripped (BR-007).
 */
data class MatchHit(
    val entryId: String,
    val severity: Int,
    val replacement: String,
    val allowlisted: Boolean,
    val syllableCount: Int,
    val matchedWithoutDiacritics: Boolean,
)
