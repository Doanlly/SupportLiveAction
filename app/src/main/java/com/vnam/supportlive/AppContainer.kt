package com.vnam.supportlive

import com.vnam.supportlive.core.common.dispatchers.DefaultDispatcherProvider
import com.vnam.supportlive.core.common.dispatchers.DispatcherProvider
import com.vnam.supportlive.core.data.greeting.DefaultGreetingRepository
import com.vnam.supportlive.core.domain.greeting.GetGreetingUseCase
import com.vnam.supportlive.core.domain.greeting.GreetingRepository

class AppContainer {
    val dispatchers: DispatcherProvider = DefaultDispatcherProvider()

    private val greetingRepository: GreetingRepository = DefaultGreetingRepository()

    val getGreetingUseCase: GetGreetingUseCase = GetGreetingUseCase(greetingRepository)
}
