package workbench.injector.l01.demo

import com.tschuchort.compiletesting.KotlinCompilation
import com.tschuchort.compiletesting.SourceFile
import java.io.File
import java.io.OutputStream

// Does the order of the lines in the plan matter? Compiles one small plan three times in memory, and runs it
// when it compiles. No processor runs here: the plans are written by hand.
//   ./gradlew :injector:demo -Pmain=workbench.injector.l01.demo.OrderDemoKt
private const val CREW = """
class Route
class Driver(val route: Route)
"""

private val plans = linkedMapOf(
    "the route first" to """
class Plan {
    private val route: Route = Route()
    private val driver: Driver = Driver(route)
    fun check() = "the driver has a route: " + (driver.route != null)
}
""",
    "the driver first" to """
class Plan {
    private val driver: Driver = Driver(route)
    private val route: Route = Route()
    fun check() = "the driver has a route: " + (driver.route != null)
}
""",
    "the driver first, and a function reads the route" to """
class Plan {
    private val driver: Driver = Driver(askForRoute())
    private val route: Route = Route()
    private fun askForRoute(): Route = route
    fun check() = "the driver has a route: " + (driver.route != null)
}
""",
)

fun main() {
    for ((name, plan) in plans) {
        println("--- $name")
        val result = KotlinCompilation().apply {
            workingDir = File("build/kctfork/order-demo").apply { deleteRecursively() }
            sources = listOf(SourceFile.kotlin("Plan.kt", CREW + plan))
            inheritClassPath = true
            jvmTarget = "21"
            messageOutputStream = OutputStream.nullOutputStream()
        }.compile()
        println("compiler: ${result.exitCode}")
        result.messages.lines().filter { it.startsWith("e: ") }.forEach { println("  " + it.replace(Regex("file://\\S*/"), "")) }
        if (result.exitCode == KotlinCompilation.ExitCode.OK) runPlan(result.classLoader)
    }
}

private fun runPlan(loader: ClassLoader) {
    val type = loader.loadClass("Plan")
    try {
        println("  " + type.getMethod("check").invoke(type.getConstructor().newInstance()))
    } catch (e: java.lang.reflect.InvocationTargetException) {
        println("  ${e.cause}")
    }
}
