plugins {
    id("supportlive.kotlin.domain")
}

dependencies {
    implementation(project(":core:common"))

    testImplementation(libs.junit)
}
