package com.tayyab.scamdetector.analysis

/** What the app can say about a message. */
enum class Verdict { SCAM, LEGITIMATE, UNSURE, NO_MODEL }

/** The result of one check. Values stay null when they are not known. */
data class Analysis(
    val verdict: Verdict,
    val confidence: Float? = null,
    val category: String? = null,
    val language: String? = null,
)

interface MessageAnalyzer {
    fun analyze(text: String): Analysis
}

/** Used until the trained model exists. It never guesses. */
class NoModelAnalyzer : MessageAnalyzer {
    override fun analyze(text: String) = Analysis(Verdict.NO_MODEL)
}
