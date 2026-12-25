package com.tayyab.scamdetector.ui

import android.view.View
import android.widget.TextView
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.updatePadding
import java.util.Locale

/** Keeps content clear of the status bar, navigation bar and keyboard. */
fun View.padForSystemBars() {
    ViewCompat.setOnApplyWindowInsetsListener(this) { view, insets ->
        val space = insets.getInsets(
            WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout() or WindowInsetsCompat.Type.ime()
        )
        view.updatePadding(space.left, space.top, space.right, space.bottom)
        WindowInsetsCompat.CONSUMED
    }
}

/** Shows a message in the direction and font style of its own script, whatever the app language is. */
fun TextView.showMessage(message: CharSequence) {
    val urduScript = message.any { it in '\u0600'..'\u06FF' }
    textLocale = if (urduScript) Locale.forLanguageTag("ur") else Locale.ENGLISH
    textDirection = View.TEXT_DIRECTION_FIRST_STRONG
    textAlignment = View.TEXT_ALIGNMENT_TEXT_START
    text = message
}
