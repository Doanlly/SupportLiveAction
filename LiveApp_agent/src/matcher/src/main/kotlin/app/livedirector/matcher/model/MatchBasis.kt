package app.livedirector.matcher.model

/**
 * Non-Unit Model. Why a text matched a term. The declaration order is the strength order, strongest first.
 */
public enum class MatchBasis { EXACT, VARIANT, UNACCENTED, FUZZY }
