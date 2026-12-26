package com.vnam.supportlive.core.domain.greeting

import org.junit.Assert.assertEquals
import org.junit.Test

class GetGreetingUseCaseTest {

    @Test
    fun invoke_returnsGreetingFromRepository() {
        val useCase = GetGreetingUseCase { "Hello, Support Live!" }
        assertEquals("Hello, Support Live!", useCase())
    }
}
