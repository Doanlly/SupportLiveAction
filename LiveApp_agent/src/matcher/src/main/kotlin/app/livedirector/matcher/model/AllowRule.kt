package app.livedirector.matcher.model

/**
 * Non-Unit Model. Context in which the term [entryId] is allowed (BR-007).
 */
public data class AllowRule(val entryId: String, val contextPhrase: String)
