package com.tayyab.scamdetector.data

import com.tayyab.scamdetector.analysis.Verdict

/** The only place that decides whether a checked message is stored. */
class HistoryRepository(private val dao: HistoryDao, private val settings: SettingsStore) {
    fun find(search: String, verdict: Verdict?) = dao.find(search.trim(), verdict)
    fun recent(count: Int) = dao.recent(count)

    /** Saves the item if the user allows it, and returns it with its new id. */
    suspend fun saveIfAllowed(item: HistoryItem): HistoryItem =
        if (settings.saveHistory) item.copy(id = dao.insert(item)) else item

    /** Puts back an item the user has just deleted. */
    suspend fun restore(item: HistoryItem) = dao.insert(item)
    suspend fun delete(item: HistoryItem) = dao.delete(item.id)
    suspend fun deleteAll() = dao.deleteAll()
}
