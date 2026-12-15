package workbench.vthreads.l03

import java.util.concurrent.Callable
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicInteger

/**
 * 5,000 orders, one virtual thread for each, and nothing limits the saves. The fake database
 * counts how many saves are inside it at one time. The real database accepts 20.
 *
 * Args: orders, save ms. Default: 5000 10.
 */
private val inside = AtomicInteger()
private val peak = AtomicInteger()

/** The fake database: a save sleeps, and the counters record the most saves at one time. */
private fun save(orderId: String, ms: Long): String {
    peak.accumulateAndGet(inside.incrementAndGet(), Math::max)
    try {
        Thread.sleep(ms)
        return "saved:$orderId"
    } finally {
        inside.decrementAndGet()
    }
}

fun main(args: Array<String>) {
    val orders = args.getOrNull(0)?.toInt() ?: 5_000
    val saveMs = args.getOrNull(1)?.toLong() ?: 10

    val t0 = System.nanoTime()
    val receipts = Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
        // 1. fork: start every save before waiting for any
        val futures = (0 until orders).map { i -> perTask.submit(Callable { save("order-$i", saveMs) }) }
        // 2. join: collect the answers in input order
        futures.map { it.get() }
    }   // 3. close() waits for any task that still runs
    val ms = (System.nanoTime() - t0) / 1_000_000

    println("%,d orders saved in %,d ms, first %s, last %s".format(receipts.size, ms, receipts.first(), receipts.last()))
    println("most saves inside the database at one time: %,d (the database accepts 20)".format(peak.get()))
}
