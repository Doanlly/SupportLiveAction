package com.vnam.supportlive.core.data.greeting

import com.vnam.supportlive.core.domain.greeting.GreetingRepository

class DefaultGreetingRepository : GreetingRepository {
    override fun getGreeting(): String = "Hello, Support Live!"
}
