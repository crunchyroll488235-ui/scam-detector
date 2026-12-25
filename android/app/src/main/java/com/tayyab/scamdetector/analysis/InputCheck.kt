package com.tayyab.scamdetector.analysis

/** Checks the typed text before it is analysed. */
enum class InputProblem { EMPTY, NO_WORDS, TOO_LONG }

object InputCheck {
    const val MAX_LENGTH = 5000

    /** Returns null when the text can be checked. */
    fun problemWith(text: String): InputProblem? = when {
        text.isBlank() -> InputProblem.EMPTY
        text.length > MAX_LENGTH -> InputProblem.TOO_LONG
        text.none { it.isLetter() } -> InputProblem.NO_WORDS      // only emoji, digits or symbols
        else -> null
    }
}
