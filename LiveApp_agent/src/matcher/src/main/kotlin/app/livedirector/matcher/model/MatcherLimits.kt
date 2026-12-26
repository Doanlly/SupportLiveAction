package app.livedirector.matcher.model

/**
 * Non-Unit Supporting. Compile-time limits of the matching and alignment rules (BR-006, BR-007, A-F05-115).
 */
public object MatcherLimits {
    /** Shortest phrase, in spoken syllables, that may match without diacritics. */
    public const val UNACCENTED_MIN_SYLLABLES: Int = 3

    /** Shortest phrase, in spoken syllables, that may match with one wrong syllable. */
    public const val FUZZY_MIN_SYLLABLES: Int = 4

    /** Number of most recent ASR syllables used for alignment. */
    public const val ASR_WINDOW_SYLLABLES: Int = 12

    /** Script sentences in the alignment window. */
    public const val ALIGN_WINDOW_SENTENCES: Int = 2

    /** Consecutive matched syllables needed to move the pointer. */
    public const val MIN_RUN: Int = 3

    /** Score of a syllable equal with diacritics. */
    public const val SCORE_ACCENTED: Double = 1.0

    /** Score of a syllable equal only without diacritics. */
    public const val SCORE_UNACCENTED: Double = 0.7

    /** Score of a wrong, extra or missing syllable. */
    public const val SCORE_WRONG: Double = -0.5

    /** Longest text span for coverage, as a multiple of the phrase length. */
    public const val COVERAGE_SPAN_FACTOR: Int = 2

    /** Level of a personal keyword without a chosen level. */
    public const val DEFAULT_PERSONAL_SEVERITY: Int = 2

    /** Lowest valid severity. */
    public const val MIN_SEVERITY: Int = 1

    /** Highest valid severity. */
    public const val MAX_SEVERITY: Int = 3

    /** Largest integer that is read as words. */
    public const val MAX_SPOKEN_NUMBER: Int = 999_999

    /** Syllables of one indexed form that are expanded to both readings of a number. */
    public const val MAX_ALTERNATE_SYLLABLES: Int = 6
}
