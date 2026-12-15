package workbench.reactive.l08

import reactor.core.publisher.Flux
import java.time.Duration
import java.util.concurrent.CopyOnWriteArrayList
import java.util.concurrent.atomic.AtomicInteger

private val connections = AtomicInteger()

// a cold feed with no end: one reading each 100 ms, from 200
private fun thermometer(): Flux<String> =
    Flux.interval(Duration.ofMillis(100))
        .map { i -> "${200 + i}" }
        .doOnSubscribe { connections.incrementAndGet() }

// one connection, the newest reading for a late screen, and 5 seconds of grace after the last screen left
private fun shared(thermometer: Flux<String>): Flux<String> =
    thermometer
        .replay(1)
        .refCount(1, Duration.ofSeconds(5))

private fun run(title: String, feed: Flux<String>) {
    connections.set(0)
    val a = CopyOnWriteArrayList<String>()
    val b = CopyOnWriteArrayList<String>()
    val first = feed.subscribe { a += it }
    Thread.sleep(250)
    first.dispose()                                           // the only screen leaves
    Thread.sleep(100)
    val second = feed.subscribe { b += it }
    Thread.sleep(220)
    second.dispose()
    println("%-34s connections=%d%n     A=%s%n     B=%s".format(title, connections.get(), a, b))
}

/** Screen A leaves, and screen B arrives 100 ms later. Does the oven get a second connection? */
fun main() {
    run("1. replay(1).refCount()", thermometer().replay(1).refCount())
    run("2. replay(1).refCount(1, 5 s)", shared(thermometer()))
}
