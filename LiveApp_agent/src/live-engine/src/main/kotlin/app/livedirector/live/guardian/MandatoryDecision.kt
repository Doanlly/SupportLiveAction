package app.livedirector.live.guardian

/**
 * Non-Unit Model.
 * Decision of [MandatoryPhraseTracker] that the engine carries out.
 */
public sealed interface MandatoryDecision {
    /** Show the reminder card of a phrase. */
    public data class Remind(val phraseId: String, val phrase: String) : MandatoryDecision

    /** The phrase was recognized; [hadCard] tells whether its card was open. */
    public data class Said(val phraseId: String, val hadCard: Boolean) : MandatoryDecision

    /** The session ended while the phrase was still reminded. */
    public data class Missed(val phraseId: String) : MandatoryDecision
}
