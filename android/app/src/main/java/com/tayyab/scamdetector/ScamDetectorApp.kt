package com.tayyab.scamdetector

import android.app.Application
import com.tayyab.scamdetector.analysis.LanguageDetector
import com.tayyab.scamdetector.analysis.MessageAnalyzer
import com.tayyab.scamdetector.analysis.NoModelAnalyzer
import com.tayyab.scamdetector.analysis.TextCleaner
import com.tayyab.scamdetector.analysis.WarningSigns
import com.tayyab.scamdetector.data.AppDatabase
import com.tayyab.scamdetector.data.HistoryRepository
import com.tayyab.scamdetector.data.SettingsStore

/** Creates the few objects that the whole app shares. */
class ScamDetectorApp : Application() {
    val settings by lazy { SettingsStore(this) }
    val history by lazy { HistoryRepository(AppDatabase.open(this).historyDao(), settings) }

    /** The trained model replaces this line in Phase 4. */
    val analyzer: MessageAnalyzer by lazy { NoModelAnalyzer(languages) }

    val warningSigns by lazy { WarningSigns(read("warning_signs.json")) }
    val cleaner by lazy { TextCleaner(read("text_rules.json")) }
    val languages by lazy { LanguageDetector(read("language_pieces.json"), cleaner) }

    private fun read(asset: String) = assets.open(asset).bufferedReader().use { it.readText() }
}
