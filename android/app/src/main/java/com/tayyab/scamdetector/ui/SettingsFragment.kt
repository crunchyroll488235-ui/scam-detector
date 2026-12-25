package com.tayyab.scamdetector.ui

import android.os.Bundle
import android.view.View
import androidx.appcompat.app.AppCompatDelegate
import androidx.core.os.LocaleListCompat
import androidx.fragment.app.Fragment
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.tayyab.scamdetector.BuildConfig
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.ScamDetectorApp
import com.tayyab.scamdetector.databinding.FragmentSettingsBinding

class SettingsFragment : Fragment(R.layout.fragment_settings) {
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val views = FragmentSettingsBinding.bind(view)
        val settings = (requireActivity().application as ScamDetectorApp).settings

        views.saveHistory.isChecked = settings.saveHistory
        views.saveHistory.setOnCheckedChangeListener { _, on -> settings.saveHistory = on }

        val codes = listOf("", "en", "ur")        // "" means: same as the phone
        val names = arrayOf(getString(R.string.language_phone), "English", "اردو")
        val chosen = codes.indexOf(AppCompatDelegate.getApplicationLocales().toLanguageTags().take(2)).coerceAtLeast(0)
        views.languageValue.text = names[chosen]
        views.language.setOnClickListener {
            MaterialAlertDialogBuilder(requireContext())
                .setTitle(R.string.setting_language)
                .setSingleChoiceItems(names, chosen) { dialog, which ->
                    dialog.dismiss()
                    AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags(codes[which]))
                }
                .show()
        }
        views.privacy.setOnClickListener { info(R.string.setting_privacy, getString(R.string.privacy_text)) }
        views.about.setOnClickListener {
            info(R.string.setting_about, getString(R.string.about_text, BuildConfig.VERSION_NAME))
        }
    }

    private fun info(title: Int, text: String) {
        MaterialAlertDialogBuilder(requireContext())
            .setTitle(title).setMessage(text).setPositiveButton(R.string.close, null).show()
    }
}
