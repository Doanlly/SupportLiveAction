package app.livedirector.live.testing

import app.livedirector.asr.AsrEngine
import app.livedirector.asr.AsrFinal
import app.livedirector.asr.AsrPartial
import app.livedirector.asr.AsrState
import app.livedirector.billing.entitlement.Entitlement
import app.livedirector.billing.entitlement.EntitlementRepository
import app.livedirector.core.auth.AuthRepository
import app.livedirector.core.dispatch.AppDispatchers
import app.livedirector.core.feedback.HapticPlayer
import app.livedirector.core.gate.LiveSessionState
import app.livedirector.core.gate.LiveStateReader
import app.livedirector.core.gate.SessionPhase
import app.livedirector.core.keywords.PersonalKeywordStore
import app.livedirector.core.product.ProductRecord
import app.livedirector.core.product.ProductRepository
import app.livedirector.core.session.ProductRef
import app.livedirector.core.session.SessionConfig
import app.livedirector.core.session.SessionRepository
import app.livedirector.core.settings.AppSettingsStore
import app.livedirector.core.settings.FeedbackSettings
import app.livedirector.core.settings.HapticLevel
import app.livedirector.core.start.AppStartGate
import app.livedirector.core.time.TimeSource
import app.livedirector.core.violation.GuardianEventDao
import app.livedirector.core.violation.MandatoryEventEntity
import app.livedirector.core.violation.ViolationEventEntity
import app.livedirector.dict.DictionaryStore
import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MandatoryTrigger
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.PersonalKeyword
import app.livedirector.matcher.model.Plan
import app.livedirector.matcher.model.Platform
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.SessionType
import app.livedirector.matcher.model.SourceLabel
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow

/*
 * SYNTHETIC TEST DATA AND FAKES. The phrases are the illustrative examples of the SRS scenarios of F08 (and one
 * severity 1 term invented for the test). They are not a real dictionary and carry no legal statement.
 */

/** Session used by the tests. */
public const val SESSION: String = "session-1"

/** Mandatory phrase of the SRS examples (BR-008), 17 syllables. */
public const val TPBVSK: String =
    "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"

/** Synthetic category id of the TPBVSK products. */
public const val TPBVSK_CATEGORY: String = "tpbvsk"

private fun entry(id: String, phrase: String, severity: Int, replacement: String?, rowId: Long): RuleEntry = RuleEntry(
    entryId = id,
    phrase = phrase,
    variants = emptyList(),
    severity = severity,
    replacement = replacement,
    matchMode = MatchMode.EXACT_SYLLABLE,
    source = SourceLabel.DICTIONARY,
    rowId = rowId,
    platform = "all",
    category = "all",
    sessionTypes = null,
    versionAdded = 1,
    versionRemoved = null,
    rationale = null,
    sourceRef = null,
)

/** The synthetic dictionary of the F08 scenarios. */
public fun syntheticDictionary(): DictionarySnapshot = DictionarySnapshot(
    version = 1,
    entries = listOf(
        entry("T_TRI", "trị dứt điểm", 3, "hỗ trợ cải thiện", 1),
        entry("T_CHUA", "chữa khỏi", 3, "hỗ trợ cải thiện", 2),
        entry("T_CAMKET", "cam kết 100%", 3, "nhiều khách phản hồi tích cực", 3),
        entry("T_TOT", "tốt nhất", 2, "được nhiều khách yêu thích", 4),
        entry("T_ONE", "siêu rẻ", 1, "giá tốt", 5),
        entry("T_FAKE", "fake", 3, null, 6),
    ),
    allowlist = listOf(AllowRule("T_CAMKET", "không cam kết 100%")),
    mandatory = listOf(
        MandatoryRule("M_TPBVSK", TPBVSK, TPBVSK_CATEGORY, MandatoryTrigger.PER_PRODUCT, 15, "all"),
    ),
)

/** Fake recognizer: the test pushes partials, finals and states. */
public class FakeAsr : AsrEngine {
    public val partialFlow: MutableSharedFlow<AsrPartial> = MutableSharedFlow(extraBufferCapacity = 64)
    public val finalFlow: MutableSharedFlow<AsrFinal> = MutableSharedFlow(extraBufferCapacity = 64)
    public val stateFlow: MutableStateFlow<AsrState> = MutableStateFlow(AsrState.LISTENING)

    override fun partials(): Flow<AsrPartial> = partialFlow

    override fun finals(): Flow<AsrFinal> = finalFlow

    override fun state(): StateFlow<AsrState> = stateFlow
}

/** Fake session phase holder. */
public class FakeLiveState : LiveStateReader {
    public val flow: MutableStateFlow<LiveSessionState> =
        MutableStateFlow(LiveSessionState(SESSION, SessionPhase.PRECHECK, 0))

    override fun state(): StateFlow<LiveSessionState> = flow

    public fun to(phase: SessionPhase, sessionId: String = SESSION) {
        flow.value = LiveSessionState(sessionId, phase, 0)
    }
}

/** Fake session store with one TikTok sales session. */
public class FakeSessions : SessionRepository {
    public var failure: Exception? = null
    public var products: List<ProductRecord> = listOf(
        ProductRecord("P_TPBVSK", "Sản phẩm giả lập A", TPBVSK_CATEGORY, null),
        ProductRecord("P_OTHER", "Sản phẩm giả lập B", "khac", null),
    )

    override suspend fun config(sessionId: String): SessionConfig {
        failure?.let { throw it }
        if (sessionId != SESSION) throw NoSuchElementException("no session")
        return SessionConfig(
            sessionId = sessionId,
            sessionType = SessionType.SALES,
            plannedMinutes = 60,
            platform = Platform.TIKTOK,
            categories = products.map { it.category }.distinct(),
            products = products.map { ProductRef(it.id, it.name, it.category, it.pinCode) },
            sponsored = false,
        )
    }
}

/** Fake product store backed by [FakeSessions]. */
public class FakeProducts(private val sessions: FakeSessions) : ProductRepository {
    override suspend fun products(sessionId: String): List<ProductRecord> = sessions.products
}

/** Fake dictionary store. */
public class FakeDictionary : DictionaryStore {
    public var current: DictionarySnapshot = syntheticDictionary()
    public var failure: Exception? = null

    override suspend fun snapshot(): DictionarySnapshot {
        failure?.let { throw it }
        return current
    }
}

/** Fake personal keyword store. */
public class FakeKeywords : PersonalKeywordStore {
    public val flow: MutableStateFlow<List<PersonalKeyword>> = MutableStateFlow(emptyList())

    override fun current(): StateFlow<List<PersonalKeyword>> = flow
}

/** Fake plan: Pro by default so that severity 1 and 2 rows are effective. */
public class FakeEntitlements : EntitlementRepository {
    public val flow: MutableStateFlow<Entitlement> = MutableStateFlow(Entitlement(Plan.PRO_MONTH, null, null, true))

    override fun current(): StateFlow<Entitlement> = flow
}

/** Fake owner. */
public class FakeAuth : AuthRepository {
    public val flow: MutableStateFlow<String> = MutableStateFlow("guest")

    override fun ownerId(): StateFlow<String> = flow
}

/** Start gate that is open unless the test closes it. */
public class FakeStartGate : AppStartGate {
    public var closed: CompletableDeferred<Unit>? = null

    override suspend fun await() {
        closed?.await()
    }
}

/** Fake settings: vibration on, level MEDIUM ("Vừa"). */
public class FakeSettings : AppSettingsStore {
    public val flow: MutableStateFlow<FeedbackSettings> =
        MutableStateFlow(FeedbackSettings(vibrateOn = true, vibrateLevel = HapticLevel.MEDIUM, tingOn = false))

    override fun feedback(): StateFlow<FeedbackSettings> = flow
}

/** Records every pulse. */
public class RecordingHaptic : HapticPlayer {
    public val pulses: MutableList<HapticLevel> = mutableListOf()

    override fun pulse(level: HapticLevel) {
        pulses.add(level)
    }
}

/** Event tables in memory; inserts can be made to fail or to hang. */
public class InMemoryDao : GuardianEventDao {
    public val violations: MutableList<ViolationEventEntity> = mutableListOf()
    public val mandatory: MutableList<MandatoryEventEntity> = mutableListOf()
    public var failInserts: Boolean = false
    public var hang: CompletableDeferred<Unit>? = null
    public var insertAttempts: Int = 0

    private suspend fun beforeInsert() {
        insertAttempts++
        hang?.await()
        check(!failInserts) { "database cannot be written" }
    }

    override suspend fun insertViolation(entity: ViolationEventEntity) {
        beforeInsert()
        violations.add(entity)
    }

    override suspend fun insertMandatory(entity: MandatoryEventEntity) {
        beforeInsert()
        mandatory.add(entity)
    }

    override suspend fun violationsFor(sessionId: String): List<ViolationEventEntity> =
        violations.filter { it.sessionId == sessionId }

    override suspend fun mandatoryFor(sessionId: String): List<MandatoryEventEntity> =
        mandatory.filter { it.sessionId == sessionId }

    override suspend fun purgeOlderThan(cutoffMs: Long): Int {
        val before = violations.size + mandatory.size
        violations.removeAll { it.atMs < cutoffMs }
        mandatory.removeAll { it.atMs < cutoffMs }
        return before - violations.size - mandatory.size
    }
}

/** Dispatchers given by the test. */
public class TestDispatchers(
    private val mainDispatcher: CoroutineDispatcher,
    private val ioDispatcher: CoroutineDispatcher,
    private val defaultDispatcher: CoroutineDispatcher,
    private val matcherDispatcher: CoroutineDispatcher,
) : AppDispatchers {
    override fun main(): CoroutineDispatcher = mainDispatcher

    override fun io(): CoroutineDispatcher = ioDispatcher

    override fun default(): CoroutineDispatcher = defaultDispatcher

    override fun matcher(): CoroutineDispatcher = matcherDispatcher
}

/** Clock read from a function so that virtual and real time can be used. */
public class FakeTime(private val elapsedMs: () -> Long, private val nanoSource: () -> Long) : TimeSource {
    /** Added to the monotonic clock; lets a test jump over the cooldown window. */
    public var nanoOffset: Long = 0

    override fun nowMs(): Long = WALL_BASE_MS + elapsedMs()

    override fun elapsedNanos(): Long = nanoSource() + nanoOffset

    public companion object {
        public const val WALL_BASE_MS: Long = 1_800_000_000_000L
    }
}
