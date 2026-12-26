package com.vnam.supportlive

import org.junit.Assert.assertEquals
import org.junit.Test

class AppContainerTest {

    @Test
    fun appContainer_wiresDefaultGreetingUseCase() {
        val container = AppContainer()
        assertEquals("Hello, Support Live!", container.getGreetingUseCase())
    }
}
