package workbench.executors.l07

import java.math.BigDecimal
import java.util.Optional
import java.util.concurrent.CompletableFuture
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

private var t0 = 0L

private fun log(msg: String) = println("%4d ms  %s".format((System.nanoTime() - t0) / 1_000_000, msg))

private fun ask(name: String, ms: Long, price: String?, io: ExecutorService): CompletableFuture<BigDecimal> =
    CompletableFuture.supplyAsync({
        Thread.sleep(ms)
        if (price == null) {
            log("$name fails")
            throw IllegalStateException("$name is closed today")
        }
        log("$name answers $price")
        BigDecimal(price)
    }, io)

/** One call that cannot fail: a failure becomes an empty Optional. */
private fun safe(call: CompletableFuture<BigDecimal>): CompletableFuture<Optional<BigDecimal>> =
    call.handle { price, ex -> if (ex == null) Optional.of(price) else Optional.empty() }

/** Waits for all calls, then takes the lowest price of the calls that answered. */
private fun lowest(calls: List<CompletableFuture<Optional<BigDecimal>>>): CompletableFuture<BigDecimal> =
    CompletableFuture.allOf(*calls.toTypedArray())
        .thenApply { calls.mapNotNull { it.join().orElse(null) }.min() }

/**
 * Three suppliers give a price for a sack of flour: corner fails after 50 ms, market answers after 100 ms,
 * mill answers after 300 ms. Pass any, all, safe, limit or onelimit.
 */
fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "all"
    Executors.newFixedThreadPool(3, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        repeat(3) {                                                         // start the threads and load the classes
            CompletableFuture.supplyAsync({ "%4d".format(0) }, io).join()
        }
        t0 = System.nanoTime()                                              // the clock starts here
        log("main asks three suppliers")
        val asks = listOf(ask("corner", 50, null, io), ask("market", 100, "21.50", io), ask("mill", 300, "19.80", io))
        val result: CompletableFuture<*> = when (mode) {
            // the first future that completes decides, also when it completes with a failure
            "any" -> CompletableFuture.anyOf(*asks.toTypedArray())
            // waits for all three, then fails because one of them failed
            "all" -> CompletableFuture.allOf(*asks.toTypedArray())
                .thenApply { asks.map { it.join() }.min() }
            // each call has its own time limit of 200 ms, and cannot fail
            "limit" -> lowest(asks.map { f -> safe(f.orTimeout(200, TimeUnit.MILLISECONDS)) })
            // one time limit of 200 ms for all calls together
            "onelimit" -> lowest(asks.map(::safe)).orTimeout(200, TimeUnit.MILLISECONDS)
            // "safe": each call cannot fail, so allOf cannot fail
            else -> lowest(asks.map(::safe))
        }
        result.handle { v, ex ->
            log("$mode: " + if (ex == null) "result $v" else "failed with ${ex.cause ?: ex}")
        }.join()
    }
}
