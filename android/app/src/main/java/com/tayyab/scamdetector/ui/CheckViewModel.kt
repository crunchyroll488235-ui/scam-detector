package com.tayyab.scamdetector.ui

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.tayyab.scamdetector.ScamDetectorApp
import com.tayyab.scamdetector.analysis.InputCheck
import com.tayyab.scamdetector.analysis.InputProblem
import com.tayyab.scamdetector.analysis.MessageAnalyzer
import com.tayyab.scamdetector.analysis.SignMatch
import com.tayyab.scamdetector.analysis.WarningSigns
import com.tayyab.scamdetector.data.HistoryItem
import com.tayyab.scamdetector.data.HistoryRepository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/** What the Result screen shows. The signs are found again each time, so they are not stored. */
data class ShownResult(val item: HistoryItem, val signs: List<SignMatch>)

/** Shared by the Home, History and Result screens. It survives screen rotation. */
class CheckViewModel(
    private val history: HistoryRepository,
    private val analyzer: MessageAnalyzer,
    private val warningSigns: WarningSigns,
) : ViewModel() {
    private val shown = MutableLiveData<ShownResult?>(null)
    /** The message on the Result screen. */
    val current: LiveData<ShownResult?> = shown
    val recent = history.recent(3)

    /** Returns the problem with the text, or null when the check has started. */
    fun check(text: String, onDone: () -> Unit): InputProblem? {
        InputCheck.problemWith(text)?.let { return it }
        viewModelScope.launch {
            // Analysis can be slow, so it runs away from the thread that draws the screen.
            val result = withContext(Dispatchers.Default) { analyzer.analyze(text) }
            val saved = history.saveIfAllowed(
                HistoryItem(
                    text = text, verdict = result.verdict, confidence = result.confidence,
                    category = result.category, language = result.language, isMixed = result.isMixed,
                    checkedAt = System.currentTimeMillis(),
                )
            )
            show(saved)
            onDone()
        }
        return null
    }

    fun open(item: HistoryItem, onDone: () -> Unit) {
        viewModelScope.launch {
            show(item)
            onDone()
        }
    }

    private suspend fun show(item: HistoryItem) {
        val signs = withContext(Dispatchers.Default) { warningSigns.find(item.text) }
        shown.value = ShownResult(item, signs)
    }

    companion object {
        /** Tells Android how to create this class. */
        val Factory = viewModelFactory {
            initializer {
                val app = this[APPLICATION_KEY] as ScamDetectorApp
                CheckViewModel(app.history, app.analyzer, app.warningSigns)
            }
        }
    }
}
