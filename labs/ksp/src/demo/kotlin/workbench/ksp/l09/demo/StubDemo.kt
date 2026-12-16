package workbench.ksp.l09.demo

import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import java.io.File
import java.io.OutputStream
import workbench.ksp.l09.JavacPackingSlipProcessor

// kapt runs a javac processor on Kotlin classes. The processor can read only Java, so kapt first writes a Java stub
// of each class. This demo runs the given javac processor with kapt, and prints the stub of Lamp and the slip.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l09.demo.StubDemoKt --offline
fun main(args: Array<String>) {
    if (args.isEmpty()) return inJvmWithOpenJavac() // kapt uses internal classes of javac, so this JVM needs extra flags
    val things = SourceFile.kotlin(
        "Things.kt",
        """
        package movemate

        import workbench.ksp.annotations.Inventory
        import workbench.ksp.annotations.Room

        @Inventory @Room("living room")
        class Lamp(val name: String, val bulbs: Int = 1, val shade: String?) {
            fun label() = "lamp, " + name
        }

        class Ladder(val steps: Int)      // no annotation
        """,
    )
    val compilation = KotlinCompilation().apply {
        workingDir = File("build/kctfork/demo/l09-kapt").apply { deleteRecursively() }
        sources = listOf(things)
        annotationProcessors = listOf(JavacPackingSlipProcessor())
        kaptArgs = mutableMapOf("movemate.household" to "Okafor")
        inheritClassPath = true
        jvmTarget = "21"
        messageOutputStream = OutputStream.nullOutputStream()
    }
    val result = compilation.compile()
    println("exit code: ${result.exitCode}")
    if (result.exitCode != KotlinCompilation.ExitCode.OK) return println(result.messages.take(3000))
    val stubs = compilation.kaptStubsDir.walk().filter { it.extension == "java" }.sortedBy { it.name }.toList()
    println("stubs: ${stubs.map { it.name }}")
    println(stubs.first { it.name == "Lamp.java" }.readText().lines().filterNot { it.isBlank() || "@kotlin.Metadata" in it }.joinToString("\n"))
    println("--- the slip that the javac processor wrote:")
    compilation.workingDir.walk().filter { it.name == "packing-slip.txt" }.take(1).forEach { print(it.readText()) }
}

/** Starts this demo again in a new JVM, where kapt can use the internal packages of javac. (The kapt of Gradle does this for you.) */
private fun inJvmWithOpenJavac() {
    val flags = listOf("api", "code", "comp", "file", "jvm", "main", "model", "parser", "processing", "tree", "util")
        .map { "--add-opens=jdk.compiler/com.sun.tools.javac.$it=ALL-UNNAMED" }
    val java = File(System.getProperty("java.home"), "bin/java").path
    ProcessBuilder(listOf(java) + flags + listOf("-cp", System.getProperty("java.class.path"), "workbench.ksp.DemoLauncher", "workbench.ksp.l09.demo.StubDemoKt", "child"))
        .inheritIO().start().waitFor()
}
