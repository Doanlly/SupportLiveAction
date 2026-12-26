package app.livedirector.matcher.normalize

import app.livedirector.matcher.model.MatcherLimits
import app.livedirector.matcher.model.NormToken
import app.livedirector.matcher.model.NormalizedText
import app.livedirector.matcher.model.NumberShape
import app.livedirector.matcher.model.Syllable
import java.text.Normalizer
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Turns a text into lower-case NFC syllables with accented and unaccented forms (BR-006 steps 1 and 2) and
 * marks which syllables belong to one number, so that a match can never cover only a part of a number.
 *
 * Unit ID: `CMP_MATCH_UT_002`
 * SWE.1: LD_TextNormalize_UC_001
 * SWE.2: CMP-MATCH-NORM
 */
@Singleton
public class TextNormalizer @Inject constructor() {

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_001`
     * Trace: LD_TextNormalize_UC_001.
     *
     * Splits the text into tokens, reads numbers and "%" as words, puts the tone mark in one place and keeps
     * for every syllable the character range of its token. A text without letters or digits gives zero
     * syllables.
     */
    public fun normalize(text: String): NormalizedText {
        val tokens = ArrayList<NormToken>()
        val syllables = ArrayList<Syllable>()
        for (range in scanTokens(text)) {
            val end = range.last + 1
            val surface = text.substring(range.first, end)
            val digits = numberDigits(surface)
            val number = digits?.toIntOrNull()
                ?.takeIf { it <= MatcherLimits.MAX_SPOKEN_NUMBER && (digits.length == 1 || digits[0] != '0') }
                ?.let { readNumber(it) }
            val spoken = if (surface == PERCENT) PERCENT_READING else number
            for (reading in spoken ?: listOf(Reading(placeTone(nfc(surface.lowercase()))))) {
                syllables.add(
                    Syllable(
                        accented = reading.word,
                        unaccented = unaccent(reading.word),
                        tokenIndex = tokens.size,
                        startChar = range.first,
                        endChar = end,
                        alternate = reading.alternate,
                        alternateUnaccented = reading.alternate?.let { unaccent(it) },
                        fromDigits = digits != null,
                    ),
                )
            }
            val digitForm = if (digits == null) null else surface
            tokens.add(NormToken(tokens.size, range.first, end, digitForm, spoken?.map { it.word }))
        }
        val words = syllables.map { it.accented }
        val linked = syllables.mapIndexed { i, one -> one.copy(joinsNext = sameNumber(text, syllables, words, i)) }
        return NormalizedText(linked, tokens, linked.size)
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_002`
     *
     * Composes a string to Unicode NFC. One of the two places that use the JVM normalizer (A-F05-202).
     */
    internal fun nfc(value: String): String = Normalizer.normalize(value, Normalizer.Form.NFC)

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_003`
     *
     * Decomposes a string to Unicode NFD. One of the two places that use the JVM normalizer (A-F05-202).
     */
    internal fun nfd(value: String): String = Normalizer.normalize(value, Normalizer.Form.NFD)

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_004`
     *
     * Returns the character ranges of the tokens. Letters, digits and combining marks form a token and "%" is a
     * token of its own; every other character separates tokens, except a digit-group mark followed by exactly
     * three digits. A unit written against a grouped number ("199.000đ") is a token of its own.
     */
    private fun scanTokens(text: String): List<IntRange> {
        val ranges = ArrayList<IntRange>()
        var start = -1
        for (i in text.indices) {
            val c = text[i]
            val afterDigit = start >= 0 && c.isLetter() && text[i - 1] in '0'..'9'
            if (afterDigit && GROUPED_NUMBER.matches(text.substring(start, i))) {
                ranges.add(start until i)
                start = -1
            }
            val joinsDigitGroup = (c == '.' || c == ',') && start >= 0 &&
                GROUPED_PREFIX.matches(text.substring(start, i)) &&
                i + GROUP_SIZE < text.length &&
                (i + 1..i + GROUP_SIZE).all { text[it] in '0'..'9' } &&
                (i + GROUP_SIZE + 1 >= text.length || !text[i + GROUP_SIZE + 1].isDigit())
            val inToken = c.isLetterOrDigit() || c.category == CharCategory.NON_SPACING_MARK || joinsDigitGroup
            if (inToken && start < 0 && c.isLetterOrDigit()) {
                start = i
            } else if (!inToken && start >= 0) {
                ranges.add(start until i)
                start = -1
            }
            if (c == '%') ranges.add(i..i)
        }
        if (start >= 0) ranges.add(start until text.length)
        return ranges
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_005`
     *
     * Returns the digits of a number token without group marks, or null when the token is not a number.
     */
    private fun numberDigits(surface: String): String? {
        if (PLAIN_NUMBER.matches(surface)) return surface
        if (!GROUPED_NUMBER.matches(surface)) return null
        return surface.filter { it in '0'..'9' }
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_006`
     *
     * Reads an integer from 0 to 999 999 as Vietnamese syllables. A syllable with two usual readings carries
     * both (A-F05-106, PROP-03 M3).
     */
    private fun readNumber(value: Int): List<Reading> {
        if (value == 0) return listOf(Reading(DIGIT_WORDS[0]))
        val words = ArrayList<Reading>()
        val thousands = value / THOUSAND
        if (thousands > 0) {
            words.addAll(readHundreds(thousands, false))
            words.add(THOUSAND_READING)
        }
        val rest = value % THOUSAND
        if (rest > 0) words.addAll(readHundreds(rest, thousands > 0))
        return words
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_007`
     *
     * Reads a group from 1 to 999; [full] adds the empty hundreds of a group that follows the thousands. After
     * the tens, 5 is "lăm" or "năm", 4 is "bốn" or "tư" and, from 21, 1 is "mốt" or "một".
     */
    private fun readHundreds(value: Int, full: Boolean): List<Reading> {
        val words = ArrayList<Reading>()
        val hundreds = value / HUNDRED
        val tens = value % HUNDRED / TEN
        val units = value % TEN
        val hasHundreds = full || hundreds > 0
        if (hasHundreds) {
            words.add(Reading(DIGIT_WORDS[hundreds]))
            words.add(Reading(WORD_HUNDRED))
        }
        if (tens > 1) {
            words.add(Reading(DIGIT_WORDS[tens]))
            words.add(Reading(WORD_TENS))
        } else if (tens == 1) {
            words.add(Reading(WORD_TEN))
        } else if (units > 0 && hasHundreds) {
            words.add(ZERO_TENS_READING)
        }
        val afterTens = when {
            tens >= 1 && units == 5 -> FIVE_AFTER_TENS
            tens >= 1 && units == 4 -> FOUR_AFTER_TENS
            tens > 1 && units == 1 -> ONE_AFTER_TENS
            else -> null
        }
        if (units > 0) words.add(afterTens ?: Reading(DIGIT_WORDS[units]))
        return words
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_008`
     *
     * Removes the diacritics of a syllable and writes "đ" as "d".
     */
    private fun unaccent(accented: String): String =
        nfd(accented).filterNot { it.category == CharCategory.NON_SPACING_MARK }.replace('đ', 'd')

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_009`
     *
     * Writes an open syllable ending in "oa", "oe" or "uy" with the tone mark on the first of the two vowels,
     * so that "hoà" and "hòa" are one syllable (PROP-03 M5). The "u" of "qu" is not such a vowel ("quý").
     */
    private fun placeTone(word: String): String {
        val tail = word.takeLast(2)
        val moved = TONE_ON_FIRST[tail] ?: return word
        val afterQ = tail.startsWith('u') && word.dropLast(2).endsWith('q')
        return if (afterQ) word else word.dropLast(2) + moved
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_010`
     *
     * Tells whether the syllables [i] and [i] + 1 belong to one number: one digit token, a decimal mark between
     * two digit tokens, or number words that continue each other. Two numbers written in digits apart from each
     * other stay two numbers, and a number written in digits is complete: only a scale, a half, a decimal or
     * "linh" may carry it on ("top 10 một trong" is not 11).
     */
    private fun sameNumber(text: String, syllables: List<Syllable>, words: List<String>, i: Int): Boolean {
        if (i == syllables.lastIndex) return false
        val here = syllables[i]
        val next = syllables[i + 1]
        if (here.tokenIndex == next.tokenIndex) return here.fromDigits
        if (here.fromDigits && next.fromDigits) {
            return next.startChar == here.endChar + 1 && text[here.endChar] in DECIMAL_MARKS
        }
        if (next.fromDigits && words[i] != WORD_POINT && words[i] !in ZERO_WORDS) {
            val after = syllables.indexOfLast { it.tokenIndex == next.tokenIndex } + 1
            return isScale(words, i) && after < words.size && isScale(words, after)
        }
        val word = words[i + 1]
        val mayFollowDigits = isScale(words, i + 1) || word == WORD_POINT || word in HALF_WORDS || word in ZERO_WORDS
        return (!here.fromDigits || mayFollowDigits) && joinsWords(words, i)
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_011`
     *
     * The Vietnamese number grammar for two neighbouring words. "năm" after "mười" or "mươi" is a year unless a
     * scale word follows, because 15 is "mười lăm". "một trong những" after them is "one of the", not 11.
     */
    private fun joinsWords(words: List<String>, i: Int): Boolean {
        val here = words[i]
        val next = words[i + 1]
        val before = words.getOrNull(i - 1)
        val after = words.getOrNull(i + 2)
        if (here in TENS_WORDS && next == WORD_ONE && after == WORD_AMONG && words.getOrNull(i + 3) in PLURALS) {
            return false
        }
        return when {
            here == WORD_POINT -> before in NUMBER_WORDS && next in UNIT_WORDS
            next == WORD_POINT -> here in NUMBER_WORDS && after in UNIT_WORDS
            here in ZERO_WORDS -> i > 0 && isScale(words, i - 1) && next in UNIT_WORDS
            isScale(words, i + 1) -> isScale(words, i) || here in BEFORE_SCALE ||
                (here == WORD_FOUR_AFTER_TENS && before in TENS_WORDS)
            here in TENS_WORDS -> when (next) {
                WORD_FIVE -> i + 2 < words.size && isScale(words, i + 2)
                WORD_FOUR_AFTER_TENS -> after !in FOUR_COMPOUNDS
                else -> next in AFTER_TENS
            }
            next in ZERO_WORDS -> isScale(words, i) && after in UNIT_WORDS
            next in HALF_WORDS -> here in NUMBER_WORDS
            isScale(words, i) -> shortFormAfterScale(words, i)
            here !in TWO_TO_NINE -> false
            next == WORD_FOUR_AFTER_TENS -> after !in FOUR_COMPOUNDS
            else -> next == WORD_ONE_AFTER_TENS || next == WORD_FIVE_AFTER_TENS
        }
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_012`
     *
     * Tells whether the word after the scale word at [i] continues the number: "trăm năm mươi" (150), "triệu
     * ba" (3 after a million). A digit word followed by a counted thing starts a new number ("nghìn bảy ngày"),
     * and so does a percentage after a thousand or more. "một" is also the article: it continues the number only
     * before a scale, at the end of the text or before a closing word ("99 nghìn một cặp" is 99 000 a pair).
     */
    private fun shortFormAfterScale(words: List<String>, i: Int): Boolean {
        val next = words[i + 1]
        if (next !in UNIT_WORDS && next != DIGIT_WORDS[0]) return false
        if (words[i] in LARGE_SCALES) {
            var end = i + 1
            while (end < words.size && words[end] in PERCENT_NUMBER_WORDS) end++
            if (words.getOrNull(end) == WORD_PART && words.getOrNull(end + 1) == WORD_HUNDRED) return false
        }
        val after = words.getOrNull(i + 2)
        if (after != null && isScale(words, i + 2)) return true
        if (next == WORD_ONE) return after == null || after in CLOSING_WORDS
        if (next == DIGIT_WORDS[0] || next == WORD_FIVE) return false
        if (next == WORD_FOUR_AFTER_TENS && after in FOUR_COMPOUNDS) return false
        return after !in NEW_COUNT_WORDS
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_013`
     *
     * Tells whether the word at [i] is a scale of a number: not the "trăm" of "phần trăm" and not the first
     * word of a compound such as "triệu chứng" or "tỷ lệ".
     */
    private fun isScale(words: List<String>, i: Int): Boolean {
        val word = words[i]
        if (word !in SCALE_WORDS) return false
        if (word == WORD_HUNDRED && words.getOrNull(i - 1) == WORD_PART) return false
        return words.getOrNull(i + 1) !in SCALE_COMPOUNDS[word].orEmpty()
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_014`
     *
     * Returns every way to say the syllables of a term: one list per combination of the two readings of its
     * numbers. Only the first [MatcherLimits.MAX_ALTERNATE_SYLLABLES] such syllables are combined.
     */
    internal fun readings(syllables: List<Syllable>): List<List<Syllable>> {
        var combined = listOf(emptyList<Syllable>())
        var expanded = 0
        for (syllable in syllables) {
            val choices = mutableListOf(syllable)
            val other = syllable.alternate
            if (other != null && expanded < MatcherLimits.MAX_ALTERNATE_SYLLABLES) {
                expanded++
                val plain = syllable.alternateUnaccented ?: syllable.unaccented
                choices.add(syllable.copy(accented = other, unaccented = plain))
            }
            combined = combined.flatMap { head -> choices.map { head + it } }
        }
        return combined
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_015`
     *
     * Records how the numbers of a term are cut.
     */
    internal fun shapeOf(syllables: List<Syllable>): NumberShape {
        var joined = 0L
        var split = 0L
        for (i in 0 until minOf(syllables.size - 1, Long.SIZE_BITS)) {
            if (syllables[i].joinsNext) {
                joined = joined or (1L shl i)
            } else if (cutsAfterTens(syllables, i)) {
                split = split or (1L shl i)
            }
        }
        return NumberShape(joined, split)
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_016`
     *
     * Tells whether the span from [from] to [to] (exclusive) may be the term of [shape]: it starts and ends
     * between numbers, and a tens word and a unit word that are one number on one side are not two numbers with
     * digits on the other ("10 năm" is not "15").
     */
    internal fun fitsNumbers(syllables: List<Syllable>, from: Int, to: Int, shape: NumberShape): Boolean {
        if (from > 0 && syllables[from - 1].joinsNext) return false
        if (syllables[to - 1].joinsNext) return false
        for (i in from until minOf(to - 1, from + Long.SIZE_BITS)) {
            val bit = 1L shl (i - from)
            if (syllables[i].joinsNext) {
                if (shape.split and bit != 0L) return false
            } else if (shape.joined and bit != 0L && cutsAfterTens(syllables, i)) {
                return false
            }
        }
        return true
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_017`
     *
     * Tells whether a tens word and a unit word at [i] and [i] + 1 belong to two tokens, one of them written in
     * digits. Such a pair reads like one number ("mười năm") but is two.
     */
    private fun cutsAfterTens(syllables: List<Syllable>, i: Int): Boolean {
        val here = syllables[i]
        val next = syllables[i + 1]
        val written = here.tokenIndex != next.tokenIndex && (here.fromDigits || next.fromDigits)
        return written && here.accented in TENS_WORDS && next.accented in UNIT_WORDS
    }

    /**
     * Method ID: `CMP_MATCH_UT_002_MT_018`
     *
     * Tells whether the syllable at [i] is part of a number or of "phần trăm". Fuzzy matching never replaces
     * such a syllable (PROP-03 M2). "không" alone is the negation, not the number.
     */
    internal fun isNumberOrPercent(syllables: List<Syllable>, i: Int): Boolean {
        val syllable = syllables[i]
        if (syllable.fromDigits || syllable.joinsNext || (i > 0 && syllables[i - 1].joinsNext)) return true
        val word = syllable.accented
        if (word == WORD_PART) return syllables.getOrNull(i + 1)?.accented == WORD_HUNDRED
        if (word == WORD_HUNDRED && syllables.getOrNull(i - 1)?.accented == WORD_PART) return true
        return word in BEFORE_SCALE && word != DIGIT_WORDS[0] || isScale(syllables.map { it.accented }, i)
    }

    private data class Reading(val word: String, val alternate: String? = null)

    private companion object {
        const val GROUP_SIZE = 3
        const val TEN = 10
        const val HUNDRED = 100
        const val THOUSAND = 1000
        const val PERCENT = "%"
        const val DECIMAL_MARKS = ".,"
        const val WORD_PART = "phần"
        const val WORD_TEN = "mười"
        const val WORD_TENS = "mươi"
        const val WORD_HUNDRED = "trăm"
        const val WORD_POINT = "phẩy"
        const val WORD_FIVE = "năm"
        const val WORD_ONE_AFTER_TENS = "mốt"
        const val WORD_FIVE_AFTER_TENS = "lăm"
        const val WORD_FOUR_AFTER_TENS = "tư"
        const val WORD_ONE = "một"
        const val WORD_AMONG = "trong"
        val PLURALS = setOf("những", "các")
        val CLOSING_WORDS = setOf("đồng", "đ", "thôi", "nha", "nhé", "nhá", "nè", "ạ", "à", "đó", "đấy")
        val PERCENT_READING = listOf(Reading(WORD_PART), Reading(WORD_HUNDRED))
        val THOUSAND_READING = Reading("nghìn", "ngàn")
        val ZERO_TENS_READING = Reading("linh", "lẻ")
        val ONE_AFTER_TENS = Reading(WORD_ONE_AFTER_TENS, "một")
        val FOUR_AFTER_TENS = Reading("bốn", WORD_FOUR_AFTER_TENS)
        val FIVE_AFTER_TENS = Reading(WORD_FIVE_AFTER_TENS, WORD_FIVE)
        val DIGIT_WORDS = listOf("không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín")
        val TENS_WORDS = setOf(WORD_TEN, WORD_TENS)
        val ZERO_WORDS = setOf("linh", "lẻ")
        val HALF_WORDS = setOf("rưỡi", "rưởi")
        val LARGE_SCALES = setOf("nghìn", "ngàn", "vạn", "triệu", "tỷ", "tỉ")
        val SCALE_WORDS = LARGE_SCALES + setOf(WORD_TENS, "chục", WORD_HUNDRED)
        val TWO_TO_NINE = DIGIT_WORDS.drop(2).toSet()
        val BEFORE_SCALE = DIGIT_WORDS.toSet() + setOf(WORD_TEN, WORD_ONE_AFTER_TENS, WORD_FIVE_AFTER_TENS)
        val UNIT_WORDS = BEFORE_SCALE - DIGIT_WORDS[0] + WORD_FOUR_AFTER_TENS
        val AFTER_TENS = UNIT_WORDS - setOf(WORD_TEN, WORD_FIVE)
        val NUMBER_WORDS = UNIT_WORDS + SCALE_WORDS
        val PERCENT_NUMBER_WORDS = NUMBER_WORDS + ZERO_WORDS + DIGIT_WORDS[0]
        val FOUR_COMPOUNDS = setOf("vấn", "tưởng", "liệu", "nhân", "duy", "thế", "cách", "pháp", "sản", "bản", "vị")
        val SCALE_COMPOUNDS = mapOf(
            "triệu" to setOf("chứng", "tập"),
            "tỷ" to setOf("lệ", "giá", "số", "phú", "mỉ"),
            "tỉ" to setOf("lệ", "giá", "số", "phú", "mỉ"),
            "vạn" to setOf("sự", "năng", "vật"),
        )
        val NEW_COUNT_WORDS = setOf(
            "ngày", "tuần", "tháng", "năm", "giờ", "phút", "giây", "buổi", "đêm", "tuổi", "lần", "người", "khách",
            "đơn", "cái", "chiếc", "hộp", "chai", "lọ", "gói", "tuýp", "hũ", "thỏi", "miếng", "viên", "bộ", "đôi",
            "con", "suất", "phần", "loại", "màu", "sản", "món", "liệu", "bước", "đổi", "tặng", "mua", "cân", "ký",
            "kg", "gam", "gram", "lít", "mét", "ml",
        )
        val TONE_ON_FIRST = mapOf(
            "oà" to "òa", "oá" to "óa", "oả" to "ỏa", "oã" to "õa", "oạ" to "ọa",
            "oè" to "òe", "oé" to "óe", "oẻ" to "ỏe", "oẽ" to "õe", "oẹ" to "ọe",
            "uỳ" to "ùy", "uý" to "úy", "uỷ" to "ủy", "uỹ" to "ũy", "uỵ" to "ụy",
        )
        val PLAIN_NUMBER = Regex("[0-9]+")
        val GROUPED_PREFIX = Regex("[0-9]{1,3}([.,][0-9]{3})*")
        val GROUPED_NUMBER = Regex("[0-9]{1,3}([.,][0-9]{3})+")
    }
}
