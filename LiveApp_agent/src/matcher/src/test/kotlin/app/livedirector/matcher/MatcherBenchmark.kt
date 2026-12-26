package app.livedirector.matcher

import app.livedirector.matcher.model.AlignCursor
import app.livedirector.matcher.model.AlignRequest
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.StepDirection
import java.util.Random

/*
 * Timing of the matcher on a PC JVM with a SYNTHETIC dictionary (random syllables, not real banned terms).
 * The figures say nothing about a phone: they only show the order of magnitude and catch regressions.
 * Run the main function; it is not a unit test.
 */

private val ONSETS = "b c d đ g h kh l m n ng nh ph s t th tr v".split(" ")
private val RIMES = "a à á an ân ang e ê en i iêm o ô ơn u ư ưng ương ai ay".split(" ")

private const val SEED = 20261224L
private const val WARM_UP = 3000
private const val SAMPLES = 5000

private fun Random.syllable(): String = ONSETS[nextInt(ONSETS.size)] + RIMES[nextInt(RIMES.size)]

private fun Random.phrase(min: Int, max: Int): String =
    (0 until min + nextInt(max - min + 1)).joinToString(" ") { syllable() }

private fun syntheticTerms(count: Int, random: Random): List<RuleEntry> = (0 until count).map { i ->
    entry(
        random.phrase(2, 6),
        severity = 1 + i % 3,
        id = "B$i",
        rowId = i.toLong(),
        variants = if (i % 4 == 0) listOf(random.phrase(2, 5)) else emptyList(),
        matchMode = if (i % 10 == 0) MatchMode.FUZZY else MatchMode.EXACT_SYLLABLE,
    )
}

/** A text of [length] syllables; every fifth call plants a term so that hits are exercised too. */
private fun partial(random: Random, length: Int, terms: List<RuleEntry>, call: Int): String {
    val words = MutableList(length) { random.syllable() }
    if (call % 5 == 0) words[random.nextInt(words.size)] = terms[random.nextInt(terms.size)].phrase
    return words.joinToString(" ")
}

private fun micros(nanos: Long): String = "%.3f ms".format(nanos / 1_000_000.0)

private fun report(name: String, samples: LongArray) {
    samples.sort()
    fun at(share: Double) = samples[((samples.size - 1) * share).toInt()]
    val figures = listOf("p50" to at(0.5), "p95" to at(0.95), "p99" to at(0.99), "max" to samples.last())
    println("$name | n=${samples.size} | " + figures.joinToString(" | ") { "${it.first} ${micros(it.second)}" })
}

private inline fun sample(warmUp: Int, count: Int, call: (Int) -> Unit): LongArray {
    for (i in 0 until warmUp) call(i)
    return LongArray(count) { i ->
        val start = System.nanoTime()
        call(i)
        System.nanoTime() - start
    }
}

private fun usedHeap(): Long {
    repeat(4) { System.gc(); Thread.sleep(50) }
    return Runtime.getRuntime().let { it.totalMemory() - it.freeMemory() }
}

fun main() {
    val java = System.getProperty("java.version")
    val cores = Runtime.getRuntime().availableProcessors()
    println("PC JVM $java, $cores logical processors, synthetic data, seed $SEED")
    var blackhole = 0L
    val coldTerms = syntheticTerms(300, Random(SEED))
    val coldStart = System.nanoTime()
    val coldIndex = matcher.buildIndex(rules(*coldTerms.toTypedArray()))
    println("buildIndex 300 terms, first call in a cold JVM: ${micros(System.nanoTime() - coldStart)}")
    blackhole += matcher.indexStatus(coldIndex).ordinal

    for (size in listOf(300, 500, 1500, 2000)) {
        val random = Random(SEED + size)
        val terms = syntheticTerms(size, random)
        val effective = rules(*terms.toTypedArray())
        report("buildIndex $size terms", sample(15, 30) {
            blackhole += (matcher.buildIndex(effective) as ForbiddenIndex.Ready).termCount
        })
        val before = usedHeap()
        val held = (0 until 8).map { matcher.buildIndex(effective) }
        val perIndex = (usedHeap() - before) / held.size
        println("index heap $size terms (average of ${held.size}): %.2f MB".format(perIndex / 1_048_576.0))
        val index = held.first()
        for (length in listOf(5, 20, 40)) {
            val texts = List(512) { partial(random, length, terms, it) }
            report(
                "findForbidden $size terms, partial of $length syllables",
                sample(WARM_UP, SAMPLES) { blackhole += matcher.findForbidden(texts[it % texts.size], index).size },
            )
        }
    }

    val random = Random(SEED)
    val terms = syntheticTerms(2000, random)
    val index = matcher.buildIndex(rules(*terms.toTypedArray()))
    val script = List(300) { SentenceUnit(it, partial(random, 12, terms, it), "b${it / 10}") }
    val whole = script.joinToString(". ") { it.text }
    val spoken = normalizer.normalize(whole).spokenLength
    report("scanWritten 2000 terms, script of 300 sentences ($spoken syllables) in one call",
        sample(30, 100) { blackhole += matcher.scanWritten(whole, index).size })
    report("scanWritten 2000 terms, 300 sentences one by one",
        sample(10, 50) { script.forEach { sentence -> blackhole += matcher.scanWritten(sentence.text, index).size } })

    val heard = List(300) { script[it].text.split(" ").take(9).joinToString(" ") }
    report("align, 300-sentence script", sample(WARM_UP, SAMPLES) {
        val at = it % 299
        blackhole += aligner.align(AlignRequest(heard[at], script, AlignCursor(at, 0))).cursor.syllableOffset
    })

    report("step, 300-sentence script", sample(WARM_UP, SAMPLES) {
        blackhole += aligner.step(AlignCursor(it % 300, 2), StepDirection.FORWARD, script).cursor.sentenceIndex
    })

    val phrase = mandatory("m", TPBVSK)
    for (length in listOf(40, 200, 2000)) {
        val text = partial(random, length, terms, 1)
        report("coverage, 17-syllable phrase in $length syllables",
            sample(200, 1000) { blackhole += matcher.coverage(text, phrase).matchedSyllables })
    }

    val snapshot = DictionarySnapshot(12, terms, emptyList(), sampleMandatory)
    report("resolve, 2000 rows", sample(20, 100) {
        blackhole += resolver.resolve(query(), snapshot, emptyList()).entries.size
    })
    println("checksum $blackhole")
}
