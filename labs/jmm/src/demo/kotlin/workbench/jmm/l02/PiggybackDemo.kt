package workbench.jmm.l02

import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

/*
 * A loader thread publishes exchange rates with a volatile flag. A request thread waits for the flag,
 * then reads the rates from a plain field. The loader writes in one of two orders:
 * the data and then the flag, or the flag and then the data.
 * Count the trials where the request thread reads no rates (null).
 */
private class Board {
    var rates: String? = null          // a plain field
    @Volatile var ready = false        // the link between the two threads
}

private const val TRIALS = 200_000

fun main() {
    for (run in 1..3) {
        println("run %d: the reader got null in %,d trials with the data first, %,7d with the flag first (of %,d)"
            .format(run, nulls(dataFirst = true), nulls(dataFirst = false), TRIALS))
    }
}

private fun nulls(dataFirst: Boolean): Int {
    val boards = Array(TRIALS) { Board() }
    val seen = arrayOfNulls<String>(TRIALS)
    val readerAt = AtomicInteger(-1)   // the trial that the reader waits on

    val reader = thread {
        for (i in 0 until TRIALS) {
            val b = boards[i]
            readerAt.set(i)
            while (!b.ready) Thread.onSpinWait()   // a volatile read: the loop ends when it sees true
            seen[i] = b.rates                      // a plain read after the volatile read
        }
    }
    val loader = thread {
        for (i in 0 until TRIALS) {
            while (readerAt.get() < i) Thread.onSpinWait()   // wait until the reader is at this board
            val b = boards[i]
            if (dataFirst) {
                b.rates = "EURUSD 1.0842"   // 1. write the data
                b.ready = true              // 2. then the volatile write: it carries step 1
            } else {
                b.ready = true              // 1. the volatile write
                b.rates = "EURUSD 1.0842"   // 2. the data comes after it: no link covers this write
            }
        }
    }
    loader.join(); reader.join()   // after join(), main sees each write to the array

    return seen.count { it == null }
}
