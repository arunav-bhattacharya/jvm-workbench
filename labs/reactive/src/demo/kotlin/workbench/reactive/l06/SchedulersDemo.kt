package workbench.reactive.l06

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import reactor.core.scheduler.Scheduler
import reactor.core.scheduler.Schedulers
import java.time.Duration
import java.util.concurrent.ConcurrentHashMap

private val threads: MutableSet<Thread> = ConcurrentHashMap.newKeySet()

// a blocking call: it holds its thread for the full time
private fun blockingCall(ms: Long): Int {
    threads += Thread.currentThread()
    Thread.sleep(ms)
    return 1
}

private fun run(name: String, calls: Int, scheduler: Scheduler) {
    threads.clear()
    val t0 = System.nanoTime()
    Flux.range(1, calls)
        .flatMap({ Mono.fromCallable { blockingCall(100) }.subscribeOn(scheduler) }, calls)
        .blockLast()
    println("  %-16s %d calls in %3d ms on %d threads".format(name, calls,
        (System.nanoTime() - t0) / 1_000_000, threads.size))
}

private fun timer(state: String) {
    val t0 = System.nanoTime()
    Mono.delay(Duration.ofMillis(10)).block()                       // Mono.delay uses a thread of parallel
    println("  %-22s the timer came after %3d ms".format(state, (System.nanoTime() - t0) / 1_000_000))
}

/** The sizes of parallel and boundedElastic, and what blocking calls do to each of them. */
fun main() {
    val cores = Runtime.getRuntime().availableProcessors()
    println("1. the sizes on this computer ($cores cores)")
    println("  parallel         ${Schedulers.DEFAULT_POOL_SIZE} threads")
    println("  boundedElastic   at most ${Schedulers.DEFAULT_BOUNDED_ELASTIC_SIZE} threads, then a queue of " +
        "${Schedulers.DEFAULT_BOUNDED_ELASTIC_QUEUESIZE} tasks")

    val calls = 2 * cores
    println("2. $calls blocking calls of 100 ms")
    run("parallel", calls, Schedulers.parallel())
    run("boundedElastic", calls, Schedulers.boundedElastic())

    println("3. a timer of 10 ms")
    timer("parallel is free:")
    Flux.range(1, cores)
        .flatMap({ Mono.fromCallable { blockingCall(200) }.subscribeOn(Schedulers.parallel()) }, cores)
        .subscribe()                                                // each thread of parallel now waits for 200 ms
    Thread.sleep(20)
    timer("parallel is blocked:")
}
