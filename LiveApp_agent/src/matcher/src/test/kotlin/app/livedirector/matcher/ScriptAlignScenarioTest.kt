package app.livedirector.matcher

import app.livedirector.matcher.model.AlignCursor
import app.livedirector.matcher.model.AlignRequest
import app.livedirector.matcher.model.AlignResult
import app.livedirector.matcher.model.AlignStatus
import app.livedirector.matcher.model.MoveSource
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.StepDirection
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * SRS use cases LD_ScriptAlign_UC_001 and LD_ScriptAlign_UC_002. "Sentence 1" of the SRS is index 0.
 */
class ScriptAlignScenarioTest {

    private fun align(
        text: String,
        sentence: Int,
        offset: Int,
        script: List<SentenceUnit> = sampleScript,
    ): AlignResult = aligner.align(AlignRequest(text, script, AlignCursor(sentence, offset)))

    private fun assertPointer(sentence: Int, offset: Int, result: AlignResult) =
        assertEquals(AlignCursor(sentence, offset), result.cursor)

    @Test
    fun LD_ScriptAlign_UC_001_SC_MAIN_001() {
        val result = align("chào mọi người đã vào", 0, 0)

        assertPointer(0, 5, result)
        assertEquals(5.0, result.score, 0.0)
        assertEquals(5, result.consecutiveSyllables)
        assertNull(result.completedSentenceIndex)
        assertEquals(AlignStatus.ALIGNED, result.status)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_ALTERNATE_001() {
        val result = align("chao moi nguoi da vao", 0, 0)

        assertPointer(0, 5, result)
        assertEquals(3.5, result.score, 0.0)
        assertEquals(5, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_ALTERNATE_002() {
        val result = align("hôm nay mình giới thiệu", 0, 5)

        assertPointer(1, 5, result)
        assertEquals(5.0, result.score, 0.0)
        assertEquals(0, result.completedSentenceIndex)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_ALTERNATE_003() {
        val result = align("dạ bạn ơi mình xin trả lời", 0, 5)

        assertPointer(0, 5, result)
        assertEquals(AlignStatus.NOT_ALIGNED, result.status)
        assertEquals(1, result.consecutiveSyllables)
        assertEquals(1.0, result.score, 0.0)
        assertNull(result.completedSentenceIndex)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_ALTERNATE_004() {
        val result = align("sản phẩm này có ba điểm", 2, 0)

        assertPointer(2, 6, result)
        assertEquals(6.0, result.score, 0.0)
        assertEquals(6, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_001() {
        val result = align("phòng live của mình", 0, 5)

        assertPointer(1, 0, result)
        assertEquals(0, result.completedSentenceIndex)
        assertEquals(4.0, result.score, 0.0)
        assertEquals(4, result.consecutiveSyllables)
    }

    /* "dạ" equals the script syllable "đã" without diacritics: BR-006 gives 0.7 and a run of 1 (PROP-03 M6). */
    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_002() {
        val result = align("chào mọi người dạ bạn ơi cảm ơn bạn hỏi xin trả lời nhé nha", 0, 0)

        assertPointer(0, 0, result)
        assertEquals(AlignStatus.NOT_ALIGNED, result.status)
        assertEquals(12, result.usedAsrSyllables)
        assertEquals(0.7, result.score, 0.0)
        assertEquals(1, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_003() {
        val result = align("chào mọi", 0, 0)

        assertPointer(0, 0, result)
        assertEquals(AlignStatus.NOT_ALIGNED, result.status)
        assertEquals(2, result.consecutiveSyllables)
        assertEquals(2.0, result.score, 0.0)
    }

    /* The unread window holds "này", equal to "nay" without diacritics: 0.7 and a run of 1 (PROP-03 M6). */
    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_004() {
        val result = align("hôm nay mình", 1, 5)

        assertPointer(1, 5, result)
        assertEquals(AlignStatus.NOT_ALIGNED, result.status)
        assertEquals(0.7, result.score, 0.0)
        assertEquals(1, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_005() {
        val result = align("mình giới thiệu", 1, 0)

        assertPointer(1, 5, result)
        assertEquals(3.0, result.score, 0.0)
        assertEquals(3, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_EDGE_006() {
        val result = align("sản phẩm này có", 2, 8)

        assertPointer(2, 8, result)
        assertEquals(AlignStatus.SCRIPT_FINISHED, result.status)
        assertTrue(result.scriptFinished)
        assertNull(result.completedSentenceIndex)
        assertEquals(0, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_001_SC_EXCEPTION_001() {
        val result = align("chào mọi người đã vào", 0, 0, emptyList())

        assertEquals(AlignStatus.NO_SCRIPT, result.status)
        assertEquals(AlignCursor.NONE, result.cursor)
        assertEquals(0.0, result.score, 0.0)
        assertEquals(0, result.consecutiveSyllables)
    }

    @Test
    fun LD_ScriptAlign_UC_002_SC_MAIN_001() {
        val result = aligner.step(AlignCursor(1, 5), StepDirection.BACK, sampleScript)

        assertPointer(0, 0, result)
        assertEquals(MoveSource.USER_BACK, result.movedBy)
        val next = align("chào mọi người", 0, 0)
        assertPointer(0, 3, next)
        assertEquals(3.0, next.score, 0.0)
    }

    @Test
    fun LD_ScriptAlign_UC_002_SC_ALTERNATE_001() {
        val result = aligner.step(AlignCursor(0, 5), StepDirection.FORWARD, sampleScript)

        assertPointer(1, 0, result)
        assertEquals(MoveSource.USER_FORWARD, result.movedBy)
        assertEquals(0, result.completedSentenceIndex)
        assertPointer(1, 3, align("hôm nay mình", 1, 0))
    }

    @Test
    fun LD_ScriptAlign_UC_002_SC_EDGE_001() {
        val result = aligner.step(AlignCursor(0, 3), StepDirection.BACK, sampleScript)

        assertPointer(0, 0, result)
        assertEquals(MoveSource.USER_BACK, result.movedBy)
    }

    @Test
    fun LD_ScriptAlign_UC_002_SC_EDGE_002() {
        val result = aligner.step(AlignCursor(2, 2), StepDirection.FORWARD, sampleScript)

        assertPointer(2, 8, result)
        assertEquals(2, result.completedSentenceIndex)
        assertEquals(AlignStatus.SCRIPT_FINISHED, result.status)
        assertTrue(result.scriptFinished)
    }
}
