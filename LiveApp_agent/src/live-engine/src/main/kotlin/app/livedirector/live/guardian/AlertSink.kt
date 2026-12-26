package app.livedirector.live.guardian

/**
 * Non-Unit Interface.
 * Device feedback of an alert. Owned by the domain, implemented by AlertDispatcher.
 */
public interface AlertSink {
    /** Gives the feedback of one alert and returns at once. */
    public fun dispatch(alert: GuardianAlert)
}
