package com.tayyab.scamdetector.ui

import android.content.Intent
import android.os.Bundle
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity
import com.tayyab.scamdetector.ScamDetectorApp
import com.tayyab.scamdetector.databinding.ActivityOnboardingBinding

/** Shown once: what the app does, what it cannot do, and its privacy promise. */
class OnboardingActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val views = ActivityOnboardingBinding.inflate(layoutInflater)
        setContentView(views.root)
        views.root.padForSystemBars()
        views.start.setOnClickListener {
            (application as ScamDetectorApp).settings.onboardingDone = true
            startActivity(Intent(this, MainActivity::class.java))
            finish()
        }
    }
}
