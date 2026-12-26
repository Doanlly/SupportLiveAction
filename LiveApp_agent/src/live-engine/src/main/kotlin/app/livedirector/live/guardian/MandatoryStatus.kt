package app.livedirector.live.guardian

import app.livedirector.core.violation.MandatoryState

/**
 * Non-Unit Model.
 * Current status of one mandatory phrase.
 */
public data class MandatoryStatus(val phraseId: String, val status: MandatoryState)
