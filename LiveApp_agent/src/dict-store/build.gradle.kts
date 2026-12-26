plugins {
    kotlin("jvm")
    `java-library`
}

kotlin {
    explicitApi()
}

dependencies {
    api(project(":matcher"))
}
