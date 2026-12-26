package app.livedirector.matcher.model

/**
 * Non-Unit Model. Input of one alignment call.
 *
 * @property sentences the whole ordered script; at most two sentences from the cursor are read.
 */
public data class AlignRequest(val recentText: String, val sentences: List<SentenceUnit>, val cursor: AlignCursor)
