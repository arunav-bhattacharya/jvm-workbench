package workbench.reactive.l03

import reactor.core.publisher.Flux
import java.time.Duration

private var t0 = 0L

private fun ms(): Long = (System.nanoTime() - t0) / 1_000_000

// a lookup that streams up to three suggestions, one every 60 ms
private fun suggestions(prefix: String): Flux<String> =
    Flux.interval(Duration.ofMillis(60))
        .map { n -> "$prefix-match$n" }
        .take(3)
        .doOnCancel { println("  cancelled lookup for $prefix after ${ms()} ms") }

/** A search box on the bakery's website: each new prefix cancels the lookup for the previous one. */
fun main() {
    Flux.just(1).delayElements(Duration.ofMillis(1)).blockLast()      // warm up, so the times are fair
    t0 = System.nanoTime()
    val typed: Flux<String> = Flux.just("cr", "cro")
        .delayElements(Duration.ofMillis(100))                         // one prefix every 100 ms
        .doOnNext { p -> println("typed $p after ${ms()} ms") }

    val shown = typed
        .switchMap { prefix -> suggestions(prefix) }
        .doOnNext { s -> println("show $s after ${ms()} ms") }
        .collectList()
        .block()
    println("all shown: $shown")
}
