package com.tayyab.scamdetector.ui

import android.content.ClipboardManager
import android.os.Bundle
import android.view.View
import androidx.core.content.getSystemService
import androidx.core.view.isVisible
import androidx.core.widget.doAfterTextChanged
import androidx.fragment.app.Fragment
import androidx.fragment.app.activityViewModels
import androidx.lifecycle.Lifecycle
import androidx.navigation.fragment.findNavController
import com.google.android.material.snackbar.Snackbar
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.analysis.InputCheck
import com.tayyab.scamdetector.analysis.InputProblem
import com.tayyab.scamdetector.databinding.FragmentHomeBinding

class HomeFragment : Fragment(R.layout.fragment_home) {
    private val model: CheckViewModel by activityViewModels { CheckViewModel.Factory }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val views = FragmentHomeBinding.bind(view)
        views.inputLayout.counterMaxLength = InputCheck.MAX_LENGTH
        views.input.doAfterTextChanged { views.inputLayout.error = null }

        views.paste.setOnClickListener {
            val copied = requireContext().getSystemService<ClipboardManager>()?.primaryClip
                ?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.coerceToText(requireContext())
            if (copied.isNullOrBlank()) {
                Snackbar.make(view, R.string.nothing_to_paste, Snackbar.LENGTH_SHORT).show()
            } else {
                views.input.setText(copied)
                views.input.setSelection(copied.length)
            }
        }
        views.check.setOnClickListener {
            val problem = model.check(views.input.text.toString()) {
                // The user may have left this screen while the check was running.
                if (this.lifecycle.currentState.isAtLeast(Lifecycle.State.STARTED)) openResult()
            }
            views.inputLayout.error = problem?.let { getString(explain(it), InputCheck.MAX_LENGTH) }
        }

        val adapter = HistoryAdapter { model.open(it); openResult() }
        views.recent.adapter = adapter
        model.recent.observe(viewLifecycleOwner) {
            adapter.submitList(it)
            views.recentTitle.isVisible = it.isNotEmpty()
        }
    }

    private fun explain(problem: InputProblem) = when (problem) {
        InputProblem.EMPTY -> R.string.error_empty
        InputProblem.NO_WORDS -> R.string.error_no_words
        InputProblem.TOO_LONG -> R.string.error_too_long
    }

    private fun openResult() {
        val navigation = findNavController()
        if (navigation.currentDestination?.id == R.id.homeFragment) navigation.navigate(R.id.resultFragment)
    }
}
