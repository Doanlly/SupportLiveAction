package app.livedirector.matcher.model

/**
 * Non-Unit Model. One sentence of the script; [index] counts from 0.
 */
public data class SentenceUnit(val index: Int, val text: String, val blockId: String)
