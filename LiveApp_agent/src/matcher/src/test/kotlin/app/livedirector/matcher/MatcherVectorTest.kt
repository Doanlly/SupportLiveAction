package app.livedirector.matcher

import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MatchMode
import org.junit.Assert.assertEquals
import org.junit.Test

/*
 * Runs matcher_vectors.json, the behaviour contract shared with the server filter of F03 (A-F05-203).
 * The vectors are SYNTHETIC TEST DATA. The JSON reader below covers only what the file uses, so the module
 * needs no JSON library.
 */
class MatcherVectorTest {

    private val vectors: Map<*, *> by lazy {
        val stream = checkNotNull(javaClass.getResourceAsStream("/matcher_vectors.json")) { "vector file missing" }
        JsonReader(stream.use { it.readBytes().toString(Charsets.UTF_8) }).read() as Map<*, *>
    }

    @Test
    fun normalizationMatchesTheSharedVectors() {
        val cases = vectors.objects("normalize")
        check(cases.isNotEmpty())
        for (case in cases) {
            val result = normalizer.normalize(case.text("text"))
            assertEquals(case.text("id"), case["accented"], result.syllables.map { it.accented })
            assertEquals(case.text("id"), case["unaccented"], result.syllables.map { it.unaccented })
        }
    }

    @Test
    fun matchingMatchesTheSharedVectors() {
        val index = sharedIndex()
        val cases = vectors.objects("matchCases")
        check(cases.isNotEmpty())
        for (case in cases) {
            val expected = case.objects("hits").map { hit -> HIT_FIELDS.map { hit[it] } }
            val actual = matcher.findForbidden(case.text("text"), index).map {
                listOf(it.entryId, it.severity, it.matchedText, it.startChar, it.endChar, it.basis.name)
            }
            assertEquals(case.text("id"), expected, actual)
        }
    }

    private fun sharedIndex(): ForbiddenIndex {
        val shared = vectors["rules"] as Map<*, *>
        val entries = shared.objects("entries").map {
            entry(
                phrase = it.text("phrase"),
                id = it.text("entryId"),
                severity = it["severity"] as Int,
                variants = (it["variants"] as List<*>).map { variant -> variant as String },
                matchMode = MatchMode.valueOf(it.text("matchMode")),
            )
        }
        val allow = shared.objects("allowlist").map { AllowRule(it.text("entryId"), it.text("contextPhrase")) }
        return indexOf(*entries.toTypedArray(), allow = allow)
    }

    private fun Map<*, *>.objects(key: String): List<Map<*, *>> = (get(key) as List<*>).map { it as Map<*, *> }

    private fun Map<*, *>.text(key: String): String = get(key) as String

    private class JsonReader(private val source: String) {
        private var at = 0

        fun read(): Any {
            skipSpace()
            return when (source[at]) {
                '{' -> readObject()
                '[' -> readArray()
                '"' -> readString()
                else -> readInt()
            }
        }

        private fun readObject(): Map<String, Any> {
            val result = LinkedHashMap<String, Any>()
            readItems('}') {
                skipSpace()
                val key = readString()
                expect(':')
                result[key] = read()
            }
            return result
        }

        private fun readArray(): List<Any> {
            val result = ArrayList<Any>()
            readItems(']') { result.add(read()) }
            return result
        }

        private fun readItems(close: Char, item: () -> Unit) {
            at++
            skipSpace()
            if (source[at] == close) {
                at++
                return
            }
            while (true) {
                item()
                skipSpace()
                if (source[at++] == close) return
            }
        }

        private fun readString(): String {
            expect('"')
            val result = StringBuilder()
            while (source[at] != '"') {
                var c = source[at++]
                if (c == '\\') {
                    c = source[at++]
                    if (c == 'u') {
                        c = source.substring(at, at + HEX_LENGTH).toInt(HEX).toChar()
                        at += HEX_LENGTH
                    }
                }
                result.append(c)
            }
            at++
            return result.toString()
        }

        private fun readInt(): Int {
            val start = at
            while (source[at].isDigit() || source[at] == '-') at++
            return source.substring(start, at).toInt()
        }

        private fun expect(c: Char) {
            skipSpace()
            check(source[at++] == c) { "expected $c at ${at - 1}" }
        }

        private fun skipSpace() {
            while (source[at].isWhitespace()) at++
        }
    }

    private companion object {
        const val HEX = 16
        const val HEX_LENGTH = 4
        val HIT_FIELDS = listOf("entryId", "severity", "matchedText", "startChar", "endChar", "basis")
    }
}
