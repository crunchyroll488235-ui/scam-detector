package com.tayyab.scamdetector

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import android.widget.EditText
import android.widget.TextView
import androidx.appcompat.app.AlertDialog
import androidx.recyclerview.widget.RecyclerView
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.google.android.material.bottomnavigation.BottomNavigationView
import com.google.android.material.materialswitch.MaterialSwitch
import com.google.android.material.textfield.TextInputLayout
import com.tayyab.scamdetector.ui.MainActivity
import com.tayyab.scamdetector.ui.OnboardingActivity
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.Shadows.shadowOf
import org.robolectric.shadows.ShadowDialog

/** Uses the app like a person would: open, type, tap, go back. */
@RunWith(AndroidJUnit4::class)
class MainFlowTest {
    private lateinit var screen: MainActivity

    private fun open(test: () -> Unit) {
        app.settings.onboardingDone = true
        ActivityScenario.launch(MainActivity::class.java).use { it.onActivity { a -> screen = a; test() } }
    }

    private fun <T : android.view.View> find(id: Int): T? = screen.findViewById(id)
    private fun tap(id: Int) = find<android.view.View>(id)!!.performClick()
    private fun goTo(menu: Int) { find<BottomNavigationView>(R.id.bottom_nav)!!.selectedItemId = menu }
    private fun rows(list: Int) = find<RecyclerView>(list)?.adapter?.itemCount
    private fun error() = find<TextInputLayout>(R.id.input_layout)!!.error?.toString()

    private fun check(text: String) {
        find<EditText>(R.id.input)!!.setText(text)
        tap(R.id.check)
    }

    private fun checkAndWait(text: String) {
        check(text)
        waitUntil("result screen") { find<TextView>(R.id.explanation)?.isShown == true }
    }

    @Test fun `first start shows onboarding once`() {
        val first = Robolectric.buildActivity(MainActivity::class.java).setup().get()
        assertEquals(OnboardingActivity::class.java.name, shadowOf(first).nextStartedActivity.component!!.className)
        assertTrue(first.isFinishing)

        val onboarding = Robolectric.buildActivity(OnboardingActivity::class.java).setup().get()
        onboarding.findViewById<android.view.View>(R.id.start).performClick()
        assertTrue(app.settings.onboardingDone)
        assertEquals(MainActivity::class.java.name, shadowOf(onboarding).nextStartedActivity.component!!.className)
        assertNull(shadowOf(Robolectric.buildActivity(MainActivity::class.java, Intent()).setup().get()).nextStartedActivity)
    }

    @Test fun `check a message, see it on Home and in History`() = open {
        checkAndWait("Kal class hai")
        assertEquals(app.getString(R.string.verdict_no_model), find<TextView>(R.id.verdict)!!.text)
        assertEquals("Kal class hai", find<TextView>(R.id.message)!!.text.toString())
        assertEquals("Language: Roman Urdu", find<TextView>(R.id.language)!!.text)

        screen.onBackPressedDispatcher.onBackPressed()
        waitUntil("recent message on Home") { rows(R.id.recent) == 1 }
        goTo(R.id.historyFragment)
        waitUntil("message in History") { rows(R.id.list) == 1 }
    }

    @Test fun `warning signs are listed but do not become a verdict`() = open {
        checkAndWait("Apna OTP foran bhejein bit.ly/abc")
        assertEquals(3, find<android.view.ViewGroup>(R.id.signs)!!.childCount)
        assertFalse(find<TextView>(R.id.no_signs)!!.isShown)
        assertEquals(app.getString(R.string.verdict_no_model), find<TextView>(R.id.verdict)!!.text)

        screen.onBackPressedDispatcher.onBackPressed()
        waitUntil("home") { find<EditText>(R.id.input) != null }
        checkAndWait("Kal class hai")
        assertTrue(find<TextView>(R.id.no_signs)!!.isShown)
    }

    @Test fun `bad input is explained and not saved`() = open {
        check("")
        assertEquals(app.getString(R.string.error_empty), error())
        check("🎁🎁")
        assertEquals(app.getString(R.string.error_no_words), error())
        check("a".repeat(5001))
        assertEquals(app.getString(R.string.error_too_long, 5000), error())
        goTo(R.id.historyFragment)
        waitUntil("empty history") { find<TextView>(R.id.empty)?.isShown == true }
    }

    @Test fun `paste button uses copied text`() = open {
        app.getSystemService(ClipboardManager::class.java).setPrimaryClip(ClipData.newPlainText("", "پیغام"))
        tap(R.id.paste)
        assertEquals("پیغام", find<EditText>(R.id.input)!!.text.toString())
    }

    @Test fun `with history off the message is shown but not kept`() = open {
        goTo(R.id.settingsFragment)
        waitUntil("settings") { find<MaterialSwitch>(R.id.save_history) != null }
        tap(R.id.save_history)
        assertFalse(app.settings.saveHistory)

        goTo(R.id.homeFragment)
        waitUntil("home") { find<EditText>(R.id.input) != null }
        checkAndWait("Do not keep this")
        assertTrue(find<TextView>(R.id.not_saved)!!.isShown)
        assertFalse(find<android.view.View>(R.id.delete)!!.isShown)
    }

    @Test fun `delete one message from its result screen`() = open {
        checkAndWait("Delete me")
        screen.onBackPressedDispatcher.onBackPressed()
        waitUntil("message on Home") { rows(R.id.recent) == 1 }
        find<RecyclerView>(R.id.recent)!!.getChildAt(0).performClick()
        waitUntil("result screen") { find<TextView>(R.id.explanation)?.isShown == true }
        tap(R.id.delete)
        waitUntil("nothing left on Home") { rows(R.id.recent) == 0 }
    }

    @Test fun `delete all asks first`() = open {
        checkAndWait("One")
        screen.onBackPressedDispatcher.onBackPressed()
        waitUntil("home") { find<EditText>(R.id.input) != null }
        goTo(R.id.historyFragment)
        waitUntil("one row") { rows(R.id.list) == 1 }
        tap(R.id.delete_all)
        assertEquals(1, rows(R.id.list))
        (ShadowDialog.getLatestDialog() as AlertDialog).getButton(AlertDialog.BUTTON_POSITIVE).performClick()
        waitUntil("empty history") { rows(R.id.list) == 0 }
    }

    @Test fun `rotation keeps the result`() {
        app.settings.onboardingDone = true
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            scenario.onActivity { screen = it; checkAndWait("Keep me") }
            scenario.recreate()
            scenario.onActivity {
                screen = it
                waitUntil("result again") { find<TextView>(R.id.message)?.text?.toString() == "Keep me" }
            }
        }
    }

    @Test fun `scam settings stay off until the model exists`() = open {
        goTo(R.id.settingsFragment)
        waitUntil("settings") { find<MaterialSwitch>(R.id.sms) != null }
        listOf(R.id.sms, R.id.notifications).forEach {
            assertFalse(find<MaterialSwitch>(it)!!.isEnabled)
            assertFalse(find<MaterialSwitch>(it)!!.isChecked)
        }
    }
}
