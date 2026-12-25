package com.tayyab.scamdetector.ui

import android.os.Bundle
import android.view.View
import androidx.core.view.isVisible
import androidx.fragment.app.Fragment
import androidx.fragment.app.activityViewModels
import androidx.fragment.app.viewModels
import androidx.navigation.fragment.findNavController
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.databinding.FragmentResultBinding
import com.tayyab.scamdetector.databinding.ItemSignBinding

/** Shows a new result, or an old one opened from the history. */
class ResultFragment : Fragment(R.layout.fragment_result) {
    private val model: CheckViewModel by activityViewModels { CheckViewModel.Factory }
    private val history: HistoryViewModel by viewModels { HistoryViewModel.Factory }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val views = FragmentResultBinding.bind(view)
        model.current.observe(viewLifecycleOwner) { result ->
            // Empty after Android closed the app in the background: go back to Home.
            if (result == null) view.post { findNavController().navigateUp() } else show(views, result)
        }
    }

    private fun show(views: FragmentResultBinding, result: ShownResult) {
        val item = result.item
        val style = VerdictStyle.of(item.verdict)
        val color = requireContext().getColor(style.color)
        views.icon.setImageResource(style.icon)
        views.icon.setColorFilter(color)
        views.verdict.setText(style.title)
        views.verdict.setTextColor(color)
        views.verdictCard.strokeColor = color
        views.explanation.setText(style.explanation)
        views.message.showMessage(SignText.highlight(requireContext(), item.text, result.signs))
        views.signs.removeAllViews()
        for (line in SignText.lines(requireContext(), result.signs)) {
            val row = ItemSignBinding.inflate(layoutInflater, views.signs, true)
            row.title.text = line.title
            row.reason.text = line.reason
        }
        views.noSigns.isVisible = result.signs.isEmpty()
        views.delete.isVisible = item.id != 0L
        views.notSaved.isVisible = item.id == 0L
        views.delete.setOnClickListener {
            history.delete(item)
            findNavController().navigateUp()
        }
    }
}
