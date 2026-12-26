plugins {
    kotlin("jvm")
}

kotlin {
    explicitApi()
}

dependencies {
    implementation(project(":live-engine"))
    implementation(project(":core"))
    implementation(project(":matcher"))
    implementation("javax.inject:javax.inject:1")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-core:1.6.4")
    testImplementation("junit:junit:4.13.2")
    testImplementation(testFixtures(project(":live-engine")))
}
