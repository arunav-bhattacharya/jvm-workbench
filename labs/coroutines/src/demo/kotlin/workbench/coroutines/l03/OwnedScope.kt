package workbench.coroutines.l03

import kotlinx.coroutines.CoroutineExceptionHandler
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.cancel
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.job
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlin.coroutines.CoroutineContext

private var t0 = 0L
private fun log(msg: String) = println("[%4d ms] %s".format((System.nanoTime() - t0) / 1_000_000, msg))

/** A small oven that owns a scope. Each tray is a child of the Job of that scope. */
private class SmallOven(context: CoroutineContext) {
    private val scope = CoroutineScope(context + Job())      // 1. the root that the class owns

    fun put(tray: String): Job = scope.launch {              // 2. each tray is a child
        try {
            if (tray == "burnt tray") { delay(50); throw IllegalStateException("$tray burned") }
            delay(10_000)
            log("$tray: baked")
        } finally {
            Thread.sleep(50)                                 // the cleanup takes 50 ms
            log("$tray: out of the oven")
        }
    }

    val inOven: Int get() = scope.coroutineContext.job.children.count()
    val isOn: Boolean get() = scope.isActive

    fun switchOffNoWait() = scope.cancel()                                  // returns at once
    suspend fun switchOff() = scope.coroutineContext.job.cancelAndJoin()    // 3. cancel all, and wait
}

/**
 * No argument: switch off with cancelAndJoin(). "cancel": switch off with cancel() only.
 * "burn": one tray fails, and the plain Job of the scope cancels the full oven.
 */
fun main(args: Array<String>) = runBlocking {
    val noWait = args.firstOrNull() == "cancel"
    // the handler prints the failure in one line (the lesson on exceptions explains handlers)
    val oneLine = CoroutineExceptionHandler { _, e -> log("the scope got a failure: ${e.message}") }
    val oven = SmallOven(Dispatchers.Default + oneLine)
    t0 = System.nanoTime()
    if (args.firstOrNull() == "burn") {
        oven.put("tray1")
        oven.put("burnt tray")
        delay(200)
        log("the oven is on: ${oven.isOn}, in the oven: ${oven.inOven}")
        val late = oven.put("late tray")
        late.join()
        log("late tray: isCancelled=${late.isCancelled}")
        return@runBlocking
    }
    listOf("tray1", "tray2", "tray3").forEach { oven.put(it) }
    delay(100)
    log("in the oven: ${oven.inOven}")
    if (noWait) oven.switchOffNoWait() else oven.switchOff()
    log("switch-off returned, in the oven: ${oven.inOven}")
    delay(200)
    log("main done, in the oven: ${oven.inOven}")
}
