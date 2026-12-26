package app.livedirector.asr

/**
 * Non-Unit Model.
 * State of the recognizer (shared_ports section 2).
 */
public enum class AsrState { IDLE, STARTING, LISTENING, RESTARTING, FAILED }
