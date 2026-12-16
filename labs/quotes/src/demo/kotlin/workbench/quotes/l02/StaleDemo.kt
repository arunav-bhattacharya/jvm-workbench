package workbench.quotes.l02

import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.test.currentTime
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.withTimeoutOrNull

private data class Price(val price: String, val provider: String)

private var couriersAreUp = true
private var eastgatePrice = "12.41"
private val lastGood = mutableMapOf<String, Price>()                  // the cache: the last live price of each town

private suspend fun ask(ms: Long, price: String, provider: String): Price {
    delay(if (couriersAreUp) ms else 5_000)                            // on a bad day, nobody answers in time
    return Price(price, provider)
}

private suspend fun reply(town: String): String {
    val live = coroutineScope {
        listOf(async { withTimeoutOrNull(300) { ask(120, "12.45", "northline") } },
            async { withTimeoutOrNull(300) { ask(250, eastgatePrice, "eastgate") } },
            async { withTimeoutOrNull(300) { ask(200, "12.43", "fjord") } }).awaitAll()
    }.filterNotNull().minByOrNull { it.price }
    if (live != null) {
        lastGood[town] = live                                          // only a live price goes into the cache
        return "OK $town ${live.price} ${live.provider}"
    }
    val old = lastGood[town] ?: return "ERR no quote for $town"
    return "STALE $town ${old.price} ${old.provider}"
}

/** Four requests on virtual time: a good day, two on a bad day, and one after the couriers are back. */
fun main() = runTest {
    suspend fun request(what: String, town: String) {
        val t0 = currentTime
        val line = reply(town)
        println("%-22s %3d ms  %-34s cache: %s".format(what, currentTime - t0, line, lastGood[town]?.price ?: "empty"))
    }
    request("a good day", "LISBON")
    couriersAreUp = false
    request("nobody answers", "LISBON")
    request("nobody, and no cache", "ATHENS")
    couriersAreUp = true
    eastgatePrice = "12.39"
    request("the couriers are back", "LISBON")
}
