package com.tayyab.scamdetector

import androidx.test.ext.junit.runners.AndroidJUnit4
import com.tayyab.scamdetector.analysis.Language
import com.tayyab.scamdetector.analysis.Verdict
import org.json.JSONArray
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Python wrote the expected answers with `python -m src.export`. Kotlin must give the same ones. */
@RunWith(AndroidJUnit4::class)
class LanguageTest {
    /** Returns a description of every difference between Kotlin and Python. */
    private fun differences(json: String): List<String> {
        val cases = JSONArray(json)
        assertTrue(cases.length() > 0)
        val wrong = mutableListOf<String>()
        for (i in 0 until cases.length()) {
            val case = cases.getJSONObject(i)
            val text = case.getString("text")
            val language = app.languages.detect(text)
            val pairs = listOf(
                case.getString("masked") to app.cleaner.mask(text),
                case.getString("cleaned") to app.cleaner.tokens(text).joinToString(" "),
                case.getString("language") to language.language.code,
                case.getBoolean("mixed") to language.isMixed,
            )
            pairs.filter { it.first != it.second }.forEach { wrong += "message $i: Python=${it.first} Kotlin=${it.second}" }
        }
        println("Compared ${cases.length()} texts, ${wrong.size} different")
        return wrong
    }

    @Test fun `made-up messages`() =
        assertEquals(emptyList<String>(), differences(javaClass.getResource("/text_cases.json")!!.readText()))

    @Test fun `all collected texts`() {
        val file = File("../../data/interim/text_parity.json")          // real messages, so this file is not in Git
        assumeTrue("run python -m src.export first", file.exists())
        assertEquals(emptyList<String>(), differences(file.readText()).take(5))
    }

    @Test fun `without a model the app finds the language but never guesses a verdict`() {
        val result = app.analyzer.analyze("Mubarak ho, aap ka inaam nikla hai, apna PIN bhejein")
        assertEquals(Verdict.NO_MODEL, result.verdict)
        assertEquals(Language.ROMAN_URDU, result.language)
    }

    @Test fun `longest allowed message is fast`() {
        app.languages.detect("warm up")
        for (piece in listOf("a", "a.", "1 ", "word ", "لفظ ", "🎁")) {
            val start = System.nanoTime()
            app.languages.detect(piece.repeat(5000 / piece.length))
            val ms = (System.nanoTime() - start) / 1_000_000
            assertTrue("$piece took $ms ms", ms < 1000)
        }
    }
}
