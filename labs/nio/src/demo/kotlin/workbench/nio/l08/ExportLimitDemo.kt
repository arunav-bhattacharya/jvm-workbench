package workbench.nio.l08

import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.AtomicInteger

/**
 * 20 exports on virtual threads. Each export makes a query of 100 ms to a database that permits 4 queries at the same moment.
 * 1. No limit.   2. A Semaphore with as many permits as the database has.   Arg: the number of permits (default 4).
 */
fun main(args: Array<String>) {
    val permits = args.getOrNull(0)?.toInt() ?: 4
    runExports("no limit", null)
    runExports("Semaphore($permits)", Semaphore(permits))
}

private fun runExports(label: String, slots: Semaphore?) {
    val inQuery = AtomicInteger()
    val most = AtomicInteger()
    val t0 = System.nanoTime()
    Executors.newVirtualThreadPerTaskExecutor().use { exports ->     // close() waits for each task
        repeat(20) {
            exports.submit {
                slots?.acquire()                                     // a wait here parks the virtual thread
                try {
                    most.accumulateAndGet(inQuery.incrementAndGet()) { a, b -> maxOf(a, b) }
                    Thread.sleep(100)                                // the query
                    inQuery.decrementAndGet()
                } finally {
                    slots?.release()
                }
            }
        }
    }
    println("%-13s 20 exports of 100 ms on virtual threads -> %3d ms, at most %2d queries at the same moment"
        .format(label, (System.nanoTime() - t0) / 1_000_000, most.get()))
}
