package app.livedirector.matcher.model

/**
 * Non-Unit Model. A text split into syllables and tokens.
 *
 * @property spokenLength number of syllables after numbers are read as words.
 */
public data class NormalizedText(val syllables: List<Syllable>, val tokens: List<NormToken>, val spokenLength: Int)
