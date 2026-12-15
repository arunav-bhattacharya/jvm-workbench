package workbench.reactive.l07

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import java.time.Duration
import java.util.concurrent.atomic.AtomicInteger

// the address service: one check takes 30 ms
private fun check(order: Long): Mono<Long> =
    Mono.delay(Duration.ofMillis(30)).map { order }

private fun checkedOrders(orders: Flux<Long>, openCalls: Int): Flux<Long> =
    orders
        .onBackpressureBuffer(1_000) { order ->                        // at most 1,000 orders wait
            println("  the buffer is full at order $order")
        }
        .flatMap({ order -> check(order) }, openCalls)                 // at most this number of open calls

private fun run(openCalls: Int) {
    val checked = AtomicInteger()
    var end = "no error"
    val t0 = System.nanoTime()
    try {
        checkedOrders(Flux.interval(Duration.ofMillis(1)), openCalls)  // 1,000 orders in each second
            .doOnNext { checked.incrementAndGet() }
            .take(Duration.ofSeconds(5))
            .blockLast()
    } catch (e: RuntimeException) {
        end = "error: " + e.message
    }
    println("  %d orders checked in %d ms, %s".format(checked.get(), (System.nanoTime() - t0) / 1_000_000, end))
}

/** Orders from a source that cannot slow down: a buffer with a size, and a check with a limit of open calls. */
fun main() {
    println("1. at most 20 open calls")
    run(20)
    println("2. at most 40 open calls")
    run(40)
}
