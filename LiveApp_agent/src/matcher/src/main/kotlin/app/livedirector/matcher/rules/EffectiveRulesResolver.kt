package app.livedirector.matcher.rules

import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.MatcherLimits
import app.livedirector.matcher.model.PersonalKeyword
import app.livedirector.matcher.model.Plan
import app.livedirector.matcher.model.Platform
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.RulesQuery
import app.livedirector.matcher.model.SessionType
import app.livedirector.matcher.model.SourceLabel
import app.livedirector.matcher.model.Syllable
import app.livedirector.matcher.normalize.TextNormalizer
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Calculates the effective rules of a session (BR-001, BR-003) and merges the personal keywords. A pure
 * function of its inputs; it writes nothing and logs nothing.
 *
 * Unit ID: `CMP_MATCH_UT_005`
 * SWE.1: LD_EffectiveRules_UC_001, LD_EffectiveRules_UC_002
 * SWE.2: CMP-MATCH-RULES
 */
@Singleton
public class EffectiveRulesResolver @Inject constructor(private val normalizer: TextNormalizer) {

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_001`
     * Trace: LD_EffectiveRules_UC_001, LD_EffectiveRules_UC_002.
     *
     * Drops and counts invalid rows, filters by platform, category, session type and version, keeps one row
     * per phrase, narrows for the Free plan and merges the personal keywords. A keyword that repeats a row
     * narrowed away by the plan brings that row back. Never throws for bad data.
     */
    public fun resolve(
        query: RulesQuery,
        snapshot: DictionarySnapshot,
        personal: List<PersonalKeyword>,
    ): EffectiveRules {
        val platform = when (query.platform) {
            Platform.TIKTOK -> "tiktok"
            Platform.SHOPEE -> "shopee"
            Platform.FACEBOOK -> "facebook"
            Platform.OTHER -> "khac"
        }
        val keyed = snapshot.entries.map {
            val syllables = normalizer.normalize(it.phrase).syllables
            Term(keyOf(syllables), it, listOf(it.entryId), syllables)
        }
        val valid = keyed.filter { isValidRow(it) }
        val unique = dedupe(valid.filter { appliesTo(it.entry, query, platform) })
        val planned = unique.filter {
            query.plan != Plan.FREE || it.entry.severity == MatcherLimits.MAX_SEVERITY
        }
        val merged = mergePersonal(planned, unique, personal)
        val mergedKeys = merged.terms.mapTo(HashSet()) { it.key }
        val entryIdByAlias = merged.terms.flatMap { term -> term.aliasIds.map { it to term.entry.entryId } }.toMap()
        val allowlist = snapshot.allowlist
            .mapNotNull { rule -> entryIdByAlias[rule.entryId]?.let { rule.copy(entryId = it) } }
            .distinct()
            .sortedWith(compareBy({ it.entryId }, { it.contextPhrase }))
        return EffectiveRules(
            dictVersion = query.dictVersion,
            entries = merged.terms.map { it.entry },
            allowlist = allowlist,
            mandatory = mandatoryFor(snapshot.mandatory, query, platform),
            excludedInvalidRows = keyed.size - valid.size,
            excludedByPlan = unique.count { it.key !in mergedKeys },
            excludedInvalidPersonal = merged.invalidCount,
        )
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_002`
     *
     * Returns the normalized accented form of a phrase, the identity used to find duplicates.
     */
    private fun keyOf(syllables: List<Syllable>): String = syllables.joinToString(" ") { it.accented }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_003`
     *
     * A row needs a phrase with at least one syllable, a severity from 1 to 3 and a known platform.
     */
    private fun isValidRow(term: Term): Boolean =
        term.key.isNotEmpty() &&
            term.entry.severity in MatcherLimits.MIN_SEVERITY..MatcherLimits.MAX_SEVERITY &&
            term.entry.platform in ROW_PLATFORMS

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_004`
     *
     * BR-001: platform, category, session type and dictionary version of the row fit the query.
     */
    private fun appliesTo(entry: RuleEntry, query: RulesQuery, platform: String): Boolean {
        val types = entry.sessionTypes
        val removed = entry.versionRemoved
        return (entry.platform == ALL || entry.platform == platform) &&
            (entry.category == ALL || entry.category in query.categories) &&
            (types == null || query.sessionType.name.lowercase() in types) &&
            entry.versionAdded <= query.dictVersion &&
            (removed == null || removed > query.dictVersion)
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_005`
     *
     * Keeps one row per phrase: the highest severity, then the smallest row id. The winner answers for the
     * ids of the rows it replaces, so their allowlist contexts are kept.
     */
    private fun dedupe(terms: List<Term>): List<Term> {
        val bySeverity = compareByDescending<Term> { it.entry.severity }
        val order = bySeverity.thenBy { it.entry.rowId }.thenBy { it.entry.entryId }
        return terms.groupBy { it.key }.values
            .map { group ->
                val winner = group.sortedWith(order).first()
                winner.copy(aliasIds = group.map { it.entry.entryId })
            }
            .sortedWith(compareBy<Term> { it.entry.rowId }.thenBy { it.entry.entryId })
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_006`
     *
     * Adds the personal keywords. An invalid or repeated keyword is counted. A keyword that repeats a
     * dictionary row keeps the variants, the allowlist and the replacement of that row and raises its severity
     * to the higher of the two levels (PROP-03 M4).
     */
    private fun mergePersonal(planned: List<Term>, applicable: List<Term>, personal: List<PersonalKeyword>): Merge {
        val byKey = LinkedHashMap<String, Term>()
        for (term in planned) byKey[term.key] = term
        val bySaying by lazy { sayings(applicable) }
        val accepted = HashSet<String>()
        var invalid = 0
        for (keyword in personal) {
            val syllables = normalizer.normalize(keyword.phrase).syllables
            val key = keyOf(syllables)
            val level = keyword.severity ?: MatcherLimits.DEFAULT_PERSONAL_SEVERITY
            val valid = key.isNotEmpty() && level in MatcherLimits.MIN_SEVERITY..MatcherLimits.MAX_SEVERITY
            if (!valid || !accepted.add(key)) {
                invalid++
                continue
            }
            val row = rowFor(syllables, bySaying)
            if (row == null) {
                val typed = syllables.any { it.fromDigits }
                val phrase = if (typed) keyword.phrase.trim().lowercase() else key
                byKey[key] = Term(key, personalEntry(keyword.id, phrase, level), emptyList(), syllables)
                continue
            }
            val current = byKey[row.key]
            if (current != null && level <= current.entry.severity) continue
            val raised = row.entry.copy(severity = maxOf(level, row.entry.severity), source = SourceLabel.PERSONAL)
            byKey[row.key] = row.copy(entry = raised)
        }
        return Merge(byKey.values.toList(), invalid)
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_008`
     *
     * Returns the dictionary row whose phrase is said like the keyword: the same normalized form first, then the
     * other reading of a number written in digits.
     */
    private fun rowFor(keyword: List<Syllable>, bySaying: Map<String, List<Term>>): Term? {
        val key = keyOf(keyword)
        bySaying[key]?.firstOrNull { it.key == key }?.let { return it }
        return normalizer.readings(keyword).firstNotNullOfOrNull { said ->
            bySaying[keyOf(said)]?.firstOrNull { row ->
                normalizer.fitsNumbers(keyword, 0, keyword.size, normalizer.shapeOf(row.syllables))
            }
        }
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_009`
     *
     * Builds the rule of a keyword that repeats no dictionary row: exact matching, no variant, no replacement.
     */
    private fun personalEntry(id: String, phrase: String, level: Int): RuleEntry = RuleEntry(
        entryId = id,
        phrase = phrase,
        variants = emptyList(),
        severity = level,
        replacement = null,
        matchMode = MatchMode.EXACT_SYLLABLE,
        source = SourceLabel.PERSONAL,
        rowId = 0L,
        platform = ALL,
        category = ALL,
        sessionTypes = null,
        versionAdded = 0,
        versionRemoved = null,
        rationale = null,
        sourceRef = null,
    )

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_007`
     *
     * Mandatory phrases are filtered by platform and category only. The cooperation disclosure is kept only
     * for a sponsored review session.
     */
    private fun mandatoryFor(rules: List<MandatoryRule>, query: RulesQuery, platform: String): List<MandatoryRule> {
        val sponsoredReview = query.sponsored && query.sessionType == SessionType.REVIEW
        return rules
            .filter { it.platform == ALL || it.platform == platform }
            .filter { it.category == ALL || it.category in query.categories }
            .filter { !it.sponsoredOnly || sponsoredReview }
            .sortedBy { it.phraseId }
    }

    /**
     * Method ID: `CMP_MATCH_UT_005_MT_010`
     *
     * Indexes the rows by every way to say their phrase.
     */
    private fun sayings(rows: List<Term>): Map<String, List<Term>> = rows
        .flatMap { row -> normalizer.readings(row.syllables).map { keyOf(it) to row } }
        .groupBy({ it.first }, { it.second })

    private data class Term(
        val key: String,
        val entry: RuleEntry,
        val aliasIds: List<String>,
        val syllables: List<Syllable>,
    )

    private data class Merge(val terms: List<Term>, val invalidCount: Int)

    private companion object {
        const val ALL = "all"
        val ROW_PLATFORMS = setOf(ALL, "tiktok", "shopee", "facebook")
    }
}
