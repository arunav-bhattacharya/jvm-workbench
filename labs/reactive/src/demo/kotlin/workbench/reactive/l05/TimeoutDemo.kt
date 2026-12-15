package workbench.reactive.l05

import reactor.core.publisher.Mono
import java.time.Duration
import java.util.concurrent.TimeoutException

/** timeout changes a wait with no answer into an error that the chain can handle. */
fun main() {
    var t0 = 0L
    fun ms() = (System.nanoTime() - t0) / 1_000_000

    // the price service answers after 300 ms
    val slowPrice: Mono<String> = Mono.delay(Duration.ofMillis(300)).thenReturn("price of flour: 0.92")
        .doOnCancel { println("  [%3d ms] slow call cancelled".format(ms())) }

    Mono.delay(Duration.ofMillis(5)).timeout(Duration.ofMillis(1)).onErrorComplete().block()    // warm up
    "%3d".format(0)

    println("1. no timeout")
    t0 = System.nanoTime()
    val fresh = slowPrice.block()
    println("  [%3d ms] %s".format(ms(), fresh))

    println("2. timeout(100 ms)")
    t0 = System.nanoTime()
    try {
        slowPrice.timeout(Duration.ofMillis(100)).block()
    } catch (e: RuntimeException) {
        println("  [%3d ms] %s".format(ms(), e.cause))
    }

    println("3. timeout(100 ms) with a fallback")
    t0 = System.nanoTime()
    val price = slowPrice.timeout(Duration.ofMillis(100))
        .onErrorResume(TimeoutException::class.java) { Mono.just("price of the day before: 0.90") }
        .block()
    println("  [%3d ms] %s".format(ms(), price))
}
