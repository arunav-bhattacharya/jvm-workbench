package workbench.concurrency.l08

import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong
import kotlin.concurrent.thread

// The largest payment of the day is 500. Thread 1 reports 900 and thread 2 reports 700 at the same time.
// 200,000 rounds with a volatile field, then 200,000 rounds with a compare-and-set loop.
@Volatile private var max = 0L                            // version 1
private val atomicMax = AtomicLong()                      // version 2
@Volatile private var round = 0                           // a new number starts a round; -1 stops the threads
private val done = AtomicInteger()

private fun offer(amount: Long) {
    if (amount > max) max = amount                        // read, decide, then write with no check
}

private fun offerCas(amount: Long) {
    var prev: Long
    do {
        prev = atomicMax.get()                            // 1. read
        if (amount <= prev) return                        // 2. decide: nothing to do
    } while (!atomicMax.compareAndSet(prev, amount))      // 3. write only if the value is still prev
}

private fun reporter(amount: Long, cas: Boolean) = thread {
    var seen = 0
    while (true) {
        while (round == seen) Thread.onSpinWait()         // wait for the next round
        seen = round
        if (seen < 0) return@thread
        if (cas) offerCas(amount) else offer(amount)
        done.incrementAndGet()
    }
}

fun main() {
    for (cas in listOf(false, true)) {
        round = 0
        val t1 = reporter(900, cas)
        val t2 = reporter(700, cas)
        var wrong = 0
        val rounds = 200_000
        for (r in 1..rounds) {
            max = 500
            atomicMax.set(500)
            done.set(0)
            round = r                                     // the two threads report now
            while (done.get() < 2) Thread.onSpinWait()
            if ((if (cas) atomicMax.get() else max) != 900L) wrong++
        }
        round = -1
        t1.join()
        t2.join()
        println("%-22s rounds: %,d   rounds that ended with 700: %,d"
            .format(if (cas) "compare-and-set loop" else "volatile field", rounds, wrong))
    }
}
