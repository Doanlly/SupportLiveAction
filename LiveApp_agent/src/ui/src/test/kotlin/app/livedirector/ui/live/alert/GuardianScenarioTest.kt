package app.livedirector.ui.live.alert

import app.livedirector.asr.AsrState
import app.livedirector.core.gate.SessionPhase
import app.livedirector.core.settings.FeedbackSettings
import app.livedirector.core.settings.HapticLevel
import app.livedirector.live.testing.GuardianEnv
import app.livedirector.live.testing.SESSION
import app.livedirector.live.testing.TPBVSK
import app.livedirector.matcher.model.PersonalKeyword
import app.livedirector.matcher.model.SourceLabel
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

/**
 * One test per SRS scenario of F08, end to end: ASR text to Guardian engine to pane state and stored events. The
 * drawing itself (colours, position, flash rate) is not tested: AlertOverlay is not written. SYNTHETIC TEST DATA.
 */
class GuardianScenarioTest {
    private lateinit var env: GuardianEnv
    private lateinit var presenter: GuardianPresenter

    private val pane: AlertUiState get() = presenter.state().value
    private val events get() = env.harness.dao.violations
    private val mandatory get() = env.harness.dao.mandatory.map { it.status }
    private val pulses get() = env.harness.haptic.pulses

    @Before
    fun setUp() {
        env = GuardianEnv()
        presenter = GuardianPresenter(env.engine, env.harness.dispatchers)
    }

    @After
    fun tearDown() {
        presenter.onEvent(AlertUiEvent.PaneDetached)
        env.close()
        assertEquals(emptyList<Throwable>(), env.failures)
    }

    private fun attach() {
        presenter.onEvent(AlertUiEvent.PaneAttached(SESSION))
        env.clock.runCurrent()
    }

    private fun live() {
        env.armLive()
        attach()
    }

    private fun personal(level: Int) {
        env.harness.keywords.flow.value = listOf(PersonalKeyword("K_SHOP", "shop đối thủ", level, "guest"))
    }

    /** Banner, border, one pulse and one stored event of a severity 3 alert, then the two timers. */
    private fun assertRedAlert(entryId: String, phrase: String, replacement: String?, personalLabel: Boolean = false) {
        assertEquals(BorderUi(flashing = true), pane.border)
        val banner = checkNotNull(pane.banner)
        assertEquals(BannerStyle.SEVERITY_3, banner.style)
        assertEquals(phrase, banner.phrase)
        assertEquals(replacement, banner.replacement)
        assertEquals(personalLabel, banner.personalLabel)
        assertEquals(listOf(HapticLevel.MEDIUM), pulses)
        assertEquals(1, events.size)
        assertEquals(entryId, events.single().entryId)
        assertEquals(3, events.single().severity)
        assertEquals(phrase, events.single().matchedText)
        assertEquals("guest", events.single().ownerId)
        env.advance(2_999)
        assertNotNull(pane.border)
        env.advance(1)
        assertNull(pane.border)
        env.advance(1_999)
        assertNotNull(pane.banner)
        env.advance(1)
        assertNull(pane.banner)
    }

    private fun assertYellowBanner(phrase: String, replacement: String?, personalLabel: Boolean) {
        assertNull(pane.border)
        val banner = checkNotNull(pane.banner)
        assertEquals(BannerStyle.SEVERITY_2, banner.style)
        assertEquals(phrase, banner.phrase)
        assertEquals(replacement, banner.replacement)
        assertEquals(personalLabel, banner.personalLabel)
        assertTrue(pulses.isEmpty())
        assertEquals(1, events.size)
        assertEquals(2, events.single().severity)
        env.advance(2_999)
        assertNotNull(pane.banner)
        env.advance(1)
        assertNull(pane.banner)
    }

    private fun assertNothingRaised() {
        assertEquals(0, env.alerts.size)
        assertNull(pane.border)
        assertNull(pane.banner)
        assertTrue(pulses.isEmpty())
    }

    // ------------------------------------------------------------ LD_GuardianAlert_UC_001

    @Test
    fun uc001_main001_severityThreeFromPartial() {
        env.call { env.engine.arm(SESSION).getOrThrow() }
        env.phase(SessionPhase.LIVE)
        attach()
        env.partial("bên em trị dứt điểm luôn")
        assertRedAlert("T_TRI", "trị dứt điểm", "hỗ trợ cải thiện")
    }

    @Test
    fun uc001_alternate001_severityTwoYellowNoVibration() {
        live()
        env.partial("đây là hàng tốt nhất")
        assertYellowBanner("tốt nhất", "được nhiều khách yêu thích", personalLabel = false)
    }

    @Test
    fun uc001_alternate002_severityOneRecordedOnly() {
        live()
        env.partial("hôm nay siêu rẻ")
        assertNothingRaised()
        assertNull(pane.card)
        assertEquals(1, events.single().severity)
    }

    @Test
    fun uc001_alternate003_severityThreeFromFinal() {
        live()
        env.finalResult("dùng là chữa khỏi")
        assertRedAlert("T_CHUA", "chữa khỏi", "hỗ trợ cải thiện")
    }

    @Test
    fun uc001_alternate004_offline() {
        // No component of the path has a network dependency: the engine is wired without any network port.
        live()
        env.partial("trị dứt điểm")
        assertRedAlert("T_TRI", "trị dứt điểm", "hỗ trợ cải thiện")
    }

    @Test
    fun uc001_alternate005_resumeAfterInterruption() {
        live()
        env.phase(SessionPhase.PAUSED_INTERRUPTED)
        env.asrState(AsrState.RESTARTING)
        env.partial("trị dứt điểm")
        env.advance(5_000)
        assertNothingRaised()
        assertTrue(pane.warningsOff)
        env.phase(SessionPhase.LIVE)
        env.asrState(AsrState.LISTENING)
        assertTrue(!pane.warningsOff)
        assertNothingRaised()
        env.partial("trị dứt điểm")
        assertRedAlert("T_TRI", "trị dứt điểm", "hỗ trợ cải thiện")
    }

    @Test
    fun uc001_alternate006_vibrationOff() {
        env.harness.settings.flow.value = FeedbackSettings(false, HapticLevel.MEDIUM, false)
        live()
        env.partial("trị dứt điểm")
        assertNotNull(pane.border)
        assertEquals("trị dứt điểm", pane.banner?.phrase)
        assertTrue(pulses.isEmpty())
        assertEquals(1, events.size)
    }

    @Test
    fun uc001_alternate007_personalKeywordLevelTwo() {
        personal(2)
        live()
        env.partial("qua shop đối thủ mà xem")
        assertEquals(SourceLabel.PERSONAL.name, events.single().source)
        assertYellowBanner("shop đối thủ", null, personalLabel = true)
    }

    @Test
    fun uc001_alternate008_personalKeywordLevelThree() {
        personal(3)
        live()
        env.partial("qua shop đối thủ mà xem")
        assertEquals(SourceLabel.PERSONAL.name, events.single().source)
        assertRedAlert("K_SHOP", "shop đối thủ", null, personalLabel = true)
    }

    @Test
    fun uc001_exception001_fallbackPaused() {
        live()
        env.phase(SessionPhase.FALLBACK)
        assertTrue(pane.warningsOff)
        env.partial("trị dứt điểm")
        assertNothingRaised()
        assertEquals(0, events.size)
    }

    @Test
    fun uc001_exception002_interruptedPaused() {
        live()
        env.phase(SessionPhase.PAUSED_INTERRUPTED)
        assertTrue(pane.warningsOff)
        env.partial("trị dứt điểm")
        env.finalResult("trị dứt điểm")
        assertNothingRaised()
        assertEquals(0, events.size)
    }

    @Test
    fun uc001_exception003_storeFailure() {
        live()
        env.harness.dao.failInserts = true
        env.partial("trị dứt điểm")
        assertEquals("trị dứt điểm", pane.banner?.phrase)
        assertNotNull(pane.border)
        assertEquals(0, events.size)
        val log = env.harness.techLogLines()
        assertEquals(1, log.size)
        assertTrue(log.single().endsWith("\tViolationLogger\tviolation_store_failed"))
        assertTrue("no matched text in the technical log", !log.single().contains("trị"))
    }

    @Test
    fun uc001_exception004_notListeningMoreThanTwoSeconds() {
        live()
        env.asrState(AsrState.RESTARTING)
        env.advance(2_000)
        assertTrue(!pane.warningsOff)
        env.advance(500)
        assertTrue(pane.warningsOff)
        env.asrState(AsrState.LISTENING)
        assertTrue(!pane.warningsOff)
    }

    // ------------------------------------------------------------ LD_GuardianAlert_UC_002

    @Test
    fun uc002_main001_repeatWithinTenSeconds() {
        live()
        env.finalResult("trị dứt điểm")
        env.advance(5_000)
        env.partial("trị dứt điểm")
        assertEquals(1, env.alerts.size)
        assertEquals(1, events.size)
        assertEquals(listOf(HapticLevel.MEDIUM), pulses)
        assertNull(pane.banner)
    }

    @Test
    fun uc002_alternate001_otherTermWithinTenSeconds() {
        live()
        env.finalResult("trị dứt điểm")
        env.advance(4_000)
        env.partial("cam kết 100%")
        assertEquals("cam kết 100%", pane.banner?.phrase)
        assertEquals("nhiều khách phản hồi tích cực", pane.banner?.replacement)
        assertEquals(listOf("T_TRI", "T_CAMKET"), events.map { it.entryId })
        env.advance(5_000)
        env.partial("trị dứt điểm")
        assertEquals(2, env.alerts.size)
    }

    @Test
    fun uc002_alternate002_allowlistedContext() {
        live()
        env.partial("bên mình không cam kết 100% đâu")
        assertNothingRaised()
        assertEquals(0, events.size)
    }

    @Test
    fun uc002_edge001_alertAgainAtExactlyTenSeconds() {
        live()
        env.finalResult("trị dứt điểm")
        env.advance(9_999)
        env.finalResult("trị dứt điểm")
        assertEquals(1, env.alerts.size)
        env.advance(1)
        env.partial("trị dứt điểm")
        assertEquals(2, env.alerts.size)
        assertEquals(2, events.size)
    }

    @Test
    fun uc002_edge002_oneSyllableNearMiss() {
        live()
        env.partial("cái face này")
        env.partial("cái fate này")
        assertNothingRaised()
        assertEquals(0, events.size)
    }

    // ------------------------------------------------------------ LD_MandatoryPhrase_UC_001

    private fun assertCardShown() {
        assertEquals(ReminderCardUi("M_TPBVSK", TPBVSK, checked = false), pane.card)
        assertEquals(listOf("REMINDED"), mandatory)
        assertTrue("a reminder never vibrates", pulses.isEmpty())
    }

    @Test
    fun mandatory_main001_cardAtRepeatMilestone() {
        live()
        env.repeatMilestone()
        assertCardShown()
        env.advance(60_000)
        assertNotNull(pane.card)
    }

    @Test
    fun mandatory_alternate001_cardAtProductChange() {
        live()
        env.productMilestone("P_OTHER")
        assertNull(pane.card)
        env.productMilestone("P_TPBVSK")
        assertCardShown()
    }

    @Test
    fun mandatory_alternate002_cardTickedThenRemoved() {
        live()
        env.repeatMilestone()
        env.partial(TPBVSK)
        assertEquals(true, pane.card?.checked)
        env.finalResult(TPBVSK)
        assertEquals(listOf("REMINDED", "SAID"), mandatory)
        env.advance(2_999)
        assertNotNull(pane.card)
        env.advance(1)
        assertNull(pane.card)
    }

    @Test
    fun mandatory_alternate003_saidWithoutCard() {
        live()
        env.partial(TPBVSK)
        assertNull(pane.card)
        assertEquals(listOf("SAID"), mandatory)
    }

    @Test
    fun mandatory_alternate004_saidTenMinutesAgo() {
        live()
        env.finalResult(TPBVSK)
        env.advance(10 * 60_000L)
        env.repeatMilestone()
        env.productMilestone("P_TPBVSK")
        assertNull(pane.card)
        assertEquals(listOf("SAID"), mandatory)
    }

    @Test
    fun mandatory_alternate005_missedAtSessionEnd() {
        live()
        env.repeatMilestone()
        env.phase(SessionPhase.ENDED)
        assertEquals(listOf("REMINDED", "MISSED"), mandatory)
        assertNull(pane.card)
        env.call { env.engine.disarm() }
        assertEquals(listOf("REMINDED", "MISSED"), mandatory)
    }

    @Test
    fun mandatory_edge001_exactlyFifteenMinutes() {
        live()
        env.finalResult(TPBVSK)
        env.advance(15 * 60_000L - 1)
        env.repeatMilestone()
        assertNull(pane.card)
        env.advance(1)
        env.repeatMilestone()
        assertNotNull(pane.card)
        assertEquals(listOf("SAID", "REMINDED"), mandatory)
    }

    @Test
    fun mandatory_edge002_fourteenOfSeventeenSyllables() {
        live()
        env.repeatMilestone()
        env.partial("Thực phẩm này không phải là thuốc và không có tác dụng thay thế")
        assertEquals(true, pane.card?.checked)
        assertEquals(listOf("REMINDED", "SAID"), mandatory)
    }

    @Test
    fun mandatory_edge003_thirteenOfSeventeenSyllables() {
        live()
        env.repeatMilestone()
        env.partial("Thực phẩm này không phải là thuốc và không có tác dụng thay")
        env.advance(5_000)
        assertEquals(false, pane.card?.checked)
        assertEquals(listOf("REMINDED"), mandatory)
    }

    @Test
    fun mandatory_exception001_noReminderWhilePaused() {
        live()
        env.phase(SessionPhase.FALLBACK)
        env.repeatMilestone()
        env.productMilestone("P_TPBVSK")
        env.phase(SessionPhase.LIVE)
        assertNull(pane.card)
        assertEquals(emptyList<String>(), mandatory)
    }
}
