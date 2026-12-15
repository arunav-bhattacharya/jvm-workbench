package workbench.executors.l08

import java.util.TreeMap
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ConcurrentLinkedQueue
import java.util.concurrent.ForkJoinPool
import java.util.concurrent.ForkJoinTask
import java.util.concurrent.RecursiveTask
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.LongAdder

private val leaves = ConcurrentHashMap<String, LongAdder>()
private val running = AtomicInteger()                  // the leaves that run now
private val mostAtOnce = AtomicInteger()               // the most leaves that ran at the same time
private val stolen = ConcurrentLinkedQueue<Int>()      // the size of each task that a thief took

private fun fee(amountCents: Long): Long {
    var h = amountCents
    for (i in 0 until 100) h = (h * 31 + i) % 1_000_003         // stands in for real fee rules
    return amountCents * 29 / 1_000 + 30 + h % 2
}

private class Fees(
    val amounts: LongArray, val from: Int, val to: Int, val threshold: Int, val order: String,
) : RecursiveTask<Long>() {
    var madeBy: Thread? = null                         // the worker that made this task in a split

    override fun compute(): Long {
        if (madeBy != null && madeBy !== Thread.currentThread()) stolen.add(to - from)   // a thief runs this task
        if (to - from <= threshold) {                                                    // a leaf: add it up
            leaves.computeIfAbsent(Thread.currentThread().name) { LongAdder() }.increment()
            mostAtOnce.accumulateAndGet(running.incrementAndGet(), ::maxOf)
            try {
                var sum = 0L
                for (i in from until to) sum += fee(amounts[i])
                return sum
            } finally {
                running.decrementAndGet()
            }
        }
        val mid = (from + to) ushr 1
        val left = Fees(amounts, from, mid, threshold, order)
        val right = Fees(amounts, mid, to, threshold, order)
        left.madeBy = Thread.currentThread()
        right.madeBy = Thread.currentThread()
        when (order) {
            "wrong" -> {                               // join before compute
                left.fork()
                val leftFees = left.join()             // waits for the left half, and the right half did not start
                return leftFees + right.compute()
            }
            "late" -> {                                // compute before fork
                val rightFees = right.compute()
                left.fork()
                return left.join() + rightFees
            }
            "nofork" -> {                              // no fork: plain calls
                return left.compute() + right.compute()
            }
            "invokeall" -> {                           // the JDK forks one task, runs the other one and waits for the two
                ForkJoinTask.invokeAll(left, right)
                return left.join() + right.join()
            }
            else -> {                                  // right: fork, compute, join
                left.fork()                            // the left half goes on the deque of this worker
                val rightFees = right.compute()        // this worker does the right half; a thief can take the left half
                return left.join() + rightFees
            }
        }
    }
}

/**
 * Card fees on 2,000,000 payments, on a ForkJoinPool with 4 workers.
 * Args: [right|wrong|late|nofork|invokeall] [threshold].
 */
fun main(args: Array<String>) {
    val order = args.getOrNull(0) ?: "right"
    val threshold = args.getOrNull(1)?.toInt() ?: 50_000
    val amounts = LongArray(2_000_000) { i -> 100 + (i * 7919L) % 250_000 }

    val s0 = System.nanoTime()
    var expected = 0L
    for (a in amounts) expected += fee(a)                          // one thread, for comparison
    println("one thread:  %,d ms".format((System.nanoTime() - s0) / 1_000_000))

    ForkJoinPool(4).use { pool ->
        val t0 = System.nanoTime()
        val total = pool.submit(Fees(amounts, 0, amounts.size, threshold, order)).join()
        val ms = (System.nanoTime() - t0) / 1_000_000
        TreeMap(leaves).forEach { (thread, n) -> println("%-24s %4d leaves".format(thread, n.sum())) }
        println("%s order, threshold %,d: %,d ms, same total: %b".format(order, threshold, ms, total == expected))
        val sizes = stolen.sortedDescending()
        println("tasks that a thief took: ${sizes.size}" + if (sizes.isEmpty()) "" else
            ", the largest: " + sizes.take(5).joinToString(", ") { "%,d".format(it) } + " payments")
        println("most leaves at the same time: ${mostAtOnce.get()}")
    }
}
