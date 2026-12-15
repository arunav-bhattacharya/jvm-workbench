package workbench.reactive.l05

import reactor.core.publisher.Mono
import reactor.util.retry.Retry
import java.time.Duration
import java.util.concurrent.atomic.AtomicInteger

private class MillBusy : RuntimeException("mill busy")
private class OrderRefused : RuntimeException("no rye flour")

private val calls = AtomicInteger()
private var t0 = 0L

/** One call to the mill. The mill is busy for the first [busyCalls] calls. */
private fun order(busyCalls: Int): Mono<String> = Mono.fromCallable {
    val n = calls.incrementAndGet()
    println("  [%3d ms] call %d to the mill".format((System.nanoTime() - t0) / 1_000_000, n))
    if (n <= busyCalls) throw MillBusy()
    "CONFIRMED"
}

private fun refusedOrder(): Mono<String> = Mono.fromCallable {
    println("  [%3d ms] call %d to the mill".format((System.nanoTime() - t0) / 1_000_000, calls.incrementAndGet()))
    throw OrderRefused()
}

private fun start(title: String) {
    println(title)
    calls.set(0)
    t0 = System.nanoTime()
}

/** Retry.backoff waits before each retry, and each wait is two times as long as the wait before it. */
fun main() {
    Mono.fromCallable { 1 }.retryWhen(Retry.backoff(1, Duration.ofMillis(1))).block()        // warm up
    Mono.error<String>(MillBusy()).retryWhen(Retry.backoff(1, Duration.ofMillis(1))).onErrorComplete().block()
    "%3d".format(0)

    start("1. the mill is busy two times")
    println("  -> " + order(2)
        .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0.0))
        .block())

    start("2. the mill is busy each time")
    try {
        order(Int.MAX_VALUE)
            .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0.0))
            .block()
    } catch (e: RuntimeException) {
        println("  -> $e\n     cause: ${e.cause}")
    }

    start("3. the mill refuses the order, and the filter passes only MillBusy")
    try {
        refusedOrder()
            .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0.0)
                .filter { e -> e is MillBusy })
            .block()
    } catch (e: RuntimeException) {
        println("  -> $e")
    }
}
