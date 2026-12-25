package com.tayyab.scamdetector.ui

import android.os.Bundle
import android.view.View
import androidx.core.view.isVisible
import androidx.core.widget.doAfterTextChanged
import androidx.fragment.app.Fragment
import androidx.fragment.app.activityViewModels
import androidx.fragment.app.viewModels
import androidx.lifecycle.Lifecycle
import androidx.navigation.fragment.findNavController
import androidx.recyclerview.widget.ItemTouchHelper
import androidx.recyclerview.widget.RecyclerView
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.google.android.material.snackbar.Snackbar
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.analysis.Verdict
import com.tayyab.scamdetector.databinding.FragmentHistoryBinding

class HistoryFragment : Fragment(R.layout.fragment_history) {
    private val model: HistoryViewModel by viewModels { HistoryViewModel.Factory }
    private val check: CheckViewModel by activityViewModels { CheckViewModel.Factory }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val views = FragmentHistoryBinding.bind(view)
        val adapter = HistoryAdapter { check.open(it) { openResult() } }
        views.list.adapter = adapter

        model.items.observe(viewLifecycleOwner) {
            adapter.submitList(it)
            views.empty.isVisible = it.isEmpty()
            views.empty.setText(if (model.isFiltered) R.string.history_no_match else R.string.history_empty)
            views.deleteAll.isEnabled = it.isNotEmpty() || model.isFiltered
        }
        views.search.doAfterTextChanged { model.search(it.toString()) }
        views.filters.setOnCheckedStateChangeListener { _, checked ->
            model.show(
                when (checked.firstOrNull()) {
                    R.id.filter_scam -> Verdict.SCAM
                    R.id.filter_unsure -> Verdict.UNSURE
                    R.id.filter_legitimate -> Verdict.LEGITIMATE
                    else -> null
                }
            )
        }
        views.deleteAll.setOnClickListener {
            MaterialAlertDialogBuilder(requireContext())
                .setTitle(R.string.delete_all_title)
                .setMessage(R.string.delete_all_text)
                .setNegativeButton(R.string.cancel, null)
                .setPositiveButton(R.string.delete_all) { _, _ -> model.deleteAll() }
                .show()
        }
        swipeToDelete(view, adapter).attachToRecyclerView(views.list)
    }

    private fun openResult() {
        if (!lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) return
        val navigation = findNavController()
        if (navigation.currentDestination?.id == R.id.historyFragment) navigation.navigate(R.id.resultFragment)
    }

    /** Swiping is a shortcut. The Result screen has a Delete button that also works with TalkBack. */
    private fun swipeToDelete(view: View, adapter: HistoryAdapter) = ItemTouchHelper(
        object : ItemTouchHelper.SimpleCallback(0, ItemTouchHelper.START or ItemTouchHelper.END) {
            override fun onMove(list: RecyclerView, from: RecyclerView.ViewHolder, to: RecyclerView.ViewHolder) = false

            override fun onSwiped(row: RecyclerView.ViewHolder, direction: Int) {
                val item = adapter.currentList[row.bindingAdapterPosition]
                model.delete(item)
                Snackbar.make(view, R.string.message_deleted, Snackbar.LENGTH_LONG)
                    .setAction(R.string.undo) { model.restore(item) }
                    .show()
            }
        }
    )
}
