package com.vnam.supportlive.core.data.greeting

import org.junit.Assert.assertEquals
import org.junit.Test

class DefaultGreetingRepositoryTest {

    @Test
    fun getGreeting_returnsDefaultMessage() {
        val repository = DefaultGreetingRepository()
        assertEquals("Hello, Support Live!", repository.getGreeting())
    }
}
