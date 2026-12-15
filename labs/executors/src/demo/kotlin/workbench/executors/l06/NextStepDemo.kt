package workbench.executors.l06

import java.math.BigDecimal
import java.util.concurrent.Callable
import java.util.concurrent.CompletableFuture
import java.util.concurrent.Executors

private var t0 = 0L

private fun ms() = (System.nanoTime() - t0) / 1_000_000

private fun slowPriceEur(): BigDecimal {
    Thread.sleep(300)                                    // the cart service
    return BigDecimal("100.00")
}

/** A Future makes the caller wait for the price. A CompletableFuture takes a next step, and the caller goes on. */
fun main() {
    Executors.newFixedThreadPool(2, Thread.ofPlatform().name("io-", 1).factory()).use { io ->
        io.submit(Callable { "warm" }).get()             // start a thread and load the classes before the two measures
        t0 = System.nanoTime()
        val future = io.submit(Callable { slowPriceEur() })
        val p = future.get()                             // main waits here
        println("Future:            main waited ${ms()} ms in get() for $p")

        t0 = System.nanoTime()
        val price = CompletableFuture.supplyAsync(::slowPriceEur, io)
        price.thenAccept { v ->
            println("CompletableFuture: the next step got $v after ${ms()} ms, on ${Thread.currentThread().name}")
        }
        println("CompletableFuture: main was free after ${ms()} ms")
    }
}
