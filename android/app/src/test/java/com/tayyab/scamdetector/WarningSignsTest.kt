package com.tayyab.scamdetector

import androidx.test.ext.junit.runners.AndroidJUnit4
import com.tayyab.scamdetector.ui.SignText
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class WarningSignsTest {
    /** Every sign found, as "sign: marked text", in a fixed order. */
    private fun found(text: String) =
        app.warningSigns.find(text).map { "${it.sign}: ${text.substring(it.start, it.end)}" }.sorted()

    private fun strings(array: JSONArray) = List(array.length()) { array.getString(it) }

    /** The same made-up cases are checked in Python by tests/test_warning_signs.py. */
    @Test fun `shared cases`() {
        val cases = JSONArray(javaClass.getResource("/warning_sign_cases.json")!!.readText())
        for (i in 0 until cases.length()) {
            val case = cases.getJSONObject(i)
            val signs = case.getJSONObject("signs")
            val expected = signs.keys().asSequence().flatMap { s -> strings(signs.getJSONArray(s)).map { "$s: $it" } }
            assertEquals(case.getString("text"), expected.toList().sorted(), found(case.getString("text")))
        }
    }

    /** Real messages stay out of Git, so this runs only after `python -m src.warning_signs`. */
    @Test fun `same signs as Python on all collected messages`() {
        val file = File("../../data/interim/warning_signs_parity.json")
        assumeTrue("run python -m src.warning_signs first", file.exists())
        val cases = JSONArray(file.readText())
        assertTrue(cases.length() > 1000)
        var different = 0
        for (i in 0 until cases.length()) {
            val case: JSONObject = cases.getJSONObject(i)
            val signs = case.getJSONArray("signs")
            val expected = List(signs.length()) { signs.getJSONArray(it).let { s -> "${s.getString(0)}: ${s.getString(1)}" } }
            if (expected.sorted() != found(case.getString("text"))) different++
        }
        println("Compared ${cases.length()} messages, $different different")
        assertEquals(0, different)
    }

    @Test fun `every sign has a title and a reason`() {
        val rules = JSONObject(app.assets.open("warning_signs.json").bufferedReader().readText()).getJSONArray("signs")
        val ids = List(rules.length()) { rules.getJSONObject(it).getString("id") }
        val lines = SignText.lines(app, ids.map { com.tayyab.scamdetector.analysis.SignMatch(it, 0, 0) })
        assertEquals(ids.size, lines.map { it.title }.toSet().size)
    }

    @Test fun `longest allowed message is fast`() {
        app.warningSigns.find("warm up")
        for (piece in listOf("a", "send ", "otp ", "a.", "account ", "لفظ ", "ghalti ")) {
            val start = System.nanoTime()
            app.warningSigns.find(piece.repeat(5000 / piece.length))
            val ms = (System.nanoTime() - start) / 1_000_000
            assertTrue("$piece took $ms ms", ms < 1000)
        }
    }
}
