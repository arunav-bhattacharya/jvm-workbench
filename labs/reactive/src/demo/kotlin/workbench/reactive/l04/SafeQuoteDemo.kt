package workbench.reactive.l04

import reactor.core.publisher.Mono
import java.time.Duration

private fun quote(price: Mono<String>, deliveryFee: Mono<String>, taxRate: Mono<String>): Mono<String> =
    Mono.zip(
        price.switchIfEmpty(missing("price")),
        deliveryFee.switchIfEmpty(missing("delivery fee")),
        taxRate.switchIfEmpty(missing("tax rate")))
        .map { t -> "${t.t1} + ${t.t2}, tax rate ${t.t3}" }

private fun <T : Any> missing(what: String): Mono<T> =
    Mono.error { IllegalStateException("missing $what") }        // made only for an empty source

private fun after(millis: Long, value: String): Mono<String> =
    Mono.delay(Duration.ofMillis(millis)).thenReturn(value)

/** A quote that cannot complete empty: each source says what "empty" means before the zip. */
fun main() {
    println("all three values: " + quote(after(100, "24.00"), after(300, "3.50"), after(200, "0.08")).block())
    try {
        quote(after(100, "24.00"), after(300, "3.50"), Mono.empty()).block()
    } catch (e: IllegalStateException) {
        println("no tax rate:      error: ${e.message}")
    }
}
