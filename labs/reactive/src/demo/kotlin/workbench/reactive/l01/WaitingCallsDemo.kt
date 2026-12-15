package workbench.reactive.l01

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import java.time.Duration
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors

private const val CALLS = 1_000
private const val POOL = 200
private val WAIT: Duration = Duration.ofMillis(120)

/** 1,000 calls that each wait 120 ms, in three ways: a pool of 200 threads, virtual threads, Reactor timers. */
fun main() {
    Mono.delay(Duration.ofMillis(1)).block()                   // load the Reactor classes before the first timing

    var t0 = System.nanoTime()
    Executors.newFixedThreadPool(POOL).use { pool ->
        repeat(CALLS) { pool.execute(::blockingCall) }
    }                                                          // close() waits for all tasks
    report("$POOL platform threads, each call blocks", t0, "")

    t0 = System.nanoTime()
    Executors.newVirtualThreadPerTaskExecutor().use { perCall ->
        repeat(CALLS) { perCall.execute(::blockingCall) }
    }
    report("1 virtual thread for each call, each call blocks", t0, "")

    val threads = ConcurrentHashMap.newKeySet<String>()
    t0 = System.nanoTime()
    Flux.range(0, CALLS)
        .flatMap({                                             // a timer: no thread waits for it
            Mono.delay(WAIT).doOnNext { threads.add(Thread.currentThread().name) }
        }, CALLS)
        .blockLast()
    report("Reactor Mono.delay, no call blocks", t0, " (the timers ran on ${threads.size} threads)")
}

// stands in for a call to a slow service: the thread waits 120 ms for the answer
private fun blockingCall() {
    try {
        Thread.sleep(WAIT)
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()
    }
}

private fun report(name: String, t0: Long, note: String) {
    println("%-49s %,5d ms%s".format("$name:", (System.nanoTime() - t0) / 1_000_000, note))
}
