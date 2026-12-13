package app.livedirector.matcher.domain

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Test

class SyllableNormalizerTest {

    /**
     * ID: SWUT_normalize_001
     * Req: BR-006
     * Condition: văn bản có chữ hoa, dấu câu và số
     * Expectation: 3 âm tiết, giữ dạng có dấu và không dấu
     */
    @Test
    fun normalize_001() {
        val result = SyllableNormalizer.normalize("Chữa Khỏi, 100%!")

        assertEquals(3, result.size)
        assertEquals(listOf("chữa", "khỏi", "100"), result.map { it.accented })
        assertEquals(listOf("chua", "khoi", "100"), result.map { it.plain })
    }

    /**
     * ID: SWUT_normalize_002
     * Req: BR-006
     * Condition: văn bản rỗng
     * Expectation: danh sách rỗng
     */
    @Test
    fun normalize_002() {
        assertEquals(emptyList<SyllableNormalizer.Syllable>(), SyllableNormalizer.normalize(""))
    }

    /**
     * ID: SWUT_stripDiacritics_001
     * Req: BR-006
     * Condition: âm tiết có "đ" và dấu thanh
     * Expectation: "duong"
     */
    @Test
    fun stripDiacritics_001() {
        assertEquals("duong", SyllableNormalizer.stripDiacritics("đường"))
    }
}
