package workbench.coroutines.l02

import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking

private val grocers = listOf("greengrocer" to 300L, "market" to 120L, "farm-stand" to 200L)

private suspend fun ask(grocer: String, ms: Long, fail: Boolean) {
    try {
        delay(ms) // stands in for a text message and its reply
        if (fail && grocer == "market") throw IllegalStateException("the market is closed")
        println("  $grocer answered after $ms ms")
    } catch (e: CancellationException) {
        println("  $grocer: cancelled")
        throw e
    }
}

/** Asks each grocer, and returns only after each child that it started ended. */
suspend fun callAhead(fail: Boolean = false) = coroutineScope {
    grocers.forEach { (g, ms) -> launch { ask(g, ms, fail) } }
}

/** The same children, but in a scope of the caller: this function returns at once. */
fun callAheadIn(scope: CoroutineScope) {
    grocers.forEach { (g, ms) -> scope.launch { ask(g, ms, false) } }
}

/** No argument: coroutineScope. "outer": the children start in the scope of main. "fail": the market throws. */
fun main(args: Array<String>) = runBlocking {
    val mode = args.firstOrNull() ?: "scope"
    val start = System.nanoTime()
    fun ms() = (System.nanoTime() - start) / 1_000_000
    try {
        if (mode == "outer") callAheadIn(this) else callAhead(fail = mode == "fail")
        println("callAhead returned after ${ms()} ms")
    } catch (e: IllegalStateException) {
        println("callAhead threw after ${ms()} ms: ${e.message}")
    }
}
