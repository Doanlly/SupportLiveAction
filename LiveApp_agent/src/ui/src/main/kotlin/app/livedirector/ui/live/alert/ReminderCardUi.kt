package app.livedirector.ui.live.alert

/**
 * Non-Unit Model.
 * Reminder card of one mandatory phrase; [checked] shows the tick.
 */
public data class ReminderCardUi(val phraseId: String, val phrase: String, val checked: Boolean)
