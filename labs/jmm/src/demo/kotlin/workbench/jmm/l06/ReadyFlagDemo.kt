package workbench.jmm.l06

import java.lang.invoke.MethodHandles
import java.lang.invoke.VarHandle
import java.util.concurrent.atomic.AtomicInteger
import java.util.function.IntConsumer
import kotlin.concurrent.thread

/*
 * A writer fills a report with a plain write and then sets the flag ready. A reader reads ready and then total.
 * The test runs once for each access mode of the flag. It counts the trials in which the reader saw
 * ready = 1 and total = 0: the flag before the data.
 */
private class Report {
    @JvmField var total = 0
    @JvmField var ready = 0

    companion object {
        val READY: VarHandle = MethodHandles.lookup().findVarHandle(Report::class.java, "ready", Int::class.javaPrimitiveType)
    }
}

private val READY = Report.READY

private const val FLAG_TRIALS = 1 shl 20
private const val FLAG_BATCH = 32

fun main() {
    for (run in 1..3) {
        println("run %d: flag before data with plain %,6d | opaque %,6d | release/acquire %,d | volatile %,d  (of %,d)"
            .format(run, plainFlag(), opaqueFlag(), releaseAcquireFlag(), volatileFlag(), FLAG_TRIALS))
    }
}

private fun plainFlag(): Int {
    val s = Array(FLAG_TRIALS) { Report() }; val r1 = IntArray(FLAG_TRIALS); val r2 = IntArray(FLAG_TRIALS)
    raceFlag(IntConsumer { i -> s[i].total = 42; s[i].ready = 1 },
             IntConsumer { i -> r1[i] = s[i].ready; r2[i] = s[i].total })
    return flagBeforeData(r1, r2)
}

private fun opaqueFlag(): Int {
    val s = Array(FLAG_TRIALS) { Report() }; val r1 = IntArray(FLAG_TRIALS); val r2 = IntArray(FLAG_TRIALS)
    raceFlag(IntConsumer { i -> s[i].total = 42; READY.setOpaque(s[i], 1) },
             IntConsumer { i -> r1[i] = READY.getOpaque(s[i]) as Int; r2[i] = s[i].total })
    return flagBeforeData(r1, r2)
}

private fun releaseAcquireFlag(): Int {
    val s = Array(FLAG_TRIALS) { Report() }; val r1 = IntArray(FLAG_TRIALS); val r2 = IntArray(FLAG_TRIALS)
    raceFlag(IntConsumer { i -> s[i].total = 42; READY.setRelease(s[i], 1) },                // the release carries total
             IntConsumer { i -> r1[i] = READY.getAcquire(s[i]) as Int; r2[i] = s[i].total }) // the acquire receives it
    return flagBeforeData(r1, r2)
}

private fun volatileFlag(): Int {
    val s = Array(FLAG_TRIALS) { Report() }; val r1 = IntArray(FLAG_TRIALS); val r2 = IntArray(FLAG_TRIALS)
    raceFlag(IntConsumer { i -> s[i].total = 42; READY.setVolatile(s[i], 1) },
             IntConsumer { i -> r1[i] = READY.getVolatile(s[i]) as Int; r2[i] = s[i].total })
    return flagBeforeData(r1, r2)
}

// Runs a(i) and b(i) for each trial on two threads. A small spin barrier each FLAG_BATCH trials
// keeps the two threads on the same trial at about the same time.
private fun raceFlag(a: IntConsumer, b: IntConsumer) {
    val doneA = AtomicInteger()
    val doneB = AtomicInteger()
    val ta = thread { runFlagSide(a, doneA, doneB) }
    val tb = thread { runFlagSide(b, doneB, doneA) }
    ta.join(); tb.join()
}

private fun runFlagSide(side: IntConsumer, mine: AtomicInteger, other: AtomicInteger) {
    for (batch in 0 until FLAG_TRIALS / FLAG_BATCH) {
        mine.set(batch)
        while (other.get() < batch) Thread.onSpinWait()   // wait for the other thread
        for (i in batch * FLAG_BATCH until (batch + 1) * FLAG_BATCH) side.accept(i)
    }
}

private fun flagBeforeData(ready: IntArray, total: IntArray): Int = ready.indices.count { ready[it] == 1 && total[it] == 0 }
