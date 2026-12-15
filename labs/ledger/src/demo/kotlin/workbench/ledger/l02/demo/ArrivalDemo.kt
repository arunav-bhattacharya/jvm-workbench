package workbench.ledger.l02.demo

import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.RejectedExecutionException
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.LongAdder
import java.util.concurrent.locks.LockSupport

/**
 * Transfers arrive at 1,600 a second for 3 seconds, and each one waits 5 ms for the journal.
 * Args: the number of threads (default 8), then the queue capacity (default 80, 0 = no limit).
 */
fun main(args: Array<String>) {
    val threads = args.getOrNull(0)?.toInt() ?: 8
    val capacity = args.getOrNull(1)?.toInt() ?: 80
    val perSecond = 1_600
    val total = perSecond * 3
    val refused = AtomicInteger()
    val onThread = LongAdder()                                         // nanoseconds that the tasks held a thread
    val longestWait = AtomicLong()                                     // nanoseconds in the queue
    val pool = ThreadPoolExecutor(threads, threads, 0, TimeUnit.MILLISECONDS,
        if (capacity == 0) LinkedBlockingQueue() else ArrayBlockingQueue(capacity),
        Thread.ofPlatform().name("ledger-", 0).factory()
    ) { _, _ ->
        refused.incrementAndGet()
        throw RejectedExecutionException("ledger pool full")
    }
    pool.prestartAllCoreThreads()
    var accepted = 0
    val t0 = System.nanoTime()
    val gap = 1_000_000_000L / perSecond
    for (i in 0 until total) {
        while (System.nanoTime() < t0 + i * gap) LockSupport.parkNanos(50_000)   // one transfer each 625 microseconds
        val sent = System.nanoTime()
        try {
            pool.execute {
                val start = System.nanoTime()
                longestWait.accumulateAndGet(start - sent, ::maxOf)
                journalWrite(5)
                onThread.add(System.nanoTime() - start)
            }
            accepted++
        } catch (e: RejectedExecutionException) {
            // a web server answers "busy, try again" here
        }
    }
    val queuedAtEnd = pool.queue.size
    pool.shutdown()
    pool.awaitTermination(60, TimeUnit.SECONDS)
    println("%d threads, queue %s: accepted %,d, refused %,d, in the queue at the end %,d"
        .format(threads, if (capacity == 0) "with no limit" else "of $capacity", accepted, refused.get(), queuedAtEnd))
    println("time on a thread %.1f ms, longest wait in the queue %d ms"
        .format(onThread.sum() / 1e6 / accepted, longestWait.get() / 1_000_000))
}

private fun journalWrite(ms: Long) {
    try {
        Thread.sleep(ms)
    } catch (e: InterruptedException) {
        Thread.currentThread().interrupt()
    }
}
