package workbench.concurrency.l06

import java.lang.management.ManagementFactory
import java.util.concurrent.ThreadLocalRandom
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread

// Two transfers take two ReentrantLocks in opposite orders. -Pargs=lock waits with no limit, -Pargs=norest retries at once.
private val accountA = ReentrantLock()
private val accountB = ReentrantLock()
private val gaveUp = AtomicInteger()
private val start = System.nanoTime()

fun main(args: Array<String>) {
    val mode = args.firstOrNull() ?: "rest"
    // daemon, so the JVM can exit after a deadlock
    val t1 = thread(name = "transfer-A-to-B", isDaemon = true) { move(accountA, accountB, mode) }
    val t2 = thread(name = "transfer-B-to-A", isDaemon = true) { move(accountB, accountA, mode) }
    t1.join(2_000)                           // wait 2 seconds at most
    t2.join(100)
    println("%4d ms  attempts that gave up: %d; the threads are %s and %s".format(ms(), gaveUp.get(), t1.state, t2.state))
    val ids = ManagementFactory.getThreadMXBean().findDeadlockedThreads()
    println("deadlocked threads: ${ids?.size ?: 0}")
}

private fun move(from: ReentrantLock, to: ReentrantLock, mode: String) {
    val me = Thread.currentThread().name
    var attempt = 1
    while (true) {
        from.lock()
        try {
            Thread.sleep(5)                                    // work that needs only the first account
            if (mode == "lock") to.lock()                      // waits with no limit
            if (mode == "lock" || to.tryLock()) {              // tryLock() does not wait: true or false at once
                try {
                    println("%4d ms  %s moved the money in attempt %d".format(ms(), me, attempt))
                    return
                } finally {
                    to.unlock()
                }
            }
        } finally {
            from.unlock()                                      // no second lock: give the first lock back
        }
        gaveUp.incrementAndGet()
        if (mode == "rest") {
            println("%4d ms  %s gave up in attempt %d".format(ms(), me, attempt))
            Thread.sleep(ThreadLocalRandom.current().nextLong(1, 20))   // rest for a random time
        }
        attempt++
    }
}

private fun ms() = (System.nanoTime() - start) / 1_000_000
