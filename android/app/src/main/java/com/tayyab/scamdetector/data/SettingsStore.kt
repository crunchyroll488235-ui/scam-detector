package com.tayyab.scamdetector.data

import android.content.Context
import androidx.core.content.edit

/** Simple on/off choices, kept on the phone. */
class SettingsStore(context: Context) {
    private val prefs = context.getSharedPreferences("settings", Context.MODE_PRIVATE)

    var saveHistory: Boolean
        get() = prefs.getBoolean("save_history", true)
        set(value) = prefs.edit { putBoolean("save_history", value) }

    var onboardingDone: Boolean
        get() = prefs.getBoolean("onboarding_done", false)
        set(value) = prefs.edit { putBoolean("onboarding_done", value) }
}
