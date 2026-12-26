package app.livedirector.matcher

import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.IndexStatus
import app.livedirector.matcher.model.MatchBasis
import app.livedirector.matcher.model.MatchHit
import app.livedirector.matcher.model.MatchMode
import org.junit.Assert.assertEquals
import org.junit.Test

/** SRS use case LD_PhraseMatch_UC_001. */
class PhraseMatchScenarioTest {

    private val cure = entry("trị dứt điểm", replacement = "hỗ trợ cải thiện")
    private val noMedicine = entry("không cần uống thuốc", matchMode = MatchMode.FUZZY, replacement = "hỗ trợ sức khỏe")

    private fun find(text: String, index: ForbiddenIndex): List<MatchHit> = matcher.findForbidden(text, index)

    @Test
    fun LD_PhraseMatch_UC_001_SC_MAIN_001() {
        val hit = find("mình dùng trị dứt điểm cho da", indexOf(cure)).single()

        assertEquals(3, hit.severity)
        assertEquals("hỗ trợ cải thiện", hit.replacement)
        assertEquals(MatchBasis.EXACT, hit.basis)
        assertEquals("trị dứt điểm", hit.matchedText)
        assertEquals(10, hit.startChar)
        assertEquals(22, hit.endChar)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_001() {
        val index = indexOf(entry("trị dứt điểm", variants = listOf("chị dứt điểm"), replacement = "hỗ trợ cải thiện"))

        val hit = find("mình dùng chị dứt điểm cho da", index).single()

        assertEquals(MatchBasis.VARIANT, hit.basis)
        assertEquals("chị dứt điểm", hit.matchedText)
        assertEquals(3, hit.severity)
        assertEquals("hỗ trợ cải thiện", hit.replacement)
        val other = indexOf(cure.copy(phrase = "trị dứt hẳn"))
        assertEquals(emptyList<MatchHit>(), find("mình dùng chủ dứt điểm cho da", other))
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_002() {
        val index = indexOf(cure)

        val hit = find("mình dùng tri dut diem cho da", index).single()

        assertEquals(MatchBasis.UNACCENTED, hit.basis)
        assertEquals("tri dut diem", hit.matchedText)
        assertEquals(MatchBasis.UNACCENTED, find("mình dùng trí dứt điểm cho da", index).single().basis)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_003() {
        val hit = find("bạn không cần uốn thuốc nhé", indexOf(noMedicine)).single()

        assertEquals(MatchBasis.FUZZY, hit.basis)
        assertEquals("không cần uốn thuốc", hit.matchedText)
        assertEquals(4, hit.startChar)
        assertEquals(23, hit.endChar)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_004() {
        val hit = find("hết mụn sau ba ngày nha", indexOf(entry("hết mụn sau 3 ngày"))).single()

        assertEquals(MatchBasis.EXACT, hit.basis)
        assertEquals("hết mụn sau ba ngày", hit.matchedText)
        assertEquals(0, hit.startChar)
        assertEquals(19, hit.endChar)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_005() {
        val index = indexOf(entry("cam kết 100%", id = "C"), allow = listOf(AllowRule("C", "không cam kết 100%")))

        assertEquals(emptyList<MatchHit>(), find("bên mình không cam kết một trăm phần trăm", index))
        assertEquals(1, find("không cam kết 100% đâu, mà thật ra cam kết 100% luôn", index).size)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_ALTERNATE_006() {
        val index = indexOf(entry("tốt nhất", severity = 2, replacement = "được nhiều khách yêu thích"))
        val text = "Sản phẩm này tốt nhất, tốt nhất thị trường nhé!"

        val hits = matcher.scanWritten(text, index)

        assertEquals(listOf(13 to 21, 23 to 31), hits.map { it.startChar to it.endChar })
        assertEquals(listOf("tốt nhất", "tốt nhất"), hits.map { it.matchedText })
        assertEquals(listOf(2, 2), hits.map { it.severity })
        assertEquals(hits, matcher.findForbidden(text, index))
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EDGE_001() {
        val index = indexOf(entry("fake"))

        assertEquals(0, find("hàng feik này đẹp lắm", index).size)
        assertEquals(MatchBasis.EXACT, find("hàng fake này đẹp lắm", index).single().basis)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EDGE_002() {
        val index = indexOf(entry("chuyển khoản", replacement = "bấm giỏ hàng để đặt"))

        assertEquals(0, find("mình chuyen khoan nhé", index).size)
        assertEquals(0, find("mình chuyền khoản nhé", index).size)
        assertEquals(MatchBasis.EXACT, find("mình chuyển khoản nhé", index).single().basis)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EDGE_003() {
        val index = indexOf(cure.copy(matchMode = MatchMode.FUZZY))

        assertEquals(0, find("mình dùng trị dứt điểu cho da", index).size)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EDGE_004() {
        val index = indexOf(entry("số 1", severity = 2), entry("100 phần quà", severity = 2))

        assertEquals(0, find("mã số 100 và mã số một trăm tặng một nghìn một trăm phần quà", index).size)
        assertEquals(listOf("số 1"), find("shop mình số 1 Việt Nam", index).map { it.entryId })
        assertEquals(listOf("100 phần quà"), find("tặng 100 phần quà", index).map { it.entryId })
        assertEquals(0, find("điểm số một phẩy năm", index).size)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EDGE_005() {
        val index = indexOf(entry("cam kết 100%", matchMode = MatchMode.FUZZY))

        assertEquals(0, find("mình cam kết một trăm phần quà và cam kết hai trăm phần trăm", index).size)
        assertEquals(0, find("cam kết một trăm", index).size)
        assertEquals(1, find("cam kết một trăm phần trăm", index).size)
        assertEquals(1, find("cam kết 100%", index).size)
    }

    @Test
    fun LD_PhraseMatch_UC_001_SC_EXCEPTION_001() {
        val text = "mình dùng trị dứt điểm cho da"

        assertEquals(IndexStatus.NOT_READY, matcher.indexStatus(ForbiddenIndex.NotReady))
        assertEquals(emptyList<MatchHit>(), matcher.findForbidden(text, ForbiddenIndex.NotReady))
        assertEquals(emptyList<MatchHit>(), matcher.scanWritten(text, ForbiddenIndex.NotReady))
        val ready = indexOf(cure)
        assertEquals(IndexStatus.READY, matcher.indexStatus(ready))
        assertEquals(1, matcher.findForbidden(text, ready).size)
    }
}
