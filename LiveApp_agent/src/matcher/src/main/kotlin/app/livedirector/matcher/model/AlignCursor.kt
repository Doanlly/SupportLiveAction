package app.livedirector.matcher.model

/**
 * Non-Unit Model. Reading pointer.
 *
 * @property sentenceIndex sentence being read, counted from 0.
 * @property syllableOffset syllables of that sentence already read.
 */
public data class AlignCursor(val sentenceIndex: Int, val syllableOffset: Int) {
    public companion object {
        /** "No reading pointer": returned when the script is empty. */
        public val NONE: AlignCursor = AlignCursor(-1, 0)
    }
}
