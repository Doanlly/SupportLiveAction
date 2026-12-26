package app.livedirector.live.guardian

import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.core.violation.MandatoryState
import app.livedirector.live.testing.SESSION
import app.livedirector.live.testing.TPBVSK
import app.livedirector.live.testing.TPBVSK_CATEGORY
import app.livedirector.matcher.Matcher
import app.livedirector.matcher.index.PhraseIndexBuilder
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MandatoryTrigger
import app.livedirector.matcher.normalize.TextNormalizer
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test

/** Rules of the mandatory phrases. SYNTHETIC TEST DATA. */
class MandatoryPhraseTrackerTest {
    private val normalizer = TextNormalizer()
    private val tracker = MandatoryPhraseTracker(Matcher(normalizer, PhraseIndexBuilder(normalizer)))
    private val start = 100_000_000_000L
    private val wall = 1_800_000_000_000L

    private val first = MandatoryRule("M1", TPBVSK, TPBVSK_CATEGORY, MandatoryTrigger.PER_PRODUCT, 15, "all")
    private val second =
        MandatoryRule("M2", "quảng cáo giả lập số hai", TPBVSK_CATEGORY, MandatoryTrigger.EVERY_N_MIN, 15, "all")
    private val opening =
        MandatoryRule("M3", "câu mở đầu giả lập", TPBVSK_CATEGORY, MandatoryTrigger.SESSION_START, null, "all")

    private fun load(restored: List<MandatoryEvent> = emptyList(), nowMs: Long = wall) {
        val categories = mapOf("P1" to TPBVSK_CATEGORY, "P2" to "khac")
        tracker.load(MandatorySetup(listOf(opening, first, second), categories, restored, nowMs, start))
    }

    private fun at(ms: Long): Long = start + ms * 1_000_000L

    private fun product(id: String) = GuardianMilestone(MilestoneKind.PRODUCT_CHANGE, id, null, null)

    private fun repeatOf(id: String) = GuardianMilestone(MilestoneKind.REPEAT, null, null, id)

    private fun status(id: String): MandatoryState = tracker.snapshot().single { it.phraseId == id }.status

    @Before
    fun setUp() {
        load()
    }

    @Test
    fun oneCardAtATimeAndTheOtherPhraseStaysPending() {
        assertEquals(listOf(MandatoryDecision.Remind("M1", TPBVSK)), tracker.onMilestone(product("P1"), at(0)))
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(product("P1"), at(1)))
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(repeatOf("M2"), at(2)))
        assertEquals(MandatoryState.PENDING, status("M2"))
        assertEquals(listOf(MandatoryDecision.Missed("M1")), tracker.finish())
        assertEquals(emptyList<MandatoryDecision>(), tracker.finish())
    }

    @Test
    fun sessionStartPhrasesAreNeverReminded() {
        assertEquals("M1", (tracker.onMilestone(product("P1"), at(0)).single() as MandatoryDecision.Remind).phraseId)
        load()
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(repeatOf("M3"), at(0)))
    }

    @Test
    fun productOfAnotherCategoryRemindsNothing() {
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(product("P2"), at(0)))
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(product("unknown"), at(0)))
    }

    @Test
    fun categoryOfTheMilestoneWinsOverTheProductTable() {
        val milestone = GuardianMilestone(MilestoneKind.PRODUCT_CHANGE, "P2", TPBVSK_CATEGORY, null)
        assertEquals(1, tracker.onMilestone(milestone, at(0)).size)
    }

    @Test
    fun fourteenOfSeventeenSyllablesIsSaidAndThirteenIsNot() {
        val thirteen = "Thực phẩm này không phải là thuốc và không có tác dụng thay"
        assertEquals(emptyList<MandatoryDecision>(), tracker.onSpeech(thirteen, at(0)))
        assertEquals(1, tracker.onSpeech("$thirteen thế", at(100)).size)
    }

    @Test
    fun partialsOfOneUtteranceGiveOneSaid() {
        val decisions = (0L..3_000L step 500).flatMap { tracker.onSpeech(TPBVSK, at(it)) }
        assertEquals(listOf(MandatoryDecision.Said("M1", hadCard = false)), decisions)
    }

    @Test
    fun saidAgainAfterTenQuietSeconds() {
        tracker.onSpeech(TPBVSK, at(0))
        assertEquals(1, tracker.onSpeech(TPBVSK, at(10_000)).size)
    }

    @Test
    fun dueAtExactlyFifteenMinutes() {
        tracker.onSpeech(TPBVSK, at(0))
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(repeatOf("M1"), at(899_999)))
        assertEquals(1, tracker.onMilestone(repeatOf("M1"), at(900_000)).size)
    }

    private fun event(state: MandatoryState, agoMs: Long) = MandatoryEvent(SESSION, "M1", state, wall - agoMs, 0)

    @Test
    fun restoredSaidKeepsItsAge() {
        load(listOf(event(MandatoryState.SAID, 600_000)))
        assertEquals(MandatoryState.SAID, status("M1"))
        assertEquals(emptyList<MandatoryDecision>(), tracker.onMilestone(repeatOf("M1"), at(299_999)))
        assertEquals(1, tracker.onMilestone(repeatOf("M1"), at(300_000)).size)
    }

    @Test
    fun restoredReminderHasNoCardButStillCountsAsMissed() {
        load(listOf(event(MandatoryState.REMINDED, 60_000)))
        assertEquals(MandatoryState.REMINDED, status("M1"))
        assertEquals(listOf(MandatoryDecision.Missed("M1")), tracker.finish())
        load(listOf(event(MandatoryState.REMINDED, 60_000)))
        assertEquals(1, tracker.onMilestone(repeatOf("M1"), at(0)).size)
    }

    @Test
    fun latestStoredEventWins() {
        load(listOf(event(MandatoryState.SAID, 1_000), event(MandatoryState.REMINDED, 5_000)))
        assertEquals(MandatoryState.SAID, status("M1"))
    }
}
