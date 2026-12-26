plugins {
    kotlin("jvm")
    `java-library`
}

kotlin {
    explicitApi()
}

dependencies {
    api(project(":matcher"))
    api("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.6.4")
}
