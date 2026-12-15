package workbench.reactive.l03

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import java.time.Duration
import java.util.concurrent.atomic.AtomicInteger

private val started = AtomicInteger()

// the icing machine: cake i takes i x 100 ms, and the work starts on subscribe
private fun ice(cake: Int): Mono<String> =
    Mono.delay(Duration.ofMillis(cake * 100L))
        .map { "cake $cake" }
        .doOnSubscribe { started.incrementAndGet() }

/** map with a function that returns a Mono ices no cake. flatMap subscribes to each Mono. */
fun main() {
    val forms: List<Mono<String>> = Flux.just(3, 1, 2)
        .map { cake -> ice(cake) }                             // Flux<Mono<String>>: nothing subscribes to the Monos
        .collectList().block()!!
    println("map:     ${forms.size} items of type Mono, icing started for ${started.get()} cakes")

    val t0 = System.nanoTime()
    val iced = Flux.just(3, 1, 2)
        .flatMap { cake -> ice(cake) }                         // Flux<String>: flatMap subscribes to each Mono
        .doOnNext { c -> println("  $c is iced after ${(System.nanoTime() - t0) / 1_000_000} ms") }
        .collectList().block()
    println("flatMap: $iced, icing started for ${started.get()} cakes")
}
