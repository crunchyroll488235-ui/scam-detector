package com.tayyab.scamdetector

import com.tayyab.scamdetector.analysis.InputCheck.MAX_LENGTH
import com.tayyab.scamdetector.analysis.InputCheck.problemWith
import com.tayyab.scamdetector.analysis.InputProblem
import com.tayyab.scamdetector.analysis.NoModelAnalyzer
import com.tayyab.scamdetector.analysis.Verdict
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class InputCheckTest {
    @Test fun `empty or blank text`() {
        assertEquals(InputProblem.EMPTY, problemWith(""))
        assertEquals(InputProblem.EMPTY, problemWith(" \n\t "))
    }

    @Test fun `text without words`() {
        assertEquals(InputProblem.NO_WORDS, problemWith("🎁🎁😀"))
        assertEquals(InputProblem.NO_WORDS, problemWith("12345 !!"))
    }

    @Test fun `length limit`() {
        assertNull(problemWith("a".repeat(MAX_LENGTH)))
        assertEquals(InputProblem.TOO_LONG, problemWith("a".repeat(MAX_LENGTH + 1)))
    }

    @Test fun `normal text in all three languages`() {
        listOf("Hi", "Kal class hai", "کل کلاس ہے", "Dear customer آپ کا کارڈ 🎁").forEach { assertNull(problemWith(it)) }
    }

    @Test fun `without a model the app never guesses`() {
        assertEquals(Verdict.NO_MODEL, NoModelAnalyzer().analyze("You won a prize, send your PIN").verdict)
    }
}
