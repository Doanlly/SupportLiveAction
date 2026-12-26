plugins {
    id("supportlive.android.library")
}

android {
    namespace = "com.vnam.supportlive.core.data"
}

dependencies {
    implementation(project(":core:common"))
    implementation(project(":core:domain"))

    testImplementation(libs.junit)
}
