package app.livedirector.matcher.domain

import app.livedirector.matcher.domain.SyllableNormalizer.Syllable

/** Mục từ cấm của từ điển (SRS FR-DICT-001); [severity] thuộc 1..3. */
data class ForbiddenEntry(
    val id: String,
    val phrase: String,
    val severity: Int,
    val variants: List<String> = emptyList(),
)

enum class MatchKind { EXACT, PLAIN, VARIANT, FUZZY }

data class PhraseMatch(
    val entryId: String,
    val severity: Int,
    val kind: MatchKind,
    val startSyllable: Int,
)

/**
 * Khớp cụm từ cấm theo âm tiết (BR-006 (4)) với kiểm soát báo động giả (BR-007):
 * - khớp không dấu chỉ áp dụng cho cụm >= 3 âm tiết;
 * - khớp mờ (sai 1 âm tiết) chỉ áp dụng cho cụm >= 4 âm tiết;
 * - cụm 1-2 âm tiết chỉ khớp chính xác;
 * - allowlist theo ngữ cảnh loại trừ vùng khớp (vd "không cam kết 100%").
 */
class ForbiddenPhraseMatcher(
    entries: List<ForbiddenEntry>,
    allowlist: List<String> = emptyList(),
) {
    private class Indexed(
        val entry: ForbiddenEntry,
        val phrase: List<Syllable>,
        val variants: List<List<Syllable>>,
    )

    private val indexed: List<Indexed> = entries.map { entry ->
        require(entry.severity in 1..3) { "severity must be 1..3: ${entry.id}" }
        Indexed(
            entry = entry,
            phrase = SyllableNormalizer.normalize(entry.phrase),
            variants = entry.variants.map { SyllableNormalizer.normalize(it) },
        )
    }

    private val allowed: List<List<Syllable>> = allowlist.map { SyllableNormalizer.normalize(it) }

    fun findMatches(transcript: String): List<PhraseMatch> {
        val text = SyllableNormalizer.normalize(transcript)
        if (text.isEmpty()) return emptyList()
        val suppressed = suppressedRanges(text)
        val result = mutableListOf<PhraseMatch>()
        for (item in indexed) {
            collect(text, item.phrase, item, suppressed, result, variant = false)
            for (variant in item.variants) {
                collect(text, variant, item, suppressed, result, variant = true)
            }
        }
        return result.sortedBy { it.startSyllable }
    }

    private fun collect(
        text: List<Syllable>,
        phrase: List<Syllable>,
        item: Indexed,
        suppressed: List<IntRange>,
        out: MutableList<PhraseMatch>,
        variant: Boolean,
    ) {
        if (phrase.isEmpty() || phrase.size > text.size) return
        for (start in 0..text.size - phrase.size) {
            val kind = if (variant) {
                if (isExact(text, start, phrase)) MatchKind.VARIANT else null
            } else {
                classify(text, start, phrase)
            } ?: continue
            if (suppressed.any { start in it || (start + phrase.size - 1) in it }) continue
            out += PhraseMatch(item.entry.id, item.entry.severity, kind, start)
        }
    }

    private fun isExact(text: List<Syllable>, start: Int, phrase: List<Syllable>): Boolean =
        phrase.indices.all { text[start + it].accented == phrase[it].accented }

    private fun classify(text: List<Syllable>, start: Int, phrase: List<Syllable>): MatchKind? {
        val accentedMisses = phrase.indices.count { text[start + it].accented != phrase[it].accented }
        val plainMisses = phrase.indices.count { text[start + it].plain != phrase[it].plain }
        return when {
            accentedMisses == 0 -> MatchKind.EXACT
            phrase.size >= PLAIN_MIN_SYLLABLES && plainMisses == 0 -> MatchKind.PLAIN
            phrase.size >= FUZZY_MIN_SYLLABLES && accentedMisses == 1 -> MatchKind.FUZZY
            else -> null
        }
    }

    private fun suppressedRanges(text: List<Syllable>): List<IntRange> {
        val ranges = mutableListOf<IntRange>()
        for (phrase in allowed) {
            if (phrase.isEmpty() || phrase.size > text.size) continue
            for (start in 0..text.size - phrase.size) {
                if (isExact(text, start, phrase)) ranges += start until start + phrase.size
            }
        }
        return ranges
    }

    companion object {
        const val PLAIN_MIN_SYLLABLES = 3
        const val FUZZY_MIN_SYLLABLES = 4
    }
}
