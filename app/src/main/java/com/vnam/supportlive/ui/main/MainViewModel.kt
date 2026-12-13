package com.vnam.supportlive.ui.main

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.vnam.supportlive.service.ServiceStateHolder
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asSharedFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

data class MainUiState(
    val isServiceRunning: Boolean = false
)

sealed interface MainUiEvent {
    data object ToggleServiceClicked : MainUiEvent
}

sealed interface MainUiEffect {
    data object StartForegroundService : MainUiEffect
    data object StopForegroundService : MainUiEffect
}

@HiltViewModel
class MainViewModel @Inject constructor(
    serviceStateHolder: ServiceStateHolder
) : ViewModel() {

    val uiState: StateFlow<MainUiState> = serviceStateHolder.isRunning
        .map { isRunning -> MainUiState(isServiceRunning = isRunning) }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = MainUiState()
        )

    private val _uiEffect = MutableSharedFlow<MainUiEffect>()
    val uiEffect = _uiEffect.asSharedFlow()

    fun onEvent(event: MainUiEvent) {
        when (event) {
            MainUiEvent.ToggleServiceClicked -> {
                viewModelScope.launch {
                    val effect = if (uiState.value.isServiceRunning) {
                        MainUiEffect.StopForegroundService
                    } else {
                        MainUiEffect.StartForegroundService
                    }
                    _uiEffect.emit(effect)
                }
            }
        }
    }
}
