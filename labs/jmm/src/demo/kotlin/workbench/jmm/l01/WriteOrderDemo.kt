package workbench.jmm.l01

import java.util.concurrent.atomic.AtomicInteger
import java.util.function.IntConsumer
import kotlin.concurrent.thread

/*
 * The write-order test. Thread A runs `x = 1; y = 1` and thread B runs `r1 = y; r2 = x`.
 * If the four lines ran in any order that keeps each thread's two lines in program order,
 * a thread that reads the new y would also read the new x. Count the trials with the new y and the old x.
 */
private class PlainOrder { var x = 0; var y = 0 }
private class VolatileOrder { @Volatile var x = 0; @Volatile var y = 0 }

private const val TRIALS = 1 shl 19
private const val BATCH = 32

fun main() {
    for (run in 1..3) {
        println("run %d: new y and old x in %,7d trials with plain fields, %,d with @Volatile fields (of %,d)"
            .format(run, plain(), withVolatile(), TRIALS))
    }
}

private fun plain(): Int {
    val s = Array(TRIALS) { PlainOrder() }
    val r1 = IntArray(TRIALS)
    val r2 = IntArray(TRIALS)
    race(IntConsumer { i -> s[i].x = 1; s[i].y = 1 },
         IntConsumer { i -> r1[i] = s[i].y; r2[i] = s[i].x })
    return newYOldX(r1, r2)
}

private fun withVolatile(): Int {
    val s = Array(TRIALS) { VolatileOrder() }
    val r1 = IntArray(TRIALS)
    val r2 = IntArray(TRIALS)
    race(IntConsumer { i -> s[i].x = 1; s[i].y = 1 },
         IntConsumer { i -> r1[i] = s[i].y; r2[i] = s[i].x })
    return newYOldX(r1, r2)
}

// Runs a(i) and b(i) for every trial on two threads. A small spin barrier every BATCH trials
// keeps the two threads on the same trial at about the same moment.
private fun race(a: IntConsumer, b: IntConsumer) {
    val doneA = AtomicInteger()
    val doneB = AtomicInteger()
    val ta = thread { runSide(a, doneA, doneB) }
    val tb = thread { runSide(b, doneB, doneA) }
    ta.join(); tb.join()
}

private fun runSide(side: IntConsumer, mine: AtomicInteger, other: AtomicInteger) {
    for (batch in 0 until TRIALS / BATCH) {
        mine.set(batch)
        while (other.get() < batch) Thread.onSpinWait()   // wait for the other thread
        for (i in batch * BATCH until (batch + 1) * BATCH) side.accept(i)
    }
}

private fun newYOldX(r1: IntArray, r2: IntArray): Int = r1.indices.count { r1[it] == 1 && r2[it] == 0 }
