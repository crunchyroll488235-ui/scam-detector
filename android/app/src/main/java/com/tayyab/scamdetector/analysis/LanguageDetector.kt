package com.tayyab.scamdetector.analysis

import org.json.JSONObject

/** The codes are the same as in the dataset. UNKNOWN means none of our three languages was found. */
enum class Language(val code: String) { ENGLISH("english"), URDU("urdu"), ROMAN_URDU("roman_urdu"), UNKNOWN("unknown") }

data class DetectedLanguage(val language: Language, val isMixed: Boolean)

/**
 * Finds the language of a message, exactly like src/language.py.
 *
 * Urdu script is found by its letters. English and Roman Urdu share an alphabet, so each word is cut into
 * pieces of 2 and 3 letters. Every piece has a score: above zero means Roman Urdu, below zero means English.
 * Scores are whole numbers, because decimals add up slightly differently in Python and Kotlin.
 */
class LanguageDetector(piecesJson: String, private val cleaner: TextCleaner) {
    private val scores: Map<String, Int> = JSONObject(piecesJson).let { json ->
        json.keys().asSequence().associateWith { json.getInt(it) }
    }

    fun detect(text: String): DetectedLanguage {
        val words = cleaner.tokens(text).filter { LATIN_WORD.matches(it) || URDU_WORD.matches(it) }
        if (words.isEmpty()) return DetectedLanguage(Language.UNKNOWN, false)

        val urdu = words.map { URDU_WORD.matches(it) }
        if (urdu.count { it } * 2 >= words.size) {
            return DetectedLanguage(Language.URDU, longestRun(urdu.map { !it }) >= MIXED_RUN)
        }
        val latin = words.filter { LATIN_WORD.matches(it) }
        val isRoman = score(latin) > 0
        // Look at each word with its neighbours, because one short word says little by itself.
        val other = latin.indices.map { i ->
            (score(latin.subList(maxOf(0, i - 1), minOf(latin.size, i + 2))) > 0) != isRoman
        }
        val mixed = longestRun(other) >= MIXED_RUN || longestRun(urdu) >= MIXED_RUN
        return DetectedLanguage(if (isRoman) Language.ROMAN_URDU else Language.ENGLISH, mixed)
    }

    /** Total score of all pieces. */
    private fun score(words: List<String>): Int = words.flatMap { pieces(it) }.sumOf { scores[it] ?: 0 }

    private fun pieces(word: String): List<String> {
        val padded = " $word "
        return listOf(2, 3).flatMap { size -> (0..padded.length - size).map { padded.substring(it, it + size) } }
    }

    private fun longestRun(flags: List<Boolean>): Int {
        var best = 0
        var run = 0
        for (flag in flags) {
            run = if (flag) run + 1 else 0
            best = maxOf(best, run)
        }
        return best
    }

    private companion object {
        const val MIXED_RUN = 4       // the same number as in src/language.py
        val LATIN_WORD = Regex("[a-z\u00c0-\u024f]+")
        val URDU_WORD = Regex("[\u0620-\u06ff\u0750-\u077f]+")
    }
}
