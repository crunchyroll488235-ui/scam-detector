package com.tayyab.scamdetector

import android.graphics.Bitmap
import android.graphics.Canvas
import android.view.View
import androidx.appcompat.app.AppCompatActivity
import androidx.navigation.fragment.NavHostFragment
import androidx.test.core.app.ActivityScenario
import com.tayyab.scamdetector.ui.MainActivity
import com.tayyab.scamdetector.ui.OnboardingActivity
import kotlinx.coroutines.runBlocking
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.GraphicsMode
import java.io.File

/**
 * Draws the screens to app/build/screens/ so the design can be looked at without a phone.
 * These are computer drawings with made-up messages, not phone screenshots. Do not use them as such in the thesis.
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class ScreenPicturesTest {
    private fun save(screen: AppCompatActivity, name: String) {
        val view: View = screen.window.decorView
        val picture = Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888)
        view.draw(Canvas(picture))
        val file = File("build/screens/$name.png").apply { parentFile!!.mkdirs() }
        file.outputStream().use { picture.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }

    private fun draw(style: String, settings: String) {
        RuntimeEnvironment.setQualifiers(settings)
        ActivityScenario.launch(OnboardingActivity::class.java).use { it.onActivity { a -> save(a, "$style-onboarding") } }
        app.settings.onboardingDone = true
        runBlocking {
            app.history.saveIfAllowed(item("Kal class nau baje hai, jaldi aana", time = System.currentTimeMillis() - 7_200_000))
            app.history.saveIfAllowed(item("کل اسکول میں والدین کی میٹنگ صبح دس بجے ہے", time = System.currentTimeMillis() - 60_000))
        }
        ActivityScenario.launch(MainActivity::class.java).use { scenario ->
            scenario.onActivity { screen ->
                val go = (screen.supportFragmentManager.findFragmentById(R.id.nav_host) as NavHostFragment).navController
                waitUntil("recent") { (screen.findViewById<androidx.recyclerview.widget.RecyclerView>(R.id.recent)?.childCount ?: 0) == 2 }
                save(screen, "$style-home")
                screen.findViewById<android.widget.EditText>(R.id.input).setText(if (style == "urdu") "مبارک ہو! آپ کا انعام نکلا ہے۔ فوراً اپنا شناختی کارڈ نمبر بھیجیں ورنہ اکاؤنٹ بند ہو جائے گا"
                    else "Mubarak ho! Aap ka inaam nikla hai. Foran apna OTP bhej dein: bit.ly/abc")
                screen.findViewById<View>(R.id.check).performClick()
                waitUntil("result") { screen.findViewById<View>(R.id.explanation)?.width ?: 0 > 0 }
                save(screen, "$style-result")
                go.navigateUp(); go.navigate(R.id.historyFragment)
                waitUntil("history") { (screen.findViewById<androidx.recyclerview.widget.RecyclerView>(R.id.list)?.childCount ?: 0) == 3 }
                save(screen, "$style-history")
                go.navigate(R.id.settingsFragment)
                waitUntil("settings") { screen.findViewById<View>(R.id.about)?.width ?: 0 > 0 }
                save(screen, "$style-settings")
            }
        }
    }

    @Test fun light() = draw("light", "en-w400dp-h860dp-notnight-xhdpi")
    @Test fun dark() = draw("dark", "en-w400dp-h860dp-night-xhdpi")
    @Test fun urdu() = draw("urdu", "ur-ldrtl-w400dp-h860dp-notnight-xhdpi")
}
