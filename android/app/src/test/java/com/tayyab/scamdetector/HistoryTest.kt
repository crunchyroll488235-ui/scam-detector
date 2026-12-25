package com.tayyab.scamdetector

import android.database.sqlite.SQLiteDatabase
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.tayyab.scamdetector.analysis.Verdict
import com.tayyab.scamdetector.data.HistoryItem
import kotlinx.coroutines.runBlocking
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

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

    @Test fun `history saved by the first test version survives an update`() {
        // Build a version 1 database by hand, using the table definition Room saved for that version.
        val schema = JSONObject(File("schemas/com.tayyab.scamdetector.data.AppDatabase/1.json").readText()).getJSONObject("database")
        val table = schema.getJSONArray("entities").getJSONObject(0)
        val file = app.getDatabasePath("history.db").apply { parentFile!!.mkdirs() }
        SQLiteDatabase.openOrCreateDatabase(file, null).use { old ->
            old.execSQL(table.getString("createSql").replace("\${TABLE_NAME}", table.getString("tableName")))
            val setup = schema.getJSONArray("setupQueries")
            for (i in 0 until setup.length()) old.execSQL(setup.getString(i))
            old.execSQL("INSERT INTO history (text, verdict, checkedAt) VALUES ('from before', 'NO_MODEL', 1)")
            old.version = 1
        }
        save(item("after update", time = 2))
        assertEquals(listOf("after update", "from before"), find())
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
