plugins {
    kotlin("jvm")
    `java-library`
    `java-test-fixtures`
}

kotlin {
    explicitApi()
}

dependencies {
    api(project(":matcher"))
    api(project(":core"))
    api(project(":asr"))
    api(project(":billing"))
    api(project(":dict-store"))
    implementation("javax.inject:javax.inject:1")
    api("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.6.4")
    testImplementation("junit:junit:4.13.2")
}
