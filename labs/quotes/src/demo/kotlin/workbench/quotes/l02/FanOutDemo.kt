package workbench.quotes.l02

import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withTimeoutOrNull

// three invented providers: name, latency in ms, price
private val providers = listOf(Triple("northline", 120L, "12.45"), Triple("eastgate", 300L, "12.41"), Triple("fjord", 200L, "12.43"))

private suspend fun ask(name: String, ms: Long, price: String): String {
    delay(ms)
    return "$name $price"
}

/**
 * One quote from three providers: one after another, all at once, with one timer around all of them, and with one timer
 * for each call. The argument is the deadline in ms (250 with no argument).
 */
fun main(args: Array<String>) = runTest {                      // virtual time: delays are skipped, the clock still counts
    val deadline = args.firstOrNull()?.toLong() ?: 250L
    var t0 = currentTime
    val inTurn = providers.map { (n, ms, p) -> ask(n, ms, p) }
    println("one after another:        ${currentTime - t0} ms  $inTurn")

    t0 = currentTime
    val atOnce = coroutineScope { providers.map { (n, ms, p) -> async { ask(n, ms, p) } }.awaitAll() }
    println("async, all at once:       ${currentTime - t0} ms  $atOnce")

    t0 = currentTime
    val oneTimer = withTimeoutOrNull(deadline) { providers.map { (n, ms, p) -> async { ask(n, ms, p) } }.awaitAll() }
    println("one $deadline ms timer for all: ${currentTime - t0} ms  $oneTimer")

    t0 = currentTime
    val inTime = coroutineScope {
        providers.map { (n, ms, p) -> async { withTimeoutOrNull(deadline) { ask(n, ms, p) } } }.awaitAll()
    }
    println("a $deadline ms timer for each:  ${currentTime - t0} ms  $inTime")
}
