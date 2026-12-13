package app.livedirector.matcher.domain

import org.junit.Test

/** MANUAL/DEVICE (androidTest): runs on the 5 reference devices, result recorded in manual_results.json. */
class ForbiddenPhraseMatcherLatencyDeviceTest {

    /**
     * ID: SWUT_findMatches_011
     * Unit ID: LD_MATCH_UT_001
     * Method ID: LD_MATCH_UT_001_MT_001
     * Req: NFR-PERF-001
     * Condition: 200-sentence partial script played into the Guardian pipeline on a reference device
     * Expectation: p95 (t_alert_emitted - t_partial_received) <= 300 ms
     */
    @Test
    fun partialToAlertP95() {
        // MANUAL/DEVICE: drive LatencyProbe on a real device; see references/livedirector-test-guidance.md section 5.
    }
}
