package com.tayyab.scamdetector.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import androidx.core.view.isVisible
import androidx.navigation.fragment.NavHostFragment
import androidx.navigation.ui.AppBarConfiguration
import androidx.navigation.ui.setupWithNavController
import com.tayyab.scamdetector.R
import com.tayyab.scamdetector.ScamDetectorApp
import com.tayyab.scamdetector.databinding.ActivityMainBinding

/** Holds the top bar, the bottom menu and the current screen. */
class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!(application as ScamDetectorApp).settings.onboardingDone) {
            startActivity(Intent(this, OnboardingActivity::class.java))
            finish()
            return
        }
        enableEdgeToEdge()
        val views = ActivityMainBinding.inflate(layoutInflater)
        setContentView(views.root)
        views.root.padForSystemBars()

        val host = supportFragmentManager.findFragmentById(R.id.nav_host) as NavHostFragment
        val mainScreens = setOf(R.id.homeFragment, R.id.historyFragment, R.id.settingsFragment)
        views.toolbar.setupWithNavController(host.navController, AppBarConfiguration(mainScreens))
        views.bottomNav.setupWithNavController(host.navController)
        host.navController.addOnDestinationChangedListener { _, screen, _ ->
            views.bottomNav.isVisible = screen.id in mainScreens
        }
    }
}
