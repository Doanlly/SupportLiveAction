package com.vnam.supportlive.feature.home.presentation

import com.vnam.supportlive.core.domain.greeting.GetGreetingUseCase
import org.junit.Assert.assertEquals
import org.junit.Test

class HomeViewModelTest {

    @Test
    fun initialState_exposesGreetingFromUseCase() {
        val viewModel = HomeViewModel(GetGreetingUseCase { "Hello, Support Live!" })
        assertEquals("Hello, Support Live!", viewModel.uiState.value.greeting)
    }
}
