package app.livedirector.live.guardian

import app.livedirector.core.violation.MandatoryEvent
import app.livedirector.core.violation.MandatoryState
import app.livedirector.matcher.Matcher
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MandatoryTrigger
import javax.inject.Inject

/** SIG_LiveEngine_006: share of syllables that counts as said. */
private const val SAID_RATIO = 0.80
/** SIG_LiveEngine_008: recognitions closer than this belong to one saying. */
private const val REPEAT_SAID_NANOS = 10_000_000_000L
/** SIG_LiveEngine_007: a phrase said within this window is not reminded. */
private const val REMINDER_WINDOW_NANOS = 15L * 60 * 1_000_000_000
private const val NANOS_PER_MILLI = 1_000_000L

/**
 * State of the mandatory phrases of one session: remind at a milestone, mark as said, mark as missed at the end.
 * It has no timer of its own and is not thread-safe.
 *
 * Unit ID: `CMP_LIVE_UT_003`
 */
public class MandatoryPhraseTracker @Inject constructor(private val matcher: Matcher) {
    private class PhraseState(var status: MandatoryState, var cardOpen: Boolean, var saidAtNanos: Long?)

    private var rules: List<MandatoryRule> = emptyList()
    private var productCategories: Map<String, String> = emptyMap()
    private val states = LinkedHashMap<String, PhraseState>()

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_001`
     */
    public fun load(setup: MandatorySetup) {
        rules = setup.rules
        productCategories = setup.productCategories
        states.clear()
        for (rule in rules) states[rule.phraseId] = PhraseState(MandatoryState.PENDING, false, null)
        restore(setup.restoredEvents, setup.nowMs, setup.nowNanos)
    }

    /**
     * Recognizes mandatory phrases in an ASR text (at least 80 % of the syllables, in order).
     *
     * Method ID: `CMP_LIVE_UT_003_MT_002`
     */
    public fun onSpeech(text: String, nowNanos: Long): List<MandatoryDecision> {
        val decisions = ArrayList<MandatoryDecision>()
        for (rule in rules) {
            val state = states[rule.phraseId] ?: continue
            if (matcher.coverage(text, rule).ratio < SAID_RATIO) continue
            val before = state.saidAtNanos
            val recently = before != null && nowNanos - before < REPEAT_SAID_NANOS
            state.saidAtNanos = nowNanos
            if (recently && !state.cardOpen) continue
            decisions.add(MandatoryDecision.Said(rule.phraseId, state.cardOpen))
            state.status = MandatoryState.SAID
            state.cardOpen = false
        }
        return decisions
    }

    /**
     * At most one reminder: the first due phrase of the milestone, and only while no card is open.
     *
     * Method ID: `CMP_LIVE_UT_003_MT_003`
     */
    public fun onMilestone(milestone: GuardianMilestone, nowNanos: Long): List<MandatoryDecision> {
        if (states.values.any { it.cardOpen }) return emptyList()
        for (rule in rules) {
            val state = states[rule.phraseId] ?: continue
            if (!isTarget(rule, milestone) || !isDue(state, nowNanos)) continue
            state.status = MandatoryState.REMINDED
            state.cardOpen = true
            return listOf(MandatoryDecision.Remind(rule.phraseId, rule.phrase))
        }
        return emptyList()
    }

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_004`
     */
    public fun finish(): List<MandatoryDecision> {
        val missed = ArrayList<MandatoryDecision>()
        for (rule in rules) {
            val state = states[rule.phraseId] ?: continue
            if (state.status != MandatoryState.REMINDED) continue
            state.status = MandatoryState.MISSED
            state.cardOpen = false
            missed.add(MandatoryDecision.Missed(rule.phraseId))
        }
        return missed
    }

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_005`
     */
    public fun snapshot(): List<MandatoryStatus> = states.map { MandatoryStatus(it.key, it.value.status) }

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_006`
     */
    private fun restore(events: List<MandatoryEvent>, nowMs: Long, nowNanos: Long) {
        for (event in events.sortedBy { it.atMs }) {
            val state = states[event.phraseId] ?: continue
            state.status = event.status
            if (event.status == MandatoryState.SAID) {
                state.saidAtNanos = nowNanos - maxOf(0L, nowMs - event.atMs) * NANOS_PER_MILLI
            }
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_007`
     */
    private fun isTarget(rule: MandatoryRule, milestone: GuardianMilestone): Boolean {
        if (rule.trigger == MandatoryTrigger.SESSION_START) return false
        return when (milestone.kind) {
            MilestoneKind.REPEAT -> rule.phraseId == milestone.phraseId
            MilestoneKind.PRODUCT_CHANGE ->
                rule.category == (milestone.category ?: productCategories[milestone.productId])
        }
    }

    /**
     * Method ID: `CMP_LIVE_UT_003_MT_008`
     */
    private fun isDue(state: PhraseState, nowNanos: Long): Boolean {
        val said = state.saidAtNanos ?: return true
        return nowNanos - said >= REMINDER_WINDOW_NANOS
    }
}
