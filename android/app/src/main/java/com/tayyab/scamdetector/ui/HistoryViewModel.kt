package com.tayyab.scamdetector.ui

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider.AndroidViewModelFactory.Companion.APPLICATION_KEY
import androidx.lifecycle.switchMap
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.tayyab.scamdetector.ScamDetectorApp
import com.tayyab.scamdetector.analysis.Verdict
import com.tayyab.scamdetector.data.HistoryItem
import com.tayyab.scamdetector.data.HistoryRepository
import kotlinx.coroutines.launch

class HistoryViewModel(private val history: HistoryRepository) : ViewModel() {
    private data class Filter(val search: String = "", val verdict: Verdict? = null)
    private val filter = MutableLiveData(Filter())

    /** The list updates by itself when the filter or the database changes. */
    val items: LiveData<List<HistoryItem>> = filter.switchMap { history.find(it.search, it.verdict) }
    val isFiltered get() = filter.value != Filter()

    fun search(text: String) { filter.value = filter.value!!.copy(search = text) }
    fun show(verdict: Verdict?) { filter.value = filter.value!!.copy(verdict = verdict) }

    fun delete(item: HistoryItem) { viewModelScope.launch { history.delete(item) } }
    fun restore(item: HistoryItem) { viewModelScope.launch { history.restore(item) } }
    fun deleteAll() { viewModelScope.launch { history.deleteAll() } }

    companion object {
        val Factory = viewModelFactory {
            initializer { HistoryViewModel((this[APPLICATION_KEY] as ScamDetectorApp).history) }
        }
    }
}
