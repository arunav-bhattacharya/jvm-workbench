package workbench.ksp.l01.demo

import com.google.devtools.ksp.buildApiFeatures
import com.google.devtools.ksp.getDeclaredFunctions
import com.google.devtools.ksp.getDeclaredProperties
import com.google.devtools.ksp.processing.Resolver
import com.google.devtools.ksp.processing.SymbolProcessor
import com.google.devtools.ksp.processing.SymbolProcessorProvider
import com.google.devtools.ksp.symbol.KSAnnotated
import com.google.devtools.ksp.symbol.KSClassDeclaration
import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import com.tschuchort.compiletesting.configureKsp
import java.io.File
import java.io.OutputStream

// What KSP shows a processor about one class: names, types, and that a default value exists. The value of the
// default and the multiplication are not in the API, so this processor cannot print them.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l01.demo.LimitsDemoKt

private const val MIRROR = """
package movemate

import workbench.ksp.annotations.Inventory

@Inventory
class Mirror(val widthCm: Int, val heightCm: Int = 60) {
    fun areaCm2(): Int = widthCm * heightCm
}
"""

class LimitsProcessor(private val lines: MutableList<String>) : SymbolProcessor {
    override val apiFeatures = buildApiFeatures { enableBackingFields = true; enableContextParameters = true }

    override fun process(resolver: Resolver): List<KSAnnotated> {
        for (mirror in resolver.getSymbolsWithAnnotation("workbench.ksp.annotations.Inventory").filterIsInstance<KSClassDeclaration>()) {
            lines += "class ${mirror.simpleName.asString()}"
            mirror.getDeclaredProperties().forEach { lines += "  property ${it.simpleName.asString()}: ${it.type}" }
            mirror.primaryConstructor!!.parameters.forEach {
                lines += "  parameter ${it.name!!.asString()}: ${it.type}, hasDefault=${it.hasDefault}"
            }
            mirror.getDeclaredFunctions().filter { it.simpleName.asString() == "areaCm2" }
                .forEach { lines += "  function ${it.simpleName.asString()}(): ${it.returnType}" }
        }
        return emptyList()
    }
}

fun main() {
    val lines = mutableListOf<String>()
    val result = KotlinCompilation().apply {
        workingDir = File("build/kctfork/demo").apply { deleteRecursively() }
        sources = listOf(SourceFile.kotlin("Mirror.kt", MIRROR))
        inheritClassPath = true
        jvmTarget = "21"
        messageOutputStream = OutputStream.nullOutputStream()
        configureKsp { symbolProcessorProviders += SymbolProcessorProvider { LimitsProcessor(lines) } }
    }.compile()
    println("exit code: ${result.exitCode}")
    lines.forEach(::println)
}
