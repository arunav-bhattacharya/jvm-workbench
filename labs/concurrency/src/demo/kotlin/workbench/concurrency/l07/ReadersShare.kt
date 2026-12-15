package workbench.concurrency.l07

import java.util.concurrent.atomic.LongAdder
import java.util.concurrent.locks.ReentrantLock
import java.util.concurrent.locks.ReentrantReadWriteLock
import java.util.concurrent.locks.StampedLock
import kotlin.concurrent.read
import kotlin.concurrent.thread
import kotlin.concurrent.withLock

// Eight threads read one exchange rate, with three kinds of lock. No thread writes.
// Default: each read takes 10 ms in the lock, 25 reads for each thread. -Pargs=fast: each read is one field, for 1 second.
private val plain = ReentrantLock()
private val rw = ReentrantReadWriteLock()
private val stamped = StampedLock()
private var eurUsd = 1.08                                 // guarded by the lock of each test
@Volatile private var stop = false

fun main(args: Array<String>) {
    val fast = args.firstOrNull() == "fast"
    println(if (fast) "8 readers, each read is one field, 1 second"
            else "8 readers, 25 reads each, each read takes 10 ms in the lock")
    for (how in listOf("ReentrantLock", "read lock", "optimistic read")) {
        val reads = LongAdder()
        stop = false
        val t0 = System.nanoTime()
        val readers = List(8) {
            thread {
                var n = 0L
                while (if (fast) !stop else n < 25) {
                    read(how, !fast)
                    n++
                }
                reads.add(n)
            }
        }
        if (fast) {
            Thread.sleep(1_000)
            stop = true
        }
        readers.forEach { it.join() }
        if (fast) println("  %-16s %,13d reads".format(how, reads.sum()))
        else println("  %-16s %,6d ms".format(how, (System.nanoTime() - t0) / 1_000_000))
    }
}

private fun read(how: String, slow: Boolean): Double = when (how) {
    "ReentrantLock" -> plain.withLock { look(slow) }      // one reader at a time
    "read lock" -> rw.read { look(slow) }                 // many readers at the same time
    else -> {
        var stamp = stamped.tryOptimisticRead()           // no lock, only a version number
        val rate = look(slow)
        if (stamped.validate(stamp)) rate                 // no writer came: the value is good
        else {
            stamp = stamped.readLock()
            try { look(slow) } finally { stamped.unlockRead(stamp) }
        }
    }
}

private fun look(slow: Boolean): Double {
    if (slow) Thread.sleep(10)
    return eurUsd
}
