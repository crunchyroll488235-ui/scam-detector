package com.tayyab.scamdetector

import android.os.Looper
import androidx.test.core.app.ApplicationProvider
import com.tayyab.scamdetector.analysis.Verdict
import com.tayyab.scamdetector.data.HistoryItem
import org.robolectric.Shadows.shadowOf
import java.time.Duration

val app: ScamDetectorApp get() = ApplicationProvider.getApplicationContext()

/** Made-up messages, used only in tests. */
fun item(text: String, verdict: Verdict = Verdict.NO_MODEL, time: Long = 0) =
    HistoryItem(text = text, verdict = verdict, confidence = null, category = null, language = null, checkedAt = time)

/** The database works in the background and screens slide in, so tests move the clock on and wait. */
fun waitUntil(what: String, condition: () -> Boolean) {
    repeat(500) {
        shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(20))
        if (condition()) return
        Thread.sleep(10)
    }
    throw AssertionError("Did not happen in 5 seconds: $what")
}
