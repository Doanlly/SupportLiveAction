package com.vnam.supportlive.core.domain.greeting

fun interface GreetingRepository {
    fun getGreeting(): String
}
