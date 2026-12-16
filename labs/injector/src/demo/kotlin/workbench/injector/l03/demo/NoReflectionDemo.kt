package workbench.injector.l03.demo

import java.io.File

// Does the generated code use reflection? Reads each file that KSP wrote for the app of lesson 3, and looks for
// six words. Build the app first: ./gradlew :injector:app:kspL03Kotlin
//   ./gradlew :injector:demo -Pmain=workbench.injector.l03.demo.NoReflectionDemoKt
fun main() {
    val words = listOf("java.lang.reflect", "kotlin.reflect", "::class", "Class.forName", "javaClass", "getDeclared")
    val files = File("app/build/generated/ksp/l03/kotlin").walk().filter { it.isFile }.sortedBy { it.name }.toList()
    for (file in files) {
        val text = file.readText()
        println("${file.name}: ${words.filter { it in text }.ifEmpty { "no reflection" }}")
    }
    println("${files.size} files")

    // the same check on a file that does use reflection, to see that the check can fail
    val container = File("app/src/l03/kotlin/workbench/injector/app/l03/ReflectionContainer.kt").readText()
    println("ReflectionContainer.kt: ${words.filter { it in container }}")
}
