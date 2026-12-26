package app.livedirector.matcher.index

import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.MatcherLimits
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.TermRef
import app.livedirector.matcher.model.TrieNode
import app.livedirector.matcher.normalize.TextNormalizer
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Builds the immutable rule index of a session: syllable tries, wildcard keys and allowlist (BR-006 step 4).
 *
 * Unit ID: `CMP_MATCH_UT_003`
 * SWE.1: LD_PhraseMatch_UC_002
 * SWE.2: CMP-MATCH-IDX
 */
@Singleton
public class PhraseIndexBuilder @Inject constructor(private val normalizer: TextNormalizer) {

    /**
     * Method ID: `CMP_MATCH_UT_003_MT_001`
     * Trace: LD_PhraseMatch_UC_002.
     *
     * Indexes phrases, variants and allowlist contexts by every reading of their spoken syllables and applies
     * the BR-007 length thresholds to each form. A wildcard never replaces a number or "phần trăm". An entry
     * whose phrase has no syllable is not indexed.
     */
    public fun build(rules: EffectiveRules): ForbiddenIndex {
        val entries = ArrayList<RuleEntry>()
        val accented = Node()
        val unaccented = Node()
        val wildcard = Node()
        for (entry in rules.entries) {
            val forms = (listOf(entry.phrase) + entry.variants).map { normalizer.normalize(it).syllables }
            if (forms.first().isEmpty()) continue
            val entryIndex = entries.size
            entries.add(entry)
            forms.forEachIndexed { formIndex, form ->
                if (form.isEmpty()) return@forEachIndexed
                val term = TermRef(entryIndex, formIndex > 0, normalizer.shapeOf(form))
                val readings = normalizer.readings(form)
                val keyed = readings.map { reading -> reading.map { it.accented } }
                for (keys in keyed) insert(accented, keys, term)
                if (form.size >= MatcherLimits.UNACCENTED_MIN_SYLLABLES) {
                    val plain = readings.map { reading -> reading.map { it.unaccented } }.distinct()
                    for (keys in plain) insert(unaccented, keys, term)
                }
                if (entry.matchMode == MatchMode.FUZZY && form.size >= MatcherLimits.FUZZY_MIN_SYLLABLES) {
                    val replaceable = form.indices.filterNot { normalizer.isNumberOrPercent(form, it) }
                    for (keys in keyed) {
                        for (position in replaceable) {
                            val masked = keys.mapIndexed { i, key -> if (i == position) TrieNode.WILDCARD_KEY else key }
                            insert(wildcard, masked, term)
                        }
                    }
                }
            }
        }
        val allow = Node()
        val allowUnaccented = Node()
        val indexesById = entries.indices.groupBy { entries[it].entryId }
        for (rule in rules.allowlist) {
            val context = normalizer.normalize(rule.contextPhrase).syllables
            if (context.isEmpty()) continue
            val shape = normalizer.shapeOf(context)
            val readings = normalizer.readings(context)
            for (entryIndex in indexesById[rule.entryId].orEmpty()) {
                val term = TermRef(entryIndex, false, shape)
                for (reading in readings) {
                    insert(allow, reading.map { it.accented }, term)
                    insert(allowUnaccented, reading.map { it.unaccented }, term)
                }
            }
        }
        return ForbiddenIndex.Ready(
            rules.dictVersion,
            entries.size,
            entries,
            freeze(accented),
            freeze(unaccented),
            freeze(wildcard),
            freeze(allow),
            freeze(allowUnaccented),
        )
    }

    /**
     * Method ID: `CMP_MATCH_UT_003_MT_002`
     *
     * Adds one key sequence to a trie under construction.
     */
    private fun insert(root: Node, keys: List<String>, term: TermRef) {
        var node = root
        for (key in keys) node = node.children.getOrPut(key) { Node() }
        node.terms.add(term)
    }

    /**
     * Method ID: `CMP_MATCH_UT_003_MT_003`
     *
     * Copies a trie under construction into its immutable form.
     */
    private fun freeze(node: Node): TrieNode =
        TrieNode(node.children.mapValues { freeze(it.value) }.toMap(), node.terms.toList())

    private class Node {
        val children = HashMap<String, Node>()
        val terms = ArrayList<TermRef>(0)
    }
}
