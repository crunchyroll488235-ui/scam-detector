package com.tayyab.scamdetector.data

import androidx.lifecycle.LiveData
import androidx.room.Dao
import androidx.room.Insert
import androidx.room.Query
import com.tayyab.scamdetector.analysis.Verdict

/** The database queries. Room checks this SQL when the app is built. */
@Dao
interface HistoryDao {
    @Insert
    suspend fun insert(item: HistoryItem): Long

    /** An empty search or a null verdict means "do not filter". */
    @Query(
        """SELECT * FROM history
           WHERE (:verdict IS NULL OR verdict = :verdict)
             AND (:search = '' OR instr(lower(text), lower(:search)) > 0)
           ORDER BY checkedAt DESC, id DESC"""
    )
    fun find(search: String, verdict: Verdict?): LiveData<List<HistoryItem>>

    @Query("SELECT * FROM history ORDER BY checkedAt DESC, id DESC LIMIT :count")
    fun recent(count: Int): LiveData<List<HistoryItem>>

    @Query("DELETE FROM history WHERE id = :id")
    suspend fun delete(id: Long)

    @Query("DELETE FROM history")
    suspend fun deleteAll()
}
