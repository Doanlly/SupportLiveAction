package app.livedirector.matcher

import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.IndexStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** SRS use cases LD_PhraseMatch_UC_002 and LD_PhraseMatch_UC_003. */
class IndexAndCoverageScenarioTest {

    private val tpbvsk = mandatory("A", TPBVSK, category = "tpbvsk")

    @Test
    fun LD_PhraseMatch_UC_002_SC_MAIN_001() {
        val words = listOf("một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín", "mười")
        fun name(i: Int) = "cụm giả ${words[i / 100]} ${words[i / 10 % 10]} ${words[i % 10]}"
        val terms = (0 until 300).map { entry(name(it), id = "S$it") }

        val index = matcher.buildIndex(rules(*terms.toTypedArray()))

        assertEquals(IndexStatus.READY, matcher.indexStatus(index))
        assertEquals(300, (index as ForbiddenIndex.Ready).termCount)
        assertEquals(12, index.dictVersion)
        assertEquals("S123", matcher.findForbidden("đây là cụm giả hai ba bốn nhé", index).single().entryId)
    }

    @Test
    fun LD_PhraseMatch_UC_002_SC_EDGE_001() {
        val index = matcher.buildIndex(rules())

        assertEquals(IndexStatus.READY, matcher.indexStatus(index))
        assertEquals(0, (index as ForbiddenIndex.Ready).termCount)
        assertEquals(0, matcher.findForbidden("mình dùng trị dứt điểm cho da", index).size)
    }

    @Test
    fun LD_PhraseMatch_UC_003_SC_MAIN_001() {
        val result = matcher.coverage("thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc", tpbvsk)

        assertEquals(15, result.matchedSyllables)
        assertEquals(17, result.phraseLength)
        assertEquals(0.882, result.ratio, 0.0)
        assertFalse(result.covered)
    }

    @Test
    fun LD_PhraseMatch_UC_003_SC_ALTERNATE_001() {
        val plain = "thuc pham nay khong phai la thuoc va khong co tac dung thay the thuoc chua benh"

        val result = matcher.coverage(plain, tpbvsk)

        assertEquals(17, result.matchedSyllables)
        assertEquals(1.0, result.ratio, 0.0)
        assertTrue(result.covered)
        assertEquals(result, matcher.coverage(TPBVSK.lowercase(), tpbvsk))
    }

    @Test
    fun LD_PhraseMatch_UC_003_SC_EDGE_001() {
        val text = "thực phẩm này không phải là thuốc và không có tác dụng thay"

        val result = matcher.coverage(text, tpbvsk)

        assertEquals(13, result.matchedSyllables)
        assertEquals(0.765, result.ratio, 0.0)
        assertEquals(0.824, matcher.coverage("$text thế", tpbvsk).ratio, 0.0)
    }
}
