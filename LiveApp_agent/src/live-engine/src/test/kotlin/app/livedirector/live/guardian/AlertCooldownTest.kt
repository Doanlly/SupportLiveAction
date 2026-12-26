package app.livedirector.live.guardian

import app.livedirector.matcher.model.MatchBasis
import app.livedirector.matcher.model.MatchHit
import app.livedirector.matcher.model.SourceLabel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Cooldown and continuing sighting on cumulative partials (A-F08-123, A-F08-210). */
class AlertCooldownTest {
    private val cooldown = AlertCooldown()

    private fun at(ms: Long): Long = 1_000_000_000L + ms * 1_000_000L

    private fun hit(id: String, severity: Int = 3, start: Int = 0, allowlisted: Boolean = false): MatchHit = MatchHit(
        entryId = id,
        severity = severity,
        matchedText = id,
        startChar = start,
        endChar = start + id.length,
        replacement = null,
        source = SourceLabel.DICTIONARY,
        allowlisted = allowlisted,
        basis = MatchBasis.values().first(),
    )

    private fun select(ms: Long, vararg hits: MatchHit): String? = cooldown.select(hits.toList(), at(ms))?.entryId

    @Test
    fun windowIsHalfOpenAtTenSeconds() {
        assertEquals("a", select(0, hit("a")))
        cooldown.endUtterance()
        assertNull(select(9_999, hit("a")))
        cooldown.endUtterance()
        assertEquals("a", select(10_000, hit("a")))
    }

    @Test
    fun growingPartialsRaiseOnce() {
        val raised = (0L..15_000L step 500).mapNotNull { select(it, hit("a")) }
        assertEquals(listOf("a"), raised)
    }

    @Test
    fun aNewOccurrenceAfterTheWindowIsRaised() {
        assertEquals("a", select(0, hit("a")))
        for (ms in 500L..10_500L step 500) assertNull(select(ms, hit("a")))
        assertEquals("a", select(11_000, hit("a"), hit("a", start = 40)))
    }

    @Test
    fun aNewOccurrenceInsideTheWindowIsNotRaised() {
        assertEquals("a", select(0, hit("a")))
        assertNull(select(3_000, hit("a"), hit("a", start = 40)))
    }

    @Test
    fun aGapOfMoreThanTwoSecondsEndsTheSighting() {
        assertEquals("a", select(0, hit("a")))
        for (ms in 1_000L..9_000L step 1_000) select(ms, hit("a"))
        assertEquals("a", select(11_001, hit("a")))
    }

    @Test
    fun aFinalResultEndsTheUtterance() {
        assertEquals("a", select(0, hit("a")))
        for (ms in 1_000L..10_000L step 1_000) select(ms, hit("a"))
        cooldown.endUtterance()
        assertEquals("a", select(10_500, hit("a")))
    }

    @Test
    fun highestSeverityThenFirstInTheText() {
        assertEquals("b", select(0, hit("a", severity = 2, start = 0), hit("b", severity = 3, start = 9)))
        cooldown.clear()
        assertEquals("c", select(0, hit("d", start = 9), hit("c", start = 2)))
    }

    @Test
    fun theOneNotChosenIsRaisedByTheNextResult() {
        assertEquals("a", select(0, hit("a"), hit("b", start = 9)))
        assertEquals("b", select(300, hit("a"), hit("b", start = 9)))
        assertNull(select(600, hit("a"), hit("b", start = 9)))
    }

    @Test
    fun allowlistedHitsAreIgnoredAndStartNoWindow() {
        assertNull(select(0, hit("a", allowlisted = true)))
        assertEquals("a", select(100, hit("a")))
    }

    @Test
    fun clearForgetsEverything() {
        assertEquals("a", select(0, hit("a")))
        cooldown.clear()
        assertEquals("a", select(100, hit("a")))
    }
}
