package workbench.reactive.l06

import reactor.core.publisher.Flux
import reactor.core.publisher.Mono
import reactor.core.scheduler.Schedulers
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

private val threads: MutableSet<Thread> = ConcurrentHashMap.newKeySet()
private val now = AtomicInteger()
private val most = AtomicInteger()

private fun blockingCall(): Int {
    threads += Thread.currentThread()
    most.accumulateAndGet(now.incrementAndGet(), Math::max)
    Thread.sleep(100)
    now.decrementAndGet()
    return 1
}

/** 1,000 blocking calls of 100 ms on boundedElastic. The limit of the scheduler decides the time. */
fun main(args: Array<String>) {
    // Reactor reads these properties one time, when its Schedulers class loads. In production, use -D flags.
    if (args.firstOrNull() == "virtual") {
        System.setProperty("reactor.schedulers.defaultBoundedElasticOnVirtualThreads", "true")
    }
    if (args.size > 1) {
        System.setProperty("reactor.schedulers.defaultBoundedElasticSize", args[1])
    }
    println("boundedElastic: a limit of ${Schedulers.DEFAULT_BOUNDED_ELASTIC_SIZE}" +
        ", virtual threads: ${Schedulers.DEFAULT_BOUNDED_ELASTIC_ON_VIRTUAL_THREADS}")

    val t0 = System.nanoTime()
    Flux.range(1, 1000)
        .flatMap({ Mono.fromCallable { blockingCall() }.subscribeOn(Schedulers.boundedElastic()) }, 1000)
        .blockLast()
    val ms = (System.nanoTime() - t0) / 1_000_000

    val one = threads.first()
    println("1000 calls in $ms ms, at most ${most.get()} at one time, on ${threads.size} threads")
    println("one of the threads: ${one.name.ifEmpty { "(no name)" }}, virtual=${one.isVirtual}")
}
