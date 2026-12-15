package workbench.executors.l09

import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.BlockingQueue
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.RejectedExecutionException
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicLong
import java.util.concurrent.atomic.LongAdder

/**
 * 10 tasks of 300 ms arrive at a pool of 2 threads with a queue of 4. The board shows the numbers of the pool.
 * Args: [nolimit] gives the pool a queue with no limit.
 */
fun main(args: Array<String>) {
    val noLimit = args.firstOrNull() == "nolimit"
    val rejected = LongAdder()
    val longestWait = AtomicLong()                                       // the longest time of a task in the queue
    val queue: BlockingQueue<Runnable> = if (noLimit) LinkedBlockingQueue() else ArrayBlockingQueue(4)
    val pool = ThreadPoolExecutor(2, 2, 0, TimeUnit.MILLISECONDS, queue,
        Thread.ofPlatform().name("orders-", 0).factory()
    ) { _, _ ->
        rejected.increment()                                             // count it, then fail as AbortPolicy does
        throw RejectedExecutionException("orders pool full")
    }

    var accepted = 0L
    repeat(10) {
        val submitted = System.nanoTime()                                // on the thread of the caller
        try {
            pool.execute {
                longestWait.accumulateAndGet((System.nanoTime() - submitted) / 1_000_000, ::maxOf)   // on the worker
                Thread.sleep(300)
            }
            accepted++
        } catch (e: RejectedExecutionException) {
            // the caller gets its answer now: come back later
        }
    }
    println("  ms  threads  active  queued  done  rejected")
    val t0 = System.nanoTime()
    var last = false
    while (!last) {
        last = pool.completedTaskCount == accepted                       // one more row after the last task
        println("%4d  %7d  %6d  %6d  %4d  %8d".format((System.nanoTime() - t0) / 1_000_000,
            pool.poolSize, pool.activeCount, pool.queue.size, pool.completedTaskCount, rejected.sum()))
        Thread.sleep(200)
    }
    println("longest time in the queue: ${longestWait.get()} ms")
    pool.shutdown()
    pool.awaitTermination(5, TimeUnit.SECONDS)
}
