package com.tayyab.scamdetector.data

import androidx.room.Entity
import androidx.room.PrimaryKey
import com.tayyab.scamdetector.analysis.Verdict

/** One checked message, stored as one row in SQLite. An id of 0 means "not saved". */
@Entity(tableName = "history")
data class HistoryItem(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val text: String,
    val verdict: Verdict,
    val confidence: Float?,
    val category: String?,
    val language: String?,
    val checkedAt: Long,
)
