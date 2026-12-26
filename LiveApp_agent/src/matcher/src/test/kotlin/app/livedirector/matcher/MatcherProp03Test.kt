package app.livedirector.matcher

import app.livedirector.matcher.model.AlignCursor
import app.livedirector.matcher.model.AlignRequest
import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MatchBasis
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.PersonalKeyword
import app.livedirector.matcher.model.Plan
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.SourceLabel
import org.junit.Assert.assertEquals
import org.junit.Test

/*
 * PROP-03 M1 to M6 (approved by the project owner on 2026-12-24). The phrases are SYNTHETIC TEST DATA.
 * Every group also holds the texts that must still match, so that fewer false alarms do not become misses.
 */
class MatcherProp03Test {

    private fun found(term: String, text: String, matchMode: MatchMode = MatchMode.EXACT_SYLLABLE): List<String> =
        matcher.findForbidden(text, indexOf(entry(term, matchMode = matchMode))).map { it.matchedText }

    private fun assertNoHit(term: String, vararg texts: String) {
        for (text in texts) assertEquals("$term in: $text", emptyList<String>(), found(term, text))
    }

    private fun assertHit(term: String, text: String, matched: String) =
        assertEquals("$term in: $text", listOf(matched), found(term, text))

    // ---------------------------------------------------------------- M1: numbers match whole

    @Test
    fun m1TermDoesNotMatchTheStartOfALongerNumber() {
        assertNoHit(
            "số 1",
            "mã số 100",
            "mã số 100 nhé",
            "mã số một trăm",
            "mã số một trăm linh năm",
            "mã số 1.000",
            "mã số một nghìn",
            "mã số một ngàn",
            "mã số một triệu",
            "mã số 1 triệu",
            "mã số một tỷ",
            "bản số 1,5 mới ra",
            "bản số 1.5 mới ra",
            "bản số một phẩy năm",
            "mã số một mươi",
            "size số một rưỡi",
        )
        assertNoHit("top 10", "top mười lăm", "top 15", "top mười một", "top mười nghìn")
        assertNoHit("top 20", "top hai mươi mốt", "top hai mươi lăm", "top 21")
        assertNoHit("số 2", "mã số hai lăm", "mã số hai mốt", "mã số hai tư", "mã số hai trăm")
        assertNoHit("giảm 1 triệu", "giảm một triệu hai", "giảm 1 triệu rưỡi", "giảm một triệu ba trăm nghìn")
        assertNoHit("giảm 1 triệu", "giảm 1 triệu 200 nghìn", "giảm 1 triệu 2 trăm")
        assertNoHit("giảm một trăm", "giảm một trăm hai", "giảm một trăm mười nghìn", "giảm một trăm năm mươi")
        assertNoHit("giảm 1 triệu", "giảm một triệu một", "giảm một triệu một thôi", "giảm một triệu một đồng")
        assertNoHit("giảm 1 triệu", "giảm một triệu một trăm nghìn", "giảm một triệu mốt nha các chị")
        assertNoHit("top 10", "top mười một thương hiệu", "top mười một trong số đó")
    }

    @Test
    fun m1TermDoesNotMatchTheEndOfALongerNumber() {
        assertNoHit("1 đổi 1", "11 đổi 1", "hai mươi mốt đổi một", "1,1 đổi 1", "mười một đổi một")
        assertNoHit("7 ngày trắng da", "27 ngày trắng da", "hai mươi bảy ngày trắng da", "0,7 ngày trắng da")
        assertNoHit("5 triệu một tháng", "hai trăm linh năm triệu một tháng", "15 triệu một tháng")
        assertNoHit("100 đơn", "1.100 đơn", "một nghìn một trăm đơn", "1100 đơn")
        assertNoHit("5 kg mỡ", "nghìn lẻ 5 kg mỡ", "một trăm linh năm kg mỡ")
    }

    @Test
    fun m1NumbersThatEndHereStillMatch() {
        assertHit("số 1", "đứng số 1", "số 1")
        assertHit("số 1", "chúng tôi là số một thị trường", "số một")
        assertHit("số 1", "bên em số một năm nay", "số một")
        assertHit("số 1", "số một ba miền", "số một")
        assertHit("số 1", "số một không đối thủ", "số một")
        assertHit("số 1", "số 1, 2 năm liền", "số 1")
        assertHit("số 1", "số 1 100% chính hãng", "số 1")
        assertHit("số 1", "số một tỷ lệ hài lòng cao", "số một")
        assertHit("số 1", "đứng số một trăm phần trăm luôn, là số 1", "số 1")
        assertHit("top 10", "top mười năm nay", "top mười")
        assertHit("top 10", "top 10 sản phẩm", "top 10")
        assertHit("số 2", "mẫu số hai tư vấn cho chị", "số hai")
        assertHit("cam kết 100", "cam kết 100% nhé", "cam kết 100")
        assertHit("giảm 1 triệu", "giảm 1 triệu 3 ngày đầu", "giảm 1 triệu")
        assertHit("giảm 1 triệu", "giảm một triệu hai ngày thôi", "giảm một triệu")
        assertHit("giảm một trăm", "giảm một trăm năm nay", "giảm một trăm")
    }

    @Test
    fun m1TheWordOneAfterANumberOpensANewPhrase() {
        assertHit("giá 99 nghìn", "giá 99 nghìn một trong những mẫu bán chạy", "giá 99 nghìn")
        assertHit("giá 99 nghìn", "giá chín mươi chín nghìn một cặp", "giá chín mươi chín nghìn")
        assertHit("giảm 1 triệu", "giảm một triệu một set", "giảm một triệu")
        assertHit("giảm 500 nghìn", "giảm 500 nghìn một thùng luôn", "giảm 500 nghìn")
        assertHit("top 10", "top mười một trong những thương hiệu", "top mười")
        assertHit("top 20", "top hai mươi một trong các shop", "top hai mươi")
    }

    @Test
    fun m1ANumberWrittenInDigitsIsComplete() {
        assertHit("top 10", "đứng top 10 một trong những thương hiệu", "top 10")
        assertHit("top 20", "top 20 tư vấn viên", "top 20")
        assertNoHit("top 21", "top 20 một trong những")
        assertNoHit("top 24", "top 20 tư vấn viên")
        assertHit("giảm 1.500 đồng", "giảm 1 nghìn 500 đồng", "giảm 1 nghìn 500 đồng")
        assertHit("giảm 1.500 đồng", "giảm 1 nghìn 5 trăm đồng", "giảm 1 nghìn 5 trăm đồng")
    }

    @Test
    fun m1AClaimAfterAPriceStillMatches() {
        assertHit("7 ngày trắng da", "giá 100.000 7 ngày trắng da", "7 ngày trắng da")
        assertHit("7 ngày trắng da", "giá 100 nghìn 7 ngày trắng da", "7 ngày trắng da")
        assertHit("7 ngày trắng da", "chỉ một trăm nghìn bảy ngày trắng da", "bảy ngày trắng da")
        assertHit("1 đổi 1", "199 nghìn 1 đổi 1", "1 đổi 1")
        assertHit("1 đổi 1", "chỉ một trăm nghìn một đổi một", "một đổi một")
        assertHit("100% chính hãng", "giá 100 nghìn 100% chính hãng", "100% chính hãng")
        assertHit("100 đơn", "chỉ 100 nghìn 100 đơn đầu tiên", "100 đơn")
        val spoken = "giá một trăm nghìn một trăm phần trăm chính hãng"
        assertHit("100% chính hãng", spoken, "một trăm phần trăm chính hãng")
        assertHit("không hiệu quả hoàn tiền", "giá một nghìn không hiệu quả hoàn tiền", "không hiệu quả hoàn tiền")
    }

    // ---------------------------------------------------------------- M2: "%" is "phần trăm"

    @Test
    fun m2PercentNeedsBothSyllables() {
        for (mode in MatchMode.entries) {
            for (text in listOf("cam kết 100 phần quà", "cam kết một trăm phần quà", "cam kết 100", "cam kết 10%")) {
                assertEquals("$mode: $text", emptyList<String>(), found("cam kết 100%", text, mode))
            }
        }
        assertNoHit("giảm 50%", "giảm 50 phần quà", "giảm 150%", "giảm 50 trăm")
        assertNoHit("100%", "một trăm phần thưởng", "100 phần")
    }

    @Test
    fun m2PercentMatchesEveryWayToWriteIt() {
        assertHit("cam kết 100%", "mình cam kết 100% nhé", "cam kết 100%")
        assertHit("cam kết 100%", "cam kết 100 % nhé", "cam kết 100 %")
        assertHit("cam kết 100%", "cam kết 100 phần trăm", "cam kết 100 phần trăm")
        assertHit("cam kết 100%", "cam kết một trăm phần trăm", "cam kết một trăm phần trăm")
        assertHit("cam kết một trăm phần trăm", "cam kết 100%!", "cam kết 100%")
        assertHit("cam kết 100%", "cam ket 100%", "cam ket 100%")
        assertHit("giảm 50%", "giảm 50%nhé", "giảm 50%")
    }

    @Test
    fun m2FuzzyNeverReplacesANumberOrPercent() {
        val fuzzy = MatchMode.FUZZY
        assertEquals(emptyList<String>(), found("giảm 20% mỡ thừa", "giảm 30% mỡ thừa", fuzzy))
        assertEquals(emptyList<String>(), found("giảm 20% mỡ thừa", "giảm 20 phần quà mỡ thừa", fuzzy))
        assertEquals(emptyList<String>(), found("giảm ba cân ngay", "giảm vài cân ngay", fuzzy))
        assertEquals(emptyList<String>(), found("cam kết giảm cân", "cam kết giảm một trăm", fuzzy))
        assertEquals(listOf("giảm 20% mỡ bụng"), found("giảm 20% mỡ thừa", "giảm 20% mỡ bụng", fuzzy))
        assertEquals(listOf("xả 20% mỡ thừa"), found("giảm 20% mỡ thừa", "xả 20% mỡ thừa", fuzzy))
        assertEquals(listOf("chẳng cần uống thuốc"), found("không cần uống thuốc", "chẳng cần uống thuốc", fuzzy))
    }

    // ---------------------------------------------------------------- M3: both readings of a digit number

    @Test
    fun m3DigitTermMatchesBothReadings() {
        for (word in listOf("mười lăm", "mười năm", "15")) {
            assertHit("đổi trả 15 ngày", "đổi trả $word ngày", "đổi trả $word ngày")
        }
        for (word in listOf("hai mươi mốt", "hai mươi một", "21")) assertHit("21 ngày", "$word ngày", "$word ngày")
        for (word in listOf("hai mươi tư", "hai mươi bốn")) assertHit("24 giờ", "$word giờ", "$word giờ")
        for (word in listOf("hai mươi lăm", "hai mươi năm")) assertHit("25 phút", "$word phút", "$word phút")
        for (word in listOf("một trăm linh năm", "một trăm lẻ năm")) assertHit("105 ca", "$word ca", "$word ca")
        for (word in listOf("năm nghìn", "năm ngàn", "5 ngàn", "5 nghìn", "5.000")) {
            assertHit("5000 đơn", "$word đơn", "$word đơn")
        }
        assertHit("giảm 15 cân", "giam muoi lam can", "giam muoi lam can")
    }

    @Test
    fun m3DigitTextMatchesWordTerms() {
        assertHit("mười lăm ngày", "15 ngày", "15 ngày")
        assertHit("mười năm ngày", "15 ngày", "15 ngày")
        assertHit("hai mươi một ngày", "21 ngày", "21 ngày")
        assertHit("hai mươi mốt ngày", "21 ngày", "21 ngày")
        assertHit("một ngàn đơn", "1000 đơn", "1000 đơn")
        assertHit("một trăm lẻ năm ca", "105 ca", "105 ca")
    }

    @Test
    fun m3OtherReadingsDoNotTurnYearsIntoNumbers() {
        assertNoHit("bảo hành 10 năm", "bảo hành 15 tháng", "bảo hành mười lăm tháng")
        assertNoHit("bảo hành 15", "bảo hành 10 năm")
        assertHit("bảo hành 10 năm", "bảo hành 10 năm", "bảo hành 10 năm")
        assertHit("bảo hành 10 năm", "bảo hành mười năm", "bảo hành mười năm")
        assertHit("bảo hành 15 năm", "bảo hành 15 năm", "bảo hành 15 năm")
        assertNoHit("giá bán lẻ rẻ", "giá bán linh rẻ")
    }

    @Test
    fun m3CoverageAndAlignmentAcceptBothReadings() {
        val phrase = mandatory("r", "đổi trả trong 15 ngày")
        for (word in listOf("mười lăm", "mười năm", "15")) {
            assertEquals(word, 1.0, matcher.coverage("đổi trả trong $word ngày", phrase).ratio, 0.0)
        }

        val script = listOf(SentenceUnit(0, "Còn đúng 25 suất thôi", "b"), SentenceUnit(1, "cả nhà ơi", "b"))
        for (word in listOf("hai mươi lăm", "hai mươi năm")) {
            val result = aligner.align(AlignRequest("còn đúng $word suất", script, AlignCursor(0, 0)))
            assertEquals(word, AlignCursor(0, 6), result.cursor)
            assertEquals(6, result.consecutiveSyllables)
        }
    }

    // ---------------------------------------------------------------- M4: keyword on a dictionary row

    private val row = entry(
        "tốt nhất",
        severity = 2,
        id = "D1",
        replacement = "được nhiều khách yêu thích",
        variants = listOf("tốt nhứt"),
    )
    private val allowed = listOf(AllowRule("D1", "giá tốt nhất tuần"))
    private val snapshot = DictionarySnapshot(12, listOf(row), allowed, emptyList())

    private fun resolve(level: Int?, plan: Plan = Plan.PRO_MONTH, phrase: String = "Tốt Nhất!"): EffectiveRules =
        resolver.resolve(query(plan = plan), snapshot, listOf(PersonalKeyword("P1", phrase, level, "owner")))

    private fun assertRowKept(rules: EffectiveRules, severity: Int) {
        val merged = rules.entries.single()
        assertEquals("D1", merged.entryId)
        assertEquals(severity, merged.severity)
        assertEquals(row.variants, merged.variants)
        assertEquals(row.replacement, merged.replacement)
        assertEquals(snapshot.allowlist, rules.allowlist)
        val index: ForbiddenIndex = matcher.buildIndex(rules)
        assertEquals(1, matcher.findForbidden("kem tốt nhứt", index).size)
        assertEquals(0, matcher.findForbidden("đây là giá tốt nhất tuần", index).size)
    }

    @Test
    fun m4HigherPersonalLevelRaisesTheDictionaryRow() {
        val rules = resolve(3)

        assertRowKept(rules, 3)
        assertEquals(SourceLabel.PERSONAL, rules.entries.single().source)
        // A-SP-39: the live caller skips telemetry by the source of the hit, so the raised row must say PERSONAL.
        val hit = matcher.findForbidden("kem tốt nhất", matcher.buildIndex(rules)).single()
        assertEquals("D1" to SourceLabel.PERSONAL, hit.entryId to hit.source)
        assertEquals(0, rules.excludedInvalidPersonal)
    }

    @Test
    fun m4LowerOrEqualPersonalLevelChangesNothing() {
        for (level in listOf(1, 2, null)) {
            val rules = resolve(level)

            assertRowKept(rules, 2)
            assertEquals(SourceLabel.DICTIONARY, rules.entries.single().source)
        }
    }

    @Test
    fun m4KeywordBringsBackARowNarrowedByThePlan() {
        for ((level, severity) in listOf(1 to 2, 3 to 3)) {
            val rules = resolve(level, Plan.FREE)

            assertRowKept(rules, severity)
            assertEquals(SourceLabel.PERSONAL, rules.entries.single().source)
            assertEquals(0, rules.excludedByPlan)
        }
        assertEquals(1, resolve(3, Plan.FREE, "từ khác").excludedByPlan)
    }

    @Test
    fun m4CollisionUsesTheWaysToSayANumber() {
        fun collides(dictionary: String, keyword: String): Boolean {
            val rows = listOf(entry(dictionary, severity = 2, id = "D"))
            val terms = DictionarySnapshot(12, rows, emptyList(), emptyList())
            val personal = listOf(PersonalKeyword("P", keyword, 3, "owner"))
            return resolver.resolve(query(), terms, personal).entries.map { it.entryId } == listOf("D")
        }

        assertEquals(true, collides("cam kết 100%", "cam kết một trăm phần trăm"))
        assertEquals(true, collides("21 ngày", "hai mươi một ngày"))
        assertEquals(true, collides("hai mươi một ngày", "21 ngày"))
        assertEquals(true, collides("bảo hành 10 năm", "bảo hành mười năm"))
        assertEquals(false, collides("bảo hành 10 năm", "bảo hành 15"))
        assertEquals(false, collides("bảo hành 15", "bảo hành 10 năm"))
        assertEquals(false, collides("cam kết 100%", "cam kết 100"))
    }

    @Test
    fun m4ANewDigitKeywordKeepsItsReadings() {
        val rules = resolver.resolve(query(), sampleSnapshot, listOf(PersonalKeyword("P", "Giảm 15 cân", 3, "owner")))
        val index = matcher.buildIndex(rules)

        assertEquals(1, matcher.findForbidden("giảm mười năm cân", index).size)
        assertEquals(1, matcher.findForbidden("giảm mười lăm cân", index).size)
        assertEquals("giảm 15 cân", rules.entries.last().phrase)
    }

    // ---------------------------------------------------------------- M5: tone mark position

    @Test
    fun m5OldAndNewToneMarkPositionsAreOne() {
        assertHit("da khoẻ đẹp", "làm da khỏe đẹp", "da khỏe đẹp")
        assertHit("da khỏe đẹp", "làm da khoẻ đẹp", "da khoẻ đẹp")
        assertHit("hòa tan mỡ", "HOÀ TAN MỠ", "HOÀ TAN MỠ")
        assertHit("thủy sản sạch", "thuỷ sản sạch", "thuỷ sản sạch")
        val decomposed = java.text.Normalizer.normalize("hoà tan mỡ", java.text.Normalizer.Form.NFD)
        assertHit("hòa tan mỡ", decomposed, decomposed)
        val spoken = normalizer.normalize("Thuỷ khoẻ hoà xoè uỷ quý quỳnh hoàn khuỷu").syllables.map { it.accented }
        assertEquals("thủy khỏe hòa xòe ủy quý quỳnh hoàn khuỷu", spoken.joinToString(" "))
    }

    @Test
    fun m5DuplicateRowsAndKeywordsMeet() {
        val terms = listOf(entry("hoà tan", severity = 2, id = "a"), entry("hòa tan", id = "b", rowId = 2))
        val rules = resolver.resolve(query(), DictionarySnapshot(12, terms, emptyList(), emptyList()), emptyList())
        assertEquals(listOf("b"), rules.entries.map { it.entryId })

        val personal = listOf(PersonalKeyword("P", "hoà tan", 1, "owner"))
        val merged = resolver.resolve(query(), DictionarySnapshot(12, terms, emptyList(), emptyList()), personal)
        assertEquals(listOf("b"), merged.entries.map { it.entryId })
    }

    // ---------------------------------------------------------------- M6: a short run is scored 0.7, 1

    @Test
    fun m6OneUnaccentedSyllableScoresPointSevenWithRunOne() {
        val result = aligner.align(AlignRequest("chao", sampleScript, AlignCursor(0, 0)))

        assertEquals(0.7, result.score, 0.0)
        assertEquals(1, result.consecutiveSyllables)
        assertEquals(AlignCursor(0, 0), result.cursor)
    }

    @Test
    fun unaccentedMatchKeepsItsBasisWithNumbers() {
        val hit = matcher.findForbidden("het mun sau 3 ngay", indexOf(entry("hết mụn sau 3 ngày"))).single()

        assertEquals(MatchBasis.UNACCENTED, hit.basis)
    }
}
