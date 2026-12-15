package workbench.functional.l02.demo

import java.util.concurrent.Callable
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicLong

/** Fix 1: share an object that is safe for many threads, through a `val`. */
fun sharedAtomic(pool: ExecutorService): Long {
    val total = AtomicLong()
    val tasks = List(4) { pool.submit { repeat(250_000) { total.incrementAndGet() } } }
    tasks.forEach { it.get() }
    return total.get()
}

/** Fix 2: share nothing. Each task counts its own work, and one thread adds the four results. */
fun ownCounts(pool: ExecutorService): Long {
    val tasks = List(4) {
        pool.submit(Callable {
            var mine = 0L                                  // only this task uses it
            repeat(250_000) { mine += 1 }
            mine
        })
    }
    return tasks.sumOf { it.get() }
}

fun main() {
    val pool = Executors.newFixedThreadPool(4)
    println("shared AtomicLong, 10 runs: ${List(10) { sharedAtomic(pool) }.distinct()}")
    println("own counts, 10 runs:        ${List(10) { ownCounts(pool) }.distinct()}")
    pool.shutdown()
}
