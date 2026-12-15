package workbench.concurrency.l08

import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.LongAdder
import kotlin.concurrent.thread

// 8 threads each count 2,000,000 deposits: on one AtomicLong, then on a LongAdder. -Pargs=1 uses 1 thread.
private fun time(threads: Int, perThreadWork: () -> Unit): Long {
    val t0 = System.nanoTime()
    List(threads) { thread { perThreadWork() } }.forEach { it.join() }
    return (System.nanoTime() - t0) / 1_000_000
}

fun main(args: Array<String>) {
    val threads = args.firstOrNull()?.toInt() ?: 8
    val n = 2_000_000
    println("threads: $threads")
    for (round in 1..3) {
        val atomic = AtomicLong()
        val adder = LongAdder()
        val a = time(threads) { repeat(n) { atomic.incrementAndGet() } }
        val b = time(threads) { repeat(n) { adder.increment() } }
        println("round %d: AtomicLong %,d in %4d ms   LongAdder %,d in %4d ms".format(round, atomic.get(), a, adder.sum(), b))
    }
}
