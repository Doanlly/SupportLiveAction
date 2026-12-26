package app.livedirector.matcher

import app.livedirector.matcher.model.Syllable
import java.text.Normalizer
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** SRS use case LD_TextNormalize_UC_001. */
class TextNormalizeScenarioTest {

    @Test
    fun LD_TextNormalize_UC_001_SC_MAIN_001() {
        val result = normalizer.normalize("Hôm nay, mình GIỚI THIỆU sản phẩm mới!")

        val accented = listOf("hôm", "nay", "mình", "giới", "thiệu", "sản", "phẩm", "mới")
        val unaccented = listOf("hom", "nay", "minh", "gioi", "thieu", "san", "pham", "moi")
        assertEquals(accented, result.syllables.map { it.accented })
        assertEquals(unaccented, result.syllables.map { it.unaccented })
        assertEquals(8, result.spokenLength)
    }

    @Test
    fun LD_TextNormalize_UC_001_SC_ALTERNATE_001() {
        val result = normalizer.normalize("Hôm nay có 100 phần quà trong 3 ngày")

        assertEquals(9, result.tokens.size)
        assertEquals(10, result.spokenLength)
        assertEquals("100", result.tokens[3].digitForm)
        assertEquals(listOf("một", "trăm"), result.tokens[3].wordForm)
        assertEquals("3", result.tokens[7].digitForm)
        assertEquals(listOf("ba"), result.tokens[7].wordForm)
        assertEquals(listOf("mot", "tram"), result.syllables.filter { it.tokenIndex == 3 }.map { it.unaccented })
        assertNull(result.tokens[0].digitForm)
        assertEquals(
            normalizer.normalize("có 100 phần").syllables.map { it.accented },
            normalizer.normalize("có một trăm phần").syllables.map { it.accented },
        )
    }

    @Test
    fun LD_TextNormalize_UC_001_SC_ALTERNATE_002() {
        val decomposed = Normalizer.normalize("Trị dứt điểm", Normalizer.Form.NFD)
        assertNotEquals("Trị dứt điểm", decomposed)

        val result = normalizer.normalize(decomposed)

        assertEquals(listOf("trị", "dứt", "điểm"), result.syllables.map { it.accented })
        assertEquals(listOf("tri", "dut", "diem"), result.syllables.map { it.unaccented })
        assertTrue(result.syllables.none { s -> s.accented.any { it.category == CharCategory.NON_SPACING_MARK } })
        assertEquals(decomposed.length, result.syllables.last().endChar)
    }

    @Test
    fun LD_TextNormalize_UC_001_SC_ALTERNATE_003() {
        val result = normalizer.normalize("Mã 11, 21, 24, 25, 105 và 1000 đơn")

        val second = result.syllables.filter { it.alternate != null }.map { it.digitsAndAlternate() }
        assertEquals(listOf("mốt/một", "bốn/tư", "lăm/năm", "linh/lẻ", "nghìn/ngàn"), second)
        val readings = mapOf(
            "25" to listOf("hai mươi lăm", "hai mươi năm"),
            "21" to listOf("hai mươi mốt", "hai mươi một"),
            "24" to listOf("hai mươi bốn", "hai mươi tư"),
            "105" to listOf("một trăm linh năm", "một trăm lẻ năm"),
            "1000" to listOf("một nghìn", "một ngàn"),
        )
        for ((digits, words) in readings) {
            for (word in words) {
                val hits = matcher.findForbidden("mã $word đơn", indexOf(entry("mã $digits đơn")))
                assertEquals("$digits as $word", 1, hits.size)
            }
        }
        // Two syllables, so only the accented comparison applies (BR-007).
        assertEquals(0, matcher.findForbidden("mã mười mốt đơn", indexOf(entry("11"))).size)
    }

    private fun Syllable.digitsAndAlternate(): String = "$accented/$alternate"

    @Test
    fun LD_TextNormalize_UC_001_SC_EDGE_003() {
        val heard = normalizer.normalize("hoà thuận thuỷ tinh khoẻ mạnh quý khách").syllables.map { it.accented }

        assertEquals(listOf("hòa", "thuận", "thủy", "tinh", "khỏe", "mạnh", "quý", "khách"), heard)
        val other = normalizer.normalize("hòa thuận thủy tinh khỏe mạnh quý khách")
        assertEquals(heard, other.syllables.map { it.accented })
        assertEquals(1, matcher.findForbidden("da khoẻ mạnh", indexOf(entry("da khỏe mạnh"))).size)
    }

    @Test
    fun LD_TextNormalize_UC_001_SC_EDGE_001() {
        val result = normalizer.normalize("điểm trị trí")

        assertEquals(listOf("diem", "tri", "tri"), result.syllables.map { it.unaccented })
        assertNotEquals(result.syllables[1].accented, result.syllables[2].accented)
    }

    @Test
    fun LD_TextNormalize_UC_001_SC_EDGE_002() {
        assertEquals(0, normalizer.normalize("... !?").spokenLength)
        assertEquals(0, normalizer.normalize("").spokenLength)
    }
}
