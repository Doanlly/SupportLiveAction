plugins {
    id("supportlive.kotlin.domain")
}

dependencies {
    implementation(libs.kotlinx.coroutines.core)

    testImplementation(libs.junit)
}
