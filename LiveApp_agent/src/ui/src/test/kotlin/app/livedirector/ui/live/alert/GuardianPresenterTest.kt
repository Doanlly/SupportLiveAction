package app.livedirector.ui.live.alert

import app.livedirector.live.testing.GuardianEnv
import app.livedirector.live.testing.SESSION
import app.livedirector.live.testing.TPBVSK
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

/** Timers and attach / detach of the pane. SYNTHETIC TEST DATA. */
class GuardianPresenterTest {
    private lateinit var env: GuardianEnv
    private lateinit var presenter: GuardianPresenter

    private val pane: AlertUiState get() = presenter.state().value

    @Before
    fun setUp() {
        env = GuardianEnv()
        presenter = GuardianPresenter(env.engine, env.harness.dispatchers)
        env.armLive()
        attach()
    }

    @After
    fun tearDown() {
        detach()
        env.close()
        assertEquals(emptyList<Throwable>(), env.failures)
    }

    private fun attach() {
        presenter.onEvent(AlertUiEvent.PaneAttached(SESSION))
        env.clock.runCurrent()
    }

    private fun detach() {
        presenter.onEvent(AlertUiEvent.PaneDetached)
        env.clock.runCurrent()
    }

    @Test
    fun aNewBannerRestartsItsTimer() {
        env.finalResult("trị dứt điểm")
        env.advance(4_000)
        env.finalResult("cam kết 100%")
        env.advance(4_999)
        assertEquals("cam kết 100%", pane.banner?.phrase)
        env.advance(1)
        assertNull(pane.banner)
    }

    @Test
    fun severityTwoReplacesTheBannerButKeepsTheRedBorder() {
        env.finalResult("trị dứt điểm")
        env.advance(1_000)
        env.finalResult("tốt nhất")
        assertEquals(BannerStyle.SEVERITY_2, pane.banner?.style)
        assertNotNull(pane.border)
        env.advance(2_000)
        assertNull(pane.border)
        env.advance(1_000)
        assertNull(pane.banner)
    }

    @Test
    fun detachedPaneShowsNothingAndMissesNoNewAlertOnceBack() {
        env.finalResult("trị dứt điểm")
        detach()
        assertEquals(AlertUiState(), pane)
        attach()
        assertNull("a past alert is not replayed", pane.banner)
        env.finalResult("chữa khỏi")
        assertEquals("chữa khỏi", pane.banner?.phrase)
    }

    @Test
    fun anOpenCardSurvivesDetach() {
        env.repeatMilestone()
        detach()
        attach()
        assertEquals("M_TPBVSK", pane.card?.phraseId)
    }

    @Test
    fun aCardSaidWhileDetachedIsTickedOnReturn() {
        env.repeatMilestone()
        detach()
        env.finalResult(TPBVSK)
        attach()
        assertEquals(true, pane.card?.checked)
        env.advance(3_000)
        assertNull(pane.card)
    }

    @Test
    fun aCardOfAnEarlierArmIsRemoved() {
        env.repeatMilestone()
        detach()
        env.call { env.engine.disarm() }
        env.harness.dao.mandatory.clear()
        env.armLive()
        attach()
        assertNull(pane.card)
    }

    @Test
    fun attachingTwiceShowsOneAlertOnce() {
        attach()
        env.finalResult("trị dứt điểm")
        env.advance(5_000)
        assertNull(pane.banner)
    }
}
