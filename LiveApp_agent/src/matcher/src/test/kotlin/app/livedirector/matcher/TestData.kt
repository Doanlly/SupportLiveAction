package app.livedirector.matcher

import app.livedirector.matcher.align.ScriptAligner
import app.livedirector.matcher.index.PhraseIndexBuilder
import app.livedirector.matcher.model.AllowRule
import app.livedirector.matcher.model.DictionarySnapshot
import app.livedirector.matcher.model.EffectiveRules
import app.livedirector.matcher.model.ForbiddenIndex
import app.livedirector.matcher.model.MandatoryRule
import app.livedirector.matcher.model.MandatoryTrigger
import app.livedirector.matcher.model.MatchMode
import app.livedirector.matcher.model.Plan
import app.livedirector.matcher.model.Platform
import app.livedirector.matcher.model.RuleEntry
import app.livedirector.matcher.model.RulesQuery
import app.livedirector.matcher.model.SentenceUnit
import app.livedirector.matcher.model.SessionType
import app.livedirector.matcher.model.SourceLabel
import app.livedirector.matcher.normalize.TextNormalizer
import app.livedirector.matcher.rules.EffectiveRulesResolver

/*
 * SYNTHETIC TEST DATA. The phrases are the illustrative examples of the SRS scenarios of F05. They are not a
 * real dictionary and carry no legal statement.
 */

val normalizer = TextNormalizer()
val matcher = Matcher(normalizer, PhraseIndexBuilder(normalizer))
val aligner = ScriptAligner(normalizer)
val resolver = EffectiveRulesResolver(normalizer)

const val TPBVSK = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh"

fun entry(
    phrase: String,
    severity: Int = 3,
    id: String = phrase,
    replacement: String? = null,
    variants: List<String> = emptyList(),
    matchMode: MatchMode = MatchMode.EXACT_SYLLABLE,
    rowId: Long = 1L,
    platform: String = "all",
    category: String = "all",
    sessionTypes: List<String>? = null,
    versionAdded: Int = 1,
    versionRemoved: Int? = null,
): RuleEntry = RuleEntry(
    entryId = id,
    phrase = phrase,
    variants = variants,
    severity = severity,
    replacement = replacement,
    matchMode = matchMode,
    source = SourceLabel.DICTIONARY,
    rowId = rowId,
    platform = platform,
    category = category,
    sessionTypes = sessionTypes,
    versionAdded = versionAdded,
    versionRemoved = versionRemoved,
    rationale = null,
    sourceRef = null,
)

fun rules(vararg entries: RuleEntry, allow: List<AllowRule> = emptyList()): EffectiveRules =
    EffectiveRules(12, entries.toList(), allow, emptyList(), 0, 0, 0)

fun indexOf(vararg entries: RuleEntry, allow: List<AllowRule> = emptyList()): ForbiddenIndex =
    matcher.buildIndex(rules(*entries, allow = allow))

fun mandatory(id: String, phrase: String, category: String = "all", platform: String = "all"): MandatoryRule =
    MandatoryRule(id, phrase, category, MandatoryTrigger.SESSION_START, null, platform)

val sampleTerms = listOf(
    entry("trị dứt điểm", id = "T1", rowId = 1, category = "tpbvsk", replacement = "hỗ trợ cải thiện"),
    entry("chuyển khoản", id = "T2", rowId = 2, platform = "tiktok"),
    entry("tốt nhất", severity = 2, id = "T3", rowId = 3, sessionTypes = listOf("sales")),
    entry("hàng fake", id = "T4", rowId = 4, category = "thời trang"),
    entry("rẻ hơn Shopee", severity = 2, id = "T5", rowId = 5, platform = "shopee"),
    entry("hết mụn sau 3 ngày", id = "T6", rowId = 6, platform = "tiktok", category = "mỹ phẩm"),
)

val sampleMandatory = listOf(
    mandatory("A", TPBVSK, category = "tpbvsk"),
    mandatory("B", "Hiệu quả có thể khác nhau tùy cơ địa mỗi người", category = "mỹ phẩm"),
    mandatory("C", "Mọi người đặt hàng qua giỏ hàng trên sàn để được bảo vệ quyền lợi nhé"),
)

val sampleSnapshot = DictionarySnapshot(12, sampleTerms, emptyList(), sampleMandatory)

fun query(
    platform: Platform = Platform.TIKTOK,
    categories: List<String> = listOf("tpbvsk"),
    sessionType: SessionType = SessionType.SALES,
    plan: Plan = Plan.PRO_MONTH,
    sponsored: Boolean = false,
): RulesQuery = RulesQuery(platform, categories, sessionType, 12, plan, sponsored)

val sampleScript = listOf(
    SentenceUnit(0, "Chào mọi người đã vào phòng live của mình", "b1"),
    SentenceUnit(1, "Hôm nay mình giới thiệu sản phẩm mới", "b1"),
    SentenceUnit(2, "Sản phẩm này có 3 điểm nổi bật", "b2"),
)
