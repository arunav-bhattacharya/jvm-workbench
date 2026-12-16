package workbench.ksp.l03.demo

import com.google.devtools.ksp.ApiFeatures
import com.google.devtools.ksp.KspExperimental
import com.google.devtools.ksp.buildApiFeatures
import com.google.devtools.ksp.getAnnotationsByType
import com.google.devtools.ksp.getDeclaredProperties
import com.google.devtools.ksp.processing.Resolver
import com.google.devtools.ksp.processing.SymbolProcessor
import com.google.devtools.ksp.processing.SymbolProcessorProvider
import com.google.devtools.ksp.symbol.KSAnnotated
import com.google.devtools.ksp.symbol.KSClassDeclaration
import com.google.devtools.ksp.symbol.KSClassifierReference
import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import com.tschuchort.compiletesting.configureKsp
import java.io.File
import java.io.OutputStream
import workbench.ksp.annotations.Room
import workbench.ksp.annotations.l03.Handling

// Lesson 3, "Go deeper": some calls of KSP that look alike, on one class with a superclass and a nested class.
//   ./gradlew :ksp:demo -Pmain=workbench.ksp.l03.demo.FactsDemoKt

class Facts : SymbolProcessor {
    override val apiFeatures: ApiFeatures = buildApiFeatures { enableBackingFields = true; enableContextParameters = true }

    @OptIn(KspExperimental::class)
    override fun process(resolver: Resolver): List<KSAnnotated> {
        for (cls in resolver.getSymbolsWithAnnotation("workbench.ksp.annotations.Label").filterIsInstance<KSClassDeclaration>()) {
            println("getDeclaredProperties: " + cls.getDeclaredProperties().map { it.simpleName.asString() }.toList())
            println("getAllProperties:      " + cls.getAllProperties().map { it.simpleName.asString() }.toList())
            val first = cls.primaryConstructor!!.parameters.first()
            println("referencedName:        " + (first.type.element as KSClassifierReference).referencedName())
            val nested = cls.declarations.filterIsInstance<KSClassDeclaration>().first()
            println("simpleName, nested:    " + nested.simpleName.asString() + " of " + nested.qualifiedName!!.asString())
            println("getAnnotationsByType:  " + cls.getAnnotationsByType(Room::class).first().name)
            println("  with a class:        " + runCatching { cls.getAnnotationsByType(Handling::class).first().packWith }.exceptionOrNull())
        }
        if (resolver.getNewFiles().any()) {
            val (any, string) = resolver.builtIns.anyType to resolver.builtIns.stringType
            println("any.isAssignableFrom(string): " + any.isAssignableFrom(string))
            println("string == string?:            " + (string == string.makeNullable()))
        }
        return emptyList()
    }
}

fun main() {
    val kitchen = SourceFile.kotlin(
        "Kitchen.kt",
        """
        package movemate

        import workbench.ksp.annotations.Label
        import workbench.ksp.annotations.Room
        import workbench.ksp.annotations.l03.Handling

        open class Place(val floor: Int)

        @Label @Room("kitchen") @Handling(packWith = Kitchen.Drawer::class)
        class Kitchen(val colour: String?) : Place(0) {
            class Drawer(val label: String)
        }
        """,
    )
    val result = KotlinCompilation().apply {
        workingDir = File("build/kctfork/demo").apply { deleteRecursively() }
        sources = listOf(kitchen)
        inheritClassPath = true
        jvmTarget = "21"
        messageOutputStream = OutputStream.nullOutputStream()
        configureKsp { symbolProcessorProviders += SymbolProcessorProvider { Facts() } }
    }.compile()
    println("exit code: ${result.exitCode}")
}
