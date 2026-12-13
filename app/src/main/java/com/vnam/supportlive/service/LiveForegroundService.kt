package com.vnam.supportlive.service

import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import androidx.core.app.NotificationCompat
import androidx.core.app.ServiceCompat
import androidx.lifecycle.LifecycleService
import com.vnam.supportlive.MainActivity
import com.vnam.supportlive.R
import dagger.hilt.android.AndroidEntryPoint
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class ServiceStateHolder @Inject constructor() {
    private val _isRunning = MutableStateFlow(false)
    val isRunning: StateFlow<Boolean> = _isRunning.asStateFlow()

    fun setRunning(running: Boolean) {
        _isRunning.value = running
    }
}

@AndroidEntryPoint
class LiveForegroundService : LifecycleService() {

    @Inject
    lateinit var serviceStateHolder: ServiceStateHolder

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        super.onStartCommand(intent, flags, startId)
        when (intent?.action) {
            ACTION_START -> startForegroundSession()
            ACTION_STOP -> stopForegroundSession()
        }
        return START_STICKY
    }

    private fun startForegroundSession() {
        val openAppIntent = PendingIntent.getActivity(
            this,
            0,
            Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        val stopIntent = PendingIntent.getService(
            this,
            1,
            createStopIntent(this),
            PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT
        )

        val notification = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.mipmap.ic_launcher)
            .setContentTitle(getString(R.string.app_name))
            .setContentText(getString(R.string.service_running_notification))
            .setOngoing(true)
            .setContentIntent(openAppIntent)
            .addAction(0, getString(R.string.action_stop), stopIntent)
            .build()

        ServiceCompat.startForeground(
            this,
            NOTIFICATION_ID,
            notification,
            ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC
        )
        serviceStateHolder.setRunning(true)
    }

    private fun stopForegroundSession() {
        serviceStateHolder.setRunning(false)
        ServiceCompat.stopForeground(this, ServiceCompat.STOP_FOREGROUND_REMOVE)
        stopSelf()
    }

    override fun onDestroy() {
        serviceStateHolder.setRunning(false)
        super.onDestroy()
    }

    companion object {
        const val CHANNEL_ID = "support_live_service_channel"
        const val NOTIFICATION_ID = 1001
        const val ACTION_START = "com.vnam.supportlive.action.START_SERVICE"
        const val ACTION_STOP = "com.vnam.supportlive.action.STOP_SERVICE"

        fun createStartIntent(context: Context): Intent =
            Intent(context, LiveForegroundService::class.java).apply {
                action = ACTION_START
            }

        fun createStopIntent(context: Context): Intent =
            Intent(context, LiveForegroundService::class.java).apply {
                action = ACTION_STOP
            }
    }
}
