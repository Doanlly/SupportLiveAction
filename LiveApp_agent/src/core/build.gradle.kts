plugins {
    kotlin("jvm")
    `java-library`
}

kotlin {
    explicitApi()
}

dependencies {
    api(project(":matcher"))
    implementation("javax.inject:javax.inject:1")
    api("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.6.4")
    testImplementation("junit:junit:4.13.2")
}
