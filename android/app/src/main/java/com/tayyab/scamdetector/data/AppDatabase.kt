package com.tayyab.scamdetector.data

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

@Database(entities = [HistoryItem::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun historyDao(): HistoryDao

    companion object {
        fun open(context: Context) =
            Room.databaseBuilder(context, AppDatabase::class.java, "history.db").build()
    }
}
