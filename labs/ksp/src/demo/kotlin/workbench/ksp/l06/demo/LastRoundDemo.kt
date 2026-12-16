package workbench.ksp.l06.demo

import com.google.devtools.ksp.processing.CodeGenerator
import com.google.devtools.ksp.processing.Dependencies
import com.google.devtools.ksp.processing.KSPLogger
import com.google.devtools.ksp.processing.Resolver
import com.google.devtools.ksp.processing.SymbolProcessor
import com.google.devtools.ksp.processing.SymbolProcessorProvider
import com.google.devtools.ksp.symbol.KSAnnotated
import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import com.tschuchort.compiletesting.configureKsp
import java.io.File
import java.io.OutputStream
import workbench.ksp.l06.InventoryProcessorProvider

// Lesson 6, Try it: what occurs at the end of processing. One small processor, with five ways to behave.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l06.demo.LastRoundDemoKt --offline

private enum class Way { NOTHING, TEXT_FILE, FILE_IN_FINISH, LOG_ERROR, THROW }

private class AtTheEnd(private val way: Way, private val files: CodeGenerator, private val log: KSPLogger) : SymbolProcessor {
    private var round = 0

    override fun process(resolver: Resolver): List<KSAnnotated> {
        round++
        log.warn("process() round $round")
        if (round == 1) when (way) {
            Way.TEXT_FILE -> write("notes", "txt", "one text file")
            Way.LOG_ERROR -> log.error("a problem")
            Way.THROW -> error("a crash")
            else -> {}
        }
        return emptyList()
    }

    override fun finish() {
        log.warn("finish()")
        if (way == Way.FILE_IN_FINISH) write("Late", "kt", "package movemate\n\n@workbench.ksp.annotations.Inventory\ndata class Late(val name: String)\n")
    }

    override fun onError() = log.warn("onError()")

    private fun write(name: String, extension: String, text: String) =
        files.createNewFile(Dependencies(false), "movemate", name, extension).use { it.write(text.toByteArray()) }
}

fun main() {
    for (way in Way.entries) {
        val compilation = KotlinCompilation().apply {
            workingDir = File("build/kctfork/demo/l06-last-$way").apply { deleteRecursively() }
            sources = listOf(SourceFile.kotlin("Lamp.kt", "package movemate\nclass Lamp"))
            inheritClassPath = true
            jvmTarget = "21"
            messageOutputStream = OutputStream.nullOutputStream()
            configureKsp {
                symbolProcessorProviders += listOf(SymbolProcessorProvider { AtTheEnd(way, it.codeGenerator, it.logger) }, InventoryProcessorProvider())
            }
        }
        val result = compilation.compile()
        println("=== $way: ${result.exitCode}")
        result.messages.lines().filter { it.startsWith("w: [ksp]") || it.startsWith("e: [ksp]") }.forEach(::println)
        if (way == Way.FILE_IN_FINISH) {
            fun has(name: String) = runCatching { result.classLoader.loadClass("movemate.$name") }.isSuccess
            println("Late is compiled: ${has("Late")}, Late has a card: ${has("LateInventoryCardKt")}")
        }
    }
}
