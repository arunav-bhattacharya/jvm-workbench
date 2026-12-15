package workbench.vthreads.l03

import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.AtomicInteger

/**
 * Two mistakes that remove the limit of a Semaphore(20), and neither one throws an error.
 * Case 1 is the correct code. Case 2 makes a new semaphore for each order. Case 3 calls
 * acquire() inside the try, and then interrupts 5 threads that wait.
 *
 * Arg: the number of threads that wait in case 3. Default: 5.
 */
private const val ORDERS = 1_000
private val inside = AtomicInteger()
private val peak = AtomicInteger()

/** The fake database: a save sleeps 10 ms, and the counters record the most saves at one time. */
private fun save() {
    peak.accumulateAndGet(inside.incrementAndGet(), Math::max)
    try {
        Thread.sleep(10)
    } finally {
        inside.decrementAndGet()
    }
}

private fun saveWith(limit: Semaphore) {
    limit.acquire()
    try {
        save()
    } finally {
        limit.release()
    }
}

private fun peakOf(order: () -> Unit): Int {
    inside.set(0)
    peak.set(0)
    Executors.newVirtualThreadPerTaskExecutor().use { perTask ->
        repeat(ORDERS) { perTask.execute(order) }
    }
    return peak.get()
}

fun main(args: Array<String>) {
    val interrupts = args.getOrNull(0)?.toInt() ?: 5

    // 1. correct: one semaphore, and all orders share it
    val shared = Semaphore(20)
    println("one shared Semaphore(20):          most saves at one time: %,d".format(peakOf { saveWith(shared) }))

    // 2. mistake: each order makes its own semaphore, so no order waits
    println("new Semaphore(20) for each order:  most saves at one time: %,d".format(peakOf { saveWith(Semaphore(20)) }))

    // 3. mistake: acquire() inside the try. A thread that did not get a permit releases one.
    val limit = Semaphore(20)
    limit.acquire(20)                                    // all permits are out, so each new thread waits
    val waiters = List(interrupts) {
        Thread.ofVirtual().start {
            try {
                limit.acquire()                          // wrong place: the finally runs also when this throws
                save()
            } catch (e: InterruptedException) {
                Thread.currentThread().interrupt()
            } finally {
                limit.release()
            }
        }
    }
    while (limit.queueLength < interrupts) Thread.sleep(1)
    waiters.forEach { it.interrupt() }                   // for example, a request timeout
    waiters.forEach { it.join() }
    limit.release(20)
    println("acquire() inside the try:          permits after %d interrupts: %d (started with 20)".format(interrupts, limit.availablePermits()))
}
