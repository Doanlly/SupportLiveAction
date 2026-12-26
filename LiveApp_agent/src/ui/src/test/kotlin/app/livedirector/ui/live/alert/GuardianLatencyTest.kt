package app.livedirector.ui.live.alert

import app.livedirector.asr.AsrPartial
import app.livedirector.core.gate.SessionPhase
import app.livedirector.live.testing.FakeTime
import app.livedirector.live.testing.GuardianHarness
import app.livedirector.live.testing.SESSION
import app.livedirector.live.testing.TPBVSK_CATEGORY
import app.livedirector.live.testing.TestDispatchers
import app.livedirector.live.testing.syntheticDictionary
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MandatoryTrigger
import java.util.concurrent.Executors
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Time from an ASR partial to the alert and to the pane state, with real threads.
 *
 * THE NUMBERS ARE FROM THE PC (JVM) THAT RUNS THE TEST, NOT FROM A PHONE. They say nothing about NFR-PERF-001 on a
 * device, and do not include speech recognition or drawing. SYNTHETIC TEST DATA.
 */
class GuardianLatencyTest {
    private val syllables = listOf(
        "an", "bình", "cao", "dài", "êm", "gọn", "hay", "im", "kỹ", "lạ", "mới", "nhanh", "ổn", "phải", "quý", "rõ",
        "sáng", "to", "vui", "xinh", "yên", "đẹp",
    )

    private fun largeDictionary() = syntheticDictionary().let { base ->
        val template = base.entries.first()
        val extra = (0 until EXTRA_TERMS).map { n ->
            val phrase = "${syllables[n % syllables.size]} ${syllables[n / syllables.size % syllables.size]} giả"
            template.copy(entryId = "X$n", phrase = phrase, rowId = 100L + n, replacement = null)
        }
        val rules = (1..4).map { n ->
            val phrase = "câu bắt buộc giả lập số $n dùng để đo thời gian xử lý của ứng dụng"
            MandatoryRule("M_EXTRA_$n", phrase, TPBVSK_CATEGORY, MandatoryTrigger.PER_PRODUCT, 15, "all")
        }
        base.copy(entries = base.entries + extra, mandatory = base.mandatory + rules)
    }

    private fun percentile(sorted: List<Long>, p: Int): String =
        "%.3f".format(sorted[(sorted.size * p / 100).coerceAtMost(sorted.size - 1)] / 1_000_000.0)

    private fun report(name: String, samples: List<Long>) {
        val sorted = samples.sorted()
        println(
            "PC-JVM $name ms: p50=${percentile(sorted, 50)} p95=${percentile(sorted, 95)} " +
                "p99=${percentile(sorted, 99)} max=${percentile(sorted, 100)} (n=${sorted.size})",
        )
    }

    @OptIn(ExperimentalCoroutinesApi::class)
    @Test
    fun partialToAlertAndToPaneOnThePc() {
        val main = Executors.newSingleThreadExecutor().asCoroutineDispatcher()
        val matcherThread = Dispatchers.Default.limitedParallelism(1)
        val dispatchers = TestDispatchers(main, Dispatchers.IO, Dispatchers.Default, matcherThread)
        val origin = System.nanoTime()
        val time = FakeTime({ (System.nanoTime() - origin) / 1_000_000 }, { System.nanoTime() })
        val harness = GuardianHarness(dispatchers, time)
        harness.dictionary.current = largeDictionary()
        val presenter = GuardianPresenter(harness.engine, dispatchers)
        val watchers = CoroutineScope(Dispatchers.Unconfined)
        var alertSeen = CompletableDeferred<Long>()
        var paneSeen = CompletableDeferred<Long>()
        var lastShown: String? = null
        val filler = (0 until 30).joinToString(" ") { syllables[(it * 7) % syllables.size] }
        val text = "xin chào cả nhà $filler bên em trị dứt điểm"
        val toAlert = mutableListOf<Long>()
        val toPane = mutableListOf<Long>()
        try {
            runBlocking {
                val armStart = System.nanoTime()
                harness.engine.arm(SESSION).getOrThrow()
                val armMs = (System.nanoTime() - armStart) / 1_000_000
                println("PC-JVM arm (rules + index of ${EXTRA_TERMS + 6} terms) ms: $armMs")
                harness.live.to(SessionPhase.LIVE)
                launch(main) { presenter.onEvent(AlertUiEvent.PaneAttached(SESSION)) }.join()
                watchers.launch(start = CoroutineStart.UNDISPATCHED) {
                    harness.engine.alerts().collect { alertSeen.complete(System.nanoTime()) }
                }
                watchers.launch(start = CoroutineStart.UNDISPATCHED) {
                    presenter.state().collect { state ->
                        val id = state.banner?.alertId
                        if (id != null && id != lastShown) {
                            lastShown = id
                            paneSeen.complete(System.nanoTime())
                        }
                    }
                }
                repeat(WARMUP + SAMPLES) { i ->
                    alertSeen = CompletableDeferred()
                    paneSeen = CompletableDeferred()
                    time.nanoOffset += BEYOND_COOLDOWN_NANOS
                    val sent = System.nanoTime()
                    check(harness.asr.partialFlow.tryEmit(AsrPartial(text, time.elapsedNanos())))
                    val (alertAt, paneAt) = withTimeout(5_000) { alertSeen.await() to paneSeen.await() }
                    if (i >= WARMUP) {
                        toAlert.add(alertAt - sent)
                        toPane.add(paneAt - sent)
                    }
                }
                launch(main) { presenter.onEvent(AlertUiEvent.PaneDetached) }.join()
                harness.engine.disarm()
            }
        } finally {
            watchers.cancel()
            main.close()
            harness.deleteFiles()
        }
        println("PC-JVM text: ${text.split(" ").size} syllables, ${EXTRA_TERMS + 6} terms, 5 mandatory phrases")
        report("partial -> alert", toAlert)
        report("partial -> pane state", toPane)
        assertTrue(toPane.sorted()[SAMPLES * 95 / 100] < BUDGET_NANOS)
    }

    private companion object {
        const val EXTRA_TERMS = 400
        const val WARMUP = 300
        const val SAMPLES = 1_000
        const val BEYOND_COOLDOWN_NANOS = 11_000_000_000L
        const val BUDGET_NANOS = 300_000_000L
    }
}
