package workbench.reactive.l04

import reactor.core.publisher.Mono
import java.time.Duration

private var t0 = 0L
private fun ms() = (System.nanoTime() - t0) / 1_000_000

private fun lookup(name: String, value: String, millis: Long): Mono<String> =
    Mono.delay(Duration.ofMillis(millis)).thenReturn(value)
        .doOnSubscribe { println("  [%3d ms] %s lookup starts".format(ms(), name)) }

/** Three lookups for one quote: one after the other, and then all at once with Mono.zip. */
fun main() {
    Mono.zip(Mono.delay(Duration.ofMillis(1)), Mono.just(1)).block()        // warm up, so the times are fair
    "%3d".format(0)

    println("one after the other:")
    t0 = System.nanoTime()
    val slow = lookup("price", "24.00", 100)
        .flatMap { price ->
            lookup("delivery fee", "3.50", 300)
                .flatMap { fee -> lookup("tax rate", "0.08", 200).map { tax -> "$price, $fee, $tax" } }
        }
        .block()
    println("  quote [$slow] after ${ms()} ms")

    println("Mono.zip:")
    t0 = System.nanoTime()
    val t = Mono.zip(lookup("price", "24.00", 100), lookup("delivery fee", "3.50", 300), lookup("tax rate", "0.08", 200))
        .block()!!
    println("  quote [${t.t1}, ${t.t2}, ${t.t3}] after ${ms()} ms")
}
