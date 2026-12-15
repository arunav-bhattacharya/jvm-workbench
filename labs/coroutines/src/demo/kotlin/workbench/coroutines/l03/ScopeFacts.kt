package workbench.coroutines.l03

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.DelicateCoroutinesApi
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.GlobalScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import java.io.IOException

/** Four small facts about scopes and jobs. Each block prints what the library does. */
@OptIn(DelicateCoroutinesApi::class)
fun main(): Unit = runBlocking<Unit> {
    println("1. Which scope has a Job?")
    println("   GlobalScope: ${GlobalScope.coroutineContext[Job] != null}")
    println("   CoroutineScope(Dispatchers.Default): ${CoroutineScope(Dispatchers.Default).coroutineContext[Job] != null}")

    println("2. Job(parent): a cancel goes down")
    val app = Job()
    val part = CoroutineScope(Dispatchers.Default + Job(app))
    part.launch { delay(5_000) }
    delay(20)
    app.cancel()
    delay(20)
    println("   after app.cancel(): part.isActive=${part.isActive}")

    println("3. Job(parent): a failure goes up")
    val app2 = Job()
    val quiet = CoroutineExceptionHandler { _, e -> println("   the root got: ${e.message}") }
    val part2 = CoroutineScope(Dispatchers.Default + Job(app2) + quiet)
    part2.launch { throw IllegalStateException("one job of the part failed") }.join()
    delay(20)
    println("   after the failure: app2.isCancelled=${app2.isCancelled}")

    println("4. Two children fail: the first exception, with the second one as suppressed")
    try {
        coroutineScope {
            launch { try { delay(1_000) } finally { throw IllegalArgumentException("the gravy spilled in the cleanup") } }
            launch { delay(50); throw IOException("the roast burned") }
        }
    } catch (e: IOException) {
        println("   caught: ${e.message}")
        println("   suppressed: ${e.suppressed.map { it.message }}")
    }
}
