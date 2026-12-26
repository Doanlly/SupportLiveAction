package com.vnam.supportlive.feature.home.presentation

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import com.vnam.supportlive.core.domain.greeting.GetGreetingUseCase

class HomeViewModelFactory(
    private val getGreeting: GetGreetingUseCase,
) : ViewModelProvider.Factory {
    override fun <T : ViewModel> create(modelClass: Class<T>): T {
        if (!modelClass.isAssignableFrom(HomeViewModel::class.java)) {
            throw IllegalArgumentException("Unsupported ViewModel: ${modelClass.name}")
        }

        @Suppress("UNCHECKED_CAST")
        return HomeViewModel(getGreeting) as T
    }
}
