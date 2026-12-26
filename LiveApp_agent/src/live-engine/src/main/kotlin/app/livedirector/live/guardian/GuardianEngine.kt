package app.livedirector.live.guardian

import app.livedirector.asr.AsrEngine
import app.livedirector.asr.AsrState
import app.livedirector.billing.entitlement.EntitlementRepository
import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.gate.LiveSessionState
import app.livedirector.core.gate.LiveStateReader
import app.livedirector.core.gate.SessionPhase
import app.livedirector.core.keywords.PersonalKeywordStore
import app.livedirector.core.product.ProductRepository
import app.livedirector.core.session.SessionRepository
import app.livedirector.core.start.AppStartGate
import app.livedirector.core.time.TimeSource
import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.core.violation.MandatoryState
import app.livedirector.core.violation.ViolationEvent
import app.livedirector.core.violation.ViolationRepository
import app.livedirector.dict.DictionaryStore
import app.livedirector.matcher.Matcher
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MatchHit
import app.livedirector.matcher.model.RulesQuery
import app.livedirector.matcher.model.SourceLabel
import app.livedirector.matcher.rules.EffectiveRulesResolver
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.coroutines.cancellation.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.cancel
import kotlinx.coroutines.channels.BufferOverflow
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext

/** SIG_LiveEngine_002: lowest severity that raises an alert. */
private const val ALERT_SEVERITY = 2
/** SIG_LiveEngine_005: not listening longer than this turns the warnings-off flag on. */
private const val SILENCE_LIMIT_MS = 2_000L
/** Alerts kept for a slow collector before the oldest is dropped. */
private const val ALERT_BUFFER = 16
private const val NANOS_PER_SECOND = 1_000_000_000L

/**
 * The Guardian core: arms from the effective rules of a session, evaluates every ASR partial and final result, raises
 * at most one alert per result, follows the session phase and publishes the warnings-off flag.
 *
 * All mutable state is confined to the single thread of [AppDispatchers.matcher].
 *
 * Unit ID: `CMP_LIVE_UT_001`
 */
@Singleton
public class GuardianEngine @Inject constructor(
    private val startGate: AppStartGate,
    private val sessions: SessionRepository,
    private val products: ProductRepository,
    private val dictionary: DictionaryStore,
    private val personalKeywords: PersonalKeywordStore,
    private val entitlements: EntitlementRepository,
    private val resolver: EffectiveRulesResolver,
    private val matcher: Matcher,
    private val violations: ViolationRepository,
    private val tracker: MandatoryPhraseTracker,
    private val cooldown: AlertCooldown,
    private val sink: AlertSink,
    private val journal: ViolationJournal,
    private val asr: AsrEngine,
    private val liveState: LiveStateReader,
    private val time: TimeSource,
    private val dispatchers: AppDispatchers,
) {
    private enum class Mode { DISARMED, ARMING, LISTENING, PAUSED, FINISHED }

    private val alertStream = MutableSharedFlow<GuardianAlert>(
        extraBufferCapacity = ALERT_BUFFER,
        onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    private val statusState = MutableStateFlow<List<MandatoryStatus>>(emptyList())
    private val offState = MutableStateFlow(false)

    /** Keeps arm and disarm in order; never taken on the alert path. */
    private val lifecycle = Mutex()

    private var mode = Mode.DISARMED
    private var sessionId = ""
    private var index: ForbiddenIndex = ForbiddenIndex.NotReady
    private var phase: SessionPhase? = null
    private var armedAtNanos = 0L
    private var alertCount = 0L
    private var silentTooLong = false
    private var silenceTimer: Job? = null
    private var collectorScope: CoroutineScope? = null

    @Volatile
    private var milestones: Channel<GuardianMilestone>? = null

    /**
     * Loads the rules of the session and starts listening. On a read failure the engine stays disarmed.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_001`
     */
    public suspend fun arm(sessionId: String): Result<Unit> = withContext(dispatchers.matcher()) {
        lifecycle.withLock {
            if (mode != Mode.DISARMED) release()
            mode = Mode.ARMING
            statusState.value = emptyList()
            try {
                load(sessionId)
                mode = Mode.LISTENING
                startCollectors()
                Result.success(Unit)
            } catch (e: CancellationException) {
                release()
                throw e
            } catch (e: NoSuchElementException) {
                release()
                Result.failure(GuardianError.SessionNotFound())
            } catch (e: Exception) {
                release()
                Result.failure(GuardianError.RulesUnavailable(e.javaClass.simpleName))
            }
        }
    }

    /**
     * Ends the handling of an ENDED session if not yet done, releases the session and waits for the queued writes.
     * A disarm requested while an arm is loading runs after it.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_002`
     */
    public suspend fun disarm() {
        withContext(dispatchers.matcher()) {
            lifecycle.withLock {
                if (mode == Mode.DISARMED) return@withLock
                val state = liveState.state().value
                if (mode != Mode.FINISHED && state.sessionId == sessionId && state.phase == SessionPhase.ENDED) {
                    finishSession()
                }
                release()
                journal.flush()
            }
        }
    }

    /**
     * Raised alerts and reminder cards. Past alerts are not replayed.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_003`
     */
    public fun alerts(): SharedFlow<GuardianAlert> = alertStream.asSharedFlow()

    /**
     * State of every mandatory phrase of the session.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_004`
     */
    public fun mandatoryStatus(): StateFlow<List<MandatoryStatus>> = statusState.asStateFlow()

    /**
     * Queues a director milestone and returns at once; safe from any thread.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_005`
     */
    public fun onMilestone(milestone: GuardianMilestone) {
        milestones?.trySend(milestone)
    }

    /**
     * True while the forbidden-phrase warnings cannot work.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_006`
     */
    public fun warningsOff(): StateFlow<Boolean> = offState.asStateFlow()

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_007`
     */
    private suspend fun load(sessionId: String) {
        startGate.await()
        val config = sessions.config(sessionId)
        val productList = products.products(sessionId)
        val snapshot = dictionary.snapshot()
        val query = RulesQuery(
            platform = config.platform,
            categories = config.categories,
            sessionType = config.sessionType,
            dictVersion = snapshot.version,
            plan = entitlements.current().value.plan,
            sponsored = config.sponsored,
        )
        val rules = resolver.resolve(query, snapshot, personalKeywords.current().value)
        index = withContext(dispatchers.default()) { matcher.buildIndex(rules) }
        val restored = violations.mandatoryEventsFor(sessionId)
        val categories = productList.associate { it.id to it.category }
        tracker.load(MandatorySetup(rules.mandatory, categories, restored, time.nowMs(), time.elapsedNanos()))
        cooldown.clear()
        this.sessionId = sessionId
        armedAtNanos = time.elapsedNanos()
        alertCount = 0L
        journal.start(time.nowMs() - ViolationJournal.TECH_LOG_RETENTION_MS)
        statusState.value = tracker.snapshot()
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_008`
     */
    private fun startCollectors() {
        val scope = CoroutineScope(SupervisorJob() + dispatchers.matcher())
        val queue = Channel<GuardianMilestone>(Channel.UNLIMITED)
        collectorScope = scope
        milestones = queue
        scope.launch(start = CoroutineStart.UNDISPATCHED) {
            for (milestone in queue) {
                if (mode == Mode.LISTENING) apply(tracker.onMilestone(milestone, time.elapsedNanos()))
            }
        }
        scope.launch(start = CoroutineStart.UNDISPATCHED) {
            asr.partials().collect { evaluate(it.text, it.receivedAtNanos, false) }
        }
        scope.launch(start = CoroutineStart.UNDISPATCHED) {
            asr.finals().collect { evaluate(it.text, it.receivedAtNanos, true) }
        }
        scope.launch(start = CoroutineStart.UNDISPATCHED) { asr.state().collect { onAsrState(it) } }
        scope.launch(start = CoroutineStart.UNDISPATCHED) { liveState.state().collect { onPhase(it) } }
    }

    /**
     * The hot path: no I/O and no network between the text and the alert.
     *
     * Method ID: `CMP_LIVE_UT_001_MT_009`
     */
    private suspend fun evaluate(text: String, receivedAtNanos: Long, isFinal: Boolean) {
        if (mode != Mode.LISTENING) return
        val nowNanos = time.elapsedNanos()
        val hit = cooldown.select(matcher.findForbidden(text, index), nowNanos)
        if (hit != null) report(hit, receivedAtNanos, nowNanos)
        if (statusState.value.isNotEmpty()) apply(tracker.onSpeech(text, nowNanos))
        if (isFinal) cooldown.endUtterance()
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_010`
     */
    private suspend fun report(hit: MatchHit, receivedAtNanos: Long, nowNanos: Long) {
        if (hit.severity >= ALERT_SEVERITY) {
            alertCount += 1
            val alert = GuardianAlert(
                alertId = alertCount.toString(),
                entryId = hit.entryId,
                phrase = hit.matchedText,
                replacement = hit.replacement,
                severity = hit.severity,
                kind = AlertKind.FORBIDDEN,
                source = hit.source,
                receivedAtNanos = receivedAtNanos,
            )
            alertStream.tryEmit(alert)
            sink.dispatch(alert)
        }
        journal.record(
            ViolationEvent(
                sessionId = sessionId,
                entryId = hit.entryId,
                severity = hit.severity,
                atMs = time.nowMs(),
                matchedText = hit.matchedText,
                replacement = hit.replacement,
                elapsedSec = elapsedSeconds(nowNanos),
                source = hit.source,
            ),
        )
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_011`
     */
    private suspend fun apply(decisions: List<MandatoryDecision>) {
        if (decisions.isEmpty()) return
        statusState.value = tracker.snapshot()
        for (decision in decisions) {
            when (decision) {
                is MandatoryDecision.Remind -> {
                    alertCount += 1
                    val alert = GuardianAlert(
                        alertId = alertCount.toString(),
                        entryId = decision.phraseId,
                        phrase = decision.phrase,
                        replacement = null,
                        severity = 0,
                        kind = AlertKind.MANDATORY_REMINDER,
                        source = SourceLabel.DICTIONARY,
                        receivedAtNanos = time.elapsedNanos(),
                    )
                    sink.dispatch(alert)
                    alertStream.tryEmit(alert)
                    recordMandatory(decision.phraseId, MandatoryState.REMINDED)
                }
                is MandatoryDecision.Said -> recordMandatory(decision.phraseId, MandatoryState.SAID)
                is MandatoryDecision.Missed -> recordMandatory(decision.phraseId, MandatoryState.MISSED)
            }
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_012`
     */
    private suspend fun recordMandatory(phraseId: String, status: MandatoryState) {
        val elapsed = elapsedSeconds(time.elapsedNanos())
        journal.recordMandatory(MandatoryEvent(sessionId, phraseId, status, time.nowMs(), elapsed))
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_013`
     */
    private suspend fun onPhase(state: LiveSessionState) {
        if (state.sessionId != sessionId) return
        phase = state.phase
        if (mode != Mode.FINISHED) {
            when (state.phase) {
                SessionPhase.ENDED -> finishSession()
                SessionPhase.PRECHECK, SessionPhase.LIVE, SessionPhase.PAUSED_MANUAL -> mode = Mode.LISTENING
                SessionPhase.DRAFT, SessionPhase.READY, SessionPhase.PAUSED_INTERRUPTED, SessionPhase.FALLBACK,
                SessionPhase.REPORTED, SessionPhase.RECOVERABLE,
                -> mode = Mode.PAUSED
            }
        }
        updateWarningsOff()
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_014`
     */
    private fun onAsrState(state: AsrState) {
        if (state == AsrState.LISTENING) {
            silenceTimer?.cancel()
            silenceTimer = null
            silentTooLong = false
        } else if (silenceTimer == null) {
            silenceTimer = collectorScope?.launch {
                delay(SILENCE_LIMIT_MS + 1)
                silentTooLong = true
                updateWarningsOff()
            }
        }
        updateWarningsOff()
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_015`
     */
    private fun updateWarningsOff() {
        offState.value = when (phase) {
            SessionPhase.FALLBACK, SessionPhase.PAUSED_INTERRUPTED -> true
            SessionPhase.LIVE, SessionPhase.PAUSED_MANUAL -> silentTooLong
            SessionPhase.DRAFT, SessionPhase.READY, SessionPhase.PRECHECK, SessionPhase.ENDED,
            SessionPhase.REPORTED, SessionPhase.RECOVERABLE, null,
            -> false
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_016`
     */
    private suspend fun finishSession() {
        mode = Mode.FINISHED
        apply(tracker.finish())
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_017`
     */
    private fun release() {
        collectorScope?.cancel()
        collectorScope = null
        milestones?.close()
        milestones = null
        silenceTimer = null
        silentTooLong = false
        index = ForbiddenIndex.NotReady
        tracker.load(MandatorySetup(emptyList(), emptyMap(), emptyList(), 0L, 0L))
        cooldown.clear()
        phase = null
        offState.value = false
        mode = Mode.DISARMED
    }

    /**
     * Method ID: `CMP_LIVE_UT_001_MT_018`
     */
    private fun elapsedSeconds(nowNanos: Long): Int = ((nowNanos - armedAtNanos) / NANOS_PER_SECOND).toInt()
}
