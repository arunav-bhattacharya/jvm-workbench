package workbench.ksp.l05.demo

import com.google.devtools.ksp.ApiFeatures
import com.google.devtools.ksp.buildApiFeatures
import com.google.devtools.ksp.getClassDeclarationByName
import com.google.devtools.ksp.processing.KSPLogger
import com.google.devtools.ksp.processing.Resolver
import com.google.devtools.ksp.processing.SymbolProcessor
import com.google.devtools.ksp.processing.SymbolProcessorEnvironment
import com.google.devtools.ksp.processing.SymbolProcessorProvider
import com.google.devtools.ksp.symbol.KSAnnotated
import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import com.tschuchort.compiletesting.configureKsp
import java.io.File
import java.io.OutputStream

// Lesson 5: four ways to say that something is wrong. The first processor does it, and a second processor is in the
// same build. Which of their functions does KSP call after that?
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l05.demo.EndingsDemoKt

class Witness(private val name: String, private val logger: KSPLogger, private val act: (Resolver, KSPLogger) -> Unit) : SymbolProcessor {
    override val apiFeatures: ApiFeatures = buildApiFeatures { enableBackingFields = true; enableContextParameters = true }

    override fun process(resolver: Resolver): List<KSAnnotated> {
        println("  $name: process")
        act(resolver, logger)
        return emptyList()
    }

    override fun onError() = println("  $name: onError")
    override fun finish() = println("  $name: finish")
}

fun main() {
    val ways = listOf<Pair<String, (Resolver, KSPLogger) -> Unit>>(
        "logger.error" to { _, logger -> logger.error("wrong class") },
        "throw" to { _, _ -> error("wrong class") },
        "logger.exception" to { _, logger -> logger.exception(IllegalStateException("wrong class")) },
        "logger.warn on a class of a library" to { resolver, logger ->
            logger.warn("a message with no file", resolver.getClassDeclarationByName("kotlin.collections.ArrayDeque"))
        },
    )
    for ((what, act) in ways) {
        println("=== $what")
        val result = KotlinCompilation().apply {
            workingDir = File("build/kctfork/demo/l05-endings").apply { deleteRecursively() }
            sources = listOf(SourceFile.kotlin("Lamp.kt", "package movemate\n\nclass Lamp(val name: String)\n"))
            inheritClassPath = true
            jvmTarget = "21"
            messageOutputStream = OutputStream.nullOutputStream()
            configureKsp {
                symbolProcessorProviders += SymbolProcessorProvider { env: SymbolProcessorEnvironment -> Witness("first", env.logger, act) }
                symbolProcessorProviders += SymbolProcessorProvider { env: SymbolProcessorEnvironment -> Witness("second", env.logger) { _, _ -> } }
            }
        }.compile()
        result.messages.lines().filter { "wrong class" in it || "[ksp]" in it }.forEach { println("  $it") }
    }
}
