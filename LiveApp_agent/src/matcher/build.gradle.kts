// Pure Kotlin/JVM module: no Android dependency and no dependency on other modules (A-F05-200, AR-01).
// The plugin version comes from the root build, which does not exist yet.
plugins {
    kotlin("jvm")
}

kotlin {
    explicitApi()
}

dependencies {
    implementation("javax.inject:javax.inject:1")
    testImplementation("junit:junit:4.13.2")
}
