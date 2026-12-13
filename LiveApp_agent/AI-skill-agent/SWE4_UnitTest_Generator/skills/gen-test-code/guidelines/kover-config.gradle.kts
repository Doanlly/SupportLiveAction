// Snippet cấu hình test + Kover cho một module của LiveApp (Kotlin DSL).
// KHÔNG phải file build độc lập: dán/áp vào src/<module>/build.gradle.kts (hoặc `apply(from = "kover-config.gradle.kts")`
// sau khi sao chép file này vào src/<module>/). Phiên bản thư viện lấy từ gradle/libs.versions.toml của dự án.
//
// !! Chưa kiểm chứng với một phiên bản Kover/AGP cụ thể (agent sinh file này không chạy Gradle). Cú pháp DSL của
// !! Kover thay đổi giữa 0.7 / 0.8 / 0.9 - đối chiếu với tài liệu phiên bản đang dùng và ghi A-nnn vào QA log nếu phải sửa.
//
// Cơ chế phạm vi: src/<module>/kover-exclude.txt do `scan_source.py --write-kover-exclude` sinh ra
// (mỗi dòng một mẫu class đầy đủ tên, `#` là comment). Chỉ file đó quyết định class nào bị loại khỏi báo cáo.

import java.io.File

// 1) Plugins (khai ở khối plugins {} của module nếu chưa có)
//    id("org.jetbrains.kotlinx.kover")

// 2) Đọc kover-exclude.txt
val koverExcludeFile: File = layout.projectDirectory.file("kover-exclude.txt").asFile
val koverExcludedClasses: List<String> =
    if (koverExcludeFile.exists())
        koverExcludeFile.readLines().map { it.trim() }.filter { it.isNotEmpty() && !it.startsWith("#") }
    else emptyList()

// 3) Kover: loại các class không thuộc tập SUT khỏi báo cáo
kover {
    reports {
        filters {
            excludes {
                classes(*koverExcludedClasses.toTypedArray())
            }
        }
        // Task sinh ra: koverXmlReport, koverHtmlReport (module Android: có thể là koverXmlReportDebug ...)
        // Đường dẫn mặc định: build/reports/kover/report.xml  (agent tự dò report.xml hoặc reportDebug.xml)
    }
}

// 4) Test task: JUnit Platform (Jupiter) + vintage cho lớp Robolectric/Compose (JUnit 4)
tasks.withType<Test>().configureEach {
    useJUnitPlatform()
    testLogging {
        events("passed", "skipped", "failed")
        showStandardStreams = false
    }
    // Android library: kết quả ở build/test-results/testDebugUnitTest/ ; JVM module: build/test-results/test/
}

// 5) Chỉ cho module Android library (com.android.library) có test Robolectric / Compose UI:
// android {
//     testOptions {
//         unitTests {
//             isIncludeAndroidResources = true   // Robolectric cần resource
//             isReturnDefaultValues = true       // API Android chưa mock trả giá trị mặc định (chỉ để qua code không quan trọng)
//         }
//     }
// }
//
// dependencies {
//     testImplementation(platform("org.junit:junit-bom:<version>"))
//     testImplementation("org.junit.jupiter:junit-jupiter")
//     testRuntimeOnly("org.junit.vintage:junit-vintage-engine")   // chỉ khi có lớp JUnit 4
// }
