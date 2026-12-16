package workbench.ksp.l08.demo

import com.google.devtools.ksp.processing.SymbolProcessorProvider
import kotlin.system.measureTimeMillis
import workbench.ksp.l08.BenchRun
import workbench.ksp.l08.BuilderProcessor
import workbench.ksp.l08.BuilderProcessorProvider
import workbench.ksp.l08.ProcessorBench
import workbench.ksp.l08.Source

// Three compiles that fail, each with a different end: a refusal, a wrong use of the builder, and a crash.
// It prints each message as Kotlin gives it, and as the bench splits it.
//   ./gradlew -q :ksp:demo -Pmain=workbench.ksp.l08.demo.ErrorLinesDemoKt --offline
fun main() {
    val bench = ProcessorBench(DemoCompiler)
    val shape = Source(
        "Shape.kt",
        """
        package movemate

        import workbench.ksp.annotations.Builder

        @Builder
        interface Shape
        """,
    )
    val lamp = Source(
        "Lamp.kt",
        """
        package movemate

        @workbench.ksp.annotations.Builder
        data class Lamp(val name: String, val shade: String?)
        """,
    )
    val use = Source("Use.kt", "package movemate\n\nfun wrong(): Lamp = LampBuilder().name(\"desk lamp\").shade(2).build()")
    val crash = SymbolProcessorProvider { env ->
        BuilderProcessor(env.codeGenerator, env.logger, typeOf = { throw IllegalStateException("the processor has a bug") })
    }
    show("1. a class that the processor refuses") { bench.run(shape, processors = listOf(BuilderProcessorProvider())) }
    show("2. a wrong call of the builder") { bench.run(lamp, use, processors = listOf(BuilderProcessorProvider())) }
    show("3. a processor that throws") { bench.run(lamp, processors = listOf(crash)) }
}

private fun show(title: String, compile: () -> BenchRun) {
    val run: BenchRun
    val time = measureTimeMillis { run = compile() }
    println("=== $title (${time} ms)")
    println("exit code: ${run.exitCode}")
    run.compiled.messages.lines().filter { it.startsWith("e: ") }.forEach { println("  raw:   ${it.replace(Regex("/\\S*/sources/"), "/.../sources/").take(150)}") }
    if (run.errors.isEmpty()) println("  raw:   ${run.compiled.messages.lines().filter { it.isNotBlank() }.take(4)}")
    run.errors.forEach { println("  bench: ${it.copy(text = it.text.replace(Regex("/\\S*/sources/"), "/.../sources/").take(80))}") }
}
