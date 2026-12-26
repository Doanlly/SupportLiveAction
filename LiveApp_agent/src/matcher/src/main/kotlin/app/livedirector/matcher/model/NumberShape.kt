package app.livedirector.matcher.model

/**
 * Non-Unit Model. How the numbers of an indexed term are cut. Bit i describes the syllables i and i + 1.
 *
 * @property joined the two syllables belong to one number.
 * @property split a tens word and a unit word that are two numbers, one of them written in digits.
 */
internal data class NumberShape(val joined: Long, val split: Long)
