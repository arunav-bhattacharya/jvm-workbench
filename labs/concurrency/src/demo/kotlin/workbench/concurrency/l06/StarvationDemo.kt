package workbench.concurrency.l06

import java.util.concurrent.locks.ReentrantLock
import kotlin.concurrent.thread
import kotlin.concurrent.withLock

// Four tellers take one ReentrantLock in a loop for 2 seconds. Try -Pargs=fair, and -Pargs='default short'.
@Volatile private var stop = false

fun main(args: Array<String>) {
    val fair = args.firstOrNull() == "fair"
    val shortWork = args.getOrNull(1) == "short"
    val lock = ReentrantLock(fair)                             // true: the thread that waited longest is next
    val turns = LongArray(4)
    val longestWait = LongArray(4)
    val tellers = List(4) { me ->
        thread(name = "teller-$me") {
            while (!stop) {
                val asked = System.nanoTime()
                lock.withLock {
                    longestWait[me] = maxOf(longestWait[me], System.nanoTime() - asked)
                    turns[me]++
                    work(shortWork)
                }
            }                                                  // no pause: the thread asks for the lock again at once
        }
    }
    Thread.sleep(2_000)
    stop = true
    tellers.forEach { it.join() }

    val total = turns.sum()
    println((if (fair) "fair lock" else "default lock") + ", 2 seconds, 4 threads")
    for (i in tellers.indices) {
        println("  teller-%d: %,9d turns (%4.1f%%), longest wait %,5d ms"
            .format(i, turns[i], 100.0 * turns[i] / total, longestWait[i] / 1_000_000))
    }
    println("  total:    %,9d turns".format(total))
}

private fun work(shortWork: Boolean) {
    if (shortWork) {
        repeat(200) { Thread.onSpinWait() }                    // less than 1 microsecond
    } else {
        Thread.sleep(1)
    }
}
