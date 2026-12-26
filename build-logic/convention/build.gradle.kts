plugins {
    `kotlin-dsl`
}

group = "com.vnam.supportlive.buildlogic"

kotlin {
    jvmToolchain(17)
}

java {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
}

dependencies {
    implementation(libs.android.gradle.plugin)
    implementation(libs.kotlin.gradle.plugin)
    implementation(libs.kotlin.compose.gradle.plugin)
}

gradlePlugin {
    plugins {
        register("androidApplication") {
            id = "supportlive.android.application"
            implementationClass = "com.vnam.supportlive.buildlogic.AndroidApplicationConventionPlugin"
        }
        register("androidLibrary") {
            id = "supportlive.android.library"
            implementationClass = "com.vnam.supportlive.buildlogic.AndroidLibraryConventionPlugin"
        }
        register("androidComposeLibrary") {
            id = "supportlive.android.library.compose"
            implementationClass = "com.vnam.supportlive.buildlogic.AndroidComposeLibraryConventionPlugin"
        }
        register("androidFeature") {
            id = "supportlive.android.feature"
            implementationClass = "com.vnam.supportlive.buildlogic.AndroidFeatureConventionPlugin"
        }
        register("kotlinDomain") {
            id = "supportlive.kotlin.domain"
            implementationClass = "com.vnam.supportlive.buildlogic.KotlinDomainConventionPlugin"
        }
    }
}
