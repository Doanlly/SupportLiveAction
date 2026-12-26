package com.vnam.supportlive.core.domain.greeting

class GetGreetingUseCase(
    private val greetingRepository: GreetingRepository,
) {
    operator fun invoke(): String = greetingRepository.getGreeting()
}
