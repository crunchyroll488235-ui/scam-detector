package com.tayyab.scamdetector

import android.content.pm.ApplicationInfo
import android.content.pm.PackageManager
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith

/** Reads the final manifest, which also includes everything that libraries add. */
@RunWith(AndroidJUnit4::class)
class PrivacyTest {
    @Test fun `app asks for no permissions of the phone`() {
        val info = app.packageManager.getPackageInfo(app.packageName, PackageManager.GET_PERMISSIONS)
        val own = "${app.packageName}.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"     // internal, added by AndroidX
        assertEquals(emptyList<String>(), info.requestedPermissions.orEmpty().filter { it != own })
    }

    @Test fun `history is never copied to a cloud backup`() {
        assertEquals(0, app.applicationInfo.flags and ApplicationInfo.FLAG_ALLOW_BACKUP)
    }
}
