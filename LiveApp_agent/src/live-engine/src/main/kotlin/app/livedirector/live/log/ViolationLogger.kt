package app.livedirector.live.log

import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.time.TimeSource
import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.core.violation.ViolationEvent
import app.livedirector.core.violation.ViolationRepository
import app.livedirector.live.guardian.ViolationJournal
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.coroutines.cancellation.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull

/** SIG_LiveEngine_009: longest wait for the queued writes. */
private const val FLUSH_BUDGET_MS = 2_000L
private const val SOURCE = "ViolationLogger"

/**
 * Writes the events of the armed session on the IO dispatcher, so that the alert path never waits for the disk.
 *
 * Unit ID: `CMP_LIVE_UT_005`
 */
@Singleton
public class ViolationLogger @Inject constructor(
    private val repository: ViolationRepository,
    private val techLog: GuardianTechLog,
    private val dispatchers: AppDispatchers,
    private val time: TimeSource,
) : ViolationJournal {
    private sealed interface PendingWrite {
        data class Violation(val event: ViolationEvent) : PendingWrite

        data class Mandatory(val event: MandatoryEvent) : PendingWrite
    }

    private val scope = CoroutineScope(SupervisorJob() + dispatchers.io())

    @Volatile
    private var queue: Channel<PendingWrite>? = null
    private var writer: Job? = null

    /**
     * Method ID: `CMP_LIVE_UT_005_MT_001`
     */
    public override fun start(retentionCutoffMs: Long) {
        queue?.close()
        val pending = Channel<PendingWrite>(Channel.UNLIMITED)
        queue = pending
        writer = scope.launch {
            techLog.purgeOlderThan(retentionCutoffMs)
            for (write in pending) store(write)
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_005_MT_002`
     */
    public override suspend fun record(event: ViolationEvent) {
        enqueue(PendingWrite.Violation(event))
    }

    /**
     * Method ID: `CMP_LIVE_UT_005_MT_003`
     */
    public override suspend fun recordMandatory(event: MandatoryEvent) {
        enqueue(PendingWrite.Mandatory(event))
    }

    /**
     * Closes the queue and waits at most 2 s; past that the writer still drains the queue.
     *
     * Method ID: `CMP_LIVE_UT_005_MT_004`
     */
    public override suspend fun flush() {
        queue?.close()
        queue = null
        val running = writer ?: return
        withTimeoutOrNull(FLUSH_BUDGET_MS) { running.join() }
    }

    /**
     * Method ID: `CMP_LIVE_UT_005_MT_005`
     */
    private fun enqueue(write: PendingWrite) {
        queue?.trySend(write)
    }

    /**
     * A failed write drops the event and leaves one technical log entry; the alert was already shown.
     *
     * Method ID: `CMP_LIVE_UT_005_MT_006`
     */
    private suspend fun store(write: PendingWrite) {
        try {
            when (write) {
                is PendingWrite.Violation -> repository.insert(write.event)
                is PendingWrite.Mandatory -> repository.insertMandatory(write.event)
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            val code = when (write) {
                is PendingWrite.Violation -> "violation_store_failed"
                is PendingWrite.Mandatory -> "mandatory_store_failed"
            }
            techLog.write(TechLogEntry(SOURCE, code, time.nowMs()))
        }
    }
}
