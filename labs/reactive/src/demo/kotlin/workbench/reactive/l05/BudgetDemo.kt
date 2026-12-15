package workbench.reactive.l05

import reactor.core.publisher.Mono
import reactor.util.retry.Retry
import java.time.Duration
import java.util.concurrent.atomic.AtomicInteger

private val calls = AtomicInteger()
private var t0 = 0L
private fun ms() = (System.nanoTime() - t0) / 1_000_000

/** One call to the mill. The mill gives no answer to the first [silentCalls] calls. */
private fun order(silentCalls: Int): Mono<String> = Mono.defer {
    val n = calls.incrementAndGet()
    println("  [%3d ms] call %d to the mill".format(ms(), n))
    if (n <= silentCalls) Mono.never() else Mono.just("CONFIRMED")
}

private fun run(chain: Mono<String>) {
    try {
        val answer = chain.block()
        println("  [%3d ms] -> %s (calls to the mill: %d)".format(ms(), answer, calls.get()))
    } catch (e: RuntimeException) {
        println("  [%3d ms] -> %s (calls to the mill: %d)".format(ms(), e.cause?.javaClass?.simpleName, calls.get()))
    }
}

private fun start(title: String) {
    println(title)
    calls.set(0)
    t0 = System.nanoTime()
}

/** The place of timeout in the chain decides what it limits: one attempt, or the full call. */
fun main() {
    Mono.never<String>().timeout(Duration.ofMillis(1))                               // warm up
        .retryWhen(Retry.backoff(1, Duration.ofMillis(1))).onErrorComplete().block()
    "%3d".format(0)

    start("1. one timeout below retryWhen: 500 ms for the full call")
    run(order(1)
        .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0.0))
        .timeout(Duration.ofMillis(500)))

    start("2. one timeout above retryWhen: 100 ms for each attempt")
    run(order(1)
        .timeout(Duration.ofMillis(100))
        .retryWhen(Retry.backoff(3, Duration.ofMillis(50)).jitter(0.0)))

    start("3. the two timeouts, and a mill that never answers")
    run(order(Int.MAX_VALUE)
        .timeout(Duration.ofMillis(100))                                             // each attempt
        .retryWhen(Retry.backoff(5, Duration.ofMillis(50)).jitter(0.0))
        .timeout(Duration.ofMillis(500)))                                            // the full call
}
