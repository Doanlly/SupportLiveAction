package app.livedirector.live.guardian

import app.livedirector.matcher.model.MatchHit
import javax.inject.Inject

/** SIG_LiveEngine_003: cooldown window of an entry. */
private const val COOLDOWN_NANOS = 10_000_000_000L
/** SIG_LiveEngine_004: largest gap inside one continuing sighting. */
private const val SIGHTING_GAP_NANOS = 2_000_000_000L

/**
 * Chooses at most one hit per ASR result and suppresses repeats: a 10 second window per entry, and a sighting that
 * merely continues in the cumulative partials of one utterance. Not thread-safe: used on the matcher thread only.
 *
 * Unit ID: `CMP_LIVE_UT_002`
 */
public class AlertCooldown @Inject constructor() {
    private data class Sighting(val lastAlertNanos: Long, val lastSeenNanos: Long, val seenCount: Int)

    private val sightings = HashMap<String, Sighting>()

    /**
     * The hit to raise for one ASR result: highest severity, then first in the text. Null when nothing is to be raised.
     * An entry that could be raised but was not chosen is not remembered, so the next result can raise it.
     *
     * Method ID: `CMP_LIVE_UT_002_MT_001`
     */
    public fun select(hits: List<MatchHit>, nowNanos: Long): MatchHit? {
        val eligible = ArrayList<MatchHit>()
        val counts = HashMap<String, Int>()
        for ((entryId, group) in hits.filterNot { it.allowlisted }.groupBy { it.entryId }) {
            counts[entryId] = group.size
            val memory = sightings[entryId]
            if (memory != null && isSuppressed(memory, group.size, nowNanos)) {
                sightings[entryId] = memory.copy(lastSeenNanos = nowNanos, seenCount = group.size)
            } else {
                eligible.add(group.first())
            }
        }
        val order = compareByDescending<MatchHit> { it.severity }.thenBy { it.startChar ?: Int.MAX_VALUE }
        val chosen = eligible.minWithOrNull(order) ?: return null
        sightings[chosen.entryId] = Sighting(nowNanos, nowNanos, counts.getValue(chosen.entryId))
        return chosen
    }

    /**
     * Method ID: `CMP_LIVE_UT_002_MT_002`
     */
    public fun clear() {
        sightings.clear()
    }

    /**
     * The utterance ended: the next text does not continue it. The 10 second window stays.
     *
     * Method ID: `CMP_LIVE_UT_002_MT_003`
     */
    public fun endUtterance() {
        for (entry in sightings.entries) entry.setValue(entry.value.copy(seenCount = 0))
    }

    /**
     * Method ID: `CMP_LIVE_UT_002_MT_004`
     */
    private fun isSuppressed(memory: Sighting, count: Int, nowNanos: Long): Boolean {
        val continuing = nowNanos - memory.lastSeenNanos <= SIGHTING_GAP_NANOS && count <= memory.seenCount
        return continuing || nowNanos - memory.lastAlertNanos < COOLDOWN_NANOS
    }
}
