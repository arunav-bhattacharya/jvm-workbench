package workbench.executors.l06

import java.math.BigDecimal
import java.math.RoundingMode
import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import java.util.concurrent.TimeoutException

@Volatile
private var ioThread: Thread? = null

private fun cartPriceEur(): BigDecimal {
    ioThread = Thread.currentThread()
    Thread.sleep(100)                                    // the cart service
    return BigDecimal("100.00")
}

private fun rateEurToUsd(): BigDecimal {
    Thread.sleep(100)                                    // the exchange-rate service
    return BigDecimal("1.0842")
}

/**
 * A step that calls join() holds its pool thread. The pool has one thread, so the problem shows in the first run.
 * Pass "compose" for the version with thenCompose.
 */
fun main(args: Array<String>) {
    val compose = args.firstOrNull() == "compose"
    // daemon threads: the JVM can end while a thread still waits
    val io = Executors.newFixedThreadPool(1, Thread.ofPlatform().name("io-", 1).daemon(true).factory())
    val t0 = System.nanoTime()
    val price = CompletableFuture.supplyAsync(::cartPriceEur, io)
    val usd: CompletableFuture<BigDecimal> = if (compose) {
        // the step returns the future of the rate call, and the io thread is free at once
        price.thenCompose { p -> CompletableFuture.supplyAsync(::rateEurToUsd, io).thenApply { r -> p * r } }
    } else {
        // the step waits on the io thread for a rate call that needs the io thread
        price.thenApply { p -> p * CompletableFuture.supplyAsync(::rateEurToUsd, io).join() }
    }
    try {
        val result = usd.get(1, TimeUnit.SECONDS)                   // the one wait, at the edge, with a time limit
        println("result ${result.setScale(2, RoundingMode.HALF_EVEN)} USD after ${(System.nanoTime() - t0) / 1_000_000} ms")
    } catch (e: TimeoutException) {
        println("no result after ${(System.nanoTime() - t0) / 1_000_000} ms: get(1, SECONDS) threw TimeoutException")
        println("thread ${ioThread?.name} is ${ioThread?.state}")
        io.shutdownNow()                                            // sends an interrupt to io-1
        Thread.sleep(100)
        println("after shutdownNow(): ${ioThread?.name} is ${ioThread?.state}")
    }
    io.shutdownNow()
}
