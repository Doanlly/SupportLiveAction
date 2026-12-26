package app.livedirector.matcher

import app.livedirector.matcher.model.AlignCursor
import app.livedirector.matcher.model.AlignRequest
import app.livedirector.matcher.model.AlignStatus
import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.MatchBasis
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.MoveSource
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.SessionType
import app.livedirector.matcher.model.StepDirection
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Design decisions of the SDD that no SRS scenario covers. The QA Log entry is named in each test. */
class MatcherDesignTest {

    private fun spoken(text: String): String = normalizer.normalize(text).syllables.joinToString(" ") { it.accented }

    /** A-025: the first reading of a number is the standard one; the second is kept beside it (PROP-03 M3). */
    @Test
    fun numbersAreReadWithTheStandardReadingFirst() {
        assertEquals("không", spoken("0"))
        assertEquals("mười", spoken("10"))
        assertEquals("mười lăm", spoken("15"))
        assertEquals("hai mươi mốt", spoken("21"))
        assertEquals("năm", normalizer.normalize("15").syllables.last().alternate)
        assertEquals("một", normalizer.normalize("21").syllables.last().alternate)
        assertEquals("tư", normalizer.normalize("24").syllables.last().alternate)
        assertEquals(listOf("ngàn", "lẻ"), normalizer.normalize("1005").syllables.mapNotNull { it.alternate })
        assertEquals(emptyList<String>(), normalizer.normalize("mười lăm").syllables.mapNotNull { it.alternate })
        // joinsNext: this syllable and the next one belong to one number; "phần trăm" and a year are not one.
        fun joins(text: String) = normalizer.normalize(text).syllables.map { if (it.joinsNext) 1 else 0 }
        assertEquals(listOf(0, 1, 1, 1, 0, 0), joins("mã 105 nhé"))
        assertEquals(listOf(0, 1, 1, 1, 0, 0), joins("mã một trăm linh năm nhé"))
        assertEquals(listOf(1, 0, 0, 0, 0, 0, 0), joins("100% và 10 năm"))
        assertEquals("một trăm linh năm", spoken("105"))
        assertEquals("một trăm mười", spoken("110"))
        assertEquals("một nghìn không trăm linh năm", spoken("1005"))
        assertEquals("một trăm chín mươi chín nghìn", spoken("199.000"))
        assertEquals("một nghìn hai trăm", spoken("1,200"))
        assertEquals("chín trăm chín mươi chín nghìn chín trăm chín mươi chín", spoken("999999"))
    }

    /** A-005: longer numbers, leading zeros and mixed tokens keep their written form. */
    @Test
    fun otherDigitStringsStayAsWritten() {
        assertEquals("1000000", spoken("1000000"))
        assertEquals("0901234567", spoken("0901234567"))
        assertEquals("05", spoken("05"))
        assertEquals("199k", spoken("199k"))
        assertEquals("hai năm", spoken("2,5"))
        assertEquals("một trăm", spoken("100."))
        assertEquals("1000000", normalizer.normalize("1000000").tokens.single().digitForm)
    }

    /** A-008: overlapping spans of one entry are one occurrence with the strongest basis. */
    @Test
    fun overlappingSpansOfOneEntryAreOneHit() {
        val index = indexOf(entry("trị dứt điểm", variants = listOf("dứt điểm luôn", "trị dứt")))

        val hit = matcher.findForbidden("kem trị dứt điểm luôn", index).single()

        assertEquals(MatchBasis.EXACT, hit.basis)
        assertEquals("trị dứt điểm", hit.matchedText)
    }

    /** A-008: separate occurrences and different entries are all returned, by position then severity. */
    @Test
    fun hitsAreOrderedByPositionThenSeverity() {
        val index = indexOf(entry("tốt nhất", severity = 2, id = "a"), entry("tốt nhất thị trường", id = "b"))

        val hits = matcher.findForbidden("tốt nhất thị trường, tốt nhất", index)

        assertEquals(listOf("b" to 0, "a" to 0, "a" to 21), hits.map { it.entryId to it.startChar })
    }

    /** A-009: an unaccented text is also checked against the unaccented form of the allowlist context. */
    @Test
    fun allowlistWorksForUnaccentedText() {
        val index = indexOf(entry("cam kết 100%", id = "C"), allow = listOf(AllowRule("C", "không cam kết 100%")))

        assertEquals(0, matcher.findForbidden("ben minh khong cam ket mot tram phan tram", index).size)
        assertEquals(1, matcher.findForbidden("ben minh cam ket mot tram phan tram", index).size)
    }

    /** A-007: fuzzy allows one substituted syllable only, and only for a fuzzy term. */
    @Test
    fun fuzzyRejectsTwoWrongSyllablesAndExactModeTerms() {
        val fuzzy = indexOf(entry("không cần uống thuốc", matchMode = MatchMode.FUZZY))
        val exact = indexOf(entry("không cần uống thuốc"))

        assertEquals(0, matcher.findForbidden("không cần uốn thuộc", fuzzy).size)
        assertEquals(0, matcher.findForbidden("không cần uống", fuzzy).size)
        assertEquals(0, matcher.findForbidden("không cần uốn thuốc", exact).size)
        assertEquals(1, matcher.findForbidden("chẳng cần uống thuốc", fuzzy).size)
    }

    /** A-017: a duplicate row keeps the allowlist contexts of the rows it replaces. */
    @Test
    fun allowlistOfAReplacedDuplicateMovesToTheWinner() {
        val snapshot = DictionarySnapshot(
            12,
            listOf(entry("duy nhất", severity = 2, id = "17", rowId = 17), entry("duy nhất", id = "21", rowId = 21)),
            listOf(AllowRule("17", "chỉ còn duy nhất hôm nay")),
            emptyList(),
        )

        val result = resolver.resolve(query(), snapshot, emptyList())

        assertEquals(listOf(AllowRule("21", "chỉ còn duy nhất hôm nay")), result.allowlist)
        assertEquals(0, matcher.findForbidden("chỉ còn duy nhất hôm nay", matcher.buildIndex(result)).size)
    }

    /** SAD A-F05-132: the cooperation disclosure needs a sponsored review session. */
    @Test
    fun sponsoredDisclosureOnlyForSponsoredReview() {
        val disclosure = mandatory("H", "Đây là nội dung hợp tác quảng cáo").copy(sponsoredOnly = true)
        val snapshot = DictionarySnapshot(12, emptyList(), emptyList(), listOf(disclosure))
        fun ids(type: SessionType, sponsored: Boolean) =
            resolver.resolve(query(sessionType = type, sponsored = sponsored), snapshot, emptyList()).mandatory.size

        assertEquals(1, ids(SessionType.REVIEW, true))
        assertEquals(0, ids(SessionType.REVIEW, false))
        assertEquals(0, ids(SessionType.SALES, true))
    }

    /** A-014: a finished script stays finished until the user steps back. */
    @Test
    fun finishedScriptStaysFinishedUntilStepBack() {
        val end = AlignCursor(2, 8)

        val forward = aligner.step(end, StepDirection.FORWARD, sampleScript)
        assertEquals(AlignStatus.SCRIPT_FINISHED, forward.status)
        assertEquals(end, forward.cursor)
        assertEquals(MoveSource.NONE, forward.movedBy)
        assertNull(forward.completedSentenceIndex)
        assertEquals(AlignCursor(1, 0), aligner.step(end, StepDirection.BACK, sampleScript).cursor)
    }

    /** A-013: the last syllable of the script finishes it by alignment too. */
    @Test
    fun alignmentThroughTheLastSyllableFinishesTheScript() {
        val result = aligner.align(AlignRequest("điểm nổi bật", sampleScript, AlignCursor(2, 5)))

        assertEquals(AlignCursor(2, 8), result.cursor)
        assertEquals(AlignStatus.SCRIPT_FINISHED, result.status)
        assertEquals(2, result.completedSentenceIndex)
    }

    /** A-013: passing both sentences of the window reports the later one. */
    @Test
    fun passingBothWindowSentencesReportsTheLater() {
        val script = listOf("một hai", "ba bốn", "năm sáu").mapIndexed { i, text -> SentenceUnit(i, text, "b") }

        val result = aligner.align(AlignRequest("một hai ba bốn", script, AlignCursor(0, 0)))

        assertEquals(AlignCursor(2, 0), result.cursor)
        assertEquals(1, result.completedSentenceIndex)
    }

    /** A-015: a sentence without syllables is skipped and a pointer outside the script is brought into range. */
    @Test
    fun emptySentencesAndStaleCursorsAreSafe() {
        val script = listOf("!!!", "chào mọi người").mapIndexed { i, text -> SentenceUnit(i, text, "b") }

        val result = aligner.align(AlignRequest("chào mọi người", script, AlignCursor.NONE))
        assertEquals(AlignCursor(1, 3), result.cursor)
        val stale = aligner.step(AlignCursor(99, 99), StepDirection.BACK, sampleScript)
        assertEquals(AlignCursor(1, 0), stale.cursor)
    }

    /** A-010: the coverage span is limited to twice the phrase length. */
    @Test
    fun coverageIgnoresSyllablesSpreadFurtherThanTheSpan() {
        val phrase = mandatory("x", "một hai ba")

        assertEquals(1.0, matcher.coverage("một x hai x ba", phrase).ratio, 0.0)
        assertEquals(0.667, matcher.coverage("một x x x x hai x x x x ba", phrase).ratio, 0.0)
        assertEquals(1, matcher.coverage("một x x x x x x hai x x x x x x ba", phrase).matchedSyllables)
    }

    /** A-005: a unit written against a grouped number does not stop the number from being read. */
    @Test
    fun unitAfterAGroupedNumberIsItsOwnToken() {
        assertEquals("một trăm chín mươi chín nghìn đ", spoken("199.000đ"))
        assertEquals("một nghìn hai trăm ml", spoken("1,200ml"))
        assertEquals(listOf(0 to 7, 7 to 8), normalizer.normalize("199.000đ").tokens.map { it.startChar to it.endChar })
    }

    /** A-015: stepping passes over a sentence without syllables, and finishing reports the sentence that was read. */
    @Test
    fun stepAndAlignSkipAnEmptySentenceInTheMiddle() {
        val script = listOf("một hai ba", "!!!", "bốn năm sáu").mapIndexed { i, text -> SentenceUnit(i, text, "b") }

        val aligned = aligner.align(AlignRequest("một hai ba", script, AlignCursor(0, 0)))
        assertEquals(AlignCursor(2, 0), aligned.cursor)
        assertEquals(0, aligned.completedSentenceIndex)
        assertEquals(AlignCursor(2, 0), aligner.step(AlignCursor(0, 0), StepDirection.FORWARD, script).cursor)
        assertEquals(AlignCursor(0, 0), aligner.step(AlignCursor(2, 1), StepDirection.BACK, script).cursor)
    }

    /** A-015: a cursor outside the script is pulled into it, also when the pointer does not move. */
    @Test
    fun outOfRangeCursorIsPulledIntoTheScript() {
        val finished = aligner.align(AlignRequest("hoàn toàn khác", sampleScript, AlignCursor(7, 40)))
        assertEquals(AlignCursor(2, 8), finished.cursor)
        assertEquals(AlignStatus.SCRIPT_FINISHED, finished.status)

        val start = aligner.align(AlignRequest("hoàn toàn khác", sampleScript, AlignCursor.NONE))
        assertEquals(AlignCursor(0, 0), start.cursor)
        assertEquals(AlignStatus.NOT_ALIGNED, start.status)

        val stepped = aligner.step(AlignCursor(2, 40), StepDirection.FORWARD, sampleScript)
        assertEquals(AlignCursor(2, 8), stepped.cursor)
        assertEquals(MoveSource.NONE, stepped.movedBy)
    }

    /** A-010: an empty phrase or text gives a ratio of 0. */
    @Test
    fun coverageOfEmptyInputsIsZero() {
        assertEquals(0.0, matcher.coverage("một", mandatory("x", "!!")).ratio, 0.0)
        assertEquals(0.0, matcher.coverage("", mandatory("x", "một hai")).ratio, 0.0)
    }
}
