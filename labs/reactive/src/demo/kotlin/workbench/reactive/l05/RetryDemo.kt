package workbench.reactive.l05

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import java.util.concurrent.atomic.AtomicInteger

private val calls = AtomicInteger()
private var t0 = 0L

// the mill is busy on the first two calls, and it confirms the third call
private fun callMill(): String {
    val n = calls.incrementAndGet()
    println("  [%3d ms] call %d to the mill".format((System.nanoTime() - t0) / 1_000_000, n))
    if (n < 3) throw IllegalStateException("mill busy")
    return "CONFIRMED"
}

private fun millIsDown(): String {
    callMill()
    throw IllegalStateException("mill down")
}

// a client that calls the mill when the function is called, and wraps the answer in a Mono
private fun eagerClient(): Mono<String> =
    try {
        Mono.just(callMill())
    } catch (e: RuntimeException) {
        Mono.error(e)
    }

private fun start(title: String) {
    println(title)
    calls.set(0)
    t0 = System.nanoTime()
}

/** A retry subscribes again. What runs again depends on how the source was built. */
fun main() {
    Mono.fromCallable { 1 }.retry(1).block()                // warm up, so the times are fair
    "%3d".format(0)

    start("1. retry(2) on a mill that is down")
    try {
        Mono.fromCallable { millIsDown() }.retry(2).block()
    } catch (e: RuntimeException) {
        println("  -> $e")
    }

    start("2. retry(3) on an eager client")
    val eager = AtomicInteger()
    try {
        eagerClient().doOnSubscribe { eager.incrementAndGet() }.retry(3).block()
    } catch (e: RuntimeException) {
        println("  -> $e, after ${eager.get()} subscriptions")
    }

    start("3. retry(3) on the same client in Mono.defer")
    val lazy = AtomicInteger()
    val answer = Mono.defer { eagerClient() }.doOnSubscribe { lazy.incrementAndGet() }.retry(3).block()
    println("  -> $answer, after ${lazy.get()} subscriptions")

    start("4. retry(1) on a Flux that fails after two loaves, one time")
    val trays = AtomicInteger()
    val oven: Flux<String> = Flux.defer {
        if (trays.incrementAndGet() == 1)
            Flux.just("rye-1", "rye-2").concatWith(Flux.error(IllegalStateException("oven stopped")))
        else Flux.just("rye-1", "rye-2", "rye-3")
    }
    println("  -> " + oven.retry(1).collectList().block())
}
