package workbench.injector.l02.demo

import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import com.tschuchort.compiletesting.configureKsp
import java.io.File
import java.io.OutputStream

// The walk of lesson 1 knows which classes are ready, and not which classes it is in now. What does it do with a
// driver who waits for the truck? Compiles cycle/Cycle.kt with the processors of lesson 1, and prints the result.
//   ./gradlew :injector:demo -Pmain=workbench.injector.l02.demo.FirstWalkDemoKt
fun main() {
    val text = File("src/demo/kotlin/workbench/injector/l02/demo/cycle/Cycle.kt").readText()
        .replace("package workbench.injector.l02.demo.", "package movemate.")
    val result = KotlinCompilation().apply {
        workingDir = File("build/kctfork/demo").apply { deleteRecursively() }
        sources = listOf(SourceFile.kotlin("Cycle.kt", text))
        inheritClassPath = true
        jvmTarget = "21"
        messageOutputStream = OutputStream.nullOutputStream()
        configureKsp {
            symbolProcessorProviders += listOf(
                workbench.injector.l01.FactoryProcessorProvider(), workbench.injector.l01.ComponentProcessorProvider())
        }
    }.compile()
    val lines = result.messages.lines()
    println("exit code: ${result.exitCode}")
    println("message: ${lines.firstOrNull { "StackOverflowError" in it }}")
    val frames = lines.filter { it.trimStart().startsWith("at ") }
    println("${frames.size} stack frames, ${frames.count { "creationOrder" in it }} of them in our walk")
    println("lines that name Truck or Driver: ${lines.count { "Truck" in it || "Driver" in it }}")
    frames.filter { "creationOrder" in it }.take(3).forEach { println("    ${it.trim()}") }
}
