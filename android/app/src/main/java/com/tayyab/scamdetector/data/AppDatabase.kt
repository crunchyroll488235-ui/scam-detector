package com.tayyab.scamdetector.data

import android.content.Context
import androidx.room.AutoMigration
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase

/** Room upgrades an older history by itself, so an app update never loses saved messages. */
@Database(entities = [HistoryItem::class], version = 2, autoMigrations = [AutoMigration(from = 1, to = 2)])
abstract class AppDatabase : RoomDatabase() {
    abstract fun historyDao(): HistoryDao

    companion object {
        fun open(context: Context) =
            Room.databaseBuilder(context, AppDatabase::class.java, "history.db").build()
    }
}
