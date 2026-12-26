package app.livedirector.live.alert

import app.livedirector.core.feedback.HapticPlayer
import app.livedirector.core.settings.AppSettingsStore
import app.livedirector.live.guardian.AlertKind
import app.livedirector.live.guardian.AlertSink
import app.livedirector.live.guardian.GuardianAlert
import javax.inject.Inject

/** SIG_LiveEngine_002: severity that vibrates. */
private const val SEVERE = 3

/**
 * Device feedback of the alerts: one haptic pulse for a severity 3 forbidden phrase when vibration is on.
 *
 * Unit ID: `CMP_LIVE_UT_004`
 */
public class AlertDispatcher @Inject constructor(
    private val settings: AppSettingsStore,
    private val haptic: HapticPlayer,
) : AlertSink {
    /**
     * Method ID: `CMP_LIVE_UT_004_MT_001`
     */
    public override fun dispatch(alert: GuardianAlert) {
        if (alert.kind != AlertKind.FORBIDDEN || alert.severity != SEVERE) return
        val feedback = settings.feedback().value
        if (feedback.vibrateOn) haptic.pulse(feedback.vibrateLevel)
    }
}
