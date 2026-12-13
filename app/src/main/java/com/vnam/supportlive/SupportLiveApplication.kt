package com.vnam.supportlive

import android.app.Application
import android.app.NotificationChannel
import android.app.NotificationManager
import com.vnam.supportlive.service.LiveForegroundService
import dagger.hilt.android.HiltAndroidApp

@HiltAndroidApp
class SupportLiveApplication : Application() {

    override fun onCreate() {
        super.onCreate()
        createServiceNotificationChannel()
    }

    private fun createServiceNotificationChannel() {
        val channel = NotificationChannel(
            LiveForegroundService.CHANNEL_ID,
            getString(R.string.service_channel_name),
            NotificationManager.IMPORTANCE_LOW
        ).apply {
            description = getString(R.string.service_channel_description)
        }
        val manager = getSystemService(NotificationManager::class.java)
        manager.createNotificationChannel(channel)
    }
}
