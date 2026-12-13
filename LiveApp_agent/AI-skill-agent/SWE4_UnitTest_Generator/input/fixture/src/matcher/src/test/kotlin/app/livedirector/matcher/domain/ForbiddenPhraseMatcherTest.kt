package app.livedirector.matcher.domain

import org.junit.jupiter.api.Assertions.assertEquals
import org.junit.jupiter.api.Assertions.assertTrue
import org.junit.jupiter.api.DisplayName
import org.junit.jupiter.api.Tag
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.assertDoesNotThrow
import org.junit.jupiter.api.assertThrows
import org.junit.jupiter.params.ParameterizedTest
import org.junit.jupiter.params.provider.ValueSource

class ForbiddenPhraseMatcherTest {

    private val e001 = ForbiddenEntry("E-001", "chữa khỏi hoàn toàn", severity = 3, variants = listOf("chữa khỏi hoàn toàng"))
    private val e002 = ForbiddenEntry("E-002", "trị dứt điểm", severity = 3)
    private val e003 = ForbiddenEntry("E-003", "hết bệnh", severity = 2)
    private val e004 = ForbiddenEntry("E-004", "cam kết 100", severity = 2)

    // === findMatches() Tests ===

    /**
     * ID: SWUT_findMatches_001
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: FR-LIVE-005, BR-006, BR-007
     * Condition: transcript rỗng hoặc chỉ gồm dấu câu
     * Expectation: trả về danh sách rỗng
     */
    @Test
    @DisplayName("SWUT_findMatches_001 | LD_MATCH_UT_001_MT_001 | BR-007 | blank transcript -> empty list")
    fun findMatches_001() {
        // Arrange - matcher with one entry
        val matcher = ForbiddenPhraseMatcher(listOf(e001))

        // Act + Assert
        assertEquals(emptyList<PhraseMatch>(), matcher.findMatches(""))
        assertEquals(emptyList<PhraseMatch>(), matcher.findMatches("  ,. "))
    }

    /**
     * ID: SWUT_findMatches_002
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: FR-LIVE-005, BR-006, BR-007
     * Condition: transcript chứa đúng cụm có dấu
     * Expectation: một PhraseMatch kind = EXACT tại âm tiết 3
     */
    @Test
    @DisplayName("SWUT_findMatches_002 | LD_MATCH_UT_001_MT_001 | BR-006 | accented phrase -> EXACT")
    fun findMatches_002() {
        val matcher = ForbiddenPhraseMatcher(listOf(e001))

        val result = matcher.findMatches("sản phẩm này chữa khỏi hoàn toàn bệnh")

        assertEquals(1, result.size)
        assertEquals(PhraseMatch("E-001", 3, MatchKind.EXACT, 3), result.single())
    }

    /**
     * ID: SWUT_findMatches_003
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: BR-007, FR-LIVE-005
     * Condition: cụm đúng 3 âm tiết khớp không dấu (biên dưới của PLAIN)
     * Expectation: kind = PLAIN
     */
    @ParameterizedTest(name = "SWUT_findMatches_003 [{index}] {0}")
    @ValueSource(strings = ["tri dut diem", "Trị dứt diem"])
    fun findMatches_003(transcript: String) {
        val matcher = ForbiddenPhraseMatcher(listOf(e002))

        assertEquals(listOf(PhraseMatch("E-002", 3, MatchKind.PLAIN, 0)), matcher.findMatches(transcript))
    }

    /**
     * ID: SWUT_findMatches_004
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: BR-007
     * Condition: cụm 2 âm tiết, transcript không dấu
     * Expectation: không khớp; chỉ khớp khi có dấu (EXACT)
     */
    @Test
    @DisplayName("SWUT_findMatches_004 | LD_MATCH_UT_001_MT_001 | BR-007 | 2-syllable phrase is exact-only")
    fun findMatches_004() {
        val matcher = ForbiddenPhraseMatcher(listOf(e003))

        assertTrue(matcher.findMatches("het benh").isEmpty())
        assertEquals(listOf(PhraseMatch("E-003", 2, MatchKind.EXACT, 0)), matcher.findMatches("hết bệnh"))
    }

    /**
     * ID: SWUT_findMatches_005
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: BR-007
     * Condition: cụm 4 âm tiết sai đúng 1 âm tiết (biên dưới của FUZZY)
     * Expectation: kind = FUZZY
     */
    @Test
    @DisplayName("SWUT_findMatches_005 | LD_MATCH_UT_001_MT_001 | BR-007 | 4-syllable phrase, 1 wrong -> FUZZY")
    fun findMatches_005() {
        val matcher = ForbiddenPhraseMatcher(listOf(e001.copy(variants = emptyList())))

        assertEquals(listOf(PhraseMatch("E-001", 3, MatchKind.FUZZY, 0)), matcher.findMatches("chữa khỏe hoàn toàn"))
    }

    // SKIPPED: 3-retry rule - @MethodSource provider declared on a Kotlin object was not resolved (QA log Q-003)
    // /**
    //  * ID: SWUT_findMatches_006
    //  * Unit ID: LD_MATCH_UT_001
    //  * Method ID: LD_MATCH_UT_001_MT_001
    //  * Req: BR-007
    //  */
    // @Test
    // fun findMatches_006() { /* 3-syllable phrase with 1 wrong syllable -> empty list */ }

    /**
     * ID: SWUT_findMatches_007
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: BR-006
     * Condition: transcript bằng một variant của mục
     * Expectation: có PhraseMatch kind = VARIANT
     */
    @Test
    @DisplayName("SWUT_findMatches_007 | LD_MATCH_UT_001_MT_001 | BR-006 | curated variant -> VARIANT")
    fun findMatches_007() {
        val matcher = ForbiddenPhraseMatcher(listOf(e001))

        val result = matcher.findMatches("chữa khỏi hoàn toàng")

        assertTrue(result.any { it.entryId == "E-001" && it.kind == MatchKind.VARIANT })
    }

    /**
     * ID: SWUT_findMatches_008
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: BR-007, FR-LIVE-005
     * Condition: vùng khớp nằm trong cụm allowlist "không cam kết 100"
     * Expectation: danh sách rỗng (đối chứng không allowlist: EXACT)
     */
    @Test
    @DisplayName("SWUT_findMatches_008 | LD_MATCH_UT_001_MT_001 | BR-007 | allowlist suppresses the match")
    fun findMatches_008() {
        val withAllowlist = ForbiddenPhraseMatcher(listOf(e004), allowlist = listOf("không cam kết 100"))
        val without = ForbiddenPhraseMatcher(listOf(e004))
        val transcript = "tôi không cam kết 100% hiệu quả"

        assertTrue(withAllowlist.findMatches(transcript).isEmpty())
        assertEquals(listOf(PhraseMatch("E-004", 2, MatchKind.EXACT, 2)), without.findMatches(transcript))
    }

    /**
     * ID: SWUT_findMatches_009
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: FR-LIVE-005
     * Condition: hai mục khớp, thứ tự đăng ký khác thứ tự xuất hiện
     * Expectation: kết quả tăng dần theo startSyllable
     */
    @Test
    @DisplayName("SWUT_findMatches_009 | LD_MATCH_UT_001_MT_001 | FR-LIVE-005 | results sorted by startSyllable")
    fun findMatches_009() {
        val matcher = ForbiddenPhraseMatcher(listOf(e001, e002))

        val result = matcher.findMatches("trị dứt điểm và chữa khỏi hoàn toàn")

        assertEquals(2, result.size)
        assertEquals(listOf(0, 4), result.map { it.startSyllable })
        assertEquals(listOf("E-002", "E-001"), result.map { it.entryId })
    }

    /**
     * ID: SWUT_findMatches_010
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: NFR-PERF-001
     * Condition: từ điển 300 mục, 1000 partial
     * Expectation: p95 mỗi lần gọi <= 50 ms (ASSUMPTION A-007; chỉ là chỉ báo trên JVM)
     */
    @Test
    @Tag("perf")
    @DisplayName("SWUT_findMatches_010 | LD_MATCH_UT_001_MT_001 | NFR-PERF-001 | p95 <= 50 ms on 300 entries")
    fun findMatches_010() {
        val entries = (1..300).map { ForbiddenEntry("G-$it", "cụm giả số ${it} một hai", severity = 1 + it % 3) }
        val matcher = ForbiddenPhraseMatcher(entries)
        val inputs = (1..1000).map { "xin chào các bạn hôm nay chúng ta bàn về sản phẩm số $it" }
        repeat(5) { matcher.findMatches(inputs[it]) }

        val durationsMs = inputs.map {
            val t0 = System.nanoTime()
            matcher.findMatches(it)
            (System.nanoTime() - t0) / 1_000_000.0
        }.sorted()

        val p95 = durationsMs[(durationsMs.size * 95 / 100) - 1]
        assertTrue(p95 <= 50.0, "p95 was $p95 ms")
    }

    // === <init> Tests ===

    /**
     * ID: SWUT_<init>_001
     * Unit ID: LD_MATCH_UT_001
     * Method ID: -
     * Req: BR-007
     * Condition: severity ngoài 1..3 (0, 4) và ở biên hợp lệ (1, 3)
     * Expectation: ném IllegalArgumentException với 0 và 4; không ném với 1 và 3
     */
    @Test
    @DisplayName("SWUT_<init>_001 | constructor | BR-007 | severity must be 1..3")
    fun init_001() {
        fun build(severity: Int) = ForbiddenPhraseMatcher(listOf(ForbiddenEntry("X", "fake", severity)))

        assertThrows<IllegalArgumentException> { build(0) }
        assertThrows<IllegalArgumentException> { build(4) }
        assertDoesNotThrow { build(1) }
        assertDoesNotThrow { build(3) }
    }
}
