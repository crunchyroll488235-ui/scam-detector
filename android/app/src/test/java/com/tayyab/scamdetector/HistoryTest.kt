package com.tayyab.scamdetector

import androidx.test.ext.junit.runners.AndroidJUnit4
import com.tayyab.scamdetector.analysis.Verdict
import com.tayyab.scamdetector.data.HistoryItem
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class HistoryTest {
    private val history get() = app.history

    private fun find(search: String = "", verdict: Verdict? = null): List<String> {
        var found: List<HistoryItem>? = null
        val live = history.find(search, verdict)
        live.observeForever { found = it }
        waitUntil("query answered") { found != null }
        return found!!.map { it.text }
    }

    private fun save(vararg items: HistoryItem) = runBlocking { items.map { history.saveIfAllowed(it) } }

    @Test fun `saved messages come back newest first`() {
        save(item("old", time = 1), item("new", time = 2))
        assertEquals(listOf("new", "old"), find())
    }

    @Test fun `nothing is stored when history is off`() {
        app.settings.saveHistory = false
        assertEquals(0L, save(item("private"))[0].id)
        assertEquals(emptyList<String>(), find())
    }

    @Test fun `search ignores case and finds Urdu`() {
        save(item("Your PARCEL is here"), item("کل کلاس ہے"))
        assertEquals(listOf("Your PARCEL is here"), find("parcel"))
        assertEquals(listOf("کل کلاس ہے"), find(" کلاس "))
    }

    @Test fun `search treats percent sign as an ordinary character`() {
        save(item("20% off"), item("hello"))
        assertEquals(listOf("20% off"), find("%"))
    }

    @Test fun `filter by result, together with search`() {
        save(item("bank one", Verdict.SCAM), item("bank two", Verdict.LEGITIMATE), item("other", Verdict.SCAM))
        assertEquals(listOf("other", "bank one"), find(verdict = Verdict.SCAM))
        assertEquals(listOf("bank one"), find("bank", Verdict.SCAM))
    }

    @Test fun `delete one, bring it back, delete all`() {
        val (first, second) = save(item("first", time = 1), item("second", time = 2))
        assertNotEquals(first.id, second.id)
        runBlocking { history.delete(first) }
        assertEquals(listOf("second"), find())
        runBlocking { history.restore(first) }
        assertEquals(listOf("second", "first"), find())
        runBlocking { history.deleteAll() }
        assertEquals(emptyList<String>(), find())
    }
}
