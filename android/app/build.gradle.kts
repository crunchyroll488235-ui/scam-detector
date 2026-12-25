plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.ksp)
}

android {
    namespace = "com.tayyab.scamdetector"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.tayyab.scamdetector"
        minSdk = 24        // Android 7
        targetSdk = 36     // Android 16, which Google Play has required since 31 August 2026
        versionCode = 1
        versionName = "0.1"
    }
    buildFeatures { viewBinding = true; buildConfig = true }
    androidResources {
        generateLocaleConfig = true
        localeFilters += listOf("en", "ur")     // leave out the libraries' other languages
    }
    testOptions { unitTests.isIncludeAndroidResources = true }
}

ksp { arg("room.schemaLocation", "$projectDir/schemas") }

dependencies {
    implementation(libs.core)
    implementation(libs.appcompat)
    implementation(libs.material)
    implementation(libs.fragment)
    implementation(libs.lifecycle.viewmodel)
    implementation(libs.lifecycle.livedata)
    implementation(libs.navigation.fragment)
    implementation(libs.navigation.ui)
    implementation(libs.recyclerview)
    implementation(libs.room.runtime)
    implementation(libs.room.ktx)
    implementation(libs.coroutines.android)
    ksp(libs.room.compiler)

    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(libs.androidx.test.core)
    testImplementation(libs.androidx.junit)
}
