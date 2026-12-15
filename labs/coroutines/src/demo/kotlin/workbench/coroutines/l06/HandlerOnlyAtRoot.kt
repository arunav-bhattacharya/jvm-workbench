package workbench.coroutines.l06

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.async
import kotlinx.coroutines.cancel
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.supervisorScope

fun main() = runBlocking {
    // the notebook next to the oven: it gets a failure after the coroutine ended
    val handler = CoroutineExceptionHandler { ctx, e -> println("  handler got: ${e.message} (from ${ctx[CoroutineName]?.name})") }
    // the last stop of the JVM for an exception that no code caught
    Thread.setDefaultUncaughtExceptionHandler { _, e -> println("  the uncaught exception handler of the thread got: ${e.message}") }

    println("1. handler on a child of coroutineScope:")
    try {
        coroutineScope {
            launch(handler + CoroutineName("child")) { throw BurnedException("the tray burned") }
        }
    } catch (e: BurnedException) {
        println("  coroutineScope threw: ${e.message}")
    }

    println("2. handler in a scope with a SupervisorJob, launch:")
    val oven = CoroutineScope(SupervisorJob() + Dispatchers.Default + handler)
    oven.launch(CoroutineName("tray-1")) { throw BurnedException("the tray burned") }.join()
    oven.launch(CoroutineName("tray-2")) { println("  tray-2 baked: the scope is active = ${oven.isActive}") }.join()

    println("3. the same scope, async with no await:")
    val d = oven.async(CoroutineName("tray-3")) { throw BurnedException("the tray burned") }
    delay(100)
    println("  no line from the handler")
    try { d.await() } catch (e: BurnedException) { println("  await threw: ${e.message}") }

    println("4. handler on a child of supervisorScope:")
    supervisorScope {
        launch(handler + CoroutineName("child")) { throw BurnedException("the tray burned") }
    }
    println("  supervisorScope returned with no exception")

    println("5. a scope with a SupervisorJob and no handler:")
    val bare = CoroutineScope(SupervisorJob() + Dispatchers.Default)
    bare.launch { throw BurnedException("the tray burned") }.join()

    oven.cancel()
    bare.cancel()
}
