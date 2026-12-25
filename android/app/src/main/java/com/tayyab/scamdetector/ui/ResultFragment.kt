package com.tayyab.scamdetector.ui

import android.os.Bundle
import android.view.View
import androidx.core.view.isVisible
import androidx.fragment.app.Fragment
import androidx.fragment.app.activityViewModels
import androidx.fragment.app.viewModels
import androidx.navigation.fragment.findNavController
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.data.HistoryItem
import com.tayyab.scamdetector.databinding.FragmentResultBinding

/** Shows a new result, or an old one opened from the history. */
class ResultFragment : Fragment(R.layout.fragment_result) {
    private val model: CheckViewModel by activityViewModels { CheckViewModel.Factory }
    private val history: HistoryViewModel by viewModels { HistoryViewModel.Factory }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val views = FragmentResultBinding.bind(view)
        model.current.observe(viewLifecycleOwner) { item ->
            // Empty after Android closed the app in the background: go back to Home.
            if (item == null) view.post { findNavController().navigateUp() } else show(views, item)
        }
    }

    private fun show(views: FragmentResultBinding, item: HistoryItem) {
        val style = VerdictStyle.of(item.verdict)
        val color = requireContext().getColor(style.color)
        views.icon.setImageResource(style.icon)
        views.icon.setColorFilter(color)
        views.verdict.setText(style.title)
        views.verdict.setTextColor(color)
        views.verdictCard.strokeColor = color
        views.explanation.setText(style.explanation)
        views.message.showMessage(item.text)
        views.delete.isVisible = item.id != 0L
        views.notSaved.isVisible = item.id == 0L
        views.delete.setOnClickListener {
            history.delete(item)
            findNavController().navigateUp()
        }
    }
}
