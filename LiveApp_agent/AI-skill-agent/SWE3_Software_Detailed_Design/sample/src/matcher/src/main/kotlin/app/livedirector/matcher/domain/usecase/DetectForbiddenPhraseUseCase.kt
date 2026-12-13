package app.livedirector.matcher.domain.usecase

import app.livedirector.matcher.domain.model.MatchErrorCode
import app.livedirector.matcher.domain.model.MatchHit
import app.livedirector.matcher.domain.model.MatchResult
import app.livedirector.matcher.domain.model.PhraseIndex
import java.text.Normalizer
import javax.inject.Inject

/**
 * Detects forbidden phrases in an ASR partial transcript within the NFR-PERF-001 budget.
 *
 * Unit ID: `CMP_MATCH_UT_001`
 * SWE.1: LD_LiveGuardian_UC_001
 * SWE.2: CMP-MATCH
 */
class DetectForbiddenPhraseUseCase @Inject constructor() {

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_001`
     * Trace: LD_LiveGuardian_UC_001 (LD_LiveGuardian_UC_001_SC_MAIN_001).
     *
     * Finds the forbidden phrases of [index] in [partialText] and applies the BR-007 false-alarm rules.
     * Pure CPU work; the caller chooses the dispatcher.
     *
     * @return [MatchResult.Hits] (possibly empty) or [MatchResult.Failure] when the input cannot be searched.
     */
    fun findForbidden(partialText: String, index: PhraseIndex): MatchResult {
        if (!index.isReady) return MatchResult.Failure(MatchErrorCode.INDEX_NOT_READY)
        if (partialText.length > MAX_TEXT_LENGTH) return MatchResult.Failure(MatchErrorCode.TEXT_TOO_LONG)
        val syllables = normalizeSyllables(partialText)
        val candidates = index.candidates(syllables)
        return MatchResult.Hits(applyFalseAlarmRules(candidates, syllables))
    }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_002`
     *
     * Normalizes [text] (Unicode NFC, lower case) and splits it into syllables.
     */
    private fun normalizeSyllables(text: String): List<String> =
        Normalizer.normalize(text, Normalizer.Form.NFC)
            .lowercase()
            .split(WHITESPACE)
            .filter { it.isNotEmpty() }

    /**
     * Method ID: `CMP_MATCH_UT_001_MT_003`
     *
     * Drops allowlisted hits and no-diacritics matches shorter than [MIN_SYLLABLES_NO_DIACRITICS] (BR-007).
     */
    private fun applyFalseAlarmRules(candidates: List<MatchHit>, syllables: List<String>): List<MatchHit> =
        candidates.filter { hit ->
            !hit.allowlisted &&
                !(hit.matchedWithoutDiacritics && hit.syllableCount < MIN_SYLLABLES_NO_DIACRITICS) &&
                hit.syllableCount <= syllables.size
        }

    private companion object {
        /** SIG_Matcher_001 upper bound. */
        const val MAX_TEXT_LENGTH = 2000

        /** BR-007: minimum syllables for a match that needed diacritics to be stripped. */
        const val MIN_SYLLABLES_NO_DIACRITICS = 3

        val WHITESPACE = Regex("\\s+")
    }
}
