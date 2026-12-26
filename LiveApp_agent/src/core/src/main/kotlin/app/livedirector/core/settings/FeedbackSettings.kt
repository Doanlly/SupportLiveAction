package app.livedirector.core.settings

/**
 * Non-Unit Model.
 * Feedback settings (shared_ports section 2, owner F14).
 */
public data class FeedbackSettings(val vibrateOn: Boolean, val vibrateLevel: HapticLevel, val tingOn: Boolean)
