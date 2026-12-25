package com.tayyab.scamdetector.analysis

import org.json.JSONObject
import java.text.Normalizer

/**
 * Masks personal details and splits a message into clean words, exactly like src/preprocess.py.
 * The patterns come from assets/text_rules.json, which Python writes, so they are not typed twice.
 */
class TextCleaner(rulesJson: String) {
    private val rules = JSONObject(rulesJson)

    private fun pattern(name: String) = Regex(rules.getString(name))
    /** Upper and lower case count as the same in the masking patterns. */
    private fun anyCase(pattern: String) = Regex(pattern, RegexOption.IGNORE_CASE)

    private val invisible = pattern("invisible")
    private val maskRules = rules.getJSONArray("mask").let { list ->
        List(list.length()) { list.getJSONArray(it).let { rule -> rule.getString(0) to anyCase(rule.getString(1)) } }
    }
    private val codeAfterWord = anyCase(rules.getString("code_after_word"))
    private val linkSite = anyCase(rules.getString("link_site"))
    private val shorteners = rules.getJSONArray("shorteners").let { list -> List(list.length()) { list.getString(it) } }.toSet()

    private val handMade = pattern("hand_made")
    private val urduMarks = pattern("urdu_marks")
    private val urduLetters = rules.getJSONObject("urdu_letters").let { map ->
        map.keys().asSequence().associate { it[0] to map.getString(it)[0] }
    }
    private val apostrophes = pattern("apostrophes")
    private val repeated = pattern("repeated")
    private val token = pattern("token")

    /** Turns look-alike forms into plain characters, drops invisible ones and makes digits 0 to 9. */
    private fun standardCharacters(text: String): String {
        val plain = invisible.replace(Normalizer.normalize(text, Normalizer.Form.NFKC), "")
        return plain.map { c ->
            when (c) {
                in '٠'..'٩' -> '0' + (c - '٠')
                in '۰'..'۹' -> '0' + (c - '۰')
                else -> c
            }
        }.joinToString("")
    }

    /** Replaces personal details with placeholders such as <PHONE>. */
    fun mask(text: String): String {
        var masked = standardCharacters(text)
        for ((placeholder, pattern) in maskRules) {
            if (placeholder == "<CODE>") masked = codeAfterWord.replace(masked) { it.groupValues[1] + "<CODE>" }
            masked = pattern.replace(masked) { if (placeholder == "<URL>") maskLink(it.value) else placeholder }
        }
        return masked
    }

    private fun maskLink(link: String): String {
        val site = lowercase(linkSite.find(link)!!.groupValues[1])
        return if (site in shorteners) "<URL_SHORT>" else "<URL>"
    }

    /** The clean words of a message, in order. */
    fun tokens(text: String): List<String> {
        var clean = handMade.replace(mask(text), " ")
        clean = urduMarks.replace(clean.replace("ی\u0654", "ئ"), "")
        clean = clean.map { urduLetters[it] ?: it }.joinToString("")
        clean = apostrophes.replace(clean, "").replace('؟', '?')
        clean = repeated.replace(clean) { it.groupValues[1].repeat(2) }        // pleeeease -> pleease
        return token.findAll(clean).map { if (it.value.startsWith("<")) it.value else lowercase(it.value) }.toList()
    }

    /** Changes only A to Z, because other alphabets have rules that differ between phones. */
    private fun lowercase(text: String) = text.map { if (it in 'A'..'Z') it + ('a' - 'A') else it }.joinToString("")
}
