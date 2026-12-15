package workbench.reactive.l06

import reactor.core.publisher.Mono
import reactor.core.scheduler.Schedulers
import java.math.BigDecimal
import java.time.Duration

private fun pricePerLoaf(): Mono<BigDecimal> =             // the price list: its answer comes later, from a timer
    Mono.delay(Duration.ofMillis(20)).thenReturn(BigDecimal("2.50"))

private fun worth(loaves: Int, price: BigDecimal): BigDecimal = price.multiply(BigDecimal.valueOf(loaves.toLong()))

/** Reactor refuses block() on a thread of parallel. flatMap continues with the second result and does not wait. */
fun main() {
    // the count comes from a timer, so the steps after it run on a thread of parallel
    val loaves: Mono<Int> = Mono.delay(Duration.ofMillis(10)).thenReturn(100)

    try {
        println("1. block() inside map:  " + loaves.map { n -> worth(n, pricePerLoaf().block()!!) }.block())
    } catch (e: IllegalStateException) {
        println("1. block() inside map:  ${e.message}")
    }

    println("2. flatMap instead:     " + loaves.flatMap { n -> pricePerLoaf().map { p -> worth(n, p) } }.block())

    println("3. Mono.just(..).block() inside map: " +
        loaves.map { n -> worth(n, Mono.just(BigDecimal("2.50")).block()!!) }.block() +
        " (a shortcut, not a permission)")

    println("4. block() after publishOn(boundedElastic): " +
        loaves.publishOn(Schedulers.boundedElastic()).map { n -> worth(n, pricePerLoaf().block()!!) }.block())
}
