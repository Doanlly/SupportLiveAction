package com.vnam.supportlive.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project

class AndroidLibraryConventionPlugin : Plugin<Project> {
    override fun apply(target: Project) = target.configureAndroidLibrary(composeEnabled = false)
}
