package app.livedirector.matcher

import app.livedirector.matcher.index.PhraseIndexBuilder
import app.livedirector.matcher.model.CoverageResult
import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.IndexStatus
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MatchBasis
import app.livedirector.matcher.model.MatchHit
import app.livedirector.matcher.model.MatcherLimits
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.Syllable
import app.livedirector.matcher.model.TrieNode
import app.livedirector.matcher.normalize.TextNormalizer
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.math.roundToLong

/**
 * Entry point of phrase matching: builds the rule index, finds banned terms and measures the coverage of
 * mandatory phrases. Keeps no state and no input text between calls.
 *
 * Unit ID: `CMP_MATCH_UT_001`
 * SWE.1: LD_PhraseMatch_UC_001, LD_PhraseMatch_UC_002, LD_PhraseMatch_UC_003
 * SWE.2: CMP-MATCH
 */
@Singleton
public class Matcher @Inject constructor(
    private val normalizer: TextNormalizer,
    private val builder: PhraseIndexBuilder,
) {

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_001`
     * Trace: LD_PhraseMatch_UC_002.
     *
     * Builds the rule index of a session. CPU-bound: the caller picks the dispatcher.
     */
    public fun buildIndex(rules: EffectiveRules): ForbiddenIndex = builder.build(rules)

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_002`
     * Trace: LD_PhraseMatch_UC_001.
     *
     * Finds the banned terms of an ASR text. Returns an empty list at once when the index is not ready.
     */
    public fun findForbidden(text: String, index: ForbiddenIndex): List<MatchHit> = when (index) {
        is ForbiddenIndex.Ready -> search(text, index)
        ForbiddenIndex.NotReady -> emptyList()
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_003`
     * Trace: LD_PhraseMatch_UC_001 (LD_PhraseMatch_UC_001_SC_ALTERNATE_006).
     *
     * Finds the banned terms of a written text with the same rules as [findForbidden].
     */
    public fun scanWritten(text: String, index: ForbiddenIndex): List<MatchHit> = when (index) {
        is ForbiddenIndex.Ready -> search(text, index)
        ForbiddenIndex.NotReady -> emptyList()
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_004`
     * Trace: LD_PhraseMatch_UC_003.
     *
     * Counts the syllables of the phrase found in order within a span of the text of at most twice the phrase
     * length. The caller applies its own threshold to the ratio.
     */
    public fun coverage(text: String, phrase: MandatoryRule): CoverageResult {
        val wanted = normalizer.normalize(phrase.phrase).syllables
        if (wanted.isEmpty()) return CoverageResult(phrase.phraseId, 0.0, false, 0, 0)
        val spoken = normalizer.normalize(text).syllables
        val span = wanted.size * MatcherLimits.COVERAGE_SPAN_FACTOR
        var best = 0
        for (start in 0..maxOf(0, spoken.size - span)) {
            best = maxOf(best, countInOrder(wanted, spoken.subList(start, minOf(spoken.size, start + span))))
        }
        val ratio = (best * RATIO_SCALE / wanted.size).roundToLong() / RATIO_SCALE
        return CoverageResult(phrase.phraseId, ratio, best == wanted.size, best, wanted.size)
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_005`
     * Trace: LD_PhraseMatch_UC_001 (LD_PhraseMatch_UC_001_SC_EXCEPTION_001).
     *
     * Tells "index not ready" apart from "no match".
     */
    public fun indexStatus(index: ForbiddenIndex): IndexStatus =
        if (index is ForbiddenIndex.Ready) IndexStatus.READY else IndexStatus.NOT_READY

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_006`
     *
     * Normalizes the text, collects the candidates, keeps one per occurrence, drops the allowlisted ones and
     * orders the hits by position and then by severity.
     */
    private fun search(text: String, index: ForbiddenIndex.Ready): List<MatchHit> {
        val syllables = normalizer.normalize(text).syllables
        val candidates = findCandidates(syllables, index)
        if (candidates.isEmpty()) return emptyList()
        val allowed = contextSpans(index.allowlistTrie, syllables, syllables.map { it.accentedForms })
        val plain = syllables.map { it.unaccentedForms }
        val allowedUnaccented = contextSpans(index.allowlistUnaccentedTrie, syllables, plain)
        return merge(candidates, syllables, index.entries)
            .filterNot { hit ->
                val contexts = if (hit.basis == MatchBasis.UNACCENTED) allowed + allowedUnaccented else allowed
                contexts.any { it.entryIndex == hit.entryIndex && it.from <= hit.from && hit.to <= it.to }
            }
            .map {
                val entry = index.entries[it.entryIndex]
                val start = syllables[it.from].startChar
                val end = syllables[it.to - 1].endChar
                MatchHit(
                    entryId = entry.entryId,
                    severity = entry.severity,
                    matchedText = text.substring(start, end),
                    startChar = start,
                    endChar = end,
                    replacement = entry.replacement,
                    source = entry.source,
                    allowlisted = false,
                    basis = it.basis,
                )
            }
            .sortedWith(compareBy<MatchHit> { it.startChar }.thenByDescending { it.severity }.thenBy { it.entryId })
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_007`
     *
     * Looks up every start position in the accented, unaccented and wildcard tries.
     */
    private fun findCandidates(syllables: List<Syllable>, index: ForbiddenIndex.Ready): List<Candidate> {
        val accented = syllables.map { it.accentedForms }
        val unaccented = syllables.map { it.unaccentedForms }
        val found = ArrayList<Candidate>()
        for (start in syllables.indices) {
            walk(index.accentedTrie, syllables, accented, start, start, MatchBasis.EXACT, found)
            walk(index.unaccentedTrie, syllables, unaccented, start, start, MatchBasis.UNACCENTED, found)
            walkFuzzy(index.wildcardKeys, syllables, accented, start, start, found)
        }
        return found
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_008`
     *
     * Follows one trie from [start], trying every reading of each syllable, and records every term that ends on
     * the way without cutting a number. An exact match of a variant is recorded as a variant match.
     */
    private fun walk(
        node: TrieNode,
        syllables: List<Syllable>,
        keys: List<List<String>>,
        start: Int,
        at: Int,
        basis: MatchBasis,
        found: MutableList<Candidate>,
    ) {
        if (at == keys.size) return
        for (key in keys[at]) {
            val child = node.children[key] ?: continue
            for (term in child.terms) {
                if (!normalizer.fitsNumbers(syllables, start, at + 1, term.shape)) continue
                val actual = if (basis == MatchBasis.EXACT && term.variant) MatchBasis.VARIANT else basis
                found.add(Candidate(term.entryIndex, start, at + 1, actual))
            }
            walk(child, syllables, keys, start, at + 1, basis, found)
        }
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_009`
     *
     * Follows the wildcard trie: each key holds exactly one wildcard, so every term reached differs from the
     * text in at most one syllable. A term never ends inside a number.
     */
    private fun walkFuzzy(
        node: TrieNode,
        syllables: List<Syllable>,
        keys: List<List<String>>,
        start: Int,
        at: Int,
        found: MutableList<Candidate>,
    ) {
        for (term in node.terms) {
            if (!normalizer.fitsNumbers(syllables, start, at, term.shape)) continue
            found.add(Candidate(term.entryIndex, start, at, MatchBasis.FUZZY))
        }
        if (at == keys.size) return
        for (key in keys[at]) {
            node.children[key]?.let { walkFuzzy(it, syllables, keys, start, at + 1, found) }
        }
        node.children[TrieNode.WILDCARD_KEY]?.let { walkFuzzy(it, syllables, keys, start, at + 1, found) }
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_010`
     *
     * Keeps one candidate for each occurrence of an entry: among overlapping spans the strongest basis wins,
     * then the longest span (A-F05-207).
     */
    private fun merge(found: List<Candidate>, syllables: List<Syllable>, entries: List<RuleEntry>): List<Candidate> {
        val order = compareBy<Candidate> { it.basis.ordinal }.thenByDescending { it.to - it.from }.thenBy { it.from }
        return found.groupBy { entries[it.entryIndex].entryId }.values.flatMap { group ->
            val kept = ArrayList<Candidate>()
            for (next in group.sortedWith(order)) {
                val overlaps = kept.any {
                    syllables[next.from].startChar < syllables[it.to - 1].endChar &&
                        syllables[it.from].startChar < syllables[next.to - 1].endChar
                }
                if (!overlaps) kept.add(next)
            }
            kept
        }
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_011`
     *
     * Returns the spans of the text that are allowlist contexts.
     */
    private fun contextSpans(root: TrieNode, syllables: List<Syllable>, keys: List<List<String>>): List<Candidate> {
        val found = ArrayList<Candidate>()
        for (start in keys.indices) walk(root, syllables, keys, start, start, MatchBasis.EXACT, found)
        return found
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_012`
     *
     * Longest common subsequence of phrase and text span. The unaccented form counts only for phrases of at
     * least three syllables.
     */
    private fun countInOrder(wanted: List<Syllable>, spoken: List<Syllable>): Int {
        val unaccentedAllowed = wanted.size >= MatcherLimits.UNACCENTED_MIN_SYLLABLES
        val row = IntArray(spoken.size + 1)
        for (target in wanted) {
            var diagonal = 0
            for (j in 1..spoken.size) {
                val above = row[j]
                val heard = spoken[j - 1]
                // Most syllables have one reading: compare them directly, the lists cost three times as much.
                val same = if (heard.alternate == null && target.alternate == null) {
                    heard.accented == target.accented || (unaccentedAllowed && heard.unaccented == target.unaccented)
                } else {
                    heard.accentedForms.any(target.accentedForms::contains) ||
                        (unaccentedAllowed && heard.unaccentedForms.any(target.unaccentedForms::contains))
                }
                row[j] = if (same) diagonal + 1 else maxOf(above, row[j - 1])
                diagonal = above
            }
        }
        return row[spoken.size]
    }

    private data class Candidate(val entryIndex: Int, val from: Int, val to: Int, val basis: MatchBasis)

    private companion object {
        const val RATIO_SCALE = 1000.0
    }
}
