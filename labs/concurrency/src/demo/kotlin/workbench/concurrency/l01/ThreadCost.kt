package workbench.concurrency.l01

import kotlin.concurrent.thread

/** Adds 10,000 sales in two ways: in one loop on main, and with a new thread for each sale. */
fun main(args: Array<String>) {
    val n = args.firstOrNull()?.toInt() ?: 10_000
    val amounts = LongArray(n) { it % 100 + 1L }
    val total = LongArray(1)
    for (round in 1..3) {
        total[0] = 0
        var t0 = System.nanoTime()
        for (i in 0 until n) total[0] += amounts[i]                          // 1. one loop on main
        val loopMicros = (System.nanoTime() - t0) / 1_000

        total[0] = 0
        t0 = System.nanoTime()
        for (i in 0 until n) {                                               // 2. a new thread for each sale
            thread { total[0] += amounts[i] }.join()
        }
        val threadMicros = (System.nanoTime() - t0) / 1_000
        println("round %d: one loop %,d microseconds; one thread for each sale %,d ms, about %d microseconds for each thread"
            .format(round, loopMicros, threadMicros / 1_000, threadMicros / n))
    }
}
