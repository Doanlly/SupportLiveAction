package app.livedirector.matcher.align

import app.livedirector.matcher.model.AlignCursor
import app.livedirector.matcher.model.AlignRequest
import app.livedirector.matcher.model.AlignResult
import app.livedirector.matcher.model.AlignStatus
import app.livedirector.matcher.model.MatcherLimits
import app.livedirector.matcher.model.MoveSource
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.StepDirection
import app.livedirector.matcher.model.Syllable
import app.livedirector.matcher.normalize.TextNormalizer
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.math.roundToLong

/**
 * Aligns recent ASR text with a window of the script and moves the reading pointer (BR-006 step 3). The
 * pointer is held by the caller, so the aligner keeps no state.
 *
 * Unit ID: `CMP_MATCH_UT_004`
 * SWE.1: LD_ScriptAlign_UC_001, LD_ScriptAlign_UC_002
 * SWE.2: CMP-MATCH-ALIGN
 */
@Singleton
public class ScriptAligner @Inject constructor(private val normalizer: TextNormalizer) {

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_001`
     * Trace: LD_ScriptAlign_UC_001.
     *
     * Aligns the 12 most recent ASR syllables with the unread part of the current sentence and the next one.
     * The pointer only moves forward, and only for a run of at least three consecutive matched syllables.
     */
    public fun align(request: AlignRequest): AlignResult {
        val sentences = request.sentences
        if (sentences.isEmpty()) {
            return AlignResult(AlignCursor.NONE, 0.0, 0, null, false, AlignStatus.NO_SCRIPT, MoveSource.NONE, 0)
        }
        var index = request.cursor.sentenceIndex.coerceIn(0, sentences.lastIndex)
        var current = syllablesOf(sentences[index])
        val read = request.cursor.syllableOffset.coerceIn(0, current.size)
        var offset = if (request.cursor.sentenceIndex < 0) 0 else read
        val kept = AlignCursor(index, offset)
        if (offset >= current.size) {
            val following = firstSpoken(sentences, index + 1..sentences.lastIndex)
            if (following == null) {
                val status = AlignStatus.SCRIPT_FINISHED
                return AlignResult(kept, 0.0, 0, null, true, status, MoveSource.NONE, 0)
            }
            index = following
            offset = 0
            current = syllablesOf(sentences[index])
        }
        val recent = normalizer.normalize(request.recentText).syllables.takeLast(MatcherLimits.ASR_WINDOW_SYLLABLES)
        val next = firstSpoken(sentences, index + 1..sentences.lastIndex)?.let { syllablesOf(sentences[it]) }.orEmpty()
        val best = bestAlignment(recent, current.subList(offset, current.size) + next)
        val score = (best.score * SCORE_SCALE).roundToLong() / SCORE_SCALE
        if (best.run < MatcherLimits.MIN_RUN) {
            val status = AlignStatus.NOT_ALIGNED
            return AlignResult(kept, score, best.run, null, false, status, MoveSource.NONE, recent.size)
        }
        val moved = advance(sentences, index, offset + best.end)
        return moved.copy(score = score, consecutiveSyllables = best.run, usedAsrSyllables = recent.size)
    }

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_002`
     * Trace: LD_ScriptAlign_UC_002.
     *
     * Moves the pointer to the start of the previous or next sentence that has syllables. Forward from the last
     * such sentence moves to its end and reports the script as finished.
     */
    public fun step(cursor: AlignCursor, direction: StepDirection, sentences: List<SentenceUnit>): AlignResult {
        if (sentences.isEmpty()) {
            return AlignResult(AlignCursor.NONE, 0.0, 0, null, false, AlignStatus.NO_SCRIPT, MoveSource.NONE, 0)
        }
        val index = cursor.sentenceIndex.coerceIn(0, sentences.lastIndex)
        if (direction == StepDirection.BACK) {
            val back = AlignCursor(firstSpoken(sentences, index - 1 downTo 0) ?: 0, 0)
            return AlignResult(back, 0.0, 0, null, false, AlignStatus.ALIGNED, MoveSource.USER_BACK, 0)
        }
        val following = firstSpoken(sentences, index + 1..sentences.lastIndex)
        if (following != null) {
            val forward = AlignCursor(following, 0)
            return AlignResult(forward, 0.0, 0, index, false, AlignStatus.ALIGNED, MoveSource.USER_FORWARD, 0)
        }
        val length = syllablesOf(sentences[index]).size
        val end = AlignCursor(index, length)
        if (cursor.sentenceIndex == index && cursor.syllableOffset >= length) {
            return AlignResult(end, 0.0, 0, null, true, AlignStatus.SCRIPT_FINISHED, MoveSource.NONE, 0)
        }
        return AlignResult(end, 0.0, 0, index, true, AlignStatus.SCRIPT_FINISHED, MoveSource.USER_FORWARD, 0)
    }

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_003`
     *
     * Returns the spoken syllables of a sentence.
     */
    private fun syllablesOf(sentence: SentenceUnit): List<Syllable> = normalizer.normalize(sentence.text).syllables

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_004`
     *
     * Local alignment of the recent syllables with the window. A wrong, extra or missing syllable costs the
     * same. Among equal scores the longer run wins, then the alignment that ends earlier in the script.
     */
    private fun bestAlignment(recent: List<Syllable>, window: List<Syllable>): Alignment {
        val empty = Alignment(0.0, 0, 0, 0)
        var best = empty
        var row = Array(window.size + 1) { empty }
        for (heard in recent) {
            val nextRow = Array(window.size + 1) { empty }
            for (j in 1..window.size) {
                val pair = pairScore(heard, window[j - 1])
                val diagonal = row[j - 1]
                val run = if (pair > 0) diagonal.trailing + 1 else 0
                val options = listOf(
                    Alignment(diagonal.score + pair, maxOf(diagonal.run, run), run, j),
                    Alignment(row[j].score + MatcherLimits.SCORE_WRONG, row[j].run, 0, j),
                    Alignment(nextRow[j - 1].score + MatcherLimits.SCORE_WRONG, nextRow[j - 1].run, 0, j),
                )
                val cell = options.maxWith(compareBy<Alignment> { it.score }.thenBy { it.run })
                if (cell.score <= 0.0) continue
                nextRow[j] = cell
                val better = cell.score > best.score + SCORE_TOLERANCE ||
                    (cell.score > best.score - SCORE_TOLERANCE && cell.run > best.run) ||
                    (cell.score > best.score - SCORE_TOLERANCE && cell.run == best.run && cell.end < best.end)
                if (better) best = cell
            }
            row = nextRow
        }
        return best
    }

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_005`
     *
     * Score of one heard syllable against one script syllable. A number written in digits is equal to each of
     * its readings.
     */
    private fun pairScore(heard: Syllable, written: Syllable): Double = when {
        heard.accentedForms.any(written.accentedForms::contains) -> MatcherLimits.SCORE_ACCENTED
        heard.unaccentedForms.any(written.unaccentedForms::contains) -> MatcherLimits.SCORE_UNACCENTED
        else -> MatcherLimits.SCORE_WRONG
    }

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_006`
     *
     * Places the pointer [consumed] syllables after the start of sentence [index] and reports the sentence it
     * has left. When both sentences of the window are passed, the later one is reported.
     */
    private fun advance(sentences: List<SentenceUnit>, index: Int, consumed: Int): AlignResult {
        var sentence = index
        var offset = consumed
        var size = syllablesOf(sentences[sentence]).size
        var completed: Int? = null
        var finished = false
        while (!finished && offset >= size) {
            completed = sentence
            val following = firstSpoken(sentences, sentence + 1..sentences.lastIndex)
            if (following == null) {
                finished = true
                offset = size
            } else {
                offset -= size
                sentence = following
                size = syllablesOf(sentences[sentence]).size
            }
        }
        val status = if (finished) AlignStatus.SCRIPT_FINISHED else AlignStatus.ALIGNED
        val cursor = AlignCursor(sentence, offset)
        return AlignResult(cursor, 0.0, 0, completed, finished, status, MoveSource.ALIGNMENT, 0)
    }

    /**
     * Method ID: `CMP_MATCH_UT_004_MT_007`
     *
     * Returns the first of the [candidates] whose sentence has syllables, or null.
     */
    private fun firstSpoken(sentences: List<SentenceUnit>, candidates: IntProgression): Int? =
        candidates.firstOrNull { syllablesOf(sentences[it]).isNotEmpty() }

    /**
     * Best alignment ending in one cell: total score, longest run on the path, run ending in the cell and the
     * number of window syllables consumed.
     */
    private data class Alignment(val score: Double, val run: Int, val trailing: Int, val end: Int)

    private companion object {
        const val SCORE_SCALE = 1000.0
        const val SCORE_TOLERANCE = 1e-9
    }
}
