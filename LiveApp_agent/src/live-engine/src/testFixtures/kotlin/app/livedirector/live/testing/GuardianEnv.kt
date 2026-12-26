package app.livedirector.live.testing

import app.livedirector.asr.AsrFinal
import app.livedirector.asr.AsrPartial
import app.livedirector.asr.AsrState
import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.gate.SessionPhase
import app.livedirector.core.time.TimeSource
import app.livedirector.core.violation.ViolationRepository
import app.livedirector.live.alert.AlertDispatcher
import app.livedirector.live.guardian.AlertCooldown
import app.livedirector.live.guardian.GuardianAlert
import app.livedirector.live.guardian.GuardianEngine
import app.livedirector.live.guardian.GuardianMilestone
import app.livedirector.live.guardian.MandatoryPhraseTracker
import app.livedirector.live.guardian.MilestoneKind
import app.livedirector.live.log.GuardianTechLog
import app.livedirector.live.log.ViolationLogger
import app.livedirector.matcher.Matcher
import app.livedirector.matcher.index.PhraseIndexBuilder
import app.livedirector.matcher.normalize.TextNormalizer
import app.livedirector.matcher.rules.EffectiveRulesResolver
import java.io.File
import java.nio.file.Files
import java.util.PriorityQueue
import kotlin.coroutines.CoroutineContext
import kotlin.coroutines.resume
import kotlinx.coroutines.CancellableContinuation
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Delay
import kotlinx.coroutines.DisposableHandle
import kotlinx.coroutines.InternalCoroutinesApi
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch

/** Single-threaded dispatcher with a virtual clock; nothing runs until the test asks for it. */
@OptIn(InternalCoroutinesApi::class)
public class VirtualDispatcher : CoroutineDispatcher(), Delay {
    private class Timer(val at: Long, val order: Long, val block: Runnable)

    private val ready = ArrayDeque<Runnable>()
    private val timers = PriorityQueue<Timer>(compareBy<Timer> { it.at }.thenBy { it.order })
    private var order = 0L

    /** Virtual milliseconds since the start of the test. */
    public var nowMs: Long = 0
        private set

    override fun dispatch(context: CoroutineContext, block: Runnable) {
        ready.addLast(block)
    }

    override fun scheduleResumeAfterDelay(timeMillis: Long, continuation: CancellableContinuation<Unit>) {
        val timer = Timer(nowMs + timeMillis, order++, Runnable { continuation.resume(Unit) })
        timers.add(timer)
        continuation.invokeOnCancellation { timers.remove(timer) }
    }

    override fun invokeOnTimeout(timeMillis: Long, block: Runnable, context: CoroutineContext): DisposableHandle {
        val timer = Timer(nowMs + timeMillis, order++, block)
        timers.add(timer)
        return DisposableHandle { timers.remove(timer) }
    }

    /** Runs everything that is ready now. */
    public fun runCurrent() {
        while (ready.isNotEmpty()) ready.removeFirst().run()
    }

    /** Moves the virtual clock forward, running the timers that expire on the way. */
    public fun advanceBy(ms: Long) {
        val target = nowMs + ms
        runCurrent()
        while (true) {
            val next = timers.peek()
            if (next == null || next.at > target) break
            timers.poll()
            nowMs = next.at
            next.block.run()
            runCurrent()
        }
        nowMs = target
        runCurrent()
    }
}

/** The real Guardian components wired to the fakes. */
public class GuardianHarness(
    public val dispatchers: AppDispatchers,
    public val time: TimeSource,
) {
    public val logDir: File = Files.createTempDirectory("guardian-test").toFile()
    public val asr: FakeAsr = FakeAsr()
    public val live: FakeLiveState = FakeLiveState()
    public val sessions: FakeSessions = FakeSessions()
    public val dictionary: FakeDictionary = FakeDictionary()
    public val keywords: FakeKeywords = FakeKeywords()
    public val entitlements: FakeEntitlements = FakeEntitlements()
    public val auth: FakeAuth = FakeAuth()
    public val startGate: FakeStartGate = FakeStartGate()
    public val settings: FakeSettings = FakeSettings()
    public val haptic: RecordingHaptic = RecordingHaptic()
    public val dao: InMemoryDao = InMemoryDao()

    private val normalizer = TextNormalizer()
    public val matcher: Matcher = Matcher(normalizer, PhraseIndexBuilder(normalizer))
    public val repository: ViolationRepository = ViolationRepository(dao, auth, time, dispatchers)
    public val techLog: GuardianTechLog = GuardianTechLog(logDir, dispatchers, time)
    public val logger: ViolationLogger = ViolationLogger(repository, techLog, dispatchers, time)
    public val engine: GuardianEngine = GuardianEngine(
        startGate,
        sessions,
        FakeProducts(sessions),
        dictionary,
        keywords,
        entitlements,
        EffectiveRulesResolver(normalizer),
        matcher,
        repository,
        MandatoryPhraseTracker(matcher),
        AlertCooldown(),
        AlertDispatcher(settings, haptic),
        logger,
        asr,
        live,
        time,
        dispatchers,
    )

    /** Lines of the technical log. */
    public fun techLogLines(): List<String> =
        logDir.listFiles().orEmpty().sortedBy { it.name }.flatMap { it.readLines() }

    public fun deleteFiles() {
        logDir.deleteRecursively()
    }
}

/** [GuardianHarness] on one [VirtualDispatcher], with helpers that keep the tests short. */
public class GuardianEnv {
    public val clock: VirtualDispatcher = VirtualDispatcher()
    public val time: FakeTime = FakeTime({ clock.nowMs }, { BASE_NANOS + clock.nowMs * NANOS_PER_MS })
    public val harness: GuardianHarness = GuardianHarness(TestDispatchers(clock, clock, clock, clock), time)
    public val engine: GuardianEngine = harness.engine

    /** Alerts published by the engine. */
    public val alerts: MutableList<GuardianAlert> = mutableListOf()

    /** Exceptions that escaped a coroutine; a test must end with none. */
    public val failures: MutableList<Throwable> = mutableListOf()

    private val scope = CoroutineScope(SupervisorJob() + clock)

    init {
        Thread.currentThread().uncaughtExceptionHandler =
            Thread.UncaughtExceptionHandler { _, error -> failures.add(error) }
        scope.launch { engine.alerts().collect { alerts.add(it) } }
        clock.runCurrent()
    }

    /** Runs a suspend call to completion without moving the clock. */
    public fun <T> call(block: suspend () -> T): T {
        var result: Result<T>? = null
        scope.launch { result = runCatching { block() } }
        clock.runCurrent()
        return checkNotNull(result) { "the call is still suspended" }.getOrThrow()
    }

    /** Arms the session, then publishes the LIVE phase. */
    public fun armLive(): GuardianEnv {
        call { engine.arm(SESSION).getOrThrow() }
        phase(SessionPhase.LIVE)
        return this
    }

    public fun partial(text: String) {
        check(harness.asr.partialFlow.tryEmit(AsrPartial(text, time.elapsedNanos())))
        clock.runCurrent()
    }

    public fun finalResult(text: String) {
        check(harness.asr.finalFlow.tryEmit(AsrFinal(text, time.elapsedNanos())))
        clock.runCurrent()
    }

    public fun asrState(state: AsrState) {
        harness.asr.stateFlow.value = state
        clock.runCurrent()
    }

    public fun phase(phase: SessionPhase, sessionId: String = SESSION) {
        harness.live.to(phase, sessionId)
        clock.runCurrent()
    }

    public fun repeatMilestone(phraseId: String = "M_TPBVSK") {
        engine.onMilestone(GuardianMilestone(MilestoneKind.REPEAT, null, null, phraseId))
        clock.runCurrent()
    }

    public fun productMilestone(productId: String) {
        engine.onMilestone(GuardianMilestone(MilestoneKind.PRODUCT_CHANGE, productId, null, null))
        clock.runCurrent()
    }

    public fun advance(ms: Long) {
        clock.advanceBy(ms)
    }

    /** Stops the collectors of the test and removes its files. */
    public fun close() {
        call { engine.disarm() }
        scope.cancel()
        clock.runCurrent()
        harness.deleteFiles()
    }

    private companion object {
        const val BASE_NANOS = 5_000_000_000L
        const val NANOS_PER_MS = 1_000_000L
    }
}
