package com.vnam.supportlive

import android.app.Application

class SupportLiveApplication : Application() {
    val appContainer: AppContainer by lazy(LazyThreadSafetyMode.NONE) {
        AppContainer()
    }
}
