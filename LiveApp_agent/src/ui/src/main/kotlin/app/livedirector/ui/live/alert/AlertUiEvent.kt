package app.livedirector.ui.live.alert

/**
 * Non-Unit Model.
 * Events of the Guardian pane.
 */
public sealed interface AlertUiEvent {
    /** The pane is on screen for a session. */
    public data class PaneAttached(val sessionId: String) : AlertUiEvent

    /** The pane left the screen. */
    public data object PaneDetached : AlertUiEvent
}
