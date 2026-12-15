package workbench.coroutines.l05

import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withTimeout
import kotlinx.coroutines.withTimeoutOrNull

private var t0 = 0L
private fun ms() = (System.nanoTime() - t0) / 1_000_000

/** A timeout inside launch is a cancel, so the scope does not fail. The argument `error` makes it a failure. */
fun main(args: Array<String>) = runBlocking {
    val asError = args.firstOrNull() == "error"
    t0 = System.nanoTime()
    try {
        coroutineScope {
            launch { // the bread order: the bakery needs 1 s, and we wait 100 ms
                if (asError) withTimeoutOrNull(100) { delay(1_000) } ?: error("the bakery did not answer")
                else withTimeout(100) { delay(1_000) }
                println("the bakery answered") // not printed
            }
            launch {
                delay(300)
                println("the soup is ready at ${ms()} ms")
            }
        }
        println("coroutineScope returned with no exception at ${ms()} ms")
    } catch (e: Exception) {
        println("coroutineScope threw ${e::class.simpleName} at ${ms()} ms: ${e.message}")
    }
}
