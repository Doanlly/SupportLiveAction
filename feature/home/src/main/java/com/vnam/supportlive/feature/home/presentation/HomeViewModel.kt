package com.vnam.supportlive.feature.home.presentation

import androidx.lifecycle.ViewModel
import com.vnam.supportlive.core.domain.greeting.GetGreetingUseCase
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

class HomeViewModel(
    getGreeting: GetGreetingUseCase,
) : ViewModel() {
    private val _uiState = MutableStateFlow(HomeUiState(greeting = getGreeting()))
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()
}
