package workbench.jmm.l03

import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

private const val SEAT_LEFT = 1
private const val FULL = 2

private class VolatileTour {
    @Volatile var status = SEAT_LEFT
    @Volatile var sold = 0

    fun sell() {
        if (status != SEAT_LEFT) return   // check
        sold = sold + 1                   // act: a read, an add and a write
        status = FULL
    }
}

private class LockedTour {
    private var status = SEAT_LEFT   // guarded by this
    private var sold = 0             // guarded by this

    @Synchronized fun sell() {       // the check and the sale are one step for other threads
        if (status != SEAT_LEFT) return
        sold = sold + 1
        status = FULL
    }

    @Synchronized fun sold(): Int = sold
}

private const val TRIALS = 1 shl 19
private const val BATCH = 32

/**
 * A tour has one seat left, and two threads try to sell it. One class keeps its two fields volatile.
 * The other class keeps them plain and does the check and the sale under one lock.
 * Counts the tours that sold the last seat two times.
 */
fun main() {
    for (run in 1..3) {
        println("run %d: the last seat sold two times in %,7d tours with volatile fields, %,d with a lock (of %,d)"
            .format(run, volatileTours(), lockedTours(), TRIALS))
    }
}

private fun volatileTours(): Int {
    val t = Array(TRIALS) { VolatileTour() }
    race({ i -> t[i].sell() }, { i -> t[i].sell() })
    return t.count { it.sold == 2 }
}

private fun lockedTours(): Int {
    val t = Array(TRIALS) { LockedTour() }
    race({ i -> t[i].sell() }, { i -> t[i].sell() })
    return t.count { it.sold() == 2 }
}

// Runs a(i) and b(i) for every trial on two threads, in lockstep batches so they overlap.
private fun race(a: (Int) -> Unit, b: (Int) -> Unit) {
    val doneA = AtomicInteger()
    val doneB = AtomicInteger()
    val ta = thread { runSide(a, doneA, doneB) }
    val tb = thread { runSide(b, doneB, doneA) }
    ta.join(); tb.join()
}

private fun runSide(side: (Int) -> Unit, mine: AtomicInteger, other: AtomicInteger) {
    for (batch in 0 until TRIALS / BATCH) {
        mine.set(batch)
        while (other.get() < batch) Thread.onSpinWait()
        for (i in batch * BATCH until (batch + 1) * BATCH) side(i)
    }
}
