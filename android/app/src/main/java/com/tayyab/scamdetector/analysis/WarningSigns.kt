package com.tayyab.scamdetector.analysis

import org.json.JSONArray
import org.json.JSONObject
import java.text.Normalizer

/** One warning sign and the part of the message that caused it. */
data class SignMatch(val sign: String, val start: Int, val end: Int)

/**
 * Finds warning signs, such as a shortened link or a request for an OTP, with fixed rules.
 * It explains, it does not decide: the result never changes the model's answer.
 *
 * The rules are in assets/warning_signs.json. src/warning_signs.py does the same steps in Python,
 * and both must pass the same test cases.
 */
class WarningSigns(rulesJson: String) {
    private class Rule(val sign: String, val patterns: List<Regex>, val unless: List<Regex>)

    private val rules: List<Rule>

    init {
        val signs = JSONObject(rulesJson).getJSONArray("signs")
        rules = (0 until signs.length()).map { signs.getJSONObject(it) }.map { sign ->
            val phrases = listOf("english", "roman_urdu", "urdu").flatMap { sign.optJSONArray(it).toList() }
            Rule(
                sign = sign.getString("id"),
                patterns = sign.optJSONArray("raw").toList().map { Regex(it) } + phrases.map { toRegex(it) },
                unless = sign.optJSONArray("unless").toList().map { toRegex(it) },
            )
        }
    }

    fun find(text: String): List<SignMatch> {
        val (folded, places) = fold(text)
        val found = mutableListOf<SignMatch>()
        val links = mutableListOf<IntRange>()
        for (rule in rules) for (pattern in rule.patterns) for (match in pattern.findAll(folded)) {
            val range = match.range
            val sentence = sentenceAround(folded, range)
            if (rule.unless.any { it.containsMatchIn(sentence) }) continue
            // A shortened link was already reported, so do not report it again as a link.
            if (rule.sign == "link" && links.any { range.first <= it.last && it.first <= range.last }) continue
            if (rule.sign == "link" || rule.sign == "short_link") links += range
            // Go up to the next kept character, so a mark after the last letter is included.
            found += SignMatch(rule.sign, places[range.first], places.getOrElse(range.last + 1) { text.length })
        }
        return found
    }

    private companion object {
        const val LETTER = "a-z0-9\u0620-\u06ff"      // used instead of \w, which Android and Python read differently
        const val SENTENCE_END = ".!?\n۔؟"
        const val APOSTROPHES = "'\u2018\u2019`"

        val INVISIBLE = Regex("[\u00ad\u061c\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufe00-\ufe0f\ufeff]")
        val URDU_MARKS = Regex("[\u0610-\u061a\u0640\u064b-\u0652\u0656-\u065f\u0670\u06d6-\u06ed]")
        val URDU_LETTERS = mapOf(
            'ي' to 'ی', 'ى' to 'ی', 'ك' to 'ک', 'ه' to 'ہ', 'ة' to 'ہ', 'ۀ' to 'ۂ', 'أ' to 'ا', 'إ' to 'ا'
        )
        val JOINED = mapOf("ا\u0653" to 'آ', "و\u0654" to 'ؤ', "ی\u0654" to 'ئ')

        fun JSONArray?.toList(): List<String> = if (this == null) emptyList() else List(length()) { getString(it) }

        /** Turns a readable phrase from the rules file into a regular expression. */
        fun toRegex(phrase: String): Regex {
            val gap = "[^$LETTER]+"
            val pattern = phrase.replace(" ... ", "\u0000").replace("(", "(?:").replace(" ", gap)
                .replace("\u0000", "(?:$gap|$gap[^$SENTENCE_END]{0,60}?$gap)")
            return Regex("(?<![$LETTER])$pattern(?![$LETTER])")
        }

        /** Makes text uniform for matching and remembers where every character came from. */
        fun fold(text: String): Pair<String, List<Int>> {
            val letters = StringBuilder()
            val places = mutableListOf<Int>()
            var place = 0
            while (place < text.length) {
                val code = text.codePointAt(place)                 // an emoji takes two places, so read whole characters
                val original = String(Character.toChars(code))
                if (!INVISIBLE.matches(original)) {
                    for (raw in Normalizer.normalize(original, Normalizer.Form.NFKC)) {
                        val c = simplify(raw)
                        val joined = letters.lastOrNull()?.let { JOINED["$it$c"] }
                        if (joined != null) {
                            letters[letters.length - 1] = joined
                        } else if (!URDU_MARKS.matches(c.toString()) && c !in APOSTROPHES) {
                            letters.append(c)
                            places += place
                        }
                    }
                }
                place += Character.charCount(code)
            }
            return letters.toString() to places
        }

        private fun simplify(c: Char): Char = when (c) {
            in 'A'..'Z' -> c + ('a' - 'A')
            in '٠'..'٩' -> '0' + (c - '٠')
            in '۰'..'۹' -> '0' + (c - '۰')
            else -> URDU_LETTERS[c] ?: c
        }

        fun sentenceAround(text: String, range: IntRange): String {
            var start = range.first
            var end = range.last + 1
            while (start > 0 && text[start - 1] !in SENTENCE_END) start--
            while (end < text.length && text[end] !in SENTENCE_END) end++
            return text.substring(start, end)
        }
    }
}
