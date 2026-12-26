package com.vnam.supportlive

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.lifecycle.ViewModelProvider
import com.vnam.supportlive.core.ui.theme.SupportLiveTheme
import com.vnam.supportlive.feature.home.presentation.HomeRoute
import com.vnam.supportlive.feature.home.presentation.HomeViewModel
import com.vnam.supportlive.feature.home.presentation.HomeViewModelFactory

class MainActivity : ComponentActivity() {
    private val appContainer: AppContainer
        get() = (application as SupportLiveApplication).appContainer

    private val homeViewModel: HomeViewModel by lazy {
        ViewModelProvider(
            this,
            HomeViewModelFactory(appContainer.getGreetingUseCase),
        )[HomeViewModel::class.java]
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            SupportLiveTheme {
                HomeRoute(viewModel = homeViewModel)
            }
        }
    }
}
