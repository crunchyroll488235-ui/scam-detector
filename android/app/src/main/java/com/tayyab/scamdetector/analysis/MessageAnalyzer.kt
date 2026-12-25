package com.tayyab.scamdetector.analysis

/** What the app can say about a message. */
enum class Verdict { SCAM, LEGITIMATE, UNSURE, NO_MODEL }

/** The result of one check. Values stay null when they are not known. */
data class Analysis(
    val verdict: Verdict,
    val confidence: Float? = null,
    val category: String? = null,
    val language: Language? = null,
    val isMixed: Boolean = false,
)

interface MessageAnalyzer {
    fun analyze(text: String): Analysis
}

/** Used until the trained model exists. It finds the language but never guesses whether a message is a scam. */
class NoModelAnalyzer(private val languages: LanguageDetector) : MessageAnalyzer {
    override fun analyze(text: String): Analysis {
        val found = languages.detect(text)
        return Analysis(Verdict.NO_MODEL, language = found.language, isMixed = found.isMixed)
    }
}
