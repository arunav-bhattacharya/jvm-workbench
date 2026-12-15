package workbench.concurrency.l01

import kotlin.concurrent.thread

/** Starts threads that only wait, and times them. Argument: the number of threads (100 by default). */
fun main(args: Array<String>) {
    val n = args.firstOrNull()?.toInt() ?: 100
    println("cores: ${Runtime.getRuntime().availableProcessors()}")
    for (round in 1..3) {
        val t0 = System.nanoTime()
        val ts = List(n) {
            thread {
                try {
                    Thread.sleep(120)                // stands for a slow service: the thread waits and uses no core
                } catch (e: InterruptedException) {
                    Thread.currentThread().interrupt()
                }
            }
        }
        ts.forEach { it.join() }
        println("round %d: %,d threads, each waits 120 ms: %,d ms in total".format(round, n, (System.nanoTime() - t0) / 1_000_000))
    }
}
