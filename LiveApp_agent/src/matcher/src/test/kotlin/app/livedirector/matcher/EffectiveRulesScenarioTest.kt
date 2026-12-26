package app.livedirector.matcher

import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.PersonalKeyword
import app.livedirector.matcher.model.Plan
import app.livedirector.matcher.model.Platform
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.SessionType
import app.livedirector.matcher.model.SourceLabel
import org.junit.Assert.assertEquals
import org.junit.Test

/** SRS use cases LD_EffectiveRules_UC_001 and LD_EffectiveRules_UC_002. */
class EffectiveRulesScenarioTest {

    private fun EffectiveRules.phrases(): List<String> = entries.map { it.phrase }

    private fun resolveTerms(vararg terms: RuleEntry): EffectiveRules =
        resolver.resolve(query(), DictionarySnapshot(12, terms.toList(), emptyList(), emptyList()), emptyList())

    private fun dictionaryRules(): EffectiveRules = resolver.resolve(query(), sampleSnapshot, emptyList())

    private fun keyword(id: String, phrase: String, level: Int?) = PersonalKeyword(id, phrase, level, "owner")

    private fun merge(vararg personal: PersonalKeyword): EffectiveRules =
        resolver.resolve(query(), sampleSnapshot, personal.toList())

    @Test
    fun LD_EffectiveRules_UC_001_SC_MAIN_001() {
        val result = dictionaryRules()

        assertEquals(listOf("trị dứt điểm", "chuyển khoản", "tốt nhất"), result.phrases())
        assertEquals(listOf("A", "C"), result.mandatory.map { it.phraseId })
        assertEquals(0, result.excludedInvalidRows)
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_ALTERNATE_001() {
        val result = resolver.resolve(query(sessionType = SessionType.KNOWLEDGE), sampleSnapshot, emptyList())

        assertEquals(listOf("trị dứt điểm", "chuyển khoản"), result.phrases())
        assertEquals(listOf("A", "C"), result.mandatory.map { it.phraseId })
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_ALTERNATE_002() {
        val result = resolver.resolve(query(categories = listOf("tpbvsk", "mỹ phẩm")), sampleSnapshot, emptyList())

        assertEquals(listOf("trị dứt điểm", "chuyển khoản", "tốt nhất", "hết mụn sau 3 ngày"), result.phrases())
        assertEquals(listOf("A", "B", "C"), result.mandatory.map { it.phraseId })
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_ALTERNATE_003() {
        val result = resolveTerms(
            entry("duy nhất", severity = 2, id = "17", rowId = 17, replacement = "được nhiều khách yêu thích"),
            entry("duy nhất", severity = 3, id = "21", rowId = 21, platform = "tiktok", category = "tpbvsk",
                replacement = "hỗ trợ cải thiện"),
        )

        val only = result.entries.single()
        assertEquals(3, only.severity)
        assertEquals(21L, only.rowId)
        assertEquals("hỗ trợ cải thiện", only.replacement)
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_ALTERNATE_004() {
        val result = resolver.resolve(query(plan = Plan.FREE), sampleSnapshot, emptyList())

        assertEquals(listOf("trị dứt điểm", "chuyển khoản"), result.phrases())
        assertEquals(listOf("A", "C"), result.mandatory.map { it.phraseId })
        assertEquals(1, result.excludedByPlan)
        assertEquals(0, result.excludedInvalidRows)
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_EDGE_001() {
        val result = resolver.resolve(query(platform = Platform.OTHER), sampleSnapshot, emptyList())

        assertEquals(listOf("trị dứt điểm", "tốt nhất"), result.phrases())
        assertEquals(listOf("A", "C"), result.mandatory.map { it.phraseId })
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_EDGE_002() {
        val result = resolveTerms(
            entry("trị dứt điểm", rowId = 1, category = "tpbvsk", versionAdded = 1, versionRemoved = 12),
            entry("chuyển khoản", rowId = 2, category = "tpbvsk", versionAdded = 1, versionRemoved = 13),
            entry("thay thuốc", rowId = 3, category = "tpbvsk", versionAdded = 12),
            entry("không cần uống thuốc", rowId = 4, category = "tpbvsk", versionAdded = 13),
        )

        assertEquals(listOf("chuyển khoản", "thay thuốc"), result.phrases())
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_EDGE_003() {
        val later = entry("duy nhất", id = "21", rowId = 21, replacement = "được nhiều khách yêu thích")
        val earlier = entry("duy nhất", id = "17", rowId = 17, platform = "tiktok", category = "tpbvsk",
            replacement = "hỗ trợ cải thiện")

        val result = resolveTerms(later, earlier)

        assertEquals("hỗ trợ cải thiện", result.entries.single().replacement)
        assertEquals(result, resolveTerms(earlier, later))
    }

    @Test
    fun LD_EffectiveRules_UC_001_SC_EXCEPTION_001() {
        val result = resolveTerms(
            entry("trị dứt điểm", rowId = 31, category = "tpbvsk"),
            entry("", rowId = 32, category = "tpbvsk"),
            entry("chuyển khoản", severity = 4, rowId = 33, platform = "tiktok"),
            entry("tốt nhất", severity = 2, rowId = 34, platform = "zalo"),
        )

        assertEquals(listOf("trị dứt điểm"), result.phrases())
        assertEquals(3, result.excludedInvalidRows)
    }

    @Test
    fun LD_EffectiveRules_UC_002_SC_MAIN_001() {
        val result = merge(keyword("P1", "nói thật là", null), keyword("P2", "Shop Hoa Mai", 3))

        assertEquals(5, result.entries.size)
        assertEquals(listOf("nói thật là", "shop hoa mai"), result.phrases().takeLast(2))
        assertEquals(listOf(2, 3), result.entries.takeLast(2).map { it.severity })
        assertEquals(2, result.entries.count { it.source == SourceLabel.PERSONAL })
        assertEquals(dictionaryRules().entries, result.entries.take(3))
        assertEquals(dictionaryRules().mandatory, result.mandatory)
        assertEquals(listOf("shop", "hoa", "mai"), normalizer.normalize("Shop Hoa Mai").syllables.map { it.accented })
    }

    @Test
    fun LD_EffectiveRules_UC_002_SC_ALTERNATE_001() {
        val best = sampleTerms.single { it.phrase == "tốt nhất" }
            .copy(variants = listOf("tốt nhứt"), replacement = "được nhiều khách yêu thích")
        val terms = sampleTerms.map { if (it.entryId == best.entryId) best else it }
        val context = AllowRule(best.entryId, "cố gắng tốt nhất")
        val snapshot = sampleSnapshot.copy(entries = terms, allowlist = listOf(context))
        val personal = listOf(
            keyword("P1", "Chuyển Khoản", 1),
            keyword("P2", "trị dứt điểm", 3),
            keyword("P3", "Tốt Nhất", 3),
        )

        val result = resolver.resolve(query(), snapshot, personal)

        assertEquals(3, result.entries.size)
        val byPhrase = result.entries.associateBy { it.phrase }
        assertEquals(SourceLabel.DICTIONARY, byPhrase.getValue("chuyển khoản").source)
        assertEquals("hỗ trợ cải thiện", byPhrase.getValue("trị dứt điểm").replacement)
        assertEquals(SourceLabel.DICTIONARY, byPhrase.getValue("trị dứt điểm").source)
        val raised = byPhrase.getValue("tốt nhất")
        assertEquals(best.copy(severity = 3, source = SourceLabel.PERSONAL), raised)
        assertEquals(listOf(context), result.allowlist)
        assertEquals(0, result.excludedInvalidPersonal)
    }

    @Test
    fun LD_EffectiveRules_UC_002_SC_ALTERNATE_002() {
        val merged = merge(keyword("P1", "nói thật là", null), keyword("P2", "Shop Hoa Mai", 3))
        val index = matcher.buildIndex(merged)

        val hits = matcher.scanWritten("Ghé Shop Hoa Mai nhé, hàng này trị dứt điểm luôn!", index)

        assertEquals(listOf(4 to 16, 31 to 43), hits.map { it.startChar to it.endChar })
        assertEquals(listOf("Shop Hoa Mai", "trị dứt điểm"), hits.map { it.matchedText })
        assertEquals(listOf(SourceLabel.PERSONAL, SourceLabel.DICTIONARY), hits.map { it.source })
        assertEquals(listOf(null, "hỗ trợ cải thiện"), hits.map { it.replacement })
        assertEquals(listOf(3, 3), hits.map { it.severity })
    }

    @Test
    fun LD_EffectiveRules_UC_002_SC_EDGE_001() {
        val result = merge()

        assertEquals(dictionaryRules(), result)
        assertEquals(0, result.entries.count { it.source == SourceLabel.PERSONAL })
    }

    @Test
    fun LD_EffectiveRules_UC_002_SC_EXCEPTION_001() {
        val result = merge(
            keyword("P1", "Shop Hoa Mai", 3),
            keyword("P2", "!!!", 2),
            keyword("P3", "nói thật là", 4),
            keyword("P4", "shop hoa mai", 2),
        )

        assertEquals(4, result.entries.size)
        assertEquals(3, result.excludedInvalidPersonal)
        assertEquals(3, result.entries.last().severity)
        assertEquals(dictionaryRules().entries, result.entries.take(3))
    }
}
