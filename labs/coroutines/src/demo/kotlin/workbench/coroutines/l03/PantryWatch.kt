package workbench.coroutines.l03

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineName
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.DelicateCoroutinesApi
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.GlobalScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.cancel
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlin.time.Duration.Companion.milliseconds

private var t0 = 0L
private fun log(msg: String) = println("[%4d ms] %s".format((System.nanoTime() - t0) / 1_000_000, msg))

/** The pantry of the worked example. The second check fails. After [open] is false, a check is a bug. */
class Pantry {
    @Volatile var open = true
    @Volatile var checks = 0
    fun refresh() {
        val n = ++checks
        if (n == 2) throw IllegalStateException("pantry check 2 failed")
        log("pantry check $n, the database is ${if (open) "open" else "CLOSED"}")
    }
}

/** The bug: the loop starts in GlobalScope, so no code can stop it. */
class LeakyPantryWatcher(private val pantry: Pantry) {
    @OptIn(DelicateCoroutinesApi::class)
    fun start() {
        GlobalScope.launch {
            while (true) {
                try { pantry.refresh() } catch (e: IllegalStateException) { log("warning: ${e.message}") }
                delay(30.milliseconds)
            }
        }
    }
}

/** The correction: the class owns a scope, and close() cancels it. */
class PantryWatcher(
    private val pantry: Pantry,
    dispatcher: CoroutineDispatcher = Dispatchers.IO,
) : AutoCloseable {
    // 1. one scope for each instance; its Job is the parent of all that the class starts
    private val scope = CoroutineScope(dispatcher + Job() + CoroutineName("pantry-watcher"))

    // 2. the loop is a child of the scope
    fun start(): Job = scope.launch {
        while (true) {
            try { pantry.refresh() }
            catch (e: CancellationException) { throw e }
            catch (e: Exception) { log("warning: ${e.message}") }
            delay(30.milliseconds)
        }
    }

    // 3. cancel the scope at a real end of life
    override fun close() = scope.cancel()
}

/** No argument: the leaky watcher. "owned": the watcher with a scope. The app closes its database at 100 ms. */
fun main(args: Array<String>) = runBlocking {
    val owned = args.firstOrNull() == "owned"
    val pantry = Pantry()
    t0 = System.nanoTime()
    val watcher = if (owned) PantryWatcher(pantry) else null
    if (watcher != null) watcher.start() else LeakyPantryWatcher(pantry).start()
    delay(100)
    watcher?.close()
    pantry.open = false
    val before = pantry.checks
    log("the app closed its database after $before checks")
    delay(100)
    log("checks in the 100 ms after that: ${pantry.checks - before}")
}
