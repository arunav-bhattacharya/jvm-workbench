package workbench.reactive.l08

import reactor.core.publisher.Sinks
import java.time.Duration
import java.util.concurrent.CountDownLatch
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicIntegerArray
import java.util.concurrent.atomic.AtomicReference
import kotlin.concurrent.thread

private fun race(title: String, ring: (Sinks.Many<Int>, Int) -> Sinks.EmitResult) {
    val bell = Sinks.many().multicast().directBestEffort<Int>()
    val arrived = AtomicInteger()
    bell.asFlux().subscribe { arrived.incrementAndGet() }

    val results = AtomicIntegerArray(Sinks.EmitResult.values().size)
    val stopped = AtomicInteger()
    val firstError = AtomicReference<RuntimeException>()
    val go = CountDownLatch(1)
    val tills = List(8) {
        thread {
            try {
                go.await()
                for (order in 0 until 10_000) {
                    results.incrementAndGet(ring(bell, order).ordinal)
                }
            } catch (e: RuntimeException) {
                stopped.incrementAndGet()                     // emitNext threw an exception
                firstError.compareAndSet(null, e)
            }
        }
    }
    go.countDown()
    tills.forEach { it.join() }

    println("%-40s %,6d of 80,000 orders arrived".format(title, arrived.get()))
    val line = Sinks.EmitResult.values()
        .filter { results.get(it.ordinal) > 0 }
        .joinToString("  ") { "%s %,d".format(it, results.get(it.ordinal)) }
    println("   results: $line")
    if (stopped.get() > 0) {
        println("   ${stopped.get()} of 8 threads stopped with ${firstError.get()}")
    }
}

// the safe call: a new handler for each call tries again, for at most 1 second
private fun ringSafely(bell: Sinks.Many<Int>, order: Int): Sinks.EmitResult {
    bell.emitNext(order, Sinks.EmitFailureHandler.busyLooping(Duration.ofSeconds(1)))
    return Sinks.EmitResult.OK
}

/** Eight till threads ring one bell 10,000 times each. How many of the 80,000 orders arrive? */
fun main() {
    race("1. tryEmitNext") { bell, order -> bell.tryEmitNext(order) }
    race("2. emitNext with busyLooping", ::ringSafely)
    race("3. tryEmitNext in a synchronized block") { bell, order ->
        synchronized(bell) { bell.tryEmitNext(order) }
    }
    race("4. emitNext with FAIL_FAST") { bell, order ->
        bell.emitNext(order, Sinks.EmitFailureHandler.FAIL_FAST)
        Sinks.EmitResult.OK
    }
}
