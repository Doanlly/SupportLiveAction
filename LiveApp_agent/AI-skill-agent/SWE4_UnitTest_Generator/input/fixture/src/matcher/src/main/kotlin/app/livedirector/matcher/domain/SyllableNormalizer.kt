package app.livedirector.matcher.domain

import java.text.Normalizer

/**
 * Chuẩn hóa văn bản ASR theo BR-006 (1)(2): Unicode NFC, chữ thường, bỏ dấu câu,
 * tách âm tiết; mỗi âm tiết giữ cả dạng có dấu và không dấu.
 */
object SyllableNormalizer {

    private val PUNCTUATION = Regex("[\\p{P}\\p{S}]")

    /** Âm tiết sau chuẩn hóa: [accented] giữ dấu, [plain] đã bỏ dấu ("đ" -> "d"). */
    data class Syllable(val accented: String, val plain: String)

    fun normalize(text: String): List<Syllable> {
        val nfc = Normalizer.normalize(text, Normalizer.Form.NFC).lowercase()
        val cleaned = PUNCTUATION.replace(nfc, " ")
        return cleaned.split(' ', '\t', '\n')
            .filter { it.isNotBlank() }
            .map { Syllable(accented = it, plain = stripDiacritics(it)) }
    }

    fun stripDiacritics(syllable: String): String {
        val nfd = Normalizer.normalize(syllable, Normalizer.Form.NFD)
        val noMarks = nfd.filter { Character.getType(it) != Character.NON_SPACING_MARK.toInt() }
        return noMarks.replace('đ', 'd')
    }
}
