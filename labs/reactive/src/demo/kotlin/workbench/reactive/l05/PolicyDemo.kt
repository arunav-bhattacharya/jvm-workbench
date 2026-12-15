package workbench.reactive.l05

import reactor.core.Exceptions
import reactor.core.publisher.Mono
import reactor.util.retry.Retry
import java.time.Duration
import java.util.concurrent.TimeoutException
import java.util.concurrent.atomic.AtomicInteger

private class MillBusyException : RuntimeException("mill busy")
private class OrderRefusedException : RuntimeException("no rye flour")

private fun interface Mill {
    fun order(orderId: String): Mono<String>
}

private fun place(mill: Mill, orderId: String): Mono<String> =
    Mono.defer { mill.order(orderId) }                              // a new call for each attempt
        .timeout(Duration.ofMillis(500))                            // 500 ms for each attempt
        .retryWhen(Retry.backoff(3, Duration.ofMillis(100))         // 3 retries, so 4 attempts
            .filter { e -> e is MillBusyException || e is TimeoutException })
        .onErrorResume(Exceptions::isRetryExhausted) {              // no retry is left: the result is not known
            Mono.just("PENDING:$orderId")
        }

private val calls = AtomicInteger()

/** A mill that gives one answer for each call: b = busy, s = silent, r = refused, c = confirmed. The last answer repeats. */
private fun mill(script: String) = Mill {
    when (script[minOf(calls.getAndIncrement(), script.length - 1)]) {
        'b' -> Mono.error(MillBusyException())
        's' -> Mono.never()
        'r' -> Mono.error(OrderRefusedException())
        else -> Mono.just("CONFIRMED")
    }
}

private fun run(title: String, script: String, orderId: String) {
    calls.set(0)
    val t0 = System.nanoTime()
    val result = try {
        place(mill(script), orderId).block()
    } catch (e: RuntimeException) {
        "error: " + e.message
    }
    println("%-23s %-20s %d calls, %4d ms".format(title, result, calls.get(), (System.nanoTime() - t0) / 1_000_000))
}

/** The full policy for one flour order: a lazy call, a timeout for each attempt, a backoff with a filter, and a fallback. */
fun main() {
    place(mill("bc"), "warm-up").block()                            // warm up, so the times are fair
    run("busy two times:      ", "bbc", "flour-1")
    run("busy each time:      ", "b", "flour-2")
    run("refused:             ", "r", "flour-3")
    run("silent, then an answer:", "sc", "flour-4")
}
